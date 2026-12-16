<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-bear · page 5 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.sh](build.sh)
- [build_qt4.sh](build_qt4.sh)
- [build_qt5.sh](build_qt5.sh)
- [build_qt6.sh](build_qt6.sh)
- [disasm/CMakeLists.txt](disasm/CMakeLists.txt)
- [pe-bear/CMakeLists.txt](pe-bear/CMakeLists.txt)
- [pe-bear/gui/GeneralPanel.h](pe-bear/gui/GeneralPanel.h)

</details>



This document provides a comprehensive overview of the PE-bear build system, which is based on CMake. It covers the build configuration, dependencies, and instructions for building the application across different platforms and with different Qt versions. For information about dependencies specifically, see [Dependencies](#5.1).

## 1. CMake Structure

PE-bear uses CMake as its build system. The project has a hierarchical CMake structure with a main CMakeLists.txt file at the root level and additional CMakeLists.txt files in subdirectories.

```mermaid
graph TD
    subgraph "Root CMake"
        RootCMake["CMakeLists.txt"]
    end
    
    subgraph "Component CMakes"
        PeBearCMake["pe-bear/CMakeLists.txt"]
        BearParserCMake["bearparser/parser/CMakeLists.txt"]
        SigFinderCMake["sig_finder/sig_finder/CMakeLists.txt"]
        DisasmCMake["disasm/CMakeLists.txt"]
        CapstoneCMake["capstone/CMakeLists.txt"]
    end
    
    RootCMake --> PeBearCMake
    RootCMake --> BearParserCMake
    RootCMake --> SigFinderCMake
    RootCMake --> DisasmCMake
    RootCMake --> CapstoneCMake
```

The root CMakeLists.txt sets up the project and defines paths to all dependencies, while each component's CMakeLists.txt handles the building of that specific component.

Sources: [CMakeLists.txt:1-96](), [pe-bear/CMakeLists.txt:1-360](), [disasm/CMakeLists.txt:1-79]()

## 2. Dependencies Management

PE-bear has several dependencies that are built as part of the project:

```mermaid
graph LR
    PEBear["PE-bear"] --> BearParser["bearparser"]
    PEBear --> SigFinder["sig_finder"]
    PEBear --> Disasm["libdisasm"]
    Disasm --> Capstone["capstone"]
    Disasm --> BearParser
    PEBear --> Qt["Qt Framework"]
```

The root CMakeLists.txt defines modules for each dependency:

```
set ( M_SIGFIND "sig_finder/sig_finder" )
set ( M_BEARPARSER "bearparser/parser" )
set ( M_DISASM "disasm" )
set ( M_CAPSTONE "capstone" )
```

Each dependency is added as a subdirectory and built before PE-bear. Dependencies between components are established with CMake's `add_dependencies` command:

```
add_dependencies(libdisasm bearparser capstone)
add_dependencies(PE-bear bearparser sig_finder libdisasm capstone)
```

Sources: [CMakeLists.txt:4-9](), [CMakeLists.txt:78-89](), [CMakeLists.txt:93-95]()

## 3. Qt Version Support

PE-bear supports multiple Qt versions (4, 5, and 6) through CMake options. The build system automatically selects the appropriate Qt commands based on the Qt version being used.

```mermaid
flowchart TD
    BuildProcess["Build Process"]
    
    BuildProcess --> CheckQtVersion{"Check Qt Version"}
    
    CheckQtVersion -->|"USE_QT4=ON"| Qt4["Use Qt4"]
    CheckQtVersion -->|"USE_QT5=ON"| Qt5["Use Qt5"]
    CheckQtVersion -->|"Both OFF"| Qt6["Use Qt6"]
    
    Qt4 --> Qt4Commands["qt4_add_resources\nqt4_wrap_cpp"]
    Qt5 --> Qt5Commands["qt5_add_resources\nqt5_wrap_cpp"]
    Qt6 --> Qt6Commands["qt_add_resources\nqt_wrap_cpp"]
    
    Qt4Commands --> LinkQt4["Link Qt4 Libraries"]
    Qt5Commands --> LinkQt5["Link Qt5 Libraries"]
    Qt6Commands --> LinkQt6["Link Qt6 Libraries"]
```

The CMake code for Qt version selection:

```cmake
if(USE_QT4)
    # Qt4 specific commands
elseif(USE_QT5)
    # Qt5 specific commands
else()
    # Qt6 specific commands
endif()
```

Sources: [CMakeLists.txt:10-12](), [pe-bear/CMakeLists.txt:21-34](), [pe-bear/CMakeLists.txt:268-279](), [pe-bear/CMakeLists.txt:325-329]()

## 4. Build Scripts

PE-bear provides shell scripts to simplify the build process for different Qt versions:

| Script | Purpose |
|--------|---------|
| build.sh | Entry point that calls build_qt6.sh |
| build_qt4.sh | Builds PE-bear with Qt4 |
| build_qt5.sh | Builds PE-bear with Qt5 |
| build_qt6.sh | Builds PE-bear with Qt6 |

Each script follows a similar pattern:
1. Check if the required Qt version is installed
2. Check if CMake is installed
3. Create a build directory
4. Run CMake with appropriate options
5. Build the project

Example from build_qt5.sh:
```bash
mkdir build_qt5
cd build_qt5
cmake -DUSE_QT5=ON -DCMAKE_INSTALL_PREFIX:PATH=$(pwd) ..
cmake --build . --target install
make
```

Sources: [build.sh:1-3](), [build_qt4.sh:1-40](), [build_qt5.sh:1-44](), [build_qt6.sh:1-43]()

## 5. Source File Organization

The PE-bear source files are organized into logical groups in the CMakeLists.txt file. This helps with project navigation and Visual Studio solution organization.

```mermaid
graph TD
    subgraph "Source Groups"
        Base["base/ - Core functionality"]
        GUI["gui/ - GUI components"]
        PEModels["gui/pe_models/ - PE data models"]
        Windows["gui/windows/ - Application windows"]
        GuiBase["gui_base/ - Base GUI classes"]
    end
    
    SourceFiles["Source Files"] --> Base
    SourceFiles --> GUI
    SourceFiles --> PEModels
    SourceFiles --> Windows
    SourceFiles --> GuiBase
```

The source file groups are defined using `SOURCE_GROUP` commands in the CMakeLists.txt file:

```cmake
SOURCE_GROUP("Source Files\\base" FILES ${pebear_base_srcs} )
SOURCE_GROUP("Source Files\\gui" FILES ${pebear_gui_srcs} )
SOURCE_GROUP("Source Files\\gui\\pe_models" FILES ${pebear_gui_pe_mod_srcs} )
SOURCE_GROUP("Source Files\\gui\\windows" FILES ${pebear_windows_srcs} )
SOURCE_GROUP("Source Files\\gui_base" FILES ${pebear_gui_base_srcs} )
```

Sources: [pe-bear/CMakeLists.txt:40-264](), [pe-bear/CMakeLists.txt:281-292]()

## 6. Platform-Specific Configuration

The build system includes platform-specific configurations for Windows and macOS:

### Windows
- Option to hide the console window (`SHOW_CONSOLE`)
- Sets appropriate linker flags for Windows subsystem

```cmake
IF (WIN32)
    IF(NOT SHOW_CONSOLE)
        #console hidden
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} /SUBSYSTEM:WINDOWS /ENTRY:mainCRTStartup")
    ENDIF()
ENDIF()
```

### macOS
- Creates a macOS bundle
- Sets macOS-specific properties

```cmake
IF(MACOSX)
    add_executable (${PROJECT_NAME} MACOSX_BUNDLE resources.rc ${pebear_hdrs} ${pebear_srcs} ${pebear_hdrs_moc} ${pebear_rcc_src} )

    set_target_properties(${PROJECT_NAME} PROPERTIES
        BUNDLE True
        MACOSX_BUNDLE_BUNDLE_NAME ${PROJECT_NAME}
        MACOSX_BUNDLE_BUNDLE_VERSION "0.1"
        MACOSX_BUNDLE_SHORT_VERSION_STRING "0.1"
    )
ELSE()
    add_executable (${PROJECT_NAME} resources.rc ${pebear_hdrs} ${pebear_srcs} ${pebear_hdrs_moc} ${pebear_rcc_src} )
ENDIF()
```

### Linux/Unix
- Adds desktop integration files
- Installs icons and metadata

Sources: [pe-bear/CMakeLists.txt:294-299](), [pe-bear/CMakeLists.txt:303-320](), [pe-bear/CMakeLists.txt:337-359]()

## 7. Installation Configuration

The build system defines installation targets for the PE-bear executable and, on non-Windows platforms, supporting files for desktop integration:

```cmake
install(TARGETS ${PROJECT_NAME}
    BUNDLE DESTINATION ${CMAKE_INSTALL_BINDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
    COMPONENT ${PROJECT_NAME}
)

IF (NOT WIN32)
    install(FILES "${CMAKE_SOURCE_DIR}/logo/main_ico.png"
        DESTINATION "${CMAKE_INSTALL_DATADIR}/pixmaps"
        RENAME "${SCHEME_NAME}.png"
    )
    # Install desktop and metainfo files
endif()
```

Sources: [pe-bear/CMakeLists.txt:331-359]()

## 8. Build Process Flow

The complete build process flow is as follows:

```mermaid
flowchart TD
    Start["Build Started"] --> ConfigureCMake["Configure CMake"]
    
    ConfigureCMake --> BuildCapstone["Build capstone library"]
    BuildCapstone --> BuildBearParser["Build bearparser library"]
    BuildBearParser --> BuildDisasm["Build disasm library"]
    BuildDisasm --> BuildSigFinder["Build sig_finder library"]
    BuildSigFinder --> BuildPEBear["Build PE-bear executable"]
    
    BuildPEBear --> InstallTarget["Install PE-bear and assets"]
    InstallTarget --> End["Build Completed"]
```

The dependencies between components are explicitly defined in the root CMakeLists.txt:

```cmake
add_dependencies(libdisasm bearparser capstone)
add_dependencies(PE-bear bearparser sig_finder libdisasm capstone)
```

This ensures that components are built in the correct order, with dependencies built before the components that depend on them.

Sources: [CMakeLists.txt:78-95]()

## 9. Summary

The PE-bear build system is a well-structured CMake-based system that provides:

1. Cross-platform support (Windows, macOS, Linux)
2. Support for multiple Qt versions (4, 5, and 6)
3. Automatic building of all dependencies
4. Organized source file structure
5. Platform-specific configurations
6. Installation targets for the application and supporting files
7. Simplified build scripts for common build scenarios

To build PE-bear, users can either use one of the provided scripts (build.sh, build_qt4.sh, build_qt5.sh, build_qt6.sh) or run CMake commands directly with the appropriate options.

Sources: [CMakeLists.txt:1-96](), [pe-bear/CMakeLists.txt:1-360](), [build.sh:1-3](), [build_qt4.sh:1-40](), [build_qt5.sh:1-44](), [build_qt6.sh:1-43]()

---

