<!-- source: DeepWiki mcp.deepwiki.com · repo wargio/r2dec-js · page 5 Reference · fetched 2026-11-16 -->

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

