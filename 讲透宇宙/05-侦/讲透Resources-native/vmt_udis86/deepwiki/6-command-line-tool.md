<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 6 Command Line Tool · fetched 2026-11-16 -->

# Command Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libudis86/syn.c](libudis86/syn.c)
- [libudis86/syn.h](libudis86/syn.h)
- [udcli/Makefile.am](udcli/Makefile.am)
- [udcli/udcli.c](udcli/udcli.c)

</details>



The udcli utility is a command-line front-end to the udis86 disassembler library. It provides a simple interface for disassembling x86 machine code from binary files or hexadecimal input, with configurable output formatting and disassembly modes. This document covers the command-line interface, input methods, output formatting options, and internal architecture of the udcli tool.

For information about the core disassembly library that udcli uses, see [Core Library](#4). For details about the build system that creates the udcli executable, see [Build System](#7).

## Overview

The udcli tool serves as a practical interface to the udis86 library, allowing users to disassemble x86 machine code without writing custom C programs. It supports all major x86 architectures (16-bit, 32-bit, and 64-bit) and can output assembly in both Intel and AT&T syntax formats.

### Core Architecture

```mermaid
graph TB
    subgraph "udcli Command Line Tool"
        MAIN["main()"]
        ARGS["Argument Parser"]
        HOOKS["Input Hook Functions"]
        OUTPUT["Output Formatter"]
    end
    
    subgraph "Input Sources"
        STDIN["stdin (binary)"]
        FILE["Binary Files"]
        HEX["Hex Input Mode"]
    end
    
    subgraph "udis86 Core Library"
        UD_INIT["ud_init()"]
        UD_SET["Configuration Functions"]
        UD_DISASM["ud_disassemble()"]
        UD_INSN["Instruction Access"]
    end
    
    subgraph "Output"
        FORMATTED["Formatted Assembly"]
        OFFSETS["Address Offsets"]
        HEXDUMP["Hex Dump"]
    end
    
    STDIN --> HOOKS
    FILE --> HOOKS
    HEX --> HOOKS
    
    MAIN --> ARGS
    ARGS --> UD_INIT
    ARGS --> UD_SET
    HOOKS --> UD_DISASM
    
    UD_DISASM --> UD_INSN
    UD_INSN --> OUTPUT
    OUTPUT --> FORMATTED
    OUTPUT --> OFFSETS
    OUTPUT --> HEXDUMP
```

Sources: [udcli/udcli.c:95-235](), [udcli/Makefile.am:1-5]()

## Command Line Options

The udcli tool accepts a comprehensive set of command-line options for controlling disassembly behavior and output formatting.

### Architecture and Syntax Options

| Option | Description | Default |
|--------|-------------|---------|
| `-16` | Set 16-bit disassembly mode | 32-bit |
| `-32` | Set 32-bit disassembly mode | ✓ |
| `-64` | Set 64-bit disassembly mode | 32-bit |
| `-intel` | Use Intel syntax output | ✓ |
| `-att` | Use AT&T syntax output | Intel |
| `-v <vendor>` | Set vendor (intel/amd) | AMD |

### Input Control Options

| Option | Description | Default |
|--------|-------------|---------|
| `-x` | Hex input mode (space-separated) | Binary |
| `-s <n>` | Skip n bytes before disassembly | 0 |
| `-c <n>` | Disassemble only n bytes | All |
| `-o <pc>` | Set program counter value | 0 |

### Output Formatting Options

| Option | Description | Default |
|--------|-------------|---------|
| `-noff` | Hide instruction offsets | Show |
| `-nohex` | Hide hexadecimal code | Show |
| `-h` | Display help message | - |
| `--version` | Show version information | - |

Sources: [udcli/udcli.c:59-81](), [udcli/udcli.c:118-201]()

## Input Methods

The udcli tool supports two distinct input methods, implemented through input hook functions that interface with the udis86 library's input system.

### Input Processing Flow

```mermaid
graph TB
    subgraph "Input Method Selection"
        X_FLAG["-x flag"]
        DEFAULT["Default (Binary)"]
    end
    
    subgraph "Input Hook Functions"
        HOOK_X["input_hook_x()"]
        HOOK_FILE["input_hook_file()"]
    end
    
    subgraph "Input Sources"
        STDIN_BIN["stdin (binary)"]
        FILE_BIN["Binary File"]
        HEX_INPUT["Hex String Input"]
    end
    
    subgraph "Processing"
        FSCANF["fscanf() with %x"]
        FGETC["fgetc()"]
        VALIDATION["Input Validation"]
    end
    
    subgraph "udis86 Library"
        UD_SET_HOOK["ud_set_input_hook()"]
        UD_DISASM["ud_disassemble()"]
    end
    
    X_FLAG --> HOOK_X
    DEFAULT --> HOOK_FILE
    
    HOOK_X --> UD_SET_HOOK
    HOOK_FILE --> UD_SET_HOOK
    
    HEX_INPUT --> FSCANF
    STDIN_BIN --> FGETC
    FILE_BIN --> FGETC
    
    FSCANF --> VALIDATION
    FGETC --> VALIDATION
    VALIDATION --> UD_DISASM
```

### Binary Input Mode

The default input mode reads raw binary data from files or standard input. The `input_hook_file()` function uses `fgetc()` to read bytes sequentially, with support for byte counting and skipping.

Key features:
- Reads binary files directly
- Supports stdin input with binary mode setup
- Handles byte counting with `-c` option
- Implements byte skipping with `-s` option

### Hexadecimal Input Mode

Activated with the `-x` option, this mode parses whitespace-separated hexadecimal values. The `input_hook_x()` function uses `fscanf()` with the `%x` format specifier to read hex values.

Input format example: `0f 01 ae 00 48 89 c7`

Key features:
- Validates input as valid hexadecimal
- Warns about values larger than 8 bits
- Handles EOF and parsing errors gracefully
- Supports the same counting and skipping options

Sources: [udcli/udcli.c:237-273](), [udcli/udcli.c:203-210]()

## Output Formatting

The udcli tool provides flexible output formatting with configurable display of instruction offsets, hexadecimal encoding, and assembly syntax.

### Output Components

```mermaid
graph LR
    subgraph "Output Generation Flow"
        DISASM["ud_disassemble()"]
        OFF_CHECK["o_do_off check"]
        HEX_CHECK["o_do_hex check"]
        FORMAT["Format Assembly"]
    end
    
    subgraph "Library Functions"
        UD_INSN_OFF["ud_insn_off()"]
        UD_INSN_HEX["ud_insn_hex()"]
        UD_INSN_ASM["ud_insn_asm()"]
    end
    
    subgraph "Output Components"
        OFFSET["16-digit Offset"]
        HEX1["First 16 Hex Chars"]
        HEX2["Remaining Hex Chars"]
        ASSEMBLY["Assembly Text"]
    end
    
    DISASM --> OFF_CHECK
    DISASM --> HEX_CHECK
    
    OFF_CHECK --> UD_INSN_OFF
    HEX_CHECK --> UD_INSN_HEX
    FORMAT --> UD_INSN_ASM
    
    UD_INSN_OFF --> OFFSET
    UD_INSN_HEX --> HEX1
    UD_INSN_HEX --> HEX2
    UD_INSN_ASM --> ASSEMBLY
```

### Default Output Format

```
0000000000401000 48894c2418       mov qword [rsp+0x18], rcx
0000000000401005 4889542420       mov qword [rsp+0x20], rdx
000000000040100a 4c89442428       mov qword [rsp+0x28], r8
```

### Output Customization

The output format can be customized using command-line flags:

- **Offset Display**: The 16-digit hexadecimal offset can be hidden with `-noff`
- **Hex Encoding**: The instruction bytes can be hidden with `-nohex`
- **Long Instructions**: Instructions longer than 16 hex characters wrap to a new line

### Format String Implementation

The output formatting uses fixed-width printf format strings for consistent alignment:
- Offset: `%016llx` (16-digit zero-padded hex)
- Hex bytes: `%-16.16s` (left-aligned, 16 characters)
- Assembly: `%-24s` (left-aligned, 24 characters)

Sources: [udcli/udcli.c:212-231](), [udcli/udcli.c:87-89]()

## Integration with Core Library

The udcli tool demonstrates typical usage patterns of the udis86 library, serving as both a practical tool and an example implementation.

### Library Integration Pattern

```mermaid
graph TB
    subgraph "Initialization Phase"
        UD_INIT["ud_init(&ud_obj)"]
        UD_SET_MODE["ud_set_mode(&ud_obj, mode)"]
        UD_SET_SYNTAX["ud_set_syntax(&ud_obj, syntax)"]
        UD_SET_VENDOR["ud_set_vendor(&ud_obj, vendor)"]
        UD_SET_PC["ud_set_pc(&ud_obj, pc)"]
        UD_SET_HOOK["ud_set_input_hook(&ud_obj, hook)"]
    end
    
    subgraph "Processing Phase"
        UD_INPUT_SKIP["ud_input_skip(&ud_obj, skip)"]
        UD_DISASSEMBLE["ud_disassemble(&ud_obj)"]
        LOOP["Disassembly Loop"]
    end
    
    subgraph "Output Phase"
        UD_INSN_OFF["ud_insn_off(&ud_obj)"]
        UD_INSN_HEX["ud_insn_hex(&ud_obj)"]
        UD_INSN_ASM["ud_insn_asm(&ud_obj)"]
        PRINTF["printf() Output"]
    end
    
    UD_INIT --> UD_SET_MODE
    UD_SET_MODE --> UD_SET_SYNTAX
    UD_SET_SYNTAX --> UD_SET_VENDOR
    UD_SET_VENDOR --> UD_SET_PC
    UD_SET_PC --> UD_SET_HOOK
    
    UD_SET_HOOK --> UD_INPUT_SKIP
    UD_INPUT_SKIP --> LOOP
    LOOP --> UD_DISASSEMBLE
    UD_DISASSEMBLE --> UD_INSN_OFF
    UD_INSN_OFF --> UD_INSN_HEX
    UD_INSN_HEX --> UD_INSN_ASM
    UD_INSN_ASM --> PRINTF
    PRINTF --> LOOP
```

### Key Library Usage Patterns

1. **Context Initialization**: Creates and configures a `ud_t` structure
2. **Input Configuration**: Sets up input hooks for different data sources
3. **Mode Configuration**: Configures architecture, syntax, and vendor settings
4. **Disassembly Loop**: Repeatedly calls `ud_disassemble()` until completion
5. **Result Extraction**: Uses accessor functions to retrieve instruction details

### Error Handling

The udcli tool implements basic error handling for:
- File opening failures
- Invalid command-line arguments
- Input parsing errors in hex mode
- Memory allocation issues (handled by library)

Sources: [udcli/udcli.c:95-114](), [udcli/udcli.c:212-231]()

## Build System Integration

The udcli tool is built as part of the udis86 project using the autotools build system.

### Build Configuration

```mermaid
graph TB
    subgraph "Build System"
        MAKEFILE_AM["udcli/Makefile.am"]
        CONFIGURE["configure.ac"]
        LIBUDIS86["libudis86.la"]
    end
    
    subgraph "Source Files"
        UDCLI_C["udcli.c"]
        HEADERS["udis86.h, config.h"]
    end
    
    subgraph "Build Process"
        COMPILE["Compilation"]
        LINK["Linking"]
        EXECUTABLE["udcli binary"]
    end
    
    MAKEFILE_AM --> COMPILE
    UDCLI_C --> COMPILE
    HEADERS --> COMPILE
    CONFIGURE --> COMPILE
    
    COMPILE --> LINK
    LIBUDIS86 --> LINK
    LINK --> EXECUTABLE
```

### Build Dependencies

The udcli tool has the following build dependencies:
- **libudis86**: The core disassembler library
- **Standard C Library**: For I/O and string operations
- **Platform Headers**: For binary mode I/O on Windows/DOS

### Cross-Platform Considerations

The udcli source includes platform-specific code for:
- **Windows/MSVC**: Uses relative includes and defines version string
- **DJGPP**: Handles binary mode and TTY detection
- **64-bit platforms**: Defines appropriate format specifiers

Sources: [udcli/Makefile.am:1-6](), [udcli/udcli.c:30-56](), [udcli/udcli.c:106-111]()

---

