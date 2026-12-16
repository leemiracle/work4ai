# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/all_builds.yml](.github/workflows/all_builds.yml)
- [.scripts/export.ps1](.scripts/export.ps1)
- [.scripts/make_macos_template.sh](.scripts/make_macos_template.sh)
- [.scripts/rebase_godot.sh](.scripts/rebase_godot.sh)
- [README.md](README.md)
- [misc/bytecode_template.h.inc](misc/bytecode_template.h.inc)
- [register_types.cpp](register_types.cpp)
- [register_types.h](register_types.h)
- [standalone/export_presets.cfg](standalone/export_presets.cfg)
- [standalone/gdre_main.gd](standalone/gdre_main.gd)
- [utility/gdre_settings.cpp](utility/gdre_settings.cpp)
- [utility/gdre_settings.h](utility/gdre_settings.h)
- [utility/godotver.cpp](utility/godotver.cpp)
- [utility/godotver.h](utility/godotver.h)
- [utility/import_exporter.cpp](utility/import_exporter.cpp)
- [utility/import_exporter.h](utility/import_exporter.h)
- [utility/import_info.cpp](utility/import_info.cpp)
- [utility/import_info.h](utility/import_info.h)

</details>



GDRE (Godot RE Tools) is a comprehensive toolkit for reverse engineering, extracting, and recovering projects built with the Godot Engine. The system supports multiple Godot Engine versions (2.x through 4.x) and provides graphical, standalone, and command-line interfaces for project recovery, asset conversion, and GDScript/C# bytecode decompilation.

The scope of this document covers the overall system architecture, core components, and how they interact to provide reverse engineering capabilities. For detailed information about specific subsystems, see the [Core Systems](#2) documentation and specialized component pages.

## System Architecture

The GDRE toolkit follows a layered architecture with clear separation between user interfaces, core processing engines, and specialized export systems. It integrates into the Godot Engine as a module, providing compatibility layers for cross-version resource handling.

**GDRE System Architecture**
```mermaid
graph TB
    subgraph "User Interface Layer"
        GUI["GodotREEditor"]
        CLI["GDREMainLoop::handle_cli"]
        Standalone["GodotREEditorStandalone"]
    end
    
    subgraph "Core Processing Layer"
        Settings["GDRESettings"]
        ImportExporter["ImportExporter"]
        ResourceLoader["ResourceCompatLoader"]
        PackedData["GDREPackedData"]
    end
    
    subgraph "Export Systems Layer"
        SceneExp["SceneExporter"]
        TextureExp["TextureExporter"]
        TranslationExp["TranslationExporter"]
        GDScriptExp["GDScriptExporter"]
        CSharpExp["CSharpExporter"]
    end
    
    subgraph "Bytecode & Compatibility Layer"
        GDScriptDecomp["GDScriptDecomp"]
        MonoDecomp["GodotMonoDecompWrapper"]
        CompatLoaders["ResourceFormatLoaderCompat*"]
    end
    
    subgraph "File System Layer"
        PckDumper["PckDumper"]
        PckCreator["PckCreator"]
        FileAccess["FileAccessGDRE"]
    end
    
    GUI --> Settings
    CLI --> Settings
    Standalone --> Settings
    
    Settings --> ImportExporter
    ImportExporter --> ResourceLoader
    ImportExporter --> SceneExp
    ImportExporter --> TextureExp
    ImportExporter --> TranslationExp
    ImportExporter --> GDScriptExp
    ImportExporter --> CSharpExp
    
    ResourceLoader --> CompatLoaders
    GDScriptExp --> GDScriptDecomp
    CSharpExp --> MonoDecomp
    
    Settings --> PackedData
    PackedData --> PckDumper
    PackedData --> FileAccess
    PckCreator --> PackedData
```
Sources: [utility/gdre_settings.h:20-47](), [utility/import_exporter.h:105-186](), [register_types.cpp:94-180]()

## Core Data Flow

The system processes Godot projects through a well-defined pipeline that handles project loading, version identification, resource extraction, and format conversion.

**GDRE Data Processing Pipeline**
```mermaid
flowchart TD
    subgraph "Input Sources"
        PCK["PCK Files"]
        APK["APK Files"] 
        EXE["Embedded Executables"]
        DIR["Project Directories"]
    end
    
    subgraph "Project Loading"
        LoadProject["GDRESettings::load_project"]
        DetectVersion["GDRESettings::detect_bytecode_revision"]
        LoadConfig["ProjectConfigLoader::load_config"]
    end
    
    subgraph "Core Processing"
        ExportImports["ImportExporter::export_imports"]
        ProcessTokens["ImportExporter::_do_export"]
        RewriteMetadata["ImportExporter::rewrite_metadata"]
    end
    
    subgraph "Specialized Exporters"
        DecompileScripts["GDScriptDecomp::decompile_byte_code"]
        MonoDecompile["GodotMonoDecompWrapper::decompile_assembly"]
        ExportScenes["SceneExporter::export_resource"]
        ExportTextures["TextureExporter::export_resource"]
    end
    
    subgraph "Output Generation"
        SourceCode["Recovered GD/C# Source"]
        Assets["Converted Assets (PNG/GLTF/WAV)"]
        ProjectFile["project.godot / project.binary"]
        Report["ImportExporterReport"]
    end
    
    PCK --> LoadProject
    APK --> LoadProject
    EXE --> LoadProject
    DIR --> LoadProject
    
    LoadProject --> DetectVersion
    DetectVersion --> LoadConfig
    
    LoadConfig --> ExportImports
    ExportImports --> ProcessTokens
    ProcessTokens --> RewriteMetadata
    
    ProcessTokens --> DecompileScripts
    ProcessTokens --> MonoDecompile
    ProcessTokens --> ExportScenes
    ProcessTokens --> ExportTextures
    
    DecompileScripts --> SourceCode
    MonoDecompile --> SourceCode
    ExportScenes --> Assets
    ExportTextures --> Assets
    RewriteMetadata --> ProjectFile
    ExportImports --> Report
```
Sources: [utility/gdre_settings.cpp:513-585](), [utility/import_exporter.cpp:395-520](), [utility/import_exporter.cpp:780-840]()

## Key System Components

### Global State Management
The `GDRESettings` singleton manages the entire system state, including loaded projects, version detection, and encryption keys [utility/gdre_settings.h:20-103](). It provides the central point for project loading and maintains `ProjectInfo` which tracks engine versions, bytecode revisions, and C# assembly paths [utility/gdre_settings.h:24-47]().

### Import Processing Engine  
The `ImportExporter` class coordinates the export of imported resources through specialized exporters [utility/import_exporter.h:105-118](). It handles multithreaded processing via `ExportToken` structures and generates a comprehensive `ImportExporterReport` [utility/import_exporter.h:15-102]().

### Resource Compatibility System
The `ResourceCompatLoader` and associated format loaders (e.g., `ResourceFormatLoaderCompatBinary`, `ResourceFormatLoaderCompatText`) provide cross-version compatibility [register_types.cpp:111-123](). This enables the system to load resources from Godot 2.x, 3.x, and 4.x within the same application session [utility/gdre_settings.cpp:124-193]().

### Bytecode Decompilation
The system includes two primary decompilation paths:
1.  **GDScript**: Managed by `GDScriptDecomp` implementations that match specific engine bytecode revisions [register_types.cpp:32-35]().
2.  **C# (.NET)**: Handled by `GodotMonoDecompWrapper`, which interfaces with a NativeAOT-compiled C# library to decompile assemblies using ILSpy [utility/godot_mono_decomp_wrapper.h:10-45]().

Sources: [utility/gdre_settings.h:20-103](), [utility/import_exporter.h:105-186](), [register_types.cpp:111-156](), [utility/godot_mono_decomp_wrapper.h:10-45]()

## Main Entry Points

### Standalone Application
The primary standalone interface is implemented in `gdre_main.gd`, which handles GUI dialogs for project recovery (`GDRERecoverDialog`), PCK creation (`GDRENewPck`), and patching [standalone/gdre_main.gd:8-10]().

### Editor Integration
When built with `TOOLS_ENABLED`, the `GodotREEditor` class integrates the toolkit into the Godot Editor UI, adding an "RE Tools" menu [register_types.cpp:94-102]().

### Command Line Interface
The CLI is managed by `GDREMainLoop`, supporting operations like `--recover`, `--extract`, `--decompile`, and `--pck-create` [README.md:44-114]().

Sources: [standalone/gdre_main.gd:1-46](), [register_types.cpp:94-102](), [README.md:44-114]()

## Cross-Version Compatibility

The system maintains compatibility across Godot Engine versions through several mechanisms:
- **Version Detection**: Automatic detection from binary resources, directory structure, and bytecode heuristics [utility/gdre_settings.cpp:94-193]().
- **Compatibility Classes**: Runtime class remapping, such as mapping `PHashTranslation` to `OptimizedTranslation` [utility/gdre_settings.cpp:199-201]().
- **Variant Compatibility**: `VariantWriterCompat` and `VariantDecoderCompat` handle binary format changes between engine versions [utility/gdre_settings.cpp:5-8]().

For details, see [Architecture Overview](#1.1).

Sources: [utility/gdre_settings.cpp:94-201](), [register_types.cpp:125-136]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [SCsub](SCsub)
- [build/__init__.py](build/__init__.py)
- [build/common.py](build/common.py)
- [build/gdre_icon_builder.py](build/gdre_icon_builder.py)
- [build/mono_decomp.py](build/mono_decomp.py)
- [build/versioning.py](build/versioning.py)
- [build/vtracer.py](build/vtracer.py)
- [compat/file_access_encrypted_v3.cpp](compat/file_access_encrypted_v3.cpp)
- [compat/file_access_encrypted_v3.h](compat/file_access_encrypted_v3.h)
- [config.py](config.py)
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



## Purpose and Scope

This document provides a comprehensive overview of the GDRE (Godot RE Tools) system architecture, detailing how the major components interact to enable reverse engineering and recovery of Godot Engine projects. GDRE is designed to extract, decompile, and recover assets from Godot project files (PCK archives, executables, and directories) across multiple engine versions.

GDRE is implemented as a C++ module for the Godot Engine, extending the engine's core capabilities with specialized reverse engineering logic while leveraging Godot's built-in resource management and UI frameworks.

## System Architecture Overview

GDRE follows a layered architecture with clear separation between user interfaces, core processing engines, and specialized subsystems. The system is designed to handle multiple Godot Engine versions through a comprehensive compatibility layer.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "User Interface Layer"
        GodotREEditor["GodotREEditor<br/>(editor/gdre_editor.cpp)"]
        MainCLI["gdre_main.gd<br/>(standalone/gdre_main.gd)"]
        StandaloneApp["GodotREEditorStandalone<br/>(gui/gdre_standalone.cpp)"]
    end
    
    subgraph "Core Processing Engine"
        ImportExporter["ImportExporter<br/>(utility/import_exporter.cpp)"]
        GDRESettings["GDRESettings<br/>(utility/gdre_settings.cpp)"]
        ResourceCompatLoader["ResourceCompatLoader<br/>(compat/resource_loader_compat.cpp)"]
    end
    
    subgraph "Specialized Processing"
        SceneExporter["SceneExporter<br/>(exporters/scene_exporter.cpp)"]
        TextureExporter["TextureExporter<br/>(exporters/texture_exporter.cpp)"] 
        GDScriptDecomp["GDScriptDecomp<br/>(bytecode system)"]
        TranslationExporter["TranslationExporter<br/>(exporters/translation_exporter.cpp)"]
        MonoDecomp["GodotMonoDecompWrapper<br/>(utility/godot_mono_decomp_wrapper.cpp)"]
    end
    
    subgraph "File Management"
        PckDumper["PckDumper<br/>(utility/pck_dumper.cpp)"]
        PckCreator["PckCreator<br/>(utility/pck_creator.cpp)"]
        GDREPackedData["GDREPackedData<br/>(utility/file_access_gdre.cpp)"]
    end
    
    subgraph "Compatibility Layer"
        ResourceCompatBinary["ResourceCompatBinary<br/>(compat/resource_compat_binary.cpp)"]
        TextureLoaderCompat["TextureLoaderCompat<br/>(compat/texture_loader_compat.cpp)"]
        BytecodeVersions["BytecodeVersions<br/>(bytecode/bytecode_versions.h)"]
    end
    
    GodotREEditor --> ImportExporter
    MainCLI --> ImportExporter
    StandaloneApp --> ImportExporter
    
    ImportExporter --> GDRESettings
    ImportExporter --> ResourceCompatLoader
    ImportExporter --> SceneExporter
    ImportExporter --> TextureExporter
    ImportExporter --> TranslationExporter
    ImportExporter --> MonoDecomp
    
    ResourceCompatLoader --> ResourceCompatBinary
    ResourceCompatLoader --> TextureLoaderCompat
    
    ImportExporter --> PckDumper
    ImportExporter --> PckCreator
    PckDumper --> GDREPackedData
    PckCreator --> GDREPackedData
    
    GDRESettings --> GDREPackedData
```

**Sources:** [utility/import_exporter.cpp:2-35](), [utility/gdre_settings.cpp:1-32](), [register_types.cpp:104-160](), [standalone/gdre_main.gd:1-10](), [utility/gdre_settings.h:15-20]()

## Core Processing Pipeline

The central processing flow in GDRE follows a well-defined pipeline that handles project loading, version detection, asset processing, and export operations.

### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        PCK["PCK Archives"]
        APK["APK Files"] 
        EXE["Embedded EXE"]
        DIR["Project Directories"]
    end
    
    subgraph "Project Loading"
        GDRESettings_load["GDRESettings::load_project<br/>(utility/gdre_settings.cpp:190)"]
        PackedData["GDREPackedData<br/>(utility/file_access_gdre.cpp)"]
        VersionDetection["Version Detection<br/>(utility/gdre_settings.cpp:124)"]
    end
    
    subgraph "Import Processing"
        ImportExporter_export["ImportExporter::export_imports<br/>(utility/import_exporter.cpp:179)"]
        ExportTokens["ExportToken Processing<br/>(utility/import_exporter.h:112)"]
    end
    
    subgraph "Asset Processing"
        ResourceRouter["Resource Type Router"]
        SceneExport["SceneExporter<br/>(exporters/scene_exporter.cpp)"]
        TextureExport["TextureExporter<br/>(exporters/texture_exporter.cpp)"]
        ScriptDecomp["GDScriptExporter<br/>(exporters/gdscript_exporter.cpp)"]
        CSharpDecomp["CSharpExporter<br/>(exporters/csharp_exporter.cpp)"]
    end
    
    subgraph "Output Generation"
        ProjectRecovery["Recovered Project"]
        AssetFiles["Converted Assets"]
        ExportReport["ImportExporterReport<br/>(utility/import_exporter.h:15)"]
    end
    
    PCK --> GDRESettings_load
    APK --> GDRESettings_load
    EXE --> GDRESettings_load
    DIR --> GDRESettings_load
    
    GDRESettings_load --> PackedData
    GDRESettings_load --> VersionDetection
    
    VersionDetection --> ImportExporter_export
    ImportExporter_export --> ExportTokens
    
    ExportTokens --> ResourceRouter
    ResourceRouter --> SceneExport
    ResourceRouter --> TextureExport
    ResourceRouter --> ScriptDecomp
    ResourceRouter --> CSharpDecomp
    
    SceneExport --> AssetFiles
    TextureExport --> AssetFiles
    ScriptDecomp --> AssetFiles
    CSharpDecomp --> AssetFiles
    
    ImportExporter_export --> ExportReport
    AssetFiles --> ProjectRecovery
```

**Sources:** [utility/gdre_settings.cpp:181-193](), [utility/import_exporter.cpp:179-186](), [utility/import_exporter.h:112-116](), [utility/gdre_settings.h:188-193]()

### Processing Pipeline Components

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `GDRESettings` | Singleton managing global state, version detection, and PCK mounting. | [utility/gdre_settings.cpp](), [utility/gdre_settings.h]() |
| `ImportExporter` | Orchestrates the recovery of assets, handling re-mapping and dependency resolution. | [utility/import_exporter.cpp](), [utility/import_exporter.h]() |
| `ImportInfo` | Structure holding metadata for a specific imported resource (e.g., source path, importer parameters). | [utility/import_info.cpp](), [utility/import_info.h]() |
| `ExportToken` | Internal structure used to pass work units to the multithreaded export pipeline. | [utility/import_exporter.h:112-116]() |

**Sources:** [utility/gdre_settings.h:20-47](), [utility/import_exporter.h:105-186](), [utility/import_info.h:68-82]()

## User Interface and CLI Integration

GDRE provides multiple entry points: a standalone Godot application, an editor plugin, and a headless command-line interface.

### UI Interaction Logic

The standalone application (`gdre_main.gd`) acts as a high-level controller, invoking the C++ singletons.

```mermaid
graph TD
    CLI["CLI / MainLoop<br/>(main/gdre_main_loop.cpp)"] --> GDRESettings_UI["GDRESettings"]
    Standalone["gdre_main.gd<br/>(standalone/gdre_main.gd)"] --> RecoverDialog["GDRERecoverDialog"]
    
    RecoverDialog -->|Confirmed| ExtractRecover["extract_and_recover<br/>(standalone/gdre_main.gd:119)"]
    
    ExtractRecover --> Dumper["PckDumper::pck_dump_to_dir"]
    ExtractRecover --> Exporter["ImportExporter::export_imports"]
    
    Exporter --> TaskManager["TaskManager<br/>(utility/task_manager.cpp)"]
```

**Sources:** [standalone/gdre_main.gd:112-171](), [main/gdre_main_loop.h](), [register_types.cpp:104-108]()

## Compatibility and File Abstraction

A core strength of GDRE is its ability to handle different Godot versions (2.x, 3.x, 4.x) and various file formats (PCK, APK, ZIP).

### File System and Version Detection
GDRE uses `GDREPackedData` to provide a virtual filesystem. Version detection is performed via heuristics in `GDRESettings`.

*   **Version Detection:** `GDRESettings::get_ver_major_from_dir()` checks for specific file signatures like `.stex` (v3) or `.ctex` (v4) [utility/gdre_settings.cpp:124-193]().
*   **PCK Loading:** `GDREPackedSource` handles searching for PCK magic numbers in executables (Windows PE or Unix ELF) [utility/gdre_packed_source.cpp:14-165]().
*   **Custom Decryption:** `CustomDecryptor` allows users to provide scripts for non-standard encryption schemes [utility/gdre_settings.h:91-92]().

### Compatibility Architecture

```mermaid
graph TB
    subgraph "Compatibility Loaders"
        RCL["ResourceCompatLoader<br/>(compat/resource_loader_compat.cpp)"]
        RCLB["ResourceFormatLoaderCompatBinary<br/>(compat/resource_compat_binary.cpp)"]
        RCLT["ResourceFormatLoaderCompatText<br/>(compat/resource_compat_text.cpp)"]
    end
    
    subgraph "Variant Support"
        VW["VariantWriterCompat<br/>(compat/variant_writer_compat.cpp)"]
        VD["VariantDecoderCompat<br/>(compat/variant_decoder_compat.cpp)"]
    end
    
    RCL --> RCLB
    RCL --> RCLT
    RCLB --> VD
    RCLT --> VW
```

**Sources:** [register_types.cpp:111-135](), [utility/gdre_settings.cpp:7-8]()

## Build System and Integration

GDRE is integrated into the Godot build system via `SCsub`. It includes specialized build steps for external dependencies:
*   **VTracer:** Rust-based SVG vectorizer [SCsub:166]().
*   **GodotMonoDecomp:** C# decompilation library built via NativeAOT [SCsub:173](), [build/mono_decomp.py:142-150]().
*   **SPIRV-Cross:** For shader transpilation [SCsub:66-108]().

**Sources:** [SCsub:1-204](), [build/mono_decomp.py:118-140]()

---

# Page: Core Systems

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

# Page: Import and Export Engine

# Import and Export Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/gdre_main_loop.cpp](main/gdre_main_loop.cpp)
- [main/gdre_main_loop.h](main/gdre_main_loop.h)
- [register_types.cpp](register_types.cpp)
- [standalone/gdre_main.gd](standalone/gdre_main.gd)
- [utility/gdre_settings.cpp](utility/gdre_settings.cpp)
- [utility/gdre_settings.h](utility/gdre_settings.h)
- [utility/import_exporter.cpp](utility/import_exporter.cpp)
- [utility/import_exporter.h](utility/import_exporter.h)
- [utility/import_info.cpp](utility/import_info.cpp)
- [utility/import_info.h](utility/import_info.h)
- [utility/task_manager.cpp](utility/task_manager.cpp)
- [utility/task_manager.h](utility/task_manager.h)

</details>



The Import and Export Engine is the core system responsible for project recovery and asset conversion in GDRE. This system takes Godot project files (PCK archives, executables, or directories) and converts their imported binary resources back to their original source formats, enabling users to recover editable project files from distributed games.

For information about specific export formats and converters, see [Export Systems](#5). For details about the underlying file system abstraction, see [File System Abstraction](#2.3).

## Overview

The Import and Export Engine consists of three primary components that work together to analyze and recover Godot projects:

- **ImportExporter**: The main processing engine that orchestrates the recovery workflow.
- **GDRESettings**: A singleton that manages global state, project metadata, and configuration.
- **ImportInfo**: A hierarchy of classes that represent import metadata for different Godot versions.

## Core Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["gdre_main.gd<br/>User Interface"]
        RecoveryDialog["GDRERecoverDialog<br/>Recovery UI"]
    end
    
    subgraph "Core Processing Engine"
        IE["ImportExporter<br/>Main Recovery Engine"]
        GS["GDRESettings<br/>Global State Singleton"]
        Report["ImportExporterReport<br/>Results Summary"]
    end
    
    subgraph "Import Metadata System"
        II["ImportInfo<br/>Base Class"]
        IIM["ImportInfoModern<br/>v3-v4 Imports"]
        IIV2["ImportInfov2<br/>v2 Imports"]
        IID["ImportInfoDummy<br/>Non-imports"]
        IIR["ImportInfoRemap<br/>Auto-converted"]
        IIE["ImportInfoGDExt<br/>Extensions"]
    end
    
    subgraph "Export System"
        EX["Exporter<br/>Export Registry"]
        SE["SceneExporter"]
        TE["TextureExporter"]
        OE["Other Exporters"]
    end
    
    UI --> IE
    RecoveryDialog --> IE
    IE --> GS
    IE --> Report
    IE --> EX
    
    GS --> II
    II --> IIM
    II --> IIV2
    II --> IID
    II --> IIR
    II --> IIE
    
    EX --> SE
    EX --> TE
    EX --> OE
    
    style IE fill:none
    style GS fill:none
```

Sources: [utility/import_exporter.h:105-186](), [utility/gdre_settings.h:20-200](), [utility/import_info.h:68-230](), [standalone/gdre_main.gd:155-170]()

## ImportExporter Class

The `ImportExporter` class serves as the main orchestrator for the project recovery process. It manages the conversion of imported binary resources back to their source formats [utility/import_exporter.cpp:179-182]().

### Core Functionality

The primary entry point is the `export_imports` method which performs the complete recovery workflow:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `export_imports` | Main recovery function | `Error` |
| `get_report` | Get recovery results | `Ref<ImportExporterReport>` |
| `reset` | Reset exporter state | `void` |

Sources: [utility/import_exporter.h:179-183]()

### Recovery Workflow

The export pipeline utilizes the `TaskManager` to handle resource conversion, splitting tasks into multithreaded and single-threaded groups based on the exporter's capabilities [utility/import_exporter.cpp:455-520]().

```mermaid
flowchart TD
    Start["export_imports()"] --> LoadCheck{"GDRESettings::is_pack_loaded()"}
    LoadCheck -->|No| Error["Return ERR_DOES_NOT_EXIST"]
    LoadCheck -->|Yes| GetFiles["Get import_files from GDRESettings"]
    
    GetFiles --> CheckFiles{"files.size() > 0"}
    CheckFiles -->|No| Warning["WARN_PRINT: No import files found"]
    CheckFiles -->|Yes| CreateTokens["Create ExportToken structures"]
    
    CreateTokens --> CheckMultithread{"supports_multithread?"}
    CheckMultithread -->|Yes| MTTokens["Add to multithreaded tokens"]
    CheckMultithread -->|No| STTokens["Add to single-threaded tokens"]
    
    MTTokens --> RunMT["TaskManager::add_group_task"]
    STTokens --> RunST["Process on current thread"]
    RunMT --> ProcessMT["_do_export() per token"]
    RunST --> ProcessST["_do_export() per token"]
    
    ProcessMT --> Finalize["Finalization Steps"]
    ProcessST --> Finalize
    
    Finalize --> SaveCache["save_filesystem_cache()"]
    SaveCache --> CreateReport["Generate ImportExporterReport"]
    CreateReport --> End["Return OK"]
    
    style Start fill:none
    style End fill:none
    style Error fill:none
```

Sources: [utility/import_exporter.cpp:387-711](), [utility/import_exporter.h:112-116](), [utility/task_manager.cpp:18-45]()

### Export Token Processing

Each resource to be exported is represented by an `ExportToken` structure that contains:

```cpp
struct ExportToken {
    Ref<ImportInfo> iinfo;           // Import metadata
    Ref<ExportReport> report;        // Export results
    bool supports_multithread;       // Threading capability
};
```

The `_do_export` method processes each token by calling the appropriate `Exporter::export_resource` and handling metadata rewriting via `rewrite_metadata` [utility/import_exporter.cpp:288-320]().

Sources: [utility/import_exporter.h:112-116]()

## GDRESettings Singleton

The `GDRESettings` class manages all global state for the GDRE application, including loaded projects, version heuristics, and bytecode synchronization [utility/gdre_settings.h:20-103]().

### Project Management

| Method | Purpose | Parameters |
|--------|---------|------------|
| `load_project` | Load PCK/APK/EXE/directory | `Vector<String> paths` |
| `unload_project` | Unload current project | None |
| `is_pack_loaded` | Check if project loaded | None |
| `get_import_files` | Get array of ImportInfo objects | `bool copy = false` |

Sources: [utility/gdre_settings.h:188-210]()

### Version Detection and Bytecode Sync

The system automatically detects Godot engine versions through multiple methods, including binary resource scanning and bytecode revision detection [utility/gdre_settings.cpp:738-866]().

```mermaid
graph TD
    LoadProject["GDRESettings::load_project()"] --> HasValidVersion{"has_valid_version()"}
    HasValidVersion -->|Yes| DetectBytecode["detect_bytecode_revision()"]
    HasValidVersion -->|No| GetVersionFromBin["get_version_from_bin_resources()"]
    
    GetVersionFromBin --> CheckBinaryResources["Scan .tres/.res files"]
    CheckBinaryResources --> TestBytecode["BytecodeTester heuristics"]
    TestBytecode --> CheckDir["get_ver_major_from_dir()"]
    CheckDir --> SetVersion["Set current_project->version"]
    
    DetectBytecode --> TestScripts["Test bytecode files"]
    TestScripts --> GuessFromVersion["Guess from engine version"]
    GuessFromVersion --> SetBytecodeRev["Set bytecode_revision"]
    
    SetVersion --> DetectBytecode
    SetBytecodeRev --> LoadConfig["load_project_config()"]
    LoadConfig --> LoadImports["load_import_files()"]
    LoadImports --> Complete["Project Ready"]
    
    style LoadProject fill:none
    style Complete fill:none
```

Sources: [utility/gdre_settings.cpp:501-653](), [utility/gdre_settings.cpp:659-731](), [utility/gdre_settings.h:145-147]()

## ImportInfo System

The `ImportInfo` class hierarchy represents import metadata for resources across different Godot versions [utility/import_info.h:68-108]().

### Class Hierarchy

| Class | Purpose | Godot Version |
|-------|---------|---------------|
| `ImportInfo` | Base abstract class | All |
| `ImportInfoModern` | Standard import files | v3.0+ |
| `ImportInfov2` | Legacy import metadata | v2.x |
| `ImportInfoDummy` | Non-imported resources | v3.0+ |
| `ImportInfoRemap` | Auto-converted exports | All |
| `ImportInfoGDExt` | GDExtension/GDNative | v3.0+ |

Sources: [utility/import_info.h:75-82](), [utility/import_info.cpp:210-230]()

### Import Metadata Loading

The engine determines the correct metadata handler based on file extension and engine version [utility/import_info.cpp:420-510]().

```mermaid
flowchart TD
    LoadFromFile["ImportInfo::load_from_file()"] --> CheckExt{"file.get_extension()"}
    
    CheckExt -->|".import"| CreateModern["new ImportInfoModern()"]
    CheckExt -->|".remap"| CreateRemap["new ImportInfoRemap()"]
    CheckExt -->|".gdextension/.gdnlib"| CreateGDExt["new ImportInfoGDExt()"]
    CheckExt -->|Other + ver >= 3| CreateDummy["new ImportInfoDummy()"]
    CheckExt -->|Other + ver < 3| CreateV2["new ImportInfov2()"]
    
    CreateModern --> LoadModern["_load() - Parse ConfigFile"]
    CreateRemap --> LoadRemap["_load() - Parse remap data"]
    CreateGDExt --> LoadGDExt["_load() - Parse extension config"]
    CreateDummy --> LoadDummy["_load() - Get ResourceInfo"]
    CreateV2 --> LoadV2["_load() - Parse v2 metadata"]
    
    ValidateFiles --> Return["Return ImportInfo"]
    
    style LoadFromFile fill:none
    style Return fill:none
```

Sources: [utility/import_info.cpp:230-256](), [utility/import_info.cpp:528-569]()

### Loss Type Detection

The system analyzes import parameters to determine if the original source can be recovered losslessly via `LossType` enums [utility/import_info.h:102-108]().

| Loss Type | Value | Description |
|-----------|-------|-------------|
| `LOSSLESS` | 0 | Can be recovered without quality loss |
| `STORED_LOSSY` | 1 | Stored with compression/quality loss |
| `IMPORTED_LOSSY` | 2 | Source format inherently lossy |
| `STORED_AND_IMPORTED_LOSSY` | 3 | Both stored and source are lossy |

Sources: [utility/import_info.h:102-108]()

## Integration Points

### Task Management Integration
The engine utilizes `TaskManager` to handle long-running export processes, providing progress feedback through `EditorProgressGDDC` [utility/task_manager.cpp:128-141](). It leverages the `WorkerThreadPool` for parallel execution of export tokens [utility/task_manager.cpp:27-35]().

### UI Integration
In the standalone application, `gdre_main.gd` orchestrates the extraction and recovery by calling `PckDumper` followed by `ImportExporter` [standalone/gdre_main.gd:134-156]().

Sources: [utility/task_manager.h:29-71](), [standalone/gdre_main.gd:119-170](), [utility/import_exporter.cpp:460-480]()

---

# Page: Resource Loading and Compatibility

# Resource Loading and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/config_file_compat.cpp](compat/config_file_compat.cpp)
- [compat/config_file_compat.h](compat/config_file_compat.h)
- [compat/input_event_parser_v2.h](compat/input_event_parser_v2.h)
- [compat/resource_compat_binary.cpp](compat/resource_compat_binary.cpp)
- [compat/resource_compat_binary.h](compat/resource_compat_binary.h)
- [compat/resource_compat_text.cpp](compat/resource_compat_text.cpp)
- [compat/resource_compat_text.h](compat/resource_compat_text.h)
- [compat/resource_import_metadatav2.cpp](compat/resource_import_metadatav2.cpp)
- [compat/resource_import_metadatav2.h](compat/resource_import_metadatav2.h)
- [compat/resource_loader_compat.cpp](compat/resource_loader_compat.cpp)
- [compat/resource_loader_compat.h](compat/resource_loader_compat.h)
- [compat/variant_decoder_compat.cpp](compat/variant_decoder_compat.cpp)
- [compat/variant_decoder_compat.h](compat/variant_decoder_compat.h)
- [compat/variant_writer_compat.cpp](compat/variant_writer_compat.cpp)
- [compat/variant_writer_compat.h](compat/variant_writer_compat.h)
- [utility/gd_parallel_hashmap.h](utility/gd_parallel_hashmap.h)
- [utility/std_allocator.h](utility/std_allocator.h)
- [utility/std_hash.h](utility/std_hash.h)

</details>



This document covers the `ResourceCompatLoader` system in GDRE Tools, which provides unified resource loading across different Godot Engine versions (2.x, 3.x, and 4.x). This system handles format differences, type mappings, and resource conversion to enable recovery of projects from any Godot version.

For information about the core project recovery engine, see [Import and Export Engine](2.1). For file system abstraction details, see [File System Abstraction](2.3).

## Purpose and Architecture

The compatibility system bridges the gap between different Godot Engine resource formats through a layered architecture of loaders, converters, and metadata tracking. It allows GDRE to load resources from older engine versions that the current running engine would otherwise reject.

### Core Class Hierarchy

```mermaid
classDiagram
    class ResourceCompatLoader {
        +static Ref~CompatFormatLoader~ loaders[MAX_LOADERS]
        +static Ref~ResourceCompatConverter~ converters[MAX_CONVERTERS]
        +static fake_load(path, type_hint) Ref~Resource~
        +static real_load(path, type_hint) Ref~Resource~
        +static custom_load(path, type_hint, load_type) Ref~Resource~
        +static get_loader_for_path(path, type_hint) Ref~CompatFormatLoader~
        +static get_converter_for_type(type, ver_major) Ref~ResourceCompatConverter~
    }
    
    class CompatFormatLoader {
        +custom_load(path, original_path, load_type) Ref~Resource~
        +get_resource_info(path) Ref~ResourceInfo~
        +handles_fake_load() bool
    }
    
    class ResourceCompatConverter {
        +convert(missing_resource, load_type, ver_major) Ref~Resource~
        +handles_type(type, ver_major) bool
    }
    
    class ResourceLoaderCompatBinary {
        +load() Error
        +parse_variant(r_v) Error
    }
    
    class ResourceLoaderCompatText {
        +_parse_resource() Error
        +_parse_sub_resource() Error
    }
    
    ResourceCompatLoader --> CompatFormatLoader : "manages array"
    ResourceCompatLoader --> ResourceCompatConverter : "manages array"
    CompatFormatLoader <|-- ResourceFormatLoaderCompatBinary
    CompatFormatLoader <|-- ResourceFormatLoaderCompatText
```
Sources: [compat/resource_loader_compat.h:12-25](), [compat/resource_loader_compat.h:82-89](), [compat/resource_compat_binary.h:43-145](), [compat/resource_compat_text.h:42-103]()

## Load Types and Workflow

The system supports multiple loading modes depending on whether full instantiation or just metadata extraction is required.

### Load Type Enumeration
Defined in `ResourceInfo::LoadType`:

| Load Type | Purpose | Behavior |
|-----------|---------|----------|
| `FAKE_LOAD` | Resource analysis without instantiation | Creates `MissingResource` or `FakeScript` objects |
| `NON_GLOBAL_LOAD` | Loading without global registration | Loads resources without caching in `ResourceCache` |
| `GLTF_LOAD` | 3D export pipeline | Specialized loading for scene export |
| `REAL_LOAD` | Full resource instantiation | Standard Godot resource loading via compat parsers |

Sources: [utility/resource_info.h:12-18](), [compat/resource_loader_compat.h:130-153]()

### Resource Loading Workflow

```mermaid
flowchart TD
    Start["ResourceCompatLoader::custom_load()"] --> GetLoader["get_loader_for_path()"]
    GetLoader --> CheckLoader{"Loader found?"}
    
    CheckLoader -->|No| CheckRealLoad{"is_real_load?"}
    CheckRealLoad -->|Yes| FallbackLoad["load_with_real_resource_loader()"]
    CheckRealLoad -->|No| Error["ERR_FILE_NOT_FOUND"]
    
    CheckLoader -->|Yes| CallLoader["loader->custom_load()"]
    
    CallLoader --> BinaryOrText["Binary/Text Parser"]
    BinaryOrText --> ProcessDeps["Process external dependencies"]
    ProcessDeps --> ProcessInt["Process internal resources"]
    ProcessInt --> ApplyConverters["Apply ResourceCompatConverter"]
    ApplyConverters --> Return["Return Ref<Resource>"]
```
Sources: [compat/resource_loader_compat.cpp:202-240](), [compat/resource_loader_compat.h:36-38]()

## Version Compatibility System

The system maintains extension-to-type mappings for different Godot versions to handle format evolution, specifically mapping legacy names (like `Matrix32` in v2) to modern equivalents.

### Extension Mapping
The system uses static vectors like `core_recognized_extensions_v3` to resolve what classes a file extension might represent across engine generations.

Sources: [compat/resource_loader_compat.cpp:32-80](), [compat/resource_loader_compat.cpp:128-161]()

### Version-Specific Format Handlers

| Format | Implementation | Description |
|--------|----------------|-------------|
| **Binary** | `ResourceLoaderCompatBinary` | Handles binary `.res`/`.scn`. Supports version 2 (64-bit float/int), version 3 (NodePath encoding), and version 4 (String IDs). |
| **Text** | `ResourceLoaderCompatText` | Handles `.tres`/`.tscn`. Uses `VariantParserCompat` to handle cross-version syntax. |
| **Config** | `ConfigFileCompat` | A compatibility wrapper for `project.godot` and `.import` files using compat variant writers. |

Sources: [compat/resource_compat_binary.cpp:108-116](), [compat/resource_compat_text.h:44-51](), [compat/config_file_compat.h:39-81]()

## Variant and Object Compatibility

### Variant Parsing
`VariantParserCompat` and `VariantDecoderCompat` handle the heavy lifting of translating serialized data into live `Variant` objects.

*   **V2/V3 String Mapping**: Translates legacy type names (e.g., `Matrix3` to `Basis`) using `get_variant_type_name_v2` and `get_variant_type_name_v3`.
*   **Object Instantiation**: Handles the `Object(Class, ...)` syntax in text resources, ensuring that missing classes are represented by `MissingResource`.

Sources: [compat/variant_decoder_compat.cpp:138-199](), [compat/variant_writer_compat.cpp:219-250]()

### Resource Conversion System
When a resource is loaded from an older version, it may be initially loaded as a `MissingResource`. The `ResourceCompatConverter` system then attempts to transform it into a modern engine-compatible resource.

```mermaid
flowchart LR
    MR["MissingResource (v2/v3 data)"] --> Conv["ResourceCompatConverter::convert()"]
    Conv --> NewRes["Live Resource (v4)"]
    NewRes --> SetMeta["set_compat_meta()"]
```
Sources: [compat/resource_loader_compat.h:155-160](), [compat/resource_loader_compat.cpp:588-605]()

## Integration Points

### ResourceInfo Metadata
The `ResourceInfo` class tracks compatibility metadata throughout the loading process, stored in the resource's metadata under the `__compat__` key.

| Field | Description |
|-------|-------------|
| `ver_major` / `ver_minor` | The Godot version the resource originated from. |
| `format_version` | The internal format version of the binary or text file. |
| `uid` | The Godot 4 Resource UID, if applicable. |

Sources: [utility/resource_info.h:25-46](), [compat/resource_compat_binary.cpp:943-965]()

### ConfigFile Compatibility
`ConfigFileCompat` is a critical utility for reading and writing `project.godot` files across versions. It mimics the standard `ConfigFile` but uses `VariantWriterCompat` to ensure that values are written in a format the target engine version expects.

Sources: [compat/config_file_compat.cpp:163-172](), [compat/config_file_compat.h:72-81]()

### Fake Scripting
To prevent crashes when loading scenes with missing scripts, the system uses `FakeScript`. This allows the resource loader to attach a "placeholder" script that preserves the original script's properties without executing code.

Sources: [compat/resource_loader_compat.h:130-150](), [compat/fake_script.h:11-20]()

---

# Page: File System Abstraction

# File System Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/file_access_encrypted_v3.cpp](compat/file_access_encrypted_v3.cpp)
- [compat/file_access_encrypted_v3.h](compat/file_access_encrypted_v3.h)
- [crypto/crypto_core_gdre.cpp](crypto/crypto_core_gdre.cpp)
- [crypto/crypto_core_gdre.h](crypto/crypto_core_gdre.h)
- [crypto/crypto_core_gdre_contexts.cpp](crypto/crypto_core_gdre_contexts.cpp)
- [crypto/crypto_core_gdre_contexts.h](crypto/crypto_core_gdre_contexts.h)
- [crypto/custom_decryptor.cpp](crypto/custom_decryptor.cpp)
- [crypto/custom_decryptor.h](crypto/custom_decryptor.h)
- [crypto/file_access_encrypted_custom.cpp](crypto/file_access_encrypted_custom.cpp)
- [crypto/file_access_encrypted_custom.h](crypto/file_access_encrypted_custom.h)
- [utility/diff_result.cpp](utility/diff_result.cpp)
- [utility/file_access_apk.cpp](utility/file_access_apk.cpp)
- [utility/file_access_apk.h](utility/file_access_apk.h)
- [utility/file_access_buffer.cpp](utility/file_access_buffer.cpp)
- [utility/file_access_buffer.h](utility/file_access_buffer.h)
- [utility/file_access_gdre.cpp](utility/file_access_gdre.cpp)
- [utility/file_access_gdre.h](utility/file_access_gdre.h)
- [utility/file_access_patched_gdre.cpp](utility/file_access_patched_gdre.cpp)
- [utility/file_access_patched_gdre.h](utility/file_access_patched_gdre.h)
- [utility/gdre_packed_source.cpp](utility/gdre_packed_source.cpp)
- [utility/gdre_packed_source.h](utility/gdre_packed_source.h)
- [utility/macros.h](utility/macros.h)

</details>



This document covers GDRE's file system abstraction layer that provides unified access to files across different storage formats including directories, PCK archives, APK files, and ZIP archives. The abstraction enables transparent file operations regardless of whether files are stored in the filesystem or packed within various archive formats.

For information about PCK file creation and extraction specifically, see [PCK File Management](#2.4). For details about resource loading and compatibility across Godot versions, see [Resource Loading and Compatibility](#2.2).

## Architecture Overview

GDRE's file system abstraction is built around a central `GDREPackedData` singleton that coordinates access to multiple pack sources through a unified interface. The system intercepts Godot's standard file access mechanisms and routes requests through its own abstraction layer.

### File System Abstraction Components

```mermaid
graph TB
    subgraph "File Access Layer"
        FAGDRE["FileAccessGDRE"]
        DAGDRE["DirAccessGDRE"]
        FAENC["FileAccessEncryptedCustom"]
        FAV3["FileAccessEncryptedv3"]
    end
    
    subgraph "Core Abstraction"
        GPD["GDREPackedData<br/>Singleton"]
        PF["PathFinder<br/>Path Resolution"]
    end
    
    subgraph "Pack Sources"
        DS["DirSource<br/>Directory Access"]
        GDPS["GDREPackedSource<br/>PCK Files"]
        APKS["APKArchive<br/>APK/ZIP Files"]
        DUM["DummySource<br/>Memory Files"]
        PCS["PackSourceCustom<br/>Scriptable Sources"]
    end
    
    subgraph "Native OS Access"
        FAOS["Platform FileAccess"]
        DAOS["Platform DirAccess"]
    end
    
    FAGDRE --> GPD
    DAGDRE --> GPD
    
    GPD --> DS
    GPD --> GDPS  
    GPD --> APKS
    GPD --> DUM
    GPD --> PCS
    
    FAGDRE --> PF
    DAGDRE --> PF
    
    FAGDRE --> FAOS
    DAGDRE --> DAOS
```

Sources: [utility/file_access_gdre.h:142-203](), [utility/file_access_gdre.h:55-76](), [utility/file_access_gdre.h:89-103](), [crypto/file_access_encrypted_custom.h:39-60](), [compat/file_access_encrypted_v3.h:39-60]()

## Core Abstraction Layer

### GDREPackedData Singleton

The `GDREPackedData` class serves as the central coordinator for all file system operations. It maintains a registry of available pack sources and provides unified access methods. It stores file information in a `HashMap` indexed by `PathMD5` for O(1) lookups.

| Component | Purpose | Key Entities |
|-----------|---------|-------------|
| `GDREPackedData` | Central file system coordinator | `files`, `delta_patches`, `file_map` |
| `PackedDir` | Directory tree structure | `subdirs`, `files` |
| `PathMD5` | Fast path lookup | `uint64_t a`, `uint64_t b` |
| `PackedFile` | Metadata for a packed entry | `offset`, `size`, `md5`, `encrypted` |

The singleton manages multiple pack sources simultaneously and provides path resolution with fallback mechanisms:

```mermaid
graph LR
    subgraph "GDREPackedData Path Resolution"
        PR["Path Request"] --> GPD["GDREPackedData::get_file"]
        GPD --> PM["PathMD5 Lookup"]
        PM --> PF["PackedData::PackedFile Found?"]
        PF -->|Yes| PS["PackSource::get_file()"]
        PF -->|No| FS["Filesystem Fallback"]
        PS --> FA["FileAccess Instance"]
        FS --> FA
    end
```

Sources: [utility/file_access_gdre.h:142-203](), [utility/file_access_gdre.h:105-123](), [utility/file_access_gdre.cpp:169-230]()

### FileAccessGDRE and DirAccessGDRE

`FileAccessGDRE` implements Godot's `FileAccess` interface while providing transparent access to packed files. It uses a proxy pattern to delegate operations to the appropriate underlying file access implementation.

Key features:
- **Transparent Proxying**: Routes operations to packed data or filesystem based on availability via `open_internal`.
- **Path Virtualization**: Handles `res://` and `user://` path prefixes.
- **Internal Resource Handling**: Special handling for internal GDRE files using `is_gdre_file()`.

`DirAccessGDRE` provides directory browsing capabilities across packed data sources. It maintains the directory structure in memory using the `PackedDir` hierarchy, allowing `get_next()` and `list_dir_begin()` to work even for files inside PCK/APK archives.

Sources: [utility/file_access_gdre.cpp:335-448](), [utility/file_access_gdre.cpp:529-826]()

## Pack Source System

GDRE supports multiple pack source types through the `PackSource` interface. 

### Executable and PCK Support (GDREPackedSource)

`GDREPackedSource` handles the standard Godot PCK format and embedded PCKs within executables (Windows PE, Unix ELF).

- **Executable Detection**: `is_executable()` and `get_exe_embedded_pck_info()` identify if a binary contains an embedded PCK.
- **Section Parsing**: `get_pck_section_info_windows()` and `get_pck_section_info_unix()` parse binary headers to locate the "pck" section.
- **Magic Number Validation**: `check_magic()` verifies the `PACK_HEADER_MAGIC` (0x43504447).

Sources: [utility/gdre_packed_source.cpp:167-175](), [utility/gdre_packed_source.cpp:120-165](), [utility/gdre_packed_source.cpp:23-104](), [utility/gdre_packed_source.h:33-43]()

### APK and ZIP Support (APKArchive)

The `APKArchive` class provides support for Android APK files and ZIP archives through minizip integration.

- **Minizip Integration**: Uses `unzOpen2_64` with custom `godot_open/read/seek` callbacks to read ZIP data from Godot `FileAccess` objects.
- **Manifest Parsing**: `get_manifest_info()` uses `axml_parser` to extract package names and Godot version strings from binary `AndroidManifest.xml`.
- **FileAccessAPK**: A specialized `FileAccess` implementation for reading individual entries from an open ZIP/APK handle.

Sources: [utility/file_access_apk.cpp:56-129](), [utility/file_access_apk.cpp:137-166](), [utility/file_access_apk.h:89-141]()

### Scriptable Pack Sources (PackSourceCustom)

`PackSourceCustom` allows developers to implement custom pack loading logic (e.g., for proprietary formats) via GDScript. It uses `GDVIRTUAL` macros to bridge C++ calls to script methods like `_try_open_pack` and `_get_file`.

Sources: [utility/file_access_gdre.cpp:63-116](), [utility/file_access_gdre.h:55-87]()

## Encryption and Compatibility Layers

### FileAccessEncryptedCustom

This class provides a flexible decryption layer that supports standard Godot AES-256 encryption as well as custom schemes through the `CustomDecryptor` interface.

- **Custom Decryptors**: `set_decryptor()` allows plugging in logic for non-standard encryption.
- **Unified Interface**: Implements `open_and_parse()` to handle header validation and buffer decryption into memory for fast access.

Sources: [crypto/file_access_encrypted_custom.h:39-130](), [crypto/custom_decryptor.h:7-25]()

### FileAccessEncryptedv3 Compatibility

`FileAccessEncryptedv3` is a compatibility layer for Godot 3.x style encrypted files. It handles the `ENCRYPTED_HEADER_MAGIC` (0x43454447) and provides the necessary decryption logic to read resources from older engine versions.

Sources: [compat/file_access_encrypted_v3.h:37-105]()

## Path Resolution Logic

The `PathFinder` system resolves virtual paths to physical locations on disk or within archives.

```mermaid
flowchart TD
    subgraph "Path Resolution Flow"
        IN["Path Input (res://path)"]
        GDR["is_gdre_file?"]
        PCK["GDREPackedData::has_path?"]
        REAL["Godot Native PackedData::has_path?"]
        DIR["DirSource::file_exists?"]
        
        IN --> GDR
        GDR -- Yes --> RES["GDRE Internal Path"]
        GDR -- No --> PCK
        PCK -- Yes --> VIRT["Virtual Pack Path"]
        PCK -- No --> REAL
        REAL -- Yes --> NATIVE["Native Godot Pack Path"]
        REAL -- No --> DIR
        DIR -- Yes --> DISK["Physical Disk Path"]
    end
```

Sources: [utility/file_access_gdre.cpp:1022-1091](), [utility/file_access_gdre.cpp:148-157]()

---

# Page: PCK File Management

# PCK File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gdre_custom_pack_source.gd](docs/gdre_custom_pack_source.gd)
- [utility/pack_info.cpp](utility/pack_info.cpp)
- [utility/pack_info.h](utility/pack_info.h)
- [utility/packed_file_info.cpp](utility/packed_file_info.cpp)
- [utility/packed_file_info.h](utility/packed_file_info.h)
- [utility/pck_creator.cpp](utility/pck_creator.cpp)
- [utility/pck_creator.h](utility/pck_creator.h)
- [utility/pck_dumper.cpp](utility/pck_dumper.cpp)
- [utility/pck_dumper.h](utility/pck_dumper.h)

</details>



The PCK File Management system handles extraction and creation of Godot PCK (package) archives. This system provides the core functionality for reading files from existing PCK archives and creating new ones, supporting various PCK formats across different Godot Engine versions.

For information about the unified file access abstraction that works with PCK files, see [File System Abstraction](#2.3). For details about the broader project recovery process that uses PCK file management, see [Import and Export Engine](#2.1).

## System Overview

The PCK File Management system consists of two primary components that work with `PackedFileInfo` objects to represent file metadata:

```mermaid
graph TB
    subgraph "PCK File Management"
        PD["PckDumper<br/>Archive Extraction"]
        PC["PckCreator<br/>Archive Creation"]
        PFI["PackedFileInfo<br/>File Metadata"]
    end
    
    subgraph "External Systems"
        GS["GDRESettings<br/>Global State"]
        TM["TaskManager<br/>Threading"]
        FA["FileAccess<br/>I/O Operations"]
    end
    
    subgraph "Input Sources"
        PCKF["PCK Archives"]
        EXEF["Embedded Executables"]
        DIRF["Directory Trees"]
    end
    
    subgraph "Operations"
        EXTRACT["File Extraction"]
        MD5CHECK["MD5 Verification"]
        CREATE["Archive Creation"]
        EMBED["EXE Embedding"]
    end
    
    PCKF --> PD
    EXEF --> PD
    PD --> PFI
    PC --> PFI
    DIRF --> PC
    
    PD --> EXTRACT
    PD --> MD5CHECK
    PC --> CREATE
    PC --> EMBED
    
    GS --> PD
    GS --> PC
    TM --> PD
    TM --> PC
    FA --> PD
    FA --> PC
```

Sources: [utility/pck_dumper.h:7-43](), [utility/pck_creator.h:9-89](), [utility/packed_file_info.h:8-79]()

## File Metadata Representation

The `PackedFileInfo` class represents metadata for files within PCK archives and serves as a wrapper around Godot's internal `PackedData::PackedFile` structure [utility/packed_file_info.h:18]().

| Property | Description | Method |
|----------|-------------|---------|
| Path | Normalized file path | `get_path()` |
| Raw Path | Original path from archive | `get_raw_path()` |
| Size | File size in bytes | `get_size()` |
| Offset | Byte offset in archive | `get_offset()` |
| MD5 Hash | File checksum | `get_md5()` |
| Encryption | Whether file is encrypted | `is_encrypted()` |
| Malformed | Whether path needed fixing | `is_malformed()` |

### Path Normalization
The `fix_path()` function [utility/packed_file_info.cpp:21-104]() handles malformed paths by:
- Removing leading `~`, `/`, or `./` [utility/packed_file_info.cpp:43-57]().
- Replacing invalid characters like `:`, `|`, `?`, `*`, and `"` with underscores [utility/packed_file_info.cpp:71-98]().
- Collapsing double slashes `//` [utility/packed_file_info.cpp:59-62]().

Sources: [utility/packed_file_info.h:9-75](), [utility/packed_file_info.cpp:18-104]()

## PCK Archive Extraction

The `PckDumper` class handles extracting files from PCK archives with support for MD5 verification and multithreaded operations.

```mermaid
graph TD
    subgraph "PckDumper Workflow"
        START["start extraction"]
        RESET["reset()"]
        GETFILES["get file list from GDRESettings"]
        MD5CHECK{"MD5 verification enabled?"}
        DOMD5["_do_md5_check()"]
        EXTRACT["_do_extract()"]
        COMPLETE["extraction complete"]
    end
    
    subgraph "Threading"
        TM["TaskManager"]
        MT["Multithreaded Tasks"]
    end
    
    subgraph "File Operations"
        FILEREAD["FileAccess::open()"]
        DIRWRITE["directory creation"]
        FILEWRITE["file writing"]
    end
    
    START --> RESET
    RESET --> GETFILES
    GETFILES --> MD5CHECK
    MD5CHECK -->|yes| DOMD5
    MD5CHECK -->|no| EXTRACT
    DOMD5 --> EXTRACT
    EXTRACT --> COMPLETE
    
    DOMD5 --> TM
    EXTRACT --> TM
    TM --> MT
    
    EXTRACT --> FILEREAD
    EXTRACT --> DIRWRITE  
    EXTRACT --> FILEWRITE
```

### MD5 Verification
`PckDumper` can verify the integrity of a loaded pack using `check_md5_all_files()` [utility/pck_dumper.cpp:26-30](). It utilizes `TaskManager::run_multithreaded_group_task` to perform parallel checks via `_do_md5_check` [utility/pck_dumper.cpp:83-90](). If a checksum fails, it marks the file and sets an `encryption_error` flag if the file was encrypted [utility/pck_dumper.cpp:20-22]().

### Extraction Logic
The `_do_extract` function [utility/pck_dumper.cpp:130-178]() handles the actual I/O:
1. Opens the source PCK file for reading [utility/pck_dumper.cpp:134]().
2. Ensures the target directory exists using `gdre::ensure_dir` [utility/pck_dumper.cpp:150]().
3. Streams data in 16KB chunks to the target file [utility/pck_dumper.cpp:166-171]().

Sources: [utility/pck_dumper.cpp:16-124](), [utility/pck_dumper.cpp:130-178](), [utility/pck_dumper.h:14-17]()

## PCK Archive Creation

The `PckCreator` class handles creating new PCK archives. It supports various Godot versions, encryption, and embedding the PCK into an existing executable.

### PCK Format Support
The creator handles specific header requirements for different Godot versions:
- **V2**: Includes flags and a 64-bit file base [docs/gdre_custom_pack_source.gd:73-75]().
- **V3/V4**: Introduces a directory offset written at the end of the header [docs/gdre_custom_pack_source.gd:86-88]().
- **Encryption**: Adds padding to blocks (16 bytes for hash, 8 for size, 16 for IV) [utility/pck_creator.cpp:102-111]().

### PCK Creation Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant PckCreator
    participant TaskManager
    participant FileAccess
    
    Client->>PckCreator: start_pck(path, version, encrypt)
    Client->>PckCreator: add_files(file_map)
    PckCreator->>TaskManager: run_multithreaded_group_task(_do_process_folder)
    TaskManager->>FileAccess: calculate MD5 for each file
    FileAccess-->>TaskManager: file metadata
    TaskManager-->>PckCreator: processing complete
    Client->>PckCreator: finish_pck()
    PckCreator->>TaskManager: run_multithreaded_group_task(_do_write_file)
    TaskManager->>FileAccess: write file data with padding
    FileAccess-->>TaskManager: write complete
    TaskManager-->>PckCreator: all files written
    PckCreator-->>Client: PCK created
```

### Key Creation Functions
- `start_pck()`: Initializes the creation parameters including version, encryption, and embedding targets [utility/pck_creator.cpp:130-142]().
- `_add_files()`: Scans the input files, calculates MD5s, and determines offsets within the future archive [utility/pck_creator.cpp:152-217]().
- `finish_pck()`: Writes the header, the file data, and the directory index [utility/pck_creator.cpp:235-238]().
- `_get_pad()`: Calculates the necessary alignment padding (defaulting to 32-byte alignment) [utility/pck_creator.cpp:92-100]().

Sources: [utility/pck_creator.cpp:38-88](), [utility/pck_creator.cpp:130-233](), [utility/pck_creator.h:64-89]()

## Integration with Core Systems

| System | Integration Point | Purpose |
|--------|------------------|---------|
| `GDRESettings` | `get_file_info_list()` | Retrieves the list of files currently loaded in the virtual filesystem [utility/pck_dumper.cpp:71](). |
| `TaskManager` | `run_multithreaded_group_task()` | Parallelizes MD5 checks and file writing/extraction [utility/pck_dumper.cpp:83](), [utility/pck_creator.cpp:170](). |
| `FileAccess` | `open()`, `get_buffer()` | Standard engine I/O for reading/writing raw data [utility/pck_dumper.cpp:134](), [utility/pck_creator.cpp:221](). |
| `FileAccessEncrypted` | `open_encrypted_file()` | Used when `encrypt` is enabled to wrap the file stream [docs/gdre_custom_pack_source.gd:26-29](). |

Sources: [utility/pck_dumper.cpp:58-90](), [utility/pck_creator.cpp:170-177](), [docs/gdre_custom_pack_source.gd:26-29]()

## Error Handling and Progress Reporting

Both `PckDumper` and `PckCreator` implement robust error handling:

- **Atomic Counters**: Thread-safe tracking of `completed_cnt`, `skipped_cnt`, and `broken_cnt` [utility/pck_dumper.h:14-16]().
- **Path Conflicts**: On Windows/macOS, `PckDumper` detects case-insensitive path collisions and renames files with a `_CONFLICT_` suffix [utility/pck_dumper.cpp:213-224]().
- **Encryption Detection**: If a file fails MD5 and is marked encrypted, the system flags a potential key mismatch [utility/pck_dumper.cpp:20-22]().

Sources: [utility/pck_dumper.h:14-16](), [utility/pck_dumper.cpp:20-24](), [utility/pck_dumper.cpp:213-224]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [editor/gdre_cmp_dlg.cpp](editor/gdre_cmp_dlg.cpp)
- [editor/gdre_cmp_dlg.h](editor/gdre_cmp_dlg.h)
- [editor/gdre_dec_dlg.cpp](editor/gdre_dec_dlg.cpp)
- [editor/gdre_dec_dlg.h](editor/gdre_dec_dlg.h)
- [editor/gdre_editor.cpp](editor/gdre_editor.cpp)
- [editor/gdre_editor.h](editor/gdre_editor.h)
- [editor/gdre_enc_key.cpp](editor/gdre_enc_key.cpp)
- [editor/gdre_enc_key.h](editor/gdre_enc_key.h)
- [editor/gdre_npck_dlg.cpp](editor/gdre_npck_dlg.cpp)
- [editor/gdre_npck_dlg.h](editor/gdre_npck_dlg.h)
- [editor/gdre_pck_dlg.cpp](editor/gdre_pck_dlg.cpp)
- [editor/gdre_pck_dlg.h](editor/gdre_pck_dlg.h)
- [standalone/gdre_child_dialog.gd](standalone/gdre_child_dialog.gd)
- [standalone/gdre_compile.tscn](standalone/gdre_compile.tscn)
- [standalone/gdre_decompile.tscn](standalone/gdre_decompile.tscn)
- [standalone/gdre_export_report.gd](standalone/gdre_export_report.gd)
- [standalone/gdre_export_report.tscn](standalone/gdre_export_report.tscn)
- [standalone/gdre_file_tree.gd](standalone/gdre_file_tree.gd)
- [standalone/gdre_main.tscn](standalone/gdre_main.tscn)
- [standalone/gdre_new_pck.gd](standalone/gdre_new_pck.gd)
- [standalone/gdre_new_pck.tscn](standalone/gdre_new_pck.tscn)
- [standalone/gdre_patch_pck.gd](standalone/gdre_patch_pck.gd)
- [standalone/gdre_patch_pck.tscn](standalone/gdre_patch_pck.tscn)
- [standalone/gdre_patch_translation.gd](standalone/gdre_patch_translation.gd)
- [standalone/gdre_patch_translation.tscn](standalone/gdre_patch_translation.tscn)
- [standalone/gdre_recover.gd](standalone/gdre_recover.gd)
- [standalone/gdre_recover.tscn](standalone/gdre_recover.tscn)

</details>



This document covers the three primary user interface modes available in GDRE: the main editor GUI integration, the standalone application, and the command line interface. These interfaces provide different ways to access GDRE's reverse engineering capabilities depending on user needs and deployment scenarios.

For information about the core processing systems that these interfaces interact with, see [Core Systems](#2). For details about specific export functionality accessed through these interfaces, see [Export Systems](#5).

## Interface Architecture Overview

GDRE provides a multi-modal interface architecture that allows users to access the same core functionality through different interaction paradigms:

```mermaid
graph TB
    subgraph "User Interface Layer"
        GUI["GodotREEditor<br/>Editor Integration"]
        SA["GodotREEditorStandalone<br/>Standalone Application"]
        CLI["GDREMainLoop<br/>Command Line Interface"]
    end
    
    subgraph "Dialog System"
        RD["GDRERecoverDialog<br/>Project Recovery"]
        PD["PackDialog<br/>PCK Explorer"]
        SD["ScriptDecompDialog<br/>Script Decompilation"]
        CD["ScriptCompDialog<br/>Script Compilation"]
        NPD["NewPackDialog<br/>PCK Creation"]
        ED["EncKeyDialog<br/>Encryption Keys"]
    end
    
    subgraph "UI Components"
        FT["GDREFileTree<br/>File Browser"]
        RP["GdreResourcePreview<br/>Resource Preview"]
        ER["GdreExportReport<br/>Results Display"]
        PG["GDREProgressDialog<br/>Progress Tracking"]
    end
    
    subgraph "Core Backend"
        IE["ImportExporter<br/>Processing Engine"]
        GS["GDRESettings<br/>Global State"]
        PDump["PckDumper<br/>PCK Operations"]
    end
    
    GUI --> RD
    GUI --> PD
    GUI --> SD
    GUI --> CD
    GUI --> NPD
    GUI --> ED
    
    SA --> RD
    SA --> FT
    SA --> RP
    SA --> ER
    
    CLI --> IE
    CLI --> GS
    CLI --> PDump
    
    RD --> FT
    RD --> RP
    PD --> FT
    
    RD --> IE
    PD --> PDump
    SD --> IE
    CD --> IE
    NPD --> IE
    
    GUI --> PG
    SA --> PG
```

Sources: [editor/gdre_editor.h:66-105](), [standalone/gdre_recover.gd:1-25](), [standalone/gdre_main.tscn:26-35]()

## Dialog System Integration

The interface layer is built around a comprehensive dialog system that provides specialized workflows for different operations:

```mermaid
graph LR
    subgraph "Core Dialogs"
        REC["GDRERecoverDialog<br/>Project Recovery"]
        PCK["PackDialog<br/>PCK Explorer"]  
        NPCK["NewPackDialog<br/>PCK Creation"]
        KEY["EncKeyDialog<br/>Encryption Setup"]
    end
    
    subgraph "Script Operations"
        DECOMP["ScriptDecompDialog<br/>Decompile GDScript"]
        COMP["ScriptCompDialog<br/>Compile GDScript"]
    end
    
    subgraph "File Operations"  
        BIN2TXT["_res_bin_2_txt_process<br/>Resource Conversion"]
        TXT2BIN["_res_txt_2_bin_process<br/>Resource Conversion"]
        STEX2PNG["_res_stex_2_png_request<br/>Texture Export"]
        AUDIO["_res_smpl_2_wav_process<br/>Audio Export"]
    end
    
    subgraph "Results"
        REPORT["GdreExportReport<br/>Operation Results"]
        RESULT["ResultDialog<br/>Status Messages"]
        OVERWRITE["OverwriteDialog<br/>File Conflicts"]
    end
    
    REC --> REPORT
    PCK --> REPORT
    DECOMP --> RESULT
    COMP --> RESULT
    BIN2TXT --> RESULT
    TXT2BIN --> RESULT
    STEX2PNG --> RESULT
    AUDIO --> RESULT
    
    KEY --> REC
    KEY --> PCK
    KEY --> DECOMP
    KEY --> COMP
```

Sources: [editor/gdre_editor.h:108-142](), [editor/gdre_pck_dlg.cpp:15-115](), [editor/gdre_dec_dlg.cpp:19-101](), [editor/gdre_cmp_dlg.cpp:1-50]()

## Main Editor GUI

The `GodotREEditor` class provides seamless integration with the Godot Editor through a menu-based interface. This integration allows developers to access GDRE functionality directly within their normal Godot workflow. For details, see [Main Editor GUI](#3.1).

### Menu Structure

The editor integration provides a `MenuButton` with several `MenuOptions` for quick access to tools:

| Option | Purpose |
|--------------|---------|
| `MENU_ONE_CLICK_UNEXPORT` | Automated project recovery |
| `MENU_CREATE_PCK` | Opens `NewPackDialog` for archive creation |
| `MENU_EXT_PCK` | Opens `PackDialog` for archive exploration |
| `MENU_DECOMP_GDS` | Batch GDScript decompilation |
| `MENU_KEY` | Opens `EncKeyDialog` for setting AES keys |

Sources: [editor/gdre_editor.h:156-172](), [editor/gdre_editor.cpp:160-206]()

## Standalone Application

The standalone application provides a complete self-contained interface for GDRE operations, implemented primarily in GDScript. This interface is designed for users who need GDRE functionality without the full Godot Editor. For details, see [Standalone Application](#3.2).

### Recovery Interface

The main recovery dialog (`GDRERecoverDialog`) serves as the primary entry point for project recovery operations, featuring a `GDREFileTree` and `GdreResourcePreview`.

Sources: [standalone/gdre_recover.gd:1-15](), [standalone/gdre_recover.tscn:172-182]()

### File Tree Component

The `GDREFileTree` class provides an advanced tree interface for file management, supporting sorting by name or size (`SortType`) and displaying status icons for encrypted or broken files.

Sources: [standalone/gdre_file_tree.gd:3-23](), [standalone/gdre_file_tree.gd:159-172]()

### PCK Patching Interface

The `GDREPatchPCK` dialog allows users to modify existing PCK archives by mapping external files to internal `res://` paths.

Sources: [standalone/gdre_patch_pck.gd:41-43](), [standalone/gdre_patch_pck.gd:157-160]()

## Command Line Interface

The command line interface provides batch processing capabilities for automated workflows. It is handled by the `GDREMainLoop` entry point, which processes arguments for headless operation. For details, see [Command Line Interface](#3.3).

### CLI Operations

- `--recover`: Full project recovery from a PCK/EXE.
- `--extract`: Simple file extraction.
- `--decompile`: Batch GDScript decompilation.
- `--pck-create`: Create a PCK from a directory.

Sources: [standalone/gdre_new_pck.gd:174-175]() (Refers to `GDREMainLoop`)

## Progress and Feedback Systems

All interfaces share common progress tracking and user feedback mechanisms.

### Progress Dialog System

The `GDREProgressDialog` class provides standardized progress reporting. In the editor, it is instantiated as `pdialog_singleton`.

Sources: [editor/gdre_editor.cpp:151-152](), [editor/gdre_editor.h:71]()

### Result Reporting

Result reporting uses the `GdreExportReport` and `ResultDialog` classes to provide:
- Success/failure status.
- Detailed operation logs via `GDRELogger`.
- Recommended Godot version for recovered projects.

Sources: [standalone/gdre_export_report.gd:157-170](), [editor/gdre_editor.cpp:59-76]()

---

# Page: Main Editor GUI

# Main Editor GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [editor/gdre_cmp_dlg.cpp](editor/gdre_cmp_dlg.cpp)
- [editor/gdre_cmp_dlg.h](editor/gdre_cmp_dlg.h)
- [editor/gdre_dec_dlg.cpp](editor/gdre_dec_dlg.cpp)
- [editor/gdre_dec_dlg.h](editor/gdre_dec_dlg.h)
- [editor/gdre_editor.cpp](editor/gdre_editor.cpp)
- [editor/gdre_editor.h](editor/gdre_editor.h)
- [editor/gdre_enc_key.cpp](editor/gdre_enc_key.cpp)
- [editor/gdre_enc_key.h](editor/gdre_enc_key.h)
- [editor/gdre_npck_dlg.cpp](editor/gdre_npck_dlg.cpp)
- [editor/gdre_npck_dlg.h](editor/gdre_npck_dlg.h)
- [editor/gdre_pck_dlg.cpp](editor/gdre_pck_dlg.cpp)
- [editor/gdre_pck_dlg.h](editor/gdre_pck_dlg.h)
- [gui/find_replace_bar.cpp](gui/find_replace_bar.cpp)
- [gui/find_replace_bar.h](gui/find_replace_bar.h)
- [gui/gdre_audio_stream_preview.cpp](gui/gdre_audio_stream_preview.cpp)
- [gui/gdre_audio_stream_preview.h](gui/gdre_audio_stream_preview.h)
- [gui/gdre_progress.cpp](gui/gdre_progress.cpp)
- [gui/gdre_progress.h](gui/gdre_progress.h)
- [gui/gdre_standalone.cpp](gui/gdre_standalone.cpp)
- [gui/gdre_standalone.h](gui/gdre_standalone.h)
- [gui/gdre_window.cpp](gui/gdre_window.cpp)
- [gui/gdre_window.h](gui/gdre_window.h)
- [gui/gui_icons.cpp](gui/gui_icons.cpp)
- [gui/gui_icons.h](gui/gui_icons.h)
- [gui/mesh_previewer.cpp](gui/mesh_previewer.cpp)
- [gui/scene_previewer.cpp](gui/scene_previewer.cpp)
- [gui/scene_previewer.h](gui/scene_previewer.h)
- [gui/texture_previewer.cpp](gui/texture_previewer.cpp)
- [icons/CaseSensitive.svg](icons/CaseSensitive.svg)
- [icons/WholeWord.svg](icons/WholeWord.svg)
- [utility/diff_result.h](utility/diff_result.h)
- [utility/gdre_logger.cpp](utility/gdre_logger.cpp)
- [utility/gdre_logger.h](utility/gdre_logger.h)

</details>



This document covers the main graphical user interface system of GDRE, implemented through the `GodotREEditor` class and its associated dialog components. The Main Editor GUI provides the primary user interaction layer for reverse engineering operations, project recovery, and file conversion tasks.

For information about the standalone application interface, see [Standalone Application](3.2). For command-line usage, see [Command Line Interface](3.3).

## Purpose and Architecture

The Main Editor GUI serves as the central interface for GDRE operations, providing both integrated Godot editor plugin functionality and standalone application support. The system is built around a menu-driven interface with specialized dialogs for different types of operations.

### GUI Component Architecture
The following diagram illustrates the relationship between the main controller class and the various specialized dialogs and file selection components.

```mermaid
graph TB
    subgraph "Main GUI Controller [editor/gdre_editor.h]"
        GRE["GodotREEditor<br/>(Singleton)"]
    end
    
    subgraph "Menu System [scene/gui/menu_button.h]"
        MB["MenuButton"]
        PM["PopupMenu"]
        MO["MenuOptions<br/>(Enum)"]
    end
    
    subgraph "Dialog System"
        PD["PackDialog [editor/gdre_pck_dlg.h]<br/>(PCK Explorer)"]
        SDD["ScriptDecompDialog [editor/gdre_dec_dlg.h]<br/>(Decompile)"]
        SCD["ScriptCompDialog [editor/gdre_cmp_dlg.h]<br/>(Compile)"]
        NPD["NewPackDialog [editor/gdre_npck_dlg.h]<br/>(Create PCK)"]
        EKD["EncKeyDialog [editor/gdre_enc_key.h]<br/>(Encryption)"]
        RD["ResultDialog [editor/gdre_editor.h]<br/>(Results)"]
        OD["OverwriteDialog [editor/gdre_editor.h]<br/>(Confirmation)"]
    end
    
    subgraph "File Dialogs [scene/gui/file_dialog.h]"
        PFS["pck_file_selection"]
        PSF["pck_source_folder"]
        PSFS["pck_save_file_selection"]
        BFS["bin_res_file_selection"]
        TFS["txt_res_file_selection"]
        STFS["stex_file_selection"]
        OFS["ostr_file_selection"]
        SMFS["smpl_file_selection"]
    end
    
    GRE --> MB
    MB --> PM
    PM --> MO
    
    GRE --> PD
    GRE --> SDD
    GRE --> SCD
    GRE --> NPD
    GRE --> EKD
    GRE --> RD
    GRE --> OD
    
    GRE --> PFS
    GRE --> PSF
    GRE --> PSFS
    GRE --> BFS
    GRE --> TFS
    GRE --> STFS
    GRE --> OFS
    GRE --> SMFS
```
Sources: [editor/gdre_editor.h:67-101](), [editor/gdre_editor.cpp:148-240]()

## Core Components

### GodotREEditor Class

The `GodotREEditor` class serves as the main controller for the GUI system, implemented as a singleton that manages all user interface components and coordinates with core GDRE systems. It handles the initialization of all sub-dialogs and connects their signals to processing logic.

| Component | Type | Purpose |
|-----------|------|---------|
| `singleton` | `GodotREEditor*` | Global access to editor instance [editor/gdre_editor.cpp:55]() |
| `editor` | `EditorNode*` | Integration with Godot editor (when available) [editor/gdre_editor.h:70]() |
| `ne_parent` | `Control*` | Parent control for UI elements [editor/gdre_editor.h:73]() |
| `pdialog_singleton`| `GDREProgressDialog*` | Progress tracking for long-running tasks [editor/gdre_editor.h:71]() |

Sources: [editor/gdre_editor.h:67-188](), [editor/gdre_editor.cpp:139-155]()

### Menu System

The menu system provides organized access to all GDRE functionality. The options are defined in the `MenuOptions` enum.

**Menu Options [editor/gdre_editor.h:156-172]():**
- `MENU_ONE_CLICK_UNEXPORT`: Full project recovery from a PCK/Exe.
- `MENU_CREATE_PCK`: Opens the PCK creation dialog.
- `MENU_EXT_PCK`: Opens the PCK explorer for extraction.
- `MENU_DECOMP_GDS`: GDScript decompilation interface.
- `MENU_CONV_TO_TXT` / `MENU_CONV_TO_BIN`: Binary/Text resource conversion.
- `MENU_KEY`: Encryption key entry.

Sources: [editor/gdre_editor.h:156-172](), [editor/gdre_editor.cpp:317-401]()

## Dialog Components

### PackDialog - PCK Explorer
The `PackDialog` (PCK Explorer) allows users to browse the contents of a packed file. It uses a `Tree` control to represent the virtual file system of the PCK.

**Implementation Details:**
- **File Listing**: Files are added via `add_file()`, which builds a directory tree using a `HashMap<TreeItem *, HashMap<String, TreeItem *>>` named `fullpath` to track parent-child relationships [editor/gdre_pck_dlg.h:30]().
- **Extraction Modes**: Users can choose between "Extract only" (raw files) or "Full Recovery" (reconstructing the project) [editor/gdre_pck_dlg.cpp:75-84]().
- **Validation**: `_validate_selection()` ensures a destination is selected and files are checked before allowing extraction [editor/gdre_pck_dlg.cpp:337-369]().

Sources: [editor/gdre_pck_dlg.h:22-81](), [editor/gdre_pck_dlg.cpp:15-115]()

### Script Processing Dialogs
These dialogs facilitate bulk processing of GDScript files.

| Dialog | Class | Target Files | Source |
|--------|-------|--------------|--------|
| **Decompile** | `ScriptDecompDialog` | `.gdc`, `.gde` | [editor/gdre_dec_dlg.cpp:19]() |
| **Compile** | `ScriptCompDialog` | `.gd` | [editor/gdre_cmp_dlg.cpp:18]() |

Both dialogs include a `scrver` `OptionButton` populated from `GDScriptDecompVersion::get_decomp_versions()` to allow the user to specify the target bytecode version [editor/gdre_dec_dlg.cpp:67-73]().

### NewPackDialog - PCK Creation
The `NewPackDialog` provides an interface for the `PckCreator` utility.

- **Version Control**: Users can specify PCK version (0, 1, or 2) corresponding to Godot 2.x, 3.x, and 4.x [editor/gdre_npck_dlg.cpp:24-30]().
- **Encryption**: Supports directory encryption and inclusion/exclusion filters for Godot 4.x PCKs [editor/gdre_npck_dlg.cpp:58-79]().
- **Embedding**: Option to embed the PCK into an existing executable binary [editor/gdre_npck_dlg.cpp:93-107]().

Sources: [editor/gdre_npck_dlg.h:23-67](), [editor/gdre_npck_dlg.cpp:17-117]()

## Progress and Logging Integration

The GUI provides real-time feedback for long-running operations like project extraction or script decompilation.

### Task Flow and Progress Redirection
```mermaid
sequenceDiagram
    participant GE as GodotREEditor
    participant IE as ImportExporter
    participant PD as GDREProgressDialog
    participant GL as GDRELogger
    participant ST as Standalone (GodotREEditorStandalone)

    GE->>IE: export_imports()
    IE->>PD: add_task(name, label, steps)
    loop Processing
        IE->>PD: task_step(name, state, step)
        PD->>PD: _update_ui() / iteration()
    end
    IE->>GL: logv("Message")
    GL->>ST: write_log_message(str)
    ST->>ST: flush_log_message_buffer()
    IE->>PD: end_task(name)
```
Sources: [gui/gdre_progress.cpp:140-146](), [utility/gdre_logger.cpp:81-83](), [gui/gdre_standalone.cpp:21-37]()

### GDRELogger GUI Integration
In GUI mode, `GDRELogger::logv` redirects messages to the `GodotREEditorStandalone` singleton via `write_log_message()` [utility/gdre_logger.cpp:81-83](). The standalone editor maintains a `log_message_buffer` (a `StaticParallelQueue`) to prevent thread contention when background tasks log messages [gui/gdre_standalone.cpp:28-30](). These messages are periodically flushed to a `RichTextLabel` in the main window [gui/gdre_standalone.cpp:62-98]().

Sources: [utility/gdre_logger.cpp:8-14](), [utility/gdre_logger.cpp:28-106](), [gui/gdre_standalone.cpp:21-37]()

## Dialog Management Utilities
The `GDREWindow` and `GDREAcceptDialogBase` classes provide static and member helpers for standardizing dialog behavior, specifically handling window autoscaling based on the `GDRESettings::get_auto_display_scale()` [gui/gdre_window.cpp:52-76]().

- **`popup_box`**: A universal helper to reparent and display `AcceptDialog` or `ConfirmationDialog` instances with custom callbacks [gui/gdre_window.cpp:10-50]().
- **Autoscaling**: Ensures that UI elements are properly scaled on high-DPI displays by overriding the content scale factor and minimum size [gui/gdre_window.cpp:57-68]().

Sources: [gui/gdre_window.h:11-65](), [gui/gdre_window.cpp:10-50]()

---

# Page: Standalone Application

# Standalone Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/texture_previewer.h](gui/texture_previewer.h)
- [standalone/gdre_child_dialog.gd](standalone/gdre_child_dialog.gd)
- [standalone/gdre_code_highlighter.tres](standalone/gdre_code_highlighter.tres)
- [standalone/gdre_comp_decomp.gd](standalone/gdre_comp_decomp.gd)
- [standalone/gdre_compile.gd](standalone/gdre_compile.gd)
- [standalone/gdre_compile.tscn](standalone/gdre_compile.tscn)
- [standalone/gdre_config_dialog.gd](standalone/gdre_config_dialog.gd)
- [standalone/gdre_config_dialog.tscn](standalone/gdre_config_dialog.tscn)
- [standalone/gdre_csharp_highlighter.tres](standalone/gdre_csharp_highlighter.tres)
- [standalone/gdre_decompile.gd](standalone/gdre_decompile.gd)
- [standalone/gdre_decompile.gd.uid](standalone/gdre_decompile.gd.uid)
- [standalone/gdre_decompile.tscn](standalone/gdre_decompile.tscn)
- [standalone/gdre_export_report.gd](standalone/gdre_export_report.gd)
- [standalone/gdre_export_report.tscn](standalone/gdre_export_report.tscn)
- [standalone/gdre_file_tree.gd](standalone/gdre_file_tree.gd)
- [standalone/gdre_gdresource_highlighter.tres](standalone/gdre_gdresource_highlighter.tres)
- [standalone/gdre_gdshader_highlighter.tres](standalone/gdre_gdshader_highlighter.tres)
- [standalone/gdre_globals.gd](standalone/gdre_globals.gd)
- [standalone/gdre_globals.gd.uid](standalone/gdre_globals.gd.uid)
- [standalone/gdre_icons/gdre_FileBrowse.svg](standalone/gdre_icons/gdre_FileBrowse.svg)
- [standalone/gdre_icons/gdre_GuiTabMenuHl.svg](standalone/gdre_icons/gdre_GuiTabMenuHl.svg)
- [standalone/gdre_main.tscn](standalone/gdre_main.tscn)
- [standalone/gdre_new_pck.gd](standalone/gdre_new_pck.gd)
- [standalone/gdre_new_pck.tscn](standalone/gdre_new_pck.tscn)
- [standalone/gdre_patch_pck.gd](standalone/gdre_patch_pck.gd)
- [standalone/gdre_patch_pck.tscn](standalone/gdre_patch_pck.tscn)
- [standalone/gdre_patch_translation.gd](standalone/gdre_patch_translation.gd)
- [standalone/gdre_patch_translation.tscn](standalone/gdre_patch_translation.tscn)
- [standalone/gdre_recover.gd](standalone/gdre_recover.gd)
- [standalone/gdre_recover.tscn](standalone/gdre_recover.tscn)
- [standalone/gdre_resource_preview.gd](standalone/gdre_resource_preview.gd)
- [standalone/gdre_resource_preview.gd.uid](standalone/gdre_resource_preview.gd.uid)
- [standalone/gdre_resource_preview.tscn](standalone/gdre_resource_preview.tscn)
- [standalone/gdre_text_editor.gd](standalone/gdre_text_editor.gd)
- [standalone/gdre_theme.tres](standalone/gdre_theme.tres)
- [standalone/project.godot](standalone/project.godot)
- [utility/gdre_config.cpp](utility/gdre_config.cpp)
- [utility/gdre_config.h](utility/gdre_config.h)

</details>



This page documents the standalone GDRE application, which provides a graphical user interface for reverse engineering Godot projects. The standalone application serves as the primary user interface for GDRE's core functionality including project recovery, PCK manipulation, resource previewing, and configuration.

## Application Architecture

The standalone application is built using Godot's native UI system and follows a modular dialog-based architecture. The main application window, defined in `gdre_main.tscn`, hosts various specialized dialogs and a central logging interface.

### Main Window Structure

```mermaid
graph TB
    subgraph "Main Application Window [standalone/gdre_main.tscn]"
        Main["GodotREEditorStandalone<br/>gdre_main.gd"]
        Menu["MenuContainer<br/>REToolsMenu"]
        Log["log_window<br/>RichTextLabel"]
    end
    
    subgraph "Core Dialogs"
        Recover["GDRERecoverDialog<br/>gdre_recover.gd"]
        PatchPCK["GDREPatchPCK<br/>gdre_patch_pck.gd"]
        NewPCK["GDRENewPck<br/>gdre_new_pck.gd"]
        Report["GdreExportReport<br/>gdre_export_report.gd"]
        Config["GDREConfigDialog<br/>gdre_config_dialog.gd"]
    end
    
    subgraph "Shared Components"
        FileTree["GDREFileTree<br/>gdre_file_tree.gd"]
        Preview["GDREResourcePreview<br/>gdre_resource_preview.gd"]
        Theme["gdre_theme.tres<br/>UI Theme"]
    end
    
    Main --> Recover
    Main --> PatchPCK
    Main --> NewPCK
    Main --> Report
    Main --> Config
    
    Recover --> FileTree
    Recover --> Preview
    PatchPCK --> FileTree
    
    Main --> Theme
```

Sources: [standalone/gdre_main.tscn:26-163](), [standalone/gdre_main.gd:1-end](), [standalone/gdre_recover.tscn:20-27](), [standalone/gdre_patch_pck.tscn:8-17]()

## Project Recovery Dialog

The `GDRERecoverDialog` is the central interface for extracting and recovering assets from Godot packed files. It supports two primary modes: "Extract Only" (simple file extraction) and "Full Recovery" (reconstruction of the original project structure).

### Key Features and Implementation
- **File Selection**: Uses `GDREFileTree` to display the contents of the loaded project with checkbox selection [standalone/gdre_recover.gd:5-36]().
- **Output Naming**: Implements `get_output_file_name` to handle different directory structures: `FLAT`, `RELATIVE_HIERARCHICAL`, and `ABSOLUTE_HIERARCHICAL` [standalone/gdre_recover.gd:129-139]().
- **Scene/Mesh Conversion**: Allows users to specify export formats (e.g., `tscn`, `glb`, `obj`) via `_export_scene` and `_export_mesh` [standalone/gdre_recover.gd:142-206]().
- **GDExtension Detection**: Automatically checks for GDExtension plugins and prompts the user to download compatible versions [standalone/gdre_recover.tscn:51-59]().

Sources: [standalone/gdre_recover.gd:87-127](), [standalone/gdre_recover.gd:142-168](), [standalone/gdre_recover.tscn:104-181]()

## Resource Preview System

The `GDREResourcePreview` component provides a live look at assets within a packed file before extraction. It dynamically switches viewports based on the resource type.

### Preview Workflow

```mermaid
flowchart TD
    Select["Item Selected in GDREFileTree"]
    TypeCheck{"Identify Type"}
    
    TypeCheck -- "Texture" --> TexView["TexturePreviewer"]
    TypeCheck -- "Scene" --> SceneView["ScenePreviewer3D"]
    TypeCheck -- "Mesh" --> MeshView["MeshPreviewer"]
    TypeCheck -- "Text/Code" --> TextView["GDRETextEditor"]
    TypeCheck -- "Audio" --> MediaView["MediaPlayer"]
    
    TexView --> Render["Display in ResourceView"]
    SceneView --> Render
    MeshView --> Render
    TextView --> Render
    MediaView --> Render
```

### Supported Viewers
- **Text/Code**: Handled by `GDRETextEditor`, which provides syntax highlighting for GDScript, shaders, JSON, and XML [standalone/gdre_text_editor.gd:50-60]().
- **3D Scenes**: Uses `ScenePreviewer3D` and supports `load_threaded_request` for asynchronous loading of large scenes [standalone/gdre_resource_preview.gd:172-195]().
- **Textures**: Supports standard images and layered textures via `TexturePreviewer` and `TextureLayeredPreviewer` [standalone/gdre_resource_preview.gd:91-112]().
- **Information**: The `pop_resource_info` function extracts and displays binary metadata, such as engine version and import parameters [standalone/gdre_resource_preview.gd:114-149]().

Sources: [standalone/gdre_resource_preview.gd:66-87](), [standalone/gdre_resource_preview.tscn:63-147](), [standalone/gdre_text_editor.gd:1-60]()

## PCK Patching System

The `GDREPatchPCK` dialog allows users to create "patch" files or modify existing PCKs by overlaying new files onto the original structure.

### Patching Logic
- **File Mapping**: Users can map local filesystem files to specific `res://` paths within the target PCK [standalone/gdre_patch_pck.gd:41-42]().
- **Batch Mapping**: The `map_all_to_folder` function allows multiple selected files to be mapped to a specific target directory in one operation [standalone/gdre_patch_pck.gd:113-122]().
- **Executable Embedding**: Includes an `EMBED_CHECKBOX` to determine if the resulting PCK should be appended to a Godot executable [standalone/gdre_patch_pck.gd:25]().

Sources: [standalone/gdre_patch_pck.gd:55-73](), [standalone/gdre_patch_pck.tscn:99-119]()

## File Tree Component

The `GDREFileTree` is a specialized implementation of the Godot `Tree` control designed for large file lists.

| Feature | Description |
| :--- | :--- |
| **Sorting** | Supports Name, Size, and Info sorting (Ascending/Descending) [standalone/gdre_file_tree.gd:3-10](). |
| **Display Modes** | Can toggle between Hierarchical and Flat modes [standalone/gdre_file_tree.gd:51-84](). |
| **Icons** | Differentiates between OK, Broken, Encrypted, and Warning states [standalone/gdre_file_tree.gd:18-22](). |
| **Context Menu** | Provides right-click options for copying paths and batch checking/unchecking [standalone/gdre_file_tree.gd:150-157](). |

Sources: [standalone/gdre_file_tree.gd:31-50](), [standalone/gdre_file_tree.gd:198-220]()

## Configuration and Theming

### Global Configuration
The `GDREConfig` class (C++) manages application settings, including:
- **Bytecode**: Forcing specific bytecode revisions or loading custom bytecode maps [utility/gdre_config.cpp:22-114]().
- **Threading**: Controlling the `max_cores_to_use` for parallel extraction tasks [utility/gdre_config.cpp:173-196]().
- **Recovery**: Setting the `default_parent_folder_for_recovery` [utility/gdre_config.cpp:198-207]().

### UI Theming
The application uses a custom `Theme` resource (`gdre_theme.tres`) that defines specialized `StyleBoxFlat` elements for panels and buttons, ensuring a consistent "dark mode" aesthetic similar to the Godot Editor [standalone/gdre_theme.tres:7-66]().

Sources: [utility/gdre_config.cpp:1-207](), [standalone/gdre_theme.tres:1-78](), [standalone/project.godot:23-28]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/all_builds.yml](.github/workflows/all_builds.yml)
- [.scripts/export.ps1](.scripts/export.ps1)
- [.scripts/make_macos_template.sh](.scripts/make_macos_template.sh)
- [.scripts/rebase_godot.sh](.scripts/rebase_godot.sh)
- [README.md](README.md)
- [build/patches.py](build/patches.py)
- [compat/resource_compat_obdb.cpp](compat/resource_compat_obdb.cpp)
- [compat/resource_compat_obdb.h](compat/resource_compat_obdb.h)
- [gui/gdre_xml_highlighter.cpp](gui/gdre_xml_highlighter.cpp)
- [gui/gdre_xml_highlighter.h](gui/gdre_xml_highlighter.h)
- [patches/main-cli-parse-inject.patch](patches/main-cli-parse-inject.patch)
- [register_types.cpp](register_types.cpp)
- [standalone/export_presets.cfg](standalone/export_presets.cfg)
- [standalone/gdre_main.gd](standalone/gdre_main.gd)
- [standalone/gdre_xml_highlighter.tres](standalone/gdre_xml_highlighter.tres)
- [utility/cli_helper.h](utility/cli_helper.h)
- [utility/gdre_settings.cpp](utility/gdre_settings.cpp)
- [utility/gdre_settings.h](utility/gdre_settings.h)
- [utility/import_exporter.cpp](utility/import_exporter.cpp)
- [utility/import_exporter.h](utility/import_exporter.h)
- [utility/import_info.cpp](utility/import_info.cpp)
- [utility/import_info.h](utility/import_info.h)

</details>



The Command Line Interface (CLI) provides headless access to GDRE Tools' core functionality, enabling batch processing, automation, and integration with other tools. The CLI supports all major operations including project recovery, PCK extraction/creation, script decompilation/compilation, and resource format conversion.

For information about the graphical user interface, see [3.1]() and [3.2](). For details about the underlying core systems that power both CLI and GUI operations, see [2]().

## CLI Architecture Overview

The CLI system is built as a thin command-line layer over GDRE's core processing systems, providing argument parsing and orchestration while delegating actual work to the same components used by the GUI. The entry point for CLI logic is managed within `GDREMainLoop` and the standalone script `gdre_main.gd`.

### CLI System Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        Args["Command Line Arguments"]
        GdreMain["standalone/gdre_main.gd"]
        HandleCli["GDREMainLoop::handle_cli()"]
        GetArgs["OS::get_cmdline_args()"]
    end
    
    subgraph "Command Routing"
        ParseArgs["Argument Parsing"]
        ValidateArgs["Validation"]
        RouteCmd["Command Routing"]
    end
    
    subgraph "Core Systems Integration"
        GDRESettings["utility/gdre_settings.cpp"]
        ImportExporter["utility/import_exporter.cpp"]
        PckDumper["utility/pck_dumper.cpp"]
        PckCreator["utility/pck_creator.cpp"]
        GDScriptDecomp["bytecode/gdscript_decomp.cpp"]
    end
    
    subgraph "Output"
        FileOutput["File Output"]
        LogOutput["GDRELogger"]
        ExitCodes["Exit Codes"]
    end
    
    Args --> GdreMain
    GdreMain --> GetArgs
    GetArgs --> HandleCli
    HandleCli --> ParseArgs
    ParseArgs --> ValidateArgs
    ValidateArgs --> RouteCmd
    
    RouteCmd --> GDRESettings
    RouteCmd --> ImportExporter
    RouteCmd --> PckDumper
    RouteCmd --> PckCreator
    RouteCmd --> GDScriptDecomp
    
    GDRESettings --> FileOutput
    ImportExporter --> FileOutput
    PckDumper --> FileOutput
    PckCreator --> FileOutput
    GDScriptDecomp --> FileOutput
    
    GDRESettings --> LogOutput
    ImportExporter --> LogOutput
    RouteCmd --> ExitCodes
```

Sources: [standalone/gdre_main.gd:48-114](), [utility/gdre_settings.cpp:215-218](), [main/gdre_main_loop.cpp:1-100]()

## Command Processing Flow

The CLI processes commands through a standardized flow that handles argument parsing, validation, core system delegation, and result output. Headless operation is typically triggered by the `--headless` flag, which prevents the initialization of the Godot `RenderingServer` and `DisplayServer`.

### Command Processing Pipeline

```mermaid
flowchart TD
    Start["CLI Invocation"] --> GetArgs["OS::get_cmdline_args()"]
    GetArgs --> CheckEmpty{"Args Empty?"}
    CheckEmpty -->|Yes| StartGUI["Start GUI Mode"]
    CheckEmpty -->|No| HandleCli["GDREMainLoop::handle_cli()"]
    
    HandleCli --> ParseMainCmd["Parse Main Command"]
    ParseMainCmd --> ValidateCmd{"Valid Command?"}
    ValidateCmd -->|No| ShowHelp["print_help()"]
    ValidateCmd -->|Yes| ProcessCmd["Process Command"]
    
    ProcessCmd --> RecoverCmd["--recover"]
    ProcessCmd --> ExtractCmd["--extract"]
    ProcessCmd --> CompileCmd["--compile"]
    ProcessCmd --> DecompileCmd["--decompile"]
    ProcessCmd --> CreatePckCmd["--pck-create"]
    ProcessCmd --> PatchPckCmd["--pck-patch"]
    ProcessCmd --> ConvertCmd["--txt-to-bin/--bin-to-txt"]
    
    RecoverCmd --> LoadProject["GDRESettings::load_project()"]
    ExtractCmd --> LoadProject
    CompileCmd --> LoadBytecode["Bytecode Versions Registry"]
    DecompileCmd --> LoadBytecode
    CreatePckCmd --> ValidatePckArgs["PckCreator::pck_create()"]
    PatchPckCmd --> ValidatePckArgs
    ConvertCmd --> DirectConvert["ResourceCompatLoader"]
    
    LoadProject --> CheckLoad{"Load Success?"}
    CheckLoad -->|No| ErrorExit["Error Exit"]
    CheckLoad -->|Yes| ExecuteRecover["ImportExporter::export_imports()"]
    
    LoadBytecode --> ExecuteScript["GDScriptDecomp"]
    ValidatePckArgs --> ExecutePck["PCK Operations"]
    DirectConvert --> ExecuteConvert["Resource Conversion"]
    
    ExecuteRecover --> CheckResult{"Success?"}
    ExecuteScript --> CheckResult
    ExecutePck --> CheckResult
    ExecuteConvert --> CheckResult
    
    CheckResult -->|Yes| SuccessExit["Exit Code 0"]
    CheckResult -->|No| ErrorExit
    
    ShowHelp --> SuccessExit
    StartGUI --> GUIMode["GUI Execution"]
    ErrorExit --> ExitCode["Exit Code 1"]
    SuccessExit --> ExitCode0["Exit Code 0"]
```

Sources: [standalone/gdre_main.gd:119-170](), [utility/gdre_settings.cpp:188-193](), [README.md:46-114]()

## Main CLI Commands

### Project Recovery and Extraction

The `--recover` and `--extract` commands provide the core functionality for processing Godot project files. Recovery includes full asset conversion, whereas extraction simply dumps files.

| Command | Purpose | Core Class |
|---------|---------|-------------|
| `--recover` | Full project recovery with decompilation | `ImportExporter` [utility/import_exporter.cpp:179-181]() |
| `--extract` | Extract files without processing | `PckDumper` [utility/pck_dumper.cpp:1-50]() |

**Command Structure:**
```bash
gdre_tools --headless --recover=<GAME_PCK/EXE/APK/DIR> [options]
gdre_tools --headless --extract=<GAME_PCK/EXE/APK> [options]
```

**Key Options:**
- `--key=<KEY>`: 64-character hex encryption key [README.md:73-74]().
- `--output=<DIR>`: Output directory, defaults to `<NAME_extracted>` [README.md:75]().
- `--scripts-only`: Only extract/recover scripts [README.md:76]().
- `--include=<GLOB>` / `--exclude=<GLOB>`: Filter files by glob pattern [README.md:77-78]().

Sources: [utility/import_exporter.cpp:179-181](), [README.md:52-54](), [standalone/gdre_main.gd:119-152]()

### Script Processing

The CLI provides bidirectional script processing between source code and bytecode formats using the `GDScriptDecomp` system.

| Command | Purpose | Core Class |
|---------|---------|-------------|
| `--compile` | Compile GDScript to bytecode | `GDScriptDecomp` |
| `--decompile` | Decompile bytecode to source | `GDScriptDecomp` |

**Command Structure:**
```bash
gdre_tools --headless --compile=<GD_FILE> --bytecode=<VERSION> [options]
gdre_tools --headless --decompile=<GDC_FILE> [options]
```

**Bytecode Version Options:**
- `--bytecode=<COMMIT_OR_VERSION>`: Force specific bytecode revision [README.md:88]().
- `--list-bytecode-versions`: Print all registered versions [README.md:60]().

Sources: [README.md:56-57](), [README.md:87-93]()

### PCK File Operations

The `PckCreator` class handles both creation of new archives and patching of existing ones.

| Command | Purpose | Core Class |
|---------|---------|-------------|
| `--pck-create` | Create new PCK files | `PckCreator` [utility/pck_creator.cpp:1-100]() |
| `--pck-patch` | Patch existing PCK files | `PckCreator` |

**Command Structure:**
```bash
gdre_tools --headless --pck-create=<PCK_DIR> --output=<OUTPUT_PCK> [options]
gdre_tools --headless --pck-patch=<GAME_PCK> --output=<OUTPUT_PCK> [options]
```

**PCK Options:**
- `--pck-version=<VERSION>`: Format version (0, 1, or 2) [README.md:96]().
- `--pck-engine-version=<VERSION>`: Target Godot version (e.g., 4.3.0) [README.md:97]().
- `--embed=<EXE>`: Path to an executable to embed the PCK into [README.md:98]().

Sources: [standalone/gdre_main.gd:79-110](), [README.md:58-59](), [utility/pck_creator.h:1-50]()

### Resource Format Conversion

Direct conversion between text (`.tscn`, `.tres`) and binary (`.scn`, `.res`) resource formats using the compatibility layer.

| Command | Purpose | Core Class |
|---------|---------|-------------|
| `--txt-to-bin` | Convert text resources to binary | `ResourceCompatLoader` |
| `--bin-to-txt` | Convert binary resources to text | `ResourceCompatLoader` |

Sources: [README.md:62-63](), [register_types.cpp:111-122]()

## Core System Integration

The CLI integrates with GDRE's core systems through the `GDRESettings` singleton, which manages the lifecycle of loaded projects and global configuration.

### System Integration Pattern

```mermaid
graph LR
    subgraph "CLI Layer"
        ArgParse["GDREMainLoop::handle_cli"]
        Validation["Input Validation"]
        ErrorHandle["GDRESettings::get_recent_error_string"]
    end
    
    subgraph "Core Systems"
        Settings["GDRESettings"]
        Exporter["ImportExporter"]
        Dumper["PckDumper"]
        Creator["PckCreator"]
    end
    
    subgraph "Shared Infrastructure"
        Logger["GDRELogger"]
        TaskMgr["TaskManager"]
        FileAccess["FileAccessGDRE"]
        ResourceLoader["ResourceCompatLoader"]
    end
    
    ArgParse --> Settings
    Validation --> Settings
    
    Settings --> Exporter
    Settings --> Dumper
    Settings --> Creator
    
    Exporter --> Logger
    Dumper --> Logger
    Creator --> Logger
    
    Exporter --> TaskMgr
    Exporter --> FileAccess
    Exporter --> ResourceLoader
    
    ErrorHandle --> Logger
```

Sources: [utility/gdre_settings.h:188-193](), [utility/import_exporter.h:179-181](), [main/gdre_main_loop.cpp:1-50]()

### Project Loading Integration

The CLI uses the same project loading mechanisms as the GUI, ensuring consistent behavior across interfaces. `GDRESettings::load_project` is the primary entry point.

```mermaid
sequenceDiagram
    participant CLI as "CLI Handler"
    participant Settings as "GDRESettings"
    participant PackedData as "GDREPackedData"
    participant CompatLoader as "ResourceCompatLoader"
    
    CLI->>Settings: load_project(paths)
    Settings->>PackedData: add_pack(path)
    PackedData-->>Settings: Pack info
    Settings->>Settings: detect_bytecode_revision()
    Settings->>Settings: _load_obdb_resources()
    Settings-->>CLI: Success/Error
    
    Note over CLI,Settings: Same flow used by GUI
```

Sources: [utility/gdre_settings.cpp:188-190](), [utility/gdre_settings.cpp:177-178](), [utility/gdre_settings.h:159-161]()

## Error Handling and Logging

The CLI implements comprehensive error handling via the `GDRELogger` system.

### Error Management

| Error Type | Exit Code | Handling |
|------------|-----------|----------|
| Invalid arguments | 1 | Show help via `print_help()` and exit |
| File not found | 1 | Log error and exit |
| Processing failure | 1 | Log via `GDRESettings::get_recent_error_string()` and exit |
| Success | 0 | Clean exit |

**Logging Integration:**
- **Headless Logging**: Operations in headless mode still generate log files via `GDRESettings::open_log_file(output_dir)` [standalone/gdre_main.gd:129]().
- **Error Capture**: Recent errors are retrieved using `GDRESettings::get_recent_error_string()` [standalone/gdre_main.gd:141]().
- **System Info**: The CLI logs system information at startup to aid in debugging [utility/gdre_settings.cpp:232-233]().

Sources: [standalone/gdre_main.gd:129-145](), [utility/gdre_settings.cpp:216-218](), [utility/gdre_settings.h:154-154]()

---

# Page: GDScript Bytecode System

# GDScript Bytecode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BYTECODE_HISTORY.md](BYTECODE_HISTORY.md)
- [bytecode/bytecode_2e216b5.cpp](bytecode/bytecode_2e216b5.cpp)
- [bytecode/bytecode_2e216b5.h](bytecode/bytecode_2e216b5.h)
- [bytecode/bytecode_77af6ca.cpp](bytecode/bytecode_77af6ca.cpp)
- [bytecode/bytecode_77af6ca.h](bytecode/bytecode_77af6ca.h)
- [bytecode/bytecode_a7aad78.cpp](bytecode/bytecode_a7aad78.cpp)
- [bytecode/bytecode_a7aad78.h](bytecode/bytecode_a7aad78.h)
- [bytecode/bytecode_b59d6be.cpp](bytecode/bytecode_b59d6be.cpp)
- [bytecode/bytecode_b59d6be.h](bytecode/bytecode_b59d6be.h)
- [bytecode/bytecode_base.cpp](bytecode/bytecode_base.cpp)
- [bytecode/bytecode_base.h](bytecode/bytecode_base.h)
- [bytecode/bytecode_ebc36a7.cpp](bytecode/bytecode_ebc36a7.cpp)
- [bytecode/bytecode_ebc36a7.h](bytecode/bytecode_ebc36a7.h)
- [bytecode/bytecode_ee121ef.cpp](bytecode/bytecode_ee121ef.cpp)
- [bytecode/bytecode_ee121ef.h](bytecode/bytecode_ee121ef.h)
- [bytecode/bytecode_tester.cpp](bytecode/bytecode_tester.cpp)
- [bytecode/bytecode_tester.h](bytecode/bytecode_tester.h)
- [bytecode/bytecode_versions.cpp](bytecode/bytecode_versions.cpp)
- [bytecode/bytecode_versions.h](bytecode/bytecode_versions.h)
- [bytecode_generator.py](bytecode_generator.py)
- [misc/bytecode_versions.cpp.inc](misc/bytecode_versions.cpp.inc)
- [misc/bytecode_versions.json](misc/bytecode_versions.json)

</details>



The GDScript Bytecode System provides comprehensive decompilation capabilities for GDScript bytecode across different versions of the Godot Engine. This system enables GDRE to reverse-engineer compiled GDScript files (`.gdc` and `.gde`) back to readable source code, handling the evolution of GDScript's bytecode format from Godot 1.0 through 4.5+.

For information about the broader decompilation workflow and how this system integrates with project recovery, see [Bytecode Decompilation](#4.1). For details on cross-version compatibility handling, see [Version Management](#4.2).

## Architecture Overview

The bytecode system uses a multi-layered architecture with version-specific decompiler implementations, a unified token mapping system, and automated code generation for handling Godot's evolving bytecode format.

Title: Bytecode System Architecture
```mermaid
graph TB
    subgraph "Client Interface"
        API["GDScriptDecomp API"]
        FACTORY["GDScriptDecompVersion::create_decomp_for_commit()"]
        VERSION_QUERY["GDScriptDecompVersion::get_decomp_versions()"]
    end
    
    subgraph "Core Decompilation Engine" 
        BASE["GDScriptDecomp"]
        STATE["GDScriptDecomp::ScriptState"]
        BUFFER["decompile_buffer()"]
        TOKENS["get_global_token()"]
    end
    
    subgraph "Version-Specific Implementations"
        V77AF6CA["GDScriptDecomp_77af6ca<br/>(4.3.0-stable)"]
        VB59D6BE["GDScriptDecomp_b59d6be<br/>(4.5-dev.4)"]
        V2E216B5["GDScriptDecomp_2e216b5<br/>(4.5-dev.6)"]
        VOTHER["... 50+ other versions"]
    end
    
    subgraph "Token Management"
        GLOBAL_TOKENS["GlobalToken enum<br/>(G_TK_*)"]
        LOCAL_TOKENS["Local Token enums<br/>(TK_*)"]
        TOKEN_MAP["get_local_token_val()"]
    end
    
    subgraph "Generation Pipeline"
        JSON_CONFIG["misc/bytecode_versions.json"]
        GENERATOR["bytecode_generator.py"]
        TEMPLATES["misc/bytecode_versions.cpp.inc"]
    end
    
    API --> FACTORY
    FACTORY --> BASE
    BASE --> STATE
    BASE --> BUFFER
    BASE --> TOKENS
    
    BASE <|-- V77AF6CA
    BASE <|-- VB59D6BE  
    BASE <|-- V2E216B5
    BASE <|-- VOTHER
    
    TOKENS --> GLOBAL_TOKENS
    V77AF6CA --> LOCAL_TOKENS
    V77AF6CA --> TOKEN_MAP
    
    JSON_CONFIG --> GENERATOR
    GENERATOR --> TEMPLATES
    TEMPLATES --> V77AF6CA
    TEMPLATES --> VB59D6BE
```

Sources: [bytecode/bytecode_base.h:15-156](), [bytecode/bytecode_versions.h:6-38](), [bytecode_generator.py:127-151](), [misc/bytecode_versions.cpp.inc:1-184]()

## Core Decompilation System

The `GDScriptDecomp` base class defines the fundamental interface for bytecode decompilation. It provides methods for parsing bytecode buffers, extracting script state, and converting tokens back to readable GDScript syntax.

### Key Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `GDScriptDecomp` | Abstract base class for decompilation | `decompile_buffer()`, `compile_code_string()` |
| `ScriptState` | Container for parsed bytecode elements | `get_token_line()`, `get_token_column()` |
| `GlobalToken` | Unified token enumeration | `G_TK_IDENTIFIER`, `G_TK_CONSTANT`, etc. |
| Token Translation | Maps global tokens to version-specific tokens | `get_global_token()`, `get_local_token_val()` |

Title: Bytecode Parsing Pipeline
```mermaid
flowchart TD
    INPUT["Bytecode Buffer<br/>(Vector&lt;uint8_t&gt;)"]
    
    subgraph "Parse Phase"
        HEADER["Parse Header<br/>(Magic: 'GDSC')"]
        EXTRACT["Extract Components<br/>(get_ids_consts_tokens)"]
    end
    
    subgraph "Script State Entity"
        STATE_OBJ["GDScriptDecomp::ScriptState"]
        IDENTIFIERS["identifiers<br/>(Vector&lt;StringName&gt;)"]
        CONSTANTS["constants<br/>(Vector&lt;Variant&gt;)"] 
        TOKENS["tokens<br/>(Vector&lt;uint32_t&gt;)"]
        LINES["lines<br/>(HashMap&lt;uint32_t, uint32_t&gt;)"]
    end
    
    subgraph "Decompile Phase"
        LOOP["Token Processing Loop"]
        TRANSLATE["Global Token Translation<br/>(get_global_token)"]
        FORMAT["Format Output<br/>(script_text)"]
    end
    
    OUTPUT["Decompiled GDScript<br/>(String)"]
    
    INPUT --> HEADER
    HEADER --> EXTRACT
    
    EXTRACT --> STATE_OBJ
    STATE_OBJ --> IDENTIFIERS
    STATE_OBJ --> CONSTANTS
    STATE_OBJ --> TOKENS
    STATE_OBJ --> LINES
    
    TOKENS --> LOOP
    IDENTIFIERS --> LOOP
    CONSTANTS --> LOOP
    LINES --> LOOP
    
    LOOP --> TRANSLATE
    TRANSLATE --> FORMAT
    FORMAT --> OUTPUT
```

Sources: [bytecode/bytecode_base.cpp:52-85](), [bytecode/bytecode_base.h:177-200](), [bytecode/bytecode_base.h:33-156]()

### Bytecode Format Handling

The system supports two major bytecode format versions:

- **Legacy Format** (< version 100): Used by Godot 1.x - 3.x, handled by `get_ids_consts_tokens()` [bytecode/bytecode_base.h:219]().
- **GDScript 2.0 Format** (>= version 100): Used by Godot 4.x+, handled by `get_ids_consts_tokens_v2()` [bytecode/bytecode_base.h:221]().

The `GDSCRIPT_2_0_VERSION` constant is defined as `100` [bytecode/bytecode_base.h:29]().

## Version Management System

The version management system handles the complexity of Godot's evolving GDScript bytecode across 50+ engine versions, using a registry of commit-hash-to-decompiler mappings.

### Version Registry

Title: Bytecode Version Management
```mermaid
graph LR
    subgraph "Version Configuration"
        JSON["misc/bytecode_versions.json<br/>Master Configuration"]
        STRUCT["GDScriptDecompVersion<br/>Runtime Structure"]
    end
    
    subgraph "Version Lookup"
        COMMIT_HASH["Commit Hash<br/>(0x77af6ca)"]
        FACTORY["GDScriptDecompVersion::create_decomp_for_commit()"]
        SWITCH["Switch Statement<br/>(bytecode_versions.cpp)"]
    end
    
    subgraph "Version Metadata"
        BYTECODE_VER["bytecode_version<br/>(100)"]
        ENGINE_VER["engine_ver_major<br/>(4)"]
        PARENT["parent<br/>(inheritance chain)"]
        IS_DEV["is_dev<br/>(stability flag)"]
    end
    
    subgraph "Generated Implementations"
        IMPL_A["GDScriptDecomp_77af6ca"]
        IMPL_B["GDScriptDecomp_b59d6be"]
        IMPL_C["GDScriptDecomp_2e216b5"]
    end
    
    JSON --> STRUCT
    COMMIT_HASH --> FACTORY
    FACTORY --> SWITCH
    SWITCH --> IMPL_A
    SWITCH --> IMPL_B
    SWITCH --> IMPL_C
    
    STRUCT --> BYTECODE_VER
    STRUCT --> ENGINE_VER
    STRUCT --> PARENT
    STRUCT --> IS_DEV
```

Sources: [bytecode/bytecode_versions.h:6-38](), [bytecode/bytecode_versions.cpp:136-160](), [misc/bytecode_versions.json:1-124]()

### Version Continuity and Heuristics

The `BytecodeTester` class provides heuristics for identifying the correct bytecode version when it is unknown. This is achieved through:
- **Discontinuity Testing**: Identifying specific engine versions based on the presence or absence of specific functions (e.g., `typeof`, `Color8`, `type_exists`) [bytecode/bytecode_tester.cpp:19-41]().
- **Token Heuristics**: Validating token sequences (e.g., `TK_PR_VAR` followed by `TK_IDENTIFIER`) to differentiate between minor engine revisions [bytecode/bytecode_tester.cpp:46-71]().

For details, see [Version Management](#4.2).

## Token System

The token system provides a unified interface for handling GDScript language tokens across different engine versions through the `GlobalToken` enumeration.

### Token Translation

Each version-specific implementation (e.g., `GDScriptDecomp_77af6ca`) maps its local `Token` enum to the `GlobalToken` space:

- `get_global_token(int p_token)`: Converts a version-specific local token value to a `GlobalToken` [bytecode/bytecode_77af6ca.cpp:127-132]().
- `get_local_token_val(GlobalToken p_token)`: Converts a `GlobalToken` back to a local value for compilation [bytecode/bytecode_77af6ca.h:32]().

Sources: [bytecode/bytecode_base.h:33-156](), [bytecode/bytecode_77af6ca.cpp:133-236]()

## Generation Pipeline

To maintain 50+ decompiler implementations, GDRE uses `bytecode_generator.py` to automate the creation of C++ classes from JSON definitions.

### Generation Workflow
1. **Source**: `misc/bytecode_versions.json` defines tokens, functions, and engine versions [misc/bytecode_versions.json:1-124]().
2. **Logic**: `bytecode_generator.py` parses the JSON and maps function signatures from `builtin_func_arg_elements` [bytecode_generator.py:18-111]().
3. **Output**: Generates `bytecode_<hash>.h` and `bytecode_<hash>.cpp` files, along with the `register_decomp_versions()` registry [bytecode/bytecode_versions.cpp:72-134]().

Sources: [bytecode_generator.py:1-151](), [misc/bytecode_versions.cpp.inc:1-184](), [bytecode/bytecode_versions.cpp:1-70]()

---

# Page: Bytecode Decompilation

# Bytecode Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecode/bytecode_base.cpp](bytecode/bytecode_base.cpp)
- [bytecode/bytecode_base.h](bytecode/bytecode_base.h)
- [bytecode/bytecode_custom.cpp](bytecode/bytecode_custom.cpp)
- [bytecode/bytecode_custom.h](bytecode/bytecode_custom.h)
- [bytecode/bytecode_tester.cpp](bytecode/bytecode_tester.cpp)
- [bytecode/bytecode_tester.h](bytecode/bytecode_tester.h)
- [bytecode/gdscript_tokenizer_compat.cpp](bytecode/gdscript_tokenizer_compat.cpp)
- [bytecode/gdscript_tokenizer_compat.h](bytecode/gdscript_tokenizer_compat.h)
- [bytecode/gdscript_v1_tokenizer_compat.cpp](bytecode/gdscript_v1_tokenizer_compat.cpp)
- [bytecode/gdscript_v1_tokenizer_compat.h](bytecode/gdscript_v1_tokenizer_compat.h)
- [bytecode/gdscript_v2_tokenizer_buffer.cpp](bytecode/gdscript_v2_tokenizer_buffer.cpp)
- [bytecode/gdscript_v2_tokenizer_buffer.h](bytecode/gdscript_v2_tokenizer_buffer.h)
- [bytecode/gdscript_v2_tokenizer_compat.cpp](bytecode/gdscript_v2_tokenizer_compat.cpp)
- [bytecode/gdscript_v2_tokenizer_compat.h](bytecode/gdscript_v2_tokenizer_compat.h)

</details>



The bytecode decompilation system converts compiled GDScript bytecode files (`.gdc`, `.gde`) back into readable GDScript source code. This system handles multiple versions of Godot Engine's bytecode format and provides compatibility layers for cross-version decompilation. For information about bytecode version management and registry, see [Version Management](4.2).

## System Architecture

The bytecode decompilation system is built around the `GDScriptDecomp` base class and its version-specific implementations. The system reads binary bytecode files, parses their structure, and reconstructs the original source code through token-based decompilation.

### Core Decompilation Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        GDC["GDScript Bytecode\n(.gdc files)"]
        GDE["Encrypted Scripts\n(.gde files)"]
        BUF["Raw Bytecode Buffer"]
    end
    
    subgraph "GDScriptDecomp System"
        DECOMP["GDScriptDecomp\n(Base Class)"]
        STATE["ScriptState\n(Parsed Data)"]
        
        subgraph "Parsing Functions"
            IDS["get_ids_consts_tokens()"]
            IDS2["get_ids_consts_tokens_v2()"]
            SCRIPT["get_script_state()"]
        end
        
        subgraph "Core Data"
            IDENTS["identifiers: Vector<StringName>"]
            CONSTS["constants: Vector<Variant>"]
            TOKENS["tokens: Vector<uint32_t>"]
            LINES["lines: HashMap<uint32_t, uint32_t>"]
            COLS["columns: HashMap<uint32_t, uint32_t>"]
        end
    end
    
    subgraph "Decompilation Engine"
        DBUF["decompile_buffer()"]
        TOKLOOP["Token Processing Loop"]
        GTOK["get_global_token()"]
        CONST_STR["get_constant_string()"]
    end
    
    subgraph "Output"
        SRC["Source Code\n(script_text)"]
        ERR["Error Messages\n(error_message)"]
    end
    
    GDC --> DECOMP
    GDE --> DECOMP
    BUF --> DECOMP
    
    DECOMP --> SCRIPT
    SCRIPT --> STATE
    
    STATE --> IDENTS
    STATE --> CONSTS
    STATE --> TOKENS
    STATE --> LINES
    STATE --> COLS
    
    SCRIPT --> IDS
    SCRIPT --> IDS2
    
    DECOMP --> DBUF
    DBUF --> TOKLOOP
    TOKLOOP --> GTOK
    TOKLOOP --> CONST_STR
    
    TOKLOOP --> SRC
    TOKLOOP --> ERR
    
    style DECOMP fill:#ffffff
    style STATE fill:#ffffff
    style DBUF fill:#ffffff
```

Sources: [bytecode/bytecode_base.h:15-200](), [bytecode/bytecode_base.cpp:52-85]()

### Token Processing System

The system uses a bit-masked token format where the lower bits represent the token type and the upper bits often store indices into the identifier or constant tables.

```mermaid
graph LR
    subgraph "Token Types"
        GT["GlobalToken Enum\n(G_TK_*)"]
        IDENT["G_TK_IDENTIFIER"]
        CONST["G_TK_CONSTANT"]
        BUILTIN["G_TK_BUILT_IN_FUNC"]
        KEYWORD["G_TK_PR_*, G_TK_CF_*"]
    end
    
    subgraph "Token Processing"
        MASK["TOKEN_MASK\nTOKEN_BITS"]
        LOCAL["local_token = tokens[i] & TOKEN_MASK"]
        GLOBAL["get_global_token(local_token)"]
        DATA["tokens[i] >> TOKEN_BITS"]
    end
    
    subgraph "Output Generation"
        SWITCH["Switch Statement\n(decompile_buffer)"]
        IDENT_OUT["identifiers[token_data]"]
        CONST_OUT["get_constant_string()"]
        FUNC_OUT["get_function_name()"]
        KW_OUT["Keyword Strings"]
    end
    
    GT --> GLOBAL
    LOCAL --> GLOBAL
    GLOBAL --> SWITCH
    
    SWITCH --> IDENT_OUT
    SWITCH --> CONST_OUT  
    SWITCH --> FUNC_OUT
    SWITCH --> KW_OUT
    
    DATA --> IDENT_OUT
    DATA --> CONST_OUT
    DATA --> FUNC_OUT
    
    style GLOBAL fill:#ffffff
    style SWITCH fill:#ffffff
```

Sources: [bytecode/bytecode_base.h:33-168](), [bytecode/gdscript_v2_tokenizer_buffer.cpp:39-89]()

## Bytecode Format Structure

GDScript bytecode files follow a structured binary format. The system handles two major format versions: pre-2.0 (Godot 3.x and earlier) and 2.0+ (Godot 4.x).

### Bytecode Header and Structure

| Component | Description | Location |
|-----------|-------------|----------|
| Header | "GDSC" magic bytes + version | First 8 bytes |
| Identifiers | String table for variable/function names | After header |
| Constants | Variant data for literal values | After identifiers |
| Tokens | Compressed token stream | After constants |
| Line/Column Info | Debug information mapping | After tokens |

The parsing logic handles format differences through version detection:

```mermaid
graph TD
    subgraph "Format Detection"
        HEADER["GDSC Header Check\n(p_buffer[0-3] == 'GDSC')"]
        VER["Version = decode_uint32(&buf[4])"]
        BRANCH{"version >= GDSCRIPT_2_0_VERSION\n(100)"}
    end
    
    subgraph "Pre-2.0 Format"
        OLD_PARSE["get_ids_consts_tokens()"]
    end
    
    subgraph "2.0+ Format"
        NEW_PARSE["get_ids_consts_tokens_v2()"]
        DECOMP["Compression::decompress()"]
    end
    
    HEADER --> VER
    VER --> BRANCH
    BRANCH -->|"< 100"| OLD_PARSE
    BRANCH -->|">= 100"| NEW_PARSE
    
    NEW_PARSE --> DECOMP
    
    style BRANCH fill:#ffffff
    style DECOMP fill:#ffffff
```

Sources: [bytecode/bytecode_base.h:29-31](), [bytecode/bytecode_base.cpp:109-117](), [bytecode/gdscript_v2_tokenizer_buffer.cpp:171-185]()

## GDScriptTokenizerCompat Sub-system

The `GDScriptTokenizerCompat` system provides a unified interface for scanning tokens from either raw text or binary buffers across different Godot versions.

### Tokenizer Hierarchy

*   **GDScriptTokenizerCompat**: Abstract base class defining the `scan()` interface [bytecode/gdscript_tokenizer_compat.h:46-97]().
    *   **GDScriptTokenizerV1Compat**: Handles Godot 1.x, 2.x, and 3.x syntax [bytecode/gdscript_v1_tokenizer_compat.h:47-147]().
        *   `GDScriptV1TokenizerTextCompat`: Specifically for Godot 3.x text scanning.
    *   **GDScriptV2TokenizerCompat**: Base for Godot 4.x (GDScript 2.0) [bytecode/gdscript_v2_tokenizer_compat.h:40-72]().
        *   `GDScriptV2TokenizerBufferCompat`: Scans from compiled binary buffers [bytecode/gdscript_v2_tokenizer_buffer.h:37-96]().
        *   `GDScriptV2TokenizerCompatText`: Scans from source code strings [bytecode/gdscript_v2_tokenizer_compat.h:74-170]().

Sources: [bytecode/gdscript_tokenizer_compat.h:89-91](), [bytecode/gdscript_v1_tokenizer_compat.cpp:32-35](), [bytecode/gdscript_v2_tokenizer_buffer.cpp:31-35]()

## Encrypted Script Handling

The system supports encrypted GDScript files (`.gde`) with version-specific decryption. Godot 3.x used a different encryption wrapper than Godot 4.x.

```mermaid
graph LR
    subgraph "Encrypted Input"
        GDE[".gde Files"]
        KEY["Encryption Key\nVector<uint8_t>"]
        VER["Engine Version"]
    end
    
    subgraph "Decryption Process"
        DETECT{"engine_ver_major <= 3"}
        FAE_V3["FileAccessEncryptedv3\n(Godot 3.x format)"]
        FAE_V4["FileAccessEncrypted\n(Godot 4.x format)"]
        DECRYPT["Decrypt to bytecode buffer"]
    end
    
    subgraph "Processing"
        DECOMP["Standard decompilation\ndecompile_buffer()"]
    end
    
    GDE --> DETECT
    KEY --> DETECT
    VER --> DETECT
    
    DETECT -->|"<= 3"| FAE_V3
    DETECT -->|"> 3"| FAE_V4
    
    FAE_V3 --> DECRYPT
    FAE_V4 --> DECRYPT
    
    DECRYPT --> DECOMP
    
    style DETECT fill:#ffffff
    style DECRYPT fill:#ffffff
```

Sources: [bytecode/bytecode_base.cpp:93-107](), [bytecode/bytecode_base.cpp:119-146]()

## Bytecode Continuity Testing

The `BytecodeTester` class performs heuristics to identify the correct decompiler for a set of bytecode files by looking for "discontinuities"—changes in token values or function indices between engine versions.

### Version Heuristics
*   **Function Discontinuities**: Tracking when built-in functions like `typeof`, `str`, or `print` change indices [bytecode/bytecode_tester.cpp:19-41]().
*   **Token Discontinuities**: Identifying changes in the `TK_PR_*` (Pre-processor) and `TK_CF_*` (Control Flow) enum values [bytecode/bytecode_tester.cpp:44-71]().
*   **Continuity Testing**: The `test_files` function runs bytecode through multiple decompiler candidates to see which one parses the tokens without errors [bytecode/bytecode_tester.h:14-17]().

Sources: [bytecode/bytecode_tester.cpp:15-85](), [bytecode/bytecode_tester.h:7-17]()

## GDScript 1.0 vs 2.0 Differences

The system manages significant changes introduced in GDScript 2.0 (Godot 4.0):

1.  **Indentation**: GDScript 2.0 allows forcing spaces via `FORCE_SPACES_FOR_2_0` [bytecode/bytecode_base.h:32]().
2.  **Tokens**: Addition of `G_TK_ANNOTATION`, `G_TK_PR_AWAIT`, and `G_TK_PR_SUPER` [bytecode/bytecode_base.h:136-145]().
3.  **Metadata**: The `ScriptState` struct was expanded to include `end_lines` and `columns` for better error reporting and source reconstruction in 2.0 [bytecode/bytecode_base.h:177-200]().
4.  **Compression**: V2 bytecode is typically compressed with ZSTD, handled in `GDScriptV2TokenizerBufferCompat::set_code_buffer` [bytecode/gdscript_v2_tokenizer_buffer.cpp:171-185]().

Sources: [bytecode/bytecode_base.h:29-32](), [bytecode/gdscript_v2_tokenizer_buffer.cpp:112-167](), [bytecode/gdscript_v2_tokenizer_compat.cpp:138-196]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BYTECODE_HISTORY.md](BYTECODE_HISTORY.md)
- [bytecode/bytecode_015d36d.cpp](bytecode/bytecode_015d36d.cpp)
- [bytecode/bytecode_054a2ac.cpp](bytecode/bytecode_054a2ac.cpp)
- [bytecode/bytecode_1a36141.cpp](bytecode/bytecode_1a36141.cpp)
- [bytecode/bytecode_1ca61a3.cpp](bytecode/bytecode_1ca61a3.cpp)
- [bytecode/bytecode_216a8aa.cpp](bytecode/bytecode_216a8aa.cpp)
- [bytecode/bytecode_2e216b5.cpp](bytecode/bytecode_2e216b5.cpp)
- [bytecode/bytecode_2e216b5.h](bytecode/bytecode_2e216b5.h)
- [bytecode/bytecode_3ea6d9f.cpp](bytecode/bytecode_3ea6d9f.cpp)
- [bytecode/bytecode_514a3fb.cpp](bytecode/bytecode_514a3fb.cpp)
- [bytecode/bytecode_7124599.cpp](bytecode/bytecode_7124599.cpp)
- [bytecode/bytecode_77af6ca.cpp](bytecode/bytecode_77af6ca.cpp)
- [bytecode/bytecode_77af6ca.h](bytecode/bytecode_77af6ca.h)
- [bytecode/bytecode_85585c7.cpp](bytecode/bytecode_85585c7.cpp)
- [bytecode/bytecode_8aab9a0.cpp](bytecode/bytecode_8aab9a0.cpp)
- [bytecode/bytecode_8e35d93.cpp](bytecode/bytecode_8e35d93.cpp)
- [bytecode/bytecode_91ca725.cpp](bytecode/bytecode_91ca725.cpp)
- [bytecode/bytecode_a3f1ee5.cpp](bytecode/bytecode_a3f1ee5.cpp)
- [bytecode/bytecode_a56d6ff.cpp](bytecode/bytecode_a56d6ff.cpp)
- [bytecode/bytecode_a7aad78.cpp](bytecode/bytecode_a7aad78.cpp)
- [bytecode/bytecode_a7aad78.h](bytecode/bytecode_a7aad78.h)
- [bytecode/bytecode_b59d6be.cpp](bytecode/bytecode_b59d6be.cpp)
- [bytecode/bytecode_b59d6be.h](bytecode/bytecode_b59d6be.h)
- [bytecode/bytecode_base.cpp](bytecode/bytecode_base.cpp)
- [bytecode/bytecode_base.h](bytecode/bytecode_base.h)
- [bytecode/bytecode_ebc36a7.cpp](bytecode/bytecode_ebc36a7.cpp)
- [bytecode/bytecode_ebc36a7.h](bytecode/bytecode_ebc36a7.h)
- [bytecode/bytecode_ed80f45.cpp](bytecode/bytecode_ed80f45.cpp)
- [bytecode/bytecode_ee121ef.cpp](bytecode/bytecode_ee121ef.cpp)
- [bytecode/bytecode_ee121ef.h](bytecode/bytecode_ee121ef.h)
- [bytecode/bytecode_tester.cpp](bytecode/bytecode_tester.cpp)
- [bytecode/bytecode_tester.h](bytecode/bytecode_tester.h)
- [bytecode/bytecode_versions.cpp](bytecode/bytecode_versions.cpp)
- [bytecode/bytecode_versions.h](bytecode/bytecode_versions.h)
- [bytecode_generator.py](bytecode_generator.py)
- [helpers/has_funcref.gd](helpers/has_funcref.gd)
- [helpers/has_inverse_lerp.gd](helpers/has_inverse_lerp.gd)
- [helpers/has_is_equal_approx.gd](helpers/has_is_equal_approx.gd)
- [helpers/has_lerp_angle.gd](helpers/has_lerp_angle.gd)
- [helpers/has_move_toward.gd](helpers/has_move_toward.gd)
- [helpers/has_ord.gd](helpers/has_ord.gd)
- [helpers/has_smoothstep.gd](helpers/has_smoothstep.gd)
- [helpers/has_to_json.gd](helpers/has_to_json.gd)
- [helpers/has_type_exists.gd](helpers/has_type_exists.gd)
- [helpers/has_var2str.gd](helpers/has_var2str.gd)
- [misc/bytecode_versions.cpp.inc](misc/bytecode_versions.cpp.inc)
- [misc/bytecode_versions.json](misc/bytecode_versions.json)

</details>



The Version Management system handles the complex task of supporting GDScript bytecode decompilation across all versions of the Godot Engine, from 1.0 to the latest development builds. This system maintains a registry of bytecode format variants and provides mechanisms for selecting the appropriate decompiler based on version detection heuristics and continuity testing.

For information about the actual bytecode decompilation process, see [Bytecode Decompilation](#4.1).

## Architecture Overview

The version management system consists of four primary components: a version registry, automatically generated bytecode version classes, metadata management, and a code generation pipeline.

```mermaid
graph TB
    subgraph "Metadata Sources"
        JSON["bytecode_versions.json<br/>Version Metadata"]
        HIST["BYTECODE_HISTORY.md<br/>Historical Documentation"]
    end
    
    subgraph "Code Generation"
        GEN["bytecode_generator.py<br/>Code Generator"]
        TEMPL["Template Files<br/>.h.inc, .cpp.inc"]
    end
    
    subgraph "Generated Registry"
        REG_H["bytecode_versions.h<br/>Registry Header"]
        REG_CPP["bytecode_versions.cpp<br/>Registry Implementation"]
        CLASSES["GDScriptDecomp_*<br/>Version Classes"]
    end
    
    subgraph "Runtime System"
        CREATE["create_decomp_for_commit()"]
        DETECT["BytecodeTester Heuristics"]
        SELECT["get_decomps_for_bytecode_ver()"]
    end
    
    JSON --> GEN
    HIST --> JSON
    GEN --> REG_H
    GEN --> REG_CPP
    GEN --> CLASSES
    TEMPL --> GEN
    
    REG_H --> CREATE
    REG_CPP --> CREATE
    CLASSES --> CREATE
    CREATE --> SELECT
    DETECT --> SELECT
    
    style JSON fill:#f9f9f9
    style GEN fill:#e1f5fe
    style CREATE fill:#fff3e0
```

**Sources:** [bytecode/bytecode_versions.h:1-38](), [bytecode_generator.py:1-111](), [misc/bytecode_versions.json:1-123](), [bytecode/bytecode_tester.h:1-17]()

## Version Registry System

The registry maintains a comprehensive database of all supported GDScript bytecode versions through the `GDScriptDecompVersion` structure and associated lookup functions.

### Version Data Structure

Each bytecode version is represented by a `GDScriptDecompVersion` struct containing essential metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `commit` | `int` | Git commit hash identifier (hex) |
| `name` | `String` | Human-readable version description |
| `bytecode_version` | `int` | Numeric bytecode format version (e.g., 10, 101) |
| `is_dev` | `bool` | Whether this is a development/unstable version |
| `min_version` | `String` | Minimum compatible engine version |
| `max_version` | `String` | Maximum compatible engine version |
| `parent` | `int` | Parent version for inheritance/derivation |
| `custom` | `Dictionary` | Definitions for user-defined custom bytecode |

**Sources:** [bytecode/bytecode_versions.h:6-38](), [misc/bytecode_versions.cpp.inc:72-116]()

### Registry Functions

The system provides primary registry functions for version management via `GDScriptDecompVersion` and `GDScriptDecomp` static methods:

```mermaid
graph LR
    subgraph "Registry API"
        CREATE["create_decomp_for_commit(hash)"]
        GET_BY_VER["get_decomps_for_bytecode_ver(ver, dev)"]
        GET_VERSIONS["get_decomp_versions(dev, major)"]
        REGISTER_CUSTOM["register_decomp_version_custom(def)"]
    end
    
    subgraph "Internal Data"
        ARRAY["decomp_versions[]<br/>Static Array"]
        SWITCH["Commit Hash Switch"]
        CLASSES["Generated Classes"]
    end
    
    CREATE --> SWITCH
    SWITCH --> CLASSES
    GET_BY_VER --> ARRAY
    GET_VERSIONS --> ARRAY
    REGISTER_CUSTOM --> ARRAY
    ARRAY --> CLASSES
    
    style CREATE fill:#e8f5e8
    style GET_BY_VER fill:#fff2cc
    style GET_VERSIONS fill:#f3e5f5
```

**Sources:** [bytecode/bytecode_versions.cpp:136-180](), [bytecode/bytecode_versions.h:28-35](), [misc/bytecode_versions.cpp.inc:15-64]()

## Bytecode Version Classes

Each supported bytecode variant is implemented as a separate class inheriting from `GDScriptDecomp`, providing version-specific token mappings and function lists. These classes are typically named `GDScriptDecomp_[commit_hash]`.

### Class Structure and Mapping

Individual bytecode version classes follow a consistent pattern defined in [bytecode/bytecode_base.h:15-226](). They implement:
- `get_function_name(int p_func)`: Maps engine function indices to names.
- `get_function_arg_count(int p_func)`: Returns expected argument ranges.
- `get_global_token(int p_token)`: Maps version-specific token values to the unified `GlobalToken` enum.

**Example: GDScriptDecomp_85585c7 (Godot 2.1.2)**
This version introduced the `ColorN` function [BYTECODE_HISTORY.md:43]().
- **Functions:** Includes `ColorN` with argument count (1, 2) [bytecode/bytecode_85585c7.cpp:72]().
- **Tokens:** Includes `TK_PR_ENUM` [bytecode/bytecode_85585c7.cpp:161]().

**Sources:** [bytecode/bytecode_85585c7.cpp:8-230](), [bytecode/bytecode_1ca61a3.cpp:8-250]()

## Version Detection Heuristics

When a specific version is not known, `BytecodeTester` provides heuristics to identify the correct decompiler.

### Continuity Testing
The system identifies "discontinuities" where token or function indices shifted between engine commits.
- **Function Discontinuities**: The tester checks if a specific index refers to `typeof` vs `type_exists` or `str` vs `print` based on the known history of the `funcs` array [bytecode/bytecode_tester.cpp:19-41]().
- **Token Discontinuities**: Identifies shifts in the `Token` enum, such as the insertion of `TK_PR_ENUM` or `TK_PR_AWAIT` [bytecode/bytecode_tester.cpp:44-71]().

### Feature Detection Scripts (helpers/)
The `helpers/` directory contains GDScript snippets used to verify engine capabilities during identification:
- `has_type_exists.gd`: Checks for the presence of the `type_exists` function.
- `has_var2str.gd`: Checks for the presence of `var2str`.
- `has_is_equal_approx.gd`: Checks for 3.1+ math functions.

**Sources:** [bytecode/bytecode_tester.cpp:15-85](), [bytecode/bytecode_tester.h:7-17]()

## Code Generation System

The entire version management system is automatically generated from metadata using `bytecode_generator.py`, ensuring consistency across dozens of bytecode variants.

### Generation Pipeline

```mermaid
graph TD
    subgraph "Input Sources"
        META["bytecode_versions.json"]
        TEMPLATES["Template Files (.inc)"]
        BUILTIN["builtin_func_arg_elements"]
    end
    
    subgraph "Generator Components"
        CLASS_GEN["BytecodeClass Generator"]
        REGISTRY_GEN["Registry Generator"]
    end
    
    subgraph "Output Files"
        HEADERS["bytecode_[hash].h"]
        IMPLS["bytecode_[hash].cpp"]
        VERSIONS_CPP["bytecode_versions.cpp"]
    end
    
    META --> CLASS_GEN
    TEMPLATES --> REGISTRY_GEN
    BUILTIN --> CLASS_GEN
    
    CLASS_GEN --> HEADERS
    CLASS_GEN --> IMPLS
    REGISTRY_GEN --> VERSIONS_CPP
    
    style CLASS_GEN fill:#fff3e0
    style REGISTRY_GEN fill:#f3e5f5
```

**Sources:** [bytecode_generator.py:1-111](), [bytecode_generator.py:127-238](), [misc/bytecode_versions.cpp.inc:1-33]()

### Version Metadata Management

The generator processes `misc/bytecode_versions.json`, which tracks:
- `added_tokens` / `removed_tokens`: Changes to the tokenizer [misc/bytecode_versions.json:12-13]().
- `renamed_functions`: Function name shifts [misc/bytecode_versions.json:16]().
- `parent`: The base version to derive from [misc/bytecode_versions.json:10]().

## Version Hierarchy and History

The system maintains a chronological record of bytecode evolution in `BYTECODE_HISTORY.md`. This history informs the parent-child relationships in the registry.

### Major Branch Transitions
- **Branch 1.0 to 1.1**: Added `load`, `funcref`, and `SETGET` [BYTECODE_HISTORY.md:7-12]().
- **Branch 2.0 to 2.1**: Introduced `ONREADY`, `BREAKPOINT`, and `Color8` [BYTECODE_HISTORY.md:29-34]().
- **Branch 3.x to 4.x**: Major jump to `bytecode_version 100` (GDScript 2.0), introducing `AWAIT`, `SUPER`, and `TRAIT` [bytecode/bytecode_base.h:142-146](), [BYTECODE_HISTORY.md:86-110]().

**Sources:** [BYTECODE_HISTORY.md:1-120](), [bytecode/bytecode_base.h:29-31]()

---

# Page: Export Systems

# Export Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/export_report.cpp](exporters/export_report.cpp)
- [exporters/export_report.h](exporters/export_report.h)
- [exporters/obj_exporter.cpp](exporters/obj_exporter.cpp)
- [exporters/obj_exporter.h](exporters/obj_exporter.h)
- [exporters/resource_exporter.cpp](exporters/resource_exporter.cpp)
- [exporters/resource_exporter.h](exporters/resource_exporter.h)
- [exporters/scene_exporter.cpp](exporters/scene_exporter.cpp)
- [exporters/scene_exporter.h](exporters/scene_exporter.h)
- [utility/shader_material_converter.cpp](utility/shader_material_converter.cpp)
- [utility/shader_material_converter.h](utility/shader_material_converter.h)

</details>



## Purpose and Scope

The Export Systems provide comprehensive functionality for converting Godot Engine resources and assets from their native binary formats to standard interchange formats. These systems enable users to extract and convert scenes, textures, translations, and other assets from Godot projects for use in external tools or for project recovery purposes.

The export systems handle format conversion, cross-version compatibility, and metadata preservation during the extraction process. For information about the core import/export engine that coordinates these systems, see [Import and Export Engine](#2.1). For details about resource loading and compatibility handling, see [Resource Loading and Compatibility](#2.2).

## Export System Architecture

```mermaid
graph TB
    subgraph "Export System Core"
        RE["ResourceExporter<br/>(Base Class)"]
        ER["ExportReport<br/>(Results & Metadata)"]
        II["ImportInfo<br/>(Import Parameters)"]
    end
    
    subgraph "Specialized Exporters"
        SE["SceneExporter<br/>(.tscn → .gltf/.obj)"]
        TE["TextureExporter<br/>(.tex → .png/.bmp/.tga)"]
        TRE["TranslationExporter<br/>(.translation → .csv)"]
        OE["ObjExporter<br/>(.mesh → .obj/.mtl)"]
        GE["GDScriptExporter<br/>(.gdc/.gde → .gd)"]
    end
    
    subgraph "Output Formats"
        GLTF["glTF/GLB Files"]
        OBJ["OBJ/MTL Files"]
        PNG["PNG/BMP/TGA Images"]
        CSV["CSV Translation Files"]
        SVG["SVG Vector Graphics"]
        GD["GDScript Source"]
    end
    
    subgraph "Support Systems"
        COMMON["gdre::common<br/>(Utilities)"]
        RCL["ResourceCompatLoader<br/>(Cross-version Loading)"]
        SMC["ShaderMaterialConverter<br/>(Shader Translation)"]
    end
    
    RE --> SE
    RE --> TE
    RE --> TRE
    RE --> OE
    
    SE --> GLTF
    SE --> OBJ
    TE --> PNG
    TRE --> CSV
    TE --> SVG
    OE --> OBJ
    
    SE --> RCL
    SE --> SMC
    TE --> RCL
    
    SE --> COMMON
    TE --> COMMON
    TRE --> COMMON
    OE --> COMMON
    
    SE --> ER
    TE --> ER
    TRE --> ER
    OE --> ER
    
    ER --> II
```

Sources: [exporters/scene_exporter.h:20-72](), [exporters/resource_exporter.h:7-32](), [exporters/obj_exporter.h:6-45](), [exporters/export_report.h:9-118]()

## ResourceExporter Base Class

The `ResourceExporter` class [exporters/resource_exporter.h:7-32]() serves as the abstract base for all export implementations, defining the common interface and workflow for asset conversion. It provides hooks for multithreading support [exporters/resource_exporter.cpp:30-32]() and version detection [exporters/resource_exporter.cpp:23-28]().

```mermaid
classDiagram
    class ResourceExporter {
        +export_file(out_path, res_path) Error
        +export_resource(output_dir, import_info) ExportReport
        +get_handled_types(types) void
        +get_handled_importers(importers) void
        +supports_multithread() bool
        +supports_nonpack_export() bool
        +get_name() String
        #handles_import(importer, resource_type) bool
    }
    
    class SceneExporter {
        +export_file_with_options(out_path, res_path, options) ExportReport
        +export_file_to_non_glb(src_path, dest_path, iinfo) Error
        +prebatch_export() void
        +postbatch_export() void
    }
    
    class ObjExporter {
        +write_meshes_to_obj(meshes, path) Error
        +write_materials_to_mtl(materials, path, output_dir) Error
        +rewrite_import_params(import_info, mesh_info) void
    }
    
    ResourceExporter <|-- SceneExporter
    ResourceExporter <|-- ObjExporter
```

Sources: [exporters/resource_exporter.h:7-32](), [exporters/scene_exporter.h:20-72](), [exporters/obj_exporter.h:6-45]()

## Scene and Mesh Export

The `SceneExporter` [exporters/scene_exporter.h:20-72]() handles conversion of Godot scenes to industry-standard 3D formats, primarily glTF (via `GLBExporterInstance`) and OBJ. It performs comprehensive dependency resolution, animation track conversion for Godot 4 compatibility [exporters/scene_exporter.h:179-180](), and material conversion using the `ShaderMaterialConverter` [utility/shader_material_converter.h:10-95]().

For details, see [Scene and Mesh Export](#5.1).

### Import Parameter Rewriting
The exporter reconstructs import parameters for meshes using `ObjExporter::MeshInfo` [exporters/obj_exporter.h:17-29]() to ensure that re-imported assets in the recovered project maintain their original properties such as tangents, LODs, and shadow meshes [exporters/obj_exporter.cpp:235-245]().

Sources: [exporters/scene_exporter.cpp:1-108](), [exporters/obj_exporter.cpp:154-210](), [utility/shader_material_converter.cpp:124-148]()

## Texture Export System

The texture export system converts Godot texture resources (`.tex`, `.stex`, `.ctex`) to standard image formats like PNG, BMP, and TGA. It utilizes `TextureLoaderCompat` to handle various VRAM compression formats across different Godot versions and supports SVG conversion for vector assets.

For details, see [Texture Export](#5.2).

Sources: [exporters/resource_exporter.cpp:207-215](), [utility/common.cpp:166-386]()

## Translation Export System

The `TranslationExporter` recovers localization data from Godot's binary `.translation` files. It leverages the `OptimizedTranslationExtractor` to recover original keys from hashed data, allowing for the regeneration of source CSV files.

For details, see [Translation Export](#5.3).

Sources: [exporters/export_report.h:13-20]()

## Audio and Script Export

This system handles the extraction of audio streams (WAV, OGG, MP3) and the restoration of GDScript source code from compiled bytecode (`.gdc`, `.gde`). It also manages the export of font resources and other miscellaneous binary assets.

For details, see [Audio and Script Export](#5.4).

Sources: [exporters/resource_exporter.h:34-60](), [exporters/export_report.cpp:61-109]()

## Export Reports

Every export operation produces an `ExportReport` [exporters/export_report.h:9-118](), which tracks the success of the operation, logs error messages [exporters/export_report.h:87-90](), and records metadata such as `loss_type` (e.g., whether a texture was recovered from a lossy format) [exporters/export_report.h:78-79]().

### Export Report Metadata Status
The system tracks the state of recovered metadata via the `MetadataStatus` enum [exporters/export_report.h:13-20]():
* `NOT_DIRTY`: No changes needed.
* `REWRITTEN`: Metadata was successfully reconstructed.
* `FAILED`: Metadata recovery failed.
* `MD5_FAILED`: The recovered file does not match the expected checksum.

Sources: [exporters/export_report.h:13-20](), [exporters/export_report.cpp:61-109]()

---

# Page: Scene and Mesh Export

# Scene and Mesh Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/paths.py](build/paths.py)
- [compat/fake_mesh.cpp](compat/fake_mesh.cpp)
- [compat/fake_mesh.h](compat/fake_mesh.h)
- [exporters/obj_exporter.cpp](exporters/obj_exporter.cpp)
- [exporters/obj_exporter.h](exporters/obj_exporter.h)
- [exporters/scene_exporter.cpp](exporters/scene_exporter.cpp)
- [exporters/scene_exporter.h](exporters/scene_exporter.h)
- [exporters/shaderfile_exporter.cpp](exporters/shaderfile_exporter.cpp)
- [exporters/shaderfile_exporter.h](exporters/shaderfile_exporter.h)
- [spirv-interop/spirv-transpiler.cpp](spirv-interop/spirv-transpiler.cpp)
- [spirv-interop/spirv-transpiler.h](spirv-interop/spirv-transpiler.h)
- [utility/shader_material_converter.cpp](utility/shader_material_converter.cpp)
- [utility/shader_material_converter.h](utility/shader_material_converter.h)

</details>



This page documents GDRE's scene and mesh export system, which enables conversion of 3D scenes and mesh resources from Godot projects into standard interchange formats. The system provides export capabilities for glTF, OBJ, and Godot's native scene formats, handling complex dependency resolution and cross-version compatibility.

For texture export capabilities, see [Texture Export](#5.2). For general import/export engine documentation, see [Import and Export Engine](#2.1).

## Architecture Overview

The scene and mesh export system consists of two primary exporters that work together to handle different aspects of 3D asset conversion. The `SceneExporter` handles high-level scene structure and glTF serialization, while `ObjExporter` focuses on raw mesh data extraction.

### System Entity Map

This diagram associates system components with their corresponding classes and implementation files.

```mermaid
graph TB
    subgraph "Export Logic [Code Entity Space]"
        SE_C["SceneExporter (scene_exporter.cpp)"]
        GEI_C["GLBExporterInstance (scene_exporter.cpp)"]
        OE_C["ObjExporter (obj_exporter.cpp)"]
        SMC_C["ShaderMaterialConverter (shader_material_converter.cpp)"]
        SFE_C["ShaderFileExporter (shaderfile_exporter.cpp)"]
    end
    
    subgraph "Godot Engine Integration"
        GD["GLTFDocument"]
        GS["GLTFState"]
        RCL["ResourceCompatLoader"]
    end
    
    subgraph "Data Flow"
        SE_C --> GEI_C
        GEI_C --> GD
        GEI_C --> GS
        GEI_C --> SMC_C
        SE_C --> OE_C
        OE_C --> RCL
    end
```

Sources: [exporters/scene_exporter.h:20-103](), [exporters/obj_exporter.h:6-45](), [utility/shader_material_converter.h:10-95](), [exporters/shaderfile_exporter.h:1-20]()

## SceneExporter and GLBExporterInstance

The `SceneExporter` class serves as the primary interface for converting Godot 3D scenes. For glTF/GLB exports, it instantiates a `GLBExporterInstance` to manage the stateful lifecycle of a single scene export operation.

### Scene Instantiation Lifecycle

The export process follows a strict lifecycle to ensure all dependencies are resolved before the scene is passed to the glTF serializer.

```mermaid
sequenceDiagram
    participant SE as SceneExporter
    participant GEI as GLBExporterInstance
    participant RCL as ResourceCompatLoader
    participant GD as GLTFDocument

    SE->>GEI: _initial_set(src_path, report)
    GEI->>GEI: _load_deps()
    GEI->>RCL: fake_load(dependencies)
    GEI->>GEI: _load_scene()
    GEI->>GEI: _instantiate_scene(PackedScene)
    GEI->>GEI: _set_stuff_from_instanced_scene(root)
    GEI->>GD: append_from_scene(root, state)
    GEI->>GEI: _export_instanced_scene(root, dest_path)
    GEI->>GEI: _update_import_params(dest_path)
```

Sources: [exporters/scene_exporter.cpp:1152-1185](), [exporters/scene_exporter.cpp:1232-1324](), [exporters/scene_exporter.h:76-192]()

### Key Functions and Methods

*   **`_load_deps()`**: Recursively identifies and loads all resources required by the scene, including meshes, materials, and textures [exporters/scene_exporter.cpp:830-854]().
*   **`_instantiate_scene()`**: Creates a live `Node` tree from a `PackedScene` resource, allowing the exporter to inspect spatial relationships and node properties [exporters/scene_exporter.cpp:1152-1185]().
*   **`_set_stuff_from_instanced_scene()`**: Traverses the instantiated tree to identify animations, skeleton structures, and physics nodes [exporters/scene_exporter.cpp:1232-1324]().
*   **`register_physics_extension()`**: Ensures the `GLTFDocumentExtensionPhysics` is active during export to preserve collision shapes in the glTF output [exporters/scene_exporter.cpp:99-108]().

## ObjExporter Class

The `ObjExporter` specializes in converting mesh resources to Wavefront OBJ format. It supports both real `ArrayMesh` resources and GDRE's `FakeMesh` compatibility objects.

### Mesh Processing Implementation

The core logic resides in `_write_meshes_to_obj`, which iterates through mesh surfaces and converts Godot's vertex arrays into OBJ strings.

```mermaid
graph TD
    subgraph "ObjExporter Pipeline"
        LD["load_meshes()"] --> WM["_write_meshes_to_obj()"]
        WM --> TR["Triplet Deduplication"]
        TR --> FL["format_obj_line()"]
        FL --> FA["FileAccess::store_line()"]
        WM --> MTL["write_materials_to_mtl()"]
    end
```

Sources: [exporters/obj_exporter.cpp:154-303](), [exporters/obj_exporter.cpp:125-150]()

### Triplet-Based Deduplication
To optimize the OBJ output, the exporter uses a `Triplet` struct to identify and deduplicate identical vertex/UV/normal combinations.
*   **`Triplet`**: Stores `Vector3` position, `Vector2` UV, `Vector3` normal, and `Color` [exporters/obj_exporter.cpp:18-49]().
*   **`TripletHasher`**: Provides a custom hash function for the `HashMap` used during deduplication [exporters/obj_exporter.cpp:51-55]().

## Material and Shader Conversion

GDRE includes specialized utilities to handle the conversion of Godot's `ShaderMaterial` and `BaseMaterial3D` during the export process.

### ShaderMaterialConverter
This class handles the mapping of shader uniforms to standard material properties.
*   **`convert_shader_material_to_base_material()`**: Attempts to convert a `ShaderMaterial` into a `BaseMaterial3D` by parsing uniform names and values [utility/shader_material_converter.cpp:211-300]().
*   **`UniformInfo`**: A helper struct that stores metadata about shader variables, including hints (e.g., `hint_albedo`) and data types [utility/shader_material_converter.h:12-82]().

### ShaderFileExporter
For Godot 4.x projects using `RDShaderFile` (SPIR-V based shaders), the `ShaderFileExporter` utilizes `spirv-cross` to transpile bytecode back into GLSL source code.
*   **`export_file()`**: Entry point for converting `.glsl` or `.res` shader files [exporters/shaderfile_exporter.cpp:17-100]().
*   **`spirv_interop::compile_iteration()`**: Calls the underlying `spirv-cross` library to perform the transpilation [spirv-interop/spirv-transpiler.cpp:39-172]().

## Dependency Resolution and UIDs

The scene export system relies on a `dep_info` structure to track and resolve resource paths, especially when UIDs are involved.

| Field | Role |
| :--- | :--- |
| `uid` | The `ResourceUID` identifier [exporters/scene_exporter.cpp:52](). |
| `dep` | The original dependency path string [exporters/scene_exporter.cpp:53](). |
| `remap` | The resolved local path on the filesystem [exporters/scene_exporter.cpp:54](). |
| `exists` | Boolean flag indicating if the resource was found [exporters/scene_exporter.cpp:59](). |

Sources: [exporters/scene_exporter.cpp:51-64]()

## FakeMesh Compatibility Layer

When exporting meshes from older Godot versions or in multithreaded environments, GDRE uses `FakeMesh`. This class inherits from `Mesh` and provides a storage container for surface data that Godot's standard `ArrayMesh` might not be able to load directly due to version mismatches.

*   **`_convert_old_array()`**: Converts vertex array formats from Godot 2.x/3.x to the format expected by the current engine [compat/fake_mesh.cpp:101-114]().
*   **`_fix_array_compatibility()`**: Handles low-level byte manipulation to align vertex attributes across engine versions [compat/fake_mesh.cpp:127-142]().

Sources: [compat/fake_mesh.h:50-159](), [compat/fake_mesh.cpp:101-142]()

---

# Page: Texture Export

# Texture Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/image_enum_compat.cpp](compat/image_enum_compat.cpp)
- [compat/image_enum_compat.h](compat/image_enum_compat.h)
- [compat/image_parser_v2.cpp](compat/image_parser_v2.cpp)
- [compat/image_parser_v2.h](compat/image_parser_v2.h)
- [compat/texture_loader_compat.cpp](compat/texture_loader_compat.cpp)
- [compat/texture_loader_compat.h](compat/texture_loader_compat.h)
- [exporters/texture_exporter.cpp](exporters/texture_exporter.cpp)
- [exporters/texture_exporter.h](exporters/texture_exporter.h)
- [external/vtracer/.gitignore](external/vtracer/.gitignore)
- [external/vtracer/Cargo.lock](external/vtracer/Cargo.lock)
- [external/vtracer/Cargo.toml](external/vtracer/Cargo.toml)
- [external/vtracer/build.rs](external/vtracer/build.rs)
- [external/vtracer/cbindgen.toml](external/vtracer/cbindgen.toml)
- [external/vtracer/include/vtracer/gifski.h](external/vtracer/include/vtracer/gifski.h)
- [external/vtracer/src/capi.rs](external/vtracer/src/capi.rs)
- [external/vtracer/src/config.rs](external/vtracer/src/config.rs)
- [external/vtracer/src/converter.rs](external/vtracer/src/converter.rs)
- [external/vtracer/src/lib.rs](external/vtracer/src/lib.rs)
- [external/vtracer/src/main.rs](external/vtracer/src/main.rs)
- [external/vtracer/src/python.rs](external/vtracer/src/python.rs)
- [external/vtracer/src/svg.rs](external/vtracer/src/svg.rs)
- [utility/common.cpp](utility/common.cpp)
- [utility/common.h](utility/common.h)
- [utility/image_saver.cpp](utility/image_saver.cpp)
- [utility/image_saver.h](utility/image_saver.h)
- [utility/resource_info.cpp](utility/resource_info.cpp)
- [utility/resource_info.h](utility/resource_info.h)

</details>



This document covers the texture export system in GDRE, which converts Godot texture resources to standard image formats. The system handles various texture types including regular textures, atlas textures, bitmaps, and 3D textures, supporting export to formats like PNG, JPG, TGA, BMP, SVG, DDS, and EXR.

For information about scene and mesh export, see [Scene and Mesh Export](5.1). For translation export functionality, see [Translation Export](5.3).

## System Architecture

The texture export system is built around the `TextureExporter` class, which coordinates with image format utilities and compatibility layers to handle texture conversion across different Godot Engine versions. It relies heavily on `TextureLoaderCompat` to identify and load disparate texture formats (V2/V3/V4) and `ImageSaver` for the final disk write.

### Entity Relationship Diagram

```mermaid
graph TB
    subgraph "Exporters [exporters/]"
        TE["TextureExporter"]
        RE["ResourceExporter"]
        ER["ExportReport"]
    end
    
    subgraph "Compatibility Layer [compat/]"
        TLC["TextureLoaderCompat"]
        IP2["ImageParserV2"]
        IEC["ImageEnumCompat"]
        RCL["ResourceCompatLoader"]
    end
    
    subgraph "Utility [utility/]"
        IS["ImageSaver"]
        RI["ResourceInfo"]
    end
    
    subgraph "External/Native"
        VT["vtracer (Rust/SVG)"]
        TGA["tga.h (External)"]
    end
    
    TE -- "inherits" --> RE
    TE -- "uses" --> TLC
    TE -- "uses" --> IS
    TE -- "generates" --> ER
    
    TLC -- "identifies" --> RI
    TLC -- "uses" --> IEC
    TLC -- "calls" --> IP2
    
    IS -- "wraps" --> VT
    IS -- "wraps" --> TGA
    
    ER -- "stores" --> RI
```

Sources: [exporters/texture_exporter.h:5-32](), [compat/texture_loader_compat.h:12-64](), [utility/image_saver.h:5-37](), [utility/resource_info.h:10-85]()

## Supported Texture Types

The `TextureExporter` handles multiple Godot texture resource types through specialized conversion methods. `TextureLoaderCompat` defines the `TextureVersionType` enum to distinguish between formats across engine versions [compat/texture_loader_compat.h:14-31]().

| Texture Type | Handler Method | Description |
|-------------|----------------|-------------|
| `Texture2D` | `_convert_tex()` | Standard 2D textures including `CompressedTexture2D` (stex/ctex) |
| `AtlasTexture` | `_convert_atex()` | Texture atlases with region and margin data |
| `BitMap` | `_convert_bitmap()` | 1-bit bitmap textures converted to L8/RGB8 |
| `Texture3D` | `_convert_3d()` | 3D volume textures (tex3d/ctex3d) |
| `TextureLayered` | `_convert_layered_2d()` | Layered 2D textures (texarr/ctexarray) |

Sources: [exporters/texture_exporter.h:8-16](), [compat/texture_loader_compat.h:14-31]()

## Export Process Flow

The export pipeline begins with version detection and ends with import parameter reconstruction for the recovered project.

```mermaid
flowchart TD
    Start["export_file()"] --> Recognize["TextureLoaderCompat::recognize()"]
    Recognize --> GetInfo["TextureLoaderCompat::get_resource_info()"]
    GetInfo --> Dispatch{"Texture Type Dispatch"}
    
    Dispatch -->|"BitMap"| CB["_convert_bitmap()"]
    Dispatch -->|"Atlas"| CA["_convert_atex()"]
    Dispatch -->|"Layered/3D"| C3L["_convert_3d() / _convert_layered_2d()"]
    Dispatch -->|"Standard"| CT["_convert_tex()"]
    
    CB --> LoadBM["load_image_from_bitmap()"]
    CA --> LoadAtlas["ResourceCompatLoader::load()"]
    CT --> LoadTex["TextureLoaderCompat::load_data..."]
    
    LoadBM & LoadAtlas & LoadTex --> Decompress["GDRE_ERR_DECOMPRESS_OR_FAIL"]
    Decompress --> Save["ImageSaver::save_image()"]
    
    Save --> Params["decompress_and_set_tex_params()"]
    Params --> End["Export Complete"]
```

Sources: [exporters/texture_exporter.cpp:475-489](), [compat/texture_loader_compat.cpp:99-171](), [utility/image_saver.h:39-46]()

## Image Format Support

The `ImageSaver` class provides a unified interface for saving `Image` objects to various disk formats, handling decompression and format conversion as needed [utility/image_saver.cpp:51-96]().

### Built-in and Custom Formats
- **PNG/JPG/WebP**: Uses Godot's native `Image` save methods [utility/image_saver.cpp:62-67]().
- **TGA**: Uses a custom `GodotFileInterface` to bridge the external TGA library with Godot's `FileAccess` [utility/image_saver.cpp:110-142]().
- **BMP**: Custom implementation supporting 24-bit (RGB) and 32-bit (RGBA with V4 headers) [utility/image_saver.cpp:144-213]().
- **SVG**: Leverages the `vtracer` library (Rust-based) for raster-to-vector conversion [utility/image_saver.cpp:70-71]().
- **HDR/EXR**: Supports high dynamic range formats, converting `RGBE9995` to `RGBAF` where necessary [utility/image_saver.cpp:74-85]().

Sources: [utility/image_saver.cpp:51-96](), [utility/image_saver.cpp:144-213]()

## Compatibility System

The compatibility layer allows GDRE to read textures from Godot 2.x, 3.x, and 4.x projects seamlessly.

### Version Detection
`TextureLoaderCompat::recognize` inspects file headers to identify the format:
- `GDST`: V3 StreamTexture2D [compat/texture_loader_compat.cpp:117-118]()
- `GST2`: V4 CompressedTexture2D [compat/texture_loader_compat.cpp:129-130]()
- `RSRC/RSCC`: Legacy V2 Binary Resources [compat/texture_loader_compat.cpp:131-132]()

### Legacy Image Parsing
For Godot 2.x, `ImageParserV2` handles:
- **Indexed Images**: `convert_indexed_image` transforms `IMAGE_FORMAT_INDEXED` (with palettes) and `IMAGE_FORMAT_INTENSITY` into standard `RGBA8` [compat/image_parser_v2.cpp:23-71]().
- **V2 Encoding**: Decodes `IMAGE_ENCODING_LOSSLESS` (PNG) and `IMAGE_ENCODING_RAW` data from binary streams [compat/image_parser_v2.cpp:176-220]().

### Enum Translation
`ImageEnumCompat` maps format identifiers across versions. For example, it maps V2 `BC1` to V4 `FORMAT_DXT1` [compat/image_enum_compat.cpp:290-291]().

Sources: [compat/texture_loader_compat.cpp:99-171](), [compat/image_parser_v2.cpp:23-71](), [compat/image_enum_compat.cpp:279-306]()

## Import Parameter Generation

A critical feature of the `TextureExporter` is reconstructing the `.import` file settings. The `decompress_and_set_tex_params` function populates a `ResourceInfo` object with metadata found during decompression [exporters/texture_exporter.cpp:119-393]().

### Key Parameter Mappings
- **Compression Mode**: Detects if a texture was VRAM compressed, Lossy (WebP), or Lossless [exporters/texture_exporter.cpp:121-142]().
- **VRAM Compression**: Detects `high_quality` settings (BPTC/ASTC vs S3TC/ETC2) [exporters/texture_exporter.cpp:128-131]().
- **Normal Maps**: Detects if the texture was imported as a normal map by checking the `FORMAT_BIT_DETECT_NORMAL` flag [compat/texture_loader_compat.cpp:33]().

Sources: [exporters/texture_exporter.cpp:119-393](), [compat/texture_loader_compat.cpp:23-35]()

---

# Page: Translation Export

# Translation Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/ico_loader.cpp](compat/ico_loader.cpp)
- [compat/ico_loader.h](compat/ico_loader.h)
- [compat/input_event_parser_v2.cpp](compat/input_event_parser_v2.cpp)
- [compat/optimized_translation_extractor.cpp](compat/optimized_translation_extractor.cpp)
- [compat/optimized_translation_extractor.h](compat/optimized_translation_extractor.h)
- [exporters/translation_exporter.cpp](exporters/translation_exporter.cpp)
- [exporters/translation_exporter.h](exporters/translation_exporter.h)

</details>



Translation Export handles the conversion of Godot translation resources to CSV format, with specialized support for recovering translation keys from `OptimizedTranslation` resources where the original keys have been optimized away.

## System Overview

The Translation Export system consists of two main components: the `TranslationExporter` class that handles the export process, and the `OptimizedTranslationExtractor` class that provides access to compressed translation data.

Title: Translation Export Architecture
```mermaid
graph TB
    subgraph "Translation Export System"
        TE["TranslationExporter"] 
        OTE["OptimizedTranslationExtractor"]
        KW["KeyWorker"]
    end
    
    subgraph "Input Resources"
        OT["OptimizedTranslation"]
        REG["Regular Translation"]
        II["ImportInfo"]
    end
    
    subgraph "Key Recovery Pipeline"
        RS["Resource Strings"]
        S1["Stage 1: Direct Match"]
        S2["Stage 2: Partial Match"]
        S3["Stage 3: Prefix/Suffix"]
        S4["Stage 4: Combinations"]
    end
    
    subgraph "Output"
        CSV["CSV File"]
        ER["Export Report"]
    end
    
    OT --> OTE
    REG --> TE
    II --> TE
    
    TE --> KW
    OTE --> KW
    
    RS --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    
    KW --> S1
    S4 --> CSV
    TE --> ER
```

Sources: [exporters/translation_exporter.h:5-41](), [exporters/translation_exporter.cpp:20-28](), [compat/optimized_translation_extractor.h:6-79]()

## Translation Export Process

The export process begins when `TranslationExporter::export_file()` is called with an output path and resource path. The exporter loads the corresponding import information via `ImportInfo::load_from_file()` and delegates to `export_resource()` for the actual conversion work [exporters/translation_exporter.cpp:20-28]().

Title: Translation Export Logic Flow
```mermaid
flowchart TD
    EF["TranslationExporter::export_file()"] --> LII["ImportInfo::load_from_file()"]
    LII --> ER["TranslationExporter::export_resource()"]
    
    ER --> CT["Check Translation Type"]
    CT --> |OptimizedTranslation| OTE["OptimizedTranslationExtractor::create_from()"]
    CT --> |Regular Translation| DT["Direct Translation"]
    
    OTE --> KR["Key Recovery Process"]
    DT --> CSV["Generate CSV"]
    KR --> CSV
    CSV --> REP["Create Export Report"]
    
    subgraph "Key Recovery"
        KR --> KW["Initialize KeyWorker"]
        KW --> RS["Load Resource Strings"]
        RS --> MS["Multi-Stage Algorithm"]
        MS --> GK["Generate Keys"]
    end
```

Sources: [exporters/translation_exporter.cpp:20-28](), [exporters/translation_exporter.cpp:1041-1200](), [compat/optimized_translation_extractor.h:77-77]()

## Key Recovery Algorithm

The core challenge in translation export is recovering the original translation keys from `OptimizedTranslation` resources, where keys have been hashed and optimized away. The `KeyWorker` struct implements a multi-stage algorithm to reconstruct these keys [exporters/translation_exporter.cpp:147-333]().

### Algorithm Stages

The key recovery process consists of multiple stages defined in `KeyWorker::Stage`, each with increasing complexity:

Title: Key Recovery Pipeline Stages
```mermaid
graph TD
    subgraph "Stage 1: Direct Matching"
        S1A["Load all resource strings"]
        S1B["Try each string as key"]
        S1C["Check against translation messages"]
    end
    
    subgraph "Stage 2: Partial Matching"
        S2A["Extract word patterns with regex"]
        S2B["Search for key fragments in strings"]
        S2C["Apply common prefix filtering"]
    end
    
    subgraph "Stage 3: Prefix/Suffix Combinations"
        S3A["Identify common prefixes/suffixes"]
        S3B["Try standard suffixes (Name, Text, etc)"]
        S3C["Test numeric suffix patterns"]
    end
    
    subgraph "Stage 4: Cross Combinations"
        S4A["Combine successful prefixes/suffixes"]
        S4B["Test all permutations"]
        S4C["Apply punctuation variations"]
    end
    
    S1A --> S1B --> S1C
    S1C --> |"Keys still missing"| S2A
    S2A --> S2B --> S2C
    S2C --> |"Keys still missing"| S3A
    S3A --> S3B --> S3C
    S3C --> |"Keys still missing"| S4A
    S4A --> S4B --> S4C
```

Sources: [exporters/translation_exporter.cpp:164-174](), [exporters/translation_exporter.cpp:1041-1200]()

### Key Pattern Analysis

The algorithm analyzes patterns in successfully found keys to guide the search by tracking stats in `KeyWorker` [exporters/translation_exporter.cpp:209-226]():

| Pattern Type | Detection Variable | Application |
|--------------|------------------|-------------|
| Case consistency | `keys_are_all_upper`, `keys_are_all_lower` | Filter candidate strings by case |
| Whitespace usage | `keys_have_whitespace` | Include/exclude spaced variations |
| ASCII limitation | `keys_are_all_ascii` | Filter non-ASCII candidates |
| Common prefixes | `common_to_all_prefix` | Generate prefix combinations |
| Standard Suffixes | `STANDARD_SUFFIXES` | Test common UI patterns (Name, Label, etc.) |
| Punctuation usage | `punctuation_counts` | Identify separator characters like `.` or `_` |

Sources: [exporters/translation_exporter.cpp:53-84](), [exporters/translation_exporter.cpp:209-226](), [exporters/translation_exporter.cpp:772-825]()

### Threshold-Based Success Criteria

The algorithm uses a threshold to determine when sufficient keys have been recovered. The exporter requires that missing keys fall below a specific ratio relative to total messages.

```cpp
static constexpr float threshold = 0.15; // 15% missing allowed (85% recovery)
```

Sources: [exporters/translation_exporter.h:18](), [exporters/translation_exporter.cpp:976-978]()

## OptimizedTranslationExtractor

The `OptimizedTranslationExtractor` class provides low-level access to `OptimizedTranslation` data structures. It inherits from `Translation` to provide a compatible interface while exposing the underlying hash and bucket tables [compat/optimized_translation_extractor.h:6-10]().

### Data Structure Access

Title: OptimizedTranslationExtractor Class Relationship
```mermaid
classDiagram
    class OptimizedTranslationExtractor {
        +Vector~int~ hash_table
        +Vector~int~ bucket_table  
        +Vector~uint8_t~ strings
        +get_message_str(key) String
        +get_message_multipart_str(...) String
        +get_translated_message_list() Vector~String~
        +get_message_hash_set() HashSet~uint32_t~
    }
    
    class OptimizedTranslation {
        <<Engine Class>>
    }
    
    OptimizedTranslationExtractor --|> Translation
    OptimizedTranslationExtractor ..> OptimizedTranslation : "reconstructs from"
```

Sources: [compat/optimized_translation_extractor.h:6-24](), [compat/optimized_translation_extractor.cpp:478-486]()

### Key Search Methods

The extractor provides several methods for testing potential keys against the hashed data:

| Method | Purpose | Usage in Key Recovery |
|--------|---------|----------------------|
| `get_message_str()` | Test single key strings | Stage 1 direct matching |
| `get_message_multipart_str()` | Test composite keys | Prefix/suffix combinations |
| `get_translated_message_list()` | Get all translation values | Initial message indexing |
| `hash_multipart()` | Calculate composite hashes | Multi-part key testing |

Sources: [compat/optimized_translation_extractor.cpp:240-476](), [compat/optimized_translation_extractor.h:56-70]()

## Configuration and Usage

### Integration Points

The `TranslationExporter` handles files with the `.csv.import` extension and the `Translation` or `OptimizedTranslation` resource types [exporters/translation_exporter.cpp:22-23]().

Title: Translation Export System Integration
```mermaid
graph LR
    GS["GDRESettings"] --> RS["Resource Strings"]
    IE["ImportExporter"] --> TE["TranslationExporter"]
    TE --> OTE["OptimizedTranslationExtractor"]
    TE --> TM["TaskManager"]
    
    subgraph "Progress Reporting"
        TM --> PD["Progress Dialog"]
        TE --> ER["ExportReport"]
    end
```

Sources: [exporters/translation_exporter.cpp:1050-1052](), [exporters/translation_exporter.cpp:963-974]()

### Multithreading Support

The `TranslationExporter` explicitly disables multithreading for the overall export task, though the `KeyWorker` internally attempts to use multithreaded key testing where safe [exporters/translation_exporter.h:28]().

```cpp
virtual bool supports_multithread() const override { return false; }
```

Sources: [exporters/translation_exporter.h:28](), [exporters/translation_exporter.cpp:672-728]()

---

# Page: Audio and Script Export

# Audio and Script Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/oggstr_loader_compat.cpp](compat/oggstr_loader_compat.cpp)
- [compat/oggstr_loader_compat.h](compat/oggstr_loader_compat.h)
- [compat/sample_loader_compat.cpp](compat/sample_loader_compat.cpp)
- [compat/sample_loader_compat.h](compat/sample_loader_compat.h)
- [exporters/autoconverted_exporter.cpp](exporters/autoconverted_exporter.cpp)
- [exporters/autoconverted_exporter.h](exporters/autoconverted_exporter.h)
- [exporters/fontfile_exporter.cpp](exporters/fontfile_exporter.cpp)
- [exporters/fontfile_exporter.h](exporters/fontfile_exporter.h)
- [exporters/gdre_test_macros.h](exporters/gdre_test_macros.h)
- [exporters/gdscript_exporter.cpp](exporters/gdscript_exporter.cpp)
- [exporters/gdscript_exporter.h](exporters/gdscript_exporter.h)
- [exporters/mp3str_exporter.cpp](exporters/mp3str_exporter.cpp)
- [exporters/mp3str_exporter.h](exporters/mp3str_exporter.h)
- [exporters/oggstr_exporter.cpp](exporters/oggstr_exporter.cpp)
- [exporters/oggstr_exporter.h](exporters/oggstr_exporter.h)
- [exporters/sample_exporter.cpp](exporters/sample_exporter.cpp)
- [exporters/sample_exporter.h](exporters/sample_exporter.h)

</details>



This section documents the specialized exporters responsible for recovering audio assets (WAV, Ogg Vorbis, MP3), GDScript source code from bytecode, and font files. These exporters interface with the `ResourceCompatLoader` to handle version-specific binary formats and reconstruct the original assets for project recovery.

## Audio Asset Recovery

Godot stores audio in several internal formats depending on the engine version and import settings. The audio exporters reverse these transformations to produce standard playable files.

### WAV (Sample) Export
The `SampleExporter` class handles `AudioStreamWAV` (Godot 4.x) and `AudioStreamSample` (Godot 2.x/3.x) resources [exporters/sample_exporter.h:5-6](). A critical function of this exporter is decompressing proprietary or specialized formats back into standard 16-bit PCM WAV files.

*   **IMA ADPCM Decompression**: Converts 4-bit ADPCM samples to 16-bit PCM using a step table and index table approach [exporters/sample_exporter.cpp:76-178]().
*   **QOA Decompression**: Uses the `qoa_decode` utility to translate Quite OK Audio frames into 16-bit PCM [exporters/sample_exporter.cpp:50-74]().
*   **WAV Construction**: Once raw PCM data is obtained, it is wrapped in a standard RIFF/WAV header via `_export_file` [exporters/sample_exporter.cpp:191-206]().

### Ogg Vorbis Export
The `OggStrExporter` recovers `.ogg` files from `AudioStreamOggVorbis` resources [exporters/oggstr_exporter.h:5](). In Godot 4.x, Ogg data is often stored as a `packet_sequence`.

*   **Packet Reconstruction**: The exporter iterates through the `OggPacketSequence`, instantiates a playback, and uses `ogg_stream_packetin` to re-assemble the original Ogg pages [exporters/oggstr_exporter.cpp:51-79]().
*   **Version Compatibility**: For Godot 3.x and earlier, it extracts the raw `data` buffer directly from the resource if available [exporters/oggstr_exporter.cpp:127-131]().

### MP3 Export
The `Mp3StrExporter` is relatively straightforward, as Godot typically stores MP3 data as a raw buffer within the `AudioStreamMP3` resource [exporters/mp3str_exporter.cpp:24-35](). The exporter extracts this buffer and writes it directly to disk with an `.mp3` extension [exporters/mp3str_exporter.cpp:75-81]().

### Audio Export Logic Flow
The following diagram illustrates the data flow from a packed resource to a recovered audio file.

**Audio Export Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Resource Path (res://...)"]
        B["ImportInfo"]
    end

    subgraph "Logic Space"
        C["ResourceCompatLoader::non_global_load"]
        D{"Resource Type?"}
        
        subgraph "SampleExporter Logic"
            E["SampleExporter::decompress"]
            E1["IMA ADPCM to 16-bit"]
            E2["QOA to 16-bit"]
            F["WAV RIFF Header Construction"]
        end

        subgraph "OggStrExporter Logic"
            G["OggStrExporter::get_ogg_stream_data"]
            G1["OggPacketSequence Reconstruction"]
        end
        
        subgraph "Mp3StrExporter Logic"
            H["AudioStreamMP3::get_data"]
        end
    end

    subgraph "Output Space"
        I[".wav File"]
        J[".ogg File"]
        K[".mp3 File"]
    end

    A --> C
    C --> D
    D -- "AudioStreamWAV" --> E
    E --> E1
    E --> E2
    E1 --> F
    E2 --> F
    F --> I

    D -- "AudioStreamOggVorbis" --> G
    G --> G1
    G1 --> J

    D -- "AudioStreamMP3" --> H
    H --> K
```
**Sources:** [exporters/sample_exporter.cpp:180-206](), [exporters/oggstr_exporter.cpp:13-94](), [exporters/mp3str_exporter.cpp:24-35]()

---

## GDScript Source Recovery

The `GDScriptExporter` is responsible for recovering `.gd` source files. Unlike other exporters, this class relies heavily on the `FakeGDScript` and `GDScriptDecomp` systems to transform bytecode back into human-readable text.

*   **Source Extraction**: It uses `FakeGDScript::load_source_code` to trigger the decompilation process for a given `.gdc` or `.gde` file [exporters/gdscript_exporter.cpp:16-23]().
*   **Encryption Handling**: If the script is encrypted (`.gde`), it retrieves the encryption key from `GDRESettings` and attempts to decrypt the buffer before decompilation [exporters/gdscript_exporter.cpp:47-55]().
*   **Validation**: The `test_export` function verifies the integrity of the recovered script by re-compiling the generated source and comparing it against the original bytecode [exporters/gdscript_exporter.cpp:109-146]().

**GDScript Decompilation and Export**
```mermaid
sequenceDiagram
    participant IE as ImportExporter
    participant GE as GDScriptExporter
    participant FS as FakeGDScript
    participant DC as GDScriptDecomp
    participant FA as FileAccess

    IE->>GE: export_resource(output_dir, import_info)
    GE->>FS: instantiate()
    GE->>FS: load_source_code(import_path)
    
    alt is Encrypted (.gde)
        FS->>DC: get_buffer_encrypted(path, key)
    else is Standard (.gdc)
        FS->>FA: get_file_as_bytes(path)
    end
    
    FS->>DC: decompile_buffer(bytecode)
    DC-->>FS: return source_text
    FS-->>GE: return OK
    GE->>FA: store_string(source_text)
    GE-->>IE: return ExportReport
```
**Sources:** [exporters/gdscript_exporter.cpp:39-81](), [exporters/gdscript_exporter.cpp:109-146]()

---

## Font File Export

The `FontFileExporter` handles the recovery of font assets, supporting both dynamic fonts (TTF/OTF) and bitmap fonts [exporters/fontfile_exporter.h:4]().

*   **Dynamic Fonts**: For extensions like `ttf`, `otf`, `woff`, and `woff2`, the exporter simply extracts the raw `data` property from the `FontFile` resource and writes it to disk [exporters/fontfile_exporter.cpp:25-32]().
*   **Bitmap Fonts**: For `fnt` or `font` files, the exporter reconstructs the font by extracting the texture images, glyph lists, and kerning pairs [exporters/fontfile_exporter.cpp:44-80]().
*   **Image Export**: In cases where a font is essentially a single texture, it uses `ImageSaver::save_image` to recover the graphical representation [exporters/fontfile_exporter.cpp:34-42]().

**Sources:** [exporters/fontfile_exporter.cpp:12-23](), [exporters/fontfile_exporter.cpp:25-32](), [exporters/fontfile_exporter.cpp:44-80]()

---

## Summary of Handled Types

| Exporter | Handled Types | Handled Importers | Default Extension |
| :--- | :--- | :--- | :--- |
| `SampleExporter` | `AudioStreamWAV`, `AudioStreamSample`, `Sample` | `wav`, `sample` | `.wav` |
| `OggStrExporter` | `AudioStreamOggVorbis`, `AudioStreamOGGVorbis` | `ogg_vorbis`, `oggstr` | `.ogg` |
| `Mp3StrExporter` | `AudioStreamMP3` | `mp3` | `.mp3` |
| `GDScriptExporter` | `GDScript` | `script_bytecode` | `.gd` |
| `FontFileExporter` | `FontFile`, `Font` | `font_data_dynamic`, `bitmap_font` | Varies (e.g., `.ttf`, `.fnt`) |

**Sources:** [exporters/sample_exporter.cpp:226-235](), [exporters/oggstr_exporter.cpp:168-175](), [exporters/mp3str_exporter.cpp:63-70](), [exporters/gdscript_exporter.cpp:83-89](), [exporters/fontfile_exporter.cpp:273-280]()

---

# Page: Compatibility Systems

# Compatibility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/fake_csharp_script.cpp](compat/fake_csharp_script.cpp)
- [compat/fake_csharp_script.h](compat/fake_csharp_script.h)
- [compat/fake_gdscript.cpp](compat/fake_gdscript.cpp)
- [compat/fake_gdscript.h](compat/fake_gdscript.h)
- [compat/fake_script.cpp](compat/fake_script.cpp)
- [compat/fake_script.h](compat/fake_script.h)
- [compat/resource_compat_binary.cpp](compat/resource_compat_binary.cpp)
- [compat/resource_compat_binary.h](compat/resource_compat_binary.h)
- [compat/resource_compat_text.cpp](compat/resource_compat_text.cpp)
- [compat/resource_compat_text.h](compat/resource_compat_text.h)
- [compat/resource_loader_compat.cpp](compat/resource_loader_compat.cpp)
- [compat/resource_loader_compat.h](compat/resource_loader_compat.h)
- [compat/script_loader.cpp](compat/script_loader.cpp)
- [compat/script_loader.h](compat/script_loader.h)

</details>



The Compatibility Systems in GDRE provide the foundational layer that enables the toolkit to work seamlessly across different versions of the Godot Engine. These systems handle the parsing, writing, and loading of resources and scripts from Godot projects created with engine versions ranging from Godot 2.x through 4.x and modern development builds.

For detailed information about variant data handling, see [Variant Compatibility](#6.1). For script loading and fake script implementations, see [Script Compatibility](#6.2). For encryption and custom decryption logic, see [Encryption and Custom Decryptors](#6.3).

## Architecture Overview

The compatibility systems form a layered architecture that abstracts version differences. The `ResourceCompatLoader` serves as the primary entry point, coordinating between binary parsers, text parsers, and script loaders to reconstruct resources regardless of the original engine version.

**Compatibility System Entity Map**
```mermaid
graph TB
    subgraph "Entry & Coordination"
        RCL["ResourceCompatLoader"]
        RINFO["ResourceInfo"]
    end
    
    subgraph "Format Specific Parsers"
        RLCB["ResourceLoaderCompatBinary"]
        RLCT["ResourceLoaderCompatText"]
        RFGSL["ResourceFormatGDScriptLoader"]
    end
    
    subgraph "Data & Script Objects"
        FS["FakeScript"]
        FGS["FakeGDScript"]
        FCS["FakeCSharpScript"]
        MR["MissingResource"]
    end
    
    RCL -->|identifies| RINFO
    RCL -->|dispatches to| RLCB
    RCL -->|dispatches to| RLCT
    RCL -->|dispatches to| RFGSL
    
    RLCB -->|creates| MR
    RLCT -->|creates| MR
    RFGSL -->|creates| FGS
    RFGSL -->|creates| FCS
    FGS -->|inherits| FS
    FCS -->|inherits| FS
```
Sources: [compat/resource_loader_compat.h:12-80](), [compat/resource_loader_compat.cpp:15-21](), [compat/script_loader.cpp:42-83]()

## Resource Compatibility Loading

The `ResourceCompatLoader` acts as a version-aware replacement for Godot's standard `ResourceLoader`. It maintains a registry of `CompatFormatLoader` and `ResourceCompatConverter` instances to handle cross-version data transformation.

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| **Fake Loading** | Loads resource headers and metadata without full instantiation to save memory during scanning. | [compat/resource_loader_compat.cpp:111-131]() |
| **Real Loading** | Performs full resource reconstruction, including dependency resolution across versions. | [compat/resource_loader_compat.cpp:156-176]() |
| **Format Conversion** | Provides `to_text()` and `to_binary()` utilities to convert resources between formats. | [compat/resource_loader_compat.cpp:255-300]() |
| **Extension Mapping** | Maintains a massive mapping of extensions to internal Godot types (e.g., `.oggstr` to `AudioStreamOGGVorbis`). | [compat/resource_loader_compat.cpp:32-108]() |

Sources: [compat/resource_loader_compat.cpp:1-300](), [compat/resource_loader_compat.h:12-80]()

## Variant and Binary Compatibility

The binary compatibility layer, primarily implemented in `ResourceLoaderCompatBinary`, handles the evolution of Godot's binary serialization format. This includes changes in `Variant` type IDs, `NodePath` encoding, and `real_t` precision (float vs double).

**Binary Resource Parsing Logic**
```mermaid
flowchart TD
    START["RLCB::load()"] --> HEAD["_recognize_file_header_and_decompress"]
    HEAD --> VER["Check FORMAT_VERSION (1-6)"]
    VER --> STR["Load String Map"]
    STR --> EXT["Load External Resources"]
    EXT --> SUB["Parse Internal Sub-resources"]
    
    SUB --> PV["parse_variant()"]
    PV --> TYPE{"Variant Type?"}
    TYPE -->|VARIANT_IMAGE| IP2["ImageParserV2"]
    TYPE -->|VARIANT_OBJECT| OBJ["Handle Internal/External Ref"]
    TYPE -->|DEFAULT| VDC["VariantDecoderCompat"]
```
Sources: [compat/resource_compat_binary.cpp:188-300](), [compat/resource_compat_binary.h:43-145]()

## Script Compatibility System

The script compatibility system allows GDRE to treat scripts as data objects. Instead of executing code, it uses `FakeScript` and its derivatives to store decompiled source, property states, and inheritance information.

- **`FakeScript`**: Base class providing a `Script` interface that records property changes without a live VM [compat/fake_script.h:13-116]().
- **`FakeGDScript`**: Specifically handles GDScript bytecode and source, integrating with `GDScriptDecomp` for version-specific decompilation [compat/fake_gdscript.cpp:143-190]().
- **`FakeCSharpScript`**: Interfaces with the `GodotMonoDecompWrapper` to provide metadata for .NET assemblies [compat/fake_csharp_script.cpp:32-59]().
- **`MissingResource`**: A fallback placeholder used when a specific resource class cannot be instantiated, preserving its properties for export [compat/resource_loader_compat.h:130-150]().

Sources: [compat/fake_script.cpp:1-176](), [compat/fake_gdscript.cpp:1-190](), [compat/script_loader.cpp:12-83]()

## Encryption and Decryption

GDRE includes a specialized encryption handling system to deal with protected PCK files and encrypted scripts (`.gde`). This system supports standard AES-256-CBC as well as custom decryption hooks for non-standard engine forks.

- **`AESContextGDRE`**: Extended AES implementation for engine-specific padding and chaining.
- **Custom Decryptors**: An API allowing users to provide script-based or DLL-based decryption logic for obfuscated projects.

For implementation details, see [Encryption and Custom Decryptors](#6.3).

Sources: [compat/fake_gdscript.cpp:52-55](), [compat/resource_compat_binary.cpp:37-51]()

---

# Page: Variant Compatibility

# Variant Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/config_file_compat.cpp](compat/config_file_compat.cpp)
- [compat/config_file_compat.h](compat/config_file_compat.h)
- [compat/input_event_parser_v2.h](compat/input_event_parser_v2.h)
- [compat/resource_import_metadatav2.cpp](compat/resource_import_metadatav2.cpp)
- [compat/resource_import_metadatav2.h](compat/resource_import_metadatav2.h)
- [compat/variant_decoder_compat.cpp](compat/variant_decoder_compat.cpp)
- [compat/variant_decoder_compat.h](compat/variant_decoder_compat.h)
- [compat/variant_writer_compat.cpp](compat/variant_writer_compat.cpp)
- [compat/variant_writer_compat.h](compat/variant_writer_compat.h)
- [utility/gd_parallel_hashmap.h](utility/gd_parallel_hashmap.h)
- [utility/std_allocator.h](utility/std_allocator.h)
- [utility/std_hash.h](utility/std_hash.h)

</details>



The Variant Compatibility system provides cross-version data serialization capabilities for Godot Engine's `Variant` data type. This system enables GDRE to read variant data from older Godot versions and write it back in formats compatible with different target versions.

For information about resource loading compatibility, see [Resource Loading and Compatibility](2.2). For script compatibility handling, see [Script Compatibility](6.2).

## Purpose and Scope

The variant compatibility system handles the serialization and deserialization of Godot's `Variant` type across different engine versions. Variants in Godot can contain any data type (numbers, strings, objects, arrays, etc.) and their serialization format has evolved significantly between Godot 2.x, 3.x, and 4.x.

Key responsibilities include:
- Parsing variant data from legacy text formats.
- Decoding binary variant streams from compiled GDScript and binary resources.
- Writing variant data in version-appropriate formats.
- Handling format differences between project files, resource files, and scripts.
- Supporting legacy object types like V2 Images and V2 InputEvents.
- Managing type system changes (e.g., `Matrix32` to `Transform2D`).

## Architecture Overview

The system consists of three main components: `VariantParserCompat` for reading legacy text formats, `VariantDecoderCompat` for binary stream decoding, and `VariantWriterCompat` for writing version-specific output.

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        V2["Godot 2.x Files (Text/Binary)"]
        V3["Godot 3.x Files (Text/Binary)"] 
        V4["Godot 4.x Files (Text/Binary)"]
        PCFG["project.godot / engine.cfg"]
        RES["Resource Files (.tres/.res)"]
        SCR["Script Files (.gd/.gdc)"]
    end
    
    subgraph "Parsing & Decoding Layer"
        VPC["VariantParserCompat (Text)"]
        VDC["VariantDecoderCompat (Binary)"]
        IPV2["ImageParserV2"]
        IEPV2["InputEventParserV2"]
    end
    
    subgraph "Core Processing"
        VAR["Variant Objects"]
    end
    
    subgraph "Writing Layer"
        VWC["VariantWriterCompat"]
        subgraph "Version Writers"
            VW2["VarWriter<2>"]
            VW3["VarWriter<3>"] 
            VW4["VarWriter<4>"]
        end
    end
    
    subgraph "Output Formats"
        OUT2["Godot 2.x Format"]
        OUT3["Godot 3.x Format"]
        OUT4["Godot 4.x Format"]
    end
    
    V2 --> VPC
    V2 --> VDC
    V3 --> VPC
    V3 --> VDC
    V4 --> VPC
    V4 --> VDC
    PCFG --> VPC
    RES --> VPC
    SCR --> VPC
    
    VPC --> IPV2
    VPC --> IEPV2
    VPC --> VAR
    VDC --> VAR
    
    VAR --> VWC
    VWC --> VW2
    VWC --> VW3
    VWC --> VW4
    
    VW2 --> OUT2
    VW3 --> OUT3
    VW4 --> OUT4
```
Sources: [compat/variant_writer_compat.h:10-34](), [compat/variant_decoder_compat.h:91-118]()

## Binary Decoding System

`VariantDecoderCompat` is responsible for decoding variants from binary buffers, primarily used in compiled GDScript (`.gdc`) and binary project settings.

### Version Mapping and Conversion
The system maintains mappings between legacy type IDs and modern `Variant::Type` enums.

| Aspect | Godot 2.x (`V2Type`) | Godot 3.x (`V3Type`) | Godot 4.x (`Variant::Type`) |
|--------|-----------|-----------|-----------|
| **2D Transform** | `MATRIX32` | `TRANSFORM2D` | `TRANSFORM2D` |
| **3D Basis** | `MATRIX3` | `BASIS` | `BASIS` |
| **Quaternion** | `QUAT` | `QUAT` | `QUATERION` |
| **AABB** | `_AABB` | `AABB` | `AABB` |
| **Byte Array** | `RAW_ARRAY` | `POOL_BYTE_ARRAY` | `PACKED_BYTE_ARRAY` |

Sources: [compat/variant_decoder_compat.h:5-88](), [compat/variant_decoder_compat.cpp:105-132](), [compat/variant_decoder_compat.cpp:151-181]()

### Binary Decoding Flow

The system uses `decode_variant_compat` to route decoding based on the detected engine version.

```mermaid
flowchart TD
    START["decode_variant_compat(ver_major)"] --> VER{ver_major?}
    VER -->|2| V2["decode_variant_2()"]
    VER -->|3| V3["decode_variant_3()"]
    VER -->|4| V4["decode_variant_4()"]
    
    V2 --> V2M["Map V2Type ID to Variant::Type"]
    V3 --> V3M["Map V3Type ID to Variant::Type"]
    
    V2M --> DATA["Read data from buffer (4-byte alignment)"]
    V3M --> DATA
    V4 --> DATA
    
    DATA --> STR["_decode_string() with UTF-8 recovery"]
    DATA --> OBJ["Handle OBJECT (as ID or Full)"]
    DATA --> COLL["Recursively decode Array/Dictionary"]
```
Sources: [compat/variant_decoder_compat.cpp:258-275](), [compat/variant_decoder_compat.cpp:55-97]()

## Text Parsing System

`VariantParserCompat` extends the base `VariantParser` to handle legacy text formats and cross-version naming.

### Core Parsing Functions
- `parse_value()`: Handles complex nested structures by recursively parsing arrays, dictionaries, and objects. [compat/variant_writer_compat.cpp:219-270]()
- `_default_parse_resource()`: Resolves `uid://` paths and standard resource paths using `ResourceCompatLoader`. [compat/variant_writer_compat.cpp:59-91]()
- `parse_and_create_missing_resource()`: Creates `CompatFormatLoader` placeholders when external dependencies are missing. [compat/variant_writer_compat.cpp:93-108]()

### Legacy Format Support
The parser includes special handling for legacy object types:
- **V2 Images**: Handled by `ImageParserV2::parse_image_construct_v2()`. [compat/variant_writer_compat.cpp:247-252]()
- **V2 InputEvents**: Handled by `InputEventParserV2::parse_input_event_construct_v2()`. [compat/variant_writer_compat.cpp:254-259]()
- **V3 InputEvent Mapping**: Automatically translates `scancode` to `keycode` and `physical_scancode` to `physical_keycode` for V4 compatibility. [compat/variant_writer_compat.cpp:687-697]()

## Writing System

`VariantWriterCompat` provides specialized writing methods for different contexts.

| Method | Purpose | Implementation Detail |
|--------|---------|------------------|
| `write_to_string()` | General resource serialization | Uses `VarWriter` template with `is_pcfg=false`. |
| `write_to_string_pcfg()` | project.godot serialization | Handles V2 bracketed arrays and hex colors. |
| `write_to_string_script()` | Script code generation | Uses `is_script=true` for short syntax. |

Sources: [compat/variant_writer_compat.h:31-33](), [compat/variant_writer_compat.cpp:1743-1841]()

### Template-Based Version Handling

The system uses a templated `VarWriter` struct to manage logic for different versions at compile-time.

```mermaid
graph TB
    subgraph "Writer Selection"
        INPUT["write_to_string_*()"]
        SWITCH["Version Switch"]
        INPUT --> SWITCH
    end
    
    subgraph "Template Instantiation"
        SWITCH -->|"ver_major==2"| T2["VarWriter<2, is_pcfg, is_script>"]
        SWITCH -->|"ver_major==3"| T3["VarWriter<3, is_pcfg, is_script>"]
        SWITCH -->|"ver_major==4"| T4["VarWriter<4, is_pcfg, is_script, p_compat, after_4_3>"]
    end
    
    subgraph "Logic Branching"
        T2 --> M23["write_compat_v2_v3()"]
        T3 --> M23
        T4 --> M4["write_compat_v4()"]
    end
    
    M23 --> PCFG{"is_pcfg?"}
    PCFG -->|Yes| HEX["Write Color as #RRGGBB"]
    PCFG -->|No| CONS["Write Color as Color(...)"]
```
Sources: [compat/variant_writer_compat.cpp:771-919](), [compat/variant_writer_compat.cpp:921-1398]()

## Configuration File Compatibility

`ConfigFileCompat` is a specialized wrapper for Godot's `ConfigFile` logic, modified to use the compatibility variant system.

### Key Features
- **Cross-Version Save**: `save(path, ver_major, ver_minor)` allows exporting configuration files (like `project.godot`) for specific engine versions. [compat/config_file_compat.cpp:163-172]()
- **Text Encoding**: `encode_to_text()` utilizes `VariantWriter::write_to_string` to ensure properties are encoded correctly for the target version. [compat/config_file_compat.cpp:141-161]()
- **Legacy Metadata**: Supports `ResourceImportMetadatav2` for Godot 2.x import settings. [compat/resource_import_metadatav2.h:7-46]()

Sources: [compat/config_file_compat.h:39-81](), [compat/config_file_compat.cpp:31-161]()

---

# Page: Script Compatibility

# Script Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/fake_csharp_script.cpp](compat/fake_csharp_script.cpp)
- [compat/fake_csharp_script.h](compat/fake_csharp_script.h)
- [compat/fake_gdscript.cpp](compat/fake_gdscript.cpp)
- [compat/fake_gdscript.h](compat/fake_gdscript.h)
- [compat/fake_script.cpp](compat/fake_script.cpp)
- [compat/fake_script.h](compat/fake_script.h)
- [compat/script_loader.cpp](compat/script_loader.cpp)
- [compat/script_loader.h](compat/script_loader.h)

</details>



The Script Compatibility system provides cross-version script loading and handling capabilities for Godot scripts (GDScript and C#) across different engine versions. This system enables GDRE to work with scripts from projects created in various engine versions, supporting source, bytecode (.gdc/.gde), and compiled C# assemblies without requiring full script execution capabilities.

For information about cross-version data handling, see [6.1 Variant Compatibility](). For details about bytecode decompilation, see [4.1 Bytecode Decompilation]().

## System Overview

The script compatibility system consists of "Fake" script implementations that provide `Script`-compatible interfaces. These implementations focus on metadata extraction, decompilation, and property restoration rather than execution.

```mermaid
graph TB
    subgraph "Script Loading Layer"
        SL["ResourceFormatGDScriptLoader"]
        SConv["FakeScriptConverterCompat"]
    end
    
    subgraph "Compatibility Classes"
        FS["FakeScript"]
        FGS["FakeGDScript"]
        FCS["FakeCSharpScript"]
        FSI["FakeScriptInstance"]
    end
    
    subgraph "External Engines"
        GSD["GDScriptDecomp"]
        GMD["GodotMonoDecompWrapper"]
    end
    
    SL --> FGS
    SL --> FCS
    SConv --> FS
    FGS --> GSD
    FCS --> GMD
    FGS -.-> FSI
    FCS -.-> FSI
```

Sources: [compat/script_loader.h:5-28](), [compat/fake_script.h:13-116](), [compat/fake_gdscript.h:9-139](), [compat/fake_csharp_script.h:9-125]()

## Core Classes

### FakeScript
The base class for all compatibility scripts. It inherits from Godot's `Script` class but overrides core functionality to prevent actual execution while allowing the engine to treat them as valid script resources.

*   **Property Recording**: Can record properties set on instances to facilitate resource recovery [compat/fake_script.cpp:85-91]().
*   **Path Normalization**: Handles mapping `.gdc`/`.gde` extensions back to `.gd` for internal logic [compat/fake_script.cpp:15-25]().
*   **Class Mapping**: Uses `GDRESettings` to resolve global class names and base types [compat/fake_script.cpp:61-79]().

Sources: [compat/fake_script.cpp:15-176](), [compat/fake_script.h:13-116]()

### FakeScriptInstance
A custom `ScriptInstance` implementation used by `FakeScript`. It acts as a data container for properties found in saved scenes (`.tscn`/`.scn`) or resources (`.tres`/`.res`) when the original script cannot be executed.

*   **Property Interception**: In "fake embedded" mode, it can record properties or delegate them to a `MissingResource` placeholder [compat/fake_script.cpp:214-232]().
*   **Property Caching**: Maintains a cache of property names and default values to simulate a real script environment [compat/fake_script.cpp:184-204]().

Sources: [compat/fake_script.cpp:184-238](), [compat/fake_script.h:119-178]()

## GDScript Compatibility (FakeGDScript)

`FakeGDScript` handles the loading and decompilation of GDScript files. It integrates directly with the `GDScriptDecomp` system to turn bytecode back into source.

### Loading and Decompilation Flow

```mermaid
sequenceDiagram
    participant SL as ResourceFormatGDScriptLoader
    participant FGS as FakeGDScript
    participant GS as GDRESettings
    participant GSD as GDScriptDecomp

    SL->>FGS: load_source_code(path)
    FGS->>FGS: _reload_from_file()
    FGS->>GS: get_encryption_key() (if .gde)
    FGS->>FGS: reload(false)
    FGS->>GS: get_bytecode_revision()
    GS-->>FGS: revision_id
    FGS->>GSD: create_decomp_for_commit(revision_id)
    GSD-->>FGS: decomp_instance
    FGS->>GSD: decompile_buffer(binary_buffer)
    GSD-->>FGS: source_code
    FGS->>FGS: parse_script()
```

Sources: [compat/fake_gdscript.cpp:33-70](), [compat/fake_gdscript.cpp:143-174]()

### Metadata Extraction (`parse_script`)
The `parse_script()` function performs a light pass over the decompiled tokens to identify structural information without full parsing [compat/fake_gdscript.cpp:220-300]().

| Token Type | Action |
| :--- | :--- |
| `G_TK_PR_TOOL` / `@tool` | Sets `tool = true` [compat/fake_gdscript.cpp:233-242]() |
| `G_TK_PR_CLASS_NAME` | Extracts `global_name` and `local_name` [compat/fake_gdscript.cpp:243-261]() |
| `G_TK_PR_EXTENDS` | Extracts `local_base_type` [compat/fake_gdscript.cpp:262-286]() |

Sources: [compat/fake_gdscript.cpp:220-300]()

## C# Compatibility (FakeCSharpScript)

`FakeCSharpScript` handles `.cs` files by interfacing with the `GodotMonoDecompWrapper`.

*   **Assembly Integration**: Requires a loaded .NET assembly via `GDRESettings` [compat/fake_csharp_script.cpp:38-46]().
*   **Decompilation**: Uses the `get_script_info` method from the decompiler to retrieve decompiled text and metadata for a specific file path [compat/fake_csharp_script.cpp:47-56]().
*   **Property Hint Mapping**: Includes a robust `string_to_property_hint` utility to convert C# attribute strings into Godot `PropertyHint` enums [compat/fake_csharp_script.cpp:103-211]().

Sources: [compat/fake_csharp_script.cpp:32-59](), [compat/fake_csharp_script.h:9-125]()

## Script Loading Logic

The `ResourceFormatGDScriptLoader` acts as the entry point for the Godot resource loader.

### Loader Selection Logic
The loader determines the appropriate fake script class based on file extension:

| Extension | Class | Resource Type |
| :--- | :--- | :--- |
| `.gd`, `.gdc`, `.gde` | `FakeGDScript` | `GDScript` |
| `.cs` | `FakeCSharpScript` | `CSharpScript` |

Sources: [compat/script_loader.cpp:31-40](), [compat/script_loader.cpp:42-74]()

### Handling Missing Resources
When a resource contains a script that is missing or cannot be loaded normally, `FakeScriptConverterCompat` converts `MissingResource` placeholders into `FakeScript` objects.

*   **Conversion**: It checks the `original_class` of the `MissingResource`. If it matches "GDScript" or "CSharpScript", it instantiates the corresponding fake class [compat/script_loader.cpp:134-143]().
*   **Property Restoration**: Uses `set_real_from_missing_resource` to move recorded properties from the placeholder to the new fake script instance [compat/script_loader.cpp:155-157]().

Sources: [compat/script_loader.cpp:126-161]()

## Summary Table: Implementation Differences

| Feature | FakeGDScript | FakeCSharpScript | FakeScript (Embedded) |
| :--- | :--- | :--- | :--- |
| **Source** | Decompiled Bytecode | Decompiled Assembly | Property Map |
| **Backend** | `GDScriptDecomp` | `GodotMonoDecompWrapper` | N/A |
| **Inheritance** | Resolved via `extends` | Resolved via Assembly | Resolved via Cache |
| **Instancing** | `FakeScriptInstance` | `FakeScriptInstance` | `FakeScriptInstance` |

Sources: [compat/fake_gdscript.cpp:149-160](), [compat/fake_csharp_script.cpp:42-52](), [compat/fake_script.cpp:93-99]()

---

# Page: Encryption and Custom Decryptors

# Encryption and Custom Decryptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/file_access_encrypted_v3.cpp](compat/file_access_encrypted_v3.cpp)
- [compat/file_access_encrypted_v3.h](compat/file_access_encrypted_v3.h)
- [crypto/crypto_core_gdre.cpp](crypto/crypto_core_gdre.cpp)
- [crypto/crypto_core_gdre.h](crypto/crypto_core_gdre.h)
- [crypto/crypto_core_gdre_contexts.cpp](crypto/crypto_core_gdre_contexts.cpp)
- [crypto/crypto_core_gdre_contexts.h](crypto/crypto_core_gdre_contexts.h)
- [crypto/custom_decryptor.cpp](crypto/custom_decryptor.cpp)
- [crypto/custom_decryptor.h](crypto/custom_decryptor.h)
- [crypto/file_access_encrypted_custom.cpp](crypto/file_access_encrypted_custom.cpp)
- [crypto/file_access_encrypted_custom.h](crypto/file_access_encrypted_custom.h)
- [docs/custom_decryptors.md](docs/custom_decryptors.md)
- [docs/gdre_standard_encryption.gd](docs/gdre_standard_encryption.gd)
- [utility/file_access_apk.cpp](utility/file_access_apk.cpp)
- [utility/file_access_apk.h](utility/file_access_apk.h)
- [utility/file_access_gdre.cpp](utility/file_access_gdre.cpp)
- [utility/file_access_gdre.h](utility/file_access_gdre.h)
- [utility/gdre_packed_source.cpp](utility/gdre_packed_source.cpp)
- [utility/gdre_packed_source.h](utility/gdre_packed_source.h)
- [utility/macros.h](utility/macros.h)

</details>



The GDRE toolkit provides a robust infrastructure for handling Godot's standard encryption and extending it to support non-standard or obfuscated encryption schemes often found in commercial games. This system is centered around the `CustomDecryptor` API and specialized cryptographic contexts.

## Architecture Overview

The encryption system bridges Godot's native `FileAccess` API with custom decryption logic. It allows the toolkit to treat encrypted files (both standalone and those packed within PCKs) as standard file streams after successful decryption.

### Data Flow and Entity Mapping
The following diagram illustrates how the natural language concept of "Decryption" is mapped to specific classes and methods within the codebase.

**Decryption System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Decryption Request"]
        B["Custom Logic"]
        C["Cipher Operation"]
    end

    subgraph "Code Entity Space"
        A --> D["GDREPackedData::add_path"]
        D --> E["FileAccessEncryptedCustom::open_and_parse"]
        E --> F["CustomDecryptor::_parse_and_decrypt"]
        F --> G["AESContextGDRE / CamelliaContext"]
    end

    [utility/file_access_gdre.cpp:183-190]()
    [crypto/file_access_encrypted_custom.cpp:47-73]()
    [crypto/custom_decryptor.h:22-24]()
```
**Sources:** [utility/file_access_gdre.cpp:183-190](), [crypto/file_access_encrypted_custom.cpp:47-73](), [crypto/custom_decryptor.h:22-24]()

## CustomDecryptor API

The `CustomDecryptor` class is the base interface for implementing non-standard decryption schemes. It is designed to be extended via GDScript to handle games that modify the standard Godot encryption flow (e.g., adding custom headers, using different ciphers, or performing key permutations) [docs/custom_decryptors.md:15-23]().

### Key Methods
*   **`_parse_and_decrypt`**: The core virtual method. It receives a `FileAccess` handle to the encrypted data and the raw key, returning a `Dictionary` containing the decrypted `data`, the actual `length`, and an `error` code [crypto/custom_decryptor.h:22]().
*   **`_is_file_nonpck_encrypted`**: Used to identify files that are encrypted using non-standard methods outside of the PCK system [crypto/custom_decryptor.h:23]().
*   **`_get_required_key_size_in_bytes`**: Defines the key length expected by the script (default is 32 bytes) [crypto/custom_decryptor.h:24]().

**Sources:** [crypto/custom_decryptor.h:7-25](), [docs/custom_decryptors.md:55-98]()

## Cryptographic Contexts

GDRE provides extended cryptographic contexts that go beyond Godot's standard `AESContext`. These are implemented in the `crypto/` module and support ECB, CBC, and CFB modes [docs/custom_decryptors.md:99-109]().

| Context Class | Cipher Support | Key Features |
| :--- | :--- | :--- |
| `AESContextGDRE` | AES-256 | Adds CFB mode support not present in standard Godot. |
| `CamelliaContext` | Camellia-256 | Implements the Camellia block cipher. |
| `AriaContext` | Aria-256 | Implements the Aria block cipher. |

These contexts follow a standard lifecycle: `start()` -> `update()` -> `finish()` [docs/custom_decryptors.md:111-122]().

**Sources:** [docs/custom_decryptors.md:99-132](), [crypto/file_access_encrypted_custom.h:33-35]()

## FileAccess Integration

The toolkit integrates decryption into the file system via two primary compatibility layers.

### FileAccessEncryptedCustom
This class acts as a proxy. When `open_and_parse` is called, it delegates the actual decryption work to an assigned `CustomDecryptor` instance [crypto/file_access_encrypted_custom.cpp:61-67](). The resulting decrypted data is stored in memory, allowing standard `get_buffer` and `seek` operations to work seamlessly [crypto/file_access_encrypted_custom.cpp:144-163]().

### FileAccessEncryptedv3
A compatibility layer specifically for Godot 3.x encrypted files. It handles the `ENCRYPTED_HEADER_MAGIC` (0x43454447) and uses standard AES256 decryption to recover the original file content [compat/file_access_encrypted_v3.h:37-64]().

**Decryption Lifecycle**
```mermaid
sequenceDiagram
    participant S as GDRESettings
    participant FAE as FileAccessEncryptedCustom
    participant CD as CustomDecryptor (GDScript)
    participant CTX as AESContextGDRE

    S->>FAE: set_decryptor(script)
    FAE->>CD: _parse_and_decrypt(file, key)
    CD->>CTX: start(MODE_CFB_DECRYPT, key, iv)
    CTX->>CD: update(encrypted_data)
    CD->>FAE: return { "data": decrypted, "length": len }
    FAE->>FAE: Store data in memory buffer
```
**Sources:** [crypto/file_access_encrypted_custom.cpp:47-73](), [docs/custom_decryptors.md:39-46](), [crypto/file_access_encrypted_custom.h:125-127]()

## PCK and Executable Handling

Encryption is often applied at the PCK level. The `GDREPackedSource` and `PackSourceCustom` classes handle the extraction of encrypted sub-files from packed archives or embedded executables.

*   **PCK Magic Detection**: The system can search for standard Godot PCK headers or `custom_magic` strings provided by the user [utility/gdre_packed_source.cpp:177-188]().
*   **Offset Resolution**: `seek_pck_offset_from_exe` identifies where the encrypted PCK data begins within a Windows PE or Unix ELF binary [utility/gdre_packed_source.cpp:191-219]().
*   **Encrypted Pack Opening**: `PackSourceCustomScript` wraps the custom decryption logic to allow the virtual filesystem (`GDREPackedData`) to mount encrypted containers [utility/file_access_gdre.cpp:107-113]().

**Sources:** [utility/gdre_packed_source.cpp:191-219](), [utility/file_access_gdre.cpp:83-97](), [utility/file_access_gdre.h:78-87]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/gdre_progress.h](gui/gdre_progress.h)
- [gui/gdre_standalone.cpp](gui/gdre_standalone.cpp)
- [gui/gdre_standalone.h](gui/gdre_standalone.h)
- [gui/gdre_window.cpp](gui/gdre_window.cpp)
- [gui/gdre_window.h](gui/gdre_window.h)
- [main/gdre_main_loop.cpp](main/gdre_main_loop.cpp)
- [main/gdre_main_loop.h](main/gdre_main_loop.h)
- [utility/gdre_logger.cpp](utility/gdre_logger.cpp)
- [utility/gdre_logger.h](utility/gdre_logger.h)
- [utility/task_manager.cpp](utility/task_manager.cpp)
- [utility/task_manager.h](utility/task_manager.h)

</details>



This document covers the supporting systems that provide essential infrastructure for GDRE's core functionality. These utilities handle background task execution, progress reporting, logging, and plugin management. For information about the core processing systems that these utilities support, see [Core Systems](#2). For details about the user interfaces that consume these utilities, see [User Interfaces](#3).

The infrastructure consists of three main subsystems: a task management system for coordinating background operations, a comprehensive logging system for tracking operations and errors, and a plugin management system for discovering and caching Godot extensions.

## System Architecture

The utilities form a foundation layer that supports GDRE's core functionality:

```mermaid
graph TB
    subgraph "Core GDRE Systems"
        IE["ImportExporter"]
        SE["SceneExporter"] 
        TE["TextureExporter"]
        GDE["GDExtensionExporter"]
    end
    
    subgraph "Task Management"
        TM["TaskManager"]
        GML["GDREMainLoop"]
        EPGD["EditorProgressGDDC"]
        GPD["GDREProgressDialog"]
    end
    
    subgraph "Logging Infrastructure"
        GL["GDRELogger"]
        EQ["error_queue"]
        SPQ["StaticParallelQueue"]
        GSA["GodotREEditorStandalone"]
    end
    
    subgraph "Plugin Management"
        PM["PluginManager"]
        ALS["AssetLibrarySource"]
        GHS["GitHubSource"] 
        GLS["GitLabSource"]
    end
    
    IE --> TM
    SE --> TM
    TE --> TM
    GDE --> TM
    
    TM --> GML
    TM --> EPGD
    EPGD --> GPD
    
    IE --> GL
    SE --> GL
    TE --> GL
    GDE --> GL
    TM --> GL
    GL --> GSA
    
    PM --> ALS
    PM --> GHS
    PM --> GLS
```

Sources: [utility/task_manager.h:29-197](), [utility/gdre_logger.h:7-48](), [main/gdre_main_loop.h:9-48](), [gui/gdre_standalone.h:14-49]()

## Task Management and Progress

The `TaskManager` provides coordinated execution of background operations with progress tracking and cancellation support. It manages thread-safe dispatching to the main thread and regulates system memory usage to prevent crashes during large exports.

For details, see [Task Management and Progress](#7.1).

### Core Task Management

```mermaid
graph TB
    subgraph "TaskManager::singleton"
        TM["TaskManager"]
        MMU["maximum_memory_usage"]
        NP["named_pool (WorkerThreadPool)"]
    end
    
    subgraph "Task Entities"
        BTTD["BaseTemplateTaskData"]
        GTD["GroupTaskData"]
        TR["TaskRunnerStruct"]
    end
    
    subgraph "Main Thread Dispatch"
        MTD["BaseMainThreadDispatchData"]
        TMTD["TemplateMainThreadDispatchData"]
        FMTD["FunctionMainThreadDispatchData"]
    end
    
    TM --> NP
    TM --> BTTD
    BTTD --> GTD
    TR --> GTD
    TM --> MTD
    MTD --> TMTD
    MTD --> FMTD
```

The `TaskManager` utilizes a named `WorkerThreadPool` for background tasks [utility/task_manager.cpp:27-29](). It monitors memory via `is_memory_usage_too_high()` to throttle operations when static memory exceeds 75% of physical RAM or a 12GB cap [utility/task_manager.cpp:21-28](). It also provides a dispatch queue for tasks that must execute on the main thread, such as UI updates or resource creation [utility/task_manager.h:42-153]().

Sources: [utility/task_manager.h:29-41](), [utility/task_manager.cpp:18-45]()

### Main Loop Coordination

The `GDREMainLoop` and `GDRESceneTree` ensure that the engine continues to process frames and redraw the UI even while the main thread is blocked by a synchronous task wait.

```mermaid
graph LR
    subgraph "GDREMainLoop"
        GML["GDREMainLoop::get_singleton()"]
        WUNF["wait_until_next_frame()"]
        PMTD["process_main_thread_dispatch_queue_for()"]
    end
    
    subgraph "Execution Context"
        MT["Main Thread"]
        TM["TaskManager"]
        RS["RenderingServer::sync()"]
    end
    
    WUNF --> PMTD
    PMTD --> TM
    WUNF --> RS
    RS --> MT
```

When a task calls `wait_until_next_frame()`, the loop processes the `TaskManager` dispatch queue and triggers a `RenderingServer` sync to keep the application responsive [main/gdre_main_loop.cpp:89-133]().

Sources: [main/gdre_main_loop.cpp:82-133](), [main/gdre_main_loop.h:9-48]()

## Logging System

The `GDRELogger` is a specialized `Logger` implementation that captures engine output and redirects it to multiple sinks, including log files, thread-local queues, and the standalone GUI console.

For details, see [Logging System](#7.2).

### Logger Architecture

```mermaid
graph TB
    subgraph "GDRELogger"
        GL["GDRELogger::logv()"]
        EQ["error_queue (StaticParallelQueue)"]
        FILE["file (FileAccess)"]
    end
    
    subgraph "GUI Sink"
        GSA["GodotREEditorStandalone"]
        LMB["log_message_buffer"]
        RT["RichTextLabel (log_window)"]
    end
    
    subgraph "Thread Context"
        TEC["thread_error_count"]
        TEQ["thread_error_queue"]
    end
    
    GL --> EQ
    GL --> FILE
    GL --> GSA
    GL --> TEC
    GL --> TEQ
    GSA --> LMB
    LMB --> RT
```

The logger tracks `error_count` and `warning_count` globally and per-thread [utility/gdre_logger.cpp:21-22](). In GUI mode, messages are buffered in `GodotREEditorStandalone::log_message_buffer` and flushed to a `RichTextLabel` at a controlled rate (200ms threshold) to prevent UI lag [gui/gdre_standalone.cpp:21-37]().

Sources: [utility/gdre_logger.cpp:28-106](), [gui/gdre_standalone.cpp:21-98](), [utility/gdre_logger.h:7-48]()

## Plugin Management

The `PluginManager` handles the discovery and recovery of GDExtensions and plugins required by recovered projects. It maintains a cache of plugin metadata and binary hashes to identify extensions across different platforms and versions.

For details, see [Plugin Management](#7.3).

The system integrates with multiple sources including the Godot Asset Library and Git-based repositories to fetch missing components during the recovery process.

Sources: [utility/gdre_settings.h:112-114](), [gui/gdre_standalone.h:14-49]()

## Common Utilities

GDRE includes a variety of helper classes for common operations such as parallel data structures, version parsing, and window management.

For details, see [Common Utilities](#7.4).

### Window and Dialog Management
The `GDREWindow` class provides standardized logic for window autoscaling based on the display scale and handles the presentation of confirmation/error boxes across different UI modes [gui/gdre_window.cpp:10-50]().

```mermaid
graph TD
    subgraph "GDREWindow Helpers"
        PUB["popup_box()"]
        SWA["set_window_autoscaling()"]
    end
    
    subgraph "UI Entities"
        GW["GDREWindow"]
        GADB["GDREAcceptDialogBase"]
        GCDB["GDREConfirmationDialogBase"]
    end
    
    GW --> SWA
    GADB --> PUB
    GCDB --> PUB
```

Sources: [gui/gdre_window.cpp:52-76](), [gui/gdre_window.h:8-74]()

### Data Structures
GDRE makes extensive use of `StaticParallelQueue` and `ParallelFlatHashMap` (via `gd_parallel_hashmap.h`) to ensure thread-safe data handling without heavy mutex contention in performance-critical paths like logging and task management [utility/task_manager.h:7-8](), [utility/gdre_logger.h:4]().

Sources: [utility/task_manager.h:1-17](), [utility/gdre_logger.h:1-5]()

---

# Page: Task Management and Progress

# Task Management and Progress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/find_replace_bar.cpp](gui/find_replace_bar.cpp)
- [gui/find_replace_bar.h](gui/find_replace_bar.h)
- [gui/gdre_audio_stream_preview.cpp](gui/gdre_audio_stream_preview.cpp)
- [gui/gdre_progress.cpp](gui/gdre_progress.cpp)
- [gui/mesh_previewer.cpp](gui/mesh_previewer.cpp)
- [gui/scene_previewer.cpp](gui/scene_previewer.cpp)
- [gui/scene_previewer.h](gui/scene_previewer.h)
- [icons/CaseSensitive.svg](icons/CaseSensitive.svg)
- [icons/WholeWord.svg](icons/WholeWord.svg)
- [main/gdre_main_loop.cpp](main/gdre_main_loop.cpp)
- [main/gdre_main_loop.h](main/gdre_main_loop.h)
- [utility/task_manager.cpp](utility/task_manager.cpp)
- [utility/task_manager.h](utility/task_manager.h)

</details>



This document covers GDRE's task management and progress reporting systems, which coordinate long-running operations and provide user feedback across different execution contexts (GUI, headless, and editor integration). The system handles parallel task execution, progress tracking, cancellation, and memory usage monitoring.

## Architecture Overview

The task management system consists of two main subsystems: progress reporting and task coordination. The progress reporting system provides a unified interface that adapts to different execution contexts, while the task management system handles parallel execution and lifecycle management via a dedicated `WorkerThreadPool`.

### System Components

```mermaid
graph TB
    subgraph "Task Management Layer"
        TM["TaskManager<br/>(Singleton)"]
        GTD["GroupTaskData<br/>(Template)"]
        MTD["MainThreadDispatchData"]
    end
    
    subgraph "Progress Reporting Layer"
        EPG["EditorProgressGDDC<br/>(Unified Interface)"]
        GPD["GDREProgressDialog<br/>(GUI Mode)"]
        SOP["StdOutProgress<br/>(Headless Mode)"]
        GBP["GDREBackgroundProgress<br/>(Background Tasks)"]
    end
    
    subgraph "Execution Context"
        WTP["WorkerThreadPool<br/>(Godot Core)"]
        GML["GDREMainLoop<br/>(Loop Coordination)"]
        THR["Thread Management"]
    end
    
    subgraph "Client Systems"
        IE["ImportExporter"]
        EXP["Various Exporters"]
        PD["PckDumper"]
    end

    TM --> GTD
    TM --> MTD
    GTD --> EPG
    
    EPG --> GPD
    EPG --> SOP
    
    GTD --> WTP
    TM --> GML
    
    IE --> TM
    EXP --> TM
    PD --> TM
    
    WTP --> THR
    GPD --> GBP
```

Sources: [utility/task_manager.h:29-360](), [gui/gdre_progress.h:43-166](), [gui/gdre_progress.cpp:1-509]()

## Progress Reporting System

The progress reporting system provides a unified interface for displaying progress across different execution contexts through the `EditorProgressGDDC` class.

### Progress Interface Abstraction

The `EditorProgressGDDC` class implements context-aware progress reporting, determining at runtime whether to use a CLI-based progress bar or a GUI dialog.

| Context | Backend | Implementation |
|---------|---------|----------------|
| Headless | `StdOutProgress` | Console output with percentage [gui/gdre_progress.cpp:451-509]() |
| Standalone GUI | `GDREProgressDialog` | Modal dialog with progress bars [gui/gdre_progress.cpp:138-407]() |
| Editor Plugin | `EditorNode` | Editor's built-in progress system [gui/gdre_progress.cpp:447-450]() |

### GUI Progress Dialog

The `GDREProgressDialog` manages multiple concurrent progress tasks in a modal dialog. It uses a `Task` struct to track state and UI elements for each operation.

```mermaid
graph TD
    subgraph "GDREProgressDialog [gui/gdre_progress.cpp]"
        GPD_singleton["singleton: GDREProgressDialog*"]
        GPD_tasks["tasks: Map<String, Task>"]
        GPD_main["main: VBoxContainer*"]
    end
    
    subgraph "Task Struct [gui/gdre_progress.h]"
        TASK["Task"]
        TASK_vb["vb: VBoxContainer*"]
        TASK_progress["progress: ProgressBar*"]
        TASK_state["state: Label*"]
        TASK_step["current_step: Step"]
    end
    
    subgraph "Coordination"
        MTU["main_thread_update()"]
        STEP["set_step()"]
    end
    
    GPD_tasks --> TASK
    TASK --> TASK_vb
    TASK --> TASK_progress
    TASK --> TASK_state
    MTU --> GPD_main
    STEP --> TASK_step
```

Sources: [gui/gdre_progress.h:70-135](), [gui/gdre_progress.cpp:138-174]()

## Task Management System

The `TaskManager` singleton coordinates different types of tasks using template-based task definitions and manages a named `WorkerThreadPool` specifically for GDRE operations.

### Memory Management
The `TaskManager` monitors physical memory usage to prevent crashes during large resource exports. It calculates a `maximum_memory_usage` (defaulting to 75% of physical RAM or 12GB) and provides `is_memory_usage_too_high()` for tasks to check before spawning more work [utility/task_manager.cpp:14-28]().

### Task Types and Templates

GDRE uses several specialized task structures:
- `GroupTaskData`: A template class for parallelizing a method across a set of elements [utility/task_manager.h:200-237]().
- `MainThreadDispatchData`: Used by worker threads to request execution on the main thread (e.g., for GUI updates or resource loading that isn't thread-safe) [utility/task_manager.h:42-71]().
- `BaseTemplateTaskData`: The abstract base providing progress tracking and cancellation logic [utility/task_manager.h:155-197]().

### Main Loop Coordination

`GDREMainLoop` acts as the bridge between the Godot engine loop and the `TaskManager`. It provides `wait_until_next_frame()`, which allows background tasks to "yield" while ensuring the UI remains responsive and progress bars redraw.

```mermaid
sequenceDiagram
    participant WT as Worker Thread
    participant GML as GDREMainLoop
    participant TM as TaskManager
    participant RS as RenderingServer

    WT->>GML: wait_until_next_frame()
    GML->>TM: process_main_thread_dispatch_queue_for()
    TM->>TM: Execute queued Callables
    GML->>TM: update_progress_bg()
    TM->>RS: sync() / redraw
    GML-->>WT: return (is_canceled)
```

Sources: [main/gdre_main_loop.cpp:82-133](), [utility/task_manager.cpp:104-118]()

## Threading and Concurrency

The system handles multiple threading scenarios with careful synchronization using the `WorkerThreadPool`.

### Task Execution and Setup
When `TaskManager` initializes, it sets up a named pool and assigns human-readable names to threads (e.g., "GDRETask 0") to assist in debugging [utility/task_manager.cpp:52-58]().

### Task Cancellation Logic
Tasks support cooperative cancellation. The `BaseTemplateTaskData::update_progress` function checks the cancellation status. If a task is canceled, it enters a `_wait_after_cancel()` loop, giving the worker threads up to 15 seconds to abort gracefully before marking the task as "aborted" [utility/task_manager.cpp:150-170]().

### Main Thread Dispatching
Because many Godot operations are not thread-safe, `TaskManager` maintains a `main_thread_dispatch_queue`. Worker threads can push `BaseMainThreadDispatchData` objects to this queue and block until the main thread processes them during the next frame [utility/task_manager.h:42-153]().

| Method | Role | Source |
|--------|------|--------|
| `add_group_task` | Spawns multiple parallel workers | [utility/task_manager.h:312]() |
| `run_on_main_thread` | Dispatches a function to the main thread | [utility/task_manager.h:329]() |
| `wait_for_completion` | Blocks until task finish or timeout | [utility/task_manager.cpp:172-214]() |

Sources: [utility/task_manager.cpp:1-170](), [utility/task_manager.h:1-200](), [main/gdre_main_loop.cpp:82-133]()

## Integration with Export Systems

The export process heavily utilizes the `TaskManager` to coordinate the conversion of thousands of assets.

### Export Task Coordination

```mermaid
graph LR
    subgraph "Export Process [utility/task_manager.h]"
        IE["ImportExporter"]
        TM["TaskManager::add_group_task"]
        GTD["GroupTaskData::run"]
    end
    
    subgraph "Execution"
        WTP["WorkerThreadPool"]
        CALLBACK["TaskRunnerStruct::run"]
    end
    
    subgraph "Feedback"
        EPG["EditorProgressGDDC::step"]
        UI["GDREProgressDialog::task_step"]
    end
    
    IE --> TM
    TM --> GTD
    GTD --> WTP
    WTP --> CALLBACK
    CALLBACK --> EPG
    EPG --> UI
```

Example of task-aware logic in exporters:
Exporters frequently check `TaskManager::get_singleton()->is_current_task_canceled()` within tight loops to ensure that a user clicking "Cancel" on the progress dialog stops the operation immediately [utility/task_manager.cpp:107]().

Sources: [utility/task_manager.cpp:128-141](), [utility/task_manager.h:18-25]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/gdre_progress.h](gui/gdre_progress.h)
- [gui/gdre_standalone.cpp](gui/gdre_standalone.cpp)
- [gui/gdre_standalone.h](gui/gdre_standalone.h)
- [gui/gdre_window.cpp](gui/gdre_window.cpp)
- [gui/gdre_window.h](gui/gdre_window.h)
- [utility/gdre_logger.cpp](utility/gdre_logger.cpp)
- [utility/gdre_logger.h](utility/gdre_logger.h)

</details>



This document covers the `GDRELogger` system, which provides centralized logging functionality for GDRE operations. The logging system handles error tracking, file output, thread safety, and GUI integration for both command-line and graphical interfaces.

For information about task management and progress reporting, see [Task Management and Progress](7.1).

## Overview

The logging system is built around the `GDRELogger` class, which extends Godot's base `Logger` class to provide enhanced functionality specific to GDRE's needs. It supports file-based logging, thread-safe error tracking, prebuffering capabilities, and integration with both GUI and command-line interfaces.

## Architecture

The logging system follows a centralized design with thread-local storage for performance and thread safety. It bridges the gap between Godot's internal logging and the GDRE-specific requirements for asset recovery reporting.

### Natural Language to Code Entity Space

This diagram maps logging concepts to their specific implementations in the `GDRELogger` system.

```mermaid
graph TB
    subgraph "Core Logger Implementation"
        GL["GDRELogger (utility/gdre_logger.h)"]
        BL["Logger (Godot Core Interface)"]
    end
    
    subgraph "Thread-Local Storage"
        TEC["thread_error_count (uint64_t)"]
        TWC["thread_warning_count (uint64_t)"]
        PWE["previous_was_error (bool)"]
        TEQ["thread_error_queue (Vector<String>)"]
    end
    
    subgraph "Global State"
        GEC["GDRELogger::error_count (std::atomic)"]
        GWC["GDRELogger::warning_count (std::atomic)"]
        GEQ["GDRELogger::error_queue (StaticParallelQueue)"]
    end
    
    subgraph "Output Targets"
        FILE["FileAccess (file)"]
        GUI["GodotREEditorStandalone::write_log_message"]
        STDOUT["GDRELogger::stdout_logger"]
        BUFFER["GDRELogger::buffer (Vector<String>)"]
    end
    
    GL --> BL
    GL --> TEC
    GL --> TWC
    GL --> PWE
    GL --> TEQ
    
    GL --> GEC
    GL --> GWC
    GL --> GEQ
    
    GL --> FILE
    GL --> GUI
    GL --> STDOUT
    GL --> BUFFER
```

Sources: [utility/gdre_logger.h:7-21](), [utility/gdre_logger.cpp:15-26]()

## Core Components

### GDRELogger Class

The `GDRELogger` class serves as the main logging interface with the following key responsibilities:

| Component | Type | Purpose |
|-----------|------|---------|
| `file` | `Ref<FileAccess>` | File handle for log output [utility/gdre_logger.h:9]() |
| `base_path` | `String` | Path to log file [utility/gdre_logger.h:10]() |
| `disabled` | `bool` | Master disable flag [utility/gdre_logger.h:11]() |
| `is_prebuffering` | `bool` | Buffer messages before file opening [utility/gdre_logger.h:16]() |
| `buffer` | `Vector<String>` | Prebuffer storage [utility/gdre_logger.h:18]() |
| `buffer_mutex` | `Mutex` | Thread safety for buffer [utility/gdre_logger.h:17]() |

Sources: [utility/gdre_logger.h:7-21]()

### Thread Safety Architecture

The logging system uses a hybrid approach combining thread-local storage with atomic operations to minimize lock contention during high-volume logging (e.g., during full project decompilation).

```mermaid
graph LR
    subgraph "Thread Context"
        TLA["Thread Local State"]
        TECA["thread_error_count"]
        TEQA["thread_error_queue"]
    end
    
    subgraph "Global Atomic State"
        GEC["error_count (atomic<uint64_t>)"]
        GWC["warning_count (atomic<uint64_t>)"]
        SPQ["error_queue (StaticParallelQueue<String, 1024>)"]
    end
    
    subgraph "Output Synchronization"
        JSB["just_printed_status_bar (atomic<bool>)"]
        BM["buffer_mutex (Mutex)"]
    end
    
    TLA --> GEC
    TLA --> GWC
    TEQA --> SPQ
    TLA --> JSB
    TLA --> BM
```

Sources: [utility/gdre_logger.cpp:15-24](), [utility/gdre_logger.h:12-19]()

## Core Functionality

### Message Processing Pipeline

The main logging entry point `logv()` processes messages through several stages, including formatting, classification, and routing.

```mermaid
flowchart TD
    START["logv(p_format, p_list, p_err)"]
    CHECK["should_log(p_err) check"]
    
    subgraph "Formatting"
        VSN["vsnprintf to static_buf"]
        ALLOC["Memory::alloc_static if > 512 bytes"]
    end
    
    subgraph "Classification"
        STRIP["strip_edges()"]
        STACK["is_stacktrace (at: / GDScript backtrace)"]
        WARN["is_warning (WARNING:)"]
        INC["Increment atomic error/warning counts"]
    end
    
    subgraph "Routing"
        GUI_OUT["GodotREEditorStandalone::write_log_message"]
        FILE_OUT["file->store_buffer"]
        PREBUF["buffer.push_back (if prebuffering)"]
        STDOUT_OUT["stdout_logger->logv"]
    end
    
    START --> CHECK
    CHECK --> VSN
    VSN --> ALLOC
    ALLOC --> STRIP
    STRIP --> STACK
    STACK --> WARN
    WARN --> INC
    INC --> GUI_OUT
    INC --> FILE_OUT
    INC --> PREBUF
    PREBUF --> STDOUT_OUT
```

Sources: [utility/gdre_logger.cpp:28-106]()

### Error Classification Logic

The system distinguishes between different message types using string analysis to ensure accurate error reporting in the final export summary:

- **Stacktrace Detection**: Messages beginning with `"at:"` or `"GDScript backtrace"` are treated as stacktrace lines and do not increment error counts [utility/gdre_logger.cpp:55-59]().
- **Warning Detection**: Messages beginning with `"WARNING:"` increment `warning_count` and `thread_warning_count` [utility/gdre_logger.cpp:60-62]().
- **Error Detection**: All other error messages (`p_err == true`) increment `error_count` and `thread_error_count` [utility/gdre_logger.cpp:63-66]().

## File Operations

### File Management

The logging system supports optional file output, typically used for creating `godot-re-tools.log` in the user directory.

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `open_file()` | Create log file and flush prebuffer | Uses `DirAccess::make_dir_recursive` [utility/gdre_logger.cpp:108-132]() |
| `close_file()` | Flush and close log file | Resets `Ref<FileAccess>` [utility/gdre_logger.cpp:146-152]() |
| `start_prebuffering()` | Begin message buffering | Sets `is_prebuffering = true` [utility/gdre_logger.cpp:134-136]() |
| `stop_prebuffering()` | Clear buffer without writing | Thread-safe buffer clear [utility/gdre_logger.cpp:138-144]() |

### Prebuffering System

The prebuffering mechanism allows message collection before the output file path is determined (e.g., during early initialization). When `open_file()` is called, the accumulated `buffer` is written to the new file immediately [utility/gdre_logger.cpp:122-129]().

## GUI and Standalone Integration

### Log Window Management

In the standalone application (`GodotREEditorStandalone`), logs are directed to a `RichTextLabel` named `log_window`.

- **Throttling**: To prevent UI lockup, log messages are buffered in a `StaticParallelQueue` and flushed every 200ms or during `NOTIFICATION_PROCESS` [gui/gdre_standalone.cpp:21-37]().
- **Buffer Limits**: The log window maintains a maximum of 100,000 lines (`LOG_MAX_LINES`). Older lines are truncated once this limit is exceeded [gui/gdre_standalone.cpp:79-96]().
- **GUI Mode Detection**: `inGuiMode()` checks if the application is not headless and if the `GodotREEditorStandalone` singleton exists [utility/gdre_logger.cpp:8-14]().

### User-Facing Errors

Errors are surfaced to the user via `GDREWindow` and `GodotREEditorStandalone` dialog wrappers:

- `popup_error_box()`: Displays an `AcceptDialog` with the error message [gui/gdre_window.cpp:130-132]().
- `popup_confirm_box()`: Displays a `ConfirmationDialog` for critical operations [gui/gdre_window.cpp:126-128]().

Sources: [gui/gdre_window.cpp:10-50](), [gui/gdre_standalone.cpp:181-187]()

## Status Reporting

### Console Progress Bar

For command-line operations, `GDRELogger` provides `print_status_bar()` to display a visual progress indicator.

- **Width**: Fixed at 30 characters [utility/gdre_logger.cpp:209]().
- **Indeterminate Mode**: If `p_indeterminate_progress` is provided, a single `=` moves across the bar [utility/gdre_logger.cpp:213-219]().
- **Collision Prevention**: The system uses `just_printed_status_bar` to ensure that standard log messages clear the status bar line before printing [utility/gdre_logger.cpp:102-104]().

Sources: [utility/gdre_logger.cpp:208-229]()

## Error Tracking and Retrieval

The system provides methods to retrieve accumulated errors for reporting at the end of an export task.

- `get_errors()`: Drains the global `error_queue` [utility/gdre_logger.cpp:166-174]().
- `get_thread_errors()`: Returns errors specific to the calling thread and clears the thread-local queue [utility/gdre_logger.cpp:176-180]().
- `set_silent_errors(bool)`: Allows silencing console output while still collecting errors in the queues [utility/gdre_logger.cpp:231-233]().

Sources: [utility/gdre_logger.cpp:158-187]()

---

# Page: Plugin Management

# Plugin Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/gdextension_exporter.cpp](exporters/gdextension_exporter.cpp)
- [plugin_manager/asset_library_source.cpp](plugin_manager/asset_library_source.cpp)
- [plugin_manager/asset_library_source.h](plugin_manager/asset_library_source.h)
- [plugin_manager/codeberg_source.cpp](plugin_manager/codeberg_source.cpp)
- [plugin_manager/codeberg_source.h](plugin_manager/codeberg_source.h)
- [plugin_manager/github_source.cpp](plugin_manager/github_source.cpp)
- [plugin_manager/github_source.h](plugin_manager/github_source.h)
- [plugin_manager/gitlab_source.cpp](plugin_manager/gitlab_source.cpp)
- [plugin_manager/gitlab_source.h](plugin_manager/gitlab_source.h)
- [plugin_manager/plugin_info.cpp](plugin_manager/plugin_info.cpp)
- [plugin_manager/plugin_info.h](plugin_manager/plugin_info.h)
- [plugin_manager/plugin_manager.cpp](plugin_manager/plugin_manager.cpp)
- [plugin_manager/plugin_manager.h](plugin_manager/plugin_manager.h)
- [plugin_manager/plugin_source.cpp](plugin_manager/plugin_source.cpp)
- [plugin_manager/plugin_source.h](plugin_manager/plugin_source.h)
- [prepop_cache.py](prepop_cache.py)
- [standalone/gdre_static_plugin_cache.json](standalone/gdre_static_plugin_cache.json)
- [utility/http_requester.cpp](utility/http_requester.cpp)
- [utility/http_requester.h](utility/http_requester.h)

</details>



The Plugin Management system provides caching and identification services for Godot extensions and native plugins. It maintains a database of plugin versions with their binary hashes to enable automatic plugin detection and download URL retrieval when reverse engineering projects that use native extensions.

For information about PCK file extraction and creation, see [PCK File Management](#2.4). For asset export functionality, see [Export Systems](#5).

## System Architecture

The plugin management system consists of multiple plugin sources that can search for and retrieve plugin information, a central manager that coordinates caching, and a pre-population system for building static caches.

```mermaid
graph TB
    subgraph "Plugin Sources"
        ALS["AssetLibrarySource<br/>Asset Library API"]
        GHS["GitHubSource<br/>GitHub Releases"]
        GLS["GitLabSource<br/>GitLab Releases"]
        CBS["CodebergSource<br/>Codeberg Releases"]
    end
    
    subgraph "Plugin Manager"
        PM["PluginManager<br/>Central Coordinator"]
        PVC["plugin_version_cache<br/>HashMap String PluginVersion"]
    end
    
    subgraph "Cache Storage"
        SPC["Static Plugin Cache<br/>gdre_static_plugin_cache.json"]
        DPC["Download Cache<br/>download_cache/*"]
    end
    
    subgraph "Data Structures"
        PV["PluginVersion<br/>Complete Plugin Metadata"]
        RI["ReleaseInfo<br/>Release Information"]
        GEI["GDExtInfo<br/>Extension Binary Info"]
        PB["PluginBin<br/>Binary Hash + Tags"]
    end
    
    ALS --> PM
    GHS --> PM
    GLS --> PM
    CBS --> PM
    
    PM --> PVC
    PM --> SPC
    PM --> DPC
    
    PV --> RI
    PV --> GEI
    GEI --> PB
```

**Plugin Source Registration and Lookup Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PM as "PluginManager"
    participant ALS as "AssetLibrarySource"
    participant Cache as "plugin_version_cache"
    
    App->>PM: register_source(AssetLibrarySource)
    App->>PM: get_plugin_info(plugin_name, hashes)
    PM->>PM: get_source(plugin_name)
    PM->>Cache: Check cached versions for hash match
    alt Hash found in cache
        Cache-->>PM: Return cached PluginVersion
        PM-->>App: Return PluginVersion
    else Hash not found
        PM->>ALS: get_plugin_version_numbers(plugin_name)
        ALS-->>PM: Return version keys (primary/secondary)
        loop For each version
            PM->>ALS: get_release_info(plugin_name, primary, secondary)
            ALS-->>PM: Return ReleaseInfo
            PM->>PM: _get_plugin_version_for_current_release_info(release_info)
            PM->>Cache: cache_plugin_version(cache_key, plugin_version)
            PM->>PM: Check if hashes match
            alt Hashes match
                PM-->>App: Return PluginVersion
            end
        end
    end
```

Sources: [plugin_manager/plugin_manager.h:12-68](), [plugin_manager/plugin_manager.cpp:1-180](), [plugin_manager/plugin_source.h:10-39]()

## Plugin Sources

Plugin sources implement the `PluginSource` interface to provide plugin discovery and metadata retrieval from different repositories.

### PluginSource Interface

The `PluginSource` class defines the contract for plugin discovery services:

| Method | Purpose |
|--------|---------|
| `get_plugin_version_numbers()` | Returns available version keys (primary/secondary IDs) for a plugin [plugin_manager/plugin_source.h:25]() |
| `get_release_info()` | Gets release metadata for a specific version [plugin_manager/plugin_source.h:26]() |
| `handles_plugin()` | Determines if source can handle a plugin name [plugin_manager/plugin_source.h:30]() |
| `is_default()` | Indicates if this is a fallback source [plugin_manager/plugin_source.h:31]() |
| `get_plugin_bin()` | Computes hashes and version for a binary file [plugin_manager/plugin_source.h:21]() |

Sources: [plugin_manager/plugin_source.h:10-39](), [plugin_manager/plugin_source.cpp:89-111]()

### Asset Library Source

`AssetLibrarySource` implements plugin discovery for the Godot Asset Library by querying API endpoints like `https://godotengine.org/asset-library/api/asset` [plugin_manager/asset_library_source.cpp:36]().

```mermaid
graph TB
    subgraph "Asset Library API Integration"
        Search["search_for_assets<br/>URL_TEMPLATE /api/asset"]
        EditList["get_edit_list<br/>URL_TEMPLATE /api/asset/edit"]
        EditDetail["get_edit<br/>URL /api/asset/edit/{id}"]
    end
    
    subgraph "Caching Layer"
        ELC["edit_list_cache<br/>HashMap int64_t EditListCache"]
        EC["edit_cache<br/>HashMap int64_t EditCache"]
    end
    
    subgraph "Version Resolution"
        VR["GODOT_VERSION_RELEASE_DATES<br/>Version to Date Mapping"]
        RI["ReleaseInfo Creation<br/>Map Asset Library Data"]
    end
    
    Search --> EditList
    EditList --> EditDetail
    EditDetail --> RI
    
    EditList --> ELC
    EditDetail --> EC
    
    VR --> RI
```

Sources: [plugin_manager/asset_library_source.h:22-54](), [plugin_manager/asset_library_source.cpp:9-25](), [plugin_manager/asset_library_source.cpp:183-220]()

### Git-based Sources (GitHub/GitLab/Codeberg)

These sources use repository-specific APIs to fetch release data. `GitHubSource` specifically maps common plugin names to their repository URLs [plugin_manager/github_source.cpp:35-59](). It also handles tag and file masks to filter relevant extension binaries from release assets [plugin_manager/github_source.cpp:16-33]().

Sources: [plugin_manager/github_source.cpp:1-174]()

## Plugin Version Management

The system uses structured data to represent plugin versions with their associated binaries and compatibility information.

### Data Structure Hierarchy

- **PluginBin**: Represents a single binary file with its name, tags (e.g., "windows", "x86_64"), and SHA256 hashes [plugin_manager/plugin_info.h:8-18]().
- **GDExtInfo**: Contains information about a `.gdextension` or `.gdnlib` file, including its relative path and associated binaries [plugin_manager/plugin_info.h:20-29]().
- **ReleaseInfo**: Metadata about the source release (URL, IDs, version string, date) [plugin_manager/plugin_info.h:31-51]().
- **PluginVersion**: The top-level container for a specific plugin release, including compatibility ranges and multiple extension entries [plugin_manager/plugin_info.h:53-77]().

Sources: [plugin_manager/plugin_info.h:1-78](), [plugin_manager/plugin_info.cpp:25-219]()

### Cache Key Generation

Plugin versions are cached using composite keys that uniquely identify each plugin release:

```cpp
String ReleaseInfo::get_cache_key() const {
    return plugin_source + "-" + itos(primary_id) + "-" + itos(secondary_id);
}
```
[plugin_manager/plugin_info.cpp:127-129]()

## Static Plugin Cache

The static plugin cache system pre-populates plugin information at build time to reduce runtime API calls.

### Pre-population Process

```mermaid
graph TB
    subgraph "Build Time Process"
        Script["prepop_cache.py<br/>PLUGINS_TO_PREPOP list"]
        Godot["Godot Executable<br/>--plcache={plugin}"]
        TempCache[".tmpcache<br/>TEMP_CACHE_DIR"]
    end
    
    subgraph "Output Generation"
        StaticHeader["static_plugin_cache.h<br/>HEADER_DST_PATH"]
        StaticJSON["gdre_static_plugin_cache.json<br/>JSON_DST_PATH"]
    end
    
    subgraph "Runtime Loading"
        PM["PluginManager load_cache"]
        PVC["plugin_version_cache<br/>In-Memory Cache"]
    end
    
    Script --> Godot
    Godot --> TempCache
    TempCache --> StaticHeader
    TempCache --> StaticJSON
    StaticJSON --> PM
    PM --> PVC
```

The `prepop_cache.py` script manages a list of high-priority plugins like `godotsteam`, `godot-jolt`, and `fmod` [prepop_cache.py:12-40](). It executes the Godot binary in headless mode to populate the cache [prepop_cache.py:143-162]().

Sources: [prepop_cache.py:1-180](), [standalone/gdre_static_plugin_cache.json:1-107]()

## Plugin Export and Recovery

The `GDExtensionExporter` class is responsible for restoring plugins during project recovery by matching found binaries against the cache.

### Export Workflow

1. **Identification**: The exporter calculates the plugin name based on the path (e.g., from `addons/`) [exporters/gdextension_exporter.cpp:133-145]().
2. **Library Lookup**: It searches the PCK directory for the actual shared libraries (.dll, .so, .dylib) referenced in the extension config [exporters/gdextension_exporter.cpp:46-106]().
3. **Cache Sync**: If enabled via `download_plugins` setting, it attempts to match the found library's MD5/SHA256 against the `PluginManager` cache to verify authenticity or find original source versions [exporters/gdextension_exporter_cpp:205-215]().
4. **Restoration**: Libraries and their dependencies are copied to the output directory [exporters/gdextension_exporter.cpp:108-131]().

Sources: [exporters/gdextension_exporter.cpp:13-215]()

## Cache Management

The system maintains both a memory cache and persistent storage on disk.

### Cache Paths

- **Download Cache**: Located in the user path under `download_cache`. Stores downloaded ZIP archives of plugins [plugin_manager/plugin_manager.cpp:26-28]().
- **Plugin Cache**: Located in `plugin_cache/v7`. Stores JSON metadata for discovered versions [plugin_manager/plugin_manager.cpp:30-37]().

### Cache Operations

| Operation | Implementation |
|-----------|----------------|
| **Download** | `PluginManager::download_plugin` starts a `DownloadTask` via `TaskManager` [plugin_manager/plugin_manager.cpp:84-86](). |
| **Validation** | `PluginManager::start_download_plugin_to_cache` checks SHA256 of existing files before re-downloading [plugin_manager/plugin_manager.cpp:53-68](). |
| **Cleaning** | `PluginManager::clear_plugin_cache` and `clear_download_cache` allow wiping local data [plugin_manager/plugin_manager.cpp:66-67](). |

Sources: [plugin_manager/plugin_manager.cpp:26-86](), [plugin_manager/plugin_manager.h:47-67]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [compat/texture_loader_compat.cpp](compat/texture_loader_compat.cpp)
- [compat/texture_loader_compat.h](compat/texture_loader_compat.h)
- [exporters/texture_exporter.cpp](exporters/texture_exporter.cpp)
- [exporters/texture_exporter.h](exporters/texture_exporter.h)
- [external/parallel_hashmap/.clang-format](external/parallel_hashmap/.clang-format)
- [external/parallel_hashmap/LICENSE](external/parallel_hashmap/LICENSE)
- [external/parallel_hashmap/README.md](external/parallel_hashmap/README.md)
- [external/parallel_hashmap/btree.h](external/parallel_hashmap/btree.h)
- [external/parallel_hashmap/meminfo.h](external/parallel_hashmap/meminfo.h)
- [external/parallel_hashmap/phmap.h](external/parallel_hashmap/phmap.h)
- [external/parallel_hashmap/phmap_base.h](external/parallel_hashmap/phmap_base.h)
- [external/parallel_hashmap/phmap_bits.h](external/parallel_hashmap/phmap_bits.h)
- [external/parallel_hashmap/phmap_config.h](external/parallel_hashmap/phmap_config.h)
- [external/parallel_hashmap/phmap_dump.h](external/parallel_hashmap/phmap_dump.h)
- [external/parallel_hashmap/phmap_fwd_decl.h](external/parallel_hashmap/phmap_fwd_decl.h)
- [external/vtracer/include/vtracer/gifski.h](external/vtracer/include/vtracer/gifski.h)
- [misc/bytecode_template.h.inc](misc/bytecode_template.h.inc)
- [register_types.h](register_types.h)
- [utility/common.cpp](utility/common.cpp)
- [utility/common.h](utility/common.h)
- [utility/glob.cpp](utility/glob.cpp)
- [utility/glob.h](utility/glob.h)
- [utility/godotver.cpp](utility/godotver.cpp)
- [utility/godotver.h](utility/godotver.h)
- [utility/image_saver.cpp](utility/image_saver.cpp)
- [utility/image_saver.h](utility/image_saver.h)
- [utility/resource_info.cpp](utility/resource_info.cpp)
- [utility/resource_info.h](utility/resource_info.h)

</details>



The `utility` module provides a suite of shared infrastructure used across the GDRE toolkit. This includes advanced filesystem operations, version parsing, hashing, and image serialization. These utilities bridge the gap between standard Godot APIs and the specialized needs of reverse engineering, such as multi-threaded directory scanning and cross-version version comparison.

## Filesystem and Directory Operations

GDRE extends Godot's `DirAccess` and `FileAccess` with utilities for recursive listing, glob pattern matching, and directory cleanup.

### Recursive Directory Listing
The toolkit provides both synchronous and multi-threaded recursive directory listing. The multi-threaded version uses the `TaskManager` to parallelize folder scanning, which is essential when processing large projects.

*   **`gdre::get_recursive_dir_list_multithread`**: A high-performance directory scanner that supports wildcards, exclusion filters, and banned file lists [utility/common.cpp:175-195]().
*   **`gdre::get_recursive_dir_list`**: A standard synchronous recursive scanner [utility/common.cpp:197-251]().
*   **`gdre::rimraf`**: Recursively deletes a directory and all its contents, similar to the Unix command [utility/common.cpp:331-356]().

### Glob Pattern Matching
The `Glob` system allows for filesystem searching using shell-style patterns (e.g., `**/*.gd`). It implements its own path simplification and base directory resolution to handle escaped glob characters correctly.

*   **`Glob::glob`**: The primary entry point for pattern matching [utility/glob.cpp:367-375]().
*   **`get_base_dir`**: A specialized version of Godot's `get_base_dir` that respects escaped glob characters like `[*]` [utility/glob.cpp:175-234]().

### Implementation Diagram: Recursive Directory Task
The following diagram shows how `RecursiveListDirTaskData` coordinates with `TaskManager` to perform parallel scanning.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Recursive Directory Scan"]
        B["Parallel Execution"]
    end

    subgraph "Code Entity Space"
        A --> C["gdre::get_recursive_dir_list_multithread"]
        C --> D["RecursiveListDirTaskData"]
        D --> E["TaskManager::add_group_task"]
        E --> F["RecursiveListDirTaskData::do_subdir_task"]
        F --> G["RecursiveListDirTaskData::list_dir"]
        G --> H["DirAccess::open"]
    end

    Sources["Sources: utility/common.cpp:17-171, utility/common.h:14-22"]
```

## Version Parsing and Comparison

GDRE uses a specialized versioning system to handle Godot Engine version strings, which often deviate from strict SemVer (e.g., `3.4.stable.official`).

### SemVer and GodotVer
*   **`SemVer`**: Implements strict Semantic Versioning 2.0.0, providing comparison operators (`eq`, `lt`, `gt`) and regex-based parsing [utility/godotver.h:49-201]().
*   **`GodotVer`**: Inherits from `SemVer` but uses a relaxed regex to match Godot-specific versioning schemes, including `stable`, `official`, and custom build metadata [utility/godotver.h:203-231]().

| Feature | `SemVer` | `GodotVer` |
| :--- | :--- | :--- |
| **Regex Pattern** | `strict_regex_str` [utility/godotver.h:74]() | `non_strict_regex_str` [utility/godotver.h:215]() |
| **Comparison** | Numeric/Lexical [utility/godotver.cpp:63-138]() | Godot-aware [utility/godotver.cpp:209]() |
| **Typical String** | `1.2.3-pre.1` | `4.2.0-rc.1+sha.f9300dc` |

**Sources:** `utility/godotver.h:49-231`, `utility/godotver.cpp:63-138`

## Hashing and Archiving

GDRE provides utilities for verifying file integrity and extracting project archives.

*   **MD5/SHA256**: Functions for calculating hashes of both individual files and entire directories. `get_md5_for_dir` generates a deterministic hash of a folder's contents [utility/common.h:30-32]().
*   **ZIP Extraction**: `gdre::unzip_file_to_dir` wraps `ZIPReader` to extract archives into the local filesystem [utility/common.cpp:314-329]().

**Sources:** `utility/common.cpp:283-329`, `utility/common.h:30-33`

## Image and Texture Utilities

The `ImageSaver` and `TextureLoaderCompat` classes handle the conversion and serialization of visual assets.

### Image Serialization
`ImageSaver` provides a unified interface for saving `Image` objects to various formats, including formats not natively supported for saving by Godot (like TGA, BMP, and SVG via vtracer).

*   **`ImageSaver::save_image`**: The main dispatcher that handles decompression and format-specific saving [utility/image_saver.cpp:51-96]().
*   **`ImageSaver::save_image_as_bmp`**: Manually constructs BMP V3/V4 headers and writes BGR pixel data [utility/image_saver.cpp:144-232]().
*   **`GDRE_ERR_DECOMPRESS_OR_FAIL`**: A macro used throughout the codebase to ensure images are in a raw format before export [utility/image_saver.h:39-46]().

### Texture Compatibility
`TextureLoaderCompat` identifies and loads various texture formats across Godot 2.x, 3.x, and 4.x.

*   **`TextureLoaderCompat::recognize`**: Inspects file headers (e.g., `GDST`, `GD3T`, `GST2`) to determine the specific Godot texture version [compat/texture_loader_compat.cpp:99-171]().
*   **`TextureExporter`**: Orchestrates the conversion of specialized types like `Bitmap` [exporters/texture_exporter.cpp:34-72]() or `AtlasTexture` back into standard image files.

### Image Saving Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Compressed Texture"]
        Output["PNG/JPG/BMP File"]
    end

    subgraph "Code Entity Space"
        Input --> A["TextureExporter::export_file"]
        A --> B["ImageSaver::save_image"]
        B --> C["GDRE_ERR_DECOMPRESS_OR_FAIL"]
        C --> D["Image::decompress"]
        D --> E["ImageSaver::save_image_as_bmp"]
        E --> F["FileAccess::store_buffer"]
        F --> Output
    end

    Sources["Sources: utility/image_saver.cpp:51-96, exporters/texture_exporter.cpp:74-103"]
```

## Parallel Hashmap Integration

GDRE integrates the `parallel-hashmap` (phmap) library to provide high-performance, thread-safe hash maps and sets. This is used in performance-critical areas like the resource cache and bytecode registry.

*   **Header**: `external/parallel_hashmap/phmap.h`
*   **Usage**: Provides `phmap::flat_hash_map` and `phmap::parallel_flat_hash_map`, which offer better memory efficiency and speed than standard `std::unordered_map` for the large datasets encountered during decompilation.

**Sources:** `external/parallel_hashmap/phmap.h`, `external/parallel_hashmap/README.md`

## Resource Information Tracking

The `ResourceInfo` class is a metadata container used to track the origin and properties of a resource during the recovery process.

*   **`ResourceInfo`**: Stores `ver_major`, `ver_minor`, `original_path`, and `load_type` (e.g., `REAL_LOAD`, `FAKE_LOAD`) [utility/resource_info.h:10-48]().
*   **`set_on_resource`**: Attaches the metadata to a Godot `Resource` object using the `metadata/compat` property [utility/resource_info.h:53]().

**Sources:** `utility/resource_info.h:10-85`, `utility/resource_info.cpp`

---

# Page: C# Decompilation (GodotMonoDecomp)

# C# Decompilation (GodotMonoDecomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [godot-mono-decomp/GodotMonoDecomp/Common.cs](godot-mono-decomp/GodotMonoDecomp/Common.cs)
- [godot-mono-decomp/GodotMonoDecomp/DotNetDepInfo.cs](godot-mono-decomp/GodotMonoDecomp/DotNetDepInfo.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotExpressionTokenWriter.cs](godot-mono-decomp/GodotMonoDecomp/GodotExpressionTokenWriter.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs](godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotMonoDecompSettings.cs](godot-mono-decomp/GodotMonoDecomp/GodotMonoDecompSettings.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs](godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotStuff.cs](godot-mono-decomp/GodotMonoDecomp/GodotStuff.cs)
- [godot-mono-decomp/GodotMonoDecomp/Lib.cs](godot-mono-decomp/GodotMonoDecomp/Lib.cs)
- [godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs](godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs)
- [godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs](godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs)
- [godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs](godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs)
- [godot-mono-decomp/GodotMonoDecomp/SolutionCreator.cs](godot-mono-decomp/GodotMonoDecomp/SolutionCreator.cs)
- [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs](godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs)
- [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h](godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h)
- [utility/godot_mono_decomp_wrapper.cpp](utility/godot_mono_decomp_wrapper.cpp)
- [utility/godot_mono_decomp_wrapper.h](utility/godot_mono_decomp_wrapper.h)

</details>



The C# decompilation subsystem provides the capability to recover C# source code from compiled .NET assemblies (DLLs) found in Godot Mono/C# projects. It leverages the `ICSharpCode.Decompiler` (ILSpy) engine, customized with Godot-specific transforms to ensure the recovered code aligns with Godot's source generation patterns and project structures.

## System Architecture

The system is split into a managed C# library that performs the heavy lifting of decompilation and a native wrapper that allows the C++ core of GDRE to interface with the .NET runtime.

### High-Level Component Interaction

The following diagram illustrates the flow from the C++ `ImportExporter` through the NativeAOT bridge into the managed decompilation logic.

```mermaid
graph TD
    subgraph "C++ Space (GDRE Core)"
        A["ImportExporter"] -- "calls" --> B["GodotMonoDecompWrapper"]
    end

    subgraph "NativeAOT Bridge"
        B -- "C API" --> C["GodotMonoDecomp.NativeLibrary.Lib"]
    end

    subgraph "Managed Space (.NET)"
        C -- "instantiates" --> D["GodotModuleDecompiler"]
        D -- "manages" --> E["GodotProjectDecompiler"]
        E -- "uses" --> F["ProjectFileWriterGodotStyle"]
        E -- "uses" --> G["ICSharpCode.Decompiler"]
    end
```
**Sources:** [utility/godot_mono_decomp_wrapper.cpp:41-55](), [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs:58-95](), [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:62-64]()

## Managed Library (GodotMonoDecomp)

The core logic resides in a set of C# classes that extend the standard ILSpy functionality to handle Godot-specific requirements, such as recovering `.csproj` files with the correct `Godot.NET.Sdk` version and stripping attributes generated by the Godot compiler.

### Key Managed Entities

| Class | Responsibility |
| :--- | :--- |
| `GodotModuleDecompiler` | High-level coordinator; handles assembly resolution and manages multiple sub-projects. |
| `GodotProjectDecompiler` | Custom implementation of `ProjectDecompiler` that integrates Godot-specific AST transforms. |
| `ProjectFileWriterGodotStyle` | Generates `.csproj` files compatible with the Godot SDK, including NuGet references. |
| `GodotStuff` | Utility class for identifying Godot types, signals, and version heuristics. |

For a deep dive into the managed implementation, including AST transforms and project recovery, see **[GodotMonoDecomp Library](#8.1)**.

**Sources:** [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:84-90](), [godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs:52-60](), [godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs:51-52]()

## Native Integration and Wrapper

Because GDRE is a C++ application, it interacts with the .NET-based decompiler through a NativeAOT-compiled shared library. This allows the decompiler to run without requiring a full .NET SDK installation on the user's machine.

### Integration Flow

The C++ class `GodotMonoDecompWrapper` acts as a proxy for the managed `GodotModuleDecompiler` handle.

```mermaid
sequenceDiagram
    participant CPP as "GodotMonoDecompWrapper (C++)"
    participant AOT as "godot_mono_decomp.h (C API)"
    participant Lib as "Lib.cs (NativeAOT)"
    participant GMD as "GodotModuleDecompiler (C#)"

    CPP->>AOT: GodotMonoDecomp_CreateGodotModuleDecompiler()
    AOT->>Lib: AOTCreateGodotModuleDecompiler()
    Lib->>GMD: new GodotModuleDecompiler()
    GMD-->>Lib: Object Instance
    Lib-->>AOT: GCHandle (IntPtr)
    AOT-->>CPP: void* decompilerHandle
```
**Sources:** [utility/godot_mono_decomp_wrapper.cpp:41-60](), [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs:58-103](), [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h:44-59]()

For details on the C header interface, the NativeAOT build process, and how C++ tasks manage decompilation progress, see **[NativeAOT Wrapper and C++ Integration](#8.2)**.

## Version Detection and NuGet Recovery

The system attempts to reconstruct the original development environment by:
1.  **Heuristics:** Detecting the Godot version from assembly metadata or the `GodotSharp` package version [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:133-140]().
2.  **NuGet Integration:** Verifying if the `GodotSharp` assembly matches known hashes from NuGet.org to determine if the project used a standard or custom engine build [godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs:29-55]().
3.  **Dependency Mapping:** Using `DotNetCoreDepInfo` to resolve project-to-project references and NuGet package dependencies from the `.deps.json` file if available [godot-mono-decomp/GodotMonoDecomp/DotNetDepInfo.cs:11-108]().

**Sources:** [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:141-156](), [godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs:124-156]()

---

# Page: GodotMonoDecomp Library

# GodotMonoDecomp Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scripts/update_ilspy.sh](.scripts/update_ilspy.sh)
- [godot-mono-decomp/GodotMonoDecomp/Common.cs](godot-mono-decomp/GodotMonoDecomp/Common.cs)
- [godot-mono-decomp/GodotMonoDecomp/DotNetDepInfo.cs](godot-mono-decomp/GodotMonoDecomp/DotNetDepInfo.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotExpressionTokenWriter.cs](godot-mono-decomp/GodotMonoDecomp/GodotExpressionTokenWriter.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs](godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotMonoDecomp.csproj](godot-mono-decomp/GodotMonoDecomp/GodotMonoDecomp.csproj)
- [godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs](godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs)
- [godot-mono-decomp/GodotMonoDecomp/GodotStuff.cs](godot-mono-decomp/GodotMonoDecomp/GodotStuff.cs)
- [godot-mono-decomp/GodotMonoDecomp/Lib.cs](godot-mono-decomp/GodotMonoDecomp/Lib.cs)
- [godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs](godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs)
- [godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs](godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs)
- [godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs](godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs)
- [godot-mono-decomp/GodotMonoDecomp/SolutionCreator.cs](godot-mono-decomp/GodotMonoDecomp/SolutionCreator.cs)
- [godot-mono-decomp/GodotMonoDecomp/Transforms/LiftCollectionInitializers.cs](godot-mono-decomp/GodotMonoDecomp/Transforms/LiftCollectionInitializers.cs)
- [godot-mono-decomp/collection_examples/original/TestStatementAnnotationLiftCoverage.cs](godot-mono-decomp/collection_examples/original/TestStatementAnnotationLiftCoverage.cs)
- [godot-mono-decomp/collection_examples/validation/CollectionExamplesValidation.csproj](godot-mono-decomp/collection_examples/validation/CollectionExamplesValidation.csproj)
- [godot-mono-decomp/collection_examples/validation/validate_collection_lifting.sh](godot-mono-decomp/collection_examples/validation/validate_collection_lifting.sh)
- [godot-mono-decomp/dependencies/ICSharpCode.Decompiler.10.0.0.8331.nupkg](godot-mono-decomp/dependencies/ICSharpCode.Decompiler.10.0.0.8331.nupkg)
- [godot-mono-decomp/dependencies/ICSharpCode.ILSpyX.10.0.0.8331.nupkg](godot-mono-decomp/dependencies/ICSharpCode.ILSpyX.10.0.0.8331.nupkg)
- [godot-mono-decomp/nuget.config](godot-mono-decomp/nuget.config)

</details>



The **GodotMonoDecomp** library is a managed C# component of GDRETools designed to recover C# source code from compiled .NET assemblies found in Godot projects. It leverages the `ICSharpCode.Decompiler` (ILSpy) engine and provides specialized logic to handle Godot-specific attributes, project structures, and C# features like collection expressions that are often lowered into complex patterns during compilation.

## Architecture and Data Flow

The library operates by loading a primary assembly (typically the project's main DLL) and resolving its dependencies. It then transforms the decompiled Abstract Syntax Tree (AST) to better match the original Godot source code.

### High-Level Component Interaction

The following diagram illustrates how the primary classes interact to move from a compiled PE file to a reconstructed Visual Studio solution.

**System Data Flow: Assembly to Godot Project**
```mermaid
graph TD
    subgraph "Managed Space (C#)"
        A["PEFile (Assembly)"] --> B["GodotModuleDecompiler"]
        B --> C["GodotModule"]
        C --> D["GodotProjectDecompiler"]
        D --> E["CSharpDecompiler (ILSpy Core)"]
        
        E --> F["AST Transformations"]
        F --> G["LiftCollectionInitializers"]
        F --> H["RemoveGodotScriptPathAttribute"]
        
        D --> I["ProjectFileWriterGodotStyle"]
        I --> J[".csproj & .cs Source"]
        
        B --> K["SolutionCreator"]
        K --> L[".sln File"]
    end
```
Sources: [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:84-92](), [godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs:163-181](), [godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs:51-52]()

## Key Classes and Implementation

### GodotModuleDecompiler
The entry point for decompilation. It manages the `MainModule` and any `AdditionalModules` (sub-projects) identified via dependency analysis.
*   **Version Detection**: It detects if a project uses a custom Godot version by checking NuGet package hashes and pre-release labels [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:133-155]().
*   **Dependency Resolution**: Uses `UniversalAssemblyResolver` to locate referenced assemblies [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:88-88]().

### GodotProjectDecompiler
Inherits from `IGodotProjectWithSettingsProvider` and coordinates the actual decompilation of a module into a directory structure.
*   **Type System Creation**: Generates a `DecompilerTypeSystem` from the provided `PEFile` [godot-mono-decomp/GodotMonoDecomp/GodotModuleDecompiler.cs:63-63]().
*   **Parallel Processing**: Supports `MaxDegreeOfParallelism` to speed up decompilation of large assemblies [godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs:118-118]().
*   **Path Mapping**: Maintains a `handleToFileMap` to ensure types are written to the correct physical files based on their namespaces [godot-mono-decomp/GodotMonoDecomp/GodotProjectDecompiler.cs:154-155]().

### ProjectFileWriterGodotStyle
A specialized implementation of `IProjectFileWriter` that generates `.csproj` files compatible with the Godot .NET SDK.
*   **SDK Versioning**: Automatically determines the correct `Godot.NET.Sdk` version string (e.g., `3.3.0` or `4.x`) based on the module metadata [godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs:124-156]().
*   **Reference Management**: Filters out implicit references like `mscorlib` or `GodotSharp` to keep the project file clean [godot-mono-decomp/GodotMonoDecomp/ProjectFileWriterGodotStyle.cs:61-81]().

## AST Transformations

To improve code readability and compatibility with Godot's source generators, the library applies several custom AST transforms.

### Collection Expression Lifting
The `LiftCollectionInitializers` class targets patterns where the compiler has "lowered" C# collection expressions (like `List<int> x = [1, 2, 3];`) into constructor prelude statements involving `SetCount` or indexed writes.
*   **Implementation**: It visits `ConstructorDeclaration` nodes and attempts to match "list-prelude" patterns [godot-mono-decomp/GodotMonoDecomp/Transforms/LiftCollectionInitializers.cs:65-90]().
*   **Recovery**: It lifts these back into field or property initializers, effectively reversing the optimization performed by the Roslyn compiler [godot-mono-decomp/GodotMonoDecomp/Transforms/LiftCollectionInitializers.cs:91-105]().

### Attribute Cleanup
The `RemoveGodotScriptPathAttribute` transform removes the `[ScriptPath(...)]` attributes from class declarations. These attributes are typically injected by Godot's build process and are not part of the user's original source code [godot-mono-decomp/GodotMonoDecomp/GodotStuff.cs:187-219]().

## Script Metadata Extraction

The library provides `GodotScriptInfo` to capture metadata about Godot classes that is lost in standard decompilation but useful for project reconstruction.

| Property | Description | Source |
| :--- | :--- | :--- |
| `IsTool` | Detects if the class has the `[Tool]` attribute. | [godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs:102-103]() |
| `GodotSharpBaseType` | Identifies the underlying Godot engine class (e.g., `Node3D`). | [godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs:92-93]() |
| `Properties` | List of exported properties including hints and default values. | [godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs:95-96]() |
| `Signals` | Reconstructs signal definitions from delegate patterns. | [godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs:97-98]() |

**Code Entity Association: Metadata Extraction**
```mermaid
classDiagram
    class GodotScriptInfo {
        +String Path
        +String ClassName
        +PropertyInfo[] Properties
        +MethodInfo[] Signals
        +ToJson()
    }
    class PropertyInfo {
        +String Name
        +String Type
        +String DefaultValue
    }
    class GetFieldInitializerValueVisitor {
        +VisitFieldDeclaration()
        +GetInitializerValue()
    }
    GodotScriptInfo *-- PropertyInfo
    PropertyInfo <.. GetFieldInitializerValueVisitor : "extracts default values"
```
Sources: [godot-mono-decomp/GodotMonoDecomp/ScriptInfo.cs:77-116](), [godot-mono-decomp/GodotMonoDecomp/GodotStuff.cs:14-27]()

## NuGet and Dependency Management

The library includes robust logic for verifying and resolving NuGet dependencies via `NugetDetails` and `DotNetCoreDepInfo`.
*   **Integrity Checking**: It can verify if a `GodotSharp` package matches the official version on `nuget.org` by comparing SHA512 hashes [godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs:29-57]().
*   **Local Cache**: It checks the local NuGet user cache (typically `~/.nuget/packages`) before attempting to download missing dependencies [godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs:200-201]().

Sources: [godot-mono-decomp/GodotMonoDecomp/NuGetUtils.cs:27-29](), [godot-mono-decomp/GodotMonoDecomp/DotNetDepInfo.cs:11-108]()

---

# Page: NativeAOT Wrapper and C++ Integration

# NativeAOT Wrapper and C++ Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/csharp_exporter.cpp](exporters/csharp_exporter.cpp)
- [exporters/csharp_exporter.h](exporters/csharp_exporter.h)
- [exporters/dialogue_exporter.cpp](exporters/dialogue_exporter.cpp)
- [exporters/dialogue_exporter.h](exporters/dialogue_exporter.h)
- [godot-mono-decomp/GodotMonoDecomp/GodotMonoDecompSettings.cs](godot-mono-decomp/GodotMonoDecomp/GodotMonoDecompSettings.cs)
- [godot-mono-decomp/GodotMonoDecompCLI/GodotMonoDecompCLI.csproj](godot-mono-decomp/GodotMonoDecompCLI/GodotMonoDecompCLI.csproj)
- [godot-mono-decomp/GodotMonoDecompNativeAOT/GodotMonoDecompNativeAOT.csproj](godot-mono-decomp/GodotMonoDecompNativeAOT/GodotMonoDecompNativeAOT.csproj)
- [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs](godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs)
- [godot-mono-decomp/GodotMonoDecompNativeAOT/Properties/PublishProfiles/AOT.pubxml](godot-mono-decomp/GodotMonoDecompNativeAOT/Properties/PublishProfiles/AOT.pubxml)
- [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h](godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h)
- [godot-mono-decomp/global.json](godot-mono-decomp/global.json)
- [godot-mono-decomp/godot-mono-decomp.sln](godot-mono-decomp/godot-mono-decomp.sln)
- [utility/godot_mono_decomp_wrapper.cpp](utility/godot_mono_decomp_wrapper.cpp)
- [utility/godot_mono_decomp_wrapper.h](utility/godot_mono_decomp_wrapper.h)

</details>



This section documents the integration between the C++ GDRE core and the managed C# `GodotMonoDecomp` library. To achieve high-performance C# decompilation without requiring a full .NET runtime installation on the user's machine, GDRE utilizes .NET NativeAOT to compile the decompiler into a native shared library, which is then consumed via a C++ wrapper.

## Architecture and Data Flow

The integration consists of three primary layers:
1.  **Managed Library (`GodotMonoDecomp`)**: The core logic using ILSpy for assembly decompilation.
2.  **NativeAOT Bridge (`GodotMonoDecompNativeAOT`)**: An unmanaged interface that exposes C-compatible functions using `[UnmanagedCallersOnly]`.
3.  **C++ Wrapper (`GodotMonoDecompWrapper`)**: A Godot `RefCounted` class that manages the lifecycle of the native handle and provides a high-level API to the rest of the GDRE toolset.

### Integration Diagram

```mermaid
graph TD
    subgraph "C++ Space (GDRE Core)"
        IE["ImportExporter"] -- "Calls" --> GMDW["GodotMonoDecompWrapper"]
        CSE["CSharpExporter"] -- "Requests File" --> GMDW
        GMDW -- "Invokes C API" --> C_API["godot_mono_decomp.h"]
    end

    subgraph "NativeAOT Bridge (Lib.cs)"
        C_API -- "P/Invoke (Reverse)" --> AOT_Entry["AOTCreateGodotModuleDecompiler"]
        AOT_Entry -- "GCHandle.Alloc" --> Handle["IntPtr (Native Handle)"]
    end

    subgraph "Managed Space (GodotMonoDecomp)"
        AOT_Entry -- "Instantiates" --> GMD["GodotModuleDecompiler"]
        GMD -- "Uses" --> ILSpy["ICSharpCode.Decompiler"]
    end

    Handle -.-> GMDW
```
**Sources:** [utility/godot_mono_decomp_wrapper.h:8-70](), [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs:58-103](), [exporters/csharp_exporter.cpp:13-33]()

## NativeAOT Publish Configuration

The `GodotMonoDecompNativeAOT.csproj` defines the build parameters for the native library. It targets `net10.0` and enables `PublishAot` to generate the standalone binary.

| Property | Value | Description |
| :--- | :--- | :--- |
| `PublishAot` | `true` | Enables Ahead-of-Time compilation [godot-mono-decomp/GodotMonoDecompNativeAOT/GodotMonoDecompNativeAOT.csproj:12](). |
| `PublishTrimmed` | `true` | Removes unused code to reduce binary size [godot-mono-decomp/GodotMonoDecompNativeAOT/GodotMonoDecompNativeAOT.csproj:11](). |
| `AppleMinOSVersion` | `11.0` | Forces macOS compatibility [godot-mono-decomp/GodotMonoDecompNativeAOT/GodotMonoDecompNativeAOT.csproj:17](). |
| `NativeLib` | `Shared` | Configures the output as a `.dll`, `.so`, or `.dylib` [godot-mono-decomp/GodotMonoDecompNativeAOT/Properties/PublishProfiles/AOT.pubxml:11](). |

**Sources:** [godot-mono-decomp/GodotMonoDecompNativeAOT/GodotMonoDecompNativeAOT.csproj:1-42](), [godot-mono-decomp/GodotMonoDecompNativeAOT/Properties/PublishProfiles/AOT.pubxml:1-20]()

## The C Header Interface (`godot_mono_decomp.h`)

The bridge defines a set of `extern "C"` functions that allow C++ to interact with the managed objects. Managed objects are tracked via `IntPtr` handles created using `GCHandle.Alloc` [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs:94-95]().

### Key Functions
*   `GodotMonoDecomp_CreateGodotModuleDecompiler`: Initializes a `GodotModuleDecompiler` instance and returns an opaque handle [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h:44-59]().
*   `GodotMonoDecomp_DecompileModuleWithProgress`: Performs full project decompilation with a C-style progress callback [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h:87-94]().
*   `GodotMonoDecomp_DecompileIndividualFile`: Decompiles a single class/file from the loaded assembly [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h:98-101]().
*   `GodotMonoDecomp_FreeObjectHandle`: Releases the `GCHandle` in the managed space to prevent memory leaks [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h:125]().

**Sources:** [godot-mono-decomp/GodotMonoDecompNativeAOT/include/godot_mono_decomp.h:1-142](), [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs:50-55]()

## C++ Integration (`GodotMonoDecompWrapper`)

The `GodotMonoDecompWrapper` class acts as the C++ proxy. It converts Godot's `String` and `Vector` types into the `const char*` and `const char**` arrays required by the NativeAOT interface.

### Data Flow: C++ to C# Entry
```mermaid
sequenceDiagram
    participant W as GodotMonoDecompWrapper
    participant L as Lib.cs (NativeAOT)
    participant G as GodotModuleDecompiler

    W->>W: _load() converts String to utf8().get_data()
    W->>L: GodotMonoDecomp_CreateGodotModuleDecompiler(args...)
    L->>G: new GodotModuleDecompiler(settings)
    G-->>L: Instance
    L->>L: GCHandle.Alloc(instance)
    L-->>W: IntPtr handle
    W->>W: Store handle in this->decompilerHandle
```
**Sources:** [utility/godot_mono_decomp_wrapper.cpp:21-66](), [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs:58-103]()

### Multithreaded Decompilation
Full project recovery uses `decompile_module`, which leverages the GDRE `TaskManager`. It wraps the C# progress reporting into a `DecompileModuleTaskData` struct [utility/godot_mono_decomp_wrapper.cpp:68-139](). The managed code reports progress via a `progressCallbackFunc_t`, which the wrapper pushes into a `ParalellQueue<String>` for the UI to consume [utility/godot_mono_decomp_wrapper.cpp:105]().

**Sources:** [utility/godot_mono_decomp_wrapper.cpp:141-146](), [godot-mono-decomp/GodotMonoDecompNativeAOT/Lib.cs:123-163]()

## CSharpExporter

The `CSharpExporter` is the primary consumer of the wrapper for individual file recovery. During the export process, if a `.res` or `.tres` file is identified as a `CSharpScript`, the exporter retrieves the global decompiler instance from `GDRESettings` and requests the source code.

*   **Check Availability**: It verifies if the assembly was successfully loaded via `has_loaded_dotnet_assembly()` [exporters/csharp_exporter.cpp:15]().
*   **Decompilation**: Calls `decompiler->decompile_individual_file(res_path)` [exporters/csharp_exporter.cpp:20]().
*   **Output**: The resulting source string is written directly to the `.cs` file in the output directory [exporters/csharp_exporter.cpp:31]().

**Sources:** [exporters/csharp_exporter.cpp:1-64](), [utility/godot_mono_decomp_wrapper.cpp:148-157]()

## Settings Mapping

The `GodotMonoDecompSettings` struct in C++ mirrors the C# `GodotMonoDecompSettings` class to ensure decompiler behavior (like NuGet reference verification or IL comments) can be controlled from the GDRE UI.

| C++ Setting | C# Property | Description |
| :--- | :--- | :--- |
| `WriteNuGetPackageReferences` | `WriteNuGetPackageReferences` | Generate `<PackageReference>` in `.csproj` [utility/godot_mono_decomp_wrapper.h:28](). |
| `OverrideLanguageVersion` | `OverrideLanguageVersion` | Force a specific C# version (e.g., C# 10.0) [utility/godot_mono_decomp_wrapper.h:35](). |
| `EnableCollectionInitializerLifting` | `EnableCollectionInitializerLifting` | Use modern collection initializers in output [godot-mono-decomp/GodotMonoDecomp/GodotMonoDecompSettings.cs:51](). |

**Sources:** [utility/godot_mono_decomp_wrapper.h:27-41](), [godot-mono-decomp/GodotMonoDecomp/GodotMonoDecompSettings.cs:8-57]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/all_builds.yml](.github/workflows/all_builds.yml)
- [.gitignore](.gitignore)
- [.scripts/export.ps1](.scripts/export.ps1)
- [.scripts/make_macos_template.sh](.scripts/make_macos_template.sh)
- [.scripts/rebase_godot.sh](.scripts/rebase_godot.sh)
- [README.md](README.md)
- [SCsub](SCsub)
- [build/__init__.py](build/__init__.py)
- [build/common.py](build/common.py)
- [build/gdre_icon_builder.py](build/gdre_icon_builder.py)
- [build/mono_decomp.py](build/mono_decomp.py)
- [build/versioning.py](build/versioning.py)
- [build/vtracer.py](build/vtracer.py)
- [config.py](config.py)
- [standalone/export_presets.cfg](standalone/export_presets.cfg)

</details>



This document covers GDRE's automated build system, continuous integration pipeline, and distribution mechanisms. It explains how the project is compiled across multiple platforms, tested, packaged, and distributed to end users.

For details on specific subsystems, see the following child pages:
- **[Build System](#9.1)**: Details on the SCons module interface, CI/CD pipeline, Rust/Cargo integration, and C# NativeAOT compilation.
- **[Project Configuration](#9.2)**: Details on `project.godot`, `export_presets.cfg`, and the automation scripts used for standalone application packaging.
- **[Testing Infrastructure](#9.3)**: Details on the unit testing suite, test macros, and CI-integrated testing patterns.

## CI/CD Pipeline Architecture

GDRE uses GitHub Actions to orchestrate a comprehensive build and distribution pipeline that supports Windows, Linux, macOS, and Android. The pipeline handles parallel builds for both the Godot Editor (with GDRE tools integrated) and the Standalone Template used for project recovery.

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to Repository"]
        PR["Pull Request"]
    end
    
    subgraph "Build Matrix [all_builds.yml]"
        WB["windows-editor"]
        WT["windows-template"]
        LB["linux-editor"] 
        LT["linux-template"]
        MB["macos-editor"]
        MT["macos-template"]
        AT["android-template"]
    end
    
    subgraph "Build Processes"
        SCONS["SCons (C++ Core)"]
        CARGO["Cargo (vtracer Rust)"]
        DOTNET["dotnet publish (NativeAOT C#)"]
    end
    
    subgraph "Testing & Export"
        TESTS["--test-case execution"]
        EXP_PS1["export.ps1 automation"]
    end
    
    subgraph "Distribution"
        ARTIFACTS["GitHub Artifacts"]
        RELEASE["GitHub Release"]
    end
    
    PUSH --> WB & WT & LB & LT & MB & MT & AT
    PR --> WB & LB & MB
    
    WB & WT & LB & LT & MB & MT & AT --> SCONS
    SCONS --> CARGO
    SCONS --> DOTNET
    
    WB --> TESTS
    WB & WT --> EXP_PS1
    
    EXP_PS1 --> ARTIFACTS
    ARTIFACTS --> RELEASE
```

The pipeline uses a build matrix strategy defined in [.github/workflows/all_builds.yml:45-138]() to compile targets. It relies on a specific Godot engine branch maintained by the project developers, specified by `GODOT_MAIN_SYNC_REF` in [.github/workflows/all_builds.yml:31]().

**Sources:** [.github/workflows/all_builds.yml:25-138](), [.scripts/rebase_godot.sh:11-14]()

## Build System Overview

GDRE integrates into Godot's SCons-based build system as a C++ module. The build configuration is managed by the `SCsub` file, which orchestrates the compilation of core C++ code, external C/C++ libraries, and foreign function interface (FFI) calls to Rust and C# components.

```mermaid
graph LR
    subgraph "Build Entry [SCsub]"
        SCSUB["SCsub"]
        CONFIG["config.py"]
    end
    
    subgraph "Dependency Managers"
        VTRACER_PY["build/vtracer.py"]
        MONO_PY["build/mono_decomp.py"]
    end
    
    subgraph "Code Entities"
        CORE["C++ Core Modules"]
        VTRACER_RS["vtracer (Rust)"]
        MONO_AOT["GodotMonoDecomp (C# NativeAOT)"]
    end
    
    SCSUB --> CONFIG
    SCSUB --> VTRACER_PY
    SCSUB --> MONO_PY
    
    VTRACER_PY -- "cargo build" --> VTRACER_RS
    MONO_PY -- "dotnet publish" --> MONO_AOT
    SCSUB -- "add_source_files" --> CORE
```

A critical part of the build initialization is the `monkey_patch_sort_module_list()` function in [config.py:33-50](). This "terrible hack" ensures that required Godot modules like `etcpak` and `astcenc` are included even in non-editor builds, enabling texture decompression in the standalone recovery tool.

**Sources:** [SCsub:1-17](), [config.py:33-56](), [build/vtracer.py:166-193](), [build/mono_decomp.py:142-182]()

## Cross-Platform Compilation Matrix

The build system supports multiple architectures and toolchains, with platform-specific optimizations defined in the SCons flags:

| Platform | Architecture | Target | Toolchain | Features |
| :--- | :--- | :--- | :--- | :--- |
| **Windows** | x86_64 | Editor/Template | MSVC | ANGLE, LTO |
| **Linux** | x86_64 | Editor/Template | GCC/Clang | LTO, Wayland |
| **macOS** | Universal (arm64/x86_64) | Editor/Template | Clang | Vulkan, Volk |
| **Android** | arm64/x86_64 | Template | NDK (Clang) | LTO, NativeAOT (Shared) |

The build system automatically generates version headers using Git metadata via `write_version_header()` in [build/versioning.py:72-76](), ensuring the `GDRE_VERSION` macro matches the current Git tag or commit hash.

**Sources:** [.github/workflows/all_builds.yml:45-118](), [SCsub:131-131](), [build/versioning.py:17-69]()

## Standalone Application Export

The standalone GDRE application is a specialized Godot project located in the `standalone/` directory. It is packaged using the `export.ps1` PowerShell script, which automates the export process for multiple platforms using the presets defined in `export_presets.cfg`.

The export configuration includes:
- **Windows**: Embedding the PCK into the executable and setting metadata via rcedit [standalone/export_presets.cfg:20-50]().
- **macOS**: Creating a Universal binary and packaging it into a `.zip` bundle [standalone/export_presets.cfg:122-146]().
- **Linux**: Exporting a standard x86_64 binary [standalone/export_presets.cfg:74-98]().

For details, see **[Project Configuration](#9.2)**.

**Sources:** [standalone/export_presets.cfg:1-146](), [.scripts/export.ps1:1-7]()

## Distribution and Release

GDRE is distributed primarily through GitHub Releases. The `release` job in the CI pipeline collects artifacts from the parallel build stages, archives them into platform-specific ZIP files, and attaches them to the GitHub Release object.

Users can also install GDRE via the Windows package manager **Scoop** using the `games` bucket [README.md:29-34]().

**Sources:** [.github/workflows/all_builds.yml:380-418](), [README.md:25-34]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/actions/godot-prepare-artifact/action.yml](.github/actions/godot-prepare-artifact/action.yml)
- [.github/actions/install-swiftshader/action.yml](.github/actions/install-swiftshader/action.yml)
- [.github/workflows/all_builds.yml](.github/workflows/all_builds.yml)
- [.github/workflows/check_api_sync.yml](.github/workflows/check_api_sync.yml)
- [.github/workflows/static_checks.yml](.github/workflows/static_checks.yml)
- [.gitignore](.gitignore)
- [.scripts/clang_format.sh](.scripts/clang_format.sh)
- [.scripts/export.ps1](.scripts/export.ps1)
- [.scripts/make_macos_template.sh](.scripts/make_macos_template.sh)
- [.scripts/rebase_godot.sh](.scripts/rebase_godot.sh)
- [README.md](README.md)
- [SCsub](SCsub)
- [build/__init__.py](build/__init__.py)
- [build/common.py](build/common.py)
- [build/gdre_icon_builder.py](build/gdre_icon_builder.py)
- [build/mono_decomp.py](build/mono_decomp.py)
- [build/versioning.py](build/versioning.py)
- [build/vtracer.py](build/vtracer.py)
- [config.py](config.py)
- [standalone/export_presets.cfg](standalone/export_presets.cfg)
- [standalone/gdre_icon.png.import](standalone/gdre_icon.png.import)

</details>



This document covers the build system for GDRE (Godot RE Tools), including the CI/CD pipeline, module compilation, external dependency management, and standalone application export. The build system is designed to support cross-platform development and distribution across Windows, Linux, macOS, and Android platforms.

For information about project configuration management, see [Project Configuration](9.2).

## Architecture Overview

The GDRE build system consists of multiple interconnected components that handle different aspects of the build and distribution process. It integrates directly into the Godot Engine's SCons build system as a module.

### Build System Components

```mermaid
graph TB
    subgraph "Source Control"
        REPO["GitHub Repository"]
        MODULES["Module Sources"]
        EXTERNALS["External Dependencies"]
    end
    
    subgraph "Build Pipeline"
        CI["GitHub Actions<br/>(.github/workflows/all_builds.yml)"]
        SCONS["SCons Build<br/>(SCsub)"]
        GODOT["Godot Engine Build"]
    end
    
    subgraph "External Build Systems"
        CARGO["Cargo Builder<br/>(Rust/vtracer)"]
        AOT["NativeAOT Builder<br/>(C#/.NET)"]
        ICONS["Icon Generator<br/>(gdre_icon_builder)"]
    end
    
    subgraph "Export Systems"
        EDITOR["Editor Integration"]
        STANDALONE["Standalone Export<br/>(export_presets.cfg)"]
        TEMPLATES["Template Generation"]
    end
    
    subgraph "Artifacts"
        BINARIES["Platform Binaries"]
        RELEASES["GitHub Releases"]
    end
    
    REPO --> CI
    MODULES --> SCONS
    EXTERNALS --> CARGO
    EXTERNALS --> AOT
    
    CI --> GODOT
    SCONS --> GODOT
    CARGO --> SCONS
    AOT --> SCONS
    ICONS --> SCONS
    
    GODOT --> EDITOR
    GODOT --> TEMPLATES
    TEMPLATES --> STANDALONE
    
    EDITOR --> BINARIES
    STANDALONE --> BINARIES
    BINARIES --> RELEASES
    
    style CI fill:#ffffff,stroke:#000000
    style SCONS fill:#ffffff,stroke:#000000
    style STANDALONE fill:#ffffff,stroke:#000000
```

Sources: [.github/workflows/all_builds.yml:1-138](), [SCsub:1-204](), [standalone/export_presets.cfg:1-121]()

## CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions and provides automated building, testing, and distribution across multiple platforms. It utilizes a custom Godot repository branch defined by `GODOT_MAIN_SYNC_REF` to ensure compatibility with specific engine patches [SCsub:26]().

### Build Matrix Configuration

The pipeline defines specific build configurations for each platform in the `build` job strategy matrix [.github/workflows/all_builds.yml:40-138]():

| Platform | Target | Rust Arch | Binary Output |
|----------|---------|-----------|--------------| 
| Windows | editor | x86_64-pc-windows-msvc | `godot.windows.editor.x86_64.exe` |
| Windows | template_release | x86_64-pc-windows-msvc | `godot.windows.editor.x86_64.exe` |
| Linux | editor | x86_64-unknown-linux-gnu | `godot.linuxbsd.editor.x86_64` |
| Linux | template_release | x86_64-unknown-linux-gnu | `godot.linuxbsd.editor.x86_64` |
| Android | template_release | x86_64-linux-android | `godot.linuxbsd.editor.x86_64` |
| macOS | editor | x86_64-apple-darwin | `godot.macos.editor.arm64` |
| macOS | template_release | x86_64-apple-darwin | `godot.macos.editor.arm64` |

Sources: [.github/workflows/all_builds.yml:47-138]()

### Environment Configuration

The build environment is configured with specific Godot engine settings and build flags to optimize for GDRE's requirements, such as enabling `minizip` and `angle` support [.github/workflows/all_builds.yml:27-34]().

```yaml
GODOT_REPOSITORY: nikitalita/godot
GODOT_MAIN_SYNC_REF: gdre-wb-f964fa714f5
SCONSFLAGS: verbose=yes warnings=all werror=no module_text_server_fb_enabled=yes minizip=yes deprecated=yes angle=yes accesskit=no
```

Sources: [.github/workflows/all_builds.yml:27-32]()

## Module Build System

The GDRE module uses SCons as its primary build system. The `SCsub` file orchestrates the compilation of C++ sources, generation of icons, and integration of external libraries.

### SCons Configuration and Forced Dependency Injection

A critical part of the configuration is `monkey_patch_sort_module_list` in `config.py`. This function injects required engine modules (like `etcpak` and `astcenc`) into the build even if they are normally disabled for non-editor builds, ensuring texture decompression functionality is always available [config.py:33-50]().

```python
def monkey_patch_sort_module_list():
    import methods
    old_sort_module_list = methods.sort_module_list
    def sort_module_list(env):
        if not "etcpak" in env.module_list:
            env.module_list["etcpak"] = "modules/etcpak"
        # ... other modules ...
        return old_sort_module_list(env)
    methods.sort_module_list = sort_module_list
```

Sources: [config.py:33-51](), [config.py:53-72]()

### Icon and Version Generation

The build system includes custom builders for generating internal headers:
*   **Icon Builder**: `MakeGDREIconsBuilder` processes SVG files in `icons/` into `gui/gdre_icons.gen.h` [SCsub:123-129]().
*   **Version Header**: `write_version_header` generates `utility/gdre_version.gen.h` to embed Git metadata into the binary [SCsub:131]().

Sources: [SCsub:123-131](), [build/versioning.py:1-20]()

## External Dependencies

GDRE integrates two major external subsystems that use non-SCons build tools: Rust (via Cargo) and C# (via .NET NativeAOT).

### Rust Integration (VTracer)

The `build_vtracer` function in `build/vtracer.py` invokes `cargo build` to compile the `vtracer` library for the target architecture [build/vtracer.py:116-165](). It maps SCons platform/arch strings to Cargo triplets (e.g., `x86_64-pc-windows-msvc`) [build/vtracer.py:32-49]().

```mermaid
graph LR
    subgraph "vtracer Build Flow"
        V_SC["SCsub: build_vtracer"]
        V_PY["vtracer.py: cargo_builder"]
        CARGO["cargo build --lib --target"]
        V_LIB["libvtracer.a / vtracer.lib"]
    end
    V_SC --> V_PY
    V_PY --> CARGO
    CARGO --> V_LIB
    V_LIB --> V_SC
```

Sources: [SCsub:166](), [build/vtracer.py:116-165](), [build/vtracer.py:32-49]()

### C# Integration (GodotMonoDecomp)

The C# decompiler is built as a NativeAOT library. The `godot_mono_builder` in `build/mono_decomp.py` runs `dotnet publish` with the `AOT` profile [build/mono_decomp.py:142-182](). This produces a native library that can be linked directly into the GDRE C++ binary.

*   **Platform Support**: Static linking is used where possible, but Android and macOS default to shared libraries if static is unsupported [config.py:60-63]().
*   **Triplets**: It uses .NET triplets like `win-x64` or `osx-arm64` [build/mono_decomp.py:54-72]().

Sources: [build/mono_decomp.py:118-139](), [build/mono_decomp.py:142-182](), [config.py:60-63]()

## Standalone Application Export

The standalone application is generated using Godot's internal export system, controlled by `standalone/export_presets.cfg` and the `export.ps1` script.

### Export Preset Configuration

| Preset | Platform | Path | Template |
|--------|----------|------|----------|
| 0 | Windows | `.export/GDRE_tools.exe` | `godot.windows.template_release.x86_64.exe` |
| 1 | Linux | `.export/gdre_tools.x86_64` | `godot.linuxbsd.template_release.x86_64` |
| 2 | macOS | `.export/gdre_tools.universal.zip` | `macos.zip` |

Sources: [standalone/export_presets.cfg:1-132]()

### Export Automation (`export.ps1`)

The `export.ps1` script automates the generation of standalone binaries by:
1.  Calculating the version string using `Get-VersionInfo` (Git tags) [.scripts/export.ps1:46-143]().
2.  Locating the Godot editor settings to find export templates [.scripts/export.ps1:33-44]().
3.  Invoking the Godot binary with `--export-release` for the specified preset [.scripts/export.ps1:1-40]().

Sources: [.scripts/export.ps1:1-165]()

## Sync and Maintenance Scripts

*   **`rebase_godot.sh`**: A maintenance script that synchronizes the GDRE custom Godot fork (`nikitalita/godot`) with upstream `godotengine/godot` master, merging required patches and updating the `GODOT_MAIN_SYNC_REF` across the repository [.scripts/rebase_godot.sh:1-70]().
*   **`check_api_sync.yml`**: A daily GitHub Action that attempts to build the module against the latest Godot master to detect breaking API changes [.github/workflows/check_api_sync.yml:1-19]().

Sources: [.scripts/rebase_godot.sh:1-70](), [.github/workflows/check_api_sync.yml:1-19]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/all_builds.yml](.github/workflows/all_builds.yml)
- [.scripts/export.ps1](.scripts/export.ps1)
- [.scripts/make_macos_template.sh](.scripts/make_macos_template.sh)
- [.scripts/rebase_godot.sh](.scripts/rebase_godot.sh)
- [README.md](README.md)
- [gui/texture_previewer.h](gui/texture_previewer.h)
- [standalone/export_presets.cfg](standalone/export_presets.cfg)
- [standalone/gdre_code_highlighter.tres](standalone/gdre_code_highlighter.tres)
- [standalone/gdre_comp_decomp.gd](standalone/gdre_comp_decomp.gd)
- [standalone/gdre_compile.gd](standalone/gdre_compile.gd)
- [standalone/gdre_csharp_highlighter.tres](standalone/gdre_csharp_highlighter.tres)
- [standalone/gdre_decompile.gd](standalone/gdre_decompile.gd)
- [standalone/gdre_decompile.gd.uid](standalone/gdre_decompile.gd.uid)
- [standalone/gdre_gdresource_highlighter.tres](standalone/gdre_gdresource_highlighter.tres)
- [standalone/gdre_gdshader_highlighter.tres](standalone/gdre_gdshader_highlighter.tres)
- [standalone/gdre_icons/gdre_GuiTabMenuHl.svg](standalone/gdre_icons/gdre_GuiTabMenuHl.svg)
- [standalone/gdre_resource_preview.gd](standalone/gdre_resource_preview.gd)
- [standalone/gdre_resource_preview.gd.uid](standalone/gdre_resource_preview.gd.uid)
- [standalone/gdre_resource_preview.tscn](standalone/gdre_resource_preview.tscn)
- [standalone/gdre_text_editor.gd](standalone/gdre_text_editor.gd)
- [standalone/gdre_theme.tres](standalone/gdre_theme.tres)
- [standalone/project.godot](standalone/project.godot)

</details>



This document covers the project configuration system for the GDRE standalone application, specifically the `project.godot` file, export presets, and automation scripts that define how the application is initialized, built, and distributed.

## Project Configuration (project.godot)

The GDRE standalone application is configured through a standard Godot project configuration file that defines application metadata, display settings, and rendering parameters.

### Configuration Overview

```mermaid
graph TD
    ProjFile["project.godot"] --> AppSection["[application] section"]
    ProjFile --> DisplaySection["[display] section"] 
    ProjFile --> RenderSection["[rendering] section"]
    ProjFile --> InputSection["[input] section"]
    
    AppSection --> MainLoop["run/main_loop_type"]
    AppSection --> MainScene["run/main_scene"]
    AppSection --> Features["config/features"]
    
    DisplaySection --> WindowEmbed["window/subwindows/embed_subwindows"]
    DisplaySection --> WindowSize["window/size/width/height"]
    
    InputSection --> UI_Find["ui_find"]
    InputSection --> UI_Replace["ui_replace"]
    
    RenderSection --> VramCompression["textures/vram_compression"]
    RenderSection --> ClearColor["environment/default_clear_color"]
    
    MainLoop --> GDRESceneTree["GDRESceneTree"]
    MainScene --> GDREMainTscn["gdre_main.tscn"]
```

Sources: [standalone/project.godot:1-64]()

### Application and Display Settings
The application section defines the core entry point and custom scene tree logic.

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `run/main_scene` | `"res://gdre_main.tscn"` | Primary UI entry point [standalone/project.godot:18-18](). |
| `run/main_loop_type` | `"GDRESceneTree"` | Custom scene tree implementation for GDRE [standalone/project.godot:19-19](). |
| `window/subwindows/embed_subwindows` | `false` | Ensures dialogs (Recovery, PCK Explorer) open as separate OS windows [standalone/project.godot:25-25](). |
| `window/size/width` | `1200` | Default application width [standalone/project.godot:26-26](). |

### Input Mapping
The project defines custom input actions for the integrated code viewer and search functionality. This includes `ui_find`, `ui_replace`, `ui_find_next`, and `ui_find_previous`, mapping standard shortcuts (Ctrl+F, Ctrl+R, etc.) to the `GDRETextEditor` logic [standalone/project.godot:33-57]().

## Export Configuration (export_presets.cfg)

The `export_presets.cfg` file defines how the standalone application is packaged for different platforms. It references custom build templates generated by the SCons build system.

### Platform-Specific Presets

| Preset Name | Platform | Key Configuration Details |
|-------------|----------|---------------------------|
| **Windows Desktop** | Windows | Uses `godot.windows.template_release.x86_64.exe`. Enables S3TC/BPTC textures. Sets file/product versions to `2.1.0.0` [standalone/export_presets.cfg:1-73](). |
| **Linux/X11** | Linux | Uses `godot.linuxbsd.template_release.x86_64`. Configures SSH remote deploy scripts for testing [standalone/export_presets.cfg:74-121](). |
| **macOS** | macOS | Architecture set to `universal`. Bundle ID `com.bruvzg.gdretools`. Category `Developer-tools` [standalone/export_presets.cfg:122-205](). |

## Automation and Deployment Scripts

GDRE uses a series of scripts to automate versioning, universal binary creation, and the export process.

### Export Automation (export.ps1)
The `export.ps1` PowerShell script handles the end-to-end export process, including version string generation from Git.

- **Version Detection**: The `Get-VersionInfo` function calls `git describe --tags --abbrev=6` to generate a SemVer-compliant version string [ .scripts/export.ps1:46-143]().
- **Build Numbering**: `Get-BuildNum` extracts the commit count to use in application metadata [ .scripts/export.ps1:152-165]().
- **Path Resolution**: `Get-GodotUserDataDir` locates the editor settings to find the Godot executable for exporting [ .scripts/export.ps1:9-31]().

### macOS Universal Binary Creation (make_macos_template.sh)
For macOS, GDRE requires a universal binary (supporting both Intel and Apple Silicon). The script `make_macos_template.sh` automates this by:
1. Taking `x86_64` and `arm64` binaries.
2. Using `lipo` to create a single fat binary.
3. Packaging the binary into the expected Godot `.zip` template structure for the export preset to use [ .scripts/make_macos_template.sh:1-20]().

### Sync and Rebase (rebase_godot.sh)
To maintain the custom Godot fork required for GDRE, `rebase_godot.sh` automates the merging of specific feature branches (e.g., `fix-pack-error`, `gltf-fix-skeleton-bone`) into a new working branch named with the current short hash (e.g., `gdre-wb-f964fa7`) [ .scripts/rebase_godot.sh:1-54](). It then updates the `GODOT_MAIN_SYNC_REF` in `.github/workflows/all_builds.yml` and `SCsub` [ .scripts/rebase_godot.sh:66-70]().

## Resource Preview Configuration

The standalone application includes a specialized resource preview system (`GDREResourcePreview`) that leverages the project's theme and compatibility loaders.

### Preview System Data Flow

```mermaid
graph TD
    UI["GDREFileTree Selection"] --> Loader["ResourceCompatLoader::real_load"]
    Loader --> Preview["GDREResourcePreview::load_resource"]
    
    Preview --> IsScene{"is_scene?"}
    IsScene -- Yes --> ScenePrev["ScenePreviewer3D"]
    
    Preview --> IsMesh{"is_mesh?"}
    IsMesh -- Yes --> MeshPrev["MeshPreviewer"]
    
    Preview --> IsTexture{"is_texture?"}
    IsTexture -- Yes --> TexPrev["TextureView"]
    
    Preview --> IsText{"is_text?"}
    IsText -- Yes --> CodePrev["GDRETextEditor"]
```

Sources: [standalone/gdre_resource_preview.gd:91-215](), [standalone/gdre_resource_preview.tscn:13-162]()

The `GDRETextEditor` uses specialized highlighters defined in the project, such as `gdre_code_highlighter.tres` for GDScript and `gdre_csharp_highlighter.tres` for C# [standalone/gdre_text_editor.gd:69-116]().

Sources:
- [standalone/project.godot:1-64]()
- [standalone/export_presets.cfg:1-205]()
- [.scripts/export.ps1:9-165]()
- [.scripts/rebase_godot.sh:1-70]()
- [standalone/gdre_resource_preview.gd:1-215]()
- [standalone/gdre_text_editor.gd:69-116]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/texture_layered_previewer.cpp](gui/texture_layered_previewer.cpp)
- [tests/gdre_test_include.h](tests/gdre_test_include.h)
- [tests/test_bytecode.cpp](tests/test_bytecode.cpp)
- [tests/test_common.cpp](tests/test_common.cpp)
- [tests/test_common.h](tests/test_common.h)
- [tests/test_engine_asserts.cpp](tests/test_engine_asserts.cpp)
- [tests/test_files/4.7/resource_with_deps.res](tests/test_files/4.7/resource_with_deps.res)
- [tests/test_files/4.7/resource_with_deps.tres](tests/test_files/4.7/resource_with_deps.tres)
- [tests/test_files/4.7/simple_resource.res](tests/test_files/4.7/simple_resource.res)
- [tests/test_files/4.7/simple_resource.tres](tests/test_files/4.7/simple_resource.tres)
- [tests/test_gdre_project_loading.cpp](tests/test_gdre_project_loading.cpp)
- [tests/test_glob.cpp](tests/test_glob.cpp)
- [tests/test_imagesaver.cpp](tests/test_imagesaver.cpp)
- [tests/test_project_export.cpp](tests/test_project_export.cpp)
- [tests/test_resource_export.cpp](tests/test_resource_export.cpp)
- [tests/test_resource_loading.cpp](tests/test_resource_loading.cpp)
- [utility/app_version_getter.cpp](utility/app_version_getter.cpp)
- [utility/app_version_getter.h](utility/app_version_getter.h)

</details>



The GDRE testing infrastructure provides a comprehensive suite for verifying the accuracy of reverse engineering operations, including project recovery, bytecode decompilation, and cross-version resource loading. It leverages the Godot Engine's internal testing framework (doctest) and extends it with custom listeners and fixtures tailored for forensic analysis of Godot projects.

## Test Suite Structure

The test suite is organized into functional areas, each targeting a specific subsystem of the toolkit.

| Test File | Target Subsystem | Key Verifications |
| :--- | :--- | :--- |
| `test_bytecode.cpp` | GDScript Decompiler | Bytecode-to-source accuracy, opcode parity across versions. |
| `test_project_export.cpp` | Project Recovery | PCK extraction, import/export reports, project consistency. |
| `test_resource_loading.cpp`| Compatibility Loader | Cross-version resource loading, fake vs. real loading modes. |
| `test_resource_export.cpp` | Asset Exporters | Binary-to-source conversion (textures, audio, fonts). |
| `test_common.cpp` | Infrastructure | Path resolution, temporary directory management, test listeners. |
| `test_gdre_project_loading.cpp`| PCK/Config | PCK packing/unpacking, `project.godot` vs `project.binary` parsing. |

**Sources:** `tests/test_bytecode.cpp` [1-27](), `tests/test_project_export.cpp` [1-20](), `tests/test_common.cpp` [1-10]()

## Infrastructure and Data Flow

The testing environment is managed by `GDRETestListener`, which handles the lifecycle of engine singletons (like `AudioServer` and `XRServer`) required for specific tests.

### Test Lifecycle Diagram
This diagram illustrates how the `GDRETestListener` prepares the environment for complex tests like project recovery.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Test Case"]
        B["Initialize Compatibility Loader"]
        C["Setup Dummy Audio/XR"]
        D["Execute Test Logic"]
        E["Cleanup Singletons"]
    end

    subgraph "Code Entity Space"
        A --> |"test_case_start()"| B
        B --> |"ResourceCompatLoader::_init()"| C
        C --> |"AudioDriverManager::initialize()"| D
        D --> |"TEST_CASE macro"| E
        E --> |"test_case_end()"| F["ResourceCompatLoader::_deinit()"]
    end
```
**Sources:** `tests/test_common.cpp` [100-157]()

### Path Management
The infrastructure uses a set of helper functions to locate test assets and manage temporary output:
*   `get_gdsdecomp_path()`: Returns the module root path [tests/test_common.cpp:11-14]().
*   `get_test_resources_path()`: Points to `tests/test_files` containing versioned Godot resources [tests/test_common.cpp:20-22]().
*   `get_tmp_path()`: Points to `.tmp` for transient test outputs [tests/test_common.cpp:16-18]().

## Test Patterns and Implementation

### Project Recovery Testing
`test_project_export.cpp` implements an end-to-end recovery test. It iterates through versioned test projects, extracts them, runs the `ImportExporter`, and compares the result against a "gold" original project.

1.  **Extraction**: Uses `PckDumper` to extract the PCK/APK [tests/test_project_export.cpp:75-79]().
2.  **Export**: Invokes `ImportExporter::export_imports()` to convert assets [tests/test_project_export.cpp:80-82]().
3.  **Verification**: Calls `ImportExporter::test_exported_project()` to compare the recovered files with the original source [tests/test_project_export.cpp:109-110]().

**Sources:** `tests/test_project_export.cpp` [42-115]()

### Bytecode and Script Testing
The bytecode test suite ensures that decompiled code remains functionally identical to the original source.

```mermaid
graph LR
    subgraph "Bytecode Validation Flow"
        BC["Bytecode Buffer"] --> DT["test_bytecode()"]
        DT --> |"Check Opcode Parity"| PASS["BYTECODE_TEST_PASS"]
        DT --> DC["decompile_buffer()"]
        DC --> ST["strip_script_text()"]
        ST --> COMP["Text Equality Check"]
    end
```
*   **Revision Mapping**: Tests are mapped to specific Git commit revisions to verify decompiler accuracy for historical Godot versions [tests/test_bytecode.cpp:33-82]().
*   **Script Stripping**: `strip_script_text()` removes comments and standardizes quotes to allow for semantic comparison of decompiled source vs. original source [tests/test_bytecode.cpp:178-180]().

**Sources:** `tests/test_bytecode.cpp` [190-218](), `tests/test_common.cpp` [189-229]()

### Resource Compatibility Testing
`test_resource_loading.cpp` verifies the `ResourceCompatLoader` across different loading modes:
*   **REAL_LOAD**: Standard loading into memory [tests/test_resource_loading.cpp:136-138]().
*   **FAKE_LOAD**: Loading without initializing the actual resource class (used for data extraction) [tests/test_resource_loading.cpp:141-143]().
*   **NON_GLOBAL_LOAD**: Loading without registering the resource in the global cache [tests/test_resource_loading.cpp:146-148]().

**Sources:** `tests/test_resource_loading.cpp` [122-149]()

## Running Tests

Tests are executed using the Godot binary with the `--test` flag. Specific cases can be targeted using the `--test-case` filter.

### CLI Examples
*   **Run all GDRE tests**:
    `godot --test [GDSDecomp]`
*   **Run project recovery tests specifically**:
    `godot --test "[GDSDecomp][ProjectRecovery]"`
*   **Run bytecode tests for a specific version**:
    `godot --test "[GDSDecomp][Bytecode]"`

### Test Macros
GDRE uses standard Godot test macros defined in `tests/test_macros.h`:
*   `TEST_CASE`: Defines a test suite and name [tests/test_project_export.cpp:118]().
*   `SUBCASE`: Defines a specific variation within a test case (e.g., testing different Godot versions) [tests/test_project_export.cpp:127]().
*   `CHECK`/`REQUIRE`: Standard assertions for non-fatal and fatal failures respectively [tests/test_project_export.cpp:54, 62]().

**Sources:** `tests/test_project_export.cpp` [118-132](), `tests/test_common.h` [1-3]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecode/bytecode_base.cpp](bytecode/bytecode_base.cpp)
- [bytecode/bytecode_base.h](bytecode/bytecode_base.h)
- [bytecode/bytecode_tester.cpp](bytecode/bytecode_tester.cpp)
- [bytecode/bytecode_tester.h](bytecode/bytecode_tester.h)
- [compat/file_access_encrypted_v3.cpp](compat/file_access_encrypted_v3.cpp)
- [compat/file_access_encrypted_v3.h](compat/file_access_encrypted_v3.h)
- [compat/resource_compat_binary.cpp](compat/resource_compat_binary.cpp)
- [compat/resource_compat_binary.h](compat/resource_compat_binary.h)
- [compat/resource_compat_text.cpp](compat/resource_compat_text.cpp)
- [compat/resource_compat_text.h](compat/resource_compat_text.h)
- [compat/resource_loader_compat.cpp](compat/resource_loader_compat.cpp)
- [compat/resource_loader_compat.h](compat/resource_loader_compat.h)
- [compat/texture_loader_compat.cpp](compat/texture_loader_compat.cpp)
- [compat/texture_loader_compat.h](compat/texture_loader_compat.h)
- [crypto/crypto_core_gdre.cpp](crypto/crypto_core_gdre.cpp)
- [crypto/crypto_core_gdre.h](crypto/crypto_core_gdre.h)
- [crypto/crypto_core_gdre_contexts.cpp](crypto/crypto_core_gdre_contexts.cpp)
- [crypto/crypto_core_gdre_contexts.h](crypto/crypto_core_gdre_contexts.h)
- [crypto/custom_decryptor.cpp](crypto/custom_decryptor.cpp)
- [crypto/custom_decryptor.h](crypto/custom_decryptor.h)
- [crypto/file_access_encrypted_custom.cpp](crypto/file_access_encrypted_custom.cpp)
- [crypto/file_access_encrypted_custom.h](crypto/file_access_encrypted_custom.h)
- [exporters/gdextension_exporter.cpp](exporters/gdextension_exporter.cpp)
- [exporters/obj_exporter.cpp](exporters/obj_exporter.cpp)
- [exporters/obj_exporter.h](exporters/obj_exporter.h)
- [exporters/scene_exporter.cpp](exporters/scene_exporter.cpp)
- [exporters/scene_exporter.h](exporters/scene_exporter.h)
- [exporters/texture_exporter.cpp](exporters/texture_exporter.cpp)
- [exporters/texture_exporter.h](exporters/texture_exporter.h)
- [plugin_manager/asset_library_source.cpp](plugin_manager/asset_library_source.cpp)
- [plugin_manager/asset_library_source.h](plugin_manager/asset_library_source.h)
- [plugin_manager/github_source.cpp](plugin_manager/github_source.cpp)
- [plugin_manager/github_source.h](plugin_manager/github_source.h)
- [plugin_manager/gitlab_source.cpp](plugin_manager/gitlab_source.cpp)
- [plugin_manager/gitlab_source.h](plugin_manager/gitlab_source.h)
- [plugin_manager/plugin_info.cpp](plugin_manager/plugin_info.cpp)
- [plugin_manager/plugin_info.h](plugin_manager/plugin_info.h)
- [plugin_manager/plugin_manager.cpp](plugin_manager/plugin_manager.cpp)
- [plugin_manager/plugin_manager.h](plugin_manager/plugin_manager.h)
- [plugin_manager/plugin_source.cpp](plugin_manager/plugin_source.cpp)
- [plugin_manager/plugin_source.h](plugin_manager/plugin_source.h)
- [prepop_cache.py](prepop_cache.py)
- [register_types.cpp](register_types.cpp)
- [standalone/gdre_main.gd](standalone/gdre_main.gd)
- [standalone/gdre_static_plugin_cache.json](standalone/gdre_static_plugin_cache.json)
- [utility/common.cpp](utility/common.cpp)
- [utility/common.h](utility/common.h)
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
- [utility/shader_material_converter.cpp](utility/shader_material_converter.cpp)
- [utility/shader_material_converter.h](utility/shader_material_converter.h)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the GDRE toolkit. It is intended to help onboarding engineers navigate the architectural layers that bridge standard Godot Engine concepts with reverse-engineering requirements.

## Core Concepts

### PCK (Packed Data)
The primary archive format used by the Godot Engine to store project assets. GDRE interacts with these via specialized dumper and creator classes.
*   **PckDumper**: Responsible for extracting files from a `.pck` or embedded executable. [register_types.cpp:91]()
*   **PckCreator**: Handles the creation of new PCK files, including support for encryption and watermarking. [standalone/gdre_main.gd:96-106]()

### Import Info (IInfo)
A metadata structure that tracks how a resource was originally imported into the Godot project. This is crucial for reversing the import process (e.g., converting a `.stex` back to a `.png`).
*   **ImportInfo**: The base class for import metadata. [utility/import_info.h:20]()
*   **IInfoType**: An enum defining the metadata version: `MODERN` (Godot 3.x/4.x `.import` files), `V2` (Godot 2.x `tex` metadata), or `DUMMY` (for non-imported assets). [utility/import_info.cpp:213-228]()

### Resource Compatibility (ResourceCompat)
A system designed to load Godot resources across different engine versions, even when the underlying `Variant` or class structures have changed.
*   **ResourceCompatLoader**: A wrapper around the standard loader that handles version detection and compatibility patching. [compat/resource_loader_compat.cpp:15]()
*   **FakeLoad**: A process where a resource is loaded into a `MissingResource` placeholder to extract metadata without requiring the original script or class definitions to be present. [utility/import_exporter.cpp:83]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Bytecode Revision** | A specific iteration of the GDScript bytecode format, often tied to a specific engine commit. | [utility/gdre_settings.h:35]() |
| **Remap** | A Godot mechanism where a source path (e.g., `res://icon.png`) is redirected to an imported binary (e.g., `res://.import/icon.png-xyz.stex`). | [utility/import_exporter.cpp:114-120]() |
| **Standalone Mode** | Running GDRE as a separate application rather than as a Godot Editor plugin. | [standalone/gdre_main.gd:1]() |
| **VRAM Compression** | Textures compressed for GPU memory (e.g., S3TC, ETC2). GDRE must decompress these during export. | [exporters/texture_exporter.cpp:1]() |

## System Architecture Diagrams

### From Natural Language to Code: The Export Pipeline
This diagram maps the conceptual process of "Recovering a Project" to the specific classes and methods that handle the data flow.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["'Recover Project'"]
        B["'Decompress Texture'"]
        C["'Reconstruct Scene'"]
    end

    subgraph "Code Entity Space"
        A1["ImportExporter::export_imports()"]
        A2["GDRESettings::load_project()"]
        B1["TextureExporter::export_texture()"]
        B2["ResourceConverterTexture2D"]
        C1["SceneExporter::export_scene()"]
        C2["GLTFDocument"]
    end

    A --> A2
    A2 --> A1
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
```
**Sources:** [utility/import_exporter.cpp:155-165](), [utility/gdre_settings.cpp:190](), [exporters/scene_exporter.cpp:1-15](), [register_types.cpp:137-157]()

### Resource Loading Flow
The following diagram illustrates how `ResourceCompatLoader` intercepts standard Godot loading calls to provide cross-version support.

```mermaid
sequenceDiagram
    participant U as User/CLI
    participant RCL as ResourceCompatLoader
    participant RB as ResourceLoaderCompatBinary
    participant RT as ResourceLoaderCompatText
    participant GS as GDRESettings

    U->>RCL: custom_load(path)
    RCL->>GS: get_ver_major()
    GS-->>RCL: returns 2, 3, or 4
    alt is Binary (.res, .scn)
        RCL->>RB: parse_variant()
        RB-->>RCL: Compatible Variant
    else is Text (.tres, .tscn)
        RCL->>RT: _parse_sub_resource()
        RT-->>RCL: Compatible Object
    end
    RCL-->>U: Ref<Resource>
```
**Sources:** [compat/resource_loader_compat.cpp:1-20](), [compat/resource_compat_binary.cpp:188-200](), [compat/resource_compat_text.cpp:132-151]()

## Abbreviations

*   **FAE**: `FileAccessEncrypted` - The Godot class for handling encrypted file streams. [bytecode/bytecode_base.cpp:98]()
*   **GDE**: `GDScript Encrypted` - A file extension for encrypted GDScript bytecode. [bytecode/bytecode_base.cpp:112]()
*   **OBDB**: `Old Binary Data Base` - A legacy format for resources used in very early Godot versions. [register_types.cpp:113]()
*   **STEX/CTEX**: `StreamTexture` / `CompressedTexture` - Godot 3.x and 4.x imported texture formats, respectively. [utility/gdre_settings.cpp:96-106]()

## Implementation Details

### The Singleton: `GDRESettings`
The `GDRESettings` class acts as the central hub for the application's state, including the currently loaded project's version, encryption keys, and path mappings.
*   **Version Detection**: It uses heuristics (like checking for `.stex` vs `.ctex`) to determine the engine version of a loaded PCK. [utility/gdre_settings.cpp:94-122]()
*   **Path Sanitization**: It handles stripping PII (Personally Identifiable Information) from log paths. [utility/gdre_settings.h:152]()

### The Registry: `register_types.cpp`
This file serves as the initialization point for the C++ module, registering all exporters, loaders, and converters into Godot's `ClassDB`.
*   **Exporters**: Includes `SceneExporter`, `TextureExporter`, and `GDScriptExporter`. [register_types.cpp:146-155]()
*   **Compatibility Loaders**: Includes `ResourceFormatLoaderCompatBinary` and `ResourceFormatLoaderCompatText`. [register_types.cpp:111-112]()

**Sources:** [utility/gdre_settings.cpp:1-200](), [utility/gdre_settings.h:20-100](), [register_types.cpp:1-165]()