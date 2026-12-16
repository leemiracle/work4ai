<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/doc/source/conf.py](python/doc/source/conf.py)
- [python/idabincat/analyzer_conf.py](python/idabincat/analyzer_conf.py)
- [python/idabincat/bcplugin.py](python/idabincat/bcplugin.py)
- [python/idabincat/dump_binary.py](python/idabincat/dump_binary.py)
- [python/idabincat/gui.py](python/idabincat/gui.py)
- [python/idabincat/netnode.py](python/idabincat/netnode.py)
- [python/idabincat/npkgen.py](python/idabincat/npkgen.py)
- [python/idabincat/plugin_options.py](python/idabincat/plugin_options.py)
- [python/pybincat/cfa.py](python/pybincat/cfa.py)
- [python/webbincat/__init__.py](python/webbincat/__init__.py)
- [python/webbincat/run_debug.sh](python/webbincat/run_debug.sh)
- [python/webbincat/wsgi.py](python/webbincat/wsgi.py)

</details>



This document covers the three primary user interfaces for interacting with BinCAT: the IDA Pro plugin, the web service API, and the command line interface. It details the architecture, components, and interaction patterns for each interface, focusing on how users configure and execute binary analysis through these different entry points.

For information about the core analysis engine that these interfaces invoke, see [Core Analysis Engine](#2). For details about configuration file formats used by these interfaces, see [Configuration System](#5).

## Interface Overview

BinCAT provides three distinct user interfaces that all converge on the same core analysis engine:

```mermaid
graph TD
    subgraph "User Interface Layer"
        IDA["IDA Pro Plugin<br/>bcplugin.py"]
        Web["Web Service<br/>wsgi.py"]
        CLI["Command Line<br/>bincat binary"]
    end
    
    subgraph "Analysis Execution"
        LocalAnalyzer["LocalAnalyzer<br/>QProcess execution"]
        WebAnalyzer["WebAnalyzer<br/>HTTP API client"]
        DirectExec["Direct Execution<br/>subprocess call"]
    end
    
    subgraph "Core Engine"
        Engine["BinCAT OCaml Binary<br/>Abstract Interpretation"]
    end
    
    subgraph "Configuration Management"
        AnalyzerConfig["AnalyzerConfig<br/>INI file handling"]
        Templates["Config Templates<br/>Architecture defaults"]
    end
    
    IDA --> LocalAnalyzer
    IDA --> WebAnalyzer
    Web --> LocalAnalyzer
    CLI --> DirectExec
    
    LocalAnalyzer --> Engine
    WebAnalyzer --> Engine
    DirectExec --> Engine
    
    IDA --> AnalyzerConfig
    Web --> AnalyzerConfig
    CLI --> AnalyzerConfig
    
    AnalyzerConfig --> Templates
```

**Interface Comparison**

| Interface | Target Users | Execution Mode | Configuration | Results Display |
|-----------|--------------|----------------|---------------|-----------------|
| IDA Plugin | Reverse engineers | Local/Remote | GUI forms + text editor | Integrated visualization |
| Web Service | Automation/CI | Remote sandboxed | HTTP API | JSON responses |
| Command Line | Scripting/batch | Local | INI files | File output |

Sources: [python/idabincat/bcplugin.py:106-164](), [python/webbincat/wsgi.py:62-71]()

## IDA Pro Plugin Architecture

The IDA Pro plugin provides the most comprehensive user interface, integrating directly with IDA's disassembly environment for interactive analysis.

### Plugin Components

```mermaid
graph TD
    subgraph "Plugin Entry Point"
        BincatPlugin["BincatPlugin<br/>idaapi.plugin_t"]
        State["State<br/>Plugin state container"]
    end
    
    subgraph "GUI Components"
        ConfigForm["BinCATConfigForm_t<br/>Analysis configuration"]
        MemForm["BinCATMemForm_t<br/>Memory visualization"]
        OptionsForm["BinCATOptionsForm_t<br/>Plugin settings"]
        EditForm["EditConfigurationFileForm_t<br/>Raw config editing"]
    end
    
    subgraph "Analysis Management"
        AnalyzerConfigurations["AnalyzerConfigurations<br/>Config persistence"]
        LocalAnalyzer["LocalAnalyzer<br/>QProcess execution"]
        WebAnalyzer["WebAnalyzer<br/>Remote execution"]
    end
    
    subgraph "Data Management"
        Netnode["Netnode<br/>IDB persistence"]
        ConfigHelpers["ConfigHelpers<br/>IDA data extraction"]
        NpkGen["NpkGen<br/>Type info generation"]
    end
    
    BincatPlugin --> State
    State --> ConfigForm
    State --> MemForm
    State --> OptionsForm
    State --> EditForm
    
    ConfigForm --> AnalyzerConfigurations
    ConfigForm --> LocalAnalyzer
    ConfigForm --> WebAnalyzer
    
    State --> Netnode
    AnalyzerConfigurations --> ConfigHelpers
    LocalAnalyzer --> NpkGen
    WebAnalyzer --> NpkGen
```

Sources: [python/idabincat/bcplugin.py:106-181](), [python/idabincat/gui.py:91-976]()

### Configuration Interface

The `BinCATConfigForm_t` class provides the main configuration interface with several key components:

**Register and Memory Configuration**
- Table views for initial register states with custom delegates
- Memory region configuration with add/remove functionality
- Support for both forward and backward analysis modes

**Analysis Parameters**
- Start and stop address specification with "Current" button helpers
- Analysis method selection (forward vs backward)
- Binary remapping options for non-ELF formats

**Configuration Management**
- Save/load configurations to/from IDB with named slots
- Export/import functionality for sharing configurations
- Raw text editing through `EditConfigurationFileForm_t`

Sources: [python/idabincat/gui.py:511-976](), [python/idabincat/analyzer_conf.py:502-876]()

### Analysis Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfigForm as "BinCATConfigForm_t"
    participant State
    participant Analyzer as "LocalAnalyzer/WebAnalyzer"
    participant Engine as "BinCAT Engine"
    participant Results as "Result Processing"
    
    User->>ConfigForm: Configure analysis parameters
    ConfigForm->>State: Update edit_config
    User->>ConfigForm: Click "Start" button
    ConfigForm->>State: launch_analysis()
    State->>Analyzer: run()
    
    alt Local Analysis
        Analyzer->>Engine: QProcess.start(bincat, ...)
        Engine-->>Analyzer: Analysis results
    else Remote Analysis
        Analyzer->>Engine: HTTP POST to /analyze
        Engine-->>Analyzer: JSON response
    end
    
    Analyzer->>Results: analysis_finish_cb()
    Results->>State: Parse CFA results
    State->>ConfigForm: Update UI state
```

Sources: [python/idabincat/bcplugin.py:242-341](), [python/idabincat/bcplugin.py:342-519]()

## Web Service Architecture

The web service provides a REST API for remote binary analysis, designed for automation and integration with other tools.

### API Endpoints

```mermaid
graph TD
    subgraph "Flask Application"
        App["Flask app<br/>wsgi.py"]
    end
    
    subgraph "Core Endpoints"
        Version["/version<br/>API version check"]
        Analyze["/analyze<br/>Submit analysis job"]
        Upload["/add<br/>Upload binary files"]
        Download["/download/{sha256}<br/>Retrieve results"]
    end
    
    subgraph "Utility Endpoints"
        Home["/<br/>Service status"]
        ConvertTnpk["/convert_to_tnpk/{sha256}<br/>Generate type info"]
    end
    
    subgraph "Security Layer"
        Firejail["Firejail Sandboxing<br/>Process isolation"]
        FileStorage["SHA256-based Storage<br/>Content addressing"]
    end
    
    App --> Version
    App --> Analyze
    App --> Upload
    App --> Download
    App --> Home
    App --> ConvertTnpk
    
    Analyze --> Firejail
    Analyze --> FileStorage
    Upload --> FileStorage
    Download --> FileStorage
    ConvertTnpk --> Firejail
```

Sources: [python/webbincat/wsgi.py:62-310]()

### Analysis Workflow

The web service implements a secure, stateless analysis workflow:

**File Upload Phase**
1. Client uploads binary and configuration files via `/add` endpoint
2. Files stored with SHA256 content addressing in `BINARY_STORAGE_FOLDER`
3. Configuration references files by SHA256 instead of paths

**Analysis Execution**
1. `/analyze` endpoint validates configuration and input file availability
2. Creates temporary directory with hardlinked input files
3. Executes BinCAT in firejail sandbox with restricted filesystem access
4. Captures all outputs (stdout, stderr, analysis logs, CFA marshal files)

**Result Retrieval**
1. All outputs stored with SHA256 addressing
2. `/download/{sha256}` endpoint serves results with optional zlib compression
3. Results include error codes, logs, and analysis artifacts

Sources: [python/webbincat/wsgi.py:127-310]()

### Security Model

The web service implements multiple security layers:

```mermaid
graph TD
    subgraph "Request Processing"
        Validation["Input Validation<br/>SHA256 checks, INI parsing"]
        FileCheck["File Existence<br/>Referenced files uploaded"]
    end
    
    subgraph "Sandbox Execution"
        Firejail["Firejail Isolation"]
        PrivateFS["--private filesystem"]
        NoNetwork["--net=none"]
        Whitelist["--whitelist analysis dir"]
        NoRoot["--noroot user namespace"]
        Seccomp["--seccomp syscall filtering"]
    end
    
    subgraph "File System"
        ContentAddr["SHA256 Content Addressing"]
        TempDir["Temporary Analysis Directory"]
        Cleanup["Automatic Cleanup"]
    end
    
    Validation --> FileCheck
    FileCheck --> Firejail
    Firejail --> PrivateFS
    Firejail --> NoNetwork
    Firejail --> Whitelist
    Firejail --> NoRoot
    Firejail --> Seccomp
    
    Firejail --> ContentAddr
    ContentAddr --> TempDir
    TempDir --> Cleanup
```

Sources: [python/webbincat/wsgi.py:281-305](), [python/webbincat/wsgi.py:55-60]()

## Interface Integration Patterns

### Configuration Compatibility

All three interfaces use the same `AnalyzerConfig` class for configuration management, ensuring consistent behavior:

```mermaid
graph TD
    subgraph "Configuration Sources"
        IDAForms["IDA GUI Forms<br/>Interactive editing"]
        WebAPI["Web API Requests<br/>JSON/multipart"]
        CLIFiles["CLI INI Files<br/>Direct file input"]
    end
    
    subgraph "Common Configuration Layer"
        AnalyzerConfig["AnalyzerConfig<br/>INI format handling"]
        ConfigHelpers["ConfigHelpers<br/>Architecture detection"]
        InitialState["InitialState<br/>Register/memory defaults"]
    end
    
    subgraph "Output Formats"
        IDAInternal["IDA Internal<br/>State objects"]
        WebJSON["Web JSON<br/>Serialized configs"]
        CLIFiles2["CLI INI Files<br/>Written to disk"]
    end
    
    IDAForms --> AnalyzerConfig
    WebAPI --> AnalyzerConfig
    CLIFiles --> AnalyzerConfig
    
    AnalyzerConfig --> ConfigHelpers
    AnalyzerConfig --> InitialState
    
    AnalyzerConfig --> IDAInternal
    AnalyzerConfig --> WebJSON
    AnalyzerConfig --> CLIFiles2
```

Sources: [python/idabincat/analyzer_conf.py:502-876](), [python/idabincat/analyzer_conf.py:77-421]()

### Analysis Result Processing

Each interface handles analysis results differently while using the same core CFA parsing:

**IDA Plugin Result Processing**
- Parses CFA results using `pybincat.cfa.CFA.parse()`
- Updates IDA database with taint colors and analysis state
- Provides interactive memory and register visualization
- Persists results in IDA netnode for session restoration

**Web Service Result Processing**
- Returns analysis artifacts as SHA256 references in JSON
- Clients download specific files (logs, CFA marshal, output INI)
- Stateless design requires clients to manage result correlation

**Command Line Result Processing**  
- Writes output files directly to specified paths
- No post-processing or visualization
- Suitable for batch processing and automation scripts

Sources: [python/idabincat/bcplugin.py:614-690](), [python/webbincat/wsgi.py:204-254](), [python/pybincat/cfa.py:180-244]()

---

