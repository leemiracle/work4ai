# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to PLASMA, an interactive disassembler that converts machine code into human-readable pseudo-C code with colored syntax highlighting. It covers the system's core purpose, architecture support, user interface modes, and main processing capabilities.

For detailed installation instructions, see [Installation](#2.1). For comprehensive usage information, see [User Guide](#3). For in-depth technical architecture details, see [Core Architecture](#4).

## System Purpose

PLASMA is an interactive reverse engineering tool designed to analyze binary executables and convert machine code into more readable pseudo-C representations. The system provides multiple interaction modes including a console interface, visual mode, and Python scripting API for automated analysis tasks.

The core functionality centers around disassembly, control flow analysis, function detection, and pseudo-code generation. PLASMA supports multiple processor architectures and binary formats, making it suitable for analyzing executables from different platforms and environments.

**Sources:** [README.md:1-81]()

## Architecture and Format Support

PLASMA provides comprehensive support for multiple processor architectures and binary file formats through a modular design:

| Component | Supported Options |
|-----------|------------------|
| **Architectures** | x86 (32-bit), x86_64 (64-bit), ARM (32-bit), AArch64 (64-bit), MIPS (32-bit), MIPS64 (64-bit) |
| **File Formats** | ELF (Linux/Unix), PE (Windows), RAW (firmware/embedded) |
| **Disassembly Engine** | Capstone multi-architecture disassembler |

```mermaid
graph TB
    subgraph "FileFormats" ["File Format Support"]
        ELF["ELF Loader"]
        PE["PE Loader"] 
        RAW["RAW Loader"]
    end
    
    subgraph "ArchSupport" ["Architecture Modules"]
        X86["x86 Module<br/>(C + Python)"]
        ARM["ARM Module<br/>(C + Python)"]
        MIPS["MIPS Module<br/>(C + Python)"]
    end
    
    subgraph "CoreEngine" ["Core Processing"]
        CAPSTONE["Capstone<br/>Disassembler"] 
        ANALYZER["Background<br/>Analyzer"]
        DATABASE["Symbol/Function<br/>Database"]
    end
    
    ELF --> CAPSTONE
    PE --> CAPSTONE  
    RAW --> CAPSTONE
    
    CAPSTONE --> X86
    CAPSTONE --> ARM
    CAPSTONE --> MIPS
    
    X86 --> ANALYZER
    ARM --> ANALYZER
    MIPS --> ANALYZER
    
    ANALYZER --> DATABASE
```

**Sources:** [README.md:12-14]()

## User Interface Modes

PLASMA provides three primary interaction modes, each designed for different use cases:

```mermaid
graph TD
    PLASMA["plasma executable"] --> CONSOLE["Interactive Console"]
    PLASMA --> VISUAL["Visual Mode"]
    PLASMA --> SCRIPT["Python Scripting"]
    
    CONSOLE --> COMMANDS["Console Commands<br/>(v, dump, x, py)"]
    VISUAL --> WIDGETS["Disasmbox Widgets<br/>Split Windows"]
    SCRIPT --> API["Python API<br/>(set_function, add_symbol)"]
    
    COMMANDS --> PSEUDOC["Pseudo-C Output"]
    WIDGETS --> NAVIGATION["Code Navigation<br/>Inline Editing"]
    API --> ANALYSIS["Automated Analysis"]
    
    VISUAL --> CONSOLE
    CONSOLE --> VISUAL
```

### Console Mode
The interactive console serves as the primary command interface, supporting:
- Function analysis commands (`v main`)
- Assembly and decompilation output (`dump`, `x`)
- Python script execution (`py !script.py`)
- Mode switching to visual interface

### Visual Mode  
A curses-based interface providing:
- Split-window code display
- Interactive navigation with tab completion
- Inline comment editing
- Control flow graph manipulation

### Python API
Scripting interface enabling:
- Automated analysis workflows
- Custom analysis scripts
- Symbol and function manipulation
- Integration with external tools

**Sources:** [README.md:54-81]()

## Core Processing Pipeline

PLASMA processes binary files through a structured analysis pipeline that transforms raw machine code into structured pseudo-C output:

```mermaid
graph LR
    subgraph "Input" ["Binary Input"]
        BINARY["Binary File<br/>(ELF/PE/RAW)"]
    end
    
    subgraph "Loading" ["File Loading"]
        PARSER["Format Parser"]
        SYMBOLS["Symbol Loader"]
    end
    
    subgraph "Analysis" ["Code Analysis"]  
        DISASM["Capstone<br/>Disassembler"]
        FLOWANALYSIS["Control Flow<br/>Analysis"]
        FUNCDETECT["Function<br/>Detection"]
    end
    
    subgraph "Generation" ["Output Generation"]
        ASTGEN["AST Generator"]
        CFGBUILDER["CFG Builder"] 
        FORMATTER["Output Formatter"]
    end
    
    subgraph "Output" ["Final Output"]
        PSEUDOC["Colored Pseudo-C<br/>Code"]
    end
    
    BINARY --> PARSER
    PARSER --> SYMBOLS
    SYMBOLS --> DISASM
    DISASM --> FLOWANALYSIS
    FLOWANALYSIS --> FUNCDETECT
    FUNCDETECT --> ASTGEN
    ASTGEN --> CFGBUILDER
    CFGBUILDER --> FORMATTER
    FORMATTER --> PSEUDOC
```

The pipeline operates through several key stages:

1. **Binary Loading**: File format detection and parsing of sections, symbols, and metadata
2. **Disassembly**: Capstone-based instruction decoding for the target architecture  
3. **Analysis**: Control flow analysis, function boundary detection, and data type inference
4. **Graph Construction**: Control flow graph building with loop detection and simplification
5. **Code Generation**: AST-based pseudo-C generation with architecture-specific optimizations

**Sources:** [README.md:6-8]()

## Key System Components

The following core components work together to provide PLASMA's functionality:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Global Context** | System state and configuration management | Central coordination hub |
| **Background Analyzer** | Threaded analysis processing | `threading.Thread` based |
| **API Layer** | High-level operation interface | Python API for user/script interaction |
| **Database** | Symbol, function, and cross-reference storage | Persistent analysis results |
| **Memory Manager** | Type tracking and memory region handling | Binary layout management |

### Analysis Capabilities

PLASMA provides several automated analysis features:

- **Control Flow Analysis**: Identifies program flow paths and constructs control flow graphs
- **Function Detection**: Automatically identifies function boundaries and calling conventions  
- **Symbol Resolution**: Resolves static and dynamic symbols including PLT/GOT entries
- **Data Type Detection**: Infers data types and structures from usage patterns
- **Cross-Reference Analysis**: Tracks function calls, data references, and jump targets

### Scripting and Automation

The Python API enables custom analysis through built-in scripts:

- `strings.py`: Extract and display all strings from the binary
- `xrefsto.py`: Generate call graphs for specified functions  
- `crypto.py`: Detect cryptographic constants and algorithms
- `asm.py`: Assemble code using the Keystone engine
- `disasm.py`: Disassemble hexadecimal instruction sequences

**Sources:** [README.md:69-81]()

## Development Status

PLASMA is actively developed with ongoing improvements to architecture support and analysis capabilities. The system maintains backward compatibility concerns regarding database format changes until structure and type definition systems are fully implemented.

Current development focuses on:
- Enhanced ARM and MIPS architecture support (currently partial)
- Improved structure and type definition systems
- Database format stabilization
- Extended analysis algorithm development

**Sources:** [README.md:4-5](), [README.md:17-18]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of PLASMA's setup process and basic usage patterns to help new users get the disassembler running quickly. It covers system prerequisites, installation workflow, and fundamental usage concepts. For detailed installation procedures, see [Installation](#2.1). For containerized deployment options, see [Docker Deployment](#2.2). For comprehensive usage instructions, see [Interactive Console](#3.1).

## System Prerequisites

PLASMA requires several system components and dependencies to function properly. The installation process validates these requirements automatically.

### Required System Components

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Python | 3.4+ | Core runtime environment |
| pip3 | Latest | Python package management |
| c++filt | System default | C++ symbol demangling |
| Terminal | 256-color support | Syntax highlighting display |

### Python Package Dependencies

The core Python dependencies are managed through the `requirements.txt` file:

| Package | Version | Purpose |
|---------|---------|---------|
| pefile | Latest | PE (Windows) binary parsing |
| pyelftools | Latest | ELF (Linux/Unix) binary parsing |
| msgpack-python | ≥0.4.6 | Binary serialization for database |
| nose | Latest | Testing framework |

Sources: [requirements.txt:1-4](), [install.sh:14-28]()

## Installation Workflow

The installation process is automated through the `install.sh` script, which handles dependency validation, Capstone disassembly engine setup, and Python extension compilation.

### Installation Process Flow

```mermaid
flowchart TD
    START["install.sh execution"] --> TERM_CHECK["Terminal color check"]
    TERM_CHECK --> REQ_CHECK["Validate required executables"]
    REQ_CHECK --> PYTHON_CHECK["Validate Python ≥3.4"]
    PYTHON_CHECK --> CAPSTONE_SETUP["Capstone engine setup"]
    
    CAPSTONE_SETUP --> CAPSTONE_CLONE["git clone capstone 4.0-alpha5"]
    CAPSTONE_CLONE --> CAPSTONE_BUILD["./make.sh && make install"]
    CAPSTONE_BUILD --> CAPSTONE_PYTHON["Install Python bindings"]
    
    CAPSTONE_PYTHON --> PIP_INSTALL["pip3 install requirements.txt"]
    PIP_INSTALL --> BUILD_EXT["setup.py build_ext --inplace"]
    BUILD_EXT --> SYSTEM_INSTALL["setup.py install"]
    SYSTEM_INSTALL --> COMPLETE["Installation complete"]
    
    TERM_CHECK -->|"No 256-color support"| WARN["Display warning, continue?"]
    REQ_CHECK -->|"Missing executable"| ERROR1["Exit with error"]
    PYTHON_CHECK -->|"Python < 3.4"| ERROR2["Exit with error"]
```

### Key Installation Components

The installation script manages several critical components:

- **Capstone Engine**: Downloads and builds Capstone disassembly framework version 4.0-alpha5
- **C Extensions**: Compiles architecture-specific performance modules using `setup.py build_ext`
- **System Integration**: Installs PLASMA system-wide for global access
- **Python Bindings**: Sets up Capstone Python bindings for disassembly operations

Sources: [install.sh:30-56]()

## Basic Usage Workflow

PLASMA provides multiple interaction modes that cater to different analysis workflows. The system centers around a Global Context that coordinates between user interfaces and core processing components.

### User Interaction Flow

```mermaid
flowchart TD
    PLASMA_START["plasma executable"] --> ARG_PARSE["Command line argument parsing"]
    
    ARG_PARSE --> CONSOLE_MODE["Interactive Console Mode"]
    ARG_PARSE --> VISUAL_MODE["Visual/Curses Mode"] 
    ARG_PARSE --> SCRIPT_MODE["Python Script Mode"]
    ARG_PARSE --> DIRECT_MODE["Direct Output Mode"]
    
    CONSOLE_MODE --> CMD_LOOP["Command processing loop"]
    CMD_LOOP --> V_CMD["'v' command"] 
    CMD_LOOP --> DUMP_CMD["'dump'/'x' commands"]
    CMD_LOOP --> PY_CMD["'py' commands"]
    CMD_LOOP --> ANALYSIS_CMD["Analysis commands"]
    
    V_CMD --> VISUAL_MODE
    DUMP_CMD --> OUTPUT_FORMATTER["Output formatting"]
    PY_CMD --> PYTHON_API["Python API access"]
    ANALYSIS_CMD --> BACKGROUND_ANALYZER["Background analysis thread"]
    
    VISUAL_MODE --> DISASMBOX_WIDGETS["Disasmbox widget system"]
    DISASMBOX_WIDGETS --> CODE_NAVIGATION["Code navigation"]
    DISASMBOX_WIDGETS --> INLINE_EDITING["Inline comments/edits"]
    
    OUTPUT_FORMATTER --> PSEUDO_C["Colored pseudo-C output"]
    PYTHON_API --> API_METHODS["set_function, add_symbol methods"]
    BACKGROUND_ANALYZER --> GLOBAL_CONTEXT["GlobalContext state updates"]
    
    VISUAL_MODE -->|"ESC key"| CONSOLE_MODE
```

### Core Processing Pipeline

The analysis workflow follows a structured pipeline from binary input to pseudo-C output:

```mermaid
flowchart LR
    BINARY_INPUT["Binary file input"] --> FILE_DETECTION["File format detection"]
    FILE_DETECTION --> BINARY_LOADER["Binary loader (ELF/PE/RAW)"]
    BINARY_LOADER --> ARCH_DETECTION["Architecture detection"]
    ARCH_DETECTION --> CAPSTONE_INIT["Capstone disassembler init"]
    
    CAPSTONE_INIT --> SYMBOL_LOADING["Symbol table loading"]
    SYMBOL_LOADING --> ENTRY_ANALYSIS["Entry point analysis"]
    ENTRY_ANALYSIS --> CONTROL_FLOW["Control flow analysis"]
    CONTROL_FLOW --> FUNCTION_DETECTION["Function boundary detection"]
    
    FUNCTION_DETECTION --> CFG_BUILDING["Control Flow Graph building"]
    CFG_BUILDING --> AST_GENERATION["AST generation"]
    AST_GENERATION --> ARCH_PROCESSING["Architecture-specific processing"]
    ARCH_PROCESSING --> PSEUDO_C_GEN["Pseudo-C generation"]
    PSEUDO_C_GEN --> SYNTAX_HIGHLIGHT["Syntax highlighting"]
```

Sources: Based on system architecture diagrams and user interaction flow analysis

## Quick Start Example

To get started with PLASMA analysis:

1. **Installation**: Run `./install.sh` to set up dependencies and build extensions
2. **Binary Analysis**: Launch `plasma <binary_file>` to enter interactive mode  
3. **Visual Mode**: Use the `v` command to switch to visual navigation mode
4. **Analysis Control**: Background analysis runs automatically, updating function detection and control flow graphs
5. **Output Generation**: Use `dump` or `x` commands to generate pseudo-C output with syntax highlighting

The system maintains analysis state in a `GlobalContext` that persists across interaction modes, allowing seamless switching between console commands, visual navigation, and Python scripting.

## Next Steps

- **Detailed Installation**: For comprehensive installation instructions including troubleshooting, see [Installation](#2.1)
- **Docker Setup**: For containerized deployment and ARM-specific processing, see [Docker Deployment](#2.2)  
- **Interactive Usage**: For complete command reference and visual mode features, see [Interactive Console](#3.1)
- **Architecture Details**: For understanding the core system components, see [Core Architecture](#4)

Sources: [install.sh:1-57](), [requirements.txt:1-5]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



This page covers the complete installation process for PLASMA, including system dependencies, Python requirements, and the automated setup procedure. The installation involves setting up the Capstone disassembly engine, Python dependencies, and building architecture-specific C extensions for optimal performance.

For information about running PLASMA in containerized environments, see [Docker Deployment](#2.2). For details about the build system used during development, see [Build and Test System](#6.1).

## System Requirements

PLASMA requires several system-level dependencies to function properly. The installation process performs automated checks to ensure all requirements are met before proceeding.

### Required System Components

| Component | Purpose | Validation |
|-----------|---------|------------|
| `python3` | Core runtime environment | Version ≥ 3.4 required |
| `pip3` | Python package management | Used for dependency installation |
| `c++filt` | Symbol demangling | Required for C++ symbol processing |
| 256-color terminal | Enhanced output display | Optional but recommended |

The system validation occurs in [install.sh:14-28](), which checks for executable availability and Python version compatibility.

Sources: [install.sh:14-28]()

## Dependencies Overview

PLASMA's dependency structure consists of system-level libraries, Python packages, and architecture-specific components that work together to provide comprehensive disassembly capabilities.

### Dependency Architecture

```mermaid
graph TB
    subgraph "System Dependencies"
        PYTHON3["python3"]
        PIP3["pip3"] 
        CPPFILT["c++filt"]
        BUILD_TOOLS["Build Tools"]
    end
    
    subgraph "Capstone Engine"
        CAPSTONE_SRC["capstone_4.0-alpha5"]
        CAPSTONE_LIB["libcapstone.so"]
        CAPSTONE_PY["capstone Python bindings"]
    end
    
    subgraph "Python Packages"
        PEFILE["pefile"]
        PYELFTOOLS["pyelftools"] 
        MSGPACK["msgpack-python"]
        NOSE["nose"]
        FUTURE["future"]
    end
    
    subgraph "PLASMA Components"
        C_EXTENSIONS["C Extensions"]
        SETUP_PY["setup.py"]
        PLASMA_INSTALL["Installed plasma"]
    end
    
    PYTHON3 --> CAPSTONE_PY
    PIP3 --> PYTHON_PACKAGES[Python Packages]
    PYTHON_PACKAGES --> PEFILE
    PYTHON_PACKAGES --> PYELFTOOLS
    PYTHON_PACKAGES --> MSGPACK
    PYTHON_PACKAGES --> NOSE
    PYTHON_PACKAGES --> FUTURE
    
    BUILD_TOOLS --> CAPSTONE_SRC
    CAPSTONE_SRC --> CAPSTONE_LIB
    CAPSTONE_SRC --> CAPSTONE_PY
    
    CAPSTONE_PY --> C_EXTENSIONS
    PEFILE --> C_EXTENSIONS
    PYELFTOOLS --> C_EXTENSIONS
    MSGPACK --> C_EXTENSIONS
    
    C_EXTENSIONS --> SETUP_PY
    SETUP_PY --> PLASMA_INSTALL
```

Sources: [install.sh:14-22](), [install.sh:30-47](), [requirements.txt:1-4]()

## Installation Process

The installation is managed by the `install.sh` script, which orchestrates the setup of all components in the correct order. The process can be run in normal mode or update mode using the `--update` flag.

### Installation Flow

```mermaid
graph TD
    START["./install.sh"] --> UPDATE_CHECK{"--update flag?"}
    
    UPDATE_CHECK -->|No| TERMINAL_CHECK["Check 256-color support"]
    UPDATE_CHECK -->|Yes| BUILD_EXTENSIONS["Build C extensions"]
    
    TERMINAL_CHECK --> EXEC_CHECK["Validate required executables"]
    EXEC_CHECK --> PYTHON_CHECK["Check Python ≥ 3.4"]
    
    PYTHON_CHECK --> CAPSTONE_SETUP["Setup Capstone Engine"]
    
    subgraph "Capstone Installation"
        CAPSTONE_SETUP --> CAPSTONE_DIR["mkdir -p build/"]
        CAPSTONE_DIR --> CAPSTONE_CLONE["git clone capstone_4.0-alpha5"]
        CAPSTONE_CLONE --> CAPSTONE_BUILD["./make.sh"]
        CAPSTONE_BUILD --> CAPSTONE_INSTALL["sudo ./make.sh install"]
        CAPSTONE_INSTALL --> CAPSTONE_PYTHON["make install3 bindings"]
    end
    
    CAPSTONE_PYTHON --> PIP_INSTALL["pip3 install requirements"]
    PIP_INSTALL --> PIP_FUTURE["pip3 install future"]
    
    PIP_FUTURE --> BUILD_EXTENSIONS
    BUILD_EXTENSIONS --> SETUP_INSTALL["python3 setup.py install"]
    
    SETUP_INSTALL --> COMPLETE["Installation Complete"]
```

Sources: [install.sh:5-56]()

### Capstone Disassembler Setup

The Capstone engine installation is a critical component that provides multi-architecture disassembly support. PLASMA uses Capstone version 4.0-alpha5 specifically.

The Capstone setup process in [install.sh:30-47]() performs these operations:

1. **Repository Management**: Creates build directory and clones or updates Capstone repository
2. **Native Library Build**: Compiles libcapstone using `./make.sh`
3. **System Installation**: Installs library system-wide with `sudo ./make.sh install`
4. **Python Bindings**: Builds and installs Python bindings with `make install3`

This process ensures that both the native Capstone library and Python bindings are available for PLASMA's disassembly operations.

Sources: [install.sh:30-47]()

### Python Dependencies Installation

Python package installation occurs in two phases as defined in [install.sh:49-50]():

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `pefile` | Latest | PE/COFF file format parsing |
| `pyelftools` | Latest | ELF file format parsing |
| `msgpack-python` | ≥ 0.4.6 | Binary serialization for database |
| `nose` | Latest | Testing framework |
| `future` | Latest | Python 2/3 compatibility |

Sources: [requirements.txt:1-4](), [install.sh:49-50]()

### C Extensions Build

The final installation steps in [install.sh:53-56]() handle the compilation and installation of PLASMA's performance-critical C extensions:

1. **Extension Build**: `python3 setup.py build_ext --inplace` compiles architecture-specific modules
2. **System Installation**: `sudo python3 setup.py install` installs PLASMA system-wide

These C extensions provide optimized implementations for register simulation, instruction analysis, and other performance-critical operations across supported architectures.

Sources: [install.sh:53-56]()

## Installation Verification

After successful installation, PLASMA should be available as a system command. The installation process creates both local development builds and system-wide installations to support different usage patterns.

To verify installation success, the `plasma` command should be available in the system PATH, providing access to PLASMA's interactive console, visual mode, and scripting capabilities as documented in [Interactive Console](#3.1).

Sources: [install.sh:55-56]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [plasma/__init__.py](plasma/__init__.py)
- [plasma/lib/arch/__init__.py](plasma/lib/arch/__init__.py)
- [plasma/lib/arch/arm/__init__.py](plasma/lib/arch/arm/__init__.py)
- [plasma/lib/arch/arm/process_ast.py](plasma/lib/arch/arm/process_ast.py)

</details>



This document covers deploying PLASMA in a Docker container environment. Docker deployment provides an isolated, reproducible environment for running PLASMA with all dependencies pre-configured. For general installation procedures, see [Installation](#2.1). For interactive usage after deployment, see [Interactive Console](#3.1).

## Overview

PLASMA's Docker deployment creates a containerized environment based on Ubuntu 16.04 with Python 3 development tools and all required dependencies. The container includes the complete PLASMA installation with architecture-specific modules for x86, ARM, and MIPS processing.

## Docker Build Process

The Docker build process follows a straightforward workflow using the provided `Dockerfile` and build scripts.

### Docker Build Architecture

```mermaid
graph TB
    subgraph "Build Context"
        DOCKERFILE["Dockerfile"]
        PLASMA_SRC["PLASMA Source Code"]
        INSTALL_SCRIPT["install.sh"]
        DOCKERIGNORE[".dockerignore"]
    end
    
    subgraph "Base Image Setup"
        UBUNTU["ubuntu:16.04"]
        PYTHON_DEPS["Python 3 Dependencies"]
        BUILD_TOOLS["build-essential, git, sudo"]
    end
    
    subgraph "PLASMA Installation"
        COPY_SOURCE["Copy Source to /plasma"]
        RUN_INSTALL["Execute install.sh"]
        SETUP_WORKDIR["Set Working Directory"]
        SET_ENTRYPOINT["Configure run_plasma.py Entrypoint"]
    end
    
    DOCKERFILE --> UBUNTU
    UBUNTU --> PYTHON_DEPS
    PYTHON_DEPS --> BUILD_TOOLS
    
    BUILD_TOOLS --> COPY_SOURCE
    PLASMA_SRC --> COPY_SOURCE
    DOCKERIGNORE --> COPY_SOURCE
    
    COPY_SOURCE --> RUN_INSTALL
    INSTALL_SCRIPT --> RUN_INSTALL
    RUN_INSTALL --> SETUP_WORKDIR
    SETUP_WORKDIR --> SET_ENTRYPOINT
```

Sources: [Dockerfile:1-25](), [.dockerignore:1-3]()

### Build Configuration

The container build process installs essential dependencies and configures the environment:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Base Image | Ubuntu 16.04 | Provides stable Linux environment |
| Python Runtime | Python 3 with pip, dev tools, setuptools, wheel | Enables PLASMA execution and extension compilation |
| Build Tools | gcc, make, git | Required for compiling C extensions |
| Environment Variables | `LC_ALL=C`, `DEBIAN_FRONTEND=noninteractive`, `TERM=xterm-256color` | Ensures consistent build environment |

The build excludes version control files through `.dockerignore` to minimize container size while preserving the complete PLASMA codebase.

Sources: [Dockerfile:4-18]()

## Container Runtime Architecture

### PLASMA Container Structure

```mermaid
graph TB
    subgraph "Container Runtime"
        ENTRYPOINT["run_plasma.py Entrypoint"]
        WORKDIR["/plasma Working Directory"]
        INSTALLED_PLASMA["Installed PLASMA System"]
    end
    
    subgraph "PLASMA Components in Container"
        CORE_API["Core API and Analyzer"]
        ARCH_MODULES["Architecture Modules"]
        C_EXTENSIONS["Compiled C Extensions"]
        PYTHON_MODULES["Python Output Modules"]
    end
    
    subgraph "Architecture Support"
        X86_MODULE["x86/x64 Module"]
        ARM_MODULE["ARM Module + process_ast"]
        MIPS_MODULE["MIPS Module"]
    end
    
    ENTRYPOINT --> INSTALLED_PLASMA
    WORKDIR --> INSTALLED_PLASMA
    
    INSTALLED_PLASMA --> CORE_API
    INSTALLED_PLASMA --> ARCH_MODULES
    INSTALLED_PLASMA --> C_EXTENSIONS
    INSTALLED_PLASMA --> PYTHON_MODULES
    
    ARCH_MODULES --> X86_MODULE
    ARCH_MODULES --> ARM_MODULE
    ARCH_MODULES --> MIPS_MODULE
    
    ARM_MODULE --> ARM_AST_PROCESSING["convert_cond_to_if, fuse_inst_with_if"]
```

Sources: [Dockerfile:20-24](), [plasma/lib/arch/arm/process_ast.py:1-111](), [plasma/lib/arch/arm/__init__.py:1-9]()

## Building and Running

### Build Commands

```bash
# Build the PLASMA Docker image
docker build -t plasma:latest .

# Run PLASMA interactively in container
docker run --rm -ti plasma:latest
```

The build process copies the entire PLASMA source tree to `/plasma` within the container and executes the installation script to compile extensions and configure dependencies.

Sources: [Dockerfile:1-2]()

### Container Execution

The container uses `run_plasma.py` as the entrypoint, providing direct access to PLASMA's command-line interface. The container runs with:

- Working directory: `/plasma`
- Interactive terminal support (`-ti` flags)
- Automatic cleanup (`--rm` flag)
- Full PLASMA functionality including all architecture modules

Sources: [Dockerfile:23-24]()

## Architecture-Specific Processing

### ARM AST Processing in Docker

The Docker deployment includes specialized ARM architecture support through the `process_ast` module, which handles ARM-specific instruction processing and AST generation.

```mermaid
graph LR
    subgraph "ARM Processing Pipeline in Container"
        ARM_INSTRUCTIONS["ARM Instructions with Conditions"]
        CONVERT_COND["convert_cond_to_if Function"]
        FUSE_INST["fuse_inst_with_if Function"]
        AST_OUTPUT["Processed AST for Pseudo-C"]
    end
    
    subgraph "ARM-Specific Operations"
        COND_SPLIT["Split Conditional Instructions"]
        BRANCH_CREATION["Create Ast_If_cond Branches"]
        INST_FUSION["Fuse Instructions with Conditionals"]
        CMP_TST_HANDLING["Handle CMP/TST Instructions"]
    end
    
    ARM_INSTRUCTIONS --> CONVERT_COND
    CONVERT_COND --> COND_SPLIT
    CONVERT_COND --> BRANCH_CREATION
    
    BRANCH_CREATION --> FUSE_INST
    FUSE_INST --> INST_FUSION
    FUSE_INST --> CMP_TST_HANDLING
    
    INST_FUSION --> AST_OUTPUT
    CMP_TST_HANDLING --> AST_OUTPUT
```

The ARM module registers two key processing functions:
- `convert_cond_to_if`: Converts ARM conditional instructions into AST if-else structures
- `fuse_inst_with_if`: Optimizes instruction fusion with conditional branches

Sources: [plasma/lib/arch/arm/process_ast.py:32-111](), [plasma/lib/arch/arm/__init__.py:5-8]()

## Container Customization

### Environment Configuration

The container sets specific environment variables for optimal operation:

| Variable | Value | Purpose |
|----------|-------|---------|
| `LC_ALL` | `C` | Ensures consistent locale handling |
| `DEBIAN_FRONTEND` | `noninteractive` | Prevents interactive package installation prompts |
| `TERM` | `xterm-256color` | Enables full color terminal support for syntax highlighting |

### Extension Points

The Docker deployment maintains full compatibility with PLASMA's modular architecture, allowing runtime extension through:

- Custom binary analysis via mounted volumes
- Architecture-specific module loading
- Interactive console commands
- Python scripting interface

Sources: [Dockerfile:7-9]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/custom_colors.py](plasma/lib/custom_colors.py)
- [plasma/lib/ui/console.py](plasma/lib/ui/console.py)
- [plasma/lib/ui/disasmbox.py](plasma/lib/ui/disasmbox.py)
- [plasma/lib/ui/inlineed.py](plasma/lib/ui/inlineed.py)
- [plasma/lib/ui/listbox.py](plasma/lib/ui/listbox.py)
- [plasma/lib/ui/visual.py](plasma/lib/ui/visual.py)
- [plasma/lib/ui/widget.py](plasma/lib/ui/widget.py)
- [plasma/lib/ui/window.py](plasma/lib/ui/window.py)

</details>



This document provides a comprehensive guide to using PLASMA's interactive interfaces and main entry points. PLASMA offers multiple ways to interact with binary analysis: a command-line console interface, an interactive visual mode, and programmatic access through Python scripting.

For information about installation and setup, see [Installation](#2.1). For details about the core analysis engine, see [Analysis Engine and API](#4.1).

## Interface Overview

PLASMA provides three primary user interfaces that work together:

```mermaid
graph TD
    CLI["`console_entry()
    Command Line Interface`"] --> CONSOLE["`Console()
    Interactive Console`"]
    
    CONSOLE --> VISUAL["`Visual()
    Curses-based Visual Mode`"]
    CONSOLE --> PYTHON["`Python Scripting
    py command`"]
    CONSOLE --> DIRECT["`Direct Commands
    x, dump, hexdump`"]
    
    VISUAL --> DISASMBOX["`Disasmbox
    Assembly/Decompile Display`"]
    VISUAL --> WIDGETS["`Widget System
    Split windows, navigation`"]
    
    DISASMBOX --> LISTBOX["`Listbox
    Text display and navigation`"]
    WIDGETS --> WINDOW["`Window
    Event handling, focus management`"]
```

Sources: [plasma/lib/ui/console.py:215-544](), [plasma/lib/ui/visual.py:31-105](), [plasma/lib/ui/disasmbox.py:46-146]()

## Console Interface

The console interface serves as the primary entry point and command center for PLASMA. It provides a command-line environment with tab completion, history, and access to all analysis functions.

### Starting the Console

The console is initialized through the `Console` class constructor, which sets up the global context, analyzer, and API:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Console` | Main interface controller | `exec_command()`, `push_analyze_symbols()` |
| `Completer` | Tab completion system | `complete()`, `get_history()` |
| `Analyzer` | Background analysis thread | Thread-based analysis execution |
| `Api` | High-level analysis operations | Symbol management, code analysis |

### Core Commands

The console provides commands organized into several categories:

#### Analysis Commands
- `analyzer` - Display analyzer status and queue information
- `push_analyze_symbols` - Force analysis of entry point and symbols
- `x [SYMBOL|0xXXXX|EP]` - Decompile and print pseudo-C output
- `functions` - List all detected functions

#### Navigation and Display
- `v [SYMBOL|0xXXXX|EP|%VISUAL]` - Enter visual mode
- `dump SYMBOL|0xXXXX|EP [NB_LINES]` - Print disassembly
- `hexdump SYMBOL|0xXXXX|EP [NB_LINES]` - Display hex dump
- `xrefs SYMBOL|0xXXXX|EP` - Show cross-references

#### Symbol Management
- `sym [SYMBOL 0xXXXX] [| FILTER]` - List or create symbols
- `rename OLD_SYM NEW_SYM` - Rename symbols
- `jmptable INST_ADDR TABLE_ADDR NB_ENTRIES SIZE_ENTRY` - Create jump tables

```mermaid
graph LR
    USER["`User Input
    Command Line`"] --> PARSER["`shlex.split()
    Argument Parsing`"]
    
    PARSER --> COMMANDS["`COMMANDS Dictionary
    Command Definitions`"]
    
    COMMANDS --> EXEC["`Command.callback_exec
    Function Execution`"]
    
    EXEC --> API["`Api Methods
    Analysis Operations`"]
    EXEC --> ANALYZER["`Analyzer.msg.put()
    Background Analysis`"]
    
    API --> DB["`Database
    Symbol Storage`"]
    ANALYZER --> DB
```

Sources: [plasma/lib/ui/console.py:59-82](), [plasma/lib/ui/console.py:235-504](), [plasma/lib/ui/console.py:629-655]()

## Visual Mode

Visual mode provides an interactive, curses-based interface for navigating and analyzing binaries. It features split windows, real-time navigation, and inline editing capabilities.

### Entering Visual Mode

Visual mode is accessed via the `v` command from the console:
- `v` - Reopen previous visual session
- `v 0xADDRESS` - Open at specific address
- `v SYMBOL` - Open at symbol location
- `v %N` - Reopen saved visual session N

### Visual Mode Architecture

```mermaid
graph TB
    VISUAL["`Visual
    Main visual controller`"] --> SCREEN["`curses.initscr()
    Terminal interface`"]
    
    VISUAL --> WIDGETS["`widgets[]
    List of UI components`"]
    
    WIDGETS --> DISASMBOX["`Disasmbox
    Main display widget`"]
    WIDGETS --> VSEP["`VerticalSep
    Window separators`"]
    
    DISASMBOX --> LISTBOX["`Listbox
    Text navigation base`"]
    DISASMBOX --> OUTPUT["`Output
    Assembly/decompile content`"]
    
    VISUAL --> WINDOW["`Window
    Event handling system`"]
    WINDOW --> MOUSE["`mouse_event()
    Mouse input handling`"]
    WINDOW --> KEYBOARD["`do_key()
    Keyboard mapping`"]
```

Sources: [plasma/lib/ui/visual.py:31-87](), [plasma/lib/ui/window.py:31-196](), [plasma/lib/ui/disasmbox.py:46-84]()

### Navigation Commands

Visual mode provides extensive navigation capabilities:

#### Movement
- `g` / `G` - Go to top/bottom of file
- `{` / `}` - Previous/next paragraph (empty line)
- `%` - Jump to matching bracket
- `z` - Center current line on screen
- `j` - Jump to address or symbol (with input prompt)

#### Display Modes
- `Tab` - Switch between assembly dump and decompilation
- `I` - Cycle instruction output modes (3 modes)
- `M` - Toggle symbol mangling display
- `B` - Toggle byte display

#### Search and Highlighting
- `/` - Binary search (prefix with `!` for hex search)
- `n` / `N` - Next/previous search occurrence
- `Space` - Highlight current word
- `Ctrl+K` - Clear highlighting

### Window Management

Visual mode supports splitting windows for side-by-side analysis:

```mermaid
graph TD
    SPLIT["`| (pipe key)
    Split window command`"] --> COUNT["`Count widgets
    n_dbox, n_sep calculation`"]
    
    COUNT --> RESIZE["`Update widths
    w_dbox = (width - n_sep * 2) / n_dbox`"]
    
    RESIZE --> SEPARATOR["`Add VerticalSep
    Visual separator widget`"]
    
    SEPARATOR --> CLONE["`Clone Disasmbox
    Copy current analysis state`"]
    
    CLONE --> REFRESH["`refresh_all()
    Redraw all widgets`"]
```

Sources: [plasma/lib/ui/window.py:198-267]()

## Analysis and Editing Features

The visual interface provides powerful analysis and editing capabilities through keyboard shortcuts:

### Code Analysis Commands
- `c` - Set current location as code
- `p` - Create function at current location
- `b` / `w` / `d` / `Q` - Set as byte/word/dword/qword data
- `a` - Set as ASCII string
- `o` - Set dword/qword as offset
- `*` - Create array
- `U` - Undefine current location

### Interactive Features
- `r` - Rename symbol or variable
- `;` - Edit inline comment
- `i` - Invert conditional jump (decompilation)
- `x` - Show cross-references
- `F` - List functions

### Navigation Stack
- `Enter` - Follow address/symbol
- `Escape` - Go back in navigation history
- `u` - Re-enter (forward in navigation history)

```mermaid
graph LR
    CURSOR["`get_word_under_cursor()
    Extract symbol at cursor`"] --> CONTEXT["`gctx.get_addr_context()
    Resolve symbol to address`"]
    
    CONTEXT --> STACK["`stack.append()
    Save current position`"]
    
    STACK --> NAVIGATE["`goto_address() or exec_disasm()
    Navigate to target`"]
    
    NAVIGATE --> UPDATE["`reload_asm()
    Refresh display`"]
```

Sources: [plasma/lib/ui/disasmbox.py:797-834](), [plasma/lib/ui/disasmbox.py:869-883](), [plasma/lib/ui/disasmbox.py:452-518]()

## Display Modes and Output

PLASMA supports two primary display modes that can be toggled with `Tab`:

### Assembly Dump Mode (`MODE_DUMP`)
- Shows linear disassembly with addresses
- Supports scrolling through entire binary
- Dynamic loading of assembly content
- Hex byte display (toggleable with `B`)

### Decompilation Mode (`MODE_DECOMPILE`) 
- Shows pseudo-C decompiled output
- Function-based view with control flow
- AST-generated structured code
- Conditional jump inversion support

### Output Formatting Options

| Key | Option | Description |
|-----|--------|-------------|
| `I` | Instruction mode | Cycles through 3 modes: readable mnemonics, analyzed operands, original Capstone |
| `M` | Mangling | Toggle symbol name mangling display |
| `B` | Bytes | Show hex bytes alongside instructions |

```mermaid
graph TD
    MODE{"`Display Mode
    self.mode`"} --> DUMP["`MODE_DUMP
    ctx.dump_asm()`"]
    MODE --> DECOMPILE["`MODE_DECOMPILE
    ctx.decompile()`"]
    
    DUMP --> OUTPUT_DUMP["`OutputAbs
    Linear assembly output`"]
    DECOMPILE --> OUTPUT_AST["`OutputAbs
    Structured pseudo-C`"]
    
    OUTPUT_DUMP --> RENDER["`Listbox.print_line()
    Terminal rendering`"]
    OUTPUT_AST --> RENDER
    
    RENDER --> COLORS["`Custom Colors
    Syntax highlighting`"]
```

Sources: [plasma/lib/ui/disasmbox.py:66-84](), [plasma/lib/ui/disasmbox.py:520-541](), [plasma/lib/ui/listbox.py:191-223]()

## Command Completion and History

The console provides intelligent tab completion and command history:

### Tab Completion System
- Command name completion for all available commands
- Symbol name completion from database
- File path completion for script execution
- Section name completion for navigation

### History Management
- Command history persistent across sessions
- `history` command to view previous commands
- Readline integration for command editing
- History saved with database state

```mermaid
graph LR
    INPUT["`readline.get_line_buffer()
    Current input line`"] --> PARSE["`shlex.split()
    Token parsing`"]
    
    PARSE --> COMPLETE["`Command completion
    COMMANDS_ALPHA matching`"]
    PARSE --> SYMBOLS["`Symbol completion
    db.symbols matching`"]
    
    COMPLETE --> MATCHES["`self.matches[]
    Completion candidates`"]
    SYMBOLS --> MATCHES
    
    MATCHES --> DISPLAY["`Terminal display
    Up to MAX_PRINT_COMPLETE`"]
```

Sources: [plasma/lib/ui/console.py:98-157](), [plasma/lib/ui/console.py:605-627](), [plasma/lib/ui/console.py:533-535]()

## Error Handling and Status

PLASMA provides comprehensive status information and error handling:

### Status Information
- Analyzer queue status via `analyzer` command
- Memory scanning progress during analysis
- Database modification tracking
- Visual session management with numbered sessions

### Error Messages
- Address resolution failures
- Symbol creation conflicts
- Analysis constraint violations
- Terminal compatibility warnings

The user interface system ensures robust operation across different terminal environments while providing rich feedback about system state and analysis progress.

Sources: [plasma/lib/ui/console.py:933-943](), [plasma/lib/ui/console.py:546-551](), [plasma/lib/ui/visual.py:52-60]()

---

# Page: Interactive Console

# Interactive Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/custom_colors.py](plasma/lib/custom_colors.py)
- [plasma/lib/ui/console.py](plasma/lib/ui/console.py)
- [plasma/lib/ui/disasmbox.py](plasma/lib/ui/disasmbox.py)
- [plasma/lib/ui/inlineed.py](plasma/lib/ui/inlineed.py)
- [plasma/lib/ui/listbox.py](plasma/lib/ui/listbox.py)
- [plasma/lib/ui/visual.py](plasma/lib/ui/visual.py)
- [plasma/lib/ui/widget.py](plasma/lib/ui/widget.py)
- [plasma/lib/ui/window.py](plasma/lib/ui/window.py)

</details>



The Interactive Console is PLASMA's primary command-line interface that provides users with a comprehensive set of commands for binary analysis, navigation, and interaction. It serves as the central hub for all user interactions, offering both text-based commands and seamless integration with the visual interface mode.

This document covers the console's command system, visual mode integration, and interactive features. For information about the main entry point and UI initialization, see [Main Entry Point and UI](#3.2). For details about the visual interface widgets, see the Visual mode section within this document.

## Console Architecture

The console system is built around the `Console` class which manages command execution, tab completion, and integration with the analysis engine and visual components.

### Core Console Components

```mermaid
graph TB
    subgraph "Console System"
        CONSOLE["Console<br/>Main Interface"]
        COMPLETER["Completer<br/>Tab Completion"]
        COMMANDS["COMMANDS Dict<br/>Command Registry"]
        LOOP["comp.loop()<br/>Input Loop"]
    end
    
    subgraph "Command Execution"
        EXEC["exec_command()<br/>Command Parser"]
        CALLBACKS["Command Callbacks<br/>__exec_* methods"]
        VALIDATION["Argument Validation<br/>min_args, max_args"]
    end
    
    subgraph "Integration Layer"
        API["Api<br/>Analysis Operations"]
        ANALYZER["Analyzer<br/>Background Analysis"]
        GCTX["GlobalContext<br/>System State"]
        DB["Database<br/>Symbols & Functions"]
    end
    
    CONSOLE --> COMPLETER
    CONSOLE --> COMMANDS
    CONSOLE --> LOOP
    
    LOOP --> EXEC
    EXEC --> VALIDATION
    VALIDATION --> CALLBACKS
    
    CONSOLE --> API
    CONSOLE --> ANALYZER
    CONSOLE --> GCTX
    CONSOLE --> DB
    
    CALLBACKS --> API
    CALLBACKS --> ANALYZER
    
    style CONSOLE fill:#e1f5fe
    style EXEC fill:#f3e5f5
    style API fill:#e8f5e8
```

The `Console` class initializes with a `GlobalContext` and creates its core components including the analyzer, API layer, and command completer. The main interaction loop is handled by `Completer.loop()` which processes user input and delegates to command execution.

**Sources:** [plasma/lib/ui/console.py:215-544]()

### Command System Structure

```mermaid
graph LR
    subgraph "Command Definition"
        CMD_CLASS["Command Class<br/>max_args, min_args<br/>callback_exec<br/>callback_complete<br/>desc"]
        COMMANDS_DICT["COMMANDS Dictionary<br/>Command Registry"]
        COMMANDS_ALPHA["COMMANDS_ALPHA List<br/>Sorted Command Names"]
    end
    
    subgraph "Command Categories"
        ANALYSIS["Analysis Commands<br/>analyzer, push_analyze_symbols<br/>functions, xrefs"]
        NAVIGATION["Navigation Commands<br/>x, v, dump, hexdump<br/>sections, info"]
        SYMBOLS["Symbol Management<br/>sym, rename"]
        SCRIPTING["Scripting Commands<br/>py"]
        ARCH_SPECIFIC["Architecture Specific<br/>mips_set_gp, frame_size<br/>jmptable"]
        UTILITY["Utility Commands<br/>save, help, history<br/>exit"]
    end
    
    CMD_CLASS --> COMMANDS_DICT
    COMMANDS_DICT --> COMMANDS_ALPHA
    
    COMMANDS_DICT --> ANALYSIS
    COMMANDS_DICT --> NAVIGATION
    COMMANDS_DICT --> SYMBOLS
    COMMANDS_DICT --> SCRIPTING
    COMMANDS_DICT --> ARCH_SPECIFIC
    COMMANDS_DICT --> UTILITY
    
    style CMD_CLASS fill:#e1f5fe
    style ANALYSIS fill:#f3e5f5
    style NAVIGATION fill:#e8f5e8
```

Each command is defined as a `Command` object with execution callbacks, completion handlers, argument validation, and help descriptions. The console maintains a centralized registry in the `COMMANDS` dictionary.

**Sources:** [plasma/lib/ui/console.py:89-96](), [plasma/lib/ui/console.py:235-504](), [plasma/lib/ui/console.py:59-82]()

## Command System

### Core Analysis Commands

The console provides essential commands for binary analysis and code examination:

| Command | Purpose | Key Implementation |
|---------|---------|-------------------|
| `x` | Decompile and display pseudo-C output | `__exec_x()` - Uses `ctx.decompile()` |
| `dump` | Display assembly at specified address | `__exec_dump()` - Uses `ctx.dump_asm()` |
| `analyzer` | Show background analyzer status | `__exec_analyzer()` - Queries `analyzer.msg.qsize()` |
| `push_analyze_symbols` | Trigger symbol analysis | `push_analyze_symbols()` - Queues analysis tasks |
| `functions` | List all detected functions | `__exec_functions()` - Uses `dis.print_functions()` |
| `xrefs` | Show cross-references to address | `__exec_xrefs()` - Uses `ctx.dump_xrefs()` |

### Symbol and Memory Management Commands

| Command | Purpose | Key Implementation |
|---------|---------|-------------------|
| `sym` | List or create symbols | `__exec_sym()` - Manages `db.symbols` |
| `rename` | Rename existing symbols | `__exec_rename()` - Uses `api.add_symbol()` |
| `sections` | Display binary sections | `__exec_sections()` - Iterates `dis.binary.iter_sections()` |
| `memmap` | Open memory visualization | `__exec_memmap()` - Launches `ThreadMemoryMap` |

### Visual Mode Integration

The `v` command serves as the primary bridge between console and visual modes:

```mermaid
graph TD
    V_CMD["v command<br/>__exec_v()"]
    
    PARSE_ARGS{"Parse Arguments<br/>%N visual reference<br/>or address"}
    
    VISUAL_REF["Visual Reference<br/>visual_last_widgets[N]<br/>Restore saved visual"]
    ADDRESS["Address/Symbol<br/>Create new visual<br/>at specified location"]
    NO_ARGS["No Arguments<br/>Reopen previous visual<br/>or default location"]
    
    VISUAL_INIT["Visual()<br/>Initialize visual mode<br/>with widgets"]
    
    SAVE_VISUAL["Save Visual State<br/>visual_last_widgets[0]<br/>visual_previous_idx"]
    
    V_CMD --> PARSE_ARGS
    PARSE_ARGS -->|"%N"| VISUAL_REF
    PARSE_ARGS -->|"address"| ADDRESS
    PARSE_ARGS -->|"none"| NO_ARGS
    
    VISUAL_REF --> VISUAL_INIT
    ADDRESS --> VISUAL_INIT
    NO_ARGS --> VISUAL_INIT
    
    VISUAL_INIT --> SAVE_VISUAL
    
    style V_CMD fill:#e1f5fe
    style VISUAL_INIT fill:#f3e5f5
```

The console maintains a history of visual sessions through `visual_last_widgets` and `visual_previous_idx`, allowing users to switch between multiple visual contexts using `%N` references.

**Sources:** [plasma/lib/ui/console.py:769-814](), [plasma/lib/ui/console.py:226-227]()

## Visual Mode Integration

### Widget System Architecture

```mermaid
graph TB
    subgraph "Visual Mode Components"
        VISUAL["Visual Class<br/>Window Manager"]
        WIDGETS["widgets List<br/>Active Widget Collection"]
        DISASMBOX["Disasmbox<br/>Assembly/Decompilation View"]
        WINDOW["Window<br/>Base Window Management"]
    end
    
    subgraph "Console Integration"
        CONSOLE_VISUAL["Console.visual_last_widgets<br/>Session Management"]
        SAVE_VISUAL_0["save_visual_0 Command<br/>Widget Persistence"]
        VISUAL_PREVIOUS["visual_previous_idx<br/>Active Session Tracking"]
    end
    
    subgraph "Interactive Features"
        SPLIT["Split Windows<br/>| key binding"]
        NAVIGATION["Navigation<br/>Address following"]
        INLINE_EDIT["Inline Editing<br/>Comments & Symbols"]
        MODE_SWITCH["Mode Switching<br/>Tab key - Assembly/Decompile"]
    end
    
    VISUAL --> WIDGETS
    WIDGETS --> DISASMBOX
    VISUAL --> WINDOW
    
    CONSOLE_VISUAL --> VISUAL
    SAVE_VISUAL_0 --> CONSOLE_VISUAL
    VISUAL_PREVIOUS --> CONSOLE_VISUAL
    
    DISASMBOX --> SPLIT
    DISASMBOX --> NAVIGATION
    DISASMBOX --> INLINE_EDIT
    DISASMBOX --> MODE_SWITCH
    
    style VISUAL fill:#e1f5fe
    style DISASMBOX fill:#f3e5f5
    style CONSOLE_VISUAL fill:#e8f5e8
```

The visual mode operates through `Disasmbox` widgets that provide interactive assembly and decompilation views. The console manages multiple visual sessions and allows seamless switching between them.

**Sources:** [plasma/lib/ui/visual.py:31-105](), [plasma/lib/ui/disasmbox.py:46-145](), [plasma/lib/ui/console.py:816-824]()

### Key Visual Mode Features

The visual interface provides comprehensive interactive capabilities:

**Navigation and Display:**
- Address navigation with Enter key following
- Split window support with `|` key
- Tab switching between assembly and decompilation modes
- Bracket matching with `%` key
- Search functionality with `/`, `n`, `N` keys

**Code Analysis:**
- Interactive type definition (`c`, `b`, `w`, `d`, `Q`, `a`)
- Function creation with `p` key
- Array creation with `*` key
- Offset creation with `o` key
- Cross-reference display with `x` key

**Editing Features:**
- Symbol renaming with `r` key
- Inline comment editing with `;` key
- Code undefined with `U` key
- Conditional jump inversion with `i` key

**Sources:** [plasma/lib/ui/console.py:318-355](), [plasma/lib/ui/disasmbox.py:97-136]()

## Interactive Features

### Tab Completion System

```mermaid
graph LR
    subgraph "Completion Engine"
        COMPLETER["Completer Class<br/>readline integration"]
        COMPLETE_METHOD["complete()<br/>Main completion logic"]
        GET_MATCHES["get matches<br/>Command/symbol matching"]
    end
    
    subgraph "Completion Sources"
        COMMANDS["Command Names<br/>COMMANDS_ALPHA"]
        SYMBOLS["Symbol Names<br/>db.symbols"]
        DEMANGLED["Demangled Names<br/>db.demangled"]
        SECTIONS["Section Names<br/>binary.section_names"]
        FILES["File Paths<br/>__complete_file()"]
    end
    
    subgraph "Context Awareness"
        CMD_SPECIFIC["Command-Specific<br/>callback_complete"]
        ARG_POSITION["Argument Position<br/>nth_arg tracking"]
        TOKEN_PARSING["Token Parsing<br/>shlex.split()"]
    end
    
    COMPLETER --> COMPLETE_METHOD
    COMPLETE_METHOD --> GET_MATCHES
    
    GET_MATCHES --> COMMANDS
    GET_MATCHES --> SYMBOLS
    GET_MATCHES --> DEMANGLED
    GET_MATCHES --> SECTIONS
    GET_MATCHES --> FILES
    
    COMPLETE_METHOD --> CMD_SPECIFIC
    CMD_SPECIFIC --> ARG_POSITION
    ARG_POSITION --> TOKEN_PARSING
    
    style COMPLETER fill:#e1f5fe
    style GET_MATCHES fill:#f3e5f5
    style CMD_SPECIFIC fill:#e8f5e8
```

The completion system provides intelligent suggestions based on command context, supporting symbol names, section names, file paths, and command-specific completions. It integrates with the readline library for standard terminal completion behavior.

**Sources:** [plasma/lib/ui/console.py:98-157](), [plasma/lib/ui/console.py:599-626](), [plasma/lib/ui/console.py:553-597]()

### Command History and Session Management

The console maintains persistent command history and visual session state:

- **History Management:** Commands are stored using readline's history system and persisted to the database through `db.history`
- **Visual Session Persistence:** Multiple visual sessions can be saved and restored using the `save_visual_0` command and `%N` references
- **State Restoration:** The console restores history on startup from the database

**Sources:** [plasma/lib/ui/console.py:107-117](), [plasma/lib/ui/console.py:534-535](), [plasma/lib/ui/console.py:875-878]()

## Python Scripting Integration

### Script Execution Environment

```mermaid
graph TB
    subgraph "Python Integration"
        PY_CMD["py command<br/>__exec_py()"]
        NAMESPACE["Script Namespace<br/>api, args, analyzer"]
        EXPORTED_SYMBOLS["EXPORTED_SYMBOLS<br/>Memory constants"]
    end
    
    subgraph "Execution Modes"
        INTERACTIVE["Interactive Mode<br/>code.interact()"]
        SCRIPT_FILE["Script File<br/>exec(open().read())"]
        SCRIPT_DIR["Scripts Directory<br/>! prefix expansion"]
    end
    
    subgraph "Available Objects"
        API_OBJ["api object<br/>Analysis operations"]
        ANALYZER_OBJ["analyzer object<br/>Background analysis"]
        ARGS_OBJ["args list<br/>Command arguments"]
        MEM_CONSTANTS["Memory Constants<br/>MEM_CODE, MEM_FUNC, etc."]
    end
    
    PY_CMD --> NAMESPACE
    NAMESPACE --> EXPORTED_SYMBOLS
    
    PY_CMD --> INTERACTIVE
    PY_CMD --> SCRIPT_FILE
    PY_CMD --> SCRIPT_DIR
    
    NAMESPACE --> API_OBJ
    NAMESPACE --> ANALYZER_OBJ
    NAMESPACE --> ARGS_OBJ
    NAMESPACE --> MEM_CONSTANTS
    
    style PY_CMD fill:#e1f5fe
    style NAMESPACE fill:#f3e5f5
    style API_OBJ fill:#e8f5e8
```

The `py` command provides full Python scripting capabilities with access to PLASMA's analysis API. Scripts can be executed interactively or from files, with automatic expansion of the `!` prefix to the scripts directory.

**Sources:** [plasma/lib/ui/console.py:899-910](), [plasma/lib/ui/console.py:43-57](), [plasma/lib/ui/console.py:36-37]()

### Script Environment Objects

The Python scripting environment provides these key objects:

| Object | Type | Purpose |
|--------|------|---------|
| `api` | `Api` instance | High-level analysis operations |
| `analyzer` | `Analyzer` instance | Background analysis control |
| `args` | `list` | Command-line arguments passed to script |
| Memory constants | Various | `MEM_CODE`, `MEM_FUNC`, `MEM_BYTE`, etc. |

Scripts can perform complex analysis tasks, manipulate symbols, control the analyzer, and interact with all aspects of the disassembly database.

**Sources:** [plasma/lib/ui/console.py:900-901]()

---

# Page: Main Entry Point and UI

# Main Entry Point and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/visual.png](images/visual.png)
- [plasma/lib/colors.py](plasma/lib/colors.py)
- [plasma/lib/ui/utils.py](plasma/lib/ui/utils.py)
- [plasma/main.py](plasma/main.py)

</details>



This document covers PLASMA's main entry point, user interface components, and display systems. It focuses on how the application initializes, the `console_entry` function that orchestrates startup, the popup UI system for user interactions, and the color system for enhanced output display.

For detailed information about the interactive console commands and visual mode navigation, see [Interactive Console](#3.1). For core system initialization and GlobalContext setup, see [System Initialization](#4.2).

## Main Entry Point Architecture

PLASMA's main entry point is the `console_entry()` function, which serves as the central coordinator between different user interface modes and the core analysis system.

```mermaid
graph TD
    START["console_entry()"] --> GCTX["GlobalContext()"]
    GCTX --> PARSE["gctx.parse_args()"]
    PARSE --> VALIDATE{{"gctx.filename\nexists?"}}
    
    VALIDATE -->|No| DIE["die()"]
    VALIDATE -->|Yes| LOAD["gctx.load_file()"]
    
    LOAD --> LOAD_CHECK{{"Load\nSuccessful?"}}
    LOAD_CHECK -->|No| DIE
    LOAD_CHECK -->|Yes| MODE_CHECK{{"gctx.interactive_mode"}}
    
    MODE_CHECK -->|True| INTERACTIVE["Interactive Mode"]
    MODE_CHECK -->|False| BATCH["Batch Mode"]
    
    INTERACTIVE --> CONSOLE_IMPORT["from plasma.lib.ui.console import Console"]
    CONSOLE_IMPORT --> SET_INTERACTIVE["gctx.is_interactive = True"]
    SET_INTERACTIVE --> CONSOLE_START["Console(gctx)"]
    
    BATCH --> API_CREATE["gctx.api = Api(gctx, None)"]
    API_CREATE --> BATCH_OPS["Batch Operations"]
    
    BATCH_OPS --> LIST_SECTIONS{{"gctx.list_sections"}}
    BATCH_OPS --> SYMS{{"gctx.syms"}}
    BATCH_OPS --> DUMP{{"gctx.do_dump"}}
    BATCH_OPS --> DECOMPILE["Decompilation"]
    
    LIST_SECTIONS -->|True| PRINT_SECTIONS["Print Sections & Exit"]
    SYMS -->|True| PRINT_SYMS["Print Symbols & Exit"]
    DUMP -->|True| DUMP_ASM["Dump Assembly & Exit"]
    
    DECOMPILE --> GET_CONTEXT["ctx = gctx.get_addr_context(gctx.entry)"]
    GET_CONTEXT --> DECOMPILE_EXEC["ctx.decompile()"]
    DECOMPILE_EXEC --> OUTPUT_HANDLING["Handle Output & Vim Generation"]
```

Sources: [plasma/main.py:28-82]()

## Console Entry Function Flow

The `console_entry()` function implements a structured startup sequence that handles both interactive and batch processing modes.

### Initialization Sequence

| Phase | Action | Key Functions |
|-------|--------|---------------|
| 1. Context Creation | Create global context | `GlobalContext()` |
| 2. Argument Parsing | Parse command line arguments | `gctx.parse_args()` |
| 3. File Validation | Validate input file exists | Check `gctx.filename` |
| 4. File Loading | Load and parse binary file | `gctx.load_file()` |
| 5. Mode Detection | Determine interactive vs batch | Check `gctx.interactive_mode` |

### Interactive Mode Path

```python
if gctx.interactive_mode:
    from plasma.lib.ui.console import Console
    gctx.is_interactive = True
    Console(gctx)
```

The interactive mode dynamically imports the Console class and transfers control to the interactive interface system.

### Batch Mode Operations

```python
else:
    gctx.api = Api(gctx, None)
    # Handle various batch operations
    if gctx.list_sections:
        # Print sections and exit
    if gctx.syms:
        # Print symbols and exit  
    if gctx.do_dump:
        # Dump assembly and exit
    # Perform decompilation
```

Batch mode creates an API instance and executes specific operations based on command-line flags.

Sources: [plasma/main.py:28-82]()

## UI Popup System

PLASMA provides a comprehensive popup system for user interactions, implementing modal dialogs with curses-based interfaces.

```mermaid
graph TD
    POPUP_SYSTEM["UI Popup System"] --> LISTBOX["popup_listbox()"]
    POPUP_SYSTEM --> INPUTBOX["popup_inputbox()"]
    POPUP_SYSTEM --> BASIC_INPUT["inputbox()"]
    
    LISTBOX --> LISTBOX_SETUP["Setup Dimensions"]
    LISTBOX_SETUP --> LISTBOX_BORDER["Create Border Window"]
    LISTBOX_BORDER --> LISTBOX_WIDGET["Create Listbox Widget"]
    LISTBOX_WIDGET --> LISTBOX_RESULT["Return (bool, line_number)"]
    
    INPUTBOX --> INPUTBOX_SETUP["Setup Dimensions"]
    INPUTBOX_SETUP --> INPUTBOX_BORDER["Create Border Window"]
    INPUTBOX_BORDER --> INPUTBOX_CALL["Call inputbox()"]
    INPUTBOX_CALL --> INPUTBOX_RESULT["Return User Text"]
    
    BASIC_INPUT --> INLINE_ED["InlineEd Component"]
    INLINE_ED --> INLINE_SCREEN["Create curses Window"]
    INLINE_SCREEN --> INLINE_VIEW["ed.start_view()"]
    INLINE_VIEW --> INLINE_RESULT["Return ed.text"]
```

### Popup Listbox Function

The `popup_listbox()` function creates centered modal list selection dialogs:

```python
def popup_listbox(title, output, par_widget):
    h2 = par_widget.height * 3 // 4
    w2 = par_widget.width * 6 // 7
    
    x = (par_widget.width - w2) // 2 - 1
    y = (par_widget.height - h2) // 2 - 1
    
    # Create bordered window
    borders = curses.newwin(h2 + 2, w2 + 2, par_widget.y + y, par_widget.x + x)
    borders.border()
    borders.addstr(0, (w2 - len(title)) // 2, " %s " % title)
```

### Popup Input Box Function

The `popup_inputbox()` function creates text input dialogs:

```python
def popup_inputbox(title, text, par_widget):
    h2 = 1
    w2 = par_widget.width * 6 // 7
    
    x = (par_widget.width - w2) // 2 - 1 + par_widget.x
    y = (par_widget.height - h2) // 2 - 1 + par_widget.y
    
    # Create bordered input window
    borders = curses.newwin(h2 + 2, w2 + 2, y, x)
```

### Inline Editor Integration

The popup system integrates with the `InlineEd` component for text editing:

```python
def inputbox(text, x, y, w, h):
    from plasma.lib.ui.inlineed import InlineEd
    ed = InlineEd(0, 0, 0, text, 0, [])
    ed.screen = curses.newwin(h, w, y, x)
    ret = ed.start_view(ed.screen)
    return ed.text if ret else ""
```

Sources: [plasma/lib/ui/utils.py:26-83]()

## Color System Architecture

PLASMA implements a sophisticated color system for syntax highlighting and visual enhancement of disassembled output.

```mermaid
graph TD
    COLOR_SYSTEM["Color System"] --> GLOBAL_VARS["Global Variables"]
    COLOR_SYSTEM --> COLOR_FUNCS["Color Functions"]
    COLOR_SYSTEM --> ADDR_COLORS["Address Colors"]
    COLOR_SYSTEM --> SYNTAX_COLORS["Syntax Colors"]
    
    GLOBAL_VARS --> GCTX_VAR["gctx - GlobalContext"]
    GLOBAL_VARS --> CTX_VAR["ctx - Analysis Context"]
    
    COLOR_FUNCS --> COLOR_BASIC["color(text, c)"]
    COLOR_FUNCS --> COLOR_CLASS["color_class(text, c)"]
    COLOR_FUNCS --> BOLD_FUNC["bold(text)"]
    
    ADDR_COLORS --> PICK_COLOR["pick_color(addr)"]
    ADDR_COLORS --> COLOR_ADDR["color_addr(addr)"]
    ADDR_COLORS --> ADDR_NORMAL["color_addr_normal(addr)"]
    
    SYNTAX_COLORS --> COLOR_KEYWORD["color_keyword(text)"]
    SYNTAX_COLORS --> COLOR_STRING["color_string(text)"]
    SYNTAX_COLORS --> COLOR_COMMENT["color_comment(text)"]
    SYNTAX_COLORS --> COLOR_SYMBOL["color_symbol(text)"]
    SYNTAX_COLORS --> COLOR_TYPE["color_type(text)"]
    SYNTAX_COLORS --> COLOR_VAR["color_var(text)"]
    SYNTAX_COLORS --> COLOR_SECTION["color_section(text)"]
    SYNTAX_COLORS --> COLOR_RETCALL["color_retcall(text)"]
```

### Core Color Functions

| Function | Purpose | ANSI Sequence |
|----------|---------|---------------|
| `color(text, c)` | Basic color application | `\x1b[38;5;{c}m{text}\x1b[0m` |
| `color_class(text, c)` | Class-based coloring with bold support | Conditional bold formatting |
| `bold(text)` | Bold text formatting | `\x1b[1m{text}\x1b[0m` |

### Address Color Management

The system maintains dynamic address coloring through a counter-based approach:

```python
def pick_color(addr):
    if addr in ctx.addr_color:
        return
    
    if ctx.color_counter == 230:
        ctx.color_counter = 112
    else:
        ctx.color_counter += 2
    
    ctx.addr_color[addr] = ctx.color_counter
```

### Syntax Highlighting Categories

The color system provides specialized functions for different code elements:

- **Keywords**: `color_keyword()` - Control flow and language keywords
- **Strings**: `color_string()` - String literals and constants  
- **Comments**: `color_comment()` and `color_intern_comment()` - User and internal comments
- **Symbols**: `color_symbol()` - Function and variable names
- **Types**: `color_type()` - Data type indicators
- **Addresses**: `color_addr()` - Memory addresses with context-aware coloring
- **Sections**: `color_section()` - Binary section names
- **Return/Call**: `color_retcall()` - Function call and return statements

### Global Context Integration

The color system integrates with the global context through two key variables:

- `gctx`: References the `GlobalContext` instance for color enable/disable state
- `ctx`: References the current analysis context for address-specific coloring

Color output is controlled by the `gctx.color` flag, allowing color to be disabled for non-terminal output or when generating vim syntax files.

Sources: [plasma/lib/colors.py:1-108]()

## User Interface Flow Integration

The main entry point coordinates with the broader UI system through a structured flow that connects command-line arguments to appropriate interface modes.

```mermaid
graph LR
    CLI_ARGS["Command Line Arguments"] --> MAIN_ENTRY["console_entry()"]
    MAIN_ENTRY --> CONTEXT_SETUP["GlobalContext Setup"]
    
    CONTEXT_SETUP --> UI_DECISION{{"Interactive Mode?"}}
    
    UI_DECISION -->|Yes| INTERACTIVE_PATH["Interactive Path"]
    UI_DECISION -->|No| BATCH_PATH["Batch Path"]
    
    INTERACTIVE_PATH --> CONSOLE_UI["Console UI"]
    CONSOLE_UI --> VISUAL_MODE["Visual Mode Available"]
    CONSOLE_UI --> POPUP_SYSTEM_INT["Popup System"]
    CONSOLE_UI --> COLOR_SYSTEM_INT["Color System"]
    
    BATCH_PATH --> DIRECT_OUTPUT["Direct Output"]
    BATCH_PATH --> VIM_SYNTAX["Vim Syntax Generation"]
    BATCH_PATH --> COLOR_SYSTEM_BATCH["Color System"]
    
    POPUP_SYSTEM_INT --> LISTBOX_POPUPS["Listbox Popups"]
    POPUP_SYSTEM_INT --> INPUT_POPUPS["Input Popups"]
    
    COLOR_SYSTEM_INT --> SYNTAX_HIGHLIGHT["Syntax Highlighting"]
    COLOR_SYSTEM_BATCH --> CONDITIONAL_COLOR["Conditional Coloring"]
```

### Entry Point Responsibilities

The `console_entry()` function serves as the central coordinator with these key responsibilities:

1. **Argument Processing**: Parse and validate command-line arguments
2. **File Management**: Load and validate binary files
3. **Mode Selection**: Choose between interactive and batch processing
4. **UI Initialization**: Set up appropriate user interface components
5. **Context Management**: Establish global and analysis contexts
6. **Output Coordination**: Manage output formatting and color systems

### Integration Points

The main entry point integrates with several key systems:

- **GlobalContext**: Central configuration and state management
- **Api**: Programmatic interface for batch operations  
- **Console**: Interactive command-line interface
- **Color System**: Syntax highlighting and visual enhancement
- **Popup System**: Modal dialogs and user input handling

Sources: [plasma/main.py:28-82](), [plasma/lib/ui/utils.py:26-83](), [plasma/lib/colors.py:1-108]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/analyzer.py](plasma/lib/analyzer.py)
- [plasma/lib/api.py](plasma/lib/api.py)
- [plasma/lib/disassembler.py](plasma/lib/disassembler.py)
- [plasma/lib/output.py](plasma/lib/output.py)
- [tests/analyzer/arrays.py](tests/analyzer/arrays.py)

</details>



This document describes PLASMA's internal architecture, focusing on the core system components and how they interact to provide disassembly and analysis capabilities. This covers the fundamental building blocks including the analysis engine, API layer, disassembler integration, and output systems.

For information about user interfaces and entry points, see [User Guide](#3). For architecture-specific implementations, see [Architecture Support](#5). For database and memory management details, see [Database and Memory Management](#4.3).

## System Overview

PLASMA follows a layered architecture with clear separation between analysis, API, disassembly, and output concerns. The system is built around a background analysis thread that communicates through message queues with the main API layer.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Core System Layer"
        GCTX["GlobalContext<br/>gctx"]
        API["Api<br/>plasma.lib.api.Api"]
        ANALYZER["Analyzer<br/>plasma.lib.analyzer.Analyzer"]
        DB["Database<br/>gctx.db"]
    end
    
    subgraph "Disassembly Layer"
        DIS["Disassembler<br/>plasma.lib.disassembler.Disassembler"]
        BINARY["Binary<br/>fileformat.binary"]
        MEM["Memory<br/>plasma.lib.memory.Memory"]
    end
    
    subgraph "Output Layer"
        OUTPUT["OutputAbs<br/>plasma.lib.output.OutputAbs"]
        ARCH_OUTPUT["Architecture Output<br/>arch.*.output"]
    end
    
    subgraph "Analysis Layer"
        ARCH_ANALYZER["Architecture Analyzer<br/>arch.*.analyzer"]
        CAPSTONE["Capstone Engine<br/>self.md"]
    end
    
    GCTX --> API
    GCTX --> ANALYZER
    GCTX --> DIS
    GCTX --> DB
    
    API --> ANALYZER
    ANALYZER --> DIS
    ANALYZER --> ARCH_ANALYZER
    
    DIS --> BINARY
    DIS --> MEM
    DIS --> CAPSTONE
    
    API --> OUTPUT
    OUTPUT --> ARCH_OUTPUT
    
    ARCH_ANALYZER --> CAPSTONE
```

**Sources:** [plasma/lib/analyzer.py:30-58](), [plasma/lib/api.py:34-44](), [plasma/lib/disassembler.py:34-130](), [plasma/lib/output.py:30-50]()

## Core Classes and Responsibilities

### Analyzer Thread

The `Analyzer` class is the heart of PLASMA's analysis engine, running as a background thread that processes analysis requests through a message queue.

```mermaid
graph LR
    subgraph "Analyzer Class Structure"
        ANALYZER_INIT["init()<br/>Queue setup"]
        ANALYZER_SET["set(gctx, arch_analyzer)<br/>Context binding"]
        ANALYZER_RUN["run()<br/>Message processing"]
        ANALYZER_FLOW["analyze_flow()<br/>Control flow analysis"]
    end
    
    subgraph "Message Queue System"
        MSG_QUEUE["self.msg<br/>Queue()"]
        PENDING["self.pending<br/>set()"]
        WAIT_QUEUE["queue_response<br/>Queue()"]
    end
    
    subgraph "Analysis Methods"
        FLOW_ANALYSIS["analyze_flow()"]
        IMM_ANALYSIS["analyze_imm()"]
        PROLOG_CHECK["has_prolog()"]
        CODE_CHECK["first_inst_are_code()"]
    end
    
    ANALYZER_RUN --> MSG_QUEUE
    MSG_QUEUE --> FLOW_ANALYSIS
    FLOW_ANALYSIS --> IMM_ANALYSIS
    FLOW_ANALYSIS --> PROLOG_CHECK
    FLOW_ANALYSIS --> CODE_CHECK
    
    PENDING --> FLOW_ANALYSIS
    WAIT_QUEUE --> ANALYZER_RUN
```

Key responsibilities:
- **Message Processing**: Handles analysis requests via `self.msg` queue [plasma/lib/analyzer.py:79-110]()
- **Flow Analysis**: Performs control flow analysis in `analyze_flow()` [plasma/lib/analyzer.py:486-571]()
- **Immediate Analysis**: Analyzes immediate values for addresses in `analyze_imm()` [plasma/lib/analyzer.py:282-344]()
- **Function Detection**: Detects function prologs and code patterns [plasma/lib/analyzer.py:240-270]()

**Sources:** [plasma/lib/analyzer.py:30-810]()

### API Layer

The `Api` class provides the main interface for interacting with PLASMA's analysis capabilities, abstracting the complexity of the underlying systems.

```mermaid
graph TB
    subgraph "Api Class Methods"
        API_INIT["__init__(gctx, analyzer)"]
        API_CONTROL["Analysis Control"]
        API_DATA["Data Definition"]
        API_SYMBOL["Symbol Management"]
        API_READ["Data Reading"]
    end
    
    subgraph "Analysis Control Methods"
        SET_CODE["set_code(ad)"]
        SET_FUNC["set_function(ad)"]
        UNDEFINE["undefine(ad)"]
    end
    
    subgraph "Data Definition Methods"
        SET_BYTE["set_byte(ad)"]
        SET_WORD["set_word(ad)"]
        SET_OFFSET["set_offset(ad, ty)"]
        SET_ARRAY["set_array(ad, nb_entries, entry_type)"]
        SET_ASCII["set_ascii(ad)"]
    end
    
    subgraph "Symbol Management Methods"
        ADD_SYM["add_symbol(ad, name)"]
        RM_SYM["rm_symbol(ad)"]
        GET_SYM["get_symbol(ad)"]
        GET_ADDR["get_addr_from_symbol(name)"]
    end
    
    API_CONTROL --> SET_CODE
    API_CONTROL --> SET_FUNC
    API_CONTROL --> UNDEFINE
    
    API_DATA --> SET_BYTE
    API_DATA --> SET_WORD
    API_DATA --> SET_OFFSET
    API_DATA --> SET_ARRAY
    API_DATA --> SET_ASCII
    
    API_SYMBOL --> ADD_SYM
    API_SYMBOL --> RM_SYM
    API_SYMBOL --> GET_SYM
    API_SYMBOL --> GET_ADDR
```

Key features:
- **Synchronous Interface**: Provides synchronous wrappers around asynchronous analysis [plasma/lib/api.py:136-152]()
- **Data Type Management**: Handles different data types (bytes, words, offsets, arrays) [plasma/lib/api.py:158-313]()
- **Symbol Management**: Manages symbol table operations [plasma/lib/api.py:470-514]()
- **Cross-Reference Tracking**: Maintains xref relationships [plasma/lib/api.py:579-613]()

**Sources:** [plasma/lib/api.py:34-792]()

### Disassembler Integration

The `Disassembler` class manages Capstone integration and provides the core disassembly functionality.

```mermaid
graph TB
    subgraph "Disassembler Components"
        DIS_INIT["__init__()<br/>Capstone setup"]
        DIS_BINARY["Binary Management"]
        DIS_CACHE["Instruction Cache"]
        DIS_GRAPH["Graph Generation"]
    end
    
    subgraph "Binary Management"
        LOAD_BINARY["instanciate_binary()"]
        LOAD_SYMBOLS["load_symbols()"]
        DETECT_ARCH["Architecture Detection"]
    end
    
    subgraph "Instruction Processing"
        LAZY_DISASM["lazy_disasm(ad)"]
        CAPSTONE_CACHE["self.capstone_inst"]
        CAPSTONE_ENGINE["self.md"]
    end
    
    subgraph "Graph Generation"
        GET_GRAPH["get_graph(entry)"]
        FLOW_GRAPH["Control Flow Graph"]
        BLOCK_ANALYSIS["Block Analysis"]
    end
    
    DIS_INIT --> LOAD_BINARY
    DIS_INIT --> DETECT_ARCH
    DIS_INIT --> CAPSTONE_ENGINE
    
    DIS_BINARY --> LOAD_SYMBOLS
    
    DIS_CACHE --> LAZY_DISASM
    DIS_CACHE --> CAPSTONE_CACHE
    
    DIS_GRAPH --> GET_GRAPH
    GET_GRAPH --> FLOW_GRAPH
    GET_GRAPH --> BLOCK_ANALYSIS
```

Key features:
- **Architecture Detection**: Automatically detects binary architecture [plasma/lib/disassembler.py:131-155]()
- **Lazy Disassembly**: Caches instructions with `lazy_disasm()` [plasma/lib/disassembler.py:661-692]()
- **Graph Generation**: Builds control flow graphs in `get_graph()` [plasma/lib/disassembler.py:710-850]()
- **Multi-Architecture Support**: Supports x86, ARM, and MIPS [plasma/lib/disassembler.py:38-82]()

**Sources:** [plasma/lib/disassembler.py:34-851]()

## Communication Patterns

### Message Queue System

PLASMA uses a message-based architecture for communication between the API layer and the analysis engine.

```mermaid
sequenceDiagram
    participant API as "Api"
    participant QUEUE as "analyzer.msg<br/>Queue"
    participant ANALYZER as "Analyzer Thread"
    participant WAIT as "queue_response<br/>Queue"
    
    API->>QUEUE: put((ad, entry_is_func, force, add_if_code, wait_queue))
    ANALYZER->>QUEUE: get() - blocking
    ANALYZER->>ANALYZER: analyze_flow(ad, ...)
    ANALYZER->>WAIT: put(1) - completion signal
    API->>WAIT: get() - blocking wait
    API-->>API: return to caller
```

Message format: `(ad, entry_is_func, force, add_if_code, queue_response)` [plasma/lib/analyzer.py:86-91]()

Special control messages:
- `"exit"`: Terminates analyzer thread [plasma/lib/analyzer.py:94-95]()
- `"pass_scan_mem"`: Triggers memory scanning pass [plasma/lib/analyzer.py:97-105]()

**Sources:** [plasma/lib/analyzer.py:79-110](), [plasma/lib/api.py:136-152]()

### Data Flow Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        BINARY_INPUT["Binary File"]
        SECTION_PARSE["Section Parsing"]
        SYMBOL_LOAD["Symbol Loading"]
    end
    
    subgraph "Analysis Pipeline"
        ENTRY_ANALYSIS["Entry Point Analysis"]
        FLOW_ANALYSIS["Control Flow Analysis"]
        FUNC_DETECTION["Function Detection"]
        DATA_ANALYSIS["Data Analysis"]
    end
    
    subgraph "Storage Layer"
        MEMORY["Memory Map"]
        DATABASE["Symbol Database"]
        XREFS["Cross References"]
        FUNCTIONS["Function Table"]
    end
    
    subgraph "Output Generation"
        AST_GEN["AST Generation"]
        OUTPUT_FORMAT["Output Formatting"]
        DISPLAY["Display/Export"]
    end
    
    BINARY_INPUT --> SECTION_PARSE
    SECTION_PARSE --> SYMBOL_LOAD
    
    SYMBOL_LOAD --> ENTRY_ANALYSIS
    ENTRY_ANALYSIS --> FLOW_ANALYSIS
    FLOW_ANALYSIS --> FUNC_DETECTION
    FLOW_ANALYSIS --> DATA_ANALYSIS
    
    FUNC_DETECTION --> MEMORY
    DATA_ANALYSIS --> DATABASE
    FLOW_ANALYSIS --> XREFS
    FUNC_DETECTION --> FUNCTIONS
    
    MEMORY --> AST_GEN
    DATABASE --> OUTPUT_FORMAT
    XREFS --> OUTPUT_FORMAT
    FUNCTIONS --> AST_GEN
    
    AST_GEN --> DISPLAY
    OUTPUT_FORMAT --> DISPLAY
```

**Sources:** [plasma/lib/analyzer.py:181-270](), [plasma/lib/disassembler.py:157-179](), [plasma/lib/output.py:30-50]()

## Threading Model

PLASMA employs a multi-threaded architecture with the main thread handling user interaction and a background thread performing analysis.

### Thread Roles and Synchronization

```mermaid
graph TB
    subgraph "Main Thread"
        MAIN_UI["User Interface"]
        MAIN_API["API Calls"]
        MAIN_WAIT["Queue Synchronization"]
    end
    
    subgraph "Analyzer Thread"
        BG_LOOP["Message Loop"]
        BG_ANALYSIS["Flow Analysis"]
        BG_DETECTION["Function Detection"]
        BG_MEMORY["Memory Scanning"]
    end
    
    subgraph "Synchronization"
        MSG_QUEUE["analyzer.msg<br/>Queue()"]
        RESPONSE_QUEUE["queue_response<br/>Queue()"]
        PENDING_SET["self.pending<br/>set()"]
    end
    
    MAIN_UI --> MAIN_API
    MAIN_API --> MSG_QUEUE
    MSG_QUEUE --> BG_LOOP
    
    BG_LOOP --> BG_ANALYSIS
    BG_LOOP --> BG_DETECTION
    BG_LOOP --> BG_MEMORY
    
    BG_ANALYSIS --> RESPONSE_QUEUE
    RESPONSE_QUEUE --> MAIN_WAIT
    MAIN_WAIT --> MAIN_API
    
    BG_ANALYSIS --> PENDING_SET
    PENDING_SET --> BG_ANALYSIS
```

Key synchronization mechanisms:
- **Message Queue**: Thread-safe communication via `Queue()` [plasma/lib/analyzer.py:33]()
- **Response Queue**: Synchronous API calls use response queues [plasma/lib/api.py:42]()
- **Pending Set**: Prevents recursive analysis with `self.pending` [plasma/lib/analyzer.py:34]()

**Sources:** [plasma/lib/analyzer.py:30-40](), [plasma/lib/analyzer.py:79-110](), [plasma/lib/api.py:136-152]()

## Output System Architecture

The output system provides formatted display of analysis results through an abstract base class with architecture-specific implementations.

### Output Class Hierarchy

```mermaid
graph TB
    subgraph "Output System"
        OUTPUT_ABS["OutputAbs<br/>plasma.lib.output.OutputAbs"]
        ARCH_OUTPUT["Architecture Output<br/>arch.*.output.Output"]
        TOKENS["Token System"]
        FORMATTING["Formatting Methods"]
    end
    
    subgraph "Token Management"
        TOKEN_LINES["self.token_lines[]<br/>[(string, color, is_bold)]"]
        LINES["self.lines[]<br/>Complete strings"]
        LINE_ADDR["self.line_addr{}<br/>line -> address"]
        ADDR_LINE["self.addr_line{}<br/>address -> line"]
    end
    
    subgraph "Formatting Methods"
        ADD_METHODS["_add(), _comment(), _error()"]
        LABEL_METHODS["_label(), _address(), _symbol()"]
        DATA_METHODS["_word(), _string(), _imm()"]
        LAYOUT_METHODS["_tabs(), _new_line(), _pad_width()"]
    end
    
    OUTPUT_ABS --> TOKEN_LINES
    OUTPUT_ABS --> LINES
    OUTPUT_ABS --> LINE_ADDR
    OUTPUT_ABS --> ADDR_LINE
    
    OUTPUT_ABS --> ADD_METHODS
    OUTPUT_ABS --> LABEL_METHODS
    OUTPUT_ABS --> DATA_METHODS
    OUTPUT_ABS --> LAYOUT_METHODS
    
    ARCH_OUTPUT --> OUTPUT_ABS
```

Key features:
- **Token-Based Rendering**: Separates content from formatting [plasma/lib/output.py:32-36]()
- **Address Mapping**: Maintains bidirectional address-to-line mapping [plasma/lib/output.py:34-35]()
- **Colored Output**: Supports syntax highlighting with color tokens [plasma/lib/output.py:78-178]()
- **Architecture Extensibility**: Abstract methods for architecture-specific formatting [plasma/lib/output.py:795-805]()

**Sources:** [plasma/lib/output.py:30-806]()

---

# Page: Analysis Engine and API

# Analysis Engine and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/analyzer.py](plasma/lib/analyzer.py)
- [plasma/lib/api.py](plasma/lib/api.py)
- [plasma/lib/disassembler.py](plasma/lib/disassembler.py)
- [plasma/lib/output.py](plasma/lib/output.py)
- [tests/analyzer/arrays.py](tests/analyzer/arrays.py)

</details>



This document covers PLASMA's core analysis engine, API layer, disassembler integration, and output formatting system. These components form the computational backbone that transforms binary code into human-readable pseudo-C output through automated analysis and formatting.

For information about system initialization and database management, see [System Initialization](#4.2) and [Database and Memory Management](#4.3). For architecture-specific processing details, see [Architecture Support](#5).

## Core Components Overview

The analysis engine and API system consists of four primary components that work together to analyze binary code and generate formatted output:

```mermaid
graph TB
    subgraph "Analysis Engine Core"
        Analyzer["Analyzer<br/>(threading.Thread)"]
        Queue["msg: Queue<br/>Message Processing"]
        Pending["pending: set<br/>Recursion Prevention"]
    end
    
    subgraph "API Layer"
        Api["Api<br/>High-level Operations"]
        QueueWait["__queue_wait: Queue<br/>Synchronous Operations"]
    end
    
    subgraph "Disassembler Integration"
        Disassembler["Disassembler<br/>Capstone Integration"]
        CapstoneInst["capstone_inst: dict<br/>Instruction Cache"]
        LazyDisasm["lazy_disasm()<br/>On-demand Disassembly"]
    end
    
    subgraph "Output Generation"
        OutputAbs["OutputAbs<br/>Base Output Class"]
        TokenLines["token_lines: list<br/>Colored Tokens"]
        Lines["lines: list<br/>Raw Text Lines"]
    end
    
    Api --> Analyzer
    Api --> QueueWait
    Analyzer --> Queue
    Analyzer --> Pending
    Disassembler --> CapstoneInst
    Disassembler --> LazyDisasm
    OutputAbs --> TokenLines
    OutputAbs --> Lines
    
    Analyzer --> Disassembler
    Api --> OutputAbs
```

Sources: [plasma/lib/analyzer.py:30-39](), [plasma/lib/api.py:34-45](), [plasma/lib/disassembler.py:34-69](), [plasma/lib/output.py:30-54]()

## Analysis Engine Threading Architecture

The `Analyzer` class operates as a background thread that processes analysis requests asynchronously. It maintains state for recursive analysis prevention and handles different types of analysis operations.

```mermaid
graph LR
    subgraph "Main Thread"
        APICall["API Method Call<br/>set_function(), set_code()"]
        QueuePut["msg.put((ad, entry_is_func, force, add_if_code, queue_response))"]
        QueueWaitGet["queue_wait.get()<br/>Wait for Completion"]
    end
    
    subgraph "Analyzer Thread"
        MsgGet["msg.get()<br/>Receive Request"]
        AnalyzeFlow["analyze_flow()<br/>Control Flow Analysis"]
        QueueResponse["queue_response.put(1)<br/>Signal Completion"]
    end
    
    subgraph "Analysis State"
        PendingSet["pending: set<br/>Addresses Being Analyzed"]
        RunningSecondPass["running_second_pass: bool<br/>Memory Scanning State"]
        SecondPassDone["second_pass_done: bool<br/>Completion Flag"]
    end
    
    APICall --> QueuePut
    QueuePut --> MsgGet
    MsgGet --> AnalyzeFlow
    AnalyzeFlow --> PendingSet
    AnalyzeFlow --> QueueResponse
    QueueResponse --> QueueWaitGet
```

Sources: [plasma/lib/analyzer.py:79-110](), [plasma/lib/analyzer.py:30-39](), [plasma/lib/api.py:136-152]()

### Message Queue Processing

The analyzer processes different message types through its main `run()` loop:

| Message Type | Purpose | Parameters |
|--------------|---------|------------|
| `tuple` | Analysis request | `(ad, entry_is_func, force, add_if_code, queue_response)` |
| `"exit"` | Thread termination | None |
| `"pass_scan_mem"` | Memory scanning pass | None |
| `"rename_entry_point"` | Entry point analysis | None |

Sources: [plasma/lib/analyzer.py:79-110]()

## API Layer Operations

The `Api` class provides high-level operations that abstract the complexity of the underlying analysis engine. It coordinates between the analyzer thread, database, and memory management systems.

### Core API Methods

```mermaid
graph TB
    subgraph "Code Analysis Operations"
        SetFunction["set_function(ad)<br/>Define and Analyze Function"]
        SetCode["set_code(ad)<br/>Create Instructions"]
        AnalyzeFlow["analyze_flow()<br/>Control Flow Analysis"]
    end
    
    subgraph "Data Definition Operations"
        SetByte["set_byte(ad)<br/>Define Byte"]
        SetWord["set_word(ad)<br/>Define Word (2 bytes)"]
        SetDword["set_dword(ad)<br/>Define Double Word (4 bytes)"]
        SetQword["set_qword(ad)<br/>Define Quad Word (8 bytes)"]
        SetAscii["set_ascii(ad)<br/>Define ASCII String"]
        SetOffset["set_offset(ad, ty)<br/>Define Address Offset"]
        SetArray["set_array(ad, nb_entries, entry_type)<br/>Define Array"]
    end
    
    subgraph "Symbol Management"
        AddSymbol["add_symbol(ad, name)<br/>Create Symbol"]
        RmSymbol["rm_symbol(ad)<br/>Remove Symbol"]
        GetSymbol["get_symbol(ad)<br/>Retrieve Symbol"]
        GetAddrFromSymbol["get_addr_from_symbol(name)<br/>Symbol to Address"]
    end
    
    subgraph "Cross-Reference Management"
        AddXref["add_xref(from_ad, to_ad)<br/>Create Cross-Reference"]
        RmXref["rm_xref(from_ad, to_ad)<br/>Remove Cross-Reference"]
        Xrefsto["xrefsto(ad)<br/>Get References To Address"]
    end
    
    SetFunction --> AnalyzeFlow
    SetCode --> AnalyzeFlow
    AddSymbol --> SetFunction
    SetOffset --> AddXref
```

Sources: [plasma/lib/api.py:128-153](), [plasma/lib/api.py:158-284](), [plasma/lib/api.py:470-514](), [plasma/lib/api.py:579-614]()

### Synchronous Operation Pattern

API operations use a queue-based synchronization pattern to coordinate with the background analyzer thread:

```python
# Pattern used in API methods like set_function()
self.__analyzer.msg.put((ad, True, True, False, self.__queue_wait))
self.__queue_wait.get()  # Wait for completion
```

Sources: [plasma/lib/api.py:150-152]()

## Control Flow Analysis Process

The `analyze_flow()` method in the `Analyzer` class performs comprehensive control flow analysis to understand program structure and create functions or code blocks.

```mermaid
graph TD
    subgraph "Analysis Entry"
        Entry["analyze_flow(entry, entry_is_func, force, add_if_code)"]
        PendingCheck["Check if entry in pending set"]
        CreateFuncObj["Create function object if entry_is_func"]
    end
    
    subgraph "Flow Analysis Loop"
        StackPop["stack.pop() -> (regsctx, ad)"]
        Disasm["disasm(ad) -> instruction"]
        InnerCode["inner_code[ad] = inst"]
        AnalyzeInst["Analyze instruction type"]
    end
    
    subgraph "Instruction Types"
        RetInst["Return Instruction<br/>Mark return found"]
        UncondJump["Unconditional Jump<br/>Follow target or jump table"]
        CondJump["Conditional Jump<br/>Follow both branches"]
        CallInst["Call Instruction<br/>Analyze target function"]
        OtherInst["Other Instruction<br/>Continue to next"]
    end
    
    subgraph "Analysis Results"
        AddAnalyzedCode["__add_analyzed_code()<br/>Store in database"]
        UpdateFunction["Update function object<br/>Set flags and frame size"]
    end
    
    Entry --> PendingCheck
    PendingCheck --> CreateFuncObj
    CreateFuncObj --> StackPop
    StackPop --> Disasm
    Disasm --> InnerCode
    InnerCode --> AnalyzeInst
    
    AnalyzeInst --> RetInst
    AnalyzeInst --> UncondJump
    AnalyzeInst --> CondJump
    AnalyzeInst --> CallInst
    AnalyzeInst --> OtherInst
    
    RetInst --> AddAnalyzedCode
    UncondJump --> StackPop
    CondJump --> StackPop
    CallInst --> StackPop
    OtherInst --> StackPop
    
    AddAnalyzedCode --> UpdateFunction
```

Sources: [plasma/lib/analyzer.py:486-572](), [plasma/lib/analyzer.py:576-811]()

### Function Object Structure

Functions are represented as arrays with specific indices defined in constants:

| Index | Constant | Purpose |
|-------|----------|---------|
| 0 | `FUNC_END` | Function end address |
| 1 | `FUNC_FLAGS` | Function flags (noreturn, stdcall, etc.) |
| 2 | `FUNC_VARS` | Stack variables dictionary |
| 3 | `FUNC_ID` | Unique function identifier |
| 4 | `FUNC_INST_VARS_OFF` | Instruction variable offsets |
| 5 | `FUNC_FRAME_SIZE` | Stack frame size |
| 6 | `FUNC_ARGS_RESTORE` | Arguments restore count |

Sources: [plasma/lib/analyzer.py:535-544]()

## Disassembler Integration

The `Disassembler` class integrates with the Capstone disassembly engine to provide on-demand instruction decoding with caching for performance optimization.

```mermaid
graph LR
    subgraph "Capstone Integration"
        CapstoneCs["capstone.Cs<br/>Disassembly Engine"]
        ArchLookup["arch_lookup: dict<br/>Architecture Mapping"]
        ModeLookup["mode_lookup: dict<br/>Mode Configuration"]
    end
    
    subgraph "Instruction Caching"
        CapstoneInstCache["capstone_inst: dict<br/>Instruction Cache"]
        LazyDisasmMethod["lazy_disasm(ad)<br/>Cached Disassembly"]
        CacheSize["CAPSTONE_CACHE_SIZE<br/>Cache Limit"]
    end
    
    subgraph "Architecture Detection"
        Binary["binary.arch<br/>Architecture String"]
        WordSize["wordsize: int<br/>Word Size Mapping"]
        IsMips["is_mips: bool"]
        IsX86["is_x86: bool"]
        IsArm["is_arm: bool"]
    end
    
    Binary --> ArchLookup
    ArchLookup --> CapstoneCs
    Binary --> WordSize
    LazyDisasmMethod --> CapstoneInstCache
    CapstoneInstCache --> CacheSize
```

Sources: [plasma/lib/disassembler.py:35-128](), [plasma/lib/disassembler.py:661-693]()

### Lazy Disassembly Process

The `lazy_disasm()` method implements efficient instruction decoding with block-based caching:

1. **Cache Check**: Return cached instruction if available
2. **Cache Management**: Clear cache if size exceeds `CAPSTONE_CACHE_SIZE`
3. **Block Disassembly**: Disassemble 128-byte blocks for efficiency
4. **Cache Population**: Store multiple instructions from the block

Sources: [plasma/lib/disassembler.py:661-693]()

## Output Formatting System

The `OutputAbs` class provides the foundation for generating formatted assembly and pseudo-C output with syntax highlighting support.

```mermaid
graph TB
    subgraph "Output Structure"
        TokenLines["token_lines: list<br/>[(string, color, is_bold)]"]
        Lines["lines: list<br/>Raw text strings"]
        LineAddr["line_addr: dict<br/>line -> address mapping"]
        AddrLine["addr_line: dict<br/>address -> line mapping"]
    end
    
    subgraph "Formatting Methods"
        Add["_add(string)<br/>Add uncolored text"]
        Comment["_comment(string)<br/>Add comment with color"]
        Address["_address(addr)<br/>Add address with color"]
        Label["_label(ad)<br/>Add symbol label"]
        Variable["_variable(string)<br/>Add variable name"]
        Keyword["_keyword(string)<br/>Add keyword"]
    end
    
    subgraph "Output Generation"
        AsmInst["_asm_inst(i, tab)<br/>Format assembly instruction"]
        Ast["_ast(entry, ast)<br/>Format pseudo-C AST"]
        Print["print()<br/>Output with colors"]
        JoinLines["join_lines()<br/>Concatenate tokens"]
    end
    
    TokenLines --> Add
    TokenLines --> Comment
    TokenLines --> Address
    TokenLines --> Label
    
    Add --> AsmInst
    Comment --> AsmInst
    Address --> AsmInst
    
    AsmInst --> Print
    Ast --> Print
    Print --> JoinLines
```

Sources: [plasma/lib/output.py:30-54](), [plasma/lib/output.py:74-83](), [plasma/lib/output.py:695-806]()

### Color Token System

Output formatting uses a token-based system where each piece of text is associated with color and formatting information:

| Method | Purpose | Color Constant |
|--------|---------|----------------|
| `_comment()` | Comments and annotations | `COLOR_COMMENT` |
| `_address()` | Memory addresses | `COLOR_ADDR` |
| `_variable()` | Variable names | `COLOR_VAR` |
| `_keyword()` | Language keywords | `COLOR_KEYWORD` |
| `_string()` | String literals | `COLOR_STRING` |
| `_section()` | Section names | `COLOR_SECTION` |

Sources: [plasma/lib/output.py:97-174]()

## Memory Scanning and Analysis Passes

The analyzer performs multiple passes to detect different types of data and code patterns in the binary:

```mermaid
graph TD
    subgraph "Second Pass Analysis"
        PassScanMem["pass_scan_mem message"]
        DetectUnkData["pass_detect_unk_data()<br/>Scan non-executable sections"]
        DetectFunctions["pass_detect_functions()<br/>Scan executable sections"]
    end
    
    subgraph "Unknown Data Detection"
        IterSections["Iterate non-executable sections"]
        CheckAddress["Check if value is address"]
        CheckString["Check if data is string"]
        AddXrefData["Add cross-references and data types"]
    end
    
    subgraph "Function Detection"
        IterExecSections["Iterate executable sections"]
        HasProlog["has_prolog(ad)<br/>Check function prolog"]
        AnalyzeFlowDirect["Direct analyze_flow() call"]
    end
    
    PassScanMem --> DetectUnkData
    DetectUnkData --> DetectFunctions
    
    DetectUnkData --> IterSections
    IterSections --> CheckAddress
    IterSections --> CheckString
    CheckAddress --> AddXrefData
    CheckString --> AddXrefData
    
    DetectFunctions --> IterExecSections
    IterExecSections --> HasProlog
    HasProlog --> AnalyzeFlowDirect
```

Sources: [plasma/lib/analyzer.py:97-106](), [plasma/lib/analyzer.py:181-238](), [plasma/lib/analyzer.py:240-270]()

## Jump Table Analysis

The analyzer includes sophisticated jump table detection and analysis capabilities for handling switch statements and computed jumps:

```mermaid
graph LR
    subgraph "Jump Table Detection"
        AutoJumpTable["auto_jump_table(i, inner_code)"]
        SearchJmptableAddr["ARCH_UTILS.search_jmptable_addr()"]
        ReadTableEntries["Read consecutive address entries"]
    end
    
    subgraph "Table Creation"
        CreateJmptable["api.create_jmptable()"]
        SetArray["Set table as offset array"]
        AddSymbol["Add table symbol"]
        AddComments["Add case comments"]
    end
    
    subgraph "Analysis Integration"
        JmptablesDict["jmptables[inst_addr]"]
        JmptableObj["Jmptable(inst_addr, table_addr, table, name)"]
        AnalyzeTargets["Analyze all jump targets"]
    end
    
    AutoJumpTable --> SearchJmptableAddr
    SearchJmptableAddr --> ReadTableEntries
    ReadTableEntries --> CreateJmptable
    CreateJmptable --> SetArray
    CreateJmptable --> AddSymbol
    CreateJmptable --> AddComments
    AddComments --> JmptablesDict
    JmptablesDict --> JmptableObj
    JmptableObj --> AnalyzeTargets
```

Sources: [plasma/lib/analyzer.py:436-471](), [plasma/lib/api.py:516-577](), [plasma/lib/api.py:26-32]()

This comprehensive analysis engine and API system provides the foundation for PLASMA's binary analysis capabilities, enabling automated code analysis, symbol management, and formatted output generation through a robust threading architecture and well-defined interfaces.

---

# Page: System Initialization

# System Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/invcond.png](images/invcond.png)
- [plasma/lib/__init__.py](plasma/lib/__init__.py)
- [plasma/lib/ast.py](plasma/lib/ast.py)
- [plasma/lib/generate_ast.py](plasma/lib/generate_ast.py)
- [plasma/lib/graph.py](plasma/lib/graph.py)
- [tests/gotoinloop20_2_nestedloop7.bin](tests/gotoinloop20_2_nestedloop7.bin)
- [tests/gotoinloop20_nestedloop7.bin](tests/gotoinloop20_nestedloop7.bin)
- [tests/gotoinloop20_nestedloop7.c](tests/gotoinloop20_nestedloop7.c)

</details>



## Purpose and Scope

This document covers PLASMA's system initialization process, including the setup of global context, address context creation, graph construction, and AST generation. These components work together to transform binary files into analyzable data structures that enable pseudo-C code generation.

For information about the analysis engine and API that operates on these initialized structures, see [Analysis Engine and API](#4.1). For details about file format loading that occurs during initialization, see [File Format Support](#4.4).

## GlobalContext Initialization

The `GlobalContext` class serves as the central coordination point for PLASMA's initialization and configuration. It manages command-line arguments, file loading, and the creation of core system objects.

### Configuration and Argument Parsing

The initialization process begins with command-line argument parsing and configuration setup:

```mermaid
graph TD
    Start["System Start"] --> ParseArgs["parse_args()"]
    ParseArgs --> SetConfig["Set Configuration Options"]
    SetConfig --> LoadFile["load_file()"]
    LoadFile --> CreateDis["Create Disassembler"]
    CreateDis --> LoadArch["Load Architecture Module"]
    LoadArch --> Ready["System Ready"]
    
    SetConfig --> Color["color: bool"]
    SetConfig --> Interactive["interactive_mode: bool"] 
    SetConfig --> Debug["debug: bool"]
    SetConfig --> AutoAnalyzer["autoanalyzer: bool"]
```

The `GlobalContext` constructor establishes global references and default settings, while `parse_args()` processes command-line options to configure analysis behavior.

Sources: [plasma/lib/__init__.py:37-81](), [plasma/lib/__init__.py:82-161]()

### Core Object Creation

During file loading, the `GlobalContext` creates essential system components:

```mermaid
graph LR
    GlobalContext --> Database["db: Database"]
    GlobalContext --> Disassembler["dis: Disassembler"] 
    GlobalContext --> ArchModule["libarch: module"]
    GlobalContext --> API["api: Api"]
    
    Database --> LoadDB["Load from .db file"]
    Disassembler --> InitCapstone["Initialize Capstone"]
    ArchModule --> LoadArchSpecific["Load x86/ARM/MIPS module"]
```

The `load_file()` method orchestrates this process, handling database persistence, disassembler initialization, and architecture-specific module loading.

Sources: [plasma/lib/__init__.py:170-228]()

## Address Context Creation

The `AddrContext` class represents a specific disassembly context for analyzing code at a particular address. It bridges the global system state with address-specific analysis.

### Entry Point Resolution

Address contexts resolve entry points through multiple strategies:

```mermaid
graph TD
    InitAddr["init_address()"] --> CheckType{"Entry Type?"}
    CheckType -->|"Integer"| UseDirectly["Use address directly"]
    CheckType -->|"'EP'"| GetEntryPoint["binary.get_entry_point()"]
    CheckType -->|"None"| FindMain["Look for main/_main"]
    CheckType -->|"Hex String"| ParseHex["Parse hex address"]
    CheckType -->|"Symbol"| LookupSymbol["Lookup in symbols/demangled"]
    
    FindMain --> CheckSymbols["Check db.symbols"]
    CheckSymbols --> CheckDemangled["Check db.demangled"]
    LookupSymbol --> CheckDemangled
```

The resolution process ensures that analysis can begin from user-specified entry points, binary entry points, or common function names.

Sources: [plasma/lib/__init__.py:265-318]()

## Graph Construction

The `Graph` class constructs control flow graphs from disassembled instructions, providing the foundation for analysis and AST generation.

### Graph Building and Simplification

```mermaid
graph TB
    NewNode["new_node()"] --> AddInst["Add instruction block"]
    AddInst --> SetLinks["Set link_out/link_in"]
    SetLinks --> Simplify["simplify()"]
    
    Simplify --> MergeBlocks["Merge consecutive blocks"]
    MergeBlocks --> UpdateLinks["Update link references"]
    UpdateLinks --> OptimizedGraph["Optimized Graph"]
    
    OptimizedGraph --> LoopDetection["loop_detection()"]
    LoopDetection --> FindLoops["Find loop structures"]
    FindLoops --> MarkInfinite["Mark infinite loops"]
```

The simplification process consolidates instruction blocks that have single predecessors and successors, reducing graph complexity while preserving control flow semantics.

Sources: [plasma/lib/graph.py:89-155](), [plasma/lib/graph.py:723-794]()

### Loop Detection and Analysis

The graph performs sophisticated loop detection to identify control structures:

```mermaid
graph LR
    Explore["__explore()"] --> DetectLoops["__try_find_loops()"]
    DetectLoops --> MarkFalse["__search_false_loops()"]
    MarkFalse --> UpdateDeps["Update loop dependencies"]
    
    subgraph "Loop Types"
        RealLoops["loops_all: real loops"]
        FalseLoops["false_loops: artifacts"]
        InfiniteLoops["infinite_loop: no exits"]
    end
    
    UpdateDeps --> RealLoops
    UpdateDeps --> FalseLoops
    UpdateDeps --> InfiniteLoops
```

This analysis distinguishes between genuine loops and false positives created by complex control flow, enabling accurate decompilation.

Sources: [plasma/lib/graph.py:458-510](), [plasma/lib/graph.py:579-633]()

## AST Generation

The `generate_ast()` function transforms control flow graphs into Abstract Syntax Trees suitable for pseudo-C generation.

### AST Construction Process

```mermaid
graph TD
    GenAST["generate_ast()"] --> InitStack["Initialize processing stack"]
    InitStack --> ProcessNodes["Process graph nodes"]
    ProcessNodes --> CheckLoop{"In Loop?"}
    
    CheckLoop -->|"Yes"| LoopAST["Create Ast_Loop"]
    CheckLoop -->|"No"| CheckBranch{"Conditional?"}
    
    CheckBranch -->|"Yes"| IfElseAST["Create Ast_Ifelse"]
    CheckBranch -->|"No"| DirectAST["Add instruction block"]
    
    LoopAST --> AddToParent["Add to parent AST"]
    IfElseAST --> AddToParent
    DirectAST --> AddToParent
    
    AddToParent --> MoreNodes{"More nodes?"}
    MoreNodes -->|"Yes"| ProcessNodes
    MoreNodes -->|"No"| PostProcess["Post-processing"]
```

The generation process handles complex control structures including nested loops, conditional branches, and goto statements.

Sources: [plasma/lib/generate_ast.py:432-766]()

### AST Node Hierarchy

The system defines a comprehensive set of AST node types:

| AST Node Type | Purpose | Key Methods |
|---------------|---------|-------------|
| `Ast_Branch` | Container for instruction sequences | `add()`, `dump()` |
| `Ast_IfGoto` | Conditional goto statements | Condition handling |
| `Ast_Ifelse` | If-else constructs | Branch management |
| `Ast_Loop` | Loop structures | Infinite loop detection |
| `Ast_AndIf` | Fused conditional logic | Condition combination |
| `Ast_Goto` | Unconditional jumps | Address targeting |

Each node type encapsulates specific control flow semantics and provides methods for output generation.

Sources: [plasma/lib/ast.py:21-311]()

## Integration and Coordination

The initialization components work together in a coordinated sequence:

```mermaid
sequenceDiagram
    participant Main as "Main Entry"
    participant GCtx as "GlobalContext"
    participant ACtx as "AddrContext"
    participant Graph as "Graph"
    participant AST as "AST Generator"
    
    Main->>GCtx: parse_args()
    Main->>GCtx: load_file()
    GCtx->>GCtx: Create Database, Disassembler
    
    Main->>GCtx: get_addr_context()
    GCtx->>ACtx: Create AddrContext
    ACtx->>ACtx: init_address()
    
    Main->>ACtx: decompile()
    ACtx->>Graph: get_graph()
    Graph->>Graph: simplify()
    Graph->>Graph: loop_detection()
    
    ACtx->>AST: generate_ast()
    AST->>AST: Process nodes
    AST->>ACtx: Return completed AST
```

This sequence ensures that all components are properly initialized and configured before analysis begins, with each layer building upon the previous one's foundations.

Sources: [plasma/lib/__init__.py:321-357](), [plasma/lib/generate_ast.py:432-450]()

---

# Page: Database and Memory Management

# Database and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/consts.py](plasma/lib/consts.py)
- [plasma/lib/database.py](plasma/lib/database.py)
- [plasma/lib/memory.py](plasma/lib/memory.py)

</details>



This document covers PLASMA's database and memory management systems, which provide persistent storage for analysis results and runtime memory region tracking. The database system handles serialization and storage of symbols, functions, cross-references, and analysis metadata, while the memory management system tracks memory regions with type information during analysis.

For information about the analysis engine that generates this data, see [Analysis Engine and API](#4.1). For details on binary format loading that populates initial memory regions, see [File Format Support](#4.4).

## System Overview

PLASMA's database and memory management consists of two primary systems that work together to provide persistent storage and runtime memory tracking:

```mermaid
graph TB
    subgraph "Database System"
        DB[Database<br/>plasma.lib.database]
        STORAGE[("Storage File<br/>.plasma")]
        SERIALIZER[msgpack + zlib<br/>Serialization]
    end
    
    subgraph "Memory Management"
        MEM[Memory<br/>plasma.lib.memory]
        REGIONS["Memory Regions<br/>mm dict"]
        TYPES["Type Classification<br/>MEM_* constants"]
    end
    
    subgraph "Stored Data"
        SYMBOLS["symbols<br/>demangled<br/>reverse_symbols"]
        FUNCTIONS["functions<br/>func_id<br/>end_functions"]
        XREFS["xrefs<br/>data_sub_xrefs"]
        COMMENTS["user_comments<br/>internal_comments"]
        METADATA["imports<br/>jmptables<br/>immediates"]
    end
    
    DB --> STORAGE
    DB --> SERIALIZER
    SERIALIZER --> STORAGE
    
    MEM --> REGIONS
    MEM --> TYPES
    
    DB --> SYMBOLS
    DB --> FUNCTIONS  
    DB --> XREFS
    DB --> COMMENTS
    DB --> METADATA
    
    MEM --> XREFS
    REGIONS --> FUNCTIONS
    
    style DB fill:#e1f5fe
    style MEM fill:#f3e5f5
    style STORAGE fill:#fff3e0
```

Sources: [plasma/lib/database.py:41-262](), [plasma/lib/memory.py:58-283](), [plasma/lib/consts.py:21-98]()

## Database System Architecture

The `Database` class serves as the central persistence layer for all analysis results and metadata:

```mermaid
graph TB
    subgraph "Database Class Structure"
        INIT["__init_vars()<br/>Initialize all collections"]
        LOAD["load(filename)<br/>Deserialize from file"]
        SAVE["save(history)<br/>Serialize to file"]
    end
    
    subgraph "Data Collections"
        SYM_DATA["symbols: dict<br/>demangled: dict<br/>reverse_symbols: dict"]
        FUNC_DATA["functions: dict<br/>func_id: dict<br/>end_functions: dict"]
        COMMENT_DATA["user_inline_comments<br/>internal_inline_comments<br/>user_previous_comments<br/>internal_previous_comments"]
        XREF_DATA["xrefs: dict<br/>data_sub_xrefs: dict"]
        META_DATA["jmptables: dict<br/>imports: dict<br/>immediates: dict<br/>inverted_cond: dict"]
    end
    
    subgraph "Serialization Layer"
        MSGPACK["msgpack.packb()<br/>msgpack.unpackb()"]
        ZLIB["zlib.compress()<br/>zlib.decompress()"]
        VERSION["Version Control<br/>VERSION = 2.9<br/>LAST_COMPATIBLE = 2.7"]
    end
    
    INIT --> SYM_DATA
    INIT --> FUNC_DATA
    INIT --> COMMENT_DATA
    INIT --> XREF_DATA
    INIT --> META_DATA
    
    LOAD --> MSGPACK
    SAVE --> MSGPACK
    MSGPACK --> ZLIB
    ZLIB --> VERSION
    
    style INIT fill:#e1f5fe
    style MSGPACK fill:#f3e5f5
    style VERSION fill:#fff3e0
```

Sources: [plasma/lib/database.py:49-90](), [plasma/lib/database.py:131-170](), [plasma/lib/database.py:92-129]()

### Key Database Components

| Component | Purpose | Data Structure |
|-----------|---------|----------------|
| `symbols` | Symbol name to address mapping | `dict[str, int]` |
| `demangled` | Demangled symbol names | `dict[str, int]` |
| `functions` | Function metadata and variables | `dict[int, list]` |
| `xrefs` | Cross-reference tracking | `dict[int, list[int]]` |
| `jmptables` | Jump table information | `dict[int, Jmptable]` |
| `mem` | Memory manager instance | `Memory.mm` |

The database uses a versioning system where `VERSION = 2.9` represents the current format and `LAST_COMPATIBLE = 2.7` indicates the oldest supported version for loading.

Sources: [plasma/lib/database.py:37-38](), [plasma/lib/database.py:50-79]()

## Memory Management System

The `Memory` class provides runtime tracking of memory regions with type classification:

```mermaid
graph TB
    subgraph "Memory Class"
        MM["mm: dict<br/>Main memory map"]
        SIZE_LOOKUP["size_lookup<br/>rev_size_lookup<br/>Size mappings"]
        XREF_INTEGRATION["xrefs<br/>data_sub_xrefs<br/>External references"]
    end
    
    subgraph "Memory Types"
        CODE_TYPES["MEM_CODE<br/>MEM_FUNC<br/>Executable code"]
        DATA_TYPES["MEM_BYTE<br/>MEM_WORD<br/>MEM_DWORD<br/>MEM_QWORD<br/>Basic data types"]
        OFFSET_TYPES["MEM_WOFFSET<br/>MEM_DOFFSET<br/>MEM_QOFFSET<br/>Pointer offsets"]
        COMPLEX_TYPES["MEM_ASCII<br/>MEM_ARRAY<br/>MEM_STRUCT<br/>Complex data"]
        SPECIAL_TYPES["MEM_HEAD<br/>MEM_UNK<br/>Special markers"]
    end
    
    subgraph "Operations"
        ADD["add(ad, size, ty, val)<br/>Add memory region"]
        RM_RANGE["rm_range(ad, sz)<br/>Remove memory range"]
        GET_HEAD["get_head_addr(ad)<br/>Find region head"]
        TYPE_CHECK["is_code(ad)<br/>is_data(ad)<br/>Type checking"]
    end
    
    MM --> CODE_TYPES
    MM --> DATA_TYPES
    MM --> OFFSET_TYPES
    MM --> COMPLEX_TYPES
    MM --> SPECIAL_TYPES
    
    ADD --> MM
    RM_RANGE --> MM
    GET_HEAD --> MM
    TYPE_CHECK --> MM
    
    SIZE_LOOKUP --> DATA_TYPES
    XREF_INTEGRATION --> COMPLEX_TYPES
    
    style MM fill:#e1f5fe
    style ADD fill:#f3e5f5
    style CODE_TYPES fill:#e8f5e8
```

Sources: [plasma/lib/memory.py:58-88](), [plasma/lib/consts.py:23-44](), [plasma/lib/memory.py:96-130]()

### Memory Region Structure

Each memory region in `mm` is stored as a list with the following structure:

```
mm[address] = [size, type, optional_value]
```

The memory system handles several specialized cases:

- **Large Data Blocks**: Arrays and strings use `MEM_HEAD` markers every `BLOCK_SIZE` (64) bytes for efficient navigation
- **Cross-Reference Integration**: Large data regions track all addresses with cross-references in `data_sub_xrefs`
- **Overlapping Detection**: The `get_head_addr()` method finds the start of overlapping regions

Sources: [plasma/lib/memory.py:96-130](), [plasma/lib/consts.py:38-44](), [plasma/lib/memory.py:258-283]()

## Data Persistence and Serialization

PLASMA uses a two-layer serialization approach for efficient storage:

```mermaid
graph LR
    subgraph "Data Preparation"
        COLLECT["Collect Analysis Data<br/>symbols, functions, xrefs"]
        JMPTABLE_SERIALIZE["Serialize Jmptables<br/>inst_addr, table_addr, table"]
        VERSION_TAG["Add Version Info<br/>VERSION = 2.9"]
    end
    
    subgraph "Serialization Pipeline"
        MSGPACK_PACK["msgpack.packb(data)<br/>Binary serialization"]
        ZLIB_COMPRESS["zlib.compress()<br/>Data compression"]
        FILE_WRITE["Write to .plasma file<br/>ZLIB header + data"]
    end
    
    subgraph "Deserialization Pipeline"
        FILE_READ["Read .plasma file<br/>Check ZLIB header"]
        ZLIB_DECOMPRESS["zlib.decompress()<br/>Data decompression"]
        MSGPACK_UNPACK["msgpack.unpackb()<br/>Object reconstruction"]
        VERSION_CHECK["Version Compatibility<br/>Check >= LAST_COMPATIBLE"]
    end
    
    COLLECT --> JMPTABLE_SERIALIZE
    JMPTABLE_SERIALIZE --> VERSION_TAG
    VERSION_TAG --> MSGPACK_PACK
    MSGPACK_PACK --> ZLIB_COMPRESS
    ZLIB_COMPRESS --> FILE_WRITE
    
    FILE_READ --> ZLIB_DECOMPRESS
    ZLIB_DECOMPRESS --> MSGPACK_UNPACK
    MSGPACK_UNPACK --> VERSION_CHECK
    
    style MSGPACK_PACK fill:#e1f5fe
    style ZLIB_COMPRESS fill:#f3e5f5
    style VERSION_CHECK fill:#fff3e0
```

Sources: [plasma/lib/database.py:131-170](), [plasma/lib/database.py:100-129](), [plasma/lib/database.py:157-164]()

### Serialization Format

The database file format consists of:

1. **File Header**: `b"ZLIB"` magic bytes indicating compression
2. **Compressed Data**: zlib-compressed msgpack binary data
3. **Data Structure**: Dictionary containing all analysis results with version information

Key serialization considerations:
- **Jmptable Objects**: Converted to dictionaries with `inst_addr`, `table_addr`, `table`, and `name` fields
- **Memory Manager**: The `mem.mm` dictionary is stored directly in the database
- **Garbage Collection**: Disabled during loading for performance (`gc.disable()`)

Sources: [plasma/lib/database.py:166-169](), [plasma/lib/database.py:93-94](), [plasma/lib/database.py:157-164]()

## Integration with Analysis Systems

The database and memory systems integrate closely with PLASMA's analysis engine:

```mermaid
graph TB
    subgraph "Analysis Engine Integration"
        ANALYZER["Background Analyzer<br/>analysis.py"]
        API_LAYER["API Layer<br/>api.py"]
        DISASM["Disassembler<br/>disassembler.py"]
    end
    
    subgraph "Database Operations"
        SYMBOL_MGMT["Symbol Management<br/>add/lookup symbols"]
        FUNC_TRACKING["Function Tracking<br/>function boundaries"]
        XREF_BUILDING["Cross-Reference Building<br/>call/data references"]
        COMMENT_STORAGE["Comment Storage<br/>user/internal comments"]
    end
    
    subgraph "Memory Operations"
        TYPE_ASSIGNMENT["Type Assignment<br/>code/data classification"]
        REGION_TRACKING["Region Tracking<br/>memory layout"]
        SIZE_MANAGEMENT["Size Management<br/>instruction/data sizes"]
        OVERLAP_DETECTION["Overlap Detection<br/>address conflicts"]
    end
    
    ANALYZER --> SYMBOL_MGMT
    ANALYZER --> FUNC_TRACKING
    ANALYZER --> XREF_BUILDING
    
    API_LAYER --> SYMBOL_MGMT
    API_LAYER --> COMMENT_STORAGE
    
    DISASM --> TYPE_ASSIGNMENT
    DISASM --> REGION_TRACKING
    DISASM --> SIZE_MANAGEMENT
    
    SYMBOL_MGMT --> REGION_TRACKING
    FUNC_TRACKING --> SIZE_MANAGEMENT
    XREF_BUILDING --> OVERLAP_DETECTION
    
    style ANALYZER fill:#e1f5fe
    style TYPE_ASSIGNMENT fill:#f3e5f5
    style SYMBOL_MGMT fill:#e8f5e8
```

Sources: [plasma/lib/database.py:61-62](), [plasma/lib/memory.py:85-87](), [plasma/lib/database.py:32-34]()

### Function Metadata Structure

Functions are stored with comprehensive metadata in the `functions` dictionary:

| Index | Constant | Purpose | Data Type |
|-------|----------|---------|-----------|
| 0 | `FUNC_END` | End address of function | `int` |
| 1 | `FUNC_FLAGS` | Function flags (noreturn, stdcall, etc.) | `int` |
| 2 | `FUNC_VARS` | Local variables mapping | `dict[int, list]` |
| 3 | `FUNC_ID` | Unique function identifier | `int` |
| 4 | `FUNC_INST_VARS_OFF` | Instruction to variable offset mapping | `dict[int, int]` |
| 5 | `FUNC_FRAME_SIZE` | Stack frame size | `int` |
| 6 | `FUNC_ARGS_RESTORE` | Arguments restore count (stdcall) | `int` |

The system maintains bidirectional mappings through `func_id` (ID to address) and `end_functions` (end address to function list) for efficient lookups.

Sources: [plasma/lib/consts.py:46-63](), [plasma/lib/database.py:239-257](), [plasma/lib/database.py:71-77]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/fileformat/binary.py](plasma/lib/fileformat/binary.py)
- [plasma/lib/fileformat/elf.py](plasma/lib/fileformat/elf.py)
- [plasma/lib/fileformat/pe.py](plasma/lib/fileformat/pe.py)
- [plasma/lib/fileformat/raw.py](plasma/lib/fileformat/raw.py)

</details>



PLASMA provides a unified abstraction layer for analyzing multiple binary file formats through a hierarchical class system. The file format support handles ELF (Linux/Unix), PE (Windows), and RAW binary files with consistent interfaces for section management, symbol loading, and memory layout abstraction.

For information about the overall system initialization and binary loading process, see [System Initialization](#4.2). For details about memory management and database storage, see [Database and Memory Management](#4.3).

## Architecture Overview

The file format system uses an object-oriented design with a base `Binary` class providing common functionality and format-specific subclasses implementing parsing logic for each supported format.

### Format Support Matrix

| Format | Class | Library | Architectures Supported |
|--------|-------|---------|------------------------|
| ELF | `ELF` | elftools | x86, x64, ARM, AARCH64, MIPS32, MIPS64 |
| PE | `PE` | pefile | x86, x64 |
| RAW | `Raw` | built-in | x86, x64, ARM, MIPS32, MIPS64 |

### Class Hierarchy Diagram

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        Binary["Binary<br/>Base class with common functionality"]
        SectionAbs["SectionAbs<br/>Section abstraction"]
        SegmentAbs["SegmentAbs<br/>Segment abstraction (ELF)"]
    end
    
    subgraph "Format-Specific Classes"
        ELF["ELF<br/>Linux/Unix executables"]
        PE["PE<br/>Windows executables"]  
        Raw["Raw<br/>Raw binary files"]
    end
    
    subgraph "External Libraries"
        elftools["elftools.elf.elffile.ELFFile"]
        pefile_lib["pefile + PE2"]
        builtin["Built-in file operations"]
    end
    
    subgraph "Format Constants"
        T_BIN_ELF["T_BIN_ELF = 0"]
        T_BIN_PE["T_BIN_PE = 1"] 
        T_BIN_RAW["T_BIN_RAW = 2"]
        T_BIN_UNK["T_BIN_UNK = 3"]
    end
    
    Binary --> ELF
    Binary --> PE
    Binary --> Raw
    
    SectionAbs --> SegmentAbs
    Binary --> SectionAbs
    
    ELF --> elftools
    PE --> pefile_lib
    Raw --> builtin
    
    ELF -.-> T_BIN_ELF
    PE -.-> T_BIN_PE
    Raw -.-> T_BIN_RAW
    
    style Binary fill:#e1f5fe
    style ELF fill:#f3e5f5
    style PE fill:#e8f5e8
    style Raw fill:#fff3e0
```

**Sources:** [plasma/lib/fileformat/binary.py:27-30](), [plasma/lib/fileformat/binary.py:134-158](), [plasma/lib/fileformat/elf.py:65](), [plasma/lib/fileformat/pe.py:41](), [plasma/lib/fileformat/raw.py:23]()

## Binary Base Class

The `Binary` class provides the foundational abstraction for all binary formats, managing sections, symbols, and memory layout through a common interface.

### Core Data Structures

```mermaid
graph LR
    subgraph "Binary Class Core Structures"
        symbols["symbols<br/>dict: name -> address"]
        reverse_symbols["reverse_symbols<br/>dict: address -> name"]
        imports["imports<br/>dict: address -> flags"]
        sections["_abs_sections<br/>dict: start -> SectionAbs"]
        sorted_sections["_sorted_sections<br/>list: sorted addresses"]
        segments["_abs_segments<br/>dict: start -> SegmentAbs"]
    end
    
    subgraph "Section Management"
        SectionAbs["SectionAbs<br/>name, start, size, data, flags"]
        SegmentAbs["SegmentAbs<br/>extends SectionAbs<br/>file_offset, big_endian"]
    end
    
    symbols <--> reverse_symbols
    sections --> SectionAbs
    segments --> SegmentAbs
    sorted_sections --> sections
    
    SectionAbs --> SegmentAbs
```

**Sources:** [plasma/lib/fileformat/binary.py:134-158](), [plasma/lib/fileformat/binary.py:33-46](), [plasma/lib/fileformat/binary.py:116-131]()

### Memory Access Methods

The `Binary` class provides consistent memory access patterns across all formats:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_section(ad)` | Find section containing address | `SectionAbs` or `None` |
| `read(ad, size)` | Read bytes at address | `bytes` |
| `read_byte(ad)`, `read_word(ad)`, etc. | Read typed integers | `int` or `None` |
| `is_address(ad)` | Check if address is valid | `bool` |
| `get_string(addr)` | Extract null-terminated string | `str` or `None` |

**Sources:** [plasma/lib/fileformat/binary.py:160-327]()

## ELF Format Support

The `ELF` class handles Linux/Unix executables using the `elftools` library and provides comprehensive support for dynamic linking, relocations, and multiple architectures.

### ELF Loading Pipeline

```mermaid
graph TD
    subgraph "ELF Initialization"
        init["ELF.__init__()"]
        elffile["ELFFile(fd)"]
        set_arch["set_arch_name()"]
    end
    
    subgraph "Section Loading"
        iter_sections["iter_sections()"]
        section_flags["Check SH_FLAGS"]
        add_section["add_section()"]
    end
    
    subgraph "Segment Loading" 
        iter_segments["iter_segments()"]
        pt_load["Filter PT_LOAD"]
        segment_abs["SegmentAbs creation"]
    end
    
    subgraph "Symbol Loading"
        load_static["load_static_sym()"]
        load_dynamic["load_dyn_sym()"]
        relocations["__register_relocs()"]
        resolve_plt["__resolve_plt()"]
    end
    
    init --> elffile
    elffile --> set_arch
    set_arch --> iter_sections
    
    iter_sections --> section_flags
    section_flags --> add_section
    
    add_section --> iter_segments
    iter_segments --> pt_load
    pt_load --> segment_abs
    
    segment_abs --> load_static
    load_static --> load_dynamic
    load_dynamic --> relocations
    relocations --> resolve_plt
```

**Sources:** [plasma/lib/fileformat/elf.py:66-178](), [plasma/lib/fileformat/elf.py:199-312](), [plasma/lib/fileformat/elf.py:462-499]()

### Dynamic Symbol Resolution

ELF dynamic symbol loading involves complex processing of dynamic tags, symbol tables, and relocations:

```mermaid
graph LR
    subgraph "Dynamic Tags Processing"
        dynamic_seg["dynamic_seg"]
        dtags["dtags dict"]
        dt_strtab["DT_STRTAB"]
        dt_symtab["DT_SYMTAB"]
    end
    
    subgraph "Symbol Table Creation"
        fake_strtab["fakestrtabheader"]
        fake_symtab["fakesymtabheader"] 
        dynsym["self.dynsym"]
    end
    
    subgraph "Relocation Processing"
        rel_tables["REL/RELA tables"]
        jmprel["DT_JMPREL"]
        mips_reloc["__relocate_mips()"]
    end
    
    dynamic_seg --> dtags
    dtags --> dt_strtab
    dtags --> dt_symtab
    
    dt_strtab --> fake_strtab
    dt_symtab --> fake_symtab
    fake_strtab --> dynsym
    fake_symtab --> dynsym
    
    dtags --> rel_tables
    dtags --> jmprel
    dynsym --> mips_reloc
```

**Sources:** [plasma/lib/fileformat/elf.py:199-312](), [plasma/lib/fileformat/elf.py:314-339](), [plasma/lib/fileformat/elf.py:396-450]()

### Architecture-Specific Features

The ELF loader handles architecture-specific concerns through dynamic tag translation and specialized relocation processing:

- **MIPS32/MIPS64**: Custom dynamic tag translation tables and GOT processing [plasma/lib/fileformat/elf.py:80-104]()
- **x86/x64**: PLT resolution with jmpq instruction size compensation [plasma/lib/fileformat/elf.py:344-349]()
- **ARM/AARCH64**: Direct GOT address resolution [plasma/lib/fileformat/elf.py:351-355]()

**Sources:** [plasma/lib/fileformat/elf.py:523-532](), [plasma/lib/fileformat/elf.py:341-356]()

## PE Format Support

The `PE` class handles Windows executables using the `pefile` library with additional custom extensions for COFF symbol table processing.

### PE Loading Components

```mermaid
graph TB
    subgraph "PE Initialization"
        pe_init["PE.__init__()"]
        pe2["PE2(filename)"]
        sections["Parse sections"]
        image_base["OPTIONAL_HEADER.ImageBase"]
    end
    
    subgraph "Static Symbols"
        sym_table["FILE_HEADER.PointerToSymbolTable"]
        coff_syms["COFF symbol entries"]
        string_table["String table processing"]
    end
    
    subgraph "Dynamic Symbols"  
        import_dir["DIRECTORY_ENTRY_IMPORT"]
        import_entries["Import table entries"]
        func_flags["Function flag assignment"]
    end
    
    subgraph "Reverse Engineering Support"
        reverse_stripped["reverse_stripped()"]
        call_analysis["Call/jump analysis"]
        thunk_resolution["Thunk resolution"]
    end
    
    pe_init --> pe2
    pe2 --> sections
    sections --> image_base
    
    image_base --> sym_table
    sym_table --> coff_syms
    coff_syms --> string_table
    
    image_base --> import_dir
    import_dir --> import_entries
    import_entries --> func_flags
    
    func_flags --> reverse_stripped
    reverse_stripped --> call_analysis
    call_analysis --> thunk_resolution
```

**Sources:** [plasma/lib/fileformat/pe.py:42-67](), [plasma/lib/fileformat/pe.py:69-105](), [plasma/lib/fileformat/pe.py:107-139](), [plasma/lib/fileformat/pe.py:141-197]()

### COFF Symbol Table Processing

PE files contain COFF symbol tables that require specialized processing for static symbol extraction:

| Symbol Class | Value | Processing |
|--------------|-------|------------|
| Static Symbol | `sclass == 2` | Extract name and address |
| Function Symbol | `type & PE_DT_FCN` | Add to functions database |
| Pointer Symbol | `type & PE_DT_PTR` | Skip function marking |

**Sources:** [plasma/lib/fileformat/pe.py:82-97]()

## RAW Format Support

The `Raw` class provides minimal binary file support for firmware, embedded code, and other raw binary data.

### RAW Configuration

```mermaid
graph LR
    subgraph "RAW Parameters"
        filename["filename"]
        raw_type["raw_type<br/>(architecture)"]
        raw_base["raw_base<br/>(load address)"]
        raw_big_endian["raw_big_endian<br/>(endianness)"]
    end
    
    subgraph "Architecture Mapping"
        arch_lookup["arch_lookup dict"]
        x86["'x86' -> 'x86'"]
        x64["'x64' -> 'x64'"]
        arm["'arm' -> 'ARM'"]
        mips["'mips' -> 'MIPS32'"]
        mips64["'mips64' -> 'MIPS64'"]
    end
    
    subgraph "Single Section"
        raw_section["Single 'raw' section"]
        data_only["is_data=True, is_exec=False"]
    end
    
    raw_type --> arch_lookup
    arch_lookup --> x86
    arch_lookup --> x64
    arch_lookup --> arm
    arch_lookup --> mips
    arch_lookup --> mips64
    
    filename --> raw_section
    raw_base --> raw_section
    raw_section --> data_only
```

**Sources:** [plasma/lib/fileformat/raw.py:24-49](), [plasma/lib/fileformat/raw.py:31-39]()

## Section and Segment Management

All binary formats use a unified section abstraction with consistent addressing and data access patterns.

### Section Abstraction Design

```mermaid
graph TB
    subgraph "SectionAbs Properties"
        name["name: str"]
        start["start: int"] 
        virt_size["virt_size: int"]
        real_size["real_size: int"]
        end_addr["end = start + virt_size - 1"]
        real_end["real_end = start + real_size - 1"]
    end
    
    subgraph "Section Flags"
        is_exec["is_exec: bool"]
        is_data["is_data: bool"] 
        is_bss["is_bss: bool"]
    end
    
    subgraph "Data Access"
        data["data: bytes"]
        read_methods["read(), read_byte(), read_word(),<br/>read_dword(), read_qword()"]
        endianness["big_endian: bool"]
    end
    
    subgraph "Bisect Management"
        sorted_list["_sorted_sections: list"]
        bisect_ops["bisect operations for O(log n) lookup"]
    end
    
    start --> end_addr
    start --> real_end
    virt_size --> end_addr
    real_size --> real_end
    
    data --> read_methods
    endianness --> read_methods
    
    start --> sorted_list
    sorted_list --> bisect_ops
```

**Sources:** [plasma/lib/fileformat/binary.py:33-114](), [plasma/lib/fileformat/binary.py:160-168](), [plasma/lib/fileformat/binary.py:171-184]()

### Memory Access Patterns

The section management system provides efficient address-to-section mapping using binary search:

1. **Address Lookup**: `bisect.bisect_right()` finds the appropriate section in O(log n) time
2. **Bounds Checking**: Virtual and real size boundaries prevent invalid memory access
3. **Endianness Handling**: Automatic byte order conversion for multi-byte reads
4. **Section Iteration**: Ordered iteration through `_sorted_sections` list

**Sources:** [plasma/lib/fileformat/binary.py:160-168](), [plasma/lib/fileformat/binary.py:80-113]()

## Symbol Loading System

Symbol loading varies by format but follows consistent patterns for static and dynamic symbol processing.

### Symbol Loading Pipeline

```mermaid
graph TD
    subgraph "Common Symbol Processing"
        load_entry["Format-specific load_*_sym()"]
        name_processing["Name decoding and validation"]
        address_validation["Address validation"]
        duplicate_handling["Duplicate name handling"]
    end
    
    subgraph "Symbol Storage"
        symbols_dict["symbols: name -> address"]
        reverse_dict["reverse_symbols: address -> name"] 
        imports_dict["imports: address -> flags"]
        functions_db["db.functions: address -> None"]
    end
    
    subgraph "Format-Specific Sources"
        elf_static["ELF: SymbolTableSection"]
        elf_dynamic["ELF: Dynamic tags + relocations"]
        pe_static["PE: COFF symbol table"]
        pe_dynamic["PE: Import directory"]
        raw_none["RAW: No symbols"]
    end
    
    elf_static --> load_entry
    elf_dynamic --> load_entry
    pe_static --> load_entry
    pe_dynamic --> load_entry
    raw_none --> load_entry
    
    load_entry --> name_processing
    name_processing --> address_validation
    address_validation --> duplicate_handling
    
    duplicate_handling --> symbols_dict
    duplicate_handling --> reverse_dict
    duplicate_handling --> imports_dict
    duplicate_handling --> functions_db
```

**Sources:** [plasma/lib/fileformat/binary.py:237-243](), [plasma/lib/fileformat/elf.py:462-499](), [plasma/lib/fileformat/pe.py:69-139]()

### Function Detection and Flags

Symbol loading includes function identification and flag assignment for analysis optimization:

| Format | Function Detection | Special Flags |
|--------|-------------------|---------------|
| ELF | `sy.entry.st_info.type == "STT_FUNC"` | `NORETURN_ELF` functions |
| PE | `sym.type & PE_DT_FCN` | `NORETURN_PE` functions |
| RAW | No automatic detection | Manual assignment only |

**Sources:** [plasma/lib/fileformat/elf.py:519-520](), [plasma/lib/fileformat/pe.py:96-97](), [plasma/lib/fileformat/pe.py:228-231]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/arch/arm/analyzer.c](plasma/lib/arch/arm/analyzer.c)
- [plasma/lib/arch/mips/analyzer.c](plasma/lib/arch/mips/analyzer.c)
- [plasma/lib/arch/x86/analyzer.c](plasma/lib/arch/x86/analyzer.c)

</details>



This document covers PLASMA's multi-architecture support system, which provides specialized analysis modules for different processor families. PLASMA supports x86/x64, ARM, and MIPS architectures through a combination of C extensions for performance-critical register simulation and Python modules for output generation.

For detailed information about specific architectures, see [x86/x64 Architecture](#5.1), [Instruction Rendering](#5.2), and [MIPS Architecture](#5.3).

## Architecture Support Framework

PLASMA's architecture support is built around a modular framework where each supported processor family has its own specialized analysis module implemented as a C extension for performance.

```mermaid
graph TB
    subgraph "Core Analysis Engine"
        ANALYZER["Background Analyzer"]
        API["API Layer"]
    end
    
    subgraph "Architecture Modules"
        X86_C["x86_analyzer.c<br/>Register Simulation"]
        ARM_C["arm_analyzer.c<br/>Register Simulation"] 
        MIPS_C["mips_analyzer.c<br/>Register Simulation"]
    end
    
    subgraph "Capstone Integration"
        CAPSTONE["Capstone Engine<br/>Multi-Architecture Disassembler"]
        X86_CS["X86 Instructions"]
        ARM_CS["ARM Instructions"]
        MIPS_CS["MIPS Instructions"]
    end
    
    subgraph "Python Output Modules"
        X86_PY["x86 Output Generation"]
        ARM_PY["ARM Output Generation"]
        MIPS_PY["MIPS Output Generation"]
    end
    
    ANALYZER --> X86_C
    ANALYZER --> ARM_C
    ANALYZER --> MIPS_C
    
    CAPSTONE --> X86_CS
    CAPSTONE --> ARM_CS
    CAPSTONE --> MIPS_CS
    
    X86_CS --> X86_C
    ARM_CS --> ARM_C
    MIPS_CS --> MIPS_C
    
    X86_C --> X86_PY
    ARM_C --> ARM_PY
    MIPS_C --> MIPS_PY
    
    X86_PY --> API
    ARM_PY --> API
    MIPS_PY --> API
```

**Sources:** [plasma/lib/arch/x86/analyzer.c:1-976](), [plasma/lib/arch/arm/analyzer.c:1-585](), [plasma/lib/arch/mips/analyzer.c:1-717]()

## C Extension Module Pattern

All architecture modules follow a consistent C extension pattern with standardized interfaces and data structures. Each module implements the same core functions while providing architecture-specific behavior.

```mermaid
graph LR
    subgraph "Common Interface Functions"
        NEW["new_regs_context()"]
        CLONE["clone_regs_context()"]
        ANALYZE["analyze_operands()"]
        REG_VALUE["reg_value()"]
        SET_SP["set_sp()"]
        GET_SP["get_sp()"]
        SET_WORDSIZE["set_wordsize()"]
    end
    
    subgraph "Architecture-Specific Implementation"
        X86_IMPL["x86 Implementation<br/>Complex Register Aliasing"]
        ARM_IMPL["ARM Implementation<br/>PC-Relative Addressing"]
        MIPS_IMPL["MIPS Implementation<br/>GP Register Support"]
    end
    
    NEW --> X86_IMPL
    NEW --> ARM_IMPL
    NEW --> MIPS_IMPL
    
    ANALYZE --> X86_IMPL
    ANALYZE --> ARM_IMPL
    ANALYZE --> MIPS_IMPL
```

**Common Module Functions:**

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `new_regs_context()` | Create register context | Architecture-specific register count and initialization |
| `clone_regs_context()` | Deep copy register state | Copy all register values and flags |
| `analyze_operands()` | Main instruction analysis | Architecture-specific operand handling |
| `reg_value()` | Get register value | Return current register value if defined |
| `set_wordsize()` | Set architecture word size | Configure 32/64-bit mode |
| `get_sp()` / `set_sp()` | Stack pointer access | Architecture-specific stack register |

**Sources:** [plasma/lib/arch/x86/analyzer.c:955-965](), [plasma/lib/arch/arm/analyzer.c:564-574](), [plasma/lib/arch/mips/analyzer.c:696-706]()

## Register Simulation System

Each architecture module maintains a register context that tracks register values, definition status, and stack relationships during analysis. The register simulation enables precise tracking of data flow and stack frame analysis.

```mermaid
graph TB
    subgraph "Register Context Structure"
        REGS["regs[]<br/>Current Values"]
        IS_DEF["is_def[]<br/>Definition Status"]
        IS_SET["is_set[]<br/>Assignment Status"]
        IS_STACK["is_stack[]<br/>Stack Relationship"]
    end
    
    subgraph "Register Operations"
        MOV["reg_mov()<br/>Move Value"]
        ADD["reg_add()<br/>Add Operation"]
        SUB["reg_sub()<br/>Subtract Operation"]
        AND_OP["reg_and()<br/>Bitwise AND"]
        OR_OP["reg_or()<br/>Bitwise OR"]
        XOR_OP["reg_xor()<br/>Bitwise XOR"]
    end
    
    subgraph "Analysis Features"
        STACK_VAR["Stack Variable<br/>Detection"]
        IMM_ANALYSIS["Immediate Value<br/>Analysis"]
        REG_TRACKING["Register Value<br/>Tracking"]
    end
    
    REGS --> MOV
    IS_DEF --> MOV
    IS_SET --> MOV
    IS_STACK --> STACK_VAR
    
    MOV --> REG_TRACKING
    ADD --> REG_TRACKING
    SUB --> REG_TRACKING
    
    REG_TRACKING --> STACK_VAR
    REG_TRACKING --> IMM_ANALYSIS
```

**x86 Register Context Structure:**
```c
struct regs_context {
    PyObject_HEAD
    long **regs;        // Pointers to register values (handles aliasing)
    bool **is_def;      // Definition status pointers
    bool **is_set;      // Assignment status pointers
    bool *is_stack;     // Stack relationship flags
    long *reg_values;   // Actual register value storage
    bool *is_def_values;// Actual definition status storage
    bool *is_set_values;// Actual assignment status storage
};
```

**Sources:** [plasma/lib/arch/x86/analyzer.c:42-51](), [plasma/lib/arch/arm/analyzer.c:46-53](), [plasma/lib/arch/mips/analyzer.c:47-54]()

## Architecture-Specific Features

Each architecture module implements specialized features to handle processor-specific characteristics and instruction semantics.

### x86/x64 Specializations

The x86 module handles complex register aliasing where multiple register names refer to different portions of the same physical register:

```mermaid
graph LR
    subgraph "x86 Register Aliasing"
        RAX["RAX (64-bit)"]
        EAX["EAX (32-bit)"]
        AX["AX (16-bit)"]
        AH["AH (8-bit high)"]
        AL["AL (8-bit low)"]
    end
    
    RAX --> EAX
    EAX --> AX
    AX --> AH
    AX --> AL
    
    subgraph "Memory Layout"
        RAX_MEM["reg_values[X86_REG_RAX]"]
        RAX_MEM --> EAX
        RAX_MEM --> AX
        RAX_MEM --> AH
        RAX_MEM --> AL
    end
```

**Sources:** [plasma/lib/arch/x86/analyzer.c:173-206](), [plasma/lib/arch/x86/analyzer.c:64-122]()

### ARM Specializations

The ARM module handles PC-relative addressing and ARM-specific instruction formats:

- PC register handling for position-independent code
- PUSH/POP stack operations with multiple registers
- MVN (move not) instruction support
- Shift operations in memory addressing

**Sources:** [plasma/lib/arch/arm/analyzer.c:317-327](), [plasma/lib/arch/arm/analyzer.c:431-441]()

### MIPS Specializations

The MIPS module provides GP (Global Pointer) support and MIPS-specific instruction handling:

- Global Pointer register management for data section access
- Load/store instruction classification
- Delay slot considerations (though not fully implemented)
- MIPS32/MIPS64 word size handling

**Sources:** [plasma/lib/arch/mips/analyzer.c:61-97](), [plasma/lib/arch/mips/analyzer.c:443-454]()

## Integration with Analysis Engine

Architecture modules integrate with PLASMA's main analysis engine through the `analyze_operands()` function, which is called for each instruction during the analysis phase.

```mermaid
sequenceDiagram
    participant A as "Background Analyzer"
    participant C as "Capstone Disassembler"
    participant X as "Architecture Module"
    participant D as "Database"
    
    A->>C: Disassemble Instruction
    C->>A: Return Instruction Object
    A->>X: analyze_operands(analyzer, regs, insn, func, simulate)
    X->>X: Update Register Context
    X->>A: add_stack_variable() callback
    X->>A: analyze_imm() callback
    A->>D: Store Analysis Results
```

The `analyze_operands()` function performs several key operations:

1. **Operand Value Extraction** - Converts Capstone operand structures to concrete values
2. **Register Simulation** - Updates register context based on instruction semantics  
3. **Stack Analysis** - Identifies stack variable references
4. **Immediate Analysis** - Analyzes constant values for potential addresses or data

**Sources:** [plasma/lib/arch/x86/analyzer.c:665-952](), [plasma/lib/arch/arm/analyzer.c:409-561](), [plasma/lib/arch/mips/analyzer.c:496-693]()

## Capstone Integration

All architecture modules integrate with the Capstone disassembly engine, using Capstone's instruction and operand structures for cross-platform instruction analysis.

**Architecture-Capstone Mapping:**

| Architecture | Capstone Header | Instruction Types | Register Types |
|-------------|----------------|-------------------|----------------|
| x86/x64 | `capstone/x86.h` | `X86_INS_*` | `X86_REG_*` |
| ARM | `capstone/arm.h` | `ARM_INS_*` | `ARM_REG_*` |
| MIPS | `capstone/mips.h` | `MIPS_INS_*` | `MIPS_REG_*` |

Each module defines helper functions to extract information from Capstone structures:
- `get_op_type()` - Get operand type (register, immediate, memory)
- `get_op_reg()` - Extract register number
- `get_op_imm()` - Extract immediate value  
- `get_op_mem_*()` - Extract memory operand components

**Sources:** [plasma/lib/arch/x86/analyzer.c:25-27](), [plasma/lib/arch/arm/analyzer.c:26-28](), [plasma/lib/arch/mips/analyzer.c:27-29]()

---

# Page: x86/x64 Architecture

# x86/x64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/arch/arm/analyzer.c](plasma/lib/arch/arm/analyzer.c)
- [plasma/lib/arch/mips/analyzer.c](plasma/lib/arch/mips/analyzer.c)
- [plasma/lib/arch/x86/analyzer.c](plasma/lib/arch/x86/analyzer.c)

</details>



This document covers PLASMA's x86/x64 architecture support module, which provides performance-critical register simulation, instruction analysis, and memory addressing capabilities through C extension modules. This system enables accurate analysis of x86 assembly code by tracking register states, simulating instruction effects, and detecting stack variables during disassembly.

For information about architecture-specific output generation and pseudo-C formatting, see [Instruction Rendering](#5.2). For MIPS-specific analysis capabilities, see [MIPS Architecture](#5.3).

## Architecture Overview

PLASMA's x86/x64 support is implemented as a C extension module that integrates with the Python-based analysis engine. The module provides low-level register simulation and instruction analysis capabilities that are essential for generating accurate pseudo-C output.

```mermaid
graph TB
    subgraph "Python Analysis Layer"
        ANALYZER["analyzer.py<br/>Main Analysis Engine"]
        API["API Layer<br/>High-level Operations"]
    end
    
    subgraph "x86 C Extension Module"
        REGS_CTX["regs_context<br/>Register State Management"]
        ANALYZE_OPS["analyze_operands()<br/>Instruction Analysis"]
        REG_OPS["Register Operations<br/>mov/add/sub/or/and/xor"]
        MEM_ANALYSIS["Memory Analysis<br/>Stack Variable Detection"]
    end
    
    subgraph "Capstone Integration"
        CAPSTONE["Capstone x86<br/>Disassembler"]
        INSN_DATA["x86 Instruction Data<br/>Operands & Addressing"]
    end
    
    ANALYZER --> ANALYZE_OPS
    API --> REGS_CTX
    
    ANALYZE_OPS --> REG_OPS
    ANALYZE_OPS --> MEM_ANALYSIS
    ANALYZE_OPS --> REGS_CTX
    
    CAPSTONE --> INSN_DATA
    INSN_DATA --> ANALYZE_OPS
    
    MEM_ANALYSIS --> ANALYZER
    REG_OPS --> REGS_CTX
    
    style REGS_CTX fill:#e1f5fe
    style ANALYZE_OPS fill:#f3e5f5
    style REG_OPS fill:#e8f5e8
```

**x86/x64 C Extension Architecture**

The architecture consists of three main components: register context management for tracking CPU state, instruction analysis for simulating x86 operations, and memory analysis for detecting stack variables and immediate values.

Sources: [plasma/lib/arch/x86/analyzer.c:1-976]()

## Register Context System

The register context system provides comprehensive tracking of x86/x64 register states, including register aliasing, value simulation, and stack association tracking.

### Register Context Structure

The `regs_context` structure maintains the complete state of x86 registers with support for register aliasing and different data widths:

| Field | Type | Purpose |
|-------|------|---------|
| `regs` | `long**` | Pointers to register values with aliasing support |
| `is_def` | `bool**` | Tracks whether registers have defined values |
| `is_set` | `bool**` | Tracks whether registers have been explicitly set |
| `is_stack` | `bool*` | Identifies stack-relative registers |
| `reg_values` | `long*` | Actual register value storage |

```mermaid
graph TB
    subgraph "Register Aliasing System"
        RAX["RAX (64-bit)<br/>reg_values[X86_REG_RAX]"]
        EAX["EAX (32-bit)<br/>→ RAX"]
        AX["AX (16-bit)<br/>→ RAX"]
        AL["AL (8-bit)<br/>→ RAX"]
        AH["AH (8-bit)<br/>→ RAX + 1"]
    end
    
    subgraph "Register State Tracking"
        IS_DEF["is_def[]<br/>Value Defined"]
        IS_SET["is_set[]<br/>Explicitly Set"]  
        IS_STACK["is_stack[]<br/>Stack Relative"]
    end
    
    subgraph "Stack Registers"
        RSP["RSP/ESP/SP<br/>Stack Pointer"]
        RBP["RBP/EBP/BP<br/>Base Pointer"]
    end
    
    RAX --> EAX
    EAX --> AX
    AX --> AL
    AX --> AH
    
    RAX --> IS_DEF
    RAX --> IS_SET
    RSP --> IS_STACK
    RBP --> IS_STACK
    
    style RAX fill:#e1f5fe
    style RSP fill:#f3e5f5
    style IS_STACK fill:#e8f5e8
```

**x86 Register Context Management**

The system handles register aliasing where smaller registers (AL, AH, AX, EAX) are mapped to portions of their 64-bit counterparts (RAX), ensuring consistent state tracking across different instruction operand sizes.

Sources: [plasma/lib/arch/x86/analyzer.c:42-51](), [plasma/lib/arch/x86/analyzer.c:142-283]()

### Register Operations

The module provides register manipulation functions that handle different operand sizes and maintain register state consistency:

```mermaid
graph LR
    subgraph "Register Operations"
        REG_MOV["reg_mov()<br/>Move Value"]
        REG_ADD["reg_add()<br/>Add Value"]
        REG_SUB["reg_sub()<br/>Subtract Value"]
        REG_OR["reg_or()<br/>Bitwise OR"]
        REG_AND["reg_and()<br/>Bitwise AND"]
        REG_XOR["reg_xor()<br/>Bitwise XOR"]
    end
    
    subgraph "Size Handling"
        SIZE_8["8-byte (64-bit)<br/>long operations"]
        SIZE_4["4-byte (32-bit)<br/>int operations"]
        SIZE_2["2-byte (16-bit)<br/>short operations"]
        SIZE_1["1-byte (8-bit)<br/>char operations"]
    end
    
    subgraph "Register Context Updates"
        UPD_VALUE["Update reg_values[]"]
        UPD_DEF["Set is_def[r] = true"]
        UPD_STACK["Maintain is_stack[]"]
    end
    
    REG_MOV --> SIZE_8
    REG_ADD --> SIZE_4
    REG_SUB --> SIZE_2
    REG_OR --> SIZE_1
    REG_AND --> UPD_VALUE
    REG_XOR --> UPD_DEF
    
    SIZE_8 --> UPD_VALUE
    SIZE_4 --> UPD_VALUE
    SIZE_2 --> UPD_VALUE
    SIZE_1 --> UPD_VALUE
    
    UPD_VALUE --> UPD_DEF
    UPD_DEF --> UPD_STACK
```

**Register Operation Processing**

Each register operation function handles multiple data sizes through type casting and updates the appropriate register state flags to maintain consistency.

Sources: [plasma/lib/arch/x86/analyzer.c:360-470](), [plasma/lib/arch/x86/analyzer.c:64-122]()

## Instruction Analysis Pipeline

The core instruction analysis is performed by the `analyze_operands` function, which processes x86 instructions and simulates their effects on the register context.

### Analysis Flow

```mermaid
graph TD
    START["analyze_operands()"] --> PARSE_INSN["Parse Instruction<br/>ID & Operands"]
    
    PARSE_INSN --> SPECIAL_CASE{"Special Cases?"}
    SPECIAL_CASE -->|LEAVE| HANDLE_LEAVE["Handle LEAVE<br/>ESP = EBP; ESP += WORDSIZE"]
    SPECIAL_CASE -->|POP*| HANDLE_POP["Handle POP*<br/>Adjust Stack Pointer"]
    SPECIAL_CASE -->|PUSH*| HANDLE_PUSH["Handle PUSH*<br/>Adjust Stack Pointer"]
    
    SPECIAL_CASE -->|Normal| PARSE_OPS["Parse Operands<br/>Extract Values"]
    
    PARSE_OPS --> XOR_OPT{"XOR Optimization?"}
    XOR_OPT -->|reg, reg| XOR_ZERO["Set Register = 0"]
    XOR_OPT -->|No| GET_VALUES["get_op_value()<br/>For Each Operand"]
    
    GET_VALUES --> STACK_CHECK{"Stack Variable?"}
    STACK_CHECK -->|Yes| ADD_STACK_VAR["add_stack_variable()"]
    STACK_CHECK -->|No| ANALYZE_IMM["analyze_imm()"]
    
    ADD_STACK_VAR --> SIM_INSN["Simulate Instruction"]
    ANALYZE_IMM --> SIM_INSN
    
    SIM_INSN --> UPDATE_REGS["Update Register Context"]
    UPDATE_REGS --> END["Return"]
    
    HANDLE_LEAVE --> END
    HANDLE_POP --> END
    HANDLE_PUSH --> END
    XOR_ZERO --> END
    
    style GET_VALUES fill:#e1f5fe
    style SIM_INSN fill:#f3e5f5
    style UPDATE_REGS fill:#e8f5e8
```

**Instruction Analysis Pipeline**

The analysis pipeline handles special instruction cases, extracts operand values, detects stack variables, and simulates instruction effects on the register context.

Sources: [plasma/lib/arch/x86/analyzer.c:665-952]()

### Operand Value Extraction

The `get_op_value` function handles the complexities of x86 addressing modes, including immediate values, register references, and memory operands with base+index+displacement+scale addressing:

| Operand Type | Processing | Example |
|--------------|------------|---------|
| `X86_OP_IMM` | Direct immediate value | `mov eax, 0x1234` |
| `X86_OP_REG` | Register value lookup | `mov eax, ebx` |
| `X86_OP_MEM` | Complex address calculation | `mov eax, [ebp+esi*2+8]` |

```mermaid
graph TB
    subgraph "Memory Operand Processing"
        MEM_OP["X86_OP_MEM"] --> GET_COMPONENTS["Extract Components"]
        GET_COMPONENTS --> BASE["Base Register<br/>get_op_mem_base()"]
        GET_COMPONENTS --> INDEX["Index Register<br/>get_op_mem_index()"]
        GET_COMPONENTS --> SCALE["Scale Factor<br/>get_op_mem_scale()"]
        GET_COMPONENTS --> DISP["Displacement<br/>get_op_mem_disp()"]
        
        BASE --> RIP_CHECK{"RIP/EIP Relative?"}
        RIP_CHECK -->|Yes| RIP_CALC["addr + insn_size"]
        RIP_CHECK -->|No| BASE_VAL["get_reg_value(base)"]
        
        INDEX --> INDEX_VAL["get_reg_value(index) * scale"]
        
        RIP_CALC --> ADDR_CALC["Final Address<br/>= base + index*scale + disp"]
        BASE_VAL --> ADDR_CALC
        INDEX_VAL --> ADDR_CALC
        DISP --> ADDR_CALC
        
        ADDR_CALC --> STACK_CHK["Check Stack Reference"]
        STACK_CHK --> RESULT["Return address & is_stack"]
    end
    
    style MEM_OP fill:#e1f5fe
    style ADDR_CALC fill:#f3e5f5
    style STACK_CHK fill:#e8f5e8
```

**Memory Operand Address Calculation**

The system handles complex x86 addressing modes including RIP-relative addressing and stack pointer tracking for variable detection.

Sources: [plasma/lib/arch/x86/analyzer.c:593-662](), [plasma/lib/arch/x86/analyzer.c:532-572]()

## Memory Addressing Support

PLASMA's x86 module provides comprehensive support for x86 memory addressing modes and stack analysis capabilities.

### Stack Variable Detection

The module identifies stack variables by tracking stack-relative memory accesses and their sizes:

```mermaid
graph LR
    subgraph "Stack Analysis Process"
        MEM_ACCESS["Memory Access<br/>[ebp+offset]"]
        STACK_CHECK["is_stack[base] == true"]
        OFFSET_CHECK["offset <= frame_size"]
        ADD_VAR["add_stack_variable()"]
    end
    
    subgraph "Stack Frame Context"
        FUNC_OBJ["func_obj<br/>Function Context"]
        FRAME_SIZE["FUNC_FRAME_SIZE<br/>Stack Frame Limit"]
        VAR_DB["Stack Variables<br/>Database"]
    end
    
    MEM_ACCESS --> STACK_CHECK
    STACK_CHECK --> OFFSET_CHECK
    OFFSET_CHECK --> ADD_VAR
    
    FUNC_OBJ --> FRAME_SIZE
    FRAME_SIZE --> OFFSET_CHECK
    ADD_VAR --> VAR_DB
    
    style MEM_ACCESS fill:#e1f5fe
    style ADD_VAR fill:#f3e5f5
    style VAR_DB fill:#e8f5e8
```

**Stack Variable Detection System**

Stack variables are detected by analyzing memory operands that reference stack-relative addresses within the function's frame boundaries.

Sources: [plasma/lib/arch/x86/analyzer.c:856-862](), [plasma/lib/arch/x86/analyzer.c:30-33]()

### Immediate Value Analysis

The system analyzes immediate values and register contents to identify potential addresses, constants, and crypto-related values:

| Analysis Type | Trigger | Purpose |
|---------------|---------|---------|
| Stack Variables | `is_stack && offset <= frame_size` | Local variable detection |
| Address Analysis | `analyze_imm(addr, false, deref_pointer)` | Potential address identification |
| Register Results | `analyze_imm(reg_value, true, false)` | Register content analysis |

Sources: [plasma/lib/arch/x86/analyzer.c:870-872](), [plasma/lib/arch/x86/analyzer.c:943-947]()

## Python Integration

The x86 C extension integrates seamlessly with PLASMA's Python-based analysis engine through the Python C API.

### Module Interface

```mermaid
graph TB
    subgraph "Python C API Functions"
        NEW_CTX["new_regs_context()<br/>Create Register Context"]
        CLONE_CTX["clone_regs_context()<br/>Copy Context State"]
        ANALYZE["analyze_operands()<br/>Main Analysis Function"]
        REG_VAL["reg_value()<br/>Get Register Value"]
        REG_SET["reg_is_setted()<br/>Check Register State"]
        SP_OPS["get_sp() / set_sp()<br/>Stack Pointer Access"]
        WORDSIZE["set_wordsize()<br/>Architecture Configuration"]
    end
    
    subgraph "Python Integration"
        PY_ANALYZER["Python Analyzer"]
        PY_API["Python API Layer"]
        DB_OPS["Database Operations"]
    end
    
    subgraph "Module Lifecycle"
        INIT["PyInit_analyzer()<br/>Module Initialization"]
        DEALLOC["regs_context_dealloc()<br/>Memory Cleanup"]
    end
    
    PY_ANALYZER --> ANALYZE
    PY_API --> NEW_CTX
    ANALYZE --> SP_OPS
    
    NEW_CTX --> CLONE_CTX
    CLONE_CTX --> REG_VAL
    REG_VAL --> REG_SET
    
    INIT --> NEW_CTX
    DEALLOC --> INIT
    
    ANALYZE --> DB_OPS
    
    style ANALYZE fill:#e1f5fe
    style PY_ANALYZER fill:#f3e5f5
    style INIT fill:#e8f5e8
```

**Python C Extension Interface**

The module exports a comprehensive set of functions that allow Python code to create, manipulate, and query register contexts while maintaining high performance for critical operations.

### Performance Considerations

The C extension provides significant performance benefits for register simulation and instruction analysis:

- **Register Context Management**: Fast register state updates without Python overhead
- **Instruction Simulation**: Native C performance for arithmetic and bitwise operations  
- **Memory Address Calculation**: Efficient handling of complex x86 addressing modes
- **Stack Analysis**: High-speed detection of stack variables during analysis

Sources: [plasma/lib/arch/x86/analyzer.c:955-975](), [plasma/lib/arch/x86/analyzer.c:305-315]()

The x86/x64 architecture module serves as a critical performance component in PLASMA's analysis pipeline, providing the low-level instruction simulation and register tracking necessary for accurate pseudo-C generation while maintaining the flexibility of Python-based high-level analysis logic.

---

# Page: Instruction Rendering

# Instruction Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/arch/arm/output.py](plasma/lib/arch/arm/output.py)
- [plasma/lib/arch/x86/output.py](plasma/lib/arch/x86/output.py)
- [tests/strlen.rev](tests/strlen.rev)
- [tests/x86.bin](tests/x86.bin)
- [tests/x86.c](tests/x86.c)
- [tests/x86.rev](tests/x86.rev)

</details>



This document covers PLASMA's instruction rendering system, which converts disassembled machine instructions into human-readable pseudo-C code with syntax highlighting. The system provides architecture-specific output formatting that transforms raw assembly instructions into a more intuitive representation for reverse engineering analysis.

For information about the underlying disassembly engine and instruction analysis, see [x86/x64 Architecture](#5.1). For details about the AST generation and graph construction that follows instruction rendering, see [System Initialization](#4.2).

## Overview

The instruction rendering system consists of architecture-specific output modules that inherit from a common base class. Each module handles the conversion of Capstone-disassembled instructions into pseudo-C syntax, performing operand formatting, instruction simplification, and specialized handling for complex instruction types.

## Architecture-Specific Output Modules

```mermaid
graph TB
    subgraph "Base System"
        OutputAbs["OutputAbs<br/>Base Output Class"]
    end
    
    subgraph "x86 Architecture"
        X86Output["Output<br/>x86/x64 Renderer"]
        X86Utils["utils<br/>x86 Utilities"]
        X86Instructions["Instruction Sets<br/>INST_CHECK, ASSIGNMENT_OPS"]
    end
    
    subgraph "ARM Architecture"  
        ARMOutput["Output<br/>ARM Renderer"]
        ARMUtils["utils<br/>ARM Utilities"]
        ARMInstructions["Instruction Sets<br/>LDR_CHECK, STR_CHECK"]
    end
    
    subgraph "Capstone Integration"
        X86Constants["X86_INS_*<br/>X86_OP_*<br/>X86_REG_*"]
        ARMConstants["ARM_INS_*<br/>ARM_OP_*<br/>ARM_REG_*"]
    end
    
    OutputAbs --> X86Output
    OutputAbs --> ARMOutput
    
    X86Utils --> X86Output
    ARMUtils --> ARMOutput
    
    X86Constants --> X86Output
    ARMConstants --> ARMOutput
    
    X86Instructions --> X86Output
    ARMInstructions --> ARMOutput
```

Sources: [plasma/lib/arch/x86/output.py:1-471](), [plasma/lib/arch/arm/output.py:1-298]()

## Operand Processing Pipeline

The operand processing system handles different operand types from Capstone and converts them into pseudo-C representations:

```mermaid
graph TD
    subgraph "Operand Types"
        ImmOp["X86_OP_IMM<br/>ARM_OP_IMM<br/>Immediate Values"]
        RegOp["X86_OP_REG<br/>ARM_OP_REG<br/>Register References"]
        MemOp["X86_OP_MEM<br/>ARM_OP_MEM<br/>Memory References"]
        FPOp["ARM_OP_FP<br/>Floating Point"]
    end
    
    subgraph "Processing Methods"
        OperandMethod["_operand()<br/>Main Operand Processor"]
        ImmMethod["_imm()<br/>Immediate Formatting"]
        VarMethod["_variable()<br/>Variable Resolution"]
        DerefMethod["deref_if_offset()<br/>Dereference Check"]
    end
    
    subgraph "Output Generation"
        PseudoC["Pseudo-C Syntax<br/>*(base + offset)<br/>variable_name<br/>0x1234"]
        Highlighting["Syntax Highlighting<br/>Color Codes"]
    end
    
    ImmOp --> OperandMethod
    RegOp --> OperandMethod  
    MemOp --> OperandMethod
    FPOp --> OperandMethod
    
    OperandMethod --> ImmMethod
    OperandMethod --> VarMethod
    OperandMethod --> DerefMethod
    
    ImmMethod --> PseudoC
    VarMethod --> PseudoC
    DerefMethod --> PseudoC
    
    PseudoC --> Highlighting
```

Sources: [plasma/lib/arch/x86/output.py:77-173](), [plasma/lib/arch/arm/output.py:97-196]()

## x86 Instruction Processing

The x86 output module provides comprehensive instruction handling with specialized processing for different instruction categories:

### Instruction Categories

| Category | Instructions | Purpose |
|----------|-------------|---------|
| `ASSIGNMENT_OPS` | `XOR`, `AND`, `OR`, `SAR`, `SAL`, `SHR`, `SHL` | Bitwise operations |
| `INST_CHECK` | `SUB`, `ADD`, `MOV`, `CMP`, `LEA`, `IMUL`, etc. | Common instructions |
| `INST_STOS` | `STOSB`, `STOSW`, `STOSD`, `STOSQ` | String store operations |
| `INST_LODS` | `LODSB`, `LODSW`, `LODSD`, `LODSQ` | String load operations |
| `INST_MOVS` | `MOVSB`, `MOVSW`, `MOVSD`, `MOVSQ` | String move operations |
| `INST_CMPS` | `CMPSB`, `CMPSW`, `CMPSD`, `CMPSQ` | String compare operations |

### Special Instruction Handling

```mermaid
graph LR
    subgraph "String Instructions"
        StringInst["STOS/LODS/MOVS/CMPS<br/>Instructions"]
        RepPrefix["REP/REPNE<br/>Prefix Handling"]
        DirectionFlag["D Flag<br/>Direction Control"]
    end
    
    subgraph "Arithmetic Instructions"
        ArithInst["ADD/SUB/MUL/DIV<br/>Instructions"]  
        FlagUpdate["FLAG Updates<br/>Condition Codes"]
        SizeHandling["Size Variants<br/>8/16/32/64 bit"]
    end
    
    subgraph "Memory Instructions"
        MemInst["LEA/MOV<br/>Instructions"]
        VarDetection["Variable Detection<br/>Stack/Global"]
        OffsetCalc["Offset Calculation<br/>RIP-relative"]
    end
    
    subgraph "Pseudo-C Output"
        WhileLoop["while (!rcx) {<br/>...operation...<br/>rcx--<br/>}"]
        Assignment["dst = src"]
        Comparison["op1 cmp op2"]
    end
    
    StringInst --> WhileLoop
    RepPrefix --> WhileLoop
    DirectionFlag --> WhileLoop
    
    ArithInst --> Assignment
    FlagUpdate --> Assignment
    SizeHandling --> Assignment
    
    MemInst --> Assignment
    VarDetection --> Assignment
    OffsetCalc --> Assignment
```

Sources: [plasma/lib/arch/x86/output.py:41-71](), [plasma/lib/arch/x86/output.py:211-242](), [plasma/lib/arch/x86/output.py:373-437]()

## ARM Instruction Processing

The ARM output module handles ARM-specific instruction formatting and type casting:

### Load/Store Instructions

```mermaid
graph TD
    subgraph "Load Instructions"
        LDR["ARM_INS_LDR<br/>unsigned word"]
        LDRB["ARM_INS_LDRB<br/>unsigned byte"] 
        LDRH["ARM_INS_LDRH<br/>unsigned short"]
        LDRSB["ARM_INS_LDRSB<br/>signed byte"]
        LDRSH["ARM_INS_LDRSH<br/>signed short"]
        LDRD["ARM_INS_LDRD<br/>double word"]
    end
    
    subgraph "Store Instructions"
        STR["ARM_INS_STR<br/>word"]
        STRB["ARM_INS_STRB<br/>byte"]
        STRH["ARM_INS_STRH<br/>short"] 
        STRD["ARM_INS_STRD<br/>double"]
    end
    
    subgraph "Output Format"
        LoadFormat["dst = (type) src"]
        StoreFormat["dst = (type) src"]
        TypeCast["Type Casting<br/>Explicit Size"]
    end
    
    LDR --> LoadFormat
    LDRB --> LoadFormat
    LDRH --> LoadFormat
    LDRSB --> LoadFormat
    LDRSH --> LoadFormat
    LDRD --> LoadFormat
    
    STR --> StoreFormat
    STRB --> StoreFormat
    STRH --> StoreFormat
    STRD --> StoreFormat
    
    LoadFormat --> TypeCast
    StoreFormat --> TypeCast
```

### Shift Operations

The ARM module includes comprehensive shift operation handling:

| Shift Type | Description | Output Format |
|------------|-------------|---------------|
| `ARM_SFT_LSL` | Logical Shift Left | `<< value` |
| `ARM_SFT_LSR` | Logical Shift Right | `>> value` |
| `ARM_SFT_ASR` | Arithmetic Shift Right | `arith>> value` |
| `ARM_SFT_ROR` | Rotate Right | `rot>> value` |
| `ARM_SFT_RRX` | Rotate Right Extended | `rrx>> value` |

Sources: [plasma/lib/arch/arm/output.py:37-51](), [plasma/lib/arch/arm/output.py:73-95](), [plasma/lib/arch/arm/output.py:245-275]()

## Conditional Logic Rendering

Both architectures implement conditional logic formatting for jump instructions:

```mermaid
graph TB
    subgraph "Condition Processing"
        JumpCond["Jump Condition<br/>From Instruction"]
        FusedInst["Fused Instruction<br/>CMP/TEST/etc."]
        CondSymbol["Condition Symbol<br/>==, !=, <, >, etc."]
    end
    
    subgraph "Condition Types"
        SimpleCondition["Simple Condition<br/>if (cond)"]
        AssignmentCondition["Assignment Condition<br/>if ((dst op= src) cond 0)"]
        ComparisonCondition["Comparison Condition<br/>if (op1 cond op2)"]
    end
    
    subgraph "Special Cases"
        AddZero["COND_ADD_ZERO<br/>Add ' 0' suffix"]
        TestInst["TEST Instruction<br/>Special handling"]
        FlagCheck["Flag Checks<br/>JS/JNS/JP/JNP"]
    end
    
    JumpCond --> SimpleCondition
    JumpCond --> AssignmentCondition
    JumpCond --> ComparisonCondition
    
    FusedInst --> AssignmentCondition
    FusedInst --> ComparisonCondition
    
    CondSymbol --> SimpleCondition
    CondSymbol --> AssignmentCondition
    CondSymbol --> ComparisonCondition
    
    SimpleCondition --> AddZero
    AssignmentCondition --> TestInst
    ComparisonCondition --> FlagCheck
```

Sources: [plasma/lib/arch/x86/output.py:175-209](), [plasma/lib/arch/arm/output.py:198-230](), [plasma/lib/arch/x86/output.py:47-55]()

## Output Examples

The following table shows examples of instruction rendering from the test files:

| Assembly | Pseudo-C Output | Description |
|----------|----------------|-------------|
| `mov eax, 0` | `eax = 0` | Simple assignment |
| `add rax, rbx` | `rax += rbx` | In-place arithmetic |
| `cmp eax, 5` | `eax cmp 5` | Comparison operation |
| `lea rax, [rbp-8]` | `rax = &(var_8)` | Load effective address |
| `stosb` | `*(rdi) = al; rdi += D ? -1 : 1` | String store with direction |
| `rep stosb` | `while (!rcx) { *(rdi) = al; rdi += D ? -1 : 1; rcx-- }` | Repeated string operation |

Sources: [tests/x86.rev:1-68](), [tests/strlen.rev:1-16]()

## Integration Points

The instruction rendering system integrates with several other PLASMA components:

- **Global Context**: Accesses `gctx.db.immediates` for immediate value resolution
- **Binary Analysis**: Uses `_binary.get_section()` for section information
- **Memory Management**: Calls `gctx.api.mem.is_code()` for code detection
- **Variable Analysis**: Utilizes `get_var_offset()` and `get_var_name()` for variable resolution
- **Symbol Resolution**: Integrates with `gctx.db.imports` for import table access

Sources: [plasma/lib/arch/x86/output.py:118-122](), [plasma/lib/arch/x86/output.py:260-272](), [plasma/lib/arch/arm/output.py:234-243]()

---

# Page: MIPS Architecture

# MIPS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plasma/lib/arch/arm/utils.py](plasma/lib/arch/arm/utils.py)
- [plasma/lib/arch/mips/__init__.py](plasma/lib/arch/mips/__init__.py)
- [plasma/lib/arch/mips/output.py](plasma/lib/arch/mips/output.py)
- [plasma/lib/arch/mips/process_ast.py](plasma/lib/arch/mips/process_ast.py)
- [plasma/lib/arch/mips/utils.py](plasma/lib/arch/mips/utils.py)
- [plasma/lib/arch/x86/utils.py](plasma/lib/arch/x86/utils.py)

</details>



## Purpose and Scope

This document covers PLASMA's MIPS architecture support module, which provides specialized pseudo-C output generation, instruction analysis, and AST processing for MIPS and MIPS64 binaries. The MIPS module integrates with the Capstone disassembly engine to convert MIPS assembly instructions into human-readable pseudo-C code with architecture-specific optimizations.

For general architecture support concepts, see [Architecture Support](#5). For instruction rendering across architectures, see [Instruction Rendering](#5.2).

## System Integration

The MIPS architecture module integrates into PLASMA's multi-architecture framework through a standardized interface that provides both analysis utilities and output formatting capabilities.

```mermaid
graph TB
    subgraph "Core System"
        ANALYZER["Background Analyzer"]
        DISASM["Disassembler"]
        OUTPUT_MGR["Output Manager"]
    end
    
    subgraph "MIPS Architecture Module"
        MIPS_INIT["__init__.py<br/>Module Registration"]
        MIPS_OUTPUT["output.py<br/>Output Class"]
        MIPS_UTILS["utils.py<br/>Architecture Utils"]
        MIPS_AST["process_ast.py<br/>AST Processing"]
    end
    
    subgraph "External Dependencies"
        CAPSTONE["Capstone Engine<br/>MIPS Disassembly"]
        CAPSTONE_MIPS["capstone.mips<br/>Constants & Types"]
    end
    
    ANALYZER --> DISASM
    DISASM --> MIPS_INIT
    OUTPUT_MGR --> MIPS_OUTPUT
    
    MIPS_INIT --> MIPS_OUTPUT
    MIPS_INIT --> MIPS_UTILS
    MIPS_INIT --> MIPS_AST
    
    MIPS_OUTPUT --> MIPS_UTILS
    MIPS_OUTPUT --> CAPSTONE_MIPS
    MIPS_UTILS --> CAPSTONE_MIPS
    MIPS_AST --> CAPSTONE_MIPS
    
    CAPSTONE --> CAPSTONE_MIPS
    
    style MIPS_OUTPUT fill:#e1f5fe
    style MIPS_UTILS fill:#f3e5f5
    style MIPS_AST fill:#e8f5e8
```

**MIPS Architecture Integration**: The MIPS module follows PLASMA's architecture plugin pattern, providing a standardized `Output` class and utility functions that integrate seamlessly with the core analysis engine.

Sources: [plasma/lib/arch/mips/__init__.py:1-8](), [plasma/lib/arch/mips/output.py:32-34](), [plasma/lib/arch/mips/utils.py:20-28]()

## Output Generation System

The `Output` class in `output.py` serves as the primary component for generating pseudo-C code from MIPS instructions. It extends `OutputAbs` and implements MIPS-specific instruction formatting logic.

```mermaid
graph TB
    subgraph "Output Class Structure"
        OUTPUT_CLASS["Output(OutputAbs)"]
        OPERAND_METHOD["_operand()"]
        IF_COND_METHOD["_if_cond()"]
        SUB_ASM_METHOD["_sub_asm_inst()"]
    end
    
    subgraph "Instruction Categories"
        LD_INSTRUCTIONS["Load Instructions<br/>LD_CHECK: LW, LB, LBU"]
        ST_INSTRUCTIONS["Store Instructions<br/>ST_CHECK: SW, SB"]
        ADD_INSTRUCTIONS["Add Instructions<br/>ADD_CHECK: ADD, ADDU, ADDIU"]
        SUB_INSTRUCTIONS["Sub Instructions<br/>SUB_CHECK: SUB, SUBU"]
        INST_OPERATIONS["General Instructions<br/>INST_CHECK: AND, SLL, SRA, etc."]
        SLT_OPERATIONS["Set-Less-Than<br/>SLT_CHECK: SLT, SLTI, etc."]
    end
    
    subgraph "Type Mappings"
        LD_TYPE_MAP["LD_TYPE<br/>Instruction → Data Type"]
        ST_TYPE_MAP["ST_TYPE<br/>Instruction → Data Type"]
        INST_SYMB_MAP["INST_SYMB<br/>Instruction → Operator"]
        COND_SYMB_MAP["COND_SYMB<br/>Condition → Symbol"]
    end
    
    OUTPUT_CLASS --> OPERAND_METHOD
    OUTPUT_CLASS --> IF_COND_METHOD
    OUTPUT_CLASS --> SUB_ASM_METHOD
    
    SUB_ASM_METHOD --> LD_INSTRUCTIONS
    SUB_ASM_METHOD --> ST_INSTRUCTIONS
    SUB_ASM_METHOD --> ADD_INSTRUCTIONS
    SUB_ASM_METHOD --> SUB_INSTRUCTIONS
    SUB_ASM_METHOD --> INST_OPERATIONS
    SUB_ASM_METHOD --> SLT_OPERATIONS
    
    LD_INSTRUCTIONS --> LD_TYPE_MAP
    ST_INSTRUCTIONS --> ST_TYPE_MAP
    INST_OPERATIONS --> INST_SYMB_MAP
    IF_COND_METHOD --> COND_SYMB_MAP
    
    style OUTPUT_CLASS fill:#e1f5fe
    style SUB_ASM_METHOD fill:#f3e5f5
```

**Output Processing Flow**: The `_sub_asm_inst` method serves as the main dispatcher, categorizing instructions and applying appropriate pseudo-C transformations based on predefined instruction sets and type mappings.

### Instruction Type Mappings

The MIPS output module uses several mapping dictionaries to convert assembly instructions into pseudo-C representations:

| Mapping | Purpose | Examples |
|---------|---------|----------|
| `LD_TYPE` | Load operation data types | `MIPS_INS_LW` → "word", `MIPS_INS_LB` → "byte" |
| `ST_TYPE` | Store operation data types | `MIPS_INS_SW` → "word", `MIPS_INS_SB` → "byte" |
| `ASSIGNMENT_OPS` | Instructions that can be fused with conditionals | `MIPS_INS_SLT, MIPS_INS_BEQ, MIPS_INS_BNE` |
| `COND_ADD_ZERO` | Conditionals requiring zero comparison | `MIPS_INS_BGTZ, MIPS_INS_BNEZ, MIPS_INS_BEQZ` |

### Operand Processing

The `_operand` method handles three main operand types with MIPS-specific logic:

```mermaid
graph LR
    subgraph "Operand Types"
        IMM["MIPS_OP_IMM<br/>Immediate Values"]
        REG["MIPS_OP_REG<br/>Register References"]
        MEM["MIPS_OP_MEM<br/>Memory Operations"]
    end
    
    subgraph "Processing Logic"
        IMM_PROC["_imm()<br/>Format immediates with<br/>hexadecimal/symbol resolution"]
        REG_PROC["$register_name<br/>Add $ prefix for registers"]
        MEM_PROC["Memory Address Resolution<br/>Handle GP-relative addressing<br/>Variable offset detection<br/>Dereference formatting"]
    end
    
    subgraph "Special Cases"
        GP_RELATIVE["GP-Relative Access<br/>mm.base == MIPS_REG_GP"]
        VAR_OFFSET["Variable Detection<br/>get_var_offset()"]
        DEREF_FORMAT["Dereference Display<br/>*(base + offset)"]
    end
    
    IMM --> IMM_PROC
    REG --> REG_PROC
    MEM --> MEM_PROC
    
    MEM_PROC --> GP_RELATIVE
    MEM_PROC --> VAR_OFFSET
    MEM_PROC --> DEREF_FORMAT
```

**Operand Processing Strategy**: The system handles MIPS-specific addressing modes including GP-relative addressing (`$gp + offset`) and complex memory operand formatting with automatic variable name resolution.

Sources: [plasma/lib/arch/mips/output.py:75-143](), [plasma/lib/arch/mips/output.py:40-74]()

## Instruction Analysis and Utilities

The `utils.py` module provides essential MIPS instruction classification and analysis functions that support both disassembly and control flow analysis.

### Jump and Control Flow Classification

```mermaid
graph TB
    subgraph "Instruction Classification Functions"
        IS_JUMP["is_jump(i)<br/>Detect all jump instructions"]
        IS_COND_JUMP["is_cond_jump(i)<br/>Conditional jumps only"]
        IS_UNCOND_JUMP["is_uncond_jump(i)<br/>Unconditional jumps"]
        IS_CALL["is_call(i)<br/>Function calls"]
        IS_RET["is_ret(i)<br/>Return instructions"]
    end
    
    subgraph "Jump Categories"
        JUMPS_COND["JUMPS_COND<br/>BEQ, BNE, BGTZ, BGEZ<br/>BNEZ, BEQZ, BLEZ, BLTZ"]
        JUMPS_UNCOND["JUMPS_UNCOND<br/>B, J"]
        JUMPS_LINK["JUMPS_LINK<br/>BAL, JAL, JALR, BLTZAL"]
        JR_SPECIAL["JR Special Case<br/>JR $ra = return<br/>JR other = jump"]
    end
    
    subgraph "Symbol Mappings"
        COND_SYMB["COND_SYMB<br/>Condition → Symbol<br/>BEQ → '=='<br/>BNE → '!='"]
        INST_SYMB["INST_SYMB<br/>Instruction → Operator<br/>ADD → '+'<br/>AND → '&'"]
        OPPOSITES["OPPOSITES<br/>Conditional Inversion<br/>BEQ ↔ BNE<br/>BGTZ ↔ BLEZ"]
    end
    
    IS_JUMP --> JUMPS_COND
    IS_JUMP --> JUMPS_UNCOND
    IS_JUMP --> JR_SPECIAL
    
    IS_COND_JUMP --> JUMPS_COND
    IS_UNCOND_JUMP --> JUMPS_UNCOND
    IS_CALL --> JUMPS_LINK
    IS_RET --> JR_SPECIAL
    
    IS_COND_JUMP --> COND_SYMB
    IS_COND_JUMP --> OPPOSITES
    
    style IS_JUMP fill:#e1f5fe
    style COND_SYMB fill:#f3e5f5
    style OPPOSITES fill:#e8f5e8
```

**Control Flow Analysis**: The utility functions provide comprehensive instruction classification using Capstone MIPS constants, with special handling for the `JR` instruction that serves as both jump and return depending on the target register.

### Function Prologue Detection

The MIPS module defines common function prologue patterns for automatic function boundary detection:

| Prologue Pattern | Binary Signature | Description |
|------------------|------------------|-------------|
| Standard Stack Setup | `\x27\xbd`, `\xaf\xbf` | `addiu $sp, $sp, VALUE; sw $ra, VALUE` |
| GP Setup | `\x3c\x1c`, `\x27\x9c` | `lw $gp, VALUE` |
| MIPS64 Stack Setup | `\x67\xbd`, `\xff\xbc` | `daddiu $sp, $sp, VALUE; sd $gp, VALUE` |
| MIPS64 RA Save | `\x67\xbd`, `\xff\xbf` | `daddiu $sp, $sp, VALUE; sd $ra, VALUE` |

### Frame Size Analysis

The `guess_frame_size` function performs register simulation to determine stack frame sizes:

```mermaid
graph LR
    subgraph "Frame Analysis Process"
        START["Function Entry Point"]
        REGS_CTX["new_regs_context()<br/>Initialize Register Context"]
        DISASM_LOOP["Instruction Loop<br/>Disassemble & Simulate"]
        SP_TRACK["Stack Pointer Tracking<br/>Monitor SP changes"]
        FRAME_SIZE["Return Frame Size<br/>-get_sp(regsctx)"]
    end
    
    subgraph "Termination Conditions"
        RET_INST["is_ret(i)<br/>Return instruction"]
        CALL_INST["is_call(i)<br/>Function call"]
        COND_JUMP["is_cond_jump(i)<br/>Conditional jump"]
    end
    
    subgraph "SP Modification Instructions"
        ADDIU_SP["MIPS_INS_ADDIU<br/>op.reg == MIPS_REG_SP"]
        ADD_SP["MIPS_INS_ADD/ADDU<br/>op.reg == MIPS_REG_SP"]
        SUB_SP["MIPS_INS_SUB/SUBU<br/>op.reg == MIPS_REG_SP"]
    end
    
    START --> REGS_CTX
    REGS_CTX --> DISASM_LOOP
    DISASM_LOOP --> SP_TRACK
    
    DISASM_LOOP --> RET_INST
    DISASM_LOOP --> CALL_INST
    DISASM_LOOP --> COND_JUMP
    
    SP_TRACK --> ADDIU_SP
    SP_TRACK --> ADD_SP
    SP_TRACK --> SUB_SP
    
    SP_TRACK --> FRAME_SIZE
    
    RET_INST --> FRAME_SIZE
    CALL_INST --> FRAME_SIZE
    COND_JUMP --> FRAME_SIZE
```

**Frame Size Detection**: The analysis simulates register state through function prologue instructions until encountering control flow changes, providing stack frame size information for variable analysis.

Sources: [plasma/lib/arch/mips/utils.py:44-183](), [plasma/lib/arch/mips/utils.py:56-61](), [plasma/lib/arch/mips/utils.py:158-179]()

## AST Processing

The `process_ast.py` module handles MIPS-specific Abstract Syntax Tree transformations, particularly instruction fusion with conditional statements.

```mermaid
graph TB
    subgraph "AST Processing Functions"
        FUSE_INST["fuse_inst_with_if(ctx, ast)<br/>Main fusion function"]
        FUSE_OPS["FUSE_OPS<br/>set(ASSIGNMENT_OPS)<br/>Fuseable instructions"]
    end
    
    subgraph "AST Node Types"
        AST_BRANCH["Ast_Branch<br/>Basic block sequences"]
        AST_IFELSE["Ast_Ifelse<br/>If-else constructs"]
        AST_IFGOTO["Ast_IfGoto<br/>Conditional jumps"]
        AST_ANDIF["Ast_AndIf<br/>Logical AND conditions"]
        AST_IF_COND["Ast_If_cond<br/>Simple conditions"]
    end
    
    subgraph "Fusion Logic"
        CHECK_FUSEABLE["Check if instruction<br/>is in FUSE_OPS"]
        ATTACH_FUSED["ast.nodes[i+1].fused_inst<br/>= instruction"]
        TRACK_FUSED["ctx.all_fused_inst.add<br/>(instruction.address)"]
    end
    
    subgraph "Recursive Processing"
        BRANCH_RECURSE["Process branch nodes<br/>recursively"]
        IFELSE_RECURSE["Process if-else<br/>branches recursively"]
        LOOP_RECURSE["Process loop<br/>branches recursively"]
    end
    
    FUSE_INST --> AST_BRANCH
    FUSE_INST --> AST_IFELSE
    
    AST_BRANCH --> CHECK_FUSEABLE
    CHECK_FUSEABLE --> ATTACH_FUSED
    ATTACH_FUSED --> TRACK_FUSED
    
    AST_BRANCH --> BRANCH_RECURSE
    AST_IFELSE --> IFELSE_RECURSE
    
    FUSE_OPS --> CHECK_FUSEABLE
    
    style FUSE_INST fill:#e1f5fe
    style CHECK_FUSEABLE fill:#f3e5f5
    style ATTACH_FUSED fill:#e8f5e8
```

**AST Instruction Fusion**: The system identifies MIPS comparison and assignment instructions that can be fused with subsequent conditional statements, improving pseudo-C readability by combining related operations.

The fusion process specifically targets MIPS assignment operations (`SLT`, `SLTI`, `SLTIU`, `SLTU`, `BEQ`, `BNE`) that commonly precede conditional branches, creating more natural C-style conditional expressions.

Sources: [plasma/lib/arch/mips/process_ast.py:27-50](), [plasma/lib/arch/mips/process_ast.py:23-25]()

## Module Architecture

The MIPS architecture module follows a clean separation of concerns with each component handling specific aspects of MIPS instruction processing.

```mermaid
graph TB
    subgraph "Module Registration"
        INIT_MODULE["__init__.py<br/>Module Entry Point"]
        REGISTERED["registered = [<br/>process_ast.fuse_inst_with_if<br/>]"]
    end
    
    subgraph "Core Components"
        OUTPUT_COMPONENT["output.py<br/>• Output class (extends OutputAbs)<br/>• Pseudo-C generation<br/>• Operand formatting<br/>• Instruction categorization"]
        
        UTILS_COMPONENT["utils.py<br/>• Instruction classification<br/>• Control flow analysis<br/>• Prologue detection<br/>• Frame size analysis"]
        
        AST_COMPONENT["process_ast.py<br/>• AST transformation<br/>• Instruction fusion<br/>• Conditional optimization"]
    end
    
    subgraph "External Integration"
        CAPSTONE_INTEGRATION["Capstone MIPS Integration<br/>• MIPS instruction constants<br/>• Operand type definitions<br/>• Register definitions"]
        
        OUTPUT_ABS["OutputAbs Base Class<br/>• Standard output interface<br/>• Color formatting<br/>• Symbol resolution"]
        
        AST_TYPES["AST Node Types<br/>• Ast_Branch, Ast_Ifelse<br/>• Ast_IfGoto, Ast_AndIf<br/>• Ast_If_cond"]
    end
    
    INIT_MODULE --> REGISTERED
    REGISTERED --> AST_COMPONENT
    
    INIT_MODULE --> OUTPUT_COMPONENT
    INIT_MODULE --> UTILS_COMPONENT
    INIT_MODULE --> AST_COMPONENT
    
    OUTPUT_COMPONENT --> OUTPUT_ABS
    OUTPUT_COMPONENT --> CAPSTONE_INTEGRATION
    UTILS_COMPONENT --> CAPSTONE_INTEGRATION
    AST_COMPONENT --> AST_TYPES
    AST_COMPONENT --> CAPSTONE_INTEGRATION
    
    style OUTPUT_COMPONENT fill:#e1f5fe
    style UTILS_COMPONENT fill:#f3e5f5
    style AST_COMPONENT fill:#e8f5e8
```

**Modular Design**: Each component serves a distinct role in the MIPS processing pipeline while maintaining clear interfaces with both the core PLASMA system and external dependencies like Capstone.

The module registration system in `__init__.py` exposes only the necessary processing functions to the core system, maintaining a clean API boundary while allowing for architecture-specific optimizations.

Sources: [plasma/lib/arch/mips/__init__.py:1-8](), [plasma/lib/arch/mips/output.py:75](), [plasma/lib/arch/mips/utils.py:158-179](), [plasma/lib/arch/mips/process_ast.py:31-50]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



This page covers the development environment setup and workflow for PLASMA contributors. It provides an overview of the build system, testing framework, and development tools used to maintain and extend PLASMA's capabilities.

For detailed information about the build system and testing procedures, see [Build and Test System](#6.1). For project configuration and version control setup, see [Project Configuration](#6.2).

## Development Workflow Overview

PLASMA uses a test-driven development approach where C test programs are compiled, analyzed by PLASMA, and their output is validated against expected results. The development workflow integrates compilation, disassembly, and verification steps.

### Development Process Flow

```mermaid
graph TD
    DEV_START["Developer Creates/Modifies Code"]
    WRITE_TESTS["Write C Test Programs"]
    COMPILE["Compile Test Binaries"]
    RUN_PLASMA["Run PLASMA Analysis"]
    GENERATE_REV["Generate .rev Output Files"]
    VALIDATE["Validate Against Expected Output"]
    ANALYZER_TESTS["Run Analyzer Tests"]
    PYTHON_TESTS["Run Python Test Suite"]
    
    DEV_START --> WRITE_TESTS
    WRITE_TESTS --> COMPILE
    COMPILE --> RUN_PLASMA
    RUN_PLASMA --> GENERATE_REV
    GENERATE_REV --> VALIDATE
    VALIDATE --> ANALYZER_TESTS
    ANALYZER_TESTS --> PYTHON_TESTS
    
    VALIDATE -->|"Differences Found"| WRITE_TESTS
    PYTHON_TESTS -->|"Tests Pass"| DEV_COMPLETE["Development Complete"]
    PYTHON_TESTS -->|"Tests Fail"| DEV_START
```

Sources: [Makefile:24-26](), [Makefile:36-39]()

## Test System Architecture

The testing framework consists of multiple components that work together to validate PLASMA's analysis capabilities across different architectures and code patterns.

### Test Framework Components

```mermaid
graph TB
    subgraph "Test Orchestration"
        MAKEFILE["Makefile<br/>Build Coordination"]
        TEST_PLASMA["test_plasma.py<br/>Main Test Runner"]
        ANALYZER_RUNNER["tests/analyzer/run.sh<br/>Analyzer Test Suite"]
    end
    
    subgraph "Test Sources"
        C_TESTS["C Test Programs<br/>tests/*.c"]
        TEST_CONFIGS["Test Configuration<br/>FLAGS, SYMBOLS, OPTIONS"]
    end
    
    subgraph "Compilation"
        GCC_COMPILE["gcc Compilation<br/>with Specific Flags"]
        BIN_OUTPUT["Binary Output<br/>tests/*.bin"]
    end
    
    subgraph "Analysis Validation"
        PLASMA_ANALYSIS["PLASMA Analysis<br/>Disassembly & Decompilation"]
        REV_OUTPUT["Reverse Output<br/>tests/*.rev"]
        DIFF_CHECKER["tests/diff.sh<br/>Output Validation"]
    end
    
    MAKEFILE --> TEST_PLASMA
    MAKEFILE --> ANALYZER_RUNNER
    MAKEFILE --> C_TESTS
    MAKEFILE --> TEST_CONFIGS
    
    C_TESTS --> GCC_COMPILE
    TEST_CONFIGS --> GCC_COMPILE
    GCC_COMPILE --> BIN_OUTPUT
    
    BIN_OUTPUT --> PLASMA_ANALYSIS
    TEST_CONFIGS --> PLASMA_ANALYSIS
    PLASMA_ANALYSIS --> REV_OUTPUT
    REV_OUTPUT --> DIFF_CHECKER
    
    TEST_PLASMA --> PLASMA_ANALYSIS
    ANALYZER_RUNNER --> PLASMA_ANALYSIS
```

Sources: [Makefile:1-4](), [Makefile:7-11](), [Makefile:13-16](), [Makefile:24-26]()

## Test Configuration System

The Makefile defines specific compilation flags, symbols, and options for different test cases to ensure comprehensive coverage of PLASMA's analysis capabilities.

### Test Case Configuration

| Test File | Compilation Flags | Purpose |
|-----------|------------------|---------|
| `tests/server.c` | `-lpthread` | Multithreaded network server analysis |
| `tests/canary_plt.c` | `-fstack-protector` | Stack protection mechanism testing |
| `tests/strlen.c` | `-Os` | Size-optimized code analysis |
| `tests/andor5.c` | `-O3` | Heavily optimized code patterns |
| `tests/andor6.c` | `-O3` | Advanced optimization analysis |

Sources: [Makefile:7-11]()

### Symbol and Option Specifications

The test system defines specific symbols and analysis options for specialized test cases:

```mermaid
graph LR
    subgraph "Symbol Definitions"
        SERVER_SYMS["tests/server.rev<br/>main, connection_handler"]
        PENDU_SYMS["tests/pendu.rev<br/>_main, ___main, __imp___cexit"]
        SHELL_SYMS["tests/shellcode.rev<br/>0x0"]
        ENTRY_SYMS["tests/entryloop1.rev<br/>0x4041b0"]
    end
    
    subgraph "Analysis Options"
        SHELL_OPTS["tests/shellcode.rev<br/>--raw x86"]
        ENTRY_OPTS["tests/entryloop1.rev<br/>--raw x64 --rawbase 0x4041b0"]
    end
    
    subgraph "Test Types"
        STANDARD["Standard ELF/PE Analysis"]
        RAW_BINARY["Raw Binary Analysis"]
        SPECIFIC_ENTRY["Specific Entry Point Analysis"]
    end
    
    SERVER_SYMS --> STANDARD
    PENDU_SYMS --> STANDARD
    SHELL_SYMS --> RAW_BINARY
    ENTRY_SYMS --> SPECIFIC_ENTRY
    
    SHELL_OPTS --> RAW_BINARY
    ENTRY_OPTS --> SPECIFIC_ENTRY
```

Sources: [Makefile:13-19]()

## Development Commands

The build system provides several key commands for development and testing workflows.

### Primary Development Targets

| Command | Function | Description |
|---------|----------|-------------|
| `make` or `make all` | Run complete test suite | Executes both Python tests and analyzer tests |
| `make check` | Run validation tests | Primary testing command for development |
| `make compile` | Compile test binaries | Builds all test programs with appropriate flags |
| `make clean` | Clean temporary files | Removes temporary files from testing |

### Test Execution Flow

```mermaid
graph TD
    MAKE_CHECK["make check"]
    PYTHON_TESTS["python3 test_plasma.py<br/>Main Test Suite"]
    ANALYZER_TESTS["cd tests/analyzer && ./run.sh<br/>Analyzer Validation"]
    
    MAKE_CHECK --> PYTHON_TESTS
    PYTHON_TESTS --> ANALYZER_TESTS
    
    subgraph "Test Validation Process"
        DIFF_SH["tests/diff.sh<br/>Output Comparison"]
        REV_FILES["*.rev File Validation"]
        SYMBOL_CHECK["Symbol Analysis Verification"]
        OPTION_CHECK["Command Option Testing"]
    end
    
    ANALYZER_TESTS --> DIFF_SH
    DIFF_SH --> REV_FILES
    DIFF_SH --> SYMBOL_CHECK
    DIFF_SH --> OPTION_CHECK
```

Sources: [Makefile:21-26](), [Makefile:38-39]()

## Legacy Test System

The Makefile includes support for an older testing approach (`oldcheck` target) that maintains backward compatibility with existing test infrastructure.

### Legacy Workflow

The `oldcheck` target uses a pattern-based approach where `.rev` files are regenerated and compared against expected outputs. This system supports verbose mode for detailed diff output during debugging.

Key characteristics of the legacy system:
- Uses `FORCE` target to ensure tests always run
- Supports variable symbol sets per test file
- Includes verbose mode (`V=1`) for detailed output
- Requires manual `.rev` file creation with `-nc -ns` options

Sources: [Makefile:33-39]()

---

# Page: Build and Test System

# Build and Test System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



## Purpose and Scope

The Build and Test System provides a Makefile-based infrastructure for compiling test programs and validating PLASMA's disassembly and analysis capabilities. This system ensures code quality through automated compilation, analysis, and comparison against expected outputs across multiple test scenarios and architectures.

For information about the overall project configuration and Git setup, see [Project Configuration](#6.2). For details about the core analysis engine being tested, see [Analysis Engine and API](#4.1).

## Build System Overview

PLASMA uses a GNU Make-based build system centered around the root `Makefile` that orchestrates test compilation and execution. The system supports architecture-specific compilation flags, symbol definitions, and analysis options for comprehensive testing.

### Build Targets and Workflow

```mermaid
graph TB
    subgraph "Primary Targets"
        ALL["all"]
        CHECK["check"]
        COMPILE["compile"]
        CLEAN["clean"]
        OLDCHECK["oldcheck"]
    end
    
    subgraph "File Generation"
        SRC["tests/*.c"]
        BIN["tests/*.bin"]
        REV["tests/*.rev"]
    end
    
    subgraph "Test Execution"
        PYTHON_TEST["test_plasma.py"]
        ANALYZER_TEST["tests/analyzer/run.sh"]
        DIFF_TEST["tests/diff.sh"]
    end
    
    ALL --> CHECK
    CHECK --> PYTHON_TEST
    CHECK --> ANALYZER_TEST
    
    COMPILE --> BIN
    SRC --> BIN
    
    OLDCHECK --> REV
    REV --> DIFF_TEST
    
    BIN --> PYTHON_TEST
    BIN --> ANALYZER_TEST
    
    style CHECK fill:#e1f5fe
    style COMPILE fill:#f3e5f5
    style PYTHON_TEST fill:#e8f5e8
    style ANALYZER_TEST fill:#fff3e0
```

**Test Build and Execution Flow**

Sources: [Makefile:1-49]()

## Test Framework Architecture

The test framework operates on two levels: compilation testing and analysis validation. Test programs are compiled with specific flags, then analyzed by PLASMA to verify correct disassembly and decompilation output.

### Test Configuration System

```mermaid
graph LR
    subgraph "Configuration Arrays"
        FLAGS["FLAGS[filename]"]
        SYMBOLS["SYMBOLS[filename]"] 
        OPTIONS["OPTIONS[filename]"]
    end
    
    subgraph "Test Files"
        SERVER_C["tests/server.c"]
        CANARY_C["tests/canary_plt.c"]
        STRLEN_C["tests/strlen.c"]
        SHELLCODE["tests/shellcode.rev"]
        PENDU["tests/pendu.rev"]
    end
    
    subgraph "Compilation Flags"
        PTHREAD["-lpthread"]
        STACK_PROT["-fstack-protector"]
        OPT_SIZE["-Os"]
        OPT_SPEED["-O3"]
    end
    
    subgraph "Analysis Options"
        RAW_X86["--raw x86"]
        RAW_X64["--raw x64 --rawbase 0x4041b0"]
    end
    
    FLAGS --> SERVER_C
    FLAGS --> CANARY_C
    FLAGS --> STRLEN_C
    
    SERVER_C --> PTHREAD
    CANARY_C --> STACK_PROT
    STRLEN_C --> OPT_SIZE
    
    OPTIONS --> SHELLCODE
    OPTIONS --> RAW_X86
    
    SYMBOLS --> PENDU
    SYMBOLS --> SERVER_C
```

**Test Configuration Mapping System**

The system uses associative arrays to map specific compilation flags, analysis options, and symbol definitions to individual test files:

| Configuration Type | Example File | Settings |
|-------------------|--------------|----------|
| `FLAGS` | `tests/server.c` | `-lpthread` |
| `FLAGS` | `tests/canary_plt.c` | `-fstack-protector` |
| `FLAGS` | `tests/strlen.c` | `-Os` |
| `SYMBOLS` | `tests/server.rev` | `main`, `connection_handler` |
| `SYMBOLS` | `tests/pendu.rev` | `_main`, `___main`, `__imp___cexit` |
| `OPTIONS` | `tests/shellcode.rev` | `--raw x86` |
| `OPTIONS` | `tests/entryloop1.rev` | `--raw x64 --rawbase 0x4041b0` |

Sources: [Makefile:7-19]()

## Test Compilation Process

The compilation system builds test binaries from C source files using GCC with file-specific compilation flags. Each test program demonstrates different aspects of binary analysis.

### Compilation Rule System

```mermaid
graph TD
    subgraph "Pattern Rules"
        C_TO_BIN["%.c → %.bin"]
        C_TO_REV["%.c → %.rev"]
    end
    
    subgraph "Compilation Process"
        GCC_COMPILE["gcc $< $(FLAGS[$^]) -o $@"]
        FLAG_LOOKUP["FLAGS array lookup"]
        BINARY_OUTPUT["tests/*.bin"]
    end
    
    subgraph "Test Programs"
        SERVER_BIN["tests/server.bin"]
        CANARY_BIN["tests/canary_plt.bin"] 
        STRLEN_BIN["tests/strlen.bin"]
        ANDOR_BIN["tests/andor*.bin"]
    end
    
    C_TO_BIN --> FLAG_LOOKUP
    FLAG_LOOKUP --> GCC_COMPILE
    GCC_COMPILE --> BINARY_OUTPUT
    
    BINARY_OUTPUT --> SERVER_BIN
    BINARY_OUTPUT --> CANARY_BIN
    BINARY_OUTPUT --> STRLEN_BIN
    BINARY_OUTPUT --> ANDOR_BIN
    
    style GCC_COMPILE fill:#e1f5fe
    style FLAG_LOOKUP fill:#f3e5f5
```

**Binary Compilation Pipeline**

The compilation process uses pattern matching to automatically generate build rules for all test programs in the `tests/` directory. The system supports specialized compilation flags for different testing scenarios.

Sources: [Makefile:46-48]()

## Test Execution Workflow

The test execution system runs two main validation phases: Python-based integration tests and analyzer-specific tests. This dual approach ensures both high-level API functionality and low-level analysis correctness.

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Entry Points"
        MAKE_CHECK["make check"]
        MAKE_OLDCHECK["make oldcheck"]
    end
    
    subgraph "Python Tests"
        TEST_PLASMA["python3 test_plasma.py"]
        PYTHON_API["API validation"]
        INTEGRATION["Integration tests"]
    end
    
    subgraph "Analyzer Tests"
        ANALYZER_RUN["tests/analyzer/run.sh"]
        ANALYZER_SUITE["Analyzer test suite"]
    end
    
    subgraph "Legacy Tests"
        DIFF_SH["tests/diff.sh"]
        REV_COMPARISON["Rev file comparison"]
        FORCE_TARGET["FORCE target"]
    end
    
    MAKE_CHECK --> TEST_PLASMA
    MAKE_CHECK --> ANALYZER_RUN
    
    TEST_PLASMA --> PYTHON_API
    TEST_PLASMA --> INTEGRATION
    
    ANALYZER_RUN --> ANALYZER_SUITE
    
    MAKE_OLDCHECK --> DIFF_SH
    DIFF_SH --> REV_COMPARISON
    REV_COMPARISON --> FORCE_TARGET
    
    style TEST_PLASMA fill:#e1f5fe
    style ANALYZER_RUN fill:#f3e5f5
    style DIFF_SH fill:#e8f5e8
```

**Test Execution Architecture**

The `check` target serves as the primary test entry point, executing both Python integration tests and analyzer-specific validation. The legacy `oldcheck` target provides comparison against pre-generated `.rev` files for regression testing.

Sources: [Makefile:24-39]()

## File Pattern Management

The build system uses GNU Make's pattern substitution to automatically manage file relationships between source files, compiled binaries, and analysis output files.

### File Transformation Patterns

| Pattern | Source | Target | Purpose |
|---------|--------|--------|---------|
| `SRC` | `tests/*.c` | List of C source files | Source file enumeration |
| `BIN` | `tests/*.c` | `tests/*.bin` | Compiled binary targets |
| `REV` | `tests/*.c` | `tests/*.rev` | Analysis output files |

The system uses `patsubst` functions to automatically generate target lists:
- `$(patsubst $(TESTS_DIR)/%.c, $(TESTS_DIR)/%.bin, $(SRC))`
- `$(patsubst $(TESTS_DIR)/%.c, $(TESTS_DIR)/%.rev, $(SRC))`

This approach ensures that adding new test files automatically integrates them into the build and test pipeline without manual Makefile modifications.

Sources: [Makefile:1-4]()

## Build System Maintenance

The build system includes maintenance targets for cleaning temporary files and managing test artifacts. The `clean` target removes temporary files while preserving compiled binaries and analysis outputs for reuse.

### Maintenance Operations

The system supports several maintenance operations:
- **Clean**: Removes `tmp*` files but preserves test binaries
- **Force rebuild**: Uses `FORCE` target to trigger unconditional rebuilds
- **Selective compilation**: Builds specific test programs using pattern matching

The build system is designed to avoid unnecessary rebuilds while supporting both incremental development and full validation cycles.

Sources: [Makefile:42-44]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document covers PLASMA's project configuration including Git settings, ignored files, and project structure organization. This section focuses on the development environment setup and file organization that supports PLASMA's multi-architecture disassembly capabilities.

For information about the build system and testing framework, see [Build and Test System](#6.1). For details about system initialization and core architecture setup, see [System Initialization](#4.2).

## Git Configuration

PLASMA uses a standard Git configuration for Python projects with C extensions. The project's version control setup reflects its hybrid architecture combining Python and native code components.

### Ignored Files Pattern

The `.gitignore` configuration defines which files and directories are excluded from version control:

| Pattern | Purpose | Generated By |
|---------|---------|--------------|
| `__pycache__/` | Python bytecode cache directories | Python interpreter |
| `*.py[cod]` | Compiled Python files (.pyc, .pyo, .pyd) | Python compiler |
| `build` | Build output directory | Build system |
| `*.so` | Shared object libraries | C extension compilation |

**Git Ignore Structure**
```mermaid
graph TD
    subgraph "Tracked Files"
        PYTHON_SRC["Python Source Files<br/>*.py"]
        C_SRC["C Extension Sources<br/>*.c, *.h"]
        MAKEFILES["Build Configuration<br/>Makefile, setup.py"]
        CONFIG["Project Configuration<br/>.gitignore, README"]
    end
    
    subgraph "Ignored Artifacts"
        PYCACHE["__pycache__/<br/>Python Bytecode Cache"]
        PYCOMPILED["*.pyc, *.pyo, *.pyd<br/>Compiled Python Files"]
        BUILD_DIR["build/<br/>Build Output Directory"]
        SHARED_OBJECTS["*.so<br/>Compiled C Extensions"]
    end
    
    subgraph "Git Operations"
        GIT_ADD["git add"]
        GIT_IGNORE[".gitignore Rules"]
    end
    
    PYTHON_SRC --> GIT_ADD
    C_SRC --> GIT_ADD
    MAKEFILES --> GIT_ADD
    CONFIG --> GIT_ADD
    
    GIT_IGNORE --> PYCACHE
    GIT_IGNORE --> PYCOMPILED
    GIT_IGNORE --> BUILD_DIR
    GIT_IGNORE --> SHARED_OBJECTS
    
    GIT_ADD -.->|"Excludes"| GIT_IGNORE
```

Sources: [.gitignore:1-5]()

## Project Structure Organization

Based on the Git ignore patterns and system architecture, PLASMA follows a structured organization that separates source code from build artifacts and supports multi-architecture development.

### Architecture-Specific Module Organization

The project structure accommodates PLASMA's multi-architecture support through organized module separation:

**Project Structure Layout**
```mermaid
graph TB
    subgraph "Source Tree Organization"
        ROOT["PLASMA Project Root"]
        
        subgraph "Python Modules"
            CORE_PY["Core Python Modules<br/>API, Analyzer, Console"]
            ARCH_PY["Architecture Output<br/>x86.py, arm.py, mips.py"]
            UI_PY["User Interface<br/>Visual Mode, Console"]
        end
        
        subgraph "C Extensions"
            X86_C["x86 C Extensions<br/>Performance Critical Analysis"]
            ARM_C["ARM C Extensions<br/>Register Simulation"]
            MIPS_C["MIPS C Extensions<br/>Instruction Processing"]
        end
        
        subgraph "Build Artifacts (Ignored)"
            PYCACHE_DIR["__pycache__/<br/>Runtime Bytecode"]
            BUILD_OUTPUTS["build/<br/>Compilation Intermediates"]
            COMPILED_EXTS["*.so<br/>Compiled Extensions"]
        end
        
        subgraph "Configuration"
            GIT_CONFIG[".gitignore<br/>Version Control Rules"]
            BUILD_CONFIG["Makefile<br/>Build System Configuration"]
        end
    end
    
    ROOT --> CORE_PY
    ROOT --> ARCH_PY
    ROOT --> UI_PY
    ROOT --> X86_C
    ROOT --> ARM_C
    ROOT --> MIPS_C
    ROOT --> GIT_CONFIG
    ROOT --> BUILD_CONFIG
    
    X86_C -.->|"Compiles to"| COMPILED_EXTS
    ARM_C -.->|"Compiles to"| COMPILED_EXTS
    MIPS_C -.->|"Compiles to"| COMPILED_EXTS
    
    CORE_PY -.->|"Generates"| PYCACHE_DIR
    ARCH_PY -.->|"Generates"| PYCACHE_DIR
    UI_PY -.->|"Generates"| PYCACHE_DIR
    
    BUILD_CONFIG -.->|"Creates"| BUILD_OUTPUTS
```

Sources: [.gitignore:1-5]()

## Development Workflow Configuration

The Git configuration supports PLASMA's development workflow by maintaining clean separation between source code and generated artifacts.

### Build Artifact Management

The ignore patterns ensure that only source files are tracked while build artifacts remain local to each development environment:

| Artifact Type | File Pattern | Development Impact |
|---------------|--------------|-------------------|
| Python Bytecode | `__pycache__/`, `*.pyc` | Enables faster Python startup, auto-regenerated |
| C Extensions | `*.so` | Architecture-specific compilation, platform-dependent |
| Build Directory | `build/` | Intermediate compilation files, can be safely deleted |
| Python Extensions | `*.pyd` | Windows-specific Python extensions |

### Version Control Strategy

The configuration reflects PLASMA's hybrid architecture requirements:

- **Source Control**: Python modules, C source files, build configuration
- **Local Artifacts**: Compiled extensions, bytecode cache, build intermediates
- **Cross-Platform**: Ignores platform-specific compiled artifacts
- **Performance**: Allows local caching while maintaining clean repository

**Development Artifact Flow**
```mermaid
graph LR
    subgraph "Developer Workspace"
        SOURCE["Source Files<br/>*.py, *.c, *.h"]
        LOCAL_BUILD["Local Build<br/>make, setup.py"]
    end
    
    subgraph "Build Process"
        COMPILE["Compilation<br/>C Extensions"]
        PYTHON_CACHE["Python Import<br/>Bytecode Generation"]
    end
    
    subgraph "Generated Artifacts"
        SO_FILES["*.so Files<br/>Compiled Extensions"]
        CACHE_DIRS["__pycache__/<br/>Bytecode Cache"]
        BUILD_DIR["build/<br/>Intermediate Files"]
    end
    
    subgraph "Git Repository"
        TRACKED["Tracked Files<br/>Source + Config"]
        GITIGNORE[".gitignore Rules"]
    end
    
    SOURCE --> LOCAL_BUILD
    LOCAL_BUILD --> COMPILE
    LOCAL_BUILD --> PYTHON_CACHE
    
    COMPILE --> SO_FILES
    PYTHON_CACHE --> CACHE_DIRS
    COMPILE --> BUILD_DIR
    
    SOURCE --> TRACKED
    GITIGNORE -.->|"Excludes"| SO_FILES
    GITIGNORE -.->|"Excludes"| CACHE_DIRS
    GITIGNORE -.->|"Excludes"| BUILD_DIR
```

Sources: [.gitignore:1-5]()

The project configuration ensures that PLASMA's complex multi-architecture codebase remains maintainable while supporting efficient development workflows across different platforms and architectures.

---

# Page: Examples and Test Cases

# Examples and Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/analyzer/arrays.rev](tests/analyzer/arrays.rev)
- [tests/analyzer/ifexit.rev](tests/analyzer/ifexit.rev)
- [tests/analyzer/switch.rev](tests/analyzer/switch.rev)

</details>



This document covers the test cases and examples that demonstrate PLASMA's analysis capabilities across different code patterns and binary structures. These examples showcase the disassembler's ability to analyze machine code and generate human-readable pseudo-C output with proper control flow reconstruction.

For information about the build and test system infrastructure, see [Build and Test System](#6.1). For details about the core analysis engine that produces these outputs, see [Analysis Engine and API](#4.1).

## Test Case Structure and Purpose

PLASMA's test cases are organized to validate specific analysis capabilities and demonstrate the quality of pseudo-C output generation. The test cases use `.rev` files that contain the expected analysis output, showing how PLASMA processes different binary patterns.

### Analysis Output Format

The test cases demonstrate two primary output formats that PLASMA generates:

```mermaid
graph TD
    INPUT["Binary Code<br/>Machine Instructions"] --> ANALYZER["PLASMA Analyzer"]
    ANALYZER --> FORMAT1["Low-level Format<br/>Address + Pseudo-Assembly"]
    ANALYZER --> FORMAT2["High-level Format<br/>Structured Pseudo-C"]
    
    FORMAT1 --> FEATURES1["• Frame size analysis<br/>• Variable naming<br/>• Address mapping<br/>• Symbol resolution"]
    FORMAT2 --> FEATURES2["• Control flow reconstruction<br/>• Loop detection<br/>• Conditional simplification<br/>• Function boundaries"]
```

Sources: [tests/analyzer/arrays.rev](), [tests/analyzer/switch.rev](), [tests/analyzer/ifexit.rev]()

## Array and Global Data Analysis

The arrays test case demonstrates PLASMA's capability to analyze complex data structures and global variables, showing how the disassembler identifies and names different data types.

### Global Data Structure Detection

```mermaid
graph LR
    subgraph "Global Data Analysis"
        ARRAY["global_array[10]<br/>Integer Array"]
        STRING["global_string<br/>String Literal"]
        PTR["global_ptr[3]<br/>Pointer Array"]
    end
    
    subgraph "Analysis Features"
        TYPE_DETECT["Data Type Detection"]
        SIZE_CALC["Size Calculation"]
        CROSS_REF["Cross References"]
        SYMBOL_NAME["Symbol Naming"]
    end
    
    ARRAY --> TYPE_DETECT
    STRING --> SIZE_CALC
    PTR --> CROSS_REF
    TYPE_DETECT --> SYMBOL_NAME
```

The analysis correctly identifies:
- `global_array` as a 10-element integer array at address `0x6009c0`
- `global_string` as a null-terminated string at address `0x6009f0`
- `global_ptr` as a pointer array containing references to other global data

Sources: [tests/analyzer/arrays.rev:316-342]()

### Stack Frame Analysis

PLASMA demonstrates sophisticated stack frame analysis with automatic variable detection and naming:

| Variable | Offset | Type | Usage |
|----------|---------|------|-------|
| `var_38` | -0x38 | `long int` | Function parameter storage |
| `var_2c` | -0x2c | `int` | Argument count |
| `var_20` | -0x20 | `long int` | Pointer storage |
| `var_15` | -0x15 | `char` | Character extraction |

Sources: [tests/analyzer/arrays.rev:172-179]()

## Switch Statement Analysis

The switch test case showcases PLASMA's ability to reconstruct complex control flow patterns, particularly jump table analysis and case branch detection.

### Jump Table Reconstruction

```mermaid
graph TD
    SWITCH["Switch Statement<br/>var_c cmp 10"] --> BOUNDS_CHECK["Bounds Check<br/>ja loc_400564"]
    BOUNDS_CHECK --> JUMP_TABLE["Jump Table Access<br/>jmptable_400620[11]"]
    
    JUMP_TABLE --> CASE2["Case 2<br/>loc_400528"]
    JUMP_TABLE --> CASE3["Case 3<br/>loc_400534"] 
    JUMP_TABLE --> CASE4["Case 4<br/>loc_400540"]
    JUMP_TABLE --> CASE5["Case 5<br/>loc_40054c"]
    JUMP_TABLE --> CASE10["Case 10<br/>loc_400558"]
    BOUNDS_CHECK --> DEFAULT["Default Case<br/>loc_400564"]
    
    CASE2 --> PUTS1["puts('2')"]
    CASE3 --> PUTS2["puts('3')"]
    CASE4 --> PUTS3["puts('4')"]
    CASE5 --> PUTS4["puts('5')"]
    CASE10 --> PUTS5["puts('10')"]
    DEFAULT --> PUTS6["puts('default')"]
```

The analysis identifies:
- Jump table bounds checking at [tests/analyzer/switch.rev:175-176]()
- Individual case targets with proper labeling
- Default case handling for unmatched values
- Jump table structure at `jmptable_400620[11]`

Sources: [tests/analyzer/switch.rev:175-221]()

## Control Flow Reconstruction

The ifexit test case demonstrates PLASMA's advanced control flow analysis, showing transformation from low-level jumps to high-level pseudo-C constructs.

### Structured Control Flow Output

```mermaid
graph TD
    ENTRY["Function Entry<br/>main"] --> COND1["if (var_c == 0)"]
    COND1 -->|true| NESTED["if (var_10 == 0)"]
    COND1 -->|false| EXIT["Function Exit<br/>ret_0x40057b"]
    
    NESTED -->|true| EARLY_EXIT["puts('exit')<br/>exit(0)"]
    NESTED -->|false| LOOP_INIT["var_c = 0"]
    
    LOOP_INIT --> LOOP["Loop Structure<br/>loop_0x400575"]
    LOOP --> LOOP_COND["if (var_c > 9)"]
    LOOP_COND -->|true| EXIT
    LOOP_COND -->|false| LOOP_BODY["puts('loop')<br/>var_c += 1"]
    LOOP_BODY --> LOOP
```

Key features demonstrated:
- Nested conditional logic reconstruction
- Early exit pattern detection (`exit()` calls)
- Loop structure identification with proper bounds checking
- Goto elimination in favor of structured constructs

Sources: [tests/analyzer/ifexit.rev:12-38]()

## Function Boundary Detection

PLASMA consistently identifies function boundaries and generates appropriate metadata across all test cases:

### Function Analysis Pattern

```mermaid
graph LR
    subgraph "Function Detection"
        ENTRY["Function Entry Point"]
        FRAME["Frame Size Calculation"]
        VARS["Local Variable Analysis"]
        FLOW["Control Flow Analysis"]
        EXIT["Function Exit Points"]
    end
    
    ENTRY --> FRAME
    FRAME --> VARS
    VARS --> FLOW
    FLOW --> EXIT
    
    subgraph "Output Generation"
        SIGNATURE["Function Signature"]
        LOCALS["Local Variable Declarations"]
        BODY["Function Body"]
        METADATA["Analysis Metadata"]
    end
    
    FRAME --> SIGNATURE
    VARS --> LOCALS
    FLOW --> BODY
    EXIT --> METADATA
```

Standard function analysis includes:
- Frame size calculation (e.g., `frame_size = 56`)
- Local variable type inference and naming
- Stack offset tracking for all variables
- Return value analysis
- Function attribute detection (`__noreturn__` for `_start`)

Sources: [tests/analyzer/arrays.rev:170-179](), [tests/analyzer/switch.rev:167-170](), [tests/analyzer/ifexit.rev:3-6]()

## Test Case Validation

The test cases serve as regression tests to ensure PLASMA maintains consistent analysis quality across different binary patterns. Each `.rev` file represents the expected output format that PLASMA should generate when analyzing the corresponding binary.

These examples demonstrate PLASMA's core strengths:
- Accurate data structure analysis
- Complex control flow reconstruction  
- Proper variable naming and type inference
- Symbol resolution and cross-referencing
- Multiple output format generation for different use cases

Sources: [tests/analyzer/arrays.rev](), [tests/analyzer/switch.rev](), [tests/analyzer/ifexit.rev]()

---

# Page: Basic Analysis Examples

# Basic Analysis Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/analyzer/arrays.rev](tests/analyzer/arrays.rev)
- [tests/analyzer/ifexit.rev](tests/analyzer/ifexit.rev)
- [tests/analyzer/switch.rev](tests/analyzer/switch.rev)

</details>



This page demonstrates PLASMA's core analysis capabilities through basic test programs that showcase array handling, switch statements, conditional logic, and global data analysis. These examples illustrate how PLASMA converts machine code into structured pseudo-C output with detailed annotations for variables, control flow, and memory layout.

For information about more complex analysis scenarios, see [Network Server Analysis](#7.2), [Control Flow Examples](#7.3), and [Game Logic Analysis](#7.4).

## Array and Global Data Analysis

PLASMA demonstrates sophisticated global data structure analysis, automatically detecting and labeling arrays, strings, and pointer relationships. The analysis identifies data types, array bounds, and cross-references between different data structures.

### Global Data Structure Detection

```mermaid
graph TD
    BINARY["Binary Input"] --> ANALYSIS["Global Data Analysis"]
    ANALYSIS --> ARRAYS["global_array[10]<br/>Integer Array Detection"]
    ANALYSIS --> STRINGS["global_string<br/>String Literal Analysis"]
    ANALYSIS --> POINTERS["global_ptr[3]<br/>Pointer Array Analysis"]
    
    ARRAYS --> INDEXING["Array Indexing Operations<br/>global_array[0], global_array[5]"]
    STRINGS --> SUBSTRINGS["Substring References<br/>global_string[3], global_string[7]"]
    POINTERS --> REFS["Cross-References<br/>Pointer to Array/String"]
    
    INDEXING --> OUTPUT["Pseudo-C Output<br/>with Type Annotations"]
    SUBSTRINGS --> OUTPUT
    REFS --> OUTPUT
```

**Data Structure Analysis Pipeline**: PLASMA identifies global data structures and their relationships, generating type-aware pseudo-C code.

Sources: [tests/analyzer/arrays.rev:316-342]()

The analysis correctly identifies a 10-element integer array `global_array`, a null-terminated string `global_string`, and a 3-element pointer array `global_ptr` that references both the array and string structures.

### Local Variable and Frame Analysis

| Analysis Feature | Example | Location |
|------------------|---------|----------|
| Frame Size Detection | `frame_size = 56` | [tests/analyzer/arrays.rev:172]() |
| Variable Type Inference | `long int var_38 = -0x38` | [tests/analyzer/arrays.rev:173]() |
| Array Access Patterns | `*(&global_array[0])`, `*(&global_array[5])` | [tests/analyzer/arrays.rev:186-190]() |
| String Indexing | `*(&global_string[7] " a string.\n")` | [tests/analyzer/arrays.rev:192]() |

Sources: [tests/analyzer/arrays.rev:170-209]()

## Switch Statement Analysis

PLASMA's control flow analysis excels at reconstructing switch statements from jump tables, identifying case labels, and mapping control flow paths.

### Jump Table Reconstruction

```mermaid
graph TD
    SWITCH["Switch Statement<br/>var_c cmp 10"] --> BOUNDS["Bounds Check<br/>ja loc_400564"]
    SWITCH --> JMPTABLE["Jump Table Access<br/>jmptable_400620[11]"]
    
    JMPTABLE --> CASE2["Case 2<br/>loc_400528"]
    JMPTABLE --> CASE3["Case 3<br/>loc_400534"] 
    JMPTABLE --> CASE4["Case 4<br/>loc_400540"]
    JMPTABLE --> CASE5["Case 5<br/>loc_40054c"]
    JMPTABLE --> CASE10["Case 10<br/>loc_400558"]
    
    BOUNDS --> DEFAULT["Default Case<br/>loc_400564"]
    
    CASE2 --> PUTS2["puts('2')"]
    CASE3 --> PUTS3["puts('3')"]
    CASE4 --> PUTS4["puts('4')"]
    CASE5 --> PUTS5["puts('5')"]
    CASE10 --> PUTS10["puts('10')"]
    DEFAULT --> PUTSDEF["puts('default')"]
    
    PUTS2 --> EXIT["Exit Point<br/>loc_40056f"]
    PUTS3 --> EXIT
    PUTS4 --> EXIT
    PUTS5 --> EXIT
    PUTS10 --> EXIT
    PUTSDEF --> EXIT
```

**Switch Statement Control Flow**: PLASMA reconstructs the complete switch logic from assembly jump tables.

Sources: [tests/analyzer/switch.rev:174-221]()

The analysis identifies the jump table at `jmptable_400620[11]` and correctly maps each case to its corresponding code block, including the default case for unhandled values.

### Case Label Generation

PLASMA automatically generates case labels with descriptive comments:

- `; case 2 jmptable_400620` - Individual case identification
- `; case 0, 1, 6, 7, 8, 9 jmptable_400620` - Multiple cases mapping to default
- `jmp rax ; switch statement jmptable_400620[11]` - Jump table dispatch

Sources: [tests/analyzer/switch.rev:181-211]()

## Conditional Logic and Loop Analysis

PLASMA reconstructs complex conditional logic, including nested if statements, loops, and early exit conditions with proper control flow representation.

### Nested Conditional Analysis

```mermaid
graph TD
    ENTRY["Function Entry<br/>main"] --> COND1["Condition 1<br/>if (var_c == 0)"]
    
    COND1 -->|true| COND2["Condition 2<br/>if (var_10 == 0)"]
    COND1 -->|false| RETURN["Return Path<br/>ret_0x40057b"]
    
    COND2 -->|true| EXIT["Early Exit<br/>puts('exit')<br/>exit(0)"]
    COND2 -->|false| INIT["Loop Init<br/>var_c = 0"]
    
    INIT --> LOOP["Loop Entry<br/>loop_0x400575"]
    LOOP --> LOOPCOND["Loop Condition<br/>if (var_c > 9)"]
    
    LOOPCOND -->|true| RETURN
    LOOPCOND -->|false| LOOPBODY["Loop Body<br/>puts('loop')<br/>var_c += 1"]
    
    LOOPBODY --> LOOP
    EXIT --> TERMINATE["Program Termination"]
```

**Conditional Control Flow Reconstruction**: PLASMA identifies nested conditions, loop structures, and early exit patterns.

Sources: [tests/analyzer/ifexit.rev:1-39]()

### Analysis Annotations

PLASMA provides detailed annotations for control flow analysis:

| Annotation Type | Example | Purpose |
|----------------|---------|---------|
| Commented Assembly | `# 0x40053e: cmp dword ptr [rbp - 4], 0` | Shows original assembly |
| Condition Translation | `if (var_c == 0) {` | High-level logic representation |
| Jump Target Labels | `goto ret_0x40057b` | Control flow destinations |
| Loop Identification | `loop_0x400575:` | Loop entry points |

Sources: [tests/analyzer/ifexit.rev:10-32]()

## Analysis Output Format

PLASMA generates structured pseudo-C output with comprehensive metadata and annotations that bridge assembly-level details with high-level program logic.

### Function Analysis Structure

```mermaid
graph LR
    FUNCTION["Function Definition"] --> FRAME["Frame Analysis<br/>frame_size = 24"]
    FRAME --> VARS["Variable Declarations<br/>Type Inference"]
    VARS --> BODY["Function Body<br/>Pseudo-C Logic"]
    
    BODY --> ASM["Assembly Annotations<br/># original instructions"]
    BODY --> HIGHLEVEL["High-Level Constructs<br/>if/loop/switch"]
    BODY --> REFS["Symbol References<br/>Function calls/Data access"]
    
    ASM --> ADDRS["Address Information<br/>0x400536: push rbp"]
    HIGHLEVEL --> FLOW["Control Flow<br/>Structured Logic"]
    REFS --> SYMBOLS["Symbol Resolution<br/>puts, exit, global_array"]
```

**Output Format Structure**: PLASMA generates layered analysis from assembly details to high-level program structure.

Sources: [tests/analyzer/ifexit.rev:1-6](), [tests/analyzer/arrays.rev:170-180]()

### Symbol and Address Resolution

The analysis provides complete symbol resolution and address mapping:

- **Function symbols**: `main`, `puts`, `printf`, `exit`
- **Global data symbols**: `global_array`, `global_string`, `global_ptr`
- **String literals**: `"this is a string.\n"`, `"exit"`, `"loop"`
- **Address references**: Precise instruction addresses with hex notation

Sources: [tests/analyzer/arrays.rev:185-208](), [tests/analyzer/switch.rev:183-213]()

These basic analysis examples demonstrate PLASMA's ability to reconstruct high-level program logic from binary code, providing detailed insights into data structures, control flow, and program organization through its sophisticated analysis engine.

---

# Page: Network Server Analysis

# Network Server Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/server_connection_handler.rev](tests/server_connection_handler.rev)
- [tests/server_main.rev](tests/server_main.rev)

</details>



This document covers PLASMA's analysis of a multithreaded network server example, demonstrating the disassembler's capabilities when analyzing socket-based communication, thread management, and network protocol handling. The example shows how PLASMA reconstructs pseudo-C code from a TCP server that accepts multiple concurrent connections.

For information about other analysis examples, see [Basic Analysis Examples](#7.1), [Control Flow Examples](#7.3), and [Game Logic Analysis](#7.4).

## Overview

The network server example consists of two main components analyzed by PLASMA: a main server function that sets up socket listening and connection acceptance, and a connection handler function that manages individual client sessions in separate threads. This example demonstrates PLASMA's ability to analyze complex system calls, thread creation patterns, and network communication protocols.

**Server Architecture Flow**

```mermaid
graph TD
    main_start["main() Entry Point"] --> socket_create["socket() System Call"]
    socket_create --> bind_port["bind() to Port 8888"]
    bind_port --> listen_start["listen() for Connections"]
    listen_start --> accept_loop["accept() Loop"]
    
    accept_loop --> connection_check{"Connection Accepted?"}
    connection_check -->|"Yes"| malloc_data["malloc() Thread Data"]
    connection_check -->|"No"| error_handling["Error Handling"]
    
    malloc_data --> pthread_create["pthread_create()"]
    pthread_create --> connection_handler["connection_handler()"]
    pthread_create --> accept_loop
    
    connection_handler --> send_greeting["Send Greeting Messages"]
    send_greeting --> recv_loop["recv() Loop"]
    recv_loop --> echo_data["Echo Received Data"]
    echo_data --> recv_loop
    recv_loop --> cleanup["free() and Thread Exit"]
    
    error_handling --> program_exit["Program Exit"]
    cleanup --> thread_end["Thread Termination"]
```

Sources: [tests/server_main.rev:1-106](), [tests/server_connection_handler.rev:1-78]()

## Main Server Function Analysis

The `main` function demonstrates classic TCP server initialization patterns that PLASMA successfully reconstructs into readable pseudo-C code.

**Socket Initialization Sequence**

```mermaid
graph LR
    socket_call["socket(2, 1, 0)"] --> socket_check{"Socket Valid?"}
    socket_check -->|"Success"| bind_setup["Setup sockaddr_in"]
    socket_check -->|"Failure"| perror_socket["perror() + exit"]
    
    bind_setup --> htons_call["htons(8888)"]
    htons_call --> bind_call["bind() Socket"]
    bind_call --> bind_check{"Bind Success?"}
    
    bind_check -->|"Success"| listen_call["listen(socket, 3)"]
    bind_check -->|"Failure"| perror_bind["perror() + exit"]
    
    listen_call --> accept_ready["Ready for Connections"]
```

Sources: [tests/server_main.rev:7-48]()

### Key Analysis Features

PLASMA identifies several important aspects of the server initialization:

| Component | Memory Location | Analysis Result |
|-----------|----------------|-----------------|
| Socket Creation | `*(rbp - 4)` | TCP socket (AF_INET, SOCK_STREAM) |
| Port Configuration | `htons(8888)` | Network byte order conversion |
| Socket Address | `rbp - 48` | `sockaddr_in` structure setup |
| Listen Backlog | `esi = 3` | Maximum pending connections |

The analysis shows PLASMA correctly identifies the socket family (`AF_INET = 2`), socket type (`SOCK_STREAM = 1`), and protocol (`0` for default TCP).

Sources: [tests/server_main.rev:7-11](), [tests/server_main.rev:22-32]()

## Connection Handling Thread Analysis

The `connection_handler` function demonstrates PLASMA's ability to analyze thread entry points and network communication patterns.

**Thread Communication Flow**

```mermaid
graph TD
    thread_entry["Thread Entry Point"] --> extract_socket["Extract Socket FD"]
    extract_socket --> greeting1["Send Welcome Message"]
    greeting1 --> greeting2["Send Prompt Message"]
    
    greeting2 --> recv_loop_entry["Enter recv() Loop"]
    recv_loop_entry --> recv_call["recv(socket, buffer, 2000, 0)"]
    
    recv_call --> recv_check{"Bytes Received?"}
    recv_check -->|"> 0"| echo_back["Echo Data Back"]
    recv_check -->|"= 0"| client_disconnect["Client Disconnected"]
    recv_check -->|"< 0"| recv_error["recv() Error"]
    
    echo_back --> recv_loop_entry
    
    client_disconnect --> puts_disconnect["puts() Disconnect Message"]
    recv_error --> perror_recv["perror() Error Message"]
    
    puts_disconnect --> cleanup_memory["free() Thread Data"]
    perror_recv --> cleanup_memory
    cleanup_memory --> thread_exit["Thread Return"]
```

Sources: [tests/server_connection_handler.rev:1-78]()

### Buffer Management and Protocol Handling

PLASMA identifies the connection handler's buffer management strategy:

- **Buffer Size**: 2000 bytes allocated on stack (`rbp - 2032`)
- **Socket Parameter**: Passed via thread argument structure (`*(rbp - 2040)`)
- **Message Storage**: String literals stored in `.text` section
- **Error Handling**: Distinguishes between clean disconnect and recv errors

The analysis reveals two predefined server messages:
- Greeting: `"Greetings! I am your connection handler!"` 
- Prompt: `"Now type something and i shall echo it back"`

Sources: [tests/server_connection_handler.rev:9-28](), [tests/server_connection_handler.rev:32-51]()

## Thread Management Pattern

The server demonstrates a thread-per-connection model that PLASMA analyzes effectively.

**Thread Creation Analysis**

```mermaid
graph LR
    accept_success["accept() Returns FD"] --> malloc_call["malloc(1) for Thread Data"]
    malloc_call --> store_socket["Store Socket in malloc'd Memory"]
    store_socket --> pthread_setup["Setup pthread_create() Args"]
    
    pthread_setup --> thread_params["Thread Parameters"]
    thread_params --> pthread_call["pthread_create()"]
    
    pthread_call --> thread_check{"Thread Created?"}
    thread_check -->|"Success"| continue_accept["Continue Accept Loop"]
    thread_check -->|"Failure"| thread_error["Thread Creation Error"]
    
    continue_accept --> next_accept["Next accept() Call"]
    thread_error --> program_terminate["Program Termination"]
```

Sources: [tests/server_main.rev:63-83]()

### Memory Management Pattern

PLASMA identifies the thread data allocation pattern:

1. **Allocation**: `malloc(1)` called for each connection
2. **Data Storage**: Socket FD stored in allocated memory
3. **Thread Parameter**: Pointer passed to `pthread_create`
4. **Cleanup**: `free()` called in connection handler before thread exit

This pattern ensures each thread has its own socket context while avoiding stack sharing issues between threads.

Sources: [tests/server_main.rev:65-77](), [tests/server_connection_handler.rev:71-76]()

## Error Handling Analysis

PLASMA successfully reconstructs the comprehensive error handling throughout the server code.

| Error Condition | Detection Method | Response Action |
|-----------------|------------------|-----------------|
| Socket Creation Failure | `socket() == -1` | `perror()` + `exit(1)` |
| Bind Failure | `bind() < 0` | `perror()` + `exit(1)` |
| Thread Creation Failure | `pthread_create() < 0` | `perror()` + `exit(1)` |
| Accept Failure | `accept() < 0` | `perror()` + `exit(1)` |
| Client Disconnect | `recv() == 0` | `puts()` + cleanup |
| Receive Error | `recv() == -1` | `perror()` + cleanup |

The analysis shows consistent error handling patterns using standard library functions for both fatal errors (server termination) and recoverable errors (individual connection cleanup).

Sources: [tests/server_main.rev:14-18](), [tests/server_main.rev:35-39](), [tests/server_connection_handler.rev:56-69]()

## System Call Integration

PLASMA demonstrates strong analysis of network-related system calls and their parameters.

**System Call Parameter Analysis**

```mermaid
graph TB
    subgraph "Socket Operations"
        socket_params["socket(AF_INET, SOCK_STREAM, 0)"]
        bind_params["bind(sockfd, sockaddr_in*, 16)"]
        listen_params["listen(sockfd, 3)"]
        accept_params["accept(sockfd, sockaddr_in*, socklen_t*)"]
    end
    
    subgraph "Network I/O"
        recv_params["recv(sockfd, buffer, 2000, 0)"]
        write_params["write(sockfd, message, strlen)"]
    end
    
    subgraph "Threading"
        pthread_params["pthread_create(thread_t*, NULL, handler, data)"]
        malloc_params["malloc(1)"]
        free_params["free(thread_data)"]
    end
    
    subgraph "Error Reporting"
        perror_calls["perror(error_string)"]
        puts_calls["puts(status_message)"]
    end
```

Sources: [tests/server_main.rev:7-11](), [tests/server_main.rev:32-46](), [tests/server_connection_handler.rev:37-50]()

This network server analysis demonstrates PLASMA's capability to reconstruct complex multithreaded network applications, showing clear separation between server setup, connection management, and per-client communication handling.

---

# Page: Control Flow Examples

# Control Flow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/break1.rev](tests/break1.rev)
- [tests/break2.rev](tests/break2.rev)
- [tests/break3.rev](tests/break3.rev)
- [tests/goto1.rev](tests/goto1.rev)
- [tests/or3.rev](tests/or3.rev)
- [tests/return1.rev](tests/return1.rev)

</details>



This document demonstrates PLASMA's control flow analysis capabilities through practical examples. These test cases show how PLASMA reconstructs high-level control structures (loops, conditionals, break statements, goto statements) from assembly code and presents them as readable pseudo-C output.

For basic program analysis patterns, see [Basic Analysis Examples](#7.1). For more complex program structures, see [Game Logic Analysis](#7.4).

## Control Flow Pattern Recognition

PLASMA analyzes assembly jump instructions and reconstructs them into structured control flow patterns. The analyzer identifies common programming constructs and presents them in a human-readable format with proper indentation and flow control keywords.

### Basic Loop Structures

PLASMA recognizes various loop patterns and reconstructs them with appropriate loop syntax. The simplest case involves a single loop with increment operations:

```mermaid
graph TD
    A["Entry Point"] --> B["Initialize Variables"]
    B --> C["Loop Condition Check"]
    C -->|"True"| D["Loop Body Execution"]
    D --> E["Variable Increment"]
    E --> C
    C -->|"False"| F["Exit Loop"]
    F --> G["Function Return"]
    
    subgraph "Assembly Addresses"
        H["0x400506-0x40051c: Setup"]
        I["0x400550: Loop Check"]
        J["0x40051e-0x40054c: Body"]
        K["0x400565: Return"]
    end
```

*Basic Loop Structure Pattern Recognition*

Sources: [tests/return1.rev:1-40](), [tests/break1.rev:1-54]()

### Break Statement Analysis

PLASMA identifies break statements by analyzing jump instructions that exit loop structures. The analyzer recognizes different types of break conditions and labels them appropriately:

```mermaid
graph TD
    A["loop_0x400550"] --> B{"Condition Check"}
    B -->|"*(rbp - 4) > 99"| C["break_0x400556"]
    B -->|"*(rbp - 4) == 5"| D["break_0x400524"]
    B -->|"*(rbp - 4) == 6"| E["break_0x40053b"]
    B -->|"Continue"| F["Increment Counter"]
    F --> A
    
    C --> G["Print '3'"]
    D --> H["Print '1'"]
    E --> I["Print '2'"]
    
    G --> J["ret_0x400565"]
    H --> J
    I --> J
```

*Break Statement Flow Analysis*

The analyzer creates labeled break points that correspond to assembly jump targets, making the control flow explicit.

Sources: [tests/return1.rev:8-39](), [tests/break1.rev:8-54](), [tests/break2.rev:8-67]()

## Complex Conditional Logic

### Compound Conditional Statements

PLASMA reconstructs complex conditional logic involving multiple comparisons and logical operations. The `and if` syntax demonstrates how the analyzer chains related conditions:

```mermaid
graph TD
    A["Initial Check"] --> B{"*(rbp - 4) > 99"}
    B -->|"True"| C{"*(rbp - 4) > 19"}
    C -->|"True"| D{"*(rbp - 4) > 9"}
    D -->|"True"| E{"*(rbp - 4) > 4"}
    E -->|"True"| F["goto ret_0x40059c"]
    
    B -->|"False"| G["Continue Loop"]
    C -->|"False"| G
    D -->|"False"| G
    E -->|"False"| G
    
    G --> H["Check *(rbp - 4) != 55"]
    H -->|"True"| I["break_0x400574"]
    H -->|"False"| J["Print '1' and Continue"]
```

*Compound Conditional Logic Pattern*

The `and if` construct shows how PLASMA identifies sequential conditions that must all be true for a branch to execute.

Sources: [tests/or3.rev:14-24](), [tests/break3.rev:28-63]()

### Nested Conditional Structures

Complex nested if-else statements are reconstructed with proper indentation and flow control:

| Pattern Type | Assembly Pattern | Pseudo-C Reconstruction |
|--------------|------------------|-------------------------|
| Simple If | `cmp` + `jne` | `if (condition) { ... }` |
| If-Else Chain | Multiple `cmp` + `jne` | `if (...) { } else if (...) { }` |
| Nested If | Jump target within branch | Indented `if` blocks |
| Compound And | Sequential conditions | `and if (condition)` |

Sources: [tests/break3.rev:28-63](), [tests/goto1.rev:9-73]()

## Nested Loop Structures

### Multi-Level Loop Nesting

PLASMA identifies nested loop structures and presents them with appropriate indentation levels:

```mermaid
graph TD
    A["Outer Loop Start"] --> B["loop_0x40058d"]
    B --> C{"Outer Condition"}
    C -->|"False"| D["Inner Loop Start"]
    D --> E["loop_0x40055d"]
    E --> F{"Inner Condition 1"}
    F -->|"True"| G["break_0x40056d"]
    F -->|"False"| H{"Inner Condition 2"}
    H -->|"True"| I["break_0x40056d"]
    H -->|"False"| J{"Inner Condition 3"}
    J -->|"True"| K["break_0x400537"]
    K --> L["Print '2'"]
    L --> G
    J -->|"False"| M{"Inner Condition 4"}
    M -->|"True"| N["Infinite Loop"]
    M -->|"False"| O["Increment and Continue"]
    O --> E
    
    G --> P["Outer Loop Continue"]
    P --> Q["Increment Outer Counter"]
    Q --> B
    
    C -->|"True"| R["Function Return"]
```

*Nested Loop Structure Analysis*

The analyzer maintains proper nesting levels and identifies break statements that exit to different loop levels.

Sources: [tests/break2.rev:8-67]()

### Infinite Loop Detection

PLASMA identifies infinite loops and presents them with appropriate syntax:

```c
for (;;) {
    loop_0x400549:
    0x400549: edi = 0x400638 "3"
    0x40054e: call puts
    0x400553: jmp loop_0x400549
} ; loop_0x400549
```

Sources: [tests/break2.rev:50-55](), [tests/break3.rev:55-60]()

## Goto Statement Reconstruction

### Unconditional Jump Analysis

PLASMA reconstructs goto statements from unconditional jump instructions, maintaining the original control flow logic:

```mermaid
graph TD
    A["Function Entry"] --> B{"Random Value Check"}
    B -->|"== 0"| C["Print 'NULL'"]
    C --> D["goto 0x4005f6"]
    D --> E["Error Exit Path"]
    
    B -->|"!= 0"| F["Main Loop"]
    F --> G["Set Value to 5"]
    G --> H["Inner Loop"]
    H --> I{"Value > 99"}
    I -->|"True"| J["break_0x4005db"]
    J --> K["Normal Exit"]
    
    I -->|"False"| L["Print Messages"]
    L --> M["Nested Loop"]
    M --> N{"Random Check"}
    N -->|"== 1"| O["goto restart"]
    O --> F
    N -->|"== 2"| P["goto stop"]
    P --> Q["Stop Path"]
    Q --> E
    
    N -->|"Other"| R["Continue Nested"]
    R --> M
```

*Goto Statement Flow Reconstruction*

The analyzer preserves the original program logic while making goto statements explicit in the pseudo-C output.

Sources: [tests/goto1.rev:1-74]()

### Label Generation

PLASMA generates meaningful labels for jump targets based on their context:

| Label Type | Pattern | Example |
|------------|---------|---------|
| Loop Labels | `loop_0x[address]` | `loop_0x400550` |
| Break Labels | `break_0x[address]` | `break_0x400556` |
| Return Labels | `ret_0x[address]` | `ret_0x400565` |
| Goto Targets | `0x[address]` | `0x4005f6` |

Sources: [tests/return1.rev:9-39](), [tests/goto1.rev:12-73]()

## Control Flow Graph Construction

PLASMA constructs control flow graphs that map assembly addresses to high-level constructs. The analysis identifies:

- **Entry points**: Function beginnings and loop starts
- **Decision points**: Conditional branches and comparisons  
- **Exit points**: Function returns and loop breaks
- **Jump targets**: Goto destinations and loop continuations

The resulting pseudo-C maintains the original program semantics while providing readable structure through proper indentation, meaningful labels, and reconstructed control flow keywords.

Sources: [tests/return1.rev:1-40](), [tests/or3.rev:1-45](), [tests/break1.rev:1-54](), [tests/break2.rev:1-67](), [tests/break3.rev:1-73](), [tests/goto1.rev:1-74]()

---

# Page: Game Logic Analysis

# Game Logic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/andor1.rev](tests/andor1.rev)
- [tests/andor2.rev](tests/andor2.rev)
- [tests/or2.rev](tests/or2.rev)
- [tests/pendu____main.rev](tests/pendu____main.rev)
- [tests/pendu__main.rev](tests/pendu__main.rev)

</details>



This document analyzes PLASMA's capabilities for reverse engineering game logic implementations, focusing on state management, control flow patterns, and memory allocation strategies found in interactive applications. The examples demonstrate PLASMA's analysis of a complete hangman game implementation and various control flow constructs.

For basic program analysis patterns, see [Basic Analysis Examples](#7.1). For network-based applications, see [Network Server Analysis](#7.2).

## Hangman Game Implementation

The primary example showcases a complete hangman game implementation with menu-driven interface, dynamic memory allocation, and comprehensive game state management.

### Game Architecture Overview

```mermaid
graph TB
    subgraph "Game Entry Points"
        MAIN_ENTRY["_main"] 
        INIT_ENTRY["___main"]
    end
    
    subgraph "Game State"
        MENU_LOOP["Menu Loop"]
        GAME_LOOP["Game Loop"]
        WORD_STATE["Word State"]
        CHANCE_STATE["Chance Counter"]
    end
    
    subgraph "Core Functions"
        MOT_ALEATOIRE["motAleatoire"]
        VERIFICATION["verification"]
        MAJ["maj"]
    end
    
    subgraph "Memory Management"
        MALLOC_CALL["malloc"]
        ALLOCA_CALL["__alloca"]
        STACK_VARS["Stack Variables"]
    end
    
    INIT_ENTRY --> MAIN_ENTRY
    MAIN_ENTRY --> MENU_LOOP
    MENU_LOOP --> GAME_LOOP
    GAME_LOOP --> WORD_STATE
    GAME_LOOP --> CHANCE_STATE
    GAME_LOOP --> MOT_ALEATOIRE
    GAME_LOOP --> VERIFICATION
    GAME_LOOP --> MAJ
    MAIN_ENTRY --> MALLOC_CALL
    MAIN_ENTRY --> ALLOCA_CALL
    MAIN_ENTRY --> STACK_VARS
```

Sources: [tests/pendu__main.rev:1-220](), [tests/pendu____main.rev:1-56]()

### Game State Management

The hangman game demonstrates sophisticated state management through multiple stack-allocated variables and dynamic memory allocation:

| Variable | Stack Offset | Purpose | Usage Pattern |
|----------|--------------|---------|---------------|
| `*(ebp - 12)` | -12 | Current chances remaining | Decremented on wrong guesses |
| `*(ebp - 16)` | -16 | Initial chances (default 10) | Set via menu option 2 |
| `*(ebp - 20)` | -20 | Menu selection | User input for menu navigation |
| `*(ebp - 24)` | -24 | Guessed letters array pointer | malloc'd, tracks letter state |
| `*(ebp - 28)` | -28 | Word length | Calculated via strlen |
| `*(ebp - 36)` | -36 | Correct letters found | Win condition check |
| `*(ebp - 168)` | -168 | Secret word buffer | 160-byte stack buffer |

The game maintains persistent state across menu interactions, preserving chance settings between game sessions.

Sources: [tests/pendu__main.rev:15-18](), [tests/pendu__main.rev:43-58](), [tests/pendu__main.rev:74-76]()

### Memory Allocation Pattern

```mermaid
graph LR
    subgraph "Dynamic Allocation"
        WORD_LEN["Word Length * 4"]
        MALLOC_CALL["malloc call"]
        LETTER_ARRAY["Letter State Array"]
    end
    
    subgraph "Stack Allocation"
        WORD_BUFFER["160-byte Word Buffer"]
        LOCAL_VARS["Local Variables"]
        TEMP_VARS["Temporary Variables"]
    end
    
    subgraph "Initialization"
        ZERO_INIT["Zero Initialize Array"]
        LOOP_INIT["Loop Counter Reset"]
    end
    
    WORD_LEN --> MALLOC_CALL
    MALLOC_CALL --> LETTER_ARRAY
    LETTER_ARRAY --> ZERO_INIT
    ZERO_INIT --> LOOP_INIT
    
    WORD_BUFFER --> LOCAL_VARS
    LOCAL_VARS --> TEMP_VARS
```

The game allocates memory dynamically based on word length, with each letter requiring 4 bytes for state tracking (integer array for guessed letter flags).

Sources: [tests/pendu__main.rev:52-56](), [tests/pendu__main.rev:58-71]()

### Game Flow Control

The main game loop implements a nested structure with multiple exit conditions:

```mermaid
graph TD
    MENU_START["Menu Display"] --> USER_INPUT["User Input"]
    USER_INPUT --> OPTION_CHECK{"Option Check"}
    
    OPTION_CHECK -->|"Option 1"| GAME_INIT["Game Initialization"]
    OPTION_CHECK -->|"Option 2"| CHANCE_CONFIG["Chance Configuration"]
    OPTION_CHECK -->|"Option 3"| EXIT["Program Exit"]
    OPTION_CHECK -->|"Invalid"| MENU_START
    
    GAME_INIT --> WORD_GEN["Word Generation"]
    WORD_GEN --> MEMORY_ALLOC["Memory Allocation"]
    MEMORY_ALLOC --> GAME_LOOP_START["Game Loop Start"]
    
    GAME_LOOP_START --> WIN_CHECK{"Win Check"}
    WIN_CHECK -->|"All Letters Found"| WIN_MSG["Victory Message"]
    WIN_CHECK -->|"Continue"| CHANCE_CHECK{"Chances Check"}
    
    CHANCE_CHECK -->|"Chances > 0"| DISPLAY_WORD["Display Word State"]
    CHANCE_CHECK -->|"Chances = 0"| LOSE_MSG["Defeat Message"]
    
    DISPLAY_WORD --> LETTER_INPUT["Letter Input"]
    LETTER_INPUT --> VERIFY["Verification Function"]
    VERIFY --> GAME_LOOP_START
    
    WIN_MSG --> MENU_START
    LOSE_MSG --> MENU_START
    CHANCE_CONFIG --> MENU_START
```

Sources: [tests/pendu__main.rev:20-214](), [tests/pendu__main.rev:36-212]()

### Input Processing and Validation

The game implements sophisticated input handling with character normalization:

```mermaid
graph LR
    subgraph "Input Processing"
        GETCHAR["getchar()"]
        MAJ_FUNC["maj() function"]
        NEWLINE_FILTER["Newline Filter Loop"]
    end
    
    subgraph "Character Validation"
        CHAR_COMPARE["Character Comparison"]
        UPPERCASE_CONVERT["Uppercase Conversion"]
        VALID_CHAR["Valid Character"]
    end
    
    subgraph "Game State Update"
        VERIFY_FUNC["verification() function"]
        STATE_UPDATE["Update Letter Array"]
        COUNTER_UPDATE["Update Counters"]
    end
    
    GETCHAR --> NEWLINE_FILTER
    NEWLINE_FILTER --> MAJ_FUNC
    MAJ_FUNC --> UPPERCASE_CONVERT
    UPPERCASE_CONVERT --> VALID_CHAR
    VALID_CHAR --> VERIFY_FUNC
    VERIFY_FUNC --> STATE_UPDATE
    STATE_UPDATE --> COUNTER_UPDATE
```

The input loop filters newline characters and applies character case normalization before processing user guesses.

Sources: [tests/pendu__main.rev:124-136](), [tests/pendu__main.rev:145-153]()

## Control Flow Pattern Analysis

The codebase includes several examples demonstrating complex control flow patterns that PLASMA can analyze effectively.

### Logical Operator Patterns

The `andor1.rev` and `andor2.rev` examples showcase different approaches to compound conditional expressions:

```mermaid
graph TD
    subgraph "AND/OR Pattern 1"
        COND1_A["*(rbp - 4) <= 9"]
        COND2_A["*(rbp - 8) <= 9"]
        AND_RESULT_A["Both True"]
        OR_BRANCH_A["*(rbp - 4) == *(rbp - 12)"]
    end
    
    subgraph "AND/OR Pattern 2"
        COND1_B["*(rbp - 4) <= 9"]
        COND2_B["*(rbp - 8) <= 9"]
        AND_RESULT_B["Both True"]
        NESTED_LOOPS["Nested Loop Structure"]
    end
    
    COND1_A --> AND_RESULT_A
    COND2_A --> AND_RESULT_A
    AND_RESULT_A --> OR_BRANCH_A
    
    COND1_B --> AND_RESULT_B
    COND2_B --> AND_RESULT_B
    AND_RESULT_B --> NESTED_LOOPS
```

These patterns demonstrate how PLASMA reconstructs complex boolean logic from assembly-level conditional jumps.

Sources: [tests/andor1.rev:8-22](), [tests/andor2.rev:8-22]()

### Loop Exit Conditions

The `or2.rev` example demonstrates multiple exit conditions within a single loop structure:

```mermaid
graph LR
    subgraph "Multiple OR Conditions"
        TIME_INIT["time(0) initialization"]
        LOOP_START["Loop Entry"]
        COND1["value > 99"]
        COND2["value > 19"]
        COND3["value > 9"]
        COND4["value > 4"]
        EXIT_POINT["Loop Exit"]
        INCREMENT["value += 1"]
    end
    
    TIME_INIT --> LOOP_START
    LOOP_START --> COND1
    COND1 --> COND2
    COND2 --> COND3
    COND3 --> COND4
    COND4 --> EXIT_POINT
    LOOP_START --> INCREMENT
    INCREMENT --> LOOP_START
```

This pattern shows how PLASMA handles cascading conditional checks within loop structures.

Sources: [tests/or2.rev:10-28]()

## Initialization and Runtime Setup

The system initialization demonstrates PLASMA's ability to analyze runtime environment setup:

### Constructor and Destructor Management

```mermaid
graph TD
    subgraph "Runtime Initialization"
        MAIN_CHECK["Runtime Check"]
        CTOR_LIST["___CTOR_LIST__ Access"]
        CTOR_COUNT["Constructor Count"]
        CTOR_LOOP["Constructor Loop"]
    end
    
    subgraph "Cleanup Registration"
        DTORS_FUNC["___do_global_dtors"]
        ATEXIT_REG["atexit Registration"]
        CLEANUP_SETUP["Cleanup Setup"]
    end
    
    MAIN_CHECK --> CTOR_LIST
    CTOR_LIST --> CTOR_COUNT
    CTOR_COUNT --> CTOR_LOOP
    CTOR_LOOP --> DTORS_FUNC
    DTORS_FUNC --> ATEXIT_REG
    ATEXIT_REG --> CLEANUP_SETUP
```

The initialization code handles global constructor execution and destructor registration, demonstrating C runtime integration patterns.

Sources: [tests/pendu____main.rev:6-50](), [tests/pendu____main.rev:38-49]()

## Key Analysis Insights

PLASMA's game logic analysis capabilities demonstrate several important reverse engineering features:

1. **State Tracking**: Complex variable relationships across multiple stack frames
2. **Memory Pattern Recognition**: Dynamic allocation patterns and buffer management
3. **Control Flow Reconstruction**: Nested loops and complex conditional logic
4. **Function Call Analysis**: Inter-function communication and parameter passing
5. **Runtime Integration**: System initialization and cleanup procedures

The hangman game serves as an excellent example of how PLASMA can reconstruct high-level application logic from low-level assembly code, making it accessible for security analysis and program understanding.

Sources: [tests/pendu__main.rev:1-220](), [tests/pendu____main.rev:1-56](), [tests/andor1.rev:1-41](), [tests/andor2.rev:1-57](), [tests/or2.rev:1-36]()

---

# Page: System Initialization Examples

# System Initialization Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/analyzer/overlap.rev](tests/analyzer/overlap.rev)
- [tests/analyzer/regsim.rev](tests/analyzer/regsim.rev)
- [tests/andor5.rev](tests/andor5.rev)
- [tests/andor6.rev](tests/andor6.rev)
- [tests/pendu___imp___cexit.rev](tests/pendu___imp___cexit.rev)

</details>



This document provides examples of how PLASMA analyzes program initialization sequences, runtime setup procedures, and exit handling mechanisms. The examples demonstrate PLASMA's ability to decompile and understand C runtime integration, argument parsing, environment variable setup, and program termination flows.

For information about the core system initialization of PLASMA itself, see [System Initialization](#4.2). For basic program analysis examples, see [Basic Analysis Examples](#7.1).

## Program Entry Points

PLASMA identifies and decompiles various program entry point patterns, from simple embedded-style `_start` functions to complex Windows C runtime initialization sequences.

### Simple Entry Point Pattern

The most basic pattern involves a `_start` function that calls `main` and handles program termination:

**Entry Point Flow**
```mermaid
graph TD
    START["_start"] --> MAIN_CALL["call main"]
    MAIN_CALL --> NORETURN["call __noreturn"]
    NORETURN --> LOOP["__noreturn: jmp __noreturn"]
    
    MAIN_FUNC["main function"] --> FRAME_SETUP["push rbp"]
    FRAME_SETUP --> INIT_VAR["rax = 0"]
    INIT_VAR --> LOGIC["program logic"]
    LOGIC --> CLEANUP["leave"]
    CLEANUP --> RETURN["ret"]
```

Sources: [tests/analyzer/regsim.rev:12-14]()

### Main Function Initialization Patterns

Common initialization patterns in `main` functions include random number generator setup and time-based seeding:

**Random Number Generator Setup**
```mermaid
graph LR
    MAIN_START["main entry"] --> TIME_CALL["call time"]
    TIME_CALL --> SRAND_SETUP["edi = eax"]
    SRAND_SETUP --> SRAND_CALL["call srand"]
    SRAND_CALL --> RAND_CALLS["call rand (multiple)"]
    RAND_CALLS --> LOGIC["program logic"]
```

Sources: [tests/andor6.rev:3-11](), [tests/andor5.rev:4-11]()

## C Runtime Initialization

PLASMA decompiles complex C runtime initialization sequences, revealing the complete startup process for Windows executables using the MinGW/MSYS2 runtime.

### Windows C Runtime Startup Sequence

The `__imp___cexit` function demonstrates a comprehensive C runtime initialization:

**C Runtime Initialization Flow**
```mermaid
graph TD
    CEXIT_START["__imp___cexit"] --> STACK_SETUP["push ebp, push ebx, esp adjustments"]
    STACK_SETUP --> EXCEPTION_HANDLER["SetUnhandledExceptionFilter"]
    EXCEPTION_HANDLER --> FP_RESET["__fpreset"]
    FP_RESET --> GETMAINARGS["___getmainargs"]
    GETMAINARGS --> FMODE_SETUP["___p__fmode"]
    FMODE_SETUP --> RELOCATOR["__pei386_runtime_relocator"]
    RELOCATOR --> ENVIRON_SETUP["___p__environ"]
    ENVIRON_SETUP --> MAIN_CALL["call _main"]
    MAIN_CALL --> EXIT_CLEANUP["__cexit"]
    EXIT_CLEANUP --> PROCESS_EXIT["ExitProcess@4"]
```

Sources: [tests/pendu___imp___cexit.rev:1-87]()

### Runtime Component Details

The initialization process involves several critical runtime components:

| Component | Function | Purpose |
|-----------|----------|---------|
| `_SetUnhandledExceptionFilter@4` | Exception handling setup | Establishes global exception handler |
| `__fpreset` | Floating point reset | Initializes floating point unit |
| `___getmainargs` | Argument parsing | Extracts command line arguments |
| `___p__fmode` | File mode setup | Configures default file modes |
| `__pei386_runtime_relocator` | Runtime relocation | Applies runtime relocations |
| `___p__environ` | Environment setup | Initializes environment variables |

Sources: [tests/pendu___imp___cexit.rev:9-44]()

## Argument and Environment Setup

The argument parsing and environment setup process involves multiple steps to prepare the execution environment for the main program.

### Argument Processing Flow

**Argument and Environment Initialization**
```mermaid
graph TD
    GETMAINARGS["___getmainargs call"] --> ARG_EXTRACT["Extract argc, argv, envp"]
    ARG_EXTRACT --> FMODE_PTR["___p__fmode call"]
    FMODE_PTR --> FMODE_SET["Set file mode"]
    FMODE_SET --> ENVIRON_PTR["___p__environ call"]
    ENVIRON_PTR --> ENVIRON_SETUP["Setup environment pointer"]
    ENVIRON_SETUP --> STACK_ALIGN["Stack alignment (esp &= -16)"]
    STACK_ALIGN --> MAIN_PARAMS["Push envp, argv, argc"]
    MAIN_PARAMS --> MAIN_EXEC["call _main"]
```

The decompiled code shows the argument setup process:
- Arguments are stored at memory locations like `0x404000` and `0x404004`
- Environment pointer is retrieved and placed on stack
- Stack is aligned to 16-byte boundaries before main call

Sources: [tests/pendu___imp___cexit.rev:21-51]()

## I/O Mode Configuration

The runtime initialization includes detailed I/O mode setup for standard file handles:

### File Mode Setup Process

**I/O Stream Configuration**
```mermaid
graph TD
    IOB_CHECK["Check _iob pointer"] --> MODE_BRANCH{"_iob value check"}
    MODE_BRANCH -->|"!= 0"| SETMODE_CALL["__setmode call"]
    MODE_BRANCH -->|"== 0"| SKIP_SETUP["Skip mode setup"]
    SETMODE_CALL --> STDIN_CHECK{"Check stdin mode"}
    STDIN_CHECK -->|"!= -32"| STDIN_SETUP["Setup stdin mode"]
    STDIN_CHECK -->|"== -32"| STDOUT_CHECK{"Check stdout mode"}
    STDOUT_CHECK -->|"!= -64"| STDOUT_SETUP["Setup stdout mode"]
    STDOUT_SETUP --> MAIN_READY["Ready for main"]
    STDIN_SETUP --> STDOUT_CHECK
```

The code reveals sophisticated I/O stream initialization:
- Checks for different file handle values (-32, -64)
- Configures stdin, stdout, and stderr modes
- Uses offsets like `*(ebx + 16)`, `*(ecx + 48)`, `*(ecx + 80)` for different streams

Sources: [tests/pendu___imp___cexit.rev:56-84]()

## Exit Procedures

PLASMA captures the complete program termination sequence, showing how programs clean up and exit properly.

### Exit Handler Chain

**Program Termination Flow**
```mermaid
graph LR
    MAIN_RETURN["main returns"] --> EAX_PRESERVE["ebx = eax (save return code)"]
    EAX_PRESERVE --> CEXIT_CALL["call __cexit"]
    CEXIT_CALL --> EXIT_CODE["Push return code"]
    EXIT_CODE --> PROCESS_EXIT["call _ExitProcess@4"]
    PROCESS_EXIT --> TERMINATED["Program terminated"]
```

The exit sequence preserves the main function's return value and ensures proper cleanup through the C runtime's `__cexit` function before calling the Windows API `ExitProcess@4`.

Sources: [tests/pendu___imp___cexit.rev:51-56]()

## Stack and Register Analysis

PLASMA's register simulation capabilities allow it to track initialization values and stack operations throughout the startup process.

### Register Tracking Example

**Register State Tracking**
```mermaid
graph TD
    REG_INIT["Register initialization"] --> EBP_SETUP["ebp = esp"]
    EBP_SETUP --> EBX_CALC["ebx = ebp - 8"]
    EBX_CALC --> STACK_VARS["Stack variable allocation"]
    STACK_VARS --> CONST_LOAD["Load constants (0x404000, etc.)"]
    CONST_LOAD --> CALL_PREP["Prepare function call parameters"]
```

The analysis shows how PLASMA tracks:
- Stack pointer adjustments (`esp -= 36`)
- Base pointer relationships (`ebx = ebp - 8`)
- Memory address calculations (`eax = 0x404000`)
- Parameter passing through stack and registers

Sources: [tests/pendu___imp___cexit.rev:2-21]()

## Analysis Capabilities

These examples demonstrate PLASMA's ability to:

1. **Reconstruct complete initialization sequences** from disassembled binary code
2. **Identify C runtime patterns** across different compiler toolchains
3. **Track complex control flow** including loops and conditional branches
4. **Understand argument passing conventions** for both internal and external function calls  
5. **Analyze memory layout and stack operations** during program startup
6. **Decompile system call interfaces** and API interactions

The decompiled output provides human-readable pseudo-C code that makes these complex initialization sequences understandable for reverse engineering and security analysis purposes.

Sources: [tests/pendu___imp___cexit.rev:1-87](), [tests/analyzer/regsim.rev:12-36](), [tests/andor6.rev:1-33](), [tests/andor5.rev:1-38]()

---

# Page: Security Testing Example

# Security Testing Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/canary_plt.bin](tests/canary_plt.bin)
- [tests/canary_plt.c](tests/canary_plt.c)

</details>



This section demonstrates PLASMA's capabilities for analyzing binaries with security mechanisms, specifically focusing on stack canary protection and Procedure Linkage Table (PLT) analysis. The example uses a test program designed to trigger stack protection mechanisms and shows how PLASMA can identify and analyze security-related code patterns.

For information about other test programs and analysis examples, see [Basic Analysis Examples](#7.1) and [Control Flow Examples](#7.3).

## Test Program Overview

The security testing example centers around a simple C program that demonstrates stack canary protection mechanisms. The test program contains deliberate vulnerabilities to showcase PLASMA's ability to analyze security-relevant code patterns.

```mermaid
graph TD
    SOURCE["canary_plt.c<br/>Source Program"]
    BINARY["canary_plt.bin<br/>ELF Binary"]
    MAIN["main()<br/>Entry Point"]
    BUFFER["char c[128]<br/>Stack Buffer"]
    LOOP["while(i < 100)<br/>Loop Construct"]
    CANARY["__stack_chk_fail<br/>Security Function"]
    
    SOURCE --> BINARY
    BINARY --> MAIN
    MAIN --> BUFFER
    MAIN --> LOOP
    BINARY --> CANARY
    
    LOOP --> BUFFER
```

**Test Program Analysis Flow**

The test program in [tests/canary_plt.c:1-13]() creates a scenario where stack protection mechanisms can be observed and analyzed.

Sources: tests/canary_plt.c

## Stack Canary Protection Analysis

The compiled binary demonstrates how modern compilers integrate stack canary protection into executables. PLASMA can identify and analyze these security mechanisms during disassembly and decompilation.

| Security Mechanism | Function | Purpose |
|-------------------|----------|---------|
| Stack Canary | `__stack_chk_fail` | Detects stack buffer overflows |
| PLT Entry | Dynamic linking | Resolves security function addresses |
| Stack Frame Layout | Compiler-generated | Protects return addresses |

```mermaid
graph LR
    subgraph "Program Execution"
        ENTRY["main() Entry"]
        SETUP["Stack Setup"]
        CANARY_INIT["Canary Initialization"]
        BUFFER_OPS["Buffer Operations"]
        CANARY_CHECK["Canary Validation"]
        EXIT["Function Exit"]
    end
    
    subgraph "Security Layer"
        STACK_CHK["__stack_chk_fail"]
        PLT_ENTRY["PLT Resolution"]
        GLIBC["GLIBC_2.4 Symbol"]
    end
    
    ENTRY --> SETUP
    SETUP --> CANARY_INIT
    CANARY_INIT --> BUFFER_OPS
    BUFFER_OPS --> CANARY_CHECK
    CANARY_CHECK --> EXIT
    
    CANARY_CHECK --> STACK_CHK
    STACK_CHK --> PLT_ENTRY
    PLT_ENTRY --> GLIBC
```

**Stack Protection Workflow**

The binary contains references to `__stack_chk_fail@@GLIBC_2.4` which PLASMA can identify and analyze during the disassembly process.

Sources: tests/canary_plt.bin

## PLT and Dynamic Linking Analysis

PLASMA's analysis of the test binary reveals the Procedure Linkage Table structure and dynamic symbol resolution mechanisms that are crucial for security analysis.

```mermaid
graph TB
    subgraph "ELF Binary Structure"
        ELF_HEADER["ELF Header"]
        SECTIONS["Program Sections"]
        PLT_SECTION[".plt Section"]
        GOT_SECTION[".got.plt Section"]
        DYNSYM[".dynsym Section"]
    end
    
    subgraph "Dynamic Symbols"
        LIBC_START["__libc_start_main"]
        STACK_CHK_FAIL["__stack_chk_fail"]
        GMON_START["__gmon_start__"]
    end
    
    subgraph "PLASMA Analysis"
        DISASM["Disassembler"]
        SYMBOL_RES["Symbol Resolution"]
        CFG_BUILD["Control Flow Graph"]
    end
    
    ELF_HEADER --> SECTIONS
    SECTIONS --> PLT_SECTION
    SECTIONS --> GOT_SECTION
    SECTIONS --> DYNSYM
    
    DYNSYM --> LIBC_START
    DYNSYM --> STACK_CHK_FAIL
    DYNSYM --> GMON_START
    
    PLT_SECTION --> DISASM
    GOT_SECTION --> SYMBOL_RES
    DYNSYM --> CFG_BUILD
```

**Binary Structure and Security Symbols**

The binary structure shows how security-related functions are integrated into the dynamic linking mechanism that PLASMA analyzes.

Sources: tests/canary_plt.bin

## PLASMA Security Analysis Capabilities

When analyzing the canary test program, PLASMA demonstrates several key capabilities for security-focused reverse engineering:

### Symbol Recognition
- Identifies `__stack_chk_fail` as a security-related function call
- Maps PLT entries to their corresponding dynamic symbols
- Resolves GLIBC version requirements for security functions

### Control Flow Analysis
- Traces execution paths that lead to security function calls
- Identifies stack frame setup and teardown sequences
- Maps relationships between buffer operations and protection checks

### Memory Layout Analysis
- Analyzes stack frame structure including canary placement
- Identifies buffer allocations and their potential overflow conditions
- Maps the relationship between local variables and protection mechanisms

```mermaid
graph LR
    subgraph "Source Code Analysis"
        MAIN_FUNC["main() function"]
        INT_I["int i = 0"]
        CHAR_ARRAY["char c[128]"]
        WHILE_LOOP["while (i < 100)"]
        ASSIGNMENT["c[i] = 'a'"]
    end
    
    subgraph "PLASMA Analysis Output"
        PSEUDO_C["Pseudo-C Generation"]
        AST_NODES["AST Node Analysis"]
        SECURITY_NOTES["Security Annotations"]
    end
    
    subgraph "Security Detection"
        BUFFER_ANALYSIS["Buffer Size Analysis"]
        OVERFLOW_DETECTION["Potential Overflow Detection"]
        PROTECTION_MAPPING["Protection Mechanism Mapping"]
    end
    
    MAIN_FUNC --> PSEUDO_C
    CHAR_ARRAY --> BUFFER_ANALYSIS
    WHILE_LOOP --> OVERFLOW_DETECTION
    ASSIGNMENT --> PROTECTION_MAPPING
    
    PSEUDO_C --> AST_NODES
    AST_NODES --> SECURITY_NOTES
```

**Security Analysis Integration**

PLASMA's analysis pipeline can identify security-relevant patterns in both the source-level constructs and the compiled binary protection mechanisms.

Sources: tests/canary_plt.c, tests/canary_plt.bin

## Usage in Security Testing Workflows

The canary PLT example demonstrates how PLASMA can be integrated into security testing and vulnerability analysis workflows:

### Binary Security Assessment
1. Load the test binary using PLASMA's ELF loader
2. Identify security-related symbols in the PLT
3. Analyze control flow paths to security functions
4. Generate pseudo-C output showing protection mechanisms

### Vulnerability Pattern Recognition
1. Identify buffer allocation patterns
2. Trace data flow to buffer operations  
3. Map protection mechanism coverage
4. Assess effectiveness of security controls

### Reverse Engineering Security Mechanisms
1. Disassemble compiler-generated protection code
2. Understand stack canary implementation details
3. Analyze PLT/GOT interaction for security functions
4. Document security mechanism behavior

This test case serves as a foundation for more complex security analysis scenarios where PLASMA's multi-architecture support and detailed disassembly capabilities provide comprehensive insight into binary security mechanisms.

Sources: tests/canary_plt.c, tests/canary_plt.bin