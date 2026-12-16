# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of Ghidrathon, a Ghidra extension that enables Python 3 scripting within the Ghidra Software Reverse Engineering (SRE) framework. It covers the system's architecture, core components, and integration points between Python and Java environments.

For detailed installation procedures, see [Installation and Setup](#2). For information about the internal workings of specific components, see [Core Architecture](#3). For practical usage examples, see [Examples and Usage](#7).

## What is Ghidrathon

Ghidrathon is a Ghidra extension that adds native Python 3 scripting capabilities to Ghidra, replacing the legacy Jython-based Python 2.7 support. The primary motivation is to enable the use of modern Python 3 analysis tools and libraries such as `capa`, `unicorn`, and `angr` within Ghidra's environment.

The extension provides three main interaction modes:
- **Interactive Python Console**: Real-time Python interpreter accessible via `Window > Ghidrathon`
- **Script Manager Integration**: Create and execute `.py` files through Ghidra's native script management system
- **Headless Mode Support**: Execute Python scripts in automated analysis workflows via `analyzeHeadless`

## System Architecture

The following diagram illustrates Ghidrathon's position within the broader Ghidra ecosystem and its key architectural components:

**Ghidrathon System Architecture**

```mermaid
graph TB
    subgraph "Ghidra Java Environment"
        GhidraCore["GhidraCore"]
        PluginTool["PluginTool"]
        ScriptManager["ScriptManager"]
        GhidraConsole["GhidraConsole"]
    end
    
    subgraph "Ghidrathon Extension"
        GhidrathonPlugin["GhidrathonPlugin"]
        GhidrathonInterpreter["GhidrathonInterpreter"]
        GhidrathonScript["GhidrathonScript"]
        GhidrathonConsoleInputThread["GhidrathonConsoleInputThread"]
        GhidrathonConfig["GhidrathonConfig"]
    end
    
    subgraph "Jep Bridge Layer"
        JepLibrary["Jep v4.2.0"]
        jepwrappers["jepwrappers.py"]
        jepeval["jepeval.py"]
        jeprunscript["jeprunscript.py"]
    end
    
    subgraph "Python 3 Environment"
        PythonInterpreter["Python 3.8+ Interpreter"]
        ThirdPartyLibs["numpy, capa, unicorn, angr"]
        UserScripts["User Python Scripts"]
    end
    
    subgraph "Configuration System"
        ghidrathon_configure["ghidrathon_configure.py"]
        ghidrathon_save["ghidrathon.save"]
        GhidrathonConfigXML["GhidrathonConfig.xml"]
    end
    
    PluginTool --> GhidrathonPlugin
    ScriptManager --> GhidrathonScript
    GhidrathonPlugin --> GhidrathonInterpreter
    GhidrathonPlugin --> GhidrathonConsoleInputThread
    GhidrathonScript --> GhidrathonInterpreter
    
    GhidrathonInterpreter --> JepLibrary
    JepLibrary --> jepwrappers
    jepwrappers --> jepeval
    jepwrappers --> jeprunscript
    
    JepLibrary --> PythonInterpreter
    PythonInterpreter --> ThirdPartyLibs
    PythonInterpreter --> UserScripts
    
    ghidrathon_configure --> ghidrathon_save
    ghidrathon_save --> GhidrathonInterpreter
    GhidrathonConfigXML --> GhidrathonConfig
    GhidrathonConfig --> GhidrathonInterpreter
    
    GhidrathonConsoleInputThread --> GhidraConsole
```

Sources: [README.md:1-121]()

## User Interaction Flow

This diagram shows how users interact with Ghidrathon through different entry points and how these interactions flow through the system's components:

**User Interaction and Execution Flow**

```mermaid
graph TD
    subgraph "User Entry Points"
        InteractiveConsole["Interactive Console\n(Window > Ghidrathon)"]
        ScriptManagerUI["Script Manager\n(Create/Run Python Scripts)"]
        HeadlessMode["Headless Mode\n(analyzeHeadless command)"]
    end
    
    subgraph "Ghidrathon Processing"
        GhidrathonPlugin["GhidrathonPlugin"]
        GhidrathonConsoleInputThread["GhidrathonConsoleInputThread"]
        GhidrathonScript["GhidrathonScript"]
        GhidrathonInterpreter["GhidrathonInterpreter"]
    end
    
    subgraph "Python Execution Environment"
        JepBridge["Jep Bridge"]
        PythonInterp["Python 3 Interpreter"]
        GhidraAPIAccess["Ghidra API Access\n(currentProgram(), state(), etc.)"]
        PythonLibraries["Third-party Libraries\n(numpy, capa, unicorn, angr)"]
    end
    
    subgraph "Output Systems"
        GhidraConsoleOutput["Ghidra Console Output"]
        LogFiles["Log Files & Results"]
    end
    
    InteractiveConsole --> GhidrathonPlugin
    ScriptManagerUI --> GhidrathonScript
    HeadlessMode --> GhidrathonScript
    
    GhidrathonPlugin --> GhidrathonConsoleInputThread
    GhidrathonConsoleInputThread --> GhidrathonInterpreter
    GhidrathonScript --> GhidrathonInterpreter
    
    GhidrathonInterpreter --> JepBridge
    JepBridge --> PythonInterp
    PythonInterp --> GhidraAPIAccess
    PythonInterp --> PythonLibraries
    
    JepBridge --> GhidraConsoleOutput
    PythonInterp --> GhidraConsoleOutput
    HeadlessMode --> LogFiles
```

Sources: [README.md:65-98]()

## Core Components

### GhidrathonInterpreter

The `GhidrathonInterpreter` class serves as the central component that manages Python execution within Ghidra. It initializes and maintains the Jep (Java Embedded Python) instance, handles Python code evaluation, and manages the bridge between Ghidra's Java environment and the Python interpreter.

### GhidrathonPlugin

The `GhidrathonPlugin` class integrates with Ghidra's plugin architecture to provide the interactive Python console interface. It manages the console window, handles user input through `GhidrathonConsoleInputThread`, and coordinates with the UI framework.

### GhidrathonScript

The `GhidrathonScript` class extends Ghidra's scripting framework to support Python 3 scripts. It provides the execution context for `.py` files run through the Script Manager and headless mode, ensuring proper initialization of the Python environment and access to Ghidra APIs.

### Jep Bridge Layer

The bridge layer consists of several Python modules that facilitate seamless integration:
- `jepwrappers.py`: Provides thread-safe state management and dynamic API wrapping
- `jepeval.py`: Handles Python statement evaluation and execution
- `jeprunscript.py`: Manages Python script file execution

Sources: [README.md:112-116]()

## Python-Java Integration

Ghidrathon makes Ghidra's Java APIs available to Python code through several mechanisms:

### Built-in Function Access

Python scripts can access `GhidraScript` state variables and `FlatProgramAPI` methods as built-in functions. Key variables include:
- `currentProgram()`: Access to the current program being analyzed
- `state()`: Access to the current script state
- `monitor()`: Access to the task monitor for progress tracking

### API Method Exposure

Methods from `FlatProgramAPI` are exposed directly at the Python `builtins` scope, enabling calls like:
- `findBytes()`: Search for byte patterns
- `getInstructionAt()`: Retrieve instruction at address
- `createFunction()`: Create function definitions

This design ensures that all imported Python modules have access to Ghidra's functionality without requiring explicit imports or initialization.

Sources: [README.md:107-111]()

## Configuration and Environment Management

Ghidrathon uses a multi-stage configuration system:

### Configuration Script

The `ghidrathon_configure.py` script sets up the Python environment by:
- Detecting the Python interpreter and its capabilities
- Creating the `ghidrathon.save` file with environment configuration
- Validating Jep installation and compatibility

### Runtime Configuration

The `GhidrathonConfig` class manages runtime settings through:
- `GhidrathonConfig.xml`: Java excludes and Python module settings
- Environment variable support via `GHIDRATHON_SAVE_PATH`
- Dynamic configuration updates during execution

Sources: [README.md:32-43](), [README.md:55-61]()

## Third-Party Library Support

One of Ghidrathon's key features is seamless integration with Python's ecosystem. The system supports:

### Analysis Libraries
- **capa**: Malware capability analysis
- **unicorn**: CPU emulator framework
- **angr**: Binary analysis platform
- **numpy**: Numerical computing support

### Virtual Environment Support

Ghidrathon works with Python virtual environments, allowing users to create isolated package installations specifically for Ghidra analysis workflows. The configuration process automatically detects and configures the active virtual environment.

Sources: [README.md:100-105](), [README.md:59-61]()

## Technical Considerations

### Jep and JNI Usage

Ghidrathon relies on the Java Native Interface (JNI) through the Jep library to embed Python in the JVM. While the Ghidra developers generally advise against JNI usage due to stability concerns, Ghidrathon mitigates these risks through careful state management and error handling.

### Version Requirements

The system requires specific minimum versions to ensure compatibility:
- **Python**: >= 3.8.0
- **Jep**: == 4.2.0 (exact version requirement)
- **Ghidra**: >= 10.3.2
- **Java**: >= 17.0.0

Sources: [README.md:118-121](), [README.md:21-27]()

---

# Page: Installation and Setup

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

# Page: Prerequisites and Dependencies

# Prerequisites and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [data/python/tests/test_pythonenv.py](data/python/tests/test_pythonenv.py)

</details>



This page details the required software versions and system dependencies needed to install and run Ghidrathon. It covers the specific versions of Java, Python, Ghidra, and the Jep library that must be present before installation can proceed.

For information about the actual installation process using these dependencies, see [Configuration Script](#2.2). For building Ghidrathon from source, see [Building from Source](#2.3).

## Core Requirements

Ghidrathon requires five core software components to function properly. These dependencies form a critical chain where each component must be compatible with the others for the system to operate.

| Tool | Required Version | Source |
|------|-----------------|---------|
| Ghidrathon | `>= 4.0.0` | https://github.com/mandiant/Ghidrathon/releases |
| Python | `>= 3.8.0` | https://www.python.org/downloads |
| Jep | `== 4.2.0` | https://pypi.org/project/jep |
| Ghidra | `>= 10.3.2` | https://github.com/NationalSecurityAgency/ghidra/releases |
| Java | `>= 17.0.0` | https://adoptium.net/temurin/releases |

**Sources:** [README.md:20-27]()

## Dependency Architecture

The following diagram illustrates how these dependencies relate to each other and the critical role each plays in the Ghidrathon system:

```mermaid
graph TD
    subgraph "Host System"
        Java17["Java >= 17.0.0<br/>JDK/JRE"]
        Python38["Python >= 3.8.0<br/>CPython Interpreter"]
    end
    
    subgraph "Application Layer"
        Ghidra1032["Ghidra >= 10.3.2<br/>ghidra_PUBLIC"]
        GhidrathonExt["Ghidrathon >= 4.0.0<br/>Extension ZIP"]
    end
    
    subgraph "Bridge Layer"
        Jep420["Jep == 4.2.0<br/>jep-4.2.0.jar"]
        JepPython["jep Python module<br/>pip install jep==4.2.0"]
    end
    
    subgraph "Configuration"
        RequirementsTxt["requirements.txt<br/>jep==4.2.0"]
        ConfigureScript["ghidrathon_configure.py"]
        SaveFile["ghidrathon.save"]
    end
    
    %% Runtime dependencies
    Ghidra1032 --> Java17
    GhidrathonExt --> Ghidra1032
    GhidrathonExt --> Jep420
    Jep420 --> Java17
    JepPython --> Python38
    
    %% Installation dependencies  
    RequirementsTxt --> JepPython
    ConfigureScript --> Python38
    ConfigureScript --> SaveFile
    SaveFile --> GhidrathonExt
    
    %% Bridge connection
    Jep420 -.-> JepPython
```

**Sources:** [README.md:20-27](), [util/requirements.txt](), [util/ghidrathon_configure.py]()

## Version Compatibility Matrix

Ghidrathon is tested against multiple combinations of Python, Java, and Ghidra versions to ensure broad compatibility. The CI/CD pipeline validates these specific combinations:

### Tested Configurations

| Component | Tested Versions | Status |
|-----------|----------------|---------|
| **Python** | 3.8, 3.12 | ✅ Fully Tested |
| **Java** | 17 (Temurin) | ✅ Fully Tested |
| **Ghidra** | 10.3.2, 11.0 | ✅ Fully Tested |
| **Jep** | 4.2.0 | ✅ Fixed Version |
| **Gradle** | 7.3 | ✅ Build System |

### Platform Support Matrix

```mermaid
graph TB
    subgraph "Operating Systems"
        Ubuntu["ubuntu-latest<br/>Linux x86_64"]
        Windows["windows-latest<br/>Windows x64"]  
        MacOS["macos-latest<br/>macOS x64"]
    end
    
    subgraph "Python Versions"
        Py38["Python 3.8"]
        Py312["Python 3.12"]
    end
    
    subgraph "Ghidra Versions"
        G1032["Ghidra 10.3.2<br/>ghidra_10.3.2_PUBLIC_20230711.zip"]
        G110["Ghidra 11.0<br/>ghidra_11.0_PUBLIC_20231222.zip"]
    end
    
    subgraph "Test Matrix"
        TestCombination["36 Test Combinations<br/>(3 OS × 2 Python × 2 Ghidra × 3 Platforms)"]
    end
    
    Ubuntu --> TestCombination
    Windows --> TestCombination
    MacOS --> TestCombination
    
    Py38 --> TestCombination
    Py312 --> TestCombination
    
    G1032 --> TestCombination
    G110 --> TestCombination
```

**Sources:** [.github/workflows/tests.yml:40-56]()

## Critical Dependencies

### Jep Library Requirement

Jep (Java Embedded Python) version `4.2.0` is the most critical dependency as it provides the JNI bridge between Java and Python. This version is **fixed** and cannot be substituted:

- **JAR File**: `jep-4.2.0.jar` must be present in the `lib/` directory
- **Python Module**: `jep==4.2.0` must be installed via pip
- **Native Libraries**: Platform-specific shared libraries are included with the pip installation

The Jep library enables:
- Embedding Python interpreter in the JVM
- Bidirectional object passing between Java and Python
- Access to Python modules from Java code
- Execution of Python code within Ghidra's Java process

**Sources:** [.github/workflows/tests.yml:47](), [.github/workflows/tests.yml:86](), [.github/workflows/tests.yml:95]()

### Java Version Requirements

Java 17 or higher is required due to Ghidra's own Java requirements. The CI system specifically tests with Eclipse Temurin 17:

- **Distribution**: Eclipse Temurin (recommended)
- **Version**: 17 or higher
- **Environment**: The `JAVA_HOME` environment variable may need to be set during configuration

**Sources:** [.github/workflows/tests.yml:62-64](), [README.md:42]()

### Python Version Support

Python 3.8 is the minimum supported version, with testing extending to Python 3.12:

- **Minimum**: Python 3.8.0
- **Tested**: Python 3.8, 3.12  
- **Interpreter**: CPython (the standard Python implementation)
- **Virtual Environments**: Fully supported for isolation

**Sources:** [.github/workflows/tests.yml:69-72](), [README.md:24]()

## Environment Variables

Several environment variables affect dependency configuration:

| Variable | Purpose | Example |
|----------|---------|---------|
| `JAVA_HOME` | JDK installation path | `/usr/lib/jvm/java-17-openjdk` |
| `GHIDRATHON_SAVE_PATH` | Custom save file location | `/tmp/` or `C:\Temp\` |

**Sources:** [README.md:37-42](), [.github/workflows/tests.yml:123-127]()

## Dependency Validation

The configuration script `ghidrathon_configure.py` performs validation of these dependencies during setup. The CI/CD system validates the complete dependency chain across multiple platform combinations to ensure compatibility.

**Sources:** [README.md:32-36](), [.github/workflows/tests.yml:110-133]()

---

# Page: Configuration Script

# Configuration Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/ghidrathon_configure.py](util/ghidrathon_configure.py)

</details>



This document covers the `ghidrathon_configure.py` script, which is used to configure Ghidrathon to work with a specific Python interpreter. The script validates the Python and Jep installation, captures essential Python environment information, and creates a configuration file that Ghidrathon reads at startup.

For information about the actual installation process, see [Building from Source](#2.3). For details about how configuration files are managed at runtime, see [Configuration Management](#3.3).

## Purpose and Functionality

The configuration script serves as a bridge between the user's Python environment and Ghidrathon's runtime requirements. It ensures that Ghidrathon can locate and use the correct Python interpreter with the required Jep library version.

### Configuration Process Flow

```mermaid
flowchart TD
    Start["python ghidrathon_configure.py <ghidra_path>"] --> ValidateJep["Validate Jep Installation"]
    ValidateJep --> CheckJepVersion["Check Jep Version 4.2.0"]
    CheckJepVersion --> ValidateGhidra["Validate Ghidra Directory"]
    ValidateGhidra --> CapturePython["Capture Python Environment"]
    CapturePython --> CheckSavePath["Check GHIDRATHON_SAVE_PATH"]
    CheckSavePath --> WriteSaveFile["Write ghidrathon.save"]
    WriteSaveFile --> Success["Configuration Complete"]
    
    ValidateJep --> JepError["Error: Jep not installed"]
    CheckJepVersion --> VersionError["Error: Wrong Jep version"]
    ValidateGhidra --> GhidraError["Error: Invalid Ghidra path"]
    CapturePython --> PythonError["Error: Invalid Python environment"]
    CheckSavePath --> PathError["Error: Invalid save path"]
    WriteSaveFile --> WriteError["Error: Cannot write file"]
```

**Configuration Process Flow**
This diagram shows the validation and configuration steps performed by the script.

Sources: [util/ghidrathon_configure.py:35-156]()

### File System Interactions

```mermaid
flowchart LR
    subgraph "Input Validation"
        JepModule["jep module"]
        JepVersionFile["jep/version.py"]
        GhidraDir["<ghidra_install>/"]
        PythonExec["sys.executable"]
        PythonHome["sys.base_prefix"]
    end
    
    subgraph "Configuration Script"
        ConfigScript["ghidrathon_configure.py"]
    end
    
    subgraph "Output Generation"
        EnvVar["GHIDRATHON_SAVE_PATH"]
        DefaultPath["<ghidra_install>/ghidrathon.save"]
        CustomPath["<custom_path>/ghidrathon.save"]
        SaveFile["ghidrathon.save JSON"]
    end
    
    JepModule --> ConfigScript
    JepVersionFile --> ConfigScript
    GhidraDir --> ConfigScript
    PythonExec --> ConfigScript
    PythonHome --> ConfigScript
    
    ConfigScript --> SaveFile
    EnvVar --> CustomPath
    GhidraDir --> DefaultPath
    SaveFile --> DefaultPath
    SaveFile --> CustomPath
```

**File System Interactions**
This diagram illustrates the files and directories the configuration script reads from and writes to.

Sources: [util/ghidrathon_configure.py:40-130]()

## Script Usage

The configuration script requires one mandatory argument and supports optional debug output:

```bash
python ghidrathon_configure.py /path/to/ghidra/installation
```

### Command Line Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `ghidrathon_install_directory` | Path | Yes | Absolute path to Ghidra installation directory |
| `--debug` or `-d` | Flag | No | Enable debug logging output |

Sources: [util/ghidrathon_configure.py:161-172]()

## Validation Steps

The script performs several critical validation steps before generating the configuration file:

### Jep Library Validation

The script first verifies that the Jep library is properly installed and is the supported version:

- Checks if `jep` module can be imported using `importlib.util.find_spec("jep")`
- Locates the `jep/version.py` file to verify version information
- Ensures the version matches `SUPPORTED_JEP_VERSION = "4.2.0"`

Sources: [util/ghidrathon_configure.py:18,40-62]()

### Python Environment Validation

The script captures and validates key Python environment information:

- **Python Executable**: Validates `sys.executable` points to a valid file
- **Python Home**: Validates `sys.base_prefix` points to a valid directory

Sources: [util/ghidrathon_configure.py:74-94]()

### Ghidra Installation Validation

The script ensures the provided Ghidra installation directory exists and is accessible.

Sources: [util/ghidrathon_configure.py:64-70]()

## Configuration File Generation

### Save File Location

The script determines where to write the `ghidrathon.save` file based on the following priority:

1. **Custom Path**: If `GHIDRATHON_SAVE_PATH` environment variable is set, use that directory
2. **Default Path**: Use the Ghidra installation directory

Sources: [util/ghidrathon_configure.py:97-124]()

### Configuration Data Structure

The generated `ghidrathon.save` file contains JSON data with the following structure:

```json
{
    "executable": "/path/to/python/executable",
    "home": "/path/to/python/home"
}
```

The keys are defined by constants:
- `PYTHON_EXECUTABLE_FILE_KEY = "executable"`
- `PYTHON_HOME_DIR_KEY = "home"`

Sources: [util/ghidrathon_configure.py:19-20,72-96]()

## Debug Output

When run with the `--debug` flag, the script provides detailed information about the Python environment being configured:

- Python version information
- Values of key `sys` module attributes:
  - `sys.executable`
  - `sys._base_executable` 
  - `sys.prefix`
  - `sys.base_prefix`
  - `sys.exec_prefix`
  - `sys.base_exec_prefix`

Sources: [util/ghidrathon_configure.py:132-149]()

## Error Handling

The script implements comprehensive error handling for common configuration issues:

| Error Condition | Exit Code | Description |
|-----------------|-----------|-------------|
| Jep not installed | -1 | The `jep` module cannot be imported |
| Wrong Jep version | -1 | Jep version is not 4.2.0 |
| Invalid Ghidra path | -1 | Ghidra installation directory doesn't exist |
| Invalid Python environment | -1 | Python executable or home directory is invalid |
| Invalid save path | -1 | Custom save path from environment variable is invalid |
| File write failure | -1 | Cannot write configuration file |

Sources: [util/ghidrathon_configure.py:42-149]()

## Environment Variables

### GHIDRATHON_SAVE_PATH

This optional environment variable allows users to specify a custom location for the `ghidrathon.save` configuration file. If not set, the file is written to the Ghidra installation directory.

**Usage Example:**
```bash
export GHIDRATHON_SAVE_PATH=/home/user/.ghidrathon
python ghidrathon_configure.py /opt/ghidra
```

Sources: [util/ghidrathon_configure.py:21,97-124]()

## Integration with Ghidrathon Runtime

The configuration file generated by this script is consumed by Ghidrathon's runtime components during initialization. The `GhidrathonInterpreter` reads this file to determine which Python interpreter to use and how to initialize the Jep bridge.

For details on how this configuration is used at runtime, see [GhidrathonInterpreter](#3.1) and [Configuration Management](#3.3).

Sources: [util/ghidrathon_configure.py:152-154]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.gradle](build.gradle)

</details>



This document covers the process of building the Ghidrathon extension from source code using Gradle. This is intended for developers who need to modify Ghidrathon or build custom versions. For standard installation using pre-built releases, see [Prerequisites and Dependencies](#2.1) and [Configuration Script](#2.2).

## Build System Overview

Ghidrathon uses Gradle as its build system to create a Ghidra extension package. The build process leverages Ghidra's built-in extension build framework and requires a local Ghidra installation to compile against.

### Build Dependencies and Environment

The build system requires specific components to be available in the build environment:

| Component | Version | Purpose |
|-----------|---------|---------|
| Java JDK | >= 17 | Compilation and runtime environment |
| Gradle | 7.3 | Build automation tool |
| Ghidra | >= 10.3.2 | Extension compilation target |
| Jep JAR | 4.2.0 | Java-Python bridge library |

```mermaid
flowchart TD
    BuildEnv["Build Environment"]
    JavaJDK["Java JDK 17+"]
    GradleTool["Gradle 7.3"]
    GhidraInstall["Ghidra Installation"]
    JepJar["jep-4.2.0.jar"]
    
    BuildEnv --> JavaJDK
    BuildEnv --> GradleTool
    BuildEnv --> GhidraInstall
    BuildEnv --> JepJar
    
    GradleBuild["gradle build"]
    ExtensionZip["Ghidrathon Extension ZIP"]
    
    JavaJDK --> GradleBuild
    GradleTool --> GradleBuild
    GhidraInstall --> GradleBuild
    JepJar --> GradleBuild
    GradleBuild --> ExtensionZip
```

Sources: [build.gradle:11-23](), [.github/workflows/build.yml:20-28]()

## Gradle Build Configuration

The build configuration is defined in `build.gradle` and follows Ghidra's standard extension build pattern. The build script requires the `GHIDRA_INSTALL_DIR` to be specified either as an environment variable or Gradle project property.

### GHIDRA_INSTALL_DIR Configuration

The build system uses two methods to locate the Ghidra installation:

```mermaid
flowchart LR
    GradleProperty["Gradle Property<br/>-PGHIDRA_INSTALL_DIR"]
    EnvVariable["Environment Variable<br/>GHIDRA_INSTALL_DIR"]
    BuildScript["build.gradle"]
    GhidraPath["ghidraInstallDir"]
    BuildExtension["buildExtension.gradle"]
    
    GradleProperty --> BuildScript
    EnvVariable --> BuildScript
    BuildScript --> GhidraPath
    GhidraPath --> BuildExtension
```

The build script checks for the Ghidra installation directory in this order:
1. Gradle project property: `gradle -PGHIDRA_INSTALL_DIR=/path/to/ghidra`
2. Environment variable: `export GHIDRA_INSTALL_DIR=/path/to/ghidra`

Sources: [build.gradle:28-33](), [build.gradle:37-42]()

### Build Extension Integration

Ghidrathon leverages Ghidra's built-in extension build system by applying the `buildExtension.gradle` script from the Ghidra installation. This integration provides:

- Automatic classpath configuration
- Extension packaging standards
- Ghidra API compatibility validation
- Standard directory structure enforcement

Sources: [build.gradle:38]()

## Build Process

### Local Development Build

To build Ghidrathon locally for development:

1. **Set Ghidra installation path:**
   ```bash
   export GHIDRA_INSTALL_DIR=/path/to/ghidra/installation
   ```

2. **Ensure Jep JAR is available:**
   The build expects `jep-4.2.0.jar` to be present in the `lib/` directory.

3. **Execute Gradle build:**
   ```bash
   gradle
   ```

The build output will be generated in the `dist/` directory as a ZIP file containing the extension.

Sources: [build.gradle:14-19]()

### Automated CI/CD Build Process

The automated build process in GitHub Actions demonstrates the complete build workflow:

```mermaid
flowchart TD
    Checkout["Checkout Repository"]
    SetupJava["Setup Java 17"]
    SetupGradle["Setup Gradle 7.3"]
    CreateTemp["Create temp folder"]
    DownloadGhidra["Download Ghidra Release"]
    DownloadJep["Download Jep JAR"]
    RunBuild["Execute Gradle Build"]
    PackageRelease["Package Release ZIP"]
    
    Checkout --> SetupJava
    SetupJava --> SetupGradle
    SetupGradle --> CreateTemp
    CreateTemp --> DownloadGhidra
    DownloadGhidra --> DownloadJep
    DownloadJep --> RunBuild
    RunBuild --> PackageRelease
    
    GhidraURL["ghidra_11.0_PUBLIC_20231222.zip"]
    JepURL["jep-4.2.0.jar"]
    BuildCommand["gradle -PGHIDRA_INSTALL_DIR=../tmp/ghidra/ghidra_PUBLIC"]
    
    DownloadGhidra -.-> GhidraURL
    DownloadJep -.-> JepURL
    RunBuild -.-> BuildCommand
```

The CI build process includes these key steps:

1. **Environment Setup:** Java 17 and Gradle 7.3 installation
2. **Dependency Download:** Ghidra release and Jep JAR retrieval  
3. **Build Execution:** Gradle build with specified Ghidra directory
4. **Release Packaging:** Distribution ZIP creation with utilities

Sources: [.github/workflows/build.yml:18-46]()

### Build Output Structure

The build process generates a distributable extension package containing:

- Compiled Ghidrathon extension JAR
- Extension metadata and configuration
- Python utility scripts from `util/` directory
- Required dependencies and documentation

The final output is packaged as `Ghidrathon-<version>.zip` ready for installation in Ghidra.

Sources: [.github/workflows/build.yml:42-46]()

## Build Troubleshooting

### Common Build Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| `GHIDRA_INSTALL_DIR is not defined!` | Missing Ghidra path configuration | Set environment variable or Gradle property |
| Gradle version mismatch | Incompatible Gradle version | Check `application.gradle.version` in Ghidra installation |
| Missing Jep JAR | `jep-4.2.0.jar` not in `lib/` directory | Download Jep JAR to correct location |
| Java compilation errors | Wrong Java version | Ensure Java 17+ is installed and active |

The build script provides clear error messages when the Ghidra installation directory is not properly configured, requiring either the environment variable or Gradle property to be set.

Sources: [build.gradle:40-42](), [build.gradle:22-23]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrathon/GhidrathonPlugin.java](src/main/java/ghidrathon/GhidrathonPlugin.java)
- [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java](src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java)

</details>



This document describes the high-level architecture of Ghidrathon, focusing on how its core components interact to provide Python 3 integration within Ghidra. It covers the primary classes, initialization flows, and runtime relationships that enable Python script execution via the Jep bridge. For detailed information about specific components, see [GhidrathonInterpreter](#3.1), [Plugin System Integration](#3.2), and [Configuration Management](#3.3).

## System Overview

Ghidrathon's architecture centers around bridging Java and Python environments through a carefully orchestrated set of components. The system operates as a Ghidra plugin that manages Python interpreter instances, handles configuration, and provides seamless access to Ghidra's APIs from Python code.

```mermaid
graph TB
    subgraph "Ghidra Framework"
        PluginTool["PluginTool"]
        InterpreterPanelService["InterpreterPanelService"]
        InterpreterConsole["InterpreterConsole"]
    end
    
    subgraph "Ghidrathon Core"
        GhidrathonPlugin["GhidrathonPlugin"]
        GhidrathonInterpreter["GhidrathonInterpreter"]
        GhidrathonConfig["GhidrathonConfig"]
        GhidrathonScript["GhidrathonScript"]
    end
    
    subgraph "Jep Bridge Layer"
        MainInterpreter["jep.MainInterpreter"]
        SharedInterpreter["jep.SharedInterpreter"]
        JepConfig["jep.JepConfig"]
    end
    
    subgraph "Python Environment"
        PythonInterpreter["Python 3 Interpreter"]
        jepwrappers["jepwrappers.py"]
        jepeval["jepeval.py"]
        jeprunscript["jeprunscript.py"]
    end
    
    PluginTool --> GhidrathonPlugin
    InterpreterPanelService --> InterpreterConsole
    InterpreterConsole --> GhidrathonPlugin
    
    GhidrathonPlugin --> GhidrathonInterpreter
    GhidrathonPlugin --> GhidrathonScript
    GhidrathonInterpreter --> GhidrathonConfig
    
    GhidrathonInterpreter --> JepConfig
    GhidrathonInterpreter --> MainInterpreter
    GhidrathonInterpreter --> SharedInterpreter
    
    SharedInterpreter --> PythonInterpreter
    PythonInterpreter --> jepwrappers
    PythonInterpreter --> jepeval
    PythonInterpreter --> jeprunscript
```

**Core Component Relationships**

Sources: [src/main/java/ghidrathon/GhidrathonPlugin.java:1-180](), [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:1-717]()

## Primary Components

The architecture consists of four primary layers that work together to enable Python integration:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Plugin Layer** | Integrates with Ghidra's plugin system | `GhidrathonPlugin`, `GhidrathonConsoleInputThread` |
| **Interpreter Layer** | Manages Python execution and state | `GhidrathonInterpreter`, `GhidrathonScript` |
| **Bridge Layer** | Handles Java-Python interoperability | `jep.MainInterpreter`, `jep.SharedInterpreter`, `jep.JepConfig` |
| **Python Layer** | Provides Python-side utilities and wrappers | `jepwrappers.py`, `jepeval.py`, `jeprunscript.py` |

### Plugin Layer

The `GhidrathonPlugin` class serves as the main entry point, implementing the `InterpreterConnection` interface to integrate with Ghidra's interpreter panel system. It manages the interactive console and coordinates with the underlying interpreter.

```mermaid
graph LR
    GhidrathonPlugin["GhidrathonPlugin"]
    InterpreterConsole["InterpreterConsole"]
    GhidrathonConsoleInputThread["GhidrathonConsoleInputThread"]
    PythonInteractiveTaskMonitor["PythonInteractiveTaskMonitor"]
    GhidrathonScript["GhidrathonScript"]
    
    GhidrathonPlugin --> InterpreterConsole
    GhidrathonPlugin --> GhidrathonConsoleInputThread
    GhidrathonPlugin --> PythonInteractiveTaskMonitor
    GhidrathonPlugin --> GhidrathonScript
    
    GhidrathonConsoleInputThread --> GhidrathonPlugin
```

**Plugin Component Details**

Sources: [src/main/java/ghidrathon/GhidrathonPlugin.java:46-179]()

### Interpreter Layer

The `GhidrathonInterpreter` class is the core component responsible for configuring and managing Jep instances. It handles the complex initialization sequence required to establish the Python-Java bridge and manages the lifecycle of Python interpreter instances.

Sources: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:35-717]()

## Initialization Flow

The system follows a carefully orchestrated initialization sequence to establish the Python-Java bridge. This process involves multiple static initialization flags to ensure components are configured exactly once across all interpreter instances.

```mermaid
sequenceDiagram
    participant Plugin as "GhidrathonPlugin"
    participant Interpreter as "GhidrathonInterpreter"
    participant MainInt as "jep.MainInterpreter"
    participant JepConfig as "jep.JepConfig"
    participant SharedInt as "jep.SharedInterpreter"
    participant Python as "Python Environment"
    
    Plugin->>Interpreter: get(config)
    
    alt jepMainInterpreterInitialized == false
        Interpreter->>Interpreter: configureJepMainInterpreter()
        Interpreter->>MainInt: setJepLibraryPath()
        Interpreter->>MainInt: setInitParams(PyConfig)
        Note over Interpreter: jepMainInterpreterInitialized = true
    end
    
    alt jepConfigInitialized == false
        Interpreter->>JepConfig: setClassLoader()
        Interpreter->>JepConfig: setClassEnquirer()
        Interpreter->>JepConfig: addIncludePaths()
        Interpreter->>SharedInt: setConfig(jepConfig)
        Note over Interpreter: jepConfigInitialized = true
    end
    
    Interpreter->>SharedInt: new SharedInterpreter()
    
    alt jepPythonSysModuleInitialized == false
        Interpreter->>Python: configure sys.executable
        Interpreter->>Python: import site; site.main()
        Interpreter->>Python: extend sys.path
        Note over Interpreter: jepPythonSysModuleInitialized = true
    end
    
    Interpreter->>Python: import jepwrappers
    Interpreter->>Python: jepwrappers.init_state()
    Interpreter->>Python: import jepeval, jeprunscript
```

**Initialization Sequence Details**

The initialization process uses three `AtomicBoolean` flags to ensure thread-safe, one-time configuration:

- `jepMainInterpreterInitialized`: Controls configuration of `jep.MainInterpreter`
- `jepConfigInitialized`: Controls configuration of `jep.JepConfig` 
- `jepPythonSysModuleInitialized`: Controls Python `sys` module setup

Sources: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:56-144]()

## Configuration System

Ghidrathon uses a two-tier configuration system combining file-based settings with runtime configuration objects.

### Configuration File Structure

| File | Purpose | Contents |
|------|---------|----------|
| `ghidrathon.save` | Python environment paths | JSON with `executable` and `home` fields |
| `GhidrathonConfig.xml` | Runtime configuration | Java excludes, Python modules, I/O settings |

### Configuration Loading Process

```mermaid
graph TD
    EnvVar["GHIDRATHON_SAVE_PATH"]
    DefaultPath["Application.getApplicationRootDirectory()"]
    SaveFile["ghidrathon.save"]
    GhidrathonSave["GhidrathonSave JSON"]
    Validation["Path Validation"]
    
    EnvVar -->|if set| SaveFile
    DefaultPath -->|if not set| SaveFile
    SaveFile --> GhidrathonSave
    GhidrathonSave --> Validation
    
    Validation --> PythonHome["pythonHomeDir"]
    Validation --> PythonExec["pythonExecutableFile"]
    Validation --> JepPackage["jepPythonPackageDir"]
    Validation --> JepNative["jepNativeFile"]
```

**Configuration Validation Steps**

The system performs extensive validation during initialization:

1. **Save File Validation**: Checks existence and JSON parsing of `ghidrathon.save`
2. **Python Path Validation**: Verifies Python home directory and executable
3. **Jep Package Validation**: Locates and validates Jep Python package
4. **Native Library Validation**: Finds and loads Jep native library
5. **Version Validation**: Ensures Jep version matches `SUPPORTED_JEP_VERSION` (4.2.0)

Sources: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:195-397]()

## Runtime Architecture

During runtime, the system maintains separate execution contexts for different types of Python code execution while ensuring thread safety and proper state management.

```mermaid
graph TB
    subgraph "Execution Contexts"
        InteractiveExec["Interactive Execution<br/>GhidrathonPlugin.eval()"]
        ScriptExec["Script Execution<br/>GhidrathonScript.run()"]
        HeadlessExec["Headless Execution<br/>Command Line"]
    end
    
    subgraph "Interpreter Management"
        InterpreterGet["GhidrathonInterpreter.get()"]
        ThreadCheck["Thread Affinity Check"]
        StateManagement["jepwrappers State Management"]
    end
    
    subgraph "Python Execution Layer"
        jepeval["jepeval(statement)"]
        jep_runscript["jep_runscript(filepath)"]
        jepwrappers["jepwrappers.set_script()"]
    end
    
    InteractiveExec --> InterpreterGet
    ScriptExec --> InterpreterGet
    HeadlessExec --> InterpreterGet
    
    InterpreterGet --> ThreadCheck
    ThreadCheck --> StateManagement
    
    StateManagement --> jepwrappers
    StateManagement --> jepeval
    StateManagement --> jep_runscript
    
    jepeval --> PythonCode["Python Statement Execution"]
    jep_runscript --> PythonScript["Python Script Execution"]
```

**Runtime Execution Flow**

Each execution context follows a similar pattern:

1. **Context Setup**: Configure appropriate `GhidrathonScript` instance
2. **State Injection**: Use `jepwrappers.set_script()` to provide Ghidra context  
3. **Path Extension**: Call `extendPythonSysPath()` to include script directories
4. **Execution**: Invoke appropriate Python function (`jepeval` or `jep_runscript`)
5. **State Cleanup**: Handled automatically by Python wrapper functions

Sources: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:599-687]()

## Thread Safety and State Management

Ghidrathon implements thread safety through a combination of Java-side synchronization and Python-side state management. Each `GhidrathonInterpreter` instance is bound to a specific thread and cannot be used across thread boundaries.

### Thread Affinity Model

- **One Interpreter Per Thread**: Each `jep.SharedInterpreter` instance is thread-bound
- **Static Configuration**: Global configuration (JepConfig, MainInterpreter) set once
- **Instance State**: Per-interpreter state managed through Python wrappers

### State Management Components

| Component | Responsibility |
|-----------|----------------|
| `jepwrappers.init_state()` | Initialize thread-local state containers |
| `jepwrappers.set_script()` | Inject current `GhidrathonScript` context |
| `jepwrappers.remove_state()` | Clean up thread-local state on disposal |
| `jepwrappers.set_streams()` | Configure output streams for current thread |

Sources: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:553-569](), [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:137-143]()

---

# Page: GhidrathonInterpreter

# GhidrathonInterpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java](src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java)

</details>



This document covers the `GhidrathonInterpreter` class, which serves as the core component that manages Python code execution within Ghidra through the Jep (Java Embedded Python) library. The interpreter handles the complex initialization, configuration, and runtime management required to seamlessly bridge Java and Python environments.

For information about the broader plugin architecture integration, see [Plugin System Integration](#3.2). For details about configuration file management, see [Configuration Management](#3.3). For Python script execution workflows, see [Python Script Execution](#4.2).

## Purpose and Architecture

The `GhidrathonInterpreter` class acts as the primary interface between Ghidra's Java environment and embedded Python interpreters. It manages Jep `SharedInterpreter` instances, handles complex initialization sequences, and provides thread-safe access to Python execution capabilities.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Ghidra Java Environment"
        GhidraScript["GhidraScript"]
        GhidrathonConfig["GhidrathonConfig"]
        GhidrathonScript["GhidrathonScript"]
    end
    
    subgraph "GhidrathonInterpreter Core"
        Interpreter["GhidrathonInterpreter"]
        JepInstance["jep.SharedInterpreter"]
        JepConfig["jep.JepConfig"]
        MainInterpreter["jep.MainInterpreter"]
    end
    
    subgraph "Configuration Sources"
        SaveFile["ghidrathon.save"]
        EnvVar["GHIDRATHON_SAVE_PATH"]
        PythonHome["Python Installation"]
    end
    
    subgraph "Python Environment"
        JepWrappers["jepwrappers.py"]
        JepEval["jepeval.py"]
        JepRunScript["jeprunscript.py"]
        PythonSys["Python sys module"]
    end
    
    subgraph "Class Enquirer System"
        ClassEnquirer["GhidrathonClassEnquirer"]
        JavaExcludes["Java Exclude Libraries"]
    end
    
    GhidrathonConfig --> Interpreter
    GhidrathonScript --> Interpreter
    Interpreter --> JepInstance
    Interpreter --> JepConfig
    Interpreter --> MainInterpreter
    
    SaveFile --> Interpreter
    EnvVar --> SaveFile
    PythonHome --> Interpreter
    
    JepInstance --> JepWrappers
    JepInstance --> JepEval
    JepInstance --> JepRunScript
    JepInstance --> PythonSys
    
    JepConfig --> ClassEnquirer
    ClassEnquirer --> JavaExcludes
    
    GhidraScript --> Interpreter
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:35-717]()

### Singleton Pattern and Static State Management

The interpreter uses a sophisticated static state management approach to ensure proper initialization across multiple instances:

```mermaid
graph LR
    subgraph "Static State Variables"
        JepConfigInit["jepConfigInitialized<br/>AtomicBoolean"]
        MainInterpInit["jepMainInterpreterInitialized<br/>AtomicBoolean"] 
        SysModInit["jepPythonSysModuleInitialized<br/>AtomicBoolean"]
    end
    
    subgraph "Shared Resources"
        JepConfigStatic["static jepConfig<br/>JepConfig"]
        ClassEnquirerStatic["static ghidrathonClassEnquirer<br/>GhidrathonClassEnquirer"]
        PythonPaths["static File variables<br/>jepPythonPackageDir<br/>pythonExecutableFile<br/>pythonHomeDir"]
    end
    
    subgraph "Instance Creation Flow"
        NewInstance["new GhidrathonInterpreter()"]
        CheckFlags["Check AtomicBoolean flags"]
        InitPhases["Initialize if not done"]
        CreateJep["new jep.SharedInterpreter()"]
    end
    
    JepConfigInit --> CheckFlags
    MainInterpInit --> CheckFlags  
    SysModInit --> CheckFlags
    
    CheckFlags --> InitPhases
    InitPhases --> JepConfigStatic
    InitPhases --> ClassEnquirerStatic
    InitPhases --> PythonPaths
    
    NewInstance --> CheckFlags
    InitPhases --> CreateJep
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:52-63]()

## Initialization Sequence

The interpreter follows a strict multi-phase initialization sequence that must occur in a specific order:

### Phase 1: Configuration File Loading

```mermaid
graph TD
    Start["Constructor Called"] --> EnvCheck["Check GHIDRATHON_SAVE_PATH"]
    EnvCheck --> |"Set"| CustomPath["Use custom path"]
    EnvCheck --> |"Not set"| DefaultPath["Use default path<br/>ApplicationRoot/ghidrathon.save"]
    
    CustomPath --> FileExists["Check file exists"]
    DefaultPath --> FileExists
    
    FileExists --> |"Exists"| ParseJSON["Parse JSON with Gson"]
    FileExists --> |"Missing"| ThrowError["Throw JepException"]
    
    ParseJSON --> ValidateHome["Validate Python home directory"]
    ValidateHome --> ValidateExec["Validate Python executable"]
    ValidateExec --> FindJep["Find Jep package directory"]
    FindJep --> ValidateJep["Validate Jep installation"]
    ValidateJep --> VersionCheck["Check Jep version = 4.2.0"]
    VersionCheck --> LoadNative["Load Jep native library"]
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:195-397]()

### Phase 2: Jep Configuration and Python Environment Setup

```mermaid
graph TD
    MainInterpCheck["jepMainInterpreterInitialized?"] --> |"false"| ConfigMainInterp["configureJepMainInterpreter()"]
    MainInterpCheck --> |"true"| JepConfigCheck["jepConfigInitialized?"]
    
    ConfigMainInterp --> SetMainInterp["jepMainInterpreterInitialized.set(true)"]
    SetMainInterp --> JepConfigCheck
    
    JepConfigCheck --> |"false"| SetJepConfigMethod["setJepConfig()"]
    JepConfigCheck --> |"true"| CreateShared["new jep.SharedInterpreter()"]
    
    SetJepConfigMethod --> SetJepConfigFlag["jepConfigInitialized.set(true)"]
    SetJepConfigFlag --> CreateShared
    
    CreateShared --> SysModCheck["jepPythonSysModuleInitialized?"]
    SysModCheck --> |"false"| ConfigSys["Configure Python sys module"]
    SysModCheck --> |"true"| SetWrappers["setJepWrappers()"]
    
    ConfigSys --> SetSysFlag["jepPythonSysModuleInitialized.set(true)"]
    SetSysFlag --> SetWrappers
    
    SetWrappers --> InitState["jepwrappers.init_state"]
    InitState --> SetStreams["jepwrappers.set_streams"]
    SetStreams --> SetEval["setJepEval()"]
    SetEval --> SetRunScript["setJepRunScript()"]
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:71-144]()

