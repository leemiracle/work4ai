<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 1 Overview · fetched 2026-11-16 -->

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

