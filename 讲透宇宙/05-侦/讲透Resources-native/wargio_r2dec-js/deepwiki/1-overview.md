<!-- source: DeepWiki mcp.deepwiki.com · repo wargio/r2dec-js · page 1 Overview · fetched 2026-11-16 -->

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

