<!-- source: DeepWiki mcp.deepwiki.com · repo plasma-disassembler/plasma · page 2 Getting Started · fetched 2026-11-16 -->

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

