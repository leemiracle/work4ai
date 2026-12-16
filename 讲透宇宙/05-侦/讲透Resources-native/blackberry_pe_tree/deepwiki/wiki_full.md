# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pe_tree/info.py](pe_tree/info.py)

</details>



This document provides a comprehensive overview of PE Tree, a multi-platform Portable Executable (PE) file analysis tool developed by BlackBerry Limited. This page covers the system's purpose, core architecture, deployment modes, and integration capabilities.

For detailed information about specific subsystems, see [Core PE Analysis Engine](#2), [User Interface Framework](#3), [Runtime System](#4), and [External Tool Integrations](#5).

## Purpose and Scope

PE Tree is a Python-based tool designed to analyze PE files through an interactive tree-view interface. The system provides both standalone application functionality and plugin capabilities for integration with reverse engineering and memory forensics platforms including IDA Pro, Ghidra, Volatility, Rekall, and Windows Minidump analysis tools.

The tool operates across Windows, Linux, and Mac platforms, supporting PE file analysis from various sources including file systems, ZIP archives, memory dumps, and live memory analysis.

**Sources:** [README.md:1-3](), [pe_tree/info.py:19-28]()

## Core Capabilities

PE Tree provides comprehensive PE file analysis through several key capabilities:

| Capability Category | Description | Key Features |
|-------------------|-------------|--------------|
| **PE File Parsing** | Complete PE structure analysis | MZ/DOS headers, NT headers, sections, imports, exports, resources, certificates |
| **Memory Analysis** | In-memory PE reconstruction | IAT rebuilding, section dumping, header reconstruction |
| **Visualization** | Interactive PE structure display | Tree-view navigation, rainbow PE maps, hex dumps |
| **External Integration** | Third-party tool connectivity | VirusTotal lookups, CyberChef data export, disassembler integration |
| **Multi-Source Input** | Diverse PE file sources | File system, ZIP archives, memory dumps, live memory, binary carving |

**Sources:** [README.md:75-119](), [CHANGELOG.md:7-15]()

## System Architecture

The following diagram illustrates PE Tree's modular architecture with its four primary subsystems:

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Core PE Analysis Engine"
        TreeModule[pe_tree/tree.py<br/>"PE Parser & Tree Builder"]
        HashModule[pe_tree/hash_pe.py<br/>"Cryptographic Hashing"]
        DumpModule[pe_tree/dump_pe.py<br/>"PE Reconstruction"]
    end
    
    subgraph "GUI Framework"
        FormModule[pe_tree/form.py<br/>"Main Application Form"]
        MapModule[pe_tree/map.py<br/>"Rainbow PE Visualization"]
        ContextModule[pe_tree/contextmenu.py<br/>"Context Menu Actions"]
        ItemsModule[pe_tree/qstandarditems.py<br/>"Tree View Components"]
        WindowModule[pe_tree/window.py<br/>"Application Window"]
    end
    
    subgraph "Runtime Abstraction"
        BaseRuntime[pe_tree/runtime.py<br/>"Base Runtime Interface"]
        AppRuntime[pe_tree/__main__.py<br/>"Application Runtime"]
    end
    
    subgraph "External Integrations"
        IDAPlugin[pe_tree_ida.py<br/>"IDA Pro Plugin"]
        GhidraIntegration[pe_tree/ghidra.py<br/>"Ghidra Bridge Client"]
        VolatilityIntegration[pe_tree/volatility.py<br/>"Volatility3 Plugin"]
        RekallPlugin[pe_tree_rekall.py<br/>"Rekall Plugin"]
        MinidumpIntegration[pe_tree/minidump.py<br/>"Minidump Analyzer"]
    end
    
    TreeModule --> FormModule
    HashModule --> TreeModule
    DumpModule --> TreeModule
    FormModule --> MapModule
    FormModule --> ContextModule
    FormModule --> ItemsModule
    WindowModule --> FormModule
    BaseRuntime --> IDAPlugin
    BaseRuntime --> GhidraIntegration
    BaseRuntime --> VolatilityIntegration
    BaseRuntime --> RekallPlugin
    BaseRuntime --> MinidumpIntegration
    AppRuntime --> BaseRuntime
    AppRuntime --> WindowModule
```

This architecture enables PE Tree to maintain consistent functionality across different host environments while providing specialized integration capabilities for each platform.

**Sources:** [pe_tree/tree.py](), [pe_tree/form.py](), [pe_tree/runtime.py](), [pe_tree_ida.py](), [pe_tree/ghidra.py]()

## Deployment Architecture

PE Tree supports multiple deployment modes through a flexible plugin architecture:

### Deployment Modes and Entry Points

```mermaid
graph TD
    subgraph "Installation System"
        SetupPy[setup.py<br/>"Installation Controller"]
        Requirements[requirements.txt<br/>"Dependencies"]
    end
    
    subgraph "Application Entry Points"
        PETreeApp["pe-tree<br/>Standalone Scanner"]
        PETreeCarve["pe-tree-carve<br/>Binary Carver"]
        PETreeVol["pe-tree-vol<br/>Volatility Frontend"]
        PETreeGhidra["pe-tree-ghidra<br/>Ghidra Client"]
        PETreeMinidump["pe-tree-minidump<br/>Minidump Analyzer"]
    end
    
    subgraph "Plugin Interfaces"
        IDAPluginFile[pe_tree_ida.py<br/>"IDA Plugin File"]
        RekallPluginFile[pe_tree_rekall.py<br/>"Rekall Plugin File"]
    end
    
    subgraph "Host Environments"
        DesktopEnv["Desktop Environment"]
        IDAProEnv["IDA Pro"]
        GhidraEnv["Ghidra + ghidra_bridge"]
        Volatility3Env["Volatility3 Framework"]
        RekallEnv["Rekall Framework"]
    end
    
    SetupPy --> PETreeApp
    SetupPy --> PETreeCarve
    SetupPy --> PETreeVol
    SetupPy --> PETreeGhidra
    SetupPy --> PETreeMinidump
    SetupPy --> IDAPluginFile
    SetupPy --> RekallPluginFile
    
    PETreeApp --> DesktopEnv
    PETreeCarve --> DesktopEnv
    PETreeMinidump --> DesktopEnv
    IDAPluginFile --> IDAProEnv
    PETreeGhidra --> GhidraEnv
    PETreeVol --> Volatility3Env
    RekallPluginFile --> RekallEnv
```

Each deployment mode utilizes the same core PE analysis engine while providing environment-specific integration capabilities.

**Sources:** [setup.py](), [pe_tree_ida.py](), [pe_tree_rekall.py](), [README.md:138-175]()

## Data Flow Architecture

The system processes PE files through a standardized pipeline regardless of input source:

### PE Analysis Data Flow

```mermaid
flowchart TD
    subgraph "Input Sources"
        FileSystem["File System<br/>Direct PE Files"]
        ZipArchives["ZIP Archives<br/>Password Protected"]
        MemoryDumps["Memory Dumps<br/>Raw/EWF/VMEM"]
        LiveMemory["Live Memory<br/>Rekall Access"]
        MinidumpFiles["Minidump Files<br/>.dmp Format"]
        BinaryFiles["Binary Files<br/>Carving Target"]
        IDADatabase["IDA Database<br/>.idb Files"]
        GhidraProject["Ghidra Project<br/>Bridge Access"]
    end
    
    subgraph "Data Acquisition Layer"
        ScanDirModule[pe_tree/scandir.py<br/>"Directory Scanner"]
        CarveModule[pe_tree/carve.py<br/>"PE Carver"]
        RuntimeReaders["Runtime-Specific<br/>Memory Readers"]
    end
    
    subgraph "Core Processing Pipeline"
        PETreeParser[pe_tree/tree.py<br/>"PE Structure Parser"]
        HashCalculator[pe_tree/hash_pe.py<br/>"Hash Calculator"]
        PEReconstructor[pe_tree/dump_pe.py<br/>"PE Reconstructor"]
    end
    
    subgraph "Visualization Layer"
        TreeViewModel[pe_tree/qstandarditems.py<br/>"Tree Model"]
        RainbowMap[pe_tree/map.py<br/>"PE Memory Map"]
        ContextActions[pe_tree/contextmenu.py<br/>"Action Handlers"]
    end
    
    subgraph "External Services"
        VirusTotalAPI["VirusTotal<br/>Hash Lookup Service"]
        CyberChefAPI["CyberChef<br/>Data Analysis Service"]
        DisassemblerAPI["IDA Pro/Ghidra<br/>Cross-Navigation"]
    end
    
    FileSystem --> ScanDirModule
    ZipArchives --> ScanDirModule
    BinaryFiles --> CarveModule
    MemoryDumps --> RuntimeReaders
    LiveMemory --> RuntimeReaders
    MinidumpFiles --> RuntimeReaders
    IDADatabase --> RuntimeReaders
    GhidraProject --> RuntimeReaders
    
    ScanDirModule --> PETreeParser
    CarveModule --> PETreeParser
    RuntimeReaders --> PETreeParser
    
    PETreeParser --> HashCalculator
    PETreeParser --> PEReconstructor
    PETreeParser --> TreeViewModel
    
    TreeViewModel --> RainbowMap
    TreeViewModel --> ContextActions
    
    ContextActions --> VirusTotalAPI
    ContextActions --> CyberChefAPI
    ContextActions --> DisassemblerAPI
```

This unified data flow ensures consistent PE analysis capabilities across all supported input sources and deployment modes.

**Sources:** [pe_tree/scandir.py](), [pe_tree/carve.py](), [pe_tree/tree.py](), [pe_tree/contextmenu.py]()

## Version Information

PE Tree is currently at version 1.0.30, developed by Tom Bonner at BlackBerry Limited under the Apache License 2.0. The project is actively maintained with regular feature additions and bug fixes as documented in the changelog.

**Sources:** [pe_tree/info.py:21-28](), [CHANGELOG.md:5]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pe_tree/info.py](pe_tree/info.py)

</details>



This document covers the project metadata, versioning system, and development history of PE Tree. It provides essential information about the project's evolution, release timeline, and core project attributes. For architectural details about how PE Tree systems are organized, see [Architecture Overview](#1.2).

## Project Metadata

PE Tree is developed and maintained by BlackBerry Limited as an open-source project. The core project information is centrally defined in the `info.py` module.

| Attribute | Value |
|-----------|-------|
| **Project Name** | PE Tree |
| **Current Version** | 1.0.30 |
| **Author** | Tom Bonner |
| **Maintainer** | Tom Bonner |
| **Email** | tbonner@blackberry.com |
| **License** | Apache License 2.0 |
| **Copyright** | Copyright © 2021 BlackBerry Limited |
| **Repository** | https://github.com/blackberry/pe_tree |

The project follows semantic versioning with a three-part version number format (major.minor.patch). Version information and project metadata are consolidated in a single module to ensure consistency across all components.

Sources: [pe_tree/info.py:21-28]()

## Project Metadata Structure

```mermaid
graph TD
    InfoModule["pe_tree/info.py"]
    InfoModule --> Author["__author__<br/>Tom Bonner"]
    InfoModule --> Version["__version__<br/>1.0.30"]
    InfoModule --> Copyright["__copyright__<br/>BlackBerry Limited"]
    InfoModule --> License["__license__<br/>Apache License 2.0"]
    InfoModule --> Email["__email__<br/>tbonner@blackberry.com"]
    InfoModule --> URL["__url__<br/>GitHub Repository"]
    InfoModule --> Title["__title__<br/>PE Tree"]
    InfoModule --> Maintainer["__maintainer__<br/>Tom Bonner"]
```

Sources: [pe_tree/info.py:21-28]()

## Version History and Development Timeline

PE Tree has evolved significantly since version 1.0.21, with regular releases introducing new features and platform integrations. The development follows a structured release cycle with comprehensive changelog documentation.

### Release Timeline

| Version | Release Date | Major Features |
|---------|-------------|----------------|
| **1.0.30** | 2021-04-08 | Ghidra integration, Volatility plugin, Minidump support, PE carving |
| **1.0.29** | 2020-10-05 | Section MD5 VT search query fixes |
| **1.0.28** | 2020-07-30 | Rekall integration, runtime interface improvements |
| **1.0.27** | 2020-05-20 | LICENSE file addition, setup.py improvements |
| **1.0.26** | 2020-05-19 | MANIFEST.in package resource management |
| **1.0.25** | 2020-05-19 | Copyright updates, VirusTotal logo updates |
| **1.0.24** | 2020-05-19 | Configuration file improvements, developer documentation |
| **1.0.23** | 2020-05-15 | Setup.py installation mode improvements |
| **1.0.22** | 2020-05-14 | Documentation additions (CHANGELOG.md, CONTRIBUTING.md) |
| **1.0.21** | 2020-05-12 | IAT reconstruction implementation |

Sources: [CHANGELOG.md:5-131]()

## Major Development Phases

```mermaid
timeline
    title "PE Tree Development Timeline"
    
    section "Foundation Phase"
        "May 2020" : "IAT Reconstruction (1.0.21)"
                   : "Core Documentation (1.0.22)"
                   : "Installation System (1.0.23)"
    
    section "Stabilization Phase"  
        "May 2020" : "Configuration Management (1.0.24)"
                   : "Package Management (1.0.25-1.0.26)"
                   : "License & Requirements (1.0.27)"
    
    section "Integration Phase"
        "Jul-Oct 2020" : "Rekall Integration (1.0.28)"
                       : "Bug Fixes (1.0.29)"
    
    section "Multi-Platform Phase"
        "Apr 2021" : "Ghidra Plugin (1.0.30)"
                   : "Volatility Plugin (1.0.30)"
                   : "Minidump Support (1.0.30)"
                   : "PE Carving (1.0.30)"
```

Sources: [CHANGELOG.md:5-131]()

## Key Development Milestones

### Platform Integration Expansion (v1.0.30)
The most significant release introduced multiple new platform integrations:
- **Ghidra Plugin**: Integration using `ghidra_bridge` for PE analysis within Ghidra
- **Volatility Plugin**: Support for Volatility3 framework memory forensics
- **Minidump Application**: PE extraction from Windows crash dumps using `minidump` library
- **PE Carving Application**: Binary file PE extraction capabilities

### Runtime Architecture Improvements (v1.0.28)
- **Rekall Integration**: Added support for Rekall memory forensics framework
- **Runtime Interface**: Consolidated and tidied the runtime abstraction layer
- **Import Reconstruction**: Enhanced PE dumping with improved IAT rebuilding

### Installation and Packaging (v1.0.23-v1.0.27)
- **Dual Installation Modes**: Setup system supporting both standalone application and IDAPython plugin installation
- **Requirements Management**: Automated dependency handling through `requirements.txt`
- **Package Resource Management**: Proper inclusion of package resources via `MANIFEST.in`

Sources: [CHANGELOG.md:5-50](), [CHANGELOG.md:55-109]()

## Development Lifecycle Structure

```mermaid
graph LR
    subgraph "Version Control"
        ChangeLog["CHANGELOG.md"]
        InfoPy["pe_tree/info.py"]
    end
    
    subgraph "Release Process"
        Version["Version Update"]
        Documentation["Documentation Update"]
        TagRelease["Git Tag Release"]
    end
    
    subgraph "Package Distribution"
        SetupPy["setup.py"]
        Requirements["requirements.txt"]
        Manifest["MANIFEST.in"]
    end
    
    InfoPy --> Version
    Version --> Documentation
    Documentation --> ChangeLog
    ChangeLog --> TagRelease
    TagRelease --> SetupPy
    SetupPy --> Requirements
    SetupPy --> Manifest
```

Sources: [CHANGELOG.md:1-4](), [pe_tree/info.py:19-29]()

## License and Copyright Information

PE Tree is released under the Apache License 2.0, which permits commercial and non-commercial use with proper attribution. The copyright is held by BlackBerry Limited, reflecting the project's corporate backing and professional development standards.

The license information is consistently maintained across the codebase with standard header blocks in source files and a dedicated LICENSE file added in version 1.0.27.

Sources: [pe_tree/info.py:4-16](), [CHANGELOG.md:57-59]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pe_tree/runtime.py](pe_tree/runtime.py)

</details>



This document provides a comprehensive overview of PE Tree's system architecture, focusing on the core structural patterns, component relationships, and integration mechanisms that enable PE Tree to operate as both a standalone application and as plugins within various reverse engineering and memory forensics platforms.

The architecture consists of four primary subsystems: the Core PE Analysis Engine, User Interface Framework, Runtime Abstraction Layer, and External Tool Integrations. For detailed information about individual components, see the Core PE Analysis Engine ([#2](#2)), User Interface Framework ([#3](#3)), Runtime System ([#4](#4)), and External Tool Integrations ([#5](#5)).

## System Architecture Overview

PE Tree employs a layered architecture that separates concerns between PE file analysis, user interface presentation, runtime environment abstraction, and external tool integration. This design enables the same core functionality to operate consistently across different host environments.

```mermaid
graph TB
    subgraph "Application Layer"
        MainForm["pe_tree.form.Form"]
        TreeBuilder["pe_tree.tree.TreeBuilder"] 
        ContextMenu["pe_tree.contextmenu.ContextMenuHandler"]
        MapView["pe_tree.map.MapWidget"]
    end
    
    subgraph "Runtime Abstraction Layer"
        BaseRuntime["pe_tree.runtime.Runtime"]
        RuntimeSignals["pe_tree.runtime.RuntimeSignals"]
        ConfigManager["pe_tree.runtime config methods"]
    end
    
    subgraph "PE Analysis Engine"
        PEParser["pe_tree.tree PE parsing"]
        HashCalculator["pe_tree.hash_pe.HashPe"]
        DumpReconstructor["pe_tree.dump_pe.DumpPe"]
    end
    
    subgraph "Runtime Implementations"
        AppRuntime["pe_tree.__main__ runtime"]
        IDARuntime["pe_tree_ida.py runtime"]
        GhidraRuntime["pe_tree.ghidra runtime"]
        VolatilityRuntime["pe_tree.volatility runtime"]
    end
    
    MainForm --> BaseRuntime
    TreeBuilder --> BaseRuntime
    ContextMenu --> BaseRuntime
    MapView --> BaseRuntime
    
    BaseRuntime --> RuntimeSignals
    BaseRuntime --> ConfigManager
    
    TreeBuilder --> PEParser
    TreeBuilder --> HashCalculator
    ContextMenu --> DumpReconstructor
    
    BaseRuntime <|-- AppRuntime
    BaseRuntime <|-- IDARuntime
    BaseRuntime <|-- GhidraRuntime
    BaseRuntime <|-- VolatilityRuntime
```

**Sources:** [pe_tree/runtime.py:162-824](), [README.md:1-567]()

## Core Architectural Patterns

### Runtime Abstraction Pattern

The runtime abstraction is PE Tree's primary architectural pattern, implemented through the `Runtime` base class and `RuntimeSignals` proxy. This pattern enables platform-agnostic operation by providing consistent interfaces for memory access, configuration management, and environment-specific operations.

```mermaid
graph TB
    subgraph "UI Thread Operations"
        UIComponents["Form, ContextMenu, TreeBuilder"]
        RuntimeSignals["RuntimeSignals"]
        BaseRuntime["Runtime base class"]
    end
    
    subgraph "Worker Thread Operations" 
        WorkerThreads["PE parsing threads"]
        SignalsProxy["RuntimeSignals proxy"]
    end
    
    subgraph "Platform-Specific Implementations"
        AppImpl["Application runtime"]
        IDAImpl["IDA Pro runtime"] 
        GhidraImpl["Ghidra runtime"]
        VolImpl["Volatility runtime"]
    end
    
    subgraph "Platform APIs"
        FileSystem["Direct file access"]
        IDAApis["idaapi, idc modules"]
        GhidraApis["ghidra_bridge"]
        VolApis["volatility3.framework"]
    end
    
    UIComponents --> RuntimeSignals
    RuntimeSignals --> BaseRuntime
    
    WorkerThreads --> SignalsProxy
    SignalsProxy -.->|"Thread-safe Qt signals"| RuntimeSignals
    
    BaseRuntime <|-- AppImpl
    BaseRuntime <|-- IDAImpl
    BaseRuntime <|-- GhidraImpl  
    BaseRuntime <|-- VolImpl
    
    AppImpl --> FileSystem
    IDAImpl --> IDAApis
    GhidraImpl --> GhidraApis
    VolImpl --> VolApis
```

The `RuntimeSignals` class [pe_tree/runtime.py:50-161]() provides thread-safe invocation of runtime methods using Qt's signal-slot mechanism, while the `Runtime` base class [pe_tree/runtime.py:162-824]() defines the common interface implemented by platform-specific runtimes.

**Sources:** [pe_tree/runtime.py:50-161](), [pe_tree/runtime.py:162-824]()

### Configuration Management Architecture

PE Tree implements a centralized configuration system that adapts to different deployment environments while maintaining consistent behavior across platforms.

| Configuration Method | Purpose | Implementation |
|---------------------|---------|----------------|
| `read_config()` | Load configuration from INI files | [pe_tree/runtime.py:722-736]() |
| `save_config()` | Persist configuration changes | [pe_tree/runtime.py:752-777]() |
| `get_config_option()` | Thread-safe config reading | [pe_tree/runtime.py:673-701]() |
| `set_config_option()` | Thread-safe config writing | [pe_tree/runtime.py:703-721]() |

**Sources:** [pe_tree/runtime.py:722-777](), [README.md:462-505]()

## Memory Access and PE Operations

The runtime system provides abstracted interfaces for memory access and PE-specific operations that work consistently across different host environments.

```mermaid
graph LR
    subgraph "Memory Access Interface"
        GetBytes["get_bytes(start, size)"]
        GetWord["get_word(offset)"] 
        GetDword["get_dword(offset)"]
        GetQword["get_qword(offset)"]
    end
    
    subgraph "PE-Specific Operations"
        ReadPE["read_pe(image_base, size)"]
        FindPE["find_pe(cursor)"]
        FindIAT["find_iat_ptrs(pe, base, size)"]
    end
    
    subgraph "Disassembly Operations"
        InitCapstone["init_capstone(pe)"]
        JumpTo["jumpto(item, offset)"]
        ResolveAddr["resolve_address(offset)"]
    end
    
    subgraph "IDB Manipulation"
        MakeString["make_string(offset, size)"]
        MakeComment["make_comment(offset, comment)"]
        MakeName["make_name(offset, name)"]
    end
    
    GetBytes --> ReadPE
    GetWord --> FindIAT
    GetDword --> FindIAT
    InitCapstone --> JumpTo
    ResolveAddr --> FindIAT
```

The `read_pe()` method [pe_tree/runtime.py:242-274]() demonstrates the runtime's PE reconstruction capabilities, automatically fixing section pointers and calculating appropriate image sizes. The `find_iat_ptrs()` method [pe_tree/runtime.py:551-622]() uses Capstone disassembly to identify Import Address Table pointers for PE reconstruction.

**Sources:** [pe_tree/runtime.py:242-274](), [pe_tree/runtime.py:551-622](), [pe_tree/runtime.py:275-344]()

## Integration and Deployment Architecture  

PE Tree's deployment architecture supports multiple operational modes through a common core with platform-specific adaptation layers.

```mermaid
graph TB
    subgraph "Core PE Tree Package"
        CoreEngine["pe_tree.tree, hash_pe, dump_pe"]
        UIFramework["pe_tree.form, map, contextmenu"]
        RuntimeBase["pe_tree.runtime.Runtime"]
    end
    
    subgraph "Deployment Targets"
        StandaloneApp["pe-tree command"]
        CarveApp["pe-tree-carve command"]  
        IDAPlugin["pe_tree_ida.py plugin"]
        GhidraPlugin["pe-tree-ghidra command"]
        VolatilityPlugin["pe-tree-vol command"]
        MinidumpApp["pe-tree-minidump command"]
    end
    
    subgraph "Host Environments"
        Desktop["Desktop OS (Windows/Linux/Mac)"]
        IDAEnvironment["IDA Pro + IDAPython"]
        GhidraEnvironment["Ghidra + ghidra_bridge"] 
        VolatilityEnvironment["Volatility3 framework"]
    end
    
    CoreEngine --> StandaloneApp
    CoreEngine --> CarveApp
    CoreEngine --> IDAPlugin
    CoreEngine --> GhidraPlugin
    CoreEngine --> VolatilityPlugin  
    CoreEngine --> MinidumpApp
    
    UIFramework --> StandaloneApp
    UIFramework --> IDAPlugin
    UIFramework --> GhidraPlugin
    
    RuntimeBase --> StandaloneApp
    RuntimeBase --> IDAPlugin
    RuntimeBase --> GhidraPlugin
    RuntimeBase --> VolatilityPlugin
    
    StandaloneApp --> Desktop
    CarveApp --> Desktop
    IDAPlugin --> IDAEnvironment
    GhidraPlugin --> GhidraEnvironment
    VolatilityPlugin --> VolatilityEnvironment
    MinidumpApp --> Desktop
```

Each deployment mode utilizes the same core PE analysis engine while providing environment-specific runtime implementations for memory access, user interface integration, and platform APIs.

**Sources:** [README.md:57-120](), [README.md:216-460]()

## Thread Safety and Signal Architecture

PE Tree implements thread safety through Qt's signal-slot mechanism, allowing worker threads to safely invoke UI operations without direct access to UI components.

| Component | Thread Context | Synchronization Method |
|-----------|---------------|----------------------|
| `RuntimeSignals.invoke_method()` | Worker thread | Qt BlockingQueuedConnection |
| `Runtime` slot methods | UI thread | `@QtCore.pyqtSlot` decorators |
| Configuration access | Any thread | `threading.RLock` |
| Return value handling | Worker thread | `Runtime.lock` mutex |

The `invoke_method()` implementation [pe_tree/runtime.py:63-79]() uses Qt's `BlockingQueuedConnection` to ensure thread-safe method invocation, while the `lock` mechanism [pe_tree/runtime.py:67-78]() prevents race conditions on return values.

**Sources:** [pe_tree/runtime.py:50-161](), [pe_tree/runtime.py:163-177]()

## External Service Integration

PE Tree integrates with external services through configurable URL endpoints and standardized data formats, enabling integration with threat intelligence platforms and analysis tools.

```mermaid
graph LR
    subgraph "PE Tree Context Menu"
        VirusTotalSearch["VirusTotal search actions"]
        CyberChefExport["CyberChef export actions"] 
        ExternalToolLaunch["External tool launches"]
    end
    
    subgraph "Configuration System"
        VirusTotalURL["virustotal_url config"]
        CyberChefURL["cyberchef_url config"]
        CustomURLs["Custom tool URLs"]
    end
    
    subgraph "External Services"
        VirusTotalService["VirusTotal web interface"]
        CyberChefService["CyberChef analysis platform"]
        DisassemblerServices["IDA Pro, Ghidra navigation"]
    end
    
    VirusTotalSearch --> VirusTotalURL
    CyberChefExport --> CyberChefURL
    ExternalToolLaunch --> CustomURLs
    
    VirusTotalURL --> VirusTotalService
    CyberChefURL --> CyberChefService
    CustomURLs --> DisassemblerServices
```

The configuration system supports customizable service endpoints [README.md:506-517](), enabling organizations to use private instances of analysis tools while maintaining the same user interface workflows.

**Sources:** [README.md:506-517](), [pe_tree/runtime.py:752-777]()

---

# Page: Core PE Analysis Engine

# Core PE Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pe_tree/dump_pe.py](pe_tree/dump_pe.py)
- [pe_tree/hash_pe.py](pe_tree/hash_pe.py)
- [pe_tree/tree.py](pe_tree/tree.py)

</details>



## Purpose and Scope

The Core PE Analysis Engine provides the fundamental PE file processing, parsing, and analysis capabilities that form the heart of PE Tree. This engine handles the low-level operations of reading PE files from various sources, parsing their structures, calculating cryptographic hashes, and reconstructing PE files from memory with Import Address Table (IAT) rebuilding.

For GUI components and user interaction features, see [User Interface Framework](#3). For runtime abstraction and platform-specific integrations, see [Runtime System](#4).

## Architecture Overview

The Core PE Analysis Engine consists of three main components that work together to provide comprehensive PE file analysis:

```mermaid
graph TB
    subgraph "Core PE Analysis Engine"
        PETree["PETree Class<br/>(pe_tree/tree.py)"]
        HashPE["PE Hashing Functions<br/>(pe_tree/hash_pe.py)"]
        DumpPE["DumpPEFile Class<br/>(pe_tree/dump_pe.py)"]
    end
    
    subgraph "External Dependencies"
        PEFile["pefile Library"]
        Runtime["Runtime System"]
        QtCore["PyQt5.QtCore"]
    end
    
    subgraph "Data Sources"
        DiskFiles["Disk Files"]
        MemoryImages["Memory Images"]
        DirectData["Direct Data"]
    end
    
    subgraph "Output Products"
        TreeModel["Hierarchical Tree Model"]
        HashResults["Hash Results"]
        ReconstructedPE["Reconstructed PE Files"]
        MapRegions["Memory Map Regions"]
    end
    
    DiskFiles --> PETree
    MemoryImages --> PETree
    DirectData --> PETree
    
    PETree --> HashPE
    PETree --> DumpPE
    
    PEFile --> PETree
    PEFile --> HashPE
    PEFile --> DumpPE
    
    Runtime --> PETree
    Runtime --> DumpPE
    
    QtCore --> PETree
    
    PETree --> TreeModel
    PETree --> MapRegions
    HashPE --> HashResults
    DumpPE --> ReconstructedPE
```

**PE File Processing Data Flow**

The engine processes PE files through a multi-stage pipeline where each component has specific responsibilities:

```mermaid
sequenceDiagram
    participant Input as "PE Input Source"
    participant PETree as "PETree.run()"
    participant HashPE as "hash_pe_file()"
    participant PEFile as "pefile.PE"
    participant DumpPE as "DumpPEFile.dump()"
    participant Output as "Analysis Results"
    
    Input->>PETree: "PE data/filename/image_base"
    PETree->>HashPE: "Calculate hashes"
    HashPE-->>PETree: "Hash results dict"
    PETree->>PEFile: "Parse PE structure"
    PEFile-->>PETree: "Parsed PE object"
    PETree->>PETree: "Build tree hierarchy"
    PETree->>PETree: "Create map regions"
    alt "Memory PE with IAT reconstruction"
        PETree->>DumpPE: "Reconstruct PE"
        DumpPE-->>PETree: "Reconstructed PE data"
    end
    PETree->>Output: "Tree model + regions"
```

Sources: [pe_tree/tree.py:70-124](), [pe_tree/hash_pe.py:46-64](), [pe_tree/dump_pe.py:29-57]()

## PE File Parsing and Tree Construction

The `PETree` class serves as the primary engine for parsing PE files and constructing hierarchical tree representations. It operates as a Qt `QRunnable` to enable background processing without blocking the user interface.

### Core Processing Logic

The `PETree.run()` method implements the main processing pipeline:

| Processing Stage | Function | Purpose |
|-----------------|----------|---------|
| Input Validation | [pe_tree/tree.py:136-138]() | Validates input sources (file, memory, direct data) |
| Data Acquisition | [pe_tree/tree.py:140-172]() | Reads PE data from disk or memory via runtime |
| PE Parsing | [pe_tree/tree.py:158-181]() | Creates `pefile.PE` object from data |
| Hash Calculation | [pe_tree/tree.py:169-194]() | Calculates comprehensive hash sets |
| Tree Construction | [pe_tree/tree.py:214-1148]() | Builds hierarchical tree structure |
| Region Mapping | [pe_tree/tree.py:296-769]() | Creates memory map regions |

### Tree Structure Generation

The engine creates a hierarchical representation of PE structures using specialized `QStandardItem` subclasses:

```mermaid
graph TD
    RootItem["HeaderItem<br/>(filename)"]
    
    subgraph "PE Structure Tree"
        DOSHeader["IMAGE_DOS_HEADER"]
        DOSStub["DOS_STUB"]
        NTHeaders["IMAGE_NT_HEADERS"]
        FileHeader["FILE_HEADER"]
        OptionalHeader["OPTIONAL_HEADER"]
        DataDirectory["DATA_DIRECTORY"]
        Sections["IMAGE_SECTION_HEADER"]
        Imports["IMAGE_IMPORT_DESCRIPTOR"]
        Exports["IMAGE_EXPORT_DESCRIPTOR"]
        Resources["IMAGE_RESOURCE_DIRECTORY"]
        Security["Security Directory"]
        Overlay["Overlay Data"]
    end
    
    RootItem --> DOSHeader
    RootItem --> DOSStub
    RootItem --> NTHeaders
    NTHeaders --> FileHeader
    NTHeaders --> OptionalHeader
    OptionalHeader --> DataDirectory
    RootItem --> Sections
    RootItem --> Imports
    RootItem --> Exports
    RootItem --> Resources
    RootItem --> Security
    RootItem --> Overlay
```

### Key Methods and Data Structures

The `PETree` class provides several critical methods:

- `dump()` method [pe_tree/tree.py:1206-1235](): Converts pefile structures to displayable dictionary format
- `comment_item()` method [pe_tree/tree.py:1236-1251](): Adds structural comments to disassemblers
- `get_offset_from_rva()` method [pe_tree/tree.py:1260-1267](): Converts RVAs to file offsets
- `va_to_rva()` method [pe_tree/tree.py:1252-1259](): Converts virtual addresses to RVAs

Sources: [pe_tree/tree.py:70-124](), [pe_tree/tree.py:125-1235](), [pe_tree/qstandarditems.py]()

## PE File Hashing System

The hashing system provides comprehensive cryptographic analysis of PE file components through the `hash_pe_file()` function and supporting utilities.

### Hash Coverage Matrix

The system calculates hashes for multiple PE components to enable detailed analysis:

| Component | Hash Types | Entropy | Purpose |
|-----------|------------|---------|---------|
| Complete File | MD5, SHA1, SHA256 | ✓ | Overall file identification |
| File (no overlay) | MD5, SHA1, SHA256 | ✓ | Core PE without overlays |
| DOS Stub | MD5, SHA1, SHA256 | ✓ | Stub program analysis |
| Individual Sections | MD5, SHA256 | ✓ | Section-level comparison |
| Resources | MD5, SHA1, SHA256 | ✓ | Resource extraction/analysis |
| Security Directory | MD5, SHA1, SHA256 | ✓ | Certificate analysis |
| Overlay Data | MD5, SHA1, SHA256 | ✓ | Appended data analysis |

### Hash Calculation Architecture

```mermaid
graph LR
    Input["PE File Data"]
    
    subgraph "hash_pe_file() Function"
        Parser["pefile.PE Parser"]
        Hasher["hash_data() Function"]
        EntropyCalc["entropy_H Calculator"]
    end
    
    subgraph "Hash Results"
        FileHashes["File-level Hashes"]
        SectionHashes["Section Hashes"]
        ResourceHashes["Resource Hashes"]
        OverlayHashes["Overlay Hashes"]
    end
    
    Input --> Parser
    Parser --> Hasher
    Hasher --> EntropyCalc
    
    Hasher --> FileHashes
    Hasher --> SectionHashes
    Hasher --> ResourceHashes
    Hasher --> OverlayHashes
```

The `hash_data()` function [pe_tree/hash_pe.py:25-44]() serves as the core hashing primitive, calculating MD5, SHA1, SHA256, and entropy for any data block using consistent algorithms.

### Process Pool Integration

The hashing system supports multiprocess execution for performance:

```python
# Process pool usage pattern from tree.py
if self.form.processpool:
    pe_hashes = json.loads(self.form.processpool.apply_async(
        pe_tree.hash_pe.hash_pe_file, (filename,)
    ).get())
```

Sources: [pe_tree/hash_pe.py:25-145](), [pe_tree/tree.py:189-194]()

## PE File Reconstruction and Dumping

The `DumpPEFile` class handles PE file reconstruction from memory with sophisticated Import Address Table (IAT) rebuilding capabilities.

### IAT Reconstruction Strategies

The dumping system supports multiple IAT reconstruction approaches:

| Strategy | Trigger Condition | Method | Use Case |
|----------|-------------------|--------|----------|
| Existing IAT | `keep_iat_ptrs=True` | Preserve original IAT | Minimal modification needed |
| Directory-based | Default behavior | Use `IMAGE_DIRECTORY_ENTRY_IAT` | Standard PE files |
| Discovery-based | `find_iat_ptrs=True` | Scan for IAT references | Packed/modified PEs |
| Manual Override | `iat_ptrs` provided | Use supplied IAT list | Custom reconstruction |
| RVA Override | `iat_rva`/`iat_size` set | Use specified location | Malware analysis |

### Reconstruction Process Flow

```mermaid
flowchart TD
    StartDump["DumpPEFile.dump()"]
    
    FixSections["Fix Section Pointers<br/>[dump_pe.py:100-114]"]
    
    DecideIAT{"IAT Strategy?"}
    
    FindIAT["Find IAT Pointers<br/>[dump_pe.py:116-118]"]
    UseExisting["Use Existing IAT<br/>[dump_pe.py:120-181]"]
    KeepOriginal["Keep Original IAT"]
    
    BuildModules["Build Module List<br/>[dump_pe.py:186-214]"]
    
    ConstructTables["Construct HNT/IDT<br/>[dump_pe.py:216-272]"]
    
    PatchAddresses["Patch IAT References<br/>[dump_pe.py:276-282]"]
    
    UpdateDirectories["Update Data Directories<br/>[dump_pe.py:284-296]"]
    
    CreateSection["Create .pe_tree Section<br/>[dump_pe.py:324-352]"]
    
    FinalizeHeaders["Update Headers<br/>[dump_pe.py:298-318]"]
    
    OutputPE["Return PE Data"]
    
    StartDump --> FixSections
    FixSections --> DecideIAT
    
    DecideIAT -->|"find_iat_ptrs"| FindIAT
    DecideIAT -->|"keep_iat_ptrs"| KeepOriginal
    DecideIAT -->|"default"| UseExisting
    
    FindIAT --> BuildModules
    UseExisting --> BuildModules
    KeepOriginal --> UpdateDirectories
    
    BuildModules --> ConstructTables
    ConstructTables --> PatchAddresses
    PatchAddresses --> UpdateDirectories
    UpdateDirectories --> CreateSection
    CreateSection --> FinalizeHeaders
    FinalizeHeaders --> OutputPE
```

### Architecture Support

The dumping system handles both 32-bit and 64-bit PE files through architecture-specific configurations:

```python
# Architecture detection and configuration
if pe.FILE_HEADER.Machine == pefile.MACHINE_TYPE["IMAGE_FILE_MACHINE_AMD64"]:
    self.ptr_size = 8
    self.ptr_format = "<Q"
    self.set_word = pe.set_qword_at_rva
    self.get_word = self.runtime.get_qword
else:
    self.ptr_size = 4
    self.ptr_format = "<I"
    self.set_word = pe.set_dword_at_rva
    self.get_word = self.runtime.get_dword
```

The system creates a new `.pe_tree` section to store reconstructed import data, ensuring the dumped PE file maintains proper structure while clearly marking it as reconstructed.

Sources: [pe_tree/dump_pe.py:29-378](), [pe_tree/dump_pe.py:88-365]()

## Integration Architecture

The Core PE Analysis Engine integrates with other PE Tree components through well-defined interfaces:

```mermaid
graph TB
    subgraph "Core Engine Components"
        PETreeClass["PETree Class"]
        HashFunctions["Hash Functions"]
        DumpClass["DumpPEFile Class"]
    end
    
    subgraph "External Interfaces"
        RuntimeSignals["RuntimeSignals"]
        PETreeForm["PETreeForm"]
        QStandardItems["QStandardItem Classes"]
        MapRegions["Map Region Classes"]
    end
    
    subgraph "Signal Flow"
        ProcessFile["process_file Signal"]
        UpdateUI["update_ui Signal"]
        ThreadStop["stop_event"]
    end
    
    PETreeClass -->|"runtime callbacks"| RuntimeSignals
    PETreeClass -->|"tree construction"| QStandardItems
    PETreeClass -->|"region creation"| MapRegions
    PETreeClass -->|"hash calculation"| HashFunctions
    PETreeClass -->|"PE reconstruction"| DumpClass
    
    PETreeForm -->|"configuration"| PETreeClass
    PETreeForm -->|"thread control"| ThreadStop
    
    PETreeClass -->|"progress updates"| ProcessFile
    PETreeClass -->|"completion signal"| UpdateUI
    
    RuntimeSignals -->|"memory access"| DumpClass
```

The engine operates as a background thread through Qt's threading system, communicating with the GUI through signals and providing results through structured tree models and memory map regions.

Sources: [pe_tree/tree.py:65-124](), [pe_tree/form.py](), [pe_tree/runtime.py]()

---

# Page: PE File Parsing and Tree Construction

# PE File Parsing and Tree Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/tree.py](pe_tree/tree.py)

</details>



This document covers the core PE file parsing engine that constructs hierarchical tree representations of Portable Executable (PE) file structures. The system handles PE files from various sources (disk files, memory images, direct data) and creates both tree view components and memory map regions for visualization.

For PE file hashing and entropy calculation, see [PE File Hashing System](#2.2). For PE file reconstruction capabilities, see [PE File Reconstruction and Dumping](#2.3). For tree view display components, see [Tree View Components](#3.4).

## System Architecture

The PE parsing and tree construction system consists of several key components that work together to analyze PE files and create hierarchical representations:

```mermaid
graph TB
    subgraph "Input Sources"
        FileInput["File Path<br/>(filename parameter)"]
        MemoryInput["Memory Image<br/>(image_base parameter)"]
        DirectInput["Direct Data<br/>(data parameter)"]
    end
    
    subgraph "Core Parser"
        PETree["PETree<br/>(QRunnable)"]
        PEFileLib["pefile.PE<br/>(External Library)"]
        RuntimeLayer["pe_tree.runtime<br/>(Memory Access)"]
    end
    
    subgraph "Tree Construction"
        HeaderItems["pe_tree.qstandarditems.HeaderItem"]
        PEFileItems["pe_tree.qstandarditems.PEFileItem"]
        SaveableItems["pe_tree.qstandarditems.SaveableHeaderItem"]
        SpecializedItems["Specialized Items<br/>(SizeItem, EntropyItem, etc.)"]
    end
    
    subgraph "Output Products"
        TreeStructure["Hierarchical Tree<br/>(root_item)"]
        FileRegions["Memory Map Regions<br/>(regions list)"]
        HashData["PE Hash Data<br/>(pe_tree.hash_pe)"]
    end
    
    FileInput --> PETree
    MemoryInput --> PETree
    DirectInput --> PETree
    
    PETree --> PEFileLib
    PETree --> RuntimeLayer
    PETree --> HeaderItems
    PETree --> PEFileItems
    PETree --> SaveableItems
    PETree --> SpecializedItems
    
    HeaderItems --> TreeStructure
    PEFileItems --> TreeStructure
    SaveableItems --> TreeStructure
    SpecializedItems --> TreeStructure
    
    PETree --> FileRegions
    PETree --> HashData
```

**Sources:** [pe_tree/tree.py:70-124]()

## Core Classes and Components

### PETree Class

The `PETree` class is the main parsing engine, implemented as a `QtCore.QRunnable` for threaded execution:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `__init__()` | Initialize parser with input source | Sets up form, filename, image_base, data parameters |
| `run()` | Main parsing thread execution | Orchestrates entire parsing workflow |
| `dump()` | Extract pefile structure data | Converts pefile objects to displayable format |
| `comment_item()` | Annotate structures in disassembler | Adds comments to IDA Pro for loaded PE files |

```mermaid
graph LR
    subgraph "PETree Initialization"
        Constructor["PETree.__init__()"]
        FormRef["self.form<br/>(PETreeForm reference)"]
        RuntimeRef["self.runtime<br/>(RuntimeSignals wrapper)"]
        InputParams["Input Parameters<br/>(filename, image_base, data)"]
    end
    
    subgraph "Parsing State"
        PEObject["self.pe<br/>(pefile.PE instance)"]
        DataBuffer["self.data<br/>(PE file bytes)"]
        RegionsList["self.regions<br/>(FileRegion list)"]
        TreeItems["self.root_item<br/>(Tree structure)"]
    end
    
    Constructor --> FormRef
    Constructor --> RuntimeRef
    Constructor --> InputParams
    
    FormRef --> PEObject
    InputParams --> DataBuffer
    PEObject --> RegionsList
    PEObject --> TreeItems
```

**Sources:** [pe_tree/tree.py:91-124](), [pe_tree/tree.py:126-986]()

### PE Structure Parsing Workflow

The parsing process follows a structured workflow that extracts and organizes PE file components:

```mermaid
flowchart TD
    Start["PETree.run() Start"]
    
    subgraph "Data Acquisition"
        CheckInput["Check Input Source<br/>(file/memory/data)"]
        ReadFile["Read from File<br/>(pefile.PE(filename))"]
        ReadMemory["Read from Memory<br/>(runtime.read_pe())"]
        UseDirectData["Use Direct Data<br/>(data parameter)"]
    end
    
    subgraph "PE Parsing"
        CreatePE["Create pefile.PE Instance"]
        HashCalculation["Calculate Hashes<br/>(pe_tree.hash_pe)"]
        InitCapstone["Initialize Disassembler<br/>(runtime.init_capstone)"]
    end
    
    subgraph "Tree Construction"
        CreateRoot["Create Root HeaderItem<br/>(filename)"]
        ParseDOSHeader["Parse IMAGE_DOS_HEADER"]
        ParseNTHeaders["Parse IMAGE_NT_HEADERS"]
        ParseSections["Parse IMAGE_SECTION_HEADER"]
        ParseImports["Parse IMAGE_IMPORT_DESCRIPTOR"]
        ParseExports["Parse IMAGE_EXPORT_DESCRIPTOR"]
        ParseResources["Parse IMAGE_RESOURCE_DIRECTORY"]
        ParseOverlay["Parse Overlay Data"]
    end
    
    subgraph "Region Mapping"
        CreateRegions["Create FileRegion Objects<br/>(pe_tree.map.FileRegion)"]
        MapStructures["Map PE Structures to Memory"]
    end
    
    Start --> CheckInput
    CheckInput --> ReadFile
    CheckInput --> ReadMemory
    CheckInput --> UseDirectData
    
    ReadFile --> CreatePE
    ReadMemory --> CreatePE
    UseDirectData --> CreatePE
    
    CreatePE --> HashCalculation
    HashCalculation --> InitCapstone
    InitCapstone --> CreateRoot
    
    CreateRoot --> ParseDOSHeader
    ParseDOSHeader --> ParseNTHeaders
    ParseNTHeaders --> ParseSections
    ParseSections --> ParseImports
    ParseImports --> ParseExports
    ParseExports --> ParseResources
    ParseResources --> ParseOverlay
    
    ParseOverlay --> CreateRegions
    CreateRegions --> MapStructures
```

**Sources:** [pe_tree/tree.py:126-985]()

## PE Structure Analysis

### Header Processing

The system processes PE headers in a hierarchical manner, creating tree nodes for each structural component:

| PE Structure | Tree Item Type | Key Information Extracted |
|-------------|----------------|---------------------------|
| `IMAGE_DOS_HEADER` | `HeaderItem` | MZ signature, e_lfanew pointer |
| `DOS_STUB` | `SaveableHeaderItem` | Size, entropy, ASCII strings |
| `RICH_HEADER` | `HeaderItem` | Compiler information, checksums |
| `IMAGE_NT_HEADERS` | `HeaderItem` | PE signature validation |
| `IMAGE_FILE_HEADER` | `HeaderItem` | Architecture, characteristics |
| `IMAGE_OPTIONAL_HEADER` | `HeaderItem` | Subsystem, linker version, DLL characteristics |

```mermaid
graph TB
    subgraph "Header Parsing Flow"
        DOSHeader["IMAGE_DOS_HEADER<br/>dump(pe.DOS_HEADER)"]
        DOSStub["DOS_STUB<br/>pe.get_data(64, e_lfanew)"]
        RichHeader["RICH_HEADER<br/>(if present)"]
        NTHeaders["IMAGE_NT_HEADERS<br/>dump(pe.NT_HEADERS)"]
        FileHeader["IMAGE_FILE_HEADER<br/>dump(pe.FILE_HEADER)"]
        OptionalHeader["IMAGE_OPTIONAL_HEADER<br/>dump(pe.OPTIONAL_HEADER)"]
        DataDirectory["DATA_DIRECTORY<br/>pe.OPTIONAL_HEADER.DATA_DIRECTORY"]
    end
    
    subgraph "Enhancement Processing"
        MachineType["Machine Type Lookup<br/>(pefile.MACHINE_TYPE)"]
        Characteristics["Characteristics Parsing<br/>(pefile.image_characteristics)"]
        SubsystemType["Subsystem Lookup<br/>(pefile.SUBSYSTEM_TYPE)"]
        LinkerVersion["Linker Version Mapping"]
        CompilerInfo["Compiler Tool Detection<br/>(compiler_ids lookup)"]
    end
    
    DOSHeader --> DOSStub
    DOSStub --> RichHeader
    RichHeader --> NTHeaders
    NTHeaders --> FileHeader
    FileHeader --> OptionalHeader
    OptionalHeader --> DataDirectory
    
    FileHeader --> MachineType
    FileHeader --> Characteristics
    OptionalHeader --> SubsystemType
    OptionalHeader --> LinkerVersion
    RichHeader --> CompilerInfo
```

**Sources:** [pe_tree/tree.py:295-474]()

### Section Analysis

PE sections are processed with comprehensive analysis including entropy calculation and hash generation:

```mermaid
graph LR
    subgraph "Section Processing"
        SectionHeader["IMAGE_SECTION_HEADER<br/>for section in pe.sections"]
        SectionDump["dump(section)<br/>Extract section metadata"]
        SectionName["Section Name<br/>item['key'] == 'Name'"]
        Characteristics["Section Characteristics<br/>IMAGE_SCN_* flags"]
    end
    
    subgraph "Section Analysis"
        HashCalculation["Section Hashes<br/>(MD5, SHA256)"]
        EntropyCalc["Entropy Calculation<br/>(section_hashes['entropy'])"]
        RatioCalc["Compression Ratio<br/>(RatioItem)"]
        RegionMapping["FileRegion Creation<br/>(start, size, RVA)"]
    end
    
    SectionHeader --> SectionDump
    SectionDump --> SectionName
    SectionDump --> Characteristics
    
    SectionName --> HashCalculation
    SectionName --> EntropyCalc
    SectionName --> RatioCalc
    SectionName --> RegionMapping
```

**Sources:** [pe_tree/tree.py:476-526]()

## Import and Export Processing

### Import Table Analysis

The system processes import tables with special handling for IDA Pro integration:

```mermaid
flowchart TD
    subgraph "Import Processing"
        ImportDir["DIRECTORY_ENTRY_IMPORT<br/>pe.DIRECTORY_ENTRY_IMPORT"]
        DLLEntry["Import DLL Entry<br/>entry.dll"]
        ImportFunction["Import Function<br/>imp in entry.imports"]
    end
    
    subgraph "IDA Integration"
        OrdinalCheck["Check if Ordinal Import<br/>(imp.name is None)"]
        GetLabel["runtime.get_label(imp.address)"]
        NameImport["runtime.make_name(imp.address)"]
        MakeData["runtime.make_dword/qword()"]
    end
    
    subgraph "Tree Construction"
        DLLItem["HeaderItem(entry.dll)"]
        FunctionItem["PEFileItem(function_name)"]
        AddressItem["PEFileItem(address)"]
    end
    
    ImportDir --> DLLEntry
    DLLEntry --> ImportFunction
    ImportFunction --> OrdinalCheck
    
    OrdinalCheck --> GetLabel
    GetLabel --> NameImport
    NameImport --> MakeData
    
    DLLEntry --> DLLItem
    ImportFunction --> FunctionItem
    ImportFunction --> AddressItem
```

**Sources:** [pe_tree/tree.py:528-581]()

### Export Table Analysis

Export processing handles both named exports and forwarded functions:

| Export Type | Processing Method | Tree Representation |
|-------------|------------------|-------------------|
| Named Export | `exp.name` extraction | `PEFileItem(export_name)` |
| Ordinal Export | `exp.ordinal` formatting | `PEFileItem("name@ordinal")` |
| Forwarded Export | `exp.forwarder` parsing | `PEFileItem("name -> target")` |

**Sources:** [pe_tree/tree.py:583-611]()

## Resource and Overlay Handling

### Resource Directory Processing

The system provides comprehensive resource analysis with file type detection:

```mermaid
graph TB
    subgraph "Resource Processing"
        ResourceDir["IMAGE_RESOURCE_DIRECTORY<br/>pe.DIRECTORY_ENTRY_RESOURCE"]
        ResourceType["Resource Type<br/>(RT_ICON, RT_MANIFEST, etc.)"]
        ResourceLang["Resource Language<br/>(LANG_* constants)"]
        ResourceData["Resource Data<br/>(mapped_data extraction)"]
    end
    
    subgraph "File Type Detection"
        FileTypeGuess["filetype.guess(data)<br/>(if HAVE_FILETYPE)"]
        MimeType["MIME Type Detection"]
        ExtensionMap["File Extension Mapping"]
        IconProcessing["Icon Data Processing<br/>(RT_ICON special handling)"]
    end
    
    subgraph "Tree Integration"
        SaveableItem["SaveableHeaderItem<br/>(with data, filename, ext)"]
        HashValues["Resource Hashes<br/>(entropy, SHA256)"]
        RegionCreate["FileRegion Creation<br/>(resource mapping)"]
    end
    
    ResourceDir --> ResourceType
    ResourceType --> ResourceLang
    ResourceLang --> ResourceData
    
    ResourceData --> FileTypeGuess
    FileTypeGuess --> MimeType
    MimeType --> ExtensionMap
    ResourceType --> IconProcessing
    
    ResourceData --> SaveableItem
    ResourceData --> HashValues
    ResourceData --> RegionCreate
```

**Sources:** [pe_tree/tree.py:675-780]()

### Certificate and Overlay Analysis

The system handles digital certificates and overlay data with comprehensive parsing:

```mermaid
flowchart LR
    subgraph "Overlay Detection"
        OverlayStart["pe.get_overlay_data_start_offset()"]
        OverlayData["pe.get_overlay()"]
        SecurityDir["IMAGE_DIRECTORY_ENTRY_SECURITY"]
    end
    
    subgraph "Certificate Processing"
        CMSParsing["cms.ContentInfo.load()<br/>(ASN.1 parsing)"]
        X509Cert["x509.load_der_x509_certificate()"]
        CertInfo["Certificate Information<br/>(subject, issuer, validity)"]
    end
    
    subgraph "Tree Output"
        SecurityItem["SECURITY_DIRECTORY<br/>(SaveableHeaderItem)"]
        CertificateItem["Certificate Details<br/>(subject, serial, fingerprint)"]
        OverlayItem["OVERLAY<br/>(remaining data)"]
    end
    
    OverlayStart --> OverlayData
    OverlayData --> SecurityDir
    SecurityDir --> CMSParsing
    CMSParsing --> X509Cert
    X509Cert --> CertInfo
    
    SecurityDir --> SecurityItem
    CertInfo --> CertificateItem
    OverlayData --> OverlayItem
```

**Sources:** [pe_tree/tree.py:880-970]()

## Memory Mapping and Visualization

### FileRegion Creation

The system creates `FileRegion` objects for memory map visualization:

| Region Type | RVA Calculation | Size Determination |
|-------------|----------------|-------------------|
| Headers | `image_base + file_offset` | `structure.sizeof()` |
| Sections | `image_base + section.VirtualAddress` | `section.SizeOfRawData` |
| Resources | `image_base + offset_to_data` | `resource.Size` |
| Overlay | `image_base + overlay_offset` | `len(overlay_data)` |

```mermaid
graph TD
    subgraph "Region Mapping Process"
        StructureParse["Parse PE Structure"]
        CalculateRVA["Calculate RVA<br/>(image_base + offset)"]
        DetermineSize["Determine Size<br/>(structure or data length)"]
        CreateRegion["pe_tree.map.FileRegion()<br/>(name, item, rva, start, size)"]
    end
    
    subgraph "Region Types"
        HeaderRegions["Header Regions<br/>(DOS, NT, FILE, OPTIONAL)"]
        SectionRegions["Section Regions<br/>(per section mapping)"]
        ResourceRegions["Resource Regions<br/>(per resource mapping)"]
        OverlayRegions["Overlay Regions<br/>(certificates, overlay data)"]
    end
    
    StructureParse --> CalculateRVA
    CalculateRVA --> DetermineSize
    DetermineSize --> CreateRegion
    
    CreateRegion --> HeaderRegions
    CreateRegion --> SectionRegions
    CreateRegion --> ResourceRegions
    CreateRegion --> OverlayRegions
```

**Sources:** [pe_tree/tree.py:296](), [pe_tree/tree.py:515](), [pe_tree/tree.py:769]()

## Utility Functions and Address Translation

### Address Conversion Methods

The system provides essential address translation utilities:

| Method | Purpose | Implementation |
|--------|---------|---------------|
| `va_to_rva()` | Convert virtual address to RVA | Subtracts `ImageBase` if within PE bounds |
| `get_offset_from_rva()` | Convert RVA to file offset | Uses `pefile.get_offset_from_rva()` with exception handling |
| `dump()` | Extract structure fields | Iterates through `pefile` object `__keys__` |

**Sources:** [pe_tree/tree.py:1094-1123](), [pe_tree/tree.py:1013-1092]()

## Integration Points

### Runtime System Integration

The parser integrates with the runtime abstraction layer for cross-platform compatibility:

- **Memory Access**: `runtime.read_pe()` for memory-based PE files
- **Disassembler Integration**: `runtime.init_capstone()` for instruction analysis  
- **IDA Pro Integration**: `runtime.make_comment()`, `runtime.make_name()` for annotations
- **Configuration**: `runtime.get_config_option()` for behavior control

### UI Thread Communication

The system uses PyQt5 signals for thread-safe UI updates:

- **`PETreeSignals.update_ui`**: Emitted when parsing completes
- **`PETreeSignals.process_file`**: Emitted during file processing
- **Exception Handling**: Errors converted to `ErrorItem` tree nodes

**Sources:** [pe_tree/tree.py:65-68](), [pe_tree/tree.py:972-985]()

---

# Page: PE File Hashing System

# PE File Hashing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pe_tree/hash_pe.py](pe_tree/hash_pe.py)

</details>



## Purpose and Scope

The PE File Hashing System provides comprehensive cryptographic hashing and entropy calculation capabilities for Portable Executable (PE) files and their constituent components. This system calculates MD5, SHA1, and SHA256 hashes along with entropy values for different regions of PE files, including sections, resources, overlays, and security directories.

For information about PE file structure parsing and tree construction, see [PE File Parsing and Tree Construction](#2.1). For PE file reconstruction capabilities, see [PE File Reconstruction and Dumping](#2.3).

## System Architecture

The hashing system is implemented as a standalone module that can operate both synchronously and asynchronously through multiprocessing. The architecture centers around two primary functions that work together to provide comprehensive PE file analysis.

```mermaid
graph TD
    entry["hash_pe_file()"] --> data_input["Data Input Sources"]
    data_input --> file_path["File Path"]
    data_input --> raw_data["Raw bytes"]
    data_input --> pe_object["pefile.PE object"]
    
    entry --> pe_parse["PE File Parsing"]
    pe_parse --> entropy_calc["entropy_H()"]
    
    entry --> hash_components["Hash PE Components"]
    hash_components --> entire_file["Entire File"]
    hash_components --> dos_stub["DOS Stub"]
    hash_components --> sections["PE Sections"]
    hash_components --> resources["Resources"]
    hash_components --> security_dir["Security Directory"]
    hash_components --> overlay["Overlay Data"]
    
    hash_components --> hash_data_func["hash_data()"]
    hash_data_func --> md5["MD5 Hash"]
    hash_data_func --> sha1["SHA1 Hash"]
    hash_data_func --> sha256["SHA256 Hash"]
    hash_data_func --> entropy["Entropy Value"]
    hash_data_func --> size["Data Size"]
    
    hash_data_func --> result["Hash Dictionary"]
    result --> json_output["JSON Output"]
    result --> dict_output["Dict Output"]
```

Sources: [pe_tree/hash_pe.py:46-145]()

## Core Hashing Function

The `hash_data()` function serves as the fundamental hashing primitive, calculating multiple hash algorithms and entropy for any given data block. This function is designed to work with pefile's entropy calculation implementation.

```mermaid
graph LR
    input_data["data (bytes)"] --> hashlib_md5["hashlib.md5()"]
    input_data --> hashlib_sha1["hashlib.sha1()"]
    input_data --> hashlib_sha256["hashlib.sha256()"]
    input_data --> entropy_H["entropy_H()"]
    input_data --> len_func["len()"]
    
    hashlib_md5 --> md5_hex["md5.hexdigest()"]
    hashlib_sha1 --> sha1_hex["sha1.hexdigest()"]
    hashlib_sha256 --> sha256_hex["sha256.hexdigest()"]
    entropy_H --> entropy_value["entropy value"]
    len_func --> size_value["size value"]
    
    md5_hex --> result_dict["Result Dictionary"]
    sha1_hex --> result_dict
    sha256_hex --> result_dict
    entropy_value --> result_dict
    size_value --> result_dict
```

The function returns a dictionary with the following structure:

| Key | Type | Description |
|-----|------|-------------|
| `md5` | string | MD5 hash hexdigest |
| `sha1` | string | SHA1 hash hexdigest |
| `sha256` | string | SHA256 hash hexdigest |
| `entropy` | float | Shannon entropy value |
| `size` | integer | Data size in bytes |

Sources: [pe_tree/hash_pe.py:25-44]()

## PE Component Processing Pipeline

The `hash_pe_file()` function implements a comprehensive pipeline that processes different regions of a PE file systematically. The function can operate in multiple modes: file path input, raw data input, or with a pre-parsed pefile object.

```mermaid
flowchart TD
    start["hash_pe_file()"] --> init_hashes["Initialize file_hashes Dictionary"]
    init_hashes --> pe_check{"pe object provided?"}
    pe_check -->|No| create_pe["pefile.PE(filename)"]
    pe_check -->|Yes| get_entropy["Get entropy_H from PE"]
    create_pe --> get_entropy
    
    get_entropy --> data_check{"data provided?"}
    data_check -->|No| read_file["Read file data"]
    data_check -->|Yes| hash_full["Hash entire file"]
    read_file --> hash_full
    
    hash_full --> dos_check{"DOS stub exists?"}
    dos_check -->|Yes| hash_dos["Hash DOS stub data[64:e_lfanew]"]
    dos_check -->|No| hash_sections
    hash_dos --> hash_sections["Hash PE sections"]
    
    hash_sections --> resource_check{"DIRECTORY_ENTRY_RESOURCE exists?"}
    resource_check -->|Yes| process_resources["Process resource tree"]
    resource_check -->|No| overlay_check
    
    process_resources --> iterate_types["Iterate resource_type.directory.entries"]
    iterate_types --> iterate_ids["Iterate resource_id.directory.entries"]
    iterate_ids --> iterate_langs["Iterate resource_language.directory.entries"]
    iterate_langs --> extract_resource["Extract resource data from mapped_data"]
    extract_resource --> hash_resource["Hash resource data"]
    hash_resource --> overlay_check
    
    overlay_check{"Overlay exists?"} -->|Yes| process_overlay["Process overlay"]
    overlay_check -->|No| return_result
    
    process_overlay --> security_check{"Security directory in overlay?"}
    security_check -->|Yes| hash_security["Hash security directory"]
    security_check -->|No| hash_overlay
    hash_security --> hash_overlay["Hash remaining overlay"]
    hash_overlay --> hash_no_overlay["Hash file without overlay"]
    hash_no_overlay --> return_result["Return JSON or dict"]
```

Sources: [pe_tree/hash_pe.py:46-145]()

## Hash Result Structure

The system produces a comprehensive hash dictionary containing separate hash calculations for each PE component:

```mermaid
graph TD
    file_hashes["file_hashes Dictionary"] --> file["file"]
    file_hashes --> file_no_overlay["file_no_overlay"]
    file_hashes --> dos_stub["dos_stub"]
    file_hashes --> sections["sections[]"]
    file_hashes --> resources["resources[]"]
    file_hashes --> security_directory["security_directory"]
    file_hashes --> overlay["overlay"]
    
    file --> file_hash_data["Hash Data Object"]
    file_no_overlay --> file_no_overlay_hash["Hash Data Object"]
    dos_stub --> dos_hash_data["Hash Data Object"]
    security_directory --> security_hash_data["Hash Data Object"]
    overlay --> overlay_hash_data["Hash Data Object"]
    
    sections --> section_entry["Section Entry"]
    section_entry --> section_md5["section.get_hash_md5()"]
    section_entry --> section_sha256["section.get_hash_sha256()"]
    section_entry --> section_entropy["section.get_entropy()"]
    
    resources --> resource_hash_data["Hash Data Object"]
    
    file_hash_data --> hash_fields["md5, sha1, sha256, entropy, size"]
    file_no_overlay_hash --> hash_fields
    dos_hash_data --> hash_fields
    security_hash_data --> hash_fields
    overlay_hash_data --> hash_fields
    resource_hash_data --> hash_fields
```

Sources: [pe_tree/hash_pe.py:71-77](), [pe_tree/hash_pe.py:90-92](), [pe_tree/hash_pe.py:118]()

## Multiprocessing Integration

The hashing system is designed to support asynchronous execution through Python's multiprocessing module, enabling parallel processing of multiple PE files without blocking the main application thread.

```mermaid
sequenceDiagram
    participant Client
    participant ProcessPool as "multiprocessing.Pool"
    participant Worker as "hash_pe_file Process"
    participant FileSystem as "File System"
    
    Client->>ProcessPool: pool.apply_async(hash_pe_file, (filename,))
    ProcessPool->>Worker: Execute hash_pe_file(filename)
    Worker->>FileSystem: Read PE file data
    FileSystem-->>Worker: Return file bytes
    Worker->>Worker: Parse PE with pefile.PE()
    Worker->>Worker: Calculate hashes for all components
    Worker->>Worker: json.dumps(file_hashes)
    Worker-->>ProcessPool: Return JSON string
    ProcessPool-->>Client: AsyncResult.get()
    Client->>Client: json.loads(result)
```

Example usage pattern for multiprocessing integration:

```python
# Example from docstring
processpool = multiprocessing.Pool(10)
hashes = json.loads(processpool.apply_async(pe_tree.hash_pe.hash_pe_file, (filename,)).get())
```

Sources: [pe_tree/hash_pe.py:49-52](), [pe_tree/hash_pe.py:141-145]()

## Entropy Calculation Integration

The system leverages pefile's built-in entropy calculation functionality rather than implementing its own entropy algorithm. This ensures consistency with pefile's entropy measurements across the PE analysis ecosystem.

| Component | Entropy Source | Implementation |
|-----------|----------------|----------------|
| File regions | `pefile.SectionStructure.entropy_H` | Function callback |
| PE sections | `section.get_entropy()` | Built-in pefile method |
| Custom data | `entropy_H(data)` | Callback function |

The entropy calculation is initialized once per PE file and reused across all hash operations:

```python
# From pe_tree/hash_pe.py:69
entropy_H = pefile.SectionStructure(pe.__IMAGE_SECTION_HEADER_format__, pe=pe).entropy_H
```

Sources: [pe_tree/hash_pe.py:68-69](), [pe_tree/hash_pe.py:92]()

---

# Page: PE File Reconstruction and Dumping

# PE File Reconstruction and Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/dump_pe.py](pe_tree/dump_pe.py)

</details>



This document covers PE Tree's PE file reconstruction and dumping capabilities, which enable the extraction of PE files from memory images with Import Address Table (IAT) rebuilding functionality. The system reconstructs import tables, hint name tables, and directory tables to create functional PE files from in-memory images.

For core PE file parsing functionality, see [PE File Parsing and Tree Construction](#2.1). For PE file hashing capabilities, see [PE File Hashing System](#2.2).

## Purpose and Scope

The PE file reconstruction system provides the ability to:

- Dump PE files from memory with reconstructed import tables
- Rebuild Import Address Tables (IAT) using multiple strategies
- Reconstruct Import Directory Tables (IDT) and hint name tables
- Create new PE sections to hold reconstructed import data
- Handle both 32-bit and 64-bit PE architectures
- Integrate with various runtime environments (IDA Pro, Ghidra, memory forensics tools)

## Architecture Overview

The reconstruction system is centered around the `DumpPEFile` class, which provides comprehensive PE reconstruction capabilities with multiple IAT rebuilding strategies.

**PE File Reconstruction Architecture**
```mermaid
graph TD
    subgraph "Input Sources"
        MemoryPE["Memory PE Image"]
        ParsedPE["pefile.PE Object"]
        RuntimeEnv["Runtime Environment"]
    end
    
    subgraph "DumpPEFile Class"
        DumpInit["__init__()"]
        DumpMain["dump()"]
        AlignUtil["align()"]
    end
    
    subgraph "Reconstruction Strategies"
        DefaultIAT["Default IAT Reconstruction"]
        FindIAT["find_iat_ptrs Strategy"]
        ManualIAT["Manual iat_ptrs Strategy"]
        OverrideIAT["Override iat_rva/iat_size"]
    end
    
    subgraph "Data Construction"
        HintNameTable["Hint/Name Table Construction"]
        IDTConstruction["Import Directory Table (IDT)"]
        SectionCreation["New .pe_tree Section"]
        HeaderUpdates["PE Header Updates"]
    end
    
    MemoryPE --> DumpInit
    ParsedPE --> DumpInit
    RuntimeEnv --> DumpInit
    
    DumpInit --> DumpMain
    DumpMain --> DefaultIAT
    DumpMain --> FindIAT
    DumpMain --> ManualIAT
    DumpMain --> OverrideIAT
    
    DefaultIAT --> HintNameTable
    FindIAT --> HintNameTable
    ManualIAT --> HintNameTable
    OverrideIAT --> HintNameTable
    
    HintNameTable --> IDTConstruction
    IDTConstruction --> SectionCreation
    SectionCreation --> HeaderUpdates
    
    AlignUtil --> SectionCreation
```

Sources: [pe_tree/dump_pe.py:29-379]()

## Reconstruction Methods

The `DumpPEFile` class supports four distinct IAT reconstruction strategies, each suitable for different scenarios and malware analysis requirements.

| Strategy | Description | Use Case |
|----------|-------------|----------|
| Default IAT | Uses `IMAGE_DIRECTORY_ENTRY_IAT` virtual address | Standard PE files with intact import directory |
| `find_iat_ptrs` | Scans disassembly for IAT cross-references | Packed malware with modified import tables |
| Manual `iat_ptrs` | User-specified IAT locations | Advanced analysis with known import locations |
| Override `iat_rva`/`iat_size` | Custom IAT address and size | Malware with zeroed directory entries |

**IAT Reconstruction Strategy Selection**
```mermaid
flowchart TD
    StartDump["dump() Method Called"]
    CheckFindIAT{"find_iat_ptrs == True?"}
    CheckIATPtrs{"len(iat_ptrs) > 0?"}
    CheckKeepIAT{"keep_iat_ptrs == True?"}
    CheckIATRVA{"iat_rva != 0 and iat_size != 0?"}
    CheckDataDir{"DATA_DIRECTORY IAT entry exists?"}
    
    FindIATStrategy["runtime.find_iat_ptrs()"]
    ManualIATStrategy["Use provided iat_ptrs"]
    OverrideIATStrategy["Use iat_rva/iat_size"]
    DefaultIATStrategy["Use DATA_DIRECTORY IAT"]
    NoIATReconstruction["Skip IAT reconstruction"]
    
    StartDump --> CheckFindIAT
    CheckFindIAT -->|Yes| FindIATStrategy
    CheckFindIAT -->|No| CheckIATPtrs
    
    CheckIATPtrs -->|Yes| ManualIATStrategy
    CheckIATPtrs -->|No| CheckKeepIAT
    
    CheckKeepIAT -->|Yes| NoIATReconstruction
    CheckKeepIAT -->|No| CheckIATRVA
    
    CheckIATRVA -->|Yes| OverrideIATStrategy
    CheckIATRVA -->|No| CheckDataDir
    
    CheckDataDir -->|Yes| DefaultIATStrategy
    CheckDataDir -->|No| NoIATReconstruction
```

Sources: [pe_tree/dump_pe.py:115-131](), [pe_tree/dump_pe.py:186-297]()

## Data Flow and Process

The reconstruction process follows a systematic approach to rebuild PE import structures while maintaining compatibility with the original file format.

**PE Reconstruction Data Flow**
```mermaid
flowchart TD
    subgraph "Initialization Phase"
        InitParams["Initialize DumpPEFile parameters"]
        ArchDetect["Detect architecture (32/64-bit)"]
        SetPtrFormat["Set ptr_size, ptr_format, set_word, get_word"]
    end
    
    subgraph "Section Processing"
        FixSections["Fix section PointerToRawData/SizeOfRawData"]
        EntryPointSec["Mark entry-point section executable"]
        CheckWritable["Check if entry-point is writable"]
    end
    
    subgraph "IAT Discovery"
        FindIATPointers["Find/resolve IAT pointers"]
        BuildModuleList["Build modules/APIs list"]
        ResolveAddresses["runtime.resolve_address()"]
    end
    
    subgraph "Table Construction"
        BuildHintNameTable["Construct hint/name table"]
        AlignNameTable["Align name table entries"]
        BuildIDT["Construct Import Directory Table"]
        CalculateRVAs["Calculate import_rva addresses"]
    end
    
    subgraph "Section Creation"
        CreateSection["Create new .pe_tree section"]
        ImportData["Combine IAT + name_table + idt_data"]
        UpdateHeaders["Update PE headers and data directories"]
    end
    
    InitParams --> ArchDetect
    ArchDetect --> SetPtrFormat
    SetPtrFormat --> FixSections
    FixSections --> EntryPointSec
    EntryPointSec --> CheckWritable
    CheckWritable --> FindIATPointers
    FindIATPointers --> BuildModuleList
    BuildModuleList --> ResolveAddresses
    ResolveAddresses --> BuildHintNameTable
    BuildHintNameTable --> AlignNameTable
    AlignNameTable --> BuildIDT
    BuildIDT --> CalculateRVAs
    CalculateRVAs --> CreateSection
    CreateSection --> ImportData
    ImportData --> UpdateHeaders
```

Sources: [pe_tree/dump_pe.py:88-365]()

## Import Address Table Reconstruction

The IAT reconstruction process involves resolving API addresses, building module lists, and constructing the necessary data structures for import resolution.

### Architecture Detection and Pointer Handling

The system automatically detects PE architecture and configures appropriate pointer handling:

```python
# 64-bit architecture detection
if pe.FILE_HEADER.Machine == pefile.MACHINE_TYPE["IMAGE_FILE_MACHINE_AMD64"]:
    self.ptr_size = 8
    self.ptr_format = "<Q"
    self.set_word = pe.set_qword_at_rva
    self.get_word = self.runtime.get_qword
else:
    # 32-bit architecture
    self.ptr_size = 4
    self.ptr_format = "<I"
    self.set_word = pe.set_dword_at_rva
    self.get_word = self.runtime.get_dword
```

**IAT Pointer Resolution Process**
```mermaid
sequenceDiagram
    participant DumpPE as "DumpPEFile"
    participant Runtime as "runtime"
    participant PEFile as "pefile.PE"
    
    DumpPE->>Runtime: get_bytes(image_base + iat_rva, iat_size)
    Runtime-->>DumpPE: iat_data
    
    loop For each IAT entry
        DumpPE->>DumpPE: struct.unpack(ptr_format, iat_data[i:i+ptr_size])
        DumpPE->>Runtime: resolve_address(iat_ptr)
        Runtime-->>DumpPE: (module_name, api_name)
        DumpPE->>DumpPE: iat_ptrs.append((iat_ptr, offset, module, api))
    end
    
    DumpPE->>DumpPE: Build modules list from iat_ptrs
    DumpPE->>DumpPE: Construct hint/name table
    DumpPE->>PEFile: Update DATA_DIRECTORY entries
```

Sources: [pe_tree/dump_pe.py:76-86](), [pe_tree/dump_pe.py:132-184]()

### Module and API Organization

The reconstruction system organizes discovered imports into a structured module/API hierarchy:

| Component | Purpose | Data Structure |
|-----------|---------|----------------|
| `modules` list | Groups APIs by module | `[{"name": str, "apis": [str], "offset": int}]` |
| `iat_ptrs` list | Maps pointers to modules/APIs | `[(iat_ptr, offset, module, api)]` |
| `name_table` | Binary hint/name data | `bytearray` with aligned entries |
| `name_to_iat` | API name to IAT offset mapping | `{"module!api": iat_offset}` |

Sources: [pe_tree/dump_pe.py:187-215](), [pe_tree/dump_pe.py:233-267]()

## Section Creation and Header Updates

When IAT reconstruction is required, the system creates a new PE section to hold the reconstructed import data and updates all relevant PE headers.

**New Section Creation Process**
```mermaid
graph TD
    subgraph "Data Preparation"
        CombineData["import_data = iat_data + name_table + idt_data"]
        CalculateSize["Calculate section sizes and alignments"]
    end
    
    subgraph "Section Structure"
        CreateSectionStruct["pefile.SectionStructure creation"]
        SetSectionName["section.Name = b'.pe_tree'"]
        SetVirtualSize["section.Misc_VirtualSize = len(import_data)"]
        SetVirtualAddr["section.VirtualAddress = aligned_offset"]
        SetRawSize["section.SizeOfRawData = aligned_size"]
        SetCharacteristics["Set IMAGE_SCN_CNT_INITIALIZED_DATA flags"]
    end
    
    subgraph "PE Header Updates"
        IncrementSections["pe.FILE_HEADER.NumberOfSections += 1"]
        UpdateSizeOfImage["pe.OPTIONAL_HEADER.SizeOfImage update"]
        UpdateImportDir["Update IMAGE_DIRECTORY_ENTRY_IMPORT"]  
        UpdateIATDir["Update IMAGE_DIRECTORY_ENTRY_IAT"]
        ClearRelocs["Clear BASERELOC, BOUND_IMPORT, SECURITY"]
    end
    
    CombineData --> CalculateSize
    CalculateSize --> CreateSectionStruct
    CreateSectionStruct --> SetSectionName
    SetSectionName --> SetVirtualSize
    SetVirtualSize --> SetVirtualAddr
    SetVirtualAddr --> SetRawSize
    SetRawSize --> SetCharacteristics
    SetCharacteristics --> IncrementSections
    IncrementSections --> UpdateSizeOfImage
    UpdateSizeOfImage --> UpdateImportDir
    UpdateImportDir --> UpdateIATDir
    UpdateIATDir --> ClearRelocs
```

The system performs comprehensive header updates to ensure the reconstructed PE file is properly formed:

- **Import Directory**: Points to the new IDT in the `.pe_tree` section
- **IAT Directory**: Points to the reconstructed IAT location
- **Section Headers**: Updated count and size information
- **Optional Header**: Updated `SizeOfImage` and security characteristics
- **Removed Directories**: Base relocations, bound imports, and security directory are cleared

Sources: [pe_tree/dump_pe.py:324-353](), [pe_tree/dump_pe.py:284-318]()

## Configuration Options

The `DumpPEFile` class accepts numerous configuration parameters to customize the reconstruction process:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `find_iat_ptrs` | bool | False | Scan for IAT references in disassembly |
| `keep_iat_ptrs` | bool | False | Preserve existing IAT/IDT structures |
| `iat_ptrs` | list | [] | Manual IAT pointer specifications |
| `iat_rva` | int | 0 | Override IAT virtual address |
| `iat_size` | int | 0 | Override IAT size |
| `new_image_base` | int | 0 | Set new ImageBase value |
| `new_ep` | int | 0 | Set new entry point |
| `recalculate_pe_checksum` | bool | False | Recalculate PE checksum (slow) |

Sources: [pe_tree/dump_pe.py:39-74]()

---

# Page: User Interface Framework

# User Interface Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/contextmenu.py](pe_tree/contextmenu.py)
- [pe_tree/form.py](pe_tree/form.py)
- [pe_tree/map.py](pe_tree/map.py)
- [pe_tree/window.py](pe_tree/window.py)

</details>



The User Interface Framework provides the graphical components and user interaction mechanisms for PE Tree's analysis capabilities. This framework implements a PyQt5-based interface that displays PE file structures in hierarchical tree views alongside visual memory maps, with comprehensive context menus for analysis operations.

For core PE parsing and analysis functionality, see [Core PE Analysis Engine](#2). For runtime environment abstractions, see [Runtime System](#4).

## Architecture Overview

The UI framework consists of four primary components that work together to provide a complete graphical interface for PE analysis:

### Core UI Component Architecture

```mermaid
graph TB
    subgraph "Main Application Layer"
        Window["PETreeWindow<br/>pe_tree/window.py"]
        Form["PETreeForm<br/>pe_tree/form.py"]
    end
    
    subgraph "Visualization Components"
        TreeView["QTreeView<br/>PE Structure Display"]
        Map["PEMap<br/>pe_tree/map.py"]
        MapLabel["PEMapLabel<br/>Visual Regions"]
    end
    
    subgraph "Interaction Components"
        ContextMenu["CommonStandardItemContextMenu<br/>pe_tree/contextmenu.py"]
        StandardItems["Tree Items<br/>pe_tree/qstandarditems.py"]
    end
    
    subgraph "Threading & Management"
        ThreadPool["QThreadPool<br/>Background Processing"]
        Signals["PETreeSignals<br/>UI Updates"]
        StatusBar["Status Widget<br/>Progress Tracking"]
    end
    
    Window --> Form
    Form --> TreeView
    Form --> Map
    Form --> ThreadPool
    Form --> StatusBar
    TreeView --> StandardItems
    TreeView --> ContextMenu
    Map --> MapLabel
    ThreadPool --> Signals
    Signals --> Form
    
    style Form fill:#f9f,stroke:#333,stroke-width:2px
    style Map fill:#bbf,stroke:#333,stroke-width:2px
    style ContextMenu fill:#bfb,stroke:#333,stroke-width:2px
```

**Sources:** [pe_tree/form.py:70-522](), [pe_tree/window.py:37-162](), [pe_tree/map.py:58-376](), [pe_tree/contextmenu.py:49-328]()

### Data Flow and UI Interaction Pattern

```mermaid
flowchart TD
    subgraph "User Interactions"
        Click["Mouse Click<br/>row_clicked()"]
        DoubleClick["Double Click<br/>row_double_clicked()"]
        RightClick["Right Click<br/>context_menu()"]
        DragDrop["Drag & Drop<br/>dropEvent()"]
    end
    
    subgraph "UI State Management"
        Selection["Selection Change<br/>selection_changed()"]
        MapSwitch["Map Switching<br/>set_map_view()"]
        TreeExpand["Tree Expansion<br/>expand_items()"]
    end
    
    subgraph "Background Processing"
        Worker["Worker Threads<br/>PETree.run()"]
        UpdateSignal["update_ui Signal<br/>PETreeSignals"]
        ProcessSignal["process_file Signal<br/>Status Updates"]
    end
    
    subgraph "Visual Updates"
        TreeUpdate["Tree View Update<br/>model.appendRow()"]
        MapUpdate["Map View Update<br/>add_regions()"]
        StatusUpdate["Status Bar Update<br/>status_label.setText()"]
    end
    
    Click --> Selection
    DoubleClick --> MapSwitch
    RightClick --> ContextMenu
    DragDrop --> Worker
    
    Selection --> MapSwitch
    MapSwitch --> TreeExpand
    
    Worker --> UpdateSignal
    Worker --> ProcessSignal
    
    UpdateSignal --> TreeUpdate
    UpdateSignal --> MapUpdate
    ProcessSignal --> StatusUpdate
    
    style Worker fill:#f96,stroke:#333,stroke-width:2px
    style UpdateSignal fill:#bbf,stroke:#333,stroke-width:2px
```

**Sources:** [pe_tree/form.py:337-430](), [pe_tree/form.py:442-522](), [pe_tree/window.py:106-135]()

## Component Details

### Main GUI Form

The `PETreeForm` class serves as the central coordinator for all UI components, managing the display of PE files, user interactions, and background processing coordination.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| **Tree View** | Hierarchical PE structure display | `row_clicked()`, `row_double_clicked()`, `context_menu()` |
| **Map Stack** | Stacked widget container for PE maps | `set_map_view()`, `selection_changed()` |
| **Thread Pool** | Background PE processing management | `map_pe()`, `wait_for_threads()` |
| **Status Widget** | Progress tracking and cancellation | `process_file()`, `cancel_clicked()` |

The form implements a sophisticated threading model where PE file processing occurs in background threads while UI updates are coordinated through Qt signals:

**Sources:** [pe_tree/form.py:70-207](), [pe_tree/form.py:288-522]()

### PE File Visualization System

The visualization system provides two complementary views of PE file structure: a hierarchical tree view and a proportional memory map showing file regions.

#### Map Components Architecture

```mermaid
graph TB
    subgraph "Map Container"
        MapStack["QStackedWidget<br/>map_stack"]
        ScrollArea["PEMapScrollArea<br/>map_scroll_area"]
    end
    
    subgraph "Map Rendering"
        PEMap["PEMap GroupBox<br/>Region Container"]
        PEMapLabel["PEMapLabel Widget<br/>Individual Regions"]
        FileRegion["FileRegion Data<br/>Region Properties"]
    end
    
    subgraph "Visual Features"
        Rainbow["Rainbow Colors<br/>polylinear_gradient()"]
        Hover["Hover Effects<br/>mouseMoveEvent()"]
        Proportional["Proportional Display<br/>paintEvent()"]
    end
    
    MapStack --> ScrollArea
    ScrollArea --> PEMap
    PEMap --> PEMapLabel
    PEMapLabel --> FileRegion
    PEMapLabel --> Rainbow
    PEMapLabel --> Hover
    PEMapLabel --> Proportional
    
    style PEMap fill:#bbf,stroke:#333,stroke-width:2px
    style Rainbow fill:#fbf,stroke:#333,stroke-width:2px
```

The `PEMap` class creates a visual representation where each PE section is displayed as a colored region proportional to its size within the file. The rainbow color system generates distinct colors for each region using polylinear gradient interpolation.

**Sources:** [pe_tree/map.py:58-121](), [pe_tree/map.py:122-282](), [pe_tree/map.py:359-376]()

### Context Menu System

The context menu system provides extensive right-click functionality for PE analysis operations, external tool integration, and data manipulation.

#### Context Menu Actions Architecture

```mermaid
graph TB
    subgraph "Menu Categories"
        FileOps["File Operations<br/>save_dump_action<br/>save_action<br/>remove_action"]
        Analysis["Analysis Actions<br/>hexdump_action<br/>disassemble_action<br/>copy_action"]
        External["External Tools<br/>search_vt_action<br/>cyberchef_action"]
        Navigation["Navigation<br/>expand_all_action<br/>addressing_menu"]
    end
    
    subgraph "IDA Integration"
        IDAOps["IDA Operations<br/>search_idb_action<br/>map_pe_from_cursor_action<br/>add_pe_menu"]
    end
    
    subgraph "Menu Management"
        ContextMenu["CommonStandardItemContextMenu<br/>Action Coordinator"]
        Altitudes["Action Altitudes<br/>Display Ordering"]
        Triggers["Trigger Connections<br/>Signal Handlers"]
    end
    
    ContextMenu --> FileOps
    ContextMenu --> Analysis  
    ContextMenu --> External
    ContextMenu --> Navigation
    ContextMenu --> IDAOps
    ContextMenu --> Altitudes
    ContextMenu --> Triggers
    
    style ContextMenu fill:#bfb,stroke:#333,stroke-width:2px
    style External fill:#fbf,stroke:#333,stroke-width:2px
```

The menu system uses an altitude-based ordering system where actions are displayed in a consistent order based on their assigned priority levels.

**Sources:** [pe_tree/contextmenu.py:49-140](), [pe_tree/contextmenu.py:227-328]()

### Window Management

The `PETreeWindow` class provides the main application window with menu bars, drag-and-drop support, and file opening dialogs.

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Menu System** | File menu with Open/Exit actions | Standard application menu interface |
| **Drag & Drop** | `dragEnterEvent()`, `dropEvent()` | Direct file/folder dropping for analysis |
| **Dark Theme** | QDarkStyle integration | Enhanced visual appearance |
| **Dialog Management** | `exec_open_dialog()` | Consistent file/folder selection |

**Sources:** [pe_tree/window.py:37-162]()

## Threading and Concurrency

The UI framework implements a comprehensive threading model to prevent interface blocking during PE file processing:

### Threading Architecture

```mermaid
graph LR
    subgraph "Main Thread"
        UI["UI Components<br/>Form, Tree, Map"]
        EventLoop["Qt Event Loop<br/>User Interactions"]
    end
    
    subgraph "Worker Threads"
        PEWorker["PE Processing<br/>PETree.run()"]
        ScanWorker["Directory Scanning<br/>ScanDir.run()"]
    end
    
    subgraph "Process Pool"
        MultiProcess["Multiprocessing Pool<br/>PE Parsing"]
        ProcessGuard["IDA/Rekall Guard<br/>Thread-only Mode"]
    end
    
    subgraph "Synchronization"
        Signals["Qt Signals<br/>update_ui, process_file"]
        StopEvent["Threading Event<br/>Cancellation"]
    end
    
    UI --> EventLoop
    EventLoop --> PEWorker
    EventLoop --> ScanWorker
    PEWorker --> MultiProcess
    ScanWorker --> ProcessGuard
    PEWorker --> Signals
    ScanWorker --> Signals
    Signals --> UI
    StopEvent --> PEWorker
    StopEvent --> ScanWorker
    
    style Signals fill:#f96,stroke:#333,stroke-width:2px
    style MultiProcess fill:#bbf,stroke:#333,stroke-width:2px
```

**Sources:** [pe_tree/form.py:188-240](), [pe_tree/form.py:442-522]()

## Integration Points

The UI framework integrates with other PE Tree systems through well-defined interfaces:

- **Runtime System**: Provides environment-specific operations through the runtime abstraction layer
- **Core Analysis Engine**: Receives parsed PE data structures for display and visualization  
- **External Tools**: Launches external analysis tools (VirusTotal, CyberChef, IDA Pro) through context menu actions

**Sources:** [pe_tree/form.py:80-88](), [pe_tree/contextmenu.py:300-328]()

---

# Page: Main GUI Form

# Main GUI Form

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/form.py](pe_tree/form.py)

</details>



## Purpose and Scope

The Main GUI Form system provides the primary user interface for PE Tree's analysis capabilities. The `PETreeForm` class serves as the central orchestrator that manages PE file display, coordinates background processing threads, and handles all user interactions within the application. This system bridges the gap between raw PE analysis data and the visual presentation layer.

For information about the underlying PE visualization components, see [PE File Visualization](#3.2). For details about the runtime abstraction that enables cross-platform operation, see [Runtime Abstraction Layer](#4.1).

## Architecture Overview

The `PETreeForm` class implements a multi-pane GUI architecture built on Qt widgets, with integrated threading for responsive PE file analysis.

```mermaid
graph TB
    subgraph "PETreeForm Class Structure"
        PETreeForm["PETreeForm"]
        TreeView["treeview: QTreeView"]
        Model["model: QStandardItemModel"] 
        MapStack["map_stack: QStackedWidget"]
        Splitter["splitter: QSplitter"]
        StatusWidget["status_widget: QWidget"]
        ThreadPool["threadpool: QThreadPool"]
        ProcessPool["processpool: multiprocessing.Pool"]
    end
    
    subgraph "External Dependencies"
        Runtime["runtime: Runtime"]
        ContextMenu["context_menu_actions: CommonStandardItemContextMenu"]
        Signals["signals: PETreeSignals"]
        TreeRoots["tree_roots: List[PETree]"]
    end
    
    subgraph "UI Layout Structure"
        RightPane["right_pane: QSplitter"]
        OutputStack["output_stack: QStackedWidget"]
        Layout["layout: QVBoxLayout"]
    end
    
    PETreeForm --> TreeView
    PETreeForm --> Model
    PETreeForm --> MapStack
    PETreeForm --> Splitter
    PETreeForm --> StatusWidget
    PETreeForm --> ThreadPool
    PETreeForm --> ProcessPool
    
    PETreeForm --> Runtime
    PETreeForm --> ContextMenu
    PETreeForm --> Signals
    PETreeForm --> TreeRoots
    
    Splitter --> MapStack
    Splitter --> RightPane
    RightPane --> TreeView
    RightPane --> OutputStack
    Layout --> Splitter
    Layout --> StatusWidget
```

Sources: [pe_tree/form.py:70-206]()

## Key Components and Initialization

The `PETreeForm` constructor establishes the complete GUI framework through systematic component initialization and layout configuration.

### Widget Hierarchy and Layout

| Component | Type | Purpose |
|-----------|------|---------|
| `treeview` | `QTreeView` | Displays hierarchical PE structure |
| `model` | `QStandardItemModel` | Data model for tree view |
| `map_stack` | `QStackedWidget` | Container for multiple PE map views |
| `output_stack` | `QStackedWidget` | Container for output text widgets |
| `splitter` | `QSplitter` | Main horizontal layout divider |
| `status_widget` | `QWidget` | Progress indication and cancellation |

### Resource Loading and Tool Detection

The initialization process includes comprehensive resource loading and external tool detection:

```mermaid
graph LR
    subgraph "Initialization Process"
        LoadFont["load font via runtime.get_available_font()"]
        LoadCompilerIDs["load_compiler_ids()"]
        LoadIcons["load_icon() for vt_icon, cyberchef_icon"]
        DetectTools["detect HAVE_IDA, HAVE_REKALL, HAVE_GHIDRA, HAVE_VOLATILITY3"]
        SetupWidgets["setup Qt widgets and layouts"]
        CreatePools["create threadpool and processpool"]
    end
    
    LoadFont --> LoadCompilerIDs
    LoadCompilerIDs --> LoadIcons
    LoadIcons --> DetectTools
    DetectTools --> SetupWidgets
    SetupWidgets --> CreatePools
```

Sources: [pe_tree/form.py:80-206](), [pe_tree/form.py:32-61](), [pe_tree/form.py:241-267]()

## Threading and Processing Model

The form implements a sophisticated threading architecture to maintain UI responsiveness during PE file analysis operations.

```mermaid
graph TB
    subgraph "Threading Architecture"
        MainThread["Main GUI Thread"]
        ThreadPool["threadpool: QThreadPool<br/>maxThreadCount=1"]
        ProcessPool["processpool: multiprocessing.Pool<br/>(if not IDA/Rekall)"]
        StopEvent["stop_event: threading.Event"]
        Dispatcher["dispatcher: QEventLoop"]
    end
    
    subgraph "Signal System"
        PETreeSignals["signals: PETreeSignals"]
        UpdateUI["update_ui signal"]
        ProcessFile["process_file signal"]
    end
    
    subgraph "Worker Process"
        PETreeWorker["PETree worker (QRunnable)"]
        MapPEMethod["map_pe() method"]
    end
    
    MainThread --> ThreadPool
    MainThread --> ProcessPool
    MainThread --> StopEvent
    
    MapPEMethod --> ThreadPool
    ThreadPool --> PETreeWorker
    
    PETreeSignals --> UpdateUI
    PETreeSignals --> ProcessFile
    UpdateUI --> MainThread
    ProcessFile --> MainThread
    
    PETreeWorker --> PETreeSignals
```

### Thread Management Methods

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `map_pe()` | Start PE analysis thread | Creates `PETree` worker, sets priority |
| `wait_for_threads()` | Clean shutdown | Sets stop event, clears queue, waits for completion |
| `cancel_clicked()` | User cancellation | Terminates workers, recreates process pool |
| `update_ui()` | Thread completion callback | Updates GUI from worker thread results |
| `process_file()` | Progress indication | Updates status bar with current file |

Sources: [pe_tree/form.py:188-206](), [pe_tree/form.py:208-240](), [pe_tree/form.py:505-517](), [pe_tree/form.py:442-504]()

## User Interaction Handling

The form provides comprehensive interaction handling through event-driven methods that coordinate between the tree view, map display, and external tools.

### Tree View Event Handlers

```mermaid
graph LR
    subgraph "User Events"
        DoubleClick["doubleClicked"]
        SingleClick["clicked"] 
        Expand["expanded"]
        Collapse["collapsed"]
        Selection["selectionChanged"]
        Context["customContextMenuRequested"]
    end
    
    subgraph "Handler Methods"
        RowDoubleClicked["row_double_clicked()"]
        RowClicked["row_clicked()"]
        ExpandedHandler["expanded()"]
        CollapsedHandler["collapsed()"]
        SelectionChanged["selection_changed()"]
        ContextMenu["context_menu()"]
    end
    
    subgraph "Actions"
        JumpTo["runtime.jumpto()"]
        OpenURL["webbrowser.open_new_tab()"]
        SetMapView["set_map_view()"]
        ResizeColumns["resizeColumnToContents()"]
        ShowContextMenu["item.context_menu()"]
    end
    
    DoubleClick --> RowDoubleClicked
    SingleClick --> RowClicked
    Expand --> ExpandedHandler
    Collapse --> CollapsedHandler
    Selection --> SelectionChanged
    Context --> ContextMenu
    
    RowDoubleClicked --> JumpTo
    RowClicked --> OpenURL
    ExpandedHandler --> SetMapView
    ExpandedHandler --> ResizeColumns
    CollapsedHandler --> SetMapView
    CollapsedHandler --> ResizeColumns
    SelectionChanged --> SetMapView
    ContextMenu --> ShowContextMenu
```

### Map View Synchronization

The `set_map_view()` method ensures that the active tree selection corresponds to the correct PE map and output view:

- Updates `map_stack.currentIndex()` to match `item.tree.map_index`
- Synchronizes `output_stack.currentIndex()` with `item.tree.output_view_index`
- Controls output stack visibility based on content availability

Sources: [pe_tree/form.py:337-413](), [pe_tree/form.py:288-308](), [pe_tree/form.py:349-368]()

## External Tool Integration Detection

The form performs comprehensive capability detection for integration with external analysis tools through import-based feature flags.

### Tool Detection Matrix

| Tool | Import Module | Capability Flag | Impact |
|------|---------------|-----------------|---------|
| IDA Pro | `idc` | `HAVE_IDA` | Disables process pool, enables IDA navigation |
| Rekall | `rekall` | `HAVE_REKALL` | Disables process pool for memory analysis |
| Ghidra | `ghidra_bridge` | `HAVE_GHIDRA` | Enables Ghidra integration features |
| Volatility3 | `volatility3` | `HAVE_VOLATILITY3` | Enables memory forensics capabilities |

### Processing Pool Configuration

The form adapts its processing strategy based on detected tools:

- **Standalone mode**: Uses `multiprocessing.Pool(1)` for PE parsing
- **IDA/Rekall mode**: Disables process pool to avoid threading conflicts
- **Thread pool**: Always uses `QThreadPool` with `maxThreadCount=1`

Sources: [pe_tree/form.py:32-61](), [pe_tree/form.py:197-202](), [pe_tree/form.py:204-206]()

---

# Page: PE File Visualization

# PE File Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/map.py](pe_tree/map.py)

</details>



This document covers PE Tree's visual mapping system that provides a graphical representation of PE file regions and structures. The visualization creates an interactive "rainbow map" where different PE file sections are displayed as colored regions proportional to their actual size in the file.

For information about the main GUI form that hosts this visualization, see [Main GUI Form](#3.1). For details about tree view components that work alongside the map, see [Tree View Components](#3.4).

## System Architecture

The PE file visualization system is built around a layered architecture that transforms PE file regions into interactive graphical components:

```mermaid
graph TD
    subgraph "Data Layer"
        FileRegion["FileRegion"]
        TreeItem["pe_tree.tree.PETree items"]
    end
    
    subgraph "Widget Layer"
        PEMap["PEMap (QGroupBox)"]
        PEMapLabel["PEMapLabel (QWidget)"]
        PEMapScrollArea["PEMapScrollArea (QScrollArea)"]
    end
    
    subgraph "Rendering Layer"
        ColorSystem["Rainbow color generation"]
        PaintSystem["Custom paint events"]
        FontSystem["Monospace font handling"]
    end
    
    subgraph "Interaction Layer"
        MouseEvents["Mouse event handlers"]
        ContextMenu["Context menu integration"]
        Navigation["Tree navigation"]
    end
    
    TreeItem --> FileRegion
    FileRegion --> PEMapLabel
    PEMapLabel --> PEMap
    PEMap --> PEMapScrollArea
    
    ColorSystem --> PEMapLabel
    PaintSystem --> PEMapLabel
    FontSystem --> PEMapLabel
    
    MouseEvents --> Navigation
    MouseEvents --> ContextMenu
    PEMapLabel --> MouseEvents
```

Sources: [pe_tree/map.py:26-57](), [pe_tree/map.py:58-82](), [pe_tree/map.py:122-152]()

## Region Representation System

The visualization system represents PE file regions through the `FileRegion` class, which encapsulates both file-based and memory-based addressing information:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | str | Display name for the region |
| `start` | int | File offset where region begins |
| `size` | int | Size of region in bytes |
| `end` | int | File offset where region ends |
| `rva` | int | Relative Virtual Address in memory |
| `item` | PETree | Associated tree item for navigation |
| `rect` | QRect | Rendered rectangle bounds |
| `colour` | QColor | Assigned rainbow color |
| `hover` | bool | Mouse hover state |

The system automatically calculates missing values - if `end` is zero, it derives it from `start + size`. If `size` is zero, it calculates `end - start`.

```mermaid
graph LR
    subgraph "PE File Structure"
        DOSHeader["DOS Header"]
        PEHeader["PE Header"]
        Sections["Section Headers"]
        Code[".text section"]
        Data[".data section"]
        Resources[".rsrc section"]
    end
    
    subgraph "FileRegion Objects"
        FR1["FileRegion('DOS Header')"]
        FR2["FileRegion('PE Header')"]
        FR3["FileRegion('.text')"]
        FR4["FileRegion('.data')"]
        FR5["FileRegion('.rsrc')"]
    end
    
    subgraph "Visual Representation"
        Label1["PEMapLabel (red)"]
        Label2["PEMapLabel (orange)"]
        Label3["PEMapLabel (yellow)"]
        Label4["PEMapLabel (green)"]
        Label5["PEMapLabel (blue)"]
    end
    
    DOSHeader --> FR1
    PEHeader --> FR2
    Code --> FR3
    Data --> FR4
    Resources --> FR5
    
    FR1 --> Label1
    FR2 --> Label2
    FR3 --> Label3
    FR4 --> Label4
    FR5 --> Label5
```

Sources: [pe_tree/map.py:26-57]()

## Visual Rendering System

The rendering system creates proportional visual representations where each region's display width corresponds to its actual size within the PE file. The `PEMapLabel.paintEvent` method implements a two-layer rendering approach:

### Proportional Region Display

The visual width calculation uses the formula: `delta = float(widget_width) / float(max(file_size, region.start + region.size))`. This ensures that each byte of the PE file has a consistent pixel representation across all regions.

### Layer Rendering Process

1. **Background Layer**: Full-width colored rectangle using the region's assigned rainbow color
2. **Proportional Layer**: White background rectangle sized to actual region proportions
3. **Alpha Layer**: Semi-transparent colored rectangle over the proportional area (alpha=175, or alpha=100 on hover)
4. **Text Layer**: Drop shadow text (gray) followed by main text (light color) with region name

```mermaid
graph TD
    subgraph "Rendering Pipeline"
        PaintEvent["paintEvent triggered"]
        GetDimensions["Calculate widget dimensions"]
        CalcDelta["delta = width / max(file_size, region_end)"]
        DrawBackground["Draw full-width colored background"]
        DrawWhite["Draw white proportional rectangle"]
        DrawAlpha["Draw alpha-blended colored rectangle"]
        DrawShadow["Draw drop shadow text"]
        DrawText["Draw main text"]
    end
    
    PaintEvent --> GetDimensions
    GetDimensions --> CalcDelta
    CalcDelta --> DrawBackground
    DrawBackground --> DrawWhite
    DrawWhite --> DrawAlpha
    DrawAlpha --> DrawShadow
    DrawShadow --> DrawText
```

Sources: [pe_tree/map.py:153-213](), [pe_tree/map.py:194-202]()

## Color Generation System

The visualization uses a sophisticated rainbow color generation system that creates smooth gradients between predefined anchor colors. The system supports dynamic color palette generation based on the number of regions to be displayed.

### Rainbow Color Anchors

The base color palette consists of seven anchor colors: `["#b9413c", "#ea8c2c", "#ffbd20", "#559f7a", "#4c82a4", "#764a73", "#2f0128"]`, representing red through violet spectrum.

### Gradient Generation Algorithm

The `polylinear_gradient` function creates smooth transitions between anchor colors:

```mermaid
graph TD
    subgraph "Color Generation Process"
        RequestColors["Request N colors for regions"]
        CheckCache["Check rainbows cache"]
        CalcGradient["polylinear_gradient(anchors, N)"]
        CreateQColors["Convert hex to QColor objects"]
        CacheResult["Store in rainbows[N] cache"]
        CycleColors["itertools.cycle(colors)"]
    end
    
    subgraph "Gradient Algorithm"
        LinearGrad["linear_gradient between pairs"]
        HexToRGB["hex_to_RGB conversion"]
        Interpolate["RGB interpolation"]
        RGBToHex["RGB_to_hex conversion"]
    end
    
    RequestColors --> CheckCache
    CheckCache --> CalcGradient
    CalcGradient --> LinearGrad
    LinearGrad --> HexToRGB
    HexToRGB --> Interpolate
    Interpolate --> RGBToHex
    RGBToHex --> CreateQColors
    CreateQColors --> CacheResult
    CacheResult --> CycleColors
```

The system caches generated color palettes in the `rainbows` dictionary to avoid recalculation for the same number of regions.

Sources: [pe_tree/map.py:90-116](), [pe_tree/map.py:359-376](), [pe_tree/map.py:337-357]()

## User Interaction System

The map provides multiple interaction modes for navigating and analyzing PE file regions:

### Mouse Interaction Handlers

| Event | Handler Method | Behavior |
|-------|----------------|----------|
| Mouse Move | `mouseMoveEvent` | Sets `region.hover = True`, triggers visual update |
| Mouse Leave | `leaveEvent` | Sets `region.hover = False`, resets appearance |
| Single Click | `mousePressEvent` | Navigates to associated tree item, expands tree |
| Double Click | `mouseDoubleClickEvent` | Calls `runtime.jumpto()` for external tool navigation |
| Right Click | `context_menu` | Shows region-specific context menu |

### Tree Navigation Integration

Single-click navigation performs a complete tree synchronization sequence:

```mermaid
sequenceDiagram
    participant User
    participant PEMapLabel
    participant Form
    participant TreeView
    participant Model
    
    User->>PEMapLabel: Click region
    PEMapLabel->>Form: Get form from region.item.tree.form
    PEMapLabel->>Model: Get index from model.indexFromItem()
    PEMapLabel->>TreeView: setCurrentIndex(index)
    PEMapLabel->>Form: Set expanding = True
    PEMapLabel->>Form: expand_items(index)
    PEMapLabel->>Form: Set expanding = False
    PEMapLabel->>TreeView: Resize columns to contents
    PEMapLabel->>TreeView: scrollTo(index, PositionAtTop)
```

### External Tool Integration

Double-click events trigger cross-tool navigation through the runtime abstraction layer, allowing users to jump directly to the region's location in external tools like IDA Pro or Ghidra.

Sources: [pe_tree/map.py:215-257](), [pe_tree/map.py:258-268](), [pe_tree/map.py:269-281]()

## Font and Display System

The visualization uses monospace fonts for consistent text rendering across different platforms. The system attempts to locate suitable monospace fonts in this priority order: `["Consolas", "Monospace", "Courier"]`.

Font rendering includes dynamic weight and stretch adjustments based on hover state:
- **Normal State**: Medium weight, SemiExpanded stretch
- **Hover State**: Medium weight, Expanded stretch

The scroll area implementation includes custom event filtering to ensure proper mouse tracking and visual updates during scrollbar interactions.

Sources: [pe_tree/map.py:145-152](), [pe_tree/map.py:177-184](), [pe_tree/map.py:283-290]()

---

# Page: Context Menus and User Interactions

# Context Menus and User Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/contextmenu.py](pe_tree/contextmenu.py)

</details>



This document covers the right-click context menu system that provides interactive functionality for PE analysis within PE Tree. The context menu framework enables users to perform various operations on PE file structures, including data export, external tool integration, and configuration management.

For information about the main GUI form that hosts these context menus, see [3.1](#3.1). For details about the tree view components that trigger these menus, see [3.4](#3.4).

## Context Menu Architecture

The context menu system is implemented through the `CommonStandardItemContextMenu` class, which provides a reusable framework for handling right-click actions on tree items. This class follows a singleton-like pattern where it's instantiated once and reused for each interaction.

### Context menu system architecture
```mermaid
graph TB
    subgraph "Context Menu Framework"
        ContextMenu["CommonStandardItemContextMenu"]
        MenuActions["Menu Actions"]
        ActionHandlers["Action Handlers"]
    end
    
    subgraph "Tree View Integration"
        TreeView["QTreeView"]
        TreeItems["Tree Items"]
        ModelIndex["QModelIndex"]
    end
    
    subgraph "External Systems"
        VirusTotal["VirusTotal API"]
        CyberChef["CyberChef Web"]
        IDAIntegration["IDA Pro"]
        FileSystem["File System"]
    end
    
    TreeView --> ContextMenu
    TreeItems --> ContextMenu
    ModelIndex --> ContextMenu
    
    ContextMenu --> MenuActions
    MenuActions --> ActionHandlers
    
    ActionHandlers --> VirusTotal
    ActionHandlers --> CyberChef
    ActionHandlers --> IDAIntegration
    ActionHandlers --> FileSystem
```

The `CommonStandardItemContextMenu` class maintains several key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `actions` | List of available menu actions | Populated dynamically based on context |
| `altitudes` | Priority ordering system | Dictionary mapping actions to display order |
| `menu` | Qt menu widget | Created fresh for each right-click event |
| `item` | Current tree item | Reference to clicked PE structure |

*Sources: [pe_tree/contextmenu.py:49-67]()*

## Menu Action Categories

The context menu actions are organized into logical categories based on their functionality and target audience. Each action has an assigned altitude (priority) that determines its display order in the menu.

### Action categorization and altitude system
```mermaid
graph TB
    subgraph "Primary Actions (Altitude 0-3)"
        ExpandAll["expand_all_action<br/>Altitude: 0"]
        SaveDump["save_dump_action<br/>Altitude: 1"]
        SaveFile["save_action<br/>Altitude: 2"]
        Remove["remove_action<br/>Altitude: 3"]
    end
    
    subgraph "Data Operations (Altitude 4-6)"
        Copy["copy_action<br/>Altitude: 4"]
        Hexdump["hexdump_action<br/>Altitude: 5"]
        Disassemble["disassemble_action<br/>Altitude: 6"]
    end
    
    subgraph "External Integration (Altitude 7-8)"
        VirusTotal["search_vt_action<br/>Altitude: 7"]
        CyberChef["cyberchef_action<br/>Altitude: 8"]
    end
    
    subgraph "Advanced Features (Altitude 9-11)"
        AddPE["add_pe_menu<br/>Altitude: 9"]
        Addressing["addressing_menu<br/>Altitude: 10"]
        Options["options_menu<br/>Altitude: 11"]
    end
```

The altitude system ensures consistent menu ordering across different contexts:

| Altitude Range | Category | Actions |
|----------------|----------|---------|
| 0-3 | Primary Operations | Expand, Dump, Save, Remove |
| 4-6 | Data Analysis | Copy, Hex-dump, Disassemble |
| 7-8 | External Tools | VirusTotal, CyberChef |
| 9-11 | Advanced Features | PE Mapping, Addressing, Options |

*Sources: [pe_tree/contextmenu.py:127-140]()*

## External Tool Integration

The context menu system provides seamless integration with external analysis tools through dedicated action handlers. These integrations enable users to leverage specialized tools for deeper analysis of PE structures.

### External tool integration flow
```mermaid
graph LR
    subgraph "Context Menu Actions"
        VTAction["search_vt_action"]
        CyberAction["cyberchef_action"]
        IDAAction["search_idb_action"]
    end
    
    subgraph "Action Handlers"
        SearchVT["search_vt()"]
        CyberChef["cyberchef()"]
        SearchIDB["search_idb()"]
    end
    
    subgraph "External Services"
        VTWeb["VirusTotal Web Interface"]
        CyberWeb["CyberChef Web Interface"]
        IDAMemory["IDA Pro Memory Search"]
    end
    
    VTAction --> SearchVT
    CyberAction --> CyberChef
    IDAAction --> SearchIDB
    
    SearchVT --> VTWeb
    CyberChef --> CyberWeb
    SearchIDB --> IDAMemory
```

### VirusTotal Integration

The VirusTotal integration allows users to search hash values directly from the context menu:

```python
def search_vt(self):
    """Search value using VirusTotal"""
    url = self.form.runtime.get_config_option("config", "virustotal_url", None)
    if url:
        webbrowser.open_new_tab("{}/{}".format(url, quote(quote(self.item.vt_query))))
```

*Sources: [pe_tree/contextmenu.py:300-308]()*

### CyberChef Integration

CyberChef integration enables automatic hex encoding and web-based analysis:

```python
def cyberchef(self):
    """Open data in CyberChef"""
    url = self.form.runtime.get_config_option("config", "cyberchef_url", None)
    if url:
        webbrowser.open_new_tab("{}/#recipe=From_Hex('Auto'){}&input={}".format(
            url, self.item.cyberchef_recipe, 
            base64.b64encode(binascii.hexlify(self.item.get_data())).rstrip(equals).decode("ascii")
        ))
```

*Sources: [pe_tree/contextmenu.py:310-323]()*

## Data Operations and Analysis

The context menu provides comprehensive data operation capabilities for PE analysis workflows. These operations enable users to extract, analyze, and manipulate PE file data directly from the tree view interface.

### Data operation workflow
```mermaid
graph TB
    subgraph "Data Access Methods"
        GetData["item.get_data()"]
        GetOffset["item.offset"]
        GetSize["item.size"]
    end
    
    subgraph "Analysis Operations"
        Hexdump["hexdump()"]
        Disassemble["disassemble()"]
        CopyClipboard["copy_to_clipboard()"]
    end
    
    subgraph "Export Operations"
        SaveFile["save_to_file()"]
        SaveDump["save_dump()"]
    end
    
    subgraph "Output Destinations"
        Clipboard["System Clipboard"]
        LogOutput["Runtime Log"]
        FileOutput["File System"]
        DisasmOutput["Disassembly Output"]
    end
    
    GetData --> Hexdump
    GetData --> Disassemble
    GetData --> SaveFile
    
    Hexdump --> LogOutput
    Disassemble --> DisasmOutput
    CopyClipboard --> Clipboard
    SaveFile --> FileOutput
    SaveDump --> FileOutput
```

### Data Analysis Methods

The context menu provides several analysis methods for PE data:

| Method | Purpose | Output Destination |
|--------|---------|-------------------|
| `hexdump()` | Generate hex dump with addresses | Runtime log output |
| `disassemble()` | Disassemble using Capstone engine | Runtime log output |
| `copy_to_clipboard()` | Copy item text to clipboard | System clipboard + log |
| `save_to_file()` | Export raw data to file | File system |

*Sources: [pe_tree/contextmenu.py:258-272]()*

## PE File Management

The context menu system includes comprehensive PE file management capabilities, allowing users to add, remove, and configure PE files within the analysis environment.

### PE file management operations
```mermaid
graph TB
    subgraph "PE Addition Methods"
        SearchIDB["search_idb()"]
        MapCursor["map_pe_from_cursor()"]
        MapFile["map_pe_from_file()"]
    end
    
    subgraph "PE Configuration"
        ToggleRVA["toggle_rva()"]
        ToggleVA["toggle_va()"]
        ToggleDebug["toggle_debug()"]
    end
    
    subgraph "PE Removal"
        RemoveItem["remove_root_item()"]
        CleanupMap["Map Widget Cleanup"]
        CleanupOutput["Output Widget Cleanup"]
    end
    
    subgraph "Runtime Integration"
        FindPE["runtime.find_pe()"]
        AskFile["runtime.ask_file()"]
        ConfigOptions["runtime.get_config_option()"]
    end
    
    SearchIDB --> FindPE
    MapCursor --> FindPE
    MapFile --> AskFile
    
    ToggleRVA --> ConfigOptions
    ToggleVA --> ConfigOptions
    ToggleDebug --> ConfigOptions
    
    RemoveItem --> CleanupMap
    RemoveItem --> CleanupOutput
```

The PE file management system supports multiple acquisition methods:

| Method | Purpose | Source |
|--------|---------|---------|
| `search_idb()` | Find PE headers in IDA database | IDA Pro memory |
| `map_pe_from_cursor()` | Map PE at current cursor position | IDA Pro cursor |
| `map_pe_from_file()` | Load PE from file system | File dialog |

*Sources: [pe_tree/contextmenu.py:273-290]()*

## Configuration and Addressing Modes

The context menu includes configuration management for addressing modes and debugging options. These settings affect how PE structures are displayed and analyzed throughout the application.

### Configuration management system
```mermaid
graph TB
    subgraph "Addressing Configuration"
        RVAMode["RVA Mode"]
        VAMode["VA Mode"]
        AddressingMenu["addressing_menu"]
    end
    
    subgraph "Debug Configuration"
        DebugToggle["Debug Toggle"]
        OptionsMenu["options_menu"]
    end
    
    subgraph "Configuration Storage"
        RuntimeConfig["runtime.read_config()"]
        ConfigOptions["runtime.get_config_option()"]
        SetOptions["runtime.set_config_option()"]
    end
    
    subgraph "UI State Management"
        CheckboxState["Action Checkbox State"]
        MenuVisibility["Menu Visibility"]
    end
    
    RVAMode --> AddressingMenu
    VAMode --> AddressingMenu
    DebugToggle --> OptionsMenu
    
    AddressingMenu --> RuntimeConfig
    OptionsMenu --> RuntimeConfig
    
    RuntimeConfig --> ConfigOptions
    ConfigOptions --> CheckboxState
    SetOptions --> ConfigOptions
    
    CheckboxState --> MenuVisibility
```

The configuration system maintains persistent settings across sessions:

| Setting | Purpose | Storage |
|---------|---------|---------|
| `show_rva` | Display Relative Virtual Addresses | Tree item property |
| `debug` | Enable debug logging | Runtime configuration |
| Menu visibility | Show/hide IDA-specific menus | Runtime capability detection |

*Sources: [pe_tree/contextmenu.py:169-178](), [pe_tree/contextmenu.py:205-226]()*

---

# Page: Tree View Components

# Tree View Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/qstandarditems.py](pe_tree/qstandarditems.py)

</details>



This document covers the Qt StandardItem implementations that display PE file structures in hierarchical tree views within PE Tree. These components provide the foundation for visualizing parsed PE data with rich formatting, context menus, and user interactions.

For information about the core PE parsing logic that populates these tree components, see [PE File Parsing and Tree Construction](#2.1). For details about the main GUI form that manages these tree views, see [Main GUI Form](#3.1).

## Purpose and Scope

The tree view components in PE Tree are specialized Qt StandardItem classes that handle the display and interaction of PE file data structures. These components provide:

- Hierarchical visualization of PE file components
- Context-sensitive formatting and styling
- Right-click context menus with analysis actions
- Data export and external tool integration capabilities
- Visual indicators for security-relevant properties like entropy

## Class Hierarchy Overview

The tree view system is built around a base `CommonStandardItem` class with specialized derivatives for different types of PE data display.

```mermaid
classDiagram
    class QStandardItem {
        <<Qt Framework>>
    }
    
    class CommonStandardItem {
        +tree: PETree
        +offset: int
        +file_offset: int
        +size: int
        +valid_va: bool
        +get_data()
        +context_menu()
        +paint()
        +resolve()
    }
    
    class PEFileItem {
        +context_menu()
    }
    
    class SaveablePEFileItem {
        +filename: str
        +context_menu()
    }
    
    class RatioItem {
        +entropy: float
        +colour: QColor
        +paint()
    }
    
    class SizeItem {
        +human_readable_filesize
    }
    
    class HeaderItem {
        +icon: QStyle
        +context_menu()
    }
    
    class SaveableHeaderItem {
        +filename: str
        +context_menu()
    }
    
    class InformationItem {
        +bold_blue_styling
    }
    
    class WarningItem {
        +bold_orange_styling
    }
    
    class ErrorItem {
        +bold_red_styling
    }
    
    class EntropyItem {
        +value: float
        +color_by_entropy()
    }
    
    QStandardItem <|-- CommonStandardItem
    CommonStandardItem <|-- PEFileItem
    CommonStandardItem <|-- RatioItem
    CommonStandardItem <|-- SizeItem
    CommonStandardItem <|-- HeaderItem
    CommonStandardItem <|-- InformationItem
    CommonStandardItem <|-- WarningItem
    CommonStandardItem <|-- ErrorItem
    CommonStandardItem <|-- EntropyItem
    PEFileItem <|-- SaveablePEFileItem
    HeaderItem <|-- SaveableHeaderItem
```

Sources: [pe_tree/qstandarditems.py:78-524]()

## Base Components

### CommonStandardItem

The `CommonStandardItem` class serves as the foundation for all tree view items, providing common functionality for PE data display and user interaction.

| Property | Type | Purpose |
|----------|------|---------|
| `tree` | `pe_tree.tree.PETree` | Reference to parent PE Tree instance |
| `offset` | `int` | Virtual address or RVA offset |
| `file_offset` | `int` | Raw file offset |
| `size` | `int` | Size of data in bytes |
| `valid_va` | `bool` | Whether offset represents valid virtual address |
| `filename` | `str` | Filename for save operations |
| `vt_query` | `str` | VirusTotal search query string |

The class handles essential tree view operations including:
- String sanitization through `PEFileString` helper class
- Data retrieval from PE files or runtime environments
- Address resolution to section names
- Context menu integration

Sources: [pe_tree/qstandarditems.py:78-223]()

### PEFileString

The `PEFileString` utility class sanitizes binary data and string buffers from PE files for safe display in the GUI.

```mermaid
flowchart LR
    input["Raw PE Data"] --> sanitise["PEFileString.sanitise()"]
    sanitise --> utf8_check["UTF-8 Decode Attempt"]
    sanitise --> printable_filter["Printable Character Filter"]
    sanitise --> hex_escape["Hex Escape Non-printable"]
    utf8_check --> output["Sanitized Display String"]
    printable_filter --> output
    hex_escape --> output
```

Sources: [pe_tree/qstandarditems.py:39-77]()

## Specialized Item Types

### Visual Data Items

#### RatioItem
Displays percentage ratios with visual progress bars and entropy-based color coding.

```mermaid
graph LR
    entropy_value["Entropy Value"] --> color_decision{"Entropy Level"}
    color_decision -->|"> 7"| red["Red Color #F21B2D"]
    color_decision -->|"> 6"| orange["Orange Color #F67B16"] 
    color_decision -->|"> 5"| blue["Blue Color #0477BF"]
    color_decision -->|"<= 5"| green["Green Color #038C3E"]
    
    red --> visual_bar["Visual Progress Bar"]
    orange --> visual_bar
    blue --> visual_bar
    green --> visual_bar
```

The `paint()` method [pe_tree/qstandarditems.py:255-285]() renders custom progress bars showing data proportions within the PE file.

#### SizeItem
Formats file sizes in human-readable format using `pe_tree.utils.human_readable_filesize()`.

Sources: [pe_tree/qstandarditems.py:233-312]()

### Status and Information Items

PE Tree provides specialized item types for different information categories:

| Item Type | Visual Style | Use Case |
|-----------|--------------|----------|
| `InformationItem` | Bold blue text, info icon | General PE metadata |
| `WarningItem` | Bold orange text, warning icon | Suspicious characteristics |
| `ErrorItem` | Bold red text, error icon | Parse errors or malformed data |
| `EntropyItem` | Color-coded by entropy value | Section entropy analysis |

Each item type includes appropriate Qt style icons and color coding for quick visual identification.

Sources: [pe_tree/qstandarditems.py:335-504]()

### Saveable Items

#### SaveablePEFileItem and SaveableHeaderItem
These classes extend base items with data export capabilities, adding save actions to context menus and file extension handling.

```mermaid
flowchart TD
    user_click["User Right-Click"] --> context_menu["Context Menu Display"]
    context_menu --> save_action["Save Action"]
    context_menu --> hexdump_action["Hex Dump Action"] 
    context_menu --> cyberchef_action["CyberChef Action"]
    
    save_action --> get_data["get_data() Method"]
    get_data --> pe_memory["PE Memory Map"] 
    get_data --> runtime_bytes["Runtime get_bytes()"]
    
    pe_memory --> file_save["File Save Dialog"]
    runtime_bytes --> file_save
```

Sources: [pe_tree/qstandarditems.py:314-464]()

## Context Menu Integration

The context menu system provides right-click actions tailored to each item type. The `context_menu()` method is overridden by specialized classes to add appropriate actions.

### Common Context Actions

| Action | Item Types | Purpose |
|--------|------------|---------|
| Copy | All items | Copy item text to clipboard |
| Save | Saveable items | Export item data to file |
| Hex Dump | Data items | Display hex dump of item data |
| CyberChef | Data items | Send data to CyberChef analysis |
| VirusTotal Search | Items with VT queries | Search VirusTotal database |
| Disassemble | Valid VA items | Disassemble code at address |

### Context Menu Flow

```mermaid
sequenceDiagram
    participant User
    participant TreeView as "Tree View"
    participant Item as "StandardItem"
    participant Actions as "Context Actions"
    participant External as "External Tools"
    
    User->>TreeView: Right-click item
    TreeView->>Item: context_menu(actions)
    Item->>Actions: append action types
    Actions->>User: show_menu()
    User->>Actions: select action
    Actions->>External: execute (VT/CyberChef/etc)
```

Sources: [pe_tree/qstandarditems.py:181-194](), [pe_tree/qstandarditems.py:326-333]()

## Visual Styling and Formatting

### Address Display and Resolution

The `paint()` method handles dynamic address formatting between virtual addresses (VA) and relative virtual addresses (RVA):

- Addresses above `image_base` display as VA
- When `show_rva` is enabled, all addresses display as RVA  
- Section resolution shows address as "section_name+offset"

### Font and Color Styling

PE Tree uses consistent visual styling to convey semantic meaning:

| Style Property | Meaning | Example Usage |
|----------------|---------|---------------|
| Bold font | Important headers or high-entropy data | `HeaderItem`, entropy > 7 |
| Italic + underline | VirusTotal searchable items | Items with `vt_query` |  
| Color coding | Entropy/risk levels | Red (high), Orange (medium), Blue/Green (low) |
| Icons | Item functionality | Save, Warning, Error, Information icons |

Sources: [pe_tree/qstandarditems.py:131-146](), [pe_tree/qstandarditems.py:195-222]()

## Data Management

### Data Retrieval Strategy

The `get_data()` method implements a fallback strategy for retrieving PE data:

1. Use item's embedded `data` if available
2. Read from PE file memory map via `pefile`
3. Fall back to runtime-specific byte reading (e.g., IDA Pro)

### Hashable Item Wrapper

The `HashableQStandardItem` wrapper enables storing tree items in Python sets for deduplication:

```python
# Usage pattern for avoiding duplicate items
hashable_item = HashableQStandardItem(standard_item)
item_set.add(hashable_item)
```

This wrapper uses the item's filename as the hash key for uniqueness determination.

Sources: [pe_tree/qstandarditems.py:165-180](), [pe_tree/qstandarditems.py:506-524]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/__main__.py](pe_tree/__main__.py)
- [pe_tree/runtime.py](pe_tree/runtime.py)

</details>



The Runtime System provides the core abstraction layer that enables PE Tree to operate consistently across different host environments, from standalone desktop applications to plugins within reverse engineering frameworks like IDA Pro, Ghidra, and memory forensics tools. This system decouples PE Tree's core functionality from platform-specific implementation details through a unified interface.

For information about specific runtime implementations for external tools, see [External Tool Integrations](#5). For details about the standalone application entry point, see [Application Runtime](#4.2).

## Architecture Overview

The Runtime System follows a layered abstraction pattern where the base `Runtime` class defines a common interface, while specific runtime implementations provide platform-specific functionality. This design allows PE Tree to seamlessly integrate with various host environments without requiring changes to the core analysis engine.

### Runtime Abstraction Pattern

```mermaid
graph TB
    subgraph "PE Tree Core Components"
        PEForm["pe_tree.form.PETreeForm"]
        TreeBuilder["pe_tree.tree.PETree"]
        ContextMenu["pe_tree.contextmenu"]
    end
    
    subgraph "Runtime Abstraction Layer"
        BaseRuntime["Runtime<br/>(pe_tree/runtime.py)"]
        RuntimeSignals["RuntimeSignals<br/>(pe_tree/runtime.py)"]
    end
    
    subgraph "Platform-Specific Implementations"
        AppRuntime["ApplicationRuntime<br/>(pe_tree/__main__.py)"]
        IDARuntime["IDA Runtime<br/>(pe_tree_ida.py)"]
        GhidraRuntime["Ghidra Runtime<br/>(pe_tree/ghidra.py)"]
        VolRuntime["Volatility Runtime<br/>(pe_tree/volatility.py)"]
    end
    
    subgraph "Platform APIs"
        FileSystem["File System APIs"]
        IDAAPIs["IDA Pro APIs<br/>(idaapi, idc)"]
        GhidraAPIs["Ghidra Bridge APIs"]
        VolAPIs["Volatility3 Framework"]
    end
    
    PEForm --> BaseRuntime
    TreeBuilder --> RuntimeSignals
    ContextMenu --> RuntimeSignals
    
    RuntimeSignals --> BaseRuntime
    
    BaseRuntime <|-- AppRuntime
    BaseRuntime <|-- IDARuntime
    BaseRuntime <|-- GhidraRuntime
    BaseRuntime <|-- VolRuntime
    
    AppRuntime --> FileSystem
    IDARuntime --> IDAAPIs
    GhidraRuntime --> GhidraAPIs
    VolRuntime --> VolAPIs
```

Sources: [pe_tree/runtime.py:162-823](), [pe_tree/__main__.py:39-48]()

### Thread-Safe Communication Architecture

The Runtime System uses Qt's signal-slot mechanism to ensure thread-safe communication between worker threads and the UI thread. This is critical because PE analysis operations often run in background threads while UI updates must occur on the main thread.

```mermaid
graph LR
    subgraph "Worker Thread"
        WorkerThread["Background PE Analysis"]
        RuntimeSignals_Worker["RuntimeSignals Instance"]
    end
    
    subgraph "UI Thread"
        Runtime_UI["Runtime Instance"]
        QtSignals["Qt Signal/Slot System"]
        UIComponents["GUI Components"]
    end
    
    WorkerThread --> RuntimeSignals_Worker
    RuntimeSignals_Worker --> QtSignals
    QtSignals --> Runtime_UI
    Runtime_UI --> UIComponents
    
    RuntimeSignals_Worker -.->|"invoke_method()"| QtSignals
    QtSignals -.->|"@QtCore.pyqtSlot"| Runtime_UI
```

Sources: [pe_tree/runtime.py:50-161](), [pe_tree/runtime.py:66-79]()

## Core Runtime Interface

The base `Runtime` class defines the complete interface that all platform-specific implementations must support. This interface covers memory access, file operations, configuration management, and platform-specific operations.

### Memory Access Operations

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_bytes(start, size)` | Read byte sequence from memory | `bytes` |
| `get_byte(offset)` | Read single byte | `int` |
| `get_word(offset)` | Read 16-bit word | `int` |
| `get_dword(offset)` | Read 32-bit dword | `int` |
| `get_qword(offset)` | Read 64-bit qword | `int` |
| `read_pe(image_base, size)` | Read complete PE image | `bytes` |

Sources: [pe_tree/runtime.py:275-344]()

### Platform Integration Operations

The Runtime interface includes methods for platform-specific operations that allow PE Tree to interact with host environments:

| Method | Purpose | Platform Usage |
|--------|---------|----------------|
| `make_segment(offset, size, class_name, name, data)` | Create memory segment | IDA Pro database |
| `make_string(offset, size)` | Convert data to string | Disassembler annotation |
| `make_comment(offset, comment)` | Add disassembly comment | Reverse engineering tools |
| `jumpto(item, offset)` | Navigate to address | Cross-referencing |
| `resolve_address(offset)` | Get module/symbol name | API resolution |

Sources: [pe_tree/runtime.py:459-543]()

### Configuration Management

The Runtime System provides centralized configuration management through INI file operations:

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFile["pe_tree.ini<br/>(Temporary Directory)"]
        ConfigParser["ConfigParser Instance"]
        ConfigLock["threading.RLock"]
    end
    
    subgraph "Configuration Options"
        Debug["debug: bool"]
        Fonts["fonts: comma-separated"]
        Passwords["passwords: comma-separated"]
        VirusTotalURL["virustotal_url: string"]
        CyberChefURL["cyberchef_url: string"]
    end
    
    subgraph "Thread-Safe Access"
        GetConfigOption["get_config_option()"]
        SetConfigOption["set_config_option()"]
        SaveConfig["save_config()"]
    end
    
    ConfigParser --> ConfigFile
    ConfigLock --> ConfigParser
    
    GetConfigOption --> ConfigLock
    SetConfigOption --> ConfigLock
    SaveConfig --> ConfigLock
    
    ConfigParser --> Debug
    ConfigParser --> Fonts
    ConfigParser --> Passwords
    ConfigParser --> VirusTotalURL
    ConfigParser --> CyberChefURL
```

Sources: [pe_tree/runtime.py:673-777](), [pe_tree/runtime.py:43-44]()

## Runtime Signal System

The `RuntimeSignals` class enables worker threads to safely invoke runtime methods on the UI thread using Qt's blocking queued connection mechanism.

### Signal Invocation Pattern

The signal system follows a specific pattern for thread-safe method invocation:

1. Worker thread calls `RuntimeSignals.invoke_method()`
2. Thread lock acquired to prevent concurrent access
3. Method invoked on UI thread using `QMetaObject.invokeMethod()`
4. Result retrieved and returned to worker thread
5. Thread lock released

```python
# Example usage pattern from worker thread
runtime_signals = RuntimeSignals(runtime_instance)
result = runtime_signals.get_bytes(address, size)
```

Sources: [pe_tree/runtime.py:63-79]()

### Available Signal Methods

The `RuntimeSignals` class provides thread-safe wrappers for all critical runtime operations:

| Signal Method | Corresponding Runtime Method | Thread Safety |
|---------------|------------------------------|---------------|
| `get_bytes(start, size)` | `Runtime.get_bytes()` | Thread-safe |
| `ask_file(filename, caption, filter, save)` | `Runtime.ask_file()` | Thread-safe |
| `read_pe(image_base, size)` | `Runtime.read_pe()` | Thread-safe |
| `make_segment(offset, size, class_name, name, data)` | `Runtime.make_segment()` | Thread-safe |
| `log(output)` | `Runtime.log()` | Thread-safe |

Sources: [pe_tree/runtime.py:81-161]()

## Capstone Integration

The Runtime System includes integrated support for the Capstone disassembly framework, enabling cross-platform disassembly capabilities and IAT pointer analysis.

### Disassembler Initialization

The `init_capstone()` method automatically configures the appropriate Capstone architecture based on the PE file's machine type:

| PE Machine Type | Capstone Architecture | Mode |
|-----------------|----------------------|------|
| `IMAGE_FILE_MACHINE_I386` | `CS_ARCH_X86` | `CS_MODE_32` |
| `IMAGE_FILE_MACHINE_AMD64` | `CS_ARCH_X86` | `CS_MODE_64` |
| `IMAGE_FILE_MACHINE_ARM` | `CS_ARCH_ARM` | `CS_MODE_ARM` |
| `IMAGE_FILE_MACHINE_THUMB` | `CS_ARCH_ARM` | `CS_MODE_THUMB` |

Sources: [pe_tree/runtime.py:637-671]()

### IAT Pointer Discovery

The Runtime System includes sophisticated IAT (Import Address Table) pointer discovery using Capstone disassembly to identify likely import references:

```mermaid
graph TD
    subgraph "IAT Pointer Analysis"
        PEFile["PE File Input"]
        CapstoneInit["init_capstone(pe)"]
        SectionTraversal["Executable Section Traversal"]
        Disassembly["Capstone Disassembly"]
        InstructionAnalysis["Instruction Analysis"]
        MemoryOperandExtraction["Memory Operand Extraction"]
        AddressResolution["resolve_address()"]
        IATPointerList["IAT Pointer Results"]
    end
    
    PEFile --> CapstoneInit
    CapstoneInit --> SectionTraversal
    SectionTraversal --> Disassembly
    Disassembly --> InstructionAnalysis
    InstructionAnalysis --> MemoryOperandExtraction
    MemoryOperandExtraction --> AddressResolution
    AddressResolution --> IATPointerList
    
    InstructionAnalysis --> |"call, push, jmp<br/>mov, lea"| MemoryOperandExtraction
```

The `find_iat_ptrs()` method analyzes executable sections to identify instructions that reference potential IAT entries, returning tuples containing IAT offset, cross-reference address, module name, and API name.

Sources: [pe_tree/runtime.py:551-621]()

## Error Handling and Robustness

The Runtime System implements defensive programming practices throughout:

- All memory access operations include exception handling
- Configuration file operations are wrapped in try-catch blocks
- Thread synchronization uses proper locking mechanisms
- Default fallback values are provided for all configuration options

The base `Runtime` class provides safe default implementations that return `None` or empty values, ensuring that PE Tree remains functional even when platform-specific operations are not available.

Sources: [pe_tree/runtime.py:270-273](), [pe_tree/runtime.py:773-775]()

---

# Page: Runtime Abstraction Layer

# Runtime Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/runtime.py](pe_tree/runtime.py)

</details>



## Purpose and Scope

The Runtime Abstraction Layer provides a platform-agnostic interface that allows PE Tree to operate consistently across different host environments. This layer abstracts memory access, user interface operations, and environment-specific functionality, enabling the same core PE analysis logic to work within standalone applications, IDA Pro, Ghidra, Volatility, and other analysis tools.

For information about specific runtime implementations, see [Application Runtime](#4.2) for standalone operation and [External Tool Integrations](#5) for plugin-specific runtimes.

## Architecture Overview

The Runtime Abstraction Layer consists of two primary components that work together to provide thread-safe, platform-independent operation:

### Runtime Class Hierarchy
```mermaid
classDiagram
    class Runtime {
        +widget
        +ret
        +lock
        +config_lock
        +signals
        +opaque
        +args
        +get_bytes(start, size)
        +read_pe(image_base, size)
        +ask_file(filename, caption, filter, save)
        +get_config_option(section, option, fallback)
        +init_capstone(pe)
        +find_iat_ptrs(pe, image_base, size, get_word)
        +make_segment(offset, size, class_name, name, data)
        +jumpto(item, offset)
        +log(output)
    }
    
    class RuntimeSignals {
        +opaque
        +runtime
        +invoke_method(method, args)
        +get_bytes(start, size)
        +read_pe(image_base, size)
        +ask_file(filename, caption, filter, save)
        +jumpto(item, offset)
        +make_segment(offset, size, class_name, name, data)
    }
    
    class AppRuntime {
        +main_window
        +pe_tree_form
        +config_file
    }
    
    class IDARuntime {
        +get_bytes(start, size)
        +make_segment(offset, size, class_name, name, data)
        +jumpto(item, offset)
        +resolve_address(offset)
    }
    
    class GhidraRuntime {
        +bridge
        +get_bytes(start, size)
        +find_pe(cursor)
    }
    
    Runtime <|-- AppRuntime
    Runtime <|-- IDARuntime
    Runtime <|-- GhidraRuntime
    RuntimeSignals --> Runtime : "invokes methods on"
```

**Sources:** [pe_tree/runtime.py:162-824]()

### Thread Communication Architecture
```mermaid
sequenceDiagram
    participant WorkerThread as "Worker Thread"
    participant RuntimeSignals as "RuntimeSignals"
    participant QtMetaObject as "Qt MetaObject"
    participant UIThread as "UI Thread"
    participant Runtime as "Runtime"
    
    WorkerThread->>RuntimeSignals: invoke_method("get_bytes", start, size)
    RuntimeSignals->>RuntimeSignals: acquire runtime.lock
    RuntimeSignals->>QtMetaObject: invokeMethod(runtime, "get_bytes", BlockingQueuedConnection)
    QtMetaObject->>UIThread: execute on UI thread
    UIThread->>Runtime: get_bytes(start, size)
    Runtime->>Runtime: set self.ret = result
    Runtime-->>UIThread: return
    UIThread-->>QtMetaObject: return
    QtMetaObject-->>RuntimeSignals: return
    RuntimeSignals->>RuntimeSignals: get runtime.ret
    RuntimeSignals->>RuntimeSignals: release runtime.lock
    RuntimeSignals-->>WorkerThread: return result
```

**Sources:** [pe_tree/runtime.py:50-80](), [pe_tree/runtime.py:63-79]()

## Thread-Safe Communication

The `RuntimeSignals` class enables worker threads to safely invoke runtime methods on the UI thread using Qt's signal/slot mechanism. This is critical for maintaining thread safety in GUI applications.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `invoke_method()` | Generic method invoker with thread safety | [pe_tree/runtime.py:63-79]() |
| `runtime.lock` | Mutex for protecting shared state | [pe_tree/runtime.py:67-77]() |
| `Qt.BlockingQueuedConnection` | Synchronous cross-thread invocation | [pe_tree/runtime.py:72]() |
| `runtime.ret` | Thread-safe result storage | [pe_tree/runtime.py:75]() |

### Signal Method Wrappers

The `RuntimeSignals` class provides wrapper methods for all runtime operations:

```mermaid
graph LR
    subgraph "RuntimeSignals Methods"
        get_bytes["get_bytes()"]
        read_pe["read_pe()"]
        ask_file["ask_file()"]
        make_segment["make_segment()"]
        jumpto["jumpto()"]
        get_config_option["get_config_option()"]
    end
    
    subgraph "Qt Threading"
        invoke_method["invoke_method()"]
        QtMetaObject["QtMetaObject.invokeMethod()"]
    end
    
    subgraph "Runtime Methods"
        get_bytes_impl["@pyqtSlot get_bytes()"]
        read_pe_impl["@pyqtSlot read_pe()"]
        ask_file_impl["@pyqtSlot ask_file()"]
        make_segment_impl["@pyqtSlot make_segment()"]
        jumpto_impl["@pyqtSlot jumpto()"]
        get_config_option_impl["@pyqtSlot get_config_option()"]
    end
    
    get_bytes --> invoke_method
    read_pe --> invoke_method
    ask_file --> invoke_method
    make_segment --> invoke_method
    jumpto --> invoke_method
    get_config_option --> invoke_method
    
    invoke_method --> QtMetaObject
    
    QtMetaObject --> get_bytes_impl
    QtMetaObject --> read_pe_impl
    QtMetaObject --> ask_file_impl
    QtMetaObject --> make_segment_impl
    QtMetaObject --> jumpto_impl
    QtMetaObject --> get_config_option_impl
```

**Sources:** [pe_tree/runtime.py:81-161](), [pe_tree/runtime.py:275-701]()

## Base Runtime Class

The `Runtime` class serves as the abstract base class that defines the common interface for all platform-specific implementations. It provides default implementations and stub methods that derived classes override.

### Core Method Categories

#### Memory Access Methods
```mermaid
graph TD
    subgraph "Memory Access Interface"
        get_bytes["get_bytes(start, size)"]
        get_byte["get_byte(offset)"]
        get_word["get_word(offset)"]
        get_dword["get_dword(offset)"]
        get_qword["get_qword(offset)"]
        read_pe["read_pe(image_base, size)"]
    end
    
    subgraph "Implementation Details"
        struct_unpack["struct.unpack()"]
        pefile_pe["pefile.PE()"]
        pe_write["pe.write()"]
    end
    
    get_byte --> get_bytes
    get_word --> get_bytes
    get_dword --> get_bytes
    get_qword --> get_bytes
    
    get_word --> struct_unpack
    get_dword --> struct_unpack
    get_qword --> struct_unpack
    
    read_pe --> get_bytes
    read_pe --> pefile_pe
    read_pe --> pe_write
```

**Sources:** [pe_tree/runtime.py:275-344](), [pe_tree/runtime.py:242-273]()

#### Platform Abstraction Methods
| Method | Purpose | Default Implementation |
|--------|---------|----------------------|
| `make_segment()` | Create memory segment | Stub returning `None` |
| `make_string()` | Convert bytes to string | Stub returning `None` |
| `make_comment()` | Add disassembly comment | Stub returning `None` |
| `make_name()` | Set symbol name | Stub returning `None` |
| `jumpto()` | Navigate to address | Basic capstone disassembly |
| `resolve_address()` | Get module/API name | Returns `("", "")` |

**Sources:** [pe_tree/runtime.py:435-544](), [pe_tree/runtime.py:402-419](), [pe_tree/runtime.py:474-486]()

#### Analysis Support Methods

The runtime provides PE analysis capabilities through integration with external tools:

```mermaid
graph TB
    subgraph "Analysis Methods"
        init_capstone["init_capstone(pe)"]
        find_iat_ptrs["find_iat_ptrs(pe, image_base, size, get_word)"]
        find_pe["find_pe(cursor)"]
    end
    
    subgraph "Capstone Integration"
        cs_x86_32["capstone.CS_ARCH_X86 + CS_MODE_32"]
        cs_x86_64["capstone.CS_ARCH_X86 + CS_MODE_64"]
        cs_arm["capstone.CS_ARCH_ARM"]
        cs_ppc["capstone.CS_ARCH_PPC"]
    end
    
    subgraph "IAT Analysis"
        disasm_sections["Disassemble executable sections"]
        analyze_operands["Analyze memory operands"]
        resolve_addresses["Resolve API addresses"]
    end
    
    init_capstone --> cs_x86_32
    init_capstone --> cs_x86_64
    init_capstone --> cs_arm
    init_capstone --> cs_ppc
    
    find_iat_ptrs --> init_capstone
    find_iat_ptrs --> disasm_sections
    find_iat_ptrs --> analyze_operands
    find_iat_ptrs --> resolve_addresses
```

**Sources:** [pe_tree/runtime.py:637-671](), [pe_tree/runtime.py:551-621](), [pe_tree/runtime.py:623-635]()

## Configuration Management

The runtime provides a thread-safe configuration system using `ConfigParser` for persistent settings storage.

### Configuration Architecture
```mermaid
graph LR
    subgraph "Configuration Interface"
        get_config_option["get_config_option(section, option, fallback)"]
        set_config_option["set_config_option(section, option, value)"]
        read_config["read_config()"]
        save_config["save_config()"]
    end
    
    subgraph "Thread Safety"
        config_lock["config_lock (RLock)"]
    end
    
    subgraph "Storage"
        config_file["config_file (INI format)"]
        ConfigParser["ConfigParser instance"]
    end
    
    subgraph "Default Settings"
        debug["debug = False"]
        fonts["fonts = Consolas,Monospace,Courier"]
        passwords["passwords = ,infected"]
        virustotal_url["virustotal_url"]
        cyberchef_url["cyberchef_url"]
    end
    
    get_config_option --> config_lock
    set_config_option --> config_lock
    read_config --> config_lock
    save_config --> config_lock
    
    get_config_option --> ConfigParser
    set_config_option --> ConfigParser
    read_config --> ConfigParser
    save_config --> ConfigParser
    
    save_config --> config_file
    read_config --> config_file
    
    save_config --> debug
    save_config --> fonts
    save_config --> passwords
    save_config --> virustotal_url
    save_config --> cyberchef_url
```

**Sources:** [pe_tree/runtime.py:673-701](), [pe_tree/runtime.py:703-721](), [pe_tree/runtime.py:752-776]()

### Configuration Options

| Section | Option | Default Value | Purpose |
|---------|--------|---------------|---------|
| `config` | `debug` | `False` | Enable debug logging |
| `config` | `fonts` | `Consolas,Monospace,Courier` | Preferred font families |
| `config` | `passwords` | `,infected` | ZIP archive passwords |
| `config` | `virustotal_url` | `https://www.virustotal.com/gui/search` | VirusTotal integration |
| `config` | `cyberchef_url` | `https://gchq.github.io/CyberChef` | CyberChef integration |

**Sources:** [pe_tree/runtime.py:765-769]()

## Platform Integration Points

The runtime defines specific integration points that derived classes implement to provide platform-specific functionality:

### Memory Interface Contract
```mermaid
graph TD
    subgraph "Abstract Memory Interface"
        get_bytes_abstract["get_bytes(start, size) -> bytes"]
        get_name_abstract["get_name(offset) -> str"]
        get_segment_name_abstract["get_segment_name(offset) -> str"]
        is_writable_abstract["is_writable(offset) -> bool"]
    end
    
    subgraph "IDA Implementation"
        ida_get_bytes["ida_bytes.get_bytes()"]
        ida_get_name["idc.get_name()"]
        ida_get_segm_name["idc.get_segm_name()"]
        ida_is_writable["Check segment permissions"]
    end
    
    subgraph "Ghidra Implementation"
        ghidra_get_bytes["bridge.remote_eval()"]
        ghidra_get_name["getSymbol()"]
        ghidra_get_segment["getMemoryBlock()"]
    end
    
    subgraph "Application Implementation"
        file_read["Direct file I/O"]
        no_names["Empty string defaults"]
    end
    
    get_bytes_abstract -.-> ida_get_bytes
    get_bytes_abstract -.-> ghidra_get_bytes
    get_bytes_abstract -.-> file_read
    
    get_name_abstract -.-> ida_get_name
    get_name_abstract -.-> ghidra_get_name
    get_name_abstract -.-> no_names
    
    get_segment_name_abstract -.-> ida_get_segm_name
    get_segment_name_abstract -.-> ghidra_get_segment
    get_segment_name_abstract -.-> no_names
    
    is_writable_abstract -.-> ida_is_writable
    is_writable_abstract -.-> ghidra_get_segment
    is_writable_abstract -.-> no_names
```

**Sources:** [pe_tree/runtime.py:275-400]()

### UI Integration Contract

The runtime defines standard UI operations that work consistently across platforms:

| Method | Purpose | Platform Variations |
|--------|---------|-------------------|
| `ask_file()` | File selection dialog | Qt dialogs vs. platform-native |
| `log()` | Output logging | GUI text widget vs. console |
| `jumpto()` | Address navigation | Disassembler navigation vs. hex dump |
| `about_box()` | Application info | Standard Qt dialog |

**Sources:** [pe_tree/runtime.py:207-240](), [pe_tree/runtime.py:421-433](), [pe_tree/runtime.py:810-823]()

---

# Page: Application Runtime

# Application Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/__main__.py](pe_tree/__main__.py)

</details>



## Purpose and Scope

The Application Runtime system provides the standalone desktop application implementation of PE Tree. This runtime enables PE Tree to operate as an independent Qt-based desktop application outside of any external host environment. It handles application initialization, configuration management, and serves as the main entry point for the standalone PE Tree executable.

For information about the base runtime abstraction that this extends, see [Runtime Abstraction Layer](#4.1). For details about plugin runtimes that integrate with external tools, see [External Tool Integrations](#5).

## ApplicationRuntime Class

The `ApplicationRuntime` class extends the base `Runtime` class to provide standalone application-specific functionality. This implementation focuses on desktop application requirements such as persistent configuration storage and direct file system access.

### Class Definition and Initialization

The `ApplicationRuntime` class inherits from `pe_tree.runtime.Runtime` and implements the desktop application-specific runtime behavior:

```python
class ApplicationRuntime(pe_tree.runtime.Runtime):
    """Standalone application runtime"""
```

During initialization, the runtime establishes its configuration file location in the system temporary directory and calls the parent constructor:

| Component | Purpose | Location |
|-----------|---------|----------|
| Configuration File | Persistent application settings | `{temp_dir}/pe_tree.ini` |
| Parent Runtime | Base runtime functionality | `pe_tree.runtime.Runtime` |
| PE Tree Form | Main application form reference | Initially `None` |

**Sources:** [pe_tree/__main__.py:39-47]()

## Main Application Entry Point

The `main()` function serves as the primary entry point for the standalone PE Tree application, handling command-line argument parsing and Qt application initialization.

### Command Line Interface

The application accepts file and directory paths as command-line arguments:

```
PE-Tree [filenames...]
```

Where `filenames` can be:
- Individual PE files
- Directory paths for scanning
- ZIP archive paths
- Multiple paths separated by spaces

### Application Initialization Flow

```mermaid
flowchart TD
    Start["main() entry point"] --> Parser["ArgumentParser creation"]
    Parser --> Args["Parse command line arguments"]
    Args --> QtApp["Create QApplication instance"]
    QtApp --> Window["Create PETreeWindow"]
    Window --> Runtime["Initialize ApplicationRuntime"]
    Runtime --> Config["Load configuration from pe_tree.ini"]
    Config --> Execute["Execute Qt application"]
    Execute --> Exit["sys.exit() with application result"]
    
    Window --> WindowArgs["Pass args to window"]
    WindowArgs --> RuntimeClass["Pass ApplicationRuntime class"]
```

**Title:** Application Startup Flow

**Sources:** [pe_tree/__main__.py:49-59]()

## Configuration Management

The Application Runtime implements persistent configuration storage using INI files stored in the system temporary directory.

### Configuration File Location

The configuration file path is determined during runtime initialization:

```python
self.config_file = os.path.join(self.get_temp_dir(), "pe_tree.ini")
```

This approach ensures:
- User-specific configuration storage
- No administrative privileges required
- Automatic cleanup with system temporary file maintenance

**Sources:** [pe_tree/__main__.py:43]()

## Integration with Window System

The Application Runtime integrates with the PE Tree window system through a factory pattern where the runtime class is passed to the window constructor.

### Runtime-Window Relationship

```mermaid
graph TB
    MainFunc["main() function"] --> QApplication["QtWidgets.QApplication"]
    MainFunc --> PETreeWindow["pe_tree.window.PETreeWindow"]
    PETreeWindow --> RuntimeClass["ApplicationRuntime class"]
    PETreeWindow --> Args["Command line arguments"]
    
    RuntimeClass --> RuntimeInstance["ApplicationRuntime instance"]
    RuntimeInstance --> ConfigFile["pe_tree.ini configuration"]
    RuntimeInstance --> BaseRuntime["pe_tree.runtime.Runtime"]
    
    QApplication --> WindowExec["application.exec_()"]
    PETreeWindow --> WindowExec
```

**Title:** Runtime-Window Integration Architecture

The window constructor receives:
- The Qt application instance
- The `ApplicationRuntime` class (not instance)
- Parsed command-line arguments

This design allows the window to instantiate the runtime with appropriate parameters while maintaining separation of concerns between application lifecycle and runtime functionality.

**Sources:** [pe_tree/__main__.py:58]()

## Module Dependencies

The Application Runtime has minimal external dependencies to maintain standalone operation:

| Dependency | Purpose | Import Statement |
|------------|---------|------------------|
| `PyQt5.QtWidgets` | Qt GUI framework | `from PyQt5 import QtWidgets` |
| `pe_tree.window` | Main window implementation | `import pe_tree.window` |
| `pe_tree.runtime` | Base runtime class | `import pe_tree.runtime` |
| `qdarkstyle` | Optional dark theme support | `import qdarkstyle` (optional) |

### Optional Dependencies

The runtime includes optional support for enhanced theming:

```python
try:
    import qdarkstyle
    HAVE_DARKSTYLE = True
except:
    HAVE_DARKSTYLE = False
```

This pattern allows the application to gracefully degrade when optional dependencies are not available.

**Sources:** [pe_tree/__main__.py:19-37]()

## Application Lifecycle

The Application Runtime manages the complete lifecycle of the standalone PE Tree application from initialization to termination.

### Lifecycle Phases

```mermaid
stateDiagram-v2
    [*] --> ArgumentParsing : main() called
    ArgumentParsing --> QtInit : Arguments validated
    QtInit --> WindowCreation : QApplication created
    WindowCreation --> RuntimeInit : PETreeWindow instantiated
    RuntimeInit --> ConfigLoad : ApplicationRuntime initialized
    ConfigLoad --> EventLoop : Configuration loaded
    EventLoop --> EventLoop : Qt event processing
    EventLoop --> Shutdown : User exits application
    Shutdown --> [*] : sys.exit() called
    
    note right of RuntimeInit
        ApplicationRuntime inherits
        from pe_tree.runtime.Runtime
    end note
    
    note right of ConfigLoad
        Configuration stored in
        {temp_dir}/pe_tree.ini
    end note
```

**Title:** Application Runtime Lifecycle

The runtime ensures proper resource management and clean shutdown through the Qt application framework's event loop mechanism.

**Sources:** [pe_tree/__main__.py:49-62]()

---

# Page: External Tool Integrations

# External Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/ghidra.py](pe_tree/ghidra.py)
- [pe_tree/minidump.py](pe_tree/minidump.py)
- [pe_tree/volatility.py](pe_tree/volatility.py)
- [pe_tree_ida.py](pe_tree_ida.py)
- [pe_tree_rekall.py](pe_tree_rekall.py)

</details>



This document covers PE Tree's external tool integration capabilities, which enable the core PE analysis engine to operate within various reverse engineering and memory forensics platforms. These integrations extend PE Tree beyond standalone operation by implementing platform-specific runtime adapters that provide unified access to different host environments' APIs and data sources.

For information about the core PE analysis functionality, see [Core PE Analysis Engine](#2). For details about the runtime abstraction system that enables these integrations, see [Runtime System](#4).

## Integration Architecture

PE Tree's external tool integrations are built on a runtime abstraction pattern that allows the core analysis engine to operate consistently across different host environments. Each integration implements a specialized runtime class that inherits from the base `Runtime` class and provides platform-specific implementations of common operations.

### Runtime Implementation Pattern

```mermaid
graph TB
    subgraph "Core PE Tree"
        PETreeForm["pe_tree.form.PETreeForm"]
        BaseRuntime["pe_tree.runtime.Runtime"]
    end
    
    subgraph "Integration Runtimes"
        IDARuntime["IDARuntime"]
        GhidraRuntime["GhidraRuntime"] 
        VolatilityRuntime["VolatilityRuntime"]
        RekallRuntime["RekallRuntime"]
        MinidumpRuntime["MinidumpRuntime"]
    end
    
    subgraph "External Platform APIs"
        IDAAPIs["idaapi, idc, ida_bytes"]
        GhidraAPIs["ghidra_bridge"]
        VolatilityAPIs["volatility3.framework"]
        RekallAPIs["rekall.session"]
        MinidumpAPIs["minidump.MinidumpFile"]
    end
    
    PETreeForm --> BaseRuntime
    BaseRuntime <|-- IDARuntime
    BaseRuntime <|-- GhidraRuntime
    BaseRuntime <|-- VolatilityRuntime
    BaseRuntime <|-- RekallRuntime
    BaseRuntime <|-- MinidumpRuntime
    
    IDARuntime --> IDAAPIs
    GhidraRuntime --> GhidraAPIs
    VolatilityRuntime --> VolatilityAPIs
    RekallRuntime --> RekallAPIs
    MinidumpRuntime --> MinidumpAPIs
```

**Sources:** [pe_tree_ida.py:68-385](), [pe_tree/ghidra.py:39-268](), [pe_tree/volatility.py:47-196](), [pe_tree_rekall.py:38-111](), [pe_tree/minidump.py:45-156]()

### Common Runtime Interface

All integration runtimes implement a standard set of operations that the PE Tree core depends on:

| Operation | Purpose | Implementation Varies By |
|-----------|---------|--------------------------|
| `get_bytes(start, size)` | Read memory regions | Memory access mechanism |
| `jumpto(item, offset)` | Navigate to address | Platform navigation API |
| `resolve_address(offset)` | Get symbol information | Symbol resolution method |
| `is_writable(offset)` | Check memory permissions | Memory protection model |
| `find_pe(cursor)` | Locate PE headers | Memory scanning approach |
| `find_iat_ptrs()` | Discover IAT pointers | Instruction analysis method |

**Sources:** [pe_tree/runtime.py](), [pe_tree_ida.py:101-384](), [pe_tree/ghidra.py:63-267](), [pe_tree/volatility.py:73-176]()

## IDA Pro Integration

The IDA Pro integration provides comprehensive PE analysis capabilities within the IDA Pro disassembler environment through an IDAPython plugin implementation.

### Plugin Architecture

```mermaid
graph TB
    subgraph "IDAPython Plugin System"
        PluginEntry["PLUGIN_ENTRY()"]
        PluginClass["pe_tree_plugin_t"]
        PluginMethods["init(), run(), term()"]
    end
    
    subgraph "IDA Runtime Implementation"  
        IDARuntime["IDARuntime"]
        MemoryOps["get_bytes(), get_word(), get_dword()"]
        NavigationOps["jumpto()"]
        AnalysisOps["find_pe(), find_iat_ptrs()"]
        CreationOps["make_segment(), make_dword()"]
    end
    
    subgraph "IDA Pro APIs"
        IDAAPI["idaapi"]
        IDC["idc"] 
        IDABytes["ida_bytes"]
        IDAKernwin["ida_kernwin"]
        IDAUtils["idautils"]
    end
    
    PluginEntry --> PluginClass
    PluginClass --> PluginMethods
    PluginMethods --> IDARuntime
    IDARuntime --> MemoryOps
    IDARuntime --> NavigationOps
    IDARuntime --> AnalysisOps
    IDARuntime --> CreationOps
    
    MemoryOps --> IDABytes
    NavigationOps --> IDC
    AnalysisOps --> IDAUtils
    CreationOps --> IDAAPI
```

**Sources:** [pe_tree_ida.py:386-445](), [pe_tree_ida.py:68-99](), [pe_tree_ida.py:101-384]()

### Key IDA Integration Features

The `IDARuntime` class provides sophisticated integration with IDA Pro's analysis capabilities:

#### Memory Access and Navigation
- **Memory Reading**: Direct access to IDB memory through `ida_bytes` APIs [pe_tree_ida.py:117-144]()
- **Cross-Navigation**: Bidirectional navigation between PE Tree and IDA views via `jumpto()` [pe_tree_ida.py:101-109]()
- **Symbol Resolution**: Advanced symbol resolution with module name inference [pe_tree_ida.py:164-211]()

#### PE Discovery and Analysis
- **MZ/PE Header Search**: Automated PE header discovery across all IDA segments [pe_tree_ida.py:327-384]()
- **IAT Reconstruction**: Sophisticated Import Address Table pointer discovery using instruction analysis [pe_tree_ida.py:280-324]()

#### IDB Modification
- **Segment Creation**: Creation of new segments with PE mapping data [pe_tree_ida.py:225-236]()
- **Data Type Creation**: Automatic creation of appropriate data types (bytes, words, dwords, qwords) [pe_tree_ida.py:238-260]()

**Sources:** [pe_tree_ida.py:68-384]()

## Ghidra Integration

The Ghidra integration enables PE Tree operation within the Ghidra reverse engineering platform using the `ghidra_bridge` communication mechanism.

### Bridge Communication Architecture

```mermaid
graph TB
    subgraph "PE Tree Process"
        GhidraRuntime["GhidraRuntime"]
        BridgeClient["ghidra_bridge.GhidraBridge"]
        RemoteExecution["remoteify() decorators"]
    end
    
    subgraph "Ghidra Process"
        BridgeServer["ghidra_bridge_server"]
        GhidraAPIs["currentProgram APIs"]
        ListingAPIs["getListing(), getMemory()"]
        AddressAPIs["getAddressFactory()"]
    end
    
    subgraph "Communication Channel"
        NetworkProtocol["TCP/IP"]
        Serialization["Python object serialization"]
    end
    
    GhidraRuntime --> BridgeClient
    BridgeClient --> NetworkProtocol
    NetworkProtocol --> BridgeServer
    BridgeServer --> GhidraAPIs
    BridgeServer --> ListingAPIs
    BridgeServer --> AddressAPIs
    
    RemoteExecution -.-> BridgeServer
```

**Sources:** [pe_tree/ghidra.py:46-61](), [pe_tree/ghidra.py:178-267]()

### Remote Execution Optimization

The Ghidra integration includes performance optimizations for computationally intensive operations:

#### IAT Pointer Discovery
The `find_iat_ptrs_remote()` method executes entirely within the Ghidra Python interpreter to minimize network communication overhead [pe_tree/ghidra.py:178-260]():

```python
@QtCore.pyqtSlot(object, object, object, object)
def find_iat_ptrs(self, pe, image_base, size, get_word):
    """Find all likely IAT pointers"""
    # Perform IAT search under Ghidra python interpreter 
    self.ret = self.bridge.remoteify(self.find_iat_ptrs_remote)(self, image_base, size, get_word)
    return self.ret
```

**Sources:** [pe_tree/ghidra.py:262-267](), [pe_tree/ghidra.py:178-260]()

## Memory Forensics Integrations

PE Tree includes comprehensive integration with major memory forensics frameworks for analyzing PE files within memory dumps and live memory images.

### Memory Forensics Architecture Comparison

```mermaid
graph TB
    subgraph "Volatility3 Integration"
        VolRuntime["VolatilityRuntime"]
        VolFramework["volatility3.framework"]
        VolPlugins["pslist, modules, vadinfo"]
        VolContext["Context, LayerStacker"]
    end
    
    subgraph "Rekall Integration"
        RekallRuntime["RekallRuntime"] 
        RekallSession["rekall.session"]
        RekallPlugins["cc, pedump, pslist, ldrmodules"]
        RekallAS["address_space"]
    end
    
    subgraph "Common Capabilities"
        ProcessEnum["Process Enumeration"]
        ModuleEnum["Module Enumeration"]
        MemoryAccess["Memory Reading"]
        SymbolRes["Symbol Resolution"]
        VADAnalysis["VAD Traversal"]
    end
    
    VolRuntime --> VolFramework
    VolFramework --> VolPlugins
    VolPlugins --> VolContext
    
    RekallRuntime --> RekallSession
    RekallSession --> RekallPlugins
    RekallPlugins --> RekallAS
    
    VolRuntime --> ProcessEnum
    VolRuntime --> ModuleEnum
    VolRuntime --> MemoryAccess
    VolRuntime --> SymbolRes
    VolRuntime --> VADAnalysis
    
    RekallRuntime --> ProcessEnum
    RekallRuntime --> ModuleEnum
    RekallRuntime --> MemoryAccess
    RekallRuntime --> SymbolRes
    RekallRuntime --> VADAnalysis
```

**Sources:** [pe_tree/volatility.py:47-196](), [pe_tree_rekall.py:38-111]()

### Volatility3 Integration

The Volatility3 integration provides comprehensive memory dump analysis capabilities:

#### Framework Initialization
- **Context Setup**: Automatic configuration of Volatility3 context and layer stacking [pe_tree/volatility.py:55-71]()
- **Plugin Discovery**: Dynamic loading and configuration of required plugins [pe_tree/volatility.py:63-71]()

#### Process and Module Analysis
- **Process Enumeration**: Integration with `windows.pslist.PsList` plugin [pe_tree/volatility.py:185-187]()
- **Module Discovery**: Kernel and user-mode module enumeration via `windows.modules.Modules` [pe_tree/volatility.py:189-191]()
- **VAD Analysis**: Memory protection analysis through `windows.vadinfo.VadInfo` [pe_tree/volatility.py:193-195]()

#### Export Symbol Resolution
Advanced export symbol table construction for comprehensive API resolution [pe_tree/volatility.py:112-158]():

```python
def _build_export_symbol_table(self):
    """Iterate over all load order modules in a processes address space and construct an exported function symbol table"""
    # Iterate over all modules
    for entry in export_modules:
        # Dump and re-parse the PE
        pe_file = pefile.PE(data=self.read_pe(entry.DllBase))
        # Process exports and build symbol table
```

**Sources:** [pe_tree/volatility.py:47-196](), [pe_tree/volatility.py:197-328]()

### Rekall Integration

The Rekall integration provides memory forensics capabilities through the Rekall framework:

#### Session Management
- **Context Switching**: Process context management through `cc.SwitchProcessContext()` [pe_tree_rekall.py:65-66](), [pe_tree_rekall.py:77-78]()
- **Address Space Access**: Direct memory access through Rekall address spaces [pe_tree_rekall.py:67-68]()

#### Module Enumeration UI
Custom expandable tree model for lazy-loading of process modules [pe_tree_rekall.py:113-131]():

```python
class ExpandableStandardItemModel(QtGui.QStandardItemModel):
    """Set expandable role on process items to force the drawing of expand/collapse arrows without child items present (allows for lazy loading of modules)"""
    ExpandableRole = QtCore.Qt.UserRole + 500
```

**Sources:** [pe_tree_rekall.py:38-111](), [pe_tree_rekall.py:132-289]()

## Minidump Analysis Integration

The minidump integration enables analysis of Windows crash dump files, extracting and analyzing PE modules from process crash states.

### Minidump Processing Architecture

```mermaid
graph TB
    subgraph "Minidump File Structure"
        MinidumpFile["MinidumpFile"]
        StreamTypes["SystemInfo, MemoryInfo, Modules"]
        MemorySegments["Memory Segments"]
    end
    
    subgraph "PE Tree Integration"
        MinidumpRuntime["MinidumpRuntime"]
        SegmentReader["BufferedReader"]
        ExportTable["Export Symbol Table"]
        ModulePicker["SelectProcess Dialog"]
    end
    
    subgraph "Memory Access Pattern"
        ReadRequest["get_bytes(start, size)"]
        SegmentIteration["Segment Iteration"]
        DataAssembly["Data Assembly"]
    end
    
    MinidumpFile --> StreamTypes
    StreamTypes --> MemorySegments
    MinidumpRuntime --> SegmentReader
    SegmentReader --> MemorySegments
    
    ReadRequest --> SegmentIteration
    SegmentIteration --> DataAssembly
    
    MinidumpRuntime --> ExportTable
    MinidumpRuntime --> ModulePicker
```

**Sources:** [pe_tree/minidump.py:45-156](), [pe_tree/minidump.py:157-210]()

### Memory Reading Strategy

The minidump integration implements a sophisticated memory reading strategy that handles fragmented memory segments [pe_tree/minidump.py:64-97]():

```python
@QtCore.pyqtSlot(object, object)
def get_bytes(self, start, size):
    """Read bytes from memory"""
    # Iterate over segments to assemble contiguous data
    while size > 0:
        reader = self.reader.get_buffered_reader()
        reader.move(start + offset)
        remaining = reader.current_segment.remaining_len(start + offset)
        # Handle segment boundaries and data assembly
```

### Export Symbol Resolution

Automated construction of export symbol tables from crash dump modules [pe_tree/minidump.py:112-138]():

- **Module Iteration**: Processing all modules in the minidump [pe_tree/minidump.py:118-138]()
- **PE Reconstruction**: In-memory PE reconstruction from crash dump data [pe_tree/minidump.py:125]()
- **Export Processing**: Comprehensive export table analysis [pe_tree/minidump.py:128-136]()

**Sources:** [pe_tree/minidump.py:45-156](), [pe_tree/minidump.py:212-238]()

## Process and Module Selection Dialogs

All memory forensics integrations include sophisticated process and module selection dialogs that extend the base `ModulePicker` class to provide platform-specific enumeration capabilities.

### Selection Dialog Architecture

```mermaid
graph TB
    subgraph "Base Dialog Framework"
        ModulePicker["pe_tree.dialogs.ModulePicker"]
        TreeViewModel["QStandardItemModel"]
        CheckableItems["Checkable Tree Items"]
    end
    
    subgraph "Platform-Specific Selection Dialogs"
        VolatilitySelect["SelectProcess (Volatility)"]
        RekallSelect["SelectProcess (Rekall)"]
        MinidumpSelect["SelectProcess (Minidump)"]
    end
    
    subgraph "Enumeration Capabilities"
        ProcessList["Process Enumeration"]
        ModuleList["Module Enumeration"] 
        DriverList["Driver Enumeration"]
        LazyLoading["Lazy Module Loading"]
    end
    
    ModulePicker <|-- VolatilitySelect
    ModulePicker <|-- RekallSelect
    ModulePicker <|-- MinidumpSelect
    
    VolatilitySelect --> ProcessList
    VolatilitySelect --> ModuleList
    RekallSelect --> ProcessList
    RekallSelect --> ModuleList
    RekallSelect --> DriverList
    RekallSelect --> LazyLoading
    MinidumpSelect --> ModuleList
```

**Sources:** [pe_tree/volatility.py:197-328](), [pe_tree_rekall.py:132-289](), [pe_tree/minidump.py:157-210]()

### Lazy Loading Implementation

The Rekall integration implements sophisticated lazy loading for process modules to improve performance with large memory images [pe_tree_rekall.py:254-276]():

```python
def populate_modules(self, index):
    """Lazy load modules to the tree view when the user expands a process"""
    parent = self.model.itemFromIndex(index)
    # Ensure the parent is a root item without any children
    if parent.parent() is not None or parent.rowCount() > 0:
        return
    # Load appropriate module type based on process
```

**Sources:** [pe_tree_rekall.py:132-289](), [pe_tree_rekall.py:113-131]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree_ida.py](pe_tree_ida.py)

</details>



This document covers the IDA Pro plugin implementation that enables PE Tree functionality within the IDA Pro disassembler environment. The integration provides seamless PE file analysis capabilities directly within IDA's interface, allowing analysts to examine PE structures while leveraging IDA's existing analysis context.

For information about the base runtime abstraction layer, see [Runtime Abstraction Layer](#4.1). For details about other external tool integrations, see [External Tool Integrations](#5).

## Purpose and Scope

The IDA Pro integration consists of an IDAPython plugin that implements the PE Tree runtime interface specifically for IDA Pro. This allows users to analyze PE files loaded in IDA while maintaining full access to IDA's disassembly, cross-references, and naming capabilities. The integration supports bidirectional navigation between PE Tree views and IDA's disassembler interface.

## Plugin Architecture

The IDA integration follows a plugin-based architecture where PE Tree's core functionality is adapted to work within IDA's environment through runtime abstraction.

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDACore["IDA Pro Core"]
        IDAPython["IDAPython Interface"]
        IDAAPIs["IDA APIs<br/>(idaapi, idc, ida_bytes)"]
    end
    
    subgraph "PE Tree Plugin"
        PluginEntry["pe_tree_plugin_t<br/>Plugin Entry Point"]
        IDARuntime["IDARuntime<br/>Runtime Implementation"]
        ModuleReload["Module Reload Logic"]
    end
    
    subgraph "PE Tree Core"
        PETreeForm["pe_tree.form.PETreeForm<br/>Main GUI"]
        RuntimeBase["pe_tree.runtime.Runtime<br/>Base Runtime"]
        CoreModules["PE Tree Core Modules"]
    end
    
    IDAPython --> PluginEntry
    PluginEntry --> IDARuntime
    IDARuntime --> IDAAPIs
    IDARuntime --> RuntimeBase
    IDARuntime --> PETreeForm
    ModuleReload --> CoreModules
    
    style IDARuntime fill:#e1f5fe
    style PluginEntry fill:#f3e5f5
```

**Plugin Integration Architecture**
The plugin integrates PE Tree into IDA through the IDAPython interface, implementing IDA-specific runtime callbacks while maintaining compatibility with PE Tree's core functionality.

Sources: [pe_tree_ida.py:17-67](), [pe_tree_ida.py:386-445]()

## Runtime Implementation

The `IDARuntime` class extends the base `pe_tree.runtime.Runtime` class to provide IDA-specific implementations of memory access, file operations, and user interface callbacks.

```mermaid
graph TD
    subgraph "Runtime Interface Methods"
        GetBytes["get_bytes()<br/>Read Memory"]
        GetName["get_name()<br/>Symbol Resolution"]
        JumpTo["jumpto()<br/>Navigation"]
        MakeSegment["make_segment()<br/>Memory Mapping"]
        FindPE["find_pe()<br/>PE Discovery"]
        FindIAT["find_iat_ptrs()<br/>IAT Analysis"]
    end
    
    subgraph "IDA API Mapping"
        IDCGetBytes["idc.get_bytes()"]
        IDCGetName["idc.get_name()"]
        IDCJumpTo["idc.jumpto()"]
        IDCAddSeg["idc.AddSeg()"]
        IDABytesFind["ida_bytes.find_byte()"]
        IDAUtilsSegs["idautils.Segments()"]
    end
    
    subgraph "PE Tree Operations"
        MemoryAccess["Memory Access"]
        SymbolResolution["Symbol Resolution"]
        NavigationControl["Navigation Control"]
        SegmentCreation["Segment Creation"]
        PEDiscovery["PE Discovery"]
        IATReconstruction["IAT Reconstruction"]
    end
    
    GetBytes --> IDCGetBytes
    GetName --> IDCGetName
    JumpTo --> IDCJumpTo
    MakeSegment --> IDCAddSeg
    FindPE --> IDABytesFind
    FindIAT --> IDAUtilsSegs
    
    IDCGetBytes --> MemoryAccess
    IDCGetName --> SymbolResolution
    IDCJumpTo --> NavigationControl
    IDCAddSeg --> SegmentCreation
    IDABytesFind --> PEDiscovery
    IDAUtilsSegs --> IATReconstruction
    
    style GetBytes fill:#e1f5fe
    style FindPE fill:#f3e5f5
    style FindIAT fill:#fff3e0
```

**Runtime Method Mapping**
The IDARuntime class maps PE Tree operations to corresponding IDA API calls, enabling seamless integration between the two systems.

Sources: [pe_tree_ida.py:68-325]()

## Memory Access and Data Retrieval

The IDA integration provides comprehensive memory access capabilities through IDA's database interface, supporting various data types and memory operations.

| Method | IDA API | Purpose | Lines |
|--------|---------|---------|-------|
| `get_bytes()` | `idc.get_bytes()` | Read byte sequences from IDB | [117-120]() |
| `get_byte()` | `ida_bytes.get_byte()` | Read single byte | [122-126]() |
| `get_word()` | `ida_bytes.get_word()` | Read 16-bit word | [128-132]() |
| `get_dword()` | `ida_bytes.get_dword()` | Read 32-bit dword | [134-138]() |
| `get_qword()` | `ida_bytes.get_qword()` | Read 64-bit qword | [140-144]() |
| `get_name()` | `idc.get_name()` | Retrieve symbol names | [146-150]() |
| `get_segment_name()` | `idc.get_segm_name()` | Get segment names | [152-156]() |

Sources: [pe_tree_ida.py:116-156]()

## PE Discovery and Analysis

The integration includes sophisticated PE discovery capabilities that can locate PE headers within IDA's database, supporting both cursor-based and segment-wide searches.

```mermaid
flowchart TD
    subgraph "PE Discovery Process"
        FindPECall["find_pe(cursor=False)"]
        CursorCheck{"cursor parameter?"}
        CursorSearch["Search at cursor position"]
        SegmentSearch["Search all segments"]
    end
    
    subgraph "Search Logic"
        FindMZ["Find MZ signature (0x5a4d)"]
        CheckELFANEW["Read e_lfanew offset"]
        FindPE["Find PE signature (0x4550)"]
        ValidateHeader["Validate PE header"]
    end
    
    subgraph "IDA API Calls"
        IDCHere["idc.here()"]
        IDABytesFind["ida_bytes.find_byte()"]
        IDABytesGetWord["ida_bytes.get_word()"]
        IDABytesGetDword["ida_bytes.get_dword()"]
        IDUtilsSegments["idautils.Segments()"]
    end
    
    FindPECall --> CursorCheck
    CursorCheck -->|True| CursorSearch
    CursorCheck -->|False| SegmentSearch
    
    CursorSearch --> FindMZ
    SegmentSearch --> FindMZ
    FindMZ --> CheckELFANEW
    CheckELFANEW --> FindPE
    FindPE --> ValidateHeader
    
    CursorSearch --> IDCHere
    SegmentSearch --> IDUtilsSegments
    FindMZ --> IDABytesFind
    CheckELFANEW --> IDABytesGetDword
    FindPE --> IDABytesGetWord
    
    style FindPECall fill:#e1f5fe
    style FindMZ fill:#f3e5f5
```

**PE Discovery Workflow**
The PE discovery process can operate in two modes: targeted search at the cursor position or comprehensive search across all segments in the IDA database.

Sources: [pe_tree_ida.py:326-384]()

## IAT Analysis and Reconstruction

The integration provides advanced Import Address Table (IAT) analysis capabilities, automatically identifying IAT pointers by analyzing instruction patterns and memory references.

```mermaid
graph TB
    subgraph "IAT Pointer Discovery"
        ScanInstructions["Scan Instructions<br/>call, push, jmp, mov, lea"]
        CheckOperands["Check Memory Operands<br/>idc.get_operand_type()"]
        ResolvePointers["Resolve IAT Pointers<br/>get_word()"]
        ValidateOffsets["Validate Address Ranges"]
    end
    
    subgraph "Symbol Resolution"
        GetModuleName["resolve_address()<br/>Module Resolution"]
        GetAPIName["Symbol Name Extraction"]
        FilterResults["Filter Valid DLL References"]
    end
    
    subgraph "Output"
        IATList["IAT Pointer List<br/>(offset, patch_addr, module, api)"]
    end
    
    ScanInstructions --> CheckOperands
    CheckOperands --> ResolvePointers
    ResolvePointers --> ValidateOffsets
    ValidateOffsets --> GetModuleName
    GetModuleName --> GetAPIName
    GetAPIName --> FilterResults
    FilterResults --> IATList
    
    style ScanInstructions fill:#e1f5fe
    style GetModuleName fill:#f3e5f5
```

**IAT Analysis Process**
The IAT analysis examines instruction patterns to identify memory references that point to imported functions, enabling automatic IAT reconstruction.

Sources: [pe_tree_ida.py:279-324]()

## Plugin Lifecycle and Module Management

The plugin implements proper lifecycle management and includes module reloading capabilities for development purposes.

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> ModuleReload: Development Mode
    ModuleReload --> CreateWidget
    Initialize --> CreateWidget: Production Mode
    CreateWidget --> CreateRuntime
    CreateRuntime --> CreatePETreeForm
    CreatePETreeForm --> LoadInputFile
    LoadInputFile --> DisplayWidget
    DisplayWidget --> Running
    Running --> Terminate
    Terminate --> [*]
    
    note right of ModuleReload
        Reloads all PE Tree modules
        for development workflow
    end note
    
    note right of LoadInputFile
        Attempts to locate and map
        the IDA input file automatically
    end note
```

**Plugin Lifecycle**
The plugin follows IDA's standard plugin lifecycle while handling PE Tree-specific initialization and cleanup operations.

Sources: [pe_tree_ida.py:40-62](), [pe_tree_ida.py:399-434]()

## Integration Features

The IDA integration provides several key features that enhance PE analysis workflow:

### Navigation Integration
- **Bidirectional Navigation**: Click-to-jump from PE Tree to IDA disassembly views
- **Address Resolution**: Automatic resolution of addresses to module and symbol names
- **Segment Integration**: Seamless integration with IDA's segment management

### Memory Operations
- **Data Type Creation**: Create bytes, words, dwords, and qwords at specified offsets
- **String Creation**: Convert memory ranges to string literals
- **Segment Creation**: Create new segments with PE data mapping
- **Comment Management**: Add comments to analyzed structures

### File Operations
- **Configuration Persistence**: Store settings in IDA's user directory
- **File Dialog Integration**: Use IDA's native file dialogs for consistency
- **Input File Detection**: Automatically locate and map the original PE file

Sources: [pe_tree_ida.py:95-273]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/ghidra.py](pe_tree/ghidra.py)

</details>



The Ghidra Integration provides PE Tree functionality within the Ghidra reverse engineering framework. This integration enables bidirectional communication between PE Tree and Ghidra, allowing users to analyze PE files already loaded in Ghidra while maintaining cross-navigation capabilities between both tools.

This document covers the Ghidra-specific runtime implementation and bridge communication. For information about the base runtime system, see [Runtime Abstraction Layer](#4.1). For other reverse engineering tool integrations, see [IDA Pro Integration](#5.1).

## Architecture Overview

The Ghidra integration implements a runtime adapter that connects PE Tree to Ghidra's analysis environment through the `ghidra_bridge` library. This allows PE Tree to leverage Ghidra's loaded PE file data, memory analysis, and program database while providing PE Tree's specialized PE parsing and visualization capabilities.

```mermaid
graph TB
    subgraph "PE Tree Application"
        PETreeGUI["PE Tree GUI<br/>pe_tree.form"]
        PETreeWindow["PE Tree Window<br/>pe_tree.window"]
    end
    
    subgraph "Runtime Layer"
        BaseRuntime["Base Runtime<br/>pe_tree.runtime.Runtime"]
        GhidraRuntime["GhidraRuntime<br/>pe_tree.ghidra.GhidraRuntime"]
    end
    
    subgraph "Bridge Communication"
        GhidraBridge["ghidra_bridge.GhidraBridge"]
        BridgeServer["ghidra_bridge_server"]
    end
    
    subgraph "Ghidra Environment"
        GhidraAPI["Ghidra APIs"]
        CurrentProgram["currentProgram"]
        MemoryManager["Memory Manager"]
        ListingManager["Listing Manager"]
        ReferenceManager["Reference Manager"]
    end
    
    PETreeGUI --> BaseRuntime
    PETreeWindow --> GhidraRuntime
    BaseRuntime <|-- GhidraRuntime
    GhidraRuntime --> GhidraBridge
    GhidraBridge --> BridgeServer
    BridgeServer --> GhidraAPI
    GhidraAPI --> CurrentProgram
    GhidraAPI --> MemoryManager
    GhidraAPI --> ListingManager  
    GhidraAPI --> ReferenceManager
```

Sources: [pe_tree/ghidra.py:39-61]()

## Ghidra Bridge Connection

The `GhidraRuntime` class establishes connection to Ghidra through the `ghidra_bridge` library, which provides remote access to Ghidra's Python API from external Python processes.

### Connection Setup

The runtime initializes the bridge connection and obtains references to key Ghidra program components:

| Component | Purpose | Access Method |
|-----------|---------|---------------|
| `address_factory` | Address creation and manipulation | `currentProgram.getAddressFactory()` |
| `function_manager` | Function analysis data | `currentProgram.getFunctionManager()` |
| `data_type_manager` | Data type definitions | `currentProgram.getDataTypeManager()` |
| `listing` | Program listing and instructions | `currentProgram.getListing()` |
| `memory` | Memory access and manipulation | `currentProgram.getMemory()` |
| `address_space` | Default address space | `currentProgram.getAddressFactory().getDefaultAddressSpace()` |

```mermaid
sequenceDiagram
    participant PT as "PE Tree"
    participant GR as "GhidraRuntime"
    participant GB as "ghidra_bridge"
    participant GS as "Ghidra Server"
    participant GP as "currentProgram"
    
    PT->>GR: __init__(widget, args)
    GR->>GB: GhidraBridge(host, port)
    GB->>GS: Connect to bridge server
    GS-->>GB: Connection established
    GR->>GP: getState().getCurrentProgram()
    GP-->>GR: Program reference
    GR->>GP: Get managers (memory, listing, etc.)
    GP-->>GR: Manager references
```

Sources: [pe_tree/ghidra.py:46-61]()

## Runtime Interface Implementation

The `GhidraRuntime` class implements the abstract methods from the base `Runtime` class to provide Ghidra-specific functionality for memory access, address resolution, and program navigation.

### Memory Access Methods

```mermaid
graph LR
    subgraph "Memory Operations"
        GetBytes["get_bytes()"]
        GetName["get_name()"]
        GetSegmentName["get_segment_name()"]
        IsWritable["is_writable()"]
        ResolveAddress["resolve_address()"]
        GetLabel["get_label()"]
    end
    
    subgraph "Ghidra Memory API"
        MemoryGetBytes["memory.getBytes()"]
        ReferenceManager["referenceManager"]
        SymbolManager["getSymbolAt()"]
    end
    
    GetBytes --> MemoryGetBytes
    ResolveAddress --> ReferenceManager
    GetLabel --> SymbolManager
```

### Key Memory Access Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `get_bytes(start, size)` | Read memory bytes | Uses `memory.getBytes()` with address conversion |
| `resolve_address(offset)` | Get module/symbol for address | Parses reference manager data for import resolution |
| `get_label(offset)` | Get symbol name at address | Uses `getSymbolAt()` for label lookup |
| `jumpto(item, offset)` | Navigate to address in Ghidra | Uses `goTo()` with address factory conversion |

Sources: [pe_tree/ghidra.py:72-134]()

## Data Type Creation

The integration provides methods to create structured data types in Ghidra's listing, enabling PE Tree to annotate the disassembly with PE structure information.

### Data Creation Operations

```mermaid
graph TB
    subgraph "PE Tree Data Creation"
        MakeString["make_string(offset, size)"]
        MakeQword["make_qword(offset)"]
        MakeDword["make_dword(offset)"]
        MakeWord["make_word(offset)"] 
        MakeByte["make_byte(offset)"]
        MakeComment["make_comment(offset, comment)"]
    end
    
    subgraph "Ghidra Data Types"
        StringDataType["StringDataType"]
        QWordDataType["QWordDataType"]
        DWordDataType["DWordDataType"]
        WordDataType["WordDataType"]
        ByteDataType["ByteDataType"]
        RepeatableComment["REPEATABLE_COMMENT"]
    end
    
    MakeString --> StringDataType
    MakeQword --> QWordDataType
    MakeDword --> DWordDataType
    MakeWord --> WordDataType
    MakeByte --> ByteDataType
    MakeComment --> RepeatableComment
```

These methods use `listing.createData()` to create typed data at specified addresses, allowing PE Tree to structure raw bytes according to PE file format specifications.

Sources: [pe_tree/ghidra.py:136-176]()

## IAT Analysis Integration

The integration includes sophisticated Import Address Table (IAT) analysis that leverages Ghidra's instruction analysis to identify API call patterns and resolve import references.

### IAT Pointer Detection Flow

```mermaid
flowchart TD
    Start["find_iat_ptrs()"] --> RemoteExec["Execute find_iat_ptrs_remote()"]
    RemoteExec --> IterateInstr["Iterate through instructions"]
    IterateInstr --> CheckMnemonic["Check mnemonic<br/>(call, push, jmp, mov, lea)"]
    CheckMnemonic --> CheckOperand["Check for address operand"]
    CheckOperand --> ReadPointer["Read pointer from memory"]
    ReadPointer --> ValidatePointer["Validate pointer range"]
    ValidatePointer --> ResolveRef["Resolve reference"]
    ResolveRef --> ParseModule["Parse module::API format"]
    ParseModule --> AddToList["Add to IAT pointers list"]
    AddToList --> Continue["Continue iteration"]
    Continue --> IterateInstr
```

### Remote Execution Pattern

The IAT analysis uses `bridge.remoteify()` to execute the pointer detection logic within Ghidra's Python interpreter for performance optimization:

| Component | Purpose |
|-----------|---------|
| `find_iat_ptrs()` | Client-side wrapper method |
| `find_iat_ptrs_remote()` | Server-side implementation executed in Ghidra |
| `bridge.remoteify()` | Executes function remotely in Ghidra context |

Sources: [pe_tree/ghidra.py:178-267]()

## Application Entry Point

The main entry point establishes the Qt application and attempts to automatically load the current Ghidra program into PE Tree.

### Startup Sequence

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Args as "ArgumentParser"
    participant App as "QApplication"
    participant Window as "PETreeWindow"
    participant Runtime as "GhidraRuntime"
    participant Ghidra as "currentProgram"
    
    Main->>Args: Parse command line args
    Args-->>Main: server, port
    Main->>App: Create Qt application
    Main->>Window: Create PETreeWindow with GhidraRuntime
    Window->>Runtime: Initialize with args
    Runtime->>Ghidra: Connect via bridge
    Main->>Ghidra: Get executable path
    Ghidra-->>Main: File path
    Main->>Window: map_pe() with image base and filename
```

### Command Line Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `--server` | `127.0.0.1` | Ghidra bridge server IP address |
| `--port` | `4768` | Ghidra bridge server port |

The entry point attempts to locate the input file using `currentProgram.getExecutablePath()` and automatically maps it in PE Tree using the program's image base.

Sources: [pe_tree/ghidra.py:269-296]()

---

# Page: Memory Forensics Tools

# Memory Forensics Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/volatility.py](pe_tree/volatility.py)
- [pe_tree_rekall.py](pe_tree_rekall.py)

</details>



This section documents PE Tree's integration with memory forensics frameworks, specifically Volatility3 and Rekall. These integrations enable analysis of PE files extracted from memory dumps and live memory images, providing capabilities to examine running processes, loaded modules, and kernel drivers within memory forensics contexts.

For information about other external tool integrations, see [IDA Pro Integration](#5.1) and [Ghidra Integration](#5.2). For minidump analysis capabilities, see [Minidump Analysis](#5.4).

## Architecture Overview

The memory forensics tools provide specialized runtime environments that extend PE Tree's base functionality to work with memory forensics frameworks. Both integrations follow a similar pattern with framework-specific runtime classes and process selection dialogs.

```mermaid
graph TB
    subgraph "Memory Forensics Integration"
        VolRuntime["VolatilityRuntime<br/>pe_tree/volatility.py"]
        RekallRuntime["RekallRuntime<br/>pe_tree_rekall.py"]
    end
    
    subgraph "Selection Dialogs"
        VolSelect["SelectProcess<br/>(Volatility)"]
        RekallSelect["SelectProcess<br/>(Rekall)"]
        ExpandableModel["ExpandableStandardItemModel<br/>pe_tree_rekall.py"]
    end
    
    subgraph "Memory Analysis APIs"
        Vol3Framework["Volatility3 Framework<br/>volatility3.framework"]
        Vol3Plugins["Volatility3 Plugins<br/>pslist, modules, vadinfo"]
        RekallSession["Rekall Session<br/>rekall.session"]
        RekallPlugins["Rekall Plugins<br/>cc, pedump, pslist"]
    end
    
    subgraph "PE Tree Core"
        BaseRuntime["pe_tree.runtime.Runtime"]
        PETreeForm["pe_tree.form"]
        PETreeWindow["pe_tree.window"]
    end
    
    VolRuntime --> VolSelect
    RekallRuntime --> RekallSelect
    RekallSelect --> ExpandableModel
    
    VolRuntime --> Vol3Framework
    VolRuntime --> Vol3Plugins
    RekallRuntime --> RekallSession
    RekallRuntime --> RekallPlugins
    
    VolRuntime --> BaseRuntime
    RekallRuntime --> BaseRuntime
    BaseRuntime --> PETreeForm
    PETreeForm --> PETreeWindow
```

Sources: [pe_tree/volatility.py:47-52](), [pe_tree_rekall.py:38-48]()

## Volatility3 Integration

The Volatility3 integration provides comprehensive memory forensics capabilities through the `VolatilityRuntime` class and associated components.

### VolatilityRuntime Class

The `VolatilityRuntime` class extends the base runtime to provide Volatility3-specific functionality:

```mermaid
graph TB
    subgraph "VolatilityRuntime Methods"
        GetBytes["get_bytes()<br/>Read memory bytes"]
        IsWritable["is_writable()<br/>Check memory protection"]
        ResolveAddr["resolve_address()<br/>Symbol resolution"]
        ReadPE["read_pe()<br/>Extract PE from memory"]
    end
    
    subgraph "Volatility3 Framework"
        Context["volatility3.contexts.Context"]
        LayerStack["Layer Stack Management"]
        PluginList["Plugin Discovery"]
        Automagic["Configuration Automagic"]
    end
    
    subgraph "Memory Analysis Plugins"
        PsList["windows.pslist.PsList"]
        Modules["windows.modules.Modules"]
        VadInfo["windows.vadinfo.VadInfo"]
    end
    
    GetBytes --> LayerStack
    IsWritable --> VadInfo
    ResolveAddr --> PsList
    ResolveAddr --> Modules
    
    Context --> LayerStack
    Context --> PluginList
    Context --> Automagic
    
    PsList --> Context
    Modules --> Context
    VadInfo --> Context
```

Sources: [pe_tree/volatility.py:47-72](), [pe_tree/volatility.py:74-92](), [pe_tree/volatility.py:94-110]()

### Memory Access Operations

The Volatility integration implements several key memory access operations:

| Operation | Method | Purpose |
|-----------|---------|----------|
| Memory Reading | `get_bytes()` | Read raw bytes from process memory using Volatility3 layers |
| Protection Check | `is_writable()` | Determine if memory region has write permissions via VAD analysis |
| Symbol Resolution | `resolve_address()` | Resolve memory addresses to module/export names |
| Export Building | `_build_export_symbol_table()` | Build symbol table from loaded modules |

The `get_bytes` method handles process layer creation and memory reading with exception handling for invalid addresses:

```mermaid
flowchart TD
    Start["get_bytes(start, size)"]
    CheckLayer{"proc_layer_name<br/>exists?"}
    CreateLayer["Create process layer<br/>add_process_layer()"]
    ReadMemory["Read from process layer<br/>proc_layer.read()"]
    HandleException["Handle PagedInvalidAddressException<br/>Return null bytes"]
    ReturnData["Return memory data"]
    
    Start --> CheckLayer
    CheckLayer -->|No| CreateLayer
    CheckLayer -->|Yes| ReadMemory
    CreateLayer --> ReadMemory
    ReadMemory --> HandleException
    ReadMemory --> ReturnData
    HandleException --> ReturnData
```

Sources: [pe_tree/volatility.py:73-92](), [pe_tree/volatility.py:94-110](), [pe_tree/volatility.py:112-158]()

### Process Selection Dialog

The `SelectProcess` class provides a dialog for selecting processes and modules from memory dumps:

```mermaid
graph TB
    subgraph "Process Selection Components"
        SelectProc["SelectProcess<br/>Dialog"]
        MakeItem["make_process_item()<br/>Create process items"]
        PopulateProc["populate_processes()<br/>List all processes"]
        InvokeMethod["invoke()<br/>Display dialog"]
    end
    
    subgraph "Process Data"
        ProcData["Process Information<br/>PID, PPID, Create Time"]
        ModuleData["Module Information<br/>DLL Base, Export Table"]
        MemoryData["Memory Information<br/>Image Base, Threads"]
    end
    
    subgraph "Selection Actions"
        CheckItems["Check selected items"]
        DumpSelected["Dump selected modules"]
        MapPE["Map PE files to tree"]
    end
    
    SelectProc --> MakeItem
    SelectProc --> PopulateProc
    SelectProc --> InvokeMethod
    
    MakeItem --> ProcData
    MakeItem --> ModuleData
    PopulateProc --> MemoryData
    
    InvokeMethod --> CheckItems
    CheckItems --> DumpSelected
    DumpSelected --> MapPE
```

Sources: [pe_tree/volatility.py:197-200](), [pe_tree/volatility.py:202-214](), [pe_tree/volatility.py:216-316]()

## Rekall Integration

The Rekall integration provides similar memory forensics capabilities through the `RekallRuntime` class and specialized components.

### RekallRuntime Class

The `RekallRuntime` class implements Rekall-specific memory analysis functionality:

```mermaid
graph TB
    subgraph "RekallRuntime Methods"
        ReadPE["read_pe()<br/>Extract PE using pedump"]
        GetBytes["get_bytes()<br/>Read memory bytes"]
        IsWritable["is_writable()<br/>Check VAD protections"]
        ResolveAddr["resolve_address()<br/>Symbol resolution"]
    end
    
    subgraph "Rekall Framework"
        Session["rekall.session"]
        CC["session.plugins.cc()<br/>Context Controller"]
        PEDump["session.plugins.pedump()<br/>PE Extractor"]
        AddressResolver["session.address_resolver"]
    end
    
    subgraph "Memory Analysis"
        VADTraversal["VAD Traversal<br/>task.RealVadRoot.traverse()"]
        ProcessSwitch["Process Context Switching<br/>SwitchProcessContext()"]
        SymbolLookup["Symbol Resolution<br/>format_address()"]
    end
    
    ReadPE --> PEDump
    GetBytes --> CC
    IsWritable --> VADTraversal
    ResolveAddr --> AddressResolver
    
    CC --> Session
    PEDump --> Session
    AddressResolver --> Session
    
    VADTraversal --> ProcessSwitch
    SymbolLookup --> AddressResolver
```

Sources: [pe_tree_rekall.py:38-48](), [pe_tree_rekall.py:49-58](), [pe_tree_rekall.py:60-69](), [pe_tree_rekall.py:90-111]()

### Lazy Loading Architecture

The Rekall integration implements a sophisticated lazy loading system for process modules using the `ExpandableStandardItemModel`:

```mermaid
graph TB
    subgraph "Lazy Loading Components"
        ExpandableModel["ExpandableStandardItemModel<br/>Custom Qt Model"]
        HasChildren["hasChildren()<br/>Check expandable state"]
        ExpandableRole["ExpandableRole<br/>Custom Qt Role"]
    end
    
    subgraph "Process Hierarchy"
        PopulateProc["populate_processes()<br/>Load root processes"]
        PopulateModules["populate_modules()<br/>Load on expand"]
        PopulateDrivers["populate_drivers()<br/>System process"]
        PopulateDLLs["populate_dlls()<br/>Process modules"]
    end
    
    subgraph "Module Types"
        SystemProc["System Process<br/>PID 4"]
        UserProc["User Processes<br/>PID != 4"]
        KernelDrivers["Kernel Drivers<br/>session.plugins.modules()"]
        ProcessDLLs["Process DLLs<br/>session.plugins.ldrmodules()"]
    end
    
    ExpandableModel --> HasChildren
    HasChildren --> ExpandableRole
    
    PopulateProc --> PopulateModules
    PopulateModules --> PopulateDrivers
    PopulateModules --> PopulateDLLs
    
    PopulateDrivers --> SystemProc
    PopulateDrivers --> KernelDrivers
    PopulateDLLs --> UserProc
    PopulateDLLs --> ProcessDLLs
```

Sources: [pe_tree_rekall.py:113-131](), [pe_tree_rekall.py:254-277](), [pe_tree_rekall.py:173-218](), [pe_tree_rekall.py:219-253]()

## Memory Analysis Capabilities

Both integrations provide comprehensive memory analysis capabilities through their respective runtime implementations:

### Memory Reading Operations

| Framework | Memory Reading | PE Extraction | Address Resolution |
|-----------|----------------|---------------|-------------------|
| Volatility3 | Process layer reading with padding | Inherited from base | Export symbol table building |
| Rekall | Address space reading | Rekall pedump plugin | Rekall address resolver |

### Process and Module Enumeration

```mermaid
flowchart TD
    subgraph "Memory Analysis Flow"
        MemDump["Memory Dump<br/>Input File"]
        LoadFramework["Load Framework<br/>Volatility3/Rekall"]
        EnumProc["Enumerate Processes<br/>pslist plugins"]
        EnumMods["Enumerate Modules<br/>modules/ldrmodules"]
        SelectItems["Select Items<br/>Process/Module Dialog"]
        ExtractPE["Extract PE Files<br/>Memory to PE Tree"]
    end
    
    MemDump --> LoadFramework
    LoadFramework --> EnumProc
    EnumProc --> EnumMods
    EnumMods --> SelectItems
    SelectItems --> ExtractPE
```

Sources: [pe_tree/volatility.py:185-195](), [pe_tree_rekall.py:139-172]()

### Address Space Management

Both frameworks handle address space management differently:

- **Volatility3**: Uses layered address spaces with automatic process layer creation
- **Rekall**: Uses address space objects with manual process context switching

The memory forensics integrations provide PE Tree with powerful capabilities for analyzing PE files within memory dumps, supporting both live memory analysis and forensic investigation workflows.

Sources: [pe_tree/volatility.py:76-82](), [pe_tree_rekall.py:63-69]()

---

# Page: Minidump Analysis

# Minidump Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/minidump.py](pe_tree/minidump.py)

</details>



## Purpose and Scope

The Minidump Analysis system enables PE Tree to analyze Windows crash dump files (.dmp), extracting and examining PE modules from memory snapshots. This component provides specialized runtime capabilities for parsing minidump files, reading memory segments, resolving symbols, and presenting a module selection interface for analysis.

For memory forensics analysis of full memory dumps using Volatility or Rekall frameworks, see [Memory Forensics Tools](#5.3).

## Core Architecture

The minidump analysis system is built around the `MinidumpRuntime` class which extends the base PE Tree runtime to provide minidump-specific functionality.

### Minidump Analysis Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        MainApp["main()"]
        Window["PETreeWindow"]
        SelectDialog["SelectProcess"]
    end
    
    subgraph "Runtime Layer"
        MinidumpRuntime["MinidumpRuntime"]
        BaseRuntime["pe_tree.runtime.Runtime"]
    end
    
    subgraph "Minidump Processing"
        MinidumpFile["MinidumpFile"]
        Reader["mf.get_reader()"]
        MemoryInfo["mf.memory_info"]
        Modules["mf.modules"]
    end
    
    subgraph "Symbol Resolution"
        ExportsTable["exports{}"]
        SymbolBuilder["_build_export_symbol_table()"]
        AddressResolver["resolve_address()"]
    end
    
    subgraph "Memory Access"
        GetBytes["get_bytes()"]
        IsWritable["is_writable()"]
        BufferedReader["reader.get_buffered_reader()"]
    end
    
    MainApp --> Window
    Window --> MinidumpRuntime
    Window --> SelectDialog
    MinidumpRuntime --> BaseRuntime
    MinidumpRuntime --> MinidumpFile
    MinidumpFile --> Reader
    MinidumpFile --> MemoryInfo
    MinidumpFile --> Modules
    MinidumpRuntime --> ExportsTable
    MinidumpRuntime --> GetBytes
    MinidumpRuntime --> IsWritable
    GetBytes --> BufferedReader
    IsWritable --> MemoryInfo
    SymbolBuilder --> ExportsTable
    AddressResolver --> ExportsTable
    SelectDialog --> Modules
```

Sources: [pe_tree/minidump.py:1-239]()

## Runtime Implementation

The `MinidumpRuntime` class provides the core functionality for minidump analysis by implementing the runtime interface required by PE Tree.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `MinidumpRuntime` | Main runtime class | Inherits from `pe_tree.runtime.Runtime` |
| `mf` | Minidump file parser | Uses `MinidumpFile.parse()` |
| `reader` | Memory segment reader | Obtained from `mf.get_reader()` |
| `exports` | Symbol table cache | Dictionary mapping addresses to module/symbol names |

The runtime initialization process loads the minidump file and creates necessary data structures:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Runtime as "MinidumpRuntime"
    participant MDF as "MinidumpFile"
    participant Reader as "Memory Reader"
    
    App->>Runtime: __init__(widget, args)
    Runtime->>Runtime: Load config from pe_tree_minidump.ini
    Runtime->>MDF: MinidumpFile.parse(filename)
    MDF-->>Runtime: Parsed minidump object
    Runtime->>Reader: mf.get_reader()
    Reader-->>Runtime: Memory reader instance
    Runtime->>Runtime: Initialize empty exports table
```

Sources: [pe_tree/minidump.py:45-62]()

## Memory Access System

The minidump runtime provides specialized memory access methods to read data from the crash dump's memory segments.

### Memory Reading Process

The `get_bytes` method implements segmented memory reading to handle fragmented memory regions:

```mermaid
flowchart TD
    Start["get_bytes(start, size)"]
    InitVars["Initialize offset=0, ret=b''"]
    CheckSize{"size > 0?"}
    CreateReader["Create buffered reader"]
    MoveToPos["Move to start + offset"]
    CalcRemaining["Calculate remaining bytes in segment"]
    CheckRemaining{"remaining > 0?"}
    CheckSufficient{"remaining >= size?"}
    ReadAll["Read remaining size, break"]
    ReadSegment["Read remaining bytes"]
    UpdateVars["Update offset and size"]
    ReturnData["Return accumulated data"]
    
    Start --> InitVars
    InitVars --> CheckSize
    CheckSize -->|Yes| CreateReader
    CheckSize -->|No| ReturnData
    CreateReader --> MoveToPos
    MoveToPos --> CalcRemaining
    CalcRemaining --> CheckRemaining
    CheckRemaining -->|No| ReturnData
    CheckRemaining -->|Yes| CheckSufficient
    CheckSufficient -->|Yes| ReadAll
    CheckSufficient -->|No| ReadSegment
    ReadAll --> ReturnData
    ReadSegment --> UpdateVars
    UpdateVars --> CheckSize
```

### Memory Protection Analysis

The `is_writable` method determines if a memory address has write permissions by examining the minidump's memory information:

| Protection Type | Constant | Writable |
|----------------|----------|----------|
| Execute/Read/Write | `PAGE_EXECUTE_READWRITE` | Yes |
| Other protections | Various | No |

Sources: [pe_tree/minidump.py:64-110]()

## Symbol Resolution System

The minidump runtime builds a comprehensive symbol table by parsing export tables from all PE modules found in the crash dump.

### Export Symbol Table Construction

```mermaid
graph TD
    subgraph "Symbol Table Building"
        BuildStart["_build_export_symbol_table()"]
        CheckCache{"exports table empty?"}
        IterateModules["Iterate mf.modules.modules"]
        CheckMZ["Verify MZ header at baseaddress"]
        ReadPE["Read PE from memory using read_pe()"]
        ParsePE["Parse with pefile.PE()"]
        CheckExports{"Has DIRECTORY_ENTRY_EXPORT?"}
        ProcessExports["Process export symbols"]
        StoreSymbol["Store in exports[address] = [module, symbol]"]
    end
    
    BuildStart --> CheckCache
    CheckCache -->|Yes| IterateModules
    CheckCache -->|No| Return["Return (cached)"]
    IterateModules --> CheckMZ
    CheckMZ -->|Valid| ReadPE
    CheckMZ -->|Invalid| IterateModules
    ReadPE --> ParsePE
    ParsePE --> CheckExports
    CheckExports -->|Yes| ProcessExports
    CheckExports -->|No| IterateModules
    ProcessExports --> StoreSymbol
    StoreSymbol --> IterateModules
```

The symbol resolution process maps memory addresses to meaningful module and function names:

- **Address Calculation**: `module.baseaddress + export_address`
- **Symbol Storage**: `[module_basename, export_name]`
- **Caching**: Results cached in `self.exports` dictionary

Sources: [pe_tree/minidump.py:112-155]()

## Module Selection Interface

The `SelectProcess` class provides a GUI for selecting modules from the minidump for analysis.

### Module Selection Dialog

```mermaid
graph TB
    subgraph "SelectProcess Dialog"
        Dialog["SelectProcess"]
        ModulePicker["pe_tree.dialogs.ModulePicker"]
        TreeView["QTreeView with modules"]
        PopulateMethod["populate_processes()"]
    end
    
    subgraph "Architecture Detection"
        SysInfo["runtime.reader.sysinfo"]
        ArchCheck{"ProcessorArchitecture == AMD64?"}
        Set64Bit["ptr_mask=0xffffffffffffffff, ptr_width=16"]
        Set32Bit["ptr_mask=0xffffffff, ptr_width=8"]
    end
    
    subgraph "Module Processing"
        IterateModules["Iterate runtime.mf.modules.modules"]
        CreateItem["Create QStandardItem for module"]
        SetData["Set UserRole data: filename, module, image_base"]
        AddToTree["Add to tree view"]
    end
    
    Dialog --> ModulePicker
    Dialog --> PopulateMethod
    PopulateMethod --> SysInfo
    SysInfo --> ArchCheck
    ArchCheck -->|Yes| Set64Bit
    ArchCheck -->|No| Set32Bit
    PopulateMethod --> IterateModules
    IterateModules --> CreateItem
    CreateItem --> SetData
    SetData --> AddToTree
    AddToTree --> TreeView
```

### Module Data Structure

Each module item in the selection dialog contains:

| Field | Description | Source |
|-------|-------------|--------|
| `filename` | Display name with base address | `module.name + image_base` |
| `module` | Raw module object | `module` from minidump |
| `image_base` | Module base address | `module.baseaddress` |

Sources: [pe_tree/minidump.py:157-210]()

## Integration Points

The minidump analysis system integrates with several PE Tree components:

### PE Tree Framework Integration

| Component | Integration Point | Purpose |
|-----------|------------------|---------|
| `pe_tree.window.PETreeWindow` | Main application window | Provides UI framework |
| `pe_tree.runtime.Runtime` | Base runtime class | Inherited by `MinidumpRuntime` |
| `pe_tree.form` | PE analysis form | Displays parsed PE structures |
| `pe_tree.dialogs.ModulePicker` | Module selection base | Extended by `SelectProcess` |

### Application Entry Point

The main function creates the complete minidump analysis application:

1. **Argument Parsing**: Accepts `.dmp` file path
2. **Application Creation**: Initializes Qt application with `MinidumpRuntime`
3. **Menu Extension**: Adds "Process" menu item for module selection
4. **Dialog Invocation**: Automatically shows module selection dialog

Sources: [pe_tree/minidump.py:212-238]()

## Dependencies and Requirements

The minidump analysis system requires the following external dependencies:

- **minidump library**: For parsing Windows minidump files
- **pefile**: For PE file parsing and analysis
- **PyQt5**: For GUI components and dialogs

The system gracefully handles missing dependencies by displaying installation instructions when the minidump library is not available.

Sources: [pe_tree/minidump.py:31-37]()

---

# Page: Deployment and Installation

# Deployment and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/__main__.py](pe_tree/__main__.py)
- [setup.py](setup.py)

</details>



This document covers PE Tree's installation system, packaging configuration, and application entry points. It details the dual-mode installation process that supports both standalone application deployment and IDAPython plugin integration, along with the various command-line entry points for different analysis modes.

For information about runtime abstraction and environment-specific integrations, see [Runtime System](#4). For details about external tool integrations, see [External Tool Integrations](#5).

## Installation Architecture

PE Tree uses a flexible installation system that automatically configures itself based on installation parameters. The system supports two primary deployment modes with different dependency requirements and entry points.

### Installation Mode Decision Flow

```mermaid
flowchart TD
    Start["`setup.py execution`"] --> CheckArg{"`--ida argument present?`"}
    
    CheckArg -->|No| StandaloneMode["`Standalone Mode`"]
    CheckArg -->|Yes| IDAMode["`IDA Plugin Mode`"]
    
    StandaloneMode --> StandaloneDeps["`Install PyQt5 + Capstone`"]
    StandaloneMode --> CreateEntryPoints["`Create console_scripts`"]
    
    IDAMode --> IDADeps["`Skip GUI dependencies`"]
    IDAMode --> SkipEntryPoints["`No entry points`"]
    IDAMode --> SearchIDA["`Search for IDA installations`"]
    
    StandaloneDeps --> InstallComplete["`Installation Complete`"]
    CreateEntryPoints --> InstallComplete
    
    IDADeps --> PostInstall["`Post-install IDA search`"]
    SkipEntryPoints --> PostInstall
    SearchIDA --> PostInstall
    PostInstall --> InstallComplete
```

**Installation Mode Detection**

Sources: [setup.py:40-56]()

## Installation Modes

### Standalone Application Mode

The default installation mode creates a full-featured desktop application with GUI dependencies and multiple command-line entry points.

**Entry Points Created:**

| Entry Point | Target Module | Purpose |
|-------------|---------------|---------|
| `pe-tree` | `pe_tree.__main__:main` | Main standalone application |
| `pe-tree-vol` | `pe_tree.volatility:main` | Volatility3 integration |
| `pe-tree-ghidra` | `pe_tree.ghidra:main` | Ghidra integration |
| `pe-tree-carve` | `pe_tree.carve:main` | PE file carving tool |
| `pe-tree-minidump` | `pe_tree.minidump:main` | Minidump analysis tool |

**Additional Dependencies:**
- `pyqt5` - GUI framework
- `capstone` - Disassembly engine

Sources: [setup.py:48-56]()

### IDA Plugin Mode

When installed with the `--ida` flag, PE Tree configures itself as an IDAPython plugin without GUI dependencies or entry points.

**Installation Command:**
```bash
pip install pe-tree --ida
```

The system automatically searches for IDA Pro installations and provides installation instructions for the plugin file.

Sources: [setup.py:40-46](), [setup.py:61-86]()

## Dependencies and Requirements

### Base Requirements

PE Tree shares common dependencies across all installation modes, loaded from `requirements.txt`.

**Python Version Conditional Dependencies:**
- Python 3.0+ only:
  - `filetype` - File type detection
  - `minidump` - Minidump file parsing

### Dependency Resolution Flow

```mermaid
flowchart TD
    LoadBase["`Load requirements.txt`"] --> CheckPython{"`Python >= 3.0?`"}
    
    CheckPython -->|Yes| AddPy3Deps["`Add filetype, minidump`"]
    CheckPython -->|No| SkipPy3Deps["`Skip Python 3 deps`"]
    
    AddPy3Deps --> CheckMode{"`Installation Mode?`"}
    SkipPy3Deps --> CheckMode
    
    CheckMode -->|Standalone| AddGUIDeps["`Add pyqt5, capstone`"]
    CheckMode -->|IDA Plugin| SkipGUIDeps["`Skip GUI deps`"]
    
    AddGUIDeps --> FinalDeps["`Final Dependency List`"]
    SkipGUIDeps --> FinalDeps
```

**Dependency Management**

Sources: [setup.py:31-56]()

## Installation Process

### Custom Install Commands

PE Tree extends the standard setuptools install commands with custom post-installation logic.

```mermaid
graph TD
    subgraph "Install Command Classes"
        InstallCommand["`InstallCommand`<br/>setup.py:88-92"]
        DevelopCommand["`DevelopCommand`<br/>setup.py:94-98"]
    end
    
    subgraph "Post-Install Logic"
        PostSetup["`do_post_setup()`<br/>setup.py:84-86"]
        FindIDA["`find_ida()`<br/>setup.py:61-82"]
    end
    
    InstallCommand --> PostSetup
    DevelopCommand --> PostSetup
    PostSetup --> FindIDA
    
    FindIDA --> SearchPaths["`Search IDA paths:`<br/>/opt/ida-7.*/plugins<br/>~/.idapro/plugins<br/>%ProgramFiles%\\IDA*\\plugins"]
```

**IDA Installation Search**

The `find_ida()` function searches common IDA Pro installation paths:
- Linux: `/opt/ida-7.{0-9}/plugins`
- User directory: `~/.idapro/plugins`  
- Windows: `%ProgramFiles%\\IDA Pro 7.{0-9}\\plugins`

Sources: [setup.py:88-98](), [setup.py:61-86]()

## Application Entry Points

### Primary Application Entry Point

The main `pe-tree` command launches the standalone GUI application through the `ApplicationRuntime` class.

```mermaid
graph LR
    CLI["`pe-tree command`"] --> MainFunc["`pe_tree.__main__:main`"]
    MainFunc --> ArgParser["`ArgumentParser`<br/>pe_tree/__main__.py:52-54"]
    ArgParser --> QtApp["`QtWidgets.QApplication`<br/>pe_tree/__main__.py:57"]
    QtApp --> Window["`pe_tree.window.PETreeWindow`<br/>pe_tree/__main__.py:58"]
    Window --> AppRuntime["`ApplicationRuntime`<br/>pe_tree/__main__.py:39-47"]
```

**ApplicationRuntime Class**

The `ApplicationRuntime` class extends the base runtime system for standalone operation:
- Inherits from `pe_tree.runtime.Runtime`
- Manages configuration file at `{temp_dir}/pe_tree.ini`
- Handles command-line argument processing

Sources: [pe_tree/__main__.py:39-47](), [pe_tree/__main__.py:49-62]()

### Specialized Entry Points

Each specialized entry point targets specific integration scenarios:

| Entry Point | Module Path | Runtime Environment |
|-------------|-------------|-------------------|
| `pe-tree-vol` | `pe_tree.volatility` | Volatility3 framework |
| `pe-tree-ghidra` | `pe_tree.ghidra` | Ghidra via ghidra_bridge |
| `pe-tree-carve` | `pe_tree.carve` | File system scanning |
| `pe-tree-minidump` | `pe_tree.minidump` | Windows crash dumps |

These entry points provide specialized `main()` functions that create appropriate runtime environments for their specific use cases.

Sources: [setup.py:49-53]()

## Package Configuration

### Setup Metadata

PE Tree's package configuration includes comprehensive metadata for PyPI distribution:

**Package Information:**
- Name: `pe-tree`
- Version: Loaded from `pe_tree.info.__version__`
- License: Apache 2.0
- Python compatibility: >= 2.7

**Keywords and Classifiers:**
- Target audiences: Developers, Security Researchers
- Operating systems: Windows, macOS, Linux
- Development status: Beta
- Topics: Security, Utilities, Malware Analysis

Sources: [setup.py:100-146]()

### Package Structure

```mermaid
graph TD
    subgraph "Package Components"
        MainPackage["`pe_tree package`<br/>setup.py:107"]
        PyModules["`pe_tree py_modules`<br/>setup.py:108"]
        IncludeData["`include_package_data`<br/>setup.py:145"]
    end
    
    subgraph "Metadata Sources"
        InfoModule["`pe_tree.info module`<br/>setup.py:101-106"]
        README["`README.md`<br/>setup.py:58-59"]
        Requirements["`requirements.txt`<br/>setup.py:32-33"]
    end
    
    InfoModule --> MainPackage
    README --> MainPackage
    Requirements --> MainPackage
```

**Package Data Inclusion**

The `include_package_data=True` setting ensures all package data files are included in the distribution, supporting the various resource files needed by PE Tree's GUI and analysis components.

Sources: [setup.py:100-146](), [setup.py:57-59]()

---

# Page: Installation and Packaging

# Installation and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)

</details>



This document covers PE Tree's installation system and packaging configuration, which enables flexible deployment across multiple environments and host platforms. The system supports both standalone application installation and IDAPython plugin installation through a unified setup script.

For information about the various application entry points created by the installation system, see [Application Entry Points](#6.2). For details about the runtime abstraction that enables multi-platform deployment, see [Runtime Abstraction Layer](#4.1).

## Installation Architecture

PE Tree uses a sophisticated dual-mode installation system that can deploy the application as either a standalone GUI application or as an IDAPython plugin, depending on installation parameters.

### Installation Mode Detection

```mermaid
flowchart TD
    Start["setup.py execution"]
    Check{"--ida flag present?"}
    IDAMode["INSTALL_FOR_IDA = True"]
    StandaloneMode["INSTALL_FOR_IDA = False"]
    IDAConfig["Configure IDAPython plugin"]
    StandaloneConfig["Configure standalone application"]
    IDADeps["No GUI dependencies"]
    StandaloneDeps["Add PyQt5, Capstone dependencies"]
    IDAEntry["entry_points = {}"]
    StandaloneEntry["Configure console_scripts"]
    
    Start --> Check
    Check -->|Yes| IDAMode
    Check -->|No| StandaloneMode
    IDAMode --> IDAConfig
    StandaloneMode --> StandaloneConfig
    IDAConfig --> IDADeps
    StandaloneConfig --> StandaloneDeps
    IDADeps --> IDAEntry
    StandaloneDeps --> StandaloneEntry
```

Sources: [setup.py:38-56]()

The installation system detects the target deployment mode by checking for the `--ida` command line flag. The `INSTALL_FOR_IDA` variable controls the entire configuration flow, determining dependency requirements and entry point configuration.

## Entry Points Configuration

The setup script creates different console script entry points based on the installation mode, enabling multiple PE Tree applications from a single installation.

### Standalone Application Entry Points

```mermaid
flowchart LR
    subgraph "Console Scripts"
        PETree["pe-tree"]
        PETreeVol["pe-tree-vol"]
        PETreeGhidra["pe-tree-ghidra"]
        PETreeCarve["pe-tree-carve"]
        PETreeMinidump["pe-tree-minidump"]
    end
    
    subgraph "Module Entry Points"
        MainModule["pe_tree.__main__:main"]
        VolModule["pe_tree.volatility:main"]
        GhidraModule["pe_tree.ghidra:main"]
        CarveModule["pe_tree.carve:main"]
        MinidumpModule["pe_tree.minidump:main"]
    end
    
    PETree --> MainModule
    PETreeVol --> VolModule
    PETreeGhidra --> GhidraModule
    PETreeCarve --> CarveModule
    PETreeMinidump --> MinidumpModule
```

Sources: [setup.py:49-53]()

| Entry Point | Target Module | Purpose |
|-------------|---------------|---------|
| `pe-tree` | `pe_tree.__main__:main` | Main standalone application |
| `pe-tree-vol` | `pe_tree.volatility:main` | Volatility3 integration |
| `pe-tree-ghidra` | `pe_tree.ghidra:main` | Ghidra integration |
| `pe-tree-carve` | `pe_tree.carve:main` | PE file carving utility |
| `pe-tree-minidump` | `pe_tree.minidump:main` | Minidump analysis tool |

## Dependency Management

The installation system manages dependencies differently based on the target deployment mode and Python version, ensuring compatibility across various environments.

### Dependency Resolution Flow

```mermaid
flowchart TD
    Start["Load requirements.txt"]
    Python3Check{"Python >= 3.0?"}
    AddPy3Deps["Add filetype, minidump"]
    ModeCheck{"INSTALL_FOR_IDA?"}
    IDADeps["Use base dependencies only"]
    StandaloneDeps["Add pyqt5, capstone"]
    InstallReqs["install_requires list"]
    
    Start --> Python3Check
    Python3Check -->|Yes| AddPy3Deps
    Python3Check -->|No| ModeCheck
    AddPy3Deps --> ModeCheck
    ModeCheck -->|Yes| IDADeps
    ModeCheck -->|No| StandaloneDeps
    IDADeps --> InstallReqs
    StandaloneDeps --> InstallReqs
```

Sources: [setup.py:32-55]()

### Dependency Categories

| Category | Dependencies | Condition |
|----------|-------------|-----------|
| Base | From `requirements.txt` | All installations |
| Python 3+ | `filetype`, `minidump` | Python >= 3.0 |
| Standalone | `pyqt5`, `capstone` | Non-IDA installations |
| IDA Plugin | None additional | IDA installations |

## Custom Installation Commands

PE Tree extends the standard setuptools installation process with custom command classes that perform post-installation tasks, particularly for IDA Pro plugin installations.

### Custom Command Class Structure

```mermaid
classDiagram
    class install {
        +run()
    }
    class develop {
        +run()
    }
    class InstallCommand {
        +run()
    }
    class DevelopCommand {
        +run()
    }
    
    install <|-- InstallCommand
    develop <|-- DevelopCommand
    
    InstallCommand --> do_post_setup
    DevelopCommand --> do_post_setup
    do_post_setup --> find_ida
```

Sources: [setup.py:88-98]()

Both `InstallCommand` and `DevelopCommand` classes extend their respective setuptools base classes to call `do_post_setup()` after the standard installation process completes. This function triggers the IDA Pro installation detection system.

## IDA Pro Plugin Installation Detection

The system includes sophisticated logic to detect IDA Pro installations and provide installation guidance for the IDAPython plugin component.

### IDA Installation Search Algorithm

```mermaid
flowchart TD
    FindIDA["find_ida()"]
    CheckFlag{"INSTALL_FOR_IDA?"}
    DefineSearchPaths["Define search paths array"]
    IteratePaths["Iterate through paths"]
    HasPlaceholder{"Path contains '{}'?"}
    ExpandVersions["Expand for versions 0-9"]
    CheckSinglePath["Check single path"]
    PathExists{"Path exists?"}
    AddToFound["Add to found list"]
    NextPath["Next path"]
    PrintPaths["Print installation instructions"]
    
    FindIDA --> CheckFlag
    CheckFlag -->|Yes| DefineSearchPaths
    CheckFlag -->|No| FindIDA
    DefineSearchPaths --> IteratePaths
    IteratePaths --> HasPlaceholder
    HasPlaceholder -->|Yes| ExpandVersions
    HasPlaceholder -->|No| CheckSinglePath
    ExpandVersions --> PathExists
    CheckSinglePath --> PathExists
    PathExists -->|Yes| AddToFound
    PathExists -->|No| NextPath
    AddToFound --> NextPath
    NextPath --> IteratePaths
    IteratePaths -->|Complete| PrintPaths
```

Sources: [setup.py:61-86]()

### IDA Pro Search Paths

The system searches for IDA Pro installations in standard locations across different operating systems:

| Path Pattern | Platform | Version Range |
|-------------|----------|---------------|
| `/opt/ida-7.{}/plugins` | Linux | IDA 7.0-7.9 |
| `~/.idapro/plugins` | Linux/macOS | User directory |
| `%ProgramFiles%\\IDA Pro 7.{}\\plugins` | Windows | IDA 7.0-7.9 |

Sources: [setup.py:64-66]()

## Package Metadata Configuration

The setup script configures comprehensive package metadata for distribution through Python package repositories.

### Package Configuration Structure

```mermaid
graph TD
    subgraph "Core Metadata"
        Name["name: pe-tree"]
        Version["version: pe_tree.info.__version__"]
        Description["description: PE file tree view"]
        License["license: pe_tree.info.__license__"]
    end
    
    subgraph "Distribution Settings"
        Packages["packages: ['pe_tree']"]
        Modules["py_modules: ['pe_tree']"]
        Requirements["install_requires: dynamic"]
        EntryPoints["entry_points: dynamic"]
    end
    
    subgraph "Compatibility"
        PythonReq["python_requires: >=2.7"]
        Classifiers["classifiers: environment/platform"]
        Keywords["keywords: malware analysis"]
    end
    
    Name --> Packages
    Version --> Requirements
    Description --> EntryPoints
    License --> PythonReq
    Packages --> Classifiers
    Requirements --> Keywords
```

Sources: [setup.py:100-146]()

The package configuration supports broad compatibility with Python 2.7+ and multiple operating systems, reflecting PE Tree's cross-platform design goals. The dynamic configuration of `install_requires` and `entry_points` based on installation mode enables the dual-deployment architecture.

---

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/pe_tree_ghidra.png](doc/images/pe_tree_ghidra.png)
- [doc/images/pe_tree_minidump.png](doc/images/pe_tree_minidump.png)
- [doc/images/pe_tree_volatility.png](doc/images/pe_tree_volatility.png)
- [pe_tree/__main__.py](pe_tree/__main__.py)
- [pe_tree/carve.py](pe_tree/carve.py)

</details>



This document covers the main application launch points and command-line interfaces for various PE Tree modes. It focuses on the standalone application entry points and command-line interfaces that users interact with directly. For information about plugin integrations with external tools, see [External Tool Integrations](#5).

## Standalone Application Entry Points

PE Tree provides multiple standalone entry points for different use cases, each implemented as Python modules with their own `main()` functions and command-line interfaces.

### Primary Application Entry Point

The main PE Tree application entry point is implemented in [pe_tree/__main__.py:49-62](). This provides the standard GUI application for analyzing PE files, directories, and archives.

The `main()` function accepts file paths, folder paths, or ZIP archives as command-line arguments:

```python
parser.add_argument("filenames", nargs="*", help="Path(s) to file/folder/zip")
```

The entry point creates an `ApplicationRuntime` instance and launches the main PE Tree window:

```mermaid
graph TB
    CLI["Command Line Interface"] --> main["main()"]
    main --> parser["ArgumentParser"]
    main --> app["QtWidgets.QApplication"]
    main --> runtime["ApplicationRuntime"]
    main --> window["PETreeWindow"]
    
    parser --> args["Parsed Arguments"]
    args --> runtime
    args --> window
    
    runtime --> config["pe_tree.ini"]
    runtime --> baseruntime["pe_tree.runtime.Runtime"]
    
    window --> app_exec["application.exec_()"]
```

**Entry Point Flow for Standalone Application**

Sources: [pe_tree/__main__.py:49-62]()

### PE Carving Entry Point

PE Tree includes a specialized carving application for extracting PE files from binary data, implemented in [pe_tree/carve.py:52-77](). This entry point scans input files for PE signatures and creates separate PE Tree windows for each discovered executable.

The carving application uses a different runtime class `CarveRuntime` and implements automatic PE discovery:

```mermaid
graph TB
    carve_cli["pe-tree-carve CLI"] --> carve_main["carve.main()"]
    carve_main --> carve_parser["ArgumentParser FileType('rb')"]
    carve_main --> carve_app["QtWidgets.QApplication"]
    carve_main --> carve_runtime["CarveRuntime"]
    carve_main --> carve_window["PETreeWindow"]
    
    carve_runtime --> data["self.data = args.filename.read()"]
    carve_runtime --> get_bytes["get_bytes() method"]
    
    carve_main --> regex["re.compile(b'MZ').finditer()"]
    regex --> map_pe["window.pe_tree_form.map_pe()"]
    
    map_pe --> pe_windows["Multiple PE Windows"]
```

**PE Carving Application Flow**

Sources: [pe_tree/carve.py:52-77](), [pe_tree/carve.py:32-50]()

## Runtime Class Architecture

Both entry points utilize runtime classes that inherit from the base `pe_tree.runtime.Runtime` class, providing environment-specific functionality while maintaining a consistent interface.

```mermaid
classDiagram
    class Runtime {
        +get_temp_dir()
        +get_bytes(start, size)
        +__init__(widget, args)
    }
    
    class ApplicationRuntime {
        +config_file: str
        +pe_tree_form: object
        +__init__(widget, args)
    }
    
    class CarveRuntime {
        +config_file: str
        +data: bytes
        +get_bytes(start, size)
        +__init__(widget, args)
    }
    
    Runtime <|-- ApplicationRuntime
    Runtime <|-- CarveRuntime
    
    ApplicationRuntime --> "pe_tree.ini"
    CarveRuntime --> "pe_tree_carve.ini"
```

**Runtime Class Hierarchy**

Sources: [pe_tree/__main__.py:39-47](), [pe_tree/carve.py:32-50]()

## Command Line Interface Specifications

### Standard Application Interface

The main application accepts multiple file paths and provides basic PE analysis functionality:

| Argument | Type | Description |
|----------|------|-------------|
| `filenames` | `nargs="*"` | Path(s) to file/folder/zip archives |

Example usage:
```bash
pe-tree sample.exe
pe-tree /path/to/malware/samples/
pe-tree archive.zip suspicious.dll
```

### Carving Application Interface

The carving application accepts a single binary file for PE extraction:

| Argument | Type | Description |
|----------|------|-------------|
| `filename` | `FileType("rb")` | Path to file to carve for PE signatures |

Example usage:
```bash
pe-tree-carve memory_dump.bin
pe-tree-carve disk_image.img
```

Sources: [pe_tree/__main__.py:52-54](), [pe_tree/carve.py:55-57]()

## Application Initialization Sequence

The initialization process follows a consistent pattern across both entry points, establishing the Qt application environment and PE Tree-specific runtime:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant ArgumentParser
    participant QApplication
    participant Runtime
    participant PETreeWindow
    participant QtEventLoop
    
    User->>CLI: Execute pe-tree command
    CLI->>ArgumentParser: Parse command arguments
    ArgumentParser->>CLI: Return parsed args
    CLI->>QApplication: Create Qt application
    CLI->>Runtime: Initialize runtime with args
    Runtime->>Runtime: Load configuration file
    CLI->>PETreeWindow: Create main window
    PETreeWindow->>Runtime: Connect to runtime
    CLI->>QtEventLoop: Start application.exec_()
    QtEventLoop->>User: Display GUI
```

**Application Initialization Sequence**

The carving application extends this sequence with additional PE discovery logic executed after window creation but before entering the Qt event loop.

Sources: [pe_tree/__main__.py:49-62](), [pe_tree/carve.py:52-77]()

## Configuration Management

Each entry point manages its own configuration file to maintain separate settings:

- **Standard Application**: Uses `pe_tree.ini` in the system temporary directory
- **Carving Application**: Uses `pe_tree_carve.ini` in the system temporary directory

The configuration file path is determined by calling `self.get_temp_dir()` from the base runtime class and combining it with the appropriate filename.

```mermaid
graph LR
    temp_dir["get_temp_dir()"] --> app_config["pe_tree.ini"]
    temp_dir --> carve_config["pe_tree_carve.ini"]
    
    app_config --> ApplicationRuntime
    carve_config --> CarveRuntime
```

**Configuration File Management**

Sources: [pe_tree/__main__.py:43](), [pe_tree/carve.py:36]()

---

# Page: Supporting Components

# Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/dialogs.py](pe_tree/dialogs.py)
- [pe_tree/scandir.py](pe_tree/scandir.py)
- [pe_tree/utils.py](pe_tree/utils.py)

</details>



This document covers the supporting utility systems that enable PE Tree's core functionality. These components provide essential services including data formatting utilities, user interface dialogs, and file system operations that support the main PE analysis engine.

The supporting components are organized into three main categories: utility functions for data processing and formatting, dialog components for user interaction, and file system operations for PE file discovery. For information about the core PE analysis functionality, see [Core PE Analysis Engine](#2). For details about the main user interface framework, see [User Interface Framework](#3).

## Overview

The supporting components form a foundation layer that enables PE Tree's primary analysis capabilities. These components handle common tasks such as data formatting, user input collection, and file system traversal.

```mermaid
graph TB
    subgraph "Core PE Analysis"
        CoreEngine["PE Analysis Engine"]
        MainGUI["Main GUI Framework"]
    end
    
    subgraph "Supporting Components"
        subgraph "Utility Functions"
            Utils["pe_tree.utils"]
            HexDump["hexdump()"]
            FileSize["human_readable_filesize()"]
            IconConv["qicon_from_ico_data()"]
            
            Utils --> HexDump
            Utils --> FileSize
            Utils --> IconConv
        end
        
        subgraph "Dialog Components"
            Dialogs["pe_tree.dialogs"]
            DumpForm["DumpPEForm"]
            ModPicker["ModulePicker"]
            
            Dialogs --> DumpForm
            Dialogs --> ModPicker
        end
        
        subgraph "File System Operations"
            ScanDir["pe_tree.scandir"]
            Scanner["ScanDir"]
            ZipExtract["unpack_and_map()"]
            
            ScanDir --> Scanner
            Scanner --> ZipExtract
        end
    end
    
    CoreEngine --> Utils
    CoreEngine --> Dialogs
    CoreEngine --> ScanDir
    MainGUI --> Dialogs
    MainGUI --> Utils
```

Sources: [pe_tree/utils.py:1-244](), [pe_tree/dialogs.py:1-319](), [pe_tree/scandir.py:1-93]()

## Utility Functions

The `pe_tree.utils` module provides essential utility functions for data formatting, visualization, and conversion operations used throughout PE Tree.

### Core Utility Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `hexdump()` | Generate hexadecimal dump of binary data | `str` |
| `human_readable_filesize()` | Convert byte counts to human-readable format | `str` |
| `qicon_from_ico_data()` | Convert ICO/PNG data to Qt QIcon objects | `QIcon` |

The utility functions provide cross-platform data formatting capabilities with Python 2/3 compatibility handling:

```mermaid
flowchart TD
    subgraph "Data Input Types"
        BinaryData["Binary Data (bytes)"]
        FileSize["File Size (int)"]
        IconData["ICO/PNG Data (bytes)"]
    end
    
    subgraph "Utility Functions"
        HexDumpFunc["hexdump(buffer, base, width)"]
        FileSizeFunc["human_readable_filesize(size)"]
        IconFunc["qicon_from_ico_data(data)"]
    end
    
    subgraph "Output Formats"
        HexString["Formatted Hex Dump String"]
        ReadableSize["Human Readable Size String"]
        QtIcon["Qt QIcon Object"]
    end
    
    BinaryData --> HexDumpFunc
    FileSize --> FileSizeFunc
    IconData --> IconFunc
    
    HexDumpFunc --> HexString
    FileSizeFunc --> ReadableSize
    IconFunc --> QtIcon
```

### Hexdump Implementation

The `hexdump` function handles both Python 2 and 3 compatibility while generating formatted hexadecimal output with ASCII representation. It processes data in configurable width chunks and includes base address offset calculations.

Sources: [pe_tree/utils.py:30-61](), [pe_tree/utils.py:46-51]()

### Icon Conversion System

The `qicon_from_ico_data` function implements comprehensive ICO format parsing including:
- ICONDIR header parsing
- ICONDIRENTRY array processing  
- Multi-format bitmap support (1, 2, 4, 8, 16, 24, 32-bit)
- PNG embedded icon handling
- Color palette conversion for indexed formats

Sources: [pe_tree/utils.py:81-243](), [pe_tree/utils.py:109-114](), [pe_tree/utils.py:175-229]()

## Dialog Components

The `pe_tree.dialogs` module provides user interface dialogs for PE file dumping configuration and module selection operations.

### Dialog Architecture

```mermaid
graph TB
    subgraph "Dialog Base Classes"
        QDialog["QtWidgets.QDialog"]
    end
    
    subgraph "PE Tree Dialogs"
        DumpDialog["DumpPEForm"]
        PickerDialog["ModulePicker"]
    end
    
    subgraph "Dialog Features"
        DumpConfig["PE Dump Configuration"]
        IATRebuild["IAT Rebuilding Options"]
        ModSelection["Module Selection"]
        TreeView["Process/Module Tree View"]
    end
    
    subgraph "Integration Points"
        MainForm["pe_tree.form.PETreeForm"]
        DumpPE["pe_tree.dump_pe.DumpPEFile"]
        Runtime["pe_tree.runtime"]
    end
    
    QDialog --> DumpDialog
    QDialog --> PickerDialog
    
    DumpDialog --> DumpConfig
    DumpDialog --> IATRebuild
    PickerDialog --> ModSelection
    PickerDialog --> TreeView
    
    DumpDialog --> MainForm
    DumpDialog --> DumpPE
    DumpDialog --> Runtime
    PickerDialog --> MainForm
```

### DumpPEForm Dialog

The `DumpPEForm` class provides a comprehensive interface for configuring PE file dumping operations with the following capabilities:

| Configuration Category | Options |
|------------------------|---------|
| PE Headers | ImageBase, AddressOfEntryPoint, SizeOfOptionalHeader, Checksum recalculation |
| Import Reconstruction | Keep existing IDT/IAT, Rebuild IDT/IAT, Rebuild IDT from existing IAT |
| Output Options | Save to file, Add to PE Tree |

The dialog integrates with the PE dumping system through method calls to `pe_tree.dump_pe.DumpPEFile` and supports runtime-specific file operations.

Sources: [pe_tree/dialogs.py:29-223](), [pe_tree/dialogs.py:172-222]()

### ModulePicker Dialog

The `ModulePicker` class implements a generic tree-based selection dialog supporting hierarchical process and module selection with checkbox state management.

Sources: [pe_tree/dialogs.py:224-319](), [pe_tree/dialogs.py:276-314]()

## File System Operations

The `pe_tree.scandir` module implements directory traversal and archive extraction capabilities for PE file discovery and processing.

### ScanDir Processing Pipeline

```mermaid
flowchart TD
    subgraph "Input Sources"
        Directory["Directory Path"]
        Archive["ZIP Archive"]
        SingleFile["Single File"]
    end
    
    subgraph "ScanDir Processing"
        ScanDirClass["ScanDir (QtCore.QRunnable)"]
        DirWalk["scandir.walk()"]
        ZipExtract["unpack_and_map()"]
        FileCheck["MZ Header Check"]
    end
    
    subgraph "Password Handling"
        ConfigPwd["Runtime Config Passwords"]
        PwdIterate["Password Iteration"]
    end
    
    subgraph "PE Tree Integration"
        MapPE["pe_tree_form.map_pe()"]
        StopEvent["pe_tree_form.stop_event"]
    end
    
    Directory --> ScanDirClass
    Archive --> ScanDirClass
    SingleFile --> ScanDirClass
    
    ScanDirClass --> DirWalk
    ScanDirClass --> ZipExtract
    
    ZipExtract --> ConfigPwd
    ConfigPwd --> PwdIterate
    PwdIterate --> FileCheck
    
    DirWalk --> MapPE
    FileCheck --> MapPE
    
    StopEvent --> ScanDirClass
```

### Archive Processing

The `unpack_and_map` method handles ZIP archive extraction with password-protected archive support. It iterates through configured passwords and validates PE files by checking for MZ headers before mapping them into PE Tree.

### Threading Integration

The `ScanDir` class extends `QtCore.QRunnable` to enable background processing with stop event handling through the main form's `stop_event` mechanism.

Sources: [pe_tree/scandir.py:29-93](), [pe_tree/scandir.py:43-78](), [pe_tree/scandir.py:80-93]()

## Integration Architecture

The supporting components integrate with PE Tree's core systems through well-defined interfaces:

```mermaid
graph LR
    subgraph "Supporting Components Layer"
        Utils["pe_tree.utils"]
        Dialogs["pe_tree.dialogs"] 
        ScanDir["pe_tree.scandir"]
    end
    
    subgraph "Core PE Tree Systems"
        TreeForm["pe_tree.form.PETreeForm"]
        DumpPE["pe_tree.dump_pe"]
        Runtime["pe_tree.runtime"]
        ContextMenu["pe_tree.contextmenu"]
    end
    
    subgraph "External Dependencies"
        Qt["PyQt5 Framework"]
        ScanDirLib["scandir Library"]
        ZipFile["zipfile Module"]
    end
    
    Utils --> TreeForm
    Utils --> ContextMenu
    Dialogs --> TreeForm
    Dialogs --> DumpPE
    Dialogs --> Runtime
    ScanDir --> TreeForm
    
    Dialogs --> Qt
    Utils --> Qt
    ScanDir --> Qt
    ScanDir --> ScanDirLib
    ScanDir --> ZipFile
```

The supporting components serve as a service layer that abstracts common operations and provides reusable functionality across PE Tree's various analysis and visualization systems.

Sources: [pe_tree/utils.py:1-244](), [pe_tree/dialogs.py:1-319](), [pe_tree/scandir.py:1-93]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/utils.py](pe_tree/utils.py)

</details>



## Purpose and Scope

This document covers the general-purpose utility functions that provide essential support capabilities for PE Tree's analysis and GUI operations. These utilities handle common tasks including hex dumping, file size formatting, and icon conversion that are used throughout the PE Tree application.

For information about GUI-specific dialogs and user interactions, see [Dialog Components](#7.2). For file system operations like directory scanning, see [File System Operations](#7.3).

## Overview

The utility functions in PE Tree are implemented in a single module that provides three main categories of functionality:

```mermaid
graph TD
    utils["`pe_tree/utils.py`"]
    
    subgraph "Data Formatting"
        hexdump["`hexdump()`"]
        filesize["`human_readable_filesize()`"]
    end
    
    subgraph "GUI Support"
        qicon["`qicon_from_ico_data()`"]
    end
    
    subgraph "Core Components"
        tree["`pe_tree/tree.py`"]
        form["`pe_tree/form.py`"]
        contextmenu["`pe_tree/contextmenu.py`"]
    end
    
    utils --> hexdump
    utils --> filesize
    utils --> qicon
    
    hexdump --> tree
    hexdump --> contextmenu
    filesize --> form
    qicon --> tree
    qicon --> form
```

Sources: [pe_tree/utils.py:1-244]()

## Hex Dump Functionality

The `hexdump()` function provides formatted hexadecimal output of binary data, essential for debugging and data analysis throughout PE Tree.

### Implementation Details

The hex dump function supports configurable parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `buffer` | bytes | Data to hexdump | Required |
| `base` | int | Base address of data | 0 |
| `width` | int | Bytes per line | 16 |

```mermaid
flowchart TD
    buffer["Input Buffer"]
    base["Base Address"]
    width["Line Width"]
    
    subgraph "hexdump() Processing"
        split["Split into Lines"]
        format_hex["Format Hex Values"]
        format_ascii["Format ASCII Display"]
        combine["Combine with Addresses"]
    end
    
    output["Formatted Hex Dump"]
    
    buffer --> split
    base --> combine
    width --> split
    
    split --> format_hex
    split --> format_ascii
    format_hex --> combine
    format_ascii --> combine
    combine --> output
```

The function handles Python 2/3 compatibility and ensures printable ASCII characters are displayed correctly while non-printable characters are shown as dots.

Sources: [pe_tree/utils.py:30-61]()

## File Size Formatting

The `human_readable_filesize()` function converts raw byte counts into user-friendly format strings, providing both the converted size and original byte count.

### Size Conversion Logic

```mermaid
graph TD
    size_input["Size in Bytes"]
    
    subgraph "Conversion Logic"
        check_1024["< 1024 bytes?"]
        calculate["Calculate Remainder"]
        iterate["Iterate Units"]
        format_output["Format Output"]
    end
    
    bytes_only["X bytes"]
    formatted["X.X UNIT (Y bytes)"]
    
    size_input --> check_1024
    check_1024 -->|Yes| bytes_only
    check_1024 -->|No| calculate
    calculate --> iterate
    iterate --> format_output
    format_output --> formatted
```

The function supports standard binary units:

| Unit | Threshold | Example Output |
|------|-----------|----------------|
| bytes | < 1024 | `567 bytes` |
| KB | < 1024 KB | `1.5 KB (1536 bytes)` |
| MB | < 1024 MB | `2.3 MB (2,411,724 bytes)` |
| GB | < 1024 GB | `1.2 GB (1,288,490,189 bytes)` |
| TB | ≥ 1024 GB | `1.1 TB (1,200,000,000,000 bytes)` |

Sources: [pe_tree/utils.py:63-79]()

## Icon Conversion System

The `qicon_from_ico_data()` function converts ICO format data and PNG images into Qt QIcon objects for use in the GUI, supporting various bitmap formats and color depths.

### Icon Processing Pipeline

```mermaid
flowchart TD
    input_data["ICO/PNG Data"]
    
    subgraph "Format Detection"
        check_empty["Check Data Exists"]
        check_png["PNG Format?"]
        check_bmp["BITMAPINFOHEADER?"]
        add_icondir["Add ICONDIR Header"]
    end
    
    subgraph "ICO Processing"
        parse_icondir["Parse ICONDIR"]
        parse_entries["Parse ICONDIRENTRY[]"]
        select_icon["Select Best Icon"]
        extract_image["Extract Image Data"]
    end
    
    subgraph "Image Conversion"
        detect_format["Detect Image Format"]
        parse_bitmap["Parse BITMAPINFOHEADER"]
        handle_palette["Handle Color Palette"]
        convert_pixels["Convert Pixel Data"]
        create_qimage["Create QImage"]
        apply_mask["Apply Transparency Mask"]
    end
    
    qicon_output["QIcon Object"]
    empty_icon["Empty QIcon"]
    
    input_data --> check_empty
    check_empty -->|Empty| empty_icon
    check_empty -->|Has Data| check_png
    check_png -->|Yes| create_qimage
    check_png -->|No| check_bmp
    check_bmp -->|Yes| add_icondir
    check_bmp -->|No| parse_icondir
    add_icondir --> parse_icondir
    
    parse_icondir --> parse_entries
    parse_entries --> select_icon
    select_icon --> extract_image
    extract_image --> detect_format
    detect_format --> parse_bitmap
    parse_bitmap --> handle_palette
    handle_palette --> convert_pixels
    convert_pixels --> create_qimage
    create_qimage --> apply_mask
    apply_mask --> qicon_output
```

### Supported Formats

The icon converter supports multiple bitmap formats:

| Bit Depth | Color Model | Conversion Target |
|-----------|-------------|-------------------|
| 1-bit | Indexed | 32-bit RGBA |
| 2-bit | Indexed | 32-bit RGBA |
| 4-bit | Indexed | 32-bit RGBA |
| 8-bit | Indexed | 32-bit RGBA |
| 16-bit | RGB | 16-bit RGB |
| 24-bit | RGB | 24-bit RGB |
| 32-bit | RGBA | 32-bit RGBA |

Sources: [pe_tree/utils.py:81-243]()

## Integration with PE Tree Components

The utility functions integrate with multiple components throughout PE Tree:

```mermaid
graph TB
    subgraph "Utility Functions"
        hexdump_func["`hexdump()`"]
        filesize_func["`human_readable_filesize()`"]
        qicon_func["`qicon_from_ico_data()`"]
    end
    
    subgraph "Core Analysis"
        tree_module["`pe_tree/tree.py`"]
        hash_module["`pe_tree/hash_pe.py`"]
    end
    
    subgraph "GUI Components"
        form_module["`pe_tree/form.py`"]
        contextmenu_module["`pe_tree/contextmenu.py`"]
        qstandarditems_module["`pe_tree/qstandarditems.py`"]
    end
    
    subgraph "External Integrations"
        ida_module["`pe_tree_ida.py`"]
        ghidra_module["`pe_tree/ghidra.py`"]
    end
    
    hexdump_func --> tree_module
    hexdump_func --> contextmenu_module
    hexdump_func --> ida_module
    
    filesize_func --> form_module
    filesize_func --> qstandarditems_module
    
    qicon_func --> tree_module
    qicon_func --> form_module
    qicon_func --> qstandarditems_module
```

### Usage Patterns

The utilities are used in several key scenarios:

1. **Data Inspection**: `hexdump()` provides formatted output for examining PE file sections and raw data
2. **User Interface**: `human_readable_filesize()` displays file sizes in tooltips and status information
3. **Resource Display**: `qicon_from_ico_data()` extracts and displays icons from PE resources in the tree view

Sources: [pe_tree/utils.py:1-244]()

---

# Page: Dialog Components

# Dialog Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/dialogs.py](pe_tree/dialogs.py)

</details>



This document covers the specialized GUI dialogs that provide user interfaces for configuring PE file dumping operations and selecting modules from processes. These dialogs extend the main PE Tree interface with dedicated forms for complex user interactions that require multiple configuration options.

For information about the main GUI form and tree view components, see [User Interface Framework](#3). For details about the underlying PE dumping functionality, see [PE File Reconstruction and Dumping](#2.3).

## Overview

The dialog components consist of two primary dialog classes that handle specific user interaction scenarios:

- **DumpPEForm**: Configuration dialog for PE file dumping with import reconstruction options
- **ModulePicker**: Selection dialog for choosing processes and modules from hierarchical lists

These dialogs follow Qt's QDialog pattern and integrate with PE Tree's runtime abstraction system to provide consistent functionality across different host environments.

## DumpPEForm Dialog

The `DumpPEForm` class provides a comprehensive configuration interface for PE file dumping operations. This dialog allows users to specify dump parameters including image base addresses, entry points, and import reconstruction strategies.

### Dialog Configuration

The dialog organizes its controls into three functional groups:

| Group | Purpose | Controls |
|-------|---------|----------|
| PE Headers | Basic PE file properties | ImageBase, AddressOfEntryPoint, SizeOfOptionalHeader, checksum recalculation |
| Imports | Import reconstruction strategy | Radio buttons for IAT handling, IAT RVA/Size configuration |
| Output | Dump destination options | Save to file, Add to PE Tree checkboxes |

The dialog supports three import reconstruction strategies:
- **Keep existing IDT/IAT**: Preserves original import structures
- **Rebuild IDT/IAT**: Disassembles PE and reconstructs import tables from discovered IAT pointers
- **Rebuild IDT from existing IAT**: Uses existing IAT to construct new IDT

### Dialog Architecture

```mermaid
graph TD
    DumpPEForm["DumpPEForm"] --> init["__init__()"]
    DumpPEForm --> toggle["toggle_iat_radios()"]
    DumpPEForm --> invoke["invoke()"]
    
    init --> widgets["Widget Creation"]
    init --> layout["Layout Construction"]
    
    widgets --> headers["PE Header Controls"]
    widgets --> imports["Import Controls"]
    widgets --> output["Output Controls"]
    
    invoke --> validation["Input Validation"]
    invoke --> dump_call["pe_tree.dump_pe.DumpPEFile()"]
    invoke --> save_file["File Save Operation"]
    invoke --> add_tree["Add to PE Tree"]
    
    toggle --> enable_iat["Enable/Disable IAT Controls"]
```

Sources: [pe_tree/dialogs.py:29-223]()

### Integration with PE Dumping System

The dialog integrates with the PE dumping system through the `invoke()` method, which processes user inputs and calls the core dumping functionality:

```mermaid
graph LR
    user_input["User Input"] --> dialog["DumpPEForm"]
    dialog --> validation["Input Validation"]
    validation --> dump_pe["pe_tree.dump_pe.DumpPEFile"]
    dump_pe --> pe_data["Dumped PE Data"]
    pe_data --> file_save["Save to File"]
    pe_data --> tree_add["Add to PE Tree"]
    tree_add --> form["pe_tree.form.PETreeForm"]
```

Sources: [pe_tree/dialogs.py:172-222]()

## ModulePicker Dialog

The `ModulePicker` class provides a generic dialog framework for selecting items from hierarchical tree structures. This dialog is designed to be subclassed for specific selection scenarios such as process/module picking in memory forensics contexts.

### Selection Management

The dialog maintains a set of selected items and handles complex selection logic:

- **Partial Selection**: Individual items selected within a parent group
- **Full Selection**: All child items selected when parent is checked
- **Cascading Deselection**: Child items automatically deselected when parent is unchecked

### Dialog Structure

```mermaid
graph TD
    ModulePicker["ModulePicker"] --> init_mp["__init__()"]
    ModulePicker --> populate["populate_processes()"]
    ModulePicker --> item_changed["item_changed()"]
    ModulePicker --> invoke_mp["invoke()"]
    
    init_mp --> treeview["QTreeView Creation"]
    init_mp --> model["QStandardItemModel"]
    init_mp --> buttons["Button Box"]
    
    item_changed --> check_state["Check State Analysis"]
    check_state --> partial["Qt.PartiallyChecked"]
    check_state --> checked["Qt.Checked"]
    check_state --> unchecked["Qt.Unchecked"]
    
    partial --> add_item["Add to Selection Set"]
    checked --> select_children["Select All Children"]
    unchecked --> remove_item["Remove from Selection Set"]
    
    populate --> subclass["Subclass Implementation"]
```

Sources: [pe_tree/dialogs.py:224-319]()

## Dialog Integration Patterns

Both dialog classes follow consistent integration patterns with the main PE Tree system:

### Runtime Integration

The dialogs integrate with PE Tree's runtime abstraction system to ensure cross-platform compatibility:

```mermaid
graph TB
    dialog["Dialog Classes"] --> runtime["pe_tree.runtime"]
    runtime --> ida["IDA Pro Runtime"]
    runtime --> ghidra["Ghidra Runtime"]
    runtime --> standalone["Application Runtime"]
    
    dialog --> form["pe_tree.form.PETreeForm"]
    form --> tree_ops["Tree Operations"]
    form --> file_ops["File Operations"]
```

Sources: [pe_tree/dialogs.py:50](), [pe_tree/dialogs.py:229]()

### User Interaction Flow

The dialogs implement a standard interaction pattern using Qt's modal dialog system:

1. **Initialization**: Dialog created with required parameters and PE context
2. **Configuration**: User modifies settings through dialog controls
3. **Validation**: Input validation performed on dialog acceptance
4. **Execution**: Core functionality executed with validated parameters
5. **Integration**: Results integrated back into main PE Tree interface

Sources: [pe_tree/dialogs.py:172-222](), [pe_tree/dialogs.py:315-319]()

---

# Page: File System Operations

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/pe_tree_ghidra.png](doc/images/pe_tree_ghidra.png)
- [doc/images/pe_tree_minidump.png](doc/images/pe_tree_minidump.png)
- [doc/images/pe_tree_volatility.png](doc/images/pe_tree_volatility.png)
- [pe_tree/carve.py](pe_tree/carve.py)
- [pe_tree/scandir.py](pe_tree/scandir.py)

</details>



This document covers PE Tree's file system operations capabilities, specifically directory scanning and PE file carving functionality. These components enable PE Tree to discover and extract PE files from various sources including directories, ZIP archives, and raw binary data.

For information about PE file parsing and tree construction, see [PE File Parsing and Tree Construction](#2.1). For details about the runtime abstraction layer, see [Runtime Abstraction Layer](#4.1).

## Overview

PE Tree provides two primary file system operation modes:

1. **Directory Scanning** - Recursively traverses directories and ZIP archives to locate PE files
2. **PE File Carving** - Searches through binary data to extract embedded PE files using signature detection

Both operations integrate with PE Tree's main form interface to automatically map discovered PE files for analysis.

## Directory Scanning Architecture

The directory scanning system is implemented through the `ScanDir` class, which provides threaded directory traversal and archive extraction capabilities.

```mermaid
graph TB
    ScanDir["ScanDir"]
    QRunnable["QtCore.QRunnable"]
    PETreeForm["pe_tree_form"]
    ZipFile["zipfile.ZipFile"]
    Runtime["runtime"]
    
    ScanDir --> QRunnable
    ScanDir --> PETreeForm
    ScanDir --> ZipFile
    ScanDir --> Runtime
    
    subgraph "Core Methods"
        unpack_and_map["unpack_and_map()"]
        run_method["run()"]
        map_pe["map_pe()"]
    end
    
    ScanDir --> unpack_and_map
    ScanDir --> run_method
    PETreeForm --> map_pe
    
    subgraph "File Types"
        directory["Directory"]
        ziparchive["ZIP Archive"]
        pefile["PE File"]
    end
    
    run_method --> directory
    unpack_and_map --> ziparchive
    map_pe --> pefile
```

**Sources:** [pe_tree/scandir.py:29-42](), [pe_tree/scandir.py:43-79]()

### ZIP Archive Processing

The `unpack_and_map` method handles ZIP archive extraction with password support:

```mermaid
flowchart TD
    start["Start ZIP Processing"]
    open_zip["Open ZIP Archive"]
    iterate_files["Iterate Files in Archive"]
    iterate_passwords["Iterate Passwords from Config"]
    set_password["Set Password"]
    extract_file["Extract File"]
    check_mz["Check MZ Header"]
    map_pe_data["Map PE Data"]
    next_password["Try Next Password"]
    next_file["Next File"]
    fallback_pe["Fallback: Map as PE File"]
    
    start --> open_zip
    open_zip --> iterate_files
    iterate_files --> iterate_passwords
    iterate_passwords --> set_password
    set_password --> extract_file
    extract_file --> check_mz
    check_mz -->|"data[:2] == b'MZ'"| map_pe_data
    check_mz -->|"No MZ header"| next_file
    extract_file -->|"RuntimeError"| next_password
    next_password --> set_password
    iterate_passwords -->|"No more passwords"| next_file
    iterate_files -->|"No more files"| fallback_pe
    map_pe_data --> next_file
```

**Sources:** [pe_tree/scandir.py:43-79]()

The ZIP processing supports multiple passwords configured in the runtime configuration:

| Component | Purpose | Integration |
|-----------|---------|-------------|
| `zipfile.ZipFile` | Archive access | Standard Python ZIP handling |
| Password iteration | Brute force extraction | Config-driven password list |
| MZ signature check | PE validation | Binary header verification |
| `map_pe()` integration | PE mapping | Direct form integration |

**Sources:** [pe_tree/scandir.py:51-54](), [pe_tree/scandir.py:62-65]()

## PE File Carving Architecture

The carving functionality is implemented through the `CarveRuntime` class, which extends the base runtime to provide memory-based PE extraction.

```mermaid
graph TB
    CarveRuntime["CarveRuntime"]
    RuntimeBase["pe_tree.runtime.Runtime"]
    PETreeWindow["pe_tree.window.PETreeWindow"]
    RegexEngine["re.compile(b'MZ')"]
    
    CarveRuntime --> RuntimeBase
    CarveRuntime --> PETreeWindow
    CarveRuntime --> RegexEngine
    
    subgraph "Core Methods"
        get_bytes["get_bytes(start, size)"]
        main_carve["main()"]
        finditer["finditer()"]
    end
    
    CarveRuntime --> get_bytes
    main_carve --> finditer
    
    subgraph "Data Flow"
        input_file["Input File"]
        memory_data["self.data"]
        mz_matches["MZ Matches"]
        pe_mappings["PE Mappings"]
    end
    
    input_file --> memory_data
    memory_data --> mz_matches
    mz_matches --> pe_mappings
```

**Sources:** [pe_tree/carve.py:32-50](), [pe_tree/carve.py:52-74]()

### Carving Process Flow

The carving process searches for MZ signatures and attempts to map PE files at each location:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant App as "QtWidgets.QApplication"
    participant Window as "PETreeWindow"
    participant Runtime as "CarveRuntime"
    participant Regex as "re.compile(b'MZ')"
    participant Form as "pe_tree_form"
    
    Main->>App: Create application
    Main->>Window: Create window with CarveRuntime
    Window->>Runtime: Initialize with file data
    Runtime->>Runtime: Read entire file into self.data
    Main->>Regex: finditer(runtime.data)
    loop For each MZ match
        Regex-->>Main: match.start() position
        Main->>Main: Calculate image_base
        Main->>Form: map_pe(filename, image_base, disable_dump=True)
    end
    Main->>App: exec_() - Start GUI
```

**Sources:** [pe_tree/carve.py:67-72](), [pe_tree/carve.py:39-40]()

### Memory Access Implementation

The `CarveRuntime` implements the runtime interface for memory access:

```mermaid
graph LR
    get_bytes["get_bytes(start, size)"]
    data_slice["self.data[start:start+size]"]
    return_data["return self.ret"]
    error_handling["Exception: return None"]
    
    get_bytes --> data_slice
    data_slice --> return_data
    data_slice -->|"Exception"| error_handling
```

**Sources:** [pe_tree/carve.py:42-50]()

## Integration with PE Tree Framework

Both file system operations integrate seamlessly with the main PE Tree application through standardized interfaces:

```mermaid
graph TB
    subgraph "File System Operations"
        ScanDir["ScanDir"]
        CarveRuntime["CarveRuntime"]
    end
    
    subgraph "PE Tree Core"
        PETreeForm["pe_tree.form"]
        RuntimeBase["pe_tree.runtime.Runtime"]
        PETreeWindow["pe_tree.window.PETreeWindow"]
    end
    
    subgraph "Integration Points"
        map_pe["map_pe()"]
        get_bytes["get_bytes()"]
        config["Configuration"]
    end
    
    ScanDir --> map_pe
    CarveRuntime --> RuntimeBase
    CarveRuntime --> get_bytes
    ScanDir --> config
    CarveRuntime --> config
    
    map_pe --> PETreeForm
    RuntimeBase --> PETreeForm
    PETreeWindow --> CarveRuntime
```

**Sources:** [pe_tree/carve.py:32-37](), [pe_tree/scandir.py:37-41](), [pe_tree/carve.py:61]()

### Configuration Integration

Both operations utilize the runtime configuration system:

| Operation | Configuration Usage | Purpose |
|-----------|---------------------|---------|
| Directory Scanning | Password list from config | ZIP archive extraction |
| PE Carving | Temp directory for config file | Runtime state persistence |

**Sources:** [pe_tree/scandir.py:51](), [pe_tree/carve.py:36]()

## Command Line Interfaces

Each file system operation provides a dedicated command-line interface:

```mermaid
graph TB
    subgraph "Carve Interface"
        carve_main["carve.main()"]
        carve_parser["ArgumentParser('PE-Tree (Carve)')"]
        carve_file["FileType('rb')"]
    end
    
    subgraph "Directory Scan"
        scan_integration["Integrated with main PE Tree"]
        scan_threading["QRunnable threading"]
    end
    
    carve_main --> carve_parser
    carve_parser --> carve_file
    
    subgraph "Shared Infrastructure"
        qt_app["QtWidgets.QApplication"]
        pe_window["PETreeWindow"]
    end
    
    carve_main --> qt_app
    carve_main --> pe_window
    scan_integration --> qt_app
```

**Sources:** [pe_tree/carve.py:52-74](), [pe_tree/scandir.py:29-42]()