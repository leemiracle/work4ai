# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [COMPILING.md](COMPILING.md)
- [Makefile.msvc](Makefile.msvc)
- [README.md](README.md)
- [help/pages/bt-funcs.tt](help/pages/bt-funcs.tt)
- [msvc/.gitignore](msvc/.gitignore)
- [plugins/binary-template/executor.lua](plugins/binary-template/executor.lua)
- [plugins/binary-template/executor_spec.lua](plugins/binary-template/executor_spec.lua)
- [plugins/binary-template/parser.lua](plugins/binary-template/parser.lua)
- [plugins/binary-template/parser_spec.lua](plugins/binary-template/parser_spec.lua)
- [src/CharacterEncoding.luadoc](src/CharacterEncoding.luadoc)

</details>



REHex (Reverse Engineers' Hex Editor) is a powerful cross-platform hex editor specifically designed for reverse engineering binary files. This document provides a high-level overview of the REHex architecture, key components, and how they interact to provide its comprehensive feature set.

For specific details about installation, see [Installation](#1.1).

## Purpose and Key Features

REHex serves as a specialized tool for analyzing and modifying binary data with features targeted at reverse engineers. Key capabilities include:

- Large file support (1TB+)
- Decoding of integer/floating point value types
- Inline disassembly of machine code
- Highlighting and annotation of data
- Side-by-side file comparison
- Lua scripting and plugins
- Virtual address mapping
- Support for multiple text encodings
- Binary template system for automatic structure annotation
- Bit-level data manipulation
- Visual data analysis tools

Sources: [README.md:1-22](), [CHANGES.txt:1-397]()

## Core Architecture

REHex follows a modular design with several distinct layers working together to provide its functionality.

```mermaid
graph TD
    subgraph "Application Core"
        App["App"]
        MainWindow["MainWindow"]
        DocumentCtrl["DocumentCtrl"]
        Document["Document"]
        Buffer["Buffer"]
    end
    
    subgraph "Tools & UI Systems"
        ToolDock["ToolDock System"]
        ToolPanels["Tool Panels"]
        SearchEngine["Search Engine"]
        DiffSystem["File Comparison"]
    end
    
    subgraph "Extension Mechanisms"
        PluginSystem["Plugin System"]
        LuaPlugins["Lua Plugins"]
        BinaryTemplates["Binary Templates"]
        ThreadPool["Thread Pool"]
    end
    
    App --> MainWindow
    MainWindow --> DocumentCtrl
    DocumentCtrl --> Document
    Document --> Buffer
    
    MainWindow --> ToolDock
    ToolDock --> ToolPanels
    MainWindow --> SearchEngine
    MainWindow --> DiffSystem
    
    App --> PluginSystem
    PluginSystem --> LuaPlugins
    LuaPlugins --> BinaryTemplates
    App --> ThreadPool
```

The REHex architecture consists of several key layers:

1. **Application Core**: The fundamental components that manage the application lifecycle and document handling
2. **Tools & UI Systems**: Interface elements for data visualization and manipulation
3. **Extension Mechanisms**: Systems that provide extensibility through plugins and scripting

At the highest level, the application is managed by the `App` class, which creates and manages one or more `MainWindow` instances. Each window can display multiple document tabs, with each document being rendered by a `DocumentCtrl` component that interfaces with the underlying `Document` and `Buffer` classes.

Sources: [README.md:7-22](), [CHANGES.txt:300-317]()

## Document System

The Document System is the core of REHex's functionality, handling the storage, access, and annotation of binary data.

```mermaid
graph LR
    subgraph "Document System"
        Document["Document"]
        Buffer["Buffer"]
        ByteRangeSet["ByteRangeSet"]
        Metadata["Metadata"]
    end
    
    subgraph "Metadata Types"
        Comments["Comments"]
        Highlights["Highlights"]
        DataTypes["Data Types"]
        VirtualAddresses["Virtual Addresses"]
    end
    
    Buffer --> Document
    Document --> ByteRangeSet
    Document --> Metadata
    
    Metadata --> Comments
    Metadata --> Highlights
    Metadata --> DataTypes
    Metadata --> VirtualAddresses
    
    subgraph "UI Representation"
        DocumentCtrl["DocumentCtrl"]
        Regions["Display Regions"]
    end
    
    Document --> DocumentCtrl
    DocumentCtrl --> Regions
```

The Document System consists of:

- **Buffer**: Manages the actual binary data, providing efficient access even to very large files
- **Document**: Coordinates between the raw data and metadata overlays
- **ByteRangeSet**: Efficiently manages operations on ranges of bytes
- **Metadata**: Stores annotations (comments, highlights, data types) associated with data ranges
- **DocumentCtrl**: Renders the document content with visual indicators for metadata

The Document is the central component that ties together the raw binary data in the Buffer with various metadata overlays. It supports features such as:

- Adding comments and annotations to specific byte ranges
- Applying data type interpretations to view binary data as structured types
- Creating virtual address mappings for working with memory dumps
- Maintaining undo/redo history for document modifications

Sources: [README.md:7-22](), [CHANGES.txt:16-18](), [CHANGES.txt:313-317]()

## Tool Panel System

REHex provides a comprehensive set of specialized tool panels that enhance data analysis capabilities.

```mermaid
graph TD
    subgraph "Tool Management"
        ToolDock["ToolDock"]
        ToolNotebook["ToolNotebooks"]
        ToolFrame["Floating Tool Frames"]
    end
    
    subgraph "Tool Panels"
        ToolPanel["ToolPanel base class"]
        Disassembler["Disassembler"]
        CommentTree["Comment Tree"]
        DecodePanel["Decode Panel"]
        BitmapTool["Bitmap Visualizer"]
        DataHistogram["Data Histogram"]
        BitEditor["Bit Editor"]
        Checksum["Checksum Tool"]
        StringsTool["Strings Tool"]
    end
    
    ToolDock --> ToolNotebook
    ToolDock --> ToolFrame
    
    ToolPanel --> Disassembler
    ToolPanel --> CommentTree
    ToolPanel --> DecodePanel
    ToolPanel --> BitmapTool
    ToolPanel --> DataHistogram
    ToolPanel --> BitEditor
    ToolPanel --> Checksum
    ToolPanel --> StringsTool
    
    ToolNotebook --> ToolPanel
    ToolFrame --> ToolPanel
```

Each tool panel provides specialized functionality:

- **Disassembler**: Shows assembly code for machine instructions
- **Comment Tree**: Hierarchical view of document comments
- **Decode Panel**: Interprets binary data as various data types
- **Bitmap Visualizer**: Renders data as bitmap images
- **Data Histogram**: Shows statistical distribution of byte values
- **Bit Editor**: Allows bit-level manipulation of data
- **Checksum Tool**: Calculates various checksums/hashes
- **Strings Tool**: Identifies and lists ASCII/Unicode strings

The tool panels communicate with the document through a shared document pointer mechanism and can be docked, tabbed, or floated as needed to customize the workspace.

Sources: [CHANGES.txt:63-65](), [CHANGES.txt:85-86](), [CHANGES.txt:214-216](), [CHANGES.txt:65-68]()

## Binary Template System

One of REHex's powerful features is its Binary Template system, which allows automatic annotation and interpretation of binary file structures.

```mermaid
graph TD
    subgraph "Binary Template System"
        BinaryTemplatePlugin["BinaryTemplatePlugin"]
        Parser["Template Parser"]
        Executor["Template Executor"]
        LuaAPI["Lua API"]
    end
    
    subgraph "Template Language Features"
        Structs["Struct Definitions"]
        Functions["Functions"]
        DataTypeDecl["Data Type Declarations"]
        Comments["Comment Generation"]
    end
    
    BinaryTemplatePlugin --> Parser
    BinaryTemplatePlugin --> Executor
    Executor --> LuaAPI
    
    Parser --> Structs
    Parser --> Functions
    Parser --> DataTypeDecl
    Parser --> Comments
    
    subgraph "Document Integration"
        Document["Document"]
        Annotations["Annotations"]
        DataTypes["Data Types"]
    end
    
    BinaryTemplatePlugin --> Document
    Executor --> Annotations
    Executor --> DataTypes
```

The Binary Template system provides:

- A template language similar to C struct definitions
- Automatic parsing and annotation of complex file formats
- Dynamic analysis of file structures
- Support for applying templates at any offset
- Conditional processing based on file content
- Generation of comments and data type annotations

Binary templates help automate the process of analyzing complex binary formats by defining structures and providing semantic interpretations of binary data, significantly speeding up reverse engineering workflows.

Sources: [README.md:19](), [CHANGES.txt:216-217](), [plugins/binary-template/executor.lua:1-1005](), [plugins/binary-template/parser.lua:1-630]()

## Extension Mechanisms

REHex provides several extension mechanisms to customize and extend functionality:

```mermaid
graph TD
    subgraph "Plugin System"
        PluginSystem["Plugin System"]
        PluginLoader["Plugin Loader"]
        LuaPluginLoader["Lua Plugin Loader"]
    end
    
    subgraph "Lua Integration"
        LuaBindings["REHex Lua API"]
        wxBindings["wxWidgets Lua Bindings"]
        PluginAPI["Plugin API"]
        DocumentAPI["Document API"]
        UIHelpers["UI Helper Functions"]
    end
    
    subgraph "Threading Model"
        ThreadPool["Thread Pool"]
        BackgroundTasks["Background Tasks"]
    end
    
    PluginSystem --> PluginLoader
    PluginLoader --> LuaPluginLoader
    
    LuaPluginLoader --> LuaBindings
    LuaPluginLoader --> wxBindings
    LuaBindings --> PluginAPI
    LuaBindings --> DocumentAPI
    LuaBindings --> UIHelpers
    
    PluginSystem --> ThreadPool
    ThreadPool --> BackgroundTasks
```

REHex supports various extension mechanisms:

1. **Lua Plugins**: Custom tools written in Lua that integrate with the editor
2. **Binary Templates**: For interpreting and annotating binary formats
3. **Thread Pool**: For running background tasks without blocking the UI

The Lua scripting support is particularly powerful, allowing users to:
- Create custom tool panels
- Add menu items and commands
- Access and modify document data and metadata
- Process files and generate reports
- Create custom data visualizations
- Automate repetitive tasks

Sources: [README.md:14](), [CHANGES.txt:300-302](), [src/CharacterEncoding.luadoc:1-41]()

## Data Flow

Understanding how data flows through REHex helps visualize the relationships between components:

```mermaid
graph LR
    subgraph "Input Sources"
        Files["Binary Files"]
        ImportedData["Imported Data (HEX, etc.)"]
        UserInput["User Edits"]
    end
    
    subgraph "Core Processing"
        Buffer["Buffer"]
        Document["Document"]
        Search["Search Engine"]
        Diff["Diff Engine"]
    end
    
    subgraph "Analysis & Annotation"
        DataTypes["Data Type Analysis"]
        Comments["Comments"]
        Templates["Binary Templates"]
        Plugins["Lua Plugins"]
    end
    
    subgraph "Visualization"
        HexView["Hex View"]
        TextView["Text View"]
        ToolPanels["Tool Panels"]
    end
    
    Files --> Buffer
    ImportedData --> Buffer
    UserInput --> Document
    
    Buffer --> Document
    Document --> Search
    Document --> Diff
    
    Document --> DataTypes
    Document --> Comments
    Document <--> Templates
    Document <--> Plugins
    
    Document --> HexView
    Document --> TextView
    Document --> ToolPanels
    
    Templates --> Comments
    Templates --> DataTypes
    Plugins --> Comments
    Plugins --> DataTypes
```

The data flow in REHex follows these general patterns:

1. **Input**: Binary data enters the system from files, imports, or user edits
2. **Storage**: The Buffer manages raw data which the Document wraps with metadata
3. **Processing**: Analysis tools (search, diff, templates, plugins) interpret the data
4. **Annotation**: Results from analysis can be stored as metadata (comments, types)
5. **Visualization**: The DocumentCtrl and tool panels present the data and annotations

This architecture allows REHex to maintain separation between the raw data, its interpretation, and the visualization layers, making it flexible for different reverse engineering tasks.

Sources: [README.md:7-22](), [CHANGES.txt:125-128](), [CHANGES.txt:234-238]()

## User Interface Design

The REHex user interface is designed to provide both power and flexibility:

```mermaid
graph TD
    subgraph "Main UI Components"
        MainWindow["MainWindow"]
        DocumentTabs["Document Tabs"]
        Menus["Menu System"]
        StatusBar["Status Bar"]
    end
    
    subgraph "Document View"
        DocumentCtrl["DocumentCtrl"]
        HexView["Hex View"]
        TextView["Text View"]
        OffsetView["Offset Column"]
        InlineComments["Inline Comments"]
    end
    
    subgraph "Tool Areas"
        ToolPanelDocks["Tool Panel Docks"]
        FloatingTools["Floating Tools"]
        ToolTabs["Tool Tabs"]
    end
    
    MainWindow --> DocumentTabs
    MainWindow --> Menus
    MainWindow --> StatusBar
    MainWindow --> ToolPanelDocks
    
    DocumentTabs --> DocumentCtrl
    
    DocumentCtrl --> HexView
    DocumentCtrl --> TextView
    DocumentCtrl --> OffsetView
    DocumentCtrl --> InlineComments
    
    ToolPanelDocks --> ToolTabs
    ToolPanelDocks --> FloatingTools
```

The user interface includes:

- A main window with document tabs for multiple files
- Customizable hex view with adjustable bytes per line
- Text view with support for various encodings
- Dockable and floating tool panels
- Status bar with position and selection information
- A comprehensive menu system
- Inline annotations and comments
- Visual indicators for modified data
- Keyboard shortcuts for common operations

The UI is designed to maximize screen space for the document while providing easy access to tools and maintaining flexibility in workspace organization.

Sources: [CHANGES.txt:31-33](), [CHANGES.txt:35-37](), [CHANGES.txt:179-182](), [CHANGES.txt:303-306]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mac-ci.yml](.github/workflows/mac-ci.yml)
- [.gitignore](.gitignore)
- [COMPILING.md](COMPILING.md)
- [Makefile](Makefile)
- [Makefile.msvc](Makefile.msvc)
- [Makefile.osx](Makefile.osx)
- [Makefile.win](Makefile.win)
- [README.md](README.md)
- [include/gcc-win-include/wingdi.h](include/gcc-win-include/wingdi.h)
- [msvc/.gitignore](msvc/.gitignore)
- [msvc/resources/resources.vcxproj.filters](msvc/resources/resources.vcxproj.filters)
- [res/SOURCES.md](res/SOURCES.md)
- [tools/mac-build-dependencies.sh](tools/mac-build-dependencies.sh)

</details>



This page explains how to install the REHex (Reverse Engineers' Hex Editor) application on various supported platforms. REHex is available as pre-built packages for Windows, macOS, Linux distributions, and FreeBSD, or can be built from source code for maximum flexibility. For information about building and developing REHex, see [Build System](#5.1).

## Installation Methods Overview

The diagram below illustrates the available installation options for REHex:

```mermaid
flowchart TD
    Start["Installation Options"]
    
    Start --> PreBuilt["Pre-built Packages"]
    Start --> SourceCode["Build from Source"]
    
    PreBuilt --> Windows["Windows Installer"]
    PreBuilt --> MacOS["macOS .dmg"]
    PreBuilt --> LinuxPkg["Linux Packages"]
    PreBuilt --> FreeBSDPkg["FreeBSD Package"]
    
    LinuxPkg --> DebianAPT["Debian/Ubuntu (APT)"]
    LinuxPkg --> FedoraDNF["Fedora (DNF)"]
    LinuxPkg --> CentOSDNF["CentOS (DNF)"]
    LinuxPkg --> OpenSUSEZypper["openSUSE (Zypper)"]
    
    SourceCode --> SourceWindows["Windows (MinGW/MSVC)"]
    SourceCode --> SourceMacOS["macOS (Xcode)"]
    SourceCode --> SourceLinux["Linux"]
    SourceCode --> SourceFreeBSD["FreeBSD"]
```

Sources: [README.md:27-91](), [COMPILING.md:1-92]()

## Pre-built Packages

### Windows

1. Download the Windows installer package from the [Releases](https://github.com/solemnwarning/rehex/releases) page.
2. Run the installer and follow the on-screen instructions.

### macOS

1. Download the macOS .dmg file from the [Releases](https://github.com/solemnwarning/rehex/releases) page.
2. Open the .dmg file.
3. Drag the REHex application to your Applications folder.

### Linux

#### Debian

```bash
# Add the APT signing key
sudo wget -O /etc/apt/trusted.gpg.d/solemnwarning-archive-keyring.gpg \
    https://repos.solemnwarning.net/debian/solemnwarning-archive-keyring.gpg

# Add the repository (replace CODENAME with your Debian version, e.g., bookworm or bullseye)
sudo sh -c 'echo "deb http://repos.solemnwarning.net/debian/ CODENAME main" >> /etc/apt/sources.list'
sudo sh -c 'echo "deb-src http://repos.solemnwarning.net/debian/ CODENAME main" >> /etc/apt/sources.list'

# Update and install
sudo apt-get update
sudo apt-get install rehex
```

#### Ubuntu

```bash
# Add the APT signing key
sudo wget -O /etc/apt/trusted.gpg.d/solemnwarning-archive-keyring.gpg \
    https://repos.solemnwarning.net/ubuntu/solemnwarning-archive-keyring.gpg

# Add the repository (replace CODENAME with your Ubuntu version, e.g., focal for 20.04)
sudo sh -c 'echo "deb [arch=amd64] http://repos.solemnwarning.net/ubuntu/ CODENAME main" >> /etc/apt/sources.list'
sudo sh -c 'echo "deb-src [arch=amd64] http://repos.solemnwarning.net/ubuntu/ CODENAME main" >> /etc/apt/sources.list'

# Update and install
sudo apt-get update
sudo apt-get install rehex
```

Note: Ubuntu users must have the "universe" package repository enabled to install some dependencies.

#### Fedora

```bash
sudo dnf copr enable solemnwarning/rehex
sudo dnf install rehex
```

#### CentOS

```bash
sudo dnf install epel-release
sudo dnf copr enable solemnwarning/rehex
sudo dnf install rehex
```

#### openSUSE

```bash
sudo zypper ar obs://editors editors
sudo zypper ref
sudo zypper in rehex
```

### FreeBSD

```bash
pkg install rehex
```

Sources: [README.md:27-91]()

## Building from Source

### Dependencies

REHex requires the following libraries to build:

| Library | Purpose | Minimum Version |
|---------|---------|----------------|
| Botan | Cryptography functions | 2.x or 3.x |
| Capstone | Disassembly framework | 5.0 |
| Jansson | JSON parsing | 2.14 |
| libunistring | Unicode string handling | 1.3 |
| Lua | Scripting language | 5.3 |
| wxWidgets | GUI toolkit | 3.0+ (3.2+ recommended) |
| Template Toolkit | Help documentation (optional) | - |

```mermaid
flowchart TD
    REHex["REHex Application"]
    
    REHex --> Botan["Botan
(Cryptography)"]
    REHex --> Capstone["Capstone
(Disassembly)"]
    REHex --> Jansson["Jansson
(JSON)"]
    REHex --> Libunistring["libunistring
(Unicode)"]
    REHex --> Lua["Lua
(Scripting)"]
    REHex --> wxWidgets["wxWidgets
(GUI Framework)"]
    
    REHex -.-> TemplateToolkit["Template Toolkit
(Help Documentation)"]
    
    wxWidgets --> GTK["GTK
(Linux/BSD)"]
    wxWidgets --> Win32["Win32 API
(Windows)"]
    wxWidgets --> Cocoa["Cocoa
(macOS)"]
```

Sources: [Makefile:17-37](), [Makefile:72-90](), [tools/mac-build-dependencies.sh:17-54](), [COMPILING.md:16-25]()

### Build System

REHex uses a GNU Make build system with platform-specific makefiles. The diagram below illustrates the build system architecture:

```mermaid
flowchart TD
    Makefile["Makefile
(Base Build System)"]
    
    Makefile --> MakefileWin["Makefile.win
(Windows/MinGW)"]
    Makefile --> MakefileOSX["Makefile.osx
(macOS)"]
    Makefile --> MakefileMSVC["Makefile.msvc
(Visual Studio)"]
    
    Makefile --> Dependencies["pkg-config
Library Detection"]
    Makefile --> BuildFlags["Compiler/Linker
Flag Configuration"]
    Makefile --> ObjectFiles["Object File
Compilation"]
    
    ObjectFiles --> Resources["Resource
Embedding"]
    ObjectFiles --> AppBuild["Application
Executable"]
    
    MakefileWin --> MinGWBuild["MinGW
Build"]
    MakefileMSVC --> VSBuild["Visual Studio
Build"]
    
    MakefileOSX --> MacBuildDeps["mac-build-dependencies.sh
(Dependency Builder)"]
    MacBuildDeps --> MacBuild["macOS
Build"]
```

Sources: [Makefile:1-825](), [Makefile.win:1-63](), [Makefile.osx:1-114](), [Makefile.msvc:1-104]()

### Building on Windows

REHex can be built on Windows using MinGW MSYS2 or Visual Studio:

#### Using MinGW MSYS2

1. Install MSYS2 from [msys2.org](https://www.msys2.org/)
2. Open the MSYS2 MinGW64 terminal and install the required dependencies:

```bash
# For 64-bit build
pacman -S base-devel git mingw-w64-x86_64-{toolchain,wxWidgets3.2,jansson,capstone,jbigkit,lua,libbotan,libunistring}

# For 32-bit build
pacman -S base-devel git mingw-w64-i686-{toolchain,wxWidgets3.2,jansson,capstone,jbigkit,lua,libbotan,libunistring}
```

3. Build REHex:
```bash
cd /path/to/rehex/source
make -f Makefile.win
```

#### Using Visual Studio

1. Open the Visual Studio solution: `msvc/rehex.sln`
2. Build the solution, which will download and build dependencies using vcpkg

Sources: [COMPILING.md:52-67]()

### Building on macOS

1. Install Xcode Command Line Tools:
```bash
xcode-select --install
```

2. Build dependencies and REHex:
```bash
# Source the dependency build script (sets up environment variables)
. tools/mac-build-dependencies.sh

# Build the application
make -f Makefile.osx

# Optionally create a .dmg file
make -f Makefile.osx REHex.dmg
```

The `mac-build-dependencies.sh` script automatically downloads and builds:
- Botan 2.19.4
- Capstone 5.0
- Jansson 2.14
- libiconv 1.17
- libunistring 1.3
- Lua 5.3.6
- wxWidgets 3.2.7

It builds universal binaries supporting both Intel (x86_64) and Apple Silicon (arm64) architectures, with a minimum macOS version requirement of 10.13.

Sources: [tools/mac-build-dependencies.sh:1-660](), [COMPILING.md:68-92](), [.github/workflows/mac-ci.yml:1-46]()

### Building on Linux

1. Install the required dependencies using your distribution's package manager:

#### Debian/Ubuntu
```bash
sudo apt-get install build-essential git pkg-config libwxgtk3.0-gtk3-dev libbotan-2-dev libcapstone-dev libjansson-dev libunistring-dev liblua5.3-dev libtemplate-perl
```

#### Fedora
```bash
sudo dnf install gcc-c++ make git wxGTK3-devel botan-devel capstone-devel jansson-devel libunistring-devel lua-devel perl-Template-Toolkit
```

2. Build REHex:
```bash
cd /path/to/rehex/source
make
```

3. Install (optional):
```bash
sudo make install
```

### Building on FreeBSD

1. Install the required dependencies:
```bash
pkg install git pkgconf wxWidgets-gtk3 botan2 capstone jansson libunistring lua53 p5-Template-Toolkit
```

2. Build REHex:
```bash
cd /path/to/rehex/source
make
```

3. Install (optional):
```bash
sudo make install
```

### Build Configuration Options

REHex's build system supports various configuration options through environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `BUILD_HELP` | `1` | Enables (`1`) or disables (`0`) building the built-in manual |
| `BUILD_TYPE` | `release` | Selects building a `release` or `debug` build |
| `WX_CONFIG` | `wx-config` | Name of `wx-config` command provided by wxWidgets |
| `prefix` | `/usr/local` | Installation path prefix |
| `bindir` | `$(exec_prefix)/bin` | Executable installation path |
| `datadir` | `$(datarootdir)` | "Data files" installation path |
| `libdir` | `$(exec_prefix)/lib` | Library (plugins) installation path |

Example usage:
```bash
# Build a debug version
make BUILD_TYPE=debug

# Disable building the help files
make BUILD_HELP=0

# Install to a different location
make prefix=/opt/rehex install
```

Sources: [Makefile:27-37](), [Makefile:101-121](), [Makefile:762-774](), [COMPILING.md:26-47]()

## Installation Process

The diagram below shows how REHex gets installed on the system:

```mermaid
flowchart TD
    subgraph "Installation Process"
        Build["Build Process"]
        Install["make install"]
        
        Build --> Install
        
        Install --> Binary["Install Executable
$(bindir)/rehex"]
        Install --> Icons["Install Icons
$(datarootdir)/icons/hicolor/*/apps/rehex.png"]
        Install --> Desktop["Install Desktop File
$(datarootdir)/applications/rehex.desktop"]
        Install --> Help["Install Help File
$(datadir)/rehex/rehex.htb"]
        Install --> Plugins["Install Plugins
$(libdir)/rehex/plugins/*"]
    end
```

Sources: [Makefile:782-803]()

## Troubleshooting

### Missing Dependencies

If you encounter errors related to missing dependencies during compilation:
- Check the error message for which library is missing
- Ensure you have the required development packages installed
- For specific libraries, you can set custom paths:
  ```bash
  make BOTAN_CFLAGS="-I/path/to/botan/include" BOTAN_LIBS="-L/path/to/botan/lib -lbotan-2"
  ```

### wxWidgets Version Issues

REHex requires wxWidgets 3.0 or newer (3.2+ recommended). If you get errors related to wxWidgets:
- Ensure you have the correct wxWidgets version installed
- Verify the `wx-config` tool is in your PATH
- Specify a custom `wx-config` if needed:
  ```bash
  make WX_CONFIG=/path/to/wx-config
  ```

### macOS Specific Issues

If you have trouble with dependencies on macOS, the included script handles everything:
```bash
. tools/mac-build-dependencies.sh
make -f Makefile.osx
```

### Windows Specific Issues

On Windows, ensure you're using the correct build environment:
- For MinGW: `make -f Makefile.win`
- For Visual Studio: Use the solution file or `make -f Makefile.msvc BUILD_ARCH=x64`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.hpp](src/App.hpp)
- [src/AppMain.cpp](src/AppMain.cpp)
- [src/AppTestable.cpp](src/AppTestable.cpp)
- [src/BasicDataTypes.hpp](src/BasicDataTypes.hpp)
- [src/DisassemblyRegion.cpp](src/DisassemblyRegion.cpp)
- [src/DisassemblyRegion.hpp](src/DisassemblyRegion.hpp)
- [src/DocumentCtrl.cpp](src/DocumentCtrl.cpp)
- [src/DocumentCtrl.hpp](src/DocumentCtrl.hpp)
- [src/SafeWindowPointer.hpp](src/SafeWindowPointer.hpp)
- [src/SharedDocumentPointer.hpp](src/SharedDocumentPointer.hpp)
- [src/Tab.cpp](src/Tab.cpp)
- [src/Tab.hpp](src/Tab.hpp)
- [src/buffer.cpp](src/buffer.cpp)
- [src/buffer.hpp](src/buffer.hpp)
- [src/document.cpp](src/document.cpp)
- [src/document.hpp](src/document.hpp)
- [src/mainwindow.cpp](src/mainwindow.cpp)
- [src/mainwindow.hpp](src/mainwindow.hpp)
- [src/shared_mutex.hpp](src/shared_mutex.hpp)
- [tests/BufferTest1.cpp](tests/BufferTest1.cpp)
- [tests/BufferTest2.cpp](tests/BufferTest2.cpp)
- [tests/BufferTest3.cpp](tests/BufferTest3.cpp)
- [tests/DisassemblyRegion.cpp](tests/DisassemblyRegion.cpp)
- [tests/Document.cpp](tests/Document.cpp)
- [tests/DocumentCtrl.cpp](tests/DocumentCtrl.cpp)
- [tests/main.cpp](tests/main.cpp)

</details>



This document explains the high-level design of REHex (Reverse Engineers' Hex Editor) and how its core components interact to provide a powerful and flexible hex editing experience. For information about specific subsystems, see the related pages in the wiki, such as [Document System](#2.1), [Buffer Management](#2.2), and [User Interface](#3).

## Overview and Design Philosophy

REHex follows a layered architecture with clear separation between data management and presentation. The core components enable a feature-rich hex editor with robust undo/redo, custom data visualization, and extensibility through plugins.

```mermaid
graph TD
    subgraph "Application Layer"
        App["App"]
        MainWindow["MainWindow"]
    end
    
    subgraph "Document Layer"
        Document["Document"]
        Buffer["Buffer"]
        SharedDocPtr["SharedDocumentPointer"]
    end
    
    subgraph "Presentation Layer"
        DocumentCtrl["DocumentCtrl"]
        Tab["Tab"]
        ToolDock["ToolDock"]
        Region["Display Regions"]
    end
    
    App --> MainWindow
    MainWindow --> Tab
    Tab --> Document
    Tab --> DocumentCtrl
    Document --> Buffer
    DocumentCtrl --> Document
    SharedDocPtr --> Document
    Tab --> ToolDock
    DocumentCtrl --> Region
```

Sources: [src/App.hpp:17-26](), [src/document.hpp:17-59](), [src/DocumentCtrl.hpp:17-50](), [src/Tab.hpp:17-62](), [src/buffer.hpp:17-49](), [src/mainwindow.hpp:17-38]()

## Core Component Relationships

### Document and Buffer System

The Document class is the central component for managing file data and metadata. It provides an abstraction around file data through the Buffer class and maintains all metadata associated with that data.

```mermaid
classDiagram
    class Document {
        -Buffer* buffer
        -BitRangeTree~Comment~ comments
        -BitRangeMap~int~ highlights
        -BitRangeMap~TypeInfo~ types
        -ByteRangeMap~off_t~ mappings
        -list~Transaction~ undo_stack
        -list~Transaction~ redo_stack
        +read_data(BitOffset, off_t)
        +overwrite_data(BitOffset, void*, off_t)
        +insert_data(off_t, void*, off_t)
        +erase_data(off_t, off_t)
        +set_comment(BitOffset, BitOffset, Comment)
        +set_highlight(BitOffset, BitOffset, int)
        +set_data_type(BitOffset, BitOffset, string)
        +undo()
        +redo()
    }
    
    class Buffer {
        -vector~Block~ blocks
        -Block* _block_by_virt_offset(off_t)
        +read_data(BitOffset, off_t)
        +read_bits(BitOffset, size_t)
        +overwrite_data(BitOffset, const void*, off_t)
        +insert_data(off_t, const void*, off_t)
        +erase_data(off_t, off_t)
        +write_inplace()
        +write_inplace(string)
    }
    
    Document --> Buffer : "owns"
```

Sources: [src/document.hpp:58-138](), [src/document.cpp:58-72](), [src/buffer.hpp:48-60](), [src/buffer.cpp:51-84]()

The Document class is responsible for:
- Managing file data through Buffer
- Tracking metadata (comments, highlights, data types)
- Implementing undo/redo functionality
- Maintaining cursor state and position
- Handling file I/O operations
- Emitting events when changes occur

The Buffer class handles:
- Paged access to file data (loading only needed portions)
- Efficient memory management for large files
- File I/O operations
- Change detection for external file modifications

Document methods such as `overwrite_data()`, `insert_data()`, and `erase_data()` orchestrate changes to both the data and metadata, ensuring consistency and supporting undo/redo capabilities.

Sources: [src/document.cpp:381-458](), [src/document.cpp:529-641](), [src/buffer.cpp:419-601]()

### SharedDocumentPointer and Reference Management

REHex uses reference counting through the `SharedDocumentPointer` class to manage Document instances. This allows multiple components to share access to the same document while ensuring proper cleanup.

```mermaid
classDiagram
    class SharedDocumentPointer {
        -Document* doc
        -unsigned int* ref_count
        +operator->()
        +auto_cleanup_bind()
        +static make()
        +static make(string)
    }
    
    SharedDocumentPointer --> Document : "references"
    Tab --> SharedDocumentPointer : "uses"
    DocumentCtrl --> SharedDocumentPointer : "uses"
```

Sources: [src/SharedDocumentPointer.hpp:1-9](), [src/Tab.cpp:67-74](), [src/DocumentCtrl.cpp:79-91]()

### Presentation Layer

The presentation layer consists of several key components:

1. **DocumentCtrl**: The visual editor component that renders document content and handles user interaction
2. **Tab**: Contains a document and associated UI elements
3. **MainWindow**: The application's main frame that manages tabs and menus
4. **Regions**: Different types of display regions within DocumentCtrl

```mermaid
classDiagram
    class DocumentCtrl {
        -SharedDocumentPointer doc
        -vector~Region*~ regions
        -vector~GenericDataRegion*~ data_regions
        -BitOffset cpos_off
        -bool insert_mode
        +draw()
        +set_cursor_position()
        +set_selection_raw()
        +get_bytes_per_line()
        +get_show_ascii()
    }
    
    class Region {
        #int64_t y_offset
        #int64_t y_lines
        #int indent_depth
        +virtual calc_width()
        +virtual calc_height()
        +virtual draw()
    }
    
    class GenericDataRegion {
        +const BitOffset d_offset
        +const BitOffset d_length
        +virtual offset_at_xy()
        +virtual cursor_left_from()
        +virtual cursor_right_from()
    }
    
    class DataRegion {
        -int offset_text_x
        -int hex_text_x
        -int ascii_text_x
    }
    
    class Tab {
        +SharedDocumentPointer doc
        +DocumentCtrl* doc_ctrl
        -ToolDock* tool_dock
        -InlineCommentMode inline_comment_mode
        -DataMapScrollbar* data_map_scrollbar
        +tool_create()
        +tool_destroy()
        +repopulate_regions()
    }
    
    Region <|-- GenericDataRegion
    GenericDataRegion <|-- DataRegion
    DocumentCtrl --> Region : "contains"
    DocumentCtrl --> GenericDataRegion : "tracks"
    Tab --> DocumentCtrl : "owns"
```

Sources: [src/DocumentCtrl.hpp:50-140](), [src/DocumentCtrl.hpp:169-268](), [src/Tab.hpp:62-112]()

The DocumentCtrl is responsible for:
- Rendering document content (hex, ASCII, and custom views)
- Handling user input (keyboard, mouse)
- Managing cursor and selection
- Delegating rendering to specific region types
- Scrolling and navigation

Each Tab contains:
- A Document (via SharedDocumentPointer)
- A DocumentCtrl for visualizing and editing the document
- Tool panels for additional functionality
- State and settings specific to the document view

Sources: [src/DocumentCtrl.cpp:763-826](), [src/Tab.cpp:118-137]()

## Data Flow and Events

REHex uses an event system to communicate changes between components. This enables loose coupling and flexibility.

```mermaid
sequenceDiagram
    participant User
    participant DocumentCtrl
    participant Document
    participant Buffer
    participant ToolPanels
    
    User->>DocumentCtrl: Edit operation
    DocumentCtrl->>Document: overwrite/insert/erase data
    Document->>Buffer: Modify data
    Document-->>Document: Update metadata
    Document->>Document: Add to undo stack
    Document-->>DocumentCtrl: Emit DATA_OVERWRITE event
    Document-->>ToolPanels: Emit DATA_OVERWRITE event
    DocumentCtrl-->>DocumentCtrl: Update display
    ToolPanels-->>ToolPanels: Update views
```

Main events include:
- **DATA_ERASE**, **DATA_INSERT**, **DATA_OVERWRITE**: Triggered when document data changes
- **CURSOR_UPDATE**: When cursor position or state changes
- **EV_SELECTION_CHANGED**: When selection changes
- **EV_COMMENT_MODIFIED**, **EV_HIGHLIGHTS_CHANGED**, **EV_TYPES_CHANGED**: When metadata changes
- **EV_UNDO_UPDATE**, **EV_BECAME_DIRTY**, **EV_BECAME_CLEAN**: Document state changes

Sources: [src/document.hpp:40-51](), [src/document.cpp:46-56](), [src/DocumentCtrl.cpp:241-245]()

## Transaction System and Undo/Redo

Document changes are managed through a transaction system that enables robust undo/redo functionality:

```mermaid
classDiagram
    class Document {
        -list~Transaction~ undo_stack
        -list~Transaction~ redo_stack
        -transact_step(TransOpFunc, string)
        -_op_overwrite_undo()
        -_op_overwrite_redo()
        -_op_insert_undo()
        -_op_insert_redo()
        +undo()
        +redo()
    }
    
    class Transaction {
        +const string desc
        +bool complete
        +list~TransOpFunc~ ops
        +BitOffset old_cpos_off
        +CursorState old_cursor_state
        +BitRangeTree~Comment~ old_comments
        +BitRangeMap~int~ old_highlights
    }
    
    class TransOpFunc {
        +const function~TransOpFunc()~ func
        +operator()()
    }
    
    class ScopedTransaction {
        -Document* doc
        -bool committed
        +commit()
    }
    
    Document --> Transaction : "maintains"
    Transaction --> TransOpFunc : "contains"
    ScopedTransaction --> Document : "uses"
```

When changes are made to a document:
1. A transaction is created with a description
2. The operation is performed
3. An undo function is created and stored
4. The transaction is committed

When undoing:
1. The most recent transaction is retrieved
2. Its operations are reversed
3. Redo functions are stored

Sources: [src/document.hpp:338-378](), [src/document.cpp:422-719]()

## Region System for Display

The DocumentCtrl uses a region system to display different types of content:

```mermaid
graph TD
    subgraph "Region Hierarchy"
        Region["Region<br>(Abstract Base)"]
        GenericDataRegion["GenericDataRegion<br>(Abstract)"]
        DataRegion["DataRegion<br>(Standard Hex View)"]
        DisassemblyRegion["DisassemblyRegion"]
        CommentRegion["CommentRegion"]
        FixedSizeValueRegion["FixedSizeValueRegion"]
        TypeRegions["Type-Specific Regions<br>(Integer, Float, etc.)"]
    end
    
    Region --> GenericDataRegion
    GenericDataRegion --> DataRegion
    GenericDataRegion --> DisassemblyRegion
    GenericDataRegion --> FixedSizeValueRegion
    Region --> CommentRegion
    FixedSizeValueRegion --> TypeRegions
```

The region system allows:
- Different visualization styles for different data types
- Custom rendering of comments and annotations
- Specialized views like disassembly
- User interaction specific to each region type

Sources: [src/DocumentCtrl.hpp:66-325](), [src/DisassemblyRegion.hpp:1-19](), [src/BasicDataTypes.hpp:37-54]()

## Tool System

REHex uses a tool system to provide additional functionality through dockable panels:

```mermaid
classDiagram
    class ToolDock {
        -wxMultiSplitter* splitter
        -vector~ToolPanel*~ panels
        +AddMainPanel()
        +CreateTool()
        +DestroyTool()
    }
    
    class ToolPanel {
        #DocumentCtrl* doc_ctrl
        #SharedDocumentPointer doc
        +virtual OnDataModified()
        +virtual SaveState()
        +virtual LoadState()
    }
    
    class ToolPanelRegistry {
        +static register_tool_panel()
        +static begin()
        +static end()
    }
    
    class Tab {
        -ToolDock* tool_dock
    }
    
    Tab --> ToolDock : "owns"
    ToolDock --> ToolPanel : "manages"
    ToolPanelRegistry --> ToolPanel : "registers"
```

Tools provide specialized functionality such as:
- Binary disassembly
- Comments tree
- Data type inspection
- Search functionality
- Visualization tools

Sources: [src/Tab.hpp:40-41](), [src/Tab.cpp:85-85]()

## Application Initialization and Startup Flow

```mermaid
sequenceDiagram
    participant App
    participant MainWindow
    participant Tab
    participant Document
    participant DocumentCtrl
    
    App->>App: OnInit()
    App->>App: Initialize thread_pool
    App->>App: Setup config
    App->>MainWindow: Create
    MainWindow->>MainWindow: Setup UI
    MainWindow->>MainWindow: Create menus
    MainWindow->>MainWindow: Setup event handlers
    App->>App: Process command line args
    
    alt Open file specified
        App->>MainWindow: open_file()
        MainWindow->>Document: Create from file
        MainWindow->>Tab: Create with Document
        MainWindow->>Tab: Add to notebook
    else New file
        App->>MainWindow: new_file()
        MainWindow->>Document: Create empty
        MainWindow->>Tab: Create with Document
        MainWindow->>Tab: Add to notebook
    end
    
    Tab->>DocumentCtrl: Create
    Tab->>Tab: repopulate_regions()
    Tab->>Tab: init_default_tools()
```

Sources: [src/AppMain.cpp:46-346](), [src/mainwindow.cpp:262-643](), [src/Tab.cpp:67-206]()

## Integration Points for Extension

REHex provides several integration points for extensions:

1. **Plugin Systems**: Support for Lua plugins
2. **Tool Panel System**: Custom dockable panels
3. **Data Type System**: Custom data type visualization
4. **Binary Templates**: Automated file structure parsing

These systems allow for extensive customization without modifying the core codebase.

Sources: [src/mainwindow.hpp:173-201](), [src/mainwindow.cpp:412-418]()

## Component Lifecycle Management

REHex carefully manages component lifecycles to prevent memory leaks and invalid references:

1. **SharedDocumentPointer**: Reference counting for documents
2. **Event Bindings**: Auto-cleanup bindings for event handlers
3. **Region Management**: DocumentCtrl owns and deletes regions
4. **Tool Panel Management**: ToolDock handles tool panel lifecycles

Sources: [src/SharedDocumentPointer.hpp:1-9](), [src/DocumentCtrl.cpp:164-177](), [src/Tab.cpp:96-105]()

## Thread Model

REHex uses a hybrid threading model:

1. **Main Thread**: Handles UI and document modifications
2. **Thread Pool**: Used for background processing like search, disassembly, and data visualization
3. **File I/O**: Buffer operations may occur in background threads

The thread pool and synchronized access patterns allow REHex to remain responsive even when working with large files or performing complex operations.

Sources: [src/AppMain.cpp:64](), [src/DocumentCtrl.cpp:938-947]()

## Summary

The core architecture of REHex provides a solid foundation for a powerful hex editor with:

1. Clear separation between data (Document/Buffer) and presentation (DocumentCtrl/Regions)
2. Robust transaction system for reliable undo/redo
3. Flexible event system for component communication
4. Extensible design with multiple integration points
5. Efficient memory management for handling large files

This architecture enables REHex to provide a comprehensive hex editing experience tailored for reverse engineers while maintaining performance and extensibility.

---

# Page: Document System

# Document System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BitOffset.cpp](src/BitOffset.cpp)
- [src/BitOffset.hpp](src/BitOffset.hpp)
- [src/BitmapTool.cpp](src/BitmapTool.cpp)
- [src/BitmapTool.hpp](src/BitmapTool.hpp)
- [src/ByteRangeSet.cpp](src/ByteRangeSet.cpp)
- [src/ByteRangeSet.hpp](src/ByteRangeSet.hpp)
- [src/FileWriter.cpp](src/FileWriter.cpp)
- [src/FileWriter.hpp](src/FileWriter.hpp)
- [src/StringPanel.cpp](src/StringPanel.cpp)
- [src/StringPanel.hpp](src/StringPanel.hpp)
- [src/Tab.cpp](src/Tab.cpp)
- [src/Tab.hpp](src/Tab.hpp)
- [src/document.cpp](src/document.cpp)
- [src/document.hpp](src/document.hpp)
- [src/mainwindow.cpp](src/mainwindow.cpp)
- [src/mainwindow.hpp](src/mainwindow.hpp)
- [tests/BitOffset.cpp](tests/BitOffset.cpp)
- [tests/BitmapTool.cpp](tests/BitmapTool.cpp)
- [tests/ByteRangeSet.cpp](tests/ByteRangeSet.cpp)
- [tests/Document.cpp](tests/Document.cpp)
- [tests/StringPanel.cpp](tests/StringPanel.cpp)

</details>



The Document System in REHex is the core component that manages file data and metadata. It provides a complete model for working with binary files, supporting operations such as editing, annotations, highlighting, and undo/redo functionality. For information about the display of documents, see [Document Display](#3.1).

## Overview

The Document system centers around the `Document` class, which encapsulates a binary file's content and all associated metadata. It serves as the model in REHex's Model-View-Controller architecture, with DocumentCtrl acting as the view/controller.

```mermaid
graph TD
    subgraph "Document System Core"
        Document["Document"]
        Buffer["Buffer"]
        Metadata["Metadata"]
        Transactions["Transaction System"]
    end
    
    Document --> Buffer["Manages binary data"]
    Document --> Metadata["Stores annotations"]
    Document --> Transactions["Enables undo/redo"]
    
    subgraph "Document Metadata"
        Metadata --> Comments["Comments"]
        Metadata --> Highlights["Highlights"]
        Metadata --> DataTypes["Data Types"]
        Metadata --> VirtualMappings["Virtual Mappings"]
    end
    
    subgraph "Document Interactions"
        DocumentCtrl["DocumentCtrl"] --> Document
        ToolPanels["Tool Panels"] --> Document
        MainWindow["MainWindow"] --> Document
    end
```

Sources: [src/document.hpp:53-59](), [src/document.cpp:59-77]()

## Document Class Architecture

The `Document` class is the central component that manages both the binary data and metadata. It inherits from `wxEvtHandler` to provide event-based communication with the UI.

```mermaid
classDiagram
    class Document {
        -Buffer* buffer
        -string filename
        -string title
        -BitRangeTree~Comment~ comments
        -BitRangeMap~int~ highlights
        -BitRangeMap~TypeInfo~ types
        -ByteRangeMap~off_t~ real_to_virt_segs
        -ByteRangeMap~off_t~ virt_to_real_segs
        -list~Transaction~ undo_stack
        -list~Transaction~ redo_stack
        -BitOffset cpos_off
        -CursorState cursor_state
        +read_data()
        +insert_data()
        +erase_data()
        +overwrite_data()
        +replace_data()
        +set_comment()
        +set_highlight()
        +set_data_type()
        +set_virt_mapping()
        +undo()
        +redo()
        +save()
        +reload()
    }
```

Sources: [src/document.hpp:59-602](), [src/document.cpp:59-134]()

## Key Components

### Buffer Management

The `Buffer` class handles the actual binary data storage and provides methods for reading and writing data. The Document class wraps these operations and adds transaction support for undo/redo.

Sources: [src/document.cpp:71](), [src/document.hpp:383]()

### Cursor Management

The Document tracks the cursor position (as a `BitOffset`) and state (hex, ASCII, or special). This information is used by the DocumentCtrl to determine what to display and how to handle user input.

```
enum CursorState {
    CSTATE_HEX = 0,
    CSTATE_ASCII = 2,
    CSTATE_SPECIAL,
    CSTATE_GOTO,
    CSTATE_CURRENT,
};
```

Sources: [src/document.hpp:97-109](), [src/document.hpp:404-406](), [src/document.cpp:65-66]()

### Metadata System

The Document class maintains several types of metadata that can be associated with ranges of bytes:

1. **Comments**: Textual annotations attached to byte ranges, stored in a hierarchical structure
2. **Highlights**: Visual highlighting for byte ranges with different colors
3. **Data Types**: Information about how to interpret and display data
4. **Virtual Mappings**: Support for mapping between real file offsets and virtual addresses

```mermaid
graph LR
    subgraph "Metadata Storage"
        Comments["BitRangeTree~Comment~"]
        Highlights["BitRangeMap~int~"]
        DataTypes["BitRangeMap~TypeInfo~"]
        VirtualMappings1["ByteRangeMap~off_t~\nreal_to_virt_segs"]
        VirtualMappings2["ByteRangeMap~off_t~\nvirt_to_real_segs"]
    end
    
    Document --> Comments
    Document --> Highlights
    Document --> DataTypes
    Document --> VirtualMappings1
    Document --> VirtualMappings2
```

Sources: [src/document.hpp:64-95](), [src/document.hpp:111-124](), [src/document.hpp:394-400]()

### Transaction System

The Document implements a comprehensive transaction system for undo/redo functionality. Each editing operation is captured as a transaction containing:

1. A description of the change
2. A list of operations to perform
3. The state of the document before the change

```mermaid
graph TD
    Document --> UndoStack["undo_stack: list~Transaction~"]
    Document --> RedoStack["redo_stack: list~Transaction~"]
    
    Transaction --> Description["desc: string"]
    Transaction --> Operations["ops: list~TransOpFunc~"]
    Transaction --> OldState["Document state before change"]
    
    TransOpFunc["TransOpFunc"] --> Lambda["std::function that\nchanges document state"]
```

Sources: [src/document.hpp:338-379](), [src/document.hpp:408-410](), [src/document.cpp:381-440]()

## Data Operations

The Document provides several methods for modifying the binary data:

### Basic Operations

- `insert_data()`: Inserts data at a specified offset
- `erase_data()`: Removes data at a specified offset
- `overwrite_data()`: Overwrites existing data without changing file size
- `replace_data()`: Replaces a range of data with new data (possibly of different length)
- `overwrite_bits()`: Bit-level overwrites for working with individual bits

### Text-Specific Operations

- `insert_text()`: Inserts text with proper character encoding
- `overwrite_text()`: Overwrites with text using proper character encoding
- `replace_text()`: Replaces text with proper character encoding

Sources: [src/document.hpp:486-595](), [src/document.cpp:529-945]()

## Event System

The Document communicates changes to the rest of the application through events:

```mermaid
graph LR
    Document --> Events
    
    subgraph "Document Events"
        Events --> EV_INSERT_TOGGLED["EV_INSERT_TOGGLED"]
        Events --> EV_SELECTION_CHANGED["EV_SELECTION_CHANGED"]
        Events --> EV_COMMENT_MODIFIED["EV_COMMENT_MODIFIED"]
        Events --> EV_UNDO_UPDATE["EV_UNDO_UPDATE"]
        Events --> EV_BECAME_DIRTY["EV_BECAME_DIRTY"]
        Events --> EV_BECAME_CLEAN["EV_BECAME_CLEAN"]
        Events --> EV_HIGHLIGHTS_CHANGED["EV_HIGHLIGHTS_CHANGED"]
        Events --> EV_TYPES_CHANGED["EV_TYPES_CHANGED"]
        Events --> EV_MAPPINGS_CHANGED["EV_MAPPINGS_CHANGED"]
    end
    
    Events --> DocumentCtrl
    Events --> MainWindow
    Events --> ToolPanels
```

Sources: [src/document.hpp:40-49](), [src/document.cpp:46-56]()

## File Operations

The Document system handles file operations including:

### Loading and Saving

- **New Document**: Creates an empty document
- **Load Document**: Loads a file into the document
- **Save Document**: Saves changes to the current file
- **Save As**: Saves to a new file
- **Reload**: Reloads the file from disk, discarding changes

### Metadata Serialization

Document metadata (comments, highlights, data types, and virtual mappings) is serialized to a separate file with the `.rehex-meta` extension. This file uses JSON format via the jansson library.

Sources: [src/document.cpp:135-265](), [src/document.hpp:332-334]()

## Integration with the Application

The Document is integrated with the rest of the application through several key relationships:

```mermaid
graph TD
    MainWindow --> Tab["Tab (Container)"]
    Tab --> Document["Document (Data Model)"]
    Tab --> DocumentCtrl["DocumentCtrl (View/Controller)"]
    
    DocumentCtrl --> Document
    
    Document --> Buffer["Buffer (Binary Data)"]
    
    ToolPanels --> Document
    ToolPanels --> BitmapTool["BitmapTool"]
    ToolPanels --> StringPanel["StringPanel"]
    ToolPanels --> OtherTools["..."]
```

A `Document` is typically managed by a `Tab`, which also contains the `DocumentCtrl` for displaying and interacting with the document. Multiple tools can access the document to provide specialized functionality.

The `SharedDocumentPointer` class is used to safely share documents between components and manage their lifecycle.

Sources: [src/Tab.cpp:67-136](), [src/mainwindow.hpp:66-72]()

## Usage Examples

### Creating a Document

```cpp
// Create a new empty document
Document* doc = new Document();

// Create a document from a file
Document* doc = new Document("path/to/file.bin");
```

### Modifying Document Data

```cpp
// Insert data
doc->insert_data(offset, data, length, new_cursor_pos, cursor_state, "insert operation");

// Erase data
doc->erase_data(offset, length, new_cursor_pos, cursor_state, "erase operation");

// Overwrite data
doc->overwrite_data(BitOffset(offset, 0), data, length, BitOffset(new_pos, 0), Document::CSTATE_HEX, "overwrite operation");
```

### Adding Metadata

```cpp
// Add a comment
Document::Comment comment("This is a comment");
doc->set_comment(BitOffset(offset, 0), BitOffset(length, 0), comment);

// Add a highlight
doc->set_highlight(BitOffset(offset, 0), BitOffset(length, 0), highlight_color_idx);

// Set data type
doc->set_data_type(BitOffset(offset, 0), BitOffset(length, 0), "uint32_t");
```

### Using Transactions

```cpp
// Begin a transaction
doc->transact_begin("complex operation");

// Perform multiple operations
doc->insert_data(...);
doc->set_comment(...);
doc->set_highlight(...);

// Commit the transaction
doc->transact_commit();

// Or roll it back
// doc->transact_rollback();
```

Sources: [src/document.hpp:126-134](), [src/document.hpp:209-219](), [src/document.hpp:535-571]()

## Implementation Details

### Dirty State Tracking

The Document tracks modifications with sequence numbers:

- `current_seq`: Current sequence number, incremented for each change
- `buffer_seq`: Sequence number of the last buffer modification
- `saved_seq`: Sequence number when the document was last saved
- `data_seq`: Map of sequence numbers for each byte range

A document is considered "dirty" when `current_seq != saved_seq`.

Sources: [src/document.hpp:389-392](), [src/document.cpp:60-64](), [src/document.cpp:310-314]()

### Byte and Bit Addressing

The Document system supports both byte-level and bit-level operations through the `BitOffset` class, which represents a position as a byte offset and a bit within that byte (0-7).

Sources: [src/BitOffset.hpp:221-272](), [src/document.hpp:489-496]()

### Transaction Implementation

Each transaction operation is represented by a `TransOpFunc`, which is a functor containing the operation to perform. When an operation is executed, it returns another `TransOpFunc` that performs the inverse operation, enabling undo/redo.

Sources: [src/document.hpp:338-347](), [src/document.cpp:422-458]()

## Conclusion

The Document System is the core data model in REHex, managing all aspects of file content and metadata. It provides a rich set of operations for editing binary data, supports various types of metadata annotations, and includes a comprehensive transaction system for undo/redo functionality. Through events, it communicates changes to the UI, enabling a responsive user experience.

---

# Page: Buffer Management

# Buffer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ByteRangeSet.cpp](src/ByteRangeSet.cpp)
- [src/ByteRangeSet.hpp](src/ByteRangeSet.hpp)
- [src/FileWriter.cpp](src/FileWriter.cpp)
- [src/FileWriter.hpp](src/FileWriter.hpp)
- [src/SafeWindowPointer.hpp](src/SafeWindowPointer.hpp)
- [src/SharedDocumentPointer.hpp](src/SharedDocumentPointer.hpp)
- [src/StringPanel.cpp](src/StringPanel.cpp)
- [src/StringPanel.hpp](src/StringPanel.hpp)
- [src/buffer.cpp](src/buffer.cpp)
- [src/buffer.hpp](src/buffer.hpp)
- [src/shared_mutex.hpp](src/shared_mutex.hpp)
- [tests/BufferTest1.cpp](tests/BufferTest1.cpp)
- [tests/BufferTest2.cpp](tests/BufferTest2.cpp)
- [tests/BufferTest3.cpp](tests/BufferTest3.cpp)
- [tests/ByteRangeSet.cpp](tests/ByteRangeSet.cpp)
- [tests/StringPanel.cpp](tests/StringPanel.cpp)

</details>



The Buffer Management system in REHex provides efficient file I/O operations, enabling the editor to work with large files without loading the entire file into memory. It implements a paged approach that loads blocks of data on demand, tracks modifications, and optimizes memory usage while providing thread-safe operations.

For information about the higher-level Document system that builds on the Buffer, see [Document System](#2.1).

## Buffer Architecture

The Buffer class is the core component of the buffer management system, dividing files into blocks that can be independently loaded into memory and modified:

```mermaid
classDiagram
    class Buffer {
        -blocks : vector<Block>
        -handles[MAX_READ_HANDLES] : Handle
        -filename : string
        -last_accessed_blocks : vector<Block*>
        +read_data(offset, length)
        +read_bits(offset, length)
        +overwrite_data(offset, data, length)
        +insert_data(offset, data, length)
        +erase_data(offset, length)
        +write_inplace()
        +write_copy(filename)
    }
    
    class Block {
        +real_offset : off_t
        +virt_offset : off_t
        +virt_length : off_t
        +state : State
        +data : vector<unsigned char>
        +refcount : atomic<int>
    }
    
    class BlockPtr {
        -buffer : Buffer*
        -block : Block*
    }
    
    class Handle {
        +locked : bool
        +fh : FILE*
    }
    
    class HandlePtr {
        -buffer : Buffer*
        -handle : Handle*
    }
    
    Buffer "1" *-- "many" Block : contains
    Buffer "1" *-- "MAX_READ_HANDLES" Handle : contains
    BlockPtr --> Block : references
    HandlePtr --> Handle : references
```

The Buffer divides files into blocks of fixed size (default: 4MiB). Each block tracks:

- `real_offset`: Position in the backing file
- `virt_offset`: Position in the virtual buffer (may change due to edits)
- `virt_length`: Length of the block's data
- `state`: Current state (UNLOADED, CLEAN, DIRTY)
- `data`: Vector containing the actual bytes when loaded

Sources: [src/buffer.hpp:134-163](), [src/buffer.hpp:49-395]()

## Block States and Lifecycle

Blocks within the Buffer exist in one of three states that determine their memory usage and behavior:

| State | Description | Memory Usage | Can be Unloaded |
|-------|-------------|--------------|-----------------|
| UNLOADED | Not loaded in memory | None | N/A |
| CLEAN | Loaded, matches backing file | Yes | Yes |
| DIRTY | Loaded, modified | Yes | No |

```mermaid
stateDiagram-v2
    direction LR
    UNLOADED --> CLEAN: load_block()
    CLEAN --> DIRTY: modify operations
    CLEAN --> UNLOADED: release_block() when exceeding MAX_CLEAN_BLOCKS
    DIRTY --> CLEAN: write_inplace()
```

When a block is requested through `_block_by_virt_offset()`, it's loaded into memory if needed via `load_block()`. Clean blocks can be unloaded to save memory through the `release_block()` mechanism, while dirty blocks remain in memory until written to disk.

Sources: [src/buffer.cpp:86-157](), [src/buffer.cpp:159-181](), [src/buffer.hpp:142-146]()

## Memory Management

The Buffer implements an efficient memory management strategy to minimize RAM usage while maintaining performance:

1. **On-demand Loading**: Blocks are loaded only when needed through `load_block()`
2. **LRU Unloading**: The `last_accessed_blocks` list tracks clean blocks in order of access
3. **Block Limit**: When `MAX_CLEAN_BLOCKS` (default: 4) is exceeded, the oldest clean block is unloaded
4. **Reference Counting**: `BlockPtr` uses atomic reference counting to prevent unloading blocks in use
5. **Block Trimming**: Blocks that grow significantly larger than needed are trimmed with `trim()`

The `BlockPtr` class provides safe RAII access to blocks, ensuring they aren't unloaded while in use:

```mermaid
sequenceDiagram
    participant Client
    participant Buffer
    participant Block
    participant LAB as "last_accessed_blocks"
    
    Client->>Buffer: read_data(offset, length)
    Buffer->>Buffer: _block_by_virt_offset(offset)
    Buffer->>Buffer: load_block(block)
    activate Block
    
    Note over Block: State transitions to CLEAN if UNLOADED
    
    Buffer-->>Client: Return requested data
    
    Client->>Buffer: BlockPtr destructor
    Buffer->>Buffer: release_block()
    
    alt refcount == 0 && state == CLEAN
        Buffer->>LAB: Add to last_accessed_blocks
        
        alt last_accessed_blocks.size() > MAX_CLEAN_BLOCKS
            LAB->>Block: Unload oldest block
            Block->>Block: state = UNLOADED
            Block->>Block: Clear data vector
        end
    end
    
    deactivate Block
```

Sources: [src/buffer.hpp:171-183](), [src/buffer.cpp:159-181](), [src/buffer.hpp:236-239]()

## File Operations

The Buffer supports several categories of file operations:

### Reading Operations

- `read_data(offset, length)`: Reads bytes, loading blocks as needed
- `read_bits(offset, length)`: Reads bits with sub-byte precision

### Writing Operations

- `overwrite_data(offset, data, length)`: Replaces existing data
- `overwrite_bits(offset, data)`: Replaces individual bits
- `insert_data(offset, data, length)`: Inserts new data, shifting existing data
- `erase_data(offset, length)`: Removes data, shifting subsequent data backward

### File Management

- `write_inplace()`: Writes changes to the backing file
- `write_inplace(filename)`: Writes to a new backing file
- `write_copy(filename)`: Creates a copy without changing the backing file
- `reload()`: Reloads from the backing file, discarding changes

When writing changes back to disk, the Buffer optimizes I/O by only writing modified blocks and intelligently handling blocks whose positions have been shifted by insert/erase operations.

Sources: [src/buffer.hpp:309-384](), [src/buffer.cpp:393-608](), [src/buffer.cpp:714-785](), [src/buffer.cpp:812-1025]()

## Handle Management

The Buffer maintains a pool of file handles for concurrent read operations:

```mermaid
graph TD
    subgraph "Handle Management"
        HP["HandlePtr"] --> H["Handle Pool"]
        H --> H1["Handle 1"]
        H --> H2["Handle 2"]
        H --> HN["Handle N (up to MAX_READ_HANDLES)"]
        
        AR["acquire_read_handle()"] --> HP
        HP --> RO["Read Operations"]
    end
```

- The Buffer maintains up to `MAX_READ_HANDLES` (default: 8) file handles
- `acquire_read_handle()` safely obtains a handle for reading
- `HandlePtr` provides RAII access to handles, ensuring proper release
- When all handles are in use, threads wait for one to become available via `handle_released` condition variable

Sources: [src/buffer.hpp:84-100](), [src/buffer.hpp:62-79](), [src/buffer.cpp:183-221]()

## Concurrency Model

The Buffer implements a thread-safe design that allows multiple readers but only one writer:

```mermaid
graph TD
    subgraph "Buffer Thread Safety"
        GL["general_lock (shared_mutex)"] --> SL["Shared locking\nfor reads"]
        GL --> EL["Exclusive locking\nfor writes"]
        
        HM["handles_mutex"] --> HA["Handle allocation"]
        LM["lab_mutex"] --> LB["LRU block management"]
        AR["Atomic refcount"] --> BS["Block safety"]
    end
```

- `general_lock`: Shared mutex allowing concurrent reads but exclusive writes
- `handles_mutex`: Protects file handle pool for parallel read operations
- `lab_mutex`: Protects the last accessed blocks list
- Atomic reference counting for block usage

This model allows multiple threads to read from the Buffer simultaneously while ensuring write operations are properly synchronized.

Sources: [src/buffer.hpp:105-112](), [src/buffer.hpp:202-204](), [src/shared_mutex.hpp:52-116]()

## File Change Detection

The Buffer monitors the backing file for external changes:

1. Periodically checks file modification time using a timer
2. Raises events when file is deleted (`BACKING_FILE_DELETED`)
3. Raises events when file is modified externally (`BACKING_FILE_MODIFIED`)

This allows the application to prompt users about external changes to the file and take appropriate action.

Sources: [src/buffer.hpp:48-49](), [src/buffer.cpp:1027-1071](), [src/buffer.hpp:388-393]()

## Integration with REHex

The Buffer class serves as the foundation for the document system in REHex:

```mermaid
graph TD
    subgraph "REHex Data Flow"
        DC["DocumentCtrl"] --> DOC["Document"]
        DOC --> BUF["Buffer"]
        BUF --> BLK["Blocks"]
        BLK --> FIO["File I/O"]
        
        DOC --> BRS["ByteRangeSet"]
        TOOLS["Tool Panels"] --> DOC
    end
```

- The Document class adds metadata and undo/redo capabilities on top of Buffer
- DocumentCtrl provides UI representation of Document contents
- ByteRangeSet manages ranges of bytes for various operations
- Tool panels access document data through the Document interface

The Buffer Management system provides the core file handling capabilities that enable REHex to efficiently work with files of any size.

Sources: [src/buffer.hpp:37-47](), [src/ByteRangeSet.hpp:75-304]()

## Virtual vs Real Offsets

One of the important concepts in the Buffer system is the distinction between virtual and real offsets:

- `real_offset`: The position in the backing file where a block's data is stored
- `virt_offset`: The current position in the buffer after accounting for insertions and deletions

When data is inserted or deleted, the virtual offsets of subsequent blocks are adjusted accordingly, but their real offsets remain unchanged until the file is written. This approach allows efficient in-memory manipulation without requiring immediate file rewrites.

```mermaid
graph LR
    subgraph "Original File"
        B1["Block 1\nreal_offset: 0\nvirt_offset: 0"]
        B2["Block 2\nreal_offset: 1024\nvirt_offset: 1024"]
        B3["Block 3\nreal_offset: 2048\nvirt_offset: 2048"]
    end
    
    subgraph "After Inserting 512 bytes at offset 1536"
        B1_["Block 1\nreal_offset: 0\nvirt_offset: 0"]
        B2_["Block 2\nreal_offset: 1024\nvirt_offset: 1024"]
        B3_["Block 3\nreal_offset: 2048\nvirt_offset: 2560"]
    end
    
    B1 --> B1_
    B2 --> B2_
    B3 --> B3_
```

When writing changes back to disk with `write_inplace()`, the Buffer reconciles these differences by writing blocks to their new locations based on virtual offsets.

Sources: [src/buffer.cpp:812-1025](), [src/buffer.cpp:965-971]()

## Performance Considerations

The Buffer implementation includes several optimizations for performance:

1. **Binary Search for Blocks**: Finding blocks uses a binary search algorithm in `_block_by_virt_offset()`
2. **Block Size Tuning**: Default block size (4MiB) balances memory usage and disk I/O
3. **Buffer Growth Strategy**: When inserting data, buffers grow in larger chunks to reduce reallocations
4. **Incremental Block Unloading**: Only unloads one block at a time when memory limits are reached
5. **Write Optimization**: When saving, only modified blocks are written to disk

Sources: [src/buffer.cpp:51-84](), [src/buffer.hpp:236](), [src/buffer.cpp:1083-1117]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.hpp](src/App.hpp)
- [src/AppMain.cpp](src/AppMain.cpp)
- [src/AppTestable.cpp](src/AppTestable.cpp)
- [src/ClickText.hpp](src/ClickText.hpp)
- [src/LuaPluginLoader.cpp](src/LuaPluginLoader.cpp)
- [src/LuaPluginLoader.hpp](src/LuaPluginLoader.hpp)
- [tests/main.cpp](tests/main.cpp)

</details>



This document explains the initialization, execution, and shutdown phases of the REHex application. It covers how the application starts up, processes command-line arguments, establishes inter-process communication, loads plugins, and performs cleanup when exiting.

## Overview

REHex follows the standard wxWidgets application lifecycle pattern with several custom enhancements. The application lifecycle is managed by the `REHex::App` class which inherits from `wxApp` and implements the three core lifecycle methods: `OnInit()`, `OnRun()`, and `OnExit()`.

```mermaid
graph TD
    subgraph "Application Lifecycle"
        direction TB
        Init["OnInit()"] --> Run["OnRun()"] --> Exit["OnExit()"]
    end

    subgraph "Initialization Process"
        direction TB
        Init1["Process Command Line"] -->
        Init2["Check for Existing Instance"] -->
        Init3["Call EARLY Setup Hooks"] -->
        Init4["Initialize Core Systems"] -->
        Init5["Load Configuration"] -->
        Init6["Call READY Setup Hooks"] -->
        Init7["Create Main Window"] -->
        Init8["Open Files/Start Diff"] -->
        Init9["Initialize IPC Server"] -->
        Init10["Call DONE Setup Hooks"]
    end

    subgraph "Shutdown Process"
        direction TB
        Exit1["Call SHUTDOWN Setup Hooks"] -->
        Exit2["Save Configuration"] -->
        Exit3["Clean Up Resources"] -->
        Exit4["Call SHUTDOWN_LATE Setup Hooks"]
    end

    Init --> Init1
    Run --> |"wxApp::OnRun() \n(Main Event Loop)"| Exit
    Exit --> Exit1
```

Sources: [src/AppMain.cpp:46-407](), [src/App.hpp:220-222]()

## Initialization Phase

The initialization phase is implemented in `OnInit()` and performs the following key operations:

1. **State Initialization**: Creates initial state variables, console buffer, and thread pool
2. **Command-line Processing**: Parses arguments and identifies switches like `--compare`
3. **IPC Check**: Checks if another instance is running and forwards commands if it is
4. **Setup Hook Execution**: Calls registered hooks for the EARLY phase
5. **Platform-specific Setup**: Initializes platform-dependent features
6. **Configuration**: Loads user configuration and preferences
7. **UI Setup**: Creates the main window and loads initial files
8. **IPC Server Initialization**: Creates an IPC server to handle future instances

### Command-line Argument Processing

```mermaid
flowchart TD
    Start["App::OnInit()"] --> 
    ParseArgs["Parse Command Line Arguments"]
    
    ParseArgs --> CheckSwitch{"Is it a switch?"}
    CheckSwitch -- "Yes" --> ProcessSwitch["Process Switch\n(e.g., --compare)"]
    CheckSwitch -- "No" --> FileNameCheck["Process as Filename"]
    
    FileNameCheck --> IsMetaFile{"Ends with .rehex-meta?"}
    IsMetaFile -- "Yes" --> GetOrigFile["Try to extract original file path"]
    IsMetaFile -- "No" --> AddFile["Add to open_filenames"]
    GetOrigFile --> AddFile
    
    ProcessSwitch --> IPCCheck
    AddFile --> IPCCheck
    
    IPCCheck{"IPC available?"}
    IPCCheck -- "Yes" --> ConnectExisting{"Connect to\nexisting instance?"}
    IPCCheck -- "No" --> ContinueBoot["Continue Boot Process"]
    
    ConnectExisting -- "Yes" --> SendCommand["Send command to existing instance"]
    ConnectExisting -- "No" --> ContinueBoot
    
    SendCommand --> QuickExit["Set quick_exit flag"]
    QuickExit --> Return["Return true"]
    
    ContinueBoot --> Continue["Continue Initialization"]
```

Sources: [src/AppMain.cpp:66-125](), [src/AppMain.cpp:126-190]()

### Configuration Loading

During initialization, REHex loads its configuration from the system:

1. Creates a `wxConfig` object with the application name "REHex"
2. Loads recent files history
3. Loads the last used directory
4. Configures font settings
5. Loads theme preferences (light, dark, or system)
6. Sets up default tool panels if not previously configured

Sources: [src/AppMain.cpp:204-264]()

### Window Initialization

The main window is created as follows:

1. Loads window size from configuration (if available)
2. Creates a new `MainWindow` instance
3. Maximizes the window if that was the previous state
4. Creates a `DiffWindow` if the application was started in compare mode
5. Opens files specified on the command line
6. Creates a new empty document if no files were opened

Sources: [src/AppMain.cpp:276-325]()

## Setup Hooks System

REHex implements a setup hooks system that allows components to register functions to be called at specific phases of the application lifecycle. This enables modular initialization and clean shutdown of subsystems.

```mermaid
classDiagram
    class App {
        +static register_setup_hook(SetupPhase, SetupHookFunction*)
        +static unregister_setup_hook(SetupPhase, SetupHookFunction*)
        -call_setup_hooks(SetupPhase)
        -static setup_hooks: multimap~SetupPhase, SetupHookFunction*~
    }
    
    class SetupPhase {
        <<enumeration>>
        EARLY
        READY
        DONE
        SHUTDOWN
        SHUTDOWN_LATE
    }
    
    class SetupHookRegistration {
        +SetupPhase phase
        +SetupHookFunction func
        +SetupHookRegistration(SetupPhase, SetupHookFunction)
        +~SetupHookRegistration()
    }
    
    SetupHookRegistration --> App: registers/unregisters
    App --> SetupPhase: uses
```

The setup hooks are called at the following points:

1. **EARLY**: At the beginning of `OnInit()`, before most systems are initialized
2. **READY**: After global state is initialized, before creating the main window
3. **DONE**: At the end of `OnInit()`, just before returning
4. **SHUTDOWN**: At the beginning of `OnExit()`, before saving configuration
5. **SHUTDOWN_LATE**: At the end of `OnExit()`, after most resources are cleaned up

Sources: [src/App.hpp:138-196](), [src/AppTestable.cpp:189-232]()

### Plugin System Integration

The Lua plugin system utilizes the setup hooks to integrate with the application lifecycle:

```mermaid
sequenceDiagram
    participant App as App
    participant LPL as LuaPluginLoader
    participant Hooks as SetupHooks
    participant Plugins as Lua Plugins

    Note over App,Plugins: Initialization Phase
    
    App->>Hooks: call_setup_hooks(EARLY)
    App->>Hooks: call_setup_hooks(READY)
    Hooks->>LPL: OnAppInit()
    LPL->>LPL: init()
    LPL->>LPL: load_all_plugins()
    LPL->>Plugins: Load and initialize
    App->>Hooks: call_setup_hooks(DONE)
    
    Note over App,Plugins: Application Running
    
    Note over App,Plugins: Shutdown Phase
    
    App->>Hooks: call_setup_hooks(SHUTDOWN)
    Hooks->>LPL: OnAppShutdown()
    LPL->>LPL: unload_all_plugins()
    LPL->>LPL: shutdown()
    App->>Hooks: call_setup_hooks(SHUTDOWN_LATE)
```

Sources: [src/LuaPluginLoader.cpp:39-57](), [src/LuaPluginLoader.cpp:107-163]()

## Running Phase

The running phase is implemented in `OnRun()` and is responsible for:

1. Checking if quick exit is enabled (when connecting to an existing instance)
2. If quick exit is enabled, returning the quick exit code
3. Otherwise, calling the base `wxApp::OnRun()` method to start the event loop

The event loop processes user interface events, calls registered event handlers, and manages the application's main flow.

Sources: [src/AppMain.cpp:398-407]()

## Inter-Process Communication (IPC)

REHex implements an IPC system to ensure that only one instance of the application runs at a time and to allow communication between instances.

```mermaid
flowchart TD
    subgraph "NewInstance"
        Start["New REHex Instance"]
        TryConnect["Try to connect to existing instance"]
        PrepCommand["Prepare command\n(open or compare)"]
        SendCmd["Send command via IPC"]
        QuickExit["Exit with code 0"]
    end
    
    subgraph "ExistingInstance"
        IPCServer["IPC Server"]
        HandleRequest["Handle IPC Request"]
        PerformAction["Perform Requested Action\n(open file or compare)"]
    end
    
    Start --> TryConnect
    TryConnect --> IsConnected{"Connection\nSuccessful?"}
    IsConnected -- "Yes" --> PrepCommand
    IsConnected -- "No" --> CreateIPCServer["Create IPC Server"]
    PrepCommand --> SendCmd
    SendCmd --> QuickExit
    
    CreateIPCServer --> Continue["Continue normal\napplication startup"]
    
    SendCmd --> IPCServer
    IPCServer --> HandleRequest
    HandleRequest --> PerformAction
```

Sources: [src/AppMain.cpp:126-190](), [src/AppMain.cpp:327-342]()

## Shutdown Phase

The shutdown phase is implemented in `OnExit()` and performs the following key operations:

1. **Setup Hook Execution**: Calls registered hooks for the SHUTDOWN phase
2. **Configuration Saving**: Saves recent files, last directory, and settings
3. **Resource Cleanup**: Cleans up IPC server, palette, help controller, etc.
4. **Late Setup Hook Execution**: Calls registered hooks for the SHUTDOWN_LATE phase
5. **Final Cleanup**: Cleans up thread pool, console buffer, and locale

Sources: [src/AppMain.cpp:354-396]()

## Bulk Updates Mechanism

REHex implements a bulk updates mechanism to group multiple UI updates together for better performance. This is particularly useful during complex operations that would otherwise cause multiple redraws.

```mermaid
flowchart TD
    subgraph "Bulk Update Controls"
        Freeze["bulk_updates_freeze()"]
        Thaw["bulk_updates_thaw()"]
        Check["bulk_updates_frozen()"]
    end
    
    subgraph "Internal State"
        Counter["bulk_updates_freeze_count"]
    end
    
    subgraph "Events"
        FrozenEvent["BULK_UPDATES_FROZEN"]
        ThawedEvent["BULK_UPDATES_THAWED"]
    end
    
    Freeze --> |"Increment"| Counter
    Counter --> |"==1?"| FrozenEvent
    
    Thaw --> |"Decrement"| Counter
    Counter --> |"==0?"| ThawedEvent
    
    Check --> |"Return counter>0"| IsActive{"Updates\nFrozen?"}
```

The mechanism works as follows:

1. Call `bulk_updates_freeze()` before starting a batch of updates
2. Perform multiple operations
3. Call `bulk_updates_thaw()` when finished
4. Components can check `bulk_updates_frozen()` to determine whether to perform immediate updates

Sources: [src/AppTestable.cpp:485-511]()

## Platform-Specific Considerations

REHex includes platform-specific code in the application lifecycle to ensure proper operation on different operating systems:

### Windows
- Initializes COM libraries using `CoInitialize(NULL)`
- Unloads COM libraries using `CoUninitialize()`
- Has special handling for help files

### macOS
- Implements the `MacOpenFiles` method to handle file opening from Finder
- Has platform-specific paths for plugins and help files

### Linux/UNIX
- Uses XDG directories for user configuration and plugins
- Has special handling for AppImage deployments

Sources: [src/AppMain.cpp:194-197](), [src/AppMain.cpp:380-383](), [src/AppTestable.cpp:84-139](), [src/AppTestable.cpp:474-483]()

## Summary

The REHex application lifecycle follows a structured approach with clear initialization, running, and shutdown phases. The setup hooks system allows for modular initialization and cleanup of subsystems, while the IPC mechanism ensures that only one instance runs at a time. The bulk updates mechanism provides performance optimization for complex operations.

This design provides a solid foundation for the editor's functionality while maintaining good performance and resource management.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BasicDataTypes.hpp](src/BasicDataTypes.hpp)
- [src/CommentTree.cpp](src/CommentTree.cpp)
- [src/CommentTree.hpp](src/CommentTree.hpp)
- [src/DisassemblyRegion.cpp](src/DisassemblyRegion.cpp)
- [src/DisassemblyRegion.hpp](src/DisassemblyRegion.hpp)
- [src/DocumentCtrl.cpp](src/DocumentCtrl.cpp)
- [src/DocumentCtrl.hpp](src/DocumentCtrl.hpp)
- [src/MultiSplitter.cpp](src/MultiSplitter.cpp)
- [src/MultiSplitter.hpp](src/MultiSplitter.hpp)
- [src/ToolDock.cpp](src/ToolDock.cpp)
- [src/ToolDock.hpp](src/ToolDock.hpp)
- [src/ToolPanel.cpp](src/ToolPanel.cpp)
- [src/ToolPanel.hpp](src/ToolPanel.hpp)
- [src/decodepanel.cpp](src/decodepanel.cpp)
- [src/decodepanel.hpp](src/decodepanel.hpp)
- [src/disassemble.cpp](src/disassemble.cpp)
- [src/disassemble.hpp](src/disassemble.hpp)
- [tests/CommentTree.cpp](tests/CommentTree.cpp)
- [tests/DisassemblyRegion.cpp](tests/DisassemblyRegion.cpp)
- [tests/DocumentCtrl.cpp](tests/DocumentCtrl.cpp)
- [tests/MultiSplitter.cpp](tests/MultiSplitter.cpp)

</details>



This page provides an overview of the REHex user interface architecture, its primary components, and how they interact. It focuses on the core visual interface elements and the systems that manage them. For information about document display specifics, see [Document Display](#3.1). For details about the tool panel system, see [Tool Panels](#3.2).

## Overview

REHex's user interface is built on wxWidgets and consists of several key components:

- **DocumentCtrl**: The central hex editor view that displays file data
- **ToolDock**: A docking system that manages tool panels
- **MultiSplitter**: The underlying window splitting mechanism
- **Tool panels**: Specialized panels for different functions (disassembly, comments, etc.)

### Architecture Diagram

```mermaid
graph TD
    subgraph "Main Window Components"
        MainWindow["MainWindow"]
        DocumentCtrl["DocumentCtrl"]
        ToolDock["ToolDock"]
    end
    
    subgraph "Tool System"
        ToolPanel["ToolPanel (base)"]
        Disassembler["Disassemble"]
        CommentTree["CommentTree"]
        DecodePanel["DecodePanel"]
        MoreTools["...more tools"]
    end
    
    subgraph "Docking System"
        MultiSplitter["MultiSplitter"]
        ToolNotebook["ToolNotebook"]
        ToolFrame["ToolFrame (floating)"]
    end
    
    MainWindow --> DocumentCtrl
    MainWindow --> ToolDock
    
    ToolDock --> MultiSplitter
    MultiSplitter --> ToolNotebook
    MultiSplitter --> ToolFrame
    
    ToolPanel --> Disassembler
    ToolPanel --> CommentTree
    ToolPanel --> DecodePanel
    ToolPanel --> MoreTools
    
    ToolNotebook -.-> ToolPanel
    ToolFrame -.-> ToolPanel
    
    class DocumentCtrl,ToolDock,ToolPanel highlight
```

Sources:
- [src/DocumentCtrl.hpp:50-978]()
- [src/ToolDock.hpp:40-258]()
- [src/ToolPanel.hpp:30-104]()
- [src/disassemble.hpp:37-78]()
- [src/CommentTree.hpp:129-176]()
- [src/decodepanel.hpp:35-76]()

## DocumentCtrl

The `DocumentCtrl` class is the central component that displays and manages the hex editor view. It handles rendering of hex data, ASCII representation, offsets, and specialized data visualizations through its region system.

### Key Features

- Customizable display options (bytes per line, bytes per group, etc.)
- Cursor positioning and movement
- Selection management
- Region-based display system for different types of content
- Scrolling and navigation

```mermaid
classDiagram
    class DocumentCtrl {
        -SharedDocumentPointer doc
        -std::vector~Region*~ regions
        -std::vector~GenericDataRegion*~ data_regions
        -BitOffset cpos_off
        -BitOffset selection_begin
        -BitOffset selection_end
        +set_bytes_per_line()
        +set_offset_display_base()
        +set_cursor_position()
        +set_selection_raw()
        +get_data_regions()
        +replace_all_regions()
    }
    
    class Region {
        #int64_t y_offset
        #int64_t y_lines
        #int indent_depth
        #int indent_final
        +calc_width()
        +calc_height()
        +draw()
    }
    
    class GenericDataRegion {
        +const BitOffset d_offset
        +const BitOffset d_length
        +const BitOffset virt_offset
        +offset_at_xy()
        +cursor_left_from()
        +cursor_right_from()
    }
    
    class DataRegion {
        -SharedDocumentPointer document
        -int offset_text_x
        -int hex_text_x
        -int ascii_text_x
    }
    
    class CommentRegion {
        +BitOffset c_offset
        +BitOffset c_length
        +const wxString& c_text
    }
    
    DocumentCtrl *-- Region
    Region <|-- GenericDataRegion
    Region <|-- CommentRegion
    GenericDataRegion <|-- DataRegion
```

Sources:
- [src/DocumentCtrl.hpp:50-130]()
- [src/DocumentCtrl.hpp:170-325]()
- [src/DocumentCtrl.hpp:327-384]()
- [src/DocumentCtrl.hpp:393-407]()
- [src/DocumentCtrl.cpp:79-177]()
- [src/DocumentCtrl.cpp:218-244]()

### Region System

The `DocumentCtrl` uses a region-based system to display different types of content. Each region represents a section of the document with specific rendering characteristics:

- **Region**: Base class for all regions
- **GenericDataRegion**: Base class for regions displaying document data
- **DataRegion**: Standard hex/ASCII display of data
- **CommentRegion**: Displays text comments
- **DisassemblyRegion**: Shows disassembled instructions

Regions are arranged vertically in the document view, and each region can have different display modes.

Sources:
- [src/DocumentCtrl.hpp:67-147]()
- [src/DocumentCtrl.hpp:170-325]()
- [src/DocumentCtrl.hpp:327-384]()
- [src/DocumentCtrl.hpp:393-407]()
- [src/DisassemblyRegion.hpp:37-142]()

## Tool System

REHex provides a flexible tool panel system that allows various specialized views and functions to be presented alongside the main document view.

### ToolPanel Base Class

The `ToolPanel` class serves as the base for all tool panels in REHex. It defines the interface and common functionality:

```mermaid
classDiagram
    class ToolPanel {
        #bool is_visible
        +ToolPanel(wxWindow *parent)
        +virtual std::string name() const
        +virtual std::string label() const
        +virtual Shape shape() const
        +virtual void save_state(wxConfig *config) const
        +virtual void load_state(wxConfig *config)
        +virtual void update()
        +set_visible(bool visible)
    }
    
    class Disassemble {
        -SharedDocumentPointer document
        -DocumentCtrl* document_ctrl
        -size_t disassembler
        -wxChoice* arch
        -CodeCtrl* assembly
        +update()
    }
    
    class CommentTree {
        -SharedDocumentPointer document
        -DocumentCtrl* document_ctrl
        -CommentTreeModel* model
        -wxDataViewCtrl* dvc
        -wxTextCtrl* filter_textctrl
        -LoadingSpinner* spinner
        +refresh_comments()
    }
    
    class DecodePanel {
        -SharedDocumentPointer document
        -DocumentCtrl* document_ctrl
        -wxChoice* endian
        -wxPropertyGrid* pgrid
        +update()
    }
    
    ToolPanel <|-- Disassemble
    ToolPanel <|-- CommentTree
    ToolPanel <|-- DecodePanel
```

Sources:
- [src/ToolPanel.hpp:30-104]()
- [src/ToolPanel.cpp:23-38]()
- [src/disassemble.hpp:37-78]()
- [src/disassemble.cpp:148-184]()
- [src/CommentTree.hpp:129-176]()
- [src/CommentTree.cpp:63-117]()
- [src/decodepanel.hpp:35-76]()
- [src/decodepanel.cpp:51-138]()

### Tool Registration

Tools are registered in the system using the `ToolPanelRegistration` class, which allows them to be instantiated dynamically:

```mermaid
graph TD
    subgraph "Tool Registration System"
        TPR["ToolPanelRegistration"]
        TPReg["ToolPanelRegistry"]
        Factory["Factory Function"]
    end
    
    subgraph "Available Tools"
        Disassemble["Disassemble"]
        CommentTree["CommentTree"]
        DecodePanel["DecodePanel"]
        OtherTools["Other Tools..."]
    end
    
    TPR --> TPReg
    Factory --> TPR
    
    TPReg -.-> Disassemble
    TPReg -.-> CommentTree
    TPReg -.-> DecodePanel
    TPReg -.-> OtherTools
```

Tool registration typically looks like:

```cpp
static REHex::ToolPanel *Disassemble_factory(wxWindow *parent, REHex::SharedDocumentPointer &document, REHex::DocumentCtrl *document_ctrl)
{
    return new REHex::Disassemble(parent, document, document_ctrl);
}

static REHex::ToolPanelRegistration tpr("Disassemble", "Disassembly", REHex::ToolPanel::TPS_TALL, &Disassemble_factory);
```

Sources:
- [src/ToolPanel.hpp:111-149]()
- [src/ToolPanel.cpp:40-79]()
- [src/disassemble.cpp:35-40]()
- [src/CommentTree.cpp:36-41]()
- [src/decodepanel.cpp:33-38]()

### Standard Tool Panels

REHex includes several standard tool panels:

| Tool Panel | Purpose |
|------------|---------|
| Disassemble | Shows disassembled instructions at the current cursor position |
| CommentTree | Displays document comments in a hierarchical tree view |
| DecodePanel | Decodes binary data into various numeric formats |

Sources:
- [src/disassemble.cpp:148-410]()
- [src/CommentTree.cpp:63-704]()
- [src/decodepanel.cpp:51-484]()

## Docking System

The docking system allows tool panels to be arranged in various layouts, docked to different sides of the main window, or floated as separate windows.

### ToolDock

The `ToolDock` class manages the docking of tool panels. It uses a `MultiSplitter` to create resizable areas for tool panels.

```mermaid
classDiagram
    class ToolDock {
        -ToolNotebook* m_left_notebook
        -ToolNotebook* m_right_notebook
        -ToolNotebook* m_top_notebook
        -ToolNotebook* m_bottom_notebook
        -std::list~ToolFrame*~ m_frames
        +AddMainPanel(wxWindow *main_panel)
        +CreateTool(const std::string &name, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
        +DestroyTool(const std::string &name)
        +SaveTools(wxConfig *config)
        +LoadTools(wxConfig *config, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
    }
    
    class MultiSplitter {
        -std::unique_ptr~Cell~ m_cells
        -int m_sash_size
        +AddFirst(wxWindow *window)
        +AddLeftOf(wxWindow *window, wxWindow *base)
        +AddRightOf(wxWindow *window, wxWindow *base)
        +AddAbove(wxWindow *window, wxWindow *base)
        +AddBelow(wxWindow *window, wxWindow *base)
    }
    
    class ToolNotebook {
        +AddPage(wxWindow *page, const wxString &text, bool select)
        +DeletePage(size_t page)
    }
    
    class ToolFrame {
        -ToolNotebook* m_notebook
        -std::list~ToolFrame*~ *m_frames
        +AdoptTool(ToolPanel *tool, bool resize)
        +RemoveTool(ToolPanel *tool)
    }
    
    ToolDock --|> MultiSplitter
    ToolDock *-- ToolNotebook
    ToolDock *-- ToolFrame
```

Sources:
- [src/ToolDock.hpp:40-258]()
- [src/ToolDock.cpp:44-176]()
- [src/ToolDock.cpp:728-847]()
- [src/MultiSplitter.hpp:34-97]()
- [src/MultiSplitter.cpp:41-98]()

### Layout and Docking

Tool panels can be:

1. Docked to the left, right, top, or bottom of the main window
2. Arranged in tabbed notebooks when multiple tools are docked to the same side
3. Detached into floating windows
4. Dragged and dropped to change their position

```mermaid
graph TD
    subgraph "Tool Layout System"
        ToolDock["ToolDock"]
        M["MultiSplitter"]
        
        subgraph "Docked Tools"
            LN["Left Notebook"]
            RN["Right Notebook"]
            TN["Top Notebook"]
            BN["Bottom Notebook"]
        end
        
        subgraph "Floating Tools"
            TF1["ToolFrame 1"]
            TF2["ToolFrame 2"]
        end
    end
    
    ToolDock --> M
    M --> LN
    M --> RN
    M --> TN
    M --> BN
    ToolDock -.-> TF1
    ToolDock -.-> TF2
    
    LN --> T1["Tool 1"]
    LN --> T2["Tool 2"]
    RN --> T3["Tool 3"]
    TN --> T4["Tool 4"]
    BN --> T5["Tool 5"]
    TF1 --> T6["Tool 6"]
    TF2 --> T7["Tool 7"]
```

Sources:
- [src/ToolDock.cpp:81-98]()
- [src/ToolDock.cpp:140-187]()
- [src/ToolDock.cpp:774-852]()

### State Persistence

The docking system supports saving and restoring the layout of tool panels, preserving the user's preferred arrangement across sessions.

```cpp
void ToolDock::SaveTools(wxConfig *config) const
{
    // Save each notebook (left, right, top, bottom)
    {
        wxConfigPathChanger scoped_path(config, "left/");
        SaveToolsFromNotebook(config, m_left_notebook);
    }
    
    // Save detached frames
    {
        wxConfigPathChanger scoped_path(config, "frames/");
        SaveToolFrames(config);
    }
}

void ToolDock::LoadTools(wxConfig *config, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
{
    // Load each notebook
    {
        wxConfigPathChanger scoped_path(config, "left/");
        LoadToolsIntoNotebook(config, m_left_notebook, document, document_ctrl);
    }
    
    // Load detached frames
    {
        wxConfigPathChanger scoped_path(config, "frames/");
        LoadToolFrames(config, document, document_ctrl);
    }
}
```

Sources:
- [src/ToolDock.cpp:219-245]()
- [src/ToolDock.cpp:310-464]()

## Common UI Interactions

### User-Driven UI Operations

REHex offers several ways for users to interact with the interface:

1. **Document Navigation**:
   - Cursor movement through arrow keys
   - Scrolling via mousewheel or scrollbars
   - Jump to offset

2. **Tool Panel Management**:
   - Docking/undocking panels
   - Resizing panels by dragging splitters
   - Opening/closing tool panels

3. **Document Editing**:
   - Editing hex values directly
   - Setting selections
   - Adding comments

### Event Flow

```mermaid
sequenceDiagram
    participant User
    participant DocumentCtrl
    participant ToolPanel
    participant Document
    
    User->>DocumentCtrl: Move cursor
    DocumentCtrl->>Document: Update cursor position
    Document->>ToolPanel: Cursor update event
    ToolPanel->>ToolPanel: Update display
    
    User->>DocumentCtrl: Edit data
    DocumentCtrl->>Document: Modify document data
    Document->>ToolPanel: Data modified event
    ToolPanel->>ToolPanel: Update display
    
    User->>ToolPanel: Interact with tool
    ToolPanel->>Document: Modify document (e.g., add comment)
    Document->>DocumentCtrl: Refresh regions
    Document->>ToolPanel: Notify other tools
```

Sources:
- [src/DocumentCtrl.cpp:764-825]()
- [src/DocumentCtrl.cpp:1270-1315]()
- [src/disassemble.cpp:400-421]()
- [src/CommentTree.cpp:271-411]()
- [src/decodepanel.cpp:423-472]()

## Implementation Details

### DocumentCtrl Rendering

The `DocumentCtrl` renders the document content by iterating through its regions and calling their `draw()` methods. Each region is responsible for rendering its specific content.

```cpp
void REHex::DocumentCtrl::OnPaint(wxPaintEvent &event)
{
    wxBufferedPaintDC dc(this);
    
    dc.SetFont(hex_font);
    dc.SetBackground(wxBrush((*active_palette)[Palette::PAL_NORMAL_TEXT_BG]));
    dc.Clear();
    
    /* Find the region containing the first visible line. */
    auto base_region = region_by_y_offset(scroll_yoff);
    int64_t yo_end = scroll_yoff + visible_lines + 1;
    
    /* Iterate over the visible regions and draw them. */
    for(auto region = base_region; region != regions.end() && (*region)->y_offset < yo_end; ++region)
    {
        int x_px = 0 - scroll_xoff;
        
        int64_t y_px = (*region)->y_offset;
        assert(y_px >= 0);
        
        y_px -= scroll_yoff;
        y_px *= hf_height;
        
        (*region)->draw(*this, dc, x_px, y_px);
    }
}
```

Sources: 
- [src/DocumentCtrl.cpp:764-825]()

### Tool Panel Integration

Tool panels are integrated into the UI through the `ToolDock` system. When a tool is created, it is added to a notebook on one of the sides of the main window.

```cpp
void REHex::ToolDock::CreateTool(const std::string &name, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
{
    // Find the tool's registration
    const ToolPanelRegistration *tpr = ToolPanelRegistry::by_name(name);
    
    // Determine which notebook to add it to based on shape
    ToolNotebook *target_notebook = NULL;
    
    if(tpr->shape == ToolPanel::TPS_TALL)
    {
        if(m_right_notebook->GetPageCount() > 0 || m_left_notebook->GetPageCount() == 0)
        {
            target_notebook = m_right_notebook;
        }
        else{
            target_notebook = m_left_notebook;
        }
    }
    else if(tpr->shape == ToolPanel::TPS_WIDE)
    {
        // Similar logic for wide panels...
    }
    
    // Create the tool and add it to the notebook
    tool = tpr->factory(target_notebook, document, document_ctrl);
    target_notebook->AddPage(tool, tool->label(), true);
}
```

Sources:
- [src/ToolDock.cpp:140-187]()

### Event Handling

Tool panels respond to events from the document, such as cursor updates or data modifications, to update their displays.

```cpp
void REHex::Disassemble::OnCursorUpdate(CursorUpdateEvent &event)
{
    update();
    
    /* Continue propogation. */
    event.Skip();
}

void REHex::Disassemble::OnDataModified(OffsetLengthEvent &event)
{
    update();
    
    /* Continue propogation. */
    event.Skip();
}
```

Sources:
- [src/disassemble.cpp:400-421]()
- [src/CommentTree.cpp:271-276]()
- [src/decodepanel.cpp:423-431]()

---

# Page: Document Display

# Document Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BasicDataTypes.cpp](src/BasicDataTypes.cpp)
- [src/BasicDataTypes.hpp](src/BasicDataTypes.hpp)
- [src/DataType.cpp](src/DataType.cpp)
- [src/DataType.hpp](src/DataType.hpp)
- [src/DisassemblyRegion.cpp](src/DisassemblyRegion.cpp)
- [src/DisassemblyRegion.hpp](src/DisassemblyRegion.hpp)
- [src/DocumentCtrl.cpp](src/DocumentCtrl.cpp)
- [src/DocumentCtrl.hpp](src/DocumentCtrl.hpp)
- [tests/DisassemblyRegion.cpp](tests/DisassemblyRegion.cpp)
- [tests/DocumentCtrl.cpp](tests/DocumentCtrl.cpp)

</details>



The DocumentCtrl component is the core rendering engine responsible for displaying and interacting with binary data in the REHex hex editor. It handles everything from rendering hexadecimal and ASCII representations of data to managing cursor positioning, selections, scrolling, and specialized data visualizations.

This page focuses specifically on how binary data is rendered and displayed in REHex's main editor view. For information about tool panels and docking, see [Tool Panels](#3.2).

## Architecture Overview

The Document Display system centers around the `DocumentCtrl` class, which is a custom wxWidgets control that visualizes and manages interactions with binary data.

```mermaid
graph TD
    subgraph "DocumentCtrl System"
        DocumentCtrl["DocumentCtrl"]
        Region["Region"]
        GenericDataRegion["GenericDataRegion"]
        DataRegion["DataRegion"]
        SpecializedRegions["Specialized Regions"]
        DataTypeRegion["DataTypeRegion"]
        DisassemblyRegion["DisassemblyRegion"]
        CommentRegion["CommentRegion"]
    end
    
    subgraph "Data Sources"
        Document["Document"]
        Buffer["Buffer"]
        ByteRangeSet["ByteRangeSet"]
        DataTypes["DataTypes"]
    end
    
    subgraph "Display Components"
        BPL["Bytes Per Line"]
        BPG["Bytes Per Group"]
        OffsetColumn["Offset Column"]
        AsciiColumn["ASCII Column"]
        Highlighting["Highlighting"]
    end
    
    subgraph "User Interaction"
        Cursor["Cursor Position/State"]
        Selection["Selection"]
        Scrolling["Scrolling"]
        EventHandling["Event Handling"]
    end
    
    DocumentCtrl --> Region
    Region --> GenericDataRegion
    Region --> CommentRegion
    GenericDataRegion --> DataRegion
    GenericDataRegion --> SpecializedRegions
    SpecializedRegions --> DataTypeRegion
    SpecializedRegions --> DisassemblyRegion
    
    DocumentCtrl --> Document
    Document --> Buffer
    Document --> ByteRangeSet
    Document --> DataTypes
    
    DocumentCtrl --> BPL
    DocumentCtrl --> BPG
    DocumentCtrl --> OffsetColumn
    DocumentCtrl --> AsciiColumn
    DocumentCtrl --> Highlighting
    
    DocumentCtrl --> Cursor
    DocumentCtrl --> Selection
    DocumentCtrl --> Scrolling
    DocumentCtrl --> EventHandling
```

Sources: [src/DocumentCtrl.hpp:50-966](), [src/DocumentCtrl.cpp:79-110]()

## Region System

The DocumentCtrl uses a region-based rendering approach where different types of content are handled by specialized region classes. The region system is hierarchical with base classes providing common functionality and derived classes implementing specific rendering behaviors.

```mermaid
classDiagram
    class Region {
        +y_offset: int64_t
        +y_lines: int64_t
        +indent_depth: int
        +indent_final: int
        +indent_offset: BitOffset
        +indent_length: BitOffset
        +calc_width(DocumentCtrl): int
        +calc_height(DocumentCtrl): void
        +draw(DocumentCtrl, wxDC, x, y): void
        +check(): unsigned int
    }
    
    class GenericDataRegion {
        +d_offset: BitOffset
        +d_length: BitOffset
        +virt_offset: BitOffset
        +offset_at_xy(): pair<BitOffset,ScreenArea>
        +offset_near_xy(): pair<BitOffset,ScreenArea>
        +cursor_left_from(): BitOffset
        +cursor_right_from(): BitOffset
        +cursor_up_from(): BitOffset
        +cursor_down_from(): BitOffset
        +cursor_home_from(): BitOffset
        +cursor_end_from(): BitOffset
        +screen_areas_at_offset(): ScreenArea
    }
    
    class DataRegion {
        +offset_text_x: int
        +hex_text_x: int
        +ascii_text_x: int
        +bytes_per_line_actual: unsigned int
        +first_line_pad_bytes: unsigned int
        +highlight_at_off(): Highlight
    }
    
    class CommentRegion {
        +c_offset: BitOffset
        +c_length: BitOffset
        +c_text: wxString
        +truncate: bool
    }
    
    class DisassemblyRegion {
        +offset_text_x: int
        +hex_text_x: int
        +code_text_x: int
        +ascii_text_x: int
        +arch: cs_arch
        +disassembler: size_t
    }
    
    class DataTypeRegion {
        +type_label: string
    }
    
    Region <|-- GenericDataRegion
    Region <|-- CommentRegion
    GenericDataRegion <|-- DataRegion
    GenericDataRegion <|-- DisassemblyRegion
    GenericDataRegion <|-- DataTypeRegion
    DataTypeRegion <|-- NumericDataTypeRegion
```

Sources: [src/DocumentCtrl.hpp:66-97](), [src/DocumentCtrl.hpp:170-196](), [src/DocumentCtrl.hpp:327-382](), [src/DocumentCtrl.hpp:393-409](), [src/DisassemblyRegion.hpp:37-161](), [src/BasicDataTypes.hpp:37-80]()

## Rendering Process

The DocumentCtrl rendering system follows a multi-step process to determine what and how to display binary data. The rendering is handled primarily through the `OnPaint` event handler.

```mermaid
flowchart TD
    Start["OnPaint Event"] --> SetupDC["Set up buffered DC"]
    SetupDC --> FindFirstVisibleRegion["Find the region containing\nthe first visible line"]
    FindFirstVisibleRegion --> IterateVisibleRegions["Iterate over visible regions"]
    
    IterateVisibleRegions --> DrawRegion["Draw each region\n- Call region->draw()"]
    DrawRegion --> ProcessRegions["Process regions\n- Check for state changes"]
    
    ProcessRegions --> |"Width Change"| HandleWidthChange["Recalculate widths"]
    ProcessRegions --> |"Height Change"| HandleHeightChange["Recalculate heights"]
    ProcessRegions --> |"Needs redraw"| ScheduleRedraw["Schedule redraw"]
    
    HandleWidthChange --> UpdateScrollbars["Update scrollbars"]
    HandleHeightChange --> UpdateScrollbars
    UpdateScrollbars --> RefreshView["Refresh view"]
    
    ScheduleRedraw --> RefreshView
    RefreshView --> End["End paint event"]
```

Sources: [src/DocumentCtrl.cpp:764-826]()

## Screen Layout and Coordinate Systems

DocumentCtrl manages multiple coordinate systems and layout components. Here's a visualization of the screen layout and how different elements are arranged:

```mermaid
graph LR
    subgraph "DocumentCtrl View"
        subgraph "Offset Column"
            Offsets["Offsets\n(Decimal or Hex)"]
        end
        
        subgraph "Hex View Area"
            HexBytes["Hex Bytes\n(Grouped by bytes_per_group)"]
        end
        
        subgraph "ASCII View Area"
            ASCIIChars["ASCII Characters"]
        end
        
        Separator1["|"]
        Separator2["|"]
        
        Offsets --- Separator1
        Separator1 --- HexBytes
        HexBytes --- Separator2
        Separator2 --- ASCIIChars
    end
```

```mermaid
graph TB
    subgraph "Coordinate Systems"
        xpx["X-coordinate (pixels)"]
        ypx["Y-coordinate (pixels)"]
        ylines["Y-coordinate (lines)"]
        
        fileoffset["File Offset (bytes/bits)"]
        virtoffset["Virtual Offset"]
        
        regionoffset["Region-relative Offset"]
        
        xpx --> |"hf_char_width()"| column["Column"]
        ypx --> |"/ hf_height"| ylines
        
        ylines --> |"region_by_y_offset()"| region["Region"]
        region --> |"d_offset"| fileoffset
        
        fileoffset --> |"region_offset_to_virt()"| virtoffset
        fileoffset --> |"- region->d_offset"| regionoffset
    end
```

Sources: [src/DocumentCtrl.cpp:918-986](), [src/DocumentCtrl.hpp:642-685]()

## Key Display Settings

DocumentCtrl supports several display settings that control how data is visualized. These settings can be configured programmatically or through the user interface.

| Setting | Description | Method |
|---------|-------------|--------|
| Bytes per line | Number of bytes shown on each line. Can be fixed or automatically determined by available width. | `get_bytes_per_line()`, `set_bytes_per_line()` |
| Bytes per group | Number of bytes grouped together in the hex display | `get_bytes_per_group()`, `set_bytes_per_group()` |
| Show offsets | Whether to display the offset column | `get_show_offsets()`, `set_show_offsets()` |
| Offset display base | Hexadecimal or decimal representation of offsets | `get_offset_display_base()`, `set_offset_display_base()` |
| Show ASCII | Whether to display the ASCII column | `get_show_ascii()`, `set_show_ascii()` |
| Highlight selection match | Whether to highlight bytes that match the current selection | `get_highlight_selection_match()`, `set_highlight_selection_match()` |
| Byte color map | Custom coloring for specific byte values | `get_byte_colour_map()`, `set_byte_colour_map()` |

Sources: [src/DocumentCtrl.hpp:424-450](), [src/DocumentCtrl.cpp:218-302]()

## Cursor and Selection Management

The DocumentCtrl manages cursor positioning and data selection, with support for multiple cursor states and selection spanning multiple regions.

```mermaid
stateDiagram-v2
    [*] --> HexView: Initial state
    
    state "Cursor States" as CursorStates {
        HexView: CSTATE_HEX
        ASCIIView: CSTATE_ASCII
        SpecialView: CSTATE_SPECIAL
    }
    
    HexView --> ASCIIView: Tab
    ASCIIView --> SpecialView: Tab (if available)
    SpecialView --> HexView: Tab
    
    ASCIIView --> HexView: Tab+Shift
    SpecialView --> ASCIIView: Tab+Shift (if ASCII available)
    HexView --> SpecialView: Tab+Shift (if available)
    
    CursorStates --> CursorNavigation: Arrow keys
    
    state "Cursor Navigation" as CursorNavigation {
        Left: cursor_left_from()
        Right: cursor_right_from()
        Up: cursor_up_from()
        Down: cursor_down_from()
        Home: cursor_home_from()
        End: cursor_end_from()
    }
    
    CursorNavigation --> [*]
```

Sources: [src/DocumentCtrl.hpp:452-467](), [src/DocumentCtrl.cpp:304-495](), [src/DocumentCtrl.cpp:597-669]()

## Selection System

DocumentCtrl implements a versatile selection system that supports:

1. Selecting ranges of bytes
2. Discontinuous selections across multiple regions
3. Clipboard operations on selections
4. Selection expansion and contraction
5. Selection highlighting with configurable styles

The selection system is built around tracking a selection start and end point, plus methods to translate these into actual byte ranges that respect the document's region structure.

```mermaid
flowchart TD
    Selection["Selection (selection_begin, selection_end)"] 
    
    Selection --> IsContinuous{"Is selection\ncontinuous?"}
    IsContinuous --> |Yes| ContinuousRange["Return single range\n(get_selection_linear())"]
    IsContinuous --> |No| ExpandAcrossRegions["Expand across regions\n(region_range_expand())"]
    
    ExpandAcrossRegions --> OrderedRangeSet["Return OrderedBitRangeSet\n(get_selection_ranges())"]
    
    Selection --> RegionSpecific["Get region-specific selection\n(get_selection_in_region())"]
```

Sources: [src/DocumentCtrl.hpp:476-517](), [src/DocumentCtrl.cpp:596-717]()

## Scrolling and Viewport Management

DocumentCtrl implements a sophisticated scrolling system with linked scrolling capabilities, scroll history, and viewport management to ensure that relevant data is visible.

```mermaid
flowchart TD
    ScrollEvent["Scroll Event\n(OnScroll)"] --> Direction{"Direction?"}
    Direction --> |"Vertical"| VertScroll["Update scroll_yoff"]
    Direction --> |"Horizontal"| HorizScroll["Update scroll_xoff"]
    
    VertScroll --> UpdateVertScrollPosition["_update_vscroll_pos()"]
    UpdateVertScrollPosition --> LinkedScroll["Update linked DocumentCtrls\n(if any)"]
    UpdateVertScrollPosition --> SavePosition["save_scroll_position()"]
    UpdateVertScrollPosition --> RefreshView["Refresh()"]
    
    HorizScroll --> UpdateHorizScrollPosition["SetScrollPos()"]
    UpdateHorizScrollPosition --> RefreshView
    
    MakeVisible["_make_byte_visible()\nor _make_line_visible()"] --> GetFuzzyPos["get_scroll_position_fuzzy()"]
    GetFuzzyPos --> SetFuzzyPos["set_scroll_position_fuzzy()"]
    SetFuzzyPos --> VertScroll
```

Sources: [src/DocumentCtrl.hpp:605-617](), [src/DocumentCtrl.cpp:1000-1270](), [src/DocumentCtrl.cpp:1271-1374]()

## Region Management and Layout

DocumentCtrl manages a collection of regions that represent different types of content. The layout system is responsible for positioning these regions, calculating their dimensions, and ensuring they're drawn correctly.

```mermaid
flowchart TB
    DocumentCtrl["DocumentCtrl\n- regions: vector<Region*>\n- data_regions: vector<GenericDataRegion*>"] 
    
    DocumentCtrl --> RegionLayout["Region Layout"]
    RegionLayout --> CalcWidth["Calculate region widths\n- offset_column_width\n- hex layout\n- ascii layout"]
    RegionLayout --> CalcHeight["Calculate region heights"]
    RegionLayout --> CalcOffsets["Calculate y_offset for each region"]
    
    DocumentCtrl --> RegionOps["Region Operations"]
    RegionOps --> FindRegion["Find region by position/offset\n- region_by_y_offset()\n- data_region_by_offset()"]
    RegionOps --> ReplaceRegions["replace_all_regions()"]
    RegionOps --> RegionDrawing["region->draw()"]
    RegionOps --> RegionProcessing["region->check()"]
```

Sources: [src/DocumentCtrl.hpp:527-533](), [src/DocumentCtrl.cpp:871-986]()

## Hex Editor Interactions

The DocumentCtrl implements a variety of user interactions typical of hex editors, with some REHex-specific extensions:

1. **Editing Operations**:
   - Insert mode (inserting new bytes) vs. Overwrite mode (replacing existing bytes)
   - Cursor positioning within hex or ASCII views
   - Copy and paste operations with format awareness

2. **View Customization**:
   - Adjustable font size
   - Customizable bytes per line and grouping
   - Optional display columns (offsets, ASCII)

3. **Navigation Features**:
   - Cursor history (backward/forward navigation)
   - Region-aware cursor movement
   - Making specific bytes visible in the viewport

4. **Selection Operations**:
   - Mouse and keyboard selection
   - Discontinuous selections across regions
   - Clipboard operations on selections

Sources: [src/DocumentCtrl.cpp:467-546](), [src/DocumentCtrl.cpp:627-758](), [src/DocumentCtrl.cpp:1731-2088]()

## Specialized Data Regions

DocumentCtrl supports specialized region types for visualizing different kinds of data. These regions provide appropriate visualization and interaction methods for their data types.

### Disassembly Region

The DisassemblyRegion provides an assembly language view of binary data using the Capstone disassembly engine.

| Feature | Description |
|---------|-------------|
| Architecture support | Multiple CPU architectures via Capstone |
| Syntax options | Intel or AT&T syntax for x86 |
| Incremental processing | Background processing of disassembly |
| Instruction navigation | Instruction-aware cursor movement |
| Integrated hex view | Shows both hex bytes and disassembled code |

Sources: [src/DisassemblyRegion.hpp:37-161](), [src/DisassemblyRegion.cpp:36-599]()

### Data Type Regions

The DataTypeRegion classes provide specialized views for different data types, with appropriate formatting and editing capabilities.

| Data Type | Description |
|-----------|-------------|
| Numeric Types | Various integer and floating-point formats |
| Endianness | Support for both little and big-endian formats |
| Bit-level Types | Support for data types at the bit level |
| Custom Display | Specialized formatting for each type |
| Type-aware Editing | Value parsing appropriate to type |

Sources: [src/BasicDataTypes.hpp:37-80](), [src/BasicDataTypes.cpp:38-301](), [src/DataType.hpp:117-186]()

## Event Handling

DocumentCtrl handles various events to manage user interactions with the hex editor view:

| Event | Handler | Purpose |
|-------|---------|---------|
| EVT_PAINT | OnPaint | Drawing the document view |
| EVT_SIZE | OnSize | Handling window resizing |
| EVT_SCROLLWIN | OnScroll | Handling scrollbar interactions |
| EVT_MOUSEWHEEL | OnWheel | Handling mouse wheel scrolling |
| EVT_CHAR | OnChar | Handling keyboard input |
| EVT_LEFT_DOWN | OnLeftDown | Handling left mouse button press |
| EVT_MOTION | OnMotion | Handling mouse movement |
| EVT_TIMER | OnRedrawCursor | Blinking cursor |
| EVT_IDLE | OnIdle | Background processing |

Sources: [src/DocumentCtrl.cpp:58-72](), [src/DocumentCtrl.cpp:764-1430](), [src/DocumentCtrl.cpp:1731-2088]()

## Integration with REHex

DocumentCtrl integrates with other REHex components to provide a complete hex editing experience:

1. **Document System**: Reads and modifies data through the Document and Buffer classes
2. **Tool System**: Provides data to tool panels through shared document pointers
3. **Event System**: Fires events when the selection, cursor, or view changes
4. **Plugin System**: Supports custom region types and data visualizations
5. **Data Type System**: Integrates with the data type registry for specialized data visualization

Sources: [src/DocumentCtrl.hpp:630-646](), [src/DocumentCtrl.cpp:79-110](), [src/DocumentCtrl.cpp:639-669]()

---

# Page: Tool Panels

# Tool Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CommentTree.cpp](src/CommentTree.cpp)
- [src/CommentTree.hpp](src/CommentTree.hpp)
- [src/DataHistogramAccumulator.hpp](src/DataHistogramAccumulator.hpp)
- [src/DataHistogramPanel.cpp](src/DataHistogramPanel.cpp)
- [src/DataHistogramPanel.hpp](src/DataHistogramPanel.hpp)
- [src/MultiSplitter.cpp](src/MultiSplitter.cpp)
- [src/MultiSplitter.hpp](src/MultiSplitter.hpp)
- [src/ToolDock.cpp](src/ToolDock.cpp)
- [src/ToolDock.hpp](src/ToolDock.hpp)
- [src/ToolPanel.cpp](src/ToolPanel.cpp)
- [src/ToolPanel.hpp](src/ToolPanel.hpp)
- [src/decodepanel.cpp](src/decodepanel.cpp)
- [src/decodepanel.hpp](src/decodepanel.hpp)
- [src/disassemble.cpp](src/disassemble.cpp)
- [src/disassemble.hpp](src/disassemble.hpp)
- [tests/CommentTree.cpp](tests/CommentTree.cpp)
- [tests/DataHistogramAccumulator.cpp](tests/DataHistogramAccumulator.cpp)
- [tests/MultiSplitter.cpp](tests/MultiSplitter.cpp)

</details>



Tool Panels in REHex provide specialized functionality to assist with reverse engineering tasks. This page explains the architecture, functionality, and implementation of the Tool Panels system, including how panels are created, managed, docked, and arranged in the user interface.

For information about the Document System that tool panels operate on, see [Document System](#2.1).

## Core Architecture

The Tool Panels system consists of several key components that work together to provide a flexible and user-friendly interface for various specialized tools.

```mermaid
classDiagram
    class ToolPanel {
        +name(): string
        +label(): string
        +shape(): Shape
        +save_state(wxConfig*): void
        +load_state(wxConfig*): void
        +update(): void
        +set_visible(bool): void
        #is_visible: bool
    }

    class ToolPanelRegistry {
        +begin(): iterator
        +end(): iterator
        +by_name(string): ToolPanelRegistration*
        -registrations: map
    }

    class ToolPanelRegistration {
        +name: string
        +label: string
        +shape: Shape
        +factory: function
    }

    class ToolDock {
        +AddMainPanel(wxWindow*): void
        +CreateTool(string, doc, ctrl): void
        +DestroyTool(string): void
        +ToolExists(string): bool
        +SaveTools(wxConfig*): void
        +LoadTools(wxConfig*, doc, ctrl): void
        +HideFrames(): void
        +UnhideFrames(): void
    }

    class ConcreteToolPanels {
        +Disassemble
        +CommentTree
        +DecodePanel
        +DataHistogramPanel
    }

    ToolPanel <.. ConcreteToolPanels
    ToolPanelRegistration --> ToolPanelRegistry
    ToolDock --> ToolPanel
    ToolDock --> ToolPanelRegistry
```

Sources: [src/ToolPanel.hpp](). [src/ToolDock.hpp](). [src/disassemble.hpp](). [src/CommentTree.hpp](). [src/decodepanel.hpp](). [src/DataHistogramPanel.hpp]().

### ToolPanel Base Class

The `ToolPanel` class serves as the base for all specialized tool panels. It inherits from wxPanel and defines the interface that all tool implementations must provide:

| Method | Purpose |
|--------|---------|
| `name()` | Returns a unique string identifier for the tool |
| `label()` | Returns the user-visible display name |
| `shape()` | Returns preferred panel orientation (TPS_TALL or TPS_WIDE) |
| `save_state()` | Saves panel configuration to a wxConfig |
| `load_state()` | Restores panel configuration from a wxConfig |
| `update()` | Updates panel contents when needed |

The base class also manages a visibility flag that derived classes can check to avoid unnecessary processing when the panel is not visible.

Sources: [src/ToolPanel.hpp:35-113](). [src/ToolPanel.cpp:23-38]().

### Registration System

Tool panels are registered with the system using the `ToolPanelRegistration` class, which stores metadata about each tool and a factory function to create instances of it:

```mermaid
flowchart LR
    A["Tool Implementation"] --> B["Static Registration"]
    B --> C["ToolPanelRegistry"]
    D["MainWindow"] --> E["Menu Creation"]
    C --> E
    E --> F["User Selection"]
    F --> G["Tool Creation"]
    G --> H["ToolDock.CreateTool()"]
```

Registration is typically done with a static global object:

```
static REHex::ToolPanelRegistration tpr("Disassemble", "Disassembly", 
    REHex::ToolPanel::TPS_TALL, &Disassemble_factory);
```

The registration includes:
- Internal name (used for saving/loading)
- Display label
- Preferred shape (tall or wide)
- Factory function that creates instances

Sources: [src/ToolPanel.hpp:115-168](). [src/ToolPanel.cpp:40-94](). [src/disassemble.cpp:35-40]().

### Docking System

The `ToolDock` class manages the arrangement and placement of tool panels. It inherits from `MultiSplitter` and provides a sophisticated docking system:

```mermaid
classDiagram
    class MultiSplitter {
        +AddFirst(window): void
        +AddLeftOf(window, base): void
        +AddRightOf(window, base): void
        +AddAbove(window, base): void
        +AddBelow(window, base): void
    }
    
    class ToolDock {
        -m_left_notebook: ToolNotebook
        -m_right_notebook: ToolNotebook
        -m_top_notebook: ToolNotebook
        -m_bottom_notebook: ToolNotebook
        -m_frames: list~ToolFrame*~
        +CreateTool(name, doc, ctrl): void
        +DestroyTool(name): void
    }
    
    class ToolNotebook {
        +AddPage(page, text): bool
        +RemovePage(page): bool
        +UpdateToolVisibility(): void
    }
    
    class ToolFrame {
        +AdoptTool(tool): void
        +RemoveTool(tool): void
        +GetTools(): vector~ToolPanel*~
    }
    
    MultiSplitter <|-- ToolDock
    ToolDock *-- ToolNotebook
    ToolDock *-- ToolFrame
```

The docking system includes:
- Four `ToolNotebook` instances (left, right, top, bottom) for tabbed tools
- `ToolFrame` for detached/floating tool windows
- Drag-and-drop support for rearranging tools
- Visual feedback during docking operations

Sources: [src/ToolDock.hpp:40-293](). [src/ToolDock.cpp:44-1445]().

## Standard Tool Panels

REHex includes several built-in tool panels that provide specific functionality for binary analysis.

### Disassembler

The `Disassemble` panel shows assembly code at the current cursor position:

```mermaid
flowchart TD
    A["Document Cursor Position"] --> B["Read Bytes"]
    B --> C["Capstone Disassembler"]
    C --> D["Architecture Selection"]
    D --> E["Assembly Display"]
    F["DocumentCtrl"] --> |"Cursor Update Event"| G["Refresh Disassembly"]
```

Key features:
- Supports multiple CPU architectures (x86, ARM, MIPS, etc.)
- Dynamic disassembly based on cursor position
- Highlights the current instruction
- Assembly syntax options (Intel/AT&T for x86)

Sources: [src/disassemble.hpp:37-79](). [src/disassemble.cpp:35-441]().

### Comments Browser

The `CommentTree` panel shows a hierarchical view of all comments in the document:

```mermaid
flowchart TD
    A["Document Comments"] --> B["CommentTreeModel"]
    B --> C["wxDataViewCtrl Display"]
    D["Filter Textbox"] --> E["Filter Comments"]
    C --> F["Context Menu"]
    F --> G["Jump to Offset"]
    F --> H["Edit Comment"]
    F --> I["Copy Comment"]
```

Key features:
- Tree view of hierarchical comments
- Text filtering
- Context menu for common operations
- Navigation to comment locations
- Incremental loading for large documents

Sources: [src/CommentTree.hpp:54-179](). [src/CommentTree.cpp:36-895]().

### Value Decoder

The `DecodePanel` interprets bytes at the cursor position as different data types:

```mermaid
flowchart TD
    A["Document Cursor Position"] --> B["Read Bytes"]
    B --> C["Endianness Selection"]
    C --> D["8-bit Values"]
    C --> E["16-bit Values"]
    C --> F["32-bit Values"]
    C --> G["64-bit Values"]
    C --> H["Floating Point"]
    I["Cursor Movement"] --> |"Update"| B
```

Key features:
- Decodes as integers and floating-point values
- Supports 8/16/32/64-bit sizes
- Shows signed/unsigned decimal, hex, and octal formats
- Configurable endianness (big/little)
- Interactive selection of bytes when clicking on values

Sources: [src/decodepanel.hpp:35-97](). [src/decodepanel.cpp:34-893]().

### Data Histogram

The `DataHistogramPanel` visualizes the distribution of byte values:

```mermaid
flowchart TD
    A["Document Range"] --> B["DataHistogramAccumulator"]
    B --> C["Calculate Distribution"]
    C --> D["Chart Visualization"]
    D --> E["Zoom Controls"]
    D --> F["Click to Search"]
    G["Range Selection"] --> A
```

Key features:
- Shows distribution of values in a selected range
- Supports zooming and panning
- Interactive bucket selection for searching
- Asynchronous processing with progress indicator
- Customizable data range

Sources: [src/DataHistogramPanel.hpp:42-113](). [src/DataHistogramPanel.cpp:39-768]().

## Docking System Implementation

The ToolDock system provides a flexible interface for arranging tool panels:

```mermaid
flowchart TD
    A["ToolDock"] --> B["Left Notebook"]
    A --> C["Right Notebook"]
    A --> D["Top Notebook"]
    A --> E["Bottom Notebook"]
    A --> F["Floating Frames"]
    G["Document Ctrl"] --> |"Main Panel"| A
    H["Tool Creation"] --> I["Choose Notebook"]
    I --> J["Based on Tool Shape"]
    K["Drag Tab"] --> L["Detach/Dock"]
```

### Tool Creation and Management

When a tool is created:
1. The factory function creates an instance of the tool panel
2. The tool is added to an appropriate notebook based on its shape
3. The notebook ensures the tool's visibility is properly managed
4. The tool receives document and document control references

Sources: [src/ToolDock.cpp:140-187](). [src/ToolDock.hpp:48-51]().

### Drag and Drop

The docking system supports drag and drop operations:

1. Mouse down on a tab initiates potential drag
2. Mouse movement beyond threshold begins drag
3. Visual feedback shows possible dock locations
4. Mouse up completes the operation:
   - Drop on dock site → move to notebook
   - Drop elsewhere → create floating frame

Sources: [src/ToolDock.cpp:855-1092](). [src/ToolDock.hpp:85-147]().

### State Persistence

Tool panels and their arrangement are saved and restored:

```mermaid
flowchart TD
    A["ToolDock.SaveTools()"] --> B["Save Notebook Contents"]
    B --> C["Save Tool Positions"]
    C --> D["Save Floating Frames"]
    E["ToolDock.LoadTools()"] --> F["Create Tools"]
    F --> G["Restore Layout"]
    G --> H["Load Tool States"]
```

Each tool panel implements `save_state()` and `load_state()` to persist its specific configuration.

Sources: [src/ToolDock.cpp:220-465](). [src/ToolDock.hpp:52-63]().

## Tool Panel Lifecycle

Tool panels follow this general lifecycle:

1. **Registration** - Static registration makes tools available
2. **Creation** - User action or config loading creates tool
3. **Initialization** - Tool receives document and subscribes to events
4. **Updates** - Tool responds to document changes and user interaction
5. **State Management** - Configuration is saved/loaded
6. **Destruction** - User closes tool or application exits

Each tool panel typically binds to relevant document events to stay synchronized with the document state.

Sources: [src/disassemble.cpp:148-184](). [src/CommentTree.cpp:63-117](). [src/decodepanel.cpp:51-140]().

## Implementation Notes

- Tool panels receive `SharedDocumentPointer` to ensure proper reference counting
- The `is_visible` flag helps avoid unnecessary processing when panels are not visible
- The MultiSplitter base class handles the complex layout management
- Drag borders can be customized for better usability on different platforms

This modular architecture makes it straightforward to add new tool panels to extend the functionality of REHex.

Sources: [src/ToolPanel.hpp:102-113](). [src/ToolDock.cpp:100-114]().

---

# Page: File Comparison

# File Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DiffWindow.cpp](src/DiffWindow.cpp)
- [src/DiffWindow.hpp](src/DiffWindow.hpp)
- [tests/DiffWindow.cpp](tests/DiffWindow.cpp)

</details>



The REHex File Comparison system provides functionality for visually comparing multiple binary files or selections within files. It highlights differences between data sources, allows navigation between differences, and maintains synchronization when data is modified. This feature is implemented as a separate window that displays files side-by-side with visual highlighting of differences.

## Architecture Overview

The File Comparison system is based on the `DiffWindow` class which manages a collection of data ranges that are compared against each other.

**Diagram: File Comparison System Architecture**

```mermaid
graph TD
    subgraph "DiffWindow Components"
        DW["DiffWindow"]
        Ranges["Ranges Collection"]
        ByteRangeSets["ByteRangeSets"]
        DiffDataRegion["DiffDataRegion"]
        MessageRegion["MessageRegion"]
    end
    
    subgraph "Document Interaction"
        DocCtrls["DocumentCtrl instances"]
        Documents["Document objects"]
        Events["Document Events"]
    end
    
    subgraph "UI Components"
        Toolbar["Toolbar"]
        SplitView["Split Views"]
        Notebooks["Notebooks"]
        StatusBar["Status Bar"]
    end
    
    DW --> Ranges
    DW --> ByteRangeSets
    DW --> Toolbar
    DW --> SplitView
    DW --> StatusBar
    
    Ranges --> DocCtrls
    DocCtrls --> Documents
    Documents --> Events
    Events --> DW
    
    DocCtrls --> DiffDataRegion
    DocCtrls --> MessageRegion
    
    class DW,DocCtrls,Documents highlight
```

Sources: [src/DiffWindow.hpp:42-82](), [src/DiffWindow.cpp:81-189]()

### Core Classes

The file comparison system consists of several key classes:

- **DiffWindow**: Main window containing the comparison UI
- **Range**: Inner class representing a range of data to compare
- **DiffDataRegion**: Specialized region that displays data with difference highlighting
- **MessageRegion**: Region that displays messages (e.g., for folded identical sections)
- **InvisibleDataRegion**: Utility region for maintaining valid document state

**Diagram: Class Relationships**

```mermaid
classDiagram
    DiffWindow *-- "0..*" Range
    DiffWindow *-- ByteRangeSet
    DiffWindow *-- wxTimer
    
    Range *-- SharedDocumentPointer
    Range *-- DocumentCtrl
    Range *-- wxSplitterWindow
    Range *-- wxAuiNotebook
    
    class DiffWindow {
        -list~Range~ ranges
        -ByteRangeSet offsets_pending
        -ByteRangeSet offsets_different
        -off_t relative_cursor_pos
        -bool enable_folding
        +add_range()
        +remove_range()
        +process_now()
        +goto_prev_difference()
        +goto_next_difference()
    }
    
    class Range {
        +SharedDocumentPointer doc
        +DocumentCtrl* doc_ctrl
        +off_t offset
        +off_t length
    }
    
    class DocumentCtrl {
        <<from DocumentCtrl>>
    }
```

Sources: [src/DiffWindow.hpp:42-151]()

## User Interface

The DiffWindow provides a comprehensive interface for comparing binary data.

**Diagram: User Interface Components**

```mermaid
graph TB
    subgraph "DiffWindow"
        Toolbar["Toolbar<br>(Show offsets, ASCII, Fold, Navigation)"]
        SplitView["Split View Container"]
        StatusBar["Status Bar<br>(Progress indicator)"]
        
        subgraph "File View 1"
            Notebook1["Notebook"]
            DocCtrl1["DocumentCtrl"]
        end
        
        subgraph "File View 2"
            Notebook2["Notebook"]
            DocCtrl2["DocumentCtrl"]
        end
    end
    
    Toolbar --> SplitView
    SplitView --> Notebook1
    SplitView --> Notebook2
    Notebook1 --> DocCtrl1
    Notebook2 --> DocCtrl2
```

Sources: [src/DiffWindow.cpp:103-157](), [src/DiffWindow.cpp:820-822]()

### Toolbar Controls

The DiffWindow toolbar includes several controls for adjusting the comparison view:

- **Show Offsets**: Toggles the display of offset addresses
- **Show ASCII**: Toggles the display of ASCII character representations
- **Fold/Collapse Matches**: Toggles collapsing of identical sections to focus on differences
- **Previous/Next Difference**: Buttons to navigate between differences

Sources: [src/DiffWindow.cpp:104-118](), [src/DiffWindow.cpp:1440-1483]()

## Difference Detection

The comparison system processes data incrementally to identify differences between files or data ranges.

### Processing Mechanism

1. The system maintains two `ByteRangeSet` objects:
   - `offsets_pending`: Tracks regions that still need to be processed
   - `offsets_different`: Tracks regions where differences have been found

2. Processing occurs in these scenarios:
   - During idle time (background processing)
   - When searching for next/previous differences
   - When visible areas need to be rendered

3. The `process_now` method compares data between ranges and updates the tracking sets.

**Diagram: Difference Processing Flow**

```mermaid
flowchart TD
    Start["Start comparison"] --> Init["Initialize with all<br>offsets pending"]
    Init --> IdleProc["Process during<br>idle time"]
    IdleProc --> Compare["Compare data chunks<br>between files"]
    Compare --> |"Differences found"| Mark["Mark differences in<br>offsets_different"]
    Compare --> |"Processing complete"| Clear["Clear from<br>offsets_pending"]
    Mark --> Update["Schedule UI update"]
    Clear --> Check["Check if more<br>processing needed"]
    Check --> |"Yes"| IdleProc
    Check --> |"No"| Done["Complete"]
    Update --> Check
```

Sources: [src/DiffWindow.cpp:616-705](), [src/DiffWindow.cpp:840-1043]()

## Folding/Collapsing Identical Data

To improve readability, the system can collapse long sequences of identical data.

### How Folding Works

1. When folding is enabled, identical regions are replaced with a message (e.g., "[ 128 identical bytes ]")
2. Only regions containing differences (or near differences) are shown as actual data
3. This allows users to focus on areas of interest

The folding behavior can be toggled using the toolbar button, which calls `set_folding()`.

Sources: [src/DiffWindow.cpp:439-443](), [src/DiffWindow.cpp:445-527](), [src/DiffWindow.cpp:1460-1473]()

## Navigating Between Differences

The system provides methods to navigate between detected differences using keyboard shortcuts or toolbar buttons.

### Navigation Methods

1. **Next Difference** (F6): Jumps to the next difference after the current cursor position
2. **Previous Difference** (Shift+F6): Jumps to the previous difference before the current cursor position

If differences haven't been fully calculated in the direction of navigation, a progress dialog is shown while the system searches for differences.

Sources: [src/DiffWindow.cpp:725-807](), [src/DiffWindow.cpp:1067-1076](), [src/DiffWindow.cpp:1474-1483]()

## Handling Document Modifications

The File Comparison system handles various document modification events and updates the comparison accordingly.

### Supported Modification Types

1. **Data Insert**: When data is inserted, range offsets are adjusted and differences recalculated
2. **Data Erase**: When data is erased, ranges are adjusted or removed if they become empty
3. **Data Overwrite**: When data is overwritten, differences are recalculated for the affected region

Each modification type has corresponding event handlers that update cursor positions, selections, and the comparison state.

**Diagram: Document Modification Flow**

```mermaid
flowchart TD
    Event["Document modification event"] --> Type{"Determine type"}
    Type -->|"Insert"| Insert["Update ranges affected<br>by insertion"]
    Type -->|"Erase"| Erase["Update ranges affected<br>by erasure"]
    Type -->|"Overwrite"| Overwrite["Mark areas to<br>reprocess"]
    
    Insert --> UpdateCursors["Update cursors<br>and selections"]
    Erase --> UpdateCursors
    Overwrite --> UpdateCursors
    
    UpdateCursors --> RecalcDiffs["Mark areas for<br>difference recalculation"]
    RecalcDiffs --> UpdateUI["Update UI"]
```

Sources: [src/DiffWindow.cpp:1096-1295]()

## Implementation Notes

### Synchronization Mechanisms

The DiffWindow maintains synchronization between all comparison views:

1. **Cursor Synchronization**: When the cursor moves in one view, all views update to the same relative position
2. **Scroll Synchronization**: Views are linked for synchronized scrolling
3. **Display Settings**: Offset display base, bytes per group, etc. are synchronized

Sources: [src/DiffWindow.cpp:599-614](), [src/DiffWindow.cpp:1331-1347]()

### Efficiency Considerations

To maintain responsiveness, the system:

1. Processes data incrementally during idle time
2. Limits the amount of data processed per idle event (MAX_COMPARE_DATA)
3. Uses a timer to batch UI updates
4. Calculates differences only for visible or requested regions when needed

Sources: [src/DiffWindow.cpp:840-1043](), [src/DiffWindow.cpp:1485-1504]()

## Adding and Removing Comparison Ranges

The system supports dynamically adding and removing files or data ranges for comparison.

### Range Management

- **add_range()**: Adds a new range to the comparison
- **remove_range()**: Removes a range from the comparison and updates the UI structure

When the last range is removed, the DiffWindow is automatically closed.

Sources: [src/DiffWindow.cpp:196-437]()

## User Interactions

The comparison view supports various user interactions:

1. **Context Menu**: Right-clicking on data shows a context menu with options:
   - Copy data
   - Copy offset (in hexadecimal or decimal)
   - Jump to the offset in the main window

2. **Keyboard Shortcuts**:
   - Ctrl+C: Copy selected data
   - F6: Next difference
   - Shift+F6: Previous difference

Sources: [src/DiffWindow.cpp:1052-1076](), [src/DiffWindow.cpp:1350-1437]()

## Summary

The File Comparison system in REHex provides a powerful way to visually compare binary data with a focus on usability. Its key strengths include incremental processing for responsiveness, synchronized views, intuitive navigation between differences, and robust handling of document modifications.

---

# Page: Search System

# Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/search.cpp](src/search.cpp)
- [src/search.hpp](src/search.hpp)

</details>



The REHex Search System provides functionality for finding specific patterns within binary files. This module implements several types of searches: text strings, byte sequences, and numeric values. Each search type is optimized for its specific data format while sharing a common infrastructure for range limitation, alignment, threading, and user interface.

## Architecture Overview

The search system is built around a base `Search` class which provides core functionality, with specialized subclasses for different search types.

```mermaid
classDiagram
    class Search {
        <<Abstract Base Class>>
        #SharedDocumentPointer doc
        #off_t range_begin, range_end
        #off_t align_to, align_from
        #std::atomic~off_t~ next_window_start
        #std::atomic~off_t~ match_found_at
        #SearchDirection search_direction
        +begin_search(range_begin, range_end, direction)
        +end_search()
        +test(data, data_size) abstract
        +test_max_window() abstract
        -thread_main(window_size, compare_size)
    }
    class Text {
        -std::string search_for
        -bool case_sensitive
        -CharacterEncoding* encoding
        +test(data, data_size)
        +test_max_window()
        +set_search_string(search_for)
    }
    class ByteSequence {
        -std::vector~unsigned char~ search_for
        +test(data, data_size)
        +test_max_window()
    }
    class Value {
        -std::list~std::vector~unsigned char~~ search_for
        -bool f32_enabled, f64_enabled
        -float f32_value, f32_epsilon
        -double f64_value, f64_epsilon
        +test(data, data_size)
        +test_max_window()
        +configure(value, formats, epsilon)
    }
    
    Search <|-- Text
    Search <|-- ByteSequence
    Search <|-- Value
```

Sources: [src/search.hpp:39-126](), [src/search.hpp:128-154](), [src/search.hpp:156-173](), [src/search.hpp:175-213]()

### Search Process Flow

The search system uses a window-based approach with multiple threads to efficiently search through large files.

```mermaid
flowchart TD
    Start["begin_search(range_begin, range_end, direction)"] --> InitThreads["Initialize search state\nSpawn worker threads"]
    InitThreads --> ShowProgress["Show progress dialog"]
    ShowProgress --> CheckStatus["Check search status\n(timer event)"]
    
    CheckStatus -- "No match found yet" --> UpdateProgress["Update progress bar"]
    UpdateProgress --> CheckStatus
    
    CheckStatus -- "Match found or search complete" --> EndSearch["end_search()\nJoin threads"]
    EndSearch --> SetCursor["Set cursor to match location\n(if found)"]
    
    subgraph "Worker Thread Logic"
        ThreadStart["thread_main()"] --> GetWindow["Get next window to search"]
        GetWindow --> ReadData["Read data from document"]
        ReadData --> TestWindow["Test window for matches"]
        TestWindow -- "Match found" --> SetResult["Set match_found_at atomically"]
        TestWindow -- "No match" --> GetWindow
    end
```

Sources: [src/search.cpp:222-275](), [src/search.cpp:505-582]()

## Search Types

The REHex search system provides three specialized search types, each tailored to specific kinds of data.

### Text Search

The Text Search allows finding string patterns in various character encodings, with support for case sensitivity.

**Key Features:**
- Support for multiple character encodings (ASCII, UTF-8, etc.)
- Case-sensitive or case-insensitive searching
- Unicode normalization for proper string comparison
- Optimized fast path for ASCII searches

**Implementation Notes:**
- Uses Unicode normalization (NFD form) for consistent character comparison
- Special fast path for ASCII text that's ~24x faster than the general case
- Can handle complex Unicode combining characters

Sources: [src/search.cpp:584-794](), [src/search.hpp:128-154]()

### Byte Sequence Search

The Byte Sequence Search allows finding exact binary patterns specified as hex strings.

**Key Features:**
- Exact binary pattern matching
- Input as hex string with flexible formatting
- Direct memory comparison using `memcmp`

Sources: [src/search.cpp:796-859](), [src/search.hpp:156-173]()

### Value Search

The Value Search allows finding numeric values in various formats and encodings.

**Key Features:**
- Supports multiple integer sizes (8, 16, 32, 64 bit)
- Supports floating point values (32 and 64 bit)
- Handles endianness (little-endian, big-endian, or either)
- Configurable epsilon value for floating point comparisons
- Handles special cases like NaN and infinity

**Supported Format Combinations:**
| Value Type | Size Options | Endianness Options |
|------------|--------------|-------------------|
| Integer    | 8, 16, 32, 64 bit | Little, Big, Either |
| Float      | 32, 64 bit   | Little, Big, Either |

Sources: [src/search.cpp:861-1245](), [src/search.hpp:175-213]()

## Common Search Features

Several features are common to all search types in the REHex search system:

### Multi-threaded Searching

```mermaid
sequenceDiagram
    participant MainThread
    participant ThreadPool
    participant Document
    
    MainThread->>MainThread: begin_search()
    MainThread->>ThreadPool: Create worker threads
    
    loop For each thread
        ThreadPool->>ThreadPool: Get window to search
        ThreadPool->>Document: Read data window
        ThreadPool->>ThreadPool: Test for match
        ThreadPool-->>MainThread: Update match_found_at (if match)
    end
    
    MainThread->>MainThread: Poll for completion
    MainThread->>ThreadPool: Join threads
    MainThread->>MainThread: end_search()
```

The search system uses multiple threads to efficiently search through large files:
- Creates threads based on hardware concurrency
- Each thread processes a window of data
- Atomic variables for thread coordination
- First thread to find a match determines the result

Sources: [src/search.cpp:222-275](), [src/search.cpp:505-582]()

### Range Limitation

All search types support limiting the search to a specific range within the file:
- Range can be specified with start and end offsets
- UI provides controls to enable and configure the range
- Ensures search operations only process data within the specified boundaries

Sources: [src/search.cpp:168-174](), [src/search.cpp:99-115]()

### Alignment Requirements

Searches can require results to be aligned to specific byte boundaries:
- Can require matches to be aligned to N-byte boundaries
- Optional relative offset for the alignment
- Useful for finding structured data at expected alignments

Sources: [src/search.cpp:176-183](), [src/search.cpp:117-141]()

### Search Wrapping

The search system can automatically wrap around to continue searching from the beginning:
- When searching forward and reaching the end, can continue from the start
- When searching backward and reaching the beginning, can continue from the end
- Can be configured to automatically wrap or prompt the user

Sources: [src/search.cpp:185-193](), [src/search.cpp:357-387]()

## User Interface Components

The search system provides a comprehensive dialog-based user interface for all search types.

```mermaid
flowchart TD
    BaseDialog["Search Dialog"]
    TypeSpecific["Type-specific Controls"]
    RangeControls["Search Range Controls"]
    AlignControls["Alignment Controls"]
    ActionButtons["Action Buttons"]
    
    BaseDialog --> TypeSpecific
    BaseDialog --> RangeControls
    BaseDialog --> AlignControls
    BaseDialog --> ActionButtons
    
    TypeSpecific --> TextControls["Text: String input, Case sensitivity, Encoding"]
    TypeSpecific --> ByteControls["Byte Sequence: Hex input"]
    TypeSpecific --> ValueControls["Value: Numeric input, Type selection, Endianness"]
    
    RangeControls --> RangeCheckbox["Enable Range"]
    RangeControls --> RangeBegin["Range Begin Offset"]
    RangeControls --> RangeEnd["Range End Offset"]
    
    AlignControls --> AlignCheckbox["Enable Alignment"]
    AlignControls --> AlignSize["Alignment Size"]
    AlignControls --> RelativeAlign["Relative Alignment Offset"]
    
    ActionButtons --> FindNext["Find Next"]
    ActionButtons --> FindPrev["Find Previous"]
    ActionButtons --> Cancel["Cancel"]
```

Sources: [src/search.cpp:89-156](), [src/search.cpp:700-742](), [src/search.cpp:826-838](), [src/search.cpp:1021-1098]()

## Implementation Details

### Search Algorithm and Window Management

The search system uses a window-based approach to efficiently process large files:
1. The file is divided into windows of a configurable size (default: 2MiB)
2. Multiple threads process windows in parallel
3. Each window is read from the document and tested for matches
4. The search continues until a match is found or all windows are processed

The window size and search direction affect how windows are allocated and processed:
- In forward searches, windows are processed from the start offset to the end
- In backward searches, windows are processed from the end offset to the start
- Window boundaries are adjusted to ensure no potential matches are missed

Sources: [src/search.cpp:222-275](), [src/search.cpp:505-582]()

### Performance Optimizations

Several optimizations are implemented to improve search performance:
- Multi-threading for parallel processing
- Fast path for ASCII text searches (~24x faster than Unicode-aware searches)
- Efficient memory comparison using `memcmp` for exact matches
- Window-based approach to minimize memory usage
- Early termination when a match is found

For text searches specifically, the implementation distinguishes between:
- ASCII fast path: Direct comparison with `strncmp` or `strncasecmp`
- Unicode path: Character-by-character decoding, normalization, and comparison

Sources: [src/search.cpp:607-692]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BitOffset.cpp](src/BitOffset.cpp)
- [src/BitOffset.hpp](src/BitOffset.hpp)
- [src/BitmapTool.cpp](src/BitmapTool.cpp)
- [src/BitmapTool.hpp](src/BitmapTool.hpp)
- [src/DataHistogramAccumulator.hpp](src/DataHistogramAccumulator.hpp)
- [src/DataHistogramPanel.cpp](src/DataHistogramPanel.cpp)
- [src/DataHistogramPanel.hpp](src/DataHistogramPanel.hpp)
- [tests/BitOffset.cpp](tests/BitOffset.cpp)
- [tests/BitmapTool.cpp](tests/BitmapTool.cpp)
- [tests/DataHistogramAccumulator.cpp](tests/DataHistogramAccumulator.cpp)

</details>



## Overview

REHex provides specialized tools for visualizing binary data in different formats, helping reverse engineers understand data patterns and structures more intuitively. This page documents the visualization tools included in REHex: the Bitmap Visualization Tool and the Data Histogram Tool.

These tools complement the main hex editor view by providing alternative representations of binary data. They are implemented as tool panels that can be docked within the REHex interface.

## Bitmap Visualization Tool

The Bitmap Tool interprets binary data as image data, allowing users to visualize data that represents bitmap images with various pixel formats and bit depths.

### Bitmap Tool Architecture

```mermaid
flowchart TD
    subgraph "BitmapTool Components"
        BitmapTool["BitmapTool"]
        PixelFormatConverters["Pixel Format Converters"]
        BitmapPreview["Bitmap Preview"]
        ControlPanel["Control Panel"]
    end

    subgraph "User Controls"
        ImageOffset["Image Offset"]
        ImageDimensions["Width/Height"]
        PixelFormat["Pixel Format"]
        ColorFormat["Color Format"]
        RowPacking["Row Packing"]
        DisplayOptions["Display Options"]
    end

    subgraph "Document Interaction"
        DocumentPointer["SharedDocumentPointer"]
        Cursor["Cursor Position"]
    end

    BitmapTool --> PixelFormatConverters
    BitmapTool --> BitmapPreview
    BitmapTool --> ControlPanel

    ControlPanel --> ImageOffset
    ControlPanel --> ImageDimensions
    ControlPanel --> PixelFormat
    ControlPanel --> ColorFormat
    ControlPanel --> RowPacking
    ControlPanel --> DisplayOptions

    BitmapTool --> DocumentPointer
    Cursor --> ImageOffset
```

Sources: [src/BitmapTool.hpp:37-153](), [src/BitmapTool.cpp:43-48](), [src/BitmapTool.cpp:138-153]()

### Supported Pixel Formats

The Bitmap Tool supports a wide range of pixel formats commonly found in embedded systems, graphics files, and other binary data:

| Bit Depth | Formats | Description |
|-----------|---------|-------------|
| 1-bit | Grayscale | 1 bit per pixel (black and white) |
| 2-bit | Grayscale | 2 bits per pixel (4 gray levels) |
| 4-bit | Grayscale | 4 bits per pixel (16 gray levels) |
| 8-bit | Grayscale, RGB332 | 8 bits per pixel (256 gray levels or color) |
| 16-bit | RGB565, RGB555, RGB444, ARGB1555, BGR565, BGR555, BGR444 | Various 16-bit color formats |
| 24-bit | RGB888 | Standard 24-bit true color (8 bits per channel) |
| 32-bit | RGBA8888 | 32-bit color with alpha channel |

Sources: [src/BitmapTool.hpp:40-58](), [src/BitmapTool.cpp:99-107](), [src/BitmapTool.cpp:192-200]()

### Bitmap Tool Interface and Features

The Bitmap Tool provides a comprehensive set of options for visualizing binary data as images:

1. **Image Properties**:
   - Image offset: Starting byte in the file
   - Image dimensions: Width and height in pixels
   - Option to follow cursor position

2. **Pixel Format Configuration**:
   - Bit depth selection (1 to 32 bits per pixel)
   - Color format selection based on bit depth
   - Row packing options (packed or custom row length)

3. **Display Options**:
   - Zoom controls
   - Fit to screen/Actual size
   - Flip horizontally/vertically

4. **Image Export**:
   - Copy to clipboard
   - Save as BMP or PNG

```mermaid
sequenceDiagram
    participant User
    participant BitmapTool as "Bitmap Tool"
    participant Document as "Document"
    participant PixelConverter as "Pixel Format Converter"
    participant Display as "Bitmap Display"

    User->>BitmapTool: Set image offset
    User->>BitmapTool: Set dimensions
    User->>BitmapTool: Select pixel format
    BitmapTool->>Document: Read binary data
    Document-->>BitmapTool: Return raw data
    BitmapTool->>PixelConverter: Convert to RGB
    PixelConverter-->>BitmapTool: Converted pixel data
    BitmapTool->>Display: Update bitmap
    Display-->>User: Show rendered image
```

Sources: [src/BitmapTool.cpp:154-274](), [src/BitmapTool.cpp:382-489](), [src/BitmapTool.cpp:1164-1238]()

### Technical Implementation

The Bitmap Tool handles pixel format conversion through a series of specialized functions that extract bit fields and convert them to RGB values:

1. **Pixel Data Reading**:
   - The tool reads chunks of binary data from the document
   - Data is processed based on the selected pixel format

2. **Format Conversion**:
   - Bit extraction functions convert raw data to color values
   - Support for sub-byte pixel formats (1, 2, 4 bits per pixel)
   - RGB channel mapping based on the selected color format

3. **Rendering**:
   - Bitmap is rendered progressively in chunks
   - Background processing to maintain UI responsiveness
   - Scaling and transformation based on zoom level and flip settings

4. **Bit-level Precision**:
   - Uses `BitOffset` class for precise addressing down to individual bits
   - Crucial for properly interpreting sub-byte pixel formats

Sources: [src/BitmapTool.cpp:498-572](), [src/BitmapTool.cpp:574-779](), [src/BitmapTool.cpp:781-972]()

## Data Histogram Tool

The Data Histogram Tool analyzes the statistical distribution of byte values in a selected range of data, providing insights into data patterns and helping identify potential structures.

### Histogram Tool Architecture

```mermaid
flowchart TD
    subgraph "DataHistogramPanel Components"
        HistogramPanel["DataHistogramPanel"]
        Accumulator["DataHistogramAccumulator"]
        ChartRenderer["DataHistogramRenderer"]
        Dataset["DataHistogramDatasetAdapter"]
    end

    subgraph "User Interface"
        RangeSelector["Range Selection"]
        Chart["Interactive Chart"]
        ZoomControls["Zoom Controls"]
    end

    subgraph "Background Processing"
        ThreadPool["Thread Pool"]
        RangeProcessor["Range Processor"]
    end

    HistogramPanel --> Accumulator
    HistogramPanel --> Dataset
    HistogramPanel --> ChartRenderer
    HistogramPanel --> RangeSelector
    HistogramPanel --> Chart
    HistogramPanel --> ZoomControls

    Accumulator --> ThreadPool
    ThreadPool --> RangeProcessor

    Dataset --> Accumulator
    ChartRenderer --> Dataset
    ChartRenderer --> Chart
```

Sources: [src/DataHistogramPanel.hpp:41-112](), [src/DataHistogramPanel.cpp:301-307](), [src/DataHistogramPanel.cpp:331-379]()

### Data Analysis and Visualization

The Data Histogram Tool provides the following features:

1. **Data Selection**:
   - Analysis of a specific range within the document
   - Automatic update when document content changes

2. **Statistical Analysis**:
   - Count occurrences of each byte value
   - Group values into buckets for easier visualization
   - Background processing using thread pool for performance

3. **Interactive Visualization**:
   - Bar chart displaying value distributions
   - Tooltips showing exact values and counts
   - Click on bars to search for occurrences in the document

4. **Navigation**:
   - Zoom in/out to focus on specific ranges
   - Pan across the histogram
   - Dynamic bucket subdivision for detailed analysis

```mermaid
sequenceDiagram
    participant User
    participant HistogramPanel as "DataHistogramPanel"
    participant Accumulator as "DataHistogramAccumulator"
    participant RangeProcessor as "RangeProcessor"
    participant Document as "Document"
    participant Chart as "Chart Display"

    User->>HistogramPanel: Select data range
    HistogramPanel->>Accumulator: Create accumulator
    Accumulator->>RangeProcessor: Queue range analysis
    RangeProcessor->>Document: Read data in chunks
    Document-->>RangeProcessor: Return data
    RangeProcessor->>Accumulator: Count byte values
    Accumulator-->>HistogramPanel: Update progress
    HistogramPanel->>Chart: Render histogram
    Chart-->>User: Display visualization
    User->>Chart: Click on histogram bar
    Chart->>HistogramPanel: Process bucket selection
    HistogramPanel->>Document: Search for value occurrences
```

Sources: [src/DataHistogramPanel.cpp:418-429](), [src/DataHistogramPanel.cpp:599-623](), [src/DataHistogramAccumulator.hpp:52-89]()

### Technical Implementation

The Histogram Tool is built using several key components:

1. **Data Accumulation**:
   - `DataHistogramAccumulator` processes data and counts occurrences
   - Template-based to support different integer types (uint8_t, uint16_t, etc.)
   - Buckets automatically divide the value range for efficient visualization

2. **Background Processing**:
   - Data is processed in chunks using a background thread pool
   - Progress feedback is provided to the user
   - The UI remains responsive during analysis

3. **Chart Rendering**:
   - Custom chart renderer displays the histogram
   - Interactive elements for exploring data
   - Zoom and pan controls for detailed analysis

4. **Integration with Search**:
   - Clicking on histogram bars initiates a search for matching values
   - Helps users quickly locate patterns in the document

Sources: [src/DataHistogramAccumulator.hpp:111-356](), [src/DataHistogramPanel.cpp:599-623](), [src/DataHistogramPanel.cpp:164-234]()

## Bit-level Addressing

Both visualization tools benefit from REHex's bit-level addressing capabilities, which are implemented through the `BitOffset` class.

### BitOffset Overview

```mermaid
classDiagram
    class BitOffset {
        +int64_t value
        +static BitOffset ZERO
        +static BitOffset INVALID
        +static BitOffset MIN
        +static BitOffset MAX
        +BitOffset(off_t byte, int bit)
        +off_t byte()
        +int bit()
        +int64_t total_bits()
        +bool byte_aligned()
        +operator+()
        +operator-()
        +operator%()
    }

    BitOffset -- "Used by" BitmapTool
    BitOffset -- "Used by" DataHistogramPanel
```

Sources: [src/BitOffset.hpp:63-229](), [src/BitOffset.cpp:42-53]()

The `BitOffset` class enables:

1. **Precise Addressing**: Navigate to exact bit positions within a file
2. **Sub-byte Interpretation**: Crucial for working with bit-packed data formats
3. **Consistent API**: Used throughout REHex for bit-level operations

This is particularly important for the Bitmap Tool when working with formats like 1-bit, 2-bit, and 4-bit per pixel, where multiple pixels are packed into a single byte.

## Integration with the Main Editor

The visualization tools are integrated with the main editor through several mechanisms:

1. **Document Sharing**:
   - Tools use `SharedDocumentPointer` to access the same document as the main editor
   - Changes to the document are automatically reflected in visualizations

2. **Cursor Synchronization**:
   - Bitmap Tool can follow the main editor's cursor position
   - Updates automatically when cursor moves

3. **Tool Panel System**:
   - Both tools are implemented as dockable tool panels
   - Can be arranged alongside other tools in the REHex interface

4. **Event Handling**:
   - Tools respond to document modification events (insert, erase, overwrite)
   - Visualizations update automatically when data changes

```mermaid
flowchart TD
    subgraph "REHex Main Components"
        Document["Document"]
        DocumentCtrl["DocumentCtrl"]
        MainWindow["MainWindow"]
        ToolDock["Tool Docking System"]
    end

    subgraph "Visualization Tools"
        BitmapTool["BitmapTool"]
        HistogramPanel["DataHistogramPanel"]
    end

    MainWindow --> ToolDock
    ToolDock --> BitmapTool
    ToolDock --> HistogramPanel

    Document --> BitmapTool
    Document --> HistogramPanel

    DocumentCtrl --> BitmapTool
    DocumentCtrl --> HistogramPanel
```

Sources: [src/BitmapTool.cpp:138-280](), [src/BitmapTool.cpp:974-985](), [src/DataHistogramPanel.cpp:331-379](), [src/DataHistogramPanel.cpp:724-768]()

## Conclusion

The visualization tools in REHex provide powerful ways to analyze and understand binary data beyond the traditional hex view. The Bitmap Tool helps visualize image data in various formats, while the Data Histogram Tool offers statistical insights into byte value distributions. Both tools leverage REHex's bit-level precision capabilities and integrate seamlessly with the main editor interface.

---

# Page: Plugins and Extensions

# Plugins and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [help/pages/bt-funcs.tt](help/pages/bt-funcs.tt)
- [plugins/binary-template/executor.lua](plugins/binary-template/executor.lua)
- [plugins/binary-template/executor_spec.lua](plugins/binary-template/executor_spec.lua)
- [plugins/binary-template/parser.lua](plugins/binary-template/parser.lua)
- [plugins/binary-template/parser_spec.lua](plugins/binary-template/parser_spec.lua)
- [plugins/binary-template/plugin.lua](plugins/binary-template/plugin.lua)
- [plugins/binary-template/templates/.gitignore](plugins/binary-template/templates/.gitignore)
- [src/CharacterEncoding.luadoc](src/CharacterEncoding.luadoc)
- [src/ClickText.hpp](src/ClickText.hpp)
- [src/LuaPluginLoader.cpp](src/LuaPluginLoader.cpp)
- [src/LuaPluginLoader.hpp](src/LuaPluginLoader.hpp)
- [src/lua-bindings/FuncWrapper.hpp](src/lua-bindings/FuncWrapper.hpp)
- [src/lua-bindings/rehex.i](src/lua-bindings/rehex.i)
- [src/lua-bindings/rehex_override.hpp](src/lua-bindings/rehex_override.hpp)
- [src/lua-bindings/rehex_rules.lua](src/lua-bindings/rehex_rules.lua)

</details>



REHex features an extensible architecture that allows for extending its functionality through plugins and binary templates. This page provides an overview of these extensibility features, their architecture, and how they can be used to enhance REHex's capabilities.

For information about building REHex from source code, see [Build System](#5.1).

## Overview of Extensibility in REHex

REHex offers two primary extension mechanisms:

1. **Lua Plugins** - General-purpose extensions written in Lua that can integrate with REHex and extend its functionality
2. **Binary Templates** - Specialized scripts that define and annotate binary file structures

```mermaid
graph TD
    subgraph "Plugin System Architecture"
        PluginLoader["LuaPluginLoader"]
        LuaPlugins["Lua Plugins"]
        wxBindings["wxWidgets Lua Bindings"]
        REHexBindings["REHex Lua Bindings"]
        BinaryTemplate["Binary Template Plugin"]
        
        PluginLoader --> LuaPlugins
        LuaPlugins --> wxBindings
        LuaPlugins --> REHexBindings
        LuaPlugins --> BinaryTemplate
    end
    
    subgraph "Binary Template System"
        Parser["Template Parser"]
        Executor["Template Executor"]
        TemplateFile["Template Files (.bt)"]
        BuiltInFunctions["Built-in Functions"]
        
        BinaryTemplate --> Parser
        BinaryTemplate --> Executor
        Executor --> BuiltInFunctions
        TemplateFile --> Parser
    end
    
    subgraph "REHex Core"
        Document["Document System"]
        DocumentCtrl["Document Controller"]
        DataTypes["Data Types System"]
    end
    
    BinaryTemplate --> Document
    LuaPlugins --> Document
    LuaPlugins --> DocumentCtrl
```

Sources: 
- [src/LuaPluginLoader.cpp:38-209]()
- [plugins/binary-template/plugin.lua:1-269]()
- [CHANGES.txt:213-219]()

## Lua Plugin System

REHex's Lua plugin system enables you to extend the application's functionality with custom scripts written in Lua. The system provides bindings to REHex's internal API and the wxWidgets UI framework.

### Plugin Loading Mechanism

Plugins are loaded from specific directories in the following order:

1. `.lua` files directly in plugin directories
2. `plugin.lua` files in subdirectories of plugin directories

```mermaid
sequenceDiagram
    participant App as "REHex App"
    participant Loader as "LuaPluginLoader"
    participant Plugins as "Lua Plugins"
    participant Bindings as "wxWidgets & REHex Bindings"
    
    App->>Loader: OnAppInit()
    Loader->>Loader: init()
    activate Loader
    Loader->>Bindings: Register bindings
    deactivate Loader
    
    Loader->>Loader: load_all_plugins()
    activate Loader
    Loader->>Plugins: For each plugin file
    Loader->>Loader: load_plugin()
    deactivate Loader
    
    App->>Loader: OnAppShutdown()
    Loader->>Loader: unload_all_plugins()
    Loader->>Loader: shutdown()
```

Sources:
- [src/LuaPluginLoader.cpp:39-57]()
- [src/LuaPluginLoader.cpp:107-163]()

### Available API

Lua plugins have access to the following REHex functionality:

- Document manipulation
- UI interaction
- Event handling
- Text output and logging

```mermaid
classDiagram
    class LuaAPI {
        +Document
        +MainWindow
        +BitOffset
        +CharacterEncoding
        +Utility Functions
    }
    
    class Document {
        +get_title()
        +get_filename()
        +read_data()
        +buffer_length()
        +get_comments()
        +set_comment()
        +set_data_type()
        +set_virt_mapping()
        +transact_begin()
        +transact_commit()
        +transact_rollback()
    }
    
    class MainWindow {
        +get_menu_bar()
        +get_file_menu()
        +get_edit_menu()
        +get_view_menu()
        +get_tools_menu()
        +get_help_menu()
        +active_document()
        +active_tab()
    }
    
    class Utilities {
        +print_debug()
        +print_info()
        +print_error()
        +bulk_updates_freeze()
        +bulk_updates_thaw()
    }
    
    LuaAPI -- Document
    LuaAPI -- MainWindow
    LuaAPI -- Utilities
```

Sources:
- [src/lua-bindings/rehex.i:1-158]()
- [src/lua-bindings/rehex_override.hpp:1-251]()

## Binary Template System

The Binary Template system allows you to define templates that describe binary file structures and automatically annotate them in REHex. Templates are written in a C-like language, parsed, and executed to analyze binary files.

### Template System Architecture

The Binary Template system is implemented as a Lua plugin with several key components:

```mermaid
graph TD
    subgraph "Binary Template Components"
        Plugin["plugin.lua - UI & Integration"]
        Parser["parser.lua - Template Language Parser"]
        Executor["executor.lua - Template Interpreter"]
        Interface["Template File Interface"]
    end
    
    subgraph "Template Language Features"
        Types["Data Types"]
        Structs["Structures"]
        Functions["Functions"]
        ControlFlow["Control Flow"]
        Variables["Variables"]
    end
    
    subgraph "REHex Integration"
        Comments["Document Comments"]
        DataTypes["Data Type Annotations"]
        FileReading["File Data Reading"]
    end
    
    Plugin --> Parser
    Plugin --> Executor
    Executor --> Interface
    Parser --> Types
    Parser --> Structs
    Parser --> Functions
    Parser --> ControlFlow
    Parser --> Variables
    Executor --> Comments
    Executor --> DataTypes
    Executor --> FileReading
```

Sources:
- [plugins/binary-template/plugin.lua:1-269]()
- [plugins/binary-template/parser.lua:1-634]()
- [plugins/binary-template/executor.lua:1-1004]()

### Template Language

Binary templates are written in a C-like language that supports:

- Variable declarations with various data types
- Struct definitions
- Functions
- Control flow (if/else, for, while, switch)
- Expressions and operators

#### Built-in Types

Binary templates support the following built-in data types:

| Type | Description | Size (bytes) |
|------|-------------|--------------|
| `char` | Signed 8-bit integer | 1 |
| `int8_t` | Signed 8-bit integer | 1 |
| `uint8_t` | Unsigned 8-bit integer | 1 |
| `int16_t` | Signed 16-bit integer | 2 |
| `uint16_t` | Unsigned 16-bit integer | 2 |
| `int` / `int32_t` | Signed 32-bit integer | 4 |
| `uint32_t` | Unsigned 32-bit integer | 4 |
| `int64_t` | Signed 64-bit integer | 8 |
| `uint64_t` | Unsigned 64-bit integer | 8 |
| `float` | 32-bit floating point | 4 |
| `double` | 64-bit floating point | 8 |
| `string` | Character string | Variable |

Sources:
- [plugins/binary-template/executor.lua:471-525]()

### Built-in Functions

Binary templates have access to a variety of built-in functions for working with binary data:

#### I/O Functions
- `BigEndian()` / `LittleEndian()` - Set the endianness for reading values
- `FEof()` - Check if at end of file
- `FileSize()` - Get file size
- `FSeek()` / `FSkip()` / `FTell()` - Position operations
- `ReadXXX()` functions - Read data of different types
- `ReadString()` - Read string with optional terminator

#### Array Functions
- `ArrayLength()` - Get array length
- `ArrayResize()` / `ArrayExtend()` - Modify array size
- `ArrayPush()` / `ArrayPop()` - Add/remove array elements

#### String Functions
- `Printf()` - Print to console
- `SPrintf()` - Format string
- `Error()` - Report error
- `StringLengthBytes()` - Get string length

#### Metadata Functions
- `SetComment()` - Set comment on file range

Sources:
- [plugins/binary-template/executor.lua:534-1004]()
- [help/pages/bt-funcs.tt:19-260]()

## Creating Plugins and Templates

### Creating Lua Plugins

Lua plugins should be `.lua` files placed in the REHex plugins directory. They have access to:

1. The `rehex` global table containing the REHex API
2. The wxWidgets API for UI interactions
3. Standard Lua libraries

Plugins can register hooks for different phases of the application lifecycle:

```lua
-- Example of registering a setup hook for the main window
local hook = rehex.MainWindow.SetupHookRegistration(
    rehex.MainWindow_SetupPhase_TOOLS_MENU_BOTTOM, 
    function(window)
        -- Add a new menu item
        local menu = window:get_tools_menu()
        local item = menu:Append(wx.wxID_ANY, "My Plugin Function")
        
        -- Connect an event handler
        window:Connect(item:GetId(), wx.wxEVT_COMMAND_MENU_SELECTED,
            function(event)
                -- Plugin functionality here
            end)
    end)
```

### Creating Binary Templates

Binary templates are written in a C-like language and saved as `.bt` files. They can be placed in the `templates` directory under the binary template plugin directory.

Example template:

```c
// Define the endianness
LittleEndian();

// Define a header structure
struct Header {
    uint32_t magic;     // Magic number
    uint32_t version;   // File version
    uint32_t count;     // Number of entries
};

// Read the header
Header header;

// Validate the header
if(header.magic != 0x12345678) {
    Error("Invalid magic number");
}

// Define entry structure
struct Entry {
    uint32_t id;
    uint32_t offset;
    uint32_t size;
    char name[32];
};

// Read the entries
Entry entries[header.count];
```

To execute a template:
1. Choose "Tools" > "Execute binary template / script..."
2. Select your template file
3. Choose to apply to the whole file, selection, or from cursor
4. The template will run and annotate the file with comments and data types

Sources:
- [plugins/binary-template/plugin.lua:63-268]()
- [help/pages/bt-funcs.tt:5-260]()

## Plugin System Integration

The plugin system integrates with various parts of REHex through events, hooks, and direct API access.

```mermaid
graph TD
    subgraph "Plugin Integration Points"
        AppHooks["App Setup Hooks"]
        MainWindowHooks["MainWindow Setup Hooks"]
        TabEvents["Tab Creation Events"]
        MenuSystem["Menu System"]
        DocumentAPI["Document API"]
    end
    
    subgraph "Hook Phases"
        AppPhases["App Phases:
        - EARLY
        - READY
        - DONE
        - SHUTDOWN"]
        
        MenuPhases["Menu Phases:
        - PRE
        - TOP
        - BOTTOM
        - POST"]
    end
    
    Plugins["Lua Plugins"] --> AppHooks
    Plugins --> MainWindowHooks
    Plugins --> TabEvents
    Plugins --> MenuSystem
    Plugins --> DocumentAPI
    
    AppHooks --> AppPhases
    MainWindowHooks --> MenuPhases
```

Sources:
- [src/lua-bindings/rehex.i:18-52]()
- [src/LuaPluginLoader.cpp:38-57]()

## Plugin Directories and Loading

REHex searches for plugins in the following directories:

1. Application plugin directory
2. User-specific plugin directory

To create a plugin, place a `.lua` file in one of these directories. For binary templates, place `.bt` files in the `templates` subdirectory of the binary template plugin directory.

Sources:
- [src/LuaPluginLoader.cpp:107-163]()
- [plugins/binary-template/plugin.lua:21-56]()

---

# Page: Lua Plugin System

# Lua Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/binary-template/plugin.lua](plugins/binary-template/plugin.lua)
- [plugins/binary-template/templates/.gitignore](plugins/binary-template/templates/.gitignore)
- [src/ClickText.hpp](src/ClickText.hpp)
- [src/LuaPluginLoader.cpp](src/LuaPluginLoader.cpp)
- [src/LuaPluginLoader.hpp](src/LuaPluginLoader.hpp)
- [src/lua-bindings/FuncWrapper.hpp](src/lua-bindings/FuncWrapper.hpp)
- [src/lua-bindings/rehex.i](src/lua-bindings/rehex.i)
- [src/lua-bindings/rehex_override.hpp](src/lua-bindings/rehex_override.hpp)
- [src/lua-bindings/rehex_rules.lua](src/lua-bindings/rehex_rules.lua)

</details>



The Lua Plugin System in REHex provides an extensibility mechanism that allows users to enhance the editor's functionality through Lua scripts. This system enables plugins to access and manipulate document data, add menu items, respond to application events, and create custom tools without modifying the main codebase.

For information about Binary Templates, which are implemented as a Lua plugin, see [Binary Templates](#4.2).

## System Architecture

The Lua Plugin System is built on the foundation of wxLua, which provides bindings between Lua and the wxWidgets UI framework. REHex extends these bindings with its own API to expose editor-specific functionality.

### Lua Plugin System Architecture

```mermaid
graph TD
    subgraph "Lua Plugin System"
        LPL["LuaPluginLoader"]
        LP["LuaPlugin"]
        WLS["wxLuaState"]
        RB["REHex Bindings"]
        WB["wxWidgets Bindings"]
    end
    
    subgraph "Plugins"
        PP["Plugin Scripts"]
    end
    
    subgraph "REHex Core"
        APP["App"]
        DOC["Document"]
        MW["MainWindow"]
    end
    
    APP -- "initializes" --> LPL
    LPL -- "loads" --> PP
    LPL -- "creates" --> LP
    LP -- "contains" --> WLS
    WLS -- "uses" --> RB
    WLS -- "uses" --> WB
    RB -- "exposes" --> DOC
    RB -- "exposes" --> MW
    PP -- "access via bindings" --> DOC
    PP -- "access via bindings" --> MW
```

Sources: [src/LuaPluginLoader.hpp:57-106](), [src/LuaPluginLoader.cpp:42-207]()

## Plugin Loading Process

Plugins are discovered and loaded automatically when REHex starts. The plugin loader searches predefined directories for Lua script files.

### Plugin Discovery and Loading Sequence

```mermaid
sequenceDiagram
    participant App
    participant LuaPluginLoader
    participant Plugins
    participant wxLuaState
    
    App->>LuaPluginLoader: OnAppInit()
    LuaPluginLoader->>LuaPluginLoader: init()
    Note over LuaPluginLoader: Register wxWidgets and REHex bindings
    LuaPluginLoader->>LuaPluginLoader: load_all_plugins()
    loop For each plugin directory
        LuaPluginLoader->>LuaPluginLoader: Search for *.lua files
        LuaPluginLoader->>LuaPluginLoader: Search for plugin.lua in subdirectories
        loop For each plugin file
            LuaPluginLoader->>wxLuaState: Create new Lua state
            LuaPluginLoader->>wxLuaState: Set up event handlers
            LuaPluginLoader->>Plugins: load_plugin(filename)
            Plugins->>wxLuaState: ExecutePlugin
            Note over Plugins: Plugin code runs and sets up functionality
            wxLuaState-->>LuaPluginLoader: Return Lua state
            LuaPluginLoader->>LuaPluginLoader: Create LuaPlugin object
            LuaPluginLoader->>LuaPluginLoader: Add to loaded_plugins list
        end
    end
    
    App->>LuaPluginLoader: OnAppShutdown()
    LuaPluginLoader->>LuaPluginLoader: unload_all_plugins()
    LuaPluginLoader->>LuaPluginLoader: shutdown()
```

Sources: [src/LuaPluginLoader.cpp:42-57](), [src/LuaPluginLoader.cpp:107-163](), [src/LuaPluginLoader.cpp:170-208]()

## Plugin File Structure

REHex searches for plugins in the following locations:

1. Individual `.lua` files in the plugins directory
2. `plugin.lua` files in subdirectories of the plugins directory

The second format is preferred for complex plugins as it allows bundling of additional resources:

```
plugins/
  ├── simple-plugin.lua
  └── complex-plugin/
      ├── plugin.lua
      ├── resources/
      │   └── ...
      └── modules/
          └── ...
```

Sources: [src/LuaPluginLoader.cpp:107-163]()

## Lua API Reference

REHex exposes several objects and functions to Lua plugins through its binding system.

### Global Functions

| Function | Description |
|----------|-------------|
| `rehex.print_debug(text)` | Print debug message to console |
| `rehex.print_info(text)` | Print info message to console |
| `rehex.print_error(text)` | Print error message to console |
| `rehex.bulk_updates_freeze()` | Pause UI updates for batch operations |
| `rehex.bulk_updates_thaw()` | Resume UI updates after batch operations |

Sources: [src/lua-bindings/rehex.i:7-13](), [src/lua-bindings/rehex_override.hpp:8-52]()

### App Setup Hooks

Plugins can register functions to be executed at specific points during application startup:

```lua
-- Execute function when app is ready
rehex.App.SetupHookRegistration(rehex.App_SetupPhase_READY, function()
    -- Plugin initialization code
end)
```

Sources: [src/lua-bindings/rehex.i:15-26](), [src/lua-bindings/rehex_override.hpp:54-82]()

### Menu Integration

Plugins can add items to REHex's menus by registering functions to be executed at specific points during menu setup:

```lua
-- Add item to Tools menu
rehex.MainWindow.SetupHookRegistration(rehex.MainWindow_SetupPhase_TOOLS_MENU_BOTTOM, function(window)
    local tools_menu = window:get_tools_menu()
    tools_menu:Append(wx.wxID_ANY, "My Plugin Tool", "Do something useful")
    
    window:Connect(wx.wxID_ANY, wx.wxEVT_COMMAND_MENU_SELECTED, function(event)
        -- Handle menu click
    end)
end)
```

Sources: [src/lua-bindings/rehex.i:28-58](), [src/lua-bindings/rehex_override.hpp:84-107]()

### Document Manipulation

The `Document` class provides methods for accessing and modifying document data:

| Method | Description |
|--------|-------------|
| `doc:read_data(offset, length)` | Read bytes from document |
| `doc:set_comment(offset, length, comment)` | Add comment to a range of bytes |
| `doc:set_data_type(offset, length, type)` | Set data type for a range of bytes |
| `doc:transact_begin(desc)` | Begin a transaction (for undo support) |
| `doc:transact_commit()` | Commit a transaction |
| `doc:transact_rollback()` | Roll back a transaction |

Sources: [src/lua-bindings/rehex.i:101-131](), [src/lua-bindings/rehex_override.hpp:110-244]()

### BitOffset

The `BitOffset` class is used for precise addressing of data within documents, including bit-level addressing:

```lua
local offset = rehex.BitOffset(100, 0)  -- Byte 100, bit 0
local length = rehex.BitOffset(10, 0)   -- 10 bytes
```

Sources: [src/lua-bindings/rehex.i:60-81]()

## Plugin Examples

### Adding a Tool to the Menu

This example demonstrates how to add a simple tool to the Tools menu:

```lua
rehex.MainWindow.SetupHookRegistration(rehex.MainWindow_SetupPhase_TOOLS_MENU_BOTTOM, function(window)
    window:get_tools_menu():Append(wx.wxID_ANY, "Hello World", "Display a greeting")
    
    window:Connect(wx.wxID_ANY, wx.wxEVT_COMMAND_MENU_SELECTED, function(event)
        wx.wxMessageBox("Hello from Lua plugin!", "Greeting", wx.wxOK)
    end)
end)
```

### Working with Document Data

This example shows how to manipulate document data:

```lua
rehex.AddToToolsMenu("Process Selection", function(window)
    local tab = window:active_tab()
    local doc = window:active_document()
    local selection_off, selection_length = tab:get_selection_linear()
    
    if selection_off ~= nil then
        doc:transact_begin("Process data")
        
        -- Read data
        local data = doc:read_data(selection_off, selection_length:byte())
        
        -- Process data (e.g., add a comment)
        doc:set_comment(selection_off, selection_length, 
                        rehex.Document.Comment.new("Processed data"))
        
        doc:transact_commit()
    else
        wx.wxMessageBox("No selection", "Error", wx.wxOK + wx.wxICON_ERROR)
    end
end)
```

Sources: [plugins/binary-template/plugin.lua:63-268]()

## The Binary Template Plugin

REHex includes a built-in Lua plugin for binary templates, which demonstrates many of the system's capabilities:

### Plugin Features

1. Finding template files in the templates directory
2. Creating a UI for template selection and application
3. Reading and manipulating document data
4. Adding comments and data types to a document
5. Implementing progress reporting and cancellation

Sources: [plugins/binary-template/plugin.lua:21-268]()

## Plugin Development Guidelines

When developing plugins for REHex, consider the following best practices:

1. **Document Transactions**: Always wrap document modifications in transactions for proper undo/redo support:
   ```lua
   doc:transact_begin("Description")
   -- Modify document
   doc:transact_commit()
   ```

2. **Error Handling**: Use Lua's error handling to prevent crashes:
   ```lua
   local ok, err = pcall(function()
       -- Code that might error
   end)
   if not ok then
       wx.wxMessageBox(err, "Error")
   end
   ```

3. **UI Responsiveness**: For long-running operations, use `wx.wxProgressDialog` and check for cancellation periodically:
   ```lua
   local progress = wx.wxProgressDialog("Working", "Processing...", 100, 
                                       window, wx.wxPD_CAN_ABORT)
   for i = 1, 100 do
       if not progress:Update(i) then
           -- User cancelled
           break
       end
       -- Do work
   end
   progress:Destroy()
   ```

4. **Resource Management**: For complex plugins with multiple files, use the directory-based plugin structure and access resources relative to the plugin directory:
   ```lua
   -- Access plugin directory path
   local plugin_dir = _rehex_plugin_dir
   ```

Sources: [plugins/binary-template/plugin.lua:172-266]()

## Plugin Lifecycle

Plugins are loaded at application startup and remain active until the application shuts down. The `LuaPlugin` class uses reference counting to manage plugin lifetimes:

```mermaid
stateDiagram-v2
    [*] --> Initialization: App starts
    Initialization --> PluginDiscovery
    PluginDiscovery --> PluginLoading
    PluginLoading --> PluginActive
    PluginActive --> PluginUnloading: App shutting down
    PluginUnloading --> [*]: App exits
    
    state PluginLoading {
        [*] --> CreateLuaState
        CreateLuaState --> SetupEventHandlers
        SetupEventHandlers --> ExecutePluginCode
        ExecutePluginCode --> CreateLuaPluginHandle
        CreateLuaPluginHandle --> [*]
    }
    
    state PluginActive {
        [*] --> ReceiveEvents
        ReceiveEvents --> ProcessEvents
        ProcessEvents --> ReceiveEvents
    }
```

Sources: [src/LuaPluginLoader.hpp:37-53](), [src/LuaPluginLoader.cpp:210-233]()

## Implementation Details

The Lua Plugin System uses several key components:

1. **LuaPluginLoader**: A static class that manages plugin loading and lifetime
2. **LuaPlugin**: A reference-counted handle to a loaded plugin
3. **wxLuaState**: The Lua interpreter state for a plugin
4. **REHex Bindings**: C++ code that exposes REHex functionality to Lua

### Internal Architecture

```mermaid
classDiagram
    class LuaPluginLoader {
        +static void init()
        +static void shutdown()
        +static void load_all_plugins()
        +static void unload_all_plugins()
        +static LuaPlugin load_plugin(filename, plugin_dir)
        -static std::unique_ptr<wxEvtHandler> default_handler
        -static std::list<LuaPlugin> loaded_plugins
    }
    
    class LuaPlugin {
        +LuaPlugin(wxLuaState)
        +~LuaPlugin()
        +static int get_num_instances()
        -wxLuaState lua
        -static int num_instances
    }
    
    class wxLuaState {
        +RunFile(filename)
        +SetEventHandler(handler)
    }
    
    class REHexBindings {
        +Document
        +MainWindow
        +BitOffset
        +Utility Functions
    }
    
    LuaPluginLoader --> LuaPlugin : creates
    LuaPlugin o-- wxLuaState : contains
    wxLuaState --> REHexBindings : uses
```

Sources: [src/LuaPluginLoader.hpp:37-106](), [src/lua-bindings/rehex.i:1-157]()

The system uses a preload mechanism to set up the Lua environment before executing plugin scripts, providing them with access to REHex functionality. Plugin errors and output are captured and redirected to the REHex console for debugging purposes.

Sources: [src/LuaPluginLoader.cpp:170-208]()

---

# Page: Binary Templates

# Binary Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [help/pages/bt-funcs.tt](help/pages/bt-funcs.tt)
- [plugins/binary-template/executor.lua](plugins/binary-template/executor.lua)
- [plugins/binary-template/executor_spec.lua](plugins/binary-template/executor_spec.lua)
- [plugins/binary-template/parser.lua](plugins/binary-template/parser.lua)
- [plugins/binary-template/parser_spec.lua](plugins/binary-template/parser_spec.lua)
- [plugins/binary-template/plugin.lua](plugins/binary-template/plugin.lua)
- [plugins/binary-template/templates/.gitignore](plugins/binary-template/templates/.gitignore)
- [src/CharacterEncoding.luadoc](src/CharacterEncoding.luadoc)
- [src/lua-bindings/FuncWrapper.hpp](src/lua-bindings/FuncWrapper.hpp)
- [src/lua-bindings/rehex.i](src/lua-bindings/rehex.i)
- [src/lua-bindings/rehex_override.hpp](src/lua-bindings/rehex_override.hpp)
- [src/lua-bindings/rehex_rules.lua](src/lua-bindings/rehex_rules.lua)

</details>



Binary Templates in REHex provide a powerful way to automate the annotation and interpretation of binary file formats. This system allows you to create scripts that define the structure of binary data, automatically generating meaningful comments and data type annotations in the hex editor. By using Binary Templates, reverse engineers can quickly analyze complex file formats without manual annotation.

For information about data types in general, see [Data Types](#5.2). For information about plugins, see [Lua Plugin System](#4.1).

## Architecture Overview

The Binary Template system consists of several components that work together to parse, execute, and apply templates to binary files.

```mermaid
flowchart TD
    subgraph "Template System"
        TemplateFile["Template File (.bt)"]
        Preprocessor["Preprocessor"]
        Parser["Parser"]
        Executor["Executor"]
        Interface["Document Interface"]
    end
    
    subgraph "REHex Document"
        Document["Document"]
        Comments["Comments"]
        DataTypes["Data Types"]
    end
    
    TemplateFile --> Preprocessor
    Preprocessor --> Parser
    Parser --> Executor
    Executor --> Interface
    Interface --> Document
    Document --> Comments
    Document --> DataTypes
```

Sources: [plugins/binary-template/plugin.lua:249-252](), [plugins/binary-template/executor.lua:188-244]()

### Core Components

The Binary Template system consists of three main components:

```mermaid
classDiagram
    class "Parser" {
        +parse_text()
        -_parse_error()
        -_capture_type()
        -_capture_name()
    }
    
    class "Executor" {
        +execute()
        -_builtin_functions
        -_builtin_types
        -_eval_statement()
        -_template_error()
    }
    
    class "Interface" {
        +set_data_type()
        +set_comment()
        +read_data()
        +file_length()
        +print()
        +yield()
    }
    
    Parser --> Executor : Parsed AST
    Executor --> Interface : Calls
```

1. **Preprocessor**: Handles preprocessing of the template file, including directives
2. **Parser**: Converts the template code into an abstract syntax tree (AST)
3. **Executor**: Interprets the AST and applies the template to the document using the interface

Sources: [plugins/binary-template/parser.lua:17-629](), [plugins/binary-template/executor.lua:16-1004](), [plugins/binary-template/plugin.lua:187-244]()

## Template Language

Binary Templates in REHex use a C-like language that allows you to declaratively describe binary file structures. The language supports variables, arrays, structs, enums, and functions.

### Basic Syntax

The template language resembles C syntax with declarations, statements, expressions, and control structures:

```
// Variable declarations
int32_t header_size;
char magic[4];

// Struct definitions
struct Record {
    int32_t id;
    int32_t offset;
    int32_t size;
};

// Arrays
Record entries[header_size];
```

When a file variable is declared, it automatically:
1. Reads the appropriate data from the file
2. Creates a comment with the variable name
3. Assigns the proper data type to that region

Sources: [plugins/binary-template/parser.lua:344-475](), [plugins/binary-template/executor.lua:471-525]()

### Data Types

```mermaid
graph TD
    subgraph "Built-in Types"
        IntegerTypes["Integer Types\n(int8_t, uint8_t, int16_t, etc.)"]
        FloatTypes["Float Types\n(float, double)"]
        CharTypes["Character Types\n(char)"]
        StringType["String Type"]
    end
    
    subgraph "User-defined Types"
        Structs["Structs"]
        Enums["Enums"]
        Typedefs["Typedefs"]
    end
    
    IntegerTypes --> DataType
    FloatTypes --> DataType
    CharTypes --> DataType
    StringType --> DataType
    Structs --> DataType
    Enums --> DataType
    Typedefs --> DataType
    
    DataType["All Data Types"]
```

The template language includes a variety of built-in types:

| Type | Size (bytes) | Description |
|------|--------------|-------------|
| char | 1 | Signed 8-bit character |
| int8_t | 1 | Signed 8-bit integer |
| uint8_t | 1 | Unsigned 8-bit integer |
| int16_t | 2 | Signed 16-bit integer |
| uint16_t | 2 | Unsigned 16-bit integer |
| int32_t | 4 | Signed 32-bit integer |
| uint32_t | 4 | Unsigned 32-bit integer |
| int64_t | 8 | Signed 64-bit integer |
| uint64_t | 8 | Unsigned 64-bit integer |
| float | 4 | 32-bit floating point |
| double | 8 | 64-bit floating point |
| string | variable | String type |

Sources: [plugins/binary-template/executor.lua:471-525]()

### Structs and Enums

```mermaid
graph TD
    subgraph "Struct Definition"
        StructDef["struct MyStruct { ... }"]
        StructMembers["Members (variables)"]
        StructCode["Internal Code"]
    end
    
    subgraph "Enum Definition"
        EnumDef["enum <type> MyEnum { ... }"]
        EnumMembers["Members (constants)"]
    end
    
    subgraph "Usage"
        Declaration["struct MyStruct variable;"]
        ArrayDecl["struct MyStruct array[10];"]
    end
    
    StructDef --> StructMembers
    StructDef --> StructCode
    EnumDef --> EnumMembers
    StructDef --> Declaration
    StructDef --> ArrayDecl
```

Structs and enums allow you to define complex data structures:

```
struct Header {
    char magic[4];
    uint32_t version;
    uint32_t entry_count;
    
    // Code within structs is executed when the struct is instantiated
    if(magic[0] != 'F' || magic[1] != 'I' || magic[2] != 'L' || magic[3] != 'E') {
        Error("Invalid magic number");
    }
};

// Define an enum
enum <int16_t> FileType {
    BINARY = 0,
    TEXT = 1,
    DATA = 2,
    // Note: trailing commas are allowed since v0.61.0
};
```

Sources: [plugins/binary-template/parser.lua:503-526](), [plugins/binary-template/parser.lua:530-546]()

### Functions and Control Flow

The template language supports defining custom functions:

```
void ProcessChunk(uint32_t size) {
    // Function body
    local uint32_t i;
    for(i = 0; i < size; i++) {
        // Process each element
    }
}
```

Control flow statements include:
- `if`/`else if`/`else`
- `for` loops
- `while` loops
- `switch` statements
- `break` and `continue`

Sources: [plugins/binary-template/parser.lua:548-629]()

## Byte Order Handling

Templates support specifying the byte order for interpreting multi-byte values:

```
// Set to big-endian mode
BigEndian();
uint32_t be_value;  // Read as big-endian

// Switch to little-endian mode
LittleEndian();
uint32_t le_value;  // Read as little-endian
```

Sources: [plugins/binary-template/executor.lua:534-548]()

## Built-in Functions

The template system provides a rich set of built-in functions for working with binary data.

### I/O Functions

```mermaid
graph TD
    subgraph "Position Control"
        FTell["FTell()"]
        FSeek["FSeek(offset)"]
        FSkip["FSkip(relative_offset)"]
    end
    
    subgraph "File Information"
        FileSize["FileSize()"]
        FEof["FEof()"]
    end
    
    subgraph "Byte Order"
        BigEndian["BigEndian()"]
        LittleEndian["LittleEndian()"]
        IsBigEndian["IsBigEndian()"]
        IsLittleEndian["IsLittleEndian()"]
    end
    
    FTell --> PositionValue["Current Position"]
    FSeek --> NewPosition["Position Changed"]
    FSkip --> NewPosition
    FileSize --> FileSizeValue["File Size"]
    FEof --> EOFState["End of File State"]
```

The I/O functions allow you to control the current read position and check file information:

| Function | Description |
|----------|-------------|
| `BigEndian()` | Switch to big-endian mode |
| `LittleEndian()` | Switch to little-endian mode |
| `FEof()` | Check if at end of file |
| `FileSize()` | Get the file size |
| `FSeek(offset)` | Move to absolute position |
| `FSkip(offset)` | Move relative to current position |
| `FTell()` | Get the current position |

Sources: [plugins/binary-template/executor.lua:534-584](), [help/pages/bt-funcs.tt:18-92]()

### Read Functions

```mermaid
graph TD
    subgraph "Integer Reads"
        ReadI8["ReadI8(offset)"]
        ReadU8["ReadU8(offset)"]
        ReadI16["ReadI16(offset)"]
        ReadU16["ReadU16(offset)"]
        ReadI32["ReadI32(offset)"]
        ReadU32["ReadU32(offset)"]
        ReadI64["ReadI64(offset)"]
        ReadU64["ReadU64(offset)"]
    end
    
    subgraph "Float Reads"
        ReadFloat["ReadFloat(offset)"]
        ReadDouble["ReadDouble(offset)"]
    end
    
    subgraph "String Reads"
        ReadString["ReadString(offset, term_char, max_length)"]
    end
    
    ReadI8 --> SignedValue["Signed Value"]
    ReadU8 --> UnsignedValue["Unsigned Value"]
    ReadString --> StringValue["String Value"]
```

Functions to read values from the file:

| Function | Description |
|----------|-------------|
| `ReadI8(offset)` | Read signed 8-bit integer |
| `ReadU8(offset)` | Read unsigned 8-bit integer |
| `ReadI16(offset)` | Read signed 16-bit integer |
| `ReadU16(offset)` | Read unsigned 16-bit integer |
| `ReadI32(offset)` | Read signed 32-bit integer |
| `ReadU32(offset)` | Read unsigned 32-bit integer |
| `ReadI64(offset)` | Read signed 64-bit integer |
| `ReadU64(offset)` | Read unsigned 64-bit integer |
| `ReadFloat(offset)` | Read 32-bit float |
| `ReadDouble(offset)` | Read 64-bit double |
| `ReadString(offset, term_char, max_length)` | Read string until terminator or max length |

Sources: [plugins/binary-template/executor.lua:682-731](), [help/pages/bt-funcs.tt:93-126]()

### Array Functions

```mermaid
graph TD
    subgraph "Array Information"
        ArrayLength["ArrayLength(array)"]
    end
    
    subgraph "Array Modification"
        ArrayResize["ArrayResize(array, size)"]
        ArrayExtend["ArrayExtend(array, count)"]
        ArrayPush["ArrayPush(array, value)"]
        ArrayPop["ArrayPop(array)"]
    end
    
    ArrayLength --> Size["Array Size"]
    ArrayResize --> NewSize["Modified Array"]
    ArrayExtend --> Extended["Extended Array"]
    ArrayPush --> PushedArray["Array with New Element"]
    ArrayPop --> PoppedValue["Removed Value"]
```

Functions for working with arrays:

| Function | Description |
|----------|-------------|
| `ArrayLength(array)` | Get number of elements in array |
| `ArrayResize(array, size, args...)` | Resize array, optionally with struct arguments |
| `ArrayExtend(array, count, args...)` | Add elements to array, optionally with struct arguments |
| `ArrayPush(array, value)` | Add element to end of array (local only) |
| `ArrayPop(array)` | Remove and return last element (local only) |
| `ArrayIndex` | Get current index when iterating struct arrays |

Sources: [plugins/binary-template/executor.lua:738-926](), [help/pages/bt-funcs.tt:164-238]()

### Output and Debugging Functions

```mermaid
graph TD
    subgraph "Output Functions"
        Printf["Printf(format, ...)"]
        SPrintf["SPrintf(format, ...)"]
    end
    
    subgraph "Error Handling"
        Error["Error(format, ...)"]
    end
    
    Printf --> ConsoleOutput["Console Output"]
    SPrintf --> FormattedString["String Value"]
    Error --> TemplateAbort["Template Execution Aborted"]
```

Functions for output and debugging:

| Function | Description |
|----------|-------------|
| `Printf(format, ...)` | Print formatted message to console |
| `SPrintf(format, ...)` | Create formatted string |
| `Error(format, ...)` | Abort with error message |

Sources: [plugins/binary-template/executor.lua:657-673](), [help/pages/bt-funcs.tt:137-162]()

### Metadata Functions

```mermaid
graph TD
    subgraph "Annotation Functions"
        SetComment["SetComment(offset, length, text)"]
        OffsetOf["OffsetOf(variable)"]
    end
    
    SetComment --> DocumentComment["Document Comment"]
    OffsetOf --> FileOffset["File Offset"]
```

Functions for working with document metadata:

| Function | Description |
|----------|-------------|
| `SetComment(offset, length, text)` | Set comment on range of bytes |
| `OffsetOf(variable)` | Get file offset of variable |
| `StringLengthBytes(string)` | Get length of string in bytes |

Sources: [plugins/binary-template/executor.lua:912-934](), [help/pages/bt-funcs.tt:252-260]()

## Using Binary Templates

### Template Dialog

To apply a template to a file, select "Execute binary template / script..." from the Tools menu:

```mermaid
graph TD
    subgraph "Template Dialog"
        TemplateChoice["Template Selection"]
        Browse["Browse..."]
        RangeOptions["Range Options\n- Whole file\n- Selection only\n- From cursor"]
    end
    
    TemplateChoice --> SelectedTemplate["Selected Template"]
    Browse --> CustomTemplate["Custom Template"]
    RangeOptions --> TargetRange["Target Range"]
    
    SelectedTemplate --> Execute["Execute Template"]
    CustomTemplate --> Execute
    TargetRange --> Execute
```

The dialog allows you to:
1. Select from built-in templates
2. Browse for custom templates
3. Choose the range to which the template should be applied

Sources: [plugins/binary-template/plugin.lua:63-268]()

### Template Locations

REHex looks for templates in:
- The `templates/` subdirectory of the plugin directory
- Recently used templates are remembered between sessions

Sources: [plugins/binary-template/plugin.lua:21-56](), [plugins/binary-template/plugin.lua:72-85]()

### Execution Process

When a template is executed:

1. The template file is preprocessed
2. The preprocessed code is parsed into an abstract syntax tree
3. The executor interprets the AST
4. File variables are declared and create annotations
5. Control structures and function calls are executed
6. Document is updated with comments and data types

Sources: [plugins/binary-template/plugin.lua:246-266]()

## Example Template

Here's a simple example of a binary template for a hypothetical file format:

```
// Set to little-endian byte order
LittleEndian();

// Define header structure
struct Header {
    char magic[4];
    uint32_t version;
    uint32_t num_entries;
    
    // Validate magic number
    if(magic[0] != 'F' || magic[1] != 'I' || magic[2] != 'L' || magic[3] != 'E') {
        Error("Invalid magic number");
    }
    
    // Print version information
    Printf("File version: %d", version);
};

// Declare a header at the beginning of the file
Header header;

// Define entry structure
struct Entry {
    uint32_t id;
    uint32_t offset;
    uint32_t size;
};

// Declare an array of entries
Entry entries[header.num_entries];

// Process each entry
local uint32_t i;
for(i = 0; i < header.num_entries; i++) {
    // Jump to the entry data
    FSeek(entries[i].offset);
    
    // Set a comment describing the entry
    SetComment(entries[i].offset, entries[i].size, 
        SPrintf("Entry %d data", entries[i].id));
}
```

This template will:
1. Parse a file header with magic number and entry count
2. Parse an array of entry structures
3. Add comments for each entry's data section

Sources: [help/pages/bt-funcs.tt:224-234]()

## Performance Considerations

For templates processing large files or with many declarations:

1. REHex includes optimizations for templates with many variable declarations
2. The executor yields periodically to keep the UI responsive
3. A progress dialog is shown during template execution
4. Template execution can be cancelled by the user

Sources: [plugins/binary-template/plugin.lua:172-231](), [plugins/binary-template/executor.lua:793-792]()

---

# Page: Thread Pool

# Thread Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HierarchicalByteAccumulator.cpp](src/HierarchicalByteAccumulator.cpp)
- [src/HierarchicalByteAccumulator.hpp](src/HierarchicalByteAccumulator.hpp)
- [src/LRUCache.hpp](src/LRUCache.hpp)
- [src/RangeProcessor.cpp](src/RangeProcessor.cpp)
- [src/RangeProcessor.hpp](src/RangeProcessor.hpp)
- [src/ThreadPool.cpp](src/ThreadPool.cpp)
- [src/ThreadPool.hpp](src/ThreadPool.hpp)
- [tests/HierarchicalByteAccumulator.cpp](tests/HierarchicalByteAccumulator.cpp)

</details>



## Purpose and Scope

The Thread Pool system in REHex provides a centralized mechanism for performing long-running operations in background threads without blocking the UI. It enables parallel processing of data while maintaining application responsiveness, with support for task prioritization and concurrency control. This documentation covers the ThreadPool implementation and how other components in the application utilize it for background processing.

## Architecture Overview

The Thread Pool consists of a centralized manager (ThreadPool class) that maintains a collection of worker threads and distributes tasks to them based on priority and availability. The system supports task prioritization, concurrent execution control, and lifecycle management operations (pausing, resuming, and cancellation).

```mermaid
graph TD
    subgraph "Thread Pool System"
        ThreadPool["ThreadPool"]
        WorkerThreads["Worker Threads"]
        TaskQueues["Task Queues (by priority)"]
        TaskHandle["TaskHandle"]
    end

    App["Application"]
    RangeProcessor["RangeProcessor"]
    HBA["HierarchicalByteAccumulator"]

    App --> ThreadPool
    RangeProcessor --> ThreadPool
    HBA --> ThreadPool

    ThreadPool --> WorkerThreads
    ThreadPool --> TaskQueues
    ThreadPool -- "provides" --> TaskHandle
    
    WorkerThreads -- "process" --> TaskQueues
    TaskHandle -- "controls" --> TaskQueues
```

Sources: [src/ThreadPool.hpp:31-252](), [src/ThreadPool.cpp:26-216]()

## Core Components

### ThreadPool Class

The `ThreadPool` class is the central manager that:
- Maintains a pool of worker threads
- Manages task queues at different priority levels
- Provides interfaces for queuing and controlling tasks

```mermaid
classDiagram
    class ThreadPool {
        -shared_mutex task_queues_mutex
        -condition_variable_any task_queues_cv
        -vector~Task*~ task_queues[4]
        -bool stopping
        -vector~thread~ workers
        +ThreadPool(unsigned int num_threads)
        +~ThreadPool()
        +rescale(unsigned int num_threads)
        +TaskHandle queue_task(function~bool()~ func, int max_concurrency, TaskPriority priority)
        +TaskHandle queue_task(function~void()~ func, TaskPriority priority)
        -worker_main()
        -clear_threads()
        -bool in_worker_thread()
    }
    
    class Task {
        +function~bool()~ func
        +atomic~int~ max_concurrency
        +int current_concurrency
        +mutex concurrency_mutex
        +shared_mutex task_mutex
        +condition_variable_any finished_cv
        +atomic~bool~ finished
        +atomic~bool~ paused
        +unsigned int restart_count
    }
    
    class TaskHandle {
        -Task* task
        -ThreadPool* pool
        -TaskPriority priority
        -size_t task_idx
        +join()
        +bool finished()
        +pause()
        +resume()
        +bool paused()
        +finish()
        +restart()
        +change_concurrency(int max_concurrency)
    }
    
    class TaskPriority {
        <<enumeration>>
        UI = 0
        HIGH = 1
        NORMAL = 2
        LOW = 3  
    }
    
    ThreadPool -- Task : contains
    ThreadPool -- TaskHandle : creates
    TaskHandle --> Task : references
    ThreadPool -- TaskPriority : uses
```

Sources: [src/ThreadPool.hpp:31-252](), [src/ThreadPool.cpp:26-216]()

### Task Representation

Tasks in the Thread Pool are represented by:

1. **Task Structure**: An internal representation containing:
   - The function to execute
   - Concurrency control variables
   - State flags (finished, paused)
   - Synchronization mechanisms

2. **TaskHandle Class**: The public interface that allows client code to:
   - Wait for task completion (`join()`)
   - Check task status (`finished()`, `paused()`)
   - Control task execution (`pause()`, `resume()`, `finish()`, `restart()`)
   - Adjust task concurrency (`change_concurrency()`)

Sources: [src/ThreadPool.hpp:48-71](), [src/ThreadPool.hpp:87-169](), [src/ThreadPool.cpp:226-396]()

## Task Priority System

The ThreadPool implements four priority levels for tasks:

| Priority Level | Enum Value | Purpose |
|----------------|------------|---------|
| UI | 0 | Tasks directly affecting UI responsiveness |
| HIGH | 1 | Urgent background operations |
| NORMAL | 2 | Standard background operations |
| LOW | 3 | Low-importance operations that can wait |

Tasks with higher priority are always processed before lower-priority tasks. Within each priority level, the system attempts to distribute worker time evenly among tasks.

Sources: [src/ThreadPool.hpp:38-45](), [src/ThreadPool.cpp:132-146]()

## Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Queued: queue_task()
    
    Queued --> Running: worker picks up task
    Running --> Paused: pause()
    Paused --> Queued: resume()
    
    Running --> Finished: func returns true
    Running --> Queued: func returns false
    
    Queued --> Finished: finish()
    Paused --> Finished: finish()
    Running --> Finished: finish()
    
    Finished --> [*]: join()
    
    Finished --> Queued: restart()
```

Sources: [src/ThreadPool.cpp:74-111](), [src/ThreadPool.cpp:113-216](), [src/ThreadPool.cpp:275-396]()

### Task Creation and Queuing

Tasks are added to the Thread Pool using one of two `queue_task` methods:

1. **Long-running/iterative tasks**: Takes a function returning `bool` to indicate completion:
   ```cpp
   TaskHandle queue_task(const std::function<bool()> &func, int max_concurrency = 1, TaskPriority priority = TaskPriority::NORMAL);
   ```

2. **One-shot tasks**: Takes a `void` function that runs once and completes:
   ```cpp
   TaskHandle queue_task(const std::function<void()> &func, TaskPriority priority = TaskPriority::NORMAL);
   ```

Each queued task returns a `TaskHandle` that the client must keep to manage the task's lifecycle.

Sources: [src/ThreadPool.hpp:192-236](), [src/ThreadPool.cpp:74-111]()

### Task Execution

Worker threads continuously check the task queues in priority order, looking for tasks that:
1. Are not finished
2. Are not paused
3. Haven't exceeded their concurrency limit

When a suitable task is found, the worker:
1. Increments the task's concurrency counter
2. Executes the task function
3. Updates the task state based on the return value

Tasks returning `true` are marked as finished, while those returning `false` will be executed again.

Sources: [src/ThreadPool.cpp:113-216]()

### Task Control

The `TaskHandle` provides several methods to control task execution:

| Method | Purpose |
|--------|---------|
| `join()` | Wait for task completion and clean up resources |
| `finished()` | Check if task has completed |
| `pause()` | Temporarily stop task execution |
| `resume()` | Continue a paused task |
| `finish()` | Force task completion (cancellation) |
| `restart()` | Reset a task to run again |
| `change_concurrency()` | Adjust maximum parallel executions |

Sources: [src/ThreadPool.hpp:87-169](), [src/ThreadPool.cpp:226-396]()

## Thread Management

The ThreadPool creates and manages a configurable number of worker threads. The number of threads can be changed at runtime using the `rescale()` method:

```cpp
void rescale(unsigned int num_threads);
```

This method stops all existing worker threads and creates a new set with the specified count.

Sources: [src/ThreadPool.hpp:177-189](), [src/ThreadPool.cpp:38-72]()

## Thread Safety

The ThreadPool implements several synchronization mechanisms to ensure thread safety:

1. **Task Queue Protection**: A shared mutex (`task_queues_mutex`) protects access to the task queues
2. **Task State Synchronization**: Individual tasks use mutexes and atomic variables
3. **Worker Notification**: Condition variables signal workers when new tasks arrive
4. **Task Completion Notification**: Condition variables signal waiting clients when tasks finish

The implementation carefully manages lock ordering to prevent deadlocks while maximizing concurrency.

Sources: [src/ThreadPool.hpp:73-78](), [src/ThreadPool.cpp:113-216]()

## Integration Examples

### RangeProcessor

The `RangeProcessor` class uses ThreadPool to process data ranges in parallel chunks:

```mermaid
graph TD
    subgraph "Range Processing System"
        RangeProcessor["RangeProcessor"]
        WorkFunc["Work Function"]
        Ranges["Byte Ranges"]
    end
    
    subgraph "Thread Pool System"
        ThreadPool["ThreadPool"]
        TaskHandle["TaskHandle"]
    end
    
    Client["Client Code"] --> RangeProcessor
    RangeProcessor -- "creates task" --> ThreadPool
    ThreadPool -- "returns" --> TaskHandle
    RangeProcessor -- "stores" --> TaskHandle
    
    RangeProcessor -- "divides into" --> Ranges
    TaskHandle -- "executes" --> WorkFunc
    WorkFunc -- "processes" --> Ranges
```

The `RangeProcessor`:
1. Divides work into manageable chunks
2. Queues tasks in the ThreadPool to process those chunks
3. Manages dependencies between ranges (preventing parallel processing of overlapping ranges)

Sources: [src/RangeProcessor.hpp:32-152](), [src/RangeProcessor.cpp:30-306]()

### HierarchicalByteAccumulator

The `HierarchicalByteAccumulator` uses ThreadPool to build statistics about byte values in a document:

```mermaid
graph TD
    subgraph "Hierarchical Byte Accumulator"
        HBA["HierarchicalByteAccumulator"]
        L1Cache["L1 Cache"]
        L2Cache["L2 Cache"]
        Result["Final Result"]
    end
    
    subgraph "Thread Pool System"
        ThreadPool["ThreadPool"]
        TaskHandle["TaskHandle"]
    end
    
    DataView["DataView"] --> HBA
    HBA -- "creates task" --> ThreadPool
    ThreadPool -- "returns" --> TaskHandle
    HBA -- "stores" --> TaskHandle
    
    TaskHandle -- "processes chunks" --> L2Cache
    L2Cache -- "updates" --> L1Cache
    L1Cache -- "builds" --> Result
```

The `HierarchicalByteAccumulator`:
1. Breaks a document into chunks for parallel processing
2. Uses ThreadPool for background analysis of document chunks
3. Implements a two-level caching system (L1 and L2) for efficient updates
4. Reacts to document modifications by selectively updating affected ranges

Sources: [src/HierarchicalByteAccumulator.hpp:32-198](), [src/HierarchicalByteAccumulator.cpp:26-673]()

## Best Practices for Using ThreadPool

1. **Task Design**:
   - Keep tasks relatively small or make them yield frequently
   - Return `true` when a task is finished
   - Return `false` to have a task rescheduled
   - Ensure tasks are thread-safe

2. **Task Lifecycle Management**:
   - Always call `join()` on `TaskHandle` objects before they are destroyed
   - Use `pause()` and `resume()` for temporary suspension
   - Use appropriate priority levels

3. **Worker Thread Considerations**:
   - Avoid calling ThreadPool methods from within worker threads
   - Be cautious with UI interaction from worker threads

Sources: [src/ThreadPool.hpp:112-169](), [src/ThreadPool.hpp:192-236]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mac-ci.yml](.github/workflows/mac-ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.osx](Makefile.osx)
- [Makefile.win](Makefile.win)
- [include/gcc-win-include/wingdi.h](include/gcc-win-include/wingdi.h)
- [msvc/all-tests/all-tests.vcxproj](msvc/all-tests/all-tests.vcxproj)
- [msvc/all-tests/all-tests.vcxproj.filters](msvc/all-tests/all-tests.vcxproj.filters)
- [msvc/rehex.vcxproj](msvc/rehex.vcxproj)
- [msvc/rehex.vcxproj.filters](msvc/rehex.vcxproj.filters)
- [msvc/resources/resources.vcxproj.filters](msvc/resources/resources.vcxproj.filters)
- [res/SOURCES.md](res/SOURCES.md)
- [tools/mac-build-dependencies.sh](tools/mac-build-dependencies.sh)

</details>



This guide provides essential information for developers interested in contributing to REHex (Reverse Engineer's Hex Editor). It covers the build process, development environment setup, project structure, and testing procedures across different platforms.

For user-oriented documentation, see the [Overview](#1).

## Development Environment Setup

### Prerequisites

To build REHex from source, you'll need the following dependencies:

- C++ compiler with C++11/C++20 support (depending on Botan version)
- wxWidgets 3.x (built with support for base, core, aui, propgrid, adv, and net)
- Botan 2.x or 3.x (cryptographic library) 
- Capstone (disassembly framework)
- Jansson (JSON library)
- Lua 5.3 or compatible
- GNU Libunistring
- pkg-config (for dependency detection)

Additionally, platform-specific tools may be required:

- Windows: Visual Studio or MinGW
- macOS: Xcode command line tools
- Linux: GTK development libraries

Sources: [Makefile:73-85](), [tools/mac-build-dependencies.sh:17-63]()

### Build System Overview

```mermaid
graph TD
    subgraph "Build Process"
        A["Configuration Detection"]
        B["Dependency Resolution"]
        C["Resource Generation"]
        D["Compilation"]
        E["Linking"]
        F["Testing"]
        G["Installation"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    subgraph "Build Configurations"
        Debug["Debug Build"]
        Release["Release Build"]
        Profile["Profile Build"]
    end

    D --> Debug
    D --> Release
    D --> Profile
```

Sources: [Makefile:73-125]()

## Building REHex

REHex uses a GNU Make-based build system with platform-specific extensions for Windows and macOS.

### Building on Linux/Unix

```bash
# Default release build
make -j$(nproc)

# Debug build
make BUILD_TYPE=debug -j$(nproc)

# Run tests
make check

# Install
make install
```

Sources: [Makefile:165-182]()

### Building on Windows

#### Using Visual Studio

1. Open the solution file `msvc/rehex.sln` in Visual Studio
2. Select the desired configuration (Debug/Release)
3. Build the solution

#### Using MinGW

```bash
# Build with MinGW
make -f Makefile.win -j$(nproc)

# Create a distribution package
make -f Makefile.win windist
```

Sources: [Makefile.win:1-62](), [msvc/rehex.vcxproj:1-411]()

### Building on macOS

```bash
# Set up dependencies
source tools/mac-build-dependencies.sh

# Build the application bundle
make -f Makefile.osx -j$(sysctl -n hw.logicalcpu)

# Create a DMG file
make -f Makefile.osx REHex.dmg
```

Sources: [Makefile.osx:1-114](), [tools/mac-build-dependencies.sh:1-50](), [.github/workflows/mac-ci.yml:1-46]()

## Project Structure

```mermaid
graph LR
    subgraph "Repository Components"
        Source["src/ - Source Code"]
        Include["include/ - Headers"]
        Resources["res/ - Resources"]
        Tests["tests/ - Test Suite"]
        Tools["tools/ - Build Tools"]
        Plugins["plugins/ - Plugin Modules"]
        WxLua["wxLua/ - Lua Bindings"]
    end

    subgraph "Build Outputs"
        Application["rehex - Main Application"]
        TestExe["all-tests - Test Suite"]
        PluginLibs["Plugin Libraries"]
    end

    Source --> Application
    Include --> Application
    Resources --> Application
    WxLua --> Application
    Source --> TestExe
    Tests --> TestExe
    Plugins --> PluginLibs
```

Sources: [Makefile:337-452](), [Makefile:453-615]()

### Key Components

```mermaid
classDiagram
    class Document {
        +Buffer buffer
        +Read/write operations
        +Metadata management
        +Undo/redo functionality
    }
    
    class Buffer {
        +Data storage
        +File I/O
        +Memory management
    }
    
    class DocumentCtrl {
        +UI representation
        +Rendering
        +User interaction
    }
    
    class MainWindow {
        +Application window
        +Menu handling
        +Tab management
    }
    
    class ToolPanel {
        +Tool functionality
        +UI elements
    }
    
    class PluginSystem {
        +Plugin loading
        +Lua integration
    }
    
    Document --> Buffer
    DocumentCtrl --> Document
    MainWindow --> DocumentCtrl
    MainWindow --> ToolPanel
    MainWindow --> PluginSystem
```

Sources: [Makefile:337-452]()

## Resource Generation

REHex embeds various resources (images, text files) into the binary. The build system handles this automatically using the `embed` tool.

```mermaid
graph TD
    subgraph "Resource Generation Process"
        PNGFiles["PNG Files (.png)"]
        GIFFiles["GIF Files (.gif)"]
        TextFiles["Text Files (.txt, .lua)"]
        EmbedTool["embed Tool"]
        CSource["C Source Files (.c)"]
        HeaderFiles["Header Files (.h)"]
        ApplicationBuild["Application Build"]
    end

    PNGFiles --> EmbedTool
    GIFFiles --> EmbedTool
    TextFiles --> EmbedTool
    EmbedTool --> CSource
    EmbedTool --> HeaderFiles
    CSource --> ApplicationBuild
    HeaderFiles --> ApplicationBuild
```

Sources: [Makefile:641-671](), [Makefile:617-621]()

## Testing

REHex uses Google Test for unit testing. The test suite is built as a separate executable.

```bash
# Build and run tests
make check
```

The test suite covers many components including:

- Buffer operations
- Document functionality
- UI components
- Data structures
- Plugins

Sources: [Makefile:174-181](), [Makefile:458-611]()

## Lua Integration

REHex uses wxLua to provide Lua scripting capabilities. The build system generates bindings automatically.

```mermaid
graph TD
    subgraph "Lua Integration"
        LuaBindingsDef["Binding Definitions (.i, .lua)"]
        wxLuaBindings["wxLua Binding Generator"]
        BindingsCPP["Generated C++ Bindings"]
        PluginLoader["LuaPluginLoader"]
        REHexAPI["REHex Lua API"]
    end

    LuaBindingsDef --> wxLuaBindings
    wxLuaBindings --> BindingsCPP
    BindingsCPP --> PluginLoader
    PluginLoader --> REHexAPI
```

Sources: [Makefile:653-660](), [Makefile:662-664]()

## Platform Compatibility

REHex supports multiple platforms with platform-specific adaptations:

### Linux/Unix
- Standard build process
- Native GTK integration

### Windows
- Visual Studio project files for MSVC
- MinGW support via Makefile.win
- Special considerations for resource compilation

### macOS
- Native application bundle generation
- Special handling for universal binary (arm64/x86_64)
- DMG creation script

Sources: [Makefile:127-135](), [Makefile.win:1-62](), [Makefile.osx:1-114](), [tools/mac-build-dependencies.sh:61-63]()

## Contributing Guidelines

When contributing to REHex:

1. Ensure your code compiles on all supported platforms
2. Write tests for new functionality
3. Update documentation as needed
4. Format code consistently with the existing style
5. Follow the GitHub pull request workflow

### Debugging and Profiling

REHex supports different build types to help with development:

- Debug builds (`BUILD_TYPE=debug`): Include debugging symbols
- Release builds (`BUILD_TYPE=release`): Optimized with `-O2`
- Profile builds (`BUILD_TYPE=profile`): Include profiling information

Sources: [Makefile:101-121]()

## Dependencies Management

Dependencies are handled differently across platforms:

- Linux: pkg-config for detection, system packages
- Windows: Bundled with source or via Visual Studio property sheets
- macOS: Script-based dependency building (`mac-build-dependencies.sh`)

The macOS dependency script builds universal binaries supporting both Intel and Apple Silicon architectures.

Sources: [tools/mac-build-dependencies.sh:1-1033](), [.github/workflows/mac-ci.yml:22-29]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mac-ci.yml](.github/workflows/mac-ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.osx](Makefile.osx)
- [Makefile.win](Makefile.win)
- [include/gcc-win-include/wingdi.h](include/gcc-win-include/wingdi.h)
- [msvc/all-tests/all-tests.vcxproj](msvc/all-tests/all-tests.vcxproj)
- [msvc/all-tests/all-tests.vcxproj.filters](msvc/all-tests/all-tests.vcxproj.filters)
- [msvc/rehex.vcxproj](msvc/rehex.vcxproj)
- [msvc/rehex.vcxproj.filters](msvc/rehex.vcxproj.filters)
- [msvc/resources/resources.vcxproj.filters](msvc/resources/resources.vcxproj.filters)
- [res/SOURCES.md](res/SOURCES.md)
- [tools/mac-build-dependencies.sh](tools/mac-build-dependencies.sh)

</details>



This document describes the build system for the REHex project, explaining how to build the software from source code across different platforms. It provides detailed information about build dependencies, configuration options, and platform-specific build processes.

## Overview

REHex utilizes a flexible build system based primarily on GNU Make, with additional support for Visual Studio on Windows and specialized macOS build tools. The build system supports three main platforms:

1. Linux/Unix (using standard Makefile)
2. Windows (using either Makefile.win or Visual Studio)
3. macOS (using Makefile.osx with platform-specific helpers)

```mermaid
graph TD
    subgraph "Platform-Independent Components"
        MainMakefile["Main Makefile"]
        EmbedTool["Embed Tool"]
        CommonSources["Common Source Files"]
        TestFramework["Google Test Framework"]
    end
    
    subgraph "Platform-Specific Components"
        LinuxBuild["Linux Build"]
        WindowsMake["Windows Make Build"]
        WindowsVS["Windows VS Build"]
        MacOSBuild["macOS Build"]
    end
    
    subgraph "Build Outputs"
        LinuxBinary["Linux Binary (rehex)"]
        WindowsBinary["Windows Binary (rehex.exe)"]
        MacApp["macOS App Bundle (REHex.app)"]
        MacDMG["macOS Disk Image (REHex.dmg)"]
        TestBinary["Test Binary (all-tests)"]
    end
    
    MainMakefile --> LinuxBuild
    MainMakefile --> |"include Makefile"| WindowsMake
    MainMakefile --> |"include Makefile"| MacOSBuild
    
    EmbedTool --> MainMakefile
    CommonSources --> LinuxBuild
    CommonSources --> WindowsMake
    CommonSources --> WindowsVS
    CommonSources --> MacOSBuild
    
    TestFramework --> TestBinary
    
    LinuxBuild --> LinuxBinary
    LinuxBuild --> TestBinary
    
    WindowsMake --> WindowsBinary
    WindowsVS --> WindowsBinary
    
    MacOSBuild --> MacApp
    MacApp --> MacDMG
```

Sources: [Makefile:1-854](), [Makefile.win:1-64](), [Makefile.osx:1-114](), [msvc/rehex.vcxproj:1-1024]()

## Build Dependencies

REHex requires several external libraries to build:

| Dependency | Purpose | Pkg-config Name | 
|------------|---------|----------------|
| wxWidgets | GUI framework | Used via wx-config |
| Botan | Cryptography | botan-3 or botan-2 |
| Capstone | Disassembly engine | capstone |
| Jansson | JSON parsing | jansson |
| Lua | Scripting language | lua5.3 or lua |
| libunistring | Unicode string manipulation | - |

Additionally, the build system requires these tools:

- C/C++ compiler (GCC or Clang)
- GNU Make
- pkg-config
- Python 3 (for certain dependencies)

Sources: [Makefile:24-29](), [Makefile:74-87]()

## Basic Build Process

### Linux/Unix

The standard build process on Linux/Unix systems:

```bash
# Configure build type (optional, defaults to release)
export BUILD_TYPE=debug  # Options: release, debug, profile

# Build the main executable
make

# Run tests
make check

# Install (optional)
sudo make install
```

Sources: [Makefile:105-121](), [Makefile:166-166](), [Makefile:174-181](), [Makefile:782-803]()

### Build Types

The build system supports three main build types:

1. **Release** (default): Optimized build with `-O2` and `-DNDEBUG`
2. **Debug**: Debug build with `-ggdb`
3. **Profile**: Release build with profiling support (`-DREHEX_PROFILE`)

```mermaid
graph LR
    subgraph "Build Types"
        Release["Release\n(Default)\n-O2 -DNDEBUG"]
        Debug["Debug\n-ggdb"]
        Profile["Profile\n-O2 -DNDEBUG -DREHEX_PROFILE"]
    end
    
    BuildTypeSelection["BUILD_TYPE ?= release"] --> Release
    BuildTypeSelection --> |"BUILD_TYPE=debug"| Debug
    BuildTypeSelection --> |"BUILD_TYPE=profile"| Profile
    
    Release --> Optimization["Performance Optimized"]
    Debug --> DebuggingTools["Debugging Support"]
    Profile --> ProfilingInstrumentation["Profiling Support"]
```

Sources: [Makefile:101-121]()

## Resource Management

The build system handles resource embedding using a custom tool called `embed`. This tool converts binary resources (like images and license text) into C source code that can be compiled and linked into the application.

```mermaid
flowchart LR
    subgraph "Resource Files"
        PNGFiles["PNG Files\n*.png"]
        GIFFiles["GIF Files\n*.gif"]
        LicenseFile["LICENSE.txt"]
    end
    
    EmbedTool["tools/embed"]
    
    subgraph "Generated Source Files"
        ResourceCFiles["Resource C Files\nres/*.c"]
        ResourceHFiles["Resource Header Files\nres/*.h"]
    end
    
    PNGFiles --> EmbedTool
    GIFFiles --> EmbedTool
    LicenseFile --> EmbedTool
    
    EmbedTool --> ResourceCFiles
    EmbedTool --> ResourceHFiles
    
    ResourceCFiles --> |"Compilation"| ObjectFiles["Object Files\nres/*.o"]
    ObjectFiles --> |"Linking"| FinalExecutable["Final Executable"]
```

Sources: [Makefile:32-35](), [Makefile:617-651](), [.gitignore:13-99]()

## Windows Builds

REHex can be built on Windows using two different approaches:

### Using MinGW (Makefile.win)

```bash
make -f Makefile.win
```

This approach extends the main Makefile with Windows-specific settings and produces a native Windows executable.

### Using Visual Studio

The `msvc` directory contains Visual Studio project files for building on Windows:

1. Open the solution file (`rehex.sln`) in Visual Studio
2. Select the desired configuration (Debug/Release)
3. Build the solution

The Visual Studio build automatically generates version information and handles resource embedding.

Sources: [Makefile.win:1-64](), [msvc/rehex.vcxproj:1-1024](), [msvc/all-tests/all-tests.vcxproj:1-425]()

## macOS Builds

Building on macOS requires special handling for dependencies and app bundle creation:

```bash
# Build dependencies (first time only)
source tools/mac-build-dependencies.sh

# Build app bundle
make -f Makefile.osx

# Create disk image (optional)
make -f Makefile.osx REHex.dmg
```

The macOS build process creates a standard macOS application bundle (`REHex.app`) and optionally a disk image for distribution.

```mermaid
graph TD
    subgraph "macOS Build Process"
        MacDepScript["tools/mac-build-dependencies.sh"]
        MacMakefile["Makefile.osx"]
        MainMakefile["Makefile"]
        
        MacDepScript --> |"Builds dependencies"| Dependencies["Compiled Dependencies"]
        MainMakefile --> |"included by"| MacMakefile
        MacMakefile --> MainTarget["REHex.app"]
        MainTarget --> |"create disk image"| DMGTarget["REHex.dmg"]
        
        Dependencies --> MacMakefile
        
        subgraph "Dependencies Built"
            Botan["Botan"]
            Capstone["Capstone"]
            Jansson["Jansson"]
            Libiconv["libiconv"]
            Libunistring["libunistring"]
            Lua["Lua"]
            WxWidgets["wxWidgets"]
        end
        
        MacDepScript --> Botan
        MacDepScript --> Capstone
        MacDepScript --> Jansson
        MacDepScript --> Libiconv
        MacDepScript --> Libunistring
        MacDepScript --> Lua
        MacDepScript --> WxWidgets
    end
```

Sources: [Makefile.osx:1-114](), [tools/mac-build-dependencies.sh:1-1146](), [.github/workflows/mac-ci.yml:1-46]()

## Build Targets

The main build system provides several targets:

| Target | Description |
|--------|-------------|
| `all` (default) | Build the main executable |
| `check` | Run tests |
| `clean` | Remove build artifacts |
| `distclean` | More thorough cleaning |
| `install` | Install the application |
| `install-strip` | Install with stripped symbols |
| `uninstall` | Uninstall the application |
| `dist` | Create a distribution tarball |

Platform-specific targets include:
- Windows: `windist` (create Windows distribution)
- macOS: `REHex.app` (create app bundle), `REHex.dmg` (create disk image)

Sources: [Makefile:166-166](), [Makefile:174-181](), [Makefile:184-222](), [Makefile:782-824](), [Makefile:827-854](), [Makefile.win:47-60](), [Makefile.osx:64-108]()

## Plugin Build System

REHex supports plugins, which are built as part of the main build process and installed alongside the application:

```mermaid
graph TD
    subgraph "Plugin Build Process"
        MainMakefile["Main Makefile"]
        PluginList["Plugin List (PLUGINS)"]
        PluginMakefiles["Individual Plugin Makefiles"]
        
        MainMakefile --> |"iterates over"| PluginList
        PluginList --> |"for each plugin"| PluginMakefiles
        PluginMakefiles --> |"build"| CompiledPlugins["Compiled Plugins"]
        
        subgraph "Installation"
            InstallTarget["install target"]
            InstallPlugins["Install Plugins"]
        end
        
        MainMakefile --> InstallTarget
        InstallTarget --> InstallPlugins
        CompiledPlugins --> InstallPlugins
    end
```

Sources: [Makefile:776-780](), [Makefile:800-803](), [Makefile.win:56-60](), [Makefile.osx:77-81]()

## Continuous Integration

The project uses GitHub Actions for continuous integration, with separate workflows for different platforms. The CI builds the application, runs tests, and produces artifacts for each platform.

The macOS CI workflow uses the dependency build script to prepare the build environment before building and testing the application.

Sources: [.github/workflows/mac-ci.yml:1-46]()

## Advanced Build Configuration

### Installation Directories

The build system allows configuration of installation directories:

```
prefix      ?= /usr/local
exec_prefix ?= $(prefix)
bindir      ?= $(exec_prefix)/bin
datarootdir ?= $(prefix)/share
datadir     ?= $(datarootdir)
libdir      ?= $(exec_prefix)/lib
```

Sources: [Makefile:762-768]()

### Dependency Handling

The build system uses pkg-config to locate and get flags for dependencies:

```mermaid
graph TD
    subgraph "Dependency Resolution"
        PkgConfig["pkg-config"]
        WxConfig["wx-config"]
        
        PkgConfig --> BotanFlags["Botan Flags"]
        PkgConfig --> CapstoneFlags["Capstone Flags"]
        PkgConfig --> JanssonFlags["Jansson Flags"]
        PkgConfig --> LuaFlags["Lua Flags"]
        
        WxConfig --> WxFlags["wxWidgets Flags"]
        
        BuildFlags["Combined Build Flags"] --> CompilerFlags["CFLAGS/CXXFLAGS"]
        
        BotanFlags --> BuildFlags
        CapstoneFlags --> BuildFlags
        JanssonFlags --> BuildFlags
        LuaFlags --> BuildFlags
        WxFlags --> BuildFlags
    end
```

Sources: [Makefile:17-30](), [Makefile:74-97]()

## Conclusion

The REHex build system is designed to be flexible and support multiple platforms while maintaining a consistent build process. It handles resource embedding, dependency management, plugin integration, and platform-specific packaging to provide a complete build environment for the project.

For information about developing plugins for REHex, see the Plugin System documentation covered in section [4.1](#4.1).

---

# Page: Data Types

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BasicDataTypes.cpp](src/BasicDataTypes.cpp)
- [src/BasicDataTypes.hpp](src/BasicDataTypes.hpp)
- [src/DataType.cpp](src/DataType.cpp)
- [src/DataType.hpp](src/DataType.hpp)
- [src/DisassemblyRegion.cpp](src/DisassemblyRegion.cpp)
- [src/DisassemblyRegion.hpp](src/DisassemblyRegion.hpp)
- [src/DocumentCtrl.cpp](src/DocumentCtrl.cpp)
- [src/DocumentCtrl.hpp](src/DocumentCtrl.hpp)
- [tests/DisassemblyRegion.cpp](tests/DisassemblyRegion.cpp)
- [tests/DocumentCtrl.cpp](tests/DocumentCtrl.cpp)

</details>



This document explains the data type system in REHex, which allows for structured interpretation, display, and editing of binary data. The data type system enables the hex editor to understand and manipulate various types of data beyond raw bytes, including numeric values, assembly code, and custom structures.

## Overview of the Data Type System

The REHex data type system provides a framework for defining how different types of binary data should be interpreted, displayed, and edited. It consists of a registration mechanism for data types, a type definition system, and specialized UI components for interacting with different data types.

The system allows REHex to display and edit various data types including:
- Basic numeric types (integers, floats)
- Architecture-specific assembly code
- Custom user-defined types

### Data Type System Architecture

```mermaid
classDiagram
    class "DataTypeRegistry" {
        +static get_registration(string name)
        +static get_type(string name, json_t* options)
        +static sorted_by_group()
    }
    
    class "DataTypeRegistration" {
        +string name
        +string label
        +vector~string~ groups
        +get_type(json_t* options)
        +configurable()
        +configure(wxWindow* parent)
    }
    
    class "StaticDataTypeRegistration" {
        -shared_ptr~DataType~ m_type
    }
    
    class "ConfigurableDataTypeRegistration" {
        -DynamicDataTypeConfigurator m_configurator
        -DynamicDataTypeFactory m_factory
    }
    
    class "DataType" {
        +BitOffset word_size
        +RegionFactoryFunction region_factory
        +BitOffset region_fixed_size
        +CharacterEncoder* encoder
        +WithWordSize()
        +WithVariableSizeRegion()
        +WithFixedSizeRegion()
        +WithCharacterEncoder()
    }
    
    DataTypeRegistry -- DataTypeRegistration : manages
    DataTypeRegistration <|-- StaticDataTypeRegistration : extends
    DataTypeRegistration <|-- ConfigurableDataTypeRegistration : extends
    StaticDataTypeRegistration --> DataType : contains
    ConfigurableDataTypeRegistration ..> DataType : creates
```

Sources: [src/DataType.hpp:33-313](), [src/DataType.cpp:26-106]()

### Data Type Registration and Usage Flow

```mermaid
flowchart TD
    A["Create DataType<br>Object"] --> B["Register with<br>DataTypeRegistration"]
    B --> C["Store in<br>DataTypeRegistry"]
    
    D["Application Code"] --> E["Query DataTypeRegistry<br>get_registration()"]
    E --> F["Get DataType<br>get_type()"]
    F --> G["Create Region using<br>region_factory"]
    G --> H["Display in<br>DocumentCtrl"]
    
    I["User Edits Data"] --> J["Region Handles<br>Specialized Editing"]
    J --> K["Convert to/from<br>Binary Representation"]
    K --> L["Update Document"]
```

Sources: [src/DataType.hpp:108-186](), [src/DataType.cpp:140-185]()

## Core Components

The data type system consists of several core components that work together to provide a flexible framework for handling different types of binary data.

### DataType Class

The `DataType` class describes the characteristics of a data type and how to interact with it. It defines:

- `word_size`: The size of a unit of storage for this type
- `region_factory`: Function to create a Region class for viewing/editing
- `region_fixed_size`: Optional fixed size for regions
- `encoder`: Optional character encoder for text conversion

```mermaid
classDiagram
    class "DataType" {
        +BitOffset word_size
        +RegionFactoryFunction region_factory
        +BitOffset region_fixed_size
        +CharacterEncoder* encoder
        +WithWordSize()
        +WithVariableSizeRegion()
        +WithFixedSizeRegion()
        +WithCharacterEncoder()
    }
    
    class "DocumentCtrl::Region" {
        +calc_width()
        +calc_height()
        +draw()
    }
    
    class "DocumentCtrl::GenericDataRegion" {
        +offset_at_xy()
        +offset_near_xy()
        +cursor_left_from()
        +cursor_right_from()
    }
    
    class "NumericDataTypeRegion~T~" {
        #load_value()
        #store_value()
    }
    
    class "BasicDataTypes" {
        +U8DataRegion
        +S8DataRegion
        +U16LEDataRegion
        +U16BEDataRegion
        +...
    }
    
    class "DisassemblyRegion" {
        +check()
        +draw()
    }
    
    DocumentCtrl::Region <|-- DocumentCtrl::GenericDataRegion
    DocumentCtrl::GenericDataRegion <|-- NumericDataTypeRegion~T~
    NumericDataTypeRegion~T~ <|-- BasicDataTypes
    DocumentCtrl::GenericDataRegion <|-- DisassemblyRegion
    
    DataType --> DocumentCtrl::Region : creates via region_factory
```

Sources: [src/DataType.hpp:108-186](), [src/DataType.cpp:140-185]()

### DataType Registration System

Data types are registered in REHex using a registration system that makes them available throughout the application:

- `DataTypeRegistration`: Base class for all data type registrations
- `StaticDataTypeRegistration`: For registering non-configurable data types
- `ConfigurableDataTypeRegistration`: For registering data types that can be configured by the user
- `DataTypeRegistry`: Central registry that provides access to all registered data types

When a data type is registered, it is added to the global registry and can be accessed by name.

Sources: [src/DataType.hpp:198-310](), [src/DataType.cpp:102-241]()

## Built-in Data Types

REHex includes a number of built-in data types that can be used out of the box.

### Numeric Data Types

REHex provides a comprehensive set of numeric data types for different sizes and encodings:

| Type | Description | Size (bytes) | Signed | Endianness |
|------|-------------|--------------|--------|------------|
| u8   | Unsigned 8-bit | 1 | No | N/A |
| s8   | Signed 8-bit | 1 | Yes | N/A |
| u16le | Unsigned 16-bit | 2 | No | Little |
| u16be | Unsigned 16-bit | 2 | No | Big |
| s16le | Signed 16-bit | 2 | Yes | Little |
| s16be | Signed 16-bit | 2 | Yes | Big |
| u32le | Unsigned 32-bit | 4 | No | Little |
| u32be | Unsigned 32-bit | 4 | No | Big |
| s32le | Signed 32-bit | 4 | Yes | Little |
| s32be | Signed 32-bit | 4 | Yes | Big |
| u64le | Unsigned 64-bit | 8 | No | Little |
| u64be | Unsigned 64-bit | 8 | No | Big |
| s64le | Signed 64-bit | 8 | Yes | Little |
| s64be | Signed 64-bit | 8 | Yes | Big |
| f32le | 32-bit float | 4 | Yes | Little |
| f32be | 32-bit float | 4 | Yes | Big |
| f64le | 64-bit float (double) | 8 | Yes | Little |
| f64be | 64-bit float (double) | 8 | Yes | Big |

All numeric data types are implemented using a template class `NumericDataTypeRegion<T>` which provides common functionality for loading and storing numeric values.

Sources: [src/BasicDataTypes.hpp:37-79](), [src/BasicDataTypes.cpp:37-301]()

### Numeric Data Type Implementation

The numeric data types are implemented using a macro-based approach to reduce code duplication:

```mermaid
flowchart TD
    A["NumericDataTypeRegion~T~<br>Template Class"] --> B["IMPLEMENT_NDTR_CLASS<br>Macro"]
    B --> C["Concrete Data Type Classes<br>U8DataRegion, S8DataRegion, etc."]
    C --> D["Static Registration<br>StaticDataTypeRegistration"]
    D --> E["Available in Registry"]
```

The `IMPLEMENT_NDTR_CLASS` macro creates the implementation for each numeric data type, including:
- Constructor
- `load_value()` method to read from binary data
- `store_value()` method to write to binary data
- Factory function to create instances

Each data type is also registered with the `DataTypeRegistry` using a `StaticDataTypeRegistration` object.

Sources: [src/BasicDataTypes.cpp:37-73](), [src/BasicDataTypes.cpp:74-301]()

## Integration with Document Control

Data types integrate with the document control system to provide specialized display and editing capabilities.

### Region System

The Region system in DocumentCtrl is used to display and interact with different types of data:

```mermaid
classDiagram
    class "DocumentCtrl" {
        +set_cursor_position()
        +get_cursor_position()
        +replace_all_regions()
    }
    
    class "Region" {
        +calc_width()
        +calc_height()
        +draw()
    }
    
    class "GenericDataRegion" {
        +offset_at_xy()
        +offset_near_xy()
        +cursor_left_from()
        +cursor_right_from()
    }
    
    class "DataRegion" {
        +draw()
        +calc_width()
        +calc_height()
    }
    
    class "NumericDataTypeRegion~T~" {
        #load_value()
        #store_value()
    }
    
    class "DisassemblyRegion" {
        +check()
        +draw()
        +instruction_by_rel_offset()
        +instruction_by_line()
    }
    
    DocumentCtrl o-- Region : contains
    Region <|-- GenericDataRegion : extends
    GenericDataRegion <|-- DataRegion : extends
    GenericDataRegion <|-- DisassemblyRegion : extends
    DataRegion <|-- NumericDataTypeRegion~T~ : extends
```

Sources: [src/DocumentCtrl.hpp:67-392](), [src/DisassemblyRegion.hpp:37-161]()

### Data Type Region Creation

When a data type is applied to a section of the document, the following process occurs:

1. The data type's `region_factory` function is called to create a specialized Region object
2. The region is added to the DocumentCtrl's list of regions
3. The region handles displaying and editing the data according to its type

The region factory function receives:
- A reference to the document (`SharedDocumentPointer`)
- The offset and length of the region in the document
- The virtual offset for display purposes

Sources: [src/DataType.hpp:109](), [src/BasicDataTypes.cpp:69-73]()

## Specialized Data Types

Beyond basic numeric types, REHex supports specialized data types for more complex data.

### Disassembly Region

The `DisassemblyRegion` class provides specialized handling for disassembled code:

- Uses the Capstone disassembly engine
- Provides instruction-by-instruction navigation
- Shows both hex bytes and disassembled code side by side
- Supports different CPU architectures and modes

```mermaid
flowchart TD
    A["DisassemblyRegion<br>Creation"] --> B["Process Binary<br>Data in Chunks"]
    B --> C["Create InstructionRange<br>Objects"]
    C --> D["Cache Disassembled<br>Instructions"]
    D --> E["Draw in DocumentCtrl"]
    
    F["User Interaction"] --> G["Instruction Navigation"]
    G --> H["Cursor Positioning"]
    H --> I["Update Display"]
```

Sources: [src/DisassemblyRegion.hpp:37-161](), [src/DisassemblyRegion.cpp:36-158]()

## Extending the Data Type System

The data type system in REHex is designed to be extensible, allowing developers to add new data types.

### Creating a Custom Data Type

To create a custom data type, you need to:

1. Create a class derived from `GenericDataRegion` or `NumericDataTypeRegion<T>`
2. Implement methods for displaying and editing the data
3. Create a `DataType` object with appropriate settings
4. Register the data type using `StaticDataTypeRegistration` or `ConfigurableDataTypeRegistration`

### Example: Numeric Data Type Registration

Here's how the built-in numeric data types are registered:

```
static REHex::StaticDataTypeRegistration u8_dtr(
    "u8", "unsigned 8-bit", { "Number" },
    REHex::DataType()
        .WithWordSize(REHex::BitOffset(sizeof(uint8_t), 0))
        .WithFixedSizeRegion(&u8_factory, REHex::BitOffset(sizeof(uint8_t), 0)));
```

This code:
1. Creates a `StaticDataTypeRegistration` named `u8_dtr`
2. Specifies the internal name ("u8"), display name, and group ("Number")
3. Creates a `DataType` with:
   - Word size of 1 byte
   - A fixed size region using the `u8_factory` function
   - Region size of 1 byte

Sources: [src/BasicDataTypes.cpp:78-88]()

## Using Data Types in the UI

Data types provide specialized UI interactions for different types of data.

### Data Type Selection

Users can select a data type to apply to a range of bytes, which changes how those bytes are displayed and edited in the UI.

### Editing Data

Each data type provides specialized editing capabilities:

- Numeric types allow direct input of numbers
- Disassembly regions allow viewing assembly code
- Custom types can provide their own editing interfaces

### Data Type Annotations

Data types can be used to annotate sections of a file, making it easier to understand the structure of binary data.

## Conclusion

The data type system in REHex provides a powerful framework for working with different types of binary data. By understanding how data types are defined, registered, and integrated with the document control system, developers can extend REHex with new data types and users can take advantage of specialized editing capabilities for different types of data.