## Core API Methods

The interpreter provides several key methods for Python code execution and state management:

| Method | Purpose | Thread Safety | Parameters |
|--------|---------|---------------|------------|
| `get(GhidrathonConfig)` | Factory method to create new interpreter instances | Thread-safe initialization | Configuration object |
| `eval(String)` | Evaluate Python statements interactively | Must be called from same thread | Python statement string |
| `eval(String, GhidrathonScript)` | Evaluate Python with specific script context | Must be called from same thread | Statement and script context |
| `runScript(ResourceFile)` | Execute complete Python script files | Must be called from same thread | Script file resource |
| `runScript(ResourceFile, GhidraScript)` | Execute script with Ghidra script context | Must be called from same thread | File and script context |
| `set(String, Object)` | Pass Java objects to Python namespace | Must be called from same thread | Variable name and Java object |
| `close()` | Clean up interpreter resources | Must be called from same thread | None |

### Python Evaluation Flow

```mermaid
graph LR
    EvalCall["eval(line)"] --> ExtendPath["extendPythonSysPath()"]
    ExtendPath --> InvokeJep["jep_.invoke('jepeval', line)"]
    InvokeJep --> ReturnBool["Return boolean<br/>(more input needed?)"]
    
    EvalWithScript["eval(line, script)"] --> SetScript["jep_.invoke('jepwrappers.set_script', script)"]
    SetScript --> ExtendPath2["extendPythonSysPath()"]
    ExtendPath2 --> InvokeJep2["jep_.invoke('jepeval', line)"]
    InvokeJep2 --> ReturnBool2["Return boolean"]
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:599-639]()

### Script Execution Flow

```mermaid
graph LR
    RunScript["runScript(file)"] --> ExtendPath["extendPythonSysPath()"]
    ExtendPath --> InvokeRun["jep_.invoke('jep_runscript', filepath)"]
    
    RunScriptWithState["runScript(file, script)"] --> SetScriptState["jep_.invoke('jepwrappers.set_script', script)"]
    SetScriptState --> ExtendPath2["extendPythonSysPath()"]
    ExtendPath2 --> InvokeRun2["jep_.invoke('jep_runscript', filepath)"]
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:648-687]()

## Python Integration Components

The interpreter integrates with several Python-side components to provide seamless execution:

### Python Module Integration

```mermaid
graph TB
    subgraph "Python Modules in data/python/"
        JepWrappers["jepwrappers.py<br/>State management"]
        JepEval["jepeval.py<br/>Statement evaluation"] 
        JepRunScript["jeprunscript.py<br/>Script execution"]
        JepWelcome["jepwelcome.py<br/>Welcome message"]
    end
    
    subgraph "Interpreter Methods"
        SetJepWrappers["setJepWrappers()"]
        SetJepEval["setJepEval()"] 
        SetJepRunScript["setJepRunScript()"]
        PrintWelcome["printWelcome()"]
    end
    
    subgraph "Runtime Invocations"
        InitState["jepwrappers.init_state"]
        SetStreams["jepwrappers.set_streams"]
        EvalFunction["jepeval function"]
        RunScriptFunction["jep_runscript function"]
    end
    
    SetJepWrappers --> JepWrappers
    SetJepEval --> JepEval
    SetJepRunScript --> JepRunScript
    PrintWelcome --> JepWelcome
    
    JepWrappers --> InitState
    JepWrappers --> SetStreams
    JepEval --> EvalFunction
    JepRunScript --> RunScriptFunction
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:486-525](), [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:689-706]()

## Error Handling and Validation

The interpreter implements comprehensive error handling throughout its lifecycle:

### Configuration Validation Chain

```mermaid
graph TD
    SaveFileCheck["ghidrathon.save exists?"] --> |"No"| SaveFileError["JepException:<br/>Please configure Ghidrathon"]
    SaveFileCheck --> |"Yes"| ParseJSON["Parse JSON"]
    
    ParseJSON --> |"Invalid JSON"| JSONError["JepException:<br/>Failed to parse JSON"]
    ParseJSON --> |"Valid"| ValidateFields["home && executable not null?"]
    
    ValidateFields --> |"Null fields"| FieldError["JepException:<br/>JSON not valid"]
    ValidateFields --> |"Valid"| CheckPythonHome["Python home directory exists?"]
    
    CheckPythonHome --> |"No"| HomeError["JepException:<br/>Python home not valid"]
    CheckPythonHome --> |"Yes"| CheckPythonExec["Python executable exists?"]
    
    CheckPythonExec --> |"No"| ExecError["JepException:<br/>Python executable not valid"]  
    CheckPythonExec --> |"Yes"| FindJepPackage["Find Jep package"]
    
    FindJepPackage --> |"Not found"| JepPackageError["JepException:<br/>Could not find Jep Python package"]
    FindJepPackage --> |"Found"| ValidateJepDir["Jep directory valid?"]
    
    ValidateJepDir --> |"No"| JepDirError["JepException:<br/>Jep package path not valid"]
    ValidateJepDir --> |"Yes"| CheckJepNative["Jep native file exists?"]
    
    CheckJepNative --> |"No"| JepNativeError["JepException:<br/>Jep native file not valid"]
    CheckJepNative --> |"Yes"| CheckJepVersion["Jep version = 4.2.0?"]
    
    CheckJepVersion --> |"No"| VersionError["JepException:<br/>Please install Jep version 4.2.0"]
    CheckJepVersion --> |"Yes"| LoadNative["Load Jep native library"]
```

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:214-397]()

## Thread Safety and Resource Management

The interpreter enforces strict thread safety requirements and proper resource cleanup:

- **Thread Affinity**: All Jep operations must occur on the same thread that created the interpreter instance
- **Resource Cleanup**: The `close()` method must be called to avoid issues when creating new instances on the same thread  
- **Static Initialization**: Shared resources are initialized once using `AtomicBoolean` flags to prevent race conditions
- **Exception Propagation**: All `JepException`s are wrapped in `RuntimeException`s for consistent error handling

The interpreter manages both instance-specific resources (like the `Jep` object and I/O streams) and shared static resources (like configuration and class enquirer instances) to balance efficiency with proper encapsulation.

**Sources**: [src/main/java/ghidrathon/interpreter/GhidrathonInterpreter.java:553-717]()

---

# Page: Plugin System Integration

# Plugin System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrathon/GhidrathonPlugin.java](src/main/java/ghidrathon/GhidrathonPlugin.java)

</details>



## Purpose and Scope

This document explains how Ghidrathon integrates with Ghidra's plugin architecture and UI components. It covers the `GhidrathonPlugin` class structure, its service dependencies, console integration, and lifecycle management within Ghidra's plugin framework.

For information about the core interpreter functionality, see [GhidrathonInterpreter](#3.1). For details about configuration management, see [Configuration Management](#3.3). For user interface interactions, see [Interactive Console](#5.1).

## Plugin Architecture Overview

### GhidrathonPlugin Class Structure

```mermaid
graph TB
    subgraph "Ghidra Plugin Framework"
        PluginTool["PluginTool"]
        ProgramPlugin["ProgramPlugin"]
        InterpreterConnection["InterpreterConnection"]
        OptionsChangeListener["OptionsChangeListener"]
    end
    
    subgraph "GhidrathonPlugin Components"
        GhidrathonPlugin["GhidrathonPlugin"]
        console["InterpreterConsole console"]
        inputThread["GhidrathonConsoleInputThread inputThread"]
        interactiveScript["GhidrathonScript interactiveScript"]
        taskMonitor["TaskMonitor interactiveTaskMonitor"]
    end
    
    subgraph "Service Dependencies"
        InterpreterPanelService["InterpreterPanelService"]
        TaskLauncher["TaskLauncher"]
    end
    
    subgraph "UI Components"
        PythonInteractiveTaskMonitor["PythonInteractiveTaskMonitor"]
        ConsoleOutput["Console Output"]
    end
    
    ProgramPlugin --> GhidrathonPlugin
    InterpreterConnection --> GhidrathonPlugin
    OptionsChangeListener --> GhidrathonPlugin
    
    GhidrathonPlugin --> console
    GhidrathonPlugin --> inputThread
    GhidrathonPlugin --> interactiveScript
    GhidrathonPlugin --> taskMonitor
    
    PluginTool --> InterpreterPanelService
    InterpreterPanelService --> console
    TaskLauncher --> GhidrathonPlugin
    
    GhidrathonPlugin --> PythonInteractiveTaskMonitor
    PythonInteractiveTaskMonitor --> ConsoleOutput
