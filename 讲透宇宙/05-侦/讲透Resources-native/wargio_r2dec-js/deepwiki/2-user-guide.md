<!-- source: DeepWiki mcp.deepwiki.com · repo wargio/r2dec-js · page 2 User Guide · fetched 2026-11-16 -->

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

