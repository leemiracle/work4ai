<!-- source: DeepWiki mcp.deepwiki.com · repo kweatherman/IDA_ClassInformer_PlugIn · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDA_ClassInformer_PlugIn.vcxproj](IDA_ClassInformer_PlugIn.vcxproj)
- [IDA_ClassInformer_PlugIn.vcxproj.filters](IDA_ClassInformer_PlugIn.vcxproj.filters)

</details>



This document provides technical information for developers who want to build, modify, or extend the IDA ClassInformer Plugin. It covers the Visual Studio project structure, dependencies, build configurations, and development workflow.

For information about the plugin's core functionality, see [Core Architecture](#3). For user installation instructions, see [Installation and Setup](#2.1). For details about the Special Edition enhanced features, see [Special Edition Features](#5.3).

## Build System Overview

The IDA ClassInformer Plugin uses a Visual Studio-based build system with MSBuild and Qt integration. The project is configured as a dynamic link library (DLL) that integrates with IDA Pro's plugin system.

```mermaid
flowchart TD
    subgraph "Visual Studio Project"
        VCXPROJ["IDA_ClassInformer_PlugIn.vcxproj"]
        FILTERS["IDA_ClassInformer_PlugIn.vcxproj.filters"] 
        SLN["Solution File"]
    end
    
    subgraph "Build Tools"
        MSBUILD["MSBuild"]
        QTMOC["Qt MOC"]
        QTUIC["Qt UIC"] 
        QTRCC["Qt RCC"]
    end
    
    subgraph "Dependencies"
        IDASDK["IDA SDK"]
        QT515["Qt 5.15.2"]
        IDASUPPORT["IDA Support Libraries"]
        LIBXMP["libxmp Music Library"]
    end
    
    subgraph "Build Outputs"
        DLL["IDA_ClassInformer.dll"]
        IDAPLUGINS["IDA Plugins Directory"]
    end
    
    VCXPROJ --> MSBUILD
    FILTERS --> MSBUILD
    QTMOC --> MSBUILD
    QTUIC --> MSBUILD  
    QTRCC --> MSBUILD
    
    IDASDK --> MSBUILD
    QT515 --> MSBUILD
    IDASUPPORT --> MSBUILD
    LIBXMP --> MSBUILD
    
    MSBUILD --> DLL
    DLL --> IDAPLUGINS
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:1-559](), [IDA_ClassInformer_PlugIn.vcxproj.filters:1-119]()

## Build Configurations

The project defines three build configurations, each targeting x64 architecture with Visual Studio 2022 toolset (v143):

| Configuration | Purpose | Key Features |
|--------------|---------|--------------|
| **Debug** | Development builds | Debug symbols, disabled optimizations, MultiThreadedDebugDLL runtime |
| **Release** | Production builds | Full optimization, link-time code generation, optimized for speed |
| **SPECIAL_EDITION** | Enhanced builds | Same as Release plus `SPECIAL_EDITION` preprocessor define and libxmp integration |

### Configuration Differences

```mermaid
flowchart LR
    subgraph "Debug Configuration"
        DEBUG_OPT["Optimization: Disabled"]
        DEBUG_RT["Runtime: MultiThreadedDebugDLL"]
        DEBUG_DEF["Defines: _DEBUG"]
    end
    
    subgraph "Release Configuration" 
        REL_OPT["Optimization: Full"]
        REL_RT["Runtime: MultiThreaded"]
        REL_DEF["Defines: NDEBUG"]
        REL_LTO["Link Time Optimization"]
    end
    
    subgraph "Special Edition Configuration"
        SE_OPT["Optimization: Full"]
        SE_RT["Runtime: MultiThreaded"] 
        SE_DEF["Defines: NDEBUG + SPECIAL_EDITION"]
        SE_LTO["Link Time Optimization"]
        SE_LIBXMP["libxmp Integration"]
    end
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:25-43](), [IDA_ClassInformer_PlugIn.vcxproj:159-407]()

