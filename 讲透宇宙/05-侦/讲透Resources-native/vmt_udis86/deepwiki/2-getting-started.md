<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [docs/manual/conf.py](docs/manual/conf.py)
- [docs/manual/getstarted.rst](docs/manual/getstarted.rst)
- [docs/manual/index.rst](docs/manual/index.rst)
- [docs/manual/libudis86.rst](docs/manual/libudis86.rst)
- [tests/Makefile.am](tests/Makefile.am)
- [tests/libcheck.c](tests/libcheck.c)

</details>



This document provides a comprehensive guide to building, installing, and using udis86. It covers the essential steps to get the disassembler library running and demonstrates basic usage patterns through the core API.

For detailed API reference documentation, see [Public API Reference](#4.4). For information about the internal architecture and instruction definition system, see [Architecture Overview](#3).

## System Overview

udis86 is a complete x86/x86-64 disassembler system consisting of three main components: the core library (`libudis86`), a command-line utility (`udcli`), and a comprehensive build/test infrastructure.

### Core Components Architecture

```mermaid
graph TB
    subgraph "User Applications"
        APP["Your Application"]
        UDCLI["udcli Command Line Tool"]
    end
    
    subgraph "udis86 Library"
        LIBUDIS86["libudis86.so/a<br/>Core Disassembler Library"]
        UD_INIT["ud_init()"]
        UD_DISASM["ud_disassemble()"]
        UD_SET["ud_set_* functions"]
    end
    
    subgraph "Generated Components"
        ITAB_H["itab.h<br/>Instruction Table Definitions"]
        ITAB_C["itab.c<br/>Opcode Lookup Tables"]
    end
    
    subgraph "Source Definitions"
        OPTABLE["docs/x86/optable.xml<br/>X86 Instruction Definitions"]
        SCRIPTS["scripts/ud_itab.py<br/>Code Generation"]
    end
    
    APP --> LIBUDIS86
    UDCLI --> LIBUDIS86
    LIBUDIS86 --> UD_INIT
    LIBUDIS86 --> UD_DISASM
    LIBUDIS86 --> UD_SET
    LIBUDIS86 --> ITAB_C
    ITAB_C --> ITAB_H
    OPTABLE --> SCRIPTS
    SCRIPTS --> ITAB_C
    SCRIPTS --> ITAB_H
```

Sources: [configure.ac:1-84](), [docs/manual/getstarted.rst:1-58](), [tests/libcheck.c:26-28]()

## Prerequisites and Dependencies

### Required Build Tools

| Tool | Version | Purpose |
|------|---------|---------|
| Python | Any | Code generation from XML definitions |
| C Compiler | GCC/Clang | Library compilation |
| Autotools | Standard | Build system |

### Optional Dependencies

| Tool | Version | Purpose |
|------|---------|---------|
| YASM | ≥ 1.2.0 | Assembly test validation |
| Sphinx | ≥ 1.1.3 | Documentation generation |

The build system automatically detects these dependencies and adjusts functionality accordingly.

Sources: [configure.ac:53-67]()

## Building from Source

### Standard Build Process

The build follows standard autotools conventions:

```bash
$ ./configure
$ make
$ make install
```

### Build System Flow

```mermaid
flowchart LR
    subgraph "Configuration Phase"
        CONFIGURE["./configure"]
        DEPS["Dependency Detection<br/>Python, YASM, Sphinx"]
        CONFIG["Generate Makefiles"]
    end
    
    subgraph "Code Generation Phase"
        XML["optable.xml"]
        PYTHON["Python Scripts<br/>ud_itab.py"]
        GEN_C["Generated C Files<br/>itab.c, itab.h"]
    end
    
    subgraph "Compilation Phase"
        COMPILE["Compile Library<br/>libudis86"]
        BUILD_CLI["Build udcli Tool"]
        TESTS["Build Test Suite"]
    end
    
    CONFIGURE --> DEPS
    DEPS --> CONFIG
    CONFIG --> XML
    XML --> PYTHON
    PYTHON --> GEN_C
    GEN_C --> COMPILE
    COMPILE --> BUILD_CLI
    COMPILE --> TESTS
```

The build system first runs Python scripts to generate instruction lookup tables from XML definitions, then compiles the library and tools.

Sources: [configure.ac:71-83](), [tests/Makefile.am:52-56]()

### Build Targets

| Target | Description |
|--------|-------------|
| `make` | Build library and tools |
| `make install` | Install to system locations |
| `make check` | Run test suite |
| `make tests` | Run comprehensive tests |

Sources: [tests/Makefile.am:32-35]()

## Basic Usage Examples

### Simple Disassembly Program

The following example demonstrates basic library usage:

```c
#include <stdio.h>
#include <udis86.h>

int main() {
    ud_t ud_obj;
    
    ud_init(&ud_obj);
    ud_set_input_file(&ud_obj, stdin);
    ud_set_mode(&ud_obj, 64);
    ud_set_syntax(&ud_obj, UD_SYN_INTEL);
    
    while (ud_disassemble(&ud_obj)) {
        printf("\t%s\n", ud_insn_asm(&ud_obj));
    }
    
    return 0;
}
```

To compile: `gcc -ludis86 example.c -o example`

Sources: [docs/manual/getstarted.rst:29-48]()

### Buffer-Based Disassembly

For disassembling from memory buffers:

```c
ud_t ud_obj;
uint8_t code[] = { 0x89, 0xc8 };  // mov eax, ecx

ud_init(&ud_obj);
ud_set_input_buffer(&ud_obj, code, sizeof(code));
ud_set_mode(&ud_obj, 32);
ud_set_syntax(&ud_obj, UD_SYN_INTEL);

if (ud_disassemble(&ud_obj)) {
    printf("Instruction: %s\n", ud_insn_asm(&ud_obj));
    printf("Length: %u bytes\n", ud_insn_len(&ud_obj));
}
```

Sources: [tests/libcheck.c:96-106](), [docs/manual/libudis86.rst:81-83]()

## Core API Concepts

### The ud_t Object

All disassembly operations center around the `ud_t` structure, which maintains disassembler state:

```mermaid
graph TB
    subgraph "ud_t Object State"
        INIT["ud_init(&ud_obj)<br/>Initialize disassembler"]
        INPUT["Input Configuration<br/>ud_set_input_*()"]
        MODE["Machine State<br/>ud_set_mode()<br/>ud_set_pc()"]
        SYNTAX["Output Format<br/>ud_set_syntax()"]
    end
    
    subgraph "Disassembly Process"
        DISASM["ud_disassemble()<br/>Decode next instruction"]
        RESULT["Instruction Information<br/>ud_insn_*() functions"]
    end
    
    INIT --> INPUT
    INPUT --> MODE
    MODE --> SYNTAX
    SYNTAX --> DISASM
    DISASM --> RESULT
    RESULT --> DISASM
```

Sources: [docs/manual/libudis86.rst:15-40](), [tests/libcheck.c:216-218]()

### Input Sources

udis86 supports three input methods:

| Method | Function | Use Case |
|--------|----------|----------|
| Buffer | `ud_set_input_buffer()` | Fixed-size memory regions |
| File | `ud_set_input_file()` | Stream processing |
| Callback | `ud_set_input_hook()` | Custom input logic |

Sources: [docs/manual/libudis86.rst:77-98]()

### Machine State Configuration

| Parameter | Function | Values |
|-----------|----------|---------|
| Architecture | `ud_set_mode()` | 16, 32, 64 bits |
| Program Counter | `ud_set_pc()` | Any 64-bit address |
| Vendor | `ud_set_vendor()` | Intel, AMD, Any |

Sources: [docs/manual/libudis86.rst:52-72]()

## API Usage Pattern

### Standard Processing Loop

```mermaid
flowchart TD
    START["Start"]
    INIT["ud_init(&ud_obj)"]
    CONFIG["Configure Input/Mode/Syntax"]
    LOOP_START["ud_disassemble(&ud_obj)"]
    CHECK{{"Return > 0?"}}
    PROCESS["Process Instruction<br/>ud_insn_*() functions"]
    END["End of Input"]
    
    START --> INIT
    INIT --> CONFIG
    CONFIG --> LOOP_START
    LOOP_START --> CHECK
    CHECK -->|Yes| PROCESS
    PROCESS --> LOOP_START
    CHECK -->|No| END
```

This pattern appears throughout the codebase and test suite.

Sources: [tests/libcheck.c:175-187](), [docs/manual/libudis86.rst:176-182]()

## Testing and Validation

### Running Tests

```bash
$ make check          # Basic functionality tests
$ make tests          # Full test suite (requires YASM)
```

The test system validates disassembly against reference implementations:

| Test Type | Purpose |
|-----------|---------|
| `libcheck` | API functionality validation |
| `symresolve` | Symbol resolution testing |
| `difftest` | Assembly round-trip validation |

Sources: [tests/Makefile.am:32-35](), [tests/Makefile.am:40-47]()

### Test Architecture

```mermaid
graph LR
    subgraph "Test Generation"
        OPTABLE_TEST["optable.xml"]
        OPRGEN["oprgen.py<br/>Generate Test Cases"]
        ASM_FILES["*.asm Test Files"]
    end
    
    subgraph "Validation Pipeline"
        YASM["YASM Assembler<br/>Create Binaries"]
        UDCLI_TEST["udcli Disassemble"]
        DIFF["Compare Results"]
    end
    
    OPTABLE_TEST --> OPRGEN
    OPRGEN --> ASM_FILES
    ASM_FILES --> YASM
    YASM --> UDCLI_TEST
    UDCLI_TEST --> DIFF
```

Sources: [tests/Makefile.am:52-68]()

## Command Line Usage

The `udcli` tool provides immediate disassembly capabilities:

```bash
$ echo -ne '\x89\xc8' | udcli -64
mov	rax, rcx
```

For detailed command-line options and usage patterns, see [Command Line Tool](#6).

Sources: [tests/Makefile.am:22]()

## Next Steps

- **API Deep Dive**: See [Public API Reference](#4.4) for complete function documentation
- **Advanced Features**: See [Syntax Translation](#4.3) for custom output formats
- **System Architecture**: See [Architecture Overview](#3) for internal design details
- **Instruction Definitions**: See [XML Instruction Format](#5.1) for extending instruction support

---

