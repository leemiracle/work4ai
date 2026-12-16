# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [action.cc](action.cc)
- [ast.cc](ast.cc)
- [ast.hh](ast.hh)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [cast.cc](cast.cc)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



The blc (Binary Lifting Contraption) repository implements an IDA Pro plugin that integrates Ghidra's decompiler engine to provide high-level source code reconstruction capabilities. This plugin bridges two major reverse engineering tools, allowing users to leverage Ghidra's powerful decompilation algorithms directly within the IDA Pro interface.

The system transforms machine code into readable C-like source code by utilizing Ghidra's SLEIGH processor specifications and decompilation pipeline, while maintaining seamless integration with IDA Pro's analysis database and user interface. For information about building and installing the plugin, see [Getting Started](#2). For details about the internal architecture, see [Core Architecture](#3).

## System Purpose and Scope

The blc plugin serves as a decompilation bridge that:

- **Integrates Ghidra's decompiler** into IDA Pro as a native plugin
- **Provides interactive decompilation** with symbol renaming and navigation capabilities  
- **Supports multiple architectures** through Ghidra's SLEIGH processor specifications
- **Maintains symbol synchronization** between IDA Pro's database and the decompiled output
- **Offers cross-platform compatibility** with pre-built binaries for Windows, macOS, and Linux

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro Disassembler"]
        PLUGIN["blc Plugin Interface<br/>(plugin.cc)"]
        UI["Custom Source Viewer"]
    end
    
    subgraph "Ghidra Integration Layer"
        GHIDRA_INIT["ghidra_init()"]
        DECOMP_ENGINE["do_decompile()"]
        SLEIGH["SLEIGH Processor Specs"]
    end
    
    subgraph "Processing Pipeline"
        XML_PROC["XML Tree Processing<br/>(xml_tree.cc)"]
        AST_GEN["AST Generation<br/>(ast.cc)"]
        CODE_GEN["C Code Generation"]
    end
    
    IDA --> PLUGIN
    PLUGIN --> GHIDRA_INIT
    GHIDRA_INIT --> DECOMP_ENGINE
    DECOMP_ENGINE --> SLEIGH
    DECOMP_ENGINE --> XML_PROC
    XML_PROC --> AST_GEN
    AST_GEN --> CODE_GEN
    CODE_GEN --> UI
    UI --> IDA
```

**High-Level Architecture Overview**

Sources: [plugin.cc:1-100](), [run.cc:284-387](), [README.md:1-25]()

## Core Components

The system consists of four primary architectural layers that transform machine code into readable source:

### Plugin Interface Layer

The `blc_plugmod_t` class provides the main entry point for IDA Pro integration, handling user interactions and coordinating the decompilation process.

```mermaid
graph LR
    subgraph "IDA Pro Integration"
        PLUGMOD["blc_plugmod_t"]
        HOOK["blc_hook()"]
        DECOMPILE_AT["decompile_at()"]
    end
    
    subgraph "Core Functions"
        RUN["run()"]
        INIT["blc_init()"]
        TERM["blc_term()"]
    end
    
    PLUGMOD --> RUN
    PLUGMOD --> HOOK
    RUN --> DECOMPILE_AT
    DECOMPILE_AT --> INIT
```

**Plugin Interface Components**

Sources: [plugin.cc:77-88](), [plugin.cc:698-744]()

### Ghidra Decompiler Interface

The decompilation engine interfaces with Ghidra's libraries through the `ida_arch` class and manages the core decompilation workflow.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `ghidra_init()` | Initialize Ghidra environment | Setup architecture, load SLEIGH specs |
| `do_decompile()` | Main decompilation logic | Process function, generate AST |
| `ida_arch` | Architecture abstraction | Bridge IDA and Ghidra contexts |
| `ida_scope` | Symbol management | Handle symbol resolution and scoping |

Sources: [run.cc:189-244](), [run.cc:284-387](), [ida_scope.cc:35-50]()

### AST Processing and Code Generation

The Abstract Syntax Tree (AST) system converts Ghidra's internal representation into displayable C code with proper formatting and syntax highlighting.

```mermaid
graph TD
    subgraph "AST Hierarchy"
        ASTITEM["AstItem (base)"]
        STATEMENT["Statement"]
        EXPRESSION["Expression"]
        BLOCK["Block"]
    end
    
    subgraph "Expression Types"
        NAMEEXPR["NameExpr"]
        BINARYEXPR["BinaryExpr"]
        CALLEXPR["CallExpr"]
        LITERAL["LiteralExpr"]
    end
    
    subgraph "Statement Types"
        VARDECL["VarDecl"]
        IF["If"]
        WHILE["While"]
        RETURN["Return"]
    end
    
    ASTITEM --> STATEMENT
    ASTITEM --> EXPRESSION
    STATEMENT --> BLOCK
    EXPRESSION --> NAMEEXPR
    EXPRESSION --> BINARYEXPR
    EXPRESSION --> CALLEXPR
    EXPRESSION --> LITERAL
    STATEMENT --> VARDECL
    STATEMENT --> IF
    STATEMENT --> WHILE
    STATEMENT --> RETURN
```

**AST Class Hierarchy**

Sources: [ast.hh:46-81](), [ast.cc:264-339]()

### Build and Distribution System

The build system supports multiple platforms and IDA Pro versions through a comprehensive Makefile and Visual Studio project configuration.

```mermaid
graph TB
    subgraph "Source Files"
        PLUGIN_SRC["plugin.cc"]
        RUN_SRC["run.cc"]
        AST_SRC["ast.cc"]
        GHIDRA_SRCS["Ghidra Sources<br/>(75+ files)"]
    end
    
    subgraph "Build Targets"
        WIN32["Windows x86"]
        WIN64["Windows x64"]
        LINUX32["Linux x86"]
        LINUX64["Linux x64"]
        MAC32["macOS x86"]
        MAC64["macOS x64"]
    end
    
    subgraph "Output Binaries"
        DLL["blc.dll / blc64.dll"]
        SO["blc.so / blc64.so"]
        DYLIB["blc.dylib / blc64.dylib"]
    end
    
    PLUGIN_SRC --> WIN32
    RUN_SRC --> WIN64
    AST_SRC --> LINUX32
    GHIDRA_SRCS --> LINUX64
    
    WIN32 --> DLL
    WIN64 --> DLL
    LINUX32 --> SO
    LINUX64 --> SO
    MAC32 --> DYLIB
    MAC64 --> DYLIB
```

**Build System Architecture**

Sources: [Makefile:1-156](), [README.md:124-128]()

## Data Flow and Processing Pipeline

The decompilation process follows a well-defined pipeline that transforms machine code through several intermediate representations before producing readable C code:

1. **Function Selection**: User selects a function in IDA Pro's disassembly view
2. **Ghidra Initialization**: Architecture setup and SLEIGH processor specification loading
3. **Decompilation**: Core Ghidra decompiler processes the machine code
4. **XML Processing**: Ghidra output is parsed from packed binary format
5. **AST Generation**: XML tree is converted to an abstract syntax tree
6. **Code Generation**: AST is rendered as formatted C code with syntax highlighting
7. **Display**: Results are shown in a custom IDA Pro viewer with interactive features

```mermaid
sequenceDiagram
    participant User
    participant "IDA Pro"
    participant "blc Plugin"
    participant "Ghidra Engine"
    participant "AST Processor"
    participant "Code Viewer"
    
    User->>+"IDA Pro": Select function
    "IDA Pro"->>+"blc Plugin": decompile_at()
    "blc Plugin"->>+"Ghidra Engine": do_decompile()
    "Ghidra Engine"->>+"Ghidra Engine": Process with SLEIGH
    "Ghidra Engine"-->>-"blc Plugin": Packed XML result
    "blc Plugin"->>+"AST Processor": build_from_packed()
    "AST Processor"->>+"AST Processor": Generate AST
    "AST Processor"-->>-"blc Plugin": Function AST
    "blc Plugin"->>+"Code Viewer": Display C code
    "Code Viewer"-->>-User: Interactive source view
```

**Decompilation Sequence Flow**

Sources: [plugin.cc:1267-1400](), [run.cc:284-387](), [xml_tree.cc:602-609](), [ast.cc:892-916]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ast.hh](ast.hh)
- [bins/win/ida75/blc.dll](bins/win/ida75/blc.dll)
- [bins/win/ida75/blc64.dll](bins/win/ida75/blc64.dll)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)

</details>



This guide covers the installation, configuration, and basic usage of the blc (Binary Lifting Contraption) plugin for IDA Pro. The blc plugin integrates Ghidra's decompiler engine into IDA Pro, providing C-like decompiled source code for analyzed functions across all architectures supported by both tools.

For information about the core plugin architecture and decompilation pipeline, see [Core Architecture](#3). For development and building from source, see [Development](#4).

## Installation Requirements and Dependencies

The blc plugin requires three main components to function correctly: IDA Pro installation, plugin binaries, and Ghidra processor specifications.

```mermaid
graph TB
    subgraph "Prerequisites"
        IDA["IDA Pro 7.x+"]
        GHIDRA_INSTALL["Ghidra Installation"]
    end
    
    subgraph "Plugin Components"
        BLC_BINARIES["blc Plugin Binaries<br/>(blc.dll/so/dylib)"]
        SLEIGH_FILES["Compiled SLEIGH Files<br/>(.sla files)"]
        GHIDRA_PROCESSORS["Ghidra/Processors<br/>Directory Structure"]
    end
    
    subgraph "Installation Locations"
        IDA_PLUGINS["<idadir>/plugins/"]
        GHIDRA_DIR_ENV["$GHIDRA_DIR Environment<br/>Variable"]
        PLUGIN_GHIDRA["<idadir>/plugins/Ghidra/"]
    end
    
    IDA --> IDA_PLUGINS
    BLC_BINARIES --> IDA_PLUGINS
    GHIDRA_INSTALL --> GHIDRA_PROCESSORS
    GHIDRA_PROCESSORS --> GHIDRA_DIR_ENV
    GHIDRA_PROCESSORS --> PLUGIN_GHIDRA
    GHIDRA_INSTALL --> SLEIGH_FILES
    SLEIGH_FILES --> GHIDRA_PROCESSORS
```

Sources: [README.md:75-123](), [bins/win/ida75/blc.dll:1-10](), [bins/win/ida75/blc64.dll:1-10]()

### Binary Installation

The plugin provides pre-compiled binaries for multiple platforms and IDA Pro versions. Copy the appropriate binary to your IDA Pro plugins directory:

| Platform | IDA 32-bit | IDA 64-bit | Location |
|----------|------------|------------|----------|
| Windows | `blc.dll` | `blc64.dll` | `<idadir>/plugins/` |
| Linux | `blc.so` | `blc64.so` | `<idadir>/plugins/` |
| macOS | `blc.dylib` | `blc64.dylib` | `<idadir>/idabin/plugins/` |

Available binaries support IDA Pro versions 7.0 through 8.2, located in the `bins/` directory structure organized by platform and IDA version.

Sources: [README.md:124-127](), [bins/win/ida75/](), [bins/linux/ida75/](), [bins/mac/ida75/]()

### Ghidra Dependencies Setup

The plugin requires access to Ghidra's processor specifications and compiled SLEIGH language files. Set up either through environment variable or directory copy:

**Option 1: Environment Variable (Recommended)**
```bash
export GHIDRA_DIR=/path/to/ghidra/installation
# Ensures $GHIDRA_DIR/Ghidra/Processors exists
```

**Option 2: Local Copy**
```bash
# Copy from Ghidra installation to IDA plugins directory
cp -r /path/to/ghidra/Ghidra <idadir>/plugins/
```

Sources: [README.md:81-93]()

### SLEIGH File Compilation

Ghidra uses SLEIGH language specifications (`.slaspec` files) compiled into `.sla` files for processor definitions. The plugin requires these compiled files but does not generate them automatically.

**Compile all SLEIGH files:**
```bash
cd <ghidra_installation>
# Windows
Ghidra/Features/Decompiler/os/win64/sleigh.exe -a Ghidra/Processors

# Linux/macOS  
Ghidra/Features/Decompiler/os/linux64/sleigh -a Ghidra/Processors
```

Alternatively, extract the pre-compiled files from `blc_sleigh_files.tgz` included with the plugin:
```bash
cd <idadir>/plugins
tar -xzf /path/to/blc_sleigh_files.tgz
```

Sources: [README.md:95-123]()

## Basic Usage Workflow

Once installed, the plugin integrates into IDA Pro's interface and provides decompilation capabilities through the Ghidra engine.

```mermaid
sequenceDiagram
    participant User
    participant IDA["IDA Pro Interface"]
    participant BLC["blc Plugin"]
    participant IDA_SCOPE["ida_scope"]
    participant GHIDRA["Ghidra Engine"]
    participant AST["AST Generator"]
    participant VIEWER["Source Viewer"]
    
    User->>IDA: Position cursor in function
    User->>IDA: Select Edit/Plugins/Ghidra Decompiler
    IDA->>BLC: blc_hook() event handler
    BLC->>BLC: decompile_at() function
    BLC->>GHIDRA: do_decompile() with function address
    GHIDRA->>IDA_SCOPE: ida_query() for symbols
    IDA_SCOPE->>IDA_SCOPE: Query IDA for function/symbol info
    GHIDRA->>AST: Generate XML representation
    AST->>AST: func_from_tree() conversion
    AST->>VIEWER: Display decompiled C source
    VIEWER->>User: Show interactive source window
    
    Note over User,VIEWER: User can navigate, rename symbols
    User->>VIEWER: Double-click function name
    VIEWER->>BLC: Trigger decompilation of target function
    User->>VIEWER: Press 'N' key on symbol
    VIEWER->>IDA: Rename symbol in disassembly
```

Sources: [plugin.cc](), [run.cc](), [ida_scope.cc:43-122](), [ast.hh:471-472]()

### Invoking the Decompiler

1. **Open a binary** in IDA Pro with an architecture supported by both IDA and Ghidra
2. **Position the cursor** inside the body of a function you want to decompile
3. **Select** `Edit/Plugins/Ghidra Decompiler` from the menu
4. **Wait for processing** - initial decompilation may take time as the plugin loads processor specifications

The decompiler will open a new window displaying the C-like source code generated by Ghidra's decompilation engine.

Sources: [README.md:129-142]()

### Navigation and Interaction

The decompiled source viewer provides several interactive features:

| Action | Method | Result |
|--------|--------|--------|
| **Function Navigation** | Double-click function name | Decompiles target function |
| **Data Navigation** | Double-click global variable | Jumps to symbol in IDA disassembly |
| **Back Navigation** | Press `ESC` key | Returns to previous function or closes viewer |
| **Symbol Renaming** | Press `N` key on symbol | Renames symbol in both source and disassembly |

The plugin maintains synchronization between the decompiled view and IDA's disassembly, allowing seamless navigation between high-level and low-level representations.

Sources: [README.md:135-145]()

### Symbol Management

The plugin uses the `ida_scope` class to bridge symbol information between IDA Pro and Ghidra's decompiler. When symbols are renamed in the source view using the `N` hotkey, the changes propagate back to IDA's symbol table through the `ida_scope::addSymbol()` and related methods.

Key symbol types handled include:
- **Function symbols** (`FunctionSymbol`) - Entry points and function names
- **Code labels** (`LabSymbol`) - Jump targets and local labels  
- **External references** (`ExternRefSymbol`) - Imported functions and data
- **Data symbols** (`Symbol`) - Global variables and constants

Sources: [ida_scope.cc:43-83](), [ida_scope.cc:248-255]()

## Troubleshooting Common Issues

**Plugin not appearing in menu:**
- Verify binary is in correct plugins directory for your platform
- Check IDA Pro version compatibility with available binaries
- Ensure proper file permissions on plugin binary

**Decompilation fails with processor errors:**
- Verify `GHIDRA_DIR` environment variable points to valid Ghidra installation
- Ensure SLEIGH files (`.sla`) are compiled for target architecture
- Check that `Ghidra/Processors/<arch>/data/languages/` contains `.sla` files

**Slow initial decompilation:**
- First decompilation per architecture loads processor specifications
- Subsequent decompilations of same architecture will be faster
- Consider pre-compiling all SLEIGH files to improve startup time

Sources: [README.md:95-123](), [ida_scope.cc:62-121]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ast.hh](ast.hh)
- [bins/linux/ida75/blc.so](bins/linux/ida75/blc.so)
- [bins/linux/ida75/blc64.so](bins/linux/ida75/blc64.so)
- [bins/mac/ida75/blc.dylib](bins/mac/ida75/blc.dylib)
- [bins/mac/ida75/blc64.dylib](bins/mac/ida75/blc64.dylib)
- [bins/win/ida75/blc.dll](bins/win/ida75/blc.dll)
- [bins/win/ida75/blc64.dll](bins/win/ida75/blc64.dll)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)

</details>



This document covers the installation process for the blc (Binary Lifting Contraption) plugin, which integrates Ghidra's decompiler into IDA Pro. The installation involves placing compiled plugin binaries in the correct IDA directories and configuring access to Ghidra processor specifications.

For information about building the plugin from source, see [Building from Source](#4.1). For details about the pre-compiled binary distribution, see [Binary Distribution](#4.2).

## Installation Overview

The blc plugin installation requires two main components: the compiled plugin binaries and access to Ghidra's processor specifications (SLEIGH files). The plugin supports multiple IDA Pro versions across Windows, Linux, and macOS platforms.

```mermaid
flowchart TD
    START["Start Installation"]
    METHOD{"Installation Method"}
    PREBUILT["Use Pre-built Binaries"]
    BUILD["Build from Source"]
    
    COPY_BIN["Copy Plugin Binaries to IDA"]
    GHIDRA_SETUP["Setup Ghidra Integration"]
    ENV_VAR["Set GHIDRA_DIR Environment Variable"]
    COPY_PROC["Copy Ghidra/Processors Directory"]
    COMPILE_SLA["Compile .sla Files"]
    VERIFY["Verify Installation"]
    
    START --> METHOD
    METHOD --> PREBUILT
    METHOD --> BUILD
    
    PREBUILT --> COPY_BIN
    BUILD --> COPY_BIN
    
    COPY_BIN --> GHIDRA_SETUP
    GHIDRA_SETUP --> ENV_VAR
    GHIDRA_SETUP --> COPY_PROC
    
    ENV_VAR --> COMPILE_SLA
    COPY_PROC --> COMPILE_SLA
    
    COMPILE_SLA --> VERIFY
```

Sources: [README.md:1-155]()

## Binary Installation

### Platform-Specific Plugin Files

The plugin requires platform and architecture-specific binaries to be placed in IDA Pro's plugins directory. The binary names follow IDA's conventions for 32-bit and 64-bit variants.

```mermaid
flowchart LR
    subgraph "Plugin Binaries"
        WIN["Windows"]
        LIN["Linux"] 
        MAC["macOS"]
    end
    
    subgraph "Windows Files"
        WIN_32["blc.dll"]
        WIN_64["blc64.dll"]
    end
    
    subgraph "Linux Files"
        LIN_32["blc.so"]
        LIN_64["blc64.so"]
    end
    
    subgraph "macOS Files"
        MAC_32["blc.dylib"]
        MAC_64["blc64.dylib"]
    end
    
    subgraph "IDA Installation"
        IDA_PLUGINS["<IDADIR>/plugins/"]
        IDA_PLUGINS_MAC["<IDADIR>/idabin/plugins/"]
    end
    
    WIN --> WIN_32
    WIN --> WIN_64
    LIN --> LIN_32
    LIN --> LIN_64
    MAC --> MAC_32
    MAC --> MAC_64
    
    WIN_32 --> IDA_PLUGINS
    WIN_64 --> IDA_PLUGINS
    LIN_32 --> IDA_PLUGINS
    LIN_64 --> IDA_PLUGINS
    MAC_32 --> IDA_PLUGINS_MAC
    MAC_64 --> IDA_PLUGINS_MAC
```

### Installation Locations

| Platform | Plugin Directory | Binary Files |
|----------|------------------|--------------|
| Windows/Linux | `<IDADIR>/plugins/` | `blc.dll`, `blc64.dll` (Windows)<br/>`blc.so`, `blc64.so` (Linux) |
| macOS | `<IDADIR>/idabin/plugins/` | `blc.dylib`, `blc64.dylib` |

Sources: [README.md:75-79](), [bins/win/ida75/blc.dll:1](), [bins/linux/ida75/blc64.so:1](), [bins/mac/ida75/blc64.dylib:1]()

## Ghidra Integration Setup

The plugin requires access to Ghidra's processor specifications to perform decompilation. This can be configured through either an environment variable or by copying processor files directly.

```mermaid
flowchart TD
    GHIDRA_REQ["Ghidra Processor Specifications Required"]
    OPTION_A["Option A: Environment Variable"]
    OPTION_B["Option B: Direct Copy"]
    
    ENV_SETUP["Set GHIDRA_DIR Environment Variable"]
    ENV_PATH["Points to Ghidra Installation"]
    ENV_CHECK["Plugin checks $GHIDRA_DIR/Ghidra/Processors"]
    
    COPY_SETUP["Copy Ghidra/Processors Directory"]
    COPY_DEST["To <IDADIR>/plugins/Ghidra/Processors"]
    COPY_ALT["Or create symlink"]
    
    SLA_COMPILE["Compile .sla Files Using sleigh"]
    
    GHIDRA_REQ --> OPTION_A
    GHIDRA_REQ --> OPTION_B
    
    OPTION_A --> ENV_SETUP
    ENV_SETUP --> ENV_PATH
    ENV_PATH --> ENV_CHECK
    
    OPTION_B --> COPY_SETUP
    COPY_SETUP --> COPY_DEST
    COPY_SETUP --> COPY_ALT
    
    ENV_CHECK --> SLA_COMPILE
    COPY_DEST --> SLA_COMPILE
    COPY_ALT --> SLA_COMPILE
```

### Environment Variable Method

Set the `GHIDRA_DIR` environment variable to point to your Ghidra installation directory. The plugin will look for processor specifications at `$GHIDRA_DIR/Ghidra/Processors`.

### Direct Copy Method

If `GHIDRA_DIR` is not set, copy or symlink the `Ghidra/Processors` directory from your Ghidra installation to `<IDADIR>/plugins/Ghidra/Processors`.

Sources: [README.md:81-94]()

## SLEIGH File Compilation

The plugin requires compiled SLEIGH language specifications (`.sla` files) for each processor architecture. Unlike Ghidra, blc does not automatically generate these files.

```mermaid
flowchart LR
    SLEIGH_SRC["SLEIGH Source Files"]
    SLEIGH_SPEC[".slaspec files"]
    SLEIGH_INC[".sinc files"]
    
    SLEIGH_COMPILER["sleigh.exe / sleigh"]
    COMPILE_CMD["sleigh -a Ghidra/Processors"]
    
    SLA_OUTPUT[".sla Compiled Files"]
    ARCH_DIRS["Architecture-specific Directories"]
    LANG_DIRS["data/languages subdirectories"]
    
    SLEIGH_SRC --> SLEIGH_SPEC
    SLEIGH_SRC --> SLEIGH_INC
    
    SLEIGH_SPEC --> SLEIGH_COMPILER
    SLEIGH_INC --> SLEIGH_COMPILER
    
    SLEIGH_COMPILER --> COMPILE_CMD
    COMPILE_CMD --> SLA_OUTPUT
    
    SLA_OUTPUT --> ARCH_DIRS
    ARCH_DIRS --> LANG_DIRS
```

### Compilation Process

1. Navigate to your Ghidra installation directory
2. Run the sleigh compiler to generate all required `.sla` files:

**Windows:**
```bash
Ghidra/Features/Decompiler/os/win64/sleigh.exe -a Ghidra/Processors
```

**Linux/macOS:**
```bash
Ghidra/Features/Decompiler/os/linux64/sleigh -a Ghidra/Processors
```

3. Compiled `.sla` files are placed in `Ghidra/Processors/<arch>/data/languages/`

### Alternative: Pre-compiled SLEIGH Files

The blc project includes `blc_sleigh_files.tgz` containing compatible processor files. Extract this archive directly into your `<IDADIR>/plugins` directory to include the proper directory structure.

Sources: [README.md:95-123]()

## Installation Verification

After completing the installation steps, verify the plugin is working correctly:

1. **Plugin Registration**: Open IDA Pro and confirm "Ghidra Decompiler" appears in the `Edit/Plugins` menu when a supported binary is loaded.

2. **Architecture Support**: The plugin only becomes available when the loaded binary's architecture is supported by both IDA and Ghidra.

3. **Decompilation Test**: With the cursor in a function body, select `Edit/Plugins/Ghidra Decompiler` to test decompilation functionality.

### Supported Versions

| Platform | Supported IDA Versions |
|----------|------------------------|
| Windows | 7.0, 7.1, 7.2, 7.3, 7.5, 7.6, 8.2 |
| macOS | 7.0, 7.1, 7.2, 7.3, 7.4, 7.5 |
| Linux | 7.0, 7.1, 7.2, 7.3, 7.5, 7.7 |

Sources: [README.md:124-155](), [bins/win/ida75/](), [bins/mac/ida75/](), [bins/linux/ida75/]()

## Troubleshooting Common Issues

### Missing SLEIGH Files
If decompilation fails, ensure `.sla` files are compiled and accessible at the expected processor directory location.

### Architecture Not Supported
The plugin requires the target architecture to be supported by both IDA Pro and Ghidra. Verify compatibility for your specific binary type.

### Plugin Not Loading
Check that the correct plugin binary (32-bit vs 64-bit) matches your IDA Pro installation and is placed in the appropriate plugins directory.

Sources: [README.md:131-134]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ast.cc](ast.cc)
- [ast.hh](ast.hh)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)

</details>



This document covers how to use the blc plugin within IDA Pro to decompile functions, navigate code, and manage symbols. For installation instructions, see [Installation](#2.1). For detailed technical information about the plugin architecture, see [Core Architecture](#3).

## Plugin Access and Basic Decompilation

The blc plugin integrates into IDA Pro through the standard plugin menu system. Once installed, users can access the Ghidra decompiler functionality directly from IDA's interface.

### Decompilation Workflow

```mermaid
flowchart TD
    A["User places cursor in IDA function"] --> B["Select Edit/Plugins/Ghidra Decompiler"]
    B --> C["decompile_at() called"]
    C --> D["do_decompile() processes function"]
    D --> E["Ghidra generates AST"]
    E --> F["Custom viewer displays C code"]
    F --> G["User interacts with decompiled code"]
    G --> H["Navigation, renaming, comments"]
```

**Basic Decompilation Process:**

1. **Function Selection**: Place the cursor within any function in IDA's disassembly view
2. **Plugin Invocation**: Select `Edit/Plugins/Ghidra Decompiler` from the menu
3. **Code Generation**: The plugin calls Ghidra's decompilation engine to generate high-level C code
4. **Display**: A new custom viewer window opens showing the decompiled function

The decompilation process leverages the `decompile_at()` function which coordinates between IDA Pro and Ghidra's analysis engine.

Sources: [plugin.cc:127](), [plugin.cc:1156-1210](), [run.cc:284-387]()

## Navigation Features

The plugin provides several navigation mechanisms within the decompiled code viewer, allowing users to explore the codebase efficiently.

### Navigation Methods

```mermaid
flowchart LR
    A["Decompiled Code Viewer"] --> B["Double-click on symbol"]
    A --> C["Press Enter on symbol"]
    A --> D["Press 'G' for address jump"]
    A --> E["Press 'X' for cross-references"]
    
    B --> F["Navigate to function/global"]
    C --> F
    D --> G["Jump to specific address"]
    E --> H["Show symbol references"]
    
    F --> I["New decompilation or IDA navigation"]
    G --> J["Function at address decompiled"]
    H --> K["Select reference to navigate"]
```

**Navigation Controls:**

- **Double-click**: Navigate to the clicked symbol (function names, global variables)
- **Enter Key**: Same as double-click for the symbol under the cursor
- **'G' Key**: Opens address dialog to jump to a specific address
- **'X' Key**: Shows cross-references for the symbol under cursor
- **ESC Key**: Navigate back to previous function or close viewer if at the beginning

The navigation system uses `navigate_to_word()` to identify symbols and determine appropriate actions. Function symbols trigger new decompilations, while global data symbols navigate to the disassembly view.

Sources: [plugin.cc:211-231](), [plugin.cc:390-612](), [plugin.cc:615-618]()

## Symbol Renaming

The plugin supports comprehensive symbol renaming that synchronizes between the decompiled view and IDA's database, maintaining consistency across the analysis environment.

### Renaming Workflow

```mermaid
flowchart TD
    A["Press 'N' on symbol"] --> B["get_current_word() identifies symbol"]
    B --> C{"Symbol type?"}
    C -->|Local Variable| D["Update IDA frame structure"]
    C -->|Global Symbol| E["Update IDA global names"]
    C -->|Register Variable| F["Update netnode storage"]
    
    D --> G["ast->rename() updates AST"]
    E --> G
    F --> G
    G --> H["refresh_view() updates display"]
    
    I["IDA rename events"] --> J["blc_hook() detects changes"]
    J --> K["update_local_name() syncs changes"]
    K --> L["Auto-refresh affected views"]
```

**Renaming Process:**

1. **Symbol Selection**: Press 'N' while cursor is on any renameable symbol
2. **Type Detection**: Plugin determines if symbol is local variable, global, or register variable
3. **Name Validation**: Ensures new name doesn't conflict with reserved words or existing symbols
4. **Database Update**: Updates appropriate IDA Pro structures (stack frame, global names, or netnodes)
5. **AST Synchronization**: Updates the abstract syntax tree representation
6. **View Refresh**: Regenerates and displays updated decompiled code

The system handles different symbol types through specialized paths:
- **Stack Variables**: Updates IDA's function frame structure via `set_member_name()`
- **Global Symbols**: Uses `set_name()` to update IDA's global symbol table
- **Register Variables**: Stores mappings in netnodes for plugin-specific tracking

Sources: [plugin.cc:404-467](), [plugin.cc:292-311](), [plugin.cc:698-743]()

## Additional Features

### Comment Management

The plugin supports adding and editing comments within decompiled code, with persistent storage linked to specific line numbers.

**Comment Controls:**
- **';' or '#' Keys**: Add or edit end-of-line comments
- **Comments are stored**: in IDA netnodes and persist across sessions
- **Multi-line support**: Comments can span multiple lines with automatic formatting

### History and Session Management

```mermaid
graph LR
    A["Function A"] --> B["Navigate to Function B"]
    B --> C["Navigate to Function C"]
    C --> D["Press ESC"]
    D --> E["Return to Function B"]
    E --> F["Press ESC"]
    F --> G["Return to Function A"]
    G --> H["Press ESC"]
    H --> I["Close viewer"]
```

The plugin maintains navigation history per viewer window:
- **History Stack**: Each viewer tracks visited functions
- **ESC Navigation**: Returns to previous function in history
- **Window Management**: Multiple viewers can operate independently

### Cross-Reference Analysis

- **'X' Key**: Shows all references to the symbol under cursor
- **Reference Selection**: Choose from list to navigate to specific usage
- **Context Switching**: Automatically switches between decompiled and disassembly views as appropriate

Sources: [plugin.cc:334-386](), [plugin.cc:469-501](), [plugin.cc:575-593]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [ast.cc](ast.cc)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [cast.cc](cast.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This document describes the core architecture of the blc plugin, which integrates Ghidra's decompiler into IDA Pro. It covers the main system components, data flow, and how the plugin bridges IDA Pro's analysis capabilities with Ghidra's decompilation engine.

For information about installation and setup, see [Installation](#2.1). For details about building from source, see [Building from Source](#4.1).

## System Overview

The blc plugin operates as a bridge between two major reverse engineering frameworks: IDA Pro and Ghidra. The architecture consists of four primary subsystems that work together to provide seamless decompilation functionality within IDA Pro's interface.

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro Core"]
        IDAUI["IDA User Interface"]
        IDAAPI["IDA SDK API"]
    end
    
    subgraph "Plugin Core System"
        PLUGMOD["blc_plugmod_t"]
        DECOMPILED["Decompiled Objects"]
        EVENTHANDLER["blc_hook"]
    end
    
    subgraph "Decompilation Engine"
        GHIDRAINIT["ghidra_init"]
        DODECOMP["do_decompile"]
        IDAARCH["ida_arch"]
    end
    
    subgraph "AST & Code Generation"
        XMLPARSE["XML Parsing"]
        ASTGEN["AST Generation"]
        CODEGEN["Code Generation"]
        FUNCTION["Function AST"]
    end
    
    subgraph "Ghidra Libraries"
        LIBDECOMP["libdecomp"]
        SLEIGH["SLEIGH Engine"]
        ACTIONLIB["Action System"]
    end
    
    IDA --> IDAAPI
    IDAAPI --> PLUGMOD
    PLUGMOD --> DECOMPILED
    PLUGMOD --> EVENTHANDLER
    
    PLUGMOD --> GHIDRAINIT
    GHIDRAINIT --> DODECOMP
    DODECOMP --> IDAARCH
    IDAARCH --> LIBDECOMP
    
    DODECOMP --> XMLPARSE
    XMLPARSE --> ASTGEN
    ASTGEN --> FUNCTION
    FUNCTION --> CODEGEN
    CODEGEN --> IDAUI
    
    LIBDECOMP --> SLEIGH
    LIBDECOMP --> ACTIONLIB
```

Sources: [plugin.cc:77-88](), [run.cc:189-244](), [ast.cc:892-916]()

## Plugin System Integration

The plugin system handles the integration with IDA Pro's plugin architecture and manages the lifecycle of decompiled functions.

```mermaid
graph TB
    subgraph "IDA Pro Plugin Framework"
        PLUGINIT["Plugin Initialization"]
        MENU["Edit/Plugins/Ghidra Decompiler"]
        WIDGET["TWidget Custom Viewer"]
    end
    
    subgraph "Core Plugin Classes"
        PLUGMOD["blc_plugmod_t"]
        DECOMPILED["Decompiled"]
        LOCALVAR["LocalVar"]
    end
    
    subgraph "State Management"
        FUNCTIONMAP["function_map<TWidget*, Decompiled*>"]
        HISTORIES["histories<TWidget*, qvector<ea_t>>"]
        VIEWS["views<TWidget*, string>"]
        TITLES["titles<string>"]
    end
    
    subgraph "Event Handling"
        BLCHOOK["blc_hook"]
        RENAMED["idb_event::renamed"]
        STRUCTRENAME["idb_event::struc_member_renamed"]
    end
    
    PLUGINIT --> PLUGMOD
    MENU --> PLUGMOD
    PLUGMOD --> DECOMPILED
    DECOMPILED --> LOCALVAR
    
    PLUGMOD --> FUNCTIONMAP
    PLUGMOD --> HISTORIES
    PLUGMOD --> VIEWS
    PLUGMOD --> TITLES
    
    PLUGMOD --> BLCHOOK
    BLCHOOK --> RENAMED
    BLCHOOK --> STRUCTRENAME
    
    WIDGET --> FUNCTIONMAP
```

The `blc_plugmod_t` class serves as the main plugin module, implementing IDA Pro's `plugmod_t` interface. Each decompiled function is represented by a `Decompiled` object that contains the AST, IDA function pointer, display text, and local variable mappings.

Sources: [plugin.cc:77-88](), [plugin.cc:101-125](), [plugin.cc:698-744]()

## Decompilation Pipeline

The decompilation pipeline orchestrates the transformation from machine code to high-level C code through several distinct phases.

```mermaid
flowchart TD
    START["User Request: decompile_at(ea_t)"]
    
    subgraph "Initialization Phase"
        GHIDRAINIT["ghidra_init()"]
        ARCHSETUP["Architecture Setup"]
        SLEIGHID["SLEIGH ID Resolution"]
    end
    
    subgraph "Decompilation Phase"
        DODECOMP["do_decompile(start_ea, end_ea)"]
        FINDFUNCTION["global->findFunction(addr)"]
        CLEARANALYSIS["arch->clearAnalysis(fd)"]
        PERFORM["arch->allacts.getCurrent()->perform(*fd)"]
    end
    
    subgraph "Code Generation Phase"
        PRINTMARKUP["arch->print->docFunction(fd)"]
        PACKEDXML["Packed XML Generation"]
        XMLPARSE["build_from_packed(packed)"]
        ASTBUILD["func_from_tree(root, start_ea)"]
    end
    
    subgraph "Display Phase"
        GENERATECODE["generate_code(dec)"]
        REFRESHVIEW["refresh_view(w, dec)"]
        CUSTOMVIEWER["Custom Viewer Display"]
    end
    
    START --> GHIDRAINIT
    GHIDRAINIT --> ARCHSETUP
    ARCHSETUP --> SLEIGHID
    SLEIGHID --> DODECOMP
    
    DODECOMP --> FINDFUNCTION
    FINDFUNCTION --> CLEARANALYSIS
    CLEARANALYSIS --> PERFORM
    
    PERFORM --> PRINTMARKUP
    PRINTMARKUP --> PACKEDXML
    PACKEDXML --> XMLPARSE
    XMLPARSE --> ASTBUILD
    
    ASTBUILD --> GENERATECODE
    GENERATECODE --> REFRESHVIEW
    REFRESHVIEW --> CUSTOMVIEWER
```

The pipeline begins with `ghidra_init()` which sets up the Ghidra decompilation environment, then `do_decompile()` performs the actual decompilation using Ghidra's action system, and finally the results are converted to an AST for display.

Sources: [run.cc:189-244](), [run.cc:284-387](), [plugin.cc:249-282]()

## AST Processing and Code Generation

The AST system transforms Ghidra's internal representation into a structured C-like syntax tree that can be manipulated and displayed.

```mermaid
graph TB
    subgraph "XML Input Processing"
        PACKEDXML["Packed XML from Ghidra"]
        XMLELEMENT["XmlElement Tree"]
        XMLATTRIBUTE["XmlAttribute"]
    end
    
    subgraph "AST Node Hierarchy"
        ASTITEM["AstItem (base)"]
        EXPRESSION["Expression"]
        STATEMENT["Statement"]
        FUNCTION["Function"]
        
        NAMEEXPR["NameExpr"]
        CALLEXPR["CallExpr"]
        BINARYEXPR["BinaryExpr"]
        
        VARDECL["VarDecl"]
        IFSTMT["If"]
        WHILESTMT["While"]
        RETURNSTMT["Return"]
        
        FUNCPROTO["Funcproto"]
        BLOCK["Block"]
    end
    
    subgraph "Code Generation"
        PRINT["print() methods"]
        COLOREDOUTPUT["Colored Text Output"]
        STRVEC["strvec_t"]
    end
    
    subgraph "Variable Management"
        RENAME["rename() methods"]
        LOCALVARMAP["LocalVar mapping"]
        SYMBOLUPDATE["Symbol Updates"]
    end
    
    PACKEDXML --> XMLELEMENT
    XMLELEMENT --> XMLATTRIBUTE
    
    XMLELEMENT --> ASTITEM
    ASTITEM --> EXPRESSION
    ASTITEM --> STATEMENT
    ASTITEM --> FUNCTION
    
    EXPRESSION --> NAMEEXPR
    EXPRESSION --> CALLEXPR
    EXPRESSION --> BINARYEXPR
    
    STATEMENT --> VARDECL
    STATEMENT --> IFSTMT
    STATEMENT --> WHILESTMT
    STATEMENT --> RETURNSTMT
    
    FUNCTION --> FUNCPROTO
    FUNCTION --> BLOCK
    
    ASTITEM --> PRINT
    PRINT --> COLOREDOUTPUT
    COLOREDOUTPUT --> STRVEC
    
    ASTITEM --> RENAME
    RENAME --> LOCALVARMAP
    LOCALVARMAP --> SYMBOLUPDATE
```

The AST system uses a visitor-like pattern where each node type implements `print()` and `rename()` methods. The `AstItem` base class manages line positioning and colored output generation.

Sources: [ast.cc:264-338](), [ast.cc:892-916](), [ast.cc:1007-1025]()

## Data Structures and State Management

The plugin maintains several key data structures to manage the relationship between IDA Pro's analysis and the decompiled representations.

| Structure | Type | Purpose |
|-----------|------|---------|
| `function_map` | `map<TWidget*, Decompiled*>` | Maps UI widgets to decompiled functions |
| `histories` | `map<TWidget*, qvector<ea_t>>` | Navigation history per widget |
| `views` | `map<TWidget*, string>` | Widget title mappings |
| `arch_map` | `map<int, arch_setup_t>` | Architecture-specific setup functions |
| `proc_map` | `map<int, string>` | IDA processor to Ghidra processor name mapping |

The `Decompiled` structure serves as the central data container:

```mermaid
graph LR
    subgraph "Decompiled Object"
        AST["Function* ast"]
        IDAFUNC["func_t* ida_func"]
        DISPLAYTEXT["strvec_t* sv"]
        LOCALS["map<string, LocalVar*> locals"]
    end
    
    subgraph "LocalVar Object"
        GHIDRANAME["string ghidra_name"]
        CURRENTNAME["string current_name"]
        OFFSET["ea_t offset"]
    end
    
    AST --> IDAFUNC
    DISPLAYTEXT --> AST
    LOCALS --> GHIDRANAME
    LOCALS --> CURRENTNAME
    LOCALS --> OFFSET
```

Sources: [plugin.cc:101-125](), [plugin.cc:131-136](), [plugin.cc:634-639]()

## Integration Points

The plugin integrates with both IDA Pro and Ghidra through well-defined interfaces:

### IDA Pro Integration
- **Plugin Interface**: `blc_plugmod_t` implements `plugmod_t`
- **Event Handling**: `blc_hook` receives IDA database events
- **UI Integration**: Custom viewers for decompiled code display
- **Symbol Management**: Bidirectional symbol name synchronization

### Ghidra Integration  
- **Library Interface**: `libdecomp.hh` provides decompilation APIs
- **Architecture Abstraction**: `ida_arch` adapts IDA's architecture model
- **SLEIGH Integration**: Processor specification loading and management
- **Action System**: Ghidra's transformation pipeline execution

Sources: [plugin.cc:698-744](), [run.cc:189-244](), [plugin.hh:40-43]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast.cc](ast.cc)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)

