<!-- source: DeepWiki mcp.deepwiki.com · repo viper-framework/viper · page 5 Analysis Modules · fetched 2026-11-16 -->

# Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
- [tests/modules/test_lief.py](tests/modules/test_lief.py)
- [viper/common/abstracts.py](viper/common/abstracts.py)
- [viper/common/colors.py](viper/common/colors.py)
- [viper/core/ui/cmd/analysis.py](viper/core/ui/cmd/analysis.py)
- [viper/core/ui/cmd/notes.py](viper/core/ui/cmd/notes.py)
- [viper/data/viper.conf.sample](viper/data/viper.conf.sample)
- [viper/data/yara/rats.yara](viper/data/yara/rats.yara)

</details>



This document provides an overview of Viper's analysis module system, covering the plugin architecture, module lifecycle, and core interfaces. Analysis modules are the primary mechanism for extending Viper's analytical capabilities and represent the most actively developed portion of the framework.

For information about specific module categories, see [Binary Analysis Modules](#5.1), [Document Analysis](#5.2), [MISP Integration](#5.3), and [YARA Integration](#5.4). For development guidance on creating modules, see [Creating Modules](#6.2).

## Module System Architecture

Viper's analysis modules are implemented as a dynamic plugin system that separates core framework functionality from analytical capabilities. This architecture allows for extensible analysis features while maintaining a stable core.

### Module vs Command Distinction

```mermaid
graph TB
    subgraph "Core Framework"
        Commands["Built-in Commands<br/>(viper.core.ui.cmd)"]
        CommandBase["Command Class<br/>(viper.common.abstracts.Command)"]
    end
    
    subgraph "Plugin System"
        Modules["Analysis Modules<br/>(modules/ directory)"]
        ModuleBase["Module Class<br/>(viper.common.abstracts.Module)"]
    end
    
    subgraph "System Operations"
        CommandExamples["open, store, find<br/>projects, sessions<br/>notes, tags"]
    end
    
    subgraph "Analysis Operations"
        ModuleExamples["lief, office, pe<br/>yara, email, pdf<br/>virustotal, misp"]
    end
    
    Commands --> CommandBase
    Modules --> ModuleBase
    CommandBase --> CommandExamples
    ModuleBase --> ModuleExamples
    
    CommandExamples -.->|"System Management"| Database[(viper.db)]
    ModuleExamples -.->|"File Analysis"| FileObjects["File Objects<br/>(__sessions__.current.file)"]
```

**Sources:** [viper/common/abstracts.py:26-45](), [viper/common/abstracts.py:46-78](), [docs/source/usage/concepts.rst:99-109]()

### Module Loading and Discovery

```mermaid
graph TD
    StartupA["Viper Startup"]
    PluginLoader["Plugin Loader<br/>(viper.core.plugins)"]
    ModulesGlobal["__modules__ Global<br/>(viper.core.plugins)"]
    
    subgraph "Module Discovery"
        ScanDir["Scan modules/ Directory"]
        LoadPy["Load .py Files"]
        InspectClass["Find Module Classes"]
        ValidateInterface["Validate Module Interface"]
    end
    
    subgraph "Module Requirements"
        InheritsModule["Inherits Module Class"]
        HasCmd["Has 'cmd' Attribute"]
        HasDescription["Has 'description' Attribute"]
        HasRun["Has run() Method"]
    end
    
    subgraph "Available Modules"
        ModuleRegistry["Module Registry<br/>{module_name: {'obj': class, 'path': path}}"]
        UpdateModules["update-modules Command<br/>(Download Community Modules)"]
    end
    
    StartupA --> PluginLoader
    PluginLoader --> ScanDir
    ScanDir --> LoadPy
    LoadPy --> InspectClass
    InspectClass --> ValidateInterface
    
    ValidateInterface --> InheritsModule
    ValidateInterface --> HasCmd
    ValidateInterface --> HasDescription
    ValidateInterface --> HasRun
    
    ValidateInterface --> ModuleRegistry
    ModuleRegistry --> ModulesGlobal
    UpdateModules --> ScanDir
```

**Sources:** [viper/common/abstracts.py:46-78](), [docs/source/installation/index.rst:56-60](), [docs/source/customize/index.rst:12-27]()

## Module Interface and Lifecycle

### Core Module Structure

Analysis modules must inherit from the `Module` base class and implement specific interfaces for integration with Viper's console and session system.

```mermaid
graph TB
    subgraph "Module Base Class"
        ModuleClass["Module<br/>(viper.common.abstracts.Module)"]
        RequiredAttrs["Required Attributes:<br/>cmd, description, run()"]
        OptionalAttrs["Optional Attributes:<br/>authors, output, command_line"]
    end
    
    subgraph "Argument Parsing"
        ArgumentParser["ArgumentParser<br/>(Custom argparse wrapper)"]
        ExceptionHandler["ArgumentErrorCallback<br/>(Exception handling)"]
    end
    
    subgraph "Session Integration"
        SessionAccess["__sessions__.current<br/>(Active file session)"]
        FileObject["File Object<br/>(path, hashes, metadata)"]
        DatabaseAccess["Database()<br/>(Query repository)"]
    end
    
    subgraph "Output System"
        LogMethod["self.log(type, data)<br/>(Structured output)"]
        OutputTypes["Types: info, warning<br/>error, success, table"]
    end
    
    ModuleClass --> RequiredAttrs
    ModuleClass --> OptionalAttrs
    ModuleClass --> ArgumentParser
    ArgumentParser --> ExceptionHandler
    
    ModuleClass --> SessionAccess
    SessionAccess --> FileObject
    ModuleClass --> DatabaseAccess
    ModuleClass --> LogMethod
    LogMethod --> OutputTypes
```

**Sources:** [viper/common/abstracts.py:46-78](), [docs/source/customize/index.rst:137-190](), [docs/source/customize/index.rst:225-262]()

### Module Execution Flow

```mermaid
sequenceDiagram
    participant Console as "Console"
    participant ModuleLoader as "__modules__"
    participant ModuleInstance as "Module Instance"
    participant ArgumentParser as "ArgumentParser"
    participant Session as "__sessions__"
    participant Database as "Database"
    
    Console->>ModuleLoader: Get module by name
    ModuleLoader->>ModuleInstance: Instantiate module class
    Console->>ModuleInstance: set_commandline(args)
    Console->>ModuleInstance: run()
    
    ModuleInstance->>ArgumentParser: parse_args(command_line)
    alt Invalid Arguments
        ArgumentParser->>ModuleInstance: Raise ArgumentErrorCallback
        ModuleInstance->>Console: Log error message
    else Valid Arguments
        ModuleInstance->>Session: Check __sessions__.is_set()
        alt No Session
            ModuleInstance->>Console: Log "No open session"
        else Session Available
            ModuleInstance->>Session: Access current.file
            ModuleInstance->>Database: Query file metadata
            ModuleInstance->>ModuleInstance: Perform analysis
            ModuleInstance->>Console: Log results
        end
    end
```

**Sources:** [viper/common/abstracts.py:73-78](), [viper/common/abstracts.py:57-58](), [docs/source/customize/index.rst:180-190]()

## Module Categories and Distribution

### Built-in vs Community Modules

| **Module Type** | **Location** | **Installation** | **Examples** |
|-----------------|--------------|------------------|--------------|
| Framework Core | `viper/core/` | Automatic | Session management, database operations |
| Community Modules | `~/.viper/modules/` | `update-modules` command | LIEF, Office, PDF, VirusTotal |
| Custom Modules | `~/.viper/modules/` | Manual placement | User-developed analysis tools |

### Analysis Module Categories

```mermaid
graph TB
    subgraph "Binary Analysis"
        LIEF["lief<br/>(ELF, PE, MachO, DEX, OAT, ART, VDEX)"]
        PE["pe<br/>(PE32 specific analysis)"]
        APK["apk<br/>(Android package analysis)"]
    end
    
    subgraph "Document Analysis"
        Office["office<br/>(VBA, metadata extraction)"]
        PDF["pdf<br/>(PDF structure analysis)"]
        Email["email<br/>(Email parsing)"]
    end
    
    subgraph "Detection and Scanning"
        YARA["yara<br/>(Pattern matching)"]
        ClamAV["clamav<br/>(Antivirus scanning)"]
        Triage["triage<br/>(Quick analysis)"]
    end
    
    subgraph "Threat Intelligence"
        VirusTotal["virustotal<br/>(Online scanning)"]
        MISP["misp<br/>(Threat sharing)"]
        URLHaus["urlhaus<br/>(Malicious URL lookup)"]
    end
    
    subgraph "Utility Modules"
        Fuzzy["fuzzy<br/>(Similarity analysis)"]
        Strings["strings<br/>(String extraction)"]
        XOR["xor<br/>(XOR decoding)"]
    end
```

**Sources:** [tests/modules/test_lief.py:18](), [docs/source/installation/index.rst:45-60](), [viper/data/yara/rats.yara:1-1034]()

## Module Configuration and Dependencies

### Configuration Integration

Analysis modules can leverage Viper's configuration system for storing API keys, service URLs, and module-specific settings.

```mermaid
graph LR
    subgraph "Configuration Sources"
        ViperConf["viper.conf<br/>(Main configuration)"]
        EnvVars["Environment Variables"]
        ModuleSection["[module_name] Section"]
    end
    
    subgraph "Configuration Access"
        ConfigObject["Config()<br/>(viper.core.config)"]
        HTTPClient["HTTP Client Settings<br/>(proxy, TLS, auth)"]
        ModuleConfig["cfg.modulename.setting"]
    end
    
    subgraph "Common Patterns"
        APIKeys["API Keys<br/>(VirusTotal, MISP)"]
        ServiceURLs["Service URLs<br/>(Cuckoo, Joe Sandbox)"]
        ProxySettings["Proxy Configuration<br/>(HTTP client)"]
    end
    
    ViperConf --> ConfigObject
    EnvVars --> ConfigObject
    ModuleSection --> ConfigObject
    
    ConfigObject --> HTTPClient
    ConfigObject --> ModuleConfig
    
    ModuleConfig --> APIKeys
    ModuleConfig --> ServiceURLs
    HTTPClient --> ProxySettings
```

**Sources:** [docs/source/customize/index.rst:57-86](), [docs/source/customize/index.rst:89-135](), [viper/data/viper.conf.sample:52-146]()

### Dependency Management

```mermaid
graph TB
    subgraph "System Dependencies"
        SystemPackages["System Packages<br/>(apt-get, yum)"]
        PythonPackages["Python Packages<br/>(pip requirements)"]
    end
    
    subgraph "Optional Dependencies"
        ExifTool["exiftool<br/>(Metadata extraction)"]
        ClamAV["clamav-daemon<br/>(Antivirus scanning)"]
        Tor["tor<br/>(Anonymous downloads)"]
        LibSSL["libssl-dev, libffi-dev<br/>(Cryptographic modules)"]
    end
    
    subgraph "Module Installation"
        UpdateModules["update-modules Command"]
        GitHubRepo["Community Repository<br/>(viper-framework/viper-modules)"]
        ManualInstall["Manual Module Placement<br/>(~/.viper/modules/)"]
    end
    
    SystemPackages --> OptionalDeps["Module-Specific Dependencies"]
    PythonPackages --> OptionalDeps
    OptionalDeps --> ExifTool
    OptionalDeps --> ClamAV
    OptionalDeps --> Tor
    OptionalDeps --> LibSSL
    
    UpdateModules --> GitHubRepo
    GitHubRepo --> ManualInstall
```

**Sources:** [docs/source/installation/index.rst:52-95](), [docs/source/installation/index.rst:56-60](), [docs/source/customize/index.rst:12]()

## Analysis Results and Storage

### Result Management System

```mermaid
graph TB
    subgraph "Analysis Execution"
        ModuleRun["Module.run()"]
        OutputLogging["self.log(type, data)"]
        ResultCapture["Result Capture<br/>(JSON format)"]
    end
    
    subgraph "Storage System"
        Database["SQLite Database<br/>(analysis table)"]
        AnalysisRecord["Analysis Record<br/>(id, cmd_line, results, timestamp)"]
        FileAssociation["File Association<br/>(SHA256 hash)"]
    end
    
    subgraph "Result Retrieval"
        AnalysisCommand["analysis Command<br/>(viper.core.ui.cmd.analysis)"]
        ListResults["analysis -l<br/>(List stored results)"]
        ViewResults["analysis -v ID<br/>(View specific result)"]
        DeleteResults["analysis -d ID<br/>(Delete result)"]
    end
    
    ModuleRun --> OutputLogging
    OutputLogging --> ResultCapture
    ResultCapture --> Database
    Database --> AnalysisRecord
    AnalysisRecord --> FileAssociation
    
    Database --> AnalysisCommand
    AnalysisCommand --> ListResults
    AnalysisCommand --> ViewResults
    AnalysisCommand --> DeleteResults
```

**Sources:** [viper/core/ui/cmd/analysis.py:13-77](), [viper/common/abstracts.py:60-65](), [docs/source/usage/commands.rst:64-119]()

## Module Development Interface

### Creating Custom Modules

```mermaid
graph TB
    subgraph "Development Requirements"
        InheritModule["Inherit from Module"]
        DefineAttributes["Define cmd, description"]
        ImplementRun["Implement run() method"]
    end
    
    subgraph "Optional Features"
        ArgumentParsing["Argument Parsing<br/>(self.parser.add_argument)"]
        SessionValidation["Session Validation<br/>(__sessions__.is_set())"]
        ConfigAccess["Configuration Access<br/>(Config())"]
        DatabaseQueries["Database Queries<br/>(Database())"]
    end
    
    subgraph "Best Practices"
        ErrorHandling["Error Handling<br/>(ArgumentErrorCallback)"]
        StructuredOutput["Structured Output<br/>(self.log with types)"]
        Documentation["Documentation<br/>(authors, help text)"]
    end
    
    InheritModule --> DefineAttributes
    DefineAttributes --> ImplementRun
    
    ImplementRun --> ArgumentParsing
    ImplementRun --> SessionValidation
    ImplementRun --> ConfigAccess
    ImplementRun --> DatabaseQueries
    
    ArgumentParsing --> ErrorHandling
    SessionValidation --> StructuredOutput
    ConfigAccess --> Documentation
```

**Sources:** [docs/source/customize/index.rst:14-56](), [viper/common/abstracts.py:46-78](), [docs/source/customize/index.rst:225-262]()

The analysis module system forms the core of Viper's extensibility, providing a standardized interface for implementing diverse analytical capabilities while maintaining integration with the framework's session, database, and configuration systems.

---

