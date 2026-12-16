<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 10 Extension Points · fetched 2026-11-16 -->

# Extension Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo.py](cuckoo.py)
- [lib/cuckoo/common/suricata_detection.py](lib/cuckoo/common/suricata_detection.py)
- [lib/cuckoo/core/plugins.py](lib/cuckoo/core/plugins.py)
- [lib/cuckoo/core/startup.py](lib/cuckoo/core/startup.py)
- [tests/test_suricata_naming.py](tests/test_suricata_naming.py)
- [utils/process.py](utils/process.py)

</details>



## Purpose and Scope

This document provides a high-level developer guide to CAPEv2's plugin architecture, explaining how the sandbox dynamically discovers, loads, and executes extension modules. CAPEv2 provides five primary extension points, detailed in their respective child sections:

- **Processing Modules**: Transform raw analysis artifacts into structured intelligence. For details, see [Processing Modules](#10.1).
- **Reporting Modules**: Export analysis results to various backends and formats. For details, see [Reporting Modules](#10.2).
- **Analysis Packages**: Define how to execute different file types in the guest VM. For details, see [Analysis Packages](#10.3).
- **Signatures**: Implement behavioral detection rules and TTPs. For details, see [Signature System](#10.4).
- **Auxiliary Modules**: Provide additional analysis-time functionality in the host or guest. For details, see [Auxiliary Modules](#10.5).

This page covers the common plugin infrastructure and discovery mechanism implemented in `lib/cuckoo/core/plugins.py` [lib/cuckoo/core/plugins.py:18-197]().

Sources: [lib/cuckoo/core/plugins.py:18-197]()

---

## Plugin Architecture Overview

CAPEv2's plugin system uses Python introspection to automatically discover and register extension modules at runtime. All plugins inherit from abstract base classes defined in `lib/cuckoo/common/abstracts.py` and are managed by orchestrator classes and registry functions in `lib/cuckoo/core/plugins.py` [lib/cuckoo/core/plugins.py:32-134]().

### Core Components and Code Entities

The following diagram bridges natural language descriptions of the plugin lifecycle to the exact code entities and functions responsible for discovery, registration, and invocation.

**CAPEv2 Plugin Registry Architecture**
```mermaid
graph TB
    subgraph "Base_Classes [lib/cuckoo/common/abstracts.py]"
        Auxiliary["Auxiliary"]
        Machinery["Machinery"]
        Processing["Processing"]
        Report["Report"]
        Signature["Signature"]
        Feed["Feed"]
    end
    
    subgraph "Discovery_Engine [lib/cuckoo/core/plugins.py]"
        ImportPackage["import_package()"]
        ImportPlugin["import_plugin()"]
        LoadPlugins["load_plugins()"]
        RegisterPlugin["register_plugin()"]
        ListPlugins["list_plugins()"]
    end
    
    subgraph "Global_Registry"
        ModulesDict["_modules"]
    end
    
    subgraph "Plugin_Orchestrators [lib/cuckoo/core/plugins.py]"
        RunAux["RunAuxiliary"]
        RunProcessing["RunProcessing"]
        RunReporting["RunReporting"]
        RunSignatures["RunSignatures"]
    end
    
    Auxiliary -.-> LoadPlugins
    Machinery -.-> LoadPlugins
    Processing -.-> LoadPlugins
    Report -.-> LoadPlugins
    Signature -.-> LoadPlugins
    Feed -.-> LoadPlugins
    
    ImportPackage --> ImportPlugin
    ImportPlugin --> LoadPlugins
    LoadPlugins --> RegisterPlugin
    RegisterPlugin --> ModulesDict
    
    RunAux -- "list_plugins('auxiliary')" --> ModulesDict
    RunProcessing -- "list_plugins('processing')" --> ModulesDict
    RunReporting -- "list_plugins('reporting')" --> ModulesDict
    RunSignatures -- "list_plugins('signatures')" --> ModulesDict
```
Sources: [lib/cuckoo/core/plugins.py:32-133](), [lib/cuckoo/common/abstracts.py:18-18](), [utils/process.py:141](), [utils/process.py:147](), [utils/process.py:160]()

---

## Plugin Discovery and Registration

### Discovery Process

The plugin discovery system scans Python packages for classes that inherit from base classes. The process is typically triggered during system initialization via `init_modules()` [lib/cuckoo/core/startup.py:83]() which calls `import_package()` in `lib/cuckoo/core/plugins.py` [lib/cuckoo/core/plugins.py:66-104]().

**Plugin Discovery and Invocation Flow**
```mermaid
sequenceDiagram
    participant Startup as "init_modules() [lib/cuckoo/core/startup.py:83]"
    participant ImportPkg as "import_package() [lib/cuckoo/core/plugins.py:66-104]"
    participant LoadPlg as "load_plugins() [lib/cuckoo/core/plugins.py:106-121]"
    participant Registry as "register_plugin() [lib/cuckoo/core/plugins.py:123-128]"
    participant RunAux as "RunAuxiliary [lib/cuckoo/core/plugins.py:136-197]"
    participant RunProc as "RunProcessing [utils/process.py:141]"
    participant RunSig as "RunSignatures [utils/process.py:147]"
    participant RunRep as "RunReporting [utils/process.py:160]"
    
    Startup->>ImportPkg: "Scan modules packages"
    loop For each module in package
        ImportPkg->>LoadPlg: "import_plugin(name)"
        LoadPlg->>Registry: "register_plugin(group, cls)"
    end
    RunAux->>Registry: "list_plugins(group='auxiliary')"
    RunProc->>Registry: "list_plugins(group='processing')"
    RunSig->>Registry: "list_plugins(group='signatures')"
    RunRep->>Registry: "list_plugins(group='reporting')"
```
Sources: [lib/cuckoo/core/plugins.py:66-197](), [lib/cuckoo/core/startup.py:83](), [utils/process.py:141](), [utils/process.py:147](), [utils/process.py:160]()

**Key Functions**:

| Function | Purpose | Location |
|----------|---------|----------|
| `import_package()` | Iterates over package modules, filters by config | [lib/cuckoo/core/plugins.py:66-104]() |
| `import_plugin()` | Imports single module and loads its plugins | [lib/cuckoo/core/plugins.py:52-64]() |
| `load_plugins()` | Inspects module for plugin classes using `inspect.getmembers` | [lib/cuckoo/core/plugins.py:106-121]() |
| `register_plugin()` | Adds plugin class to the global `_modules` dictionary | [lib/cuckoo/core/plugins.py:123-128]() |
| `list_plugins()` | Retrieves registered plugins by group | [lib/cuckoo/core/plugins.py:130-133]() |

Sources: [lib/cuckoo/core/plugins.py:52-133]()

---

## Base Classes and Interfaces

All plugins must inherit from one of the abstract base classes defined in `lib/cuckoo/common/abstracts.py`. These classes enforce the interface required by the orchestrators.

### Abstract Base Classes (ABC)

| Class | Purpose | Core Methods |
|-------|---------|--------------|
| `Auxiliary` | Host/Guest helpers (e.g., Sniffer) | `start()`, `stop()` |
| `Machinery` | Virtualization management | `initialize()`, `start()`, `stop()` |
| `Processing` | Analysis data transformation | `run()` (defined in subclasses) |
| `Report` | Exporting results | `run()` (defined in subclasses) |
| `Signature` | Behavioral detection rules | `on_call()`, `on_complete()` |
| `Feed` | External threat intelligence feeds | `run()` (defined in subclasses) |

Sources: [lib/cuckoo/common/abstracts.py:84-210](), [lib/cuckoo/core/plugins.py:113-120]()

---

## Detailed Extension Guides

For implementation details on specific plugin types, refer to the child pages:

- [Processing Modules](#10.1) — Guide to custom processing modules, the `Processing` base class, execution order, and `RunProcessing` integration.
- [Reporting Modules](#10.2) — Documenting the `Report` base class, Mongo/Elasticsearch reporters, and format-specific handlers (`jsondump`, `litereport`, `bingraph`, `reporthtml`).
- [Analysis Packages](#10.3) — Explaining analysis packages controlling sample execution (`exe`, `dll`, `doc`, `archive`, browsers), selection, and creation.
- [Signature System](#10.4) — Documenting the `Signature` base class, evented vs non-evented behavior, `RunSignatures`, malscore calculation, and custom signatures.
- [Auxiliary Modules](#10.5) — Explaining auxiliary modules (sniffer, human interaction, disguise, screenshots, pre/during scripts, network setup) and the `Auxiliary` base class.

Sources: [lib/cuckoo/core/plugins.py:1-197]()

---

