<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/Ghidrathon · page 3 Core Architecture · fetched 2026-11-16 -->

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

