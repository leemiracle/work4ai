<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 2 Core Systems · fetched 2026-11-16 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/file_access_encrypted_v3.cpp](compat/file_access_encrypted_v3.cpp)
- [compat/file_access_encrypted_v3.h](compat/file_access_encrypted_v3.h)
- [register_types.cpp](register_types.cpp)
- [standalone/gdre_main.gd](standalone/gdre_main.gd)
- [utility/file_access_apk.cpp](utility/file_access_apk.cpp)
- [utility/file_access_apk.h](utility/file_access_apk.h)
- [utility/file_access_gdre.cpp](utility/file_access_gdre.cpp)
- [utility/file_access_gdre.h](utility/file_access_gdre.h)
- [utility/gdre_packed_source.cpp](utility/gdre_packed_source.cpp)
- [utility/gdre_packed_source.h](utility/gdre_packed_source.h)
- [utility/gdre_settings.cpp](utility/gdre_settings.cpp)
- [utility/gdre_settings.h](utility/gdre_settings.h)
- [utility/import_exporter.cpp](utility/import_exporter.cpp)
- [utility/import_exporter.h](utility/import_exporter.h)
- [utility/import_info.cpp](utility/import_info.cpp)
- [utility/import_info.h](utility/import_info.h)
- [utility/macros.h](utility/macros.h)

</details>



This document covers the fundamental systems that power GDRE's reverse engineering capabilities. These core systems provide project loading, resource processing, version compatibility, and file management functionality that underlies all of GDRE's operations.