## Dependencies and Environment Setup

### Required Environment Variables

The build system expects these environment variables to be configured:

| Variable | Purpose | Example |
|----------|---------|---------|
| `_IDADIR` | IDA Pro installation directory | `C:\Program Files\IDA Pro 7.7` |
| `IDASUPPORT` | IDA support libraries base path | `C:\Dev\IDA_Support` |

### Core Dependencies

```mermaid
graph TD
    subgraph "IDA SDK Dependencies"
        IDASDK_INC["$(_IDADIR)\idasdk\include"]
        IDASDK_LIB64["$(_IDADIR)\idasdk\lib\x64_win_vc_64"] 
        IDASDK_QTLIB["$(_IDADIR)\idasdk\lib\x64_win_qt"]
        IDA_LIB["ida.lib"]
    end
    
    subgraph "Qt 5.15.2 Dependencies"
        QT5CORE["Qt5Core.lib"]
        QT5GUI["Qt5Gui.lib"]
        QT5WIDGETS["Qt5Widgets.lib"]
        QTMODS["Qt Modules: core;gui;widgets"]
    end
    
    subgraph "Support Libraries"
        UTILITY["$(IDASUPPORT)\Utility"]
        WAITEX["$(IDASUPPORT)\IDA_WaitEx"]
        OGGPLAYER["$(IDASUPPORT)\IDA_OggPlayer"] 
        SEGSELECT["$(IDASUPPORT)\IDA_SegmentSelect"]
    end
    
    subgraph "Special Edition Only"
        LIBXMP_INC["LocalData\libxmp-master\include"]
        LIBXMP_LIB["LocalData\libxmp-master\LIB"]
    end
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:169](), [IDA_ClassInformer_PlugIn.vcxproj:187](), [IDA_ClassInformer_PlugIn.vcxproj:249](), [IDA_ClassInformer_PlugIn.vcxproj:334]()

### Preprocessor Definitions

All configurations use these common defines:

- `__EA64__`, `__X64__` - 64-bit architecture flags
- `_WINDOWS`, `_USRDLL` - Windows DLL flags  
- `__NT__`, `__IDP__`, `__VC__` - IDA Pro integration flags
- `QT_NO_DEBUG`, `QT_NAMESPACE=QT` - Qt configuration
- `_CRT_SECURE_NO_WARNINGS` - Disable CRT warnings
- `MATERIAL_DESIGN_STYLE` - Enable Material Design UI styling
- `LIBXMP_STATIC` - Static linking for libxmp

The Special Edition adds: `SPECIAL_EDITION`

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:170](), [IDA_ClassInformer_PlugIn.vcxproj:250](), [IDA_ClassInformer_PlugIn.vcxproj:335]()

## Project File Organization

The project uses Visual Studio filters to organize source files logically:

```mermaid
graph TD
    subgraph "Project Structure"
        ROOT["IDA_ClassInformer_PlugIn"]
        
        subgraph "Core Source Files"
            MAIN_CPP["Main.cpp"]
            RTTI_CPP["RTTI.cpp"] 
            VFTABLE_CPP["Vftable.cpp"]
            MAINDIALOG_CPP["MainDialog.cpp"]
        end
        
        subgraph "Headers"
            MAIN_H["Main.h"]
            RTTI_H["RTTI.h"]
            VFTABLE_H["Vftable.h"]
            MAINDIALOG_H["MainDialog.h"]
            STDAFX_H["StdAfx.h"]
        end
        
        subgraph "Qt Resources"
            DIALOG_UI["dialog.ui"]
            QRC["ClassInformerRes.qrc"]
        end
        
        subgraph "Support Filter"
            UTILITY_CPP["Utility.cpp"]
            UTILITY_H["Utility.h"] 
            UNDNAME_H["undname.h"]
            SEGSELECTH["SegSelect.h"]
            IDAOGG_H["IdaOgg.h"]
        end
        
        subgraph "Special Edition Filter"
            ANIMBANNER_H["AnimBannerWidget.h"]
            
            subgraph "xmplib Subfilter"
                XMP_H["xmp.h"]
            end
        end
    end
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj.filters:3-26](), [IDA_ClassInformer_PlugIn.vcxproj.filters:27-118]()