```

The `GhidrathonPlugin` class serves as the primary integration point between Ghidrathon and Ghidra's plugin system. It extends `ProgramPlugin` and implements two key interfaces: `InterpreterConnection` for console integration and `OptionsChangeListener` for configuration management.

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:1-179]()

### Plugin Metadata and Registration

The plugin is registered with Ghidra through the `@PluginInfo` annotation:

| Property | Value | Purpose |
|----------|-------|---------|
| `status` | `PluginStatus.STABLE` | Indicates production readiness |
| `packageName` | `CorePluginPackage.NAME` | Groups with core Ghidra plugins |
| `category` | `PluginCategoryNames.COMMON` | Categorizes for UI organization |
| `shortDescription` | "Python 3 Interpreter" | Brief description for plugin list |
| `servicesRequired` | `InterpreterPanelService.class` | Declares service dependency |
| `isSlowInstallation` | `true` | Warns of initialization time |

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:34-43]()

## InterpreterConnection Integration

### Console Service Integration

```mermaid
graph LR
    subgraph "Plugin Initialization"
        init["init()"]
        getTool["getTool()"]
        getService["getService(InterpreterPanelService.class)"]
    end
    
    subgraph "Console Creation"
        createPanel["createInterpreterPanel(this, false)"]
        console["InterpreterConsole console"]
        addCallback["addFirstActivationCallback()"]
    end
    
    subgraph "Interpreter Reset"
        resetInterpreter["resetInterpreter()"]
        TaskLauncher["TaskLauncher.launchModal()"]
        resetBackground["resetInterpreterInBackground()"]
    end
    
    subgraph "Component Initialization"
        GhidrathonScript["new GhidrathonScript()"]
        TaskMonitor["new PythonInteractiveTaskMonitor()"]
        InputThread["new GhidrathonConsoleInputThread()"]
    end
    
    init --> getTool
    getTool --> getService
    getService --> createPanel
    createPanel --> console
    console --> addCallback
    addCallback --> resetInterpreter
    resetInterpreter --> TaskLauncher
    TaskLauncher --> resetBackground
    resetBackground --> GhidrathonScript
    resetBackground --> TaskMonitor
    resetBackground --> InputThread
```

The plugin integrates with Ghidra's interpreter panel system through the `InterpreterPanelService`. During initialization, it creates an `InterpreterConsole` instance and registers a callback for first activation that triggers interpreter reset.

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:81-88](), [src/main/java/ghidrathon/GhidrathonPlugin.java:126-160]()

### InterpreterConnection Interface Implementation

The `GhidrathonPlugin` implements the `InterpreterConnection` interface with the following methods:

| Method | Purpose | Implementation Status |
|--------|---------|----------------------|
| `getTitle()` | Returns console tab title | Returns "Ghidrathon" |
| `getIcon()` | Returns console tab icon | TODO: Not implemented |
| `getCompletions(String cmd)` | Provides code completion | TODO: Returns empty list |
| `toString()` | String representation | Returns plugin name |

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:97-124]()

## Plugin Lifecycle Management

### Initialization Sequence

The plugin follows a specific initialization sequence:

1. **Constructor**: Accepts `PluginTool` and calls superclass constructor
2. **init()**: Creates console through `InterpreterPanelService`
3. **First Activation**: Triggers `resetInterpreter()` via callback
4. **Background Reset**: Initializes core components in separate task

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:56-88]()

### Component Management

```mermaid
graph TD
    subgraph "Plugin State Management"
        constructor["GhidrathonPlugin(PluginTool tool)"]
        init["init()"]
        resetInterpreter["resetInterpreter()"]
        dispose["dispose()"]
    end
    
    subgraph "Component Lifecycle"
        createConsole["Create InterpreterConsole"]
        createScript["Create GhidrathonScript"]
        createInputThread["Create GhidrathonConsoleInputThread"]
        createTaskMonitor["Create PythonInteractiveTaskMonitor"]
    end
    
    subgraph "Cleanup Operations"
        disposeInputThread["inputThread.dispose()"]
        disposeConsole["console.dispose()"]
        nullifyReferences["Set references to null"]
    end
    
    constructor --> init
    init --> createConsole
    createConsole --> resetInterpreter
    resetInterpreter --> createScript
    resetInterpreter --> createInputThread
    resetInterpreter --> createTaskMonitor
    
    dispose --> disposeInputThread
    dispose --> disposeConsole
    dispose --> nullifyReferences
```

The plugin manages the lifecycle of several key components, ensuring proper initialization and cleanup.

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:136-151](), [src/main/java/ghidrathon/GhidrathonPlugin.java:153-160]()

### Task Monitor Integration

The `PythonInteractiveTaskMonitor` inner class extends `TaskMonitorAdapter` to provide console output for Python execution status:

```mermaid
graph LR
    subgraph "Task Monitor Components"
        TaskMonitorAdapter["TaskMonitorAdapter"]
        PythonInteractiveTaskMonitor["PythonInteractiveTaskMonitor"]
        PrintWriter["PrintWriter output"]
    end
    
    subgraph "Output Handling"
        setMessage["setMessage(String message)"]
        consoleOutput["<python-interactive>: message"]
        stdOut["console.getStdOut()"]
    end
    
    TaskMonitorAdapter --> PythonInteractiveTaskMonitor
    PythonInteractiveTaskMonitor --> PrintWriter
    PrintWriter --> setMessage
    setMessage --> consoleOutput
    stdOut --> PrintWriter
```

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:162-178]()

## Console Integration

### Output Stream Management

The plugin provides methods for managing console output streams:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `getConsole()` | Returns console instance | Package-private accessor |
| `flushConsole()` | Flushes output streams | Calls flush on out/err writers |
| `getInteractiveTaskMonitor()` | Returns task monitor | Public accessor for monitoring |
| `getInteractiveScript()` | Returns script instance | Package-private accessor |

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:61-74](), [src/main/java/ghidrathon/GhidrathonPlugin.java:114-118]()

### Service Dependencies

The plugin declares a required dependency on `InterpreterPanelService` which provides:

- Console panel creation and management
- Integration with Ghidra's tabbed interface system
- Standard input/output stream handling
- Console lifecycle management

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:42](), [src/main/java/ghidrathon/Ghidrathon

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:85-86]()

## Version Management

The plugin maintains a static version string accessible through `getVersion()`, currently set to "4.0.0". This provides version information for debugging and compatibility checking.

**Sources:** [src/main/java/ghidrathon/GhidrathonPlugin.java:49](), [src/main/java/ghidrathon/GhidrathonPlugin.java:76-78]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/GhidrathonConfig.xml](data/GhidrathonConfig.xml)
- [data/python/tests/test_cpython.py](data/python/tests/test_cpython.py)
- [src/main/java/ghidrathon/GhidrathonConfig.java](src/main/java/ghidrathon/GhidrathonConfig.java)
- [src/main/java/ghidrathon/GhidrathonUtils.java](src/main/java/ghidrathon/GhidrathonUtils.java)

</details>



This document covers Ghidrathon's configuration management system, which handles the loading and storage of runtime configuration settings that control Python-Java integration behavior. The configuration system manages Python shared modules, Java library exclusions, include paths, and I/O stream redirection.

For information about the initial setup and environment configuration, see [Configuration Script](#2.2). For details about how configuration is used during Python script execution, see [Python-Java Bridge](#4).

## Configuration Architecture

```mermaid
graph TD
    subgraph "Configuration Sources"
        DefaultXML["data/GhidrathonConfig.xml<br/>Default Configuration"]
        UserXML["~/.ghidra/.../GhidrathonConfig.xml<br/>User Configuration"]
    end
    
    subgraph "Configuration Loading"
        GhidrathonUtils["GhidrathonUtils.getDefaultGhidrathonConfig()"]
        SaveState["ghidra.framework.options.SaveState"]
        FileOps["File Copy & Validation"]
    end
    
    subgraph "Configuration Storage"
        GhidrathonConfig["GhidrathonConfig"]
        JavaExcludeLibs["javaExcludeLibs: List<String>"]
        PySharedModules["pySharedModules: List<String>"] 
        PyIncludePaths["pyIncludePaths: List<String>"]
        StdStreams["out/err: PrintWriter"]
    end
    
    subgraph "Runtime Usage"
        GhidrathonInterpreter["GhidrathonInterpreter"]
        JepConfiguration["Jep Configuration"]
        PythonEnvironment["Python Environment Setup"]
    end
    
    DefaultXML --> GhidrathonUtils
    GhidrathonUtils --> FileOps
    FileOps --> UserXML
    UserXML --> SaveState
    SaveState --> GhidrathonConfig
    
    GhidrathonConfig --> JavaExcludeLibs
    GhidrathonConfig --> PySharedModules
    GhidrathonConfig --> PyIncludePaths
    GhidrathonConfig --> StdStreams
    
    GhidrathonConfig --> GhidrathonInterpreter
    GhidrathonInterpreter --> JepConfiguration
    GhidrathonInterpreter --> PythonEnvironment
```

The configuration system follows a two-tier approach where default settings are copied from the extension's data directory to the user's Ghidra settings directory, then loaded into a `GhidrathonConfig` object for runtime use.

Sources: [src/main/java/ghidrathon/GhidrathonUtils.java:36-98](), [src/main/java/ghidrathon/GhidrathonConfig.java:18-85](), [data/GhidrathonConfig.xml:1-6]()

## GhidrathonConfig Class

The `GhidrathonConfig` class serves as the central configuration container, storing all runtime settings needed for Python-Java integration:

| Configuration Type | Purpose | Storage |
|-------------------|---------|---------|
| Java Exclude Libraries | Prevent naming conflicts between Java and Python modules | `javaExcludeLibs: List<String>` |
| Python Shared Modules | Specify CPython modules that require special handling by Jep | `pySharedModules: List<String>` |
| Python Include Paths | Additional paths for Python module imports | `pyIncludePaths: List<String>` |
| Standard Streams | Redirect Python stdout/stderr to Ghidra console | `out/err: PrintWriter` |

The class provides methods for adding configuration items both individually and in batches:

- `addJavaExcludeLib(String name)` / `addJavaExcludeLibs(List<String> names)`
- `addPythonSharedModule(String name)` / `addPythonSharedModules(List<String> names)`
- `addPythonIncludePath(String path)` / `addPythonIncludePaths(List<String> paths)`
- `addStdOut(PrintWriter out)` / `addStdErr(PrintWriter err)`

All getter methods return unmodifiable collections to prevent external modification of the configuration state.

Sources: [src/main/java/ghidrathon/GhidrathonConfig.java:25-85]()

## Configuration Loading Process

```mermaid
sequenceDiagram
    participant Client
    participant GhidrathonUtils
    participant Application
    participant FileSystem
    participant SaveState
    participant GhidrathonConfig
    
    Client->>GhidrathonUtils: getDefaultGhidrathonConfig()
    GhidrathonUtils->>Application: getUserSettingsDirectory()
    GhidrathonUtils->>FileSystem: Check userSettingsPath.isFile()
    
    alt Configuration file missing
        GhidrathonUtils->>Application: getModuleDataFile()
        GhidrathonUtils->>FileSystem: Files.copy(dataPath, userSettingsPath)
        Note over GhidrathonUtils: Copy GhidrathonConfig.xml from data/ to user settings
    end
    
    GhidrathonUtils->>SaveState: new SaveState(userSettingsPath)
    SaveState->>GhidrathonUtils: XML configuration data
    
    GhidrathonUtils->>GhidrathonConfig: new GhidrathonConfig()
    GhidrathonUtils->>GhidrathonConfig: addJavaExcludeLib() for each JAVA_EXCLUDE_LIBS
    GhidrathonUtils->>GhidrathonConfig: addPythonIncludePath() for each PY_INCLUDE_PATHS  
    GhidrathonUtils->>GhidrathonConfig: addPythonSharedModule() for each PY_SHARED_MODULES
    
    GhidrathonUtils->>Client: return populated GhidrathonConfig
```

The configuration loading process in `GhidrathonUtils.getDefaultGhidrathonConfig()` handles both first-time setup and subsequent loads:

1. **Path Resolution**: Uses `Application.getUserSettingsDirectory()` to locate the user's Ghidra settings directory
2. **File Copy**: If `GhidrathonConfig.xml` doesn't exist in user settings, copies it from the extension's `data/` directory using `Files.copy()`
3. **XML Parsing**: Creates a `SaveState` object to parse the XML configuration file
4. **Configuration Population**: Reads string arrays for each configuration type (`JAVA_EXCLUDE_LIBS_KEY`, `PY_INCLUDE_PATHS_KEY`, `PY_SHARED_MODULES_KEY`) and populates the `GhidrathonConfig` object

Error handling includes logging via `Msg.error()` for I/O failures and returning a minimal configuration object to ensure graceful degradation.

Sources: [src/main/java/ghidrathon/GhidrathonUtils.java:36-98](), [src/main/java/ghidrathon/GhidrathonUtils.java:24-30]()

## XML Configuration Format

The default configuration is stored in XML format using Ghidra's `SaveState` serialization:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<GHIDRATHON_CONFIG>
    <ARRAY NAME="JAVA_EXCLUDE_LIBS" TYPE="string">
        <A VALUE="pdb" />
    </ARRAY>
</GHIDRATHON_CONFIG>
```

The XML structure supports three main configuration arrays:

| Array Name | Purpose | Example Values |
|------------|---------|----------------|
| `JAVA_EXCLUDE_LIBS` | Java packages to exclude from Python imports | `"pdb"` (avoids conflict with Python debugger) |
| `PYTHON_SHARED_MODULES` | CPython modules requiring shared handling | `"numpy"`, `"scipy"` |
| `PYTHON_INCLUDE_PATHS` | Additional Python import paths | Custom module directories |

The `SaveState.getStrings()` method extracts string arrays from the XML, with empty arrays as defaults when keys are missing. This approach ensures backward compatibility when new configuration options are added.

Sources: [data/GhidrathonConfig.xml:1-6](), [src/main/java/ghidrathon/GhidrathonUtils.java:78-81](), [src/main/java/ghidrathon/GhidrathonUtils.java:84-87](), [src/main/java/ghidrathon/GhidrathonUtils.java:92-95]()

## Runtime Configuration Usage

The configuration system addresses critical Python-Java integration challenges:

**Java Library Exclusions**: The `javaExcludeLibs` list prevents naming conflicts where Java packages share names with Python modules. For example, excluding `"pdb"` ensures Python's debugger module is used instead of any Java `pdb` package.

**Python Shared Modules**: The `pySharedModules` list identifies CPython extension modules that must be handled specially by Jep to prevent crashes. This is particularly important for scientific computing libraries like NumPy that use native C extensions.

**Include Path Management**: The `pyIncludePaths` list allows extending Python's module search path beyond the standard locations, enabling integration with custom Python environments and third-party packages.

**Stream Redirection**: The `PrintWriter` objects for stdout and stderr enable Python output to appear in Ghidra's console rather than being lost to the Java process's streams.

Sources: [src/main/java/ghidrathon/GhidrathonConfig.java:21-24](), [data/python/tests/test_cpython.py:19-26]()

---

# Page: Python-Java Bridge

# Python-Java Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/jepwrappers.py](data/python/jepwrappers.py)
- [data/python/tests/test_jepbridge.py](data/python/tests/test_jepbridge.py)

</details>



The Python-Java Bridge is the core mechanism that enables seamless interoperation between Python code and Ghidra's Java environment. This bridge allows Python scripts to access Ghidra's APIs, maintain proper state management across threads, and redirect I/O streams appropriately. The bridge relies on the Jep (Java Embedded Python) library and custom wrapper classes to provide transparent access to Java objects and methods from Python code.

