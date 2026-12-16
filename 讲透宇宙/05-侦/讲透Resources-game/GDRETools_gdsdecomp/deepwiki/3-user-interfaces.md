<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 3 User Interfaces · fetched 2026-11-16 -->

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