For information about user interfaces and interaction workflows, see [User Interfaces](#3). For details about specific export formats and converters, see [Export Systems](#5). For bytecode decompilation systems, see [GDScript Bytecode System](#4).

## System Architecture Overview

The core systems form the foundation of GDRE's architecture, handling the essential operations needed to process Godot projects across different engine versions.

```mermaid
graph TB
    subgraph "Core Processing Layer"
        IE["ImportExporter<br/>Main Processing Engine"]
        GS["GDRESettings<br/>Singleton State Manager"]
        RCL["ResourceCompatLoader<br/>Cross-Version Compatibility"]
    end
    
    subgraph "File System Layer"
        GPD["GDREPackedData<br/>Virtual File System"]
        FAGDRE["FileAccessGDRE<br/>Unified File Access"]
        PD["PckDumper<br/>Archive Extraction"]
        PC["PckCreator<br/>Archive Creation"]
    end
    
    subgraph "Data Management"
        II["ImportInfo<br/>Import Metadata"]
        RI["ResourceInfo<br/>Resource Metadata"]
        PI["PackInfo<br/>Package Information"]
    end
    
    subgraph "Compatibility Systems"
        RFCB["ResourceFormatLoaderCompatBinary<br/>Binary Resource Loader"]
        RFCT["ResourceFormatLoaderCompatText<br/>Text Resource Loader"]
        TLC["TextureLoaderCompat<br/>Texture Compatibility"]
    end
    
    IE --> GS
    IE --> RCL
    IE --> II
    
    GS --> GPD
    GS --> PI
    GS --> II
    
    RCL --> RFCB
    RCL --> RFCT
    RCL --> TLC
    RCL --> RI
    
    GPD --> FAGDRE
    GPD --> PD
    GPD --> PC
```
Sources: [utility/import_exporter.h:105-186](), [utility/gdre_settings.h:20-196](), [compat/resource_loader_compat.h:12-67](), [register_types.cpp:104-165]()

## Import and Export Engine

The `ImportExporter` class serves as the primary processing engine for GDRE's resource recovery operations. It orchestrates the conversion and export of imported Godot resources back to their original formats.

For details, see [Import and Export Engine](#2.1).

### Core Functionality

```mermaid
graph TB
    subgraph "ImportExporter Operations"
        EI["export_imports()"]
        DE["_do_export()"]
        RM["rewrite_metadata()"]
        RPC["recreate_plugin_configs()"]
    end
    
    subgraph "Export Token Processing"
        ET["ExportToken"]
        II["ImportInfo"]
        ER["ExportReport"]
    end
    
    subgraph "Threading System"
        TM["TaskManager"]
        MT["Multithreaded Tokens"]
        ST["Single-threaded Tokens"]
    end
    
    subgraph "Metadata Management"
        MD["Import Metadata"]
        UID["UID Files"]
        MD5["MD5 Files"]
    end
    
    EI --> ET
    ET --> II
    ET --> ER
    
    EI --> TM
    TM --> MT
    TM --> ST
    
    DE --> RM
    RM --> MD
    RM --> UID
    RM --> MD5
    
    EI --> RPC
```
The export process follows this workflow:
1.  **Token Creation**: Creates `ExportToken` structures containing `ImportInfo` and processing metadata [utility/import_exporter.h:112-116]().
2.  **Threading Distribution**: Separates tokens into multithreaded and single-threaded processing queues via `TaskManager` [utility/import_exporter.cpp:468-472]().
3.  **Resource Export**: Calls appropriate exporters through the `Exporter` system [utility/import_exporter.cpp:525-545]().
4.  **Metadata Rewriting**: Updates import metadata and creates supporting files via `rewrite_metadata` [utility/import_exporter.cpp:789-810]().
5.  **Plugin Recreation**: Regenerates plugin configuration files via `recreate_plugin_configs` [utility/import_exporter.cpp:1134-1145]().

Sources: [utility/import_exporter.cpp:387-711](), [utility/import_exporter.h:87-139]()

### Export Token System

| Component | Purpose | Key Symbols |
|-----------|---------|-------------|
| `ExportToken` | Processing unit container | `iinfo`, `report`, `supports_multithread` [utility/import_exporter.h:112-116]() |
| `ImportInfo` | Source file metadata | `get_source_file()`, `get_dest_files()`, `get_importer()` [utility/import_info.h:68-188]() |
| `ExportReport` | Processing results | `get_error()`, `get_message()`, `get_saved_path()` [exporters/export_report.h:1-100]() |

Sources: [utility/import_exporter.cpp:106-111](), [utility/import_info.h:69-200]()

## Settings and Project Management

`GDRESettings` functions as the central singleton managing global state, project loading, and configuration throughout GDRE's lifecycle.

For details, see [Import and Export Engine](#2.1).

### Project Loading Architecture

```mermaid
graph TB
    subgraph "GDRESettings Core"
        LP["load_project()"]
        LPK["load_pck()"]
        LD["load_dir()"]
        UP["unload_project()"]
    end
    
    subgraph "Version Detection"
        GVFBR["get_version_from_bin_resources()"]
        DBR["detect_bytecode_revision()"]
        GVMFD["get_ver_major_from_dir()"]
    end
    
    subgraph "File Management"
        GFL["get_file_list()"]
        GFIL["get_file_info_list()"]
        HPL["has_path_loaded()"]
    end
    
    subgraph "Import Processing"
        LIF["load_import_files()"]
        GIBD["get_import_info_by_dest()"]
        GIBS["get_import_info_by_source()"]
    end
    
    subgraph "Project Data"
        PI["PackInfo"]
        PRJI["ProjectInfo"]
        GPD["GDREPackedData"]
    end
    
    LP --> LPK
    LP --> LD
    LP --> GVFBR
    LP --> DBR
    
    GVFBR --> GVMFD
    
    LPK --> PI
    LD --> PI
    PI --> PRJI
    
    GFL --> GPD
    GFIL --> GPD
    HPL --> GPD
    
    LIF --> GIBD
    LIF --> GIBS
```
Sources: [utility/gdre_settings.cpp:501-653](), [utility/gdre_settings.h:20-196]()

### Version Detection System

The version detection system handles the task of identifying Godot engine versions from various sources:

| Detection Method | Source | Reliability |
|------------------|--------|-------------|
| `get_version_from_bin_resources()` | Binary resource headers | High [utility/gdre_settings.cpp:738-866]() |
| `detect_bytecode_revision()` | GDScript bytecode analysis | High [utility/gdre_settings.cpp:659-732]() |
| `get_ver_major_from_dir()` | File extension analysis | Medium [utility/gdre_settings.cpp:147-214]() |
| `PCK_HEADER_MAGIC` | Archive metadata | High [utility/gdre_packed_source.cpp:177-189]() |

Sources: [utility/gdre_settings.cpp:147-866](), [utility/gdre_packed_source.cpp:177-189]()

## Resource Loading and Compatibility

The `ResourceCompatLoader` system provides cross-version compatibility for loading Godot resources, handling the differences between engine versions transparently.

For details, see [Resource Loading and Compatibility](#2.2).

### Compatibility Layer Architecture

```mermaid
graph TB
    subgraph "ResourceCompatLoader"
        RL["real_load()"]
        FL["fake_load()"]
        GL["gltf_load()"]
        CL["custom_load()"]
    end
    
    subgraph "Format Loaders"
        RFCB["ResourceFormatLoaderCompatBinary"]
        RFCT["ResourceFormatLoaderCompatText"] 
        RFLCT2D["ResourceFormatLoaderCompatTexture2D"]
        RFGSL["ResourceFormatGDScriptLoader"]
    end
    
    subgraph "Resource Converters"
        SCC["SampleConverterCompat"]
        RCT2D["ResourceConverterTexture2D"]
        ICC["ImageConverterCompat"]
        OSCC["OggStreamConverterCompat"]
    end
    
    CL --> RL
    CL --> FL
    CL --> GL
    
    RL --> RFCB
    RL --> RFCT
    FL --> RFLCT2D
    
    RFCB --> SCC
    RFCT --> RCT2D
    RFLCT2D --> ICC
```
Sources: [compat/resource_loader_compat.h:12-67](), [register_types.cpp:111-136]()

### Load Type Behaviors

| Load Type | Purpose | Resource State |
|-----------|---------|----------------|
| `REAL_LOAD` | Full resource loading | Complete, renderable [utility/resource_info.h:14]() |
| `FAKE_LOAD` | Metadata extraction | Placeholder objects [utility/resource_info.h:13]() |
| `GLTF_LOAD` | glTF export preparation | Partial [utility/resource_info.h:15]() |

Sources: [utility/resource_info.h:11-25]()

## File System Abstraction

The file system layer provides unified access to both packed (PCK/APK) and unpacked (directory) project formats through the `GDREPackedData` system.

For details, see [File System Abstraction](#2.3).

### Virtual File System

```mermaid
graph TB
    subgraph "GDREPackedData"
        AP["add_path()"]
        RP["remove_path()"]
        HPL["has_path()"]
    end
    
    subgraph "FileAccessGDRE"
        FAGDRE["FileAccessGDRE"]
        OPEN["open()"]
    end
    
    subgraph "Pack Sources"
        PSPCK["FileAccessPack"]
        PSAPK["FileAccessAPK"]
        PSDIR["DirSource"]
        PSZIP["ZIPReader"]
    end
    
    AP --> PSPCK
    AP --> PSAPK
    AP --> PSDIR
    
    FAGDRE --> OPEN
    OPEN --> PSPCK
    OPEN --> PSAPK
    OPEN --> PSDIR
```
Sources: [utility/file_access_gdre.h:142-205](), [utility/gdre_settings.cpp:376-462](), [utility/gdre_packed_source.h:1-50]()

## PCK File Management

The PCK management system handles extraction from and creation of Godot's packed archive format.

For details, see [PCK File Management](#2.4).

### PCK Operations

```mermaid
graph TB
    subgraph "PckDumper"
        PDT["pck_dump_to_dir()"]
        EF["extract_file()"]
    end
    
    subgraph "PckCreator" 
        PC["pck_create()"]
        EMB["embed_in_exe()"]
    end
    
    subgraph "Archive Types"
        PCKF["PCK Files"]
        APKF["APK Files"]
        EXEF["EXE with embedded PCK"]
    end
    
    PDT --> PCKF
    PDT --> APKF
    PC --> PCKF
    EMB --> EXEF
```
Sources: [utility/pck_dumper.h:1-50](), [utility/pck_creator.h:1-50](), [standalone/gdre_main.gd:134-152]()

### Archive Format Support

| Format | Read Support | Write Support | Notes |
|--------|--------------|---------------|-------|
| PCK | ✓ | ✓ | Native Godot format [utility/pck_creator.h:20]() |
| APK | ✓ | ✗ | Android package extraction [utility/file_access_apk.h:48]() |
| Embedded PCK | ✓ | ✓ | Self-contained executables [utility/gdre_packed_source.cpp:191-237]() |

Sources: [utility/gdre_settings.cpp:432-579](), [utility/pck_creator.cpp:1-200](), [utility/gdre_packed_source.cpp:191-237]()

---

