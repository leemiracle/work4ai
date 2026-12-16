<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/Ghidrathon · page 1 Overview · fetched 2026-11-16 -->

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