</details>



## Purpose and Scope

The Plugin System serves as the primary interface between IDA Pro and the Ghidra decompiler engine. This system handles plugin lifecycle management, event processing, user interface integration, and communication with IDA Pro's API. It provides the foundational layer that enables the blc plugin to operate within IDA Pro's environment.

For information about the decompilation processing pipeline, see [Decompilation Pipeline](#3.2). For AST generation and manipulation details, see [AST Processing](#3.3).

## Plugin Architecture Overview

The plugin system is built around the `blc_plugmod_t` class which implements IDA Pro's plugin interface. The system follows a modular design that separates concerns between plugin lifecycle, event handling, user interface, and core functionality.

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_CORE["IDA Core"]
        IDA_API["IDA Pro API"]
        IDA_UI["IDA User Interface"]
    end
    
    subgraph "Plugin System Components"
        PLUGMOD["blc_plugmod_t"]
        HOOK["blc_hook"]
        INIT["blc_init"]
        RUN["run method"]
    end
    
    subgraph "Core Systems"
        GHIDRA_INIT["ghidra_init"]
        DECOMPILE["do_decompile"]
        VIEWER["Custom Viewer System"]
    end
    
    IDA_CORE --> PLUGMOD
    IDA_API --> HOOK
    IDA_UI --> VIEWER
    
    PLUGMOD --> INIT
    PLUGMOD --> RUN
    PLUGMOD --> HOOK
    
    INIT --> GHIDRA_INIT
    RUN --> DECOMPILE
    HOOK --> VIEWER
    
    GHIDRA_INIT -.-> DECOMPILE
    DECOMPILE -.-> VIEWER
```

**Sources:** [plugin.cc:77-88](), [plugin.cc:698-744](), [run.cc:189-244]()

## Plugin Entry Points and Lifecycle

The plugin implements the standard IDA Pro plugin interface through several key entry points that manage the plugin's lifecycle from initialization to termination.

### Core Plugin Class

The `blc_plugmod_t` class serves as the main plugin module, inheriting from IDA Pro's `plugmod_t` interface:

| Component | Function | Location |
|-----------|----------|-----------|
| Plugin Module | `blc_plugmod_t` | [plugin.cc:77-88]() |
| Run Handler | `run(size_t arg)` | [plugin.cc:84]() |
| Initialization | `blc_init()` | Plugin registration |
| Event Hook | `blc_hook()` | [plugin.cc:698-744]() |

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> Initializing: "blc_init called"
    Initializing --> Ready: "ghidra_init success"
    Initializing --> Failed: "ghidra_init failed"
    Ready --> Running: "run() called"
    Running --> Ready: "decompilation complete"
    Ready --> Terminating: "plugin unload"
    Terminating --> [*]
    Failed --> [*]
    
    note right of Initializing
        init_ida_ghidra()
        Architecture setup
        SLEIGH initialization
    end note
    
    note right of Running
        decompile_at()
        do_decompile()
        UI updates
    end note
```

**Sources:** [plugin.cc:77-88](), [plugin.cc:747-825](), [run.cc:189-244]()

### Initialization Process

The initialization sequence establishes the connection between IDA Pro and Ghidra, sets up architecture mappings, and prepares the decompilation environment:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PLUGIN as "blc_plugmod_t"
    participant INIT as "init_ida_ghidra"
    participant GHIDRA as "ghidra_init"
    participant ARCH as "Architecture Setup"
    
    IDA->>PLUGIN: Load plugin
    PLUGIN->>INIT: Initialize mappings
    INIT->>INIT: Setup processor maps
    INIT->>INIT: Setup return register maps
    INIT->>INIT: Setup type sizes
    PLUGIN->>GHIDRA: Initialize Ghidra
    GHIDRA->>GHIDRA: startDecompilerLibrary
    GHIDRA->>ARCH: Create ida_arch
    ARCH->>ARCH: Initialize SLEIGH
    GHIDRA-->>PLUGIN: Success/Failure
    PLUGIN-->>IDA: Ready for use
```

**Sources:** [plugin.cc:747-825](), [run.cc:189-244](), [plugin.cc:856-995]()

## IDA Pro Integration Layer

The plugin integrates deeply with IDA Pro through multiple interfaces including the API layer, event system, and user interface components.

### Event Hook System

The `blc_hook` function monitors IDA Pro events and responds to changes that affect the decompilation environment:

| Event Type | Handler | Purpose |
|------------|---------|---------|
| `idb_event::renamed` | Symbol rename tracking | [plugin.cc:701-724]() |
| `idb_event::struc_member_renamed` | Local variable updates | [plugin.cc:725-741]() |
| Name change processing | `processing_name_change` flag | [plugin.cc:703-705]() |

```mermaid
graph LR
    subgraph "IDA Pro Events"
        RENAME["idb_event::renamed"]
        STRUCT["idb_event::struc_member_renamed"]
        OTHER["Other IDA Events"]
    end
    
    subgraph "Hook Processing"
        HOOK["blc_hook"]
        FLAG["processing_name_change"]
        UPDATE["update_local_name"]
    end
    
    subgraph "Plugin Response"
        REFRESH["refresh_view"]
        AST_RENAME["ast->rename"]
        LOCAL_MAP["locals map update"]
    end
    
    RENAME --> HOOK
    STRUCT --> HOOK
    OTHER --> HOOK
    
    HOOK --> FLAG
    HOOK --> UPDATE
    
    UPDATE --> REFRESH
    UPDATE --> AST_RENAME
    UPDATE --> LOCAL_MAP
```

**Sources:** [plugin.cc:698-744](), [plugin.cc:292-311]()

### Architecture and Processor Support

The plugin maintains comprehensive processor and architecture mappings to support decompilation across different target architectures:

```mermaid
graph TB
    subgraph "Processor Mapping System"
        PROC_MAP["proc_map<int,string>"]
        RETURN_REG["return_reg_map<int,string>"]
        ARCH_MAP["arch_map<int,arch_setup_t>"]
    end
    
    subgraph "Supported Architectures"
        X86["PLFM_386 -> x86"]
        ARM["PLFM_ARM -> ARM"]
        MIPS["PLFM_MIPS -> MIPS"]
        PPC["PLFM_PPC -> PowerPC"]
        OTHER["Other Architectures"]
    end
    
    subgraph "SLEIGH Configuration"
        SLEIGH_ID["sleigh_id generation"]
        ENDIAN["Endianness detection"]
        BITNESS["Architecture bitness"]
        VARIANT["Architecture variant"]
    end
    
    PROC_MAP --> X86
    PROC_MAP --> ARM
    PROC_MAP --> MIPS
    PROC_MAP --> PPC
    PROC_MAP --> OTHER
    
    RETURN_REG --> SLEIGH_ID
    ARCH_MAP --> SLEIGH_ID
    
    SLEIGH_ID --> ENDIAN
    SLEIGH_ID --> BITNESS
    SLEIGH_ID --> VARIANT
```

**Sources:** [plugin.cc:758-802](), [plugin.cc:858-995]()

## User Interface Components

The plugin provides a sophisticated user interface through custom viewers that display decompiled code with interactive features for navigation, editing, and commenting.

### Custom Viewer System

The custom viewer system handles display of decompiled code and user interactions:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| Custom Viewer | Code display | `custom_viewer_handlers_t` |
| Keyboard Handler | `ct_keyboard` | Navigation, renaming, commenting |
| Mouse Handler | `ct_dblclick` | Symbol navigation |
| Navigation | Function traversal | `navigate_to_word`, `decompile_at` |

```mermaid
graph TB
    subgraph "User Interface Layer"
        VIEWER["Custom Viewer"]
        KEYBOARD["ct_keyboard"]
        MOUSE["ct_dblclick"]
        HANDLERS["custom_viewer_handlers_t"]
    end
    
    subgraph "Interactive Features"
        NAV["Navigation (Enter/G)"]
        RENAME["Renaming (N)"]
        COMMENT["Comments (;/#)"]
        XREF["Cross-references (X)"]
        TYPE["Type setting (Y)"]
    end
    
    subgraph "Data Management"
        FUNC_MAP["function_map<TWidget*,Decompiled*>"]
        HISTORIES["histories<TWidget*,qvector<ea_t>>"]
        VIEWS["views<TWidget*,string>"]
    end
    
    VIEWER --> HANDLERS
    HANDLERS --> KEYBOARD
    HANDLERS --> MOUSE
    
    KEYBOARD --> NAV
    KEYBOARD --> RENAME
    KEYBOARD --> COMMENT
    KEYBOARD --> XREF
    KEYBOARD --> TYPE
    
    NAV --> FUNC_MAP
    RENAME --> FUNC_MAP
    COMMENT --> HISTORIES
    XREF --> VIEWS
```

**Sources:** [plugin.cc:390-613](), [plugin.cc:615-629](), [plugin.cc:131-134]()

### Code Generation and Display

The system generates syntax-highlighted C code with IDA Pro's color tagging system:

```mermaid
flowchart TD
    subgraph "Code Generation Pipeline"
        AST["Function AST"]
        GENERATE["generate_code"]
        STRVEC["strvec_t"]
        COMMENTS["Comment Integration"]
        DISPLAY["Custom Viewer Display"]
    end
    
    subgraph "Comment System"
        NETNODE["netnode comment storage"]
        CMT_SPLIT["Comment line splitting"]
        CMT_COLOR["Comment colorization"]
    end
    
    AST --> GENERATE
    GENERATE --> STRVEC
    STRVEC --> COMMENTS
    
    NETNODE --> CMT_SPLIT
    CMT_SPLIT --> CMT_COLOR
    CMT_COLOR --> COMMENTS
    
    COMMENTS --> DISPLAY
```

**Sources:** [plugin.cc:249-282](), [plugin.cc:334-386](), [plugin.cc:313-332]()

## Variable and Symbol Management

The plugin manages the mapping between Ghidra's internal variable names and IDA Pro's symbol system, enabling seamless renaming and type management.

### Local Variable Handling

The `LocalVar` structure and associated mapping system track variable name changes between the two systems:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `LocalVar` | Variable mapping | `ghidra_name`, `current_name`, `offset` |
| `Decompiled` | Function context | `locals` map, `ast`, `ida_func` |

```mermaid
graph LR
    subgraph "Variable Name Mapping"
        GHIDRA_NAME["ghidra_name"]
        CURRENT_NAME["current_name"]
        OFFSET["stack offset"]
    end
    
    subgraph "IDA Pro Integration"
        FRAME["Stack frame"]
        MEMBER["Frame member"]
        IDA_NAME["IDA variable name"]
    end
    
    subgraph "Synchronization"
        RENAME_OP["Rename operation"]
        UPDATE["update_local_name"]
        REFRESH["refresh_view"]
    end
    
    GHIDRA_NAME --> CURRENT_NAME
    OFFSET --> FRAME
    FRAME --> MEMBER
    MEMBER --> IDA_NAME
    
    IDA_NAME --> RENAME_OP
    RENAME_OP --> UPDATE
    UPDATE --> REFRESH
    
    CURRENT_NAME --> REFRESH
```

**Sources:** [plugin.cc:92-99](), [plugin.cc:1021-1066](), [plugin.cc:292-311]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [ast.cc](ast.cc)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [cast.cc](cast.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



## Purpose and Scope

This document covers the decompilation pipeline that transforms machine code into high-level C-like source code. The pipeline orchestrates the flow of data from IDA Pro's disassembler through Ghidra's decompilation engine, ultimately producing formatted source code for display.

For information about the plugin system integration with IDA Pro, see [Plugin System](#3.1). For details about AST processing and code generation, see [AST Processing](#3.3).

## Pipeline Overview

The decompilation pipeline consists of several distinct phases that transform machine code into readable source code. The process begins when a user requests decompilation of a function and ends with formatted C code displayed in a custom viewer.

```mermaid
graph TD
    USER["User Request"] --> ENTRY["decompile_at()"]
    ENTRY --> INIT["ghidra_init()"]
    INIT --> SETUP["Architecture Setup"]
    SETUP --> DECOMP["do_decompile()"]
    DECOMP --> XML["XML Generation"]
    XML --> PARSE["XML Parsing"]
    PARSE --> AST["AST Construction"] 
    AST --> CODE["Code Generation"]
    CODE --> DISPLAY["Display in IDA"]
    
    INIT --> SLEIGH["SLEIGH Spec Loading"]
    SETUP --> ARCH["ida_arch Creation"]
    DECOMP --> FUNCDATA["Funcdata Processing"]
    XML --> PACKED["Packed XML Decode"]
```

**Pipeline Entry Points and Core Functions**

Sources: [plugin.cc:127](), [run.cc:284-387](), [plugin.hh:70]()

## Architecture Initialization

The pipeline begins with architecture-specific setup that configures Ghidra's decompilation engine for the target processor. This phase determines the appropriate SLEIGH specification and initializes the decompilation context.

```mermaid
graph TD
    START["ghidra_init()"] --> GHIDRA_LIB["startDecompilerLibrary()"]
    START --> SLEIGH_ID["get_sleigh_id()"]
    SLEIGH_ID --> PROC_MAP["proc_map lookup"]
    PROC_MAP --> ARCH_SPEC["Architecture Specification"]
    ARCH_SPEC --> IDA_ARCH["new ida_arch()"]
    IDA_ARCH --> CONTEXT["ContextInternal setup"]
    CONTEXT --> READY["Architecture Ready"]
    
    PROC_MAP --> PLFM_386["x86"]
    PROC_MAP --> PLFM_ARM["ARM"] 
    PROC_MAP --> PLFM_MIPS["MIPS"]
    PROC_MAP --> PLFM_PPC["PowerPC"]
```

**Architecture Detection and SLEIGH Configuration**

The system maps IDA Pro's processor identifiers to Ghidra's SLEIGH specifications using the `proc_map` table. Each architecture requires specific configuration for endianness, bit width, and instruction set variants.

| Processor | IDA Constant | SLEIGH ID | Configuration |
|-----------|--------------|-----------|---------------|
| x86/x64 | `PLFM_386` | `"x86:LE:32:default"` | Windows/GCC variants |
| ARM | `PLFM_ARM` | `"ARM:LE:32:v7"` | Thumb mode detection |
| MIPS | `PLFM_MIPS` | `"MIPS:LE:32:default"` | N32 ABI support |
| PowerPC | `PLFM_PPC` | `"PowerPC:BE:32:default"` | Xbox 360 variants |

Sources: [run.cc:189-244](), [plugin.cc:756-825](), [plugin.cc:858-995]()

## Core Decompilation Process

The `do_decompile()` function orchestrates the main decompilation workflow, managing the transformation from machine code to structured analysis data.

```mermaid
graph TD
    DO_DECOMP["do_decompile(start_ea, end_ea)"] --> ADDR["Address(arch->getDefaultCodeSpace(), start_ea)"]
    ADDR --> FIND_FUNC["global->findFunction(addr)"]
    FIND_FUNC --> FUNCDATA["Funcdata *fd"]
    
    FUNCDATA --> THUMB_CHECK{"ARM Thumb Mode?"}
    THUMB_CHECK -->|Yes| SET_THUMB["arch->context->setVariable('TMode', addr, 1)"]
    THUMB_CHECK -->|No| NAME_CHECK
    SET_THUMB --> NAME_CHECK
    
    NAME_CHECK["Check Function Name"] --> CLEAR["arch->clearAnalysis(fd)"]
    CLEAR --> ARCH_SETUP["Architecture-specific setup"]
    ARCH_SETUP --> RESET["arch->allacts.getCurrent()->reset(*fd)"]
    RESET --> PERFORM["arch->allacts.getCurrent()->perform(*fd)"]
    
    PERFORM --> SUCCESS{"res >= 0?"}
    SUCCESS -->|Yes| PRINT_SETUP["Setup PrintLanguage"]
    SUCCESS -->|No| ERROR["Error State"]
    
    PRINT_SETUP --> DOC_FUNC["arch->print->docFunction(fd)"]
    DOC_FUNC --> MARKUP["Generate XML Markup"]
    MARKUP --> PACKED["Packed XML Output"]
    PACKED --> BUILD_TREE["build_from_packed()"]
    BUILD_TREE --> FUNC_AST["func_from_tree()"]
```

**Function Analysis and Action System**

The decompilation process leverages Ghidra's action system to perform incremental analysis. Each action represents a specific analysis or transformation step, such as dead code elimination, type propagation, or control flow recovery.

Sources: [run.cc:284-387](), [action.cc:1-100](), [cast.cc:1-50]()

## XML Processing and Parsing

Ghidra generates decompiled output as packed XML markup that contains both structural information and formatting hints. The XML parsing phase converts this binary-encoded data into a structured tree representation.

```mermaid
graph TD
    DOCFUNC["arch->print->docFunction(fd)"] --> MARKUP_STREAM["stringstream with markup"]
    MARKUP_STREAM --> PACKED_BYTES["vector<uint8_t> packed"]
    PACKED_BYTES --> BUILD_TREE["build_from_packed(packed)"]
    
    BUILD_TREE --> PARSE_LOOP["parse() loop"]
    PARSE_LOOP --> ELEMENT_START{"ELEMENT_START?"}
    ELEMENT_START -->|Yes| NEW_ELEMENT["new XmlElement(tag)"]
    ELEMENT_START -->|No| ATTRIBUTE{"ATTRIBUTE?"}
    
    NEW_ELEMENT --> RECURSE["Recursive parse()"]
    RECURSE --> ADD_CHILD["parent->addChild()"]
    
    ATTRIBUTE -->|Yes| ATTR_TYPE{"Attribute Type"}
    ATTRIBUTE -->|No| ELEMENT_END{"ELEMENT_END?"}
    
    ATTR_TYPE --> STRING_ATTR["String Content"]
    ATTR_TYPE --> INT_ATTR["Integer Value"] 
    ATTR_TYPE --> BOOL_ATTR["Boolean Flag"]
    
    STRING_ATTR --> ADD_ATTR["parent->addAttribute()"]
    INT_ATTR --> ADD_ATTR
    BOOL_ATTR --> ADD_ATTR
    
    ELEMENT_END --> RETURN["Return to parent"]
```

**XML Element Types and Structure**

The XML structure represents various code constructs with specific element tags and attributes:

| Element Tag | Purpose | Key Attributes |
|-------------|---------|----------------|
| `ast_tag_function` | Function declaration | `name`, `prototype` |
| `ast_tag_block` | Code blocks | `indent`, `brace` |
| `ast_tag_statement` | Individual statements | `line`, `column` |
| `ast_tag_op` | Operations and expressions | `opcode`, `color` |
| `ast_tag_vardecl` | Variable declarations | `type`, `name`, `scope` |

Sources: [xml_tree.cc:469-609](), [run.cc:342-378](), [ast.cc:169-189]()

## AST Construction and Code Generation

The final phase converts the parsed XML tree into an Abstract Syntax Tree and generates formatted C code for display. This process handles syntax highlighting, indentation, and comment integration.

```mermaid
graph TD
    FUNC_TREE["func_from_tree(root, start_ea)"] --> PROCESS_FUNC["Process function element"]
    PROCESS_FUNC --> PROTOTYPE["Build Funcproto"]
    PROTOTYPE --> PARAMS["Process parameters"]
    PARAMS --> BODY["Process function body"]
    
    BODY --> BLOCK_HANDLER["block_handler()"]
    BLOCK_HANDLER --> STMT_LOOP["Statement processing loop"]
    STMT_LOOP --> STMT_TYPE{"Statement Type"}
    
    STMT_TYPE --> IF_STMT["If Statement"]
    STMT_TYPE --> WHILE_STMT["While Loop"]
    STMT_TYPE --> ASSIGN_STMT["Assignment"]
    STMT_TYPE --> CALL_STMT["Function Call"]
    STMT_TYPE --> RETURN_STMT["Return Statement"]
    
    IF_STMT --> COND_EXPR["Process condition"]
    IF_STMT --> IF_BLOCK["Process if block"]
    IF_STMT --> ELSE_BLOCK["Process else block"]
    
    ASSIGN_STMT --> LVAL["Process lvalue"]
    ASSIGN_STMT --> RVAL["Process rvalue"]
    
    CALL_STMT --> FUNC_NAME["Process function name"]
    CALL_STMT --> ARGS["Process arguments"]
    
    RETURN_STMT --> RET_EXPR["Process return expression"]
```

**Code Generation and Formatting**

The AST generates formatted output through the `print()` method hierarchy. Each AST node type implements specific formatting logic including syntax highlighting, indentation, and comment placement.

```mermaid
graph TD
    GENERATE["generate_code(Decompiled *dec)"] --> PRINT_LOOP["AST print loop"]
    PRINT_LOOP --> NODE_PRINT["node->print()"]
    NODE_PRINT --> APPEND_LINE["Append to strvec_t"]
    
    APPEND_LINE --> COMMENT_CHECK["Check for comments"]
    COMMENT_CHECK -->|Found| NETNODE["netnode lookup"]
    COMMENT_CHECK -->|None| NEXT_LINE["Next line"]
    
    NETNODE --> COMMENT_TEXT["Extract comment text"]
    COMMENT_TEXT --> COLOR_COMMENT["Apply comment coloring"]
    COLOR_COMMENT --> SPLIT_LINES["Split multi-line comments"]
    SPLIT_LINES --> APPEND_COMMENT["Append comment lines"]
    
    APPEND_COMMENT --> NEXT_LINE
    NEXT_LINE --> DONE{"More lines?"}
    DONE -->|Yes| PRINT_LOOP
    DONE -->|No| RETURN_STRVEC["Return formatted text"]
```

**Syntax Highlighting and Display**

The generated code includes IDA Pro color tags for syntax highlighting:

| Color Tag | Purpose | Usage |
|-----------|---------|-------|
| `COLOR_KEYWORD` | Language keywords | `if`, `while`, `return` |
| `COLOR_DNAME` | Variable names | Local and global identifiers |
| `COLOR_IMPNAME` | Import names | External function calls |
| `COLOR_SYMBOL` | Operators and punctuation | `{`, `}`, `=`, `;` |
| `COLOR_NUMBER` | Numeric literals | Integer and floating point |
| `COLOR_DSTR` | String literals | Quoted string constants |

Sources: [ast.cc:249-282](), [ast.cc:340-350](), [plugin.cc:249-290]()

## Pipeline Error Handling and Recovery

The decompilation pipeline includes comprehensive error handling at each phase to gracefully handle analysis failures and provide meaningful feedback to users.

```mermaid
graph TD
    ERROR_CHECK["Error Detection"] --> ERROR_TYPE{"Error Type"}
    ERROR_TYPE --> ARCH_ERROR["Architecture Error"]
    ERROR_TYPE --> DECOMP_ERROR["Decompilation Error"] 
    ERROR_TYPE --> XML_ERROR["XML Processing Error"]
    ERROR_TYPE --> AST_ERROR["AST Construction Error"]
    
    ARCH_ERROR --> INVALID_PROC["Invalid Processor"]
    ARCH_ERROR --> SLEIGH_MISSING["Missing SLEIGH Spec"]
    
    DECOMP_ERROR --> TIMEOUT["Analysis Timeout"]
    DECOMP_ERROR --> COMPLEX_FUNC["Complex Function"]
    DECOMP_ERROR --> UNIMPL_INST["Unimplemented Instruction"]
    
    XML_ERROR --> MALFORMED["Malformed XML"]
    XML_ERROR --> BUFFER_END["Unexpected Buffer End"]
    
    AST_ERROR --> UNKNOWN_NODE["Unknown AST Node"]
    AST_ERROR --> TYPE_ERROR["Type Resolution Error"]
    
    INVALID_PROC --> ERROR_MSG["Display error message"]
    SLEIGH_MISSING --> ERROR_MSG
    TIMEOUT --> PARTIAL_RESULT["Show partial results"]
    COMPLEX_FUNC --> FALLBACK["Fallback to disassembly"]
```

**Error Recovery Strategies**

Sources: [run.cc:222-234](), [run.cc:326-331](), [xml_tree.cc:450-463](), [ast.cc:1029-1050]()

---

# Page: AST Processing

# AST Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ast.cc](ast.cc)
- [ast.hh](ast.hh)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)

</details>



This document covers the Abstract Syntax Tree (AST) processing system in the blc plugin, which converts Ghidra's decompiled output into an interactive source code representation. The AST processing handles XML parsing, syntax tree construction, code generation, and interactive features like symbol renaming and navigation.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#3.2). For details about the plugin's integration with IDA Pro, see [Plugin System](#3.1).

## Overview

The AST processing system serves as the bridge between Ghidra's decompiler output and the interactive source code display in IDA Pro. It transforms Ghidra's XML markup into a structured syntax tree that can generate formatted C code and support user interactions.

```mermaid
flowchart TD
    subgraph "Ghidra Output"
        XML["XML Markup"]
        PACKED["Packed Binary Data"]
    end
    
    subgraph "AST Processing"
        XMLTREE["XmlElement Tree"]
        AST["Function AST"]
        CODEGEN["Code Generation"]
    end
    
    subgraph "Plugin Integration"
        DISPLAY["Source Display"]
        INTERACT["Interactive Features"]
        RENAME["Symbol Renaming"]
    end
    
    XML --> PACKED
    PACKED --> XMLTREE
    XMLTREE --> AST
    AST --> CODEGEN
    AST --> INTERACT
    CODEGEN --> DISPLAY
    INTERACT --> RENAME
```

Sources: [ast.cc:375-378](), [run.cc:360-378](), [plugin.cc:249-282]()

## AST Node Hierarchy

The AST system defines a comprehensive hierarchy of node types representing different language constructs:

```mermaid
classDiagram
    class AstItem {
        +line_begin: int
        +col_start: int  
        +print()
        +rename(oldname, newname)
    }
    
    class Statement {
        +print()
    }
    
    class Expression {
        +print()
    }
    
    class Function {
        +addr: uint64_t
        +prototype: Funcproto
        +block: Block
        +print(cfunc)
    }
    
    class Block {
        +block: vector~Statement*~
        +push_back(Statement*)
    }
    
    class VarDecl {
        +type: Type*
        +var: NameExpr*
        +init: Expression*
        +getName()
    }
    
    class ConditionalStatement {
        +cond: Expression*
        +block: Block
    }
    
    class BinaryExpr {
        +op: string
        +lhs: Expression*
        +rhs: Expression*
    }
    
    class CallExpr {
        +func: Expression*
        +args: Expression*
    }
    
    AstItem <|-- Statement
    AstItem <|-- Expression
    Statement <|-- Function
    Statement <|-- VarDecl
    Statement <|-- ConditionalStatement
    Expression <|-- BinaryExpr
    Expression <|-- CallExpr
    ConditionalStatement <|-- If
    ConditionalStatement <|-- While
```

Sources: [ast.hh:46-469](), [ast.cc:264-339]()

## XML to AST Conversion

The conversion process transforms Ghidra's XML markup into a structured AST through several stages:

### Packed Data Processing

Ghidra outputs markup data that gets converted to packed binary format, then parsed into an XML element tree:

```mermaid
flowchart LR
    subgraph "XML Processing"
        MARKUP["Ghidra Markup"]
        PACKED["vector~uint8_t~ packed"]
        XMLROOT["XmlElement* root"]
    end
    
    subgraph "AST Construction"
        FUNCTREE["func_from_tree()"]
        HANDLERS["Statement/Expression Handlers"]
        RESULT["Function* ast"]
    end
    
    MARKUP --> PACKED
    PACKED --> XMLROOT
    XMLROOT --> FUNCTREE
    FUNCTREE --> HANDLERS
    HANDLERS --> RESULT
```

The `build_from_packed` function creates the XML tree, and `func_from_tree` orchestrates the AST construction using specialized handler functions.

Sources: [run.cc:367-378](), [ast.cc:1397-1509]()

### Handler Functions

The conversion uses dedicated handler functions for different language constructs:

| Handler Function | Purpose | XML Elements Processed |
|------------------|---------|----------------------|
| `statement_handler` | Processes statements | `ast_tag_op`, `ast_tag_label`, `ast_tag_syntax` |
| `expr_handler` | Processes expressions | Binary ops, unary ops, function calls |
| `vardecl_handler` | Processes variable declarations | Type and variable name elements |
| `switch_handler` | Processes switch statements | Case labels and blocks |
| `return_handler` | Processes return statements | Return expressions |

Sources: [ast.cc:1027-1509](), [ast.cc:162-167]()

## Code Generation

The AST generates formatted C code through the `print()` method hierarchy. Each node type implements formatting specific to its construct:

### Formatting System

The code generation uses a static formatting system with indentation and color coding:

```mermaid
flowchart TD
    subgraph "Formatting State"
        CFUNC["AstItem::cfunc (vector<string>*)"]
        LINE["AstItem::line (string)"]
        INDENT["AstItem::indent (size_t)"]
    end
    
    subgraph "Print Methods"
        FUNCTION["Function::print()"]
        BLOCK["Block::print()"]
        STMT["Statement::print()"]
        EXPR["Expression::print()"]
    end
    
    subgraph "Output Processing"
        COLORED["append_colored()"]
        FLUSH["flush()"]
        RESULT["Formatted Code Lines"]
    end
    
    FUNCTION --> BLOCK
    BLOCK --> STMT
    STMT --> EXPR
    COLORED --> LINE
    FLUSH --> CFUNC
    CFUNC --> RESULT
```

Sources: [ast.cc:268-350](), [ast.cc:898-915]()

### Color Coding

The system applies IDA Pro color codes for syntax highlighting:

- `COLOR_KEYWORD` - Language keywords (if, while, return)
- `COLOR_SYMBOL` - Punctuation and operators  
- `COLOR_DNAME` - Variable names
- `COLOR_IMPNAME` - External function names
- `COLOR_DSTR` - String literals

Sources: [ast.cc:52-64](), [ast.cc:291-318]()

## Interactive Features

The AST supports several interactive features accessible through the plugin interface:

### Symbol Renaming

The `rename()` method propagates symbol name changes throughout the AST:

```mermaid
flowchart TD
    subgraph "Rename Operation"
        USER["User Input (N key)"]
        CURRENT["get_current_word()"]
        VALIDATE["Validate New Name"]
    end
    
    subgraph "AST Update"
        RENAME["ast->rename(old, new)"]
        PROPAGATE["Recursive rename() calls"]
        UPDATE["Update all references"]
    end
    
    subgraph "Display Refresh"
        REGENERATE["generate_code()"]
        REFRESH["refresh_view()"]
        REPAINT["repaint_custom_viewer()"]
    end
    
    USER --> CURRENT
    CURRENT --> VALIDATE
    VALIDATE --> RENAME
    RENAME --> PROPAGATE
    PROPAGATE --> UPDATE
    UPDATE --> REGENERATE
    REGENERATE --> REFRESH
    REFRESH --> REPAINT
```

Sources: [plugin.cc:404-467](), [ast.cc:422-427](), [ast.cc:912-915]()

### Navigation Support

The AST maintains position information for interactive navigation:

- `line_begin`/`line_end` - Source line range
- `col_start`/`col_end` - Column position range
- Mouse/keyboard navigation to symbols

Sources: [ast.hh:63-67](), [plugin.cc:177-231]()

## Integration with Plugin System

The AST integrates with the plugin's decompilation and display system:

### Decompiled Structure

The `Decompiled` struct manages AST instances alongside IDA function data:

```mermaid
classDiagram
    class Decompiled {
        +ast: Function*
        +ida_func: func_t*
        +sv: strvec_t*
        +locals: map~string, LocalVar*~
        +set_ud(strvec_t*)
        +get_ud()
    }
    
    class LocalVar {
        +ghidra_name: string
        +current_name: string
        +offset: ea_t
    }
    
    class Function {
        +addr: uint64_t
        +prototype: Funcproto
        +block: Block
        +rename(old, new)
    }
    
    Decompiled *-- Function
    Decompiled *-- LocalVar
```

Sources: [plugin.cc:101-126](), [plugin.cc:92-99]()

### Code Generation Pipeline

The `generate_code` function bridges the AST and display system:

1. Calls `ast->print()` to generate code lines
2. Processes stored comments from IDA netnodes
3. Applies color formatting and comment integration
4. Updates the custom viewer display

Sources: [plugin.cc:249-282](), [plugin.cc:284-289]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [address.hh](address.hh)
- [blc.vcxproj](blc.vcxproj)
- [blc.vcxproj.filters](blc.vcxproj.filters)
- [cast.cc](cast.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This section provides information for developers who want to build, modify, or extend the blc plugin. It covers building the plugin from source code, understanding the binary distribution system, and setting up a development environment for different platforms and IDA Pro versions.

For information about the plugin's core architecture and how components work together, see [Core Architecture](#3). For details about integrating with Ghidra's libraries and systems, see [Technical Reference](#5).

## Build System Overview

The blc plugin uses a multi-platform build system supporting both Unix-style Makefiles and Visual Studio projects. The build process compiles the plugin into platform-specific dynamic libraries that integrate with different versions of IDA Pro.

```mermaid
graph TB
    subgraph "Source Files"
        SRC["C++ Source Files<br/>plugin.cc, run.cc, ast.cc<br/>xml_tree.cc, action.cc, cast.cc"]
        HDR["Header Files<br/>*.hh includes"]
    end
    
    subgraph "Build Systems"
        MAKE["Makefile<br/>Unix/Linux/macOS"]
        VCPROJ["blc.vcxproj<br/>Windows Visual Studio"]
    end
    
    subgraph "Dependencies"
        IDASDK["IDA SDK<br/>Headers & Libraries"]
        GHIDRALIB["Ghidra Libraries<br/>Embedded Components"]
    end
    
    subgraph "Output Binaries"
        WINBINS["Windows DLLs<br/>blc.dll, blc64.dll"]
        MACBINS["macOS Libraries<br/>blc.dylib, blc64.dylib"]
        LINUXBINS["Linux Libraries<br/>blc.so, blc64.so"]
    end
    
    SRC --> MAKE
    SRC --> VCPROJ
    HDR --> MAKE
    HDR --> VCPROJ
    
    IDASDK --> MAKE
    IDASDK --> VCPROJ
    GHIDRALIB --> MAKE
    GHIDRALIB --> VCPROJ
    
    MAKE --> MACBINS
    MAKE --> LINUXBINS
    VCPROJ --> WINBINS
```

Sources: [Makefile:1-156](), [blc.vcxproj:1-340]()

## Platform Detection and Configuration

The build system automatically detects the target platform and IDA Pro version, then configures appropriate compiler flags and library paths:

```mermaid
graph LR
    subgraph "Platform Detection"
        PLATFORM["PLATFORM=$(shell uname)"]
        SDKVER["SDKVER Detection<br/>from directory path"]
        IDAVER["IDAVER Parsing<br/>from SDK version"]
    end
    
    subgraph "Configuration Variables"
        LINUX_CFG["Linux Config<br/>PLATFORM_CFLAGS=-D__LINUX__<br/>PLUGIN_EXT=.so/.plx"]
        DARWIN_CFG["macOS Config<br/>PLATFORM_CFLAGS=-D__MAC__<br/>PLUGIN_EXT=.dylib/.pmc"]
        WIN_CFG["Windows Config<br/>Via vcxproj<br/>PLUGIN_EXT=.dll"]
    end
    
    subgraph "Build Outputs"
        BINS32["32-bit Binaries"]
        BINS64["64-bit Binaries"]
    end
    
    PLATFORM --> LINUX_CFG
    PLATFORM --> DARWIN_CFG
    SDKVER --> LINUX_CFG
    SDKVER --> DARWIN_CFG
    IDAVER --> WIN_CFG
    
    LINUX_CFG --> BINS32
    LINUX_CFG --> BINS64
    DARWIN_CFG --> BINS32
    DARWIN_CFG --> BINS64
    WIN_CFG --> BINS32
    WIN_CFG --> BINS64
```

The Makefile uses shell commands to detect the IDA SDK version and configure build parameters accordingly. Key detection logic includes:

- `SDKVER` extraction from directory path using `grep -o -E "idasdk[_a-z]*[0-9]{2,3}"`
- `IDAVER` parsing to determine major version for compatibility
- Platform-specific file extensions and compiler flags

Sources: [Makefile:4-10](), [Makefile:12-57]()

## Source File Organization

The build system compiles a comprehensive set of source files representing the full Ghidra decompiler integration:

| Component Category | Key Files | Purpose |
|-------------------|-----------|---------|
| Plugin Interface | `plugin.cc`, `run.cc` | IDA Pro integration layer |
| Core Decompiler | `action.cc`, `funcdata.cc`, `architecture.cc` | Ghidra decompiler engine |
| AST Processing | `ast.cc`, `xml_tree.cc` | Syntax tree generation and XML handling |
| Address Management | `address.cc`, `space.cc` | Memory address abstraction |
| Type System | `cast.cc`, `type.cc`, `typeop.cc` | Data type management and casting |
| SLEIGH Translation | `sleigh.cc`, `sleighbase.cc`, `translate.cc` | Instruction semantics |

The complete source list is defined in the Makefile `SRCS` variable, containing 93 C++ source files that comprise the entire decompiler system.

Sources: [Makefile:75-93](), [blc.vcxproj:152-242]()

# Building from Source

## Prerequisites

### IDA SDK Setup

The build system requires the IDA SDK to be properly installed and configured:

- Set `IDA_SDK` variable to point to your SDK directory (defaults to `../../`)
- Ensure IDA SDK version matches your target IDA Pro installation
- The SDK path should contain the standard IDA SDK structure with `include/` and library directories

### Compiler Requirements

| Platform | Compiler | Flags |
|----------|----------|-------|
| Linux/macOS | g++ | `-std=c++11 -Wextra -Os -fPIC` |
| Windows | Visual Studio | C++11 support, Multi-threaded runtime |

Sources: [Makefile:1-2](), [Makefile:67](), [blc.vcxproj:67-82]()

## Unix/Linux/macOS Build Process

### Basic Build Commands

```bash
# Build for current platform
make

# Build with specific IDA SDK path
IDA_SDK=/path/to/idasdk make

# Install to IDA plugins directory
make install

# Clean build artifacts
make clean
```

### Architecture-Specific Builds

The Makefile automatically detects and builds appropriate architectures:

```mermaid
graph TB
    subgraph "Build Detection"
        DETECT_IDA["Detect IDA Installation<br/>Linux: /opt/ida-$(IDAVER)<br/>macOS: /Applications/IDA Pro"]
        DETECT_64["Check for 64-bit Support<br/>HAVE_IDA64 detection"]
    end
    
    subgraph "Build Targets"
        BUILD_32["32-bit Build<br/>OBJDIR32/BINARY32"]
        BUILD_64["64-bit Build<br/>OBJDIR64/BINARY64"]
    end
    
    subgraph "Output Files"
        OUT_32["blc.so/blc.dylib"]
        OUT_64["blc64.so/blc64.dylib"]
    end
    
    DETECT_IDA --> BUILD_32
    DETECT_64 --> BUILD_64
    BUILD_32 --> OUT_32
    BUILD_64 --> OUT_64
```

Sources: [Makefile:17-23](), [Makefile:36-57](), [Makefile:101-119]()

### Installation Process

The `make install` target performs automated installation:

1. Copies plugin binaries to IDA plugins directory
2. Extracts SLEIGH specification files from `blc_sleigh_files.tgz`
3. Places files in appropriate IDA Pro installation location

Sources: [Makefile:121-125]()

## Windows Build Process

### Visual Studio Configuration

The Visual Studio project (`blc.vcxproj`) defines two main configurations:

| Configuration | Target | Output | Preprocessor Defines |
|---------------|--------|--------|---------------------|
| Release | 32-bit | `blc.dll` | `__X64__`, `__NT__`, `__IDP__` |
| Release64 | 64-bit | `blc64.dll` | `__EA64__`, `__X64__`, `__NT__`, `__IDP__` |

### Build Dependencies

Windows builds link against:
- `ida.lib` - IDA Pro SDK library
- `zlib.lib` - Compression library 
- Static runtime libraries (`MultiThreaded`)

### Library Search Paths

The project configures different library paths for 32-bit and 64-bit builds:
- 32-bit: `..\..\lib\x64_win_vc_32`, `..\..\lib\x64_win_vc_32_pro`
- 64-bit: `lib\x64`, `..\..\lib\x64_win_vc_64`, `..\..\lib\x64_win_vc_64_pro`

Sources: [blc.vcxproj:58-104](), [blc.vcxproj:105-151]()

# Binary Distribution

The blc plugin provides extensive pre-compiled binary distribution across multiple platforms and IDA Pro versions, organized in a systematic directory structure.

```mermaid
graph TB
    subgraph "Distribution Structure"
        ROOT["bins/"]
        
        subgraph "Platform Directories"
            WIN["win/"]
            MAC["mac/"]  
            LINUX["linux/"]
        end
        
        subgraph "Version Directories"
            IDA70["ida70/"]
            IDA71["ida71/"]
            IDA72["ida72/"]
            IDA73["ida73/"]
            IDA75["ida75/"]
            IDA76["ida76/"]
            IDA82["ida82/"]
        end
        
        subgraph "Binary Files"
            WIN_BINS["blc.dll<br/>blc64.dll"]
            MAC_BINS["blc.dylib<br/>blc64.dylib"]
            LINUX_BINS["blc.so<br/>blc64.so"]
        end
    end
    
    ROOT --> WIN
    ROOT --> MAC
    ROOT --> LINUX
    
    WIN --> IDA70
    WIN --> IDA71
    WIN --> IDA72
    WIN --> IDA73
    WIN --> IDA75
    WIN --> IDA76
    WIN --> IDA82
    
    IDA70 --> WIN_BINS
    MAC --> MAC_BINS
    LINUX --> LINUX_BINS
```

Sources: Based on overall system architecture diagrams

## Platform Support Matrix

| Platform | IDA Versions | 32-bit Binary | 64-bit Binary | Notes |
|----------|--------------|---------------|---------------|-------|
| Windows | 7.0, 7.1, 7.2, 7.3, 7.5, 7.6, 8.2 | `blc.dll` | `blc64.dll` | Most comprehensive support |
| macOS | 7.0, 7.1, 7.2, 7.3, 7.4, 7.5 | `blc.dylib` | `blc64.dylib` | Up to IDA Pro 7.5 |
| Linux | 7.0, 7.1, 7.2, 7.3, 7.5, 7.7 | `blc.so` | `blc64.so` | Extended to 7.7 |

## File Naming Conventions

The binary distribution follows consistent naming patterns:

### Extension Mapping by Platform
- **Windows**: `.dll` (32-bit), `64.dll` (64-bit) 
- **macOS**: `.dylib` (32-bit), `64.dylib` (64-bit)
- **Linux**: `.so` (32-bit), `64.so` (64-bit)

### Legacy IDA 6.x Support
For older IDA Pro versions (6.x), different extensions are used:
- **Windows**: `.plw` (32-bit), `.p64` (64-bit)
- **macOS**: `.pmc` (32-bit), `.pmc64` (64-bit) 
- **Linux**: `.plx` (32-bit), `.plx64` (64-bit)

Sources: [Makefile:25-31](), [Makefile:42-48]()

# Windows Binaries

Windows binary distribution provides the most comprehensive coverage of IDA Pro versions, supporting releases from 7.0 through 8.2.

## Distribution Layout

```
bins/win/
├── ida70/
│   ├── blc.dll
│   └── blc64.dll
├── ida71/
│   ├── blc.dll
│   └── blc64.dll
├── ida72/
│   ├── blc.dll
│   └── blc64.dll
├── ida73/
│   ├── blc.dll
│   └── blc64.dll
├── ida75/
│   ├── blc.dll
│   └── blc64.dll
├── ida76/
│   ├── blc.dll
│   └── blc64.dll
└── ida82/
    ├── blc.dll
    └── blc64.dll
```

## Build Configuration Details

Windows binaries are built using Visual Studio with specific configurations for compatibility:

| Setting | 32-bit Build | 64-bit Build |
|---------|--------------|--------------|
| Platform Toolset | v142 | v142 |
| Runtime Library | MultiThreaded | MultiThreaded |
| Calling Convention | StdCall | StdCall |
| Output File | `blc.dll` | `blc64.dll` |
| Preprocessor | `WIN32`, `__NT__`, `__IDP__`, `__X64__` | `WIN32`, `__NT__`, `__IDP__`, `__EA64__`, `__X64__` |

## Installation Process

1. Copy appropriate DLL files to IDA Pro plugins directory
2. Ensure SLEIGH specification files are available
3. Set `GHIDRA_DIR` environment variable if required

Sources: [blc.vcxproj:19-31](), [blc.vcxproj:51-57]()

# macOS Binaries

macOS binary distribution supports IDA Pro versions 7.0 through 7.5, providing both 32-bit and 64-bit dynamic libraries.

## Distribution Layout

```
bins/mac/
├── ida70/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida71/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida72/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida73/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida74/
│   ├── blc.dylib
│   └── blc64.dylib
└── ida75/
    ├── blc.dylib
    └── blc64.dylib
```

## macOS-Specific Build Configuration

The Makefile detects macOS installations and configures builds accordingly:

```mermaid
graph LR
    subgraph "macOS Detection"
        DETECT["Platform Detection<br/>PLATFORM=Darwin"]
        FIND_IDA["Find IDA Installation<br/>/Applications/IDA Pro $(IDAVER)"]
    end
    
    subgraph "Build Configuration"
        CFLAGS["Compiler Flags<br/>-D__MAC__ -D__UNIX__"]
        LDFLAGS["Linker Flags<br/>-dynamiclib"]
        LIBS["Libraries<br/>-lida -lida64"]
    end
    
    subgraph "Output"
        DYLIB32["blc.dylib"]
        DYLIB64["blc64.dylib"]
    end
    
    DETECT --> FIND_IDA
    FIND_IDA --> CFLAGS
    CFLAGS --> LDFLAGS
    LDFLAGS --> LIBS
    LIBS --> DYLIB32
    LIBS --> DYLIB64
```

## Installation Paths

macOS installations are detected in standard Application directories:
- IDA Pro installations: `/Applications/IDA Pro $(IDAVER)/`
- Plugin installation: `$(IDA)/plugins/`
- Library detection: Search for `libida64.dylib` to determine 64-bit support

Sources: [Makefile:36-57]()

# Linux Binaries

Linux binary distribution supports IDA Pro versions 7.0 through 7.7, extending support beyond other platforms for newer IDA releases.

## Distribution Layout

```
bins/linux/
├── ida70/
│   ├── blc.so
│   └── blc64.so
├── ida71/
│   ├── blc.so
│   └── blc64.so
├── ida72/
│   ├── blc.so
│   └── blc64.so
├── ida73/
│   ├── blc.so
│   └── blc64.so
├── ida75/
│   ├── blc.so
│   └── blc64.so
└── ida77/
    ├── blc.so
    └── blc64.so
```

## Linux Build Configuration

Linux builds use standard shared library conventions with automatic IDA Pro detection:

```mermaid
graph TB
    subgraph "Installation Detection"
        DETECT_OPT["/opt/ida-$(IDAVER)"]
        DETECT_PRO["/opt/idapro-$(IDAVER)"]
        CHECK_64["Check libida64.so<br/>for 64-bit support"]
    end
    
    subgraph "Build Settings"
        CFLAGS_LINUX["-D__LINUX__ -D__UNIX__<br/>-m64 -fPIC"]
        LDFLAGS_LINUX["-shared -s"]
        LIBS_LINUX["-lida -lida64"]
    end
    
    subgraph "Extensions"
        SO_NEW[".so (IDA 7+)"]
        PLX_OLD[".plx (IDA 6.x)"]
    end
    
    DETECT_OPT --> CHECK_64
    DETECT_PRO --> CHECK_64
    CHECK_64 --> CFLAGS_LINUX
    CFLAGS_LINUX --> LDFLAGS_LINUX
    LDFLAGS_LINUX --> SO_NEW
    SO_NEW --> PLX_OLD
```

## Library Paths and Dependencies

Linux builds require proper library path configuration:
- IDA installation paths: `/opt/ida-$(IDAVER)` or `/opt/idapro-$(IDAVER)`
- Library directory: `-L$(IDA)` added to linker flags
- Runtime dependencies: `libida.so`, `libida64.so`

Sources: [Makefile:17-35]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [action.cc](action.cc)
- [address.hh](address.hh)
- [ast.hh](ast.hh)
- [blc.vcxproj](blc.vcxproj)
- [blc.vcxproj.filters](blc.vcxproj.filters)
- [cast.cc](cast.cc)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This document covers how to compile the blc plugin from source code using the available build systems. It explains the build process, dependencies, platform-specific configurations, and output artifacts. For information about using pre-compiled binaries, see [Binary Distribution](#4.2).

## Prerequisites and Setup

Building blc requires specific directory structure and dependencies to be properly configured before compilation can begin.

### Directory Structure Requirements

The plugin must be built within the IDA SDK directory structure. Clone the blc repository into your IDA SDK's plugins subdirectory:

```
<IDA_SDK>/plugins/blc/
```

This placement is critical because all build files use relative paths to locate IDA header files and link libraries. The `Makefile` sets `IDA_SDK=../../` [Makefile:2](), while the Visual Studio project uses `..\..\include` for additional include directories [blc.vcxproj:70]().

### Build System Architecture

```mermaid
graph TB
    subgraph "Source Structure"
        SRC["Source Files<br/>(75+ .cc files)"]
        HDR["Header Files<br/>(.hh, .h files)"]
        BUILD_UNIX["Makefile"]
        BUILD_WIN["blc.vcxproj"]
    end
    
    subgraph "Platform Detection"
        DETECT["Platform Detection<br/>PLATFORM=$(shell uname)"]
        IDAVER["IDA Version Detection<br/>SDKVER extraction"]
    end
    
    subgraph "Build Configurations"
        LINUX_32["Linux 32-bit<br/>blc.so"]
        LINUX_64["Linux 64-bit<br/>blc64.so"]
        MAC_32["macOS 32-bit<br/>blc.dylib"]
        MAC_64["macOS 64-bit<br/>blc64.dylib"]
        WIN_32["Windows 32-bit<br/>blc.dll"]
        WIN_64["Windows 64-bit<br/>blc64.dll"]
    end
    
    BUILD_UNIX --> DETECT
    BUILD_WIN --> WIN_32
    BUILD_WIN --> WIN_64
    DETECT --> IDAVER
    IDAVER --> LINUX_32
    IDAVER --> LINUX_64
    IDAVER --> MAC_32
    IDAVER --> MAC_64
    
    SRC --> BUILD_UNIX
    SRC --> BUILD_WIN
    HDR --> BUILD_UNIX
    HDR --> BUILD_WIN
```

Sources: [Makefile:1-156](), [blc.vcxproj:1-340]()

## Unix/Linux/macOS Build Process

### Makefile Configuration

The `Makefile` automatically detects platform and IDA SDK version using shell commands. Platform detection uses `PLATFORM=$(shell uname | cut -f 1 -d _)` [Makefile:12](), while IDA version extraction uses complex `grep` patterns to parse the directory name [Makefile:4-6]().

### Source File Compilation

The build process compiles a comprehensive list of source files defined in the `SRCS` variable [Makefile:75-93](). These files include core Ghidra decompiler components, IDA integration modules, and plugin-specific code:

```mermaid
graph LR
    subgraph "Core Components"
        CORE["action.cc<br/>address.cc<br/>architecture.cc<br/>ast.cc"]
    end
    
    subgraph "IDA Integration"
        IDA["ida_arch.cc<br/>ida_load_image.cc<br/>ida_scope.cc<br/>plugin.cc"]
    end
    
    subgraph "Ghidra Components"
        GHIDRA["sleigh.cc<br/>sleigh_arch.cc<br/>xml_tree.cc<br/>libdecomp.cc"]
    end
    
    subgraph "Build Targets"
        OBJ32["obj32/*.o"]
        OBJ64["obj64/*.o"]
        BIN32["bin/blc.so/dylib"]
        BIN64["bin/blc64.so/dylib"]
    end
    
    CORE --> OBJ32
    CORE --> OBJ64
    IDA --> OBJ32
    IDA --> OBJ64
    GHIDRA --> OBJ32
    GHIDRA --> OBJ64
    
    OBJ32 --> BIN32
    OBJ64 --> BIN64
```

Sources: [Makefile:75-93](), [Makefile:95-96](), [Makefile:98-99]()

### Platform-Specific Configurations

Different platforms require specific compiler flags and library configurations:

| Platform | Compiler Flags | Plugin Extensions | Library Paths |
|----------|---------------|-------------------|---------------|
| Linux | `-D__LINUX__ -D__UNIX__` | `.so`, `64.so` | `-L$(IDA)` |
| macOS | `-D__MAC__ -D__UNIX__` | `.dylib`, `64.dylib` | `-L"$(IDA)"` |

The `Makefile` handles IDA version detection and sets appropriate plugin extensions. For IDA 6.x, it uses `.plx/.plx64` extensions, while IDA 7.x+ uses platform-native extensions [Makefile:25-31]().

### Build Commands

To build on Unix/Linux/macOS:

```bash
cd <IDA_SDK>/plugins/blc
make
```

The build system automatically detects 64-bit IDA availability using `HAVE_IDA64` detection [Makefile:20](), [Makefile:50]() and builds both 32-bit and 64-bit versions when possible.

Sources: [Makefile:17-57](), [Makefile:101-119](), [README.md:19-33]()

## Windows Build Process

### Visual Studio Project Configuration

The Windows build uses a Visual Studio project file with two main configurations targeting x64 platform exclusively [blc.vcxproj:3-11]():

- **Release**: Builds `blc.dll` for 32-bit IDA [blc.vcxproj:8-11]()
- **Release64**: Builds `blc64.dll` for 64-bit IDA [blc.vcxproj:4-7]()

### Preprocessor Definitions and Dependencies

Both configurations use specific preprocessor definitions and link against IDA libraries:

```mermaid
graph TD
    subgraph "Release Configuration"
        REL_DEF["NDEBUG;WIN32;_WINDOWS;<br/>_USRDLL;__NT__;__IDP__;<br/>MAXSTR=1024;__X64__"]
        REL_LIBS["ida.lib<br/>zlib.lib"]
        REL_OUT["blc.dll"]
    end
    
    subgraph "Release64 Configuration"
        REL64_DEF["NDEBUG;WIN32;_WINDOWS;<br/>_USRDLL;__NT__;__IDP__;<br/>MAXSTR=1024;__EA64__;__X64__"]
        REL64_LIBS["ida.lib<br/>zlib.lib"]
        REL64_OUT["blc64.dll"]
    end
    
    subgraph "Common Settings"
        INC_DIRS["..\..\include<br/>.\"]
        LIB_DIRS["..\..\lib\x64_win_vc_*"]
        TOOLSET["v142 (VS2019+)"]
    end
    
    REL_DEF --> REL_OUT
    REL_LIBS --> REL_OUT
    REL64_DEF --> REL64_OUT
    REL64_LIBS --> REL64_OUT
    
    INC_DIRS --> REL_OUT
    INC_DIRS --> REL64_OUT
    LIB_DIRS --> REL_OUT
    LIB_DIRS --> REL64_OUT
    TOOLSET --> REL_OUT
    TOOLSET --> REL64_OUT
```

The key difference between configurations is the `__EA64__` preprocessor definition for the 64-bit version [blc.vcxproj:118]() and different library directory paths [blc.vcxproj:93](), [blc.vcxproj:140]().

### Build Commands

To build on Windows:

1. Open `blc.sln` in Visual Studio 2017 or later
2. Select either `Release/x64` or `Release64/x64` configuration
3. Build the project

Both configurations output to the `bin` directory [blc.vcxproj:53](), [blc.vcxproj:56]().

Sources: [blc.vcxproj:58-151](), [README.md:56-73]()

## Dependencies and Linking

### IDA SDK Dependencies

The build process requires linking against IDA SDK libraries and headers. The library dependencies vary by platform and architecture:

| Platform | 32-bit Library | 64-bit Library | Header Path |
|----------|----------------|----------------|-------------|
| Linux/macOS | `-lida` | `-lida64` | `$(IDA_SDK)include/` |
| Windows | `ida.lib` | `ida.lib` | `..\..\include` |

### Additional Libraries

Both build systems link against `zlib` for compression support [blc.vcxproj:90](), [blc.vcxproj:137]().

### Compiler Settings

The build uses C++11 standard (`-std=c++11`) [Makefile:67]() and specific optimization flags for release builds. Windows builds use `MultiThreaded` runtime library [blc.vcxproj:73](), [blc.vcxproj:120]() and `StdCall` calling convention [blc.vcxproj:81](), [blc.vcxproj:128]().

Sources: [Makefile:33-34](), [Makefile:55-56](), [Makefile:136-137](), [blc.vcxproj:67-82](), [blc.vcxproj:114-129]()

## Installation and Deployment

### Automated Installation

The `Makefile` provides an `install` target that:

1. Copies built plugins to IDA's plugins directory [Makefile:122-123]()
2. Extracts Ghidra SLEIGH files from `blc_sleigh_files.tgz` [Makefile:124-125]()

### Manual Installation

For manual installation, copy the compiled binaries from the build output directory to your IDA installation's plugins directory. The exact location varies by platform as documented in [Installation](#2.1).

Sources: [Makefile:121-125](), [README.md:75-94]()

---

# Page: Binary Distribution

# Binary Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/linux/ida75/blc.so](bins/linux/ida75/blc.so)
- [bins/linux/ida75/blc64.so](bins/linux/ida75/blc64.so)
- [bins/linux/ida77/blc.so](bins/linux/ida77/blc.so)
- [bins/linux/ida77/blc64.so](bins/linux/ida77/blc64.so)
- [bins/mac/ida75/blc.dylib](bins/mac/ida75/blc.dylib)
- [bins/mac/ida75/blc64.dylib](bins/mac/ida75/blc64.dylib)
- [bins/win/ida75/blc.dll](bins/win/ida75/blc.dll)
- [bins/win/ida75/blc64.dll](bins/win/ida75/blc64.dll)

</details>



This document provides an overview of the pre-compiled binary distribution for the blc IDA Pro plugin. It covers the structure and organization of platform-specific binaries across different IDA Pro versions and architectures.

For detailed information about building from source code, see [Building from Source](#4.1). For platform-specific installation instructions, see [Windows Binaries](#4.2.1), [macOS Binaries](#4.2.2), and [Linux Binaries](#4.2.3).

## Distribution Structure

The blc plugin provides pre-compiled binaries organized by platform and IDA Pro version to ensure compatibility across different environments. The binary distribution follows a hierarchical structure that separates platform-specific builds.

```mermaid
graph TB
    subgraph "Binary Distribution"
        BINS["bins/"]
        
        subgraph "Windows Platform"
            WIN["bins/win/"]
            WIN70["ida70/"]
            WIN71["ida71/"]
            WIN72["ida72/"]
            WIN73["ida73/"]
            WIN75["ida75/"]
            WIN76["ida76/"]
            WIN82["ida82/"]
        end
        
        subgraph "macOS Platform"
            MAC["bins/mac/"]
            MAC70["ida70/"]
            MAC71["ida71/"]
            MAC72["ida72/"]
            MAC73["ida73/"]
            MAC74["ida74/"]
            MAC75["ida75/"]
        end
        
        subgraph "Linux Platform"
            LIN["bins/linux/"]
            LIN70["ida70/"]
            LIN71["ida71/"]
            LIN72["ida72/"]
            LIN73["ida73/"]
            LIN75["ida75/"]
            LIN77["ida77/"]
        end
    end
    
    BINS --> WIN
    BINS --> MAC
    BINS --> LIN
    
    WIN --> WIN70
    WIN --> WIN71
    WIN --> WIN72
    WIN --> WIN73
    WIN --> WIN75
    WIN --> WIN76
    WIN --> WIN82
    
    MAC --> MAC70
    MAC --> MAC71
    MAC --> MAC72
    MAC --> MAC73
    MAC --> MAC74
    MAC --> MAC75
    
    LIN --> LIN70
    LIN --> LIN71
    LIN --> LIN72
    LIN --> LIN73
    LIN --> LIN75
    LIN --> LIN77
```

Sources: [bins/win/ida75/blc64.dll:1-10](), [bins/linux/ida77/blc64.so:1-10](), [bins/mac/ida75/blc64.dylib:1-10]()

## Binary Architecture Support

Each platform directory contains both 32-bit and 64-bit plugin binaries to match the target IDA Pro installation architecture.

```mermaid
graph LR
    subgraph "Architecture Variants"
        IDA32["IDA Pro 32-bit"]
        IDA64["IDA Pro 64-bit"]
        
        subgraph "Windows Binaries"
            WDLL32["blc.dll"]
            WDLL64["blc64.dll"]
        end
        
        subgraph "Linux Binaries" 
            LSO32["blc.so"]
            LSO64["blc64.so"]
        end
        
        subgraph "macOS Binaries"
            MDYLIB32["blc.dylib"]
            MDYLIB64["blc64.dylib"]
        end
    end
    
    IDA32 --> WDLL32
    IDA32 --> LSO32
    IDA32 --> MDYLIB32
    
    IDA64 --> WDLL64
    IDA64 --> LSO64
    IDA64 --> MDYLIB64
```

Sources: [bins/win/ida75/blc.dll:1-10](), [bins/win/ida75/blc64.dll:1-10](), [bins/linux/ida77/blc.so:1-10](), [bins/linux/ida77/blc64.so:1-10](), [bins/mac/ida75/blc.dylib:1-10](), [bins/mac/ida75/blc64.dylib:1-10]()

## Platform Support Matrix

The binary distribution supports multiple IDA Pro versions across three major platforms:

| Platform | File Extension | IDA Versions | Architecture Support |
|----------|----------------|--------------|---------------------|
| Windows  | `.dll`         | 7.0, 7.1, 7.2, 7.3, 7.5, 7.6, 8.2 | 32-bit, 64-bit |
| macOS    | `.dylib`       | 7.0, 7.1, 7.2, 7.3, 7.4, 7.5 | 32-bit, 64-bit |
| Linux    | `.so`          | 7.0, 7.1, 7.2, 7.3, 7.5, 7.7 | 32-bit, 64-bit |

## Binary Compilation Flow

The distribution binaries are compiled from the same source code base but linked against different IDA SDK versions and platform-specific libraries.

```mermaid
flowchart TD
    subgraph "Source Code"
        SRC_PLUGIN["plugin.cc"]
        SRC_RUN["run.cc"] 
        SRC_AST["ast.cc"]
        BUILD_CONFIG["Makefile, blc.vcxproj"]
    end
    
    subgraph "Platform Compilation"
        WIN_COMPILE["Windows Compiler"]
        MAC_COMPILE["macOS Compiler"]
        LIN_COMPILE["Linux Compiler"]
    end
    
    subgraph "IDA SDK Dependencies"
        WIN_SDK["IDA SDK Windows"]
        MAC_SDK["IDA SDK macOS"]
        LIN_SDK["IDA SDK Linux"]
    end
    
    subgraph "Output Binaries"
        WIN_BINS["blc.dll, blc64.dll"]
        MAC_BINS["blc.dylib, blc64.dylib"]
        LIN_BINS["blc.so, blc64.so"]
    end
    
    SRC_PLUGIN --> WIN_COMPILE
    SRC_PLUGIN --> MAC_COMPILE
    SRC_PLUGIN --> LIN_COMPILE
    
    SRC_RUN --> WIN_COMPILE
    SRC_RUN --> MAC_COMPILE
    SRC_RUN --> LIN_COMPILE
    
    SRC_AST --> WIN_COMPILE
    SRC_AST --> MAC_COMPILE
    SRC_AST --> LIN_COMPILE
    
    BUILD_CONFIG --> WIN_COMPILE
    BUILD_CONFIG --> MAC_COMPILE
    BUILD_CONFIG --> LIN_COMPILE
    
    WIN_SDK --> WIN_COMPILE
    MAC_SDK --> MAC_COMPILE
    LIN_SDK --> LIN_COMPILE
    
    WIN_COMPILE --> WIN_BINS
    MAC_COMPILE --> MAC_BINS
    LIN_COMPILE --> LIN_BINS
```

Sources: [bins/win/ida75/blc64.dll:1-10](), [bins/linux/ida77/blc64.so:1-10](), [bins/mac/ida75/blc64.dylib:1-10]()

## Installation Considerations

The binary distribution is designed for direct installation into IDA Pro's plugins directory. Each binary contains:

- **Plugin Entry Points**: `blc_init`, `blc_hook`, and termination functions
- **Ghidra Integration**: Compiled support for Ghidra decompiler libraries  
- **Platform Libraries**: Statically linked dependencies where possible
- **IDA SDK Compatibility**: Version-specific API bindings

Users must select the appropriate binary matching both their operating system and IDA Pro version. The plugin requires additional setup of the `GHIDRA_DIR` environment variable and SLEIGH processor specification files.

Sources: [bins/win/ida75/blc64.dll:1-100](), [bins/linux/ida77/blc64.so:1-100](), [bins/mac/ida75/blc64.dylib:1-100]()

---

# Page: Windows Binaries

# Windows Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/win/ida70/blc.dll](bins/win/ida70/blc.dll)
- [bins/win/ida73/blc.dll](bins/win/ida73/blc.dll)
- [bins/win/ida73/blc64.dll](bins/win/ida73/blc64.dll)
- [bins/win/ida75/blc.dll](bins/win/ida75/blc.dll)
- [bins/win/ida75/blc64.dll](bins/win/ida75/blc64.dll)
- [bins/win/ida82/blc.dll](bins/win/ida82/blc.dll)
- [bins/win/ida82/blc64.dll](bins/win/ida82/blc64.dll)

</details>



This document covers the pre-compiled Windows DLL files for the IDA Pro plugin that integrates Ghidra's decompiler. These binaries provide the compiled plugin implementation for different versions of IDA Pro on Windows platforms.

For information about building these binaries from source, see [Building from Source](#4.1). For macOS and Linux binaries, see [macOS Binaries](#4.2.2) and [Linux Binaries](#4.2.3) respectively.

## Binary Distribution Structure

The Windows binaries are organized in a hierarchical directory structure under `bins/win/`, with separate subdirectories for each supported IDA Pro version:

```mermaid
graph TD
    ROOT["bins/win/"] --> IDA73["ida73/"]
    ROOT --> IDA75["ida75/"]
    ROOT --> IDA82["ida82/"]
    
    IDA73 --> BLC73_32["blc.dll"]
    
    IDA75 --> BLC75_32["blc.dll"]
    IDA75 --> BLC75_64["blc64.dll"]
    
    IDA82 --> BLC82_32["blc.dll"]
    IDA82 --> BLC82_64["blc64.dll"]
    
    BLC73_32 --> ARCH32_73["32-bit IDA 7.3"]
    BLC75_32 --> ARCH32_75["32-bit IDA 7.5"]
    BLC75_64 --> ARCH64_75["64-bit IDA 7.5"]
    BLC82_32 --> ARCH32_82["32-bit IDA 8.2"]
    BLC82_64 --> ARCH64_82["64-bit IDA 8.2"]
```

**Sources:** [bins/win/ida73/blc.dll](), [bins/win/ida75/blc.dll](), [bins/win/ida75/blc64.dll](), [bins/win/ida82/blc.dll](), [bins/win/ida82/blc64.dll]()

## Architecture and Version Support

The Windows distribution provides binaries for multiple IDA Pro versions with both 32-bit and 64-bit architecture support:

| IDA Version | 32-bit Support | 64-bit Support | Binary Files |
|-------------|----------------|----------------|--------------|
| IDA 7.3     | ✓              | ✗              | `blc.dll` |
| IDA 7.5     | ✓              | ✓              | `blc.dll`, `blc64.dll` |
| IDA 8.2     | ✓              | ✓              | `blc.dll`, `blc64.dll` |

### Binary Naming Convention

The plugin binaries follow a consistent naming pattern:
- `blc.dll` - 32-bit version of the plugin
- `blc64.dll` - 64-bit version of the plugin

**Sources:** [bins/win/ida75/blc.dll](), [bins/win/ida75/blc64.dll](), [bins/win/ida82/blc.dll](), [bins/win/ida82/blc64.dll]()

## Plugin Integration Architecture

The Windows binaries implement the IDA Pro plugin interface and integrate with the Ghidra decompilation engine:

```mermaid
graph TB
    subgraph "IDA Pro Process"
        IDA_CORE["IDA Pro Core"]
        PLUGIN_API["Plugin API"]
    end
    
    subgraph "blc.dll / blc64.dll"
        BLC_INIT["blc_init"]
        BLC_HOOK["blc_hook"]
        DECOMP_AT["decompile_at"]
        GHIDRA_INIT["ghidra_init"]
        DO_DECOMP["do_decompile"]
    end
    
    subgraph "Ghidra Engine"
        SLEIGH["SLEIGH Processor"]
        ACTION_SYS["Action System"]
        XML_PROC["XML Processing"]
    end
    
    IDA_CORE --> PLUGIN_API
    PLUGIN_API --> BLC_INIT
    BLC_INIT --> BLC_HOOK
    BLC_HOOK --> DECOMP_AT
    DECOMP_AT --> GHIDRA_INIT
    GHIDRA_INIT --> DO_DECOMP
    DO_DECOMP --> SLEIGH
    DO_DECOMP --> ACTION_SYS
    DO_DECOMP --> XML_PROC
```

**Sources:** [bins/win/ida75/blc.dll](), [bins/win/ida75/blc64.dll]()

## Binary Characteristics

### File Sizes and Compilation Details

The compiled binaries contain the complete plugin implementation including:
- IDA Pro plugin interface code
- Ghidra decompilation engine integration
- SLEIGH processor specifications
- XML processing capabilities
- Action system implementation

### DLL Dependencies

The Windows DLLs require:
- IDA Pro SDK libraries (linked during compilation)
- Ghidra decompilation libraries
- Standard Windows system libraries
- Visual C++ runtime components

**Sources:** [bins/win/ida75/blc.dll:1-10](), [bins/win/ida82/blc64.dll:1-10]()

## Installation and Deployment

### Target Installation Locations

The compiled DLLs are designed to be deployed to IDA Pro's plugin directory:
- Default: `%IDADIR%\plugins\`
- User plugins: `%APPDATA%\Hex-Rays\IDA Pro\plugins\`

### Runtime Requirements

For successful operation, the Windows binaries require:
1. Compatible IDA Pro installation
2. Ghidra installation with `GHIDRA_DIR` environment variable set
3. Compiled SLEIGH files (`.sla` specifications)
4. Appropriate architecture match (32-bit vs 64-bit)

### Version Compatibility Matrix

```mermaid
graph LR
    subgraph "Development Timeline"
        V73["IDA 7.3<br/>Legacy Support"]
        V75["IDA 7.5<br/>Full Support"]
        V82["IDA 8.2<br/>Latest Support"]
    end
    
    subgraph "Binary Availability"
        B73["32-bit only"]
        B75["32-bit + 64-bit"]
        B82["32-bit + 64-bit"]
    end
    
    V73 --> B73
    V75 --> B75
    V82 --> B82
```

**Sources:** [bins/win/ida73/](), [bins/win/ida75/](), [bins/win/ida82/]()

The Windows binary distribution provides comprehensive coverage for IDA Pro users on Windows platforms, supporting both legacy and current IDA Pro versions with appropriate architecture variants for each supported release.

---

# Page: macOS Binaries

# macOS Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/linux/ida75/blc.so](bins/linux/ida75/blc.so)
- [bins/linux/ida75/blc64.so](bins/linux/ida75/blc64.so)
- [bins/mac/ida70/blc.dylib](bins/mac/ida70/blc.dylib)
- [bins/mac/ida71/blc.dylib](bins/mac/ida71/blc.dylib)
- [bins/mac/ida75/blc.dylib](bins/mac/ida75/blc.dylib)
- [bins/mac/ida75/blc64.dylib](bins/mac/ida75/blc64.dylib)

</details>



This page documents the pre-compiled macOS dynamic library binaries for the blc plugin. These `.dylib` files provide ready-to-use plugin binaries for different versions of IDA Pro on macOS systems, eliminating the need to build from source code.

For information about building from source on macOS, see [Building from Source](#4.1). For Windows and Linux binaries, see [Windows Binaries](#4.2.1) and [Linux Binaries](#4.2.3).

## Distribution Structure

The macOS binaries are organized in a hierarchical directory structure under `bins/mac/`, with separate subdirectories for each supported IDA Pro version.

**Directory Structure**
```mermaid
graph TD
    A["bins/mac/"] --> B["ida70/"]
    A --> C["ida71/"]
    A --> D["ida75/"]
    
    B --> E["blc.dylib"]
    C --> F["blc.dylib"]
    D --> G["blc.dylib"]
    D --> H["blc64.dylib"]
    
    E --> I["32-bit IDA 7.0"]
    F --> J["32-bit IDA 7.1"]
    G --> K["32-bit IDA 7.5"]
    H --> L["64-bit IDA 7.5"]
```

Sources: [bins/mac/ida70/blc.dylib](), [bins/mac/ida71/blc.dylib](), [bins/mac/ida75/blc.dylib](), [bins/mac/ida75/blc64.dylib]()

## Supported IDA Pro Versions

The macOS binary distribution currently supports the following IDA Pro versions:

| IDA Version | 32-bit Binary | 64-bit Binary | File Path |
|-------------|---------------|---------------|-----------|
| IDA Pro 7.0 | ✓ | ✗ | `bins/mac/ida70/blc.dylib` |
| IDA Pro 7.1 | ✓ | ✗ | `bins/mac/ida71/blc.dylib` |
| IDA Pro 7.5 | ✓ | ✓ | `bins/mac/ida75/blc.dylib`, `bins/mac/ida75/blc64.dylib` |

**IDA Version Compatibility Matrix**
```mermaid
graph LR
    subgraph "IDA Pro Versions"
        V70["IDA 7.0"]
        V71["IDA 7.1"] 
        V75["IDA 7.5"]
    end
    
    subgraph "Architecture Support"
        A32["32-bit (blc.dylib)"]
        A64["64-bit (blc64.dylib)"]
    end
    
    V70 --> A32
    V71 --> A32
    V75 --> A32
    V75 --> A64
```

Sources: [bins/mac/ida70/blc.dylib](), [bins/mac/ida71/blc.dylib](), [bins/mac/ida75/blc.dylib](), [bins/mac/ida75/blc64.dylib]()

## Binary Architecture Details

The macOS binaries are Mach-O (Mach Object) dynamic libraries with specific architectural characteristics:

### 32-bit Binaries (`blc.dylib`)
- **Format**: Mach-O dynamic library
- **Architecture**: x86 (32-bit Intel)
- **File Extension**: `.dylib`
- **Target**: IDA Pro 32-bit installations

### 64-bit Binaries (`blc64.dylib`)
- **Format**: Mach-O dynamic library  
- **Architecture**: x86_64 (64-bit Intel)
- **File Extension**: `.dylib`
- **Target**: IDA Pro 64-bit installations

**Binary Loading Dependencies**
```mermaid
graph TD
    A["blc.dylib / blc64.dylib"] --> B["@executable_path/libida.dylib"]
    A --> C["/usr/lib/libc++.1.dylib"]
    A --> D["/usr/lib/libSystem.B.dylib"]
    
    B --> E["IDA Pro Core Library"]
    C --> F["C++ Standard Library"]
    D --> G["macOS System Library"]
```

Sources: [bins/mac/ida70/blc.dylib:7](), [bins/mac/ida71/blc.dylib:7](), [bins/mac/ida75/blc64.dylib:6]()

## Installation Process

The installation process involves copying the appropriate binary to IDA Pro's plugins directory and ensuring proper dependencies are available.

**Installation Flow**
```mermaid
flowchart TD
    A["Select IDA Version"] --> B{"Architecture?"}
    B -->|"32-bit"| C["Use blc.dylib"]
    B -->|"64-bit"| D["Use blc64.dylib"]
    
    C --> E["Copy to IDA plugins directory"]
    D --> E
    
    E --> F["Verify libida.dylib dependency"]
    F --> G["Set GHIDRA_DIR environment variable"]
    G --> H["Plugin ready for use"]
    
    subgraph "File Locations"
        I["bins/mac/idaXX/blc.dylib"]
        J["$IDA_INSTALL/plugins/"]
    end
    
    I --> E
    E --> J
```

### Installation Steps

1. **Identify IDA Pro version and architecture**
   - Check IDA Pro installation (32-bit or 64-bit)
   - Note the version number (7.0, 7.1, 7.5, etc.)

2. **Select appropriate binary**
   - For 32-bit IDA: Use `blc.dylib` from the corresponding version directory
   - For 64-bit IDA: Use `blc64.dylib` (available for IDA 7.5+)

3. **Copy to plugins directory**
   ```bash
   cp bins/mac/ida75/blc64.dylib $IDA_INSTALL/plugins/
   ```

4. **Configure environment**
   - Set `GHIDRA_DIR` environment variable to Ghidra installation path
   - Ensure compiled SLEIGH files are available

Sources: [bins/mac/ida70/blc.dylib](), [bins/mac/ida71/blc.dylib](), [bins/mac/ida75/blc.dylib](), [bins/mac/ida75/blc64.dylib]()

## Binary Validation

Each macOS binary contains standard Mach-O sections and linking information that can be verified:

### Key Mach-O Sections
- `__TEXT` segment: Executable code and read-only data
- `__DATA` segment: Initialized global variables
- `__LINKEDIT` segment: Linking and debugging information

### Dependency Verification
The binaries have specific load commands for required libraries:
- `@executable_path/libida.dylib` - IDA Pro core library (relative path)
- `/usr/lib/libc++.1.dylib` - C++ standard library
- `/usr/lib/libSystem.B.dylib` - macOS system library

**Runtime Dependency Resolution**
```mermaid
graph LR
    A["blc plugin startup"] --> B["Load @executable_path/libida.dylib"]
    B --> C["Resolve IDA Pro APIs"]
    C --> D["Initialize Ghidra interface"]
    D --> E["Plugin ready"]
    
    B --> F{"libida.dylib found?"}
    F -->|"No"| G["Plugin load failure"]
    F -->|"Yes"| C
```

Sources: [bins/mac/ida70/blc.dylib:7](), [bins/mac/ida75/blc64.dylib:6]()

---

# Page: Linux Binaries

# Linux Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/linux/ida70/blc.so](bins/linux/ida70/blc.so)
- [bins/linux/ida71/blc64.so](bins/linux/ida71/blc64.so)
- [bins/linux/ida77/blc.so](bins/linux/ida77/blc.so)
- [bins/linux/ida77/blc64.so](bins/linux/ida77/blc64.so)

</details>



This document covers the Linux shared object files distributed as part of the blc plugin's binary distribution system. These files enable the plugin to run on Linux versions of IDA Pro across different versions and architectures.

For information about Windows DLL files, see [Windows Binaries](#4.2.1). For macOS dylib files, see [macOS Binaries](#4.2.2). For building from source, see [Building from Source](#4.1).

## Binary Distribution Structure

The Linux binaries are organized in a hierarchical directory structure under `bins/linux/` with separate subdirectories for each supported IDA Pro version. Each version directory contains the compiled shared object files for that specific IDA release.

```mermaid
graph TD
    ROOT["bins/linux/"] --> IDA70["ida70/"]
    ROOT --> IDA71["ida71/"] 
    ROOT --> IDA72["ida72/"]
    ROOT --> IDA73["ida73/"]
    ROOT --> IDA75["ida75/"]
    ROOT --> IDA77["ida77/"]
    
    IDA70 --> BLC70["blc.so"]
    IDA70 --> BLC64_70["blc64.so"]
    
    IDA71 --> BLC71["blc.so"] 
    IDA71 --> BLC64_71["blc64.so"]
    
    IDA72 --> BLC72["blc.so"]
    IDA72 --> BLC64_72["blc64.so"]
    
    IDA73 --> BLC73["blc.so"]
    IDA73 --> BLC64_73["blc64.so"]
    
    IDA75 --> BLC75["blc.so"]
    IDA75 --> BLC64_75["blc64.so"]
    
    IDA77 --> BLC77["blc.so"]
    IDA77 --> BLC64_77["blc64.so"]
```

Sources: [bins/linux/ida70/blc.so:1-1](), [bins/linux/ida71/blc64.so:1-1]()

## Architecture Support

Linux binaries are provided in two architectures per IDA Pro version:

| File Name | Architecture | Target |
|-----------|-------------|---------|
| `blc.so` | 32-bit | IDA Pro (32-bit) |
| `blc64.so` | 64-bit | IDA Pro (64-bit) |

Both files are ELF shared objects as indicated by the ELF headers in the binary files. The 64-bit version uses the standard `blc64.so` naming convention to distinguish it from the 32-bit variant.

Sources: [bins/linux/ida70/blc.so:1-3](), [bins/linux/ida71/blc64.so:1-3]()

## Version Coverage

The Linux binary distribution supports the following IDA Pro versions:

- **IDA 7.0** - Early 7.x series support
- **IDA 7.1** - Enhanced 7.x compatibility  
- **IDA 7.2** - Mid-cycle 7.x release
- **IDA 7.3** - Advanced 7.x features
- **IDA 7.5** - Latest stable 7.x
- **IDA 7.7** - Extended 7.x support

This coverage spans the major IDA Pro 7.x release cycle, providing compatibility across different Linux installations and IDA Pro upgrades.

## Build System Integration

The Linux binaries are generated through the build system that compiles the core plugin sources for the Linux platform:

```mermaid
graph LR
    SOURCES["plugin.cc<br/>run.cc<br/>ast.cc"] --> MAKEFILE["Makefile"]
    MAKEFILE --> COMPILER["g++/clang++"]
    COMPILER --> LINKER["ld"]
    LINKER --> SO32["blc.so"]
    LINKER --> SO64["blc64.so"]
    
    IDASDK["IDA SDK"] --> LINKER
    GHIDRA["Ghidra Libraries"] --> LINKER
    
    SO32 --> DIST70["bins/linux/ida70/"]
    SO32 --> DIST71["bins/linux/ida71/"]
    SO32 --> DIST72["bins/linux/ida72/"]
    
    SO64 --> DIST70
    SO64 --> DIST71  
    SO64 --> DIST72
```

Sources: [bins/linux/ida70/blc.so:1-1](), [bins/linux/ida71/blc64.so:1-1]()

## Installation Process

Linux shared objects must be placed in IDA Pro's plugins directory for the specific installation. The installation location varies based on the IDA Pro installation path:

```mermaid
graph TD
    BINARY["blc.so / blc64.so"] --> IDADIR["IDA Pro Installation"]
    IDADIR --> PLUGINS["plugins/"]
    PLUGINS --> INSTALLED["Plugin Active"]
    
    ENV["GHIDRA_DIR"] --> SLEIGH["SLEIGH Files"]
    SLEIGH --> RUNTIME["Runtime Dependencies"]
    RUNTIME --> INSTALLED
```

The shared objects contain all necessary plugin functionality and link against IDA Pro's SDK libraries at runtime. The `GHIDRA_DIR` environment variable must also be configured to point to the Ghidra installation containing the required SLEIGH processor specifications.

Sources: [bins/linux/ida70/blc.so:1-1](), [bins/linux/ida71/blc64.so:1-1]()

## Binary Format Details

Each Linux shared object is an ELF (Executable and Linkable Format) file compiled for the Linux x86/x86_64 architecture. The binaries contain:

- **Plugin Entry Points** - Standard IDA Pro plugin interface functions
- **Ghidra Integration** - Decompilation engine interfaces  
- **Symbol Tables** - For runtime linking with IDA Pro
- **Dynamic Dependencies** - References to required system libraries

The ELF format enables dynamic loading by IDA Pro's plugin system and proper integration with the Linux dynamic linker.

Sources: [bins/linux/ida70/blc.so:1-5](), [bins/linux/ida71/blc64.so:1-5]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [address.hh](address.hh)
- [blc.vcxproj](blc.vcxproj)
- [blc.vcxproj.filters](blc.vcxproj.filters)
- [cast.cc](cast.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This document provides advanced technical details for understanding the internal workings of the blc decompiler plugin system. It covers low-level data structures, algorithms, and implementation details required for developers who need to understand or modify the plugin's core functionality.

For basic usage information, see [Getting Started](#2). For architectural overview, see [Core Architecture](#3). For development setup, see [Development](#4).

## Low-Level Data Structures

### Address Management System

The plugin implements a sophisticated address management system that handles multiple address spaces and provides unique identification for operations and memory locations.

#### Address and AddressSpace Classes

The fundamental `Address` class represents a location in an address space with an offset:

```mermaid
classDiagram
    class Address {
        +AddrSpace* base
        +uintb offset
        +Address(AddrSpace* id, uintb off)
        +bool isInvalid()
        +int4 getAddrSize()
        +bool isBigEndian()
        +AddrSpace* getSpace()
        +uintb getOffset()
    }
    
    class SeqNum {
        +Address pc
        +uintm uniq
        +uintm order
        +SeqNum(Address a, uintm b)
        +Address getAddr()
        +uintm getTime()
        +uintm getOrder()
    }
    
    class Range {
        +AddrSpace* spc
        +uintb first
        +uintb last
        +Range(AddrSpace* s, uintb f, uintb l)
        +bool contains(Address addr)
    }
    
    class RangeList {
        +set~Range~ tree
        +void insertRange(AddrSpace* spc, uintb first, uintb last)
        +void removeRange(AddrSpace* spc, uintb first, uintb last)
        +bool inRange(Address addr, int4 size)
    }
    
    Address --> AddrSpace
    SeqNum --> Address
    Range --> AddrSpace
    RangeList --> Range
```

The `SeqNum` class extends addressing to provide unique identification for PcodeOps within basic blocks, combining address, time, and order fields for precise operation sequencing.

Sources: [address.hh:46-169]()

#### Address Space Types and Constants

The system supports multiple address space types through specialized constants and utility functions:

```mermaid
graph TD
    ADDRESS_CONSTANTS["Address Constants"] --> SPACE_TYPES["Address Space Types"]
    SPACE_TYPES --> CONSTANT_SPACE["IPTR_CONSTANT<br/>Constant values"]
    SPACE_TYPES --> JOIN_SPACE["IPTR_JOIN<br/>Joined memory locations"]
    SPACE_TYPES --> REGULAR_SPACE["Regular spaces<br/>RAM, registers, etc."]
    
    ADDRESS_CONSTANTS --> UTILITY_FUNCS["Utility Functions"]
    UTILITY_FUNCS --> CALC_MASK["calc_mask(size)<br/>Byte masks"]
    UTILITY_FUNCS --> SIGN_EXTEND["sign_extend(val, bit)<br/>Sign extension"]
    UTILITY_FUNCS --> BYTE_SWAP["byte_swap(val, size)<br/>Endian conversion"]
```

Sources: [address.hh:455-578]()

## XML Processing and Marshaling

### Packed XML Format Parser

The plugin processes binary XML data from Ghidra using a custom packed format parser implemented in the `xml_tree.cc` module.

#### XML Element Structure

```mermaid
classDiagram
    class XmlElement {
        +uint32_t tag
        +vector~XmlAttribute*~ attributes
        +XmlList children
        +~XmlElement()
        +string getContent()
        +void addChild(XmlElement* el)
        +void addAttribute(XmlAttribute* attr)
    }
    
    class XmlAttribute {
        +uint32_t id
        +uint8_t type
        +uint64_t val
        +string content
        +XmlAttribute(uint32_t i, uint8_t t, uint64_t v)
        +XmlAttribute(uint32_t i, uint8_t t, string s)
        +string getContent()
    }
    
    XmlElement --> XmlAttribute
    XmlElement --> XmlElement : children
```

#### Packed Format Decoding

The XML parser implements Ghidra's `PackedFormat` protocol for efficient binary XML transmission:

```mermaid
flowchart TD
    PACKED_DATA["Packed Binary Data"] --> PARSE_HEADER["Parse Header Byte"]
    PARSE_HEADER --> CHECK_TAG["Check Tag Type"]
    
    CHECK_TAG --> ELEMENT_START["ELEMENT_START<br/>Create XmlElement"]
    CHECK_TAG --> ELEMENT_END["ELEMENT_END<br/>Close element"]
    CHECK_TAG --> ATTRIBUTE["ATTRIBUTE<br/>Parse attribute"]
    
    ELEMENT_START --> PARSE_ID["Parse Element ID"]
    PARSE_ID --> RECURSIVE_PARSE["Recursive Parse<br/>Children"]
    
    ATTRIBUTE --> ATTR_TYPE["Parse Attribute Type"]
    ATTR_TYPE --> BOOLEAN["TYPECODE_BOOLEAN"]
    ATTR_TYPE --> SIGNED_INT["TYPECODE_SIGNEDINT_*"]
    ATTR_TYPE --> UNSIGNED_INT["TYPECODE_UNSIGNEDINT"]
    ATTR_TYPE --> STRING["TYPECODE_STRING"]
    ATTR_TYPE --> ADDRESS_SPACE["TYPECODE_ADDRESSSPACE"]
```

The core parsing logic handles multiple data types with specific encoding schemes:

- **Boolean values**: Single bit encoding
- **Integers**: Variable-length with sign information  
- **Strings**: Length-prefixed UTF-8 data
- **Address spaces**: Special encoding for memory references

Sources: [xml_tree.cc:469-609]()

### Element and Attribute Mapping

The system maintains extensive mapping tables for XML elements and attributes, enabling efficient lookup and debugging:

```mermaid
graph LR
    ELEMENT_MAP["Element Map<br/>el_map"] --> ELEMENT_IDS["Element IDs<br/>11: addr<br/>115: ast<br/>116: function"]
    ATTRIBUTE_MAP["Attribute Map<br/>attr_map"] --> ATTR_IDS["Attribute IDs<br/>14: name<br/>19: size<br/>20: space"]
    
    ELEMENT_IDS --> XML_PARSING["XML Parsing Logic"]
    ATTR_IDS --> XML_PARSING
    XML_PARSING --> GHIDRA_DATA["Ghidra Data Structures"]
```

Sources: [xml_tree.cc:36-253]()

## Action System Architecture

### Action Hierarchy and Execution

The decompilation process is orchestrated through a sophisticated action system that applies transformations in a controlled manner.

#### Core Action Classes

```mermaid
classDiagram
    class Action {
        +uint4 flags
        +uint4 status
        +uint4 breakpoint
        +string name
        +string basegroup
        +int4 count_tests
        +int4 count_apply
        +Action(uint4 f, string nm, string g)
        +virtual int4 apply(Funcdata data)
        +int4 perform(Funcdata data)
        +void reset(Funcdata data)
    }
    
    class ActionGroup {
        +vector~Action*~ list
        +vector~Action*~::iterator state
        +void addAction(Action* ac)
        +int4 apply(Funcdata data)
        +Action* getSubAction(string specify)
    }
    
    class ActionPool {
        +vector~Rule*~ allrules
        +vector~Rule*~ perop[CPUI_MAX]
        +void addRule(Rule* rl)
        +int4 processOp(PcodeOp* op, Funcdata data)
        +int4 apply(Funcdata data)
    }
    
    class Rule {
        +uint4 flags
        +string name
        +uint4 breakpoint
        +int4 count_tests
        +int4 count_apply
        +virtual int4 applyOp(PcodeOp* op, Funcdata data)
        +virtual void getOpList(vector~uint4~ oplist)
    }
    
    Action <|-- ActionGroup
    Action <|-- ActionPool
    ActionPool --> Rule
    ActionGroup --> Action
```

#### Action State Management

Actions maintain execution state through a finite state machine:

```mermaid
stateDiagram-v2
    [*] --> status_start
    status_start --> status_breakstarthit : Start breakpoint hit
    status_start --> status_mid : Begin execution
    status_breakstarthit --> status_mid : Continue from breakpoint
    status_mid --> status_repeat : Successful application
    status_mid --> status_actionbreak : Action breakpoint hit
    status_repeat --> status_mid : Continue if repeat enabled
    status_repeat --> status_end : Complete if no repeat
    status_actionbreak --> status_repeat : Continue from action break
    status_end --> [*]
```

Sources: [action.cc:299-362](), [action.cc:505-527]()

### Rule Application System

The `ActionPool` class implements a rule-based transformation system where rules are applied to PcodeOps based on their opcodes:

```mermaid
flowchart TD
    FUNCDATA["Funcdata Function"] --> OP_ITERATOR["PcodeOp Iterator"]
    OP_ITERATOR --> GET_OPCODE["Get Operation Code"]
    GET_OPCODE --> RULE_LOOKUP["Lookup Rules for Opcode<br/>perop[opc]"]
    
    RULE_LOOKUP --> RULE_CHECK["Check Rule Enabled"]
    RULE_CHECK --> APPLY_RULE["Apply Rule to PcodeOp"]
    APPLY_RULE --> SUCCESS["Rule Applied?"]
    
    SUCCESS --> YES_APPLIED["Yes: Increment count<br/>Check breakpoints"]
    SUCCESS --> NO_APPLIED["No: Try next rule"]
    
    YES_APPLIED --> BREAKPOINT_CHECK["Breakpoint Hit?"]
    BREAKPOINT_CHECK --> RETURN_BREAK["Return -1<br/>(partial completion)"]
    BREAKPOINT_CHECK --> CONTINUE["Continue to next rule"]
    
    NO_APPLIED --> NEXT_RULE["Next Rule"]
    CONTINUE --> NEXT_RULE
    NEXT_RULE --> RULE_CHECK
    NEXT_RULE --> NEXT_OP["Next PcodeOp"]
```

Sources: [action.cc:822-888]()

## Type Casting System

### Casting Strategy Implementation

The plugin implements multiple casting strategies for different language semantics through the `CastStrategy` hierarchy.

#### C-Style Casting Strategy

```mermaid
classDiagram
    class CastStrategy {
        +TypeFactory* tlst
        +int4 promoteSize
        +setTypeFactory(TypeFactory* t)
        +bool markExplicitUnsigned(PcodeOp* op, int4 slot)
        +bool markExplicitLongSize(PcodeOp* op, int4 slot)
        +virtual Datatype* castStandard(Datatype* reqtype, Datatype* curtype, bool care_uint_int, bool care_ptr_uint)
    }
    
    class CastStrategyC {
        +int4 localExtensionType(Varnode* vn, PcodeOp* op)
        +int4 intPromotionType(Varnode* vn)
        +bool checkIntPromotionForCompare(PcodeOp* op, int4 slot)
        +bool isSubpieceCast(Datatype* outtype, Datatype* intype, uint4 offset)
        +bool isSextCast(Datatype* outtype, Datatype* intype)
        +bool isZextCast(Datatype* outtype, Datatype* intype)
    }
    
    class CastStrategyJava {
        +Datatype* castStandard(Datatype* reqtype, Datatype* curtype, bool care_uint_int, bool care_ptr_uint)
        +bool isZextCast(Datatype* outtype, Datatype* intype)
    }
    
    CastStrategy <|-- CastStrategyC
    CastStrategy <|-- CastStrategyJava
```

#### Integer Promotion Analysis

The C casting strategy implements sophisticated integer promotion analysis:

```mermaid
graph TD
    VARNODE["Input Varnode"] --> SIZE_CHECK["Size >= promoteSize?"]
    SIZE_CHECK --> NO_PROMOTION["NO_PROMOTION"]
    SIZE_CHECK --> ANALYZE_TYPE["Analyze Data Type"]
    
    ANALYZE_TYPE --> CONSTANT["Constant Value"]
    ANALYZE_TYPE --> EXPLICIT["Explicit Variable"]
    ANALYZE_TYPE --> WRITTEN["Written by Operation"]
    
    CONSTANT --> LOCAL_EXT["localExtensionType()"]
    EXPLICIT --> NO_PROMOTION
    WRITTEN --> OP_ANALYSIS["Operation Analysis"]
    
    OP_ANALYSIS --> INT_AND["CPUI_INT_AND<br/>Check operands"]
    OP_ANALYSIS --> INT_RIGHT["CPUI_INT_RIGHT<br/>Zero extension"]
    OP_ANALYSIS --> INT_SRIGHT["CPUI_INT_SRIGHT<br/>Sign extension"]
    OP_ANALYSIS --> ARITHMETIC["Arithmetic ops<br/>Extension depends on operands"]
    
    LOCAL_EXT --> UNSIGNED_EXT["UNSIGNED_EXTENSION"]
    LOCAL_EXT --> SIGNED_EXT["SIGNED_EXTENSION"]
    LOCAL_EXT --> EITHER_EXT["EITHER_EXTENSION"]
    LOCAL_EXT --> UNKNOWN_PROMOTION["UNKNOWN_PROMOTION"]
```

Sources: [cast.cc:174-243](), [cast.cc:137-172]()

## Build System Architecture

### Multi-Platform Compilation

The build system supports multiple platforms and IDA Pro versions through sophisticated platform detection and configuration.

#### Platform Detection Logic

```mermaid
flowchart TD
    MAKEFILE_START["Makefile Execution"] --> DETECT_PLATFORM["uname | cut -f 1 -d _"]
    DETECT_PLATFORM --> LINUX["Linux"]
    DETECT_PLATFORM --> DARWIN["Darwin (macOS)"]
    
    LINUX --> LINUX_CONFIG["Platform: Linux<br/>PLATFORM_CFLAGS: -D__LINUX__ -D__UNIX__<br/>PLATFORM_LDFLAGS: -shared -s"]
    DARWIN --> DARWIN_CONFIG["Platform: Darwin<br/>PLATFORM_CFLAGS: -D__MAC__ -D__UNIX__<br/>PLATFORM_LDFLAGS: -dynamiclib"]
    
    LINUX_CONFIG --> IDA_PATH_LINUX["IDA Path: /opt/ida-VERSION or /opt/idapro-VERSION"]
    DARWIN_CONFIG --> IDA_PATH_DARWIN["IDA Path: /Applications/IDA Pro VERSION"]
    
    IDA_PATH_LINUX --> EXTENSION_LINUX["Extensions: .so/.plx for 32-bit<br/>64.so/.plx64 for 64-bit"]
    IDA_PATH_DARWIN --> EXTENSION_DARWIN["Extensions: .dylib/.pmc for 32-bit<br/>64.dylib/.pmc64 for 64-bit"]
```

#### Version-Specific Configuration

The build system automatically detects IDA SDK versions and adjusts compilation parameters:

```mermaid
graph LR
    SDK_VERSION["SDK Version Detection<br/>SDKVER"] --> VERSION_6["IDA 6.x<br/>32-bit default"]
    SDK_VERSION --> VERSION_7_PLUS["IDA 7.x+<br/>64-bit default"]
    
    VERSION_6 --> FLAGS_V6["CFLAGS: -m32<br/>LDFLAGS: -m32"]
    VERSION_7_PLUS --> FLAGS_V7["CFLAGS: -D__X64__ -m64<br/>LDFLAGS: -m64"]
    
    FLAGS_V6 --> EXTENSIONS_V6[".plx/.plx64 extensions"]
    FLAGS_V7 --> EXTENSIONS_V7[".so/.dylib extensions"]
```

Sources: [Makefile:1-156]()

### Source File Organization

The build system compiles a comprehensive set of source files organized by functionality:

```mermaid
graph TD
    SOURCES["Source Files (93 files)"] --> CORE_FILES["Core Plugin Files"]
    SOURCES --> GHIDRA_FILES["Ghidra Integration"]
    SOURCES --> UTIL_FILES["Utility Components"]
    
    CORE_FILES --> PLUGIN_CC["plugin.cc<br/>IDA plugin interface"]
    CORE_FILES --> RUN_CC["run.cc<br/>Execution engine"]
    CORE_FILES --> AST_CC["ast.cc<br/>AST processing"]
    
    GHIDRA_FILES --> IDA_ARCH_CC["ida_arch.cc<br/>Architecture adaptation"]
    GHIDRA_FILES --> IDA_SCOPE_CC["ida_scope.cc<br/>Symbol management"]
    GHIDRA_FILES --> XML_TREE_CC["xml_tree.cc<br/>XML processing"]
    
    UTIL_FILES --> ACTION_CC["action.cc<br/>Action system"]
    UTIL_FILES --> CAST_CC["cast.cc<br/>Type casting"]
    UTIL_FILES --> ADDRESS_CC["address.cc<br/>Address management"]
```

Sources: [Makefile:75-93](), [blc.vcxproj:152-242]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [ast.cc](ast.cc)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [cast.cc](cast.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This page describes how the blc plugin integrates Ghidra's decompilation engine within IDA Pro. The integration allows IDA users to leverage Ghidra's powerful decompilation capabilities through a seamless plugin interface.

For information about the core plugin architecture and IDA integration, see [3.1](#3.1). For details about AST processing and code generation, see [3.3](#3.3).

## Integration Architecture

The Ghidra integration consists of several key components that bridge IDA Pro's analysis environment with Ghidra's decompilation engine:

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        Plugin["blc_plugmod_t<br/>Plugin Interface"]
        IDAFunc["func_t<br/>IDA Function Data"]
        IDAArch["Architecture<br/>Detection"]
    end
    
    subgraph "Ghidra Integration Layer"
        GhidraInit["ghidra_init()<br/>Library Initialization"]
        IdaArch["ida_arch<br/>Architecture Bridge"]
        DoDecomp["do_decompile()<br/>Decompilation Engine"]
    end
    
    subgraph "Ghidra Library"
        GhidraLib["libdecomp<br/>Decompilation Core"]
        Sleigh["SLEIGH<br/>Processor Specification"]
        Actions["Action System<br/>Analysis Pipeline"]
    end
    
    subgraph "Output Processing"
        XMLTree["XML Tree<br/>Parsed Output"]
        AST["Abstract Syntax Tree<br/>Code Representation"]
        CCode["Generated C Code<br/>Display Format"]
    end
    
    Plugin --> GhidraInit
    IDAFunc --> DoDecomp
    IDAArch --> IdaArch
    GhidraInit --> GhidraLib
    IdaArch --> Sleigh
    DoDecomp --> Actions
    GhidraLib --> XMLTree
    XMLTree --> AST
    AST --> CCode
```

Sources: [run.cc:189-244](), [plugin.cc:747-825](), [plugin.hh:40-70]()

## Ghidra Library Initialization

The integration begins with initializing the Ghidra decompilation library through the `ghidra_init()` function:

```mermaid
flowchart TD
    Start["ghidra_init()"] --> StartLib["ghidra::startDecompilerLibrary()"]
    StartLib --> GetSleigh["get_sleigh_id()<br/>Architecture Detection"]
    GetSleigh --> CreateArch["new ida_arch()<br/>Architecture Bridge"]
    CreateArch --> InitArch["arch->init()<br/>Initialize Components"]
    InitArch --> SetContext["Setup Context Variables<br/>Architecture-specific"]
    SetContext --> Success["Return Success"]
    
    GetSleigh --> Error1["Architecture Not Supported"]
    CreateArch --> Error2["Initialization Failed"]
    InitArch --> Error2
    Error1 --> Fail["Return Failure"]
    Error2 --> Fail
```

The initialization process involves several critical steps:

| Step | Function | Purpose |
|------|----------|---------|
| Library Startup | `ghidra::startDecompilerLibrary()` | Initialize Ghidra's core components |
| Architecture Detection | `get_sleigh_id()` | Determine processor specification |
| Bridge Creation | `new ida_arch()` | Create IDA-Ghidra architecture bridge |
| Context Setup | `arch->init()` | Initialize decompilation context |

Sources: [run.cc:189-244](), [plugin.cc:858-995]()

## Architecture Detection and SLEIGH Integration

The plugin automatically detects the target architecture and maps it to Ghidra's SLEIGH processor specifications:

```mermaid
graph LR
    subgraph "IDA Architecture Detection"
        ProcID["get_proc_id()<br/>IDA Processor ID"]
        ProcMap["proc_map<br/>ID to Name Mapping"]
        Bitness["inf_get_app_bitness()<br/>16/32/64-bit"]
        Endian["inf_is_be()<br/>Endianness"]
    end
    
    subgraph "SLEIGH ID Construction"
        BaseName["Base Architecture<br/>(x86, ARM, MIPS, etc.)"]
        Endianness["Endian Suffix<br/>:LE or :BE"]
        BitSize["Bit Width<br/>:16, :32, :64"]
        Variant["Architecture Variant<br/>:default, :v7, etc."]
    end
    
    subgraph "SLEIGH Specification"
        SleighFile[".sla Files<br/>Compiled Specifications"]
        ProcessorSpec["Processor Semantics<br/>Instruction Definitions"]
    end
    
    ProcID --> ProcMap
    ProcMap --> BaseName
    Bitness --> BitSize
    Endian --> Endianness
    BaseName --> SleighFile
    Endianness --> SleighFile
    BitSize --> SleighFile
    Variant --> SleighFile
    SleighFile --> ProcessorSpec
```

The architecture mapping process handles various processor families:

| IDA Processor | SLEIGH Base | Common Variants |
|---------------|-------------|-----------------|
| `PLFM_386` | `x86` | `:16:Real Mode`, `:32:default`, `:64:default` |
| `PLFM_ARM` | `ARM` / `AARCH64` | `:32:v7`, `:64:v8A` |
| `PLFM_MIPS` | `MIPS` | `:32:default`, `:64:default`, `:64:64-32addr` |
| `PLFM_PPC` | `PowerPC` | `:32:default`, `:64:default`, `:64:A2ALT-32addr` |

Sources: [plugin.cc:858-995](), [plugin.cc:757-802]()

## Decompilation Pipeline

The core decompilation process is orchestrated by the `do_decompile()` function:

```mermaid
flowchart TD
    Start["do_decompile(start_ea, end_ea)"] --> FindFunc["global->findFunction(addr)<br/>Locate Function in Scope"]
    FindFunc --> CheckName["Compare IDA vs Ghidra Name<br/>Handle Name Changes"]
    CheckName --> ClearAnalysis["arch->clearAnalysis(fd)<br/>Reset Previous Results"]
    ClearAnalysis --> ArchSetup["Architecture-specific Setup<br/>(MIPS, ARM, etc.)"]
    ArchSetup --> ResetActions["allacts.getCurrent()->reset(fd)<br/>Initialize Action Pipeline"]
    ResetActions --> PerformActions["allacts.getCurrent()->perform(fd)<br/>Execute Analysis Pipeline"]
    
    PerformActions --> CheckResult{"Analysis Result"}
    CheckResult -->|"res < 0"| PrintError["Print Analysis State<br/>Debug Information"]
    CheckResult -->|"res >= 0"| ProcessPcode["do_pcode(fd)<br/>Process P-code Operations"]
    
    ProcessPcode --> PrintC["arch->print->docFunction(fd)<br/>Generate C Code"]
    PrintC --> PrintMarkup["Generate Markup Version<br/>With XML Tags"]
    PrintMarkup --> ParseXML["build_from_packed()<br/>Parse XML Tree"]
    ParseXML --> BuildAST["func_from_tree()<br/>Build AST Structure"]
    BuildAST --> Return["Return Function AST"]
    
    PrintError --> Return
```

The decompilation pipeline executes Ghidra's action system, which consists of multiple analysis phases:

| Phase | Purpose | Key Actions |
|-------|---------|-------------|
| Normalization | P-code simplification | Dead code elimination, constant propagation |
| Data Flow | Variable analysis | Live variable analysis, use-def chains |
| Structure Recovery | Control flow analysis | Loop detection, conditional structure |
| Type Recovery | Data type inference | Variable typing, function signatures |
| Final Cleanup | Code optimization | Expression simplification, cleanup |

Sources: [run.cc:284-387](), [action.cc:1-50]()

## XML Processing and AST Generation

Ghidra outputs decompiled code in a packed XML format that must be parsed and converted to an AST:

```mermaid
graph TB
    subgraph "Ghidra Output"
        PackedXML["Packed XML Buffer<br/>Binary Format"]
        XMLElements["XML Elements<br/>Tags and Attributes"]
        ContentData["Content Data<br/>Text and Values"]
    end
    
    subgraph "XML Parsing"
        Parser["build_from_packed()<br/>XML Parser"]
        ElementTree["XmlElement Tree<br/>Hierarchical Structure"]
        Attributes["XmlAttribute<br/>Element Properties"]
    end
    
    subgraph "AST Construction"
        ASTBuilder["func_from_tree()<br/>AST Builder"]
        FunctionAST["Function<br/>Top-level AST Node"]
        Statements["Statement Nodes<br/>Control Flow"]
        Expressions["Expression Nodes<br/>Operations"]
    end
    
    subgraph "Code Generation"
        CodeGen["Function::print()<br/>Code Generator"]
        CCode["C-like Source Code<br/>Human Readable"]
        ColoredOutput["Syntax Highlighted<br/>IDA Display"]
    end
    
    PackedXML --> Parser
    XMLElements --> ElementTree
    ContentData --> Attributes
    ElementTree --> ASTBuilder
    Attributes --> ASTBuilder
    ASTBuilder --> FunctionAST
    FunctionAST --> Statements
    FunctionAST --> Expressions
    FunctionAST --> CodeGen
    CodeGen --> CCode
    CCode --> ColoredOutput
```

The XML parsing handles Ghidra's complex markup format:

| XML Element | AST Node Type | Purpose |
|-------------|---------------|---------|
| `<function>` | `Function` | Top-level function container |
| `<statement>` | `Statement` | Control flow statements |
| `<op>` | `Expression` | Operations and expressions |
| `<vardecl>` | `VarDecl` | Variable declarations |
| `<syntax>` | Markup | Syntax highlighting |

Sources: [xml_tree.cc:469-609](), [ast.cc:1027-1100]()

## Symbol and Variable Management

The integration maintains symbol mappings between IDA and Ghidra symbol tables:

```mermaid
graph LR
    subgraph "IDA Symbol Space"
        IDANames["IDA Function/Variable Names"]
        IDATypes["IDA Type Information"]
        StackVars["Stack Frame Variables"]
        GlobalSyms["Global Symbols"]
    end
    
    subgraph "Mapping Layer"
        LocalVarMap["LocalVar Mapping<br/>Ghidra ↔ IDA Names"]
        SymbolSync["Symbol Synchronization<br/>Name Changes"]
        TypeConversion["Type Mapping<br/>IDA ↔ Ghidra Types"]
    end
    
    subgraph "Ghidra Symbol Space"
        GhidraScope["Ghidra Symbol Scope"]
        GhidraVars["Ghidra Variable Names"]
        GhidraTypes["Ghidra Type System"]
    end
    
    IDANames --> LocalVarMap
    StackVars --> LocalVarMap
    GlobalSyms --> SymbolSync
    IDATypes --> TypeConversion
    
    LocalVarMap --> GhidraVars
    SymbolSync --> GhidraScope
    TypeConversion --> GhidraTypes
```

The symbol management handles several scenarios:

| Scenario | IDA Side | Ghidra Side | Synchronization |
|----------|----------|-------------|-----------------|
| Stack Variables | `member_t` in stack frame | `Stack_xxx` names | Offset-based mapping |
| Register Variables | Netnode storage | Ghidra register names | Name persistence |
| Global Symbols | IDA name database | Ghidra global scope | Address-based lookup |
| Function Names | `func_t` name | Ghidra function symbol | Automatic sync on change |

Sources: [plugin.cc:1021-1110](), [plugin.cc:292-311]()

## Cast and Action Systems

The integration leverages Ghidra's sophisticated type casting and analysis action systems:

```mermaid
graph TB
    subgraph "Cast Strategy System"
        CastStrategy["CastStrategy<br/>Type Coercion Rules"]
        CastStrategyC["CastStrategyC<br/>C Language Rules"]
        IntPromotion["Integer Promotion<br/>Type Conversion"]
        ExplicitCasts["Explicit Cast Detection<br/>Markup Generation"]
    end
    
    subgraph "Action System"
        ActionManager["Action Management<br/>Analysis Pipeline"]
        CoreActions["Core Actions<br/>Basic Analysis"]
        RuleActions["Rule Actions<br/>Transform Rules"]
        ActionBreakpoints["Breakpoint System<br/>Debug Support"]
    end
    
    subgraph "Analysis Flow"
        DataFlow["Data Flow Analysis<br/>Variable Usage"]
        ControlFlow["Control Flow Recovery<br/>Structure Detection"]
        TypeRecovery["Type Recovery<br/>Inference Engine"]
        Optimization["Code Optimization<br/>Final Cleanup"]
    end
    
    CastStrategy --> IntPromotion
    CastStrategyC --> ExplicitCasts
    ActionManager --> CoreActions
    ActionManager --> RuleActions
    CoreActions --> DataFlow
    RuleActions --> ControlFlow
    DataFlow --> TypeRecovery
    ControlFlow --> TypeRecovery
    TypeRecovery --> Optimization
```

Sources: [cast.cc:23-102](), [action.cc:23-285]()

## Error Handling and Debugging

The integration includes comprehensive error handling and debugging capabilities:

| Component | Error Handling | Debug Features |
|-----------|----------------|----------------|
| Library Initialization | Exception catching for `DecoderError`, `LowlevelError` | Error stream redirection |
| Architecture Setup | Validation of SLEIGH specifications | Processor detection logging |
| Decompilation Process | Analysis state reporting | P-code operation tracing |
| XML Parsing | Buffer bounds checking | Element tree dumping |
| AST Generation | Node validation | AST structure verification |

The system redirects Ghidra's error output through a custom stream for integration with IDA's message system.

Sources: [run.cc:152-157](), [run.cc:214-235](), [xml_tree.cc:446-463]()

---

# Page: Core Library Components

# Core Library Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [address.hh](address.hh)
- [ast.hh](ast.hh)
- [blc.vcxproj](blc.vcxproj)
- [blc.vcxproj.filters](blc.vcxproj.filters)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)

</details>



This document covers the foundational classes and systems that form the core infrastructure of the blc plugin. These components provide essential services for address management, abstract syntax tree processing, SLEIGH instruction translation, type management, and symbol handling that support the decompilation pipeline. For information about the high-level decompilation process, see [Decompilation Pipeline](#3.2). For details about Ghidra integration, see [Ghidra Integration](#5.1).

## Address Management System

The address management system provides the fundamental abstractions for representing memory locations, address spaces, and memory ranges throughout the decompilation process.

### Core Address Classes

The system is built around three primary classes that handle different aspects of memory addressing:

| Class | Purpose | File Location |
|-------|---------|---------------|
| `Address` | Represents a single memory location with space and offset | [address.hh:59-106]() |
| `Range` | Represents a contiguous range of bytes in an address space | [address.hh:173-210]() |
| `RangeList` | Manages disjoint sets of ranges across multiple address spaces | [address.hh:227-254]() |

```mermaid
graph TB
    subgraph "Address Management"
        Address["Address<br/>space + offset"]
        AddrSpace["AddrSpace<br/>defines memory space"]
        Range["Range<br/>first + last + space"]
        RangeList["RangeList<br/>set of disjoint ranges"]
    end
    
    Address --> AddrSpace
    Range --> AddrSpace
    RangeList --> Range
    Range --> Address
```

The `Address` class [address.hh:59-106]() combines an `AddrSpace` pointer with an offset to uniquely identify any memory location. It supports operations like address arithmetic, comparison, and encoding/decoding for serialization.

The `Range` class [address.hh:173-210]() represents contiguous memory regions and provides containment checking and overlap detection. The `RangeList` class [address.hh:227-254]() maintains collections of non-overlapping ranges and automatically merges adjacent ranges.

**Sources: address.hh, space.hh references in blc.vcxproj**

## Abstract Syntax Tree Processing

The AST processing system converts Ghidra's decompiled output into a structured tree representation that can be manipulated and rendered as C-like source code.

### AST Node Hierarchy

The AST system defines a comprehensive hierarchy of nodes representing different language constructs:

```mermaid
graph TB
    AstItem["AstItem<br/>base class with printing"]
    
    Statement["Statement<br/>executable constructs"]
    Expression["Expression<br/>value-producing constructs"] 
    Type["Type<br/>data type information"]
    Block["Block<br/>statement containers"]
    
    VarDecl["VarDecl<br/>variable declarations"]
    FuncCall["CallExpr<br/>function calls"]
    BinaryOp["BinaryExpr<br/>binary operations"]
    IfStmt["If<br/>conditional statements"]
    WhileStmt["While<br/>loop statements"]
    ReturnStmt["Return<br/>return statements"]
    
    AstItem --> Statement
    AstItem --> Expression
    AstItem --> Type
    AstItem --> Block
    
    Statement --> VarDecl
    Statement --> IfStmt
    Statement --> WhileStmt
    Statement --> ReturnStmt
    
    Expression --> FuncCall
    Expression --> BinaryOp
```

The base `AstItem` class [ast.hh:46-81]() provides common functionality for printing, positioning, and symbol renaming. Key derived classes include:

- `Statement` [ast.hh:83-86]() - Base for executable constructs
- `Expression` [ast.hh:102-105]() - Base for value-producing constructs  
- `Type` [ast.hh:88-100]() - Represents data types with pointer levels and array dimensions
- `Function` [ast.hh:458-469]() - Top-level function representation

**Sources: ast.hh, ast.cc referenced in blc.vcxproj**

## SLEIGH Translation System

The SLEIGH translation system handles processor-specific instruction semantics and provides the bridge between machine code and Ghidra's intermediate representation.

### SLEIGH Components

```mermaid
graph TB
    subgraph "SLEIGH Translation"
        SleighArch["sleigh_arch<br/>architecture interface"]
        Sleigh["Sleigh<br/>instruction translator"]
        SleighBase["SleighBase<br/>base translation"]
        
        Context["ContextDatabase<br/>processor context"]
        Translate["Translate<br/>translation interface"]
        
        PatternExpr["slghpatexpress<br/>pattern expressions"]
        PatternMatch["slghpattern<br/>pattern matching"]
        Symbol["slghsymbol<br/>symbol management"]
    end
    
    SleighArch --> Sleigh
    Sleigh --> SleighBase
    SleighBase --> Translate
    
    Sleigh --> Context
    Sleigh --> PatternExpr
    Sleigh --> PatternMatch
    Sleigh --> Symbol
```

The SLEIGH system consists of several key components:

- `sleigh_arch` [sleigh_arch.cc]() - Architecture-specific SLEIGH interface
- `Sleigh` [sleigh.cc]() - Main instruction translation engine
- `SleighBase` [sleighbase.cc]() - Base SLEIGH functionality
- Pattern matching components [slghpattern.cc](), [slghpatexpress.cc]()
- Symbol management [slghsymbol.cc]()

**Sources: sleigh.cc, sleighbase.cc, sleigh_arch.cc, slghpattern.cc, slghpatexpress.cc, slghsymbol.cc from blc.vcxproj**

## Type System

The type system manages data type information throughout the decompilation process, including primitive types, pointers, arrays, and structures.

### Type Management Classes

| Component | Purpose | Files |
|-----------|---------|-------|
| Type management | Core type system and operations | [type.cc](), [type.hh]() |
| Type operations | Type-specific operations and behaviors | [typeop.cc](), [typeop.hh]() |
| Variable management | Variable representation and mapping | [variable.cc](), [varnode.cc]() |
| Cast operations | Type casting and conversion | [cast.cc]() |

```mermaid
graph TB
    subgraph "Type System"
        TypeManager["Type Manager<br/>central type registry"]
        BaseTypes["Base Types<br/>primitives, pointers"]
        TypeOp["TypeOp<br/>type operations"]
        
        Variable["Variable<br/>typed memory locations"]
        VarNode["VarNode<br/>SSA variables"]
        Cast["Cast<br/>type conversions"]
    end
    
    TypeManager --> BaseTypes
    TypeManager --> TypeOp
    Variable --> BaseTypes
    VarNode --> Variable
    Cast --> TypeManager
```

**Sources: type.cc, type.hh, typeop.cc, typeop.hh, variable.cc, varnode.cc, cast.cc from blc.vcxproj**

## Memory and Load Image System

The memory system provides abstractions for reading from and managing the target program's memory image during analysis.

### Memory Management Components

The system includes several key classes for memory management:

- `LoadImage` [loadimage.cc]() - Abstract interface for memory access
- `ida_load_image` [ida_load_image.cc]() - IDA Pro-specific memory implementation  
- `MemoryState` [memstate.cc]() - Tracks memory state during emulation
- `Address` space management for different memory regions

```mermaid
graph TB
    subgraph "Memory System"
        LoadImage["LoadImage<br/>memory access interface"]
        IdaLoadImage["ida_load_image<br/>IDA implementation"]
        MemState["MemoryState<br/>emulation state"]
        AddrSpaceManager["AddrSpaceManager<br/>space management"]
    end
    
    LoadImage --> IdaLoadImage
    MemState --> LoadImage
    AddrSpaceManager --> LoadImage
```

**Sources: loadimage.cc, ida_load_image.cc, memstate.cc from blc.vcxproj**

## P-code Operation System

The P-code operation system handles Ghidra's intermediate representation operations that form the basis of the decompilation process.

### P-code Components

| Component | Purpose | Files |
|-----------|---------|-------|
| Operations | P-code operation definitions | [op.cc](), [opcodes.cc]() |
| Behaviors | Operation-specific behaviors | [opbehavior.cc]() |
| Raw P-code | Low-level P-code handling | [pcoderaw.cc]() |
| P-code injection | Dynamic P-code generation | [pcodeinject.cc]() |

```mermaid
graph TB
    subgraph "P-code System"
        PcodeOp["PcodeOp<br/>individual operations"]
        OpBehavior["OpBehavior<br/>operation semantics"]
        OpCode["OpCode<br/>operation definitions"]
        
        PcodeRaw["PcodeRaw<br/>raw P-code data"]
        PcodeInject["PcodeInject<br/>dynamic injection"]
    end
    
    PcodeOp --> OpBehavior
    PcodeOp --> OpCode
    PcodeRaw --> PcodeOp
    PcodeInject --> PcodeOp
```

**Sources: op.cc, opcodes.cc, opbehavior.cc, pcoderaw.cc, pcodeinject.cc from blc.vcxproj**

## Symbol and Scope Management

The symbol management system bridges IDA Pro's symbol database with Ghidra's symbol representation, enabling seamless symbol resolution during decompilation.

### IDA Scope Integration

The `ida_scope` class [ida_scope.cc:37-283]() extends Ghidra's `ScopeInternal` to provide IDA Pro-specific symbol resolution:

```mermaid
graph TB
    subgraph "Symbol Management"
        IdaScope["ida_scope<br/>IDA symbol integration"]
        ScopeInternal["ScopeInternal<br/>Ghidra base scope"]
        SymbolTable["Symbol Table<br/>symbol registry"]
        
        FunctionSymbol["FunctionSymbol<br/>function definitions"]
        LabSymbol["LabSymbol<br/>code labels"]
        Symbol["Symbol<br/>general symbols"]
    end
    
    IdaScope --> ScopeInternal
    IdaScope --> SymbolTable
    SymbolTable --> FunctionSymbol
    SymbolTable --> LabSymbol
    SymbolTable --> Symbol
```

Key methods in `ida_scope` include:

- `ida_query()` [ida_scope.cc:43-122]() - Queries IDA Pro for symbol information
- `findAddr()` [ida_scope.cc:124-145]() - Finds symbols at specific addresses
- `findFunction()` [ida_scope.cc:192-203]() - Locates function symbols
- `buildVariableName()` [ida_scope.cc:257-272]() - Generates variable names

**Sources: ida_scope.cc**

## XML Processing System

The XML processing system handles communication between the plugin and Ghidra's decompiler through XML-based data exchange.

### XML Components

The system includes XML parsing and tree manipulation:

- `xml_tree` [xml_tree.cc]() - XML tree processing and manipulation
- Grammar parsing [xml.tab.cc]() - XML parsing grammar
- Element processing for structured data exchange

```mermaid
graph TB
    subgraph "XML System"
        XmlTree["xml_tree<br/>XML processing"]
        XmlParser["xml parser<br/>grammar-based parsing"]
        XmlElement["XmlElement<br/>tree nodes"]
        Encoder["Encoder<br/>XML output"]
        Decoder["Decoder<br/>XML input"]
    end
    
    XmlTree --> XmlElement
    XmlParser --> XmlTree
    XmlElement --> Encoder
    XmlElement --> Decoder
```

**Sources: xml_tree.cc, xml.tab.cc from blc.vcxproj**

## Component Integration

The core library components work together to support the decompilation pipeline:

```mermaid
graph TB
    subgraph "Integration Flow"
        SLEIGH["SLEIGH Translation<br/>machine code to P-code"]
        PCode["P-code Operations<br/>intermediate representation"]
        Memory["Memory System<br/>program image access"]
        Symbols["Symbol Management<br/>IDA/Ghidra bridge"]
        Types["Type System<br/>data type management"]
        AST["AST Processing<br/>C code generation"]
        XML["XML Processing<br/>data exchange"]
    end
    
    SLEIGH --> PCode
    Memory --> SLEIGH
    Symbols --> PCode
    Types --> PCode
    PCode --> AST
    XML --> SLEIGH
    XML --> Symbols
    AST --> XML
```

These components form the foundation that enables the plugin to translate machine code through Ghidra's decompiler and present the results as navigable C source code within IDA Pro.

**Sources: All component files referenced in blc.vcxproj build configuration**

---

# Page: Symbol and Scope Management

# Symbol and Scope Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ast.cc](ast.cc)
- [ast.hh](ast.hh)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)

</details>



This document covers how the blc plugin manages symbols and scopes between IDA Pro and Ghidra's decompiler. The system provides a bridge that synchronizes symbol information, handles variable naming, and maintains scope hierarchies across both environments.

For information about the core decompilation pipeline, see [Decompilation Pipeline](#3.2). For AST processing details, see [AST Processing](#3.3).

## Overview

The symbol and scope management system serves as a critical translation layer between IDA Pro's symbol database and Ghidra's internal symbol representation. It handles the bidirectional synchronization of function names, local variables, global symbols, and maintains consistent naming across both tools.

The system is built around the `ida_scope` class which implements Ghidra's `ScopeInternal` interface, allowing Ghidra's decompiler to query IDA's symbol database seamlessly. Additionally, it manages local variable mappings and provides symbol renaming capabilities that keep both environments synchronized.

## Core Components

### Symbol Management Classes

The system uses several key data structures to manage symbol information:

```mermaid
classDiagram
    class ida_scope {
        +ida_arch* ida
        +ida_query(Address) Symbol*
        +findAddr(Address, Address) SymbolEntry*
        +findContainer(Address, int4, Address) SymbolEntry*
        +buildVariableName(Address, Address, Datatype*, int4&, uint4) string
    }
    
    class LocalVar {
        +string ghidra_name
        +string current_name
        +ea_t offset
    }
    
    class Decompiled {
        +Function* ast
        +func_t* ida_func
        +strvec_t* sv
        +map~string,LocalVar*~ locals
    }
    
    class ScopeInternal {
        <<interface>>
    }
    
    ida_scope --|> ScopeInternal
    Decompiled --> LocalVar : contains
    ida_scope --> LocalVar : manages
```

Sources: [ida_scope.cc:36-37](), [plugin.cc:92-99](), [plugin.cc:101-112]()

### Symbol Query Flow

The symbol resolution process follows a specific flow when Ghidra requests symbol information:

```mermaid
flowchart TD
    GhidraQuery["Ghidra Symbol Query"] --> ida_scope_findAddr["ida_scope::findAddr()"]
    ida_scope_findAddr --> ScopeInternal_findAddr["ScopeInternal::findAddr()"]
    ScopeInternal_findAddr --> Found{Found in Cache?}
    
    Found -->|Yes| ReturnSymbol["Return Symbol"]
    Found -->|No| ida_query["ida_scope::ida_query()"]
    
    ida_query --> CheckSpace{Address Space?}
    CheckSpace -->|"Code Space"| CodeSpaceQuery["Query Code Symbols"]
    CheckSpace -->|"Register Space"| RegisterQuery["Query Register Symbols"]
    CheckSpace -->|"Other"| OtherQuery["Query Other Symbols"]
    
    CodeSpaceQuery --> FunctionCheck{is_function_start?}
    FunctionCheck -->|Yes| CreateFunctionSymbol["Create FunctionSymbol"]
    FunctionCheck -->|No| LabelCheck{is_code_label?}
    
    LabelCheck -->|Yes| CreateLabelSymbol["Create LabSymbol"]
    LabelCheck -->|No| NamedCheck{is_named_addr?}
    
    NamedCheck -->|Yes| CreateDataSymbol["Create Data Symbol"]
    NamedCheck -->|No| ReturnNull["Return NULL"]
    
    CreateFunctionSymbol --> AddToScope["addSymbolInternal()"]
    CreateLabelSymbol --> AddToScope
    CreateDataSymbol --> AddToScope
    AddToScope --> ReturnSymbol
```

Sources: [ida_scope.cc:124-145](), [ida_scope.cc:43-122]()

## Local Variable Management

### Variable Mapping System

The plugin maintains a mapping between Ghidra's internal variable names and IDA's variable names through the `LocalVar` structure:

```mermaid
flowchart LR
    GhidraVarDecl["Ghidra VarDecl"] --> map_var_from_decl["map_var_from_decl()"]
    map_var_from_decl --> ParseStackVar{Stack Variable?}
    
    ParseStackVar -->|Yes| StackVarPath["Extract Stack Offset"]
    ParseStackVar -->|No| RegVarPath["Register Variable"]
    
    StackVarPath --> get_member["get_member(frame, offset)"]
    get_member --> MemberExists{Member Exists?}
    
    MemberExists -->|Yes| UseIdaName["Use IDA Member Name"]
    MemberExists -->|No| CreateMember["add_struc_member()"]
    
    CreateMember --> GenerateName["Generate var_XX name"]
    RegVarPath --> UseGhidraName["Use Ghidra Name"]
    
    UseIdaName --> CreateLocalVar["Create LocalVar mapping"]
    GenerateName --> CreateLocalVar
    UseGhidraName --> CreateLocalVar
    
    CreateLocalVar --> ASTRename["ast->rename()"]
```

Sources: [plugin.cc:1022-1080]()

### Variable Name Synchronization

When variable names change in IDA, the system propagates these changes to the decompiled view:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Hook as "blc_hook()"
    participant Update as "update_local_name()"
    participant AST as "AST"
    participant View as "Decompiler View"
    
    IDA->>Hook: struc_member_renamed event
    Hook->>Update: Call with func, offset, newname
    Update->>Update: Find matching LocalVar by offset
    Update->>AST: ast->rename(oldname, newname)
    Update->>View: refresh_view()
    View->>View: Display updated code
```

Sources: [plugin.cc:698-743](), [plugin.cc:292-311]()

## Symbol Types and Handling

### Function Symbols

Function symbols are handled specially as they represent entry points for decompilation:

```mermaid
flowchart TD
    QueryAddr["Query Address"] --> is_function_start{is_function_start(ea)?}
    is_function_start -->|Yes| get_func_name["get_func_name(symname, ea)"]
    get_func_name --> CreateFuncSymbol["new FunctionSymbol(scope, symname, size)"]
    CreateFuncSymbol --> AddSymbol["addSymbolInternal(sym)"]
    
    is_function_start -->|No| is_code_label{is_code_label(ea, symname)?}
    is_code_label -->|Yes| CreateLabSymbol["new LabSymbol(scope, symname)"]
    CreateLabSymbol --> AddSymbol
    
    is_code_label -->|No| is_named_addr{is_named_addr(ea, symname)?}
    is_named_addr -->|Yes| CheckPointer{is_pointer_var?}
    CheckPointer -->|Yes| CreatePointerSymbol["Create Pointer Symbol"]
    CheckPointer -->|No| CreateDataSymbol["Create Data Symbol"]
    
    CreatePointerSymbol --> AddSymbol
    CreateDataSymbol --> AddSymbol
```

Sources: [ida_scope.cc:64-112]()

### Global vs Local Symbol Resolution

The system distinguishes between global and local symbols for proper scoping:

| Symbol Type | Scope | Handling | Storage |
|-------------|--------|----------|---------|
| Function Names | Global | `FunctionSymbol` | IDA function database |
| Global Variables | Global | `Symbol` with data type | IDA name database |
| Local Stack Variables | Function | `LocalVar` mapping | IDA stack frame |
| Local Register Variables | Function | `LocalVar` mapping | Netnode storage |
| Code Labels | Function | `LabSymbol` | IDA label database |

Sources: [plugin.cc:414-461](), [ida_scope.cc:76-103]()

## Symbol Renaming System

### Interactive Renaming

The plugin provides interactive symbol renaming through keyboard shortcuts in the decompiler view:

```mermaid
flowchart TD
    UserInput["User presses 'N' key"] --> get_current_word["get_current_word()"]
    get_current_word --> IsReserved{is_reserved(word)?}
    IsReserved -->|Yes| AbortRename["Abort - Reserved Word"]
    IsReserved -->|No| FindLocalVar{locals.find(word)}
    
    FindLocalVar -->|Found| LocalVarRename["Local Variable Rename"]
    FindLocalVar -->|Not Found| GlobalRename["Global Symbol Rename"]
    
    LocalVarRename --> IsStackVar{offset != BADADDR?}
    IsStackVar -->|Yes| set_member_name["set_member_name()"]
    IsStackVar -->|No| NetNodeUpdate["Update netnode"]
    
    set_member_name --> UpdateAST["ast->rename()"]
    NetNodeUpdate --> UpdateAST
    GlobalRename --> do_ida_rename["do_ida_rename()"]
    do_ida_rename --> UpdateAST
    
    UpdateAST --> refresh_view["refresh_view()"]
```

Sources: [plugin.cc:404-467]()

### Rename Validation

The renaming system includes validation to prevent conflicts:

```mermaid
flowchart TD
    NewName["New Name Input"] --> ValidateReserved{is_reserved(newname)?}
    ValidateReserved -->|Yes| RejectRename["Reject - Reserved Word"]
    ValidateReserved -->|No| CheckExisting{locals.find(newname)?}
    
    CheckExisting -->|Found| RejectRename
    CheckExisting -->|Not Found| CheckGlobal{get_name_ea(newname)?}
    
    CheckGlobal -->|Found| RejectRename
    CheckGlobal -->|Not Found| AcceptRename["Accept Rename"]
    
    AcceptRename --> UpdateStructures["Update Data Structures"]
    UpdateStructures --> PropagateChanges["Propagate to Views"]
```

Sources: [plugin.cc:420-425]()

## Integration with IDA's Event System

The plugin hooks into IDA's notification system to maintain synchronization:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "blc_plugmod_t"
    participant Hook as "blc_hook()"
    participant Scope as "ida_scope"
    
    IDA->>Hook: idb_event::renamed
    Hook->>Hook: Check processing_name_change flag
    Hook->>Plugin: Handle global rename
    
    IDA->>Hook: idb_event::struc_member_renamed  
    Hook->>Hook: func_from_frame()
    Hook->>Plugin: update_local_name()
    Plugin->>Scope: Update symbol mappings
    
    Note over IDA,Scope: Prevents infinite loops during<br/>plugin-initiated renames
```

Sources: [plugin.cc:698-743]()

## Scope Hierarchy Implementation

The `ida_scope` class implements Ghidra's scope interface to provide transparent access to IDA's symbol database:

```mermaid
classDiagram
    class ScopeInternal {
        <<Ghidra Interface>>
        +findAddr(Address, Address) SymbolEntry*
        +findContainer(Address, int4, Address) SymbolEntry*
        +addSymbol(string, Datatype*, Address, Address) SymbolEntry*
        +buildVariableName(Address, Address, Datatype*, int4&, uint4) string
    }
    
    class ida_scope {
        -ida_arch* ida
        +ida_query(Address) Symbol*
        +findAddr(Address, Address) SymbolEntry*
        +findContainer(Address, int4, Address) SymbolEntry*
        +findExternalRef(Address) ExternRefSymbol*
        +findFunction(Address) Funcdata*
        +findCodeLabel(Address) LabSymbol*
        +buildVariableName(Address, Address, Datatype*, int4&, uint4) string
    }
    
    ida_scope --|> ScopeInternal : implements
    
    note for ida_scope "Bridges Ghidra's scope system\nwith IDA's symbol database"
```

Sources: [ida_scope.cc:36-37](), [ida_scope.hh:1-47]()