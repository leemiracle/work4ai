# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of r2dec-js, a decompiler plugin for the radare2 reverse engineering framework. r2dec converts assembly language instructions into human-readable pseudo-C code, making binary analysis more accessible and efficient.

For installation instructions and basic usage, see [User Guide](#2). For detailed technical architecture information, see [Architecture](#3). For development and contribution guidelines, see [Development](#4).

## What is r2dec

r2dec-js is a radare2 plugin that transforms disassembled code into pseudo-C representations. The plugin integrates seamlessly with radare2's analysis pipeline, providing decompilation capabilities through the `pdd` command family.

**Core Workflow:**
1. Load binary file into radare2
2. Analyze function with `af` command  
3. Decompile with `pdd` command
4. View pseudo-C output alongside or instead of assembly

The plugin supports multiple output formats including standalone pseudo-C, side-by-side assembly comparison, HTML output, and integration as radare2 comments.

**Sources:** [README.md:1-192]()

## Core Capabilities

| Feature | Description | Command |
|---------|-------------|---------|
| Basic Decompilation | Convert function to pseudo-C | `pdd` |
| Assembly Comparison | Show pseudo-C alongside assembly | `pdda` |
| Block Structure | Display only control flow blocks | `pddb` |
| Offset Display | Show pseudo-C with address offsets | `pddo` |
| Comment Integration | Insert pseudo-C as radare2 comments | `pdd*` |
| Issue Reporting | Generate debugging data | `pddi` |
| HTML Output | Web-formatted output | `pdd --html` |

### Configuration Options

r2dec supports extensive customization through environment variables that can be set in `.radare2rc`:

- `r2dec.asm` - Show assembly alongside pseudo-C
- `r2dec.blocks` - Display only block structures
- `r2dec.casts` - Control cast visibility in output
- `r2dec.debug` - Enable debug mode for development
- `r2dec.theme` - Set color theme for output
- `r2dec.xrefs` - Include cross-references in pseudo-C

**Sources:** [README.md:37-88]()

## System Architecture

### Plugin Integration Architecture

```mermaid
graph TB
    subgraph "radare2_core" ["radare2 Core Framework"]
        A["RCore"] --> B["RCorePlugin System"]
        B --> C["Command Registration"]
    end
    
    subgraph "r2dec_c_layer" ["C Plugin Layer"]
        C --> D["r2dec_plugin_c"]
        D --> E["ExecContext"]
        E --> F["r2dec_c"]
        F --> G["quickjs_runtime"]
    end
    
    subgraph "javascript_layer" ["JavaScript Execution Layer"]
        G --> H["js_r2dec_plugin_js"]
        H --> I["libdec_core_js"]
        I --> J["r2util_js"]
        I --> K["arch_modules"]
    end
    
    subgraph "architecture_support" ["Architecture Handlers"]
        K --> L["arm_js"]
        K --> M["x86_handlers"] 
        K --> N["riscv_js"]
        K --> O["mips_ppc_others"]
    end
    
    subgraph "output_system" ["Output Generation"]
        I --> P["printer_module"]
        P --> Q["console_output"]
        P --> R["html_formatter"]
        P --> S["comment_injector"]
    end
```

**Sources:** [README.md:1-116](), based on system diagrams showing c/r2dec-plugin.c, c/r2dec.c, js/r2dec-plugin.js, js/libdec/core.js, js/libdec/r2util.js

### Decompilation Processing Pipeline

```mermaid
flowchart TD
    subgraph "input_analysis" ["Input Analysis"]
        A["radare2_binary"] --> B["af_function_analysis"]
        B --> C["pdd_command_parser"]
    end
    
    subgraph "core_processing" ["Core Processing Pipeline"]
        C --> D["session_creation"]
        D --> E["r2util_data_extraction"] 
        E --> F["architecture_detection"]
        F --> G["instruction_parsing"]
    end
    
    subgraph "arch_specific" ["Architecture-Specific Processing"]
        G --> H{"select_architecture_handler"}
        H --> I["arm_instruction_handler"]
        H --> J["x86_instruction_handler"]
        H --> K["riscv_instruction_handler"]
        H --> L["other_arch_handlers"]
    end
    
    subgraph "decompilation_stages" ["Decompilation Stages"]
        I --> M["pre_analysis"]
        J --> M
        K --> M  
        L --> M
        M --> N["core_decompile"]
        N --> O["post_analysis"]
        O --> P["output_formatting"]
    end
    
    subgraph "output_variants" ["Output Options"]
        P --> Q["basic_pseudo_c"]
        P --> R["assembly_comparison"]
        P --> S["block_structure_only"] 
        P --> T["html_formatted"]
        P --> U["comment_injection"]
    end
```

**Sources:** [README.md:31-71](), based on data flow showing js/libdec/core.js functions, js/libdec/arch/ modules, js/libdec/r2util.js

## Supported Architectures

r2dec provides varying levels of support across multiple processor architectures:

| Architecture | Support Level | Notes |
|--------------|---------------|-------|
| x86/x64 | Stable | Full feature support |
| ARM 16/32/64 | Stable | Comprehensive coverage |
| MIPS | Stable | Standard instruction set |
| PowerPC 32/64 | Stable | Includes VLE (Variable Length Encoding) |
| RISC-V | Experimental | Basic instruction support |
| AVR | Stable | Microcontroller support |
| SPARC | Stable | Standard instruction set |
| v850 | Stable | Automotive/embedded support |
| Dalvik | Stable | Android bytecode |
| 6502 | Experimental | Retro computing support |
| 8051 | Experimental | Microcontroller support |
| m68k | Experimental | Motorola 68000 family |
| SuperH | Experimental | Embedded processor support |
| WASM | Experimental | WebAssembly support |

### Architecture Extension Framework

New architectures can be added through the extension framework documented in `DEVELOPERS.md`. Each architecture requires:

1. Instruction handler implementation in `js/libdec/arch/`
2. Registration in architecture registry
3. Parser implementation for architecture-specific opcodes
4. Integration with core decompilation pipeline

**Sources:** [README.md:97-113](), [README.md:114-116]()

## Integration Overview

r2dec integrates with radare2 through multiple layers:

### Build System Integration
- **Meson build system** handles compilation and dependency management
- **QuickJS subproject** provides JavaScript runtime environment  
- **Plugin installation** through r2pm package manager or manual build

### Runtime Integration  
- **Command registration** through radare2's plugin system
- **JavaScript bridge** enables C-to-JavaScript communication
- **Environment variable** configuration through radare2's eval system
- **Output integration** supports console, HTML, and comment injection modes

### Development Integration
- **Continuous integration** through GitHub Actions workflows
- **Cross-platform support** for Linux, Windows, and macOS
- **Extension framework** for adding new architecture support
- **Testing infrastructure** for regression testing and quality assurance

**Sources:** [README.md:14-30](), [README.md:73-88]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive guidance for end users on how to install, configure, and use r2dec. r2dec is a radare2 plugin that converts assembly code into readable pseudo-C code, making reverse engineering and binary analysis more accessible.

This guide covers the essential workflow from installation through decompilation. For detailed installation procedures, see [Installation and Setup](#2.1). For comprehensive command documentation, see [Command Reference](#5.1). For developer information, see [Development](#4).

## Overview

r2dec integrates seamlessly with radare2's analysis workflow, providing decompilation capabilities through the `pdd` command family. The typical workflow involves loading a binary in radare2, analyzing functions, and then decompiling them to pseudo-C output.

### Decompilation Workflow

```mermaid
flowchart TD
    A["radare2 Binary Loading"] --> B["Function Analysis (af)"]
    B --> C["r2dec Decompilation (pdd)"]
    C --> D["Pseudo-C Output"]
    
    subgraph "r2dec Commands"
        E["pdd - Basic decompilation"]
        F["pdda - Assembly side-by-side"]
        G["pddb - Block structure only"]
        H["pddi - Issue data generation"]
        I["pdd* - As radare2 comments"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    
    subgraph "Configuration"
        J["Environment Variables"]
        K["Command Arguments"]
        L[".radare2rc Settings"]
    end
    
    J --> C
    K --> C
    L --> C
```

Sources: [README.md:31-96]()

### Command Architecture

```mermaid
graph TB
    subgraph "radare2 Core"
        A["radare2 command system"]
        B["pdd command registration"]
    end
    
    subgraph "r2dec Plugin Commands"
        C["pdd - core decompilation"]
        D["pdda - with assembly"]
        E["pddb - blocks only"]
        F["pddo - with offsets"]
        G["pddi - issue data"]
        H["pdd* - as comments"]
        I["pddu - upgrade"]
        J["pdds - branch switch"]
    end
    
    subgraph "Command Arguments"
        K["--help"]
        L["--assembly"]
        M["--blocks"]
        N["--colors"]
        O["--html"]
        P["--issue"]
        Q["--offsets"]
        R["--xrefs"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    
    C --> K
    C --> L
    C --> M
    C --> N
    C --> O
    C --> P
    C --> Q
    C --> R
```

Sources: [README.md:39-71]()

## Quick Start

The basic r2dec workflow follows these steps:

1. **Load binary in radare2**
   ```bash
   r2 your_binary
   ```

2. **Analyze functions**
   ```bash
   [0x00000000]> af
   ```

3. **Decompile current function**
   ```bash
   [0x00000000]> pdd
   ```

### Core Commands

| Command | Purpose | Example Output |
|---------|---------|----------------|
| `pdd` | Basic decompilation | Pseudo-C code only |
| `pdda` | Assembly side-by-side | Pseudo-C with assembly |
| `pddb` | Block structure | Scope blocks only |
| `pddo` | With offsets | Pseudo-C with address offsets |
| `pdd*` | As comments | Adds to radare2 comments |
| `pddi` | Issue data | JSON for bug reports |

Sources: [README.md:42-50]()

### Configuration Options

r2dec behavior can be customized through multiple methods:

#### Environment Variables
- `r2dec.asm` - Show assembly alongside pseudo-C
- `r2dec.blocks` - Show only scope blocks
- `r2dec.casts` - Display type casts
- `r2dec.colors` - Enable syntax highlighting
- `r2dec.xrefs` - Show cross-references

#### Command Arguments
- `--assembly` - Assembly side-by-side output
- `--blocks` - Block structure visualization
- `--html` - HTML formatted output
- `--colors` - Syntax coloring
- `--debug` - Enable debug mode

Sources: [README.md:55-88]()

## Supported Architectures

r2dec supports a wide range of processor architectures with varying levels of maturity:

| Architecture | Status | Bit Width |
|--------------|--------|-----------|
| ARM | Stable | 16/32/64 |
| x86/x64 | Stable | 32/64 |
| MIPS | Stable | 32/64 |
| PowerPC | Stable | 32/64 (VLE included) |
| RISC-V | Experimental | Multiple |
| AVR | Stable | 8/16 |
| SPARC | Stable | 32/64 |
| 6502 | Experimental | 8 |
| 8051 | Experimental | 8 |
| SuperH | Experimental | 32 |
| V850 | Stable | 32 |
| WebAssembly | Experimental | 32/64 |
| M68K | Experimental | 32 |
| Dalvik | Stable | 32 |

Sources: [README.md:97-113]()

## Example Usage

The following example demonstrates a complete decompilation workflow:

### Original C Source
```c
int main(int argc, char const *argv[]) {
    int var = 0;
    while(var < 0x90) {
        if(var < 0x10) {
            var += 0x50;
        }
        var += 0x10;
    }
    return 0;
}
```

### r2dec Output
```c
/* r2dec pseudo C output */
#include <stdint.h>
 
int32_t main (int32_t argc, char ** argv) {
    char ** local_20h;
    int32_t local_14h;
    int32_t local_4h;
    local_14h = edi;
    local_20h = rsi;
    local_4h = 0;
    while (local_4h <= 0x8f) {
        if (local_4h <= 0xf) {
            local_4h += 0x50;
        }
        local_4h += 0x10;
    }
    eax = 0;
    return eax;
}
```

Sources: [README.md:119-192]()

## Next Steps

For detailed information on specific aspects of r2dec usage:

- **Installation procedures**: See [Installation and Setup](#2.1)
- **Detailed command usage**: See [Basic Usage](#2.2)
- **Advanced features and options**: See [Advanced Usage](#2.3)
- **Configuration and customization**: See [Configuration](#2.4)
- **Complete command reference**: See [Command Reference](#5.1)
- **Architecture support details**: See [Supported Architectures](#5.3)

For reporting issues or contributing, see [Development](#4) and follow the issue reporting process described in the main documentation.

Sources: [README.md:90-96](), [README.md:114-117]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive instructions for installing r2dec and setting up the plugin within radare2. It covers both the recommended r2pm package manager installation and manual compilation from source.

For basic usage after installation, see [Basic Usage](#2.2). For advanced configuration options, see [Configuration](#2.4).

## Prerequisites

r2dec requires a working installation of radare2 as its host framework. The plugin integrates as a core plugin within radare2's plugin system and cannot function independently.

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| radare2 | Latest stable version | r2dec integrates via radare2's plugin API |
| Build tools (manual install only) | meson, ninja, C compiler | Required for compilation from source |
| JavaScript runtime | QuickJS | Automatically included via subproject |

### Installation Dependencies

```mermaid
graph TB
    A["radare2 Framework"] --> B["r2pm Package Manager"]
    A --> C["Plugin System"]
    B --> D["r2dec Package"]
    D --> E["core_pdd.so"]
    E --> C
    
    F["Manual Build"] --> G["meson.build"]
    G --> H["libquickjs Subproject"]
    G --> I["ninja Build"]
    I --> E
    
    J["Source Repository"] --> K["c/r2dec-plugin.c"]
    J --> L["js/r2dec-plugin.js"]
    K --> E
    L --> E
```

**Diagram: r2dec Installation Dependencies**

Sources: [README.md:8-10](), [meson.build]()

## Installation Methods

### Method 1: r2pm Installation (Recommended)

The r2pm package manager provides the simplest installation method and handles all dependencies automatically.

```bash
# Initialize the r2pm package database
$ r2pm -U

# Install r2dec via r2pm
$ r2pm -i r2dec
```

This method automatically:
- Downloads the latest stable release
- Compiles the plugin for your system
- Installs the shared library to the correct location
- Registers the plugin with radare2

### Method 2: Manual Installation

Manual installation provides more control over the build process and is useful for development or when using custom radare2 installations.

#### Build Process

```bash
# Clone the repository
$ git clone https://github.com/wargio/r2dec-js.git
$ cd r2dec-js

# Configure build with meson
$ meson setup build

# Compile and install
$ ninja -C build install
```

#### Build System Architecture

```mermaid
graph LR
    A["meson.build"] --> B["Configure Build"]
    B --> C["libquickjs Subproject"]
    B --> D["C Plugin Compilation"]
    B --> E["JavaScript Bundling"]
    
    C --> F["quickjs Runtime"]
    D --> G["r2dec-plugin.c"]
    E --> H["r2dec-plugin.js"]
    
    F --> I["core_pdd.so"]
    G --> I
    H --> I
    
    I --> J["radare2 Plugin Directory"]
```

**Diagram: Manual Build Process**

The build system uses meson to:
- Configure platform-specific compilation flags
- Manage the QuickJS JavaScript runtime as a subproject
- Compile the C plugin wrapper [`c/r2dec-plugin.c`]()
- Bundle JavaScript modules starting from [`js/r2dec-plugin.js`]()
- Install the resulting `core_pdd.so` shared library

Sources: [README.md:25-29](), [meson.build]()

## Plugin Integration Verification

After installation, verify that r2dec has been properly integrated into radare2.

### Basic Verification

```bash
# Start radare2 with any binary
$ r2 /bin/ls

# Check if pdd command is available
[0x00000000]> pdd?
Usage: pdd [args] - core plugin for r2dec
 pdd           - decompile current function
 pdd?          - show this help
 # ... additional help output
```

### Plugin Registration Check

```mermaid
graph TB
    A["radare2 Startup"] --> B["Plugin System Init"]
    B --> C["Load core_pdd.so"]
    C --> D["r2dec_plugin Structure"]
    D --> E["RCorePlugin Registration"]
    E --> F["pdd Command Available"]
    
    G["JavaScript Runtime"] --> H["QuickJS Engine"]
    H --> I["Load r2dec-plugin.js"]
    I --> J["Initialize libdec Modules"]
    J --> K["Architecture Handlers Ready"]
```

**Diagram: Plugin Registration Flow**

The verification process confirms:
- The `core_pdd.so` shared library loads successfully
- The [`r2dec_plugin`]() structure in [`c/r2dec-plugin.c`]() registers properly
- JavaScript runtime initializes with [`js/r2dec-plugin.js`]()
- Core decompilation modules from [`js/libdec/`]() are accessible

Sources: [c/r2dec-plugin.c](), [js/r2dec-plugin.js]()

## Environment Setup

### Plugin Location

After installation, r2dec components are placed in:

| Component | Location | Description |
|-----------|----------|-------------|
| Shared library | `~/.local/share/radare2/plugins/core_pdd.so` | Main plugin binary |
| JavaScript modules | Embedded in shared library | Core decompilation logic |
| Configuration | `~/.radare2rc` | User-specific settings |

### Environment Variables

r2dec recognizes the following environment variable:

```bash
# Optional: Override default plugin location
export R2DEC_HOME=/path/to/r2dec/repo
```

The `R2DEC_HOME` variable defaults to the root directory of the r2dec installation and is primarily used for development builds.

### Initial Configuration

Basic configuration can be set in your `~/.radare2rc` file:

```bash
# Enable assembly alongside pseudo-C output
e r2dec.asm = true

# Enable colored output
e scr.color = true

# Show cross-references in decompiled code
e r2dec.xrefs = true
```

For complete configuration options, see [Configuration](#2.4).

Sources: [README.md:52-53](), [README.md:73-88]()

## Troubleshooting Installation

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `pdd` command not found | Plugin not loaded | Verify r2pm installation or check build output |
| JavaScript errors | QuickJS runtime issues | Reinstall with `r2pm -i r2dec` |
| Architecture not supported | Missing arch module | Check [Supported Architectures](#5.3) |

### Build Dependencies

For manual installation, ensure all build dependencies are available:

```bash
# Ubuntu/Debian
$ sudo apt install meson ninja-build gcc

# macOS
$ brew install meson ninja

# Arch Linux  
$ sudo pacman -S meson ninja gcc
```

The CI system tests builds on multiple platforms as defined in [`.github/workflows/ci.yml`](), ensuring compatibility across Linux, Windows, and macOS environments.

Sources: [README.md:25-29](), [.github/workflows/ci.yml]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers the fundamental commands and workflows for using r2dec to decompile functions in radare2. It explains the core `pdd` command family and demonstrates the typical analysis workflow from loading a binary to viewing pseudo-C output.

For installation instructions, see [Installation and Setup](#2.1). For advanced command options and output customization, see [Advanced Usage](#2.3).

## Basic Workflow

The standard r2dec workflow follows a simple three-step pattern: load and analyze the binary in radare2, position at the target function, then execute the decompilation command.

```mermaid
flowchart TD
    A["radare2 binary_file"] --> B["af - Analyze Function"]
    B --> C["pdd - Decompile Function"]
    C --> D["Pseudo-C Output"]
    
    E["Position at Function"] --> B
    F["s function_address"] --> E
    G["afl - List Functions"] --> F
```

**Basic Decompilation Workflow**

The fundamental steps are:

1. **Load Binary**: Open your target binary file in radare2
2. **Analyze Function**: Use `af` to analyze the current function or `aaa` for full analysis
3. **Decompile**: Execute `pdd` to generate pseudo-C code for the current function

Sources: [README.md:33-35]()

## Core Commands

The `pdd` command family provides the primary interface for r2dec functionality. Each variant targets specific use cases and output formats.

| Command | Purpose | Output Format |
|---------|---------|---------------|
| `pdd` | Basic decompilation | Plain pseudo-C code |
| `pdd?` | Help information | Command reference |
| `pdd*` | Comment integration | Adds pseudo-C as radare2 comments |
| `pdda` | Assembly view | Side-by-side assembly and pseudo-C |
| `pddb` | Block structure | Shows only scope blocks |
| `pddo` | Offset view | Side-by-side offsets and pseudo-C |
| `pddi` | Issue reporting | JSON data for debugging |
| `pddu` | Update utility | Upgrades r2dec via r2pm |
| `pdds` | Branch switching | Changes r2dec development branch |

Sources: [README.md:40-50]()

## Command Execution Flow

Understanding how `pdd` commands flow through the r2dec system helps users choose the right command variant for their analysis needs.

```mermaid
flowchart TD
    A["User Types pdd Command"] --> B["radare2 Command Parser"]
    B --> C["r2dec Plugin Registration"]
    C --> D["Command Router"]
    
    D --> E["pdd - Basic Decompile"]
    D --> F["pdda - With Assembly"]
    D --> G["pddb - Blocks Only"]
    D --> H["pddi - Issue Data"]
    
    E --> I["Decompilation Engine"]
    F --> I
    G --> I
    H --> J["JSON Generator"]
    
    I --> K["Pseudo-C Formatter"]
    K --> L["Console Output"]
    
    J --> M["Issue JSON"]
    M --> L
```

**Command Processing Pipeline**

Sources: [README.md:40-50]()

## Basic Examples

### Simple Function Decompilation

```bash
# Open binary and analyze
[0x00000000]> aa
[0x00000000]> afl
# Navigate to target function
[0x00000000]> s main
# Decompile current function
[0x00001119]> pdd
```

Expected output format matches the pseudo-C style shown in the README example, with proper variable typing and control flow reconstruction.

### Assembly Side-by-Side View

```bash
# Decompile with assembly context
[0x00001119]> pdda
```

This command displays both the original assembly instructions and corresponding pseudo-C code, helping users understand the decompilation process and verify accuracy.

### Block Structure Analysis

```bash
# Show only control flow blocks
[0x00001119]> pddb
```

Useful for understanding program structure without getting overwhelmed by detailed pseudo-C syntax.

Sources: [README.md:42-47](), [README.md:119-191]()

## Command Arguments and Options

Beyond the basic commands, r2dec supports detailed control through command-line arguments accessible via the `--help` flag.

```mermaid
flowchart LR
    A["pdd --help"] --> B["Argument Parser"]
    B --> C["Display Options"]
    B --> D["Analysis Options"]
    B --> E["Output Options"]
    
    C --> F["--colors<br/>--html<br/>--assembly"]
    D --> G["--debug<br/>--casts<br/>--xrefs"]
    E --> H["--as-comment<br/>--as-opcode<br/>--issue"]
```

**Command Argument Categories**

### Common Arguments

| Argument | Effect | Use Case |
|----------|--------|----------|
| `--assembly` | Shows pseudo next to assembly | Code verification |
| `--blocks` | Shows only scope blocks | Structure analysis |
| `--colors` | Enables syntax highlighting | Improved readability |
| `--debug` | Disables exception catching | Development/troubleshooting |
| `--html` | Outputs HTML format | Web integration |
| `--issue` | Generates test suite JSON | Bug reporting |

Sources: [README.md:55-71]()

## Integration with radare2 Features

r2dec commands integrate seamlessly with radare2's analysis and navigation features, allowing users to incorporate decompilation into existing radare2 workflows.

### Function Analysis Integration

```bash
# Full analysis with decompilation
[0x00000000]> aaa
[0x00000000]> afl~main
[0x00000000]> s main
[0x00001119]> pdd
```

### Comment Integration

```bash
# Add decompiled code as comments
[0x00001119]> pdd*
# View comments
[0x00001119]> CC
```

The `pdd*` command uses radare2's `CCu` functionality to embed pseudo-C code directly into the disassembly view as comments.

Sources: [README.md:44](), [README.md:69]()

## Next Steps

After mastering basic `pdd` usage, users typically progress to:

- **Configuration**: Customizing behavior through environment variables (see [Configuration](#2.4))
- **Advanced Commands**: Exploring specialized output formats and analysis options (see [Advanced Usage](#2.3))
- **Architecture-Specific Features**: Understanding how r2dec handles different processor architectures (see [Supported Architectures](#5.3))

The basic commands provide a foundation for more sophisticated analysis workflows and can be combined with radare2's extensive feature set for comprehensive reverse engineering tasks.

Sources: [README.md:31-96]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)

</details>



This document covers advanced r2dec features beyond basic decompilation, including specialized command options, output format control, integration capabilities, and debugging features. For fundamental decompilation commands, see [Basic Usage](#2.2). For configuration of environment variables and settings, see [Configuration](#2.4). For a complete command reference, see [Command Reference](#5.1).

## Advanced Command Options

r2dec provides numerous command-line options that extend its functionality beyond simple decompilation. These options control output formatting, analysis behavior, and integration modes.

### Information and Analysis Options

The `--help` option displays comprehensive usage information, while `--architectures` lists all supported processor architectures. The `--issue` option generates structured JSON data for bug reporting and test case creation.

```mermaid
flowchart TD
    A["pdd --help"] --> B["r2util.usage()"]
    C["pdd --architectures"] --> D["print_archs()"]
    E["pdd --issue"] --> F["print_issue()"]
    
    B --> G["Display usages object"]
    D --> H["libdec.archs keys"]
    F --> I["JSON with version, arch, graph data"]
    
    G --> J["All available options"]
    H --> K["Supported architectures list"]
    I --> L["Bug report data"]
```

Sources: [js/libdec/r2util.js:130-136](), [js/libdec/r2util.js:162-166](), [js/libdec/r2util.js:138-160]()

### Analysis Control Options

| Option | Function | Effect |
|--------|----------|---------|
| `--all-functions` | Batch processing | Decompiles all functions in binary |
| `--debug` | Error handling | Shows full JavaScript stack traces |
| `--slow` | Data loading | Pre-loads all data to avoid multiple r2 requests |
| `--casts` | Type display | Shows explicit type casts in output |
| `--xrefs` | Cross-references | Includes instruction cross-references |
| `--paddr` | Address mode | Uses physical instead of virtual addresses |

Sources: [js/libdec/r2util.js:96-114](), [js/libdec/r2util.js:187-271]()

## Output Format Control

r2dec supports multiple output formats optimized for different use cases, from interactive analysis to automated processing.

### Visual Output Modes

```mermaid
flowchart LR
    A["Input Assembly"] --> B{Output Mode Selection}
    
    B --> C["--assembly / pdda"]
    B --> D["--blocks / pddb"]
    B --> E["--offsets / pddo"]
    B --> F["--colors"]
    B --> G["--html"]
    
    C --> H["Pseudo-C + Assembly"]
    D --> I["Scope blocks only"]
    E --> J["Pseudo-C + Offsets"]
    F --> K["Syntax highlighting"]
    G --> L["HTML formatted output"]
    
    H --> M["Side-by-side display"]
    I --> N["Control flow structure"]
    J --> O["Address correlation"]
    K --> P["Color-coded syntax"]
    L --> Q["Web-ready format"]
```

Sources: [js/libdec/r2util.js:194-199](), [README.md:59-66]()

### Integration Output Modes

r2dec provides specialized output formats for integration with radare2's annotation system and external tools:

#### Comment Integration
The `--as-comment` option writes decompiled code directly into radare2's comment system using the `CCu` command. This mode disables visual formatting options and focuses on data integration.

#### Code Line Integration  
The `--as-code-line` option creates pseudo-file mappings using radare2's `CL` command, associating each decompiled line with a virtual source file location.

#### Structured Data Output
The `--as-json` and `--annotation` options provide programmatic access to decompilation results in structured formats.

```mermaid
flowchart TD
    A["Decompiled Code"] --> B{Integration Mode}
    
    B --> C["--as-comment"]
    B --> D["--as-code-line"] 
    B --> E["--as-json"]
    B --> F["--annotation"]
    
    C --> G["evars.add_comment()"]
    D --> H["evars.add_code_line()"]
    E --> I["JSON structure"]
    F --> J["Anno.comment()"]
    
    G --> K["CCu base64:encoded"]
    H --> L["CL offset file:line"]
    I --> M["Programmatic access"]
    J --> N["Annotation format"]
```

Sources: [js/libdec/r2util.js:220-233](), [js/libdec/r2util.js:235-266](), [js/libdec/core.js:103-111]()

## Debugging and Development Features

### Exception Handling and Debugging

The `--debug` option enables comprehensive error reporting with full JavaScript stack traces. When disabled, r2dec provides user-friendly error messages with instructions for bug reporting.

```mermaid
flowchart TD
    A["Exception Occurs"] --> B{Debug Mode}
    
    B -->|"--debug enabled"| C["r2util.debug() with full trace"]
    B -->|"--debug disabled"| D["User-friendly error message"]
    
    C --> E["exception.message + exception.stack"]
    D --> F["Bug report instructions"]
    D --> G["pddi command suggestion"]
    
    F --> H["GitHub issue link"]
    G --> I["Issue data generation"]
```

Sources: [js/libdec/r2util.js:304-315]()

### Issue Data Generation

The issue generation system (`--issue` or `pddi` command) collects comprehensive debugging information including radare2 version, architecture settings, function data, and analysis results.

| Data Type | r2 Command | Purpose |
|-----------|------------|---------|
| Symbols | `isj` | Import/export symbols |
| Strings | `Csj` | String constants |
| Functions | `aflj` | Function list |
| Classes | `icj` | Class information |
| Graph | `agj` | Control flow graph |
| Variables | `afvj` | Function arguments/locals |
| Database | `afsj @@i` | Function signatures |

Sources: [js/libdec/r2util.js:138-160]()

## Advanced Integration Patterns

### Batch Processing Workflow

The `--all-functions` option enables automated processing of entire binaries. This mode automatically disables interactive features and optimizes for bulk processing.

```mermaid
flowchart TD
    A["pdd --all-functions"] --> B["evars.extra.allfunctions = true"]
    
    B --> C["Disable interactive features"]
    C --> D["ascomment = false"]
    C --> E["ascodeline = false"] 
    C --> F["assembly = false"]
    C --> G["blocks = false"]
    C --> H["offsets = false"]
    C --> I["json = false"]
    C --> J["highlights = false"]
    C --> K["annotation = false"]
    
    L["Function List"] --> M["Process Each Function"]
    M --> N["Generate Output"]
    N --> O["Aggregate Results"]
```

Sources: [js/libdec/r2util.js:245-254]()

### Configuration Precedence System

r2dec uses a layered configuration system where command-line arguments override environment variables:

```mermaid
flowchart LR
    A["Command Args"] --> B["r2util.evars()"]
    C["r2 Environment"] --> B
    
    B --> D{Honor Settings}
    B --> E{Sanitize Settings}
    B --> F{Extra Settings}
    
    D --> G["casts, assembly, blocks, xrefs, paddr, offsets, color"]
    E --> H["ucase, pseudo, capitalize, html, syntax"]
    F --> I["allfunctions, ascodeline, ascomment, debug, json, annotation"]
    
    G --> J["r2pipe.bool() || has_option()"]
    H --> K["r2pipe.bool/string()"]
    I --> L["has_option() only"]
```

Sources: [js/libdec/r2util.js:187-271]()

## Specialized Use Cases

### Cross-Reference Analysis

The `--xrefs` option enhances decompilation with comprehensive cross-reference information, showing how functions and data are interconnected throughout the binary.

### Physical Address Mode

The `--paddr` option switches address resolution from virtual to physical addresses, useful for firmware analysis and memory dump examination.

### Highlighting and Annotation

The `--highlight-current` option provides visual emphasis for the current analysis location, while the `--annotation` format enables integration with advanced analysis workflows.

### HTML Output Generation

Combined with radare2's `e scr.html=true` setting, r2dec can generate web-ready HTML output with preserved formatting and syntax highlighting.

Sources: [js/libdec/r2util.js:194-219](), [README.md:78-87]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)

</details>



This document covers r2dec's configuration system, including environment variables, radare2 evaluable variables, and command-line arguments. Configuration controls decompilation behavior, output formatting, and debugging options.

For basic usage patterns and command examples, see [Basic Usage](#2.2). For advanced output formatting options, see [Advanced Usage](#2.3).

## Overview

r2dec uses a hierarchical configuration system that combines multiple sources:

1. **Environment Variables** - System-level settings (e.g., `R2DEC_HOME`)
2. **Radare2 Evaluable Variables** - Persistent settings stored in `.radare2rc`
3. **Command-line Arguments** - Session-specific overrides passed to `pdd` commands

Command-line arguments take precedence over radare2 evaluable variables, which take precedence over environment variables.

**Configuration Processing Flow**
```mermaid
flowchart TD
    A["Environment Variables"] --> D["r2util.evars()"]
    B["Radare2 Evaluable Variables<br/>(.radare2rc)"] --> D
    C["Command-line Arguments<br/>(pdd --option)"] --> D
    
    D --> E["Configuration Object"]
    E --> F["honor: Display Options"]
    E --> G["sanitize: Assembly Options"] 
    E --> H["extra: Advanced Features"]
    
    F --> I["Decompilation Pipeline"]
    G --> I
    H --> I
    
    I --> J["Output Generation"]
```

Sources: [js/libdec/r2util.js:187-272](), [README.md:73-88]()

## Environment Variables

r2dec recognizes the following environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `R2DEC_HOME` | Root directory of r2dec repository | Auto-detected |

The `R2DEC_HOME` variable is primarily used during development and testing to locate r2dec resources when running from source.

Sources: [README.md:52-53]()

## Radare2 Evaluable Variables

These variables can be set in your `.radare2rc` file using `e variable=value` syntax:

### Display Control Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2dec.asm` | bool | false | Show pseudo code next to assembly |
| `r2dec.blocks` | bool | false | Show only scope blocks |
| `r2dec.casts` | bool | true | Show type casts in pseudo code |
| `r2dec.xrefs` | bool | false | Show instruction cross-references |

### Address and Reference Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2dec.paddr` | bool | false | Use physical addresses for xrefs |

### Performance Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2dec.slow` | bool | false | Load all data upfront to avoid multiple r2 requests |

### Development Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2dec.debug` | bool | false | Disable exception catching for debugging |
| `r2dec.theme` | string | default | Color theme for syntax highlighting |
| `r2dec.highlight` | bool | false | Highlight current address in output |

### Global Radare2 Variables

r2dec also respects these standard radare2 variables:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `scr.html` | bool | false | Output HTML instead of plain text |
| `scr.color` | int | 0 | Enable syntax coloring (0=off, 1=on) |

Sources: [README.md:78-86](), [js/libdec/r2util.js:193-219]()

## Command-line Arguments

Command-line arguments override evaluable variables for the current session:

### Display Options

| Argument | Equivalent evar | Description |
|----------|----------------|-------------|
| `--assembly` | `r2dec.asm=true` | Show pseudo next to assembly |
| `--blocks` | `r2dec.blocks=true` | Show only scope blocks |
| `--casts` | `r2dec.casts=true` | Show type casts |
| `--colors` | `scr.color=1` | Enable syntax colors |
| `--offsets` | - | Show pseudo next to assembly offsets |
| `--xrefs` | `r2dec.xrefs=true` | Show instruction xrefs |

### Address Options

| Argument | Equivalent evar | Description |
|----------|----------------|-------------|
| `--paddr` | `r2dec.paddr=true` | Use physical addresses |

### Output Format Options

| Argument | Description |
|----------|-------------|
| `--html` | Output HTML format |
| `--as-comment` | Insert decompiled code as r2 comments |
| `--as-code-line` | Insert as 'file:line code' format |
| `--as-json` | Return output as JSON |
| `--annotation` | Return with annotation format |

### Special Options

| Argument | Description |
|----------|-------------|
| `--debug` | Enable debug mode |
| `--issue` | Generate issue data for bug reports |
| `--help` | Show help message |
| `--all-functions` | Decompile all functions |
| `--highlight-current` | Highlight current address |

Sources: [README.md:57-71](), [js/libdec/r2util.js:96-114]()

## Configuration Implementation

**Configuration Object Structure**
```mermaid
flowchart TD
    A["r2util.evars()"] --> B["Configuration Object"]
    B --> C["honor: Display Preferences"]
    B --> D["sanitize: Assembly Settings"]
    B --> E["extra: Advanced Features"]
    
    C --> C1["casts: boolean"]
    C --> C2["assembly: boolean"]
    C --> C3["blocks: boolean"]
    C --> C4["xrefs: boolean"]
    C --> C5["paddr: boolean"]
    C --> C6["offsets: boolean"]
    C --> C7["color: boolean"]
    
    D --> D1["ucase: boolean"]
    D --> D2["pseudo: boolean"]
    D --> D3["capitalize: boolean"]
    D --> D4["html: boolean"]
    D --> D5["syntax: string"]
    
    E --> E1["allfunctions: boolean"]
    E --> E2["ascomment: boolean"]
    E --> E3["ascodeline: boolean"]
    E --> E4["debug: boolean"]
    E --> E5["json: boolean"]
    E --> E6["annotation: boolean"]
```

The `r2util.evars()` function creates a configuration object with three main sections:

### Honor Section
Controls what information to display in the decompiled output. Each option can be enabled via evaluable variables or command-line arguments.

### Sanitize Section  
Manages assembly formatting options that affect how r2dec interacts with radare2's disassembly engine.

### Extra Section
Advanced features like output format modes, debugging options, and special processing modes.

Sources: [js/libdec/r2util.js:187-272]()

## Configuration Precedence and Conflicts

r2dec implements conflict resolution logic to ensure mutually exclusive options work correctly:

**Conflict Resolution Logic**
```mermaid
flowchart TD
    A["Command-line Arguments"] --> B["Check for Conflicts"]
    B --> C{"ascomment OR ascodeline?"}
    C -->|Yes| D["Disable: assembly, blocks, offsets, json, color, highlights, annotation"]
    C -->|No| E{"allfunctions?"}
    E -->|Yes| F["Disable: ascomment, ascodeline, assembly, blocks, offsets, json, highlights, annotation"]
    E -->|No| G{"annotation?"}
    G -->|Yes| H["Disable: ascodeline, ascomment, highlights, html, json, assembly, blocks, color, offsets"]
    G -->|No| I{"html OR !color?"}
    I -->|Yes| J["Disable: highlights"]
    I -->|No| K["Apply Configuration"]
    
    D --> K
    F --> K  
    H --> K
    J --> K
```

The configuration system automatically disables conflicting options:

- **Comment/Code Line modes** disable visual formatting options since output goes to r2 commands
- **All Functions mode** disables single-function specific options  
- **Annotation mode** disables incompatible formatting options
- **HTML mode** or disabled colors disable highlighting

Sources: [js/libdec/r2util.js:235-271]()

## Configuration Usage Examples

### Basic .radare2rc Setup
```bash
# Enable assembly display by default
e r2dec.asm=true

# Show cross-references  
e r2dec.xrefs=true

# Enable colors
e scr.color=1

# Use slow mode for complex functions
e r2dec.slow=true
```

### Command-line Overrides
```bash
# Override .radare2rc settings for this session
[0x00000000]> pdd --blocks --colors --debug

# Generate HTML output
[0x00000000]> pdd --html --assembly

# Insert as comments (ignores display settings)
[0x00000000]> pdd --as-comment
```

Sources: [README.md:75-88]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/r2dec-plugin.c](c/r2dec-plugin.c)
- [c/r2dec.c](c/r2dec.c)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)
- [js/r2dec-plugin.js](js/r2dec-plugin.js)

</details>



This document provides a technical overview of r2dec's internal architecture and design. It covers the multi-layer plugin system, JavaScript runtime integration, and decompilation pipeline that transforms assembly code into pseudo-C output.

For information about using r2dec commands and options, see [User Guide](#2). For details about building and extending r2dec, see [Development](#4).

## System Overview

r2dec implements a multi-layer architecture that bridges radare2's C-based plugin system with a JavaScript-based decompilation engine. The system consists of four primary layers that work together to process assembly code and generate pseudo-C output.

### Architecture Layers

```mermaid
graph TB
    subgraph "radare2 Integration Layer"
        A["radare2 Core"] --> B["RCorePlugin Interface"]
        B --> C["pdd Command Registration"]
    end
    
    subgraph "Plugin Bridge Layer" 
        D["r2dec-plugin.c"] --> E["ExecContext Management"]
        E --> F["Command Parsing"]
        F --> G["r2dec.c Runtime"]
    end
    
    subgraph "JavaScript Runtime Layer"
        H["QuickJS Engine"] --> I["Global Objects Setup"]
        I --> J["radare2.command Interface"]
        I --> K["console.log Interface"]
        J --> L["r2dec-plugin.js"]
    end
    
    subgraph "Decompilation Engine Layer"
        M["libdec.core.session"] --> N["Architecture Detection"]
        N --> O["Instruction Processing"]
        O --> P["Control Flow Analysis"] 
        P --> Q["Pseudo-C Generation"]
    end
    
    C --> D
    G --> H
    L --> M
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
    style L fill:#f9f9f9,stroke:#333,stroke-width:2px
    style M fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [c/r2dec-plugin.c:245-259](), [c/r2dec.c:177-235](), [js/r2dec-plugin.js:1-114](), [js/libdec/core.js:222-230]()

### Component Responsibilities

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **radare2 Integration** | `RCorePlugin`, command handlers | Command registration, radare2 API integration |
| **Plugin Bridge** | `r2dec-plugin.c`, `ExecContext` | C-JS bridge, memory management, command dispatch |
| **JavaScript Runtime** | QuickJS engine, global objects | JavaScript execution environment, API bindings |
| **Decompilation Engine** | `libdec` modules, architecture handlers | Assembly parsing, decompilation logic, output generation |

Sources: [c/r2dec-plugin.c:11-17](), [c/r2dec.c:12-15](), [js/r2dec-plugin.js:16-22]()

## Plugin Integration Architecture

The plugin integration layer handles r2dec's registration with radare2 and manages the bridge between radare2's C environment and the JavaScript decompilation engine.

### Command Registration and Dispatch

```mermaid
graph TB
    subgraph "radare2 Command System"
        A["User Input: pdd"] --> B["radare2 Command Parser"]
        B --> C["r_cmd_pdd Function"]
    end
    
    subgraph "r2dec Plugin Registration"
        D["core_plugin_r2dec"] --> E["RCorePlugin Structure"] 
        E --> F["call: r_cmd_pdd"]
        E --> G["init: r_cmd_pdd_init"]
    end
    
    subgraph "Command Handling"
        H["_cmd_pdd Switch Statement"] --> I["pdd: NULL"]
        H --> J["pdda: --assembly"]
        H --> K["pddb: --blocks"] 
        H --> L["pddi: --issue"]
        H --> M["pdd*: --as-comment"]
    end
    
    subgraph "Execution Context"
        N["r2dec_main"] --> O["ExecContext Creation"]
        O --> P["r2dec_create"]
        P --> Q["QuickJS Runtime Setup"]
    end
    
    C --> F
    F --> H
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style N fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [c/r2dec-plugin.c:150-199](), [c/r2dec-plugin.c:245-259](), [c/r2dec-plugin.c:113-128]()

### Configuration System Integration

The plugin integrates with radare2's configuration system through evaluable variables that can be set in `.radare2rc` files or via command line arguments.

| Configuration Variable | Default | Purpose |
|------------------------|---------|---------|
| `r2dec.asm` | `false` | Show pseudo code next to assembly |
| `r2dec.blocks` | `false` | Show only scope blocks |
| `r2dec.casts` | `false` | Hide/show casts in pseudo code |
| `r2dec.debug` | `false` | Enable exception debugging |
| `r2dec.paddr` | `false` | Use physical addresses for xrefs |
| `r2dec.slow` | `false` | Load all data upfront |
| `r2dec.xrefs` | `false` | Show xrefs in pseudo code |

Sources: [c/r2dec-plugin.c:221-228](), [js/libdec/r2util.js:187-220]()

## JavaScript Runtime Environment

The JavaScript runtime layer uses QuickJS to execute the decompilation logic while providing a bridge to radare2's functionality through global objects and functions.

### Runtime Initialization

```mermaid
graph TB
    subgraph "QuickJS Runtime Setup"
        A["JS_NewRuntime"] --> B["JS_NewContextRaw"]
        B --> C["JS_AddIntrinsic* Functions"]
        C --> D["Global Object Setup"]
    end
    
    subgraph "Global Objects Configuration"
        E["radare2 Object"] --> F["radare2.command Function"]
        E --> G["radare2.version Property"]
        H["console Object"] --> I["console.log Function"]
        J["process Object"] --> K["process.args Array"]
        L["Global Function"] --> M["Shared Object Access"]
    end
    
    subgraph "API Bridge Functions"
        N["js_command"] --> O["r_core_cmd_str Execution"]
        P["js_console_log"] --> Q["r_cons_print Output"]
        R["js_get_global"] --> S["Shared Property Access"]
    end
    
    subgraph "Module Loading"
        T["js_load_all_modules"] --> U["Bytecode Module Loading"]
        U --> V["JS_ReadObject from bytecode"]
        V --> W["JS_EvalFunction Execution"]
    end
    
    D --> E
    D --> H  
    D --> J
    D --> L
    F --> N
    I --> P
    M --> R
    C --> T
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style T fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [c/r2dec.c:177-235](), [c/r2dec-plugin.c:72-105](), [c/r2dec.c:80-110]()

### Memory Management and Context

The `ExecContext` structure manages the relationship between radare2's core and the JavaScript environment, handling console output suspension and shared object storage.

```c
typedef struct exec_context_t {
    RCore *core;
    void *bed;
    JSValue shared;
} ExecContext;
```

Sources: [c/r2dec-plugin.c:13-17](), [c/r2dec-plugin.c:37-47]()

## Decompilation Pipeline

The decompilation pipeline processes assembly instructions through multiple analysis phases to generate pseudo-C code. The pipeline is implemented in `libdec/core.js` and follows a structured approach with pre-analysis, decompilation, and post-analysis phases.

### Pipeline Execution Flow

```mermaid
graph TB
    subgraph "Session Initialization"
        A["r2util.data"] --> B["Architecture Detection"]
        B --> C["libdec.core.session Creation"]
        C --> D["Instruction Loading"]
    end
    
    subgraph "Pre-Analysis Phase"
        E["libdec.core.analysis.pre"] --> F["arch.preanalisys"]
        F --> G["Block Setup"]
        G --> H["Instruction Copying"]
    end
    
    subgraph "Decompilation Phase"  
        I["libdec.core.decompile"] --> J["Instruction Iteration"]
        J --> K["arch.instructions Lookup"]
        K --> L["Instruction Handler Execution"]
    end
    
    subgraph "Post-Analysis Phase"
        M["libdec.core.analysis.post"] --> N["ControlFlow Analysis"]
        N --> O["arch.postanalisys"]
        O --> P["Routine Creation"]
    end
    
    subgraph "Output Generation"
        Q["libdec.core.print"] --> R["Session Print"]
        R --> S["Block Print"]
        S --> T["Comment/Code Line Output"]
    end
    
    D --> E
    H --> I
    L --> M
    P --> Q
    
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
    style N fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Q fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [js/libdec/core.js:66-72](), [js/libdec/core.js:80-92](), [js/libdec/core.js:38-56](), [js/libdec/core.js:98-143]()

### Session Data Structure

The `_session` function creates the core data structure that maintains state throughout the decompilation process:

| Property | Type | Purpose |
|----------|------|---------|
| `blocks` | `Array<Block>` | Basic blocks containing instructions |
| `instructions` | `Array<Instruction>` | Filtered and deduplicated instruction list |
| `routine_name` | `String` | Function name from radare2 analysis |
| `routine` | `Scope.routine` | Generated routine with signature and locals |

Sources: [js/libdec/core.js:150-220]()

### Architecture Interface

Each supported architecture must implement a specific interface for the pipeline to function:

```javascript
// Required architecture methods
arch.preanalisys(instructions, context)    // Pre-processing
arch.instructions[mnemonic](instr, context, instructions)  // Instruction handlers
arch.postanalisys(instructions, context)   // Post-processing
arch.context(data)                        // Context creation
arch.returns(context)                     // Return type determination
arch.arguments(context)                   // Function arguments
arch.localvars(context)                   // Local variables
arch.globalvars(context)                  // Global variables
```

Sources: [js/libdec/core.js:66-72](), [js/libdec/core.js:38-56](), [js/libdec/core.js:47-54]()

## Data Flow and Processing

The system processes data through several distinct phases, transforming radare2's analysis output into structured pseudo-C code.

### Data Extraction and Transformation

```mermaid
graph TB
    subgraph "radare2 Data Sources"
        A["agj: Function Graph"] --> B["Graph Block Processing"]
        C["aflj: Function List"] --> D["Function Metadata"]
        E["afvj: Variables"] --> F["Variable Processing"]
        G["isj: Symbols"] --> H["Symbol Resolution"]
        I["Csj: Strings"] --> J["String References"]
    end
    
    subgraph "r2util.data Processing"
        K["Architecture Detection"] --> L["r2_arch Function"]
        M["Data Collection"] --> N["XRefs Object Creation"]
        N --> O["Symbols, Strings, Classes"]
        N --> P["Functions, Arguments"]
    end
    
    subgraph "Instruction Processing"
        Q["Block Sorting"] --> R["Instruction Filtering"] 
        R --> S["Symbol/String Attachment"]
        S --> T["Instruction Object Creation"]
    end
    
    subgraph "Session Assembly"
        U["Max Length Calculation"] --> V["Address Formatting"]
        V --> W["Deduplication"]
        W --> X["Final Instruction Array"]
    end
    
    B --> M
    D --> M  
    F --> M
    H --> M
    J --> M
    L --> M
    O --> Q
    P --> Q
    T --> U
    X --> Y["Session Ready"]
    
    style M fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Q fill:#f9f9f9,stroke:#333,stroke-width:2px
    style U fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [js/libdec/r2util.js:273-290](), [js/libdec/core.js:160-203]()

### Output Format Options

The system supports multiple output formats through command-line arguments and configuration options:

| Format | Command | Implementation |
|--------|---------|----------------|
| **Standard** | `pdd` | Console text output with syntax highlighting |
| **With Assembly** | `pdda` | Side-by-side pseudo-C and assembly |
| **Blocks Only** | `pddb` | Scope blocks without instruction details |
| **As Comments** | `pdd*` | Injects pseudo-C as radare2 comments |
| **As Code Lines** | `pddc` | Injects as file:line code annotations |
| **JSON Output** | `pddj` | Structured JSON format |
| **Issue Data** | `pddi` | Debug data for issue reporting |

Sources: [js/libdec/r2util.js:187-270](), [js/libdec/core.js:103-143]()

## Architecture Support System

r2dec uses a modular architecture system that allows adding support for different processor architectures through a standardized interface. Each architecture is implemented as a separate module that handles instruction parsing and code generation specific to that processor family.

### Architecture Registration

```mermaid
graph TB
    subgraph "Architecture Module System"
        A["libdec.archs Object"] --> B["Architecture Registration"]
        B --> C["arm.js Module"]
        B --> D["x86.js Module"] 
        B --> E["riscv.js Module"]
        B --> F["Additional Architectures"]
    end
    
    subgraph "Architecture Detection"
        G["r2util.evars"] --> H["asm.arch Variable"]
        H --> I["Architecture Lookup"]
        I --> J["libdec.archs[arch]"]
    end
    
    subgraph "Module Interface"
        K["Instruction Handlers"] --> L["instructions Object"]
        M["Context Management"] --> N["context Function"]
        O["Analysis Functions"] --> P["preanalisys/postanalisys"]
        Q["Type System"] --> R["returns/arguments/localvars"]
    end
    
    C --> K
    C --> M
    C --> O  
    C --> Q
    D --> K
    D --> M
    D --> O
    D --> Q
    J --> K
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
    style L fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [js/r2dec-plugin.js:58-101](), [js/libdec/r2util.js:12-22]()

### Supported Architecture Matrix

r2dec currently supports the following processor architectures with varying levels of maturity:

| Architecture | Status | Bit Width | Key Features |
|-------------|--------|-----------|--------------|
| **ARM** | Stable | 16/32/64 | Full instruction set support |
| **x86/x64** | Stable | 32/64 | Intel syntax, complex addressing |
| **MIPS** | Stable | 32/64 | Branch delay slots |
| **PowerPC** | Stable | 32/64 | VLE instruction support |
| **RISC-V** | Experimental | 32/64 | Basic instruction set |
| **SPARC** | Stable | 32/64 | Register windows |
| **AVR** | Stable | 8/16 | Microcontroller focus |
| **6502** | Experimental | 8 | Retro computing |
| **8051** | Experimental | 8 | Microcontroller |
| **m68k** | Experimental | 32 | Motorola 68000 family |
| **WASM** | Experimental | Stack | WebAssembly bytecode |

Sources: [README.md:97-113]()

---

# Page: Plugin Integration

# Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/r2dec-plugin.c](c/r2dec-plugin.c)
- [c/r2dec.c](c/r2dec.c)
- [js/r2dec-plugin.js](js/r2dec-plugin.js)

</details>



This page explains how r2dec integrates with radare2 as a core plugin, covering the C plugin layer, command registration, and the bridge between the C plugin infrastructure and the JavaScript decompilation engine. For details about the JavaScript runtime environment itself, see [JavaScript Runtime](#3.2). For information about the decompilation process, see [Decompilation Pipeline](#3.3).

## Plugin Architecture Overview

r2dec implements a multi-layer plugin architecture that bridges radare2's C-based plugin system with a JavaScript-based decompilation engine. The integration involves three primary components: the radare2 core plugin interface, a JavaScript runtime management layer, and the actual decompilation logic written in JavaScript.

```mermaid
graph TB
    subgraph "radare2 Framework"
        r2core["radare2 Core"]
        pluginsys["Plugin System"]
        cmdif["Command Interface"]
    end
    
    subgraph "r2dec C Plugin Layer"
        coreplugin["RCorePlugin<br/>core_plugin_r2dec"]
        cmdhandler["r_cmd_pdd()<br/>Command Handler"]
        execctx["ExecContext<br/>Management"]
    end
    
    subgraph "JavaScript Runtime Bridge"
        runtime["r2dec_t<br/>Runtime Wrapper"]
        jsctx["JSContext<br/>QuickJS Context"]
        globals["Global Objects<br/>radare2.command<br/>console.log"]
    end
    
    subgraph "JavaScript Engine"
        mainjs["r2dec-plugin.js<br/>Main Entry Point"]
        libdec["libdec Core<br/>Decompilation Engine"]
    end
    
    r2core --> pluginsys
    pluginsys --> coreplugin
    cmdif --> cmdhandler
    cmdhandler --> execctx
    execctx --> runtime
    runtime --> jsctx
    jsctx --> globals
    globals --> mainjs
    mainjs --> libdec
    
    libdec -.-> globals
    globals -.-> execctx
```

**Plugin Registration and Command Flow**

Sources: [c/r2dec-plugin.c:245-276](), [c/r2dec-plugin.c:201-214]()

## Core Plugin Registration

The r2dec plugin registers itself with radare2 through the standard `RCorePlugin` structure, which defines the plugin's metadata and callback functions.

```mermaid
graph LR
    subgraph "Plugin Registration"
        rlibstruct["RLibStruct<br/>radare_plugin"]
        coreplugin["RCorePlugin<br/>core_plugin_r2dec"]
        metacore["Plugin Metadata<br/>name: r2dec<br/>desc: Pseudo-code decompiler<br/>license: BSD-3"]
    end
    
    subgraph "Callback Functions"
        initfunc["init: r_cmd_pdd_init"]
        callfunc["call: r_cmd_pdd"]
    end
    
    subgraph "Initialization Tasks"
        configvars["Configuration Variables<br/>r2dec.asm, r2dec.blocks, etc."]
        autocomplete["Autocomplete Registration<br/>pdd, pdda, pddb, etc."]
    end
    
    rlibstruct --> coreplugin
    coreplugin --> metacore
    coreplugin --> initfunc
    coreplugin --> callfunc
    initfunc --> configvars
    initfunc --> autocomplete
```

**Core Plugin Structure and Registration**

The plugin is defined through two key structures. The `RCorePlugin` structure at [c/r2dec-plugin.c:245-259]() contains the plugin metadata and callback functions, while the `RLibStruct` at [c/r2dec-plugin.c:268-275]() enables dynamic loading of the plugin.

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | "r2dec" | Plugin identifier |
| `desc` | "Pseudo-code decompiler for radare2" | Human-readable description |
| `license` | "BSD-3" | License information |
| `call` | `r_cmd_pdd` | Command handler function |
| `init` | `r_cmd_pdd_init` | Initialization function |

Sources: [c/r2dec-plugin.c:245-276]()

## Command System Integration

The plugin registers the `pdd` command family and handles command parsing and routing to the appropriate decompilation options.

```mermaid
graph TD
    subgraph "Command Registration"
        autocomplete["r_core_autocomplete_add<br/>pdd, pdd?, pdd*, pdda, pddb, pddc, pddf, pddi"]
        cmdcheck["r_str_startswith(input, 'pdd')"]
    end
    
    subgraph "Command Routing"
        cmdpdd["r_cmd_pdd()"]
        cmdhandler["_cmd_pdd()"]
        inputparse["Input Parsing<br/>Switch Statement"]
    end
    
    subgraph "Command Variants"
        pdd["pdd → r2dec_main(NULL)"]
        pddt["pddt → r2dec_main('--architectures')"]
        pdda["pdda → r2dec_main('--assembly')"]
        pddb["pddb → r2dec_main('--blocks')"]
        pddc["pddc → r2dec_main('--as-code-line')"]
        pddf["pddf → r2dec_main('--all-functions')"]
        pddstar["pdd* → r2dec_main('--as-comment')"]
        pddj["pddj → r2dec_main('--as-json')"]
        pddi["pddi → r2dec_main('--issue')"]
    end
    
    autocomplete --> cmdcheck
    cmdcheck --> cmdpdd
    cmdpdd --> cmdhandler
    cmdhandler --> inputparse
    inputparse --> pdd
    inputparse --> pddt
    inputparse --> pdda
    inputparse --> pddb
    inputparse --> pddc
    inputparse --> pddf
    inputparse --> pddstar
    inputparse --> pddj
    inputparse --> pddi
```

**Command Processing Flow**

The command processing begins in `r_cmd_pdd()` at [c/r2dec-plugin.c:201-214](), which validates that the input starts with "pdd" and then delegates to `_cmd_pdd()` at [c/r2dec-plugin.c:150-199](). The command handler uses a switch statement to route each command variant to `r2dec_main()` with the appropriate arguments.

Sources: [c/r2dec-plugin.c:150-199](), [c/r2dec-plugin.c:201-214](), [c/r2dec-plugin.c:130-148]()

## Execution Context Management

The `ExecContext` structure manages the state needed to bridge between radare2's C environment and the JavaScript runtime, including the radare2 core instance and console management.

```mermaid
graph TB
    subgraph "ExecContext Structure"
        execctx["ExecContext"]
        rcore["RCore *core<br/>radare2 instance"]
        bed["void *bed<br/>Console sleep state"]
        shared["JSValue shared<br/>JavaScript global state"]
    end
    
    subgraph "Lifecycle Management"
        create["r2dec_create()"]
        setup["JavaScript Runtime Setup"]
        execute["r2dec_run()"]
        cleanup["r2dec_destroy()"]
    end
    
    subgraph "Console Management"
        sleepbegin["r_cons_sleep_begin()"]
        sleepend["r_cons_sleep_end()"]
        cmdexec["r_core_cmd_str()"]
    end
    
    execctx --> rcore
    execctx --> bed
    execctx --> shared
    
    create --> setup
    setup --> execute
    execute --> cleanup
    
    bed --> sleepbegin
    bed --> sleepend
    rcore --> cmdexec
```

**ExecContext Lifecycle**

The `ExecContext` structure at [c/r2dec-plugin.c:13-17]() serves as the bridge between radare2 and the JavaScript environment. It is initialized in `r2dec_main()` at [c/r2dec-plugin.c:113-128]() and manages the complete lifecycle from JavaScript runtime creation through cleanup.

The context provides thread-safe access to radare2 commands through console sleep management, where `r_cons_sleep_begin()` and `r_cons_sleep_end()` at [c/r2dec-plugin.c:39,46]() ensure proper synchronization during command execution.

Sources: [c/r2dec-plugin.c:13-17](), [c/r2dec-plugin.c:113-128](), [c/r2dec-plugin.c:72-105](), [c/r2dec-plugin.c:107-111]()

## C-JavaScript Bridge Interface

The plugin establishes a comprehensive bridge between the C plugin environment and JavaScript, providing access to radare2 commands, console output, and shared state management.

```mermaid
graph LR
    subgraph "JavaScript Global Objects"
        radare2obj["radare2"]
        consoleobj["console"]
        processobj["process"]
        globalobj["Global()"]
    end
    
    subgraph "radare2 Object Methods"
        command["radare2.command<br/>js_command()"]
        version["radare2.version<br/>R2_VERSION"]
    end
    
    subgraph "console Object Methods"
        log["console.log<br/>js_console_log()"]
    end
    
    subgraph "process Object Properties"
        args["process.args<br/>Command Arguments"]
    end
    
    subgraph "Global State Access"
        shared["Global()<br/>js_get_global()"]
        sharedobj["Shared Object<br/>Cross-execution state"]
    end
    
    subgraph "C Implementation Functions"
        jscmd["js_command()"]
        jslog["js_console_log()"]
        jsglob["js_get_global()"]
    end
    
    radare2obj --> command
    radare2obj --> version
    consoleobj --> log
    processobj --> args
    globalobj --> shared
    
    command --> jscmd
    log --> jslog
    shared --> jsglob
    
    sharedobj -.-> shared
```

**JavaScript Global Environment Setup**

The JavaScript environment setup occurs in `r2dec_create()` at [c/r2dec-plugin.c:72-105](), where several global objects are registered to provide JavaScript code with access to radare2 functionality:

| Global Object | Methods/Properties | C Implementation | Purpose |
|---------------|-------------------|------------------|---------|
| `radare2` | `command()`, `version` | `js_command()` | Execute radare2 commands |
| `console` | `log()` | `js_console_log()` | Output to radare2 console |
| `process` | `args` | Static array | Access command arguments |
| `Global()` | Function | `js_get_global()` | Access shared state |

The `js_command()` function at [c/r2dec-plugin.c:27-48]() provides the primary interface for JavaScript code to execute radare2 commands, with proper console state management to prevent output conflicts.

Sources: [c/r2dec-plugin.c:72-105](), [c/r2dec-plugin.c:27-48](), [c/r2dec-plugin.c:50-65](), [c/r2dec-plugin.c:67-70]()

## Configuration System Integration

The plugin integrates with radare2's configuration system by registering environment variables and providing autocomplete functionality for commands.

```mermaid
graph TB
    subgraph "Configuration Variables"
        r2decasm["r2dec.asm<br/>Show pseudo next to assembly"]
        r2decblocks["r2dec.blocks<br/>Show only scope blocks"]
        r2deccasts["r2dec.casts<br/>Hide casts in pseudo code"]
        r2decdebug["r2dec.debug<br/>Don't catch exceptions"]
        r2dechighlight["r2dec.highlight<br/>Highlight current address"]
        r2decpaddr["r2dec.paddr<br/>Use physical addresses for xrefs"]
        r2decslow["r2dec.slow<br/>Load all data to avoid multirequests"]
        r2decxrefs["r2dec.xrefs<br/>Show xrefs in pseudo code"]
    end
    
    subgraph "Autocomplete Commands"
        pddbase["pdd"]
        pddhelp["pdd?"]
        pddcomment["pdd*"]
        pddasm["pdda"]
        pddblocks["pddb"]
        pddcodeline["pddc"]
        pddfunctions["pddf"]
        pddissue["pddi"]
    end
    
    subgraph "Configuration Setup"
        setpref["SETPREF Macro"]
        configlock["r_config_lock()"]
        autocompleteadd["r_core_autocomplete_add()"]
    end
    
    setpref --> r2decasm
    setpref --> r2decblocks
    setpref --> r2deccasts
    setpref --> r2decdebug
    setpref --> r2dechighlight
    setpref --> r2decpaddr
    setpref --> r2decslow
    setpref --> r2decxrefs
    
    autocompleteadd --> pddbase
    autocompleteadd --> pddhelp
    autocompleteadd --> pddcomment
    autocompleteadd --> pddasm
    autocompleteadd --> pddblocks
    autocompleteadd --> pddcodeline
    autocompleteadd --> pddfunctions
    autocompleteadd --> pddissue
```

**Configuration Variable Registration**

During plugin initialization in `r_cmd_pdd_init()` at [c/r2dec-plugin.c:216-243](), the plugin registers eight configuration variables using the `SETPREF` macro at [c/r2dec-plugin.c:25](). These variables control various aspects of the decompilation output and behavior.

Each configuration variable follows the naming pattern `r2dec.*` and includes both a default value and a description that appears in radare2's help system. The configuration system is temporarily unlocked during initialization to allow the plugin to register its variables, then re-locked to prevent unauthorized modifications.

Command autocomplete functionality is also registered for all `pdd` command variants, enabling tab completion in the radare2 shell.

Sources: [c/r2dec-plugin.c:216-243](), [c/r2dec-plugin.c:24-25](), [c/r2dec-plugin.c:232-241]()

## JavaScript Entry Point Integration

The final integration point connects the C plugin infrastructure to the JavaScript decompilation engine through a well-defined entry point that receives processed arguments and manages the decompilation workflow.

The main JavaScript entry point at [js/r2dec-plugin.js:113]() receives command arguments processed by the C plugin layer and coordinates the entire decompilation process through the shared global state established by the C-JavaScript bridge. This creates a seamless integration where radare2 users interact with familiar `pdd` commands while the actual decompilation logic executes in a JavaScript environment with full access to radare2's capabilities.

Sources: [js/r2dec-plugin.js:43-113](), [js/r2dec-plugin.js:16-22](), [c/r2dec.c:241-243]()

---

# Page: JavaScript Runtime

# JavaScript Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/r2dec-plugin.c](c/r2dec-plugin.c)
- [c/r2dec.c](c/r2dec.c)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)
- [js/r2dec-plugin.js](js/r2dec-plugin.js)

</details>



This document covers the JavaScript execution environment in r2dec, including the QuickJS runtime integration, the bridge between C and JavaScript layers, and the global object setup that enables JavaScript code to interact with radare2. For information about the overall plugin integration with radare2, see [Plugin Integration](#3.1). For details about the decompilation process that runs within this runtime, see [Decompilation Pipeline](#3.3).

## Runtime Architecture

The r2dec JavaScript runtime is built on QuickJS and provides a bridge between the radare2 C plugin and the JavaScript decompilation logic. The runtime manages module loading, global object setup, and command execution.

### JavaScript Runtime Components

```mermaid
graph TB
    subgraph "C Layer"
        A[r2dec_t] --> B[JSRuntime]
        B --> C[JSContext]
        D[ExecContext] --> C
        D --> E[RCore]
    end
    
    subgraph "Global Objects"
        C --> F["radare2.command()"]
        C --> G["console.log()"]
        C --> H["Global()"]
        C --> I["process.args"]
        C --> J["atob/btoa"]
        C --> K["Limits"]
    end
    
    subgraph "JavaScript Modules"
        L["js/r2dec-plugin.js"] --> M["libdec/libdec.js"]
        L --> N["libdec/r2util.js"]
        L --> O["libdec/r2pipe.js"]
        M --> P["Core Decompilation"]
        N --> Q["Utilities & Config"]
        O --> R["Command Interface"]
    end
    
    subgraph "Bytecode System"
        S["JavaScript Sources"] --> T["Compiled Bytecode"]
        T --> U["js/bytecode.h"]
        U --> C
    end
    
    F --> O
    Q --> F
    L --> H
    
    style A fill:#f9f9f9
    style L fill:#e1f5fe
    style F fill:#f3e5f5
```

**Sources:** [c/r2dec.c:12-15](), [c/r2dec-plugin.c:13-17](), [js/r2dec-plugin.js:16-23]()

## QuickJS Integration

The JavaScript runtime is implemented using QuickJS, which provides a lightweight JavaScript engine that can be embedded in C applications.

### Runtime Initialization

The `r2dec_new()` function creates and configures the QuickJS runtime:

```mermaid
graph TD
    A["r2dec_new()"] --> B["JS_NewRuntime()"]
    B --> C["JS_NewContextRaw()"]
    C --> D["JS_AddIntrinsic*()"]
    D --> E["Setup Global Objects"]
    E --> F["js_load_all_modules()"]
    F --> G["Return r2dec_t*"]
    
    D --> H["BaseObjects"]
    D --> I["Eval"]
    D --> J["RegExp"]
    D --> K["JSON"]
    D --> L["TypedArrays"]
    D --> M["Promise"]
    D --> N["BigInt"]
    D --> O["Date"]
```

The runtime initialization includes essential JavaScript intrinsics and custom global objects needed for decompilation:

| Object | Purpose | Implementation |
|--------|---------|---------------|
| `atob/btoa` | Base64 encoding/decoding | [c/r2dec.c:124-175]() |
| `Limits` | Integer constants | [c/r2dec.c:208-216]() |
| `radare2.command` | Execute r2 commands | [c/r2dec-plugin.c:27-48]() |
| `console.log` | Output logging | [c/r2dec-plugin.c:50-65]() |

**Sources:** [c/r2dec.c:177-235](), [c/r2dec.c:192-200]()

### Module Loading System

JavaScript modules are compiled to bytecode and embedded in the C binary. The loading process involves:

1. **Bytecode Compilation**: JavaScript sources are converted to QuickJS bytecode
2. **Module Registration**: Bytecode is included via `js/bytecode.h` 
3. **Runtime Loading**: `js_load_module()` loads and executes the bytecode

```mermaid
sequenceDiagram
    participant C as "C Runtime"
    participant QJS as "QuickJS"
    participant BC as "Bytecode"
    participant MOD as "JS Module"
    
    C->>QJS: JS_ReadObject(bytecode)
    QJS->>BC: Parse bytecode
    BC->>QJS: Return module object
    QJS->>MOD: JS_ResolveModule()
    MOD->>QJS: Module dependencies
    QJS->>MOD: JS_EvalFunction()
    MOD->>C: Module executed
```

**Sources:** [c/r2dec.c:89-110](), [c/r2dec.c:241-243]()

## C-JavaScript Bridge

The bridge between C and JavaScript is implemented through the `ExecContext` structure and global function bindings.

### Execution Context Management

```mermaid
graph LR
    A["ExecContext"] --> B["RCore *core"]
    A --> C["void *bed"]
    A --> D["JSValue shared"]
    
    B --> E["radare2 instance"]
    C --> F["console sleep state"]
    D --> G["shared JS objects"]
    
    E --> H["r_core_cmd_str()"]
    F --> I["r_cons_sleep_*()"]
    G --> J["Global() access"]
```

The `ExecContext` structure maintains the connection between the JavaScript execution environment and the radare2 core instance, enabling JavaScript code to execute radare2 commands and access shared state.

**Sources:** [c/r2dec-plugin.c:13-17](), [c/r2dec-plugin.c:72-105]()

### Command Execution Bridge

The `js_command()` function provides the primary interface for JavaScript to execute radare2 commands:

1. **Input Validation**: Ensures exactly one string argument
2. **Context Access**: Retrieves `ExecContext` from JavaScript context
3. **Console Management**: Handles sleep/wake for output control  
4. **Command Execution**: Calls `r_core_cmd_str()` with the command
5. **Result Return**: Returns command output as JavaScript string

**Sources:** [c/r2dec-plugin.c:27-48]()

## Global Environment Setup

The JavaScript global environment is configured with objects and functions needed for decompilation.

### Shared State System

```mermaid
graph TB
    subgraph "Global Shared Object"
        A["Global()"] --> B["Shared.evars"]
        A --> C["Shared.context"] 
        A --> D["Shared.printer"]
        A --> E["Shared.argdb"]
        A --> F["Shared.xrefs"]
        A --> G["Shared.warning"]
    end
    
    subgraph "Configuration"
        B --> H["Environment Variables"]
        B --> I["Command Arguments"]
        B --> J["r2dec Settings"]
    end
    
    subgraph "Runtime State"
        C --> K["Output Context"]
        D --> L["Printing System"]
        E --> M["Argument Database"]
        F --> N["Cross References"]
    end
    
    H --> O["r2util.evars()"]
    K --> P["libdec.context()"]
    L --> Q["Printer()"]
```

The global shared state is managed through the `Global()` function, which provides access to configuration, runtime state, and utility objects throughout the decompilation process.

**Sources:** [js/r2dec-plugin.js:16-23](), [js/libdec/r2util.js:187-271]()

### Process Arguments

The JavaScript `process.args` array receives command-line arguments passed from the radare2 plugin:

| Argument | JavaScript Flag | Purpose |
|----------|----------------|---------|
| `--assembly` | `honor.assembly` | Show assembly alongside pseudo-code |
| `--blocks` | `honor.blocks` | Show only scope blocks |
| `--debug` | `extra.debug` | Enable debug mode |
| `--colors` | `honor.color` | Enable syntax highlighting |

**Sources:** [c/r2dec-plugin.c:95-101](), [js/libdec/r2util.js:187-271]()

## Command Execution Flow

The flow from JavaScript command execution to radare2 output demonstrates the runtime's integration:

```mermaid
sequenceDiagram
    participant JS as "JavaScript Code"
    participant R2CMD as "radare2.command()"
    participant CTX as "ExecContext"
    participant CORE as "RCore"
    participant CONS as "r_cons"
    
    JS->>R2CMD: radare2.command("aflj")
    R2CMD->>CTX: JS_GetContextOpaque()
    CTX->>CONS: r_cons_sleep_end()
    CTX->>CORE: r_core_cmd_str("aflj")
    CORE->>CTX: command output
    CTX->>CONS: r_cons_sleep_begin()
    CTX->>R2CMD: return JSString
    R2CMD->>JS: command result
```

This flow ensures proper console state management while allowing JavaScript code to execute arbitrary radare2 commands and receive their output for processing.

**Sources:** [c/r2dec-plugin.c:27-48](), [js/libdec/r2pipe.js]()

### Error Handling

The runtime includes comprehensive error handling for JavaScript exceptions:

1. **Exception Capture**: `JS_GetException()` retrieves thrown exceptions
2. **Error Detection**: `JS_IsError()` identifies Error objects  
3. **Stack Trace**: Extracts and prints stack information
4. **Resource Cleanup**: Frees JavaScript values properly

**Sources:** [c/r2dec.c:30-46](), [js/libdec/r2util.js:304-315]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js/libdec/arch/arm.js](js/libdec/arch/arm.js)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/core/instruction.js](js/libdec/core/instruction.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)
- [js/libdec/testsuite.js](js/libdec/testsuite.js)

</details>



The decompilation pipeline is the core processing engine that transforms assembly instructions extracted from radare2 into pseudo-C code. This document covers the step-by-step process from initial data extraction through final code generation, including session management, instruction processing, and architecture-specific handling.

For information about how the pipeline integrates with radare2's plugin system, see [Plugin Integration](#3.1). For details about JavaScript runtime environment, see [JavaScript Runtime](#3.2). For architecture-specific instruction handling details, see [Architecture Support](#3.4).

## Pipeline Overview

The decompilation pipeline consists of five main stages orchestrated by the core module:

```mermaid
flowchart TD
    A["Data Extraction"] --> B["Session Creation"]
    B --> C["Pre-Analysis"]
    C --> D["Instruction Decompilation"]
    D --> E["Post-Analysis"]
    E --> F["Output Generation"]
    
    subgraph "Core Functions"
        B1["_session()"]
        C1["_pre_analysis()"]
        D1["_decompile()"]
        E1["_post_analysis()"]
        F1["_print()"]
    end
    
    A --> B1
    B --> C1
    C --> D1
    D --> E1
    E --> F1
```

**Pipeline Stage Data Flow**

Sources: [js/libdec/core.js:150-220](), [js/libdec/core.js:66-72](), [js/libdec/core.js:80-92](), [js/libdec/core.js:38-56](), [js/libdec/core.js:98-143]()

## Data Extraction and Session Creation

The pipeline begins with data extraction from radare2 using the `r2util.data()` function, which collects all necessary information for decompilation:

| Data Type | radare2 Command | Purpose |
|-----------|----------------|---------|
| Architecture | `e asm.arch` | Determines instruction handler |
| Control Flow | `agj` | Function blocks and jumps |
| Functions | `aflj` | Function metadata and arguments |
| Symbols | `isj` | Symbol resolution |
| Strings | `Csj` | String references |
| Variables | `afvj` | Local variable information |

The `_session` constructor creates the primary decompilation context:

```mermaid
graph TB
    subgraph "Session Creation Process"
        A["data.graph[0].blocks"] --> B["Block Sorting"]
        B --> C["Instruction Creation"]
        C --> D["Symbol/String Assignment"]
        D --> E["Session Object"]
    end
    
    subgraph "Session Components"
        E --> F["this.blocks[]"]
        E --> G["this.instructions[]"]
        E --> H["this.routine_name"]
        E --> I["Global().xrefs"]
    end
```

**Session Object Structure and Initialization**

The session processes each instruction block, filters duplicates by location, and creates `Instruction` objects with associated metadata including symbols, strings, classes, and function callees.

Sources: [js/libdec/core.js:150-220](), [js/libdec/r2util.js:273-290](), [js/libdec/core/instruction.js:88-157]()

## Pre-Analysis Stage

The `_pre_analysis` function prepares the instruction set for decompilation:

```mermaid
flowchart LR
    A["session.instructions"] --> B["arch.preanalisys()"]
    B --> C["Copy to session.blocks[0]"]
    C --> D["Update Block Bounds"]
    
    subgraph "Architecture Hook"
        B1["Optional preprocessing"]
        B2["Architecture-specific setup"]
    end
    
    B --> B1
    B --> B2
```

**Pre-Analysis Instruction Setup**

This stage allows architecture-specific preprocessing and copies all instructions into the first block for processing.

Sources: [js/libdec/core.js:66-72]()

## Instruction Decompilation

The core decompilation happens in `_decompile`, which processes each instruction using architecture-specific handlers:

```mermaid
graph TD
    A["instructions[i]"] --> B["instr.parsed.mnem"]
    B --> C["arch.instructions[mnem]"]
    C --> D{Handler Exists?}
    D -->|Yes| E["fcn(instr, arch_context, instructions)"]
    D -->|No| F["Base.unknown(instr.assembly)"]
    E --> G["instr.code = result"]
    F --> G
    G --> H["Next Instruction"]
    
    subgraph "Architecture Handlers"
        I["ARM: add, mov, ldr, etc."]
        J["x86: mov, push, call, etc."]
        K["RISC-V: addi, load, etc."]
    end
    
    C --> I
    C --> J
    C --> K
```

**Architecture-Specific Instruction Processing**

Each instruction's mnemonic is looked up in the architecture's instruction table. For example, ARM's `add` instruction:

```javascript
add: function(instr, context, instructions) {
    var marker = _apply_marker_math(instr, context);
    if (marker) {
        return marker;
    }
    return _common_math(instr.parsed, Base.add);
}
```

Sources: [js/libdec/core.js:80-92](), [js/libdec/arch/arm.js:782-788]()

## Post-Analysis and Control Flow

The `_post_analysis` stage handles control flow analysis and routine creation:

```mermaid
flowchart TD
    A["ControlFlow(session)"] --> B["arch.postanalisys()"]
    B --> C["Routine Name Processing"]
    C --> D["Scope.routine Creation"]
    
    subgraph "Routine Object"
        D --> E["returns: arch.returns()"]
        D --> F["args: arch.arguments()"]
        D --> G["locals: arch.localvars()"]
        D --> H["globals: arch.globalvars()"]
    end
    
    subgraph "Control Flow Analysis"
        A --> I["Block Relationships"]
        A --> J["Jump Target Resolution"]
        A --> K["Loop Detection"]
    end
```

**Control Flow and Routine Structure Creation**

This stage creates the final `Scope.routine` object that represents the decompiled function with proper type information and variable scoping.

Sources: [js/libdec/core.js:38-56]()

## Output Generation

The `_print` function handles multiple output formats based on configuration:

```mermaid
graph TD
    A["session.routine"] --> B{Output Mode?}
    B -->|ascomment| C["session.ascomment()"]
    B -->|ascodeline| D["session.ascodeline()"]
    B -->|normal| E["Standard Output"]
    B -->|allfunctions| F["Batch Processing"]
    
    subgraph "Standard Output Components"
        E --> G["Header Comments"]
        E --> H["Macros & Dependencies"]
        E --> I["session.print()"]
        E --> J["Closing Braces"]
    end
    
    subgraph "radare2 Integration"
        C --> K["Global().evars.add_comment()"]
        D --> L["Global().evars.add_code_line()"]
    end
```

**Output Format Selection and Generation**

The pipeline supports multiple output modes including direct console output, radare2 comments, and code line annotations.

Sources: [js/libdec/core.js:98-143]()

## Architecture Integration Points

The pipeline integrates with architecture-specific modules through well-defined interfaces:

| Function | Purpose | Example (ARM) |
|----------|---------|---------------|
| `arch.parse()` | Parse assembly into operands | Extract mnemonic and operands |
| `arch.instructions[mnem]` | Instruction handlers | `add`, `mov`, `ldr` functions |
| `arch.preanalisys()` | Pre-processing hook | Setup ARM-specific context |
| `arch.postanalisys()` | Post-processing hook | ARM calling convention |
| `arch.arguments()` | Extract function arguments | ARM register mapping |
| `arch.returns()` | Determine return type | ARM return value analysis |

**Architecture Handler Integration Pattern**

Each architecture module provides instruction handlers that return `Base` objects representing the decompiled operation. For example, ARM's memory operations use `_memory()` helper function to generate appropriate `Base.read_memory()` or `Base.write_memory()` calls.

Sources: [js/libdec/arch/arm.js:72-131](), [js/libdec/arch/arm.js:937-947]()

## Error Handling and Debugging

The pipeline includes comprehensive error handling and debugging support:

```mermaid
graph LR
    A["Exception"] --> B{Debug Mode?}
    B -->|Enabled| C["Full Stack Trace"]
    B -->|Disabled| D["User-Friendly Message"]
    D --> E["Issue Generation Hint"]
    E --> F["pddi Command Suggestion"]
    
    subgraph "Debug Output"
        C --> G["exception.message"]
        C --> H["exception.stack"]
    end
```

**Error Handling and Debug Information Flow**

The `r2util.debug()` function provides different error reporting modes based on the `r2dec.debug` environment variable setting.

Sources: [js/libdec/r2util.js:304-315]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPERS.md](DEVELOPERS.md)
- [js/libdec/arch/arm.js](js/libdec/arch/arm.js)
- [js/libdec/core/instruction.js](js/libdec/core/instruction.js)
- [js/libdec/testsuite.js](js/libdec/testsuite.js)

</details>



This document describes how r2dec supports different processor architectures and implements the instruction handling system. Architecture support enables r2dec to decompile binaries for various CPU architectures by providing architecture-specific instruction parsing and decompilation logic.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#3.3). For details on adding new architectures, see [Extending Architectures](#4.3).

## Architecture Plugin System

r2dec implements architecture support through a modular plugin system where each supported architecture is defined as a JavaScript module that exports a standardized interface.

### Architecture Module Structure

```mermaid
graph TB
    subgraph "Architecture Module Interface"
        A["arch.instructions"] --> B["Instruction Handlers"]
        A --> C["arch.parse()"]
        A --> D["arch.context()"]
        A --> E["arch.preanalisys()"]
        A --> F["arch.postanalisys()"]
        A --> G["arch.localvars()"]
        A --> H["arch.globalvars()"]
        A --> I["arch.arguments()"]
        A --> J["arch.returns()"]
    end
    
    subgraph "Core Integration"
        K["Archs.js"] --> L["arm.js"]
        K --> M["x86.js"]
        K --> N["riscv.js"]
        K --> O["Additional Architectures"]
    end
    
    subgraph "Instruction Processing"
        B --> P["Base Operations"]
        P --> Q["Base.add()"]
        P --> R["Base.assign()"]
        P --> S["Base.call()"]
        P --> T["Base.conditional()"]
    end
    
    A --> K
    L --> A
    M --> A
    N --> A
    O --> A
```

Sources: [DEVELOPERS.md:8-46](), [js/libdec/arch/arm.js:780-1357]()

### Architecture Registration

Architecture modules are registered in the centralized `Archs.js` registry, which maps architecture names to their corresponding implementation modules:

```mermaid
graph LR
    subgraph "radare2 Integration"
        A["asm.arch setting"] --> B["Architecture Selection"]
    end
    
    subgraph "r2dec Architecture Registry"
        B --> C["Archs.js"]
        C --> D["arm: arm.js"]
        C --> E["x86: x86.js"]
        C --> F["riscv: riscv.js"]
        C --> G["custom: custom.js"]
    end
    
    subgraph "Architecture Modules"
        D --> H["ARM Implementation"]
        E --> I["x86 Implementation"]
        F --> J["RISC-V Implementation"]
        G --> K["Custom Implementation"]
    end
```

Sources: [DEVELOPERS.md:49-65]()

## Instruction Processing Pipeline

### Instruction Parsing and Execution

The instruction processing pipeline converts assembly instructions into pseudo-C code through a standardized flow:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Raw Assembly"] --> B["arch.parse()"]
        B --> C["Parsed Instruction Object"]
    end
    
    subgraph "Instruction Object Creation"
        C --> D["_instruction constructor"]
        D --> E["instruction.parsed"]
        E --> F["instruction.assembly"]
        E --> G["instruction.simplified"]
    end
    
    subgraph "Architecture-Specific Processing"
        F --> H["Architecture Selection"]
        H --> I["Instruction Handler Lookup"]
        I --> J["instructions[mnem]()"]
    end
    
    subgraph "Instruction Execution"
        J --> K["Handler Function"]
        K --> L["Base Operations"]
        L --> M["Pseudo-C Generation"]
    end
    
    subgraph "Context Management"
        N["arch.context()"] --> O["Context Object"]
        O --> P["Register Tracking"]
        O --> Q["Condition State"]
        O --> R["Variable Management"]
    end
    
    K --> O
    M --> S["Instruction Code Output"]
```

Sources: [js/libdec/core/instruction.js:88-157](), [js/libdec/arch/arm.js:780-1357]()

### Instruction Handler Interface

Each instruction handler follows a standardized interface pattern:

| Parameter | Type | Description |
|-----------|------|-------------|
| `instr` | `Instruction` | Current instruction object with parsed data |
| `context` | `Object` | Architecture-specific context for state tracking |
| `instructions` | `Array` | Complete instruction array for cross-instruction analysis |

**Return Value**: Base operation object or composed operations

Sources: [DEVELOPERS.md:80-91](), [js/libdec/arch/arm.js:782-788]()

## Supported Architecture Features

### ARM Architecture Implementation

The ARM architecture module demonstrates the comprehensive feature set available:

```mermaid
graph TB
    subgraph "ARM Instruction Categories"
        A["Arithmetic Operations"] --> A1["add, sub, mul, madd"]
        A --> A2["fadd, fmul, msub"]
        
        B["Memory Operations"] --> B1["ldr, ldrb, ldrh, ldur"]
        B --> B2["str, strb, strh, stur"]
        B --> B3["ldm, stm, pop"]
        
        C["Control Flow"] --> C1["b, bl, blx, bx"]
        C --> C2["cbz, cbnz, cmp"]
        C --> C3["beq, bne, blt, bge"]
        
        D["Data Movement"] --> D1["mov, movt, movw, movz"]
        D --> D2["adr, adrp, mvn"]
        
        E["Bitwise Operations"] --> E1["and, orr, eor, eon"]
        E --> E2["lsl, lsr, asl, asr"]
        
        F["Security Extensions"] --> F1["autia, autib, pacia"]
        F --> F2["pacda, pacdb, xpacd"]
    end
    
    subgraph "ARM-Specific Features"
        G["Register Handling"] --> G1["32-bit ARM registers"]
        G --> G2["64-bit AArch64 registers"]
        G --> G3["Zero registers (wzr, xzr)"]
        
        H["Calling Conventions"] --> H1["ARM32 (r0-r3)"]
        H --> H2["ARM64 (x0-x7)"]
        H --> H3["CDECL support"]
        
        I["Conditional Execution"] --> I1["ARM conditional suffixes"]
        I --> I2["IT block processing"]
        
        J["ObjC Integration"] --> J1["ObjC method calls"]
        J --> J2["ObjC receiver/selector"]
    end
```

Sources: [js/libdec/arch/arm.js:780-1357](), [js/libdec/arch/arm.js:594-693]()

### Architecture-Specific Operand Handling

Different architectures handle operands and addressing modes through specialized parsing:

| Architecture | Operand Features | Register Conventions |
|--------------|------------------|---------------------|
| ARM | Shifted operands, barrel shifter, immediate values | r0-r15, w0-w31, x0-x31 |
| x86 | Complex addressing modes, segment registers | eax-edi, rax-r15 |
| RISC-V | Simple addressing, compressed instructions | x0-x31, f0-f31 |

Sources: [js/libdec/arch/arm.js:12-45](), [js/libdec/arch/arm.js:47-52]()

## Architecture Extension Framework

### Minimal Architecture Template

New architectures must implement the required interface methods:

```mermaid
graph TB
    subgraph "Required Methods"
        A["instructions"] --> A1["Instruction handler map"]
        B["parse()"] --> B1["Assembly to object conversion"]
        C["context()"] --> C1["Initialize context object"]
    end
    
    subgraph "Optional Analysis Methods"
        D["preanalisys()"] --> D1["Pre-processing setup"]
        E["postanalisys()"] --> E1["Post-processing cleanup"]
    end
    
    subgraph "Variable Management"
        F["localvars()"] --> F1["Local variable detection"]
        G["globalvars()"] --> G1["Global variable detection"]
        H["arguments()"] --> H1["Function argument detection"]
        I["returns()"] --> I1["Return type detection"]
    end
    
    subgraph "Base Operations Integration"
        J["Base.add()"] --> J1["Addition operations"]
        J --> J2["Base.assign()"]
        J --> J3["Base.call()"]
        J --> J4["Base.conditional()"]
        J --> J5["Base.nop()"]
    end
    
    A1 --> J
    B1 --> K["Parsed Object"]
    C1 --> L["Context State"]
```

Sources: [DEVELOPERS.md:9-48]()

### Architecture Registration Process

To register a new architecture:

1. **Create Architecture Module**: Implement the architecture interface in `js/libdec/arch/newarch.js`
2. **Register in Archs.js**: Add import and export entry in the central registry
3. **Architecture Name Mapping**: Use the same name as radare2's `asm.arch` setting

The architecture selection process uses radare2's `asm.arch` environment variable to determine which architecture module to load, regardless of bit width or other architecture parameters.

Sources: [DEVELOPERS.md:49-65](), [js/libdec/testsuite.js:36-48]()

### Context and State Management

Architecture modules manage execution context through the `context()` method, which typically includes:

- **Condition State**: For conditional instruction processing (`cond.a`, `cond.b`)  
- **Register Tracking**: Current register values and assignments
- **Variable Storage**: Local and global variable mappings
- **Marker System**: Cross-instruction data flow tracking

Sources: [js/libdec/arch/arm.js:140-153](), [js/libdec/testsuite.js:7-34]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPERS.md](DEVELOPERS.md)
- [meson.build](meson.build)

</details>



This document provides a comprehensive guide for developers who want to contribute to or extend r2dec. It covers the development environment setup, build system, extension frameworks, and development workflows needed to work with the r2dec codebase.

For detailed build instructions, see [Building from Source](#4.1). For information about the testing infrastructure and CI/CD pipelines, see [Testing Infrastructure](#4.2). For step-by-step guidance on adding new processor architectures, see [Extending Architectures](#4.3). For understanding the core decompilation engine internals, see [Core Development](#4.4).

## Development Environment Overview

r2dec is a hybrid C/JavaScript project that integrates with radare2 as a core plugin. The development environment consists of several key components:

- **C Plugin Layer**: Native code that integrates with radare2's plugin system
- **JavaScript Runtime**: QuickJS engine that executes the decompilation logic
- **Build System**: Meson-based build configuration with dependency management
- **Extension Framework**: Template-based system for adding new processor architectures

The project supports two primary build modes: a standalone executable (`r2dec-standalone`) for testing and development, and a radare2 plugin library (`core_pdd`) for production use.

Sources: [meson.build:1-128](), [DEVELOPERS.md:1-92]()

## Build System Architecture

The build system is centered around Meson and manages the complex integration between C code, JavaScript compilation, and radare2 dependencies.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        A["meson.build"] --> B["Project Setup"]
        B --> C["Compiler Detection"]
        C --> D["Build Mode Selection"]
    end
    
    subgraph "Dependencies"
        E["libquickjs Subproject"] --> F["quickjs_dep"]
        G["radare2 Detection"] --> H["r2_libdir"]
        G --> I["r2_incdir"] 
        G --> J["r2_plugdir"]
    end
    
    subgraph "JavaScript Compilation"
        K["modjs_gen"] --> L["JavaScript Module Generation"]
        M["qjsc"] --> N["Bytecode Compilation"]
        L --> O["bytecode_h"]
        N --> P["bytecode_mod_h"]
    end
    
    subgraph "Build Targets"
        Q{Build Mode}
        Q --> R["Standalone Mode"]
        Q --> S["Plugin Mode"]
        R --> T["r2dec-standalone"]
        S --> U["core_pdd.so"]
    end
    
    D --> Q
    F --> T
    F --> U
    H --> U
    I --> U
    J --> U
    O --> T
    O --> U
    P --> T
    P --> U
```

### Key Build Components

| Component | Purpose | Source Files |
|-----------|---------|--------------|
| `modjs_gen` | JavaScript module generator | [tools/modjs_gen.c]() |
| `qjsc` | QuickJS bytecode compiler | [tools/qjsc_mod.c]() |
| `libquickjs_proj` | JavaScript engine dependency | Subproject |
| `r2dec_src` | Core C source files | [c/r2dec.c](), [c/base64.c]() |

The build system automatically detects radare2 installation paths using `radare2 -H` commands and configures the appropriate include directories, library directories, and plugin installation paths.

Sources: [meson.build:15-16](), [meson.build:62-80](), [meson.build:18-31]()

## Architecture Extension Framework

r2dec provides a structured framework for adding support for new processor architectures through a template-based system.

### Extension Architecture

```mermaid
graph TB
    subgraph "Architecture Registration"
        A["js/libdec/archs.js"] --> B["Architecture Import"]
        B --> C["Architecture Export Map"]
    end
    
    subgraph "Architecture Implementation"
        D["js/libdec/arch/arch_name.js"] --> E["Instruction Handlers"]
        E --> F["instructions.add"]
        E --> G["instructions.nop"] 
        E --> H["instructions.invalid"]
        D --> I["Parser Function"]
        I --> J["parse(assembly)"]
        D --> K["Context Management"]
        K --> L["context()"]
        K --> M["preanalisys()"]
        K --> N["postanalisys()"]
        D --> O["Variable Handlers"]
        O --> P["localvars()"]
        O --> Q["globalvars()"]
        O --> R["arguments()"]
        O --> S["returns()"]
    end
    
    subgraph "Base Infrastructure"
        T["js/libdec/core/base.js"] --> U["Base.add()"]
        T --> V["Base.nop()"]
        T --> W["Base.assign()"]
        T --> X["Base.composed()"]
    end
    
    subgraph "Variable System"
        Y["Variable.functionPointer()"] --> Z["Function Pointer Types"]
        Y --> AA["Variable.pointer()"]
        Y --> BB["Variable.local()"]
        Y --> CC["Variable.string()"]
    end
    
    C --> D
    F --> U
    G --> V
    L --> M
    M --> N
    U --> Y
    V --> Y
    W --> Y
    X --> Y
```

### Extension Process

The architecture extension process follows these steps:

1. **Create Architecture File**: Create `js/libdec/arch/[arch_name].js` following the template in [DEVELOPERS.md:10-47]()
2. **Implement Required Functions**: Define instruction handlers, parser, and context management
3. **Register Architecture**: Add import and export entries in `js/libdec/archs.js`
4. **Test Integration**: Verify the architecture works with the decompilation pipeline

The architecture name must match the `asm.arch` setting in radare2 for automatic selection during decompilation.

Sources: [DEVELOPERS.md:5-66](), [DEVELOPERS.md:49-65]()

## Development Workflow

### Key Development Areas

| Area | Description | Entry Points |
|------|-------------|--------------|
| **C Plugin Layer** | radare2 integration and QuickJS runtime | [c/r2dec-plugin.c](), [c/r2dec.c]() |
| **JavaScript Core** | Decompilation engine and architecture support | [js/libdec/core.js](), [js/libdec/r2util.js]() |
| **Architecture Support** | Processor-specific instruction handling | [js/libdec/arch/]() directory |
| **Build System** | Meson configuration and dependency management | [meson.build]() |

### Instruction Handler Development

When implementing new instruction handlers, developers work with three key parameters:

- `instr`: Current instruction being analyzed with `instr.parsed` containing the parsed assembly
- `context`: Shared state object for storing data between instruction analysis passes  
- `instructions`: Array of all instruction objects for cross-reference analysis

The instruction handlers return `Base.*` function calls that generate the pseudo-C representation of the assembly instruction.

Sources: [DEVELOPERS.md:80-91](), [DEVELOPERS.md:69-78]()

## Getting Started

To begin developing with r2dec:

1. **Environment Setup**: Ensure radare2, Meson, and C compiler are installed
2. **Build Configuration**: Use `meson setup build` to configure the build directory
3. **Development Build**: Use `meson compile -C build` to build the project
4. **Testing**: Run with standalone mode for development testing
5. **Architecture Extension**: Follow the template in [DEVELOPERS.md]() for new architectures

The build system supports both standalone executable development and plugin library generation, allowing developers to test changes independently before integration with radare2.

Sources: [meson.build:35-59](), [meson.build:61-127](), [DEVELOPERS.md:1-92]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/continuous-tests.yml](.github/workflows/continuous-tests.yml)
- [meson.build](meson.build)

</details>



This document covers the complete process for building r2dec from source code, including dependencies, build system configuration, and platform-specific compilation instructions. It explains both the standalone executable and radare2 plugin build targets.

For information about development workflows and testing, see [Testing Infrastructure](#4.2). For details about extending the codebase, see [Extending Architectures](#4.3).

## Prerequisites

r2dec uses the Meson build system and requires several dependencies to compile successfully. The build process supports multiple platforms including Linux, Windows (x86/x64), and macOS.

### Required Dependencies

| Dependency | Purpose | Detection Method |
|------------|---------|------------------|
| **Meson** ≥0.55.0 | Build system | [meson.build:4]() |
| **Ninja** | Build backend | [.github/workflows/ci.yml:28]() |
| **C Compiler** | Compilation | GCC (Linux), MSVC (Windows) |
| **Python** ≥3.10 | Meson dependency | [.github/workflows/ci.yml:26]() |
| **radare2** | Plugin integration | [meson.build:62]() |
| **libquickjs** | JavaScript runtime | [meson.build:15]() |

### Optional Dependencies

- **pkg-config**: For dependency detection
- **winflexbison3**: Windows-specific (Chocolatey package)
- **ESLint**: For code quality checks

Sources: [.github/workflows/ci.yml:20-210](), [meson.build:1-129]()

## Build System Architecture

The build system uses Meson with custom tools for JavaScript bytecode generation and supports both standalone and plugin build modes.

### Build System Flow

```mermaid
flowchart TD
    A["meson.build"] --> B["Dependency Detection"]
    B --> C["libquickjs Subproject"]
    B --> D["radare2 Detection"]
    
    A --> E["Custom Tools Build"]
    E --> F["modjs_gen Executable"]
    E --> G["qjsc Executable"]
    
    F --> H["JavaScript Processing"]
    G --> H
    H --> I["bytecode_h"]
    H --> J["bytecode_mod_h"]
    
    D --> K{Build Mode}
    K --> L["Standalone Mode"]
    K --> M["Plugin Mode"]
    
    L --> N["r2dec-standalone"]
    M --> O["libcore_pdd.so"]
    
    I --> N
    J --> N
    I --> O
    J --> O
```

Sources: [meson.build:4-128]()

### Dependencies Resolution

```mermaid
flowchart LR
    A["meson setup"] --> B["find_program radare2"]
    B --> C["radare2 -H R2_INCDIR"]
    B --> D["radare2 -H R2_LIBDIR"] 
    B --> E["radare2 -H R2_LIBR_PLUGINS"]
    
    F["subproject libquickjs"] --> G["libquickjs_dep"]
    
    C --> H["r2dec_incs"]
    D --> I["r2dec_deps"]
    E --> J["install_dir"]
    
    I --> K["Link Libraries"]
    K --> L["r_core"]
    K --> M["r_util"]
    K --> N["r_cons"]
    K --> O["r_config"]
    K --> P["r_io"]
    K --> Q["r_lang"]
```

Sources: [meson.build:62-92]()

## Build Configuration

### Configuration Options

The build system provides several configuration options that can be set during the `meson setup` phase:

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `standalone` | boolean | false | Build standalone executable instead of plugin |
| `r2_incdir` | string | auto-detected | radare2 include directory path |
| `r2_libdir` | string | auto-detected | radare2 library directory path |
| `r2_plugdir` | string | auto-detected | radare2 plugin installation directory |

### Compiler Flags

The build system applies specific compiler and linker flags for optimal performance and compatibility:

**C Compiler Args**: [meson.build:9]()
- `-fvisibility=hidden`: Hide internal symbols
- `-flto`: Link-time optimization
- `-fvisibility-inlines-hidden`: Additional symbol hiding

**Linker Args**: [meson.build:44-48](), [meson.build:104-109]()
- `-Wl,--exclude-libs,ALL`: Exclude external library symbols

Sources: [meson.build:8-127]()

## Platform-Specific Instructions

### Linux Build

The Linux build process is the most straightforward and is used as the reference implementation in CI.

```bash
# Install dependencies
sudo pip3 install meson ninja

# Install radare2 (example using .deb packages)
wget https://github.com/radareorg/radare2/releases/download/5.9.8/radare2_5.9.8_amd64.deb
wget https://github.com/radareorg/radare2/releases/download/5.9.8/radare2-dev_5.9.8_amd64.deb
sudo dpkg -i *.deb

# Build and install plugin
meson setup build
sudo ninja -C build install

# Test installation
r2 -Qc 'af;pdd' /bin/ls
```

Sources: [.github/workflows/ci.yml:40-76]()

### Windows Build (x64)

Windows builds use MSVC toolchain and require specific environment setup:

```cmd
# Install dependencies via pip and chocolatey
pip install ninja meson wget
choco install winflexbison3
choco install zip

# Download and extract radare2
python -m wget https://github.com/radareorg/radare2/releases/download/5.9.8/radare2-5.9.8-w64.zip -o r2.zip
unzip r2.zip
mv radare2-5.9.8-w64 radare2

# Set environment variables
set PKG_CONFIG_PATH=%CD%\radare2\lib\pkgconfig
set CFLAGS=-I%CD%\radare2\include
set LDFLAGS=-L%CD%\radare2\lib
set PATH=%CD%\radare2\bin;%PATH%

# Configure and build
call "C:\Program Files (x86)\Microsoft Visual Studio\2019\Enterprise\VC\Auxiliary\Build\vcvarsall.bat" x64
meson setup --buildtype=release -Dr2_incdir="radare2\include\libr" build
ninja -C build
```

Sources: [.github/workflows/ci.yml:115-161]()

### Windows Build (x86)

The x86 build follows the same process as x64 but uses different toolchain configuration:

```cmd
# Use x86 toolchain
call "C:\Program Files (x86)\Microsoft Visual Studio\2019\Enterprise\VC\Auxiliary\Build\vcvarsall.bat" x86

# Download x86 radare2
python -m wget https://github.com/radareorg/radare2/releases/download/5.9.8/radare2-5.9.8-w32.zip -o r2.zip
```

Sources: [.github/workflows/ci.yml:162-209]()

## Build Targets

### Plugin Target (Default)

The default build produces `libcore_pdd.so` (or `.dll` on Windows) that integrates with radare2 as a core plugin.

**Source Files**: [meson.build:82-86]()
- `c/r2dec.c`: Core C implementation
- `c/base64.c`: Base64 utilities  
- `c/r2dec-plugin.c`: Plugin interface
- `bytecode_h`: Generated JavaScript bytecode
- `bytecode_mod_h`: Generated module bytecode

**Dependencies**: [meson.build:88-92]()
- `libquickjs_dep`: JavaScript engine
- `r_core`, `r_util`, `r_cons`, `r_config`, `r_io`, `r_lang`: radare2 libraries

### Standalone Target

The standalone executable can be built by enabling the `standalone` option during configuration.

```bash
meson setup -Dstandalone=true build
ninja -C build
```

**Source Files**: [meson.build:36-39]()
- Same core files as plugin
- `c/r2dec-standalone.c`: Standalone entry point instead of plugin interface

Sources: [meson.build:35-59]()

## JavaScript Bytecode Generation

r2dec uses custom tools to convert JavaScript source files into C header files containing bytecode arrays.

### Bytecode Generation Pipeline

```mermaid
flowchart LR
    A["JavaScript Sources"] --> B["modjs_gen"]
    B --> C["bytecode_mod_h"]
    
    A --> D["qjsc"]
    D --> E["bytecode_h"]
    
    C --> F["C Compilation"]
    E --> F
    
    F --> G["Final Binary"]
```

**Tools**: [meson.build:18-31]()
- `modjs_gen`: Custom module generator from `tools/modjs_gen.c`
- `qjsc`: Modified QuickJS compiler from `tools/qjsc_mod.c`

Sources: [meson.build:18-33](), [js/meson.build]()

## Troubleshooting

### Common Build Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `radare2 not found` | Missing radare2 installation | Install radare2 or set manual paths |
| `libquickjs build fails` | Missing flex/bison | Install `winflexbison3` (Windows) or `flex`/`bison` (Linux) |
| `Plugin not loading` | Wrong plugin directory | Verify `R2_LIBR_PLUGINS` path |
| `Symbol visibility errors` | Compiler flag issues | Ensure `-fvisibility=hidden` is supported |

### Manual Path Configuration

If automatic detection fails, manually specify paths:

```bash
meson setup \
  -Dr2_incdir=/usr/include/libr \
  -Dr2_libdir=/usr/lib \
  -Dr2_plugdir=/usr/lib/radare2/plugins \
  build
```

### Verification

Test the built plugin:

```bash
# List loaded plugins
r2 -Qc 'Lc' malloc://10

# Test decompilation
r2 -Qc 'af;pdd' /bin/ls
```

Expected output should contain "r2dec pseudo code output".

Sources: [.github/workflows/ci.yml:58-66]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci-scripts/ci-tests.sh](.ci-scripts/ci-tests.sh)
- [.ci-scripts/vsdevenv.ps1](.ci-scripts/vsdevenv.ps1)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/continuous-tests.yml](.github/workflows/continuous-tests.yml)

</details>



This document covers the automated testing and continuous integration infrastructure for r2dec. This includes GitHub Actions workflows, multi-platform build testing, code quality checks, and regression testing systems. For information about building from source manually, see [Building from Source](#4.1).

## Overview

The r2dec testing infrastructure consists of two main GitHub Actions workflows that provide comprehensive testing coverage across multiple platforms and ensure code quality standards. The system automatically validates changes through build testing, linting, and regression testing against a separate test repository.

## CI/CD Pipeline Architecture

The testing infrastructure is built around GitHub Actions workflows that handle different aspects of quality assurance:

```mermaid
flowchart TD
    subgraph "GitHub Events"
        A["push to master"] --> C["ci.yml"]
        B["pull_request"] --> C
        D["any push"] --> E["continuous-tests.yml"]
    end
    
    subgraph "Main CI Pipeline"
        C --> F["sources job"]
        C --> G["linux job"]
        C --> H["w64 job"]
        C --> I["w32 job"]
        F --> J["meson subprojects download"]
        G --> K["ubuntu-latest + radare2_5.9.8_amd64.deb"]
        H --> L["windows-latest + radare2-5.9.8-w64.zip"]
        I --> M["windows-latest + radare2-5.9.8-w32.zip"]
    end
    
    subgraph "Quality Checks"
        E --> N["eslint job"]
        E --> O["tests job"]
        N --> P["ci-eslint.sh"]
        O --> Q["ci-tests.sh"]
        Q --> R["r2dec-regression repository"]
    end
    
    subgraph "Artifacts"
        F --> S["r2dec-5.9.8-src-with-deps.zip"]
        G --> T["r2dec_5.9.8_linux_amd64.zip"]
        H --> U["r2dec-5.9.8-w64.zip"]
        I --> V["r2dec-5.9.8-w32.zip"]
    end
```

Sources: [.github/workflows/ci.yml:1-209](), [.github/workflows/continuous-tests.yml:1-28]()

## Platform Testing Matrix

The CI system tests r2dec across multiple platforms to ensure compatibility:

| Platform | Runner | Architecture | radare2 Package | Build Tool |
|----------|--------|--------------|-----------------|------------|
| Linux | `ubuntu-latest` | x64 | `radare2_5.9.8_amd64.deb` | meson + ninja |
| Windows | `windows-latest` | x64 | `radare2-5.9.8-w64.zip` | meson + MSVC |
| Windows | `windows-latest` | x86 | `radare2-5.9.8-w32.zip` | meson + MSVC |

Each platform job follows a consistent pattern:

```mermaid
flowchart LR
    A["checkout code"] --> B["setup dependencies"]
    B --> C["install radare2"]
    C --> D["meson setup build"]
    D --> E["ninja build"]
    E --> F["functional test"]
    F --> G["package artifacts"]
    
    F --> H["r2 -Qc 'af;pdd' /bin/ls"]
    H --> I["grep 'r2dec pseudo code output'"]
```

Sources: [.github/workflows/ci.yml:40-75](), [.github/workflows/ci.yml:115-161](), [.github/workflows/ci.yml:162-208]()

## Functional Testing

Each build includes a basic functional test to verify the plugin loads and produces expected output:

The test executes [.github/workflows/ci.yml:60-66]():
- `R2_DEBUG=1 r2 -Qc 'Lc' malloc://10` - Verify plugin loading
- `r2 -Qc 'af;pdd' /bin/ls` - Execute decompilation on `/bin/ls`
- Grep for `"r2dec pseudo code output"` string in output
- Exit with error code 1 if expected output not found

Sources: [.github/workflows/ci.yml:58-67]()

## Code Quality Checks

The continuous testing workflow [.github/workflows/continuous-tests.yml]() provides ongoing quality assurance:

### ESLint Integration

JavaScript code quality is enforced through ESLint:
- Runs on every push to any branch
- Uses Node.js version 21
- Executes [.ci-scripts/ci-eslint.sh]() script
- Automatically cancels previous runs on new pushes

### Regression Testing

The system integrates with an external regression test repository:

```mermaid
flowchart TD
    A["tests job triggered"] --> B["ci-tests.sh execution"]
    B --> C["apt install meson ninja-build"]
    C --> D["clone r2dec-regression repo"]
    D --> E{"branch exists?"}
    E -->|Yes| F["git clone --branch $CI_BRANCH"]
    E -->|No| G["git clone default branch"]
    F --> H["./testall.sh $CI_WORKDIR/r2dec-js ci"]
    G --> H
    H --> I["return exit code"]
```

The regression testing process [.ci-scripts/ci-tests.sh:9-22]():
1. Attempts to clone matching branch from `r2dec-regression` repository
2. Falls back to default branch if specific branch doesn't exist
3. Executes `testall.sh` script with CI mode
4. Returns error code if tests fail

Sources: [.github/workflows/continuous-tests.yml:21-27](), [.ci-scripts/ci-tests.sh:1-23]()

## Build Environment Configuration

### Windows Environment Setup

Windows builds require specific toolchain configuration:

```mermaid
flowchart LR
    A["ilammy/msvc-dev-cmd action"] --> B["set arch: x64/x86"]
    B --> C["install dependencies"]
    C --> D["choco install winflexbison3 zip"]
    D --> E["pip install ninja meson wget"]
    E --> F["setup environment variables"]
    F --> G["PKG_CONFIG_PATH, CFLAGS, LDFLAGS"]
```

Key environment variables set for Windows builds [.github/workflows/ci.yml:141-149]():
- `PKG_CONFIG_PATH` - Points to radare2 pkg-config files
- `CFLAGS` - Include directories for radare2 headers
- `LDFLAGS` - Library directories for radare2 libraries
- `DESTDIR` - Installation destination
- `PLUGINDIR` - Plugin installation directory

### Concurrency Control

Both workflows implement automatic cancellation of previous runs [.github/workflows/ci.yml:11-14]():
```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}-${{ github.event_name }}
  cancel-in-progress: true
```

This prevents resource waste and ensures only the latest changes are being tested.

Sources: [.github/workflows/ci.yml:122-158](), [.github/workflows/continuous-tests.yml:4-7]()

## Artifact Generation

The CI system produces distributable artifacts for each successful build:

| Artifact | Content | Purpose |
|----------|---------|---------|
| `r2dec-5.9.8-src-with-deps.zip` | Source code with subprojects | Distribution package |
| `r2dec_5.9.8_linux_amd64.zip` | `libcore_pdd.so` | Linux plugin binary |
| `r2dec-5.9.8-w64.zip` | Windows x64 DLL | Windows 64-bit plugin |
| `r2dec-5.9.8-w32.zip` | Windows x86 DLL | Windows 32-bit plugin |

The artifact naming follows the pattern `r2dec-{R2V}-{platform}` where `R2V` environment variable defines the target radare2 version [.github/workflows/ci.yml:17]().

Sources: [.github/workflows/ci.yml:31-39](), [.github/workflows/ci.yml:68-75](), [.github/workflows/ci.yml:158-161](), [.github/workflows/ci.yml:205-208]()

## Development Workflow Integration

The testing infrastructure integrates with the development workflow by:

1. **Automatic Triggering** - Tests run on every push to master and all pull requests
2. **Quality Gates** - ESLint and regression tests must pass for code acceptance
3. **Multi-platform Validation** - Ensures compatibility across target platforms
4. **Artifact Availability** - Provides ready-to-use binaries for testing and distribution

The system supports the development process described in [Core Development](#4.4) by providing immediate feedback on code changes and ensuring compatibility with the radare2 plugin architecture detailed in [Plugin Integration](#3.1).

Sources: [.github/workflows/ci.yml:3-14](), [.github/workflows/continuous-tests.yml:2-7]()

---

# Page: Extending Architectures

# Extending Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPERS.md](DEVELOPERS.md)
- [js/libdec/arch/arm.js](js/libdec/arch/arm.js)
- [js/libdec/core/instruction.js](js/libdec/core/instruction.js)
- [js/libdec/testsuite.js](js/libdec/testsuite.js)

</details>



This document explains how to add support for new processor architectures to r2dec. It covers the file structure, required interface functions, instruction handler implementation, and registration process for integrating new architectures into the decompilation pipeline.

For information about the overall decompilation process, see [3.3](#3.3). For details about the core instruction handling system, see [4.4](#4.4).

## Overview

r2dec's architecture support is modular, with each processor architecture implemented as a separate JavaScript module in the `js/libdec/arch/` directory. Each architecture module must implement a standardized interface that handles instruction parsing, decompilation, and context management for that specific processor family.

## Architecture Module Structure

### File Organization

New architecture modules follow a consistent file structure within the r2dec codebase:

```mermaid
graph TD
    A["js/libdec/arch/"] --> B["arm.js"]
    A --> C["x86.js"] 
    A --> D["riscv.js"]
    A --> E["your_arch.js"]
    
    F["js/libdec/archs.js"] --> G["Architecture Registry"]
    G --> H["import arm from './arch/arm.js'"]
    G --> I["import your_arch from './arch/your_arch.js'"]
    
    J["radare2 'e asm.arch'"] --> K["Architecture Selection"]
    K --> G
```

**Architecture Module File Structure**

Sources: [DEVELOPERS.md:6-66](), [js/libdec/arch/arm.js:1-10]()

### Required Module Interface

Each architecture module must export a default object implementing the following interface:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `instructions` | Instruction handler mapping | Object |
| `parse` | Assembly parsing function | Object |
| `context` | Context object factory | Function |
| `preanalisys` | Pre-analysis hook | Function |
| `postanalisys` | Post-analysis hook | Function |
| `localvars` | Local variable extraction | Function |
| `globalvars` | Global variable extraction | Function |
| `arguments` | Function argument extraction | Function |
| `returns` | Return type determination | Function |

Sources: [DEVELOPERS.md:9-46]()

## Creating a New Architecture

### Basic Template Structure

To create a new architecture, start with this minimal template:

```mermaid
graph LR
    A["Assembly Input"] --> B["parse()"]
    B --> C["instruction handlers"]
    C --> D["Base.* operations"]
    D --> E["Pseudo-C Output"]
    
    F["context()"] --> G["Context Object"]
    G --> C
    
    H["preanalisys()"] --> I["Instruction Preprocessing"]
    I --> C
    
    C --> J["postanalisys()"]
    J --> K["Final Processing"]
```

**Architecture Processing Pipeline**

The template structure requires these core components:

```javascript
import Base from '../core/base.js';

export default {
    instructions: {
        add: function(instr, context, instructions) {
            return Base.add(instr.parsed.opd[0], instr.parsed.opd[1], instr.parsed.opd[2]);
        },
        nop: function() {
            return Base.nop();
        },
        invalid: function(instr, context, instructions) {
            return Base.nop();
        }
    },
    parse: function(assembly) {
        var tokens = assembly.trim().split(' ');
        return { mnem: tokens.shift(), opd: tokens };
    },
    context: function() {
        return { cond: { a: '?', b: '?' } };
    }
    // ... additional required functions
};
```

Sources: [DEVELOPERS.md:9-48]()

### Instruction Handler Implementation

Instruction handlers receive three parameters and must return appropriate `Base` operations:

```mermaid
graph TB
    A["function(instr, context, instructions)"] --> B["instr.parsed"]
    A --> C["context state"]
    A --> D["instructions array"]
    
    B --> E["instr.parsed.mnem"]
    B --> F["instr.parsed.opd[]"]
    
    E --> G["Instruction Mnemonic"]
    F --> H["Operand Array"]
    
    I["Base.add()"] --> J["Arithmetic Operations"]
    I --> K["Base.assign()"]
    I --> L["Base.call()"]
    I --> M["Base.conditional()"]
    
    G --> I
    H --> I
    C --> I
```

**Instruction Handler Data Flow**

Common instruction patterns include:

- **Arithmetic**: `Base.add(dst, src1, src2)`, `Base.subtract(dst, src1, src2)`
- **Memory**: `Base.read_memory(addr, dst, bits)`, `Base.write_memory(addr, src, bits)`
- **Control Flow**: `Base.call(function, args)`, `Base.return(value)`
- **Assignment**: `Base.assign(dst, src)`

Sources: [DEVELOPERS.md:69-91](), [js/libdec/arch/arm.js:782-788]()

## Advanced Instruction Handling

### Memory Operations and Stack Management

Complex architectures require sophisticated memory and stack handling:

```mermaid
graph TD
    A["Memory Instruction"] --> B["_memory() function"]
    B --> C["Stack Operation Check"]
    C --> D["_stack_load()"]
    C --> E["_stack_store()"]
    C --> F["Regular Memory Access"]
    
    D --> G["Local Variable Assignment"]
    E --> H["Local Variable Store"]
    F --> I["Base.read_memory()"]
    F --> J["Base.write_memory()"]
    
    K["Context Variables"] --> L["_is_local_var()"]
    L --> D
    L --> E
```

**Memory Operation Processing**

The ARM implementation demonstrates complex memory handling with stack variable detection and local variable management through functions like `_stack_store()` and `_stack_load()`.

Sources: [js/libdec/arch/arm.js:73-131](), [js/libdec/arch/arm.js:755-773]()

### Function Call Conventions

Different architectures implement specific calling conventions:

```mermaid
graph TB
    A["Function Call"] --> B["_call() handler"]
    B --> C["Calling Convention Detection"]
    
    C --> D["ARM32: _populate_arm_call_args()"]
    C --> E["ARM64: _populate_arm64_call_args()"]
    C --> F["CDECL: _populate_cdecl_call_args()"]
    
    D --> G["r0-r6 registers"]
    E --> H["x0-x6/w0-w6 registers"]
    F --> I["Stack-based args"]
    
    G --> J["Argument Extraction"]
    H --> J
    I --> J
    
    J --> K["Base.call(function, args)"]
```

**Function Call Convention Handling**

The ARM architecture supports multiple calling conventions with specialized argument extraction functions for each type.

Sources: [js/libdec/arch/arm.js:479-693](), [js/libdec/arch/arm.js:307-408]()

## Registration and Integration

### Architecture Registry

New architectures must be registered in the central registry:

```mermaid
graph LR
    A["js/libdec/archs.js"] --> B["import statements"]
    B --> C["import arm from './arch/arm.js'"]
    B --> D["import your_arch from './arch/your_arch.js'"]
    
    E["export default object"] --> F["arm: arm"]
    E --> G["your_arch: your_arch"]
    
    H["radare2 asm.arch"] --> I["Architecture Selection"]
    I --> E
```

**Architecture Registration Process**

The registry maps architecture names to their respective modules, enabling runtime selection based on radare2's `asm.arch` setting.

Sources: [DEVELOPERS.md:49-65]()

### Integration with Core Systems

The architecture modules integrate with several core r2dec systems:

```mermaid
graph TB
    A["js/libdec/core.js"] --> B["Architecture Selection"]
    B --> C["js/libdec/archs.js"]
    C --> D["Architecture Module"]
    
    E["js/libdec/r2util.js"] --> F["Radare2 Interface"]
    F --> G["Assembly Data"]
    G --> D
    
    D --> H["parse() function"]
    D --> I["instruction handlers"]
    D --> J["context management"]
    
    K["js/libdec/core/base.js"] --> L["Base Operations"]
    I --> L
    
    M["js/libdec/core/instruction.js"] --> N["Instruction Objects"]
    H --> N
    I --> N
```

**Core System Integration**

Architecture modules interact with the instruction processing pipeline, base operations system, and radare2 interface through well-defined APIs.

Sources: [js/libdec/core/instruction.js:88-102](), [DEVELOPERS.md:69-79]()

## Variable and Type Management

### Context and Variable Handling

Architecture modules manage variables and context through specialized functions:

```mermaid
graph TD
    A["Variable Management"] --> B["Variable.local()"]
    A --> C["Variable.pointer()"]
    A --> D["Variable.functionPointer()"]
    A --> E["Variable.string()"]
    
    F["Context Management"] --> G["context.cond"]
    F --> H["context.vars"]
    F --> I["context.markers"]
    
    J["Architecture Functions"] --> K["localvars()"]
    J --> L["globalvars()"]
    J --> M["arguments()"]
    J --> N["returns()"]
    
    B --> O["Type System Integration"]
    C --> O
    D --> O
    E --> O
```

**Variable and Context Management**

Architecture modules must properly handle variable creation, type management, and context state to generate accurate pseudo-C output.

Sources: [DEVELOPERS.md:73-78](), [js/libdec/arch/arm.js:165-205]()

---

# Page: Core Development

# Core Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPERS.md](DEVELOPERS.md)
- [c/r2dec-plugin.c](c/r2dec-plugin.c)
- [c/r2dec.c](c/r2dec.c)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)
- [js/r2dec-plugin.js](js/r2dec-plugin.js)

</details>



This document covers the internal architecture of the r2dec decompilation engine and provides guidance for developers who want to contribute to the core codebase. It focuses on understanding the decompilation pipeline, JavaScript runtime integration, and module organization.

For information about building the project from source, see [Building from Source](#4.1). For extending architecture support, see [Extending Architectures](#4.3). For testing infrastructure, see [Testing Infrastructure](#4.2).

## Core Decompilation Pipeline

The heart of r2dec is the decompilation pipeline implemented in the `core.js` module. This pipeline transforms assembly instructions into pseudo-C code through a series of well-defined phases.

### Pipeline Architecture

```mermaid
flowchart TD
    A["Session Creation"] --> B["Pre-Analysis"]
    B --> C["Instruction Decompilation"]
    C --> D["Post-Analysis"]
    D --> E["Output Generation"]
    
    subgraph "Session (_session)"
        F["session.blocks[]"]
        G["session.instructions[]"]
        H["session.routine_name"]
        I["session.routine"]
    end
    
    subgraph "Analysis Phases"
        J["_pre_analysis()"]
        K["_decompile()"]
        L["_post_analysis()"]
        M["_print()"]
    end
    
    A --> F
    B --> J
    C --> K
    D --> L
    E --> M
    
    J --> G
    K --> G
    L --> I
    M --> I
```

**Sources:** [js/libdec/core.js:145-220](), [js/libdec/core.js:222-230]()

### Session Management

The `_session` function creates the fundamental data structure that holds all decompilation state:

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| `blocks` | Basic block organization | Single block containing all instructions |
| `instructions` | Parsed instruction objects | Filtered for duplicates, enhanced with metadata |
| `routine_name` | Function name | Extracted from radare2 graph data |
| `routine` | Final routine object | Created during post-analysis with signature info |

**Sources:** [js/libdec/core.js:150-220]()

### Analysis Phase Details

#### Pre-Analysis (`_pre_analysis`)
- Calls architecture-specific `preanalisys` function
- Copies instructions to the first block
- Updates block boundaries
- Prepares instruction metadata

#### Decompilation (`_decompile`)  
- Iterates through all instructions in sequence
- Maps assembly mnemonics to architecture-specific handlers
- Transforms each instruction using `arch.instructions[mnem]` functions
- Handles unknown instructions with `Base.unknown`

#### Post-Analysis (`_post_analysis`)
- Performs control flow analysis via `ControlFlow(session)`
- Calls architecture-specific `postanalisys` function
- Creates the final `Scope.routine` object with function signature
- Applies hardcoded fixes for known functions like `main`

**Sources:** [js/libdec/core.js:38-56](), [js/libdec/core.js:66-72](), [js/libdec/core.js:80-92]()

## JavaScript Runtime Integration

The r2dec plugin integrates with radare2 through a C layer that manages a QuickJS JavaScript runtime. This architecture allows the decompilation logic to be written in JavaScript while maintaining tight integration with radare2's C APIs.

### Runtime Architecture

```mermaid
flowchart TB
    subgraph "radare2 Core"
        A["RCore"]
        B["Command Interface"]
        C["r_cmd_pdd()"]
    end
    
    subgraph "r2dec Plugin Layer"
        D["ExecContext"]
        E["r2dec_t"]
        F["JSRuntime"]
        G["JSContext"]
    end
    
    subgraph "JavaScript Environment"
        H["Global Objects"]
        I["radare2.command()"]
        J["console.log()"]
        K["Global()"]
        L["r2dec-plugin.js"]
    end
    
    subgraph "Decompilation Modules"
        M["libdec.core"]
        N["r2util"]
        O["r2pipe"]
    end
    
    A --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
    G --> L
    L --> M
    L --> N
    L --> O
    
    I --> C
    N --> O
    O --> I
```

**Sources:** [c/r2dec-plugin.c:13-17](), [c/r2dec.c:12-15](), [c/r2dec-plugin.c:72-105]()

### C-JavaScript Bridge Functions

The plugin provides several bridge functions that allow JavaScript to interact with radare2:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `js_command` | Execute radare2 commands | [c/r2dec-plugin.c:27-48]() |
| `js_console_log` | Print to radare2 console | [c/r2dec-plugin.c:50-65]() |
| `js_get_global` | Access shared global state | [c/r2dec-plugin.c:67-70]() |

### Runtime Lifecycle

1. **Creation** (`r2dec_create`): Initializes QuickJS runtime and context, sets up global objects
2. **Execution** (`r2dec_run`): Loads and executes the main JavaScript bytecode
3. **Destruction** (`r2dec_destroy`): Cleans up JavaScript context and runtime

**Sources:** [c/r2dec-plugin.c:72-105](), [c/r2dec-plugin.c:107-111](), [c/r2dec.c:241-243]()

## Module Architecture and Data Flow

The r2dec codebase is organized into several key modules that work together to perform decompilation. Understanding their relationships is crucial for core development.

### Module Interaction Diagram

```mermaid
flowchart LR
    subgraph "Entry Point"
        A["r2dec-plugin.js"]
        B["main()"]
    end
    
    subgraph "Core Engine"
        C["libdec.core"]
        D["core.session()"]
        E["core.analysis"]
        F["core.decompile()"]
        G["core.print()"]
    end
    
    subgraph "r2 Interface"
        H["r2util"]
        I["r2util.evars()"]
        J["r2util.data()"]
        K["r2pipe"]
        L["radare2.command()"]
    end
    
    subgraph "Architecture Support"
        M["libdec.archs"]
        N["arch.instructions"]
        O["arch.context()"]
        P["arch.parse()"]
    end
    
    A --> B
    B --> I
    B --> J
    B --> C
    D --> J
    E --> N
    F --> N
    G --> H
    H --> K
    K --> L
    C --> M
    
    I --> H
    J --> H
```

**Sources:** [js/r2dec-plugin.js:43-111](), [js/libdec/core.js:1-16](), [js/libdec/r2util.js:168-318]()

### Key Module Responsibilities

#### r2util Module
The `r2util` module serves as the primary interface between the JavaScript decompilation engine and radare2:

- **Environment Variables** (`evars`): Processes command-line arguments and r2 configuration
- **Data Extraction** (`data`): Retrieves function graphs, symbols, strings, and metadata
- **Command Interface**: Provides argument parsing and help text generation
- **Sanitization**: Manages r2 environment state during decompilation

**Sources:** [js/libdec/r2util.js:187-272](), [js/libdec/r2util.js:273-290]()

#### Core Session Management
The core module orchestrates the entire decompilation process:

```mermaid
stateDiagram-v2
    [*] --> SessionCreation
    SessionCreation --> PreAnalysis
    PreAnalysis --> InstructionLoop
    InstructionLoop --> InstructionProcessing
    InstructionProcessing --> InstructionLoop
    InstructionLoop --> PostAnalysis
    PostAnalysis --> OutputGeneration
    OutputGeneration --> [*]
    
    state InstructionProcessing {
        [*] --> ParseMnemonic
        ParseMnemonic --> LookupHandler
        LookupHandler --> ExecuteHandler
        ExecuteHandler --> StoreResult
        StoreResult --> [*]
    }
```

**Sources:** [js/libdec/core.js:80-92](), [js/r2dec-plugin.js:24-41]()

## Contributing to Core Development

### Code Organization Principles

The r2dec codebase follows several key organizational principles:

1. **Separation of Concerns**: C layer handles radare2 integration, JavaScript handles decompilation logic
2. **Modular Architecture**: Each module has a specific responsibility (r2util for r2 interface, core for pipeline, etc.)
3. **Architecture Abstraction**: Architecture-specific code is isolated in separate modules
4. **Immutable Analysis**: The analysis pipeline doesn't modify the original instruction data

### Common Development Patterns

#### Adding New Core Functionality

When adding new core functionality, follow this pattern:

1. **Identify the appropriate module**: Core logic goes in `core.js`, r2 interface code in `r2util.js`
2. **Maintain the pipeline structure**: New analysis phases should fit into pre/decompile/post pattern
3. **Use the session object**: Store state in the session rather than global variables
4. **Handle errors gracefully**: Use the debug infrastructure in `r2util.debug`

#### Working with the Instruction Pipeline

The instruction processing loop in `_decompile` is the core of the engine:

```javascript
// Pattern for adding instruction-level analysis
for (var i = 0; i < instructions.length; i++) {
    var instr = instructions[i];
    var fcn = arch.instructions[instr.parsed.mnem];
    instr.code = fcn ? fcn(instr, arch_context, instructions) : new Base.unknown(instr.assembly);
}
```

**Sources:** [js/libdec/core.js:82-91]()

### Testing and Debugging

The core provides several debugging mechanisms:

- **Debug Mode**: Enable with `r2dec.debug=true` to see JavaScript stack traces
- **Issue Generation**: Use `pddi` command to generate test data
- **Exception Handling**: The `r2util.debug` function formats exceptions for users

**Sources:** [js/libdec/r2util.js:304-315](), [js/libdec/r2util.js:138-160]()

### Development Guidelines

Based on the existing codebase patterns:

1. **Follow the established module boundaries** - Don't mix r2 interface code with pure decompilation logic
2. **Use the Global() pattern** - Access shared state through the Global() function rather than direct imports
3. **Maintain backward compatibility** - The plugin API should remain stable for users
4. **Document new analysis phases** - Any new pre/post analysis functions should be documented
5. **Test with multiple architectures** - Core changes affect all supported architectures

**Sources:** [DEVELOPERS.md:67-92](), [js/libdec/r2util.js:1-10]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPERS.md](DEVELOPERS.md)
- [README.md](README.md)

</details>



This page provides comprehensive technical reference documentation for r2dec's commands, configuration options, architecture support, and internal code organization. It serves as the authoritative source for all technical details needed by developers, advanced users, and system integrators.

For step-by-step usage instructions, see [User Guide](#2). For development and extension guidance, see [Development](#4).

## Command System Architecture

The r2dec command system is built around the `pdd` family of commands that interface with radare2's plugin system. The following diagram shows how commands flow through the system:

### Command Processing Flow

```mermaid
flowchart TD
    subgraph "radare2 Core"
        A["RCore"] --> B["Plugin System"]
        B --> C["r2dec_cmd_handler"]
    end
    
    subgraph "r2dec C Plugin Layer"
        C --> D["r2dec-plugin.c"]
        D --> E["cmd parsing"]
        E --> F["QuickJS Runtime"]
    end
    
    subgraph "JavaScript Command Layer"
        F --> G["r2dec-plugin.js"]
        G --> H["command_dispatcher"]
        H --> I{"Command Type"}
    end
    
    subgraph "Command Handlers"
        I --> J["pdd: core.decompile"]
        I --> K["pdda: --assembly flag"]
        I --> L["pddb: --blocks flag"] 
        I --> M["pddo: --offsets flag"]
        I --> N["pdd*: --as-comment flag"]
        I --> O["pddi: --issue flag"]
        I --> P["pddu: r2pm_upgrade"]
        I --> Q["pdds: branch_switch"]
    end
    
    subgraph "Core Processing"
        J --> R["libdec/core.js"]
        K --> R
        L --> R
        M --> R
        N --> R
        O --> R
        R --> S["session_create"]
        S --> T["arch_selection"]
        T --> U["decompile_function"]
    end
    
    subgraph "Output Processing"
        U --> V["output_formatter"]
        V --> W{"Output Mode"}
        W --> X["console_output"]
        W --> Y["html_output"]
        W --> Z["comment_output"]
        W --> AA["issue_data"]
    end
```

Sources: [README.md:39-71](), [c/r2dec-plugin.c](), [js/r2dec-plugin.js](), [js/libdec/core.js]()

### Command Arguments and Options

r2dec supports both short command variants and detailed option flags:

| Command | Purpose | Equivalent Flag |
|---------|---------|-----------------|
| `pdd` | Basic decompilation | Default mode |
| `pdda` | Assembly side-by-side | `--assembly` |
| `pddb` | Blocks/scopes only | `--blocks` |
| `pddo` | With offset information | `--offsets` |
| `pdd*` | As radare2 comments | `--as-comment` |
| `pddi` | Issue data generation | `--issue` |
| `pddu` | Upgrade via r2pm | N/A |
| `pdds <branch>` | Switch branch | N/A |

Additional flags available with `pdd --help`:

| Flag | Purpose | Configuration Variable |
|------|---------|------------------------|
| `--casts` | Show all casts | `r2dec.casts` |
| `--colors` | Enable syntax colors | `scr.color` |
| `--debug` | Don't catch exceptions | `r2dec.debug` |
| `--html` | HTML output format | `scr.html` |
| `--paddr` | Use physical addresses | `r2dec.paddr` |
| `--xrefs` | Show instruction xrefs | `r2dec.xrefs` |
| `--as-opcode` | Return as opcode | N/A |

Sources: [README.md:39-71]()

## Configuration System

r2dec's configuration system integrates with radare2's evaluable variables (`e` command) and supports both runtime flags and persistent `.radare2rc` settings.

### Configuration Architecture

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        A[".radare2rc"] --> B["radare2 eval system"]
        C["Command Line Flags"] --> D["argument_parser"]
        E["Environment Variables"] --> F["R2DEC_HOME"]
    end
    
    subgraph "radare2 Integration"
        B --> G["r2util.evars"]
        G --> H["config_resolver"]
    end
    
    subgraph "r2dec Configuration Variables"
        H --> I["r2dec.asm"]
        H --> J["r2dec.blocks"] 
        H --> K["r2dec.casts"]
        H --> L["r2dec.debug"]
        H --> M["r2dec.paddr"]
        H --> N["r2dec.slow"]
        H --> O["r2dec.theme"]
        H --> P["r2dec.xrefs"]
    end
    
    subgraph "Standard radare2 Variables"
        H --> Q["scr.html"]
        H --> R["scr.color"]
    end
    
    subgraph "Runtime Application"
        I --> S["output_formatting"]
        J --> S
        K --> S
        L --> T["exception_handling"]
        M --> U["address_resolution"]
        N --> V["performance_mode"]
        O --> W["color_theme"]
        P --> S
        Q --> X["html_renderer"]
        R --> Y["syntax_highlighting"]
    end
    
    D --> H
    F --> Z["repo_root_detection"]
```

Sources: [README.md:73-88](), [js/libdec/r2util.js]()

### Configuration Variables Reference

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2dec.asm` | boolean | false | Show pseudo next to assembly |
| `r2dec.blocks` | boolean | false | Show only scope blocks |
| `r2dec.casts` | boolean | true | Show all casts in pseudo code |
| `r2dec.debug` | boolean | false | Don't catch exceptions |
| `r2dec.paddr` | boolean | false | Use physical addresses for xrefs |
| `r2dec.slow` | boolean | false | Load all data before processing |
| `r2dec.theme` | string | default | Color theme for output |
| `r2dec.xrefs` | boolean | false | Show all xrefs in pseudo code |
| `scr.html` | boolean | false | Output HTML instead of text |
| `scr.color` | boolean | auto | Enable syntax colors |

Sources: [README.md:77-87]()

## Architecture Support Framework

r2dec uses a modular architecture system where each processor architecture is implemented as a separate JavaScript module with standardized interfaces.

### Architecture Module System

```mermaid
flowchart TD
    subgraph "Architecture Selection"
        A["radare2 asm.arch"] --> B["arch_detector"]
        B --> C["Archs.js registry"]
    end
    
    subgraph "Core Architecture Registry"
        C --> D["arm.js"]
        C --> E["x86.js"] 
        C --> F["mips.js"]
        C --> G["ppc.js"]
        C --> H["riscv.js"]
        C --> I["additional archs..."]
    end
    
    subgraph "Architecture Interface Contract"
        D --> J["instructions object"]
        D --> K["parse function"]
        D --> L["context function"]
        D --> M["preanalisys function"]
        D --> N["postanalisys function"]
        D --> O["localvars function"]
        D --> P["globalvars function"]
        D --> Q["arguments function"]
        D --> R["returns function"]
    end
    
    subgraph "Base Instruction System"
        J --> S["Base.add"]
        J --> T["Base.assign"]
        J --> U["Base.call"]
        J --> V["Base.composed"]
        J --> W["Base.nop"]
        J --> X["Base.return"]
        J --> Y["additional Base.*"]
    end
    
    subgraph "Variable Type System"
        S --> Z["Variable.local"]
        T --> Z
        U --> AA["Variable.pointer"]
        V --> BB["Variable.functionPointer"]
        W --> CC["Variable.string"]
    end
```

Sources: [js/libdec/archs.js](), [DEVELOPERS.md:7-91](), [js/libdec/arch/]()

### Supported Architecture Matrix

Based on the codebase analysis, r2dec supports the following architectures:

| Architecture | Status | Bit Width | File Location |
|--------------|--------|-----------|---------------|
| ARM | Stable | 16/32/64 | `js/libdec/arch/arm.js` |
| x86/x64 | Stable | 32/64 | `js/libdec/arch/x86.js` |
| MIPS | Stable | 32/64 | `js/libdec/arch/mips.js` |
| PowerPC | Stable | 32/64 | `js/libdec/arch/ppc.js` |
| SPARC | Stable | 32/64 | `js/libdec/arch/sparc.js` |
| AVR | Stable | 8/16 | `js/libdec/arch/avr.js` |
| Dalvik | Stable | 32 | `js/libdec/arch/dalvik.js` |
| V850 | Stable | 32 | `js/libdec/arch/v850.js` |
| RISC-V | Experimental | 32/64 | `js/libdec/arch/riscv.js` |
| 6502 | Experimental | 8 | `js/libdec/arch/6502.js` |
| 8051 | Experimental | 8 | `js/libdec/arch/8051.js` |
| M68K | Experimental | 32 | `js/libdec/arch/m68k.js` |
| SuperH | Experimental | 32 | `js/libdec/arch/sh.js` |
| WebAssembly | Experimental | 32/64 | `js/libdec/arch/wasm.js` |

Sources: [README.md:97-112](), [js/libdec/arch/]()

## Code Organization Overview

The r2dec codebase follows a layered architecture with clear separation between the C plugin interface, JavaScript runtime, and decompilation engine.

### Core Module Structure

```mermaid
flowchart TD
    subgraph "C Plugin Layer"
        A["c/r2dec-plugin.c"] --> B["RCorePlugin registration"]
        A --> C["c/r2dec.c"]
        C --> D["QuickJS runtime management"]
    end
    
    subgraph "JavaScript Entry Point"
        D --> E["js/r2dec-plugin.js"]
        E --> F["command_handling"]
        E --> G["environment_setup"]
    end
    
    subgraph "Core Decompilation Engine"
        F --> H["js/libdec/core.js"]
        H --> I["session_management"]
        H --> J["analysis_pipeline"]
        H --> K["output_generation"]
    end
    
    subgraph "Support Libraries"
        H --> L["js/libdec/r2util.js"]
        L --> M["radare2_interface"]
        L --> N["data_extraction"]
        L --> O["command_execution"]
    end
    
    subgraph "Architecture Modules"
        J --> P["js/libdec/archs.js"]
        P --> Q["architecture_registry"]
        Q --> R["js/libdec/arch/*.js"]
    end
    
    subgraph "Base Instruction Framework"
        R --> S["js/libdec/core/base.js"]
        S --> T["instruction_builders"]
        S --> U["js/libdec/core/variable.js"]
        U --> V["type_system"]
    end
    
    subgraph "Analysis Components"
        J --> W["js/libdec/core/instruction.js"]
        W --> X["instruction_representation"]
        J --> Y["js/libdec/core/printable.js"] 
        Y --> Z["output_formatting"]
    end
```

Sources: [c/r2dec-plugin.c](), [c/r2dec.c](), [js/r2dec-plugin.js](), [js/libdec/core.js](), [js/libdec/r2util.js](), [js/libdec/archs.js](), [js/libdec/arch/](), [js/libdec/core/]()

### Key API Interfaces

The architecture extension system relies on several key interfaces:

| Interface | Purpose | Required Methods |
|-----------|---------|------------------|
| `instructions` | Instruction handlers | Architecture-specific opcodes |
| `parse` | Assembly parsing | `function(assembly) -> {mnem, opd}` |
| `context` | State management | `function() -> context_object` |
| `preanalisys` | Pre-processing | `function(instructions, context)` |
| `postanalisys` | Post-processing | `function(instructions, context)` |
| `localvars` | Local variables | `function(context) -> [variables]` |
| `globalvars` | Global variables | `function(context) -> [variables]` |
| `arguments` | Function arguments | `function(context) -> [arguments]` |
| `returns` | Return type | `function(context) -> type_string` |

Sources: [DEVELOPERS.md:13-46]()

This reference documentation provides the complete technical foundation for understanding, using, and extending r2dec. For specific implementation details, consult the individual subsections: [Command Reference](#5.1), [Configuration Reference](#5.2), and [Supported Architectures](#5.3).

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a complete reference for all r2dec commands, arguments, and command-line options. It serves as a technical lookup for the available functionality exposed through the `pdd` command family and their associated parameters.

For detailed information about configuration variables and environment settings, see [Configuration Reference](#5.2). For architecture-specific command behavior, see [Supported Architectures](#5.3).

## Command Categories

r2dec exposes its functionality through radare2's command system via the `pdd` command family. Commands are organized into three main categories:

```mermaid
graph TB
    subgraph "Command Categories"
        A["pdd Command Family"] --> B["Core Decompilation Commands"]
        A --> C["Output Format Commands"] 
        A --> D["Utility Commands"]
        
        B --> E["pdd - Basic decompile"]
        B --> F["pdd* - As comments"]
        
        C --> G["pdda - With assembly"]
        C --> H["pddb - Blocks only"]
        C --> I["pddo - With offsets"]
        
        D --> J["pddi - Issue data"]
        D --> K["pddu - Upgrade"]
        D --> L["pdds - Switch branch"]
    end
    
    subgraph "Command Line Arguments"
        M["--help, --assembly, --blocks"] --> N["Behavior Modifiers"]
        O["--html, --issue, --colors"] --> P["Output Format Control"]
        Q["--as-comment, --as-opcode"] --> R["Integration Options"]
    end
    
    A --> M
```

Sources: [README.md:38-71]()

## Core pdd Commands

The following table lists all available `pdd` commands and their functionality:

| Command | Description | Output Format | Use Case |
|---------|-------------|---------------|----------|
| `pdd` | Decompile current function | Standard pseudo-C | Basic decompilation |
| `pdd?` | Show help message | Help text | Reference |
| `pdd*` | Decompile as radare2 comments | CCu commands | Persistent annotation |
| `pdda` | Decompile with assembly side-by-side | Pseudo-C + assembly | Code analysis |
| `pddb` | Decompile showing only scope blocks | Block structure only | Control flow analysis |
| `pddo` | Decompile with assembly offsets | Pseudo-C + offsets | Address mapping |
| `pddi` | Generate issue data | JSON format | Bug reporting |
| `pddu` | Install/upgrade r2dec via r2pm | Installation output | Maintenance |
| `pdds <branch>` | Switch r2dec branch | Branch switching | Development |

Sources: [README.md:40-50]()

## Command Line Arguments

r2dec supports extensive command-line arguments that modify decompilation behavior:

### Behavior Control Arguments

| Argument | Description | Default | Impact |
|----------|-------------|---------|--------|
| `--help` | Display help message | N/A | Shows usage information |
| `--debug` | Disable exception catching | false | Exposes internal errors |
| `--assembly` | Show pseudo next to assembly | false | Enables side-by-side view |
| `--blocks` | Show only scope blocks | false | Simplified output |
| `--offsets` | Show pseudo next to assembly offset | false | Address correlation |

### Output Format Arguments

| Argument | Description | Default | Output Type |
|----------|-------------|---------|-------------|
| `--html` | Output HTML instead of text | false | HTML formatted |
| `--colors` | Enable syntax colors | false | Colored text |
| `--casts` | Show all casts in pseudo code | true | Type information |
| `--xrefs` | Show instruction xrefs | false | Cross-references |

### Address Format Arguments

| Argument | Description | Default | Address Type |
|----------|-------------|---------|--------------|
| `--paddr` | Use physical addresses for xrefs | false | Physical addressing |

### Integration Arguments

| Argument | Description | Default | Integration Method |
|----------|-------------|---------|-------------------|
| `--as-comment` | Return code as radare2 comment | false | CCu command |
| `--as-opcode` | Return code as radare2 opcode | false | aho command |
| `--issue` | Generate JSON for test suite | false | JSON output |

Sources: [README.md:55-71]()

## Command Processing Flow

This diagram shows how commands flow through the r2dec system and map to specific code entities:

```mermaid
flowchart TD
    subgraph "radare2 Command Interface"
        A["User Input: pdd, pdda, etc."] --> B["Command Parser"]
        B --> C["RCorePlugin.call"]
    end
    
    subgraph "C Plugin Layer"
        C --> D["r2dec_plugin_call()"]
        D --> E["ExecContext Creation"]
        E --> F["JavaScript Runtime Setup"]
    end
    
    subgraph "JavaScript Execution"
        F --> G["r2dec-plugin.js Main"]
        G --> H["Command Argument Parsing"]
        H --> I["Environment Variable Reading"]
        I --> J["r2util.evars Access"]
    end
    
    subgraph "Core Decompilation"
        J --> K["libdec/core.js"]
        K --> L["Session Creation"]
        L --> M["Architecture Selection"]
        M --> N["Decompilation Pipeline"]
    end
    
    subgraph "Output Generation"
        N --> O["Printer Module"]
        O --> P{"Output Format Selection"}
        P --> Q["Standard Text"]
        P --> R["HTML Format"] 
        P --> S["radare2 Comments"]
        P --> T["JSON Issue Data"]
    end
    
    style D fill:#f9f9f9
    style G fill:#f9f9f9
    style K fill:#f9f9f9
    style O fill:#f9f9f9
```

Sources: [README.md:38-71]()

## Environment Integration

r2dec commands respect the `R2DEC_HOME` environment variable for locating the plugin installation directory. This variable defaults to the root directory of the r2dec repository when not explicitly set.

The plugin integrates with radare2's command system through the standard plugin architecture, registering all `pdd` commands during plugin initialization.

Sources: [README.md:52-54]()

## Command Usage Patterns

### Basic Decompilation Workflow
```bash
# Analyze function first
af
# Basic decompilation
pdd
```

### Advanced Analysis Workflow
```bash
# Function analysis
af
# Decompile with assembly for comparison
pdda
# Generate issue data for reporting
pddi
```

### Integration with radare2 Comments
```bash
# Add decompiled code as persistent comments
pdd*
# View comments
CC
```

Sources: [README.md:32-36](), [README.md:92-95]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [js/libdec/core.js](js/libdec/core.js)
- [js/libdec/core/functions.js](js/libdec/core/functions.js)
- [js/libdec/r2util.js](js/libdec/r2util.js)

</details>



This page provides a complete reference for all configuration options available in r2dec. It covers environment variables, command line arguments, and radare2 settings that control r2dec's behavior and output formatting.

For basic configuration instructions, see [Configuration](#2.4). For command usage examples, see [Command Reference](#5.1).

## Configuration Overview

r2dec supports configuration through three primary mechanisms: radare2 environment variables (eval vars), command line arguments, and radare2 built-in settings. These configurations control decompilation behavior, output formatting, and debugging options.

**Configuration Flow Diagram**

```mermaid
flowchart TD
    A["User Input"] --> B["Command Line Args"]
    A --> C[".radare2rc File"]
    A --> D["Direct r2 Commands"]
    
    B --> E["r2util.evars()"]
    C --> F["radare2 eval vars"]
    D --> F
    
    F --> E
    E --> G["Configuration Object"]
    
    subgraph "Config Categories"
        G --> H["honor settings"]
        G --> I["sanitize settings"] 
        G --> J["extra settings"]
    end
    
    H --> K["Decompilation Engine"]
    I --> K
    J --> K
    
    K --> L["Output Generation"]
```

Sources: [js/libdec/r2util.js:187-271](), [README.md:73-88]()

## Environment Variables (r2dec.*)

These variables can be set in your `.radare2rc` file or via `e` commands in radare2. They control core decompilation behavior and are processed by the `r2util.evars()` function.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2dec.asm` | boolean | false | Shows pseudo code next to assembly when enabled |
| `r2dec.blocks` | boolean | false | Shows only scope blocks instead of full decompilation |
| `r2dec.casts` | boolean | true | Shows all casts in the pseudo code |
| `r2dec.debug` | boolean | false | Disables exception catching for debugging |
| `r2dec.paddr` | boolean | false | Uses physical addresses instead of virtual addresses for xrefs |
| `r2dec.slow` | boolean | false | Loads all data upfront to avoid multiple requests to r2 |
| `r2dec.theme` | string | - | Defines the color theme for syntax highlighting |
| `r2dec.xrefs` | boolean | false | Shows instruction xrefs in the pseudo code |
| `r2dec.highlight` | boolean | false | Highlights the current address in output |

**Environment Variable Processing**

```mermaid
graph LR
    A["r2dec.* vars"] --> B["r2pipe.bool()"]
    A --> C["r2pipe.string()"]
    
    B --> D["evars.honor object"]
    C --> D
    
    D --> E["casts"]
    D --> F["assembly"] 
    D --> G["blocks"]
    D --> H["xrefs"]
    D --> I["paddr"]
    D --> J["color"]
    
    K["Command Args"] --> L["has_option()"]
    L --> D
    
    style D fill:#f9f9f9
```

Sources: [js/libdec/r2util.js:193-200](), [README.md:78-85]()

## Command Line Arguments

Command line arguments are passed to the `pdd` command and processed by the argument parsing system. They can override environment variable settings.

### Output Control Arguments

| Argument | Description | Corresponding evar |
|----------|-------------|-------------------|
| `--assembly` | Shows pseudo next to assembly | `r2dec.asm` |
| `--blocks` | Shows only scope blocks | `r2dec.blocks` |
| `--casts` | Shows all casts in pseudo code | `r2dec.casts` |
| `--colors` | Enables syntax colors | `scr.color` |
| `--offsets` | Shows pseudo next to assembly offset | - |
| `--xrefs` | Shows instruction xrefs | `r2dec.xrefs` |

### Format Arguments

| Argument | Description | Mutually Exclusive With |
|----------|-------------|------------------------|
| `--html` | Outputs HTML data instead of text | `--as-comment`, `--as-code-line` |
| `--as-comment` | Returns code as r2 comments (CCu) | All other format options |
| `--as-code-line` | Returns code as r2 code lines (CL) | All other format options |
| `--as-json` | Returns decompiled lines as JSON | `--as-comment`, `--as-code-line` |
| `--annotation` | Returns with annotation format | All other format options |

### Processing Arguments

| Argument | Description |
|----------|-------------|
| `--all-functions` | Decompiles all functions in the binary |
| `--paddr` | Uses physical addresses for xrefs |
| `--debug` | Disables exception catching |
| `--highlight-current` | Highlights current address |

### Utility Arguments

| Argument | Description |
|----------|-------------|
| `--help` | Shows help message |
| `--architectures` | Lists supported architectures |
| `--issue` | Generates JSON for test suite |

Sources: [js/libdec/r2util.js:96-114](), [README.md:55-71]()

## radare2 Built-in Settings

These standard radare2 environment variables affect r2dec's behavior:

| Variable | Type | Description | r2dec Usage |
|----------|------|-------------|-------------|
| `scr.color` | int | Controls color output (0=off, 1=on) | Enables syntax highlighting |
| `scr.html` | boolean | Outputs HTML format | Affects output formatting |
| `asm.arch` | string | Current architecture | Determines instruction parser |
| `asm.bits` | int | Architecture word size | Affects data type sizing |
| `asm.ucase` | boolean | Uppercase assembly | Sanitized during processing |
| `asm.pseudo` | boolean | Pseudo instruction syntax | Sanitized during processing |
| `asm.capitalize` | boolean | Capitalize mnemonics | Sanitized during processing |
| `asm.syntax` | string | Assembly syntax (intel/att) | Set to intel for x86 |

Sources: [js/libdec/r2util.js:202-207](), [js/libdec/r2util.js:296-302]()

## Configuration Processing Pipeline

The configuration system processes settings through multiple stages with specific precedence rules:

**Configuration Object Structure**

```mermaid
graph TB
    A["evars Object"] --> B["honor"]
    A --> C["sanitize"] 
    A --> D["extra"]
    
    B --> E["casts"]
    B --> F["assembly"]
    B --> G["blocks"]
    B --> H["xrefs"]
    B --> I["paddr"]
    B --> J["offsets"]
    B --> K["color"]
    
    C --> L["ucase"]
    C --> M["pseudo"]
    C --> N["capitalize"]
    C --> O["html"]
    C --> P["syntax"]
    
    D --> Q["allfunctions"]
    D --> R["ascodeline"]
    D --> S["ascomment"]
    D --> T["debug"]
    D --> U["highlights"]
    D --> V["json"]
    D --> W["annotation"]
    
    style A fill:#f9f9f9
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#e1f5fe
```

Sources: [js/libdec/r2util.js:187-271]()

## Configuration Conflicts and Resolution

r2dec implements automatic conflict resolution for mutually exclusive options:

### Comment/Code Line Mode Overrides
When `--as-comment` or `--as-code-line` is enabled:
- `honor.assembly = false`
- `honor.blocks = false` 
- `honor.offsets = false`
- `extra.json = false`
- `honor.color = false`
- `extra.highlights = false`
- `extra.annotation = false`

### All Functions Mode Overrides
When `--all-functions` is enabled:
- `extra.ascomment = false`
- `extra.ascodeline = false`
- `honor.assembly = false`
- `honor.blocks = false`
- `honor.offsets = false`
- `extra.json = false`
- `extra.highlights = false`
- `extra.annotation = false`

### Annotation Mode Overrides
When `--annotation` is enabled:
- All other output modes are disabled
- Color and highlighting are disabled

Sources: [js/libdec/r2util.js:235-266]()

## Environment Variable Processing

r2dec sanitizes certain radare2 settings during processing to ensure clean decompilation output:

```mermaid
flowchart LR
    A["r2dec_sanitize()"] --> B["asm.ucase = false"]
    A --> C["asm.pseudo = false"]
    A --> D["asm.capitalize = false"] 
    A --> E["scr.html = false"]
    
    F["x86 architecture"] --> G["asm.syntax = intel"]
    
    H["Processing Complete"] --> I["Restore Original Values"]
```

The sanitization is controlled by the `r2util.sanitize()` function and automatically reverted after processing.

Sources: [js/libdec/r2util.js:291-303]()

## Configuration Examples

### Basic Decompilation with Assembly
```bash
e r2dec.asm=true
pdd
# or
pdd --assembly
```

### Debug Mode with Full Information
```bash
e r2dec.debug=true
e r2dec.xrefs=true
e r2dec.casts=true
pdd
```

### Clean Output for Scripting
```bash
pdd --as-json
```

### HTML Output with Colors
```bash
e scr.html=true
e scr.color=1
pdd --colors
```

Sources: [README.md:73-88](), [js/libdec/r2util.js:187-271]()

---

# Page: Supported Architectures

# Supported Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPERS.md](DEVELOPERS.md)
- [README.md](README.md)
- [js/libdec/arch/arm.js](js/libdec/arch/arm.js)
- [js/libdec/core/instruction.js](js/libdec/core/instruction.js)
- [js/libdec/testsuite.js](js/libdec/testsuite.js)

</details>



This page provides a comprehensive reference of all processor architectures supported by r2dec, including their stability status, feature coverage, and implementation details. For information about adding support for new architectures, see [Extending Architectures](#4.3). For architecture-specific configuration options, see [Configuration Reference](#5.2).

## Architecture Support Matrix

r2dec supports a wide range of processor architectures with varying levels of stability and feature completeness. The following table shows the current support status:

| Architecture | Bits | Status | Instruction Coverage | Function Calls | Conditional Logic | Notes |
|--------------|------|--------|---------------------|-----------------|-------------------|-------|
| ARM | 16/32/64 | Stable | High | Full | Full | Complete implementation with AArch64 support |
| x86 | 32/64 | Stable | High | Full | Full | Intel x86 and AMD64 |
| MIPS | 32/64 | Stable | High | Full | Full | Big and little endian |
| PowerPC | 32/64 | Stable | High | Full | Full | Includes VLE (Variable Length Encoding) |
| RISC-V | 32/64 | Experimental | Medium | Partial | Partial | Growing support |
| SPARC | 32/64 | Stable | Medium | Full | Full | Sun SPARC architecture |
| AVR | 8/16 | Stable | Medium | Partial | Full | Atmel AVR microcontrollers |
| Dalvik | 32 | Stable | High | Full | Full | Android Dalvik VM |
| V850 | 32 | Stable | Medium | Partial | Full | Renesas V850 |
| 6502 | 8 | Experimental | Low | Basic | Basic | MOS Technology 6502 |
| 8051 | 8 | Experimental | Low | Basic | Basic | Intel 8051 microcontroller |
| M68K | 32 | Experimental | Medium | Partial | Partial | Motorola 68000 series |
| SuperH | 32 | Experimental | Medium | Partial | Partial | Hitachi SuperH |
| WebAssembly | 32/64 | Experimental | Medium | Partial | Partial | WASM bytecode |

Sources: [README.md:97-112]()

## Architecture Implementation Overview

The architecture support system in r2dec follows a modular design where each processor architecture is implemented as a separate JavaScript module with standardized interfaces.

### Architecture Module Structure

```mermaid
graph TB
    subgraph "Architecture Selection"
        A["radare2 asm.arch"] --> B["js/libdec/archs.js"]
        B --> C["Architecture Module Factory"]
    end
    
    subgraph "Architecture Module Interface"
        C --> D["instructions{}"]
        C --> E["parse()"]
        C --> F["context()"]
        C --> G["preanalisys()"]
        C --> H["postanalisys()"]
        C --> I["localvars()"]
        C --> J["globalvars()"]
        C --> K["arguments()"]
        C --> L["returns()"]
    end
    
    subgraph "Core Processing"
        D --> M["Base.add()"]
        D --> N["Base.call()"] 
        D --> O["Base.conditional()"]
        E --> P["Instruction Parser"]
        F --> Q["Context State"]
    end
    
    subgraph "Example Implementations"
        R["js/libdec/arch/arm.js"]
        S["js/libdec/arch/x86.js"]
        T["js/libdec/arch/mips.js"]
    end
    
    B --> R
    B --> S
    B --> T
```

Sources: [DEVELOPERS.md:5-66](), [js/libdec/arch/arm.js:1-50]()

### Architecture Registration System

The architecture modules are registered through a centralized system that maps radare2 architecture names to their corresponding JavaScript implementations:

```mermaid
graph LR
    subgraph "Registration Flow"
        A["e asm.arch=arm"] --> B["js/libdec/archs.js"]
        B --> C["Architecture Lookup"]
        C --> D["js/libdec/arch/arm.js"]
    end
    
    subgraph "Module Structure"
        D --> E["export default {...}"]
        E --> F["instructions: {...}"]
        E --> G["parse: function()"]
        E --> H["context: function()"]
    end
    
    subgraph "Instruction Handlers"
        F --> I["add: function()"]
        F --> J["mov: function()"]
        F --> K["bl: function()"]
        F --> L["bne: function()"]
    end
```

Sources: [DEVELOPERS.md:49-65]()

## Instruction Processing Architecture

Each architecture module implements instruction handlers that convert assembly instructions into pseudo-C representations using the `Base` object API:

### ARM Architecture Implementation

The ARM architecture demonstrates a comprehensive implementation with support for multiple instruction sets and calling conventions:

```mermaid
graph TB
    subgraph "ARM Instruction Categories"
        A["Data Processing"]
        B["Memory Operations"] 
        C["Branch Instructions"]
        D["System Instructions"]
    end
    
    subgraph "Data Processing Examples"
        A --> E["add: Base.add()"]
        A --> F["sub: Base.subtract()"]
        A --> G["mov: Base.assign()"]
        A --> H["and: Base.and()"]
    end
    
    subgraph "Memory Operations Examples"
        B --> I["ldr: Base.read_memory()"]
        B --> J["str: Base.write_memory()"]
        B --> K["ldm: Base.composed()"]
    end
    
    subgraph "Branch Instructions Examples"
        C --> L["bl: _call()"]
        C --> M["bne: _conditional()"]
        C --> N["cbz: _conditional()"]
    end
    
    subgraph "System Instructions Examples"
        D --> O["nop: Base.nop()"]
        D --> P["msr: Base.assign()"]
    end
```

Sources: [js/libdec/arch/arm.js:780-1200]()

### Function Call Handling

Different architectures implement distinct calling conventions through specialized argument population functions:

| Architecture | Calling Convention | Implementation Function |
|--------------|-------------------|------------------------|
| ARM32 | AAPCS | `_populate_arm_call_args()` |
| ARM64 | AAPCS64 | `_populate_arm64_call_args()` |
| CDECL | Standard CDECL | `_populate_cdecl_call_args()` |

Sources: [js/libdec/arch/arm.js:307-408](), [js/libdec/arch/arm.js:596-601]()

## Stability Classifications

### Stable Architectures
- **ARM (16/32/64-bit)**: Full instruction set coverage including NEON, VFP, and AArch64 extensions
- **x86/x64**: Complete support for Intel and AMD instruction sets including SSE/AVX
- **MIPS**: Both 32-bit and 64-bit variants with big/little endian support
- **PowerPC**: 32-bit and 64-bit with VLE (Variable Length Encoding) support

### Experimental Architectures
- **RISC-V**: Basic instruction support, growing coverage for RV32I/RV64I
- **6502**: Limited instruction set, suitable for retro computing analysis
- **8051**: Basic microcontroller instruction support
- **M68K**: Partial Motorola 68000 family support
- **SuperH**: Hitachi SuperH instruction coverage
- **WebAssembly**: WASM bytecode decompilation support

Sources: [README.md:97-112]()

## Architecture Detection and Selection

The architecture selection process relies on radare2's analysis to determine the appropriate decompilation module:

```mermaid
flowchart TD
    A["Binary Analysis"] --> B["radare2 e asm.arch"]
    B --> C["Architecture String"]
    C --> D{"Architecture Lookup"}
    
    D --> E["js/libdec/archs.js"]
    E --> F["Module Import"]
    
    F --> G["ARM Module"]
    F --> H["x86 Module"] 
    F --> I["MIPS Module"]
    F --> J["Other Modules"]
    
    G --> K["Instruction Processing"]
    H --> K
    I --> K 
    J --> K
    
    K --> L["Pseudo-C Generation"]
```

Sources: [js/libdec/testsuite.js:36-62](), [DEVELOPERS.md:51]()

## Adding New Architecture Support

To extend r2dec with a new architecture, developers must implement the standardized architecture interface and register the module. The minimum required implementation includes:

- `instructions{}`: Map of instruction mnemonics to handler functions
- `parse()`: Assembly instruction parser returning `{mnem, opd}` structure  
- `context()`: Context object factory for instruction state
- Analysis hooks: `preanalisys()`, `postanalisys()`
- Variable extractors: `localvars()`, `globalvars()`, `arguments()`, `returns()`

Each instruction handler receives `(instr, context, instructions)` parameters and returns `Base.*` API calls to generate pseudo-C output.

Sources: [DEVELOPERS.md:7-92]()