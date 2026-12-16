# Page: Cutter Overview

# Cutter Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/apidoc.py](docs/apidoc.py)

</details>



Cutter is a free and open-source reverse engineering platform powered by rizin. It provides a modern, user-friendly interface for binary analysis while leveraging rizin's powerful analysis capabilities. This document provides a high-level overview of Cutter's purpose, architecture, and key components.

For detailed information about building and installing Cutter, see [Building and Installation](#1.1). For codebase organization information, see [Project Structure](#1.2).

## Purpose and Key Features

Cutter aims to be an advanced and customizable reverse engineering platform while maintaining a focus on user experience. Created by reverse engineers for reverse engineers, it provides an integrated environment for binary analysis with features including:

- Disassembly view with syntax highlighting
- Graph view for function flow visualization
- Hexdump view for raw binary data
- Decompiler integration
- Binary information analysis (strings, imports, exports, etc.)
- Debugging capabilities
- Python and native plugin support
- Jupyter notebook integration

Sources: [README.md:3-5](), [README.md:48-53]()

## High-Level Architecture

Cutter is structured around a core that interfaces with rizin, surrounded by various specialized widgets that provide different analysis and visualization capabilities.

```mermaid
graph TD
    subgraph "Core Components"
        CutterCore["CutterCore<br><i>Bridge to rizin</i>"]
        CutterApp["CutterApplication<br><i>Main application</i>"]
        MainWindow["MainWindow<br><i>Primary UI container</i>"]
        Config["Configuration<br><i>Settings management</i>"]
    end

    subgraph "Analysis Engine"
        Rizin["rizin<br><i>RE framework</i>"]
        CutterCore -->|uses| Rizin
    end

    subgraph "User Interface"
        MemoryViews["Memory Views<br><i>DisassemblyWidget<br>HexdumpWidget<br>GraphWidget</i>"]
        AnalysisViews["Analysis Views<br><i>FunctionsWidget<br>StringsWidget<br>SectionsWidget</i>"]
        DebuggingViews["Debugging Views<br><i>DebugActions<br>RegistersWidget</i>"]
        Dashboard["Dashboard<br><i>Binary overview</i>"]
        Console["ConsoleWidget<br><i>Command interface</i>"]
    end

    CutterApp -->|creates| MainWindow
    CutterApp -->|initializes| CutterCore
    CutterApp -->|manages| Config
    
    MainWindow -->|contains| MemoryViews
    MainWindow -->|contains| AnalysisViews
    MainWindow -->|contains| DebuggingViews
    MainWindow -->|contains| Dashboard
    MainWindow -->|contains| Console
    
    MemoryViews -->|queries| CutterCore
    AnalysisViews -->|queries| CutterCore
    DebuggingViews -->|queries| CutterCore
    Dashboard -->|queries| CutterCore
    Console -->|executes commands in| CutterCore
```

Sources: [README.md:5](), [.gitmodules:1-3]()

## Core Components

### CutterCore

The `CutterCore` class serves as the bridge between Cutter's user interface and the rizin engine. It handles:
- Loading and analysis of binary files
- Command execution and result retrieval
- Memory navigation and seeking
- Management of analysis data (functions, strings, sections, etc.)

For more details about this critical component, see [CutterCore Class](#2.1).

### CutterApplication

The `CutterApplication` class is the entry point of the application, responsible for:
- Initializing the application environment
- Creating the main window
- Managing application-wide settings and configurations
- Handling command-line arguments
- Coordinating the application lifecycle

For more information about the application startup and shutdown process, see [Application Lifecycle](#2.2).

### MainWindow

The `MainWindow` class is the primary UI container that:
- Manages the layout and organization of widgets
- Handles user interface actions and events
- Provides the main toolbar and menus
- Coordinates interaction between different widgets

## Widget Hierarchy and Data Flow

Cutter's user interface is composed of dockable widgets that inherit from base classes providing common functionality.

```mermaid
graph TD
    subgraph "Base Widget Classes"
        CDW["CutterDockWidget<br><i>Base dockable widget</i>"]
        MDW["MemoryDockWidget<br><i>Memory viewers</i>"]
        LDW["ListDockWidget<br><i>List-based widgets</i>"]
        AIM["AddressableItemModel<br><i>Model with address access</i>"]
    end

    subgraph "Memory Visualization"
        DisasmWidget["DisassemblyWidget<br><i>Assembly code view</i>"]
        HexWidget["HexdumpWidget<br><i>Raw memory view</i>"]
        GraphWidget["GraphWidget<br><i>Control flow graph</i>"]
        DecompWidget["DecompilerWidget<br><i>Decompiled code</i>"]
    end

    subgraph "Analysis Widgets"
        FuncWidget["FunctionsWidget<br><i>Function listing</i>"]
        StringsWidget["StringsWidget<br><i>Strings listing</i>"]
        SectionsWidget["SectionsWidget<br><i>Sections listing</i>"]
        ImportsWidget["ImportsWidget<br><i>Imports listing</i>"]
    end

    CDW --> MDW
    CDW --> LDW
    
    MDW --> DisasmWidget
    MDW --> HexWidget
    MDW --> GraphWidget
    MDW --> DecompWidget
    
    LDW --> FuncWidget
    LDW --> StringsWidget
    LDW --> SectionsWidget
    LDW --> ImportsWidget
    
    AIM --> FuncModel["FunctionModel"]
    AIM --> StringsModel["StringsModel"]
    AIM --> SectionsModel["SectionsModel"]

    DisasmWidget -->|seekable| HexWidget
    DisasmWidget -->|seekable| GraphWidget
    DisasmWidget -->|seekable| DecompWidget
    
    FuncWidget -->|seek to function| DisasmWidget
```

Sources: Based on diagram provided in system information

## Command and Analysis Data Flow

User interactions in Cutter trigger a flow of commands and data between the UI and rizin engine:

```mermaid
flowchart TD
    subgraph "User Actions"
        UI["User Interface"]
        Command["Command Entry"]
        Navigation["Navigation/Seek"]
    end

    subgraph "Core Execution"
        CutterCore["CutterCore"]
        AsyncTask["AsyncTaskManager"]
        CommandTask["CommandTask"]
        AnalysisTask["AnalysisTask"]
        RizinCore["RzCore"]
    end

    subgraph "Data Models"
        Functions["Function List"]
        Strings["Strings List"]
        Sections["Sections Data"]
        Disassembly["Disassembly Data"]
        Graph["Graph Data"]
    end

    UI --> Command
    UI --> Navigation
    
    Command --> CutterCore
    Navigation --> CutterCore
    
    CutterCore --> AsyncTask
    AsyncTask --> CommandTask
    AsyncTask --> AnalysisTask
    
    CommandTask --> RizinCore
    AnalysisTask --> RizinCore
    
    RizinCore --> Functions
    RizinCore --> Strings
    RizinCore --> Sections
    RizinCore --> Disassembly
    RizinCore --> Graph
    
    Functions --> UI
    Strings --> UI
    Sections --> UI
    Disassembly --> UI
    Graph --> UI
```

Sources: Based on diagram provided in system information

## File Analysis Workflow

When a user opens a binary file in Cutter, it undergoes the following process:

```mermaid
sequenceDiagram
    actor User
    participant Dialog as NewFileDialog
    participant App as CutterApplication
    participant Options as InitialOptionsDialog
    participant Core as CutterCore
    participant Analysis as AnalysisTask
    participant rizin as Rizin Core

    User->>App: Launch Cutter
    App->>Dialog: Show file open dialog
    User->>Dialog: Select file to open
    Dialog->>Options: Show analysis options
    User->>Options: Configure analysis settings
    Options->>Core: Open file with options
    Core->>rizin: Load binary
    Core->>Analysis: Create analysis task
    Analysis->>rizin: Perform analysis
    Analysis-->>Core: Analysis complete
    Core-->>App: Update UI with analysis results
    App-->>User: Display analyzed binary
```

Sources: Based on diagram provided in system information

## Extension Capabilities

Cutter provides multiple ways to extend its functionality:

### Plugin System

Cutter supports two types of plugins:
- Native C++ plugins: Deep integration with the Cutter codebase
- Python plugins: Script-based extensions using Python API

The plugin system allows for custom UI components, additional analysis capabilities, and integration with external tools.

For more details about developing plugins for Cutter, see [Advanced Features](#5) and [Python and Jupyter Integration](#5.2).

Sources: [README.md:48-54]()

### Decompiler Integration

Cutter integrates with decompilers like Ghidra's decompiler to provide C-like code representations of binary functions. This integration enhances the reverse engineering workflow by providing higher-level representations of the code alongside assembly.

For more information about decompiler capabilities, see [Decompilation](#5.1).

Sources: [README.md:50]()

## Community and Support

Cutter is developed by an active community of reverse engineers. Users can get support and contribute to the project through various channels:

- Telegram: https://t.me/cutter_re
- Mattermost: https://im.rizin.re
- IRC: #cutter on libera.chat
- Twitter: @cutter_re

For contributing to Cutter, refer to the contribution guidelines in the project documentation.

Sources: [README.md:56-63]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.lgtm.yml](.lgtm.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/contributing/code/ide-setup.rst](docs/source/contributing/code/ide-setup.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/re.rizin.cutter.appdata.xml](src/re.rizin.cutter.appdata.xml)

</details>



This page provides comprehensive instructions for building Cutter from source code and various installation methods across different platforms. If you're just looking for pre-compiled binaries to use Cutter without building it yourself, see the installation section below. For information about the repository structure and components, see [Project Structure](#1.2).

## Overview

Cutter can be built from source on Linux, Windows, and macOS platforms. The build process primarily uses CMake and requires a set of dependencies including Qt and various development libraries. This document covers:

1. Obtaining pre-built packages for quick installation
2. Getting the source code
3. Building requirements for different platforms
4. Step-by-step build instructions
5. Available build configuration options
6. Distribution packaging recommendations
7. Troubleshooting common build issues

## Pre-built Packages

For users who want to quickly install and use Cutter without building from source, pre-built packages are available.

### Official Releases

The Cutter team provides pre-compiled binaries for all major platforms:

- **Windows**: `.zip` archives containing the application and all dependencies
- **macOS**: `.dmg` installer packages
- **Linux**: AppImage files (`.AppImage`) that work across most distributions

These packages can be downloaded from the [official GitHub releases page](https://github.com/rizinorg/cutter/releases/latest) or the [CI builds](https://nightly.link/rizinorg/cutter/workflows/ccpp/dev) for development versions.

### Linux Distribution Packages

Some Linux distributions may include Cutter in their official repositories or in user repositories.

To use an AppImage on Linux:
```bash
chmod +x Cutter*.AppImage
./Cutter-<version>.AppImage
```

Sources: 
- [docs/source/building.rst:1-26]()
- [docs/source/index.rst:12-26]()

## Getting the Source Code

To build Cutter from source, you first need to obtain the source code from GitHub:

```bash
git clone --recurse-submodules https://github.com/rizinorg/cutter
```

It's essential to use the `--recurse-submodules` flag as Cutter depends on Rizin, which is included as a Git submodule.

After cloning, you should have the following directory structure:

```
cutter/
├── docs/     # Cutter Documentation
├── rizin/    # Rizin submodule
├── src/      # Cutter Source Code
└── ...
```

Sources:
- [docs/source/building.rst:13-33]()

## Build Process Overview

The diagram below illustrates the general build process for Cutter:

```mermaid
flowchart TD
    Start["Start Building Process"]
    Clone["Clone Repository with Submodules"]
    InstallDeps["Install Dependencies"]
    CreateBuild["Create Build Directory"]
    CMakeConfig["Configure with CMake"]
    BuildProject["Build Project"]
    RunCutter["Run Cutter"]

    Start --> Clone
    Clone --> InstallDeps
    InstallDeps --> CreateBuild
    CreateBuild --> CMakeConfig
    CMakeConfig --> BuildProject
    BuildProject --> RunCutter

    subgraph "Build Configuration Options"
        BundledRizin["CUTTER_USE_BUNDLED_RIZIN"]
        PythonSupport["CUTTER_ENABLE_PYTHON"]
        PyBindings["CUTTER_ENABLE_PYTHON_BINDINGS"]
        Graphviz["CUTTER_ENABLE_GRAPHVIZ"]
        KSyntax["CUTTER_ENABLE_KSYNTAXHIGHLIGHTING"]
        QtVersion["CUTTER_QT"]
    end

    CMakeConfig -.-> BundledRizin
    CMakeConfig -.-> PythonSupport
    CMakeConfig -.-> PyBindings
    CMakeConfig -.-> Graphviz
    CMakeConfig -.-> KSyntax
    CMakeConfig -.-> QtVersion
```

Sources:
- [docs/source/building.rst:104-119]()
- [CMakeLists.txt:13-35]()

## Building on Linux

### Requirements

The following packages are required to build Cutter on Linux:

- build-essential
- cmake
- meson
- libzip-dev
- libzlib-dev
- Qt6 (qt6-base-dev, qt6-svg, etc.)
- pkgconf

Optional packages that enable additional features:

- KSyntaxHighlighter
- graphviz
- shiboken6 and pyside6 (for Python bindings)

#### Debian/Ubuntu

```bash
sudo apt install build-essential cmake meson pkgconf libzip-dev zlib1g-dev qt6-base-dev qt6-tools-dev qt6-tools-dev-tools libqt6svg6-dev libqt6core5compat6-dev libqt6svgwidgets6 qt6-l10n-tools

# Optional packages
sudo apt install libgraphviz-dev
```

#### Arch Linux

```bash
sudo pacman -Syu --needed base-devel cmake meson qt6-base qt6-svg qt6-tools

# Optional packages
sudo pacman -Syu --needed syntax-highlighting graphviz pyside6 shiboken6
```

#### Fedora/RHEL/CentOS

```bash
sudo dnf install -y gcc gcc-c++ make cmake meson qt6-qtbase-devel qt6-qtsvg-devel qt6-qttools-devel qt6-qt5compat-devel

# Optional packages
sudo dnf install -y graphviz-devel kf6-syntax-highlighting-devel python3-devel shiboken6 python3-pyside6-devel clang
```

Sources:
- [docs/source/building.rst:35-97]()
- [.github/workflows/ci.yml:105-116]()

### Building Steps

1. Create a build directory and configure the project with CMake:

```bash
mkdir build && cd build
cmake ..
```

2. Build the project:

```bash
cmake --build .
```

For newer CMake versions (>= 3.12), you can use this cleaner approach:

```bash
cmake -B build
cmake --build build
```

3. After building, run Cutter:

```bash
./build/cutter
```

Sources:
- [docs/source/building.rst:102-134]()
- [.github/workflows/ci.yml:204-229]()

## Building on Windows

### Requirements

To build Cutter on Windows, you need:

- Visual Studio 2019 or newer (Community edition is sufficient)
- CMake
- Qt 6
- Meson
- Ninja

Cutter works on Windows 10 or newer.

Sources:
- [docs/source/building.rst:162-176]()
- [.appveyor.yml:10-25]()

### Building Steps

1. Ensure all required tools are in your `%PATH%` environment variable. You can check availability with:

```powershell
ninja --version
meson --version
cmake --version
```

2. Add Qt to your path (adjust path according to your Qt installation):

```powershell
$Env:Path += ";C:\Qt\6.7.2\msvc2019_64\bin"
```

3. Configure and build the project:

```powershell
cmake -B build
cmake --build build
```

4. After completion, the Cutter executable will be available at `.\build\Debug\cutter.exe`.

Sources:
- [docs/source/building.rst:177-212]()
- [.appveyor.yml:34-54]()

## Building on macOS

### Requirements

To build Cutter on macOS, you need:

- XCode
- CMake
- Qt6
- meson
- ninja

You can install the dependencies (except XCode) using Homebrew:

```bash
brew install cmake qt6 meson ninja
```

Sources:
- [docs/source/building.rst:216-234]()

### Building Steps

1. Create a build directory and configure the project:

```bash
mkdir build
cd build
cmake .. -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qt6
make
```

Sources:
- [docs/source/building.rst:237-244]()
- [.github/workflows/ci.yml:468-489]()

## CMake Configuration Diagram

The following diagram shows the key CMake configuration options and their relationships:

```mermaid
graph TD
    subgraph "Core Configuration Options"
        BundledRizin["CUTTER_USE_BUNDLED_RIZIN<br>Use Rizin from submodule"]
        ExtraPaths["CUTTER_USE_ADDITIONAL_RIZIN_PATHS<br>Search Rizin in additional paths"]
        QtVersion["CUTTER_QT<br>Qt version to use (5 or 6)"]
        VersionSuffix["CUTTER_VERSION_SUFFIX<br>Version suffix for packages"]
        GitHash["CUTTER_INCLUDE_GIT_HASH<br>Include git hash in version"]
    end

    subgraph "Feature Configuration Options"
        Python["CUTTER_ENABLE_PYTHON<br>Enable Python integration"]
        PyBindings["CUTTER_ENABLE_PYTHON_BINDINGS<br>Generate Python bindings"]
        KSyntax["CUTTER_ENABLE_KSYNTAXHIGHLIGHTING<br>Use KSyntaxHighlighting"]
        Graphviz["CUTTER_ENABLE_GRAPHVIZ<br>Enable Graphviz for layout"]
        DependencyDownloads["CUTTER_ENABLE_DEPENDENCY_DOWNLOADS<br>Enable downloading dependencies"]
    end

    subgraph "Packaging Options"
        EnablePackaging["CUTTER_ENABLE_PACKAGING<br>Enable building packages"]
        PackageDeps["CUTTER_PACKAGE_DEPENDENCIES<br>Include dependencies"]
        PackageRzGhidra["CUTTER_PACKAGE_RZ_GHIDRA<br>Include rz-ghidra decompiler"]
        PackageJSDec["CUTTER_PACKAGE_JSDEC<br>Include jsdec"]
        PackageLibSwift["CUTTER_PACKAGE_RZ_LIBSWIFT<br>Include rz-libswift"]
        PackageLibYara["CUTTER_PACKAGE_RZ_LIBYARA<br>Include rz-libyara"]
        PackageSilhouette["CUTTER_PACKAGE_RZ_SILHOUETTE<br>Include rz-silhouette"]
    end

    Python --> PyBindings

    BundledRizin --> EnableSigdb["CUTTER_ENABLE_SIGDB<br>Enable signature database"]

    EnablePackaging --> PackageDeps
    EnablePackaging --> PackageRzGhidra
    EnablePackaging --> PackageJSDec
    EnablePackaging --> PackageLibSwift
    EnablePackaging --> PackageLibYara
    EnablePackaging --> PackageSilhouette
```

### Key CMake Options

| Option | Description | Default |
|--------|-------------|---------|
| `CUTTER_USE_BUNDLED_RIZIN` | Use Rizin from submodule instead of system | ON |
| `CUTTER_ENABLE_PYTHON` | Enable Python integration | OFF |
| `CUTTER_ENABLE_PYTHON_BINDINGS` | Generate Python bindings with Shiboken | OFF |
| `CUTTER_ENABLE_KSYNTAXHIGHLIGHTING` | Use KSyntaxHighlighting for code highlighting | AUTO |
| `CUTTER_ENABLE_GRAPHVIZ` | Enable Graphviz for graph layouts | AUTO |
| `CUTTER_QT` | Qt major version to use (5 or 6) | 6 |
| `CUTTER_ENABLE_PACKAGING` | Enable building platform-specific packages | OFF |
| `CUTTER_PACKAGE_DEPENDENCIES` | Include third-party dependencies in packages | OFF |
| `CUTTER_PACKAGE_RZ_GHIDRA` | Include rz-ghidra decompiler in packages | OFF |
| `CUTTER_PACKAGE_JSDEC` | Include jsdec in packages | OFF |
| `CUTTER_EXTRA_PLUGIN_DIRS` | Additional plugin locations | "" |

To enable or disable options in CMake, use:

```bash
cmake -B build -DOPTION_NAME=ON/OFF
```

For example, to build with Python support:

```bash
cmake -B build -DCUTTER_ENABLE_PYTHON=ON -DCUTTER_ENABLE_PYTHON_BINDINGS=ON
```

Sources:
- [docs/source/building.rst:248-279]()
- [CMakeLists.txt:13-35]()

## Distribution Packaging Guidelines

When creating distribution-specific packages, consider these recommendations:

1. Use the standard CMake install target for proper file installation
2. Use `-DCMAKE_BUILD_TYPE=Release` for optimized builds
3. Use `-DCUTTER_USE_BUNDLED_RIZIN=OFF` to use a separately packaged Rizin
4. Set the correct install prefix according to distribution guidelines
5. Consider enabling Python support for a complete user experience
6. Consider including optional decompilers (rz-ghidra and jsdec) as separate packages
7. Use "rz-cutter" as package name if "cutter" conflicts with other packages

Key packaging configuration options:

```bash
cmake -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DCUTTER_USE_BUNDLED_RIZIN=OFF \
    -DCMAKE_INSTALL_PREFIX=/usr \
    -DCUTTER_ENABLE_PYTHON=ON \
    -DCUTTER_ENABLE_PYTHON_BINDINGS=ON \
    -DCUTTER_ENABLE_GRAPHVIZ=ON \
    -DCUTTER_ENABLE_KSYNTAXHIGHLIGHTING=ON
```

Sources:
- [docs/source/building.rst:136-160]()

## Build System Architecture

The following diagram shows how Cutter's build system components interact:

```mermaid
graph TD
    subgraph "Build System Components"
        CMake["CMake<br>Main build system"]
        CPackage["CPack<br>Package generator"]
        Meson["Meson<br>For Rizin build"]
        Ninja["Ninja<br>Build tool"]
        Qt["Qt<br>GUI framework"]
    end

    subgraph "Source Components"
        CutterSrc["Cutter Source<br>/src directory"]
        RizinSrc["Rizin Source<br>/rizin submodule"]
        DocsSrc["Documentation<br>/docs directory"]
    end

    subgraph "Build Outputs"
        CutterBin["Cutter Binary<br>/build/cutter"]
        RizinLib["Rizin Libraries<br>/build/rizin"]
        Packages["Distribution Packages<br>AppImage, ZIP, DMG"]
    end

    CMake --> CutterSrc
    CMake --> RizinSrc
    CMake --> CPackage
    
    Meson --> RizinSrc
    
    CutterSrc --> Qt
    
    CMake --> CutterBin
    Meson --> RizinLib
    
    CPackage --> Packages
    
    CutterBin --> Packages
    RizinLib --> Packages
```

Sources:
- [src/CMakeLists.txt:1-626]()
- [CMakeLists.txt:1-207]()

## Troubleshooting

### CMake can't find Qt

If CMake reports that the Qt development package is not found, you may need to specify the Qt installation path:

```bash
rm CMakeCache.txt # Clear any polluted cache
cmake -DCMAKE_PREFIX_PATH=/path/to/qt/installation ..
```

### Rizin libraries not found

If you encounter errors about missing Rizin libraries when running Cutter, it could be due to RUNPATH vs. RPATH issues. You can fix this by either:

1. Adding the `--disable-new-dtags` linker flag:
```bash
cmake -DCMAKE_EXE_LINKER_FLAGS="-Wl,--disable-new-dtags" ..
```

2. Adding the Rizin installation path to the `LD_LIBRARY_PATH` environment variable.

### Missing Rizin headers

If you see errors about missing `rz_*.h` files, ensure your submodules are properly initialized:

```bash
git submodule update --init --recursive
```

### Build failing on macOS

On macOS, you might encounter issues if your PATH environment is improperly set. For Qt Creator, you can append `/usr/local/bin` to the PATH variable in Build Environment settings.

Alternatively, you can specify the PKG_CONFIG_PATH:

```bash
PKG_CONFIG_PATH=$HOME/bin/prefix/rizin/lib/pkgconfig cmake ...
```

Sources:
- [docs/source/building.rst:285-350]()

## Build Pipeline Architecture

The following diagram illustrates how the CI/CD pipeline builds Cutter across different platforms:

```mermaid
flowchart TD
    subgraph "Source Repository"
        GitRepo["Cutter Git Repository"]
    end

    subgraph "CI Build Process"
        BuildLinux["Linux Build<br>Ubuntu 20.04/22.04"]
        BuildMacOS["macOS Build<br>Intel and ARM"]
        BuildWindows["Windows Build<br>VS 2019"]
        
        FetchDeps["Fetch Dependencies<br>scripts/fetch_deps.sh"]
        CMakeConfig["CMake Configuration"]
        CompileSrc["Compile Source"]
        PackageBuild["Package Build"]
        
        TestBuild["Test Build Artifacts"]
    end
    
    subgraph "Release Artifacts"
        LinuxAppImage["Linux AppImage"]
        WindowsZIP["Windows ZIP"]
        MacOSDMG["macOS DMG"]
        SourceTarball["Source Tarball"]
    end
    
    GitRepo --> BuildLinux
    GitRepo --> BuildMacOS
    GitRepo --> BuildWindows
    
    BuildLinux --> FetchDeps
    BuildMacOS --> FetchDeps
    BuildWindows --> FetchDeps
    
    FetchDeps --> CMakeConfig
    CMakeConfig --> CompileSrc
    CompileSrc --> PackageBuild
    PackageBuild --> TestBuild
    
    BuildLinux --> LinuxAppImage
    BuildWindows --> WindowsZIP
    BuildMacOS --> MacOSDMG
    GitRepo --> SourceTarball
```

Sources:
- [.github/workflows/ci.yml:22-312]()
- [.appveyor.yml:1-85]()

## Conclusion

This page has provided comprehensive instructions for building Cutter from source on different platforms. It covers the prerequisites, build steps, configuration options, and troubleshooting tips. Whether you're developing Cutter or simply want to build it from source, this guide should help you get started.

If you encounter issues not covered in the troubleshooting section, you can seek help from the Cutter community through the channels mentioned in the [Cutter Overview](#1).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/apidoc.py](docs/apidoc.py)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/re.rizin.cutter.appdata.xml](src/re.rizin.cutter.appdata.xml)

</details>



This document provides an overview of the Cutter repository organization, key components, and dependencies. It helps developers understand how the codebase is laid out and how different parts of the system interconnect. For information about building the project, see [Building and Installation](#1.1).

## Repository Organization

The Cutter repository is organized into several main directories, each serving a specific purpose in the project.

```mermaid
graph TD
    Root["Cutter Repository"]
    src["src/ - Main source code"]
    rizin["rizin/ - Submodule for rizin framework"]
    docs["docs/ - Documentation"]
    cmake["cmake/ - CMake modules"]
    docker["docker/ - Docker configuration"]
    dist["dist/ - Packaging scripts"]
    
    Root --> src
    Root --> rizin
    Root --> docs
    Root --> cmake
    Root --> docker
    Root --> dist
```

Sources: [.gitmodules](), [CMakeLists.txt]()

## Source Code Organization

The `src/` directory contains all the application code and is organized into logical modules:

```mermaid
graph TD
    src["src/"]
    core["core/ - Bridge to rizin"]
    widgets["widgets/ - UI components"]
    common["common/ - Shared utilities"]
    dialogs["dialogs/ - Dialog windows"]
    menus["menus/ - Context menus"]
    plugins["plugins/ - Plugin system"]
    tools["tools/ - Additional tools"]
    bindings["bindings/ - Python bindings"]
    translations["translations/ - Localization files"]
    
    src --> core
    src --> widgets
    src --> common
    src --> dialogs
    src --> menus
    src --> plugins
    src --> tools
    src --> bindings
    src --> translations
```

Each module contains specific components:

- **core/**: Contains the central components that interface with rizin
  - `Cutter.h/cpp` - Main API interface
  - `CutterJson.h/cpp` - JSON handling
  - `MainWindow.h/cpp` - Main application window
  - `RizinCpp.h/cpp` - C++ wrapper for rizin

- **widgets/**: All UI widget implementations
  - Memory visualization (DisassemblyWidget, HexdumpWidget, GraphWidget)
  - Analysis widgets (FunctionsWidget, StringsWidget, SectionsWidget)
  - Debug widgets (RegistersWidget, StackWidget)
  
- **common/**: Utility classes and helpers
  - `Configuration.h/cpp` - Settings management
  - `AsyncTask.h/cpp` - Background task management
  - `AnalysisTask.h/cpp` - Binary analysis tasks
  - `CutterSeekable.h/cpp` - Navigation interface

- **dialogs/**: Dialog window implementations
  - `InitialOptionsDialog.h/cpp` - Initial analysis options
  - `PreferencesDialog.h/cpp` - Application settings
  
- **menus/**: Context menu implementations
  - `DisassemblyContextMenu.h/cpp`
  - `DecompilerContextMenu.h/cpp`
  
- **plugins/**: Plugin system
  - `PluginManager.h/cpp` - Plugin loading and management
  - `CutterPlugin.h` - Base plugin interface

Sources: [src/CMakeLists.txt:4-158](), [src/CMakeLists.txt:159-322]()

## Source File Categories

The source code is organized into several categories in the build system:

| Category | Description | Example Files |
|----------|-------------|---------------|
| SOURCES | Implementation files | Main.cpp, core/Cutter.cpp |
| HEADER_FILES | Header files | core/Cutter.h, widgets/DisassemblyWidget.h |
| UI_FILES | Qt UI files | core/MainWindow.ui, dialogs/AboutDialog.ui |
| QRC_FILES | Resource files | resources.qrc, themes/native/native.qrc |

Sources: [src/CMakeLists.txt:4-403]()

## Class Hierarchy

Cutter has a well-defined class hierarchy, particularly for UI components:

```mermaid
graph TD
    subgraph "Base Widget Classes"
        CDW["CutterDockWidget"]
        MDW["MemoryDockWidget"]
        LDW["ListDockWidget"]
        ADW["AddressableDockWidget"]
        AIM["AddressableItemModel"]
    end

    subgraph "Memory Visualization"
        DisasmW["DisassemblyWidget"]
        HexWidget["HexdumpWidget"]
        GraphW["GraphWidget"]
        DecompW["DecompilerWidget"]
    end

    subgraph "Analysis Widgets"
        FuncW["FunctionsWidget"]
        StringsW["StringsWidget"]
        SectionsW["SectionsWidget"]
        ImportsW["ImportsWidget"]
    end

    CDW --> MDW
    CDW --> LDW
    CDW --> ADW
    
    MDW --> DisasmW
    MDW --> HexWidget
    MDW --> GraphW
    MDW --> DecompW
    
    LDW --> FuncW
    LDW --> StringsW
    LDW --> SectionsW
    LDW --> ImportsW
    
    AIM ---> FuncModel["FunctionModel"]
    AIM ---> StringsModel["StringsModel"]
    AIM ---> SectionsModel["SectionsModel"]
```

Sources: [src/CMakeLists.txt:159-322](), [src/CMakeLists.txt:4-158]()

## Core Architecture

The core architecture revolves around several key components:

```mermaid
graph TD
    CutterApp["CutterApplication<br>Main entry point"]
    CutterCore["CutterCore<br>Bridge to rizin"]
    MainWindow["MainWindow<br>Primary UI container"]
    Config["Configuration<br>Settings management"]
    Rizin["rizin<br>RE framework"]
    
    CutterApp --> CutterCore
    CutterApp --> MainWindow
    CutterApp --> Config
    
    CutterCore --> Rizin
    
    MainWindow --> UIWidgets["UI Widgets<br>DisassemblyWidget<br>HexdumpWidget<br>etc."]
    Config ---> CutterCore
```

- **CutterApplication**: Application entry point and main controller
- **CutterCore**: Bridge between Cutter's UI and the rizin framework
- **MainWindow**: Primary UI container that holds all widgets
- **Configuration**: Manages application settings and preferences

Sources: [src/CMakeLists.txt:73](), [src/CMakeLists.txt:25](), [src/CMakeLists.txt:53]()

## Data Flow

The data flow in Cutter follows this general pattern:

```mermaid
flowchart TD
    subgraph "User Input"
        UI["UI Interaction"]
        Commands["Command Entry"]
        Navigation["Address Navigation"]
    end

    subgraph "Processing"
        CutterCore["CutterCore"]
        Tasks["AsyncTaskManager"]
        Analysis["AnalysisTask"]
        CommandT["CommandTask"]
    end

    subgraph "Backend"
        Rizin["rizin Framework"]
    end

    subgraph "Data"
        Models["Data Models<br>Functions<br>Strings<br>Sections"]
    end

    UI --> CutterCore
    Commands --> CutterCore
    Navigation --> CutterCore
    
    CutterCore --> Tasks
    Tasks --> Analysis
    Tasks --> CommandT
    
    Analysis --> Rizin
    CommandT --> Rizin
    
    Rizin --> Models
    Models --> UI
```

1. User interacts with the UI, enters commands, or navigates to addresses
2. Actions are processed by `CutterCore`
3. `CutterCore` uses the `AsyncTaskManager` for potentially long-running operations
4. The rizin framework performs the actual analysis
5. Results are processed into data models
6. UI widgets display the data models to the user

Sources: [src/CMakeLists.txt:32](), [src/CMakeLists.txt:82](), [src/CMakeLists.txt:90]()

## Build System

Cutter uses CMake as its build system with configuration in several files:

```mermaid
graph TD
    RootCMake["CMakeLists.txt<br>Main configuration"]
    SrcCMake["src/CMakeLists.txt<br>Source build configuration"]
    CmakeModules["cmake/*.cmake<br>CMake modules"]
    
    RootCMake --> SrcCMake
    RootCMake --> CmakeModules
    
    RootCMake --> BuildOptions["Build Options<br>CUTTER_USE_BUNDLED_RIZIN<br>CUTTER_ENABLE_PYTHON<br>CUTTER_ENABLE_PACKAGING"]
    
    SrcCMake --> Target["Cutter executable<br>target"]
```

Key build options include:

| Option | Description | Default |
|--------|-------------|---------|
| CUTTER_USE_BUNDLED_RIZIN | Use rizin submodule instead of system installation | ON |
| CUTTER_ENABLE_PYTHON | Enable Python integration | OFF |
| CUTTER_ENABLE_PYTHON_BINDINGS | Generate Python bindings with Shiboken | OFF |
| CUTTER_ENABLE_PACKAGING | Enable platform-specific packages | OFF |
| CUTTER_QT | Major Qt version to use (5 or 6) | 6 |

Sources: [CMakeLists.txt:13-34](), [.appveyor.yml:39-47]()

## Dependencies

Cutter has several key dependencies:

1. **rizin**: Core reverse engineering framework (either bundled or system-installed)
2. **Qt**: UI framework (Qt 5 or 6)
3. **Python** (optional): For Python integration and scripting
4. **KSyntaxHighlighting** (optional): For syntax highlighting
5. **Graphviz** (optional): For graph layouts

### Submodules

The repository includes two Git submodules:

1. `rizin`: The rizin reverse engineering framework
2. `src/translations`: Translation files for the application

Sources: [.gitmodules](), [CMakeLists.txt:13-14]()

## Plugin System

Cutter supports plugins for extending functionality:

```mermaid
graph TD
    PluginManager["PluginManager<br>Loads and manages plugins"]
    CutterPlugin["CutterPlugin<br>Base plugin interface"]
    
    NativePlugin["Native C++ Plugins"]
    PythonPlugin["Python Plugins"]
    
    PluginManager --> CutterPlugin
    CutterPlugin --> NativePlugin
    CutterPlugin --> PythonPlugin
    
    NativePlugin --> NativeImpl["Implementation<br>widgets/ and analysis/"]
    PythonPlugin --> PythonImpl["Implementation<br>via Python bindings"]
```

The plugin system supports both:
- Native C++ plugins
- Python plugins (when Python integration is enabled)

Sources: [src/CMakeLists.txt:115](), [src/CMakeLists.txt:249](), [README.md:47-54]()

## File Loading and Analysis Process

When opening a binary in Cutter, the following process occurs:

```mermaid
sequenceDiagram
    actor User
    participant NFD as NewFileDialog
    participant IOD as InitialOptionsDialog
    participant Core as CutterCore
    participant Analysis as AnalysisTask
    participant Rizin as rizin

    User->>NFD: Select file
    NFD->>IOD: Show analysis options
    User->>IOD: Configure options
    IOD->>Core: Open file with options
    Core->>Rizin: Load binary
    Core->>Analysis: Create analysis task
    Analysis->>Rizin: Perform analysis
    Analysis-->>Core: Analysis complete
    Core-->>User: Display results in UI
```

Sources: [src/CMakeLists.txt:16](), [src/CMakeLists.txt:32]()

## Packaging and Distribution

Cutter supports building packages for various platforms:

- Windows: ZIP archive
- macOS: DMG file
- Linux: AppImage

The packaging is controlled by CMake options and scripts in the `dist/` directory.

Sources: [.appveyor.yml:54](), [CMakeLists.txt:24](), [CMakeLists.txt:205-207]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user-docs/command-line.rst](docs/source/user-docs/command-line.rst)
- [src/CutterApplication.cpp](src/CutterApplication.cpp)
- [src/common/InitialOptions.h](src/common/InitialOptions.h)
- [src/core/Cutter.cpp](src/core/Cutter.cpp)
- [src/core/Cutter.h](src/core/Cutter.h)
- [src/core/CutterDescriptions.h](src/core/CutterDescriptions.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/dialogs/InitialOptionsDialog.cpp](src/dialogs/InitialOptionsDialog.cpp)
- [src/dialogs/InitialOptionsDialog.h](src/dialogs/InitialOptionsDialog.h)
- [src/dialogs/InitialOptionsDialog.ui](src/dialogs/InitialOptionsDialog.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



This document provides an overview of Cutter's core architecture, explaining the main components and their interactions. It describes how the application is structured, how it initializes, and how the graphical interface interacts with the rizin backend. For detailed information about specific core components, see [CutterCore Class](#2.1), [Application Lifecycle](#2.2), and [Configuration System](#2.3).

## Core Architecture Overview

Cutter's architecture follows a layered design that bridges the rizin reverse engineering framework with a Qt-based user interface. The core components provide an abstraction layer over rizin's API, manage the application lifecycle, and coordinate the interactions between different UI widgets.

```mermaid
graph TD
    subgraph "Core Components"
        CA["CutterApplication<br><i>Main application entry point</i>"]
        CC["CutterCore<br><i>Bridge to rizin</i>"]
        MW["MainWindow<br><i>Primary UI container</i>"]
        CF["Configuration<br><i>Settings management</i>"]
    end

    subgraph "Rizin Framework"
        RZ["RzCore<br><i>Rizin core library</i>"]
    end

    subgraph "User Interface"
        WDG["Dockable Widgets<br><i>UI components</i>"]
    end

    CA -->|"initializes"| CC
    CA -->|"creates"| MW
    CA -->|"configures"| CF
    
    CC -->|"interfaces with"| RZ
    MW -->|"contains"| WDG
    WDG -->|"uses"| CC
    MW -->|"uses"| CC
    CC -->|"uses"| CF
```

Sources: [src/CutterApplication.cpp:113-135](), [src/core/Cutter.h:81-95](), [src/core/MainWindow.h:64-76]()

## Key Components

### CutterApplication

`CutterApplication` is the entry point of the application, responsible for:
- Initializing the core components
- Processing command-line arguments
- Setting up the application environment
- Loading plugins and translations
- Creating the main window

The application class inherits from `QApplication` and manages the overall lifecycle of Cutter.

```mermaid
classDiagram
    class CutterApplication {
        -MainWindow* mainWindow
        +initialize()
        +loadTranslations()
        +parseCommandLineOptions()
        +getArgs()
    }
    QApplication <|-- CutterApplication
    CutterApplication --> MainWindow
    CutterApplication --> "1" CutterCore : uses
```

Sources: [src/CutterApplication.cpp:41-186]()

### CutterCore

`CutterCore` is the central component that serves as a bridge between the UI and rizin. It provides a high-level API for:
- Executing rizin commands
- Loading and analyzing files
- Managing the analysis state
- Handling disassembly and decompilation
- Accessing rizin's internal data structures

`CutterCore` is implemented as a singleton, ensuring that only one instance exists throughout the application.

```mermaid
classDiagram
    class CutterCore {
        -RzCore* core_
        -static CutterCore* uniqueInstance
        +initialize(bool loadPlugins)
        +cmd(const char* str)
        +cmdj(const char* str)
        +loadFile(QString path, ...)
        +seek(ut64 offset)
        +getConfig(const char* k)
        +setConfig(const char* k, ...)
    }
    CutterCore --> "1" RzCore : owns
    CutterCore --> "1" AsyncTaskManager : owns
```

Sources: [src/core/Cutter.h:81-95](), [src/core/Cutter.cpp:175-193](), [src/core/Cutter.cpp:193-246]()

### RzCoreLocked

`RzCoreLocked` is a special helper class that provides thread-safe access to the rizin core:

```mermaid
classDiagram
    class RzCoreLocked {
        -CutterCore* core
        +operator RzCore*()
        +operator->()
    }
    RzCoreLocked --> "1" CutterCore : references
```

The `RzCoreLocked` class uses RAII (Resource Acquisition Is Initialization) to ensure that the core is properly locked during operations, preventing race conditions in multithreaded contexts.

Sources: [src/core/Cutter.cpp:135-165](), [src/core/Cutter.h:40]()

### MainWindow

`MainWindow` is the primary UI container that:
- Creates and manages all dock widgets
- Handles user interactions
- Manages layouts
- Coordinates UI updates

```mermaid
classDiagram
    class MainWindow {
        -CutterCore* core
        -QList~CutterDockWidget*~ dockWidgets
        -Omnibar* omnibar
        -VisualNavbar* visualNavbar
        +initUI()
        +addWidget(CutterDockWidget* widget)
        +showMemoryWidget()
    }
    MainWindow --> "1" CutterCore : uses
    MainWindow --> "*" CutterDockWidget : contains
```

Sources: [src/core/MainWindow.h:64-76](), [src/core/MainWindow.cpp:132-146]()

### Configuration System

The `Configuration` class manages Cutter's settings, including:
- User preferences
- UI customization
- Analysis options
- Visualization settings

The configuration is shared across all components and provides a centralized way to access and modify application settings.

Sources: [src/core/MainWindow.cpp:136-137]()

## Initialization and Startup Flow

The following diagram illustrates the initialization flow of Cutter from application launch to UI display:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant App as "CutterApplication"
    participant Core as "CutterCore"
    participant Config as "Configuration"
    participant MainWin as "MainWindow"
    participant Plugins as "PluginManager"
    
    Main->>App: create application
    App->>App: parseCommandLineOptions()
    App->>Core: initialize(loadPlugins)
    Core->>Core: rz_core_new()
    Core->>Core: asyncTaskManager = new AsyncTaskManager()
    App->>Config: loadInitial()
    App->>Core: loadCutterRC()
    App->>Plugins: loadPlugins()
    App->>MainWin: create MainWindow
    MainWin->>MainWin: initUI()
    MainWin->>MainWin: initToolBar()
    MainWin->>MainWin: initDocks()
    App->>MainWin: openNewFile() or displayNewFileDialog()
```

Sources: [src/CutterApplication.cpp:113-153](), [src/core/Cutter.cpp:193-235](), [src/core/MainWindow.cpp:143-146]()

## Command Execution Model

Cutter provides multiple ways to execute commands and interact with rizin:

```mermaid
flowchart TD
    subgraph "UI Command Sources"
        UI["User Interface Widgets"]
        Console["Console Widget"]
        Omnibar["Omnibar"]
    end

    subgraph "Command Processing"
        CC["CutterCore"]
        CMD["cmd()/cmdRaw()"]
        CMDJ["cmdj()"]
        TASK["cmdTask()"]
        ASYNC["asyncTask()"]
    end

    subgraph "Rizin Execution"
        RZ["RzCore"]
        JSON["JSON output"]
        RAW["Raw output"]
    end

    UI -->|"function calls"| CC
    Console -->|"text commands"| CMD
    Omnibar -->|"navigation commands"| CC
    
    CC -->|"direct execution"| CMD
    CC -->|"JSON execution"| CMDJ
    CC -->|"background execution"| TASK
    CC -->|"complex operations"| ASYNC
    
    CMD -->|"rz_core_cmd_str()"| RZ
    CMDJ -->|"rz_core_cmd_str() + parse"| JSON
    TASK -->|"threaded execution"| RZ
    ASYNC -->|"custom callback"| RZ
    
    RZ -->|"format results"| RAW
    RZ -->|"format JSON"| JSON
```

Cutter implements several command execution patterns:
- Synchronous commands through `cmd()` and `cmdRaw()`
- JSON-returning commands through `cmdj()`
- Background commands through `cmdTask()`
- Complex operations through `asyncTask()`

Sources: [src/core/Cutter.cpp:363-499]()

### Key Command Methods

| Method | Description | Usage |
|--------|-------------|-------|
| `cmd()` | Executes a command and returns string output | General purpose commands |
| `cmdRaw()` | Low-level command execution without seek tracking | Direct rizin commands |
| `cmdj()` | Executes a command and parses JSON output | Structured data retrieval |
| `cmdTask()` | Executes a command in a separate thread | Long-running operations |
| `asyncTask()` | Runs a custom function in a separate thread | Complex operations |

Sources: [src/core/Cutter.h:104-116](), [src/core/Cutter.cpp:363-462]()

## File Loading and Analysis Process

When opening a file, Cutter follows a structured process to load, parse, and analyze the binary:

```mermaid
sequenceDiagram
    participant UI as "MainWindow"
    participant Dlg as "InitialOptionsDialog"
    participant Core as "CutterCore"
    participant RZ as "RzCore"
    
    UI->>Dlg: displayInitialOptionsDialog()
    Dlg->>UI: setupAndStartAnalysis()
    UI->>Core: loadFile(options.filename, ...)
    Core->>RZ: rz_core_file_open()
    alt loadbin && va
        Core->>RZ: rz_core_bin_load()
    end
    Core->>RZ: rz_flag_get(core->flags, "entry0")
    alt found entry point
        Core->>RZ: rz_core_seek()
    end
    UI->>UI: finalizeOpen()
    UI->>UI: refreshAll()
```

The file loading process involves:
1. Collecting user options through `InitialOptionsDialog`
2. Opening the file with `CutterCore::loadFile()`
3. Loading binary information if enabled
4. Setting up initial analysis options
5. Executing analysis commands
6. Refreshing the UI to display results

Sources: [src/core/Cutter.cpp:546-610](), [src/core/MainWindow.cpp:534-566](), [src/dialogs/InitialOptionsDialog.cpp:298-447]()

## Core-Widget Communication

Cutter uses a signal-slot mechanism for communication between the core and widgets:

```mermaid
flowchart TD
    subgraph "Core Components"
        CC["CutterCore"]
        ATM["AsyncTaskManager"]
    end

    subgraph "Events"
        SC["seekChanged()"]
        FC["functionsChanged()"]
        RC["refreshAll()"]
        PC["progressUpdated()"]
    end

    subgraph "UI Components"
        DW["DisassemblyWidget"]
        FW["FunctionsWidget"]
        GW["GraphWidget"]
        MW["MainWindow"]
    end

    CC -->|"emits"| SC
    CC -->|"emits"| FC
    CC -->|"emits"| RC
    ATM -->|"emits"| PC
    
    SC -->|"triggers"| DW
    SC -->|"triggers"| GW
    FC -->|"triggers"| FW
    RC -->|"triggers"| MW
    PC -->|"triggers update of"| MW
```

The core emits signals when:
- The current address changes (seek)
- Analysis data is updated
- Functions are modified
- Flags are changed
- Comments are added or removed
- Analysis completes

Widgets connect to these signals to update their content accordingly, creating a reactive UI that responds to changes in the underlying data.

Sources: [src/core/Cutter.h:703-772](), [src/core/MainWindow.cpp:201-213]()

## Memory Management and Threading Model

Cutter uses a combination of threading approaches to maintain UI responsiveness while performing potentially long-running operations:

```mermaid
flowchart LR
    subgraph "Main Thread"
        UI["UI Components"]
        CC["CutterCore"]
    end

    subgraph "Task System"
        ATM["AsyncTaskManager"]
        RT["RizinTask"]
        CT["CommandTask"]
        AT["AnalysisTask"]
    end

    subgraph "Worker Threads"
        T1["Task Thread 1"]
        T2["Task Thread 2"]
    end

    UI -->|"calls"| CC
    CC -->|"uses"| ATM
    ATM -->|"manages"| RT
    RT -.->|"implements"| CT
    RT -.->|"implements"| AT
    
    ATM -->|"schedules"| T1
    ATM -->|"schedules"| T2
    T1 -->|"executes"| RT
    T2 -->|"executes"| RT
    RT -->|"signals completion"| CC
    CC -->|"updates"| UI
```

The threading model includes:
- A main thread for UI operations
- An `AsyncTaskManager` for scheduling background tasks
- Task-specific classes (`RizinTask`, `CommandTask`, `AnalysisTask`)
- Worker threads for executing tasks without blocking the UI

The `RzCoreLocked` class ensures thread safety when accessing the rizin core from different threads.

Sources: [src/core/Cutter.cpp:135-165](), [src/core/Cutter.cpp:437-462]()

## Configuration and Persistence

Cutter stores and retrieves configuration through multiple mechanisms:

| Configuration Type | Storage Mechanism | Purpose |
|-------------------|-------------------|---------|
| User Settings | QSettings | User preferences and UI state |
| rizin Configuration | rz_config | rizin-specific settings |
| Layout State | QByteArray (serialized) | UI layout arrangement |
| Projects | .rzdb files | Complete session state |
| RC Scripts | .cutterrc files | Startup initialization |

Sources: [src/core/Cutter.cpp:253-297](), [src/core/Cutter.cpp:1079-1195]()

## Summary

Cutter's core architecture provides a robust foundation for the application by:
1. Creating a clean separation between the UI and the underlying rizin framework
2. Establishing a multi-threaded model for responsive operation
3. Providing a unified command execution interface
4. Managing configuration and persistence across sessions
5. Coordinating communication between components through signals and slots

This architecture allows Cutter to expose the powerful analysis capabilities of rizin through an intuitive graphical interface while maintaining flexibility and extensibility.

---

# Page: CutterCore Class

# CutterCore Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/Cutter.cpp](src/core/Cutter.cpp)
- [src/core/Cutter.h](src/core/Cutter.h)
- [src/core/CutterDescriptions.h](src/core/CutterDescriptions.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



The CutterCore class is the central component of Cutter, serving as the primary bridge between the graphical user interface and the underlying Rizin reverse engineering framework. It provides a comprehensive API for interacting with Rizin functionality while abstracting away many of the low-level details, allowing the UI components to work with binary analysis data in a more structured manner.

For information about the overall application lifecycle, please see [Application Lifecycle](#2.2).

## Architectural Overview

CutterCore sits at the core of Cutter's architecture, mediating between UI components and the Rizin analysis engine. It follows the singleton pattern, ensuring that only one instance exists at any given time, which can be accessed through the `Core()` macro.

```mermaid
graph TD
    subgraph "User Interface Components"
        MW["MainWindow"]
        DisasmWidget["DisassemblyWidget"]
        HexWidget["HexdumpWidget"]
        GraphWidget["GraphWidget"]
        OtherWidgets["Other Widgets"]
    end

    subgraph "Core Components"
        CC["CutterCore"]
        ATM["AsyncTaskManager"]
        BBH["BasicBlockHighlighter"]
    end

    subgraph "Rizin Engine"
        RzCore["RzCore"]
        RzAnalysis["RzAnalysis"]
        RzBin["RzBin"]
        RzDebug["RzDebug"]
        RzIO["RzIO"]
    end

    MW -->|"uses"| CC
    DisasmWidget -->|"requests data via"| CC
    HexWidget -->|"requests data via"| CC
    GraphWidget -->|"requests data via"| CC
    OtherWidgets -->|"requests data via"| CC

    CC -->|"owns"| ATM
    CC -->|"owns"| BBH
    CC -->|"interfaces with"| RzCore

    RzCore -->|"contains"| RzAnalysis
    RzCore -->|"contains"| RzBin
    RzCore -->|"contains"| RzDebug
    RzCore -->|"contains"| RzIO
```

Sources: [src/core/Cutter.h:81-92](). [src/core/Cutter.cpp:175-191]()

## Initialization and Lifecycle

The CutterCore singleton is initialized at application startup and persists until application termination. Its initialization process includes setting up Rizin, configuring essential components, and establishing the connection between Cutter and Rizin.

```mermaid
sequenceDiagram
    participant App as CutterApplication
    participant Core as CutterCore
    participant Rizin as RzCore

    App->>Core: instance()
    Note over Core: Returns singleton instance
    App->>Core: initialize(loadPlugins)
    Core->>Rizin: rz_cons_new()
    Core->>Rizin: rz_core_new()
    Core->>Core: Store RzCore pointer
    Core->>Rizin: rz_event_hook(cutterREventCallback)
    Core->>Rizin: setConfig("cfg.plugins", loadPlugins)
    alt loadPlugins == true
        Core->>Rizin: rz_core_loadlibs(RZ_CORE_LOADLIBS_ALL)
    end
    Core->>Rizin: setConfig("scr.interactive", false)
    Core->>Rizin: rz_core_block_size(core, 0x400)
    Core->>Core: Create bbHighlighter
    Core->>Core: Create asyncTaskManager
```

Sources: [src/core/Cutter.cpp:193-235]()

## Thread-Safe Core Access with RzCoreLocked

CutterCore implements thread safety through the `RzCoreLocked` class, which manages access to the Rizin core in a thread-safe manner using the RAII (Resource Acquisition Is Initialization) pattern.

```mermaid
graph TD
    subgraph "Thread Safety Mechanism"
        CutterMethod["CutterCore Method"]
        CORE_LOCK["CORE_LOCK() Macro"]
        RzCoreLocked["RzCoreLocked"]
        coreMutex["coreMutex"]
        RzCore["RzCore (core_)"]
    end

    CutterMethod -->|"uses"| CORE_LOCK
    CORE_LOCK -->|"creates"| RzCoreLocked
    RzCoreLocked -->|"locks"| coreMutex
    RzCoreLocked -->|"provides access to"| RzCore
    RzCoreLocked -->|"unlocks in destructor"| coreMutex
```

When a CutterCore method needs to access the Rizin core, it creates an `RzCoreLocked` object using the `CORE_LOCK()` macro, which locks the mutex, provides safe access to the underlying Rizin core, and automatically unlocks the mutex when the method completes.

Sources: [src/core/Cutter.cpp:135-167](), [src/core/Cutter.cpp:248-251]()

## Command Execution Interface

CutterCore provides several methods for executing commands in Rizin:

| Method | Description | Source |
|--------|-------------|--------|
| `cmd(const char *str)` | Executes a command and returns its string output | [src/core/Cutter.cpp:363-375]() |
| `cmdRaw(const char *cmd)` | Executes a raw command without additional processing | [src/core/Cutter.cpp:476-481]() |
| `cmdj(const char *str)` | Executes a command and parses the JSON result | [src/core/Cutter.cpp:483-492]() |
| `cmdTask(const QString &str)` | Executes a command as a separate task | [src/core/Cutter.cpp:494-500]() |
| `getFunctionExecOut()` | Executes a function with output redirection | [src/core/Cutter.cpp:377-406]() |

```mermaid
flowchart TD
    subgraph "UI Component"
        UIRequest["Request Data"]
    end

    subgraph "CutterCore"
        cmd["cmd()"]
        cmdRaw["cmdRaw()"]
        cmdj["cmdj()"]
        cmdTask["cmdTask()"]
        parseJson["parseJson()"]
    end

    subgraph "Rizin"
        rz_core_cmd_str["rz_core_cmd_str()"]
        rz_json_parse["rz_json_parse()"]
    end

    UIRequest -->|"calls"| cmd
    UIRequest -->|"calls"| cmdj
    UIRequest -->|"calls"| cmdRaw
    UIRequest -->|"calls"| cmdTask

    cmd -->|"locks and calls"| rz_core_cmd_str
    cmdRaw -->|"locks and calls"| rz_core_cmd_str
    cmdj -->|"locks and calls"| rz_core_cmd_str
    cmdj -->|"passes result to"| parseJson
    cmdTask -->|"creates task for"| rz_core_cmd_str

    parseJson -->|"uses"| rz_json_parse
    parseJson -->|"returns"| CutterJson["CutterJson object"]
```

Sources: [src/core/Cutter.cpp:363-520]()

## Asynchronous Task Execution

CutterCore integrates an `AsyncTaskManager` to handle long-running operations without blocking the UI. It provides methods to run tasks asynchronously:

1. `asyncTask()`: Executes a function asynchronously and returns a task that can be monitored.
2. `functionTask()`: Executes a function and waits for its completion.

```mermaid
flowchart TD
    subgraph "CutterCore"
        asyncTask["asyncTask()"]
        functionTask["functionTask()"]
        ATM["asyncTaskManager"]
    end

    subgraph "Task Classes"
        RizinTask["RizinTask"]
        RizinFunctionTask["RizinFunctionTask"]
        RizinCmdTask["RizinCmdTask"]
    end

    asyncTask -->|"creates"| RizinFunctionTask
    functionTask -->|"creates"| RizinFunctionTask
    RizinFunctionTask -->|"inherits from"| RizinTask
    RizinCmdTask -->|"inherits from"| RizinTask
    
    RizinTask -->|"tracked by"| ATM
```

Sources: [src/core/Cutter.cpp:437-462](), [src/core/Cutter.h:123-125]()

## File Operations

CutterCore provides methods for loading, analyzing, and interacting with binary files:

| Method | Description | Source |
|--------|-------------|--------|
| `loadFile()` | Loads a binary file with specified options | [src/core/Cutter.cpp:557-610]() |
| `tryFile()` | Checks if a file can be opened | [src/core/Cutter.cpp:612-631]() |
| `mapFile()` | Maps a file at a specific address | [src/core/Cutter.cpp:639-650]() |

Sources: [src/core/Cutter.h:340-344]()

## Navigation and Seeking

CutterCore manages navigation within a binary through its seeking mechanism:

```mermaid
flowchart TD
    subgraph "Seek Methods"
        seek["seek(ut64 offset)"]
        seekSilent["seekSilent(ut64 offset)"]
        seekNext["seekNext()"]
        seekPrev["seekPrev()"]
        updateSeek["updateSeek()"]
    end

    subgraph "Rizin Core Functions"
        rz_core_seek["rz_core_seek()"]
        rz_core_seek_and_save["rz_core_seek_and_save()"]
        rz_core_seek_undo["rz_core_seek_undo()"]
        rz_core_seek_redo["rz_core_seek_redo()"]
    end

    subgraph "Signal System"
        seekChanged["seekChanged signal"]
    end

    seekSilent -->|"calls"| rz_core_seek
    seek -->|"calls"| rz_core_seek_and_save
    seek -->|"calls"| updateSeek
    updateSeek -->|"emits"| seekChanged
    seekNext -->|"calls"| rz_core_seek_redo
    seekNext -->|"calls"| updateSeek
    seekPrev -->|"calls"| rz_core_seek_undo
    seekPrev -->|"calls"| updateSeek
```

Sources: [src/core/Cutter.cpp:928-1016](), [src/core/Cutter.h:346-370]()

## Configuration Management

CutterCore provides a comprehensive interface to manage Rizin's configuration settings:

| Method | Description | Source |
|--------|-------------|--------|
| `setConfig(const char *k, const char *v)` | Sets a string configuration value | [src/core/Cutter.cpp:1079-1095]() |
| `setConfig(const char *k, int v)` | Sets an integer configuration value | [src/core/Cutter.cpp:1097-1101]() |
| `setConfig(const char *k, bool v)` | Sets a boolean configuration value | [src/core/Cutter.cpp:1103-1107]() |
| `getConfig(const char *k)` | Gets a configuration value as a string | [src/core/Cutter.cpp:1161-1165]() |
| `getConfigi(const char *k)` | Gets a configuration value as an integer | [src/core/Cutter.cpp:1109-1113]() |
| `getConfigb(const char *k)` | Gets a configuration value as a boolean | [src/core/Cutter.cpp:1121-1125]() |

Sources: [src/core/Cutter.cpp:1079-1194](), [src/core/Cutter.h:382-408]()

## Signal System

CutterCore uses Qt's signal-slot mechanism for communicating changes to UI components:

| Signal | Description | Emitted By |
|--------|-------------|------------|
| `seekChanged` | Offset has changed | `updateSeek()` |
| `functionRenamed` | Function name changed | `renameFunction()` |
| `flagsChanged` | Flags modified | `renameFlag()`, `delFlag()` |
| `commentsChanged` | Comments modified | `setComment()`, `delComment()` |
| `instructionChanged` | Instruction modified | `editInstruction()`, `nopInstruction()` |
| `refreshAll` | Trigger full UI refresh | `triggerRefreshAll()` |

These signals allow UI components to update themselves reactively when the underlying data changes.

Sources: [src/core/Cutter.h:704-755](), [src/core/Cutter.cpp:653-673](), [src/core/Cutter.cpp:996-998]()

## Debugging Capabilities

CutterCore includes comprehensive debugging features:

```mermaid
flowchart TD
    subgraph "Debug Control"
        startDebug["startDebug()"]
        attachDebug["attachDebug(pid)"]
        stopDebug["stopDebug()"]
        continueDebug["continueDebug()"]
        stepDebug["stepDebug()"]
        stepOverDebug["stepOverDebug()"]
        stepOutDebug["stepOutDebug()"]
    end

    subgraph "Breakpoint Management"
        addBreakpoint["addBreakpoint()"]
        delBreakpoint["delBreakpoint()"]
        toggleBreakpoint["toggleBreakpoint()"]
        enableBreakpoint["enableBreakpoint()"]
        disableBreakpoint["disableBreakpoint()"]
    end

    subgraph "State Tracking"
        currentlyDebugging["currentlyDebugging: bool"]
        currentlyEmulating["currentlyEmulating: bool"]
        currentlyAttachedToPID["currentlyAttachedToPID: int"]
    end

    startDebug -->|"sets"| currentlyDebugging
    attachDebug -->|"sets"| currentlyAttachedToPID
    attachDebug -->|"sets"| currentlyDebugging
    stopDebug -->|"clears"| currentlyDebugging
    
    toggleBreakpoint -->|"calls"| addBreakpoint
    toggleBreakpoint -->|"calls"| delBreakpoint
```

Sources: [src/core/Cutter.h:498-559](), [src/core/Cutter.h:555-560]()

## Event Handling

CutterCore registers an event callback function with Rizin to receive notifications about various events such as analysis completion, section changes, or debug events. This event handler is connected to the Rizin event system during initialization.

```mermaid
sequenceDiagram
    participant Rizin as RzCore
    participant EventCallback as cutterREventCallback
    participant CutterCore as CutterCore
    participant UI as UI Components

    Note over Rizin: Internal event occurs
    Rizin->>EventCallback: Call with event type and data
    EventCallback->>CutterCore: handleREvent(type, data)
    CutterCore->>CutterCore: Process event
    CutterCore->>UI: Emit appropriate signal
    UI->>UI: Update UI based on signal
```

Sources: [src/core/Cutter.cpp:169-173](), [src/core/Cutter.cpp:212](), [src/core/Cutter.h:702]()

## Analysis and Function Management

CutterCore provides methods for analyzing and managing functions within a binary:

| Method | Description | Source |
|--------|-------------|--------|
| `createFunctionAt()` | Creates a function at a specified address | [src/core/Cutter.cpp:1314-1330]() |
| `renameFunction()` | Renames an existing function | [src/core/Cutter.cpp:652-657]() |
| `delFunction()` | Removes a function | [src/core/Cutter.cpp:659-664]() |
| `functionAt()` | Gets function at a specific address | [src/core/Cutter.cpp:1257-1261]() |
| `functionIn()` | Gets function containing a specific address | [src/core/Cutter.cpp:1243-1255]() |

Sources: [src/core/Cutter.h:208-243]()

## Decompiler Integration

CutterCore manages decompiler plugins through a simple registration and lookup system:

```mermaid
flowchart TD
    subgraph "Decompiler Management"
        registerDecompiler["registerDecompiler(Decompiler *)"]
        getDecompilers["getDecompilers()"]
        getDecompilerById["getDecompilerById(id)"]
        decompilers["decompilers: QList<Decompiler*>"]
    end

    registerDecompiler -->|"adds to"| decompilers
    getDecompilers -->|"returns"| decompilers
    getDecompilerById -->|"searches in"| decompilers
```

Sources: [src/core/Cutter.cpp:1338-1361](), [src/core/Cutter.h:562-575]()

## Conclusion

The CutterCore class is the central component of Cutter, providing a unified interface to Rizin's functionality. It handles thread safety, asynchronous execution, configuration management, and communication with UI components through Qt's signal-slot mechanism. Understanding CutterCore is essential for anyone working with the Cutter codebase, as most interactions between the UI and the underlying analysis engine flow through this class.

Sources: [src/core/Cutter.h:81-1257](), [src/core/Cutter.cpp:175-1391]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user-docs/command-line.rst](docs/source/user-docs/command-line.rst)
- [src/CutterApplication.cpp](src/CutterApplication.cpp)
- [src/common/InitialOptions.h](src/common/InitialOptions.h)
- [src/core/Cutter.cpp](src/core/Cutter.cpp)
- [src/core/Cutter.h](src/core/Cutter.h)
- [src/core/CutterDescriptions.h](src/core/CutterDescriptions.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/dialogs/InitialOptionsDialog.cpp](src/dialogs/InitialOptionsDialog.cpp)
- [src/dialogs/InitialOptionsDialog.h](src/dialogs/InitialOptionsDialog.h)
- [src/dialogs/InitialOptionsDialog.ui](src/dialogs/InitialOptionsDialog.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



This document describes the lifecycle of the Cutter application, covering the processes from startup, initialization, and command-line parsing through to shutdown. It provides an understanding of how the application components interact during different phases of execution.

## Overview

Cutter's application lifecycle consists of several distinct phases:

1. Application startup and bootstrapping
2. Command-line parsing
3. Core initialization
4. UI setup and configuration
5. File loading and analysis
6. Application execution
7. Shutdown and cleanup

```mermaid
flowchart TD
    Start["Application Start"]
    CmdLine["Command Line Parsing"]
    Init["Core Initialization"]
    UI["UI Setup"]
    File["File Loading/Analysis"]
    Main["Main Event Loop"]
    Shutdown["Shutdown"]
    
    Start --> CmdLine
    CmdLine --> Init
    Init --> UI
    UI --> File
    File --> Main
    Main --> Shutdown
```

Sources: [src/CutterApplication.cpp:40-187](), [src/core/Cutter.cpp:174-246]()

## Application Startup

The application startup process begins with the `CutterApplication` class, which is responsible for bootstrapping the application.

### Entry Point and Bootstrapping

When Cutter starts, the following sequence occurs:

1. The `CutterApplication` constructor initializes the application
2. Application metadata (version, icon) is configured
3. Translations are loaded based on locale settings
4. Custom fonts are loaded
5. Command-line arguments are parsed
6. Rizin version compatibility is checked
7. Python environment is initialized (if enabled)
8. Core is initialized with plugin settings
9. Configuration is loaded
10. Plugins are loaded
11. Main window is created and displayed

### Startup Sequence Diagram

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as CutterApplication
    participant Core as CutterCore
    participant Config as Configuration
    participant Plugins as PluginManager
    participant Window as MainWindow

    Main->>App: Create application
    App->>App: Set application metadata
    App->>App: Load translations
    App->>App: Load fonts
    App->>App: Parse command-line options
    App->>App: Check Rizin version
    
    App->>Core: initialize(enableRizinPlugins)
    Core->>Core: Setup Rizin core
    Core->>Core: Create AsyncTaskManager
    
    App->>Config: loadInitial()
    App->>Core: loadCutterRC()
    
    App->>Plugins: loadPlugins(enableCutterPlugins)
    
    App->>Window: Create MainWindow
    
    alt No file specified
        App->>Window: displayNewFileDialog() or displayWelcomeDialog()
    else File specified
        App->>Window: openNewFile(fileOpenOptions, askOptions)
    end
```

Sources: [src/CutterApplication.cpp:41-153](), [src/core/Cutter.cpp:193-235]()

## Command-Line Handling

Cutter provides a comprehensive command-line interface for controlling various aspects of the application at startup.

### Command-Line Options Parsing

The command-line options are parsed in `CutterApplication::parseCommandLineOptions()`, which:

1. Sets up a `QCommandLineParser` with available options
2. Processes command-line arguments
3. Populates a `CutterCommandLineOptions` structure with parsed values
4. Validates input parameters
5. Returns a boolean indicating parsing success

### Command Line Options Structure

The `CutterCommandLineOptions` structure contains:

- Path to file to open
- Analysis level (`None`, `AAA`, `AAAA`)
- Architecture and CPU settings
- IO mode and flags
- PDB file path
- Script file path
- Plugin enablement flags

```mermaid
classDiagram
    class CutterCommandLineOptions {
        QStringList args
        AutomaticAnalysisLevel analysisLevel
        InitialOptions fileOpenOptions
        QString pythonHome
        bool enableCutterPlugins
        bool enableRizinPlugins
        bool outputRedirectionEnabled
    }
    
    class InitialOptions {
        QString filename
        QString projectFile
        bool useVA
        RVA binLoadAddr
        RVA mapAddr
        QString arch
        QString cpu
        int bits
        QString os
        Endianness endian
        bool writeEnabled
        bool loadBinInfo
        QString forceBinPlugin
        bool demangle
        QString pdbFile
        QString script
        QList~CommandDescription~ analysisCmd
        QString shellcode
    }
    
    CutterCommandLineOptions --> InitialOptions
```

Sources: [src/CutterApplication.cpp:378-554](), [src/common/InitialOptions.h:1-47]()

## Core Initialization

Cutter's core initialization is managed by the `CutterCore` class, which serves as the bridge between the UI and the Rizin reverse engineering framework.

### Core Initialization Process

The core initialization happens in `CutterCore::initialize()` and includes:

1. Setting up Rizin (rz) prefix paths
2. Initializing Rizin console
3. Creating new Rizin core instance
4. Hooking Rizin events to Cutter callbacks
5. Loading plugins if enabled
6. Setting up configuration parameters
7. Initializing the graph node highlighter
8. Creating the async task manager

```mermaid
flowchart TD
    subgraph "CutterCore::initialize"
        A["Set Rizin prefix path"] --> B["Initialize console (rz_cons_new)"]
        B --> C["Create core (rz_core_new)"]
        C --> D["Setup environment"]
        D --> E["Begin task synchronization"]
        E --> F["Hook events (rz_event_hook)"]
        F --> G{loadPlugins?}
        G -->|Yes| H["Load Rizin plugins"]
        G -->|No| I["Disable plugins"]
        H --> J["Set configuration"]
        I --> J
        J --> K["Initialize BasicBlockHighlighter"]
        K --> L["Create AsyncTaskManager"]
    end
```

Sources: [src/core/Cutter.cpp:193-235]()

### Core Locking Mechanism

Cutter implements a thread-safe locking mechanism for Rizin core access through the `RzCoreLocked` class:

1. `RzCoreLocked` acquires a mutex when created
2. Provides pointer-like access to the underlying Rizin core
3. Releases the mutex when destroyed
4. Used throughout the codebase via the `CORE_LOCK()` macro

```mermaid
classDiagram
    class CutterCore {
        RzCore* core_
        QMutex coreMutex
        int coreLockDepth
        void* coreBed
        
        initialize(bool loadPlugins)
        RzCoreLocked core()
    }
    
    class RzCoreLocked {
        CutterCore* core
        
        operator RzCore*()
        RzCore* operator->()
    }
    
    CutterCore <-- RzCoreLocked : Uses
```

Sources: [src/core/Cutter.cpp:135-167](), [src/core/Cutter.h:40-251]()

## User Interface Initialization

The UI initialization process is managed by the `MainWindow` class, which sets up all visual components and their interconnections.

### UI Component Setup

The UI initialization includes:

1. Setting up the main window structure
2. Initializing the toolbar
3. Creating dock widgets (functions, disassembly, etc.)
4. Connecting signals and slots for event handling
5. Setting up keyboard shortcuts
6. Loading saved layouts and configurations

```mermaid
flowchart TB
    subgraph "MainWindow::initUI"
        A["Setup UI from .ui file"] --> B["Initialize context menus"]
        B --> C["Setup widget type mapping"]
        C --> D["Initialize toolbar"]
        D --> E["Initialize dock widgets"]
        E --> F["Setup global shortcuts"]
        F --> G["Connect core signals"]
        G --> H["Setup tasks indicator"]
        H --> I["Initialize IO mode options"]
        I --> J["Setup plugins interfaces"]
    end
    
    subgraph "initDocks"
        K["Create dock widgets"] --> L["Create memory widgets"]
        L --> M["Create debug widgets"]
        M --> N["Create info widgets"]
        N --> O["Add to menu"]
    end
    
    E --> K
```

Sources: [src/core/MainWindow.cpp:143-277](), [src/core/MainWindow.cpp:363-448]()

### Dock Widgets Organization

Cutter's UI is organized around dock widgets that can be arranged by the user:

| Widget Type | Purpose | Example Widgets |
|-------------|---------|-----------------|
| Memory Widgets | Visualize and interact with program memory | DisassemblyWidget, HexdumpWidget, GraphWidget |
| Debug Widgets | Control and observe program execution | StackWidget, RegistersWidget, BreakpointWidget |
| Information Widgets | Display static information about the binary | FunctionsWidget, StringsWidget, ImportsWidget |
| Console Widget | Execute commands and view output | ConsoleWidget |
| Dashboard | Overview of binary information | Dashboard |

Sources: [src/core/MainWindow.cpp:363-448](), [src/core/MainWindow.h:232-271]()

## File Loading and Analysis

The file loading and analysis process is a critical part of Cutter's lifecycle, involving several components.

### File Opening Process

When a file is opened:

1. The user selects a file through the UI or command line
2. `MainWindow::openNewFile()` is called with the file path and options
3. Options dialog is shown (if not skipped)
4. Analysis configuration is collected
5. File is loaded into Rizin core
6. Analysis is performed based on selected options
7. UI is updated with analysis results

```mermaid
sequenceDiagram
    participant MainWindow
    participant InitialOptionsDialog
    participant Core as CutterCore
    participant Analysis as AnalysisTask
    participant UI as UI Components

    MainWindow->>MainWindow: openNewFile(options)
    alt skipOptionsDialog == false
        MainWindow->>InitialOptionsDialog: Create and display
        InitialOptionsDialog->>InitialOptionsDialog: User configures options
        InitialOptionsDialog->>MainWindow: setupAndStartAnalysis()
    end
    MainWindow->>Core: loadFile(path, options)
    Core->>Core: rz_core_file_open()
    Core->>Core: rz_core_bin_load()
    MainWindow->>Analysis: Create AnalysisTask
    Analysis->>Core: Perform analysis (aa*, etc.)
    Analysis-->>MainWindow: Analysis complete
    MainWindow->>UI: Update UI components
```

Sources: [src/core/MainWindow.cpp:534-554](), [src/dialogs/InitialOptionsDialog.cpp:298-395](), [src/core/Cutter.cpp:557-610]()

### Analysis Options

The analysis process can be configured with various options:

1. Analysis level (None, AAA, AAAA, Custom)
2. Architecture and CPU selection
3. Base address and map options
4. Endianness settings
5. Debug information (PDB) loading
6. Script execution
7. Custom analysis commands

```mermaid
flowchart TD
    subgraph "Analysis Configuration"
        A["Architecture Selection"] --> G["Analysis Execution"]
        B["CPU Selection"] --> G
        C["Bits Selection"] --> G
        D["OS Selection"] --> G
        E["Endianness"] --> G
        F["Analysis Level"] --> G
        
        subgraph "Analysis Levels"
            H["None"] 
            I["Basic (aaa)"]
            J["Advanced (aaaa)"]
            K["Custom Commands"]
        end
        
        F --> H
        F --> I
        F --> J
        F --> K
    end
```

Sources: [src/dialogs/InitialOptionsDialog.cpp:19-82](), [src/dialogs/InitialOptionsDialog.cpp:298-395]()

## Event Handling and Synchronization

Cutter uses various mechanisms to handle events and synchronize between components.

### AsyncTaskManager

The `AsyncTaskManager` handles background tasks:

1. Manages tasks that should be executed asynchronously
2. Reports progress and completion status
3. Ensures UI responsiveness during long operations
4. Provides task status indicators to the user

### Signal-Slot Communication

Cutter uses Qt's signal-slot mechanism extensively:

1. Core components emit signals on state changes 
2. UI components connect to signals to update their state
3. Commands are executed through slots
4. UI and core are decoupled through this event-driven approach

```mermaid
flowchart LR
    subgraph "Event Flow"
        A["User Action"] --> B["UI Component"]
        B -- "Signal" --> C["Core Method"]
        C --> D["Rizin Operation"]
        D --> E["State Change"]
        E -- "Signal" --> F["UI Update"]
    end
```

Sources: [src/core/Cutter.cpp:436-462](), [src/core/MainWindow.cpp:201-219]()

## Shutdown Process

When Cutter is closed, it performs several cleanup operations:

1. Configuration is saved
2. Plugins are unloaded
3. Rizin core is cleaned up
4. Python interpreter is stopped (if enabled)
5. Memory is released

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant CutterApp as CutterApplication
    participant Plugins as PluginManager
    participant Core as CutterCore
    participant Python as PythonManager
    
    User->>MainWindow: Close window
    MainWindow->>MainWindow: saveSettings()
    MainWindow->>CutterApp: Shutdown begins
    CutterApp->>Plugins: destroyPlugins()
    CutterApp->>MainWindow: delete mainWindow
    CutterApp->>Python: shutdown() (if enabled)
    CutterApp->>Core: ~CutterCore()
    Core->>Core: rz_cons_sleep_end()
    Core->>Core: rz_core_task_sync_end()
    Core->>Core: rz_core_free()
    Core->>Core: rz_cons_free()
```

Sources: [src/CutterApplication.cpp:189-196](), [src/core/Cutter.cpp:237-246]()

## File Handling Events

Cutter handles file open events specially on platforms like macOS:

1. Intercepts QFileOpenEvent from the operating system
2. When a file is dropped or opened from Finder, handles it appropriately
3. Either opens in current instance or spawns a new instance based on state

```mermaid
flowchart TD
    E["FileOpen Event"] --> F{"File already dropped?"}
    F -->|Yes| G["Launch new instance"]
    F -->|No| H["Close dialog and open file"]
    H --> I["Mark file as dropped"]
```

Sources: [src/CutterApplication.cpp:213-234]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/Configuration.cpp](src/common/Configuration.cpp)
- [src/common/Configuration.h](src/common/Configuration.h)
- [src/common/DecompilerHighlighter.h](src/common/DecompilerHighlighter.h)
- [src/dialogs/WelcomeDialog.cpp](src/dialogs/WelcomeDialog.cpp)
- [src/dialogs/preferences/AppearanceOptionsWidget.cpp](src/dialogs/preferences/AppearanceOptionsWidget.cpp)
- [src/dialogs/preferences/AppearanceOptionsWidget.h](src/dialogs/preferences/AppearanceOptionsWidget.h)
- [src/dialogs/preferences/AppearanceOptionsWidget.ui](src/dialogs/preferences/AppearanceOptionsWidget.ui)
- [src/dialogs/preferences/AsmOptionsWidget.cpp](src/dialogs/preferences/AsmOptionsWidget.cpp)
- [src/dialogs/preferences/AsmOptionsWidget.h](src/dialogs/preferences/AsmOptionsWidget.h)
- [src/dialogs/preferences/AsmOptionsWidget.ui](src/dialogs/preferences/AsmOptionsWidget.ui)
- [src/dialogs/preferences/GraphOptionsWidget.cpp](src/dialogs/preferences/GraphOptionsWidget.cpp)
- [src/dialogs/preferences/GraphOptionsWidget.h](src/dialogs/preferences/GraphOptionsWidget.h)
- [src/dialogs/preferences/GraphOptionsWidget.ui](src/dialogs/preferences/GraphOptionsWidget.ui)

</details>



The Configuration System in Cutter provides a centralized mechanism for managing all application settings. It handles everything from user interface appearance to assembly display options, and ensures these settings persist between application sessions. This document explains how the Configuration System is structured, where settings are stored, and how to interact with it programmatically.

## System Overview

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration<br><i>Central settings manager</i>"]
        QSettings["QSettings<br><i>Persistent storage</i>"]
        Themes["Theme System<br><i>UI & color themes</i>"]
    end

    subgraph "Application Components"
        UI["UI Components"]
        CutterCore["CutterCore<br><i>Bridge to rizin</i>"]
        Rizin["rizin<br><i>RE framework</i>"]
    end

    Config -->|"stores settings in"| QSettings
    Config -->|"manages"| Themes
    UI -->|"reads/updates settings"| Config
    Config -->|"forwards settings"| CutterCore
    CutterCore -->|"configures"| Rizin
    Config -->|"emits signals on change"| UI
```

The Configuration System is implemented as a singleton class that centralizes all setting management. It uses Qt's QSettings for persistent storage and provides interfaces for reading and writing various types of settings.

Sources: [src/common/Configuration.h:32-44](), [src/common/Configuration.h:99-147]()

## Configuration Storage

Settings are stored using Qt's QSettings, which automatically handles the platform-specific storage location:

- On Windows: Registry under `HKEY_CURRENT_USER\Software\Cutter`
- On macOS: `~/Library/Preferences/com.cutter.plist`
- On Linux: `~/.config/Cutter/Cutter.conf`

Some settings are stored directly in QSettings, while others (particularly assembly-related options) are synchronized with rizin's configuration system.

```mermaid
sequenceDiagram
    participant UI as UI Component
    participant Config as Configuration
    participant QSettings as QSettings
    participant Core as CutterCore
    participant Rizin as Rizin Core
    
    UI->>Config: Change setting (setConfig)
    Config->>QSettings: Store setting
    Config->>Core: Forward relevant settings
    Core->>Rizin: Apply configuration
    Config-->>UI: Emit change signal (colorsUpdated, fontsUpdated, etc.)
    UI->>UI: Update appearance/behavior
```

Sources: [src/common/Configuration.cpp:141-149](), [src/common/Configuration.cpp:507-511](), [src/common/Configuration.cpp:628-635]()

## Configuration Types

The Configuration System manages several types of settings:

### Interface and Color Themes

```mermaid
graph TD
    subgraph "Interface Themes"
        Native["Native<br><i>Uses system colors</i>"]
        Dark["Dark<br><i>Dark theme</i>"]
        Midnight["Midnight<br><i>Very dark theme</i>"]
        Light["Light<br><i>Light theme</i>"]
    end

    subgraph "Color Themes"
        DarkThemes["Dark Themes<br><i>ayu, monokai, onedark, etc.</i>"]
        LightThemes["Light Themes<br><i>cutter, tango, white, etc.</i>"]
    end

    Native -->|"selects based on system"| DarkThemes
    Native -->|"selects based on system"| LightThemes
    Dark -->|"compatible with"| DarkThemes
    Midnight -->|"compatible with"| DarkThemes
    Light -->|"compatible with"| LightThemes

    subgraph "Color Elements"
        Syntax["Syntax Highlighting"]
        UI["UI Elements"]
        Graph["Graph Elements"]
    end

    DarkThemes -->|"applies to"| Syntax
    DarkThemes -->|"applies to"| UI
    DarkThemes -->|"applies to"| Graph
    LightThemes -->|"applies to"| Syntax
    LightThemes -->|"applies to"| UI
    LightThemes -->|"applies to"| Graph
```

Cutter supports four interface themes (Native, Dark, Midnight, Light) and numerous color themes. Color themes are categorized as either dark or light, and the system automatically ensures compatibility between interface and color themes.

Sources: [src/common/Configuration.h:22-30](), [src/common/Configuration.cpp:23-34](), [src/common/Configuration.cpp:421-462]()

### Assembly Display Options

Cutter maintains a large set of assembly display options that control how disassembled code is shown in the interface. These settings include options for:

- Syntax style (Intel, AT&T, etc.)
- Display of offsets and addresses
- Comment display and positioning
- Pseudocode and ESIL display
- Variable substitution
- Byte display

These settings are synchronized with rizin and are accessible through the Configuration API.

| Setting Category | Description | Example Options |
|-----------------|-------------|-----------------|
| Syntax | Controls assembly syntax style | `asm.syntax` (intel, att) |
| Display | Controls what is displayed | `asm.bytes`, `asm.offset`, `asm.size` |
| Comments | Comment display options | `asm.cmt.right`, `asm.describe` |
| References | Cross-reference display | `asm.xrefs`, `asm.refptr` |
| Variables | Variable handling | `asm.var.summary`, `asm.sub.var` |
| Visual | Visual styling options | `asm.lines`, `asm.indent` |

Sources: [src/common/Configuration.cpp:104-139](), [src/dialogs/preferences/AsmOptionsWidget.cpp:23-45]()

### Font and Display Settings

The Configuration System manages font settings, including:

- Font family and style
- Base font size
- Zoom factor (scales the font)

```mermaid
graph TD
    FontSettings["Font Settings"]
    BaseFont["Base Font<br><i>Font family & size</i>"]
    ZoomFactor["Zoom Factor<br><i>Scaling percentage</i>"]
    EffectiveFont["Effective Font<br><i>What's actually displayed</i>"]
    
    FontSettings -->|"defines"| BaseFont
    FontSettings -->|"defines"| ZoomFactor
    BaseFont -->|"scaled by"| ZoomFactor
    BaseFont -->|"results in"| EffectiveFont
    ZoomFactor -->|"modifies"| EffectiveFont
```

Sources: [src/common/Configuration.cpp:380-414](), [src/dialogs/preferences/AppearanceOptionsWidget.cpp:99-114]()

### Graph Display Options

Settings for the graph view, including:

- Block and edge spacing
- Maximum characters per line
- Minimum font size for text display
- Display of entry offsets
- Preview options

Sources: [src/common/Configuration.h:162-204](), [src/dialogs/preferences/GraphOptionsWidget.cpp:12-54]()

### Localization Settings

Cutter supports multiple languages, and the Configuration System manages language preferences. Changes to language settings take effect on application restart.

Sources: [src/common/Configuration.cpp:229-261](), [src/common/Configuration.cpp:641-681]()

## Configuration API

The Configuration class provides a global accessor through the `Config()` macro, which returns the singleton instance:

```cpp
// Access the Configuration singleton
Configuration* config = Config();
```

### Basic Methods

| Method Type | Method | Description |
|-------------|--------|-------------|
| **General** | `getConfigVar(key)` | Gets a setting value (auto-detects type) |
| | `getConfigBool(key)` | Gets a boolean setting |
| | `getConfigInt(key)` | Gets an integer setting |
| | `getConfigString(key)` | Gets a string setting |
| | `setConfig(key, value)` | Sets a configuration value |
| **Appearance** | `getInterfaceTheme()` | Gets current interface theme index |
| | `setInterfaceTheme(index)` | Sets interface theme by index |
| | `getColorTheme()` | Gets current color theme name |
| | `setColorTheme(theme)` | Sets color theme by name |
| | `getColor(name)` | Gets a specific color |
| | `setColor(name, color)` | Sets a specific color |
| **Fonts** | `getFont()` | Gets the current font (with zoom applied) |
| | `getBaseFont()` | Gets the base font (without zoom) |
| | `setFont(font)` | Sets the font |
| | `getZoomFactor()` | Gets the current zoom factor |
| | `setZoomFactor(zoom)` | Sets the zoom factor |

Sources: [src/common/Configuration.h:139-147](), [src/common/Configuration.cpp:591-635]()

### Change Notifications

The Configuration class emits signals when settings change, allowing UI components to update in response:

```cpp
// Connect to setting change signals
connect(Config(), &Configuration::colorsUpdated, this, &MyWidget::updateColors);
connect(Config(), &Configuration::fontsUpdated, this, &MyWidget::updateFonts);
connect(Config(), &Configuration::interfaceThemeChanged, this, &MyWidget::updateTheme);
```

Available signals include:
- `fontsUpdated()` - emitted when font settings change
- `colorsUpdated()` - emitted when color settings change
- `interfaceThemeChanged()` - emitted when the interface theme changes

Sources: [src/common/Configuration.h:250-258](), [src/common/Configuration.cpp:396-397]()

## Using Configuration in Preferences Dialogs

The Configuration System integrates with preference dialogs to allow users to modify settings through the UI. These dialogs use the Configuration API to read and write settings.

```mermaid
flowchart TD
    subgraph "Preference Dialogs"
        AppearanceWidget["AppearanceOptionsWidget<br><i>Appearance settings</i>"]
        AsmWidget["AsmOptionsWidget<br><i>Assembly display settings</i>"]
        GraphWidget["GraphOptionsWidget<br><i>Graph view settings</i>"]
    end

    Config["Configuration System"]
    
    AppearanceWidget -->|"read/write"| Config
    AsmWidget -->|"read/write"| Config
    GraphWidget -->|"read/write"| Config
    
    Config -->|"emits signals"| AppearanceWidget
    Config -->|"emits signals"| AsmWidget
    Config -->|"emits signals"| GraphWidget
```

Example from the AsmOptionsWidget:

```cpp
// Reading a configuration value
ui->cmtcolSpinBox->setValue(Config()->getConfigInt("asm.cmt.col"));

// Writing a configuration value
Config()->setConfig("asm.syntax", syntax);

// When multiple settings change, notify other components
triggerAsmOptionsChanged();
```

Sources: [src/dialogs/preferences/AsmOptionsWidget.cpp:74-155](), [src/dialogs/preferences/AsmOptionsWidget.cpp:196-201]()

## Reset to Default Settings

The Configuration System provides methods to reset settings to their default values:

```cpp
// Reset all settings
Config()->resetAll();

// Reset only assembly-related settings
Config()->resetToDefaultAsmOptions();
```

Sources: [src/common/Configuration.cpp:200-213](), [src/common/Configuration.cpp:568-571]()

## Integration with First-Time Setup

The Configuration System tracks whether this is the first execution of Cutter, allowing the application to display a welcome dialog and initial setup options for new users.

Sources: [src/common/Configuration.cpp:688-697](), [src/dialogs/WelcomeDialog.cpp:14-38]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/RefreshDeferrer.cpp](src/common/RefreshDeferrer.cpp)
- [src/common/RefreshDeferrer.h](src/common/RefreshDeferrer.h)
- [src/core/Cutter.cpp](src/core/Cutter.cpp)
- [src/core/Cutter.h](src/core/Cutter.h)
- [src/core/CutterDescriptions.h](src/core/CutterDescriptions.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)
- [src/widgets/CutterDockWidget.cpp](src/widgets/CutterDockWidget.cpp)
- [src/widgets/CutterDockWidget.h](src/widgets/CutterDockWidget.h)
- [src/widgets/DisassemblyWidget.cpp](src/widgets/DisassemblyWidget.cpp)
- [src/widgets/DisassemblyWidget.h](src/widgets/DisassemblyWidget.h)
- [src/widgets/HexdumpWidget.cpp](src/widgets/HexdumpWidget.cpp)
- [src/widgets/HexdumpWidget.h](src/widgets/HexdumpWidget.h)
- [src/widgets/HexdumpWidget.ui](src/widgets/HexdumpWidget.ui)
- [src/widgets/MemoryDockWidget.cpp](src/widgets/MemoryDockWidget.cpp)
- [src/widgets/MemoryDockWidget.h](src/widgets/MemoryDockWidget.h)

</details>



This document provides a comprehensive overview of Cutter's user interface components, explaining their architecture, relationships, and core functionality. It covers the widget hierarchy, primary UI components, memory-related widgets, and how these elements interact to create a cohesive reverse engineering interface.

For information on the core architecture including the CutterCore class that bridges the UI with rizin, see [Core Architecture](#2).

## Widget Hierarchy

Cutter's UI is built on a hierarchical widget system based on Qt's docking framework, allowing for a flexible and customizable interface. Understanding this hierarchy is essential for working with the UI components.

```mermaid
classDiagram
    class QDockWidget{
        +setWidget()
        +toggleViewAction()
    }
    class CutterDockWidget{
        +isVisibleToUser()
        +widgetToFocusOnRaise()
        +setTransient()
        +createRefreshDeferrer()
        +raiseMemoryWidget()
    }
    class AddressableDockWidget{
        +getSeekable()
        +updateWindowTitle()
    }
    class MemoryDockWidget{
        +getType()
        +tryRaiseMemoryWidget()
    }
    class DisassemblyWidget{
        +refreshDisasm()
        +highlightCurrentLine()
        +highlightPCLine()
    }
    class HexdumpWidget{
        +refresh()
        +updateParseWindow()
    }
    class GraphWidget{
        // Graph view implementation
    }
    class DecompilerWidget{
        // Decompiled code view
    }
    
    QDockWidget <|-- CutterDockWidget
    CutterDockWidget <|-- AddressableDockWidget
    AddressableDockWidget <|-- MemoryDockWidget
    MemoryDockWidget <|-- DisassemblyWidget
    MemoryDockWidget <|-- HexdumpWidget
    MemoryDockWidget <|-- GraphWidget
    MemoryDockWidget <|-- DecompilerWidget
```

The class hierarchy starts with Qt's `QDockWidget` as the base, with Cutter extending it with specialized behavior:

- `CutterDockWidget`: Base class for all dockable widgets in Cutter, providing common functionality like visibility tracking and refresh deferring
- `AddressableDockWidget`: Adds addressing capabilities for widgets that operate on memory locations
- `MemoryDockWidget`: Specialized for displaying memory contents in different formats
- Specific view implementations: `DisassemblyWidget`, `HexdumpWidget`, `GraphWidget`, `DecompilerWidget`

Sources: [src/widgets/CutterDockWidget.h:11-127](), [src/widgets/MemoryDockWidget.h:1-28](), [src/widgets/DisassemblyWidget.h:22-106](), [src/widgets/HexdumpWidget.h:28-86]()

## Main Window and UI Layout

The MainWindow class serves as the container for all UI components, managing the overall layout and coordination between widgets.

```mermaid
graph TD
    subgraph "Main Window"
        MainWin["MainWindow"]
        MenuBar["Menu Bar"]
        ToolBar["Main Toolbar"]
        VisNav["Visual Navigation Bar"]
        CentArea["Central Area"]
        
        subgraph "Dockable Widgets"
            MemWidgets["Memory Widgets<br>(Disassembly, Hex, Graph)"]
            InfoWidgets["Information Widgets<br>(Functions, Strings, etc.)"]
            DebugWidgets["Debug Widgets<br>(Stack, Registers, etc.)"]
        end
    end
    
    MainWin --> MenuBar
    MainWin --> ToolBar
    MainWin --> VisNav
    MainWin --> CentArea
    CentArea --> MemWidgets
    CentArea --> InfoWidgets
    CentArea --> DebugWidgets
```

### Key Components of the Main UI

1. **Menu Bar**: Contains application menus (File, Edit, View, Windows, Debug, Help)
2. **Main Toolbar**: Features navigation buttons, address input (Omnibar), and plugin tools
3. **Visual Navigation Bar**: Provides visual navigation through binary sections
4. **Docking Area**: Hosts all dockable widgets in configurable layouts
   - Memory Widgets (primary focus for analysis)
   - Information Widgets (metadata about the binary)
   - Debug Widgets (for interactive debugging)

The MainWindow manages the instantiation and layout of all these components through the `initUI()`, `initToolBar()`, and `initDocks()` methods.

Sources: [src/core/MainWindow.h:64-319](), [src/core/MainWindow.cpp:131-361](), [src/core/MainWindow.ui:1-171]()

## Memory View Widgets

Memory view widgets are specialized dock widgets that display binary content in different representations. These widgets share common functionality through the `MemoryDockWidget` base class.

```mermaid
graph TD
    subgraph "Memory Widget Architecture"
        MDW["MemoryDockWidget"]
        DisasmW["DisassemblyWidget"]
        HexW["HexdumpWidget"]
        GraphW["GraphWidget"]
        DecompW["DecompilerWidget"]
        
        MDW --> DisasmW
        MDW --> HexW
        MDW --> GraphW
        MDW --> DecompW
        
        DisasmContext["DisassemblyContextMenu"]
        DisasmEdit["DisassemblyTextEdit"]
        DisasmLeftPanel["DisassemblyLeftPanel"]
        
        DisasmW --- DisasmContext
        DisasmW --- DisasmEdit
        DisasmW --- DisasmLeftPanel
        
        HexTextView["HexWidget"]
        ParseWindow["Parse Window"]
        InfoTab["Information Tab"]
        
        HexW --- HexTextView
        HexW --- ParseWindow
        HexW --- InfoTab
    end
```

### Types of Memory Widgets

1. **DisassemblyWidget**: Displays disassembled code with syntax highlighting and jump arrows
2. **HexdumpWidget**: Shows binary data in hexadecimal format with interpretation options
3. **GraphWidget**: Visualizes control flow of functions
4. **DecompilerWidget**: Shows decompiled C-like code when available

### Common Memory Widget Features

Memory widgets share these key features through their base classes:

- **Seeking**: Navigate to specific addresses in the binary
- **Synchronization**: Optionally sync positions between different views
- **Refresh Deferring**: Optimize performance by deferring updates when not visible
- **Context Menus**: Right-click menus with context-specific actions

Sources: [src/widgets/DisassemblyWidget.cpp:26-146](), [src/widgets/HexdumpWidget.cpp:20-103](), [src/widgets/MemoryDockWidget.cpp:9-37]()

### Disassembly Widget Details

The DisassemblyWidget is a key component for reverse engineering, showing assembly instructions with rich interactive features:

1. **Main Components**:
   - `DisassemblyTextEdit`: Displays formatted assembly instructions
   - `DisassemblyLeftPanel`: Shows jump arrows and breakpoints
   - `DisassemblyContextMenu`: Provides context-specific operations

2. **Key Features**:
   - Syntax highlighting for assembly code
   - Jump visualization with arrows
   - Current line highlighting
   - PC (Program Counter) highlighting during debugging
   - In-place commenting and annotation

3. **Refresh Mechanism**: 
   - Uses deferred refreshing via `refreshDisasm()` method
   - Highlights current instruction via `highlightCurrentLine()`
   - Updates display based on cursor position and navigation

Sources: [src/widgets/DisassemblyWidget.cpp:235-323](), [src/widgets/DisassemblyWidget.h:22-106]()

### Hexdump Widget Details

The HexdumpWidget provides hexadecimal view of binary data:

1. **Main Components**:
   - `HexWidget`: Core component for displaying hex data
   - Side panel with parsing and information tabs

2. **Key Features**:
   - Multiple data interpretation modes (assembly, strings, etc.)
   - Cryptographic hash calculation (MD5, SHA1, SHA256, etc.)
   - Entropy calculation
   - Configurable endianness and architecture settings

3. **Parsing Options**:
   - Disassembly view of selected bytes
   - String interpretation
   - Various data type interpretations (bytes, words, etc.)

Sources: [src/widgets/HexdumpWidget.cpp:125-277](), [src/widgets/HexdumpWidget.h:28-86](), [src/widgets/HexdumpWidget.ui:1-375]()

## Context Menus

Context menus provide access to operations relevant to the current selection or cursor position. The most complex is the DisassemblyContextMenu.

```mermaid
graph TD
    subgraph "DisassemblyContextMenu Structure"
        ContextMenu["DisassemblyContextMenu"]
        
        subgraph "Main Menu Sections"
            Copy["Copy Options"]
            Edit["Edit Menu"]
            Add["Add Menu"]
            Set["Set As Menu"]
            Debug["Debug Menu"]
            BP["Breakpoint Menu"]
        end
        
        ContextMenu --> Copy
        ContextMenu --> Edit
        ContextMenu --> Add
        ContextMenu --> Set
        ContextMenu --> Debug
        ContextMenu --> BP
        
        subgraph "Edit Operations"
            EditInst["Edit Instruction"]
            NopInst["NOP Instruction"]
            EditBytes["Edit Bytes"]
            JmpRev["Reverse Jump"]
        end
        
        subgraph "Set As Operations"
            SetCode["Set To Code"]
            SetString["Set As String"]
            SetData["Set To Data"]
        end
        
        Edit --> EditInst
        Edit --> NopInst
        Edit --> EditBytes
        Edit --> JmpRev
        
        Set --> SetCode
        Set --> SetString
        Set --> SetData
    end
```

### DisassemblyContextMenu Features

1. **Copy Operations**:
   - Copy selected text
   - Copy address
   - Copy instruction bytes

2. **Edit Operations**:
   - Edit instructions in-place
   - Replace with NOP instructions
   - Edit raw bytes
   - Reverse conditional jumps

3. **Analysis Operations**:
   - Add/edit comments
   - Define/undefine functions
   - Rename symbols and functions
   - Change data representation

4. **Debug Operations**:
   - Set/remove breakpoints
   - Run until current position
   - Set program counter

5. **Type and Base Conversion**:
   - Change number base (hex, decimal, etc.)
   - Set processor architecture bits
   - Apply structure offset templates

Sources: [src/menus/DisassemblyContextMenu.cpp:23-166](), [src/menus/DisassemblyContextMenu.h:11-259]()

## Widget Coordination and Refresh Mechanism

Cutter employs sophisticated mechanisms to manage UI updates efficiently and coordinate between widgets.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant Widget as CutterDockWidget
    participant RefreshDeferrer
    participant CutterCore
    
    User->>MainWindow: Interact with UI
    MainWindow->>CutterCore: Request data/operation
    CutterCore-->>MainWindow: Data changed signal
    MainWindow->>Widget: Signal to refresh
    Widget->>RefreshDeferrer: attemptRefresh()
    
    alt Widget is visible
        RefreshDeferrer-->>Widget: Return true
        Widget->>Widget: Update immediately
    else Widget is not visible
        RefreshDeferrer-->>Widget: Return false
        RefreshDeferrer->>RefreshDeferrer: Store params
        Note over RefreshDeferrer: Widget becomes visible later
        RefreshDeferrer->>Widget: emit refreshNow()
        Widget->>Widget: Update with stored params
    end
```

### RefreshDeferrer System

The `RefreshDeferrer` class provides an optimization mechanism that defers UI updates when widgets are not visible:

1. **Purpose**: Avoid unnecessary processing when widgets are hidden
2. **Mechanism**:
   - Widgets call `attemptRefresh()` before performing updates
   - When visible, updates happen immediately
   - When not visible, updates are deferred until widget becomes visible
   - Parameters can be accumulated using `RefreshDeferrerAccumulator`

3. **Implementation**:
   - Each widget creates a `RefreshDeferrer` instance
   - Signals connect visibility changes to refresh events
   - Parameterized refreshes use template-based accumulators

Sources: [src/common/RefreshDeferrer.h:10-148](), [src/common/RefreshDeferrer.cpp:5-44](), [src/widgets/CutterDockWidget.h:34-64]()

## Dockable Widget System

Cutter's UI is built around a docking system that allows flexible arrangement of components:

### Key Features of CutterDockWidget

1. **Visibility Tracking**:
   - Tracks whether widget is actually visible to user
   - Optimizes refreshes based on visibility
   - Emits signals when visibility changes

2. **Focus Management**:
   - Defines which sub-widget should receive focus when raised
   - Provides navigation between widgets

3. **Transient Widgets**:
   - Option for widgets that should be deleted when closed
   - Used for temporary/additional views

4. **View Properties**:
   - Serialization of widget-specific properties
   - Allows layouts to be saved and restored

Sources: [src/widgets/CutterDockWidget.cpp:9-105](), [src/widgets/CutterDockWidget.h:11-127]()

### Memory Widget Specialization

`MemoryDockWidget` extends the base docking system with memory-specific features:

1. **Widget Type Identification**:
   - Identifies as Disassembly, Graph, Hexdump, or Decompiler
   - Used for navigation and specialized behavior

2. **Raise Mechanism**:
   - Conditional display based on content availability
   - Handles special cases like empty graphs

3. **Main Window Integration**:
   - Registers with MainWindow as current memory widget
   - Coordinates with other memory views

Sources: [src/widgets/MemoryDockWidget.h:9-28](), [src/widgets/MemoryDockWidget.cpp:9-37]()

## Data Structures for UI Components

Cutter defines several data structures to represent information displayed in UI components:

| Structure Type | Purpose | Key Fields |
|----------------|---------|------------|
| `DisassemblyLine` | Represents a line in disassembly view | `offset`, `text`, `arrow` |
| `FunctionDescription` | Information about a function | `offset`, `name`, `size`, etc. |
| `StringDescription` | Information about strings | `vaddr`, `string`, `type` |
| `FlagDescription` | Binary flags | `offset`, `size`, `name` |
| `BreakpointDescription` | Debugging breakpoints | `addr`, `type`, `enabled` |

These structures are used to pass data between the core and the UI components, providing a clean interface for displaying information.

Sources: [src/core/CutterDescriptions.h:1-370]()

## Summary

Cutter's UI components form a comprehensive and flexible interface for reverse engineering tasks through:

1. A hierarchical widget system built on Qt's docking framework
2. Specialized memory views for disassembly, hexdump, graphs, and decompiled code
3. Context-sensitive menus with rich functionality
4. Efficient refresh mechanisms that optimize performance
5. Coordinated navigation and synchronization between views

This architecture allows users to customize their workspace while providing a coherent and responsive interface for analyzing binary files.

---

# Page: Memory Visualization

# Memory Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/RefreshDeferrer.cpp](src/common/RefreshDeferrer.cpp)
- [src/common/RefreshDeferrer.h](src/common/RefreshDeferrer.h)
- [src/widgets/CutterDockWidget.cpp](src/widgets/CutterDockWidget.cpp)
- [src/widgets/CutterDockWidget.h](src/widgets/CutterDockWidget.h)
- [src/widgets/DisassemblyWidget.cpp](src/widgets/DisassemblyWidget.cpp)
- [src/widgets/DisassemblyWidget.h](src/widgets/DisassemblyWidget.h)
- [src/widgets/HexdumpWidget.cpp](src/widgets/HexdumpWidget.cpp)
- [src/widgets/HexdumpWidget.h](src/widgets/HexdumpWidget.h)
- [src/widgets/HexdumpWidget.ui](src/widgets/HexdumpWidget.ui)
- [src/widgets/MemoryDockWidget.cpp](src/widgets/MemoryDockWidget.cpp)
- [src/widgets/MemoryDockWidget.h](src/widgets/MemoryDockWidget.h)

</details>



This document explains the Memory Visualization system in Cutter, which provides users with different ways to view and interact with binary content. The system consists primarily of two widgets - the Disassembly widget and the Hexdump widget - which offer complementary views for reverse engineering. These widgets enable users to analyze the same underlying memory from different perspectives, enhancing the reverse engineering process.

For information about graph visualizations, see [Graph Visualization](#3.2).

## Widget Hierarchy

The memory visualization widgets are part of a widget inheritance hierarchy that provides common functionality:

```mermaid
graph TD
    CutterDockWidget["CutterDockWidget"] --> AddressableDockWidget["AddressableDockWidget"]
    AddressableDockWidget --> MemoryDockWidget["MemoryDockWidget"]
    MemoryDockWidget --> DisassemblyWidget["DisassemblyWidget"]
    MemoryDockWidget --> HexdumpWidget["HexdumpWidget"]
    MemoryDockWidget --> DecompilerWidget["DecompilerWidget"]
    MemoryDockWidget --> GraphWidget["GraphWidget"]
```

Sources:
- [src/widgets/CutterDockWidget.h]()
- [src/widgets/MemoryDockWidget.h]()
- [src/widgets/DisassemblyWidget.h]()
- [src/widgets/HexdumpWidget.h]()

All memory visualization widgets inherit from `MemoryDockWidget`, which defines a common interface and behavior, including:
- Seeking to memory addresses
- Synchronization with other memory widgets
- Common UI behavior

## Disassembly Widget

The Disassembly widget displays disassembled instructions from binary code. It provides a textual representation of the assembly code with syntax highlighting, control flow visualization, and interactive navigation capabilities.

### Components

```mermaid
graph TD
    DisassemblyWidget["DisassemblyWidget"] --> mDisasTextEdit["mDisasTextEdit<br>(DisassemblyTextEdit)"]
    DisassemblyWidget --> mDisasScrollArea["mDisasScrollArea<br>(DisassemblyScrollArea)"]
    DisassemblyWidget --> leftPanel["leftPanel<br>(DisassemblyLeftPanel)"]
    DisassemblyWidget --> mCtxMenu["mCtxMenu<br>(DisassemblyContextMenu)"]
    DisassemblyWidget --> disasmRefresh["disasmRefresh<br>(RefreshDeferrer)"]
```

Sources:
- [src/widgets/DisassemblyWidget.h:26-31]()
- [src/widgets/DisassemblyWidget.h:64-68]()
- [src/widgets/DisassemblyWidget.cpp:26-146]()

Key components:
- `mDisasTextEdit`: Custom QPlainTextEdit for displaying disassembly text
- `mDisasScrollArea`: Custom scroll area for controlling scrolling behavior
- `leftPanel`: Panel for displaying arrows representing jumps in the code
- `mCtxMenu`: Context menu for operations on disassembled code
- `disasmRefresh`: RefreshDeferrer for optimizing performance

### Key Features

#### Disassembly Display

The Disassembly widget displays disassembled instructions with syntax highlighting. It fetches disassembly data through CutterCore using:

```cpp
lines = Core()->disassembleLines(topOffset, maxLines);
```

The disassembly is rendered in a text edit with special formatting for addresses, opcodes, and operands. The widget manages a visible range of instructions, defined by `topOffset` and `bottomOffset`.

Sources:
- [src/widgets/DisassemblyWidget.cpp:260-266]()

#### Line Highlighting

The widget highlights lines in two primary ways:

1. Current Line: Highlights the line at the current seek address and all occurrences of the word under the cursor
2. PC Line: Highlights the line where the program counter (PC) is, which is especially useful during debugging

```cpp
void DisassemblyWidget::highlightCurrentLine();
void DisassemblyWidget::highlightPCLine();
```

Sources:
- [src/widgets/DisassemblyWidget.cpp:353-403]()
- [src/widgets/DisassemblyWidget.cpp:405-440]()

#### Navigation

Users can navigate through the disassembly using multiple methods:

- Keyboard: Arrow keys to move up/down, Page Up/Down for page navigation
- Mouse: Scrolling to navigate through instructions
- Double-click: Jump to reference addresses by double-clicking on them
- Return key: Jump to address under the cursor

```cpp
void DisassemblyWidget::moveCursorRelative(bool up, bool page);
void DisassemblyWidget::jumpToOffsetUnderCursor(const QTextCursor &cursor);
```

Sources:
- [src/widgets/DisassemblyWidget.cpp:560-620]()
- [src/widgets/DisassemblyWidget.cpp:622-626]()

#### Control Flow Visualization

The `leftPanel` visualizes control flow through arrows, showing jumps and branches in the code. This helps users understand program flow at a glance.

```cpp
class DisassemblyLeftPanel : public QFrame {
    // ...
    void paintEvent(QPaintEvent *event) override;
    // ...
};
```

The panel draws arrows for conditional and unconditional jumps, distinguishing between upward and downward jumps with different styles.

Sources:
- [src/widgets/DisassemblyWidget.cpp:810-1024]()
- [src/widgets/DisassemblyWidget.h:154-198]()

## Hexdump Widget

The Hexdump widget displays raw memory in hexadecimal format. It provides a byte-level view of the memory content with additional analysis capabilities.

### Components

```mermaid
graph TD
    HexdumpWidget["HexdumpWidget"] --> hexTextView["ui->hexTextView<br>(HexWidget)"]
    HexdumpWidget --> hexSideTab["ui->hexSideTab_2<br>(QTabWidget)"]
    HexdumpWidget --> refreshDeferrer["refreshDeferrer<br>(RefreshDeferrer)"]
    hexSideTab --> tabParsing["tabDIsasm_2<br>(Parsing Tab)"]
    hexSideTab --> tabInfo["tabHistogram_2<br>(Information Tab)"]
    tabParsing --> parseTypeComboBox["ui->parseTypeComboBox"]
    tabParsing --> parseArchComboBox["ui->parseArchComboBox"]
    tabParsing --> parseBitsComboBox["ui->parseBitsComboBox"]
    tabParsing --> parseEndianComboBox["ui->parseEndianComboBox"]
    tabParsing --> hexDisasTextEdit["ui->hexDisasTextEdit"]
    tabInfo --> bytesMD5["ui->bytesMD5"]
    tabInfo --> bytesSHA1["ui->bytesSHA1"]
    tabInfo --> bytesSHA256["ui->bytesSHA256"]
    tabInfo --> bytesCRC32["ui->bytesCRC32"]
    tabInfo --> bytesEntropy["ui->bytesEntropy"]
```

Sources:
- [src/widgets/HexdumpWidget.h:28-83]()
- [src/widgets/HexdumpWidget.cpp:20-102]()
- [src/widgets/HexdumpWidget.ui]()

Key components:
- `ui->hexTextView`: HexWidget for displaying hex data
- `ui->hexSideTab_2`: QTabWidget containing parsing and information tabs
- `refreshDeferrer`: RefreshDeferrer for optimizing performance
- Parsing components: Various combo boxes for configuring how selected data is interpreted
- Information fields: Display hash and entropy information for selected data

### Key Features

#### Hexadecimal Display

The Hexdump widget uses the HexWidget to display memory content in hexadecimal format. Users can view and select memory regions for analysis.

```cpp
void HexdumpWidget::refresh(RVA addr) {
    // ...
    ui->hexTextView->seek(addr);
    // ...
}
```

Sources:
- [src/widgets/HexdumpWidget.cpp:125-138]()

#### Parsing Options

The widget provides multiple parsing options through the `ui->parseTypeComboBox`:

| Parse Type | Description |
|------------|-------------|
| Disassembly | Show assembly instructions |
| String | Parse as string data |
| Assembler | Show assembler representation |
| C bytes | Format as C byte array |
| C half-words | Format as C 2-byte array |
| C words | Format as C 4-byte array |
| C dwords | Format as C 8-byte array |
| Python | Format as Python data |
| JSON | Format as JSON data |
| JavaScript | Format as JavaScript data |
| Yara | Format for Yara rules |

These options allow users to interpret the selected memory in different ways, providing flexibility in analysis.

Sources:
- [src/widgets/HexdumpWidget.cpp:140-158]()

#### Information Display

The Information tab displays various hash values and entropy for selected memory regions:

```cpp
void HexdumpWidget::updateParseWindow(RVA start_address, int size) {
    // ...
    // Calculate and display hashes
    digest = rz_hash_cfg_calculate_small_block_string(core->hash, "md5", block, size, &digest_size, false);
    ui->bytesMD5->setText(QString(digest));
    // Similar for SHA1, SHA256, CRC32, entropy
    // ...
}
```

This information helps users identify patterns and characteristics of the memory content, which is particularly useful for malware analysis and forensics.

Sources:
- [src/widgets/HexdumpWidget.cpp:221-276]()

#### Side Panel Toggle

The widget allows toggling the side panel on and off to maximize screen space for the hex view when needed:

```cpp
void HexdumpWidget::showSidePanel(bool show) {
    ui->hexSideTab_2->setVisible(show);
    ui->openSideViewB->setHidden(show);
    // ...
}
```

Sources:
- [src/widgets/HexdumpWidget.cpp:207-214]()

## Common Mechanisms

The memory visualization widgets share several common mechanisms that enable core functionality.

### RefreshDeferrer

The `RefreshDeferrer` class optimizes performance by deferring refreshes when a widget is not visible to the user.

```mermaid
graph TD
    Widget["Widget"] -- "attemptRefresh(params)" --> RefreshDeferrer["RefreshDeferrer"]
    RefreshDeferrer -- "If widget->isVisibleToUser(): true" --> Widget
    RefreshDeferrer -- "If !widget->isVisibleToUser(): accumulate" --> Accumulator["RefreshDeferrerAccumulator"]
    Widget -- "becameVisibleToUser() signal" --> RefreshDeferrer
    RefreshDeferrer -- "refreshNow(acc->result())" --> Widget
    Accumulator -- "result()" --> RefreshDeferrer
```

Sources:
- [src/common/RefreshDeferrer.h]()
- [src/common/RefreshDeferrer.cpp]()

The RefreshDeferrer workflow:
1. Widget attempts a refresh by calling `attemptRefresh()`
2. If the widget is visible, RefreshDeferrer returns true, and the widget performs the refresh
3. If not visible, RefreshDeferrer stores the parameters and returns false, preventing unnecessary work
4. When the widget becomes visible, RefreshDeferrer emits the `refreshNow()` signal with the accumulated parameters

This mechanism is critical for performance, especially when dealing with large binaries where refreshing the view can be computationally expensive.

### Seeking and Navigation

Both widgets implement seeking through the `CutterSeekable` interface, allowing navigation to different memory addresses:

```cpp
// Disassembly widget
connect(seekable, &CutterSeekable::seekableSeekChanged, this, &DisassemblyWidget::on_seekChanged);

// Hexdump widget
connect(seekable, &CutterSeekable::seekableSeekChanged, this, &HexdumpWidget::onSeekChanged);
```

When the user navigates to a new address, the widget updates its view to display the content at that address. The seeking mechanism also maintains a history, allowing users to navigate back and forth through previously visited addresses.

Sources:
- [src/widgets/DisassemblyWidget.cpp:150-152]()
- [src/widgets/HexdumpWidget.cpp:84]()

### Synchronization

Both widgets support synchronization with other memory widgets through the `syncAction`. When synchronized, navigating in one widget will cause other synchronized widgets to navigate to the same address.

```cpp
// Add sync action to context menu
mCtxMenu->addAction(&syncAction);

// Add sync action to hex text view
this->ui->hexTextView->addAction(&syncAction);
```

This feature enables users to view the same memory region in different representations simultaneously, which is particularly useful for complex analysis tasks.

Sources:
- [src/widgets/DisassemblyWidget.cpp:150]()
- [src/widgets/HexdumpWidget.cpp:75]()

## Widget Interaction Flow

The following diagram illustrates the interaction flow when a user navigates to a new address in a memory visualization widget:

```mermaid
sequenceDiagram
    participant User
    participant Widget as "Memory Widget"
    participant Core as "CutterCore"
    participant Rizin as "rizin Core"
    
    User->>Widget: Navigate to address
    Widget->>Core: seekable->seek(address)
    Core->>Rizin: Seek to address
    Rizin-->>Core: Return data at address
    Core-->>Widget: Emit seekableSeekChanged signal
    Widget->>Core: Request data (disassembly/hex)
    Core->>Rizin: Request data
    Rizin-->>Core: Return requested data
    Core-->>Widget: Return data
    Widget->>User: Display data
```

Sources:
- [src/widgets/DisassemblyWidget.cpp:677-707]()
- [src/widgets/HexdumpWidget.cpp:104-111]()

This flow demonstrates how the memory visualization widgets interact with the core components of Cutter to provide a responsive and informative user experience. When synchronized, multiple widgets will respond to the same seek event, each providing its own specialized view of the same memory region.

The memory visualization system in Cutter provides powerful and flexible ways to view and interact with binary content. The combination of Disassembly and Hexdump widgets offers complementary perspectives that enhance the reverse engineering process, supported by features like syntax highlighting, control flow visualization, and various parsing options.

---

# Page: Graph Visualization

# Graph Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/widgets/DisassemblerGraphView.cpp](src/widgets/DisassemblerGraphView.cpp)
- [src/widgets/DisassemblerGraphView.h](src/widgets/DisassemblerGraphView.h)
- [src/widgets/GraphView.cpp](src/widgets/GraphView.cpp)
- [src/widgets/GraphView.h](src/widgets/GraphView.h)
- [src/widgets/GraphWidget.cpp](src/widgets/GraphWidget.cpp)
- [src/widgets/GraphWidget.h](src/widgets/GraphWidget.h)
- [src/widgets/OverviewView.cpp](src/widgets/OverviewView.cpp)
- [src/widgets/OverviewView.h](src/widgets/OverviewView.h)
- [src/widgets/OverviewWidget.cpp](src/widgets/OverviewWidget.cpp)
- [src/widgets/OverviewWidget.h](src/widgets/OverviewWidget.h)

</details>



This page documents the graph visualization system in Cutter, which provides interactive control flow graph representations of disassembled code. These graphical representations help users understand program structure and code flow more intuitively than linear disassembly views. For information about the linear disassembly view, see [Memory Visualization](#3.1).

## Overview

The graph visualization system consists of several interconnected components:

1. A base graph rendering engine (`GraphView`)
2. A specialized disassembly graph renderer (`DisassemblerGraphView`)
3. A graph widget container (`GraphWidget`)
4. A graph overview/minimap system (`OverviewWidget` and `OverviewView`)

Together, these components allow users to visualize and navigate the control flow of functions in a binary.

```mermaid
flowchart TD
    subgraph "Graph Components"
        GV["GraphView<br><i>Base graph rendering</i>"]
        DGV["DisassemblerGraphView<br><i>Disassembly-specific rendering</i>"]
        GW["GraphWidget<br><i>Widget container</i>"]
        OV["OverviewView<br><i>Minimap view</i>"]
        OW["OverviewWidget<br><i>Minimap container</i>"]
    end

    subgraph "Core System"
        CC["CutterCore<br><i>Binary analysis</i>"]
        CA["CutterApplication<br><i>Main application</i>"]
    end

    subgraph "Data Structures"
        GB["GraphBlock<br><i>Node in graph</i>"]
        GE["GraphEdge<br><i>Edge in graph</i>"]
        DB["DisassemblyBlock<br><i>Code block</i>"]
        I["Instr<br><i>Instruction</i>"]
    end

    GV --> GB
    GV --> GE
    DGV --> GV
    DGV --> DB
    DGV --> I
    GW --> DGV
    OV --> GV
    OW --> OV

    DGV --> CC
    GW --> CA
```

Sources: [src/widgets/GraphView.h:30-229](), [src/widgets/DisassemblerGraphView.h:19-196](), [src/widgets/GraphWidget.h:10-38](), [src/widgets/OverviewView.h:10-147](), [src/widgets/OverviewWidget.h:10-95]()

## Core Components

### GraphView

The `GraphView` class is the foundation of the graph visualization system. It provides:

- Generic graph rendering infrastructure
- Block and edge management
- Mouse and keyboard navigation
- Zooming and panning capabilities 
- Export functionality (PNG, SVG)
- Support for different layout algorithms

```mermaid
classDiagram
    class GraphView {
        +blocks: unordered_map~ut64, GraphBlock~
        +width: int
        +height: int
        +current_scale: qreal
        +offset: QPoint
        +drawBlock(QPainter&, GraphBlock&, bool)
        +edgeConfiguration(GraphBlock&, GraphBlock*, bool)
        +blockClicked(GraphBlock&, QMouseEvent*, QPoint)
        +blockDoubleClicked(GraphBlock&, QMouseEvent*, QPoint)
        +addBlock(GraphBlock)
        +setEntry(ut64)
        +showBlock(GraphBlock&, bool)
        +computeGraphPlacement()
        +saveAsBitmap(QString, const char*, double, bool)
        +saveAsSvg(QString)
    }
    
    class GraphBlock {
        +entry: ut64
        +x: int
        +y: int
        +width: int
        +height: int
        +edges: vector~GraphEdge~
    }
    
    class GraphEdge {
        +target: ut64
        +polyline: QPolygonF
        +arrow: int
    }
    
    GraphView -- GraphBlock : contains
    GraphBlock -- GraphEdge : contains
```

Sources: [src/widgets/GraphView.h:30-229](), [src/widgets/GraphView.cpp:24-758]()

### DisassemblerGraphView

The `DisassemblerGraphView` extends `GraphView` with disassembly-specific functionality:

- Renders disassembly blocks with syntax highlighting
- Shows control flow between basic blocks (true/false branches)
- Manages token selection and highlighting
- Provides navigation shortcuts
- Supports breakpoint visualization
- Integrates with the CutterCore for disassembly data

```mermaid
classDiagram
    GraphView <|-- DisassemblerGraphView
    
    class DisassemblerGraphView {
        +disassembly_blocks: unordered_map~ut64, DisassemblyBlock~
        +currentFcnAddr: ut64
        +loadCurrentGraph()
        +drawBlock(QPainter&, GraphBlock&, bool)
        +blockClicked(GraphBlock&, QMouseEvent*, QPoint)
        +edgeConfiguration(GraphBlock&, GraphBlock*, bool)
        +blockForAddress(RVA)
        +instrForAddress(RVA)
        +takeTrue()
        +takeFalse()
        +nextInstr()
        +prevInstr()
    }
    
    class DisassemblyBlock {
        +header_text: Text
        +instrs: vector~Instr~
        +entry: ut64
        +true_path: ut64
        +false_path: ut64
        +terminal: bool
        +indirectcall: bool
    }
    
    class Instr {
        +addr: ut64
        +size: ut64
        +text: Text
        +fullText: Text
        +plainText: QString
        +contains(ut64): bool
    }
    
    class Token {
        +start: int
        +length: int
        +content: QString
        +instr: Instr*
    }
    
    DisassemblerGraphView -- DisassemblyBlock : contains
    DisassemblyBlock -- Instr : contains
    DisassemblerGraphView -- Token : uses
```

Sources: [src/widgets/DisassemblerGraphView.h:19-196](), [src/widgets/DisassemblerGraphView.cpp:33-1017]()

### Graph Widget System

The graph system is built around two main widget containers:

1. **GraphWidget**: Houses the main `DisassemblerGraphView` and provides:
   - Function signature header
   - Window management
   - Integration with the main Cutter UI

2. **OverviewWidget + OverviewView**: Provides a minimap of the main graph:
   - Scaled-down representation of the full graph
   - Visual indicator of the current viewport
   - Navigation by clicking/dragging in the overview

```mermaid
flowchart TD
    subgraph "Main Graph"
        GW["GraphWidget"] --> DGV["DisassemblerGraphView"]
        DGV --> GV["GraphView"]
    end
    
    subgraph "Overview/Minimap"
        OW["OverviewWidget"] --> OV["OverviewView"]
        OV --> GV2["GraphView"]
    end
    
    GW <--> OW : "syncs with"
    DGV <-- "sends graph data" --> OV
```

Sources: [src/widgets/GraphWidget.h:10-38](), [src/widgets/GraphWidget.cpp:7-96](), [src/widgets/OverviewWidget.h:10-95](), [src/widgets/OverviewWidget.cpp:6-177](), [src/widgets/OverviewView.h:10-147](), [src/widgets/OverviewView.cpp:10-153]()

## Graph Construction and Rendering

### Graph Construction

The graph visualization process starts when a function is selected in Cutter. Here's how the graph is constructed:

1. `DisassemblerGraphView::loadCurrentGraph()` is called when a function is selected
2. The function requests basic block information from rizin via `CutterCore`
3. For each basic block:
   - The block addresses and successor blocks are retrieved
   - Instructions are disassembled using rizin
   - Control flow information (true/false branches) is extracted
4. Graph blocks are created and added to the graph
5. `computeGraphPlacement()` determines the layout of blocks

```mermaid
sequenceDiagram
    participant User
    participant DGV as DisassemblerGraphView
    participant CC as CutterCore
    participant RZ as rizin

    User->>DGV: Select function
    DGV->>CC: Get function at address
    CC->>RZ: Request function details
    RZ-->>CC: Return function details
    CC-->>DGV: Return function object
    
    DGV->>CC: Get basic blocks
    CC->>RZ: Request basic blocks
    RZ-->>CC: Return basic blocks
    CC-->>DGV: Return basic blocks
    
    loop For each basic block
        DGV->>CC: Get disassembly
        CC->>RZ: Disassemble block
        RZ-->>CC: Return disassembled instructions
        CC-->>DGV: Return formatted instructions
        DGV->>DGV: Create DisassemblyBlock
        DGV->>DGV: Add GraphBlock
    end
    
    DGV->>DGV: computeGraphPlacement()
    DGV->>DGV: refreshView()
```

Sources: [src/widgets/DisassemblerGraphView.cpp:170-325]()

### Block Structure

Graph blocks represent basic blocks in the disassembled function. Each block contains:

- Entry address (`entry`)
- Position and dimensions (`x`, `y`, `width`, `height`) 
- List of outgoing edges (`edges`)
- Visual representation data:
  - For `DisassemblerGraphView`: disassembly instructions, syntax highlighting, branch information
  - For `OverviewView`: simplified block representation

```
┌───────────────────────────────┐
│ Function Header               │
├───────────────────────────────┤
│ Instruction 1                 │
│ Instruction 2                 │
│ ...                           │
│ Instruction n                 │
└───┬────────────────────┬──────┘
    │                    │
    ▼                    ▼
True Branch         False Branch
```

Sources: [src/widgets/DisassemblerGraphView.h:80-89](), [src/widgets/GraphView.h:39-40]()

### Rendering Pipeline

The rendering process is split into multiple phases:

1. **Graph Computation**:
   - Basic blocks are extracted from the function
   - Control flow edges are determined
   - Layout algorithm calculates positions

2. **Cache Creation**:
   - A cached representation of the graph is created for performance
   - The `paintGraphCache()` method renders blocks to an offscreen buffer

3. **Block Rendering**:
   - Each block is drawn with `drawBlock()`
   - Disassembly with syntax highlighting is rendered
   - Edge lines are drawn with appropriate styling for control flow type

4. **View Presentation**:
   - The cached rendering is displayed with appropriate viewport transformations
   - The overview (if visible) shows a minimap of the entire graph

```mermaid
flowchart TD
    FC["Function Changed"] --> LGCG["loadCurrentGraph()"]
    LGCG --> GBDB["Get basic blocks<br>from CutterCore"]
    GBDB --> CBL["Create blocks<br>and edges"]
    CBL --> CGP["computeGraphPlacement()<br>Apply layout algorithm"]
    CGP --> CCD["setCacheDirty()<br>Invalidate cache"]
    
    PE["Paint Event"] --> CD{"Is cache<br>dirty?"}
    CD -->|Yes| PGC["paintGraphCache()"]
    PGC --> DBL["For each block:<br>drawBlock()"]
    DBL --> DEL["For each edge:<br>draw edge lines"]
    CD -->|No| DFB["Draw from<br>cached buffer"]
    DEL --> DFB
    
    UM["User Mouse/Key<br>Interaction"] --> VO["Update<br>viewOffset"]
    VO --> CVO["clampViewOffset()"]
    CVO --> UVP["Update viewport"]
```

Sources: [src/widgets/GraphView.cpp:207-322](), [src/widgets/DisassemblerGraphView.cpp:367-509]()

## User Interaction

### Navigation

The graph view supports multiple navigation methods:

1. **Mouse Navigation**:
   - Click on a block to select it
   - Drag to pan the view
   - Double-click to follow references
   - Mouse wheel to scroll

2. **Keyboard Navigation**:
   - Arrow keys to pan
   - `T` key to follow the true branch
   - `F` key to follow the false branch
   - `J`/`K` keys to navigate to next/previous instruction
   - `Esc` to navigate back

3. **Overview Navigation**:
   - Click or drag in the overview to navigate to different parts of the graph
   - Rectangle shows the current viewport

Sources: [src/widgets/DisassemblerGraphView.cpp:65-87](), [src/widgets/GraphView.cpp:635-757]()

### Edge Representation

Edges between blocks represent control flow and are styled differently based on their type:

- True branches (condition met)
- False branches (condition not met)
- Unconditional jumps

Each edge is drawn with an arrow indicating the direction of control flow.

```mermaid
flowchart TD
    A["Block A<br>if (condition)"] -->|"True branch"| B["Block B<br>then clause"]
    A -->|"False branch"| C["Block C<br>else clause"]
    B --> D["Block D<br>continue"]
    C --> D
    E["Block E<br>unconditional jump"] -->|"Jump"| F["Block F<br>target"]
```

Sources: [src/widgets/DisassemblerGraphView.cpp:511-534](), [src/widgets/GraphView.cpp:324-415]()

### Context Menu and Highlighting

The graph view provides context menus for blocks and instructions:

- Block highlighting for visual tracking
- Instruction highlighting
- Export options
- Navigation options
- Cross-references

Additionally, the system supports:

- Highlighting tokens under cursor
- Highlighting breakpoints
- Highlighting the current instruction

Sources: [src/widgets/DisassemblerGraphView.cpp:90-142](), [src/widgets/DisassemblerGraphView.cpp:883-902]()

## Graph Layouts

The graph visualization system supports multiple layout algorithms:

| Layout Type | Description | Implementation |
|-------------|-------------|----------------|
| Grid        | Simple grid-based layout with variants (narrow, medium, wide) | GraphGridLayout |
| Horizontal  | Adaptation of other layouts for horizontal display | GraphHorizontalAdapter |
| Graphviz    | External graphviz layouts (when enabled): <br>- Ortho<br>- Polyline<br>- SFDP<br>- Neato<br>- TwoPi<br>- Circo | GraphvizLayout |

Layout algorithms determine how blocks are positioned to create readable graphs with minimal edge crossings.

```mermaid
flowchart TD
    subgraph "GraphLayout System"
        GL["GraphLayout<br><i>Abstract base</i>"]
        GGL["GraphGridLayout<br><i>Grid-based layouts</i>"]
        GHA["GraphHorizontalAdapter<br><i>Horizontal orientation</i>"]
        GVL["GraphvizLayout<br><i>External layout engine</i>"]
    end
    
    GL <|-- GGL
    GL <|-- GVL
    GL <|-- GHA
    
    GV["GraphView"] --> GL : uses
    
    GV -.-> ML["makeGraphLayout()"]
    ML --> GGL
    ML --> GVL
    ML --> GHA
```

Sources: [src/widgets/GraphView.cpp:533-610]()

## Integration with Overview

The graph overview (minimap) provides a zoomed-out view of the entire graph:

1. `OverviewWidget` contains an `OverviewView` which extends `GraphView`
2. The overview displays a simplified version of the main graph
3. A rectangle in the overview indicates the current viewport in the main graph
4. Clicking or dragging in the overview navigates the main graph
5. The overview is synchronized with the main graph when:
   - The graph content changes
   - The viewport changes
   - The zoom level changes

```mermaid
sequenceDiagram
    participant GW as GraphWidget
    participant DGV as DisassemblerGraphView
    participant OW as OverviewWidget
    participant OV as OverviewView
    
    GW->>OW: setTargetGraphWidget(this)
    OW->>DGV: Connect signals (viewRefreshed, etc.)
    DGV->>OW: viewRefreshed()
    OW->>DGV: getBlocks(), getEdgeConfigurations()
    OW->>OV: setData(width, height, blocks, edges)
    OV->>OV: refreshView()
    
    DGV->>OW: viewOffsetChanged()
    OW->>OV: updateRangeRect()
    
    Note over OV: User clicks in overview
    OV->>OW: mouseMoved()
    OW->>DGV: setViewOffset(newOffset)
```

Sources: [src/widgets/OverviewWidget.cpp:6-177](), [src/widgets/OverviewView.cpp:10-153]()

## Conclusion

The graph visualization system in Cutter provides an interactive way to explore program control flow. It combines efficient rendering techniques with intuitive navigation to help users understand program structure. The system is highly customizable through different layout algorithms and integrates tightly with Cutter's core analysis capabilities.

---

# Page: Binary Information Widgets

# Binary Information Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/BugReporting.cpp](src/common/BugReporting.cpp)
- [src/core/CutterCommon.h](src/core/CutterCommon.h)
- [src/dialogs/VersionInfoDialog.cpp](src/dialogs/VersionInfoDialog.cpp)
- [src/tools/basefind/BaseFindDialog.cpp](src/tools/basefind/BaseFindDialog.cpp)
- [src/tools/basefind/BaseFindDialog.h](src/tools/basefind/BaseFindDialog.h)
- [src/tools/basefind/BaseFindSearchDialog.cpp](src/tools/basefind/BaseFindSearchDialog.cpp)
- [src/widgets/CommentsWidget.cpp](src/widgets/CommentsWidget.cpp)
- [src/widgets/Dashboard.cpp](src/widgets/Dashboard.cpp)
- [src/widgets/Dashboard.h](src/widgets/Dashboard.h)
- [src/widgets/Dashboard.ui](src/widgets/Dashboard.ui)
- [src/widgets/EntrypointWidget.cpp](src/widgets/EntrypointWidget.cpp)
- [src/widgets/ExportsWidget.cpp](src/widgets/ExportsWidget.cpp)
- [src/widgets/ExportsWidget.h](src/widgets/ExportsWidget.h)
- [src/widgets/FlagsWidget.cpp](src/widgets/FlagsWidget.cpp)
- [src/widgets/FlagsWidget.h](src/widgets/FlagsWidget.h)
- [src/widgets/FlagsWidget.ui](src/widgets/FlagsWidget.ui)
- [src/widgets/ImportsWidget.cpp](src/widgets/ImportsWidget.cpp)
- [src/widgets/ImportsWidget.h](src/widgets/ImportsWidget.h)
- [src/widgets/ListDockWidget.h](src/widgets/ListDockWidget.h)
- [src/widgets/RelocsWidget.cpp](src/widgets/RelocsWidget.cpp)
- [src/widgets/RelocsWidget.h](src/widgets/RelocsWidget.h)
- [src/widgets/ResourcesWidget.h](src/widgets/ResourcesWidget.h)
- [src/widgets/SectionsWidget.cpp](src/widgets/SectionsWidget.cpp)
- [src/widgets/SectionsWidget.h](src/widgets/SectionsWidget.h)
- [src/widgets/StringsWidget.cpp](src/widgets/StringsWidget.cpp)
- [src/widgets/StringsWidget.h](src/widgets/StringsWidget.h)
- [src/widgets/StringsWidget.ui](src/widgets/StringsWidget.ui)
- [src/widgets/SymbolsWidget.cpp](src/widgets/SymbolsWidget.cpp)
- [src/widgets/VTablesWidget.cpp](src/widgets/VTablesWidget.cpp)
- [src/widgets/VTablesWidget.h](src/widgets/VTablesWidget.h)

</details>



Binary Information Widgets in Cutter provide detailed views of various aspects of the analyzed binary file. These widgets allow users to examine and navigate through structural elements such as sections, strings, imports, exports, symbols, flags, and more. Each widget specializes in presenting specific binary metadata in an organized and interactive manner.

For information about navigating and working with these binary elements, see [Navigation Components](#3.4).

## Overview

Binary Information Widgets serve as the primary interfaces for exploring and understanding the structure of binary files loaded in Cutter. They extract and display information from the rizin core, presenting it in interactive tables and visualizations that help reverse engineers analyze binaries effectively.

```mermaid
graph TD
    subgraph "Binary Information Widgets"
        Dashboard["Dashboard<br><i>General binary overview</i>"]
        Sections["SectionsWidget<br><i>File sections</i>"]
        Strings["StringsWidget<br><i>Text strings</i>"]
        Symbols["SymbolsWidget<br><i>Symbol table</i>"]
        Imports["ImportsWidget<br><i>Imported functions</i>"]
        Exports["ExportsWidget<br><i>Exported functions</i>"]
        Flags["FlagsWidget<br><i>Named memory addresses</i>"]
        Relocs["RelocsWidget<br><i>Relocations</i>"]
        VTables["VTablesWidget<br><i>Virtual tables</i>"]
        Comments["CommentsWidget<br><i>User comments</i>"]
        Entrypoint["EntrypointWidget<br><i>Entry points</i>"]
        Resources["ResourcesWidget<br><i>Binary resources</i>"]
    end

    CutterCore["CutterCore<br><i>Bridge to rizin</i>"]
    
    CutterCore --> Dashboard
    CutterCore --> Sections
    CutterCore --> Strings
    CutterCore --> Symbols
    CutterCore --> Imports
    CutterCore --> Exports
    CutterCore --> Flags
    CutterCore --> Relocs
    CutterCore --> VTables
    CutterCore --> Comments
    CutterCore --> Entrypoint
    CutterCore --> Resources
```

Sources: 
- [src/widgets/Dashboard.cpp:1-234]()
- [src/widgets/SectionsWidget.cpp:1-523]()
- [src/widgets/StringsWidget.cpp:1-275]()
- [src/widgets/ImportsWidget.cpp:1-193]()
- [src/widgets/ExportsWidget.cpp:1-164]()
- [src/widgets/SymbolsWidget.cpp:1-146]()
- [src/widgets/FlagsWidget.cpp:1-284]()
- [src/widgets/RelocsWidget.cpp:1-149]()
- [src/widgets/VTablesWidget.cpp:1-203]()
- [src/widgets/CommentsWidget.cpp:1-312]()

## Architecture and Common Patterns

Binary Information Widgets share common architectural patterns and inheritance hierarchies. Most widgets inherit from either `CutterDockWidget` directly or `ListDockWidget` (which itself extends `CutterDockWidget`).

```mermaid
classDiagram
    class CutterDockWidget {
        +MainWindow* main
        +setupUI()
    }
    
    class ListDockWidget {
        +QTreeView* treeView
        +setModels()
        +showCount()
    }
    
    class AddressableItemModel~T~ {
        +RVA address(QModelIndex)
        +QString name(QModelIndex)
    }
    
    class AddressableFilterProxyModel {
        +filterAcceptsRow()
        +lessThan()
    }
    
    CutterDockWidget <|-- ListDockWidget
    CutterDockWidget <|-- Dashboard
    CutterDockWidget <|-- StringsWidget
    
    ListDockWidget <|-- SectionsWidget
    ListDockWidget <|-- ImportsWidget
    ListDockWidget <|-- ExportsWidget
    ListDockWidget <|-- SymbolsWidget
    ListDockWidget <|-- FlagsWidget
    ListDockWidget <|-- RelocsWidget
    ListDockWidget <|-- CommentsWidget
    
    AddressableItemModel <|-- StringsModel
    AddressableItemModel <|-- SectionsModel
    AddressableItemModel <|-- ImportsModel
    AddressableItemModel <|-- ExportsModel
    AddressableItemModel <|-- SymbolsModel
    AddressableItemModel <|-- FlagsModel
    AddressableItemModel <|-- RelocsModel
```

Sources:
- [src/widgets/ListDockWidget.h:1-51]()
- [src/widgets/SectionsWidget.h:1-213]()
- [src/widgets/StringsWidget.h:1-99]()
- [src/widgets/ImportsWidget.h:1-114]()
- [src/widgets/Dashboard.h:1-42]()

Each Binary Information Widget typically follows the Model-View-Proxy pattern:

1. **Model**: Inherits from `AddressableItemModel` and contains the data from rizin
2. **Proxy Model**: Implements filtering and sorting (usually inherits from `AddressableFilterProxyModel`)
3. **View**: Uses Qt's `QTreeView` or a custom tree view to display the data

This pattern enables consistent functionality across widgets while allowing for specialized behavior where needed.

## Dashboard Widget

The Dashboard widget provides a comprehensive overview of the loaded binary file, displaying general properties and statistics.

![Dashboard Widget](dashboard.png)

The Dashboard is structured into several information sections:

1. **Basic Info**: File name, format, type, size, architecture, etc.
2. **Security Features**: Canary, NX bit, PIC/PIE, relocations, etc.
3. **Analysis Statistics**: Functions, strings, symbols, imports, code coverage, etc.
4. **Libraries**: List of libraries used by the binary
5. **File Hashes**: MD5, SHA1, SHA256, etc.

The Dashboard also provides buttons to view certificate information and version info when available.

```mermaid
graph TD
    subgraph "Dashboard Widget Components"
        FileInfo["File Info Section<br>name, format, type, etc."]
        SecurityFeatures["Security Features<br>canary, NX, PIC, etc."]
        Statistics["Analysis Statistics<br>functions, strings, symbols"]
        Libraries["Libraries<br>dependencies"]
        Hashes["File Hashes<br>MD5, SHA1, SHA256"]
        CertButton["Certificate Button"]
        VersionButton["Version Info Button"]
    end
    
    Dashboard --> FileInfo
    Dashboard --> SecurityFeatures
    Dashboard --> Statistics
    Dashboard --> Libraries
    Dashboard --> Hashes
    Dashboard --> CertButton
    Dashboard --> VersionButton
    
    CertButton --> CertificateDialog
    VersionButton --> VersionInfoDialog
```

Sources:
- [src/widgets/Dashboard.cpp:32-157]()
- [src/widgets/Dashboard.h:20-40]()
- [src/widgets/Dashboard.ui:1-1037]()
- [src/dialogs/VersionInfoDialog.cpp:1-239]()

Key implementation details:
- The `updateContents()` method (lines 32-157 in Dashboard.cpp) refreshes all information from the core
- Hash information is dynamically created at runtime
- The Dashboard connects to Core's `refreshAll` signal to update when needed

## Sections Widget

The Sections widget displays information about the sections in the binary file (e.g., .text, .data, .bss) and provides visualizations for navigating them.

![Sections Widget](sections.png)

The Sections widget has three main components:
1. **Sections Table**: Lists all sections with their properties
2. **Raw Address Visualization**: Shows sections based on physical layout
3. **Virtual Address Visualization**: Shows sections based on virtual memory layout

```mermaid
graph TD
    subgraph "Sections Widget Components"
        SectionsTable["Sections Table<br>name, address, size, permissions"]
        RAV["Raw Address Visualization"]
        VAV["Virtual Address Visualization"]
    end
    
    SectionsWidget --> SectionsTable
    SectionsWidget --> RAV
    SectionsWidget --> VAV
    
    SectionsModel --> SectionsTable
    
    RAV --> AddrDockScene
    VAV --> AddrDockScene
    
    AddrDockScene --> SeekOperation["Seek to Address on Click"]
```

Sources:
- [src/widgets/SectionsWidget.cpp:16-513]()
- [src/widgets/SectionsWidget.h:29-211]()

Key implementation details:
- The table and visualizations are connected - clicking a visualization area seeks to that address
- The `SectionsModel` class (lines 16-126 in SectionsWidget.cpp) handles section data
- Two specialized dock widgets (`RawAddrDock` and `VirtualAddrDock`) provide visualizations
- The address visualizations show colored blocks representing sections proportional to their size
- An indicator shows the current position in both visualizations

## Strings Widget

The Strings widget displays strings extracted from the binary file, allowing filtering, navigation, and analysis.

![Strings Widget](strings.png)

The Strings widget features:
1. **Strings Table**: Shows strings with their addresses, types, lengths, and sections
2. **Section Filter**: Filters strings by the section they belong to
3. **Search Filter**: Allows searching for specific string content

```mermaid
graph TD
    subgraph "Strings Widget Components"
        StringsTable["Strings Table<br>address, string, type, length"]
        SectionFilter["Section Filter Combo"]
        SearchFilter["Search Filter"]
    end
    
    StringsWidget --> StringsTable
    StringsWidget --> SectionFilter
    StringsWidget --> SearchFilter
    
    StringsModel --> StringsTable
    
    SectionFilter --> StringsProxyModel
    SearchFilter --> StringsProxyModel
    
    StringsProxyModel --> StringsTable
    
    StringsTask["StringsTask<br>Async string extraction"] --> StringsModel
```

Sources:
- [src/widgets/StringsWidget.cpp:12-275]()
- [src/widgets/StringsWidget.h:23-99]()
- [src/widgets/StringsWidget.ui:1-101]()

Key implementation details:
- Strings are extracted asynchronously using a `StringsTask`
- The `StringsModel` class (lines 12-97 in StringsWidget.cpp) provides data to the view
- The `StringsProxyModel` (lines 99-155) handles filtering by section and search terms
- The widget offers quick ways to copy strings and navigate to their locations
- It connects to Core's signals to refresh when the binary changes

## Imports Widget

The Imports widget displays all imported functions from external libraries used by the binary.

![Imports Widget](imports.png)

The Imports widget shows:
1. **Function addresses**: Where each import is located
2. **Names**: Function names and library names
3. **Types**: Import types (e.g., function, object)
4. **Safety information**: Highlights potentially unsafe API calls

```mermaid
graph TD
    subgraph "Imports Widget Components"
        ImportsTable["Imports Table<br>address, type, safety, library, name"]
        FilterBar["Quick Filter Bar"]
    end
    
    ImportsWidget --> ImportsTable
    ImportsWidget --> FilterBar
    
    ImportsModel --> ImportsTable
    FilterBar --> ImportsProxyModel
    ImportsProxyModel --> ImportsTable
    
    UnsafeHighlighting["Unsafe Function Highlighting"] --> ImportsTable
```

Sources:
- [src/widgets/ImportsWidget.cpp:12-193]()
- [src/widgets/ImportsWidget.h:21-114]()

Key implementation details:
- Uses a regular expression to identify potentially unsafe functions (lines 28-55 in ImportsWidget.h)
- The model uses color to highlight unsafe functions
- Imports at offset 0 (filled at runtime) are displayed in a different color
- The widget sorts by library name by default to group related imports

## Exports Widget

The Exports widget shows functions and data exported by the binary for use by other programs.

![Exports Widget](exports.png)

The Exports widget displays:
1. **Export addresses**: Where each export is located
2. **Size**: Size of the exported function/data
3. **Type**: Export type
4. **Name**: Export name

```mermaid
graph TD
    subgraph "Exports Widget Components"
        ExportsTable["Exports Table<br>address, size, type, name"]
        FilterBar["Quick Filter Bar"]
    end
    
    ExportsWidget --> ExportsTable
    ExportsWidget --> FilterBar
    
    ExportsModel --> ExportsTable
    FilterBar --> ExportsProxyModel
    ExportsProxyModel --> ExportsTable
```

Sources:
- [src/widgets/ExportsWidget.cpp:9-164]()
- [src/widgets/ExportsWidget.h:21-83]()

## Flags Widget

The Flags widget displays named memory locations (flags) in the binary, which can represent functions, strings, or other points of interest.

![Flags Widget](flags.png)

The Flags widget features:
1. **Flags Table**: Shows flags with addresses, sizes, and names
2. **Flagspace Filter**: Filters flags by category (e.g., functions, strings, sections)
3. **Search Filter**: Allows searching for specific flag names

```mermaid
graph TD
    subgraph "Flags Widget Components"
        FlagsTable["Flags Table<br>address, size, name, comments"]
        FlagspaceFilter["Flagspace Combo"]
        SearchFilter["Search Filter"]
    end
    
    FlagsWidget --> FlagsTable
    FlagsWidget --> FlagspaceFilter
    FlagsWidget --> SearchFilter
    
    FlagsModel --> FlagsTable
    
    FlagspaceFilter --> FlagsModel
    SearchFilter --> FlagsProxyModel
    
    FlagsProxyModel --> FlagsTable
    
    FlagsTable --> ContextMenu["Context Menu<br>Rename, Delete, etc."]
```

Sources:
- [src/widgets/FlagsWidget.cpp:13-284]()
- [src/widgets/FlagsWidget.h:20-93]()
- [src/widgets/FlagsWidget.ui:1-130]()

Key implementation details:
- Supports renaming and deleting flags through a context menu
- Groups flags by flagspaces, which are categories like "sections", "functions", etc.
- Connects to Core's `flagsChanged` signal to update when flags are modified

## Symbols Widget

The Symbols widget displays symbols from the binary's symbol table, including both imported and defined symbols.

![Symbols Widget](symbols.png)

The Symbols widget shows:
1. **Symbol addresses**: Where each symbol is located
2. **Type**: Symbol type and binding information
3. **Name**: Symbol name

```mermaid
graph TD
    subgraph "Symbols Widget Components"
        SymbolsTable["Symbols Table<br>address, type, name, comment"]
        FilterBar["Quick Filter Bar"]
    end
    
    SymbolsWidget --> SymbolsTable
    SymbolsWidget --> FilterBar
    
    SymbolsModel --> SymbolsTable
    FilterBar --> SymbolsProxyModel
    SymbolsProxyModel --> SymbolsTable
```

Sources:
- [src/widgets/SymbolsWidget.cpp:8-146]()

## Relocs Widget

The Relocs widget shows relocations in the binary, which are references that need to be adjusted when the binary is loaded.

![Relocs Widget](relocs.png)

The Relocs widget displays:
1. **Relocation addresses**: Where each relocation is located
2. **Type**: Relocation type
3. **Name**: Symbol name associated with the relocation

```mermaid
graph TD
    subgraph "Relocs Widget Components"
        RelocsTable["Relocations Table<br>address, type, name, comment"]
        FilterBar["Quick Filter Bar"]
    end
    
    RelocsWidget --> RelocsTable
    RelocsWidget --> FilterBar
    
    RelocsModel --> RelocsTable
    FilterBar --> RelocsProxyModel
    RelocsProxyModel --> RelocsTable
```

Sources:
- [src/widgets/RelocsWidget.cpp:9-149]()
- [src/widgets/RelocsWidget.h:15-70]()

## VTables Widget

The VTables widget displays virtual tables used for C++ polymorphism in the binary.

![VTables Widget](vtables.png)

The VTables widget has a hierarchical structure:
1. **VTable list**: Shows all virtual tables with their addresses
2. **Method list**: For each VTable, shows the methods it contains

```mermaid
graph TD
    subgraph "VTables Widget Components"
        VTablesTree["VTables Tree<br>vtables with methods"]
        FilterBar["Quick Filter Bar"]
    end
    
    VTablesWidget --> VTablesTree
    VTablesWidget --> FilterBar
    
    VTableModel --> VTablesTree
    FilterBar --> VTableSortFilterProxyModel
    VTableSortFilterProxyModel --> VTablesTree
    
    VTablesTree --> DoubleClickHandler["DoubleClick<br>Jump to address"]
```

Sources:
- [src/widgets/VTablesWidget.cpp:10-203]()
- [src/widgets/VTablesWidget.h:20-76]()

Key implementation details:
- Uses a tree structure to show VTables and their methods
- Double-clicking an item navigates to its address
- Uses specialized sorting and filtering that preserves the parent-child relationship

## Comments Widget

The Comments widget shows user-created comments in the binary, organized by function.

![Comments Widget](comments.png)

The Comments widget features:
1. **Comments Table**: Shows all comments with their addresses
2. **View Modes**: Horizontal (flat) or Vertical (nested by function)

```mermaid
graph TD
    subgraph "Comments Widget Components"
        CommentsView["Comments View<br>address, function, comment"]
        ViewToggle["View Mode Toggle<br>Horizontal/Vertical"]
        FilterBar["Quick Filter Bar"]
    end
    
    CommentsWidget --> CommentsView
    CommentsWidget --> ViewToggle
    CommentsWidget --> FilterBar
    
    CommentsModel --> CommentsView
    ViewToggle --> CommentsModel
    FilterBar --> CommentsProxyModel
    CommentsProxyModel --> CommentsView
```

Sources:
- [src/widgets/CommentsWidget.cpp:10-312]()

Key implementation details:
- Can display comments in a flat list or grouped by function
- Updates when comments are added or modified through Core's `commentsChanged` signal
- Supports filtering in the horizontal mode

## Common Data Flow

All Binary Information Widgets follow a similar data flow pattern for retrieving and displaying information:

```mermaid
sequenceDiagram
    participant User
    participant Widget as Binary Information Widget
    participant Model as Widget Model
    participant Proxy as Filter Proxy Model
    participant Core as CutterCore
    participant Rizin as Rizin Core
    
    User->>Widget: Open widget
    Widget->>Core: Request data (e.g., getAllStrings)
    Core->>Rizin: Execute commands
    Rizin-->>Core: Return results
    Core-->>Widget: Return processed data
    Widget->>Model: Set data
    Model-->>Proxy: Data flows through proxy
    Proxy-->>Widget: Filtered/sorted data displayed
    
    User->>Widget: Apply filter
    Widget->>Proxy: Update filter
    Proxy-->>Widget: Update view
    
    User->>Widget: Click item
    Widget->>Core: seekAndShow(address)
    Core->>Rizin: Seek to address
    Core-->>Widget: Update UI
```

Sources:
- [src/widgets/StringsWidget.cpp:226-262]()
- [src/widgets/SectionsWidget.cpp:252-271]()
- [src/widgets/Dashboard.cpp:32-157]()

## Summary

Binary Information Widgets are essential components in Cutter that provide detailed insights into different aspects of binary files. They share common design patterns and behaviors while specializing in presenting specific types of binary metadata. These widgets collectively enable reverse engineers to understand binary structure, identify points of interest, and navigate effectively through the analysis process.

Most Binary Information Widgets provide:
1. A tabular view of specific binary elements
2. Filtering and searching capabilities
3. Navigation to addresses on click/double-click
4. Automatic updates when binary analysis changes
5. Specialized visualizations where appropriate

Understanding these widgets and how they present binary information is crucial for effective reverse engineering with Cutter.

---

# Page: Navigation Components

# Navigation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/DecompilerHighlighter.cpp](src/common/DecompilerHighlighter.cpp)
- [src/core/RizinCpp.cpp](src/core/RizinCpp.cpp)
- [src/core/RizinCpp.h](src/core/RizinCpp.h)
- [src/dialogs/XrefsDialog.cpp](src/dialogs/XrefsDialog.cpp)
- [src/dialogs/XrefsDialog.h](src/dialogs/XrefsDialog.h)
- [src/dialogs/XrefsDialog.ui](src/dialogs/XrefsDialog.ui)
- [src/menus/AddressableItemContextMenu.cpp](src/menus/AddressableItemContextMenu.cpp)
- [src/menus/AddressableItemContextMenu.h](src/menus/AddressableItemContextMenu.h)
- [src/widgets/VisualNavbar.cpp](src/widgets/VisualNavbar.cpp)
- [src/widgets/VisualNavbar.h](src/widgets/VisualNavbar.h)

</details>



This page documents the key navigation components in Cutter that allow users to navigate efficiently through binary files during reverse engineering. The primary components covered are the Visual Navigation Bar and the Cross-References Dialog, which provide graphical and relational navigation mechanisms respectively.

For information about binary information widgets like Dashboard and Functions, see [Binary Information Widgets](#3.3).

## Overview

Cutter provides several specialized navigation components to help users move through and understand the structure of the binary being analyzed:

1. **Visual Navigation Bar** - A graphical overview of the entire binary that allows quick navigation
2. **Cross-References (Xrefs) Dialog** - Shows relationships between code/data locations
3. **Address-based Navigation** - Context menu options for navigation between related elements

These components work together to provide a comprehensive navigation system for reverse engineering workflows.

```mermaid
graph TD
    subgraph "Navigation Components"
        VisualNavbar["VisualNavbar<br><i>Visual binary overview</i>"]
        XrefsDialog["XrefsDialog<br><i>Cross-reference navigator</i>"]
        AddressableMenu["AddressableItemContextMenu<br><i>Context-sensitive navigation</i>"]
    end

    subgraph "Core Systems"
        CutterCore["CutterCore<br><i>Binary analysis engine</i>"]
    end

    subgraph "User Flow"
        SeekAction["Seek to address"]
        XrefAction["Show cross-references"]
        VisualNav["Navigate graphically"]
    end

    XrefsDialog -->|"queries data"| CutterCore
    VisualNavbar -->|"queries stats"| CutterCore
    AddressableMenu -->|"triggers"| XrefsDialog
    
    VisualNav -->|"uses"| VisualNavbar
    XrefAction -->|"opens"| XrefsDialog
    VisualNavbar -->|"generates"| SeekAction
    XrefsDialog -->|"generates"| SeekAction
```

Sources: [src/widgets/VisualNavbar.h](), [src/dialogs/XrefsDialog.h](), [src/menus/AddressableItemContextMenu.h]()

## Visual Navigation Bar

The Visual Navigation Bar provides a compact overview of the entire binary file, allowing quick navigation to different regions and visualization of the binary's structure.

### Architecture and Implementation

The `VisualNavbar` is implemented as a QToolBar containing a QGraphicsView that provides a visual representation of the binary's contents. It displays different types of regions (code, strings, symbols) using different visual styles.

```mermaid
classDiagram
    class VisualNavbar {
        -QGraphicsView* graphicsView
        -QGraphicsScene* graphicsScene
        -QGraphicsRectItem* seekGraphicsItem
        -QGraphicsRectItem* PCGraphicsItem
        -XToAddress[] xToAddress
        +fetchStats()
        +updateGraphicsScene()
        +drawSeekCursor()
        +drawPCCursor()
        +localXToAddress(double)
    }
    
    class XToAddress {
        +double x_start
        +double x_end
        +RVA address_from
        +RVA address_to
    }
    
    VisualNavbar *-- XToAddress : contains
    
    VisualNavbar --> "1" QGraphicsView : contains
    VisualNavbar --> "1" QGraphicsScene : manages
```

Sources: [src/widgets/VisualNavbar.h:16-64](), [src/widgets/VisualNavbar.cpp:19-74]()

### Functionality and Data Flow

The Visual Navigation Bar operates by:

1. Fetching binary statistics from rizin via `rz_core_analysis_get_stats()`
2. Creating a graphical representation of the binary showing different data types
3. Mapping screen coordinates to memory addresses using the `XToAddress` struct
4. Displaying cursors for the current seek position and program counter
5. Providing tooltips with address information and section names

```mermaid
sequenceDiagram
    participant User
    participant VNB as VisualNavbar
    participant Core as CutterCore
    participant Rizin as rizin

    User->>VNB: Click on visual area
    VNB->>VNB: localXToAddress()
    VNB->>Core: seek(address)
    Core->>Rizin: rz_core_seek()
    
    VNB->>VNB: mouseMoveEvent()
    VNB->>VNB: toolTipForAddress()
    VNB->>User: Show tooltip with address info
    
    Core->>VNB: seekChanged signal
    VNB->>VNB: drawSeekCursor()
```

Sources: [src/widgets/VisualNavbar.cpp:110-147](), [src/widgets/VisualNavbar.cpp:277-301]()

### Visual Representation

The Visual Navigation Bar represents different data types in the binary using different visual styles:

| Data Type | Visual Representation | Description |
|-----------|------------------------|------------|
| Code      | Code-colored blocks    | Functions and code sections |
| Strings   | String-colored blocks  | String data in the binary |
| Symbols   | Symbol-colored blocks  | Named symbols and exported functions |
| Empty     | Background color       | Unmapped or unused space |

The bar also shows two special indicators:
- **Seek cursor** - Shows the current position in the binary
- **PC cursor** - Shows the current program counter (when debugging)

Sources: [src/widgets/VisualNavbar.cpp:149-239](), [src/widgets/VisualNavbar.cpp:241-268]()

## Cross-References Dialog

The Cross-References Dialog (XrefsDialog) allows users to navigate between related code and data locations. It shows references to and from a specific address, enabling users to understand how different parts of the program interact.

### Architecture and Implementation

The XrefsDialog is implemented as a QDialog containing:
- Two tree views showing references to and from the selected address
- A preview panel showing the code at the selected reference
- Models for storing and displaying the cross-reference data

```mermaid
classDiagram
    class XrefsDialog {
        -RVA addr
        -XrefModel toModel
        -XrefModel fromModel
        +fillRefsForAddress(RVA, QString, bool)
        +fillRefsForVariable(QString, RVA)
        -updatePreview(RVA)
        -updateLabels(QString)
    }
    
    class XrefModel {
        -QList~XrefDescription~ xrefs
        -bool to
        +readForOffset(RVA, bool, bool)
        +readForVariable(QString, bool, RVA)
        +address(QModelIndex) RVA
    }
    
    XrefsDialog *-- XrefModel : contains
    
    class XrefDescription {
        +RVA from
        +RVA to
        +QString from_str
        +QString to_str
        +QString type
    }
    
    XrefModel o-- XrefDescription : contains
```

Sources: [src/dialogs/XrefsDialog.h:11-84](), [src/dialogs/XrefsDialog.cpp:11-62]()

### Cross-Reference Types and Data

The XrefsDialog supports different types of cross-references:

| Type   | Description |
|--------|-------------|
| Code   | General code reference |
| Call   | Function call reference |
| Data   | Data reference |
| String | String reference |

The data is retrieved from rizin through the `CutterCore` interface and is displayed in the XrefModel, which implements the `AddressableItemModel` interface for navigation.

Sources: [src/dialogs/XrefsDialog.cpp:212-224](), [src/dialogs/XrefsDialog.cpp:226-316]()

### Functionality and User Interaction

The Cross-References Dialog provides several key features:

1. **Dual-direction view**: Shows references both to and from the selected item
2. **Code preview**: Displays disassembly at the selected reference
3. **Navigation**: Double-click on a reference to navigate to its location
4. **Filtering**: Supports viewing references for functions or specific addresses
5. **Variable references**: Can show reads and writes to a specific variable

```mermaid
sequenceDiagram
    participant User
    participant Menu as AddressableItemContextMenu
    participant Dialog as XrefsDialog
    participant Core as CutterCore
    
    User->>Menu: Right-click on address
    User->>Menu: Select "Show X-Refs"
    Menu->>Dialog: Create dialog
    Menu->>Dialog: fillRefsForAddress()
    Dialog->>Core: getXRefs()
    Core->>Dialog: Return XrefDescription list
    Dialog->>User: Show references dialog
    
    User->>Dialog: Select reference
    Dialog->>Dialog: updatePreview()
    Dialog->>User: Show disassembled code
    
    User->>Dialog: Double-click reference
    Dialog->>Core: seek to reference address
```

Sources: [src/dialogs/XrefsDialog.cpp:172-210](), [src/menus/AddressableItemContextMenu.cpp:82-92]()

## Context Menu Navigation

The `AddressableItemContextMenu` provides context-sensitive navigation options for any component that deals with addressable items (functions, instructions, data).

### Implementation and Options

The menu is implemented as a QMenu with the following key navigation actions:

- **Show in**: Navigate to the selected address in different views
- **Copy address**: Copy the address to the clipboard
- **Show X-Refs**: Open the Cross-References Dialog
- **Add comment**: Add a comment at the selected address

```mermaid
classDiagram
    class AddressableItemContextMenu {
        -RVA offset
        -bool hasTarget
        -QString name
        -bool wholeFunction
        +setTarget(RVA, QString)
        +clearTarget()
        +setOffset(RVA)
        +setWholeFunction(bool)
    }
    
    class MainWindow {
        +createShowInMenu(QWidget*, RVA)
    }
    
    AddressableItemContextMenu --> MainWindow : uses
    AddressableItemContextMenu --> XrefsDialog : opens
```

Sources: [src/menus/AddressableItemContextMenu.h:10-54](), [src/menus/AddressableItemContextMenu.cpp:13-49]()

### Integration with Navigation System

The context menu serves as a hub for navigation, connecting different components:

1. It can be attached to any widget that deals with addresses
2. It provides a consistent navigation interface across the application
3. It acts as an entry point to the Cross-References Dialog
4. It supports both address-level and function-level navigation

Sources: [src/menus/AddressableItemContextMenu.cpp:82-92](), [src/menus/AddressableItemContextMenu.cpp:98-110]()

## Data Flow and Integration

The navigation components work together with the core analysis engine to provide a comprehensive navigation system. The following diagram illustrates the data flow between components:

```mermaid
flowchart TD
    subgraph "User Interface"
        VisNav["VisualNavbar"]
        XrefsUI["XrefsDialog"]
        CtxMenu["AddressableItemContextMenu"]
    end
    
    subgraph "Models and Data"
        XrefModel["XrefModel"]
        NavStats["Binary Statistics"]
    end
    
    subgraph "Core Systems"
        Core["CutterCore"]
        RizinEngine["rizin Analysis Engine"]
    end
    
    User([User])
    
    User -->|"Navigate visually"| VisNav
    User -->|"Context menu"| CtxMenu
    User -->|"Select reference"| XrefsUI
    
    CtxMenu -->|"Open"| XrefsUI
    VisNav -->|"fetchStats()"| Core
    XrefsUI -->|"getXRefs()"| Core
    
    Core -->|"rz_core_analysis_get_stats()"| RizinEngine
    Core -->|"fetch references"| RizinEngine
    
    RizinEngine -->|"Analysis stats"| NavStats
    RizinEngine -->|"XrefDescription"| XrefModel
    
    NavStats -->|"Update visuals"| VisNav
    XrefModel -->|"Update models"| XrefsUI
    
    VisNav -->|"seek(address)"| Core
    XrefsUI -->|"seek(address)"| Core
```

Sources: [src/widgets/VisualNavbar.cpp:48-54](), [src/dialogs/XrefsDialog.cpp:226-242]()

## Summary

Cutter's navigation components provide multiple ways to navigate through a binary during reverse engineering:

1. The **Visual Navigation Bar** offers a graphical overview for quick navigation
2. The **Cross-References Dialog** enables relationship-based navigation
3. The **Context Menu** provides consistent navigation access throughout the application

Together, these components create a comprehensive navigation system that helps users understand and analyze complex binaries efficiently.

---

# Page: File Analysis Workflow

# File Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user-docs/command-line.rst](docs/source/user-docs/command-line.rst)
- [src/CutterApplication.cpp](src/CutterApplication.cpp)
- [src/common/InitialOptions.h](src/common/InitialOptions.h)
- [src/dialogs/InitialOptionsDialog.cpp](src/dialogs/InitialOptionsDialog.cpp)
- [src/dialogs/InitialOptionsDialog.h](src/dialogs/InitialOptionsDialog.h)
- [src/dialogs/InitialOptionsDialog.ui](src/dialogs/InitialOptionsDialog.ui)
- [src/dialogs/NewFileDialog.cpp](src/dialogs/NewFileDialog.cpp)
- [src/dialogs/NewFileDialog.h](src/dialogs/NewFileDialog.h)

</details>



This document describes the complete workflow for opening, configuring, and analyzing binary files in Cutter. It covers the user interface flow from file selection through initial analysis, explaining the different options available at each stage of the process and how they affect the analysis results.

For information on specific analysis widgets and their usage after a file is loaded, see [Binary Information Widgets](#3.3). For debugging capabilities, see [Debugging Capabilities](#6).

## Overview of the File Analysis Process

The file analysis process in Cutter consists of three main stages:

1. **File Selection** - Choosing a binary file to analyze
2. **Analysis Configuration** - Setting initial options for the analysis
3. **Analysis Execution** - Performing the actual analysis of the binary

Each stage involves specific UI components and options that control the analysis behavior.

```mermaid
flowchart TD
    subgraph "1. File Selection"
        NewFile["New File Dialog"]
        RecentList["Recent Files List"]
        Project["Project Files"]
        DragDrop["Drag and Drop"]
        CmdLine["Command Line"]
    end
    
    subgraph "2. Analysis Configuration"
        InitOpt["Initial Options Dialog"]
        AnalLevel["Analysis Level"]
        ArchCPU["Architecture & CPU"]
        BinOpt["Binary Options"]
        AdvOpt["Advanced Options"]
    end
    
    subgraph "3. Analysis Execution"
        AnalTask["Analysis Task"]
        rizinCore["Rizin Core"]
        AsyncTask["Async Task Manager"]
    end
    
    NewFile --> InitOpt
    RecentList --> InitOpt
    Project --> MainWin
    DragDrop --> InitOpt
    CmdLine --> InitOpt
    
    InitOpt --> AnalTask
    AnalLevel --> AnalTask
    ArchCPU --> AnalTask
    BinOpt --> AnalTask
    AdvOpt --> AnalTask
    
    AnalTask --> rizinCore
    AnalTask --> AsyncTask
    
    AsyncTask --> MainWin["Main Window UI"]
    rizinCore --> MainWin
```

Sources: [src/CutterApplication.cpp:142-152](), [src/dialogs/NewFileDialog.cpp:317-347](), [src/dialogs/InitialOptionsDialog.cpp:352-371]()

## File Selection

The file selection stage is handled by the `NewFileDialog` class, which provides multiple ways to select a file for analysis.

### New File Dialog

When Cutter starts without a file specified on the command line, it displays the New File Dialog, which offers several methods for opening files:

1. **Direct File Selection** - Select a file using the file browser
2. **Recent Files** - Select from a list of recently opened files
3. **Projects** - Open an existing Cutter project
4. **IO Plugins** - Use special IO plugins for opening files
5. **Shellcode** - Input raw shellcode for analysis

```mermaid
classDiagram
    class NewFileDialog {
        +loadFile(filename)
        +loadProject(project)
        +loadShellcode(shellcode, size)
        +fillRecentFilesList()
        +fillProjectsList()
        +fillIOPluginsList()
    }
    
    class MainWindow {
        +openNewFile(options, askOptions)
        +openProject(project)
    }
    
    NewFileDialog --> MainWindow : calls
```

Sources: [src/dialogs/NewFileDialog.cpp:54-82](), [src/dialogs/NewFileDialog.cpp:317-347]()

### File Selection Methods

#### Direct File Selection
Users can click the "Select" button to open a file browser dialog and choose a binary file for analysis.

#### Recent Files
The dialog displays a list of recently opened files with visual icons. Clicking on a recent file loads it, and double-clicking opens it immediately.

#### Projects
Previously saved projects can be loaded directly from the Projects tab.

#### Drag and Drop
Files can also be dragged and dropped onto the Cutter window to open them for analysis.

Sources: [src/dialogs/NewFileDialog.cpp:92-102](), [src/dialogs/NewFileDialog.cpp:213-231]()

## Analysis Configuration

After selecting a file, the `InitialOptionsDialog` is displayed, allowing the user to configure analysis options.

```mermaid
classDiagram
    class InitialOptionsDialog {
        +setupAndStartAnalysis()
        +loadOptions(options)
        +getSelectedArch()
        +getSelectedCPU()
        +getSelectedBits()
        +getSelectedEndianness()
        +getSelectedOS()
        +getSelectedAdvancedAnalCmds()
    }
    
    class InitialOptions {
        +filename: String
        +analysisCmd: List~CommandDescription~
        +arch: String
        +bits: int
        +endian: Endianness
        +loadBinInfo: bool
        +useVA: bool
        +writeEnabled: bool
    }
    
    class AnalysisTask {
        +setOptions(options)
        +run()
    }
    
    InitialOptionsDialog --> InitialOptions : creates
    InitialOptionsDialog --> AnalysisTask : creates
    AnalysisTask --> InitialOptions : uses
```

Sources: [src/dialogs/InitialOptionsDialog.cpp:19-82](), [src/dialogs/InitialOptionsDialog.cpp:297-375]()

### Analysis Levels

The dialog provides a slider to select the analysis level:

| Level | Description | Command | Purpose |
|-------|-------------|---------|---------|
| 0 | No analysis | - | Open file without analysis |
| 1 | Auto Analysis | `aaa` | Standard auto-analysis |
| 2 | Auto Analysis Experimental | `aaaa` | Experimental auto-analysis (more thorough) |
| 3 | Advanced | Custom | Custom analysis commands selected by user |

When "Advanced" is selected, additional checkboxes appear that allow selecting specific analysis commands.

Sources: [src/dialogs/InitialOptionsDialog.cpp:55-75](), [src/dialogs/InitialOptionsDialog.cpp:389-422]()

### Available Analysis Commands

When using the Advanced analysis level, the following commands can be individually selected:

| Command | Description |
|---------|-------------|
| `aa` | Analyze all symbols |
| `aar` | Analyze instructions for references |
| `aac` | Analyze function calls |
| `aab` | Analyze all basic blocks |
| `aao` | Analyze all objc references |
| `avrr` | Recover class information from RTTI |
| `aan` | Autoname functions based on context |
| `aae` | Emulate code to find computed references |
| `aafr` | Analyze all consecutive functions |
| `aaft` | Type and Argument matching analysis |
| `aaT` | Analyze code after trap-sleds |
| `aap` | Analyze function preludes |
| `analysis.jmp.tbl` | Analyze jump tables in switch statements |
| `analysis.pushret` | Analyze PUSH+RET as JMP |
| `analysis.hasnext` | Continue analysis after each function |

Sources: [src/dialogs/InitialOptionsDialog.cpp:55-75]()

### Architecture and CPU Options

The dialog allows specifying the following architecture-related options:

- **Architecture** - The architecture of the binary (e.g., x86, ARM, MIPS)
- **CPU** - Specific CPU model
- **Bits** - 8, 16, 32, or 64-bit
- **Endianness** - Big endian, little endian, or auto-detect
- **Operating System** - The OS the binary targets

The available CPU choices update based on the selected architecture.

Sources: [src/dialogs/InitialOptionsDialog.cpp:107-131](), [src/dialogs/InitialOptionsDialog.cpp:240-281]()

### Binary Loading Options

Additional options for binary loading include:

- **Load in write mode** - Open the file with write permissions
- **Do not load bin information** - Skip loading binary information
- **Use virtual addressing** - Use virtual addresses instead of physical
- **Import demangled symbols** - Apply name demangling to imported symbols
- **Load PDB file** - Load debugging symbols from a PDB file
- **Load script file** - Run a custom Rizin script when loading

Sources: [src/dialogs/InitialOptionsDialog.cpp:297-332]()

### Advanced Options

Advanced options allow more precise control over how the binary is loaded:

- **Load bin offset** - Specify the base offset where the binary header is located
- **Map offset** - Specify where to map the file once loaded
- **Format** - Force a specific binary format plugin

Sources: [src/dialogs/InitialOptionsDialog.cpp:425-434]()

## Analysis Execution

After configuring the analysis options, pressing the "OK" button starts the analysis process.

```mermaid
sequenceDiagram
    participant User
    participant InitOpt as InitialOptionsDialog
    participant AnalTask as AnalysisTask
    participant AsyncMgr as AsyncTaskManager
    participant Core as CutterCore
    participant MainWin as MainWindow
    
    User->>InitOpt: Click "OK"
    InitOpt->>InitOpt: setupAndStartAnalysis()
    InitOpt->>AnalTask: create AnalysisTask
    InitOpt->>AnalTask: setOptions(options)
    InitOpt->>AsyncMgr: start(analysisTask)
    AsyncMgr->>AnalTask: run()
    AnalTask->>Core: openFile(options)
    AnalTask->>Core: performAnalysis(options.analysisCmd)
    AnalTask-->>MainWin: signal: finished
    MainWin->>MainWin: finalizeOpen()
    MainWin-->>User: Display analyzed binary
```

Sources: [src/dialogs/InitialOptionsDialog.cpp:352-375](), [src/dialogs/InitialOptionsDialog.cpp:378-381]()

### Analysis Task Execution

The `AnalysisTask` is executed asynchronously in the background, allowing a progress dialog to be shown during analysis. The process involves:

1. An `AnalysisTask` is created with the configured options
2. The task is started using the `AsyncTaskManager`
3. The task opens the file using the rizin core
4. Analysis commands are executed based on the selected level
5. Upon completion, the UI is updated with the analysis results

Sources: [src/dialogs/InitialOptionsDialog.cpp:352-371]()

## Command Line File Analysis

Cutter supports opening files and configuring analysis through command-line arguments, bypassing the UI dialogs.

### Command Line Options

The following command-line options control file analysis:

| Option | Description |
|--------|-------------|
| `<filename>` | Specify a file to open |
| `-A, --analysis <level>` | Set analysis level (0, 1, or 2) |
| `-a, --arch <arch>` | Set a specific architecture |
| `-b, --bits <bits>` | Set architecture bits |
| `-c, --cpu <cpu>` | Set a specific CPU |
| `-o, --os <os>` | Set a specific operating system |
| `-e, --endian <big\|little>` | Set endianness |
| `-F, --format <name>` | Force a specific file format |
| `-B, --base <addr>` | Load binary at a specific base address |
| `-m, --map <addr>` | Map the binary at a specific address |
| `-i <file>` | Run script file |
| `-p, --project <file>` | Load project file |
| `-w, --writemode` | Open file in write mode |
| `-P, --phymode` | Disable virtual addressing |

When using the `-A` option with a filename, Cutter will automatically open and analyze the file without showing the initial dialogs.

Sources: [src/CutterApplication.cpp:378-594](), [docs/source/user-docs/command-line.rst:1-113]()

### Command Line Analysis Process

```mermaid
flowchart TD
    Start["Application Start"] --> ParseCL["Parse Command Line"]
    ParseCL --> HasFile{"File Specified?"}
    
    HasFile -->|Yes| HasAnalysis{"Analysis Level Specified?"}
    HasFile -->|No| ShowDialog["Show New File Dialog"]
    
    HasAnalysis -->|Yes| OpenFile["Open File with Options"]
    HasAnalysis -->|No| ShowInitOpt["Show Initial Options Dialog"]
    
    ShowDialog --> UserSelectFile["User Selects File"]
    UserSelectFile --> ShowInitOpt
    
    ShowInitOpt --> UserConfigOpt["User Configures Options"]
    UserConfigOpt --> OpenFile
    
    OpenFile --> RunAnalysis["Run Analysis"]
    RunAnalysis --> UpdateUI["Update UI with Results"]
```

Sources: [src/CutterApplication.cpp:141-153](), [src/CutterApplication.cpp:378-594]()

## Typical File Analysis Workflow

Here's a step-by-step walkthrough of the typical file analysis workflow:

1. **Start Cutter** 
   - Either from the application launcher or command line

2. **Select a File**
   - From the New File Dialog by:
     - Clicking "Select" and browsing for a file
     - Selecting a recent file
     - Dragging and dropping a file
     - Entering shellcode

3. **Configure Analysis Options**
   - Choose analysis level
   - Adjust architecture settings if needed
   - Configure advanced options if necessary

4. **Start Analysis**
   - Click "OK" to begin analysis
   - Wait for the analysis to complete (progress shown in a dialog)

5. **Explore the Analyzed Binary**
   - Once analysis completes, the main interface displays with:
     - Disassembly view
     - Functions list
     - Sections list
     - Other relevant binary information

Sources: [src/CutterApplication.cpp:141-153](), [src/dialogs/NewFileDialog.cpp:317-347](), [src/dialogs/InitialOptionsDialog.cpp:352-375]()

## Best Practices

### Analysis Level Selection

- **No Analysis**: Use for very large binaries when you want to manually control what gets analyzed
- **Auto Analysis (aaa)**: Good balance between analysis depth and speed for most binaries
- **Auto Analysis Experimental (aaaa)**: More thorough but slower analysis, useful for complex binaries
- **Advanced**: When you need precise control over which analyses are performed

### Performance Considerations

For large binaries, consider:
- Starting with lower analysis levels and then selectively running additional analysis commands
- Disabling unnecessary analysis features
- Using the command line with specific options to target only needed areas

### Project Files

For complex analysis work that will span multiple sessions:
- After completing initial analysis, save your work as a project file
- Projects save all analysis data, comments, flags, and UI state
- Use the Projects tab in the New File Dialog to quickly resume work

Sources: [src/dialogs/InitialOptionsDialog.cpp:55-75](), [src/dialogs/InitialOptionsDialog.cpp:389-422]()

---

# Page: Opening Files

# Opening Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user-docs/command-line.rst](docs/source/user-docs/command-line.rst)
- [src/CutterApplication.cpp](src/CutterApplication.cpp)
- [src/common/InitialOptions.h](src/common/InitialOptions.h)
- [src/dialogs/InitialOptionsDialog.cpp](src/dialogs/InitialOptionsDialog.cpp)
- [src/dialogs/InitialOptionsDialog.h](src/dialogs/InitialOptionsDialog.h)
- [src/dialogs/InitialOptionsDialog.ui](src/dialogs/InitialOptionsDialog.ui)
- [src/dialogs/NewFileDialog.cpp](src/dialogs/NewFileDialog.cpp)
- [src/dialogs/NewFileDialog.h](src/dialogs/NewFileDialog.h)

</details>



This page explains how files are opened and loaded for analysis in Cutter. It covers the different methods for opening files, configuration options, and the analysis process that occurs after a file is selected.

## Overview of File Opening Process

Cutter provides multiple methods to open files for analysis, from the graphical interface to command-line options. Regardless of how a file is selected, the general workflow follows these steps:

1. File selection (via dialog, command line, or drag-and-drop)
2. Configuration of analysis options
3. File loading and initial analysis
4. Display in the main interface

### File Opening Flow

```mermaid
sequenceDiagram
    actor User
    participant NFD as "NewFileDialog"
    participant IOD as "InitialOptionsDialog"
    participant AT as "AnalysisTask"
    participant Core as "CutterCore"
    participant Main as "MainWindow"
    
    User->>NFD: Select file
    NFD->>Main: loadFile(filename)
    Main->>IOD: Display options dialog
    User->>IOD: Configure analysis settings
    IOD->>AT: Create AnalysisTask
    AT->>Core: Load file and perform analysis
    AT->>Main: finalizeOpen()
    Main->>User: Display analyzed file in interface
```

Sources: [src/dialogs/NewFileDialog.cpp:317-347](), [src/dialogs/InitialOptionsDialog.cpp:297-376]()

## Methods for Opening Files

Cutter provides several ways to open files for analysis:

### 1. New File Dialog

When Cutter starts without a file specified, it displays the New File Dialog with three tabs:

1. **Open File**: Select a file from your system or from the recent files list
2. **Projects**: Open a previously saved Cutter project
3. **Shellcode**: Input raw shellcode for analysis

```mermaid
graph TD
    subgraph "NewFileDialog"
        OpenTab["Open File Tab"]
        ProjectsTab["Projects Tab"]
        ShellcodeTab["Shellcode Tab"]
    end
    
    subgraph "Open File Tab Components"
        FileInput["File path input"]
        BrowseButton["Browse button"]
        RecentList["Recent files list"]
        IOPlugins["I/O Plugin selector"]
        LoadButton["Load File button"]
    end
    
    OpenTab --> FileInput
    OpenTab --> BrowseButton
    OpenTab --> RecentList
    OpenTab --> IOPlugins
    OpenTab --> LoadButton
    
    BrowseButton --> FileDialog["File selection dialog"]
    FileDialog --> FileInput
    RecentList --> FileInput
    LoadButton --> IOD["InitialOptionsDialog"]
```

Sources: [src/dialogs/NewFileDialog.cpp:54-82](), [src/dialogs/NewFileDialog.cpp:86-104]()

### 2. Command Line Arguments

Cutter accepts various command-line options for opening files with specific configurations:

```
Cutter [options] [filename]
```

Key file-related options include:

| Option | Description |
|--------|-------------|
| `<filename>` | Path to the file to open |
| `-A, --analysis <level>` | Auto-analysis level (0=none, 1=aaa, 2=aaaa) |
| `-p, --project <file>` | Load a Cutter project file |
| `-B, --base <addr>` | Load binary at specific base address |
| `-m, --map <addr>` | Map binary at specific address |
| `-w, --writemode` | Open file in write mode (editable) |
| `-P, --phymode` | Disable virtual addressing |

Sources: [src/CutterApplication.cpp:377-594](), [docs/source/user-docs/command-line.rst:1-114]()

### 3. Drag and Drop

Files can be dragged from the file explorer directly onto the Cutter window. This triggers the same file opening process as selecting a file through the New File Dialog.

Sources: [src/dialogs/NewFileDialog.cpp:213-231](), [src/CutterApplication.cpp:213-234]()

### 4. Project Files

Cutter projects save the entire analysis state and can be reopened later. Projects can be loaded via:
- The Projects tab in the New File Dialog
- The command line with the `-p, --project` option
- The File menu in the main interface

Sources: [src/dialogs/NewFileDialog.cpp:115-117](), [src/dialogs/NewFileDialog.cpp:350-357]()

## Initial Options Configuration

After selecting a file, the Initial Options Dialog allows you to configure how the file will be loaded and analyzed.

```mermaid
graph TD
    subgraph "InitialOptionsDialog"
        AnalysisSection["Analysis Settings"]
        ArchSection["Architecture Settings"]
        LoadSection["Loading Options"]
        AdvancedSection["Advanced Options"]
    end
    
    subgraph "Analysis Settings"
        AnalysisSlider["Analysis Level Slider"]
        AnalysisDesc["Analysis Description"]
        AnalysisOptions["Advanced Analysis Options"]
    end
    
    subgraph "Architecture Settings"
        ArchSelector["Architecture Selector"]
        CPUSelector["CPU Selector"]
        BitsSelector["Bits Selector"]
        EndianSelector["Endianness Selector"]
        OSSelector["OS Selector"]
    end
    
    subgraph "Loading Options"
        WriteMode["Write Mode Option"]
        VAMode["Virtual Addressing Option"]
        BinInfo["Binary Info Option"]
        Demangle["Demangle Option"]
    end
    
    subgraph "Advanced Options"
        BaseAddr["Base Address"]
        MapAddr["Map Address"]
        PDBOption["PDB File Option"]
        ScriptOption["Script File Option"]
    end
    
    AnalysisSection --> AnalysisSlider
    AnalysisSection --> AnalysisDesc
    AnalysisSlider --> AnalysisOptions
    
    ArchSection --> ArchSelector
    ArchSection --> CPUSelector
    ArchSection --> BitsSelector
    ArchSection --> EndianSelector
    ArchSection --> OSSelector
    
    LoadSection --> WriteMode
    LoadSection --> VAMode
    LoadSection --> BinInfo
    LoadSection --> Demangle
    
    AdvancedSection --> BaseAddr
    AdvancedSection --> MapAddr
    AdvancedSection --> PDBOption
    AdvancedSection --> ScriptOption
    
    OkButton["OK Button"] --> AnalysisTask["Create AnalysisTask"]
    CancelButton["Cancel Button"] --> NewFileDialog["Return to NewFileDialog"]
```

Sources: [src/dialogs/InitialOptionsDialog.cpp:19-106](), [src/dialogs/InitialOptionsDialog.ui:1-4296]()

### Analysis Levels

The analysis slider in the Initial Options Dialog provides four levels of analysis:

| Level | Name | Description | Command |
|-------|------|-------------|---------|
| 0 | No analysis | Opens the file without performing automatic analysis | None |
| 1 | Auto-Analysis | Standard analysis suitable for most files | aaa |
| 2 | Auto-Analysis Experimental | More comprehensive analysis (may be slower) | aaaa |
| 3 | Advanced | Custom selection of analysis commands | User-selected |

When "Advanced" is selected, a list of specific analysis commands becomes available for fine-tuned control.

Sources: [src/dialogs/InitialOptionsDialog.cpp:389-404](), [src/dialogs/InitialOptionsDialog.cpp:55-75]()

### Initial Options Structure

Behind the scenes, all configuration options are stored in the `InitialOptions` structure:

```mermaid
classDiagram
    class InitialOptions {
        +QString filename
        +QString projectFile
        +bool useVA
        +RVA binLoadAddr
        +RVA mapAddr
        +QString arch
        +QString cpu
        +int bits
        +QString os
        +Endianness endian
        +bool writeEnabled
        +bool loadBinInfo
        +QString forceBinPlugin
        +bool demangle
        +QString pdbFile
        +QString script
        +QList~CommandDescription~ analysisCmd
        +QString shellcode
    }
```

Sources: [src/common/InitialOptions.h:16-46]()

## The Analysis Process

After configuring options, the actual file loading and analysis occurs through several steps:

1. The `InitialOptionsDialog` creates an `AnalysisTask` with the configured options
2. The task is executed asynchronously, with a progress dialog shown
3. The task handles file loading, architecture setting, and analysis command execution
4. Once analysis completes, the `MainWindow` is updated to display the analyzed file

```mermaid
flowchart TD
    Start["User clicks OK in\nInitialOptionsDialog"] --> CreateTask["Create AnalysisTask with\nconfigured options"]
    CreateTask --> TaskDialog["Display AsyncTaskDialog\nwith progress indicator"]
    TaskDialog --> LoadFile["Load file via CutterCore"]
    LoadFile --> SetArch["Set architecture, bits,\nCPU, and endianness"]
    SetArch --> RunCommands["Run analysis commands\n(aaa, aaaa, or custom)"]
    RunCommands --> TaskComplete["Analysis task completes"]
    TaskComplete --> FinalizeOpen["MainWindow::finalizeOpen()\nupdates UI with analysis results"]
    FinalizeOpen --> End["File is ready for\ninteraction in the interface"]
```

Sources: [src/dialogs/InitialOptionsDialog.cpp:352-372](), [src/common/AnalysisTask.cpp]()

## Special Opening Methods

### Opening Shellcode

Cutter allows analyzing raw shellcode by:
1. Entering hex bytes in the Shellcode tab of the New File Dialog
2. Clicking "Load Shellcode" or pressing Ctrl+Enter
3. This creates a special file using the `malloc://` I/O plugin with the provided bytes

Sources: [src/dialogs/NewFileDialog.cpp:120-134](), [src/dialogs/NewFileDialog.cpp:359-367]()

### Opening Files with I/O Plugins

The I/O Plugin selector in the New File Dialog allows opening files in special ways:

1. `file://` - Standard file opening (default)
2. Additional plugins provided by rizin (HTTP, TCP, etc.)

This enables analyzing remote files, memory, or other data sources beyond normal files.

Sources: [src/dialogs/NewFileDialog.cpp:286-310]()

## Conclusion

The file opening process in Cutter provides flexible options for loading and analyzing binaries. Whether through the graphical interface or command line, users can customize how files are loaded and what level of analysis is performed. Understanding these options helps optimize the reverse engineering workflow based on specific needs.

For information about navigating within the loaded file, see [Navigation Components](#3.4).

---

# Page: Function Analysis

# Function Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/Cutter.cpp](src/core/Cutter.cpp)
- [src/core/Cutter.h](src/core/Cutter.h)
- [src/core/CutterDescriptions.h](src/core/CutterDescriptions.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)
- [src/widgets/CommentsWidget.h](src/widgets/CommentsWidget.h)
- [src/widgets/FunctionsWidget.cpp](src/widgets/FunctionsWidget.cpp)
- [src/widgets/FunctionsWidget.h](src/widgets/FunctionsWidget.h)
- [src/widgets/SymbolsWidget.h](src/widgets/SymbolsWidget.h)

</details>



This page documents how Cutter handles function analysis, detection, and management. It explains the core components involved in function detection, representation, and interaction within the Cutter interface. For information about opening files and initial analysis, see [File Analysis Workflow](#4).

## Core Function Concepts

Functions in Cutter are represented by the `FunctionDescription` structure, which contains essential metadata about each function detected in the analyzed binary. The system integrates deeply with Rizin's analysis engine to provide function detection and analysis capabilities.

```mermaid
flowchart TD
    subgraph "Function Analysis Components"
        FD["FunctionDescription<br><i>Data structure</i>"]
        CC["CutterCore<br><i>Core function operations</i>"]
        FW["FunctionsWidget<br><i>UI representation</i>"]
        FM["FunctionModel<br><i>Data model</i>"]
        DCM["DisassemblyContextMenu<br><i>Function operations</i>"]
    end

    FD --> FM
    CC --> FD
    FM --> FW
    DCM --> CC
    
    subgraph "Rizin Integration"
        RZA["RzAnalysis<br><i>Analysis engine</i>"]
        RZAF["RzAnalysisFunction<br><i>Rizin function structure</i>"]
    end
    
    CC -->|"uses"| RZA
    RZAF -->|"populates"| FD
```

Sources: [src/core/CutterDescriptions.h:15-33](), [src/core/Cutter.h:208-240](), [src/widgets/FunctionsWidget.h:14-87]()

## Function Representation

The `FunctionDescription` structure is the core data structure that represents functions in Cutter:

```mermaid
classDiagram
    class FunctionDescription {
        RVA offset
        RVA linearSize
        RVA nargs
        RVA nbbs
        RVA nlocals
        QString calltype
        QString name
        RVA edges
        RVA stackframe
        bool contains(RVA addr)
    }
```

| Field | Description |
|-------|-------------|
| `offset` | Starting address of the function |
| `linearSize` | Size of the function in bytes |
| `nargs` | Number of arguments the function takes |
| `nbbs` | Number of basic blocks in the function |
| `nlocals` | Number of local variables |
| `calltype` | Function call convention |
| `name` | Function name |
| `edges` | Number of edges in the function control flow graph |
| `stackframe` | Size of the function's stack frame |

The `contains()` method is used to determine if a given address falls within the function range.

Sources: [src/core/CutterDescriptions.h:15-33]()

## Function Management API

The CutterCore class provides the API for managing functions within Cutter:

| Method | Description |
|--------|-------------|
| `createFunctionAt(RVA addr, QString name)` | Creates a new function at the given address with optional name |
| `delFunction(RVA addr)` | Removes/undefines a function at the specified address |
| `renameFunction(RVA offset, QString newName)` | Renames an existing function |
| `functionIn(ut64 addr)` | Returns a function containing the given address |
| `functionAt(ut64 addr)` | Returns a function starting at the given address |
| `getFunctionStart(RVA addr)` | Gets the start address of a function containing the address |
| `getFunctionEnd(RVA addr)` | Gets the end address of a function containing the address |
| `getLastFunctionInstruction(RVA addr)` | Gets the address of the last instruction in a function |
| `getVariables(RVA at)` | Gets the list of variables in a function at address |

Sources: [src/core/Cutter.h:208-240](), [src/core/Cutter.cpp:1267-1302]()

## Function Detection Process

When a binary is analyzed in Cutter, the function detection process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Core as CutterCore
    participant Rizin as RzCore
    participant Analysis as RzAnalysis
    participant FuncWidget as FunctionsWidget
    
    User->>Core: Analyze Program
    Core->>Rizin: rz_core_analysis_function_add()
    Rizin->>Analysis: Detect functions
    Analysis-->>Rizin: Return detected functions
    Rizin-->>Core: Function list
    Core->>FuncWidget: Update function list
    FuncWidget-->>User: Display functions
```

Sources: [src/core/Cutter.cpp:1315-1336](), [src/widgets/FunctionsWidget.cpp:488-506]()

## Functions Widget

The FunctionsWidget provides a user interface for interacting with functions in Cutter. It displays:

1. Function names and addresses
2. Function metadata (size, arguments, locals, etc.)
3. Special indicators for imports and main function

The widget supports:
- Filtering functions by name
- Sorting by various properties
- Nested or flat view modes
- Context menu for function operations

```mermaid
flowchart TD
    subgraph "Functions Widget Architecture"
        FW["FunctionsWidget<br><i>Main UI component</i>"]
        FM["FunctionModel<br><i>Data model</i>"]
        FP["FunctionSortFilterProxyModel<br><i>Filtering/sorting</i>"]
        CT["CutterTreeView<br><i>Tree display</i>"]
    end
    
    subgraph "Data Sources"
        CC["CutterCore"]
        FD["FunctionDescription List"]
    end
    
    subgraph "User Interaction"
        CM["Context Menu"]
        Search["Search/Filter"]
    end
    
    CC -->|"provides"| FD
    FD -->|"populates"| FM
    FM -->|"filtered by"| FP
    FP -->|"displayed in"| CT
    CT --> FW
    
    FW -->|"shows"| CM
    FW -->|"enables"| Search
    CM -->|"triggers actions in"| CC
```

Sources: [src/widgets/FunctionsWidget.cpp:35-135](), [src/widgets/FunctionsWidget.cpp:488-558]()

## Creating and Editing Functions

### Creating Functions

Functions can be created in several ways:

1. Automatically during initial analysis
2. Manually through the disassembly context menu
3. Programmatically via the API

When creating a function manually, the user can specify a custom name or let Cutter generate a default name based on the address.

```mermaid
flowchart LR
    subgraph "Manual Function Creation"
        A["Right click in<br>Disassembly view"] --> B["Select 'Define function here'"]
        B --> C["Enter function name<br>in dialog"]
        C --> D["Core.createFunctionAt()"]
    end
    
    subgraph "Automatic Creation"
        AA["Analysis"] --> AB["Rizin detects function<br>signatures"]
        AB --> AC["Functions added<br>to database"]
    end
```

Sources: [src/menus/DisassemblyContextMenu.cpp:844-873](), [src/core/Cutter.cpp:1315-1330]()

### Renaming Functions

Functions can be renamed through:

1. The context menu in the Functions widget
2. The context menu in the Disassembly view
3. Programmatically via the CutterCore API

The renaming process updates both the UI representation and the underlying Rizin database.

Sources: [src/menus/DisassemblyContextMenu.cpp:877-885](), [src/core/Cutter.cpp:652-657]()

### Undefining Functions

Undefining a function removes it from the analysis without modifying the underlying code. This is useful when the analysis incorrectly identifies code as a function or when you want to redefine a function's boundaries.

Sources: [src/menus/DisassemblyContextMenu.cpp:106-111](), [src/core/Cutter.cpp:659-663]()

## Function Metadata and Analysis

Cutter provides detailed information about functions, including:

1. **Function Arguments**: Number and types of function parameters
2. **Local Variables**: Variables defined within the function
3. **Basic Blocks**: Segments of continuous code within the function
4. **Stack Frame**: Information about the function's stack usage
5. **Call Type**: Calling convention of the function
6. **Cross-references**: References to and from the function

This information is displayed in the Functions widget and can be used for deeper analysis of the binary.

```mermaid
flowchart TD
    function["Function"]
    
    function -->|"contains"| bb["Basic Blocks"]
    function -->|"has"| vars["Local Variables"]
    function -->|"accepts"| args["Arguments"]
    function -->|"uses"| stack["Stack Frame"]
    function -->|"follows"| calltype["Calling Convention"]
    function -->|"has"| xrefs["Cross References"]
    
    bb -->|"connected by"| edges["Control Flow Edges"]
    vars -->|"stored in"| locations["Storage Locations"]
    args -->|"passed via"| regs["Registers/Stack"]
```

Sources: [src/widgets/FunctionsWidget.cpp:130-186](), [src/core/CutterDescriptions.h:15-33]()

## Function Analysis in Context

Function analysis in Cutter is integrated with other analysis features:

- **Disassembly View**: Shows the function's instructions and allows editing
- **Graph View**: Visualizes the function's control flow
- **Decompiler**: Generates high-level code representation of functions
- **Cross References**: Shows where a function is called from and what it calls
- **Comments**: Allows adding annotations to functions

```mermaid
flowchart TD
    subgraph "Function Analysis Context"
        FA["Function Analysis"]
    end
    
    subgraph "Related Components"
        DV["Disassembly View"]
        GV["Graph View"]
        DC["Decompiler"]
        XR["Cross-References"]
        CM["Comments"]
    end
    
    FA <-->|"visualized in"| DV
    FA <-->|"visualized in"| GV
    FA <-->|"source for"| DC
    FA <-->|"connected via"| XR
    FA <-->|"annotated with"| CM
```

Sources: [src/core/MainWindow.cpp:31-75](), [src/menus/DisassemblyContextMenu.cpp:11-259]()

## Function Analysis Workflow

The typical workflow for function analysis in Cutter follows these steps:

1. **Detection**: Functions are automatically detected during initial analysis
2. **Navigation**: User browses functions in the FunctionsWidget 
3. **Inspection**: User examines function details in Disassembly/Graph views
4. **Refinement**: User renames functions or adjusts function boundaries if needed
5. **Annotation**: User adds comments or additional metadata to functions
6. **Cross-reference Analysis**: User examines function call relationships

This workflow enables reverse engineers to understand program structure and behavior by analyzing functions individually and their relationships.

Sources: [src/widgets/FunctionsWidget.cpp:488-558](), [src/menus/DisassemblyContextMenu.cpp:23-166]()

## Programmatic Function Analysis

For plugin developers or scripting, Cutter provides a comprehensive API for function analysis through the CutterCore class. This allows programmatic:

- Creation and removal of functions
- Renaming and annotation
- Extraction of function metadata
- Navigation between functions

```mermaid
flowchart LR
    subgraph "API Entry Points"
        CC["CutterCore"]
    end
    
    subgraph "Function Operations"
        create["createFunctionAt()"]
        del["delFunction()"]
        rename["renameFunction()"]
        get["functionAt()"]
        nav["getLastFunctionInstruction()"]
    end
    
    CC --> create
    CC --> del 
    CC --> rename
    CC --> get
    CC --> nav
```

Sources: [src/core/Cutter.h:208-240](), [src/core/Cutter.cpp:1315-1336]()

## Conclusion

Function analysis is a fundamental capability in Cutter, enabling users to understand program structure and behavior through the identification and examination of functions. The tight integration between Cutter's UI components and Rizin's analysis engine provides a powerful environment for reverse engineering tasks.

The FunctionsWidget provides an intuitive interface for working with functions, while the underlying API offers flexibility for advanced users and plugin developers. Together, these components form a comprehensive function analysis system within the Cutter platform.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/img/icons/home.svg](src/img/icons/home.svg)
- [src/menus/DecompilerContextMenu.cpp](src/menus/DecompilerContextMenu.cpp)
- [src/menus/DecompilerContextMenu.h](src/menus/DecompilerContextMenu.h)
- [src/widgets/DecompilerWidget.cpp](src/widgets/DecompilerWidget.cpp)
- [src/widgets/DecompilerWidget.h](src/widgets/DecompilerWidget.h)

</details>



This page covers the advanced capabilities of Cutter that extend beyond basic reverse engineering functionality. These features include decompilation, advanced context menus, debugging integrations, and other specialized tools. For information on basic functionality and user interface components, see [Core Architecture](#2) and [User Interface Components](#3).

## Decompilation Capabilities

Cutter integrates powerful decompilation functionality, allowing users to view high-level code representations of binary functions. This feature helps analysts understand program logic more quickly than through assembly code alone.

### Decompiler Integration

Cutter supports multiple decompilers with Ghidra (`rz-ghidra`) as the default. The decompiler system transforms assembly code into readable C-like pseudocode while preserving semantic annotations.

```mermaid
flowchart TD
    subgraph "Decompilation System"
        UserSelect["User Selects Function"]
        DecompWidget["DecompilerWidget"]
        DecompRequest["Decompilation Request"]
        RzCore["Rizin Core"]
        Decompiler["Decompiler\n(e.g. Ghidra)"]
        RzAnnotCode["RzAnnotatedCode"]
        Display["Display Decompiled Code"]
    end

    UserSelect --> DecompWidget
    DecompWidget --> DecompRequest
    DecompRequest --> RzCore
    RzCore --> Decompiler
    Decompiler --> RzAnnotCode
    RzAnnotCode --> Display
    Display --> DecompWidget
```

Sources: [src/widgets/DecompilerWidget.cpp:23-104](), [src/widgets/DecompilerWidget.cpp:250-293]()

### Annotated Code

Decompiled code is presented as "annotated code" (`RzAnnotatedCode`), which includes:

- **Offset annotations**: Links between decompiled code and original assembly
- **Syntax highlighting**: Makes code more readable
- **Variable annotations**: Shows function parameters and local variables
- **Reference annotations**: Points to functions and global variables
- **Comments**: User or analysis-generated annotations

The system maps these annotations to specific positions in the text, enabling features like cross-referencing and navigation.

Sources: [src/widgets/DecompilerWidget.cpp:614-643](), [src/widgets/DecompilerWidget.cpp:356-372]()

### Decompiler Widget UI

The DecompilerWidget provides a full-featured interface for interacting with decompiled code:

```mermaid
graph TD
    subgraph "DecompilerWidget Components"
        TextEdit["Text Edit Area"]
        DecompSelect["Decompiler Selection"]
        ProgressLabel["Progress Indicator"]
        ContextMenu["Context Menu"]
    end

    subgraph "Features"
        Highlighting["Code Highlighting"]
        PCHighlight["PC Highlighting"]
        BreakpointView["Breakpoint Visualization"]
        WordMatching["Word Matching"]
        CursorSync["Cursor Position Sync"]
    end

    TextEdit --> Highlighting
    TextEdit --> PCHighlight
    TextEdit --> BreakpointView
    TextEdit --> WordMatching
    TextEdit --> CursorSync
    TextEdit --> ContextMenu
```

Sources: [src/widgets/DecompilerWidget.cpp:34-39](), [src/widgets/DecompilerWidget.cpp:459-477]()

## Advanced Context Menu

Cutter's decompiler view provides a powerful context menu system that offers functionality specific to the item under the cursor. This enhances analysis productivity by providing quick access to relevant operations.

### Menu Structure and Features

| Category | Features | Key Actions |
|----------|----------|------------|
| Copy Operations | Copy text, addresses, and references | Copy instruction address, reference address |
| Navigation | Show in other views | Navigate to disassembly, hexdump, or other views |
| Comments | Add, edit, delete comments | Add context to specific instructions or variables |
| Naming | Rename functions, variables, and flags | Improve code readability with meaningful names |
| References | Show cross-references | Find all references to a function or variable |
| Variables | Edit function variables | Modify variable types and names |
| Debugging | Manage breakpoints, execution flow | Set breakpoints, continue until line, set PC |

Sources: [src/menus/DecompilerContextMenu.cpp:17-70](), [src/menus/DecompilerContextMenu.cpp:158-266]()

### Context-Sensitive Behavior

The context menu adapts based on what's under the cursor:

```mermaid
flowchart TD
    Cursor["Cursor Position"] --> Detection["Annotation Detection"]
    
    Detection --> DecisionPoint{"What type\nof item?"}
    
    DecisionPoint -->|"Function"| FunctionMenu["Function Options\n- Rename function\n- Show in Graph\n- Add/Edit comments\n- Show Xrefs"]
    
    DecisionPoint -->|"Variable"| VariableMenu["Variable Options\n- Rename variable\n- Edit variable\n- Show references"]
    
    DecisionPoint -->|"Global Reference"| ReferenceMenu["Reference Options\n- Show in disassembly\n- Copy reference address\n- Rename reference"]
    
    DecisionPoint -->|"Any Line"| GeneralMenu["General Options\n- Add comment\n- Set breakpoint\n- Continue until line"]
```

Sources: [src/menus/DecompilerContextMenu.cpp:202-225](), [src/menus/DecompilerContextMenu.cpp:398-465]()

### Breakpoint Management

The context menu includes sophisticated breakpoint handling:

- Toggle breakpoints at specific addresses
- Advanced breakpoint configuration
- Multi-breakpoint management within a single line
- Debug continuation to the selected line

Sources: [src/menus/DecompilerContextMenu.cpp:498-525](), [src/widgets/DecompilerWidget.cpp:556-574]()

## Synchronization with Other Views

The decompiler view is fully synchronized with other views in Cutter, providing a cohesive analysis experience.

### Address Synchronization

The decompiled code position is synchronized with the current seek address, showing the function containing that address. Navigation within the decompiler (clicking on references) will also update other views.

```mermaid
graph TD
    subgraph "Synchronization System"
        Seek["CutterSeekable Interface"]
        DecompilerWidget["DecompilerWidget"]
        DisassemblyView["Disassembly View"]
        GraphView["Graph View"]
        HexdumpView["Hexdump View"]
    end

    Seek --> |"update"| DecompilerWidget
    Seek --> |"update"| DisassemblyView
    Seek --> |"update"| GraphView
    Seek --> |"update"| HexdumpView
    
    DecompilerWidget --> |"seek change"| Seek
    DisassemblyView --> |"seek change"| Seek
    GraphView --> |"seek change"| Seek
    HexdumpView --> |"seek change"| Seek
```

Sources: [src/widgets/DecompilerWidget.cpp:412-456](), [src/widgets/DecompilerWidget.cpp:522-530]()

### Selection Highlighting

Clicking on a function or variable in the decompiler view highlights all instances of that item, making it easier to track usage throughout the code.

Sources: [src/widgets/DecompilerWidget.cpp:464-477]()

## Debugging Integration

The decompiler is integrated with Cutter's debugging capabilities, offering several advanced features:

### PC Highlighting

When debugging, the current program counter (PC) is highlighted in the decompiled code, making it easy to track execution.

Sources: [src/widgets/DecompilerWidget.cpp:542-553]()

### Breakpoint Visualization

Breakpoints are visually indicated in the decompiled code, with different states (enabled/disabled) clearly displayed.

Sources: [src/widgets/DecompilerWidget.cpp:556-574](), [src/widgets/DecompilerWidget.cpp:199-238]()

### Debug Control Actions

The decompiler context menu provides debug control actions specific to the current line:

- Continue execution until the selected line
- Set program counter to the selected address
- Add, remove, or edit breakpoints

Sources: [src/menus/DecompilerContextMenu.cpp:527-536](), [src/menus/DecompilerContextMenu.cpp:540-558]()

## Python and Jupyter Integration

Cutter provides integration with Python and Jupyter notebooks, allowing for advanced scripting and automation capabilities.

### Python Scripting

Python scripts can interact with Cutter's core functionality, enabling:
- Automated analysis tasks
- Custom visualization
- Batch processing of binaries
- Creation of specialized analysis tools

### Jupyter Notebook Interface

The Jupyter integration allows:
- Interactive analysis sessions
- Documentation of reverse engineering workflows
- Sharing of analysis results
- Combining code, visualization, and documentation

Note: While these Python integration capabilities are mentioned in the TOC, the specific implementation details aren't covered in the provided source files.

## Configuration Options

The decompiler and its advanced features can be configured through various settings:

### Decompiler Selection

Users can select from multiple decompilers if available, with preferences saved between sessions.

Sources: [src/widgets/DecompilerWidget.cpp:53-69](), [src/widgets/DecompilerWidget.cpp:374-378]()

### Syntax Highlighting Options

The decompiled code display supports two highlighting modes:
- Annotation-based highlighting (using code structure information)
- Standard syntax highlighting (based on language patterns)

Sources: [src/widgets/DecompilerWidget.cpp:658-667](), [src/widgets/DecompilerWidget.cpp:495-505]()

### Font and Color Settings

The appearance of the decompiled code can be customized with user-defined fonts and colors.

Sources: [src/widgets/DecompilerWidget.cpp:459-461](), [src/widgets/DecompilerWidget.cpp:495-505]()

---

# Page: Decompilation

# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/menus/DecompilerContextMenu.cpp](src/menus/DecompilerContextMenu.cpp)
- [src/menus/DecompilerContextMenu.h](src/menus/DecompilerContextMenu.h)
- [src/widgets/DecompilerWidget.cpp](src/widgets/DecompilerWidget.cpp)
- [src/widgets/DecompilerWidget.h](src/widgets/DecompilerWidget.h)

</details>



This document provides a comprehensive overview of the decompilation system in Cutter. Decompilation is the process of translating machine or assembly code back into a higher-level programming language representation that is more human-readable. This feature helps reverse engineers understand program functionality more quickly than by analyzing assembly code alone.

## Overview

The decompilation system in Cutter provides an integrated interface for viewing and interacting with decompiled code. It supports multiple decompiler backends (with Ghidra as the default), displays annotated code with syntax highlighting, and offers context-sensitive actions for navigation, analysis, and code manipulation.

The system is primarily implemented through the `DecompilerWidget` class, which serves as a specialized memory widget for displaying and interacting with decompiled code.

Sources: [src/widgets/DecompilerWidget.h:21-258](), [src/widgets/DecompilerWidget.cpp:23-34]()

## Architecture

### Decompilation Component Architecture

```mermaid
graph TD
    subgraph "User Interface"
        DW["DecompilerWidget<br><i>Display & interaction</i>"]
        DCM["DecompilerContextMenu<br><i>Context actions</i>"]
        DW -->|uses| DCM
    end
    
    subgraph "Core Integration"
        CC["CutterCore<br><i>Bridge to rizin</i>"]
        DD["Decompiler<br><i>Decompiler interface</i>"]
        RAC["RzAnnotatedCode<br><i>Annotated decompiled code</i>"]
        
        DD -->|produces| RAC
        CC -->|uses| DD
    end
    
    subgraph "Decompiler Backends"
        GD["Ghidra Decompiler<br><i>Default backend</i>"]
        OD["Other Decompilers<br><i>Additional backends</i>"]
    end
    
    DW -->|requests decompilation| CC
    CC -->|gets decompiled code| DW
    DW -->|displays| RAC
    
    DD -->|delegates to| GD
    DD -->|delegates to| OD
```

The decompilation system consists of three main components:

1. **User Interface Layer**: `DecompilerWidget` - provides the UI for displaying decompiled code and handling user interactions. It uses `DecompilerContextMenu` to provide context-specific actions.

2. **Core Integration Layer**: Interfaces with Cutter's core and rizin for decompilation requests and processing. The `Decompiler` interface abstracts different decompiler backends and produces annotated code.

3. **Decompiler Backends**: Different decompilers (with Ghidra as the default) that perform the actual decompilation. 

Sources: [src/widgets/DecompilerWidget.cpp:52-65](), [src/widgets/DecompilerWidget.h:97-98]()

### Decompilation Data Flow

```mermaid
sequenceDiagram
    participant User
    participant DW as DecompilerWidget
    participant Core as CutterCore
    participant Decompiler
    participant rizin as Rizin Core
    
    User->>DW: Navigate to function
    DW->>Core: Request decompilation at address
    Core->>Decompiler: Decompile function at address
    Decompiler->>rizin: Execute decompilation
    rizin-->>Decompiler: Raw decompiled code
    Decompiler-->>Core: RzAnnotatedCode
    Core-->>DW: RzAnnotatedCode
    DW->>DW: Process annotations
    DW->>DW: Apply syntax highlighting
    DW-->>User: Display formatted code
```

The decompilation process flow:

1. The user navigates to a function in Cutter
2. `DecompilerWidget` requests decompilation from `CutterCore` for the current address
3. `CutterCore` uses the selected decompiler backend to decompile the function
4. The decompiler produces `RzAnnotatedCode`, which contains the decompiled code and annotations
5. `DecompilerWidget` processes the annotations to enable features like syntax highlighting, code navigation, and context-sensitive actions
6. The formatted code is displayed to the user

Sources: [src/widgets/DecompilerWidget.cpp:250-293](), [src/widgets/DecompilerWidget.cpp:312-353]()

## Annotated Code Structure

The decompiler uses `RzAnnotatedCode` to represent decompiled code with rich annotations that enable advanced functionality. These annotations map positions in the decompiled text to offsets in the binary, enabling features such as navigation, code highlighting, and context-sensitive actions.

```mermaid
graph TD
    RAC["RzAnnotatedCode"]
    Code["Code string"]
    Annotations["Annotations vector"]
    
    RAC -->|contains| Code
    RAC -->|contains| Annotations
    
    subgraph "Annotation Types"
        Offset["Offset<br><i>Maps code position to binary offset</i>"]
        Syntax["Syntax Highlight<br><i>Code styling</i>"]
        FuncName["Function Name<br><i>Function identifier</i>"]
        VarName["Variable<br><i>Function variables</i>"]
        GlobalVar["Global Variable<br><i>Global references</i>"]
    end
    
    Annotations -->|contains| Offset
    Annotations -->|contains| Syntax
    Annotations -->|contains| FuncName
    Annotations -->|contains| VarName
    Annotations -->|contains| GlobalVar
```

The main annotation types include:
- **Offset Annotations**: Map code positions to binary offsets
- **Syntax Highlighting**: Provide styling information for code elements
- **Function Name**: Identify and enable navigation to function declarations
- **Variable Annotations**: Mark local and global variables
- **Reference Annotations**: Link to various elements in the binary (functions, globals, etc.)

The `DecompilerWidget` processes these annotations to enable features like:
- Mapping cursor positions to binary offsets
- Finding references in the decompiled code
- Syntax highlighting based on code semantics
- Context-sensitive menu actions for different code elements

Sources: [src/widgets/DecompilerWidget.cpp:615-643](), [src/widgets/DecompilerWidget.cpp:118-181]()

## User Interface and Interaction

The decompilation interface in Cutter is implemented as a dockable widget that integrates with the main UI. It provides numerous interaction methods for navigating and analyzing code.

### User Interaction Flow

```mermaid
graph TD
    subgraph "User Actions"
        Nav["Navigate to function"]
        Seek["Seek to offset"]
        RClick["Right-click"]
        DClick["Double-click"]
        Select["Select text"]
    end
    
    subgraph "Decompiler Response"
        Decomp["Decompile function"]
        UpdateCode["Update displayed code"]
        ShowMenu["Show context menu"]
        Jump["Jump to reference"]
        Copy["Copy selection"]
    end
    
    Nav -->|triggers| Decomp
    Seek -->|updates| UpdateCode
    RClick -->|displays| ShowMenu
    DClick -->|performs| Jump
    Select -->|enables| Copy
    
    subgraph "Context Menu Actions"
        Comments["Add/Edit Comments"]
        Rename["Rename Variables/Functions"]
        XRefs["Show Cross-References"]
        BrkPt["Toggle Breakpoints"]
        Debug["Debug Actions"]
    end
    
    ShowMenu -->|provides| Comments
    ShowMenu -->|provides| Rename
    ShowMenu -->|provides| XRefs
    ShowMenu -->|provides| BrkPt
    ShowMenu -->|provides| Debug
```

The decompiler widget supports various user interactions:

1. **Navigation**: 
   - Synchronizes with other views in Cutter
   - Updates decompiled code when navigating to a different function
   - Preserves scroll position in navigation history

2. **Selection and Highlighting**:
   - Highlights the current line and word under cursor
   - Highlights program counter during debugging
   - Highlights matching words throughout the code

3. **Cursor Interaction**:
   - Maps cursor positions to binary offsets
   - Enables seeking to references via double-click
   - Provides context-sensitive right-click menu

4. **Decompiler Selection**:
   - Allows switching between different decompiler backends
   - Remembers and restores user preference

Sources: [src/widgets/DecompilerWidget.cpp:412-440](), [src/widgets/DecompilerWidget.cpp:522-540]()

## Context Menu Functionality

The context menu provides actions that vary based on the element under the cursor. It's implemented through the `DecompilerContextMenu` class and offers a rich set of operations.

### Context Menu Structure

| Category | Actions |
|----------|---------|
| Copy Operations | Copy selection, Copy instruction address, Copy reference address |
| Navigation | Show in Disassembly, Graph, Hexdump, etc. |
| Comments | Add/Edit comment, Delete comment |
| Renaming | Rename function, Rename variable, Remove name |
| References | Show cross-references |
| Debugging | Add/Edit breakpoint, Continue until line, Set PC |
| Variables | Edit function variables |

The context menu is context-sensitive, showing different options depending on what's under the cursor:

- **Function names**: Allows renaming, showing cross-references
- **Variables**: Enables variable renaming and editing
- **Global references**: Provides navigation and addressing options
- **Instructions**: Offers breakpoint management and debugging actions

Sources: [src/menus/DecompilerContextMenu.cpp:18-68](), [src/menus/DecompilerContextMenu.cpp:158-266]()

## Decompiler Backends

Cutter supports multiple decompiler backends, with Ghidra as the default. The decompilation system is designed to be backend-agnostic, allowing seamless integration of different decompilers.

### Backend Selection and Management

1. **Backend Enumeration**: Available decompilers are enumerated and presented in a dropdown menu
2. **Default Selection**: Ghidra is set as the default decompiler
3. **User Preference**: The last selected decompiler is saved and restored
4. **Decompilation Process**: The selected decompiler is used for decompilation requests

The decompiler selector is disabled if only one decompiler is available, and displays an error message if no decompilers are found.

Sources: [src/widgets/DecompilerWidget.cpp:53-69](), [src/widgets/DecompilerWidget.cpp:374-378]()

## Decompiler Synchronization

The decompiler view synchronizes with other views in Cutter and maintains its own navigation history.

### Synchronization Features

- **Seek Synchronization**: Updates when navigation occurs in other views
- **Function Boundary Detection**: Determines if the current address is within the decompiled function
- **History Management**: Tracks and restores scroll positions when navigating through history
- **Event Refresh**: Updates on relevant events (comments changed, variables changed, etc.)

Sources: [src/widgets/DecompilerWidget.cpp:412-440](), [src/widgets/DecompilerWidget.cpp:87-96]()

## Technical Implementation Details

### Annotation Processing

The decompiler widget processes annotations from `RzAnnotatedCode` for various purposes:

1. **Position Mapping**: Maps positions in decompiled text to binary offsets
2. **Reference Finding**: Locates references at cursor positions
3. **UTF-8 Handling**: Converts byte offsets in UTF-8 to QString character positions
4. **Selection Highlighting**: Uses annotations for semantic highlighting

Sources: [src/widgets/DecompilerWidget.cpp:615-643](), [src/widgets/DecompilerWidget.cpp:140-181]()

### Breakpoint Integration

The decompilation view integrates with Cutter's breakpoint management:

1. **Breakpoint Display**: Highlights lines containing breakpoints
2. **Breakpoint Management**: Allows adding, removing, and editing breakpoints
3. **Multi-Breakpoint Handling**: Supports managing multiple breakpoints in a single line

When breakpoints are changed, the view updates to reflect the current state.

Sources: [src/widgets/DecompilerWidget.cpp:183-240](), [src/menus/DecompilerContextMenu.cpp:499-525]()

### Event Handling

The decompiler widget handles various events to provide a responsive user experience:

1. **Mouse Events**: Processes double-clicks for navigation and right-clicks for context menu
2. **Cursor Movement**: Updates annotations and selection based on cursor position
3. **Refresh Events**: Responds to relevant changes in the analysis

Sources: [src/widgets/DecompilerWidget.cpp:522-540](), [src/widgets/DecompilerWidget.cpp:89-96]()

## Conclusion

The decompilation system in Cutter provides a powerful interface for analyzing binary code at a higher level of abstraction. By integrating different decompiler backends and offering a rich set of interaction features, it enhances the reverse engineering workflow and makes complex code more accessible to analysts.

The system's architecture balances flexibility, performance, and usability, making it a central component of Cutter's reverse engineering capabilities.

---

# Page: Python and Jupyter Integration

# Python and Jupyter Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/img/icons/home.svg](src/img/icons/home.svg)

</details>



This document explains how Cutter integrates with Python scripting capabilities and Jupyter notebooks to enable extended functionality, automation, and interactive analysis workflows in reverse engineering tasks. These integrations allow users to harness Python's rich ecosystem while leveraging Cutter's powerful analysis capabilities.

For information about decompilation features, see [Decompilation](#5.1).

## Python Integration Architecture

Cutter provides Python integration through a Python API that exposes the functionality of the core reverse engineering engine to Python scripts and interactive sessions.

### Python API Architecture Diagram

```mermaid
graph TD
    subgraph "Cutter Application"
        CutterCore["CutterCore<br><i>Bridge to rizin</i>"]
        CorePlugin["CutterPlugin<br><i>Plugin system</i>"]
    end

    subgraph "Python Integration"
        PythonBindings["PythonBindings<br><i>C++/Python interface</i>"]
        CutterPythonAPI["CutterPythonAPI<br><i>High-level API</i>"]
        PythonInterpreter["PythonInterpreter<br><i>Embedded Python</i>"]
        PythonConsole["PythonConsole<br><i>Interactive shell</i>"]
    end

    subgraph "External Tools"
        PythonScripts["Python Scripts<br><i>Automation files</i>"]
        JupyterNotebooks["Jupyter Notebooks<br><i>Interactive analysis</i>"]
    end

    CutterCore -->|"exposes functionality"| PythonBindings
    CorePlugin -->|"extends"| PythonBindings
    PythonBindings -->|"wrapped by"| CutterPythonAPI
    CutterPythonAPI -->|"used by"| PythonInterpreter
    PythonInterpreter -->|"provides"| PythonConsole
    PythonInterpreter -->|"executes"| PythonScripts
    CutterPythonAPI -->|"imported by"| JupyterNotebooks
```

Sources: None (conceptual architecture based on system overview)

## Key Components

The Python integration in Cutter consists of several key components:

1. **Python Bindings**: Low-level interface between Cutter's C++ codebase and Python
2. **Cutter Python API**: High-level Python API for interacting with Cutter's functionality
3. **Python Console**: Interactive Python shell within Cutter for executing commands
4. **Script Support**: Ability to write and execute Python scripts for automation
5. **Jupyter Integration**: Support for using Cutter with Jupyter notebooks

The integration allows users to:
- Access and manipulate binary analysis data
- Automate repetitive analysis tasks
- Extend Cutter's functionality with custom scripts
- Create reproducible analysis workflows
- Combine Cutter's analysis capabilities with other Python libraries

## Python API Capabilities

The Python API exposes several key capabilities:

| Capability | Description |
|------------|-------------|
| Binary Analysis | Access to disassembly, decompilation, and binary data |
| Function Analysis | Analyze and manipulate functions in the binary |
| Navigation | Programmatically navigate through the binary |
| Data Access | Access to strings, sections, imports, exports, etc. |
| UI Interaction | Interact with Cutter's user interface components |
| Command Execution | Execute rizin commands directly |

Sources: None (based on typical capabilities in reverse engineering platforms)

## Jupyter Notebook Integration

Jupyter notebooks provide an interactive environment for working with Cutter, allowing analysts to combine code, documentation, and visualizations in a single document.

### Jupyter Integration Architecture

```mermaid
graph TD
    subgraph "Jupyter Environment"
        JupyterNotebook["Jupyter Notebook"]
        JupyterKernel["Jupyter Kernel<br><i>Python kernel</i>"]
    end

    subgraph "Analysis Components"
        CutterAPI["Cutter Python API"]
        DataViz["Data Visualization<br><i>matplotlib, etc.</i>"]
        AnalysisLibs["Analysis Libraries<br><i>numpy, pandas, etc.</i>"]
    end

    subgraph "Analysis Workflow"
        CodeCells["Python Code<br><i>Analysis commands</i>"]
        MarkdownCells["Documentation<br><i>Markdown text</i>"]
        Results["Analysis Results<br><i>Output and graphics</i>"]
    end

    JupyterNotebook -->|"contains"| CodeCells
    JupyterNotebook -->|"contains"| MarkdownCells
    JupyterNotebook -->|"displays"| Results
    
    CodeCells -->|"executed by"| JupyterKernel
    JupyterKernel -->|"imports"| CutterAPI
    JupyterKernel -->|"uses"| DataViz
    JupyterKernel -->|"uses"| AnalysisLibs
    
    CutterAPI -->|"produces data for"| AnalysisLibs
    AnalysisLibs -->|"feeds data to"| DataViz
    DataViz -->|"generates"| Results
```

Sources: None (conceptual workflow based on typical Jupyter integration patterns)

## Common Analysis Workflow

A typical workflow using Cutter with Jupyter notebooks involves these steps:

1. **Setup**: Import the Cutter Python API in a Jupyter notebook
2. **Binary Loading**: Load a binary file for analysis
3. **Initial Analysis**: Perform initial analysis using Cutter's capabilities
4. **Data Extraction**: Extract relevant data for further processing
5. **Custom Analysis**: Apply custom analysis techniques using Python libraries
6. **Visualization**: Create visualizations of analysis results
7. **Documentation**: Document findings and analysis process
8. **Sharing**: Share the notebook with colleagues or export findings

## Practical Use Cases

The Python and Jupyter integration enables several powerful use cases:

1. **Automated Vulnerability Analysis**: Write scripts to automatically identify patterns associated with common vulnerabilities
2. **Custom Visualization**: Create specialized visualizations of control flow graphs, call graphs, or data relationships
3. **Batch Analysis**: Process multiple files with similar characteristics
4. **Statistical Analysis**: Apply statistical methods to binary characteristics
5. **Machine Learning**: Use machine learning algorithms to identify patterns or classify code
6. **Report Generation**: Generate comprehensive reports of analysis findings
7. **Education**: Create interactive tutorials for reverse engineering concepts

## Example Applications

Examples of what can be accomplished with the Python and Jupyter integration:

- Automatically identify cryptographic algorithms in binaries
- Track data flow across complex functions
- Compare multiple versions of the same binary
- Build visualizations showing relationships between binary components
- Create custom analysis plugins using Python
- Generate detailed technical reports with embedded code, analysis, and visualizations

## Conclusion

The Python and Jupyter integration in Cutter provides powerful capabilities for extending and automating reverse engineering tasks. By combining Cutter's analysis engine with Python's flexibility and Jupyter's interactive environment, analysts can create more efficient, reproducible, and shareable analysis workflows.

Sources: None (based on general understanding of reverse engineering workflows)

---

# Page: Debugging Capabilities

# Debugging Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/AddressableItemModel.h](src/common/AddressableItemModel.h)
- [src/common/AsyncTask.h](src/common/AsyncTask.h)
- [src/common/CommandTask.cpp](src/common/CommandTask.cpp)
- [src/common/CommandTask.h](src/common/CommandTask.h)
- [src/dialogs/preferences/PreferencesDialog.cpp](src/dialogs/preferences/PreferencesDialog.cpp)
- [src/dialogs/preferences/PreferencesDialog.h](src/dialogs/preferences/PreferencesDialog.h)
- [src/dialogs/preferences/PreferencesDialog.ui](src/dialogs/preferences/PreferencesDialog.ui)
- [src/resources.qrc](src/resources.qrc)
- [src/widgets/ConsoleWidget.cpp](src/widgets/ConsoleWidget.cpp)
- [src/widgets/ConsoleWidget.h](src/widgets/ConsoleWidget.h)
- [src/widgets/ConsoleWidget.ui](src/widgets/ConsoleWidget.ui)
- [src/widgets/CutterTreeWidget.cpp](src/widgets/CutterTreeWidget.cpp)
- [src/widgets/CutterTreeWidget.h](src/widgets/CutterTreeWidget.h)
- [src/widgets/DebugActions.cpp](src/widgets/DebugActions.cpp)
- [src/widgets/DebugActions.h](src/widgets/DebugActions.h)

</details>



This page documents the debugging functionality in Cutter, a reverse engineering platform powered by rizin. Cutter provides a comprehensive set of debugging tools that allow users to analyze program execution, inspect memory and registers, and interact with the program being debugged.

## Debug Interface Overview

Cutter's debugging interface consists of multiple components that work together to provide a complete debugging experience:

```mermaid
flowchart TD
    subgraph "Debug Control Components"
        DA["DebugActions<br><i>Debug control toolbar</i>"]
        CW["ConsoleWidget<br><i>Command execution and output</i>"]
        RW["RegistersWidget<br><i>CPU registers view</i>"]
        SW["StackWidget<br><i>Stack memory view</i>"]
    end

    subgraph "Debug Operations"
        Launch["Launch Program"]
        Attach["Attach to Process"]
        Remote["Remote Debugging"]
        Emulate["Emulation"]
        
        Control["Execution Control<br>- Continue<br>- Step<br>- Step Over<br>- Step Out"]
        Trace["Trace Session"]
        Reverse["Reverse Debugging"]
    end

    DA -->|initiates| Launch
    DA -->|initiates| Attach
    DA -->|initiates| Remote
    DA -->|initiates| Emulate
    DA -->|provides| Control
    DA -->|manages| Trace
    DA -->|enables| Reverse

    Launch -->|outputs to| CW
    Attach -->|outputs to| CW
    Remote -->|outputs to| CW
    Control -->|updates| RW
    Control -->|updates| SW
    
    CW -->|sends commands to| Core["CutterCore"]
    Core -->|executes debug commands| Rizin["rizin debug API"]
```

Sources: [src/widgets/DebugActions.cpp:16-248](), [src/widgets/ConsoleWidget.cpp:41-151]()

## Debug Actions Toolbar

The Debug Actions toolbar provides the primary interface for controlling the debugging process. It includes actions for starting a debug session, controlling execution flow, and managing trace sessions.

```mermaid
flowchart LR
    subgraph "Debug Actions Toolbar"
        direction LR
        Start["Start Debug<br>Dropdown"]
        Continue["Continue/Suspend"]
        Stop["Stop Debug"]
        ContinueUntil["Continue Until<br>Dropdown"]
        StepOver["Step Over"]
        Step["Step Into"]
        StepOut["Step Out"]
        StepBack["Step Back"]
        ContinueBack["Continue Back"]
        Trace["Trace Session"]
    end

    subgraph "Start Debug Options"
        direction TB
        Debug["Start Debug"]
        Emulation["Start Emulation"]
        Attach["Attach to Process"]
        Remote["Remote Debugger"]
    end

    subgraph "Continue Until Options"
        direction TB
        Main["Continue Until Main"]
        Call["Continue Until Call"]
        Syscall["Continue Until Syscall"]
    end

    Start -->|expands to| Debug
    Start -->|expands to| Emulation
    Start -->|expands to| Attach
    Start -->|expands to| Remote
    
    ContinueUntil -->|expands to| Main
    ContinueUntil -->|expands to| Call
    ContinueUntil -->|expands to| Syscall
```

Sources: [src/widgets/DebugActions.cpp:59-116](), [src/widgets/DebugActions.cpp:82-104]()

### Debug Actions Implementation

The `DebugActions` class manages all debugging-related actions and their state. It handles the UI elements in the debug toolbar and connects them to the core functionality provided by the `CutterCore` class.

Key features include:
- Managing debug session states (running, stopped, paused)
- Toggling visibility of actions based on the current debug state
- Handling backward debugging when tracing is enabled
- Supporting multiple debugging modes (native, emulation, remote)

Sources: [src/widgets/DebugActions.cpp:16-248](), [src/widgets/DebugActions.h:12-83]()

## Debugging Workflow

Cutter supports multiple debugging workflows to accommodate different use cases:

| Debugging Type | Description | Key Features |
|----------------|-------------|--------------|
| Native Debugging | Debug a binary on the local system | Full control of execution, register viewing, memory inspection |
| Process Attachment | Attach to an already running process | Useful for debugging programs already in execution |
| Remote Debugging | Connect to a remote debugging server | Debug programs on different machines or environments |
| Emulation | Emulate program execution | Useful for quick analysis without actual execution |

### Debugging Session Management

```mermaid
sequenceDiagram
    actor User
    participant DA as DebugActions
    participant Core as CutterCore
    participant Rizin as "rizin core"
    
    alt Native Debugging
        User->>DA: Click "Start Debug"
        DA->>DA: Show NativeDebugDialog
        User->>DA: Configure arguments
        DA->>Core: startDebug()
        Core->>Rizin: Debug commands
    else Attach to Process
        User->>DA: Click "Attach to Process"
        DA->>DA: Show AttachProcDialog
        User->>DA: Select process
        DA->>Core: attachDebug(pid)
        Core->>Rizin: Debug commands
    else Remote Debugging
        User->>DA: Click "Remote Debugger"
        DA->>DA: Show RemoteDebugDialog
        User->>DA: Enter connection details
        DA->>Core: attachRemote(uri)
        Core->>Rizin: Debug commands
    else Emulation
        User->>DA: Click "Start Emulation"
        DA->>Core: startEmulation()
        Core->>Rizin: Emulation commands
    end
    
    Rizin-->>Core: Debug session started
    Core-->>DA: Update UI state
    DA-->>User: Show debug controls
```

Sources: [src/widgets/DebugActions.cpp:380-423](), [src/widgets/DebugActions.cpp:366-378](), [src/widgets/DebugActions.cpp:298-342](), [src/widgets/DebugActions.cpp:200-216]()

### Execution Control

Once a debugging session is started, Cutter provides various controls for program execution:

- **Continue/Suspend**: Resume execution or suspend the running program
- **Step**: Execute a single instruction
- **Step Over**: Execute a function call as a single step
- **Step Out**: Execute until the current function returns
- **Continue Until**: Execute until reaching specific points (main, call, syscall)

For trace sessions, Cutter also provides reverse debugging capabilities:
- **Step Back**: Step backward in the execution history
- **Continue Back**: Run backward until a significant change

Sources: [src/widgets/DebugActions.cpp:192-231]()

## Console Integration

The Console widget provides a command interface that integrates with the debugging functionality. It allows execution of rizin commands and displays output from both the debugger and the debugged program.

```mermaid
flowchart TD
    subgraph "Console Widget Components"
        OutputText["outputTextEdit<br><i>Command output and debuggee output</i>"]
        InputCombo["inputCombo<br><i>Target selection</i>"]
        RzInput["rzInputLineEdit<br><i>rizin commands</i>"]
        DebugeeInput["debugeeInputLineEdit<br><i>Input to debugged program</i>"]
        ExecButton["execButton<br><i>Execute command</i>"]
    end

    subgraph "Input Targets"
        RizinConsole["Rizin Console"]
        Debugee["Debugee Input"]
    end

    InputCombo -->|selects| RizinConsole
    InputCombo -->|selects| Debugee
    
    RizinConsole -->|activates| RzInput
    Debugee -->|activates| DebugeeInput
    
    RzInput -->|executes| CommandTask["CommandTask"]
    DebugeeInput -->|sends to| StdinRedirect["Debuggee stdin"]
    
    CommandTask -->|displays in| OutputText
    StdinRedirect -->|interacts with| DebuggedProcess["Debugged Process"]
    DebuggedProcess -->|output captured by| OutputRedirect["stdout/stderr redirection"]
    OutputRedirect -->|displays in| OutputText
    
    ExecButton -->|triggers| RzInput
```

Sources: [src/widgets/ConsoleWidget.cpp:41-151](), [src/widgets/ConsoleWidget.cpp:219-301](), [src/widgets/ConsoleWidget.ui:34-173]()

### Command Execution

The Console widget executes commands through the `CommandTask` class, which runs commands asynchronously and captures their output. Commands are executed in the context of the current debugging session.

Key features:
- Command history navigation
- Tab completion for rizin commands
- ANSI color output support
- Context-aware command execution

Sources: [src/widgets/ConsoleWidget.cpp:219-247](), [src/common/CommandTask.cpp:1-15]()

### Debuggee Interaction

When debugging a program that accepts input, the Console widget allows sending data to the program's standard input:

- A dropdown menu switches between sending commands to rizin and input to the debugged program
- Input to the debugged program is sent through a pipe or fifo
- Output from the debugged program is captured and displayed in the console

This feature is particularly useful for interactive debugging sessions where the program expects user input.

Sources: [src/widgets/ConsoleWidget.cpp:134-145](), [src/widgets/ConsoleWidget.cpp:249-301](), [src/widgets/ConsoleWidget.cpp:421-493]()

## Advanced Debugging Features

### Trace Sessions

Cutter supports trace sessions, which record program execution for later analysis:

- Start a trace session to begin recording execution
- Reverse debugging commands become available during tracing
- Step back through previously executed instructions
- Continue backward to previous points in execution

The trace functionality works with both native debugging and emulation.

Sources: [src/widgets/DebugActions.cpp:233-244]()

### Debugging Configuration

Cutter provides configuration options for debugging through the Preferences dialog. These options can be accessed from the Preferences menu under the Debug section.

```mermaid
flowchart LR
    subgraph "Debugging Configuration"
        DebugOptions["DebugOptionsWidget"]
        Preferences["PreferencesDialog"]
    end

    subgraph "Configuration Options"
        ESIL["ESIL Options"]
        StepConfig["Step Configuration"]
        ThreadConfig["Thread Handling"]
        OutputRedirect["Output Redirection"]
    end

    Preferences -->|contains| DebugOptions
    DebugOptions -->|configures| ESIL
    DebugOptions -->|configures| StepConfig
    DebugOptions -->|configures| ThreadConfig
    DebugOptions -->|configures| OutputRedirect
```

Sources: [src/dialogs/preferences/PreferencesDialog.cpp:34]()

## Limitations and Considerations

- Debugging is marked as a beta feature in Cutter, as indicated by the warning message shown when starting a debugging session.
- Windows has some limitations regarding stdin redirection for debugged programs.
- Not all binaries can be debugged; the file must have executable permissions.
- Some advanced debugging features depend on the capabilities of the underlying rizin framework.

Sources: [src/widgets/DebugActions.cpp:261-272](), [src/widgets/ConsoleWidget.cpp:255-259](), [src/widgets/DebugActions.cpp:382-391]()

---

# Page: Debug Interface

# Debug Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dialogs/preferences/PreferencesDialog.cpp](src/dialogs/preferences/PreferencesDialog.cpp)
- [src/dialogs/preferences/PreferencesDialog.h](src/dialogs/preferences/PreferencesDialog.h)
- [src/dialogs/preferences/PreferencesDialog.ui](src/dialogs/preferences/PreferencesDialog.ui)
- [src/resources.qrc](src/resources.qrc)
- [src/widgets/DebugActions.cpp](src/widgets/DebugActions.cpp)
- [src/widgets/DebugActions.h](src/widgets/DebugActions.h)

</details>



The Debug Interface in Cutter provides a comprehensive set of tools for debugging binaries. This page documents the debugging toolbar and its associated actions, explaining how to interact with Cutter's debugging capabilities. For information about the Command Console used during debugging, see [Command Console](#6.2).

## Debug Toolbar Components

The Debug Interface is primarily implemented through the `DebugActions` class which creates and manages a toolbar containing various debugging actions. This toolbar provides access to Cutter's different debugging modes and operations.

```mermaid
flowchart LR
    subgraph "Debug Toolbar Components"
        direction LR
        StartButton["Start Button\n(with dropdown)"]
        Continue["Continue/Suspend"]
        Stop["Stop/Detach"]
        ContinueUntil["Continue Until\n(with dropdown)"]
        StepOver["Step Over"]
        StepInto["Step Into"]
        StepOut["Step Out"]
        StepBack["Step Back"]
        ContinueBack["Continue Back"]
        Trace["Trace Session"]
    end
    
    StartButton --> Start["Start Debug"]
    StartButton --> Emul["Start Emulation"]
    StartButton --> Attach["Attach to Process"]
    StartButton --> Remote["Connect Remote"]
    
    ContinueUntil --> Main["Until Main"]
    ContinueUntil --> Call["Until Call"]
    ContinueUntil --> Syscall["Until Syscall"]
```

Sources: [src/widgets/DebugActions.cpp:82-116]()

## Debugging Modes

Cutter supports multiple debugging modes, all accessible from the Start button dropdown menu:

| Mode | Description | Icon |
|------|-------------|------|
| Native Debugging | Debug a binary on the local system | play_light_debug.svg |
| Emulation | Emulate execution without actually running the binary | play_light_emul.svg |
| Attach to Process | Attach to an already running process | play_light_attach.svg |
| Remote Debugging | Connect to a remote debugger | play_light_remote.svg |

Sources: [src/widgets/DebugActions.cpp:21-32](), [src/resources.qrc:23-26]()

## Debug Actions

The following table lists the primary debugging actions available in the toolbar:

| Action | Description | Shortcut | Icon |
|--------|-------------|---------|------|
| Start Debug | Start debugging the loaded binary | F9 | play_light_debug.svg |
| Continue | Continue execution until next breakpoint | F5 | media-skip-forward_light.svg |
| Suspend | Pause the running process | F5 | media-suspend_light.svg |
| Stop | Stop debugging session | - | media-stop_light.svg |
| Step Into | Execute the next instruction, following calls | F7 | step_into.svg |
| Step Over | Execute the next instruction without following calls | F8 | step_over.svg |
| Step Out | Execute until the current function returns | Ctrl+F8 | step_out.svg |
| Continue Until Main | Continue execution until the main function | - | continue_until_main.svg |
| Continue Until Call | Continue execution until a function call | - | continue_until_call.svg |
| Continue Until Syscall | Continue execution until a system call | - | continue_until_syscall.svg |

Sources: [src/widgets/DebugActions.cpp:36-56](), [src/widgets/DebugActions.cpp:59-80]()

## Advanced Debug Features

### Reverse Debugging

Cutter implements reverse debugging capabilities through a tracing mechanism, allowing step-back operations to analyze program execution history.

| Action | Description | Shortcut | Availability |
|--------|-------------|---------|--------------|
| Start/Stop Trace | Begin or end a trace recording session | - | Always when debugging |
| Step Back | Step backward to the previous instruction | Ctrl+F7 | Only when tracing is active |
| Continue Back | Run backward until a breakpoint or the beginning | Ctrl+F5 | Only when tracing is active |

Sources: [src/widgets/DebugActions.cpp:70-80](), [src/widgets/DebugActions.cpp:165-168]()

```mermaid
sequenceDiagram
    participant User
    participant DebugToolbar as "Debug Toolbar"
    participant Core as "CutterCore"
    participant Rizin as "rizin Backend"
    
    User->>DebugToolbar: Click "Start Trace"
    DebugToolbar->>Core: startTraceSession()
    Core->>Rizin: Enable instruction tracing
    
    Note over User,Rizin: Normal debugging operations continue...
    
    User->>DebugToolbar: Click "Step Back"
    DebugToolbar->>Core: stepBackDebug()
    Core->>Rizin: Execute reverse step
    Rizin-->>Core: Return to previous state
    Core-->>DebugToolbar: Update UI
    
    User->>DebugToolbar: Click "Stop Trace"
    DebugToolbar->>Core: stopTraceSession()
    Core->>Rizin: Disable instruction tracing
```

Sources: [src/widgets/DebugActions.cpp:233-244]()

## Debug Interface Architecture

The Debug Interface integrates with the rest of the Cutter application through a well-defined architecture:

```mermaid
graph TD
    subgraph "User Interface"
        DebugToolbar["Debug Toolbar"]
        DebugWidgets["Debug Widgets\n(Registers, Stack, etc.)"]
    end
    
    subgraph "Control Layer"
        DebugActions["DebugActions Class"]
        DebugTaskManager["Debug Task Manager"]
    end
    
    subgraph "Core Layer"
        CutterCore["CutterCore"]
    end
    
    subgraph "Backend"
        Rizin["rizin Debugging API"]
    end
    
    DebugToolbar -->|"User Interactions"| DebugActions
    DebugActions -->|"Triggers Debug Commands"| CutterCore
    DebugTaskManager <-->|"Manages Debug Tasks"| CutterCore
    CutterCore -->|"Executes Debug Commands"| Rizin
    Rizin -->|"Updates Debug State"| CutterCore
    CutterCore -->|"Updates"| DebugWidgets
    CutterCore -->|"State Changes"| DebugActions
    DebugActions -->|"Updates UI State"| DebugToolbar
```

Sources: [src/widgets/DebugActions.cpp:145-174]()

## Typical Debugging Workflow

A typical debug session in Cutter follows this sequence:

1. **Start Debugging**:
   - Click the Start Debug button or use the F9 shortcut
   - Configure debug parameters in the dialog that appears
   - The binary will be loaded for debugging

2. **Set Breakpoints**:
   - Set breakpoints by clicking in the disassembly margin or using the context menu

3. **Control Execution**:
   - Use Continue (F5) to run until a breakpoint is hit
   - Or use Step Into (F7)/Step Over (F8) to execute instructions incrementally
   - Use Continue Until options to run until specific events (main, call, syscall)

4. **Analyze Program State**:
   - When execution stops, examine registers, stack, and memory
   - Use the disassembly, graph, and hex dump views to inspect program state

5. **Finish Debugging**:
   - Click Stop to end the debugging session

Sources: [src/widgets/DebugActions.cpp:175-190](), [src/widgets/DebugActions.cpp:380-423]()

## Debugging Settings

Debug-related settings can be configured in Preferences under the Debug section. To access these settings:

1. Go to Edit → Preferences
2. Select the Debug category from the left sidebar

These settings control various aspects of the debugging experience, such as how memory and registers are displayed during debugging sessions.

Sources: [src/dialogs/preferences/PreferencesDialog.cpp:34]()

## Technical Implementation

The `DebugActions` class handles the initialization of debug toolbar buttons and manages their state based on the current debugging context. It communicates with CutterCore, which provides an interface to rizin's debugging API.

Key implementation details:
- Debug actions are initialized in the constructor [src/widgets/DebugActions.cpp:16-248]()
- Different debugging modes implement specific methods like `startDebug()`, `attachProcess()`, and `attachRemoteDebugger()`
- Debug action states are updated based on the debug task state [src/widgets/DebugActions.cpp:151-174]()
- Theme-specific icons are handled with the `chooseThemeIcons()` method [src/widgets/DebugActions.cpp:435-451]()

---

# Page: Command Console

# Command Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/AddressableItemModel.h](src/common/AddressableItemModel.h)
- [src/common/AsyncTask.h](src/common/AsyncTask.h)
- [src/common/CommandTask.cpp](src/common/CommandTask.cpp)
- [src/common/CommandTask.h](src/common/CommandTask.h)
- [src/widgets/ConsoleWidget.cpp](src/widgets/ConsoleWidget.cpp)
- [src/widgets/ConsoleWidget.h](src/widgets/ConsoleWidget.h)
- [src/widgets/ConsoleWidget.ui](src/widgets/ConsoleWidget.ui)
- [src/widgets/CutterTreeWidget.cpp](src/widgets/CutterTreeWidget.cpp)
- [src/widgets/CutterTreeWidget.h](src/widgets/CutterTreeWidget.h)

</details>



The Command Console in Cutter provides direct command-line access to the underlying rizin framework, allowing users to execute commands, view their output, and interact with debug targets. This page documents the architecture and functionality of the Command Console system, including its components, command execution flow, and features such as command history and auto-completion.

For information about the Debug Interface, see [Debug Interface](#6.1).

## Components and Architecture

The Command Console is implemented as a dockable widget within Cutter's UI. It consists of multiple components that work together to provide command input, execution, and display functionality.

```mermaid
graph TD
    subgraph "ConsoleWidget"
        OutputTE["outputTextEdit<br><i>Command output display</i>"]
        RzInput["rzInputLineEdit<br><i>Command input field</i>"]
        DebugeeInput["debugeeInputLineEdit<br><i>Input for debugged program</i>"]
        InputCombo["inputCombo<br><i>Target selection dropdown</i>"]
        ExecButton["execButton<br><i>Execute command button</i>"]
    end

    subgraph "Core Components"
        CommandTask["CommandTask<br><i>Asynchronous command execution</i>"]
        CutterCore["CutterCore<br><i>Interface to rizin</i>"]
        AsyncTaskManager["AsyncTaskManager<br><i>Manages background tasks</i>"]
    end

    subgraph "Auxiliary Features"
        Completer["QCompleter<br><i>Command auto-completion</i>"]
        History["Command History<br><i>Previous commands storage</i>"]
        OutputRedirect["Output Redirection<br><i>Captures stdout/stderr</i>"]
    end

    RzInput -->|"on_rzInputLineEdit_returnPressed()"| CommandExecution
    ExecButton -->|"on_execButton_clicked()"| CommandExecution
    DebugeeInput -->|"on_debugeeInputLineEdit_returnPressed()"| StdinRedirect
    InputCombo -->|"onIndexChange()"| InputTargetSwitch

    CommandExecution[/"Execute Command"/] -->|"executeCommand()"| CommandTask
    StdinRedirect[/"Send To Stdin"/] -->|"sendToStdin()"| DebugeeStdin
    CommandTask -->|"Start task"| AsyncTaskManager
    AsyncTaskManager -->|"Run in background"| CutterCore
    CutterCore -->|"Command result"| CommandTask
    CommandTask -->|"finished() signal"| OutputTE
    OutputRedirect -->|"processQueuedOutput()"| OutputTE

    RzInput -.->|"Tab completion"| Completer
    RzInput -.->|"Up/Down arrows"| History
```

Sources: 
- [src/widgets/ConsoleWidget.cpp:41-152]()
- [src/widgets/ConsoleWidget.h:22-112]()
- [src/widgets/ConsoleWidget.ui:1-190]()
- [src/common/CommandTask.h:8-35]()

## Command Execution Flow

The command console implements an asynchronous execution model where commands are executed in a background thread to maintain UI responsiveness. This diagram illustrates the complete lifecycle of a command from user input to displayed output.

```mermaid
sequenceDiagram
    participant User
    participant ConsoleWidget
    participant CommandTask
    participant AsyncTaskManager
    participant CutterCore
    participant Rizin

    User->>ConsoleWidget: Enters command
    User->>ConsoleWidget: Presses Enter or Execute button
    ConsoleWidget->>ConsoleWidget: on_rzInputLineEdit_returnPressed()
    ConsoleWidget->>ConsoleWidget: executeCommand(command)
    ConsoleWidget->>CommandTask: Create new CommandTask
    ConsoleWidget->>ConsoleWidget: Display command in output area
    ConsoleWidget->>AsyncTaskManager: start(commandTask)
    AsyncTaskManager->>CommandTask: runTask()
    CommandTask->>CutterCore: cmdTask(command)
    CutterCore->>Rizin: Execute command
    Rizin-->>CutterCore: Command result
    CutterCore-->>CommandTask: Return result
    CommandTask-->>ConsoleWidget: emit finished(result)
    ConsoleWidget->>ConsoleWidget: Display result in outputTextEdit
    ConsoleWidget->>ConsoleWidget: Add command to history
    ConsoleWidget->>ConsoleWidget: Re-enable input field
```

Sources:
- [src/widgets/ConsoleWidget.cpp:219-247]()
- [src/common/CommandTask.cpp:9-15]()

## Console Widget Modes

The Console Widget supports multiple input modes, allowing users to either send commands to rizin or input data to a debugged program.

```mermaid
stateDiagram-v2
    [*] --> "RizinConsole"
    RizinConsole --> Debugee: Debug session starts
    Debugee --> RizinConsole: Debug session ends
    RizinConsole --> RizinConsole: Execute rizin command
    Debugee --> Debugee: Send input to debugged program

    state RizinConsole {
        [*] --> Idle
        Idle --> ExecutingCommand: Enter command
        ExecutingCommand --> DisplayingOutput: Command completes
        DisplayingOutput --> Idle: Ready for next command
    }

    state Debugee {
        [*] --> WaitingForInput
        WaitingForInput --> SendingInput: Enter input
        SendingInput --> WaitingForInput: Input sent
    }
```

Sources:
- [src/widgets/ConsoleWidget.cpp:134-145]()
- [src/widgets/ConsoleWidget.cpp:249-260]()
- [src/widgets/ConsoleWidget.cpp:262-273]()

## Features

### Command Auto-completion

The console provides auto-completion for rizin commands, making it easier for users to find and execute commands.

```mermaid
flowchart TD
    User["User"] -->|"Types partial command"| InputField["rzInputLineEdit"]
    InputField -->|"Text changed"| UpdateCompletion["updateCompletion()"]
    User -->|"Presses Tab"| TriggerCompletion["triggerCompletion()"]
    
    UpdateCompletion -->|"Get completions"| CutterCore["Core()->autocomplete()"]
    CutterCore -->|"Return command list"| CompletionModel["completionModel"]
    CompletionModel -->|"Update"| Completer["completer"]
    TriggerCompletion -->|"Show"| CompleterPopup["completer->popup()"]
    
    User -->|"Selects completion"| CompleterPopup
    CompleterPopup -->|"Apply selection"| InputField
```

Sources:
- [src/widgets/ConsoleWidget.cpp:90-96]()
- [src/widgets/ConsoleWidget.cpp:347-385]()

### Command History

The console maintains a history of previously executed commands, allowing users to quickly recall and reuse them.

| Feature | Implementation | Key Binding | Description |
|---------|---------------|-------------|-------------|
| History Navigation | historyPrev(), historyNext() | Up/Down Arrows | Navigate through command history |
| History Storage | historyAdd() | Automatic | Adds executed commands to history |
| History Size | maxHistoryEntries | Configurable | Limits size of history (default: 100) |

Sources:
- [src/widgets/ConsoleWidget.cpp:318-346]()
- [src/widgets/ConsoleWidget.cpp:406-419]()

### Output Redirection

The Console Widget can capture and display output from rizin that would normally go to stdout and stderr. This feature is particularly useful when running Cutter as a GUI application where terminal output might not be visible.

```mermaid
flowchart TD
    subgraph "Output Redirection"
        Redirection["redirectOutput()"]
        RedirectStdout["Redirect stdout"]
        RedirectStderr["Redirect stderr"]
        PipeSocket["pipeSocket (QLocalSocket)"]
        ProcessOutput["processQueuedOutput()"]
    end

    subgraph "Console Display"
        OutputTextEdit["outputTextEdit"]
    end

    Redirection -->|"Platform-specific implementation"| RedirectStdout
    Redirection -->|"Platform-specific implementation"| RedirectStderr
    RedirectStdout -->|"Write to pipe"| PipeSocket
    RedirectStderr -->|"Write to pipe"| PipeSocket
    PipeSocket -->|"readyRead() signal"| ProcessOutput
    ProcessOutput -->|"Parse and format"| OutputTextEdit
```

Sources:
- [src/widgets/ConsoleWidget.cpp:421-493]()
- [src/widgets/ConsoleWidget.cpp:19-33]()

### Debuggee Input

When debugging a program, the Console can be switched to a mode that allows sending input directly to the debugged program's stdin.

| Input Target | Purpose | Implementation |
|--------------|---------|----------------|
| RizinConsole | Send commands to rizin | executeCommand() |
| Debugee | Send input to debugged program | sendToStdin() |

Sources:
- [src/widgets/ConsoleWidget.cpp:249-260]()
- [src/widgets/ConsoleWidget.cpp:262-273]()
- [src/widgets/ConsoleWidget.ui:83-102]()

## Implementation Details

### Class Structure

The Command Console is primarily implemented through the `ConsoleWidget` class, which integrates with Cutter's core systems.

```mermaid
classDiagram
    class CutterDockWidget {
        +QWidget* widgetToFocusOnRaise()
    }
    
    class ConsoleWidget {
        -Ui::ConsoleWidget *ui
        -QAction *actionWrapLines
        -QStringList history
        -bool completionActive
        -QStringListModel completionModel
        -QCompleter *completer
        -QSharedPointer<CommandTask> commandTask
        
        +addOutput(QString)
        +addDebugOutput(QString)
        +focusInputLineEdit()
        -executeCommand(QString)
        -sendToStdin(QString)
        -historyNext()
        -historyPrev()
        -redirectOutput()
        -processQueuedOutput()
    }
    
    class CommandTask {
        -QString cmd
        -ColorMode colorMode
        
        +finished(QString) signal
        #runTask()
    }
    
    class AsyncTask {
        +run()
        +wait()
        +interrupt()
        #runTask() virtual
    }
    
    CutterDockWidget <|-- ConsoleWidget
    AsyncTask <|-- CommandTask
    ConsoleWidget --> CommandTask : creates
```

Sources:
- [src/widgets/ConsoleWidget.h:22-112]()
- [src/common/CommandTask.h:8-35]()
- [src/common/AsyncTask.h:16-61]()

### Platform-Specific Considerations

The Console Widget implementation includes platform-specific code for features such as output redirection and input handling.

| Platform | Specific Implementation | Files |
|----------|-------------------------|-------|
| Windows | Named pipes for output redirection | [src/widgets/ConsoleWidget.cpp:19-27]() |
| Unix/Linux | File descriptors and FIFOs | [src/widgets/ConsoleWidget.cpp:28-33]() |
| Haiku | Special O_ASYNC handling | [src/widgets/ConsoleWidget.cpp:439-442]() |

Sources:
- [src/widgets/ConsoleWidget.cpp:19-33]()
- [src/widgets/ConsoleWidget.cpp:444-493]()

## Usage

### Executing Commands

To execute a command in the Console:

1. Type the command in the input field
2. Press Enter or click the execute button
3. The command and its output will be displayed in the output area

The console supports all rizin commands. Type `?` to see a list of available commands.

### Console Options

The Console Widget provides several options accessible through its context menu:

| Option | Description | Implementation |
|--------|-------------|----------------|
| Clear Output | Clears the console output area | [src/widgets/ConsoleWidget.cpp:75-82]() |
| Wrap Lines | Toggles line wrapping in the output area | [src/widgets/ConsoleWidget.cpp:84-88]() |

Sources:
- [src/widgets/ConsoleWidget.cpp:75-88]()
- [src/widgets/ConsoleWidget.cpp:308-315]()

### Keyboard Shortcuts

The Console Widget implements several keyboard shortcuts to enhance usability:

| Shortcut | Action | Implementation |
|----------|--------|----------------|
| Ctrl+L | Clear output | [src/widgets/ConsoleWidget.cpp:79-82]() |
| Ctrl+` or `;` | Toggle console visibility | [src/widgets/ConsoleWidget.cpp:63-73]() |
| Up Arrow | Previous command in history | [src/widgets/ConsoleWidget.cpp:118-120]() |
| Down Arrow | Next command in history | [src/widgets/ConsoleWidget.cpp:122-124]() |
| Tab | Trigger command completion | [src/widgets/ConsoleWidget.cpp:126-127]() |
| Esc | Clear input field | [src/widgets/ConsoleWidget.cpp:106-115]() |

Sources:
- [src/widgets/ConsoleWidget.cpp:63-127]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.lgtm.yml](.lgtm.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/apidoc.py](docs/apidoc.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/contributing/code/ide-setup.rst](docs/source/contributing/code/ide-setup.rst)

</details>



This guide provides essential information for developers who want to contribute to Cutter. It covers setting up a development environment, building the project, code style requirements, and contribution workflow.

## Prerequisites

Before you start developing Cutter, you should have:

- A C++ development environment
- Git for version control
- Familiarity with Qt framework (version 5.9 or higher)
- Basic understanding of CMake build system

For detailed installation of these tools, see [Building and Installation](#1.1).

## Getting the Source Code

To get the Cutter source code, clone the repository with its submodules:

```bash
git clone --recurse-submodules https://github.com/rizinorg/cutter
cd cutter
```

The `--recurse-submodules` flag is essential as Cutter uses rizin as a submodule.

Sources: [README.md:16-22]()

## Development Environment Setup

Cutter can be developed using various IDEs. The project provides support files for several popular options.

### IDE Recommendations

```mermaid
flowchart LR
    subgraph "Development Environments"
        QtCreator["Qt Creator<br>Native Qt Integration"]
        VSCode["Visual Studio Code<br>Cross-platform"]
        CLion["CLion<br>JetBrains IDE"]
        VS["Visual Studio<br>Windows-focused"]
    end
    
    subgraph "IDE Features"
        UI["UI/.ui Editing"]
        Formatting["Code Formatting<br>clang-format"]
        CMake["CMake Integration"]
        QtDebug["Qt Type Debugging"]
    end
    
    QtCreator --> UI
    QtCreator --> Formatting
    QtCreator --> CMake
    QtCreator --> QtDebug
    
    VSCode --> Formatting
    VSCode --> CMake
    
    CLion --> Formatting
    CLion --> CMake
    CLion --> QtDebug
    
    VS --> Formatting
    VS --> CMake
    VS --> QtDebug
```

For detailed IDE setup instructions, see the dedicated documentation at [docs/source/contributing/code/ide-setup.rst](). The document covers:

- Qt Creator configuration
- Visual Studio Code setup with recommended extensions
- CLion configuration
- Visual Studio setup on Windows

Sources: [docs/source/contributing/code/ide-setup.rst:1-201]()

## Building Cutter

### Basic Build Process

For a quick development build:

```bash
# Linux/macOS
cmake -B build
cmake --build build

# Windows (PowerShell)
cmake -B build
cmake --build build
```

### CMake Configuration Options

The most important CMake options for development are:

| Option | Description | Default |
|--------|-------------|---------|
| `CUTTER_USE_BUNDLED_RIZIN` | Build with rizin from submodule | ON |
| `CUTTER_ENABLE_PYTHON` | Enable Python support | OFF |
| `CUTTER_ENABLE_PYTHON_BINDINGS` | Generate Python bindings | OFF |
| `CUTTER_ENABLE_GRAPHVIZ` | Enable Graphviz for graphs | ON |
| `CUTTER_ENABLE_KSYNTAXHIGHLIGHTING` | Use KSyntaxHighlighting | ON |
| `CUTTER_QT` | Qt major version to use (5 or 6) | 6 |

For development, the recommended configuration is:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug
```

For a complete list of build options, see [Building](#1.1).

Sources: [docs/source/building.rst:98-126](), [docs/source/building.rst:248-280]()

## Code Style and Formatting

Cutter uses clang-format to maintain consistent code style. The configuration is defined in the `_clang-format` file in the repository root.

### Using clang-format

All code contributions must be formatted according to the project's style. You can use clang-format directly or through IDE integrations:

```bash
# Format a specific file
clang-format -i path/to/file.cpp

# Format all files modified in your branch
python scripts/clang-format.py
```

The CI system automatically checks code formatting, and PRs with incorrect formatting will fail.

```mermaid
flowchart TD
    A["Write Code"] --> B["Format with clang-format"]
    B --> C["Commit Changes"]
    C --> D["Push to GitHub"]
    D --> E["CI Checks Formatting"]
    E -->|"Format OK"| F["Review Process"]
    E -->|"Format Issues"| G["Fix Formatting"]
    G --> C
```

Sources: [.github/workflows/linter.yml:1-62]()

## Continuous Integration

Cutter uses GitHub Actions for continuous integration. Understanding the CI process helps ensure your changes pass all checks.

### CI Workflows

The following CI workflows run on every pull request:

1. **Build Tests** - Builds Cutter on multiple platforms (Linux, macOS, Windows)
2. **Linter** - Checks code formatting using clang-format
3. **Coverity Scan** - Performs static analysis (runs on schedule, not per PR)
4. **Documentation** - Builds and deploys documentation (on merge to dev)
5. **Plugin Tests** - Verifies plugin compatibility

### Build Matrix

Cutter is tested on various configurations:

| Platform | Qt Versions | Build Types |
|----------|-------------|-------------|
| Linux    | 5, 6        | Regular, System deps |
| macOS    | 6           | x86_64, arm64 |
| Windows  | 6           | MSVC |

Sources: [.github/workflows/ci.yml:22-575](), [.github/workflows/linter.yml:1-62](), [.github/workflows/coverity-scan.yml:1-66](), [.github/workflows/docs.yml:1-33]()

## Project Structure

Understanding the project structure helps navigate the codebase efficiently.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Cutter Root"]
        Src["src/<br>Source Code"]
        Rizin["rizin/<br>Rizin Submodule"]
        Docs["docs/<br>Documentation"]
        Tests["test/<br>Tests"]
        Scripts["scripts/<br>Build Scripts"]
        GitHub[".github/<br>CI Workflows"]
    end
    
    Root --> Src
    Root --> Rizin
    Root --> Docs
    Root --> Tests
    Root --> Scripts
    Root --> GitHub
    
    subgraph "Source Code Organization"
        Core["core/<br>Core Components"]
        Widgets["widgets/<br>UI Widgets"]
        Dialogs["dialogs/<br>Dialog Windows"]
        Menus["menus/<br>Menu Items"]
        Common["common/<br>Utilities"]
        Plugins["plugins/<br>Plugin System"]
    end
    
    Src --> Core
    Src --> Widgets
    Src --> Dialogs
    Src --> Menus
    Src --> Common
    Src --> Plugins
```

### Key Components

1. **CutterCore** - Bridge between Cutter UI and rizin
2. **MainWindow** - Main application window and UI management
3. **Widgets** - Specialized widgets for different aspects of reverse engineering
4. **Plugins** - Native and Python plugin system

Sources: [README.md:1-64]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant D as Developer
    participant G as GitHub
    participant CI as CI System
    participant M as Maintainers
    
    D->>D: Fork repository
    D->>D: Clone locally
    D->>D: Create feature branch
    D->>D: Make changes
    D->>D: Run clang-format
    D->>D: Build and test locally
    D->>G: Push branch
    D->>G: Create Pull Request
    G->>CI: Trigger CI workflows
    CI->>G: Report results
    G->>M: Notify of PR
    M->>G: Review code
    alt Changes requested
        M->>D: Request changes
        D->>D: Make revisions
        D->>G: Update PR
        G->>CI: Re-trigger CI
    else Approved
        M->>G: Approve and merge
    end
```

### Steps to Contribute

1. **Fork and Clone**
   - Fork the repository on GitHub
   - Clone your fork locally
   - Set up upstream remote

2. **Create a Feature Branch**
   - Always create a new branch for your changes
   - Use descriptive branch names

3. **Make Your Changes**
   - Follow the code style guidelines
   - Ensure your code builds without warnings
   - Add tests if applicable

4. **Submit a Pull Request**
   - Push your branch to your fork
   - Create a pull request against the `dev` branch
   - Describe your changes thoroughly
   - Reference any related issues

5. **Address Review Feedback**
   - Make requested changes
   - Respond to comments
   - Re-push to update the PR

Sources: [README.md:43-44]()

## Building and Packaging

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build System"
        CMake["CMake<br>Build Configuration"]
        Meson["Meson<br>For Rizin"]
        Ninja["Ninja<br>Build Tool"]
        Deps["fetch_deps.sh<br>Dependencies"]
    end
    
    subgraph "Source Files"
        CppFiles["C++ Source Files"]
        Headers["Header Files"]
        UIFiles["Qt UI Files"]
        Resources["Resources"]
    end
    
    subgraph "Build Products"
        Binary["Cutter Binary"]
        Plugins["Plugin Libraries"]
        Packages["Distribution Packages<br>AppImage/DMG/ZIP"]
    end
    
    Source["Source Code"] --> CppFiles
    Source --> Headers
    Source --> UIFiles
    Source --> Resources
    
    CMake --> Deps
    CMake --> Meson
    CMake --> Ninja
    
    CppFiles --> Ninja
    Headers --> Ninja
    UIFiles --> Ninja
    Resources --> Ninja
    
    Ninja --> Binary
    Ninja --> Plugins
    
    Binary --> Packages
    Plugins --> Packages
```

### Creating Packages

The project supports creating packages for different platforms:

- **Linux**: AppImage
- **Windows**: ZIP archive
- **macOS**: DMG image

The packaging process is automated in CI but can be run locally:

```bash
# Linux AppImage
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON -DCUTTER_APPIMAGE_BUILD=ON
cmake --build build
cmake --build build --target package

# macOS DMG
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON
cmake --build build
cmake --build build --target package

# Windows ZIP
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON
cmake --build build
cmake --build build --target package
```

Sources: [.github/workflows/ci.yml:22-575](), [docs/source/building.rst:136-160]()

## Plugin Development

Cutter supports both native C++ plugins and Python plugins. When developing Cutter itself, understanding the plugin architecture is important as it defines extensible interfaces in the core code.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Plugin System"
        IPlugin["CutterPlugin<br>Interface"]
        CPP["Native C++ Plugins"]
        Python["Python Plugins"]
        Manager["CutterPluginManager"]
    end
    
    subgraph "Plugin Types"
        DecompilerPlugin["DecompilerPlugin"]
        AnalysisPlugin["AnalysisPlugin"]
        CorePlugin["CorePlugin"]
        UIPlugin["UIPlugin"]
    end
    
    IPlugin --> DecompilerPlugin
    IPlugin --> AnalysisPlugin
    IPlugin --> CorePlugin
    IPlugin --> UIPlugin
    
    CPP --> IPlugin
    Python --> IPlugin
    
    Manager --> CPP
    Manager --> Python
```

For details on plugin development, see the dedicated documentation in the Cutter repository.

Sources: [README.md:47-54]()

## Documentation

### Building Documentation

The documentation is built using Sphinx:

```bash
# Install dependencies
pip install -U sphinx breathe sphinx-rtd-theme recommonmark

# Build docs
cd docs
make html
```

The generated documentation will be available in `docs/build/html`.

Sources: [.github/workflows/docs.yml:1-33](), [docs/.gitignore:1-5](), [docs/apidoc.py:1-136]()

## Troubleshooting

### Common Development Issues

- **CMake can't find Qt**: Specify Qt path using `-DCMAKE_PREFIX_PATH=/path/to/qt`
- **Rizin libraries not found**: Use `-DCUTTER_USE_BUNDLED_RIZIN=ON` or add Rizin to `LD_LIBRARY_PATH`
- **Build errors after updating**: Try cleaning the build directory or updating submodules

For more detailed troubleshooting, see [Building](#1.1).

Sources: [docs/source/building.rst:286-350]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.lgtm.yml](.lgtm.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/contributing/code/ide-setup.rst](docs/source/contributing/code/ide-setup.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/re.rizin.cutter.appdata.xml](src/re.rizin.cutter.appdata.xml)

</details>



The Cutter build system is a CMake-based infrastructure that handles the compilation, dependency management, and packaging of the Cutter application across multiple platforms. This document explains the architecture and components of the build system, how to configure build options, and how continuous integration is set up.

## Overview

Cutter uses CMake as its primary build system with support for building on Windows, Linux, and macOS. The build system manages dependencies (including the bundled Rizin reverse engineering framework), handles various build configurations, and provides tools for creating distributable packages.

**Diagram: Build System Architecture**

```mermaid
graph TD
    subgraph "Build Configuration"
        CMakeMain["CMakeLists.txt<br><i>Main configuration</i>"]
        CMakeSrc["src/CMakeLists.txt<br><i>Source configuration</i>"]
        BuildOpts["Build Options<br><i>Feature flags & dependencies</i>"]
    end

    subgraph "Build Process"
        CMakeGen["CMake Generate<br><i>Create build files</i>"]
        BuildExec["Build Execution<br><i>Compile source</i>"]
        Package["Package<br><i>Create distributables</i>"]
    end

    subgraph "CI Systems"
        GHActions["GitHub Actions<br><i>Linux, macOS, Windows</i>"]
        AppVeyor["AppVeyor<br><i>Windows alternate CI</i>"]
    end

    CMakeMain -->|"defines"| BuildOpts
    CMakeMain -->|"includes"| CMakeSrc
    BuildOpts -->|"configures"| CMakeGen
    CMakeGen -->|"creates"| BuildExec
    BuildExec -->|"produces"| CutterExec["Cutter Executable"]
    BuildExec -->|"optional"| Package

    GHActions -->|"automates"| CMakeGen
    GHActions -->|"automates"| BuildExec
    GHActions -->|"automates"| Package
    AppVeyor -->|"automates"| CMakeGen
    AppVeyor -->|"automates"| BuildExec
    AppVeyor -->|"automates"| Package
```

Sources: [CMakeLists.txt](), [src/CMakeLists.txt](), [.github/workflows/ci.yml](), [.appveyor.yml]()

## CMake Configuration Structure

The Cutter build system is primarily organized around two main CMake files:

1. **Root CMakeLists.txt**: Defines global project settings, build options, and includes subdirectories
2. **src/CMakeLists.txt**: Contains source file definitions and executable configuration

**Diagram: CMake Configuration Hierarchy**

```mermaid
graph TD
    RootCMake["CMakeLists.txt<br><i>Project definition</i>"] 
    SrcCMake["src/CMakeLists.txt<br><i>Source configuration</i>"]
    DistCMake["dist/CMakeLists.txt<br><i>Packaging</i>"]
    CMakeModules["cmake/*.cmake<br><i>Helper modules</i>"]
    
    RootCMake -->|"includes"| CMakeModules
    RootCMake -->|"add_subdirectory"| SrcCMake
    RootCMake -->|"if CUTTER_ENABLE_PACKAGING"| DistCMake
    
    subgraph "Source Configuration"
        SrcCMake -->|"defines"| Sources["Source files<br><i>SOURCES, HEADER_FILES</i>"]
        SrcCMake -->|"defines"| UI["UI files<br><i>UI_FILES</i>"]
        SrcCMake -->|"defines"| Resources["Resources<br><i>QRC_FILES</i>"]
        SrcCMake -->|"creates"| CutterTarget["Cutter executable<br><i>add_executable</i>"]
    end
```

Sources: [CMakeLists.txt:1-207](), [src/CMakeLists.txt:1-150](), [src/CMakeLists.txt:400-470]()

## Build Options

Cutter's build system provides various configuration options that can be enabled or disabled to customize the build. These options are defined in the main CMakeLists.txt and can be set via command-line arguments to CMake or through a CMake GUI.

### Key Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `CUTTER_USE_BUNDLED_RIZIN` | ON | Use Rizin from submodule instead of system |
| `CUTTER_ENABLE_PYTHON` | OFF | Enable Python integration |
| `CUTTER_ENABLE_PYTHON_BINDINGS` | OFF | Generate Python bindings with Shiboken |
| `CUTTER_ENABLE_KSYNTAXHIGHLIGHTING` | AUTO | Use KSyntaxHighlighting for code highlighting |
| `CUTTER_ENABLE_GRAPHVIZ` | AUTO | Enable Graphviz for graph layouts |
| `CUTTER_ENABLE_PACKAGING` | OFF | Enable building platform-specific packages |
| `CUTTER_QT` | 6 | Qt major version to use (5 or 6) |
| `CUTTER_ENABLE_SIGDB` | OFF | Download and install sigdb (only with bundled Rizin) |

Sources: [CMakeLists.txt:13-34](), [docs/source/building.rst:248-265]()

### Example Build Configuration

To build Cutter with Python support and Python bindings:

```bash
cmake -B build -DCUTTER_ENABLE_PYTHON=ON -DCUTTER_ENABLE_PYTHON_BINDINGS=ON
cmake --build build
```

## Dependency Management

The build system handles both required and optional dependencies:

**Diagram: Dependency Management**

```mermaid
graph TD
    subgraph "Required Dependencies"
        CMake["CMake"]
        Rizin["Rizin<br><i>Core RE Framework</i>"]
        Qt["Qt6/Qt5<br><i>GUI Framework</i>"]
    end
    
    subgraph "Optional Dependencies"
        Python["Python 3.5+<br><i>For scripting support</i>"]
        Graphviz["Graphviz<br><i>Graph visualization</i>"]
        KSyntax["KSyntaxHighlighting<br><i>Code highlighting</i>"]
        PySide["PySide/Shiboken<br><i>Python bindings</i>"]
    end
    
    subgraph "Dependency Sources"
        Bundled["Bundled<br><i>Git submodules</i>"]
        System["System<br><i>OS packages</i>"]
        FetchDeps["fetch_deps.sh<br><i>Script download</i>"]
    end
    
    Rizin -->|"if CUTTER_USE_BUNDLED_RIZIN=ON"| Bundled
    Rizin -->|"if CUTTER_USE_BUNDLED_RIZIN=OFF"| System
    Qt --> System
    Qt -->|"for Windows/macOS"| FetchDeps
    Python --> System
    Graphviz --> System
    KSyntax --> System
    PySide --> System
    PySide -->|"for Windows/macOS"| FetchDeps
```

Sources: [CMakeLists.txt:80-90](), [.github/workflows/ci.yml:189-192](), [scripts/fetch_deps.sh]() (mentioned in CI files)

## Platform-Specific Build Considerations

### Linux

On Linux, the build system primarily relies on system-provided dependencies through package managers. The build process is straightforward with CMake:

```bash
mkdir build && cd build
cmake ..
cmake --build .
```

The `fetch_deps.sh` script is used in CI builds to ensure consistent dependency versions.

Sources: [docs/source/building.rst:105-119](), [.github/workflows/ci.yml:189-192]()

### Windows

Windows builds require special handling:

- Uses Visual Studio or Ninja generators
- Can download dependencies via `fetch_deps.sh` script
- Special handling for Windows-specific paths and libraries
- AppVeyor CI provides additional Windows build testing

```powershell
cmake -B build -DCMAKE_PREFIX_PATH=C:\Qt\6.7.2\msvc2019_64\bin
cmake --build build
```

Sources: [docs/source/building.rst:178-212](), [.appveyor.yml:34-54]()

### macOS

macOS builds typically use Homebrew for dependencies and have platform-specific options:

```bash
mkdir build
cd build
cmake .. -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qt6
make
```

Special handling exists for creating macOS application bundles (`.dmg` files) with the correct frameworks included.

Sources: [docs/source/building.rst:216-245](), [.github/workflows/ci.yml:456-498]()

## Continuous Integration

Cutter employs several CI systems to ensure builds work across platforms:

**Diagram: CI Workflow**

```mermaid
flowchart TD
    Trigger["Code Change<br><i>Push or PR</i>"]
    
    subgraph "GitHub Actions"
        CheckChanges["Filter Changes<br><i>Determine what to build</i>"]
        LinuxBuild["Linux Build<br><i>Multiple configurations</i>"]
        MacOSBuild["macOS Build<br><i>x86_64 and ARM64</i>"]
        WindowsBuild["Windows Build<br><i>MSVC 2019</i>"]
        Artifacts["Create Artifacts<br><i>AppImage, DMG, ZIP</i>"]
        TestPlugins["Plugin Test<br><i>Verify plugin compilation</i>"]
    end
    
    subgraph "AppVeyor"
        WindowsBuildAV["Windows Build<br><i>Alternative pipeline</i>"]
    end
    
    Trigger --> CheckChanges
    CheckChanges --> LinuxBuild
    CheckChanges --> MacOSBuild
    CheckChanges --> WindowsBuild
    LinuxBuild --> Artifacts
    MacOSBuild --> Artifacts
    WindowsBuild --> Artifacts
    Artifacts --> TestPlugins
    
    Trigger -->|"For specific branches"| WindowsBuildAV
```

Both GitHub Actions and AppVeyor are configured to:
1. Clone the repository with submodules
2. Install or download dependencies
3. Configure the build with CMake
4. Build the application
5. Create packages for distribution
6. Upload artifacts or release builds

Sources: [.github/workflows/ci.yml:20-662](), [.appveyor.yml:1-85]()

## Creating Release Packages

The build system includes functionality to create distributable packages for different platforms:

### Package Types by Platform

| Platform | Package Type | CMake Target | Notes |
|----------|--------------|------------|-------|
| Linux | AppImage | `package` | Self-contained executable bundle |
| Windows | ZIP archive | `package` | Contains executable and DLLs |
| macOS | DMG disk image | `package` | Contains application bundle (.app) |

To enable packaging, configure CMake with:

```bash
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON
```

For distributing all required dependencies:

```bash
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON -DCUTTER_PACKAGE_DEPENDENCIES=ON
```

Sources: [CMakeLists.txt:23-30](), [src/CMakeLists.txt:581-583](), [.github/workflows/ci.yml:241-276]()

## Additional Build Tools and Scripts

Several scripts and tools assist with the build process:

1. **fetch_deps.sh**: Downloads dependencies for CI builds and provides consistent versions
2. **get_version.py**: Extracts version information for packaging
3. **appimage_embed_python.sh**: Configures Python in AppImage packages
4. **clang-format.py**: Ensures code style consistency

Sources: [.github/workflows/ci.yml:189](), [.github/workflows/ci.yml:241](), [.github/workflows/ci.yml:244](), [.github/workflows/linter.yml:59]()

## Using the Build System for Development

For developers working on Cutter, the recommended build configuration is:

```bash
# Clone the repository with submodules
git clone --recurse-submodules https://github.com/rizinorg/cutter

# Create build directory
cmake -B build -DCUTTER_ENABLE_PYTHON=ON

# Build Cutter
cmake --build build

# Run Cutter
./build/cutter
```

For development environments and IDE integration, see [Development Environment Setup](#7.2) for detailed information on configuring Visual Studio Code, Qt Creator, and other IDEs to work with Cutter's build system.

Sources: [docs/source/building.rst:10-20](), [docs/source/contributing/code/ide-setup.rst:1-201]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/Translations.cmake](cmake/Translations.cmake)
- [scripts/deploy_translations.sh](scripts/deploy_translations.sh)
- [scripts/deploy_translations_rsa.enc](scripts/deploy_translations_rsa.enc)

</details>



This document explains the internationalization (i18n) system in Cutter, which enables the application to be translated into multiple languages. It covers how translation files are organized, built, and deployed, as well as how developers can contribute to translations.

## Translation File Organization

Cutter uses Qt's translation system, with translation files stored in the `.ts` format (Qt Linguist XML format). Each supported language has its own translation file within the `translations` directory, organized by language code.

**Translation File Structure Diagram**

```mermaid
graph TD
    TransDir["translations/"]
    TSFiles["TS_FILES (CMake Variable)"]
    
    AR["ar/cutter_ar.ts"]
    DE["de/cutter_de.ts"]
    ES["es-ES/cutter_es.ts"]
    FR["fr/cutter_fr.ts"]
    ZH["zh-CN/cutter_zh.ts"]
    
    TransDir --> AR
    TransDir --> DE
    TransDir --> ES
    TransDir --> FR
    TransDir --> ZH
    TransDir --> OtherLangs["Other language files..."]
    
    TSFiles -.-> AR
    TSFiles -.-> DE
    TSFiles -.-> ES
    TSFiles -.-> FR
    TSFiles -.-> ZH
    TSFiles -.-> OtherLangs
```

Sources: [cmake/Translations.cmake:1-23]()

## Translation Build System

The translation build process is managed through CMake, which converts the `.ts` source files to binary `.qm` files that are loaded at runtime. This process is automatically incorporated into the main build system.

**Translation Build Process Diagram**

```mermaid
flowchart TD
    TSFiles["TS_FILES (CMake Variable)"]
    QTLinguist["Qt Linguist Tools"]
    QMFiles["qmFiles (Compiled Translations)"]
    BuildSystem["translations (CMake Target)"]
    Installation["install (CMake Command)"]
    
    TSFiles --> QTLinguist
    QTLinguist --> QMFiles
    QMFiles --> BuildSystem
    BuildSystem --> Installation
    Installation --> InstallDir["CUTTER_INSTALL_DATADIR/translations"]
```

Sources: [cmake/Translations.cmake:26-41]()

The build process supports both Qt5 and Qt6, using the appropriate linguist tools based on the Qt version specified in the build configuration. The compiled `.qm` files are installed to the `translations` directory within Cutter's data directory.

## Supported Languages

Cutter currently supports multiple languages as defined in the translation build system.

| Language | Translation File |
|----------|------------------|
| Arabic | translations/ar/cutter_ar.ts |
| Bengali | translations/bn/cutter_bn.ts |
| Catalan | translations/ca/cutter_ca.ts |
| German | translations/de/cutter_de.ts |
| Spanish | translations/es-ES/cutter_es.ts |
| Persian | translations/fa/cutter_fa.ts |
| French | translations/fr/cutter_fr.ts |
| Hebrew | translations/he/cutter_he.ts |
| Hindi | translations/hi/cutter_hi.ts |
| Italian | translations/it/cutter_it.ts |
| Korean | translations/ko/cutter_ko.ts |
| Japanese | translations/ja/cutter_ja.ts |
| Dutch | translations/nl/cutter_nl.ts |
| Portuguese | translations/pt-PT/cutter_pt.ts |
| Romanian | translations/ro/cutter_ro.ts |
| Russian | translations/ru/cutter_ru.ts |
| Turkish | translations/tr/cutter_tr.ts |
| Ukrainian | translations/uk/cutter_uk.ts |
| Urdu | translations/ur-PK/cutter_ur.ts |
| Chinese | translations/zh-CN/cutter_zh.ts |
| Vietnamese | translations/vi/cutter_vi.ts |

Sources: [cmake/Translations.cmake:1-23]()

## Translation Workflow with Crowdin

Cutter uses Crowdin, a localization management platform, to manage translations. New translatable strings are extracted from the source code and made available to translators through the Crowdin platform.

**Translation Management Workflow**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CutterRepo as "Cutter Repository"
    participant Script as "deploy_translations.sh"
    participant TransRepo as "cutter-translations Repository"
    participant Crowdin as "Crowdin Platform"
    
    Dev->>CutterRepo: Update source code with tr() calls
    Dev->>Script: Run deploy_translations.sh
    Script->>CutterRepo: Get translations submodule
    Script->>Script: Generate Translations.ts from cutter_fr_FR.ts
    Script->>TransRepo: Push Translations.ts
    Crowdin->>TransRepo: Fetch Translations.ts
    Crowdin-->>TransRepo: Push updated translations
    TransRepo-->>CutterRepo: Pull updated translations
```

Sources: [scripts/deploy_translations.sh:1-33]()

The deployment script automates several steps:
1. Updates the translations submodule
2. Runs `lupdate` to extract translatable strings from source code
3. Generates a single translation file for Crowdin
4. Pushes the translation file to the `cutter-translations` repository

## Adding Translatable Strings in Code

To make strings translatable in Cutter, developers must use Qt's `tr()` function in the source code. This marks strings for extraction and translation.

**Translation Integration in Source Code**

```mermaid
graph TD
    SourceCode["C++ Source Code"]
    TRFunction["tr() Function"]
    LUpdate["lupdate Tool"]
    TSFiles["TS_FILES (.ts files)"]
    
    SourceCode -->|"Contains"| TRFunction
    TRFunction -->|"Marked for"| LUpdate
    LUpdate -->|"Extracts to"| TSFiles
```

Example of using `tr()` in C++ code:

```cpp
// Translatable button text
QPushButton *button = new QPushButton(tr("Open File"));

// Translatable text with context
QString message = tr("Welcome to Cutter", "startup message");

// Translatable text with variables
QString result = tr("Found %1 functions").arg(count);
```

## Runtime Translation Loading

At runtime, Cutter loads the appropriate translation file based on the user's locale or language preference.

**Runtime Translation Loading**

```mermaid
graph LR
    CutterApp["CutterApplication"]
    QTranslator["QTranslator Object"]
    QMFiles["Compiled .qm Files"]
    UI["User Interface"]
    
    CutterApp -->|"Creates"| QTranslator
    QMFiles -->|"Loaded by"| QTranslator
    QTranslator -->|"Installed in"| CutterApp
    CutterApp -->|"Updates"| UI
```

When the application starts, it:
1. Creates a `QTranslator` object
2. Loads the appropriate `.qm` file based on the system locale or user preference
3. Installs the translator in the application
4. All UI elements marked with `tr()` display translated text

## Best Practices for Internationalization

When developing features for Cutter that require user-facing text:

1. Always use `tr()` for all user-visible strings
2. Provide context with `tr("string", "context")` when meaning might be ambiguous
3. Use placeholders for variables: `tr("Value: %1").arg(value)` instead of string concatenation
4. Avoid hard-coding punctuation or formatting within strings
5. Be aware of text length variations in different languages
6. Consider right-to-left layout issues for languages like Arabic and Hebrew

## Contributing Translations

There are multiple ways to contribute translations to Cutter:

1. **Through Crowdin**: Join the translation project and contribute translations through the web interface
2. **Direct editing**: Use Qt Linguist to edit `.ts` files and submit a pull request
3. **Adding a new language**: Add a new `.ts` file to the CMake configuration and initialize it with `lupdate`

**Translation Deployment Process**

```mermaid
graph TD
    Script["deploy_translations.sh"]
    Submodule["translations (Git Submodule)"]
    TSFiles["Language TS Files"]
    SingleTS["Translations.ts"]
    Remote["GitHub: rizinorg/cutter-translations"]
    
    Script -->|"Updates"| Submodule
    Script -->|"Runs lupdate on"| TSFiles
    Script -->|"Generates"| SingleTS
    Script -->|"Pushes to"| Remote
```

Sources: [scripts/deploy_translations.sh:1-33]()

## Conclusion

The internationalization system in Cutter leverages Qt's translation framework to provide a localized user experience. By following the established workflow for marking strings for translation and utilizing tools like Crowdin, the project maintains translations for many languages, making Cutter accessible to a global audience.