For information about the GhidrathonInterpreter that orchestrates this bridge, see [GhidrathonInterpreter](#3.1). For details about how Python scripts are executed within this bridge, see [Python Script Execution](#4.2).

## Architecture Overview

The Python-Java bridge consists of several key components that work together to provide seamless interoperability:

### Bridge Component Architecture

```mermaid
graph TB
    subgraph "Python Environment"
        PythonScript["Python Script"]
        JepWrappersModule["jepwrappers.py"]
        BuiltinsDict["__builtins__ Dictionary"]
    end
    
    subgraph "Bridge Layer"
        JepLibrary["Jep Library v4.2.0"]
        ThreadCache["GhidrathonCachedGhidraState"]
        StreamWrappers["GhidrathonStdoutWrapper<br/>GhidrathonStderrWrapper"]
        APIWrappers["flatprogramapi_wrapper<br/>wrapped_* functions"]
    end
    
    subgraph "Java Environment" 
        GhidraScript["GhidraScript Instance"]
        GhidraState["GhidraState Object"]
        JavaOutputStream["Java OutputStream"]
        GhidraAPIs["Ghidra Flat Program API"]
    end
    
    PythonScript --> BuiltinsDict
    BuiltinsDict --> APIWrappers
    APIWrappers --> ThreadCache
    ThreadCache --> GhidraScript
    
    PythonScript --> StreamWrappers
    StreamWrappers --> JavaOutputStream
    
    JepWrappersModule --> ThreadCache
    JepWrappersModule --> StreamWrappers
    JepWrappersModule --> APIWrappers
    
    JepLibrary --> GhidraScript
    JepLibrary --> GhidraState
    
    APIWrappers --> GhidraAPIs
```

Sources: [data/python/jepwrappers.py:1-345]()

## Thread-Safe State Management

The bridge implements thread-safe state management through a caching system that maintains separate Python execution contexts for each Java thread:

### State Management Flow

```mermaid
graph LR
    subgraph "Thread Context"
        JavaThreadId["get_java_thread_id()"]
        ThreadCache["__builtins__[cache_key]"]
        StateObject["GhidrathonCachedGhidraState"]
    end
    
    subgraph "State Components"
        ScriptRef["script: GhidraScript"]
        StdoutStream["stdout: GhidrathonCachedStream"]
        StderrStream["stderr: GhidrathonCachedStream"]
    end
    
    subgraph "Access Functions"
        GetState["get_state()"]
        GetScript["get_script()"]
        GetStreams["get_stdout()<br/>get_stderr()"]
    end
    
    JavaThreadId --> ThreadCache
    ThreadCache --> StateObject
    StateObject --> ScriptRef
    StateObject --> StdoutStream
    StateObject --> StderrStream
    
    GetState --> StateObject
    GetScript --> ScriptRef
    GetStreams --> StdoutStream
    GetStreams --> StderrStream
```

The `GhidrathonCachedGhidraState` class stores per-thread state information, ensuring that multiple Python execution contexts can run simultaneously without interfering with each other.

Sources: [data/python/jepwrappers.py:25-98]()

## API Wrapping System

The bridge dynamically exposes Ghidra's Java APIs as Python built-in functions through a sophisticated wrapping system:

### Dynamic API Exposure

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `flatprogramapi_wrapper` | Decorator that wraps GhidraScript methods | [data/python/jepwrappers.py:101-105]() |
| `wrap_flatprogramapi_functions()` | Dynamically discovers and wraps all callable GhidraScript attributes | [data/python/jepwrappers.py:275-299]() |
| `wrapped_*` functions | Manually defined wrappers for common Ghidra objects | [data/python/jepwrappers.py:302-341]() |

The system works by:

1. **Dynamic Discovery**: Scanning `ghidra.app.script.GhidraScript` for callable attributes
2. **Wrapper Generation**: Creating Python functions that delegate to the current GhidraScript instance
3. **Built-in Injection**: Adding wrapped functions to Python's `__builtins__` dictionary

### Key Wrapped Objects

The bridge provides direct access to essential Ghidra objects:

```mermaid
graph TD
    subgraph "Python Builtins"
        monitor["monitor()"]
        state["state()"]
        script["script()"]
        currentProgram["currentProgram()"]
        currentAddress["currentAddress()"]
        currentLocation["currentLocation()"]
        currentSelection["currentSelection()"]
        currentHighlight["currentHighlight()"]
    end
    
    subgraph "Java Objects"
        TaskMonitor["TaskMonitor"]
        GhidraState["GhidraState"]
        GhidraScript["GhidraScript"]
        Program["Program"]
        Address["Address"]
        ProgramLocation["ProgramLocation"]
        ProgramSelection["ProgramSelection"]
    end
    
    monitor --> TaskMonitor
    state --> GhidraState
    script --> GhidraScript
    currentProgram --> Program
    currentAddress --> Address
    currentLocation --> ProgramLocation
    currentSelection --> ProgramSelection
    currentHighlight --> ProgramSelection
```

Sources: [data/python/jepwrappers.py:302-341]()

## I/O Stream Redirection

The bridge redirects Python's standard output and error streams to ensure all output appears in Ghidra's console:

### Stream Wrapper Implementation

The `GhidrathonTextIOWrapperBase` abstract class provides the foundation for stream redirection, with concrete implementations:

- `GhidrathonStdoutWrapper`: Redirects `sys.stdout` to Ghidra's output stream
- `GhidrathonStderrWrapper`: Redirects `sys.stderr` to Ghidra's error stream

Both wrappers implement the Python TextIO interface while delegating actual I/O operations to Java output streams retrieved from the current thread's cached state.

Sources: [data/python/jepwrappers.py:108-272]()

## Bridge Validation

The bridge includes comprehensive testing to ensure proper Java-Python interoperability:

### Test Coverage Areas

| Test Category | Purpose | Example Test |
|---------------|---------|--------------|
| Type Instance Verification | Ensures Java objects are properly exposed | `test_type_instance` |
| Ghidra Variable Access | Validates built-in variable accessibility | `test_ghidra_script_variables` |
| Method Invocation | Tests Ghidra script method calls | `test_ghidra_script_methods` |
| Package Exclusions | Verifies Java package filtering | `test_java_excluded_packages` |
| State Consistency | Confirms state object consistency | `test_ghidra_script_state` |

The testing framework uses custom assertion methods like `assertIsJavaObject()` and `assertIsNotJavaObject()` to validate proper object type handling across the Python-Java boundary.

Sources: [data/python/tests/test_jepbridge.py:1-75]()

## Integration Points

The Python-Java bridge integrates with several other Ghidrathon components:

- **GhidrathonInterpreter**: Uses the bridge for all Python code execution (see [GhidrathonInterpreter](#3.1))
- **Jep Wrappers and State Management**: Detailed implementation of the caching and wrapper systems (see [Jep Wrappers and State Management](#4.1))
- **Java Object Interoperability**: Specific mechanisms for Java object handling (see [Java Object Interoperability](#4.3))

The bridge serves as the foundational layer that enables all other Ghidrathon functionality by providing transparent, thread-safe access to Ghidra's Java APIs from Python code.

---

# Page: Jep Wrappers and State Management

# Jep Wrappers and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/jepwrappers.py](data/python/jepwrappers.py)

</details>



This page describes how the `jepwrappers.py` module manages thread-safe state and exposes Ghidra APIs to Python scripts through the Jep bridge. The wrapper system enables seamless interaction between Python code and Ghidra's Java environment by maintaining isolated state per execution thread and dynamically injecting Ghidra APIs as Python built-in functions.

For information about Python script execution mechanics, see [Python Script Execution](#4.2). For details on Java object interoperability, see [Java Object Interoperability](#4.3).

## Thread-Safe State Management Architecture

The core of Ghidrathon's state management relies on a thread-local caching system that maintains separate state for each Java thread executing Python code. This architecture ensures that multiple concurrent Python executions don't interfere with each other.

### State Management System

```mermaid
graph TD
    JavaThread1["java.lang.Thread ID: 1001"] --> Cache["__builtins__['ghidrathon_cache']"]
    JavaThread2["java.lang.Thread ID: 1002"] --> Cache
    JavaThread3["java.lang.Thread ID: 1003"] --> Cache
    
    Cache --> State1["GhidrathonCachedGhidraState (1001)"]
    Cache --> State2["GhidrathonCachedGhidraState (1002)"] 
    Cache --> State3["GhidrathonCachedGhidraState (1003)"]
    
    State1 --> Script1["script: GhidraScript"]
    State1 --> Stdout1["stdout: GhidrathonCachedStream"]
    State1 --> Stderr1["stderr: GhidrathonCachedStream"]
    
    State2 --> Script2["script: GhidraScript"]
    State2 --> Stdout2["stdout: GhidrathonCachedStream"]
    State2 --> Stderr2["stderr: GhidrathonCachedStream"]
    
    State3 --> Script3["script: GhidraScript"]
    State3 --> Stdout3["stdout: GhidrathonCachedStream"]
    State3 --> Stderr3["stderr: GhidrathonCachedStream"]
```

The system uses `get_java_thread_id()` to identify the current Java thread and maintains a dictionary mapping thread IDs to `GhidrathonCachedGhidraState` instances. Each state object contains references to the associated `GhidraScript`, `stdout`, and `stderr` streams.

**Sources:** [data/python/jepwrappers.py:32-50]()

### State Object Structure

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `GhidrathonCachedGhidraState` | Thread-local state container | `script`, `stdout`, `stderr` |
| `GhidrathonCachedStream` | Stream wrapper with close state | `stream`, `closed` |

The `GhidrathonCachedGhidraState` class serves as a container for thread-specific execution context, while `GhidrathonCachedStream` wraps Java streams with additional state tracking.

**Sources:** [data/python/jepwrappers.py:19-30]()

## State Lifecycle Management

The state management system provides explicit lifecycle functions for initializing, accessing, and cleaning up thread-local state.

### State Access Functions

```mermaid
graph LR
    GetCache["get_cache()"] --> GetState["get_state()"]
    GetState --> GetScript["get_script()"]
    GetState --> GetStreams["get_stdout() / get_stderr()"]
    GetScript --> GetScriptState["get_script_state()"]
    
    InitState["init_state()"] --> SetScript["set_script()"]
    InitState --> SetStreams["set_streams()"]
    
    Cleanup["remove_state()"] --> DelCache["del cache[thread_id]"]
```

### Key Functions

| Function | Purpose | Error Handling |
|----------|---------|----------------|
| `init_state()` | Creates new thread-local state | Initializes empty `GhidrathonCachedGhidraState` |
| `get_state()` | Retrieves current thread's state | Raises `RuntimeError` if thread ID not found |
| `set_script(script)` | Associates GhidraScript with thread | Updates `state.script` reference |
| `set_streams(stdout, stderr)` | Sets output streams | Wraps streams in `GhidrathonCachedStream` |
| `remove_state()` | Cleans up thread-local state | Removes thread ID from cache |

**Sources:** [data/python/jepwrappers.py:84-99]()

## API Wrapping System

Ghidrathon automatically exposes Ghidra's FlatProgramAPI methods as Python built-in functions through a dynamic wrapping system.

### FlatProgramAPI Wrapper Implementation

```mermaid
graph TD
    GhidraScript["ghidra.app.script.GhidraScript"] --> Inspect["dir(GhidraScript)"]
    Inspect --> Filter["Filter callable attributes"]
    Filter --> Generate["exec(flatprogramapi_wrapper_stub % attr)"]
    Generate --> Decorator["@flatprogramapi_wrapper"]
    Decorator --> BuiltinsInjection["__builtins__[attr] = wrapper"]
    
    PythonCall["Python: currentProgram()"] --> Wrapper["flatprogramapi_wrapper"]
    Wrapper --> GetScript["get_script()"]
    GetScript --> JavaCall["getattr(script, 'currentProgram')()"]
```

The `wrap_flatprogramapi_functions()` function dynamically generates wrapper functions for all callable attributes of `GhidraScript` that don't start with `__` or `print`. Each wrapper uses the `flatprogramapi_wrapper` decorator to redirect calls to the appropriate method on the current thread's `GhidraScript` instance.

**Sources:** [data/python/jepwrappers.py:275-299]()

### Built-in Function Injection

The system injects several core Ghidra functions directly into Python's `__builtins__`:

| Function | Implementation | Returns |
|----------|----------------|---------|
| `monitor` | `wrapped_monitor()` | `script.getMonitor()` |
| `state` | `wrapped_state()` | `script.getState()` |
| `script` | `wrapped_script()` | Current `GhidraScript` instance |
| `currentProgram` | `wrapped_currentProgram()` | `state.getCurrentProgram()` |
| `currentAddress` | `wrapped_currentAddress()` | `state.getCurrentAddress()` |
| `currentLocation` | `wrapped_currentLocation()` | `state.getCurrentLocation()` |
| `currentSelection` | `wrapped_currentSelection()` | `state.getCurrentSelection()` |
| `currentHighlight` | `wrapped_currentHighlight()` | `state.getCurrentHighlight()` |

**Sources:** [data/python/jepwrappers.py:302-342]()

## Stream Redirection System

Ghidrathon redirects Python's `stdout` and `stderr` to Ghidra's console through custom wrapper classes that implement the Python TextIO interface.

### Stream Wrapper Architecture

```mermaid
graph TD
    PythonCode["Python: print('hello')"] --> SysStdout["sys.stdout"]
    SysStdout --> GhidrathonStdoutWrapper["GhidrathonStdoutWrapper"]
    GhidrathonStdoutWrapper --> GetStdout["get_stdout().stream"]
    GetStdout --> GhidraStream["Java PrintWriter/OutputStream"]
    
    PythonError["Python: raise Exception"] --> SysStderr["sys.stderr"]
    SysStderr --> GhidrathonStderrWrapper["GhidrathonStderrWrapper"]
    GhidrathonStderrWrapper --> GetStderr["get_stderr().stream"]
    GetStderr --> GhidraErrorStream["Java PrintWriter/OutputStream"]
```

### TextIO Wrapper Implementation

Both `GhidrathonStdoutWrapper` and `GhidrathonStderrWrapper` inherit from `GhidrathonTextIOWrapperBase`, which provides a complete implementation of Python's TextIO interface. Key features include:

| Feature | Implementation | Behavior |
|---------|----------------|----------|
| Line buffering | `line_buffering = True` | Auto-flush on newlines |
| Write operations | `write(text)` delegates to `__stream__.write()` | Forwards to Java stream |
| Stream state | `closed` property from cached stream | Prevents writing to closed streams |
| Unsupported ops | Seek, read, truncate operations | Raise `OSError` or `UnsupportedOperation` |

The wrappers automatically replace `sys.stdout` and `sys.stderr` when the module is imported, ensuring all Python output is redirected to Ghidra's console.

**Sources:** [data/python/jepwrappers.py:108-273]()

## Error Handling and Validation

The wrapper system includes comprehensive error handling to provide clear diagnostics when the state system is not properly initialized:

| Error Condition | Exception | Message Pattern |
|-----------------|-----------|-----------------|
| Missing cache | `RuntimeError` | `"__builtins__ key ghidrathon_cache does not exist"` |
| Missing thread state | `RuntimeError` | `"__builtins__[ghidrathon_cache] key {thread_id} does not exist"` |
| Unset GhidraScript | `RuntimeError` | `"GhidraScript not set"` |
| Unset GhidraState | `RuntimeError` | `"GhidraState not set"` |
| Unset streams | `RuntimeError` | `"stdout/stderr not set"` |
| Closed stream operations | `ValueError` | `"stream closed"` |

**Sources:** [data/python/jepwrappers.py:36-82]()

---

# Page: Python Script Execution

# Python Script Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/jepeval.py](data/python/jepeval.py)
- [data/python/jeprunscript.py](data/python/jeprunscript.py)

</details>



This document explains how Python statements and scripts are evaluated and executed within the Ghidra environment through Ghidrathon's custom execution framework. This covers the core execution mechanisms that process Python code sent from Java through the Jep bridge.

For information about how Python code accesses Ghidra APIs and Java objects, see [Java Object Interoperability](#4.3). For details about the underlying state management and wrappers, see [Jep Wrappers and State Management](#4.1).

## Execution Models

Ghidrathon supports two primary execution models for Python code within the Ghidra environment:

| Execution Model | Function | Use Case | Entry Point |
|-----------------|----------|----------|-------------|
| Statement Evaluation | `jepeval()` | Interactive console input, single statements | Interactive Console |
| Script File Execution | `jep_runscript()` | Complete Python script files | Script Manager, Headless Mode |

Both execution models are implemented in Python rather than using Jep's built-in evaluation methods to provide better control over multi-line statements, exception handling, and error reporting within the Ghidra console environment.

## Statement Evaluation Architecture

The statement evaluation system handles individual Python statements and multi-line code blocks entered through the interactive console. The architecture manages statement caching and compilation to support complex Python constructs.

```mermaid
graph TD
    UserInput["User Input from Console"]
    jepeval["jepeval(line)"]
    LineCache["jepeval_lines[]<br/>Global Statement Cache"]
    
    CompileCheck["compile(line, '<string>', 'single')"]
    ExecSingle["exec() Single Statement"]
    CacheStatement["Cache Line for Multi-line Block"]
    CombineAndExec["Combine Cached Lines<br/>exec(compile(source, '<string>', 'single'))"]
    
    ExceptionHandler["Exception Handling<br/>IndentationError, TabError<br/>SyntaxError, SystemExit"]
    ErrorLogging["traceback.print_exc()<br/>jeputils.log_env_details()"]
    
    ReturnStatus["Return bool<br/>more_input_needed"]
    
    UserInput --> jepeval
    jepeval --> LineCache
    
    jepeval --> CompileCheck
    CompileCheck --> ExecSingle
    CompileCheck --> ExceptionHandler
    
    ExceptionHandler --> CacheStatement
    CacheStatement --> ReturnStatus
    
    LineCache --> CombineAndExec
    CombineAndExec --> ReturnStatus
    
    ExceptionHandler --> ErrorLogging
    ErrorLogging --> ReturnStatus
    
    ExecSingle --> ReturnStatus
```

**Statement Evaluation Flow**

The `jepeval()` function implements a sophisticated statement evaluation system that handles both single-line and multi-line Python code:

**Single Statement Processing**: When no cached statements exist, the function attempts to compile and execute the input line immediately using `compile(line, "<string>", "single")` followed by `exec()` [data/python/jepeval.py:48-49](). 

**Multi-line Statement Detection**: The system detects multi-line constructs through exception handling. `IndentationError` and `TabError` exceptions indicate the beginning of multi-line blocks like loops or function definitions [data/python/jepeval.py:50-54](). For Python 3.8 compatibility, it also catches `SyntaxError` with the message "unexpected EOF while parsing" [data/python/jepeval.py:55-60]().

**Statement Caching**: When a multi-line construct is detected, the current line is stored in the global `jepeval_lines` list [data/python/jepeval.py:15]() and the function returns `True` to indicate more input is needed [data/python/jepeval.py:54]().

**Multi-line Execution**: When an empty line is received and cached statements exist, all cached lines are combined with newline separators and executed as a single block [data/python/jepeval.py:41-45]().

Sources: [data/python/jepeval.py:18-87]()

## Script File Execution Architecture

The script file execution system handles complete Python files, typically invoked through Ghidra's Script Manager or headless analysis mode.

```mermaid
graph TD
    ScriptPath["Script File Path"]
    jep_runscript["jep_runscript(path)"]
    
    FileRead["open(path, 'rb')<br/>Read Script Content"]
    GlobalsSetup["Setup Globals<br/>__file__ = path"]
    
    CompileScript["compile(source, path, 'exec')"]
    ExecScript["exec(compiled_code, globals)"]
    
    SystemExitHandler["Handle SystemExit<br/>Print exit code"]
    ExceptionHandler["Handle Other Exceptions<br/>traceback.print_exc()"]
    
    JepUtils["jeputils.log_env_details(err)"]
    
    ScriptPath --> jep_runscript
    jep_runscript --> FileRead
    FileRead --> GlobalsSetup
    GlobalsSetup --> CompileScript
    
    CompileScript --> ExecScript
    ExecScript --> SystemExitHandler
    ExecScript --> ExceptionHandler
    
    SystemExitHandler --> JepUtils
    ExceptionHandler --> JepUtils
```

**Script Execution Process**

The `jep_runscript()` function provides a controlled environment for executing complete Python script files:

**File Reading**: Scripts are read in binary mode to handle various text encodings properly [data/python/jeprunscript.py:22-24]().

**Global Environment Setup**: The function sets `__file__` in the execution globals so the script can locate itself relative to its file path [data/python/jeprunscript.py:28](). This is essential for scripts that need to load additional resources or modules relative to their location.

**Compilation and Execution**: The script source is compiled with `compile(source, path, "exec")` and executed with access to both the standard globals and the additional script-specific globals [data/python/jeprunscript.py:31]().

**Exit Handling**: `SystemExit` exceptions are caught and handled gracefully, printing the exit code to the console [data/python/jeprunscript.py:32-33]().

Sources: [data/python/jeprunscript.py:16-42]()

## Exception Handling and Error Reporting

Both execution models implement comprehensive exception handling to provide meaningful error messages within the Ghidra console environment.

```mermaid
graph TD
    PythonException["Python Exception Occurs"]
    
    SystemExitCheck{"SystemExit?"}
    PrintExitCode["Print Exit Code<br/>Script termination message"]
    
    ImportTraceback["import traceback"]
    ImportJepUtils["import jeputils"]
    
    PrintTraceback["traceback.print_exc()<br/>Full Python stack trace"]
    LogEnvDetails["jeputils.log_env_details(err)<br/>Environment diagnostics"]
    
    ConsoleOutput["Output to Ghidra Console<br/>Better error visibility"]
    
    PythonException --> SystemExitCheck
    SystemExitCheck -->|Yes| PrintExitCode
    SystemExitCheck -->|No| ImportTraceback
    
    ImportTraceback --> ImportJepUtils
    ImportJepUtils --> PrintTraceback
    PrintTraceback --> LogEnvDetails
    
    PrintExitCode --> ConsoleOutput
    LogEnvDetails --> ConsoleOutput
```

**Exception Processing Strategy**

The exception handling system prioritizes user experience and debugging capability:

**Python-side Error Handling**: Both execution functions handle exceptions in Python rather than letting them propagate to Java. This approach provides better error messages in the Ghidra console [data/python/jepeval.py:78-79]() and [data/python/jeprunscript.py:35-36]().

**Comprehensive Stack Traces**: The `traceback.print_exc()` function provides full Python stack traces that are more informative than Java-wrapped exceptions [data/python/jepeval.py:84]() and [data/python/jeprunscript.py:40]().

**Environment Diagnostics**: The `jeputils.log_env_details()` function adds additional diagnostic information about the execution environment when errors occur [data/python/jepeval.py:85]() and [data/python/jeprunscript.py:42]().

**SystemExit Handling**: Both functions specifically handle `SystemExit` exceptions to prevent them from terminating the Ghidra process, instead treating them as normal script completion [data/python/jepeval.py:75-76]() and [data/python/jeprunscript.py:32-33]().

Sources: [data/python/jepeval.py:75-86](), [data/python/jeprunscript.py:32-42]()

## Integration with Ghidrathon Architecture

The execution functions serve as the core Python execution layer within Ghidrathon's broader architecture:

**Java Bridge Interface**: Both functions are designed to be called from Java through Jep, providing a clean interface between the Java-based Ghidrathon plugin components and the Python execution environment.

**Global Namespace Access**: Both execution models operate within the same global namespace established by the Jep wrapper system, ensuring consistent access to Ghidra APIs and imported Python modules.

**Thread Safety**: The execution functions work within the thread-safe state management provided by the Jep wrappers, ensuring proper isolation between different execution contexts.

**Console Integration**: Error output and print statements from executed Python code are properly routed to the Ghidra console through the I/O redirection system established by the wrapper layer.

Sources: [data/python/jepeval.py:1-88](), [data/python/jeprunscript.py:1-43]()

---

# Page: Java Object Interoperability

# Java Object Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/tests/test_jepbridge.py](data/python/tests/test_jepbridge.py)
- [src/main/java/ghidrathon/GhidrathonClassEnquirer.java](src/main/java/ghidrathon/GhidrathonClassEnquirer.java)

</details>



This page explains how Python code in Ghidrathon can seamlessly interact with Java objects and access Ghidra's APIs. It covers the mechanisms that enable Python scripts to instantiate Java classes, call Java methods, and work with Java objects as if they were native Python objects. For information about the underlying wrapper infrastructure that enables this interoperability, see [Jep Wrappers and State Management](#4.1). For details on how Python scripts are executed within this environment, see [Python Script Execution](#4.2).

## Java Object Access from Python

Ghidrathon leverages the Jep library to provide transparent access to Java objects from Python code. Python scripts can import Java classes, instantiate objects, and call methods directly using standard Python syntax.

### Object Type Integration

```mermaid
graph TD
    subgraph "Python Environment"
        PythonScript["Python Script"]
        PythonImport["from java.util import Date"]
        ObjectCreation["date_obj = Date()"]
    end
    
    subgraph "Jep Bridge Layer"
        JepTypeSystem["Jep Type System"]
        ClassEnquirer["GhidrathonClassEnquirer"]
        TypeConversion["Type Conversion"]
    end
    
    subgraph "Java Environment"
        JavaObject["java.util.Date instance"]
        JavaHierarchy["Object.__pytype__"]
        GhidraAPIs["Ghidra API Classes"]
    end
    
    PythonScript --> PythonImport
    PythonImport --> ClassEnquirer
    ClassEnquirer --> JepTypeSystem
    
    PythonScript --> ObjectCreation
    ObjectCreation --> TypeConversion
    TypeConversion --> JavaObject
    
    JavaObject --> JavaHierarchy
    JepTypeSystem --> GhidraAPIs
    
    ClassEnquirer --> GhidraAPIs
```

The Jep bridge enables Python code to work with Java objects through several key mechanisms:

| Feature | Description | Example |
|---------|-------------|---------|
| **Direct Import** | Import Java classes using standard Python import syntax | `from java.util import Date` |
| **Object Instantiation** | Create Java objects using Python constructor syntax | `date_obj = Date()` |
| **Method Invocation** | Call Java methods directly on objects | `date_obj.getTime()` |
| **Type Checking** | Use `isinstance()` with Java types | `isinstance(date_obj, Date)` |
| **Inheritance** | Check inheritance relationships | `issubclass(Date, Object)` |

Sources: [data/python/tests/test_jepbridge.py:30-45]()

## Type System Integration

Ghidrathon provides seamless integration between Python and Java type systems, allowing Python code to work with Java objects while maintaining proper type relationships and inheritance hierarchies.

### Type Conversion and Inheritance

```mermaid
graph TB
    subgraph "Python Type System"
        PythonInstance["Python isinstance() checks"]
        PythonSubclass["Python issubclass() checks"]
        PythonType["Python type objects"]
    end
    
    subgraph "Jep Type Bridge"
        PyTypeAttr["Object.__pytype__"]
        TypeMapping["Java-Python Type Mapping"]
        InheritanceCheck["Inheritance Validation"]
    end
    
    subgraph "Java Type System"
        JavaObject["java.lang.Object"]
        JavaSerializable["java.io.Serializable"]
        JavaDate["java.util.Date"]
        GhidraProgram["ghidra.program.database.ProgramDB"]
    end
    
    PythonInstance --> PyTypeAttr
    PythonSubclass --> InheritanceCheck
    PyTypeAttr --> TypeMapping
    
    TypeMapping --> JavaObject
    TypeMapping --> JavaSerializable
    TypeMapping --> JavaDate
    TypeMapping --> GhidraProgram
    
    JavaDate --> JavaObject
    JavaDate --> JavaSerializable
    GhidraProgram --> JavaObject
    
    InheritanceCheck --> JavaObject
```

The type system integration ensures that:

- Java objects can be checked using Python's `isinstance()` function
- Java inheritance hierarchies are preserved in Python
- Type relationships work correctly with both `Object.__pytype__` and direct class references
- Ghidra-specific types like `ProgramDB` integrate seamlessly

Sources: [data/python/tests/test_jepbridge.py:30-45]()

## Ghidra API Exposure

Ghidrathon exposes Ghidra's extensive API to Python scripts through built-in functions and objects. These APIs provide access to program analysis, address management, and other core Ghidra functionality.

### Built-in Ghidra Functions

The following table shows the key Ghidra APIs available to Python scripts:

| Function Category | Python Function | Return Type | Description |
|------------------|-----------------|-------------|-------------|
| **Program Access** | `currentProgram()` | Java Object | Current program being analyzed |
| **Address Management** | `currentAddress()` | Java Object | Current cursor address |
| **Location Context** | `currentLocation()` | Java Object | Current program location |
| **Selection Management** | `currentHighlight()` | Java Object | Current highlighted selection |
| **Selection Management** | `currentSelection()` | Java Object | Current address selection |
| **State Management** | `state()` / `getState()` | Java Object | Current script state |
| **Progress Monitoring** | `monitor()` | Java Object | Task monitor for progress |
| **Version Info** | `getGhidraVersion()` | String | Ghidra version string |

### API Access Pattern

```mermaid
graph LR
    subgraph "Python Script Context"
        PythonScript["user_script.py"]
        BuiltinCall["currentProgram()"]
        MethodCall["program.getName()"]
    end
    
    subgraph "Ghidrathon Wrappers"
        BuiltinFunctions["Built-in Functions"]
        StateCache["Thread-local State Cache"]
        APIWrapper["flatprogramapi_wrapper"]
    end
    
    subgraph "Ghidra Java APIs"
        GhidraState["GhidraState"]
        ProgramDB["ProgramDB instance"]
        FlatProgramAPI["FlatProgramAPI methods"]
    end
    
    PythonScript --> BuiltinCall
    BuiltinCall --> BuiltinFunctions
    BuiltinFunctions --> StateCache
    StateCache --> GhidraState
    GhidraState --> ProgramDB
    
    PythonScript --> MethodCall
    MethodCall --> APIWrapper
    APIWrapper --> FlatProgramAPI
```

Python scripts can access these APIs directly without any special initialization:

```python
# Direct access to Ghidra objects
program = currentProgram()  # Returns Java ProgramDB object
addr = currentAddress()     # Returns Java Address object

# Call Java methods directly
program_name = program.getName()  # Java method call
```

Sources: [data/python/tests/test_jepbridge.py:47-66]()

## Naming Conflict Resolution

Ghidrathon handles naming conflicts between Python modules and Java packages through the `GhidrathonClassEnquirer` system. This prevents issues where common names like `pdb` could refer to either Python's debugger module or a Java package.

### Class Enquirer Architecture

```mermaid
graph TD
    subgraph "Python Import System"
        ImportStatement["import pdb"]
        ImportResolution["Name Resolution"]
    end
    
    subgraph "GhidrathonClassEnquirer"
        ClassEnquirer["GhidrathonClassEnquirer"]
        ExcludeList["javaExcludeLibs"]
        IsJavaPackage["isJavaPackage()"]
    end
    
    subgraph "Resolution Sources"
        PythonModule["Python pdb module"]
        JavaPackage["Java pdb package"]
        ClassList["Jep ClassList"]
    end
    
    ImportStatement --> ImportResolution
    ImportResolution --> ClassEnquirer
    ClassEnquirer --> IsJavaPackage
    IsJavaPackage --> ExcludeList
    
    ExcludeList -.-> JavaPackage
    ClassEnquirer --> ClassList
    ClassList --> JavaPackage
    
    ImportResolution --> PythonModule
```

The `GhidrathonClassEnquirer` class implements the following resolution strategy:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `addJavaExcludeLib()` | Add single package to exclusion list | [GhidrathonClassEnquirer.java:27-29]() |
| `addJavaExcludeLibs()` | Add multiple packages to exclusion list | [GhidrathonClassEnquirer.java:31-33]() |
| `isJavaPackage()` | Check if name is Java package (excluding conflicts) | [GhidrathonClassEnquirer.java:35-41]() |
| `getClassNames()` | Delegate to standard Jep ClassList | [GhidrathonClassEnquirer.java:43-45]() |
| `getSubPackages()` | Delegate to standard Jep ClassList | [GhidrathonClassEnquirer.java:47-49]() |

This system ensures that Python modules take precedence over conflicting Java packages, maintaining expected Python behavior while still providing access to Java APIs.

Sources: [src/main/java/ghidrathon/GhidrathonClassEnquirer.java:22-50](), [data/python/tests/test_jepbridge.py:68-71]()

## Object Validation and Testing

Ghidrathon includes comprehensive testing to verify that Java object interoperability works correctly across different scenarios.

### Test Coverage Areas

The test suite validates several key aspects of Java object interoperability:

| Test Category | Validation | Test Method |
|---------------|------------|-------------|
| **Type Instance Checking** | Java objects work with `isinstance()` | `test_type_instance()` |
| **Script Variable Access** | Built-in Ghidra variables are Java objects | `test_ghidra_script_variables()` |
| **Method Return Types** | Ghidra methods return correct types | `test_ghidra_script_methods()` |
| **Package Exclusion** | Python modules preferred over Java packages | `test_java_excluded_packages()` |
| **State Consistency** | State objects maintain consistency | `test_ghidra_script_state()` |

The testing framework provides helper methods to validate Java object behavior:

```python
def assertIsJavaObject(self, o):
    from java.lang import Object
    if not (o is None or isinstance(o, Object)):
        raise AssertionError("Object %s is not valid" % str(o))

def assertIsNotJavaObject(self, o):
    from java.lang import Object
    if isinstance(o, Object):
        raise AssertionError("Object %s is not valid" % str(o))
```

This ensures that the boundary between Python and Java objects is clearly defined and behaves consistently.

Sources: [data/python/tests/test_jepbridge.py:17-28](), [data/python/tests/test_jepbridge.py:73-74]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java](src/main/java/ghidrathon/GhidrathonConsoleInputThread.java)
- [src/main/java/ghidrathon/GhidrathonScriptProvider.java](src/main/java/ghidrathon/GhidrathonScriptProvider.java)

</details>



This document describes the user-facing interfaces through which users interact with Ghidrathon to execute Python code within the Ghidra environment. Ghidrathon provides three primary interaction methods: an interactive Python console, integration with Ghidra's Script Manager, and support for headless execution. For information about the underlying interpreter architecture, see [Core Architecture](#3). For details about Python script execution mechanics, see [Python-Java Bridge](#4).

## Overview of User Interaction Methods

Ghidrathon exposes Python functionality through three distinct user interfaces, each designed for different use cases and workflows:

```mermaid
graph TD
    subgraph "User Interface Entry Points"
        InteractiveConsole["Interactive Console<br/>(Window > Ghidrathon)"]
        ScriptManager["Script Manager<br/>(.py file execution)"]
        HeadlessMode["Headless Mode<br/>(analyzeHeadless)"]
    end
    
    subgraph "Core Processing Components"
        GhidrathonPlugin["GhidrathonPlugin"]
        ConsoleInputThread["GhidrathonConsoleInputThread"]
        ScriptProvider["GhidrathonScriptProvider"]
        GhidrathonScript["GhidrathonScript"]
    end
    
    subgraph "Python Execution Layer"
        Interpreter["GhidrathonInterpreter"]
        JepBridge["Jep Bridge"]
        PythonRuntime["Python 3 Runtime"]
    end
    
    InteractiveConsole --> GhidrathonPlugin
    GhidrathonPlugin --> ConsoleInputThread
    ConsoleInputThread --> Interpreter
    
    ScriptManager --> ScriptProvider
    ScriptProvider --> GhidrathonScript
    GhidrathonScript --> Interpreter
    
    HeadlessMode --> GhidrathonScript
    
    Interpreter --> JepBridge
    JepBridge --> PythonRuntime
```

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:29-50](), [src/main/java/ghidrathon/GhidrathonScriptProvider.java:21-47]()

## Interactive Console

The interactive console provides a real-time Python REPL (Read-Eval-Print Loop) environment within Ghidra, accessible through **Window > Ghidrathon** in the Ghidra interface. This console allows users to execute Python statements interactively with immediate feedback.

### Console Architecture

```mermaid
graph TD
    subgraph "Ghidra UI Layer"
        GhidraMenu["Window > Ghidrathon Menu"]
        InterpreterConsole["InterpreterConsole<br/>(Ghidra UI Component)"]
    end
    
    subgraph "Input Processing Thread"
        ConsoleInputThread["GhidrathonConsoleInputThread"]
        BufferedReader["BufferedReader<br/>(stdin processing)"]
        InputLoop["Input Reading Loop<br/>(lines 86-109)"]
    end
    
    subgraph "Python Evaluation"
        EvalPython["evalPython()<br/>(lines 135-167)"]
        TransactionContext["Transaction Context<br/>(program modifications)"]
        GhidraStateSetup["GhidraState Setup<br/>(current program/selection)"]
    end
    
    subgraph "Output Streams"
        ConsoleStdOut["console.getStdOut()"]
        ConsoleStdErr["console.getStdErr()"]
        PromptHandling["Primary/Secondary Prompts"]
    end
    
    GhidraMenu --> InterpreterConsole
    InterpreterConsole --> ConsoleInputThread
    ConsoleInputThread --> BufferedReader
    BufferedReader --> InputLoop
    InputLoop --> EvalPython
    
    EvalPython --> TransactionContext
    EvalPython --> GhidraStateSetup
    
    ConsoleInputThread --> ConsoleStdOut
    ConsoleInputThread --> ConsoleStdErr
    ConsoleInputThread --> PromptHandling
```

### Console Input Thread Implementation

The `GhidrathonConsoleInputThread` class manages the interactive console session. Key implementation details:

| Component | Function | Implementation Details |
|-----------|----------|----------------------|
| **Thread Management** | Dedicated input processing | Uses `AtomicBoolean shouldContinue` for thread lifecycle |
| **Input Reading** | Stdin processing | `BufferedReader` with 50ms polling interval |
| **Python Evaluation** | Statement execution | Calls `python.eval()` with current `GhidraState` |
| **Prompt Handling** | Multi-line support | Primary (`>>>`) and secondary (`...`) prompts |
| **Transaction Context** | Program modification safety | Wraps evaluations in Ghidra transactions |

The console input thread runs continuously, polling for input and maintaining Python interpreter state:

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> WaitingForInput: python.printWelcome()
    WaitingForInput --> ReadingInput: stdin.available() > 0
    ReadingInput --> EvaluatingPython: line received
    EvaluatingPython --> UpdatingPrompt: evaluation complete
    UpdatingPrompt --> WaitingForInput: set primary/secondary prompt
    WaitingForInput --> Disposing: shouldContinue = false
    Disposing --> [*]: python.close()
```

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:59-123](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:135-167]()

### Console State Management

Each console session maintains its own Python interpreter instance and Ghidra state context. The `evalPython` method configures the execution environment:

- **Program Context**: Current program, location, selection, and highlight
- **Task Monitoring**: Interactive task monitor for cancellation support  
- **Transaction Safety**: Database transactions for program modifications
- **Output Redirection**: Python stdout/stderr routed to console

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:139-161]()

## Script Manager Integration

Ghidrathon integrates with Ghidra's native Script Manager through the `GhidrathonScriptProvider` class, allowing users to create, edit, and execute `.py` files as first-class Ghidra scripts.

### Script Provider Architecture

```mermaid
graph TD
    subgraph "Ghidra Script Manager UI"
        ScriptManagerWindow["Script Manager Window"]
        CreateNewScript["Create New Script Button"]
        RunScriptButton["Run Script Button"]
        ScriptEditor["Script Editor"]
    end
    
    subgraph "Script Provider System"
        GhidraScriptProvider["GhidraScriptProvider<br/>(base class)"]
        GhidrathonScriptProvider["GhidrathonScriptProvider<br/>(.py extension handler)"]
        CompareTo["compareTo() Override<br/>(extension priority)"]
    end
    
    subgraph "Script Execution"
        GhidraScript["GhidraScript<br/>(base class)"]
        GhidrathonScript["GhidrathonScript<br/>(Python execution)"]
        ScriptInstance["getScriptInstance()<br/>(factory method)"]
    end
    
    ScriptManagerWindow --> CreateNewScript
    CreateNewScript --> GhidrathonScriptProvider
    RunScriptButton --> GhidrathonScriptProvider
    ScriptEditor --> GhidrathonScriptProvider
    
    GhidrathonScriptProvider --> GhidraScriptProvider
    GhidrathonScriptProvider --> CompareTo
    GhidrathonScriptProvider --> ScriptInstance
    
    ScriptInstance --> GhidrathonScript
    GhidrathonScript --> GhidraScript
```

### Extension Priority Handling

The `GhidrathonScriptProvider` commandeers the `.py` extension by overriding the `compareTo` method to ensure Ghidrathon handles Python files instead of Ghidra's built-in Python support:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `getExtension()` | File extension | Returns `".py"` |
| `getDescription()` | Provider name | Returns `"Python 3"` |
| `compareTo()` | Priority ordering | Returns `-1` for `.py` extensions to take precedence |
| `getScriptInstance()` | Script factory | Creates `GhidrathonScript` instances |
| `createNewScript()` | Template generation | Generates Python script templates |

**Sources:** [src/main/java/ghidrathon/GhidrathonScriptProvider.java:78-87](), [src/main/java/ghidrathon/GhidrathonScriptProvider.java:36-47]()

### Script Template Creation

When users create new Python scripts through the Script Manager, `GhidrathonScriptProvider.createNewScript()` generates a template with appropriate headers and boilerplate code. The method uses:

- `writeHeader()` for script metadata and imports
- `writeBody()` for initial script structure  
- Python comment character `#` for documentation

**Sources:** [src/main/java/ghidrathon/GhidrathonScriptProvider.java:50-65]()

## Headless Mode

Ghidrathon supports headless execution through Ghidra's `analyzeHeadless` command-line tool, enabling automated script execution without GUI interaction. This mode is essential for:

- **Batch Processing**: Analyzing multiple programs automatically
- **CI/CD Integration**: Running scripts in continuous integration pipelines  
- **Server Deployments**: Executing analysis scripts on remote systems
- **Automated Workflows**: Integrating with external automation tools

### Headless Execution Flow

```mermaid
graph LR
    subgraph "Command Line Interface"
        AnalyzeHeadless["analyzeHeadless command"]
        ScriptArguments["-postScript script.py args"]
        ProjectPath["project path"]
        ProgramName["program name"]
    end
    
    subgraph "Ghidra Headless Framework"
        HeadlessAnalyzer["HeadlessAnalyzer"]
        ScriptManager["GhidraScriptManager"]
        ScriptLoader["Script Loading System"]
    end
    
    subgraph "Ghidrathon Execution"
        ScriptProvider["GhidrathonScriptProvider"]
        ScriptInstance["GhidrathonScript instance"]
        PythonExecution["Python script execution"]
    end
    
    AnalyzeHeadless --> HeadlessAnalyzer
    ScriptArguments --> HeadlessAnalyzer
    ProjectPath --> HeadlessAnalyzer
    ProgramName --> HeadlessAnalyzer
    
    HeadlessAnalyzer --> ScriptManager
    ScriptManager --> ScriptLoader
    ScriptLoader --> ScriptProvider
    ScriptProvider --> ScriptInstance
    ScriptInstance --> PythonExecution
```

### Headless Configuration Considerations

Headless mode requires proper environment setup since there's no GUI for error reporting:

- **Python Path**: Must be correctly configured via `ghidrathon_configure.py`
- **Library Dependencies**: All required Python modules must be available
- **Error Handling**: Exceptions are logged rather than displayed in console
- **Output Capture**: Script output goes to logs or specified output files

The same `GhidrathonScript` and `GhidrathonInterpreter` components handle execution, but without interactive console features.

**Sources:** [src/main/java/ghidrathon/GhidrathonScriptProvider.java:36-47]()

## User Interface Integration Summary

All three user interfaces converge on the same core execution components but provide different interaction models:

| Interface | Primary Use Case | Input Method | Output Method | State Management |
|-----------|------------------|--------------|---------------|------------------|
| **Interactive Console** | Real-time exploration | Line-by-line input | Console display | Persistent session |
| **Script Manager** | Script development | File-based | Console + GUI | Per-execution |
| **Headless Mode** | Automation | Command-line args | Log files | Per-execution |

Each interface leverages the same underlying `GhidrathonInterpreter` and Python bridge infrastructure while providing appropriate user experience patterns for different workflows.

**Sources:** [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:29-173](), [src/main/java/ghidrathon/GhidrathonScriptProvider.java:21-88]()

---

# Page: Interactive Console

# Interactive Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/jepwelcome.py](data/python/jepwelcome.py)
- [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java](src/main/java/ghidrathon/GhidrathonConsoleInputThread.java)

</details>



## Purpose and Scope

The Interactive Console provides a real-time Python REPL (Read-Eval-Print Loop) environment directly within Ghidra's user interface. This system allows users to execute Python statements interactively, with full access to Ghidra's APIs and the current program state. The console operates through a dedicated input thread that bridges user input from Ghidra's console UI to the Python interpreter via the Jep library.

For information about running Python scripts through Ghidra's Script Manager, see [Script Manager Integration](#5.2). For automated Python execution without GUI interaction, see [Headless Mode](#5.3).

## Console Architecture Overview

The Interactive Console operates as a multi-threaded system where user input is processed in a dedicated thread to avoid blocking Ghidra's main UI thread.

**Interactive Console System Architecture**
```mermaid
graph TB
    subgraph "Ghidra UI Layer"
        InterpreterConsole["InterpreterConsole<br/>(Ghidra Console UI)"]
        ConsoleInput["console.getStdin()"]
        ConsoleOutput["console.getStdOut()<br/>console.getErrWriter()"]
    end

    subgraph "Ghidrathon Plugin Layer"
        GhidrathonPlugin["GhidrathonPlugin"]
        InputThread["GhidrathonConsoleInputThread<br/>(extends Thread)"]
        InteractiveScript["GhidrathonScript<br/>(interactiveScript)"]
    end

    subgraph "Python Execution Layer"
        GhidrathonInterpreter["GhidrathonInterpreter"]
        JepBridge["Jep Bridge Layer"]
        PythonREPL["Python REPL Environment"]
    end

    subgraph "State Management"
        GhidraState["GhidraState<br/>(tool, project, program)"]
        TaskMonitor["TaskMonitor<br/>(interactiveTaskMonitor)"]
        Transaction["Transaction<br/>(program.openTransaction)"]
    end

    InterpreterConsole --> GhidrathonPlugin
    GhidrathonPlugin --> InputThread
    ConsoleInput --> InputThread
    InputThread --> InteractiveScript
    InputThread --> GhidrathonInterpreter
    GhidrathonInterpreter --> JepBridge
    JepBridge --> PythonREPL
    
    InputThread --> GhidraState
    InputThread --> TaskMonitor
    InputThread --> Transaction
    
    PythonREPL --> ConsoleOutput
    GhidrathonInterpreter --> ConsoleOutput
```

Sources: [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:1-174]()

## Console Input Thread Implementation

The `GhidrathonConsoleInputThread` class manages the core console functionality through a dedicated thread that continuously reads user input and passes it to the Python interpreter.

**Console Input Processing Flow**
```mermaid
graph TD
    subgraph "Thread Initialization"
        ThreadStart["Thread.start()"]
        ConsoleSetup["console.clear()<br/>python.printWelcome()"]
        PromptSetup["console.setPrompt(python.getPrimaryPrompt())"]
    end

    subgraph "Input Reading Loop"
        CheckInput["console.getStdin().available() > 0"]
        ReadLine["reader.readLine()"]
        SleepWait["Thread.sleep(50)"]
    end

    subgraph "Python Evaluation"
        EvalPython["evalPython(line)"]
        SetupState["Configure GhidraState"]
        OpenTransaction["program.openTransaction()"]
        PythonEval["python.eval(line, interactiveScript)"]
        UpdatePrompt["Update primary/secondary prompt"]
    end

    ThreadStart --> ConsoleSetup
    ConsoleSetup --> PromptSetup
    PromptSetup --> CheckInput
    
    CheckInput -->|"Has Input"| ReadLine
    CheckInput -->|"No Input"| SleepWait
    SleepWait --> CheckInput
    
    ReadLine --> EvalPython
    EvalPython --> SetupState
    SetupState --> OpenTransaction
    OpenTransaction --> PythonEval
    PythonEval --> UpdatePrompt
    UpdatePrompt --> CheckInput
```

The thread implementation includes several key technical details:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Thread Name | `"Ghidrathon console input thread (generation " + ++generationCount + ")"` | Unique identification for debugging |
| Input Polling | `console.getStdin().available() > 0` | Non-blocking input checking |
| Sleep Interval | `Thread.sleep(50)` | CPU-efficient waiting when no input available |
| Atomic Control | `AtomicBoolean shouldContinue` | Thread-safe termination control |

Sources: [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:29-51](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:80-110]()

## Python Statement Evaluation Process

The `evalPython()` method handles the critical process of executing Python statements within the Ghidra context. This method must run on the same thread that created the Jep instance to maintain thread safety.

**Python Statement Evaluation Architecture**
```mermaid
graph TB
    subgraph "Ghidra Context Setup"
        GetProgram["plugin.getCurrentProgram()"]
        GetTaskMonitor["plugin.getInteractiveTaskMonitor()"]
        GetScript["plugin.getInteractiveScript()"]
        CreateState["new GhidraState(tool, project, program, location, selection, highlight)"]
    end

    subgraph "Transaction Management"
        OpenTx["program.openTransaction('Ghidrathon console command')"]
        ConfigureScript["interactiveScript.set(state, monitor, writer)"]
        ExecutePython["python.eval(line, interactiveScript)"]
        EndScript["interactiveScript.end(false)"]
    end

    subgraph "Resource Management"
        TryBlock["try-with-resources"]
        FinallyBlock["finally { interactiveScript.end(false) }"]
        ReturnStatus["return moreInputWanted"]
    end

    GetProgram --> CreateState
    GetTaskMonitor --> ConfigureScript
    GetScript --> ConfigureScript
    CreateState --> ConfigureScript
    
    TryBlock --> OpenTx
    OpenTx --> ConfigureScript
    ConfigureScript --> ExecutePython
    ExecutePython --> ReturnStatus
    
    TryBlock --> FinallyBlock
    FinallyBlock --> EndScript
```

The evaluation process includes important state management:

- **TaskMonitor Reset**: `interactiveTaskMonitor.clearCanceled()` ensures clean state
- **Source File Setting**: `interactiveScript.setSourceFile(new ResourceFile(new File("Ghidrathon")))` provides context
- **GhidraState Configuration**: Includes current tool, project, program, location, selection, and highlight
- **Transaction Management**: Wraps execution in a database transaction for rollback capability

Sources: [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:135-167]()

## Welcome Message and User Experience

The console provides a welcoming user experience through the `jepwelcome.py` script, which displays an ASCII art banner and system information when the interpreter initializes.

**Welcome Message Display Flow**
```mermaid
graph LR
    subgraph "Interpreter Initialization"
        GetInterpreter["GhidrathonInterpreter.get(config)"]
        PrintWelcome["python.printWelcome()"]
    end

    subgraph "Welcome Script Execution"
        ExecuteJepWelcome["Execute jepwelcome.py"]
        FormatVersion["format_version() -> sys.version_info"]
        PrintBanner["Print ASCII art + version info"]
    end

    subgraph "Console State Management"
        PrimaryPrompt["console.setPrompt(python.getPrimaryPrompt())"]
        SecondaryPrompt["console.setPrompt(python.getSecondaryPrompt())"]
        FlushConsole["plugin.flushConsole()"]
    end

    GetInterpreter --> PrintWelcome
    PrintWelcome --> ExecuteJepWelcome
    ExecuteJepWelcome --> FormatVersion
    FormatVersion --> PrintBanner
    PrintBanner --> PrimaryPrompt
    
    PrimaryPrompt --> SecondaryPrompt
    SecondaryPrompt --> FlushConsole
```

The welcome message includes:
- ASCII art spelling "Ghidrathon"
- Python version information from `sys.version_info[:3]`
- Ghidra version (passed from Java via `ghidra_version` variable)
- FLARE team attribution

The console supports two prompt types:
- **Primary Prompt**: Displayed when ready for new Python statements
- **Secondary Prompt**: Displayed when more input is needed (e.g., multi-line blocks)

Sources: [data/python/jepwelcome.py:15-38](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:66-68](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:107-109]()

## Configuration and I/O Redirection

The console integrates with Ghidrathon's configuration system to properly redirect Python's stdout and stderr to Ghidra's console interface.

**I/O Configuration Setup**
```mermaid
graph TB
    subgraph "GhidrathonConfig Setup"
        GetDefaultConfig["GhidrathonUtils.getDefaultGhidrathonConfig()"]
        AddStdErr["config.addStdErr(console.getErrWriter())"]
        AddStdOut["config.addStdOut(console.getOutWriter())"]
    end

    subgraph "Console Writers"
        ErrWriter["console.getErrWriter()<br/>(PrintWriter)"]
        OutWriter["console.getOutWriter()<br/>(PrintWriter)"]
        StdinReader["console.getStdin()<br/>(InputStream)"]
    end

    subgraph "Python Output Redirection"
        PythonStdout["Python stdout"]
        PythonStderr["Python stderr"]
        GhidraConsoleOutput["Ghidra Console Display"]
    end

    GetDefaultConfig --> AddStdErr
    GetDefaultConfig --> AddStdOut
    
    AddStdErr --> ErrWriter
    AddStdOut --> OutWriter
    
    ErrWriter --> GhidraConsoleOutput
    OutWriter --> GhidraConsoleOutput
    
    PythonStdout --> OutWriter
    PythonStderr --> ErrWriter
```

Key configuration elements:

| Configuration | Purpose | Implementation |
|---------------|---------|----------------|
| `config.addStdErr()` | Redirect Python stderr to Ghidra console | Links Python error output to console error writer |
| `config.addStdOut()` | Redirect Python stdout to Ghidra console | Links Python print statements to console output |
| `BufferedReader` | Efficient input reading | Wraps `console.getStdin()` for line-based reading |

Sources: [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:38-50](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:80-81]()

## Thread Lifecycle and Resource Management

The console thread implements proper lifecycle management with resource cleanup and error handling.

**Thread Lifecycle Management**
```mermaid
graph TD
    subgraph "Thread Creation"
        PluginInit["GhidrathonPlugin initialization"]        CreateThread["new GhidrathonConsoleInputThread(plugin)"]
        SetThreadName["Thread name with generation count"]
    end

    subgraph "Thread Execution"
        RunMethod["run() method execution"]
        InitInterpreter["Initialize GhidrathonInterpreter"]
        InputLoop["Input reading loop"]
        HandleExceptions["Exception handling"]
    end

    subgraph "Thread Termination"
        SetShouldContinue["shouldContinue.set(false)"]
        CloseInterpreter["python.close()"]
        CleanupResources["Resource cleanup"]
    end

    PluginInit --> CreateThread
    CreateThread --> SetThreadName
    SetThreadName --> RunMethod
    
    RunMethod --> InitInterpreter
    InitInterpreter --> InputLoop
    InputLoop --> HandleExceptions
    
    SetShouldContinue --> InputLoop
    InputLoop --> CloseInterpreter
    CloseInterpreter --> CleanupResources
```

Critical lifecycle aspects:

- **Generation Counting**: Static `generationCount` tracks thread instances for debugging
- **Atomic Control**: `AtomicBoolean shouldContinue` provides thread-safe termination
- **Resource Cleanup**: `python.close()` in finally block ensures proper Jep cleanup
- **Exception Handling**: Comprehensive try-catch blocks with error reporting to Ghidra's message system

Sources: [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:31-32](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:37](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:169-173](), [src/main/java/ghidrathon/GhidrathonConsoleInputThread.java:111-123]()

---

# Page: Script Manager Integration

# Script Manager Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrathon/GhidrathonScript.java](src/main/java/ghidrathon/GhidrathonScript.java)
- [src/main/java/ghidrathon/GhidrathonScriptProvider.java](src/main/java/ghidrathon/GhidrathonScriptProvider.java)

</details>



This document covers how Ghidrathon integrates with Ghidra's built-in Script Manager to enable creation, editing, and execution of Python scripts within the Ghidra interface. The Script Manager provides a graphical interface for managing and running scripts, complementing the interactive console experience covered in [Interactive Console](#5.1) and automated execution described in [Headless Mode](#5.3).

## Overview

Ghidrathon extends Ghidra's script system by providing a `GhidrathonScriptProvider` that registers Python 3 support for `.py` files. When users create or run Python scripts through the Script Manager, Ghidrathon intercepts these operations and executes them using the Python interpreter via the Jep bridge.

## Script Provider Architecture

The integration is built around two main components that extend Ghidra's script system:

```mermaid
graph TD
    subgraph "Ghidra Script System"
        ScriptManager["Script Manager UI"]
        GhidraScriptUtil["GhidraScriptUtil"]
        GhidraScriptProvider["GhidraScriptProvider (Abstract)"]
        GhidraScript["GhidraScript (Abstract)"]
    end
    
    subgraph "Ghidrathon Integration"
        GhidrathonScriptProvider["GhidrathonScriptProvider"]
        GhidrathonScript["GhidrathonScript"]
        GhidrathonInterpreter["GhidrathonInterpreter"]
    end
    
    subgraph "Python Execution"
        JepBridge["Jep Bridge"]
        PythonScript["User Python Script (.py)"]
    end
    
    ScriptManager --> GhidraScriptUtil
    GhidraScriptUtil --> GhidrathonScriptProvider
    GhidrathonScriptProvider --> GhidrathonScript
    GhidrathonScript --> GhidrathonInterpreter
    GhidrathonInterpreter --> JepBridge
    JepBridge --> PythonScript
    
    GhidrathonScriptProvider -.-> GhidraScriptProvider
    GhidrathonScript -.-> GhidraScript
```

**Script Provider Integration Flow**

Sources: [src/main/java/ghidrathon/GhidrathonScriptProvider.java:21-88](), [src/main/java/ghidrathon/GhidrathonScript.java:24-157]()

The `GhidrathonScriptProvider` class serves as the bridge between Ghidra's script system and Ghidrathon's Python execution capabilities. It implements several key responsibilities:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `getExtension()` | Registers `.py` file support | Returns `".py"` string |
| `getDescription()` | Provides UI display name | Returns `"Python 3"` |
| `getScriptInstance()` | Creates script execution instances | Instantiates `GhidrathonScript` objects |
| `createNewScript()` | Generates new script templates | Creates Python script boilerplate |
| `compareTo()` | Ensures priority over other `.py` providers | Returns `-1` for `.py` extensions |

## Extension Priority Management

Ghidrathon implements a priority system to ensure it handles `.py` files instead of Ghidra's built-in Jython provider:

```mermaid
graph LR
    subgraph "Script Provider Selection Process"
        FileExtension[".py file"]
        CollectionsSort["Collections.sort()"]
        ProviderList["Sorted Provider List"]
        FirstMatch["First Matching Provider"]
    end
    
    subgraph "Provider Comparison"
        GhidrathonProvider["GhidrathonScriptProvider"]
        JythonProvider["JythonScriptProvider"]
        CompareTo["compareTo() method"]
    end
    
    FileExtension --> CollectionsSort
    CollectionsSort --> ProviderList
    ProviderList --> FirstMatch
    
    GhidrathonProvider --> CompareTo
    JythonProvider --> CompareTo
    CompareTo --> ProviderList
    
    CompareTo --> |"returns -1"| Priority["Ghidrathon takes priority"]
```

**Provider Priority Resolution**

The `compareTo()` method in [src/main/java/ghidrathon/GhidrathonScriptProvider.java:78-87]() ensures Ghidrathon handles `.py` files by returning `-1` when compared to other providers that support the same extension, effectively "commandeering" the `.py` script extension.

Sources: [src/main/java/ghidrathon/GhidrathonScriptProvider.java:67-87]()

## Creating New Python Scripts

When users create new Python scripts through the Script Manager, `GhidrathonScriptProvider.createNewScript()` generates a template file:

```mermaid
graph TD
    UserAction["User: File → New → Python Script"]
    ScriptManager["Script Manager"]
    CreateMethod["createNewScript()"]
    WriteHeader["writeHeader()"]
    WriteBody["writeBody()"]
    FileOutput["New .py file with template"]
    
    UserAction --> ScriptManager
    ScriptManager --> CreateMethod
    CreateMethod --> WriteHeader
    WriteHeader --> WriteBody
    WriteBody --> FileOutput
```

**New Script Creation Process**

The creation process involves:

1. **File Creation**: A new `.py` file is created in the user's script directory
2. **Header Generation**: Standard Python script header with category information
3. **Body Template**: Basic script structure with Ghidra API access patterns
4. **Comment Character**: Sets `#` as the comment character for Python syntax

Sources: [src/main/java/ghidrathon/GhidrathonScriptProvider.java:49-65]()

## Script Execution Flow

When users run Python scripts through the Script Manager, the execution follows a specific flow through the `GhidrathonScript` class:

```mermaid
graph TD
    subgraph "Script Execution Pipeline"
        RunButton["User clicks Run"]
        ScriptInstance["GhidrathonScript.run()"]
        ConfigSetup["GhidrathonConfig setup"]
        InterpreterGet["GhidrathonInterpreter.get()"]
        RunScript["python.runScript()"]
        OutputFlush["Flush stdout/stderr"]
        Cleanup["python.close()"]
    end
    
    subgraph "Configuration Components"
        Config["GhidrathonConfig"]
        StdOut["Console StdOut"]
        StdErr["Console StdErr"]
    end
    
    subgraph "Execution Context"
        SourceFile["Script Source File"]
        GhidraState["Current GhidraState"]
        ScriptObject["GhidrathonScript instance"]
    end
    
    RunButton --> ScriptInstance
    ScriptInstance --> ConfigSetup
    ConfigSetup --> Config
    Config --> StdOut
    Config --> StdErr
    ConfigSetup --> InterpreterGet
    InterpreterGet --> RunScript
    RunScript --> SourceFile
    RunScript --> ScriptObject
    RunScript --> OutputFlush
    OutputFlush --> Cleanup
```

**Python Script Execution Architecture**

The `run()` method in [src/main/java/ghidrathon/GhidrathonScript.java:26-57]() orchestrates the complete execution process:

1. **Configuration Setup**: Creates `GhidrathonConfig` with stdout/stderr streams
2. **Interpreter Acquisition**: Gets or creates a `GhidrathonInterpreter` instance
3. **Script Execution**: Runs the Python script via `runScript(getSourceFile(), this)`
4. **Output Management**: Flushes all output streams to ensure console visibility
5. **Resource Cleanup**: Closes the interpreter to free resources

Sources: [src/main/java/ghidrathon/GhidrathonScript.java:26-57]()

## Output Stream Management

Ghidrathon integrates with Ghidra's console system to ensure Python script output appears in the appropriate console windows:

```mermaid
graph LR
    subgraph "Output Stream Flow"
        PythonScript["Python Script Output"]
        GhidrathonConfig["GhidrathonConfig"]
        ConsoleService["ConsoleService"]
        GhidraConsole["Ghidra Console Window"]
    end
    
    subgraph "Stream Sources"
        StdOutMethod["getStdOut()"]
        StdErrMethod["getStdErr()"]
        PluginTool["PluginTool"]
    end
    
    PythonScript --> GhidrathonConfig
    GhidrathonConfig --> ConsoleService
    ConsoleService --> GhidraConsole
    
    StdOutMethod --> ConsoleService
    StdErrMethod --> ConsoleService
    PluginTool --> ConsoleService
```

**Console Integration Architecture**

The output stream management ensures that:

- **Standard Output**: Python `print()` statements appear in Ghidra's console
- **Error Output**: Python exceptions and error messages are properly displayed
- **Fallback Handling**: If `ConsoleService` is unavailable, output goes to system streams

The implementation in [src/main/java/ghidrathon/GhidrathonScript.java:122-150]() provides both `getStdOut()` and `getStdErr()` methods that attempt to use Ghidra's `ConsoleService` before falling back to system streams.

Sources: [src/main/java/ghidrathon/GhidrathonScript.java:32-34](), [src/main/java/ghidrathon/GhidrathonScript.java:122-150]()

## Script State Management

The `runScript()` method provides advanced state management for executing scripts programmatically:

```mermaid
graph TD
    subgraph "State Management Flow"
        RunScriptCall["runScript(name, scriptState)"]
        FindScript["GhidraScriptUtil.findScriptByName()"]
        GetProvider["GhidraScriptUtil.getProvider()"]
        CreateInstance["provider.getScriptInstance()"]
        StateCheck["scriptState == state?"]
        UpdateState["updateStateFromVariables()"]
        ExecuteScript["Execute Python script"]
        LoadVariables["loadVariablesFromState()"]
    end
    
    subgraph "Script Resolution"
        ScriptName["Script name string"]
        ResourceFile["ResourceFile source"]
        ScriptProvider["GhidraScriptProvider"]
        ScriptInstance["GhidraScript instance"]
    end
    
    RunScriptCall --> FindScript
    FindScript --> ScriptName
    FindScript --> ResourceFile
    GetProvider --> ResourceFile
    GetProvider --> ScriptProvider
    CreateInstance --> ScriptProvider
    CreateInstance --> ScriptInstance
    StateCheck --> UpdateState
    ExecuteScript --> LoadVariables
```

**Advanced Script Execution Flow**

This method at [src/main/java/ghidrathon/GhidrathonScript.java:66-120]() supports:

- **Dynamic Script Loading**: Finding scripts by name rather than requiring file objects
- **State Synchronization**: Updating variables between script executions
- **Provider Detection**: Automatically determining the correct script provider
- **Recursive Execution**: Ghidrathon scripts can execute other Ghidrathon scripts

The state management ensures that script variables and Ghidra state remain consistent across script executions, enabling complex automation workflows.

Sources: [src/main/java/ghidrathon/GhidrathonScript.java:66-120]()

## Script Categorization

Ghidrathon scripts appear in the Script Manager under a dedicated category to help users organize their Python scripts:

The `getCategory()` method in [src/main/java/ghidrathon/GhidrathonScript.java:152-156]() returns `"Ghidrathon"`, ensuring all Python scripts created through Ghidrathon appear grouped together in the Script Manager's category tree.

Sources: [src/main/java/ghidrathon/GhidrathonScript.java:152-156]()

---

# Page: Headless Mode

# Headless Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [data/python/tests/test_pythonenv.py](data/python/tests/test_pythonenv.py)

</details>



This document covers how to execute Ghidrathon Python 3 scripts in Ghidra's headless analysis mode for automated binary analysis workflows. Headless mode enables batch processing, CI/CD integration, and server-side analysis without requiring a GUI.

For information about interactive Python console usage, see [Interactive Console](#5.1). For Script Manager integration, see [Script Manager Integration](#5.2).

## Purpose and Operation

Headless mode allows Ghidrathon to execute Python 3 scripts as part of Ghidra's `analyzeHeadless` command-line tool. This enables automated analysis workflows where Python scripts can process binaries, extract information, and generate reports without human interaction.

The headless mode execution leverages the same `GhidrathonScript` and `GhidrathonInterpreter` components used in interactive mode, but runs them in a command-line context with output directed to console logs.

**Headless Mode Execution Flow**

```mermaid
graph TD
    analyzeHeadless["analyzeHeadless command"] --> ImportBinary["Import target binary"]
    ImportBinary --> RunAnalysis["Run Ghidra analysis"]
    RunAnalysis --> PostScript1["Execute PostScript 1<br/>(-PostScript script1.py)"]
    PostScript1 --> PostScript2["Execute PostScript 2<br/>(-PostScript script2.py)"]
    PostScript2 --> PostScriptN["Execute PostScript N<br/>(-PostScript scriptN.py)"]
    PostScriptN --> SaveProject["Save project results"]
    SaveProject --> ExitCode["Return exit code"]
    
    PostScript1 --> GhidrathonScript1["GhidrathonScript instance"]
    PostScript2 --> GhidrathonScript2["GhidrathonScript instance"]
    PostScriptN --> GhidrathonScriptN["GhidrathonScript instance"]
    
    GhidrathonScript1 --> GhidrathonInterpreter
    GhidrathonScript2 --> GhidrathonInterpreter
    GhidrathonScriptN --> GhidrathonInterpreter
    
    GhidrathonInterpreter --> JepBridge["Jep bridge execution"]
    JepBridge --> PythonExecution["Python script execution"]
    PythonExecution --> ConsoleOutput["Console/log output"]
```

Sources: [README.md:77-98](), [.github/workflows/tests.yml:113-133]()

## Command Syntax and Parameters

The basic syntax for running Ghidrathon scripts in headless mode uses Ghidra's `analyzeHeadless` command with the `-PostScript` parameter:

```bash
analyzeHeadless <project_location> <project_name> -import <target_binary> -PostScript <python_script>
```

**Key Parameters:**

| Parameter | Description | Example |
|-----------|-------------|---------|
| `<project_location>` | Directory where Ghidra project will be created | `C:\Users\analyst\projects` |
| `<project_name>` | Name of the Ghidra project | `analysis_project` |
| `-import <target_binary>` | Binary file to analyze | `malware_sample.exe` |
| `-PostScript <python_script>` | Python script to execute after analysis | `extract_functions.py` |
| `-overwrite` | Overwrite existing project files | (optional flag) |

**Multiple Script Execution:**

Multiple Python scripts can be executed in sequence by specifying multiple `-PostScript` parameters:

```bash
analyzeHeadless project_dir test_project -import binary.exe -PostScript script1.py -PostScript script2.py
```

Sources: [README.md:82](), [.github/workflows/tests.yml:114](), [.github/workflows/tests.yml:129]()

## Configuration Requirements

Before running scripts in headless mode, Ghidrathon must be properly configured with the Python environment. The same configuration used for interactive mode applies to headless mode.

**Required Setup Steps:**

1. **Python Environment Configuration:** The `ghidrathon_configure.py` script must be run to set up the Python interpreter path
2. **Extension Installation:** Ghidrathon extension must be installed in the Ghidra installation
3. **Environment Variables:** Optional `GHIDRATHON_SAVE_PATH` can be set to specify configuration file location

**Configuration Verification in Headless Mode**

```mermaid
graph LR
    StartHeadless["analyzeHeadless execution"] --> CheckConfig["Check ghidrathon.save file"]
    CheckConfig --> LoadPythonConfig["Load Python interpreter path"]
    LoadPythonConfig --> InitializeJep["Initialize Jep bridge"]
    InitializeJep --> ExecuteScript["Execute Python script"]
    
    CheckConfigEnvVar["Check GHIDRATHON_SAVE_PATH"] --> CheckConfig
    DefaultPath["Default: <ghidra_install>/ghidrathon.save"] --> CheckConfig
    
    ExecuteScript --> Success["Script execution success"]
    ExecuteScript --> Failure["Configuration error"]
```

Sources: [.github/workflows/tests.yml:111](), [.github/workflows/tests.yml:121-124](), [README.md:37-42]()

## Script Execution Environment

When executing in headless mode, Python scripts have access to the same Ghidra API functionality as interactive scripts, including:

- `currentProgram()` - Access to the loaded binary
- `state()` - GhidraScript state information  
- All FlatProgramAPI methods
- Third-party Python modules (numpy, unicorn, angr, etc.)

**Script Output Handling:**

- Python `print()` statements appear in console output
- Exceptions and errors are logged to console
- Script can write files to disk for results
- Exit codes propagate to the analyzeHeadless process

**Example Script Structure:**

```python
# Python script executed via -PostScript parameter
def analyze_functions():
    program = currentProgram()
    function_manager = program.getFunctionManager()
    
    for function in function_manager.getFunctions(True):
        print(f"Function {function.getName()} @ {function.getEntryPoint()}: "
              f"{function.getBody().getNumAddresses()} addresses")

if __name__ == "__main__":
    analyze_functions()
```

Sources: [README.md:84-95](), [README.md:108-110]()

## Testing and CI/CD Integration

Ghidrathon's CI pipeline demonstrates comprehensive headless mode testing across multiple platforms and Python versions.

**CI Testing Workflow**

```mermaid
graph TB
    subgraph "CI Matrix Testing"
        OS["Operating Systems<br/>ubuntu-latest<br/>windows-latest<br/>macos-latest"]
        Python["Python Versions<br/>3.8, 3.12"]
        Ghidra["Ghidra Versions<br/>10.3.2, 11.0"]
    end
    
    subgraph "Test Execution Flow"
        SetupEnv["Setup test environment<br/>Install Python, Ghidra, Jep"]
        BuildGhidrathon["Build Ghidrathon extension"]
        ConfigurePython["Run ghidrathon_configure.py"]
        RunHeadlessTest["Execute analyzeHeadless with test scripts"]
        ValidateResults["Validate test output and files"]
    end
    
    subgraph "Test Scripts"
        HelloScript["hello.py<br/>Basic functionality test"]
        RunAllScript["runall.py<br/>Comprehensive test suite"]
        TestFiles["data/python/tests/*.py<br/>Unit test modules"]
    end
    
    OS --> SetupEnv
    Python --> SetupEnv
    Ghidra --> SetupEnv
    
    SetupEnv --> BuildGhidrathon
    BuildGhidrathon --> ConfigurePython
    ConfigurePython --> RunHeadlessTest
    
    HelloScript --> RunHeadlessTest
    RunAllScript --> RunHeadlessTest
    TestFiles --> RunAllScript
    
    RunHeadlessTest --> ValidateResults
```

**Test Command Structure:**

The CI pipeline uses this pattern for headless testing:

```bash
analyzeHeadless <workspace>/tmp/ghidra test \
  -Import <test_binary> \
  -overwrite \
  -PostScript <workspace>/data/python/tests/hello.py \
  -PostScript <workspace>/data/python/tests/runall.py > log.txt
```

**Result Validation:**

Tests verify successful execution by checking for specific output patterns in the log file and verifying that expected files are created.

Sources: [.github/workflows/tests.yml:113-133](), [data/python/tests/test_pythonenv.py:11]()

## Environment Variable Configuration

Headless mode supports the same environment variable configuration as interactive mode:

**GHIDRATHON_SAVE_PATH Configuration:**

```bash
# Linux/macOS
export GHIDRATHON_SAVE_PATH="/custom/path/to/config"
analyzeHeadless project_dir test -PostScript myscript.py

# Windows  
set GHIDRATHON_SAVE_PATH="C:\custom\path\to\config"
analyzeHeadless project_dir test -PostScript myscript.py
```

This allows headless execution environments to use custom configuration file locations, which is particularly useful in containerized or multi-user environments.

**Testing Both Configuration Modes:**

The CI pipeline tests both configuration scenarios:
1. Default configuration (GHIDRATHON_SAVE_PATH unset)
2. Custom path configuration (GHIDRATHON_SAVE_PATH set to temporary directory)

Sources: [.github/workflows/tests.yml:110-133](), [README.md:37-42]()

## Error Handling and Debugging

When Python scripts fail in headless mode, error information appears in the console output with identifiable patterns:

- Script execution errors include full Python stack traces
- Ghidrathon initialization failures provide diagnostic information
- Missing dependencies or configuration issues generate specific error messages

**Common Error Patterns:**

- Configuration file not found
- Python interpreter initialization failure  
- Missing Python modules or dependencies
- Script syntax errors or runtime exceptions

The CI testing validates successful execution by checking for specific success patterns like `"runall.py called exit with code 0"` in the output logs.

Sources: [.github/workflows/tests.yml:117](), [.github/workflows/tests.yml:132]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [data/python/tests/runall.py](data/python/tests/runall.py)
- [data/python/tests/test_pythonenv.py](data/python/tests/test_pythonenv.py)

</details>



This document covers the development and testing infrastructure for Ghidrathon, including the continuous integration pipeline, test execution framework, and quality assurance processes. This page focuses on the technical implementation of testing and development workflows.

For specific information about the testing framework implementation, see [Testing Framework](#6.1). For Python environment compatibility testing, see [Python Environment Testing](#6.2). For contributor guidelines and code standards, see [Contributing Guidelines](#6.3).

## CI/CD Pipeline Architecture

Ghidrathon uses GitHub Actions for continuous integration, with a comprehensive pipeline that validates code quality and functionality across multiple platforms and configurations.

### Continuous Integration Workflow

```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        trigger["Push/PR to main branch"]
        code_style["code_style job"]
        tests["tests job"]
    end
    
    subgraph "Code Quality Checks"
        isort["isort --profile black"]
        black["black -l 120 --check"]
        java_format["google-java-format"]
    end
    
    subgraph "Test Matrix"
        ghidra_versions["Ghidra 10.3.2 / 11.0"]
        python_versions["Python 3.8 / 3.12"] 
        os_matrix["ubuntu-latest, windows-latest, macos-latest"]
        jep_version["jep-4.2.0.jar"]
    end
    
    subgraph "Test Execution Steps"
        setup["Setup Java 17 + Gradle 7.3"]
        deps["Download Ghidra + Jep dependencies"]
        build["gradle -PGHIDRA_INSTALL_DIR"]
        install["Install Ghidrathon extension"]
        configure["ghidrathon_configure.py"]
        headless["analyzeHeadless with PostScript"]
    end
    
    subgraph "Test Validation"
        runall_py["runall.py test suite"]
        hello_py["hello.py integration test"]
        exit_code["Check exit code 0"]
        file_check["Verify hello.txt exists"]
    end
    
    trigger --> code_style
    code_style --> isort
    code_style --> black  
    code_style --> java_format
    code_style --> tests
    
    tests --> ghidra_versions
    tests --> python_versions
    tests --> os_matrix
    tests --> jep_version
    
    tests --> setup
    setup --> deps
    deps --> build
    build --> install
    install --> configure
    configure --> headless
    headless --> runall_py
    headless --> hello_py
    runall_py --> exit_code
    hello_py --> file_check
```

The CI pipeline implements a two-phase approach where code quality must pass before tests execute. The `code_style` job runs linting tools, while the `tests` job validates functionality across a comprehensive matrix of environments.

**Sources:** [.github/workflows/tests.yml:1-134]()

### Test Matrix Configuration

Ghidrathon tests against multiple configurations to ensure broad compatibility:

| Component | Versions/Platforms |
|-----------|-------------------|
| **Ghidra** | 10.3.2, 11.0 |
| **Python** | 3.8, 3.12 |
| **Operating Systems** | Ubuntu Latest, Windows Latest, macOS Latest |
| **Java** | 17 (Temurin) |
| **Gradle** | 7.3 |
| **Jep** | 4.2.0 |

The matrix generates 12 test combinations (2 Ghidra × 2 Python × 3 OS), with each configuration testing both scenarios where `GHIDRATHON_SAVE_PATH` environment variable is set and unset.

**Sources:** [.github/workflows/tests.yml:46-56]()

## Test Execution Framework

### Headless Test Execution

```mermaid
graph LR
    subgraph "Test Orchestration"
        analyzeHeadless["analyzeHeadless command"]
        import_binary["Import demangler_gnu_v2_24"]
        post_scripts["PostScript execution"]
    end
    
    subgraph "Python Test Scripts"
        hello_py["hello.py integration test"]
        runall_py["runall.py test runner"]
    end
    
    subgraph "Test Discovery and Execution"
        unittest_loader["unittest.TestLoader()"]
        test_discovery["loader.discover() pattern='test_*.py'"]
        test_runner["unittest.TextTestRunner"]
        test_results["wasSuccessful() exit code"]
    end
    
    subgraph "Test Modules"
        test_pythonenv["test_pythonenv.py"]
        test_other["test_*.py modules"]
    end
    
    analyzeHeadless --> import_binary
    import_binary --> post_scripts
    post_scripts --> hello_py
    post_scripts --> runall_py
    
    runall_py --> unittest_loader
    unittest_loader --> test_discovery
    test_discovery --> test_pythonenv
    test_discovery --> test_other
    test_pythonenv --> test_runner
    test_other --> test_runner
    test_runner --> test_results
```

Tests execute within Ghidra's headless analysis mode using the `analyzeHeadless` command. The framework imports a binary file and executes Python scripts via the `-PostScript` parameter.

**Sources:** [.github/workflows/tests.yml:114-129](), [data/python/tests/runall.py:22-32]()

### Test Runner Implementation

The `runall.py` script serves as the primary test harness, implementing a lightweight unittest-based framework:

```python
# Key components from runall.py
loader = unittest.TestLoader()
directory = str(pathlib.Path(__file__).resolve().parent)
suite = loader.discover(directory, pattern="test_*.py")
return 0 if unittest.TextTestRunner(verbosity=2, failfast=True).run(suite).wasSuccessful() else -1
```

The test runner uses Python's `unittest.TestLoader.discover()` method to automatically find and execute all test modules matching the `test_*.py` pattern. The `failfast=True` parameter ensures immediate termination on first failure.

**Sources:** [data/python/tests/runall.py:23-28]()

## Development Workflow

### Build and Installation Process

```mermaid
graph TD
    subgraph "Development Dependencies"
        java17["Java 17+ (Temurin)"]
        gradle73["Gradle 7.3"]
        python_reqs["requirements.txt dependencies"]
        ghidra_install["GHIDRA_INSTALL_DIR"]
    end
    
    subgraph "Build Process"
        gradle_build["gradle -PGHIDRA_INSTALL_DIR=path"]
        dist_creation["Generate dist/ directory"]
        zip_extension["Create Ghidrathon.zip"]
    end
    
    subgraph "Installation Steps"
        unzip_extension["Extract to Ghidra/Extensions/"]
        configure_script["python ghidrathon_configure.py"]
        save_file["Generate ghidrathon.save"]
    end
    
    subgraph "Test Configuration"
        env_unset["Test without GHIDRATHON_SAVE_PATH"]
        env_set["Test with GHIDRATHON_SAVE_PATH"]
        validation["Validate test results"]
    end
    
    java17 --> gradle_build
    gradle73 --> gradle_build
    python_reqs --> gradle_build
    ghidra_install --> gradle_build
    
    gradle_build --> dist_creation
    dist_creation --> zip_extension
    zip_extension --> unzip_extension
    unzip_extension --> configure_script
    configure_script --> save_file
    
    save_file --> env_unset
    save_file --> env_set
    env_unset --> validation
    env_set --> validation
```

**Sources:** [.github/workflows/tests.yml:96-108](), [.github/workflows/tests.yml:110-133]()

### Code Quality Standards

The development workflow enforces strict code quality standards through automated linting:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| **isort** | Python import sorting | `--profile black --length-sort --line-width 120` |
| **black** | Python code formatting | `-l 120 --check` |
| **google-java-format** | Java code formatting | `--dry-run --set-exit-if-changed` |

All code must pass these quality checks before tests execute. The tools use consistent line width limits (120 characters) and integrate with common development environments.

**Sources:** [.github/workflows/tests.yml:25-37]()

## Multi-Platform Testing

### Platform-Specific Configurations

Each operating system requires specific handling for dependency downloads and path management:

```mermaid
graph TB
    subgraph "Platform Handling"
        linux["ubuntu-latest"]
        windows["windows-latest"] 
        macos["macos-latest"]
    end
    
    subgraph "Download Methods"
        wget_unix["wget for Linux/macOS"]
        powershell_win["PowerShell for Windows"]
    end
    
    subgraph "Path Configurations"
        tmp_unix["GHIDRATHON_SAVE_PATH: /tmp/"]
        tmp_win["GHIDRATHON_SAVE_PATH: C:\\Temp\\"]
    end
    
    subgraph "Archive Handling"
        unzip_unix["unzip command"]
        tar_win["tar -xf for Windows"]
    end
    
    linux --> wget_unix
    macos --> wget_unix
    windows --> powershell_win
    
    linux --> tmp_unix
    macos --> tmp_unix
    windows --> tmp_win
    
    wget_unix --> unzip_unix
    powershell_win --> tar_win
```

The CI system accommodates platform differences in command availability, path separators, and archive extraction tools. Windows uses PowerShell commands (`Invoke-WebRequest`, `tar -xf`) while Unix-like systems use traditional tools (`wget`, `unzip`).

**Sources:** [.github/workflows/tests.yml:80-107]()

### Test Validation Logic

Test success validation occurs through multiple checks:

1. **Exit Code Validation**: Searches log output for `'runall.py called exit with code 0'`
2. **File System Validation**: Verifies `hello.txt` file creation
3. **Python Environment Validation**: Tests module imports and functionality

The validation logic uses Python inline scripts to parse log files and check file system state, ensuring robust test result verification across all platforms.

**Sources:** [.github/workflows/tests.yml:115-133]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [data/python/tests/runall.py](data/python/tests/runall.py)
- [data/python/tests/test_pythonenv.py](data/python/tests/test_pythonenv.py)

</details>



This document describes Ghidrathon's comprehensive testing framework, which ensures code quality, cross-platform compatibility, and functional correctness across multiple Python and Ghidra versions. The testing system includes automated CI/CD pipelines, Python unit tests, and code quality checks.

For information about Python environment testing specifically, see [Python Environment Testing](#6.2). For contributing guidelines including code style requirements, see [Contributing Guidelines](#6.3).

## CI/CD Pipeline Architecture

Ghidrathon uses GitHub Actions to run automated tests on every push and pull request. The pipeline validates code across multiple operating systems, Python versions, and Ghidra releases.

### Pipeline Structure

```mermaid
graph TB
    subgraph "Trigger Events"
        TriggerPush["Push to main branch"]
        TriggerPR["Pull Request to main"]
    end
    
    subgraph "Code Quality Stage"
        CodeStyle["code_style job"]
        IsortLint["isort linting"]
        BlackLint["black linting"] 
        JavaFmt["google-java-format"]
    end
    
    subgraph "Test Matrix"
        TestMatrix["tests job matrix"]
        Ubuntu["ubuntu-latest"]
        Windows["windows-latest"] 
        MacOS["macos-latest"]
        Python38["Python 3.8"]
        Python312["Python 3.12"]
        Ghidra1032["Ghidra 10.3.2"]
        Ghidra110["Ghidra 11.0"]
    end
    
    subgraph "Test Execution"
        BuildGhidrathon["Build with Gradle"]
        InstallExt["Install Extension"]
        ConfigSave["Configure ghidrathon.save"]
        RunHeadless["analyzeHeadless execution"]
        ValidateResults["Validate test results"]
    end
    
    TriggerPush --> CodeStyle
    TriggerPR --> CodeStyle
    CodeStyle --> IsortLint
    CodeStyle --> BlackLint
    CodeStyle --> JavaFmt
    
    IsortLint --> TestMatrix
    BlackLint --> TestMatrix  
    JavaFmt --> TestMatrix
    
    TestMatrix --> Ubuntu
    TestMatrix --> Windows
    TestMatrix --> MacOS
    
    Ubuntu --> BuildGhidrathon
    Windows --> BuildGhidrathon
    MacOS --> BuildGhidrathon
    
    BuildGhidrathon --> InstallExt
    InstallExt --> ConfigSave
    ConfigSave --> RunHeadless
    RunHeadless --> ValidateResults
```

Sources: [.github/workflows/tests.yml:1-134]()

### Test Matrix Configuration

The CI system tests against multiple combinations of environments:

| Component | Versions |
|-----------|----------|
| Operating Systems | Ubuntu Latest, Windows Latest, macOS Latest |
| Python Versions | 3.8, 3.12 |
| Ghidra Versions | 10.3.2, 11.0 |
| Jep Version | 4.2.0 |

Each combination runs identical test suites to ensure compatibility across the supported matrix.

Sources: [.github/workflows/tests.yml:46-56]()

## Test Execution Framework

### Headless Test Execution

Tests run using Ghidra's `analyzeHeadless` command, which allows automated execution without GUI dependencies:

```mermaid
graph LR
    subgraph "Test Setup"
        DownloadGhidra["Download Ghidra release"]
        DownloadJep["Download jep-4.2.0.jar"]
        BuildExt["Build Ghidrathon extension"]
        InstallExt["Install to Ghidra/Extensions/"]
    end
    
    subgraph "Configuration"
        RunConfigure["python ghidrathon_configure.py"]
        SaveFile["Generate ghidrathon.save"]
        SetEnvVar["Set GHIDRATHON_SAVE_PATH"]
    end
    
    subgraph "Headless Execution"
        AnalyzeHeadless["analyzeHeadless command"]
        ImportBinary["Import test binary"]
        PostScriptHello["Execute hello.py"]
        PostScriptRunall["Execute runall.py"]
    end
    
    subgraph "Validation"
        CheckLog["Check log for exit code 0"]
        CheckArtifacts["Verify hello.txt exists"]
    end
    
    DownloadGhidra --> BuildExt
    DownloadJep --> BuildExt
    BuildExt --> InstallExt
    InstallExt --> RunConfigure
    RunConfigure --> SaveFile
    SaveFile --> AnalyzeHeadless
    SetEnvVar --> AnalyzeHeadless
    
    AnalyzeHeadless --> ImportBinary
    ImportBinary --> PostScriptHello
    PostScriptHello --> PostScriptRunall
    PostScriptRunall --> CheckLog
    PostScriptRunall --> CheckArtifacts
```

Sources: [.github/workflows/tests.yml:113-133]()

### Test Runner Implementation

The `runall.py` script serves as the main test harness:

```mermaid
graph TB
    subgraph "Test Discovery"
        RunallScript["runall.py"]
        TestLoader["unittest.TestLoader"]
        DiscoverTests["discover() with pattern 'test_*.py'"]
        TestDirectory["data/python/tests/ directory"]
    end
    
    subgraph "Test Execution"
        TestSuite["unittest.TestSuite"]
        TextTestRunner["unittest.TextTestRunner"]
        VerboseOutput["verbosity=2, failfast=True"]
    end
    
    subgraph "Result Processing"
        WasSuccessful["wasSuccessful() check"]
        ExitCode0["Return 0 on success"]
        ExitCodeMinus1["Return -1 on failure"]
    end
    
    RunallScript --> TestLoader
    TestLoader --> DiscoverTests
    DiscoverTests --> TestDirectory
    TestDirectory --> TestSuite
    TestSuite --> TextTestRunner
    TextTestRunner --> VerboseOutput
    VerboseOutput --> WasSuccessful
    WasSuccessful --> ExitCode0
    WasSuccessful --> ExitCodeMinus1
```

Sources: [data/python/tests/runall.py:22-32]()

## Test Organization and Structure

### Test Discovery Pattern

Tests are organized using Python's `unittest` framework with automatic discovery:

- **Test Directory**: `data/python/tests/`
- **Test Pattern**: `test_*.py` files
- **Test Classes**: Inherit from `unittest.TestCase`
- **Test Methods**: Methods starting with `test_`

### Example Test Structure

The `test_pythonenv.py` demonstrates the test organization:

```python
class TestPythonEnv(unittest.TestCase):
    def test_packaging_tags(self):
        # Test implementation
```

Sources: [data/python/tests/test_pythonenv.py:17-22]()

### Test Configuration Scenarios

The CI pipeline tests two distinct configuration scenarios:

| Scenario | Description | Environment Variable |
|----------|-------------|---------------------|
| Default Configuration | Uses default save path location | `GHIDRATHON_SAVE_PATH` unset |
| Custom Configuration | Uses custom save path | `GHIDRATHON_SAVE_PATH` set to platform-specific temp directory |

Both scenarios run identical test suites to ensure configuration flexibility doesn't break functionality.

Sources: [.github/workflows/tests.yml:110-133]()

## Code Quality Checks

### Python Code Standards

The pipeline enforces Python code quality using:

- **isort**: Import statement sorting with `--profile black --length-sort --line-width 120`
- **black**: Code formatting with `--line-width 120`

### Java Code Standards

Java code quality is enforced using:

- **google-java-format**: Version 1.19.2 with `--dry-run --set-exit-if-changed` flags

Sources: [.github/workflows/tests.yml:25-37]()

## Running Tests Locally

### Prerequisites

To run tests locally, ensure you have:

1. Ghidra installation (version 10.3.2 or 11.0)
2. Python environment with requirements installed
3. Jep 4.2.0 library
4. Built Ghidrathon extension

### Local Test Execution

```bash
# Configure Ghidrathon
python util/ghidrathon_configure.py /path/to/ghidra -d

# Run tests via Ghidra headless
/path/to/ghidra/support/analyzeHeadless /tmp/test_project test \
    -Import /path/to/test/binary \
    -PostScript data/python/tests/hello.py \
    -PostScript data/python/tests/runall.py
```

### Test Result Validation

The test framework validates success by:

1. Checking for `"runall.py called exit with code 0"` in the log output
2. Verifying expected test artifacts exist (e.g., `hello.txt`)

Sources: [.github/workflows/tests.yml:115-118](), [.github/workflows/tests.yml:132-133]()

---

# Page: Python Environment Testing

# Python Environment Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/GhidrathonConfig.xml](data/GhidrathonConfig.xml)
- [data/python/tests/hello.py](data/python/tests/hello.py)
- [data/python/tests/test_cpython.py](data/python/tests/test_cpython.py)
- [data/python/tests/test_jepbridge.py](data/python/tests/test_jepbridge.py)

</details>



This document covers the testing infrastructure for validating Python environment setup and module compatibility within Ghidrathon. The testing framework ensures that the Python-Java bridge functions correctly and that third-party Python modules work as expected within the Ghidra environment.

For information about the broader testing framework and CI/CD processes, see [Testing Framework](#6.1). For development guidelines and contribution processes, see [Contributing Guidelines](#6.3).

## Test Architecture Overview

Ghidrathon's Python environment testing is organized into distinct categories that validate different aspects of the Python integration:

**Test Architecture**
```mermaid
graph TB
    subgraph "Test Execution Context"
        ScriptManager["Script Manager Execution"]
        HeadlessMode["Headless Mode Execution"]
    end
    
    subgraph "Test Categories"
        JepBridgeTests["TestJepBridge"]
        CPythonTests["TestCPython"] 
        ConfigTests["Configuration Tests"]
    end
    
    subgraph "Test Components"
        JepBridgeTests --> TypeInstance["test_type_instance()"]
        JepBridgeTests --> ScriptVars["test_ghidra_script_variables()"]
        JepBridgeTests --> ScriptMethods["test_ghidra_script_methods()"]
        JepBridgeTests --> ExcludedPackages["test_java_excluded_packages()"]
        JepBridgeTests --> ScriptState["test_ghidra_script_state()"]
        
        CPythonTests --> NumpyTest["test_numpy()"]
        
        ConfigTests --> XMLValidation["GhidrathonConfig.xml validation"]
    end
    
    subgraph "Validation Targets"
        JavaInterop["Java Object Interoperability"]
        GhidraAPI["Ghidra API Access"]
        PythonModules["Third-party Python Modules"]
        ConfigSystem["Configuration System"]
    end
    
    ScriptManager --> JepBridgeTests
    ScriptManager --> CPythonTests
    HeadlessMode --> JepBridgeTests
    HeadlessMode --> CPythonTests
    
    TypeInstance --> JavaInterop
    ScriptVars --> GhidraAPI
    ScriptMethods --> GhidraAPI
    ExcludedPackages --> ConfigSystem
    ScriptState --> GhidraAPI
    NumpyTest --> PythonModules
    XMLValidation --> ConfigSystem
```

Sources: [data/python/tests/test_jepbridge.py:1-75](), [data/python/tests/test_cpython.py:1-27](), [data/GhidrathonConfig.xml:1-8]()

## Jep Bridge Testing

The `TestJepBridge` class validates the core functionality of the Python-Java bridge through comprehensive test methods:

**Jep Bridge Test Components**
```mermaid
graph LR
    subgraph "TestJepBridge Test Methods"
        test_type_instance["test_type_instance()"]
        test_ghidra_script_variables["test_ghidra_script_variables()"]
        test_ghidra_script_methods["test_ghidra_script_methods()"]
        test_java_excluded_packages["test_java_excluded_packages()"]
        test_ghidra_script_state["test_ghidra_script_state()"]
    end
    
    subgraph "Custom Assertions"
        assertIsJavaObject["assertIsJavaObject()"]
        assertIsNotJavaObject["assertIsNotJavaObject()"]
    end
    
    subgraph "Validation Targets"
        JavaTypeSystem["Java Type System<br/>Date, Object, Serializable"]
        GhidraBuiltins["Ghidra Built-ins<br/>monitor(), state(), currentProgram()"]
        GhidraAPI["Ghidra API Methods<br/>getGhidraVersion(), getState()"]
        ExcludedPackages["Excluded Packages<br/>pdb module"]
        StateConsistency["State Consistency<br/>state() == getState()"]
    end
    
    test_type_instance --> JavaTypeSystem
    test_ghidra_script_variables --> GhidraBuiltins
    test_ghidra_script_methods --> GhidraAPI
    test_java_excluded_packages --> ExcludedPackages
    test_ghidra_script_state --> StateConsistency
    
    assertIsJavaObject --> test_ghidra_script_variables
    assertIsNotJavaObject --> test_java_excluded_packages
```

### Java Object Type Validation

The `test_type_instance()` method validates proper Java type inheritance and instance checking within the Python environment. It tests Java classes including `Date`, `Object`, `Serializable`, and `ProgramDB` to ensure Python's `isinstance()` and `issubclass()` functions work correctly with Java objects [data/python/tests/test_jepbridge.py:30-46]().

### Ghidra Script Variable Testing

The `test_ghidra_script_variables()` method validates that Ghidra script built-in variables are properly exposed as Java objects when called, but remain as Python callable objects when referenced without calling [data/python/tests/test_jepbridge.py:47-63](). 

| Variable | Called Result | Uncalled Result |
|----------|---------------|-----------------|
| `monitor()` | Java Object | Python Callable |
| `state()` | Java Object | Python Callable |
| `currentAddress()` | Java Object | Python Callable |
| `currentProgram()` | Java Object | Python Callable |
| `currentLocation()` | Java Object | Python Callable |
| `currentHighlight()` | Java Object | Python Callable |
| `currentSelection()` | Java Object | Python Callable |

### Custom Assertion Methods

The test class provides custom assertion methods for Java object validation:

- `assertIsJavaObject()` - Validates that an object is either `None` or an instance of `java.lang.Object` [data/python/tests/test_jepbridge.py:18-22]()
- `assertIsNotJavaObject()` - Validates that an object is not an instance of `java.lang.Object` [data/python/tests/test_jepbridge.py:24-28]()

Sources: [data/python/tests/test_jepbridge.py:17-75]()

## CPython Module Compatibility

The `TestCPython` class validates that standard Python modules and third-party packages function correctly within the Ghidrathon environment:

### Module Import Testing

The framework tests Python module compatibility with graceful handling of missing dependencies. The `test_numpy()` method demonstrates the testing pattern:

```python
def test_numpy(self):
    try:
        import numpy
        a = numpy.array(["cat", "dog"])
    except ImportError:
        warnings.warn("numpy module is not installed - ignoring test")
        pass
```

This approach allows tests to pass when optional dependencies are not available while still validating functionality when they are present [data/python/tests/test_cpython.py:19-27]().

**CPython Module Testing Pattern**
```mermaid
graph TD
    TestMethod["test_numpy()"] --> ImportAttempt["import numpy"]
    ImportAttempt --> |Success| ModuleTest["numpy.array() validation"]
    ImportAttempt --> |ImportError| Warning["warnings.warn()"]
    ModuleTest --> TestPass["Test Passes"]
    Warning --> TestPass
```

Sources: [data/python/tests/test_cpython.py:1-27]()

## Configuration Validation

The testing framework validates that the Ghidrathon configuration system properly excludes specified Java packages from Python import resolution. The `GhidrathonConfig.xml` file defines excluded packages:

```xml
<GHIDRATHON_CONFIG>
    <ARRAY NAME="JAVA_EXCLUDE_LIBS" TYPE="string">
        <A VALUE="pdb" />
    </ARRAY>
</GHIDRATHON_CONFIG>
```

The `test_java_excluded_packages()` method validates that excluded packages like `pdb` remain as Python modules rather than being resolved as Java objects [data/python/tests/test_jepbridge.py:68-72]().

Sources: [data/GhidrathonConfig.xml:1-8](), [data/python/tests/test_jepbridge.py:68-72]()

## Test Execution Requirements

All Python environment tests must be executed within the Ghidra context, either through:

1. **Script Manager Execution** - Running tests as Ghidra scripts through the Script Manager interface
2. **Headless Mode Execution** - Running tests in Ghidra's headless analysis mode for automated CI/CD

Tests cannot be run as standalone Python scripts because they require access to Ghidra's runtime environment and the initialized Jep bridge [data/python/tests/test_jepbridge.py:11](), [data/python/tests/test_cpython.py:11]().

### Simple Environment Validation

The `hello.py` script provides a minimal test for basic Jep functionality by creating a file with version information:

```python
import pathlib
import jep

path = pathlib.Path("hello.txt")
path.write_text(f"Hello from Jep {jep.__version__}", encoding="utf-8")
```

This validates that the Jep library is properly accessible and the Python environment can perform basic file operations [data/python/tests/hello.py:12-18]().

Sources: [data/python/tests/hello.py:1-18](), [data/python/tests/test_jepbridge.py:9-12](), [data/python/tests/test_cpython.py:9-12]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/tests/requirements.txt](data/python/tests/requirements.txt)
- [doc/contributing.md](doc/contributing.md)

</details>



This document outlines the code style requirements, development workflow, and quality standards for contributors to the Ghidrathon project. It covers formatting standards, linting tools, testing expectations, and the contribution process.

For information about running the test suite, see [Testing Framework](#6.1). For details about Python environment testing, see [Python Environment Testing](#6.2).

## Code Style Requirements

Ghidrathon maintains strict code formatting standards for both Python and Java components to ensure consistency across the codebase.

### Python Code Standards

All Python code must conform to the Black code style with specific configuration parameters:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | Line width: 120 characters |
| `isort` | Import sorting | Profile: black, length-sort enabled |

**Validation Commands:**
```bash
isort --profile black --length-sort --line-width 120 -c /path/to/src
black -l 120 -c /path/to/src
```

### Java Code Standards

Java source files must be formatted using Google Java Format:

| Tool | Version | Purpose |
|------|---------|---------|
| `google-java-format` | v1.19.2 | Java code formatting |

**Validation Command:**
```bash
find /path/to/src -name "*.java" -type f -print | xargs java -jar google-java-format-1.19.2-all-deps.jar --dry-run --set-exit-if-changed
```

Sources: [doc/contributing.md:7-18]()

## Development Workflow

### Pre-commit Quality Checks

#### Code Quality Pipeline

```mermaid
graph TD
    subgraph "Python Code Quality"
        PythonCode["Python Source Files"]
        IsortCheck["isort --profile black<br/>--length-sort --line-width 120"]
        BlackCheck["black -l 120"]
        PythonPass["Python Quality Check Passed"]
    end
    
    subgraph "Java Code Quality" 
        JavaCode["Java Source Files<br/>*.java"]
        GoogleJavaFormat["google-java-format-1.19.2<br/>--dry-run --set-exit-if-changed"]
        JavaPass["Java Quality Check Passed"]
    end
    
    subgraph "Testing Pipeline"
        TestRequirements["data/python/tests/requirements.txt<br/>numpy, packaging"]
        TestExecution["Test Suite Execution"]
        TestPass["All Tests Passed"]
    end
    
    subgraph "Contribution Ready"
        QualityGate["Quality Gate"]
        ReadyForPR["Ready for Pull Request"]
    end
    
    PythonCode --> IsortCheck
    IsortCheck --> BlackCheck
    BlackCheck --> PythonPass
    
    JavaCode --> GoogleJavaFormat
    GoogleJavaFormat --> JavaPass
    
    TestRequirements --> TestExecution
    TestExecution --> TestPass
    
    PythonPass --> QualityGate
    JavaPass --> QualityGate  
    TestPass --> QualityGate
    QualityGate --> ReadyForPR
```

Sources: [doc/contributing.md:13-18](), [data/python/tests/requirements.txt:1-2]()

### Component-Specific Development Guidelines

#### Core Components Development

```mermaid
graph TB
    subgraph "Java Components"
        GhidrathonPlugin["GhidrathonPlugin.java<br/>Main plugin entry point"]
        GhidrathonInterpreter["GhidrathonInterpreter.java<br/>Python execution manager"]
        GhidrathonScript["GhidrathonScript.java<br/>Script execution wrapper"] 
        GhidrathonConfig["GhidrathonConfig.java<br/>Configuration management"]
        GhidrathonConsoleInputThread["GhidrathonConsoleInputThread.java<br/>Console input handling"]
    end
    
    subgraph "Python Bridge Components"
        JepWrappers["jepwrappers.py<br/>Thread-safe state management"]
        JepEval["jepeval.py<br/>Statement evaluation"]
        JepRunScript["jeprunscript.py<br/>Script execution"]
        ConfigureScript["ghidrathon_configure.py<br/>Environment setup"]
    end
    
    subgraph "Development Standards"
        JavaFormat["Google Java Format<br/>v1.19.2 compliance"]
        PythonFormat["Black + isort<br/>120 char line width"]
        TestCoverage["Component test coverage<br/>Required for core changes"]
    end
    
    GhidrathonPlugin --> JavaFormat
    GhidrathonInterpreter --> JavaFormat
    GhidrathonScript --> JavaFormat
    GhidrathonConfig --> JavaFormat
    GhidrathonConsoleInputThread --> JavaFormat
    
    JepWrappers --> PythonFormat
    JepEval --> PythonFormat
    JepRunScript --> PythonFormat
    ConfigureScript --> PythonFormat
    
    JavaFormat --> TestCoverage
    PythonFormat --> TestCoverage
```

Sources: [doc/contributing.md:7-18]()

## Testing Requirements

### Test Dependencies

All test-related Python dependencies are specified in the test requirements file:

| Dependency | Purpose |
|------------|---------|
| `numpy` | Scientific computing support for testing |
| `packaging` | Version parsing and compatibility testing |

### Test Execution Standards

Contributors must ensure all existing tests pass before submitting changes. New features require corresponding test coverage, particularly for:

- Core interpreter functionality in `GhidrathonInterpreter`
- Python bridge components in `jepwrappers.py`
- Configuration management in `GhidrathonConfig`
- Script execution pathways in `GhidrathonScript`

Sources: [data/python/tests/requirements.txt:1-2]()

## Pull Request Process

### Code Review Checklist

| Requirement | Description |
|-------------|-------------|
| **Formatting** | All code passes linting checks without modifications |
| **Testing** | Existing tests pass, new features include tests |
| **Documentation** | Code changes include appropriate documentation updates |
| **Compatibility** | Changes maintain compatibility with supported Ghidra/Python versions |

### Quality Gates

Before submitting a pull request, ensure:

1. **Python Code Quality**: `isort` and `black` checks pass
2. **Java Code Quality**: `google-java-format` checks pass  
3. **Test Coverage**: All tests in the test suite execute successfully
4. **Build Verification**: Extension builds successfully from source

### Component Impact Assessment

When modifying core components, consider the impact on:

- **Jep Integration**: Changes to `GhidrathonInterpreter` may affect Python-Java bridge stability
- **Plugin Lifecycle**: Modifications to `GhidrathonPlugin` impact Ghidra integration
- **Configuration System**: Updates to configuration classes require compatibility verification
- **Console Functionality**: Changes to input/output handling need thorough testing

Sources: [doc/contributing.md:7-18]()

## Development Environment Setup

Contributors should set up their development environment with the required formatting tools before making changes. The linting configuration ensures consistency across different development environments and maintains code quality standards throughout the project.

Installation of required tools should precede any development work to prevent formatting issues during the contribution process.

Sources: [doc/contributing.md:1-19]()

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra_scripts/ghidrathon_example.py](ghidra_scripts/ghidrathon_example.py)

</details>



This page provides practical examples and common usage patterns for Ghidrathon users. It demonstrates how to use Ghidrathon's three main interfaces: the interactive console, script manager integration, and headless mode execution. For installation and setup instructions, see [Installation and Setup](#2). For architectural details about how these examples work internally, see [Core Architecture](#3) and [Python-Java Bridge](#4).

## User Interaction Patterns

Ghidrathon provides three primary ways for users to execute Python code within Ghidra, each suited for different workflows and use cases.

**Ghidrathon Execution Modes**
```mermaid
graph TB
    subgraph UserInterfaces["User Interface Entry Points"]
        InteractiveConsole["`GhidrathonPlugin`<br/>Interactive Console<br/>Window > Ghidrathon"]
        ScriptManager["`GhidrathonScript`<br/>Script Manager<br/>Create/Run Python Scripts"]
        HeadlessMode["`analyzeHeadless`<br/>Headless Execution<br/>Command Line"]
    end
    
    subgraph CoreComponents["Core Execution Components"]
        GhidrathonInterpreter["`GhidrathonInterpreter`<br/>Python Execution Engine"]
        JepBridge["`jepwrappers.py`<br/>Java-Python Bridge"]
        PythonEnv["`Python 3 Environment`<br/>Local Python Installation"]
    end
    
    subgraph GhidraAPIs["Available Ghidra APIs"]
        BuiltinFunctions["`currentProgram()`<br/>`state()`<br/>`monitor()`"]
        FlatProgramAPI["`FlatProgramAPI`<br/>`findBytes()`, `createFunction()`"]
        GhidraObjects["`Ghidra Java Objects`<br/>`BasicBlockModel`, `Listing`"]
    end
    
    InteractiveConsole --> GhidrathonInterpreter
    ScriptManager --> GhidrathonInterpreter
    HeadlessMode --> GhidrathonInterpreter
    
    GhidrathonInterpreter --> JepBridge
    JepBridge --> PythonEnv
    
    PythonEnv --> BuiltinFunctions
    PythonEnv --> FlatProgramAPI
    PythonEnv --> GhidraObjects
```

Sources: [README.md:65-98](), [ghidra_scripts/ghidrathon_example.py:1-31]()

## Interactive Console Usage

The interactive console provides immediate access to Python 3 with full Ghidra API integration. Access it through `Window > Ghidrathon` in Ghidra's interface.

**Basic Console Commands**
```python
# Access current program
program = currentProgram()
print(f"Program name: {program.getName()}")

# List functions
for func in program.getListing().getFunctions(True):
    print(f"Function: {func.getName()} at {hex(func.getEntryPoint().getOffset())}")

# Use monitor for long operations
if monitor().isCancelled():
    print("Operation cancelled by user")
```

**Console Integration Architecture**
```mermaid
graph LR
    subgraph GhidraUI["Ghidra UI Components"]
        WindowMenu["`Window Menu`<br/>Ghidrathon Option"]
        ConsoleWindow["`GhidrathonPlugin`<br/>Interactive Console Window"]
        GhidraConsole["`Ghidra Console`<br/>Output Display"]
    end
    
    subgraph Processing["Processing Layer"]
        InputThread["`GhidrathonConsoleInputThread`<br/>User Input Handler"]
        Interpreter["`GhidrathonInterpreter`<br/>Python Execution"]
        StateManager["`jepwrappers.py`<br/>Thread-safe State"]
    end
    
    subgraph PythonRuntime["Python Runtime"]
        PythonInterpreter["`Python 3 Interpreter`<br/>Embedded via Jep"]
        BuiltinScope["`__builtins__`<br/>Ghidra API Access"]
    end
    
    WindowMenu --> ConsoleWindow
    ConsoleWindow --> InputThread
    InputThread --> Interpreter
    Interpreter --> StateManager
    StateManager --> PythonInterpreter
    PythonInterpreter --> BuiltinScope
    PythonInterpreter --> GhidraConsole
```

Sources: [README.md:65-69]()

## Script Manager Integration

Ghidrathon integrates with Ghidra's Script Manager, allowing creation and execution of Python 3 scripts with `.py` extension.

**Example Script Structure**

The basic structure follows the pattern shown in [ghidrathon_example.py:1-31]():

```python
# Script header with metadata
# @author Your Name
# @category Python 3

# Import Ghidra classes directly
from ghidra.program.model.block import BasicBlockModel, SimpleBlockIterator

# Use Ghidra API functions as builtins
for func in currentProgram().getListing().getFunctions(True):
    # Access function properties
    block_count = 0
    
    # Work with Ghidra objects
    block_itr = SimpleBlockIterator(BasicBlockModel(currentProgram()), func.getBody(), monitor())
    while block_itr.hasNext():
        block_count += 1
        block_itr.next()
    
    # Print results
    print(f"Function {func.getName()}: {block_count} blocks")
```

**Script Execution Flow**
```mermaid
graph TD
    subgraph ScriptManager["Script Manager Interface"]
        CreateScript["`Create New Script`<br/>Select Python 3"]
        EditScript["`Script Editor`<br/>Edit .py file"]
        RunScript["`Run Script`<br/>Execute via GhidrathonScript"]
    end
    
    subgraph ExecutionEngine["Execution Engine"]
        GhidrathonScript["`GhidrathonScript`<br/>Script Wrapper"]
        RunMethod["`run() method`<br/>Script Entry Point"]
        JepRunScript["`jeprunscript.py`<br/>Script Execution Handler"]
    end
    
    subgraph RuntimeEnvironment["Runtime Environment"]
        ScriptState["`GhidraScript State`<br/>currentProgram(), state()"]
        PythonModules["`Python Modules`<br/>Import System"]
        OutputCapture["`Output Capture`<br/>Console Integration"]
    end
    
    CreateScript --> EditScript
    EditScript --> RunScript
    RunScript --> GhidrathonScript
    GhidrathonScript --> RunMethod
    RunMethod --> JepRunScript
    JepRunScript --> ScriptState
    JepRunScript --> PythonModules
    JepRunScript --> OutputCapture
```

Sources: [README.md:71-75](), [ghidra_scripts/ghidrathon_example.py:1-31]()

## Headless Mode Execution

Ghidrathon supports headless execution for automated analysis workflows using the `analyzeHeadless` command.

**Command Line Usage**

Based on the example in [README.md:82-96]():

```bash
analyzeHeadless /path/to/project example -process example.o -postScript ghidrathon_example.py
```

**Headless Execution Architecture**
```mermaid
graph TB
    subgraph CommandLine["Command Line Interface"]
        AnalyzeHeadless["`analyzeHeadless`<br/>Ghidra Headless Tool"]
        PostScriptArg["`-postScript`<br/>Python Script Parameter"]
        ScriptFile["`ghidrathon_example.py`<br/>User Script File"]
    end
    
    subgraph HeadlessEngine["Headless Analysis Engine"]
        HeadlessAnalyzer["`HeadlessAnalyzer`<br/>Ghidra Core Component"]
        ScriptManager["`Script Manager`<br/>Script Discovery"]
        GhidrathonScript["`GhidrathonScript`<br/>Python Script Handler"]
    end
    
    subgraph PythonExecution["Python Execution Context"]
        JepRunScript["`jeprunscript.py`<br/>Script Execution"]
        ProgramState["`Program State`<br/>Loaded Binary Context"]
        ConsoleOutput["`Console Output`<br/>stdout/stderr Capture"]
    end
    
    AnalyzeHeadless --> PostScriptArg
    PostScriptArg --> ScriptFile
    ScriptFile --> HeadlessAnalyzer
    HeadlessAnalyzer --> ScriptManager
    ScriptManager --> GhidrathonScript
    GhidrathonScript --> JepRunScript
    JepRunScript --> ProgramState
    JepRunScript --> ConsoleOutput
```

Sources: [README.md:77-98]()

## Working with Ghidra APIs

Ghidrathon provides seamless access to Ghidra's Java APIs through function calls rather than direct variable access.

**API Access Pattern**

Key difference from Java/Jython scripts noted in [README.md:108-110]():

| Java/Jython | Python 3 (Ghidrathon) | Purpose |
|--------------|------------------------|---------|
| `currentProgram` | `currentProgram()` | Access current program |
| `state` | `state()` | Access script state |
| `monitor` | `monitor()` | Access task monitor |

**Common API Usage Patterns**

```python
# Program analysis
program = currentProgram()
listing = program.getListing()
functions = listing.getFunctions(True)

# Memory operations
memory = program.getMemory()
bytes_data = getBytes(address, length)

# Function analysis
for func in functions:
    body = func.getBody()
    entry_point = func.getEntryPoint()
    
    # Basic block analysis
    block_model = BasicBlockModel(program)
    block_iterator = SimpleBlockIterator(block_model, body, monitor())
```

**API Integration Architecture**
```mermaid
graph LR
    subgraph PythonScript["Python Script Context"]
        UserCode["`User Python Code`<br/>Script Logic"]
        BuiltinCalls["`currentProgram()`<br/>`state()`, `monitor()`"]
        GhidraImports["`from ghidra.program.model`<br/>Java Class Imports"]
    end
    
    subgraph JepBridge["Jep Bridge Layer"]
        JepWrappers["`jepwrappers.py`<br/>API Wrapper Functions"]
        StateCache["`GhidrathonCachedGhidraState`<br/>Thread-local Cache"]
        FlatAPIWrapper["`flatprogramapi_wrapper`<br/>Method Delegation"]
    end
    
    subgraph GhidraCore["Ghidra Core APIs"]
        GhidraScript["`GhidraScript Instance`<br/>Java Object"]
        ProgramAPI["`Program`, `Listing`<br/>Core Interfaces"]
        FlatProgramAPI["`FlatProgramAPI`<br/>Utility Methods"]
    end
    
    UserCode --> BuiltinCalls
    UserCode --> GhidraImports
    BuiltinCalls --> JepWrappers
    JepWrappers --> StateCache
    StateCache --> GhidraScript
    GhidraImports --> ProgramAPI
    FlatAPIWrapper --> FlatProgramAPI
```

Sources: [README.md:107-110](), [ghidra_scripts/ghidrathon_example.py:13-30]()

## Third-Party Python Module Integration

One of Ghidrathon's key features is seamless integration with third-party Python modules, as mentioned in [README.md:100-104]().

**Module Integration Examples**

```python
# Using scientific computing libraries
import numpy as np
data_array = np.array(getBytes(address, size))

# Using analysis frameworks
import unicorn
uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)

# Using security analysis tools
import capa.main
rules = capa.main.get_rules(rule_path)
```

**Module Integration Flow**
```mermaid
graph TB
    subgraph PythonEnvironment["Python Environment"]
        LocalPython["`Local Python Installation`<br/>User's Python 3.8+"]
        VirtualEnv["`Virtual Environment`<br/>Optional Isolation"]
        PipModules["`pip install`<br/>Third-party Modules"]
    end
    
    subgraph GhidrathonRuntime["Ghidrathon Runtime"]
        JepIntegration["`Jep Integration`<br/>Python-in-Java Bridge"]
        ModuleImports["`import statements`<br/>Standard Python Imports"]
        GhidraAPIAccess["`Ghidra API Access`<br/>Built-in Functions"]
    end
    
    subgraph ExampleModules["Example Third-party Modules"]
        Numpy["`numpy`<br/>Scientific Computing"]
        Unicorn["`unicorn`<br/>CPU Emulation"]
        Capa["`capa`<br/>Capability Analysis"]
        Angr["`angr`<br/>Binary Analysis"]
    end
    
    LocalPython --> VirtualEnv
    VirtualEnv --> PipModules
    PipModules --> JepIntegration
    JepIntegration --> ModuleImports
    ModuleImports --> Numpy
    ModuleImports --> Unicorn
    ModuleImports --> Capa
    ModuleImports --> Angr
    ModuleImports --> GhidraAPIAccess
```

Sources: [README.md:100-104](), [README.md:24-25]()

## Common Workflow Patterns

**Analysis Script Template**

Typical structure for analysis scripts:

```python
# Import required Ghidra classes
from ghidra.program.model.block import BasicBlockModel
from ghidra.program.model.listing import Function

# Initialize analysis
program = currentProgram()
listing = program.getListing()

# Iterate through functions
for function in listing.getFunctions(True):
    if monitor().isCancelled():
        break
    
    # Perform analysis
    analyze_function(function)
    
    # Report results
    print(f"Analyzed {function.getName()}")

def analyze_function(func):
    # Function-specific analysis logic
    pass
```

**Error Handling Pattern**

```python
try:
    # Ghidra operations
    result = performAnalysis()
    if result is None:
        print("Analysis returned no results")
except Exception as e:
    print(f"Error during analysis: {e}")
    if monitor().isCancelled():
        print("Operation was cancelled")
```

Sources: [ghidra_scripts/ghidrathon_example.py:15-30](), [README.md:107-110]()

---

# Page: Basic Examples

# Basic Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_scripts/ghidrathon_example.py](ghidra_scripts/ghidrathon_example.py)

</details>



This page demonstrates simple examples of Ghidrathon functionality and API usage patterns. These examples show how to write Python scripts that access Ghidra's APIs and interact with binary analysis data. For advanced integration with third-party Python libraries, see [Advanced Integration](#7.2). For information about running scripts in different environments, see [Interactive Console](#5.1), [Script Manager Integration](#5.2), and [Headless Mode](#5.3).

## Running Basic Examples

Ghidrathon provides example scripts that demonstrate core functionality. The primary example script shows how to analyze functions and count their basic blocks and instructions using Ghidra's program model APIs.

### Example Script Execution Flow

```mermaid
graph TD
    UserScript["User Python Script<br/>ghidrathon_example.py"] --> BuiltinFunctions["Built-in Functions<br/>currentProgram(), monitor()"]
    BuiltinFunctions --> GhidraAPIs["Ghidra Java APIs<br/>Program.getListing()<br/>FunctionManager.getFunctions()"]
    GhidraAPIs --> ProgramModel["Program Model Objects<br/>Function, BasicBlock, Instruction"]
    ProgramModel --> Analysis["Analysis Logic<br/>Block counting, Instruction counting"]
    Analysis --> Output["Console Output<br/>print() statements"]
    
    JepBridge["Jep Bridge Layer"] --> BuiltinFunctions
    JepBridge --> GhidraAPIs
```

**Script Execution in Ghidrathon Environment**

Sources: [ghidra_scripts/ghidrathon_example.py:1-31]()

## Function Analysis Example

The included example script demonstrates fundamental Ghidrathon patterns by analyzing functions in the current program. The script iterates through all functions and calculates basic block and instruction counts.

### Core API Access Pattern

| Built-in Function | Purpose | Returns |
|------------------|---------|---------|
| `currentProgram()` | Access the currently loaded program | `Program` object |
| `monitor()` | Get task monitor for long operations | `TaskMonitor` object |
| `state()` | Access current script state | `GhidraState` object |

### Example Script Breakdown

The example script in [ghidra_scripts/ghidrathon_example.py:15-30]() demonstrates several key patterns:

1. **Function Iteration**: Uses `currentProgram().getListing().getFunctions(True)` to iterate through all functions
2. **Basic Block Analysis**: Creates a `BasicBlockModel` and `SimpleBlockIterator` to count blocks
3. **Instruction Counting**: Uses `getListing().getInstructions()` to count instructions in function bodies
4. **Output Generation**: Uses Python's `print()` function to display results in Ghidra's console

```mermaid
graph LR
    PythonScript["ghidrathon_example.py"] --> FunctionListing["currentProgram().getListing()"]
    FunctionListing --> FunctionIterator["getFunctions(True)"]
    FunctionIterator --> BasicBlockModel["BasicBlockModel(currentProgram())"]
    BasicBlockModel --> SimpleBlockIterator["SimpleBlockIterator(model, body, monitor())"]
    SimpleBlockIterator --> BlockCount["Block counting loop"]
    
    FunctionListing --> InstructionListing["getInstructions(func.getBody(), True)"]
    InstructionListing --> InstructionCount["len(tuple(...))"]
    
    BlockCount --> PrintOutput["print(f'Function {name} @ {addr}...')"]
    InstructionCount --> PrintOutput
```

**Data Flow in Function Analysis Script**

Sources: [ghidra_scripts/ghidrathon_example.py:15-30]()

## Common Usage Patterns

### Accessing Program Data

Ghidrathon scripts typically start by accessing the current program and its components:

- `currentProgram()` - Returns the `Program` object representing the loaded binary
- `currentProgram().getListing()` - Returns the `Listing` object for accessing functions, instructions, and data
- `currentProgram().getMemory()` - Returns the `Memory` object for memory operations

### Iteration Patterns

Common iteration patterns in Ghidrathon scripts include:

1. **Function Iteration**: `currentProgram().getListing().getFunctions(True)` 
2. **Instruction Iteration**: `currentProgram().getListing().getInstructions(addressSet, forward)`
3. **Basic Block Iteration**: Using `SimpleBlockIterator` with a `BasicBlockModel`

### Output and Monitoring

Scripts can provide user feedback through:

- `print()` statements that appear in Ghidra's console
- `monitor()` for long-running operations to show progress
- Exception handling for error reporting

```mermaid
graph TD
    subgraph "Python Script Context"
        ScriptCode["User Python Code<br/>for func in currentProgram().getListing().getFunctions(True):"]
        PrintStatements["print() calls"]
        MonitorAccess["monitor() usage"]
    end
    
    subgraph "Ghidrathon Bridge"
        JepWrappers["jepwrappers.py<br/>Thread-safe state management"]
        BuiltinInjection["Built-in function injection<br/>currentProgram, monitor, state"]
    end
    
    subgraph "Ghidra Java Objects"
        ProgramObject["Program instance"]
        ListingManager["Listing manager"]
        FunctionManager["Function manager"]
        TaskMonitor["TaskMonitor instance"]
    end
    
    subgraph "Output Systems"
        GhidraConsole["Ghidra Console Window"]
        LoggingSystem["Ghidra Logging System"]
    end
    
    ScriptCode --> JepWrappers
    JepWrappers --> BuiltinInjection
    BuiltinInjection --> ProgramObject
    BuiltinInjection --> TaskMonitor
    
    ProgramObject --> ListingManager
    ListingManager --> FunctionManager
    
    PrintStatements --> GhidraConsole
    MonitorAccess --> TaskMonitor
    TaskMonitor --> LoggingSystem
```

**Integration Between Python Scripts and Ghidra's Object Model**

Sources: [ghidra_scripts/ghidrathon_example.py:15-31]()

## Script Development Guidelines

### Import Statements

Python scripts in Ghidrathon can import both standard Python modules and Ghidra's Java classes. The example demonstrates importing from `ghidra.program.model.block`:

```python
from ghidra.program.model.block import BasicBlockModel, SimpleBlockIterator
```

### Error Handling

Scripts should handle potential exceptions when working with Ghidra objects, particularly when iterating through program data or accessing memory regions.

### Performance Considerations

For scripts that process large amounts of data:
- Use the `monitor()` function to check for user cancellation
- Consider batch processing for large datasets
- Cache frequently accessed objects when possible

Sources: [ghidra_scripts/ghidrathon_example.py:1-31]()

---

# Page: Advanced Integration

# Advanced Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ghidrathon_script.png](data/ghidrathon_script.png)
- [data/ghidrathon_unicorn.png](data/ghidrathon_unicorn.png)

</details>



This page covers advanced integration patterns for using sophisticated third-party Python libraries within Ghidrathon. This includes CPU emulation engines, binary analysis frameworks, machine learning libraries, and other complex Python packages that require deep integration with Ghidra's data structures and APIs. For basic scripting examples, see [Basic Examples](#7.1). For general Python-Java bridge concepts, see [Python-Java Bridge](#4).

## Integration Architecture Overview

Advanced third-party library integration in Ghidrathon operates through a multi-layered architecture that bridges Python library functionality with Ghidra's Java-based APIs and data structures.

```mermaid
graph TB
    subgraph "Third-Party Python Libraries"
        UnicornEngine["unicorn<br/>CPU Emulation"]
        CapaFramework["capa<br/>Malware Analysis"]
        AngrFramework["angr<br/>Binary Analysis"]
        NumpyLib["numpy<br/>Numerical Computing"]
        CustomLibs["Custom Libraries"]
    end
    
    subgraph "Ghidrathon Integration Layer"
        JepWrappers["jepwrappers.py<br/>State Management"]
        GhidraBuiltins["Ghidra Builtins<br/>currentProgram(), state()"]
        APIWrappers["API Wrapper Functions<br/>flatprogramapi_wrapper"]
        ThreadManagement["Thread-Local Context<br/>GhidrathonCachedGhidraState"]
    end
    
    subgraph "Ghidra Core APIs"
        FlatProgramAPI["FlatProgramAPI<br/>findBytes(), getInstructionAt()"]
        ProgramAPI["Program API<br/>Memory, Listing, SymbolTable"]
        DataTypeManager["DataTypeManager<br/>Type Information"]
        AddressFactory["AddressFactory<br/>Address Management"]
    end
    
    subgraph "Ghidra Data Structures"
        MemoryBlocks["Memory Blocks"]
        InstructionData["Instruction Data"]
        FunctionData["Function Metadata"]
        SymbolData["Symbol Information"]
    end
    
    %% Integration flow
    UnicornEngine --> JepWrappers
    CapaFramework --> JepWrappers
    AngrFramework --> JepWrapters
    NumpyLib --> JepWrappers
    CustomLibs --> JepWrappers
    
    JepWrappers --> GhidraBuiltins
    GhidraBuiltins --> APIWrappers
    APIWrappers --> ThreadManagement
    
    ThreadManagement --> FlatProgramAPI
    FlatProgramAPI --> ProgramAPI
    ProgramAPI --> DataTypeManager
    DataTypeManager --> AddressFactory
    
    FlatProgramAPI --> MemoryBlocks
    ProgramAPI --> InstructionData
    ProgramAPI --> FunctionData
    ProgramAPI --> SymbolData
    
    style JepWrappers fill:#f9f9f9
    style ThreadManagement fill:#f9f9f9
```

**Ghidrathon Advanced Integration Architecture**

This architecture enables third-party libraries to access Ghidra's program analysis data through the `jepwrappers.py` state management system, which provides thread-safe access to Ghidra APIs and maintains proper context isolation between different Python execution contexts.

Sources: [README.md:108-110]()

## Data Flow Patterns for Complex Libraries

Advanced Python libraries typically require bidirectional data flow with Ghidra, where library computations inform Ghidra analysis and Ghidra data feeds into library algorithms.

```mermaid
graph LR
    subgraph "CPU Emulation Pattern"
        UnicornEngine["Unicorn Engine"]
        MemoryState["Memory State<br/>uc.mem_write()"]
        RegisterState["Register State<br/>uc.reg_write()"]
        EmulationLoop["Emulation Loop<br/>uc.emu_start()"]
    end
    
    subgraph "Ghidrathon Bridge"
        MemoryExtraction["Memory Extraction<br/>currentProgram().getMemory()"]
        InstructionParsing["Instruction Parsing<br/>getInstructionAt()"]
        StateSync["State Synchronization<br/>jepwrappers context"]
    end
    
    subgraph "Ghidra Program Data"
        ProgramMemory["Program Memory<br/>MemoryBlock objects"]
        InstructionStream["Instruction Stream<br/>Instruction objects"]
        FunctionBounds["Function Boundaries<br/>Function objects"]
    end
    
    %% Data extraction flow
    ProgramMemory --> MemoryExtraction
    InstructionStream --> InstructionParsing
    FunctionBounds --> InstructionParsing
    
    %% Bridge to emulation
    MemoryExtraction --> MemoryState
    InstructionParsing --> RegisterState
    StateSync --> EmulationLoop
    
    %% Emulation execution
    MemoryState --> UnicornEngine
    RegisterState --> UnicornEngine
    UnicornEngine --> EmulationLoop
    
    %% Results back to Ghidra
    EmulationLoop --> StateSync
    StateSync --> InstructionParsing
    InstructionParsing --> InstructionStream
```

**CPU Emulation Integration Data Flow**

This pattern demonstrates how CPU emulation libraries like Unicorn Engine extract memory and instruction data from Ghidra's program representation, perform emulation computations, and synchronize results back to inform further analysis.

Sources: [README.md:102-104]()

## Thread-Safe Library Integration

Complex Python libraries often use threading or require thread-local state management. Ghidrathon's integration layer handles this through specialized state caching and context management.

```mermaid
graph TB
    subgraph "Python Library Threads"
        LibraryThread1["Library Worker Thread 1"]
        LibraryThread2["Library Worker Thread 2"] 
        MainThread["Main Execution Thread"]
    end
    
    subgraph "Ghidrathon State Management"
        ThreadLocalCache["GhidrathonCachedGhidraState<br/>Thread-local state storage"]
        StateValidator["State Validation<br/>Context consistency checks"]
        LockManager["Lock Management<br/>Thread synchronization"]
    end
    
    subgraph "Ghidra API Access"
        SafeAPIWrapper["Thread-Safe API Wrapper<br/>Synchronized access methods"]
        GhidraState["GhidraState<br/>currentProgram, currentAddress"]
        APICallQueue["API Call Queue<br/>Serialized operations"]
    end
    
    %% Threading flow
    LibraryThread1 --> ThreadLocalCache
    LibraryThread2 --> ThreadLocalCache
    MainThread --> ThreadLocalCache
    
    ThreadLocalCache --> StateValidator
    StateValidator --> LockManager
    LockManager --> SafeAPIWrapper
    
    SafeAPIWrapper --> GhidraState
    GhidraState --> APICallQueue
    APICallQueue --> SafeAPIWrapper
```

**Thread-Safe Integration Architecture**

The `GhidrathonCachedGhidraState` system ensures that multiple Python library threads can safely access Ghidra's APIs without corruption or race conditions, critical for libraries like angr that use extensive multithreading.

Sources: [README.md:108-110]()

## Binary Analysis Framework Integration

Advanced binary analysis frameworks like angr and capa require deep integration with Ghidra's program model and analysis results.

```mermaid
graph TD
    subgraph "Analysis Framework (angr/capa)"
        ProjectSetup["Project Initialization<br/>angr.Project()"]
        CFGExtraction["Control Flow Graph<br/>cfg = project.analyses.CFG()"]
        StaticAnalysis["Static Analysis<br/>Capability detection"]
        SymbolicExecution["Symbolic Execution<br/>SimulationManager"]
    end
    
    subgraph "Ghidra Program Model"
        ProgramDatabase["Program Database<br/>currentProgram()"]
        FunctionManager["Function Manager<br/>getFunctionManager()"]
        MemoryMap["Memory Map<br/>getMemory()"]
        SymbolTable["Symbol Table<br/>getSymbolTable()"]
    end
    
    subgraph "Data Translation Layer"
        AddressTranslation["Address Translation<br/>Ghidra -> Framework"]
        CFGMapping["CFG Mapping<br/>Function boundaries"]
        MetadataSync["Metadata Synchronization<br/>Symbols, comments"]
        ResultImport["Result Import<br/>Framework -> Ghidra"]
    end
    
    %% Extraction flow
    ProgramDatabase --> AddressTranslation
    FunctionManager --> CFGMapping
    MemoryMap --> AddressTranslation
    SymbolTable --> MetadataSync
    
    %% Translation to framework
    AddressTranslation --> ProjectSetup
    CFGMapping --> CFGExtraction
    MetadataSync --> StaticAnalysis
    
    %% Framework analysis
    ProjectSetup --> CFGExtraction
    CFGExtraction --> StaticAnalysis
    StaticAnalysis --> SymbolicExecution
    
    %% Results back to Ghidra
    SymbolicExecution --> ResultImport
    StaticAnalysis --> ResultImport
    ResultImport --> MetadataSync
    MetadataSync --> SymbolTable
```

**Binary Analysis Framework Integration Pattern**

This pattern shows how complex analysis frameworks extract Ghidra's program model data, perform sophisticated analysis computations, and import results back into Ghidra's database for visualization and further analysis.

Sources: [README.md:8](), [README.md:102-104]()

## Memory and Performance Considerations

Advanced library integration requires careful memory management and performance optimization due to the overhead of the Python-Java bridge and potential memory usage of sophisticated analysis libraries.

| Integration Aspect | Consideration | Implementation Pattern |
|-------------------|---------------|----------------------|
| Memory Management | Large datasets crossing Python-Java boundary | Chunked data transfer, lazy evaluation |
| Object Lifecycle | Python object references to Java objects | Explicit cleanup, context managers |
| Performance Optimization | Frequent API calls | Batch operations, caching strategies |
| Threading Overhead | Context switching between Python and Java | Thread pooling, async patterns |
| State Consistency | Multiple libraries modifying Ghidra state | Transaction-like operations, rollback |

**Advanced Integration Performance Considerations**

These patterns are implemented through the `jepwrappers.py` state management system and the `GhidrathonInterpreter`'s execution context management.

Sources: [README.md:114-116]()

## Configuration for Advanced Libraries

Complex Python libraries often require specific configuration and environment setup that must be coordinated with Ghidrathon's configuration system.

```mermaid
graph LR
    subgraph "Library Requirements"
        NativeLibs["Native Dependencies<br/>libcapstone, libunicorn"]
        PythonPackages["Python Packages<br/>requirements.txt"]
        EnvironmentVars["Environment Variables<br/>PATH, LD_LIBRARY_PATH"]
    end
    
    subgraph "Ghidrathon Configuration"
        ConfigScript["ghidrathon_configure.py<br/>Setup automation"]
        SaveFile["ghidrathon.save<br/>Python path configuration"]
        XMLConfig["GhidrathonConfig.xml<br/>Module exclusions"]
    end
    
    subgraph "Runtime Environment"
        JepLibrary["Jep Library v4.2.0<br/>Python-Java bridge"]
        PythonInterpreter["Python Interpreter<br/>Configured environment"]
        LibraryLoader["Library Loader<br/>Dynamic loading"]
    end
    
    %% Configuration flow
    NativeLibs --> ConfigScript
    PythonPackages --> ConfigScript
    EnvironmentVars --> ConfigScript
    
    ConfigScript --> SaveFile
    ConfigScript --> XMLConfig
    SaveFile --> JepLibrary
    XMLConfig --> JepLibrary
    
    JepLibrary --> PythonInterpreter
    PythonInterpreter --> LibraryLoader
    LibraryLoader --> NativeLibs
```

**Advanced Library Configuration Flow**

The configuration system ensures that complex Python libraries with native dependencies are properly integrated into Ghidrathon's execution environment through the `ghidrathon_configure.py` script and associated configuration files.

Sources: [README.md:32-42](), [README.md:55-61]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/jeputils.py](data/python/jeputils.py)
- [util/ghidrathon_configure.py](util/ghidrathon_configure.py)

</details>



This page provides solutions for common issues encountered when installing, configuring, and using Ghidrathon. It covers problems with the Python-Java bridge, environment setup, plugin loading, and runtime errors. For installation instructions, see [Installation and Setup](#2). For configuration details, see [Configuration Script](#2.2).

## Configuration Issues

### Jep Version Mismatch

The most common configuration issue is an incompatible Jep version. Ghidrathon requires exactly Jep version 4.2.0.

**Symptoms:**
- Configuration script fails with "Jep version is not supported" error
- Plugin fails to load in Ghidra
- Import errors when running Python scripts

**Solution:**
The configuration script validates the Jep version by checking [util/ghidrathon_configure.py:57-62]():
```
pip uninstall jep
pip install jep==4.2.0
python ghidrathon_configure.py /path/to/ghidra
```

### Python Environment Detection

**Symptoms:**
- "sys.executable value is not valid" error
- "sys.base_prefix value is not valid" error
- Configuration script cannot find Python interpreter

**Diagnosis Flow:**

```mermaid
graph TD
    Start["Configuration Script Started"] --> CheckJep["Check Jep Installation"]
    CheckJep --> JepOK{"Jep Found?"}
    JepOK -->|No| JepError["Error: Jep not installed"]
    JepOK -->|Yes| CheckVersion["Validate Jep Version"]
    CheckVersion --> VersionOK{"Version 4.2.0?"}
    VersionOK -->|No| VersionError["Error: Wrong Jep version"]
    VersionOK -->|Yes| CheckPython["Check sys.executable"]
    CheckPython --> PythonOK{"Valid executable?"}
    PythonOK -->|No| PythonError["Error: Invalid Python path"]
    PythonOK -->|Yes| CheckHome["Check sys.base_prefix"]
    CheckHome --> HomeOK{"Valid home dir?"}
    HomeOK -->|No| HomeError["Error: Invalid Python home"]
    HomeOK -->|Yes| WriteSave["Write ghidrathon.save"]
    WriteSave --> Success["Configuration Complete"]
```

**Solution:**
Verify your Python installation by running the configuration script with debug mode [util/ghidrathon_configure.py:37-38]():
```
python ghidrathon_configure.py -d /path/to/ghidra
```

Sources: [util/ghidrathon_configure.py:74-94]()

### Save File Path Issues

**Symptoms:**
- "Failed to write to save file" error
- Configuration appears successful but Ghidra doesn't recognize Python environment

**Common Causes:**
1. Insufficient permissions to write to Ghidra directory
2. Invalid `GHIDRATHON_SAVE_PATH` environment variable
3. Save file corrupted or in wrong format

**Solution:**
The save file location is determined by [util/ghidrathon_configure.py:97-124]():
- If `GHIDRATHON_SAVE_PATH` is set, uses that directory
- Otherwise, uses Ghidra installation directory
- File is always named `ghidrathon.save`

Verify permissions and check the save file contains valid JSON:
```
cat /path/to/ghidrathon.save
```

Sources: [util/ghidrathon_configure.py:21-22](), [util/ghidrathon_configure.py:97-124]()

## Runtime Errors

### Environment Information Logging

When runtime errors occur, Ghidrathon automatically logs environment details to help with debugging. The logging system captures [data/python/jeputils.py:14-23]():

- Python version
- System architecture 
- Operating system
- Ghidra version
- Java version
- Ghidrathon plugin version
- Jep version

**Environment Logging Flow:**

```mermaid
graph LR
    Exception["Runtime Exception"] --> CheckType["Check Exception Type"]
    CheckType --> AllowedType{"RuntimeError or OSError?"}
    AllowedType -->|Yes| LogDetails["Log Environment Details"]
    AllowedType -->|No| Skip["Skip Logging"]
    LogDetails --> OutputStderr["Output to stderr"]
    OutputStderr --> SystemInfo["Python, OS, Arch versions"]
    SystemInfo --> JavaInfo["Ghidra, Java versions"]
    JavaInfo --> PluginInfo["Ghidrathon, Jep versions"]
```

Sources: [data/python/jeputils.py:8-24]()

### Plugin Loading Failures

**Symptoms:**
- Ghidrathon plugin not visible in Ghidra's plugin manager
- "Python interpreter not found" errors
- Console shows Java exceptions related to Jep initialization

**Diagnosis:**
1. Verify `ghidrathon.save` file exists and contains valid JSON
2. Check that Python executable path in save file is still valid
3. Ensure Jep library is accessible from the configured Python environment
4. Verify Ghidra has read permissions for the save file

**Solution:**
Re-run the configuration script to regenerate the save file:
```
python ghidrathon_configure.py /path/to/ghidra
```

## Environment Problems

### Python Path and Module Issues

**Symptoms:**
- Import errors for Python modules
- "No module named 'jep'" errors in Ghidra console
- Python scripts fail to access third-party libraries

**Root Cause Analysis:**

```mermaid
graph TD
    ImportError["Python Import Error"] --> CheckSaveFile["Check ghidrathon.save"]
    CheckSaveFile --> SaveValid{"Save file valid?"}
    SaveValid -->|No| ReconfigSave["Reconfigure Ghidrathon"]
    SaveValid -->|Yes| CheckPythonPath["Check Python executable path"]
    CheckPythonPath --> PathValid{"Executable exists?"}
    PathValid -->|No| ReconfigPath["Update Python path"]
    PathValid -->|Yes| CheckJepInstall["Check Jep in Python environment"]
    CheckJepInstall --> JepInstalled{"Jep available?"}
    JepInstalled -->|No| InstallJep["Install Jep 4.2.0"]
    JepInstalled -->|Yes| CheckModules["Check module installation"]
    CheckModules --> ModulesOK{"Required modules available?"}
    ModulesOK -->|No| InstallModules["Install missing modules"]
    ModulesOK -->|Yes| CheckPermissions["Check file permissions"]
```

**Solution:**
1. Verify the Python environment specified in `ghidrathon.save` is correct
2. Test Jep installation independently:
   ```
   python -c "import jep; print(jep.__version__)"
   ```
3. Install missing modules in the correct Python environment
4. Re-run configuration if Python installation has changed

Sources: [util/ghidrathon_configure.py:40-45]()

### System Architecture Mismatches

**Symptoms:**
- Native library loading errors
- "Unsupported architecture" messages
- Jep initialization failures

**Common Causes:**
- 32-bit vs 64-bit mismatch between Java and Python
- Different architectures between Jep native library and system
- Missing native dependencies

**Solution:**
Verify architecture consistency:
```
java -version
python -c "import platform; print(platform.machine())"
python -c "import jep; jep.Jep()"  # Test Jep loading
```

## Plugin Integration Issues

### Console and Script Manager Integration

**Symptoms:**
- Ghidrathon console not appearing in Ghidra
- Python scripts not executing through Script Manager
- Missing menu items or toolbar buttons

**Troubleshooting Steps:**
1. Verify plugin is enabled in Plugin Manager
2. Check Ghidra console for initialization errors
3. Restart Ghidra after configuration changes
4. Verify plugin installation in correct Ghidra Extensions directory

### Debugging Tips

**Enable Debug Logging:**
Run configuration script with debug flag to see detailed information [util/ghidrathon_configure.py:37-38]():
```
python ghidrathon_configure.py -d /path/to/ghidra
```

**Verify Environment Variables:**
Check Python configuration details [util/ghidrathon_configure.py:135-143]():
- `sys.executable` - Python interpreter path
- `sys.base_prefix` - Python installation root
- `sys.prefix` - Current environment prefix

**Test Jep Functionality:**
Independently test Jep installation:
```python
import jep
with jep.Jep() as j:
    j.eval("print('Jep working correctly')")
```

Sources: [util/ghidrathon_configure.py:37-38](), [util/ghidrathon_configure.py:135-149](), [data/python/jeputils.py:11-24]()