## Qt Integration and Resource Compilation

The project uses Qt's build tools for UI and resource compilation:

### Qt Build Tool Configuration

- **MOC (Meta-Object Compiler)**: Processes `MainDialog.h` and `AnimBannerWidget.h` for Qt's signal/slot mechanism
- **UIC (User Interface Compiler)**: Converts `dialog.ui` to `ui_dialog.h` header
- **RCC (Resource Compiler)**: Compiles `ClassInformerRes.qrc` into embedded resources

### Build Tool Pipeline

```mermaid
flowchart LR
    subgraph "Qt Source Files"
        DIALOG_UI["dialog.ui"]
        MAINDIALOG_H["MainDialog.h"]
        QRC_FILE["ClassInformerRes.qrc"]
    end
    
    subgraph "Qt Build Tools"
        UIC["Qt UIC"]
        MOC["Qt MOC"] 
        RCC["Qt RCC"]
    end
    
    subgraph "Generated Files"
        UI_DIALOG_H["ui_dialog.h"]
        MOC_MAINDIALOG["moc_MainDialog.cpp"]
        QRC_RESOURCES["qrc_ClassInformerRes.cpp"]
    end
    
    DIALOG_UI --> UIC
    MAINDIALOG_H --> MOC
    QRC_FILE --> RCC
    
    UIC --> UI_DIALOG_H
    MOC --> MOC_MAINDIALOG  
    RCC --> QRC_RESOURCES
```

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:510](), [IDA_ClassInformer_PlugIn.vcxproj:525](), [IDA_ClassInformer_PlugIn.vcxproj:528](), [IDA_ClassInformer_PlugIn.vcxproj:231-236]()

## Build Process and Deployment

### Automatic Plugin Deployment

All configurations include a post-build event that automatically copies the compiled DLL to IDA Pro's plugins directory:

```
copy "$(OutDir)$(TargetFileName)" "$(_IDADIR)\plugins"
```

### Build Output Locations

- **Intermediate files**: `$(SolutionDir)$(Platform)\$(Configuration)\build\`
- **Output DLL**: `IDA_ClassInformer.dll` 
- **Final deployment**: `$(_IDADIR)\plugins\IDA_ClassInformer.dll`

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:201](), [IDA_ClassInformer_PlugIn.vcxproj:286](), [IDA_ClassInformer_PlugIn.vcxproj:371](), [IDA_ClassInformer_PlugIn.vcxproj:144-157]()

## Development Workflow

### Setting Up the Development Environment

1. **Install Prerequisites**:
   - Visual Studio 2022 with C++ toolset
   - Qt 5.15.2 (specifically `5.15.2_msvc2019_64` installation)
   - IDA Pro with SDK

2. **Configure Environment Variables**:
   - Set `_IDADIR` to your IDA Pro installation path
   - Set `IDASUPPORT` to your IDA support libraries path

3. **Obtain Support Libraries**:
   - IDA_WaitEx library
   - IDA_OggPlayer library  
   - IDA_SegmentSelect library
   - Utility library

### Building the Plugin

1. Open `IDA_ClassInformer_PlugIn.vcxproj` in Visual Studio
2. Select desired configuration (Debug/Release/SPECIAL_EDITION)
3. Build the project - the DLL will automatically deploy to IDA Pro

### Debugging

For debugging, the Debug configuration provides:
- Full debug symbols
- Disabled optimizations
- Debug runtime libraries
- Enhanced error checking

**Sources:** [IDA_ClassInformer_PlugIn.vcxproj:159-237]()

---

