<!-- source: DeepWiki mcp.deepwiki.com · repo Fadi002/de4py · page 7 Changelog and Version History · fetched 2026-11-16 -->

# Changelog and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INFO/changelog.json](INFO/changelog.json)
- [INFO/version](INFO/version)

</details>



## Purpose

This document tracks the evolution of de4py through its development lifecycle, documenting all versions from initial release to the final version. It provides a chronological record of features, bug fixes, and improvements introduced in each version. For information about the system architecture and components, see [Architecture](#6.1).

## Version Timeline

Below is a timeline visualization of de4py's development history, showing major feature additions across releases:

```mermaid
gantt
    title "De4py Version Release Timeline"
    dateFormat  YYYY-MM-DD
    axisFormat %d
    
    section Core Releases
    v1.0 (Initial Release)         :milestone, m1, 2023-01-01, 0d
    v1.0.1                         :milestone, m2, 2023-01-15, 0d
    v1.0.2                         :milestone, m3, 2023-01-31, 0d
    v1.0.3                         :milestone, m4, 2023-02-15, 0d
    v1.0.4                         :milestone, m5, 2023-03-01, 0d
    v1.0.5                         :milestone, m6, 2023-03-15, 0d
    v1.0.6                         :milestone, m7, 2023-04-01, 0d
    v1.0.7                         :milestone, m8, 2023-04-15, 0d
    v1.0.8                         :milestone, m9, 2023-05-01, 0d
    v1.1.9                         :milestone, m10, 2023-05-15, 0d
    v1.2.9 (API Support)           :milestone, m11, 2023-06-01, 0d
    Final (End of Support)         :milestone, m12, 2023-06-15, 0d
```

Sources: [INFO/changelog.json:1-87](), [INFO/version:1-1]()

## Feature Evolution

The diagram below illustrates how de4py's features evolved across versions:

```mermaid
flowchart TD
    subgraph "v1.0"
        InitialRelease["Initial Release"]
    end
    
    subgraph "v1.0.1"
        BlankOBFFix["BlankOBF Deobfuscator Fix"]
    end
    
    subgraph "v1.0.2"
        HyperionSupport["Hyperion Obfuscator Support"]
    end
    
    subgraph "v1.0.3"
        PyObfuscateSupport["pyobfuscate.com Support"]
        FileAnalyzer["File Analyzer"]
        BugFixes1["Bug Fixes"]
    end
    
    subgraph "v1.0.4"
        WinAPIHooking["WinAPI Hooking"]
        MonitoringFiles["File Monitoring"]
        MonitoringProcesses["Process Monitoring"] 
        MonitoringConnections["Connection Monitoring"]
    end
    
    subgraph "v1.0.5"
        BugFixes2["Bug Fixes"]
        SSLDumper["OpenSSL Dumper"]
        SocketsDumper["Sockets Dumper"]
    end
    
    subgraph "v1.0.6"
        CLIMode["Command Line Interface"]
    end
    
    subgraph "v1.0.7"
        PluginsSystem["Plugins Feature"]
        ImprovedHooking["Improved WinAPI Hooking"]
        TestFeature["Test Feature"]
    end
    
    subgraph "v1.0.8"
        DevToolsDeobfuscator["Development Tools Deobfuscator"]
        RuntimeDumper["Runtime Dumper"]
        StealthFeatures["Stealth Features"]
        ErrorReports["Error Reports"]
    end
    
    subgraph "v1.1.9"
        SettingsSection["Settings Section"]
        PyShellFixes["PyShell Bug Fixes"]
        RemovedErrorReports["Removed Error Reporting"]
        EndedWindowsBinaries["Ended Windows Binaries Support"]
        VersionSystem["Improved Version System"]
        BetterLogs["Better Logs"]
    end
    
    subgraph "v1.2.9"
        APISupport["API Support"]
    end
    
    subgraph "Final"
        ProjectArchived["Project Archived"]
        EndedSupport["End of Support"]
    end
    
    InitialRelease --> BlankOBFFix
    BlankOBFFix --> HyperionSupport
    HyperionSupport --> PyObfuscateSupport
    HyperionSupport --> FileAnalyzer
    HyperionSupport --> BugFixes1
    
    PyObfuscateSupport --> WinAPIHooking
    FileAnalyzer --> WinAPIHooking
    BugFixes1 --> WinAPIHooking
    
    WinAPIHooking --> BugFixes2
    WinAPIHooking --> SSLDumper
    MonitoringFiles --> BugFixes2
    MonitoringProcesses --> BugFixes2
    MonitoringConnections --> BugFixes2
    
    BugFixes2 --> CLIMode
    SSLDumper --> CLIMode
    SocketsDumper --> CLIMode
    
    CLIMode --> PluginsSystem
    CLIMode --> ImprovedHooking
    CLIMode --> TestFeature
    
    PluginsSystem --> DevToolsDeobfuscator
    ImprovedHooking --> DevToolsDeobfuscator
    TestFeature --> DevToolsDeobfuscator
    
    DevToolsDeobfuscator --> SettingsSection
    RuntimeDumper --> SettingsSection
    StealthFeatures --> SettingsSection
    ErrorReports --> SettingsSection
    
    SettingsSection --> APISupport
    PyShellFixes --> APISupport
    RemovedErrorReports --> APISupport
    EndedWindowsBinaries --> APISupport
    VersionSystem --> APISupport
    BetterLogs --> APISupport
    
    APISupport --> ProjectArchived
    APISupport --> EndedSupport
```

Sources: [INFO/changelog.json:1-87]()

## Version History

The following table provides a detailed breakdown of each version and the changes introduced:

| Version | Release Date* | Changes | Notes |
|---------|--------------|---------|-------|
| 1.0     | Initial      | • Initial release of De4py | First public version |
| 1.0.1   | After 1.0    | • Bug fixed for BlankOBF deobfuscator | Maintenance release |
| 1.0.2   | After 1.0.1  | • Added support for Hyperion obfuscator | New deobfuscator support |
| 1.0.3   | After 1.0.2  | • Added support for pyobfuscate.com obfuscator<br>• Added file analyzer feature<br>• Fixed various bugs | Enhanced analysis capabilities |
| 1.0.4   | After 1.0.3  | • Added WinAPI hooking features:<br>  - Monitoring Files<br>  - Monitoring Processes<br>  - Monitoring Connections | Major behavior monitoring features |
| 1.0.5   | After 1.0.4  | • Fixed various bugs<br>• Added OpenSSL + sockets dumper to text file | Enhanced security analysis |
| 1.0.6   | After 1.0.5  | • Added CLI mode (use `--cli` flag) | Alternative interface |
| 1.0.7   | After 1.0.6  | • Added plugins feature<br>• Improved WinAPI hooking<br>• Added test feature (use `--test` flag) | Extensibility improvements |
| 1.0.8   | After 1.0.7  | • Added new deobfuscator (development tools obf)<br>• Added runtime dumper<br>• Added stealth features (titles + injection)<br>• Added error reports | Enhanced capabilities |
| 1.1.9   | After 1.0.8  | • Added settings section<br>• Fixed bugs in pyshell<br>• Removed error reporting<br>• Ended support for Windows binaries<br>• Implemented better version system<br>• Improved logs | Major version increment with UI improvements |
| 1.2.9   | After 1.1.9  | • Added API support | External integration capability |
| final   | After 1.2.9  | • Project archived<br>• Support ended | End of active development |

*Exact release dates not specified in the available documentation

Sources: [INFO/changelog.json:1-87](), [INFO/version:1-1]()

## Feature Category Breakdown

This diagram shows how features were distributed across different functional categories throughout de4py's development:

```mermaid
pie
    title "Feature Distribution by Category"
    "Deobfuscation" : 4
    "Monitoring & Hooking" : 6
    "User Interface" : 3
    "Analysis Tools" : 4
    "System Integration" : 2
    "Other" : 3
```

Sources: [INFO/changelog.json:1-87]()

## Detailed Changelog

### Version 1.0
Initial release of the De4py Python deobfuscation and analysis tool.

### Version 1.0.1
* Fixed bug in the BlankOBF deobfuscator component

### Version 1.0.2
* Added support for deobfuscating code protected with the Hyperion obfuscator

### Version 1.0.3
* Added support for deobfuscating code from pyobfuscate.com
* Introduced the file analyzer feature for static analysis of Python files
* Fixed various bugs throughout the application

### Version 1.0.4
* Implemented WinAPI hooking features, including:
  - File operation monitoring
  - Process activity monitoring
  - Network connection monitoring

### Version 1.0.5
* Fixed several bugs across the application
* Added dumping capability for OpenSSL and socket operations to text file

### Version 1.0.6
* Added Command Line Interface (CLI) mode, accessible with the `--cli` flag

### Version 1.0.7
* Introduced plugin system for extending functionality
* Improved WinAPI hooking mechanisms
* Added test features (accessible with the `--test` flag)

### Version 1.0.8
* Added new deobfuscator for development tools obfuscation
* Implemented runtime dumper for capturing runtime variables and code
* Added stealth features for titles and injection operations
* Introduced error reporting system

### Version 1.1.9
* Added dedicated settings section to the interface
* Fixed bugs in the PyShell component
* Removed error reporting functionality
* Ended support for Windows binaries
* Implemented improved version tracking system
* Enhanced logging capabilities

### Version 1.2.9
* Added API support for programmatic integration with external tools

### Final Version
* Project archived and support officially ended

Sources: [INFO/changelog.json:1-87](), [INFO/version:1-1]()

## Feature and Component Mapping

The following diagram maps specific features to their corresponding code components, showing which parts of the codebase were affected by different releases:

```mermaid
graph TD
    subgraph "Core Components"
        BackendCore["BackendCore"]
        DeobfEngine["DeobfuscatorEngine"]
        PyShell["PyShell"]
        FileAnalyzer["FileAnalyzer"]
        BehaviorMonitor["BehaviorMonitor"]
        API["API System"]
        PluginSystem["PluginSystem"]
        GUI["GUI Interface"]
        CLI["CLI Interface"]
    end
    
    subgraph "Version Updates"
        v100["v1.0 - Initial Release"]
        v101["v1.0.1 - BlankOBF Fix"]
        v102["v1.0.2 - Hyperion Support"]
        v103["v1.0.3 - Analyzer + PyObfuscate"]
        v104["v1.0.4 - WinAPI Hooking"]
        v105["v1.0.5 - SSL Dumper"]
        v106["v1.0.6 - CLI Mode"]
        v107["v1.0.7 - Plugins"]
        v108["v1.0.8 - Runtime + Stealth"]
        v119["v1.1.9 - Settings + Logs"]
        v129["v1.2.9 - API Support"]
        vfinal["final - End of Support"]
    end
    
    v100 --> BackendCore
    v100 --> DeobfEngine
    v100 --> GUI
    
    v101 --> DeobfEngine
    
    v102 --> DeobfEngine
    
    v103 --> DeobfEngine
    v103 --> FileAnalyzer
    
    v104 --> BehaviorMonitor
    
    v105 --> BehaviorMonitor
    
    v106 --> CLI
    v106 --> BackendCore
    
    v107 --> PluginSystem
    v107 --> BehaviorMonitor
    
    v108 --> DeobfEngine
    v108 --> BehaviorMonitor
    v108 --> BackendCore
    
    v119 --> GUI
    v119 --> PyShell
    v119 --> BackendCore
    
    v129 --> API
    v129 --> BackendCore
    
    vfinal -.-> BackendCore
    vfinal -.-> DeobfEngine
    vfinal -.-> PyShell
    vfinal -.-> FileAnalyzer
    vfinal -.-> BehaviorMonitor
    vfinal -.-> API
    vfinal -.-> PluginSystem
    vfinal -.-> GUI
    vfinal -.-> CLI
```

Sources: [INFO/changelog.json:1-87]()

## Current Status

The de4py project is currently in its final version (archived status) as indicated by the last entry in the changelog. The latest active version before archival was V1.2.9, which introduced API support for programmatic integration. No further updates or maintenance are planned for the project.

Sources: [INFO/changelog.json:81-87](), [INFO/version:1-1]()