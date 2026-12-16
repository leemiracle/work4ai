# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [README](README)
- [docs/manual/conf.py](docs/manual/conf.py)
- [docs/manual/getstarted.rst](docs/manual/getstarted.rst)
- [docs/manual/index.rst](docs/manual/index.rst)
- [docs/x86/optable.xsl](docs/x86/optable.xsl)

</details>



This document provides an overview of udis86, a comprehensive disassembler library for the x86 and x86-64 instruction set architectures. It covers the library's purpose, key features, main components, and overall system architecture. For detailed API documentation, see [Public API Reference](#4.4). For build instructions and basic usage examples, see [Getting Started](#2).

## What is udis86

udis86 is a disassembler engine that decodes streams of binary machine code bytes into human-readable assembly language instructions for x86 and x86-64 architectures. The project consists of two main components:

- **libudis86**: A C library providing a clean interface for disassembling binary code and inspecting instructions programmatically
- **udcli**: A command-line utility for quick disassembly tasks

The library is designed to support software projects that require analysis and manipulation of x86 binary code, offering both programmatic access through its API and direct command-line usage.

Sources: [README:1-92](), [docs/manual/index.rst:1-28]()

## Key Features and Capabilities

udis86 provides comprehensive support for x86 instruction set architectures with the following capabilities:

### Instruction Set Support
- Complete x86 and x86-64 (AMD64) general purpose and system instructions
- Extended instruction sets: MMX, FPU (x87), AMD 3DNow
- SSE family: SSE, SSE2, SSE3, SSSE3, SSE4.1, SSE4.2, AES
- Virtualization extensions: AMD-V, INTEL-VMX, SMX

### Output Formats
- **Intel syntax**: NASM-compatible assembly output
- **AT&T syntax**: GNU assembler (gas) compatible output
- Structured instruction data for programmatic analysis

### Input Methods
- File-based input for disassembling executable files
- Memory buffer input for in-memory binary data
- Function callback hooks for custom input sources

### Design Characteristics
- Re-entrant design suitable for multi-threaded applications
- No dynamic memory allocation during disassembly
- XML-driven instruction definitions with optimized lookup tables

Sources: [README:18-35]()

## System Architecture Overview

The udis86 system follows a multi-stage architecture that transforms human-readable instruction definitions into efficient runtime disassembly:

```mermaid
graph TB
    subgraph "Definition Layer"
        XML["optable.xml<br/>Human-readable instruction definitions"]
    end
    
    subgraph "Code Generation"
        SCRIPTS["Python Scripts<br/>ud_opcode.py, ud_itab.py"]
        TABLES["Generated Tables<br/>itab.c, itab.h"]
        XML --> SCRIPTS
        SCRIPTS --> TABLES
    end
    
    subgraph "Runtime Engine"
        UDIS86["udis86.c<br/>Main API (ud_init, ud_disassemble)"]
        DECODE["decode.c<br/>Instruction decoder (ud_decode)"]
        TYPES["types.h<br/>Data structures (ud_t, ud_operand)"]
        
        TABLES --> DECODE
        DECODE --> UDIS86
        TYPES --> UDIS86
        TYPES --> DECODE
    end
    
    subgraph "Output Generation"
        SYN["syn.c<br/>Common formatting (ud_asmprintf)"]
        INTEL["syn-intel.c<br/>Intel syntax formatter"]
        ATT["syn-att.c<br/>AT&T syntax formatter"]
        
        UDIS86 --> SYN
        SYN --> INTEL
        SYN --> ATT
    end
    
    subgraph "User Interfaces"
        LIB["libudis86<br/>Shared/Static Library"]
        CLI["udcli<br/>Command Line Tool"]
        
        UDIS86 --> LIB
        SYN --> LIB
        LIB --> CLI
    end
```

**Build-Time vs Runtime Architecture**

Sources: [README:27-28](), [docs/x86/optable.xsl:1-74]()

## Core Components

### Library Architecture

The core library is structured around several key components that work together to provide disassembly functionality:

```mermaid
graph LR
    subgraph "Public Interface"
        API["extern.h, udis86.h<br/>Public API definitions"]
    end
    
    subgraph "Core Engine"
        CONTEXT["ud_t struct<br/>Disassembly context"]
        INIT["ud_init()<br/>Context initialization"]
        DISASM["ud_disassemble()<br/>Main disassembly loop"]
        INPUT["input.c<br/>Input handling (file, buffer, hook)"]
    end
    
    subgraph "Instruction Processing"
        DECODER["ud_decode()<br/>Instruction decoder"]
        LOOKUP["itab.c lookup tables<br/>Opcode resolution"]
        OPERANDS["Operand decoding<br/>Register, memory, immediate"]
    end
    
    subgraph "Output Generation"
        FORMATTER["ud_insn_asm()<br/>Assembly string generation"]
        ACCESSOR["ud_insn_* functions<br/>Instruction inspection"]
    end
    
    API --> INIT
    INIT --> CONTEXT
    CONTEXT --> DISASM
    INPUT --> DISASM
    DISASM --> DECODER
    DECODER --> LOOKUP
    DECODER --> OPERANDS
    DISASM --> FORMATTER
    DISASM --> ACCESSOR
```

**Core Library Component Flow**

Sources: [README:39-48](), [docs/manual/getstarted.rst:29-48]()

### Typical Usage Pattern

The following example demonstrates the standard workflow for using libudis86:

| Step | Function Call | Purpose |
|------|---------------|---------|
| 1 | `ud_init(&ud_obj)` | Initialize disassembly context |
| 2 | `ud_set_input_file(&ud_obj, stdin)` | Configure input source |
| 3 | `ud_set_mode(&ud_obj, 64)` | Set architecture mode (16/32/64-bit) |
| 4 | `ud_set_syntax(&ud_obj, UD_SYN_INTEL)` | Choose output syntax |
| 5 | `ud_disassemble(&ud_obj)` | Decode next instruction |
| 6 | `ud_insn_asm(&ud_obj)` | Get assembly string representation |

This pattern provides a simple yet powerful interface for integrating disassembly capabilities into applications.

Sources: [README:37-50](), [docs/manual/getstarted.rst:22-57]()

## Project Structure

udis86 organizes its functionality across several key directories and systems:

### Source Organization
- **libudis86/**: Core disassembly library implementation
- **udcli/**: Command-line utility source code
- **scripts/**: Python-based code generation tools
- **docs/**: Documentation system using Sphinx
- **tests/**: Comprehensive testing framework

### Build and Development
- **Autotools-based**: Standard `./configure && make && make install` workflow
- **Cross-platform**: Support for Unix-like systems and Windows (Visual Studio)
- **Generated code**: XML instruction definitions compiled to optimized C lookup tables

### Documentation and Testing
- **API documentation**: Complete function reference and examples
- **Assembly validation**: Comprehensive test suite with multiple architectures
- **Continuous validation**: Automated testing against reference assemblers

Sources: [README:80-86](), [docs/manual/conf.py:1-37](), [CHANGES:1-48]()

## Getting Started

To begin using udis86, users typically follow this progression:

1. **Installation**: Build and install the library using the standard autotools workflow
2. **Basic API Usage**: Initialize a `ud_t` context and configure input/output options  
3. **Integration**: Link applications with `-ludis86` and include `udis86.h`
4. **Advanced Usage**: Explore structured instruction data access and custom input methods

For complete build instructions and detailed API examples, see [Getting Started](#2). For comprehensive API documentation, see [Core Library](#4).

Sources: [docs/manual/getstarted.rst:1-58]()

---

# Page: Getting Started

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/x86/optable.xml](docs/x86/optable.xml)
- [libudis86/decode.c](libudis86/decode.c)
- [libudis86/decode.h](libudis86/decode.h)
- [libudis86/extern.h](libudis86/extern.h)
- [libudis86/udis86.c](libudis86/udis86.c)
- [scripts/ud_itab.py](scripts/ud_itab.py)
- [scripts/ud_opcode.py](scripts/ud_opcode.py)
- [tests/oprgen.py](tests/oprgen.py)

</details>



This document explains the high-level architecture of udis86, an x86 disassembler library. It covers the major system components and how they interact to transform x86 instruction definitions into efficient runtime disassembly capabilities.

For detailed information about the core library APIs, see [Public API Reference](#4.4). For specifics on the instruction definition format, see [XML Instruction Format](#5.1). For build system details, see [Build System](#7).

## System Overview

udis86 follows a code generation architecture where human-readable instruction definitions are processed at build time to create optimized lookup tables for runtime disassembly.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Build Time"
        XML["optable.xml<br/>Instruction Definitions"]
        SCRIPTS["Python Scripts<br/>ud_opcode.py<br/>ud_itab.py"]  
        GENERATED["Generated C Files<br/>itab.c<br/>itab.h"]
        
        XML --> SCRIPTS
        SCRIPTS --> GENERATED
    end
    
    subgraph "Runtime Library"
        DECODE["decode.c<br/>ud_decode()"]
        UDIS86["udis86.c<br/>ud_disassemble()"]
        TYPES["types.h<br/>ud_t struct"]
        
        GENERATED --> DECODE
        TYPES --> DECODE
        DECODE --> UDIS86
    end
    
    subgraph "Output Generation"
        SYN["syn.c<br/>ud_asmprintf()"]
        INTEL["syn-intel.c<br/>ud_translate_intel()"]
        ATT["syn-att.c<br/>ud_translate_att()"]
        
        UDIS86 --> SYN
        SYN --> INTEL
        SYN --> ATT
    end
    
    subgraph "Applications"
        LIB["libudis86.so/a"]
        CLI["udcli"]
        
        UDIS86 --> LIB
        INTEL --> CLI
        ATT --> CLI
    end
```

Sources: [docs/x86/optable.xml:1-100](), [scripts/ud_opcode.py:1-50](), [scripts/ud_itab.py:1-50](), [libudis86/decode.c:1-50](), [libudis86/udis86.c:1-50]()

## Data Flow Pipeline  

The transformation from instruction definitions to runtime disassembly follows a clear pipeline:

### Build-Time to Runtime Flow

```mermaid
flowchart LR
    subgraph "Human Input"
        XML_DEF["optable.xml<br/>&lt;instruction&gt;<br/>&lt;mnemonic&gt;add&lt;/mnemonic&gt;<br/>&lt;opc&gt;01&lt;/opc&gt;<br/>&lt;opr&gt;Ev Gv&lt;/opr&gt;"]
    end
    
    subgraph "Code Generation"
        PARSER["UdOpcodeTables.parseOptableXML()"]
        TRIE["UdOpcodeTable.mkTrie()"]  
        CODEGEN["UdItabGenerator.genItab()"]
    end
    
    subgraph "Generated Artifacts"
        ITAB_C["itab.c<br/>ud_itab[] = {<br/>  {UD_Iadd, O_Ev, O_Gv}<br/>}"]
        ITAB_H["itab.h<br/>enum ud_mnemonic_code<br/>UD_Iadd = 42"]
    end
    
    subgraph "Runtime Processing"
        INPUT["x86 bytes<br/>0x01 0xC3"]
        DECODE_FN["ud_decode()<br/>lookup opcodes<br/>resolve operands"]
        UD_T["ud_t struct<br/>mnemonic = UD_Iadd<br/>operands[0] = {EBX}<br/>operands[1] = {EAX}"]
        OUTPUT["Assembly Text<br/>'add ebx, eax'"]
    end
    
    XML_DEF --> PARSER
    PARSER --> TRIE  
    TRIE --> CODEGEN
    CODEGEN --> ITAB_C
    CODEGEN --> ITAB_H
    
    INPUT --> DECODE_FN
    ITAB_C --> DECODE_FN
    DECODE_FN --> UD_T
    UD_T --> OUTPUT
```

Sources: [docs/x86/optable.xml:104-240](), [scripts/ud_opcode.py:578-622](), [scripts/ud_itab.py:262-285](), [libudis86/decode.c:1032-1041]()

## Core Library Components

The runtime library consists of several specialized modules:

### Library Component Structure

```mermaid
graph TB
    subgraph "Public Interface"
        EXTERN_H["extern.h<br/>ud_init()<br/>ud_disassemble()<br/>ud_set_mode()"]
        UDIS86_H["udis86.h<br/>Main public header"]
    end
    
    subgraph "Core Engine"
        UDIS86_C["udis86.c<br/>ud_disassemble()<br/>ud_set_syntax()<br/>ud_set_input_buffer()"]
        
        DECODE_C["decode.c<br/>ud_decode()<br/>decode_prefixes()<br/>decode_operands()"]
        
        TYPES_H["types.h<br/>struct ud<br/>struct ud_operand<br/>enum ud_type"]
    end
    
    subgraph "Generated Tables"
        ITAB_C["itab.c (generated)<br/>ud_itab[]<br/>ud_lookup_table_list[]<br/>ud_mnemonics_str[]"]
        
        ITAB_H["itab.h (generated)<br/>enum ud_mnemonic_code<br/>enum ud_table_type"]
    end
    
    subgraph "Syntax Output"
        SYN_C["syn.c<br/>ud_asmprintf()<br/>ud_syn_print_addr()"]
        
        SYN_INTEL["syn-intel.c<br/>ud_translate_intel()"]
        
        SYN_ATT["syn-att.c<br/>ud_translate_att()"]
    end
    
    subgraph "Platform Support"
        UDINT_H["udint.h<br/>UD_ASSERT()<br/>UDERR()<br/>Platform macros"]
        
        INPUT_C["input.c<br/>File/buffer input<br/>ud_inp_*() functions"]
    end
    
    EXTERN_H --> UDIS86_C
    UDIS86_C --> DECODE_C
    UDIS86_C --> SYN_C
    DECODE_C --> TYPES_H
    DECODE_C --> ITAB_C
    ITAB_H --> ITAB_C
    SYN_C --> SYN_INTEL
    SYN_C --> SYN_ATT
    UDIS86_C --> INPUT_C
    DECODE_C --> UDINT_H
```

Sources: [libudis86/extern.h:45-108](), [libudis86/udis86.c:44-80](), [libudis86/decode.c:59-61](), [libudis86/decode.h:162-180]()

## Code Generation Process

The build system orchestrates the transformation of XML definitions into optimized C code:

### Build-Time Code Generation

```mermaid
graph TB
    subgraph "Source Materials"
        XML["optable.xml<br/>~50,000 lines<br/>1000+ instructions"]
        SCRIPTS["Python Scripts<br/>ud_opcode.py: XML parsing<br/>ud_itab.py: C generation"]
    end
    
    subgraph "Processing Classes"
        TABLES["UdOpcodeTables<br/>.parseOptableXML()<br/>.addInsnDef()<br/>.mergeSSENONE()"]
        
        GENERATOR["UdItabGenerator<br/>.genItab()<br/>.genInsnTable()<br/>.genOpcodeTables()"]
    end
    
    subgraph "Generated Output"
        ITAB_C_OUT["itab.c<br/>~500KB file<br/>ud_itab[2000+]<br/>lookup tables"]
        
        ITAB_H_OUT["itab.h<br/>enum ud_mnemonic_code<br/>UD_Iadd, UD_Imov, etc."]
    end
    
    subgraph "Build Integration"
        MAKEFILE["Makefile.am<br/>$(PYTHON) ud_itab.py<br/>$(srcdir)/optable.xml $(builddir)"]
        
        CONFIGURE["configure.ac<br/>AC_PATH_PROG(PYTHON)<br/>Build tool detection"]
    end
    
    XML --> TABLES
    SCRIPTS --> TABLES
    TABLES --> GENERATOR
    GENERATOR --> ITAB_C_OUT
    GENERATOR --> ITAB_H_OUT
    
    MAKEFILE --> SCRIPTS
    CONFIGURE --> MAKEFILE
```

Sources: [scripts/ud_opcode.py:306-330](), [scripts/ud_itab.py:200-220](), [scripts/ud_itab.py:333-363]()

## Runtime Instruction Processing

The core decoding engine processes x86 bytes through several stages:

### Decoding Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        BYTES["Raw x86 bytes<br/>0x48 0x89 0xC3"]
        INP_NEXT["inp_next()<br/>Read byte stream"]
    end
    
    subgraph "Prefix Decoding"  
        PREFIXES["decode_prefixes()<br/>REX, VEX, legacy<br/>u->pfx_rex, u->pfx_opr"]
    end
    
    subgraph "Opcode Lookup"
        OPCODE_LOOKUP["decode_opcode()<br/>Navigate ud_itab trees<br/>Resolve instruction entry"]
        
        ITAB_ENTRY["ud_itab_entry<br/>mnemonic: UD_Imov<br/>operands: {OP_G, SZ_V}"]
    end
    
    subgraph "Operand Decoding"
        DECODE_OPERANDS["decode_operands()<br/>decode_modrm_reg()<br/>decode_modrm_rm()"]
        
        UD_OPERAND["ud_operand<br/>type: UD_OP_REG<br/>base: UD_R_RBX<br/>size: 64"]
    end
    
    BYTES --> INP_NEXT
    INP_NEXT --> PREFIXES  
    PREFIXES --> OPCODE_LOOKUP
    OPCODE_LOOKUP --> ITAB_ENTRY
    ITAB_ENTRY --> DECODE_OPERANDS
    DECODE_OPERANDS --> UD_OPERAND
```

Sources: [libudis86/decode.c:228-289](), [libudis86/decode.c:896-918](), [libudis86/decode.c:524-532](), [libudis86/decode.c:541-676]()

## Integration Points

Key interfaces connect the major subsystems:

| Interface | Purpose | Key Functions |
|-----------|---------|---------------|
| **XML → Python** | Instruction definition parsing | `parseOptableXML()`, `addInsnDef()` |
| **Python → C** | Code generation | `genItab()`, `genInsnTable()` |
| **Generated → Runtime** | Table lookups | `ud_itab[]`, `ud_lookup_table_list[]` |
| **Core → Syntax** | Assembly formatting | `ud_translate_intel()`, `ud_translate_att()` |
| **Library → Applications** | Public API | `ud_disassemble()`, `ud_insn_asm()` |

The `ud_t` struct serves as the central context object, containing:
- Input state (`inp_buf`, `inp_ctr`)  
- Decode results (`mnemonic`, `operand[]`)
- Configuration (`dis_mode`, `vendor`)
- Output buffers (`asm_buf`)

Sources: [libudis86/decode.h:172-180](), [scripts/ud_opcode.py:375-414](), [scripts/ud_itab.py:262-285](), [libudis86/extern.h:45-108]()

---

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libudis86/extern.h](libudis86/extern.h)
- [libudis86/types.h](libudis86/types.h)
- [libudis86/udis86.c](libudis86/udis86.c)

</details>



The Core Library (`libudis86`) provides the main disassembly engine and public API for udis86. It contains the central data structures, instruction decoding logic, and user-facing functions that applications use to disassemble x86 machine code. The library handles input from various sources (files, buffers, hooks), decodes instructions using generated lookup tables, and coordinates with syntax translators to produce human-readable assembly output.

For information about the instruction tables that feed the decoder, see [Instruction Definition System](#5). For details about syntax formatting, see [Syntax Translation](#4.3). For the command-line interface that uses this library, see [Command Line Tool](#6).

## Core Data Structures

The library is built around several key data structures defined in [libudis86/types.h]().

### Main Disassembler Context

The `struct ud` serves as the central context object that maintains all state during disassembly:

```mermaid
graph TB
    subgraph "struct ud - Main Context"
        A["ud_t context"]
        
        B["Input System<br/>• inp_hook()<br/>• inp_buf<br/>• inp_file<br/>• inp_sess[64]"]
        
        C["Decoder State<br/>• dis_mode<br/>• pc<br/>• vendor<br/>• mnemonic"]
        
        D["Instruction Data<br/>• operand[4]<br/>• pfx_* (prefixes)<br/>• modrm<br/>• vex_*"]
        
        E["Output System<br/>• translator()<br/>• asm_buf<br/>• sym_resolver()"]
        
        F["Internal State<br/>• error<br/>• itab_entry<br/>• user_opaque_data"]
        
        A --> B
        A --> C  
        A --> D
        A --> E
        A --> F
    end
```

Sources: [libudis86/types.h:171-236]()

### Operand Structure

Instructions contain up to four operands, each represented by `struct ud_operand`:

```mermaid
graph LR
    subgraph "struct ud_operand"
        A["type<br/>(UD_OP_REG, UD_OP_MEM, etc.)"]
        B["size<br/>(8, 16, 32, 64 bits)"]
        C["Memory Addressing<br/>• base register<br/>• index register<br/>• scale factor<br/>• offset"]
        D["union ud_lval<br/>• Immediate values<br/>• Memory addresses<br/>• Pointer segments"]
        
        A --> B
        B --> C
        C --> D
    end
```

Sources: [libudis86/types.h:152-165](), [libudis86/types.h:133-146]()

### Type System

The `enum ud_type` defines all register types and operand categories used throughout the system:

| Category | Examples | Range |
|----------|----------|-------|
| 8-bit GPRs | `UD_R_AL`, `UD_R_BH`, `UD_R_R8B` | [libudis86/types.h:64-68]() |
| 16-bit GPRs | `UD_R_AX`, `UD_R_DI`, `UD_R_R15W` | [libudis86/types.h:71-74]() |
| 32-bit GPRs | `UD_R_EAX`, `UD_R_ESP`, `UD_R_R12D` | [libudis86/types.h:77-80]() |
| 64-bit GPRs | `UD_R_RAX`, `UD_R_RSI`, `UD_R_R15` | [libudis86/types.h:83-86]() |
| Segment Registers | `UD_R_CS`, `UD_R_DS`, `UD_R_GS` | [libudis86/types.h:89-90]() |
| Control Registers | `UD_R_CR0`, `UD_R_CR3`, `UD_R_CR8` | [libudis86/types.h:93-96]() |
| XMM/YMM Registers | `UD_R_XMM0`, `UD_R_YMM15` | [libudis86/types.h:113-122]() |
| Operand Types | `UD_OP_REG`, `UD_OP_MEM`, `UD_OP_IMM` | [libudis86/types.h:127-128]() |

Sources: [libudis86/types.h:59-129]()

## Main API Functions

The public interface is declared in [libudis86/extern.h]() and implemented in [libudis86/udis86.c]().

### Initialization and Configuration

```mermaid
flowchart TD
    A["ud_init(ud_t*)"] --> B["ud_set_mode(ud_t*, mode)"]
    B --> C["ud_set_input_*(ud_t*, source)"]
    C --> D["ud_set_syntax(ud_t*, translator)"]
    D --> E["ud_set_vendor(ud_t*, vendor)"]
    
    F["Optional Configuration<br/>• ud_set_pc()<br/>• ud_set_sym_resolver()<br/>• ud_set_asm_buffer()"]
    
    E --> F
    F --> G["Ready for Disassembly"]
```

Key functions:
- `ud_init()` - Initializes context with default 16-bit mode and stdin input
- `ud_set_mode()` - Sets architecture mode (16, 32, or 64-bit)
- `ud_set_input_buffer()`, `ud_set_input_file()`, `ud_set_input_hook()` - Configure input source
- `ud_set_syntax()` - Set output formatter (`UD_SYN_INTEL` or `UD_SYN_ATT`)

Sources: [libudis86/udis86.c:44-56](), [libudis86/udis86.c:86-95](), [libudis86/extern.h:47-63]()

### Disassembly Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant UD as "ud_disassemble()"
    participant Dec as "ud_decode()"
    participant Trans as "translator()"
    
    App->>UD: ud_disassemble(ud_t*)
    UD->>Dec: ud_decode()
    Dec-->>UD: instruction length
    alt length > 0
        UD->>Trans: u->translator(u)
        Trans-->>UD: formatted assembly
    end
    UD-->>App: bytes consumed
    
    App->>UD: ud_insn_asm()
    UD-->>App: assembly string
    App->>UD: ud_insn_mnemonic()  
    UD-->>App: mnemonic code
    App->>UD: ud_insn_opr(n)
    UD-->>App: operand struct
```

Sources: [libudis86/udis86.c:65-79](), [libudis86/extern.h:69-87]()

### Information Retrieval

After successful disassembly, applications can extract instruction details:

| Function | Returns | Purpose |
|----------|---------|---------|
| `ud_insn_asm()` | `const char*` | Formatted assembly string |
| `ud_insn_mnemonic()` | `ud_mnemonic_code_t` | Instruction mnemonic code |
| `ud_insn_opr(n)` | `const ud_operand_t*` | nth operand (0-3) |
| `ud_insn_len()` | `unsigned int` | Instruction length in bytes |
| `ud_insn_ptr()` | `const uint8_t*` | Pointer to raw instruction bytes |
| `ud_insn_hex()` | `const char*` | Hex representation of bytes |
| `ud_insn_off()` | `uint64_t` | Instruction offset/address |

Sources: [libudis86/udis86.c:140-154](), [libudis86/udis86.c:200-222](), [libudis86/udis86.c:320-324]()

## Input System

The library supports three input methods through a flexible input abstraction:

```mermaid
graph TB
    subgraph "Input Sources"
        A["Buffer Input<br/>ud_set_input_buffer()"]
        B["File Input<br/>ud_set_input_file()"]  
        C["Hook Input<br/>ud_set_input_hook()"]
    end
    
    subgraph "Input State"
        D["inp_buf / inp_buf_size"]
        E["inp_file"]
        F["inp_hook()"]
        G["inp_sess[64]<br/>(session buffer)"]
        H["inp_ctr<br/>(bytes consumed)"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> G
    F --> G
    G --> H
    
    subgraph "Input Operations"
        I["ud_input_skip()"]
        J["ud_input_end()"]
    end
    
    H --> I
    H --> J
```

- **Buffer Input**: Direct memory buffer with size limit
- **File Input**: Standard FILE* stream (not available in standalone mode)
- **Hook Input**: Custom callback function for specialized input sources

Sources: [libudis86/udis86.c:380-387](), [libudis86/udis86.c:396-408](), [libudis86/udis86.c:368-373](), [libudis86/types.h:176-187]()

## Integration Architecture

The Core Library serves as the central coordinator between all system components:

```mermaid
graph TB
    subgraph "Generated Tables"
        A["itab.c/itab.h<br/>Instruction lookup tables"]
    end
    
    subgraph "Core Library (libudis86)"
        B["ud_t context<br/>Main state object"]
        C["ud_decode()<br/>Instruction decoder"]
        D["ud_disassemble()<br/>Main entry point"]
        E["Input abstraction<br/>Buffer/File/Hook"]
        F["Public API<br/>extern.h functions"]
    end
    
    subgraph "Syntax System"
        G["ud_translate_intel()"]
        H["ud_translate_att()"]
    end
    
    subgraph "Applications"
        I["udcli tool"]
        J["User applications"]
    end
    
    A --> C
    C --> B
    B --> D
    E --> D
    D --> G
    D --> H
    F --> I
    F --> J
    G --> F
    H --> F
    
    style B fill:#e1f5fe
    style D fill:#e1f5fe
    style F fill:#e8f5e8
```

The library maintains clear separation between:
- **Input handling**: Abstracted through hooks and buffers
- **Decoding logic**: Uses generated instruction tables  
- **Output formatting**: Delegates to pluggable syntax translators
- **Public interface**: Stable API for external applications

Sources: [libudis86/udis86.c:27-29](), [libudis86/extern.h:33](), [libudis86/types.h:189](), [libudis86/types.h:248-249]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libudis86/types.h](libudis86/types.h)
- [libudis86/udint.h](libudis86/udint.h)

</details>



This page documents the core data structures that form the foundation of the udis86 disassembler library. These structures define the type system, operand representation, and main context object used throughout the disassembly process.

For information about how the instruction decoding process uses these structures, see [Instruction Decoding](#4.2). For details on how syntax formatters work with these structures, see [Syntax Translation](#4.3).

## Core Structure Relationships

The udis86 library is built around several key data structures that work together to represent disassembled x86 instructions:

```mermaid
graph TB
    ud_t["ud_t (struct ud)<br/>Main Context"]
    ud_operand["ud_operand<br/>Instruction Operand"]
    ud_lval["ud_lval<br/>Literal Value Union"]
    ud_type["ud_type<br/>Type Enumeration"]
    ud_mnemonic["ud_mnemonic_code<br/>Instruction Mnemonic"]

    ud_t -->|"contains 4"| ud_operand
    ud_t -->|"has current"| ud_mnemonic
    ud_operand -->|"contains"| ud_lval
    ud_operand -->|"uses types from"| ud_type
    ud_t -->|"uses types from"| ud_type

    subgraph "Input System"
        inp_hook["inp_hook()<br/>Input Function Pointer"]
        inp_buf["inp_buf<br/>Input Buffer"]
        inp_file["inp_file<br/>File Input"]
    end

    subgraph "Output System"
        translator["translator()<br/>Syntax Function Pointer"]
        asm_buf["asm_buf<br/>Assembly Output Buffer"]
        sym_resolver["sym_resolver()<br/>Symbol Resolution"]
    end

    ud_t -->|"input via"| inp_hook
    ud_t -->|"input via"| inp_buf
    ud_t -->|"input via"| inp_file
    ud_t -->|"output via"| translator
    ud_t -->|"output to"| asm_buf
    ud_t -->|"resolves via"| sym_resolver
```

*Sources: [libudis86/types.h:59-129](), [libudis86/types.h:133-165](), [libudis86/types.h:171-236]()*

## Type System

The `ud_type` enumeration defines all possible object types in udis86, serving as the foundation for the type system. The enumeration is carefully ordered and grouped by register categories:

```mermaid
graph TB
    subgraph "ud_type Enumeration Categories"
        NONE["UD_NONE<br/>No Type"]
        
        subgraph "General Purpose Registers"
            GPR8["8-bit GPRs<br/>UD_R_AL, UD_R_CL, ...<br/>UD_R_R8B, UD_R_R9B, ..."]
            GPR16["16-bit GPRs<br/>UD_R_AX, UD_R_CX, ...<br/>UD_R_R8W, UD_R_R9W, ..."]
            GPR32["32-bit GPRs<br/>UD_R_EAX, UD_R_ECX, ...<br/>UD_R_R8D, UD_R_R9D, ..."]
            GPR64["64-bit GPRs<br/>UD_R_RAX, UD_R_RCX, ...<br/>UD_R_R8, UD_R_R9, ..."]
        end
        
        subgraph "Special Registers"
            SEG["Segment Registers<br/>UD_R_ES, UD_R_CS, UD_R_SS<br/>UD_R_DS, UD_R_FS, UD_R_GS"]
            CTRL["Control Registers<br/>UD_R_CR0 through UD_R_CR15"]
            DEBUG["Debug Registers<br/>UD_R_DR0 through UD_R_DR15"]
        end
        
        subgraph "Floating Point & SIMD"
            MMX["MMX Registers<br/>UD_R_MM0 through UD_R_MM7"]
            X87["X87 Registers<br/>UD_R_ST0 through UD_R_ST7"]
            XMM["128-bit XMM<br/>UD_R_XMM0 through UD_R_XMM15"]
            YMM["256-bit YMM<br/>UD_R_YMM0 through UD_R_YMM15"]
        end
        
        subgraph "Operand Types"
            OP_TYPES["UD_OP_REG, UD_OP_MEM<br/>UD_OP_PTR, UD_OP_IMM<br/>UD_OP_JIMM, UD_OP_CONST"]
        end
        
        RIP["UD_R_RIP<br/>Instruction Pointer"]
    end
```

*Sources: [libudis86/types.h:59-129]()*

| Register Category | Range | Purpose |
|-------------------|-------|---------|
| 8-bit GPRs | `UD_R_AL` to `UD_R_R15B` | Byte-sized general purpose registers |
| 16-bit GPRs | `UD_R_AX` to `UD_R_R15W` | Word-sized general purpose registers |
| 32-bit GPRs | `UD_R_EAX` to `UD_R_R15D` | Double-word general purpose registers |
| 64-bit GPRs | `UD_R_RAX` to `UD_R_R15` | Quad-word general purpose registers |
| Segment | `UD_R_ES` to `UD_R_GS` | Segment registers for memory addressing |
| Control | `UD_R_CR0` to `UD_R_CR15` | Control registers for CPU state |
| Debug | `UD_R_DR0` to `UD_R_DR15` | Debug registers for breakpoints |
| MMX | `UD_R_MM0` to `UD_R_MM7` | 64-bit multimedia registers |
| x87 | `UD_R_ST0` to `UD_R_ST7` | Floating-point stack registers |
| XMM | `UD_R_XMM0` to `UD_R_XMM15` | 128-bit SIMD registers |
| YMM | `UD_R_YMM0` to `UD_R_YMM15` | 256-bit SIMD registers |

## Operand Representation

Instructions are represented through operand structures that can hold different types of values and addressing modes:

### Literal Value Union

The `ud_lval` union stores actual values for immediate operands and memory displacements:

```mermaid
graph TB
    ud_lval["union ud_lval"]
    
    subgraph "Integer Types"
        sbyte["int8_t sbyte<br/>Signed 8-bit"]
        ubyte["uint8_t ubyte<br/>Unsigned 8-bit"]
        sword["int16_t sword<br/>Signed 16-bit"]
        uword["uint16_t uword<br/>Unsigned 16-bit"]
        sdword["int32_t sdword<br/>Signed 32-bit"]
        udword["uint32_t udword<br/>Unsigned 32-bit"]
        sqword["int64_t sqword<br/>Signed 64-bit"]
        uqword["uint64_t uqword<br/>Unsigned 64-bit"]
    end
    
    subgraph "Pointer Type"
        ptr_struct["struct {<br/>uint16_t seg<br/>uint32_t off<br/>}"]
    end
    
    ud_lval --> sbyte
    ud_lval --> ubyte
    ud_lval --> sword
    ud_lval --> uword
    ud_lval --> sdword
    ud_lval --> udword
    ud_lval --> sqword
    ud_lval --> uqword
    ud_lval --> ptr_struct
```

*Sources: [libudis86/types.h:133-146]()*

### Operand Structure

The `ud_operand` structure represents a single operand within an instruction:

```mermaid
graph TB
    subgraph "struct ud_operand"
        type["enum ud_type type<br/>Operand type (REG/MEM/IMM/etc)"]
        size["uint16_t size<br/>Operand size in bits"]
        base["enum ud_type base<br/>Base register for memory"]
        index["enum ud_type index<br/>Index register for memory"]
        scale["uint8_t scale<br/>Scale factor (1,2,4,8)"]
        offset["uint8_t offset<br/>Displacement offset"]
        lval["union ud_lval lval<br/>Literal value or displacement"]
        legacy["uint64_t _legacy<br/>Legacy field (will be removed)"]
        oprcode["uint8_t _oprcode<br/>Internal operand code"]
    end
    
    subgraph "Memory Addressing Example"
        example["[base + index*scale + displacement]<br/>EAX = base register<br/>ECX = index register<br/>2 = scale factor<br/>0x10 = displacement"]
    end
    
    type --> example
    base --> example
    index --> example
    scale --> example
    offset --> example
```

*Sources: [libudis86/types.h:152-165]()*

## Main Context Structure

The `ud_t` structure (typedef for `struct ud`) serves as the primary context object containing all state for disassembly operations:

```mermaid
graph TB
    subgraph "struct ud - Input System"
        inp_hook["int (*inp_hook)(struct ud*)<br/>Custom input function"]
        inp_file["FILE* inp_file<br/>File input stream"]
        inp_buf["const uint8_t* inp_buf<br/>Input buffer pointer"]
        inp_buf_size["size_t inp_buf_size<br/>Buffer size"]
        inp_buf_index["size_t inp_buf_index<br/>Current buffer position"]
        inp_curr["uint8_t inp_curr<br/>Current input byte"]
        inp_ctr["size_t inp_ctr<br/>Input counter"]
        inp_sess["uint8_t inp_sess[64]<br/>Input session buffer"]
        inp_end["int inp_end<br/>End of input flag"]
        inp_peek["int inp_peek<br/>Peek mode flag"]
    end
    
    subgraph "struct ud - Output System"
        translator["void (*translator)(struct ud*)<br/>Syntax formatter function"]
        insn_offset["uint64_t insn_offset<br/>Current instruction offset"]
        insn_hexcode["char insn_hexcode[64]<br/>Hex representation"]
        asm_buf["char* asm_buf<br/>Assembly output buffer"]
        asm_buf_size["size_t asm_buf_size<br/>Output buffer size"]
        asm_buf_fill["size_t asm_buf_fill<br/>Current fill level"]
        asm_buf_int["char asm_buf_int[128]<br/>Internal buffer"]
        sym_resolver["const char* (*sym_resolver)<br/>(struct ud*, uint64_t, int64_t*)<br/>Symbol resolution function"]
    end
    
    subgraph "struct ud - Instruction State"
        dis_mode["uint8_t dis_mode<br/>Disassembly mode (16/32/64)"]
        pc["uint64_t pc<br/>Program counter"]
        vendor["uint8_t vendor<br/>CPU vendor preference"]
        mnemonic["enum ud_mnemonic_code mnemonic<br/>Current instruction mnemonic"]
        operand["struct ud_operand operand[4]<br/>Instruction operands (max 4)"]
        error["uint8_t error<br/>Error state flag"]
    end
    
    subgraph "struct ud - Prefix State"
        pfx_rex["uint8_t pfx_rex<br/>REX prefix"]
        pfx_seg["uint8_t pfx_seg<br/>Segment override"]
        pfx_opr["uint8_t pfx_opr<br/>Operand size override"]
        pfx_adr["uint8_t pfx_adr<br/>Address size override"]
        pfx_lock["uint8_t pfx_lock<br/>LOCK prefix"]
        pfx_rep["uint8_t pfx_rep<br/>REP prefix"]
        pfx_repe["uint8_t pfx_repe<br/>REPE prefix"]
        pfx_repne["uint8_t pfx_repne<br/>REPNE prefix"]
    end
```

*Sources: [libudis86/types.h:171-236]()*

### Context Structure Key Fields

| Field Category | Purpose | Key Fields |
|----------------|---------|------------|
| Input Buffering | Managing input data | `inp_hook`, `inp_buf`, `inp_file`, `inp_sess` |
| Output Generation | Assembly text output | `translator`, `asm_buf`, `sym_resolver` |
| Instruction State | Current decoded instruction | `mnemonic`, `operand[4]`, `dis_mode`, `pc` |
| Prefix Handling | x86 instruction prefixes | `pfx_rex`, `pfx_seg`, `pfx_opr`, `pfx_lock` |
| Internal State | Decoding state tracking | `modrm`, `vex_op`, `primary_opcode` |

## Type Definitions and Constants

The library provides convenient type aliases and important constants:

```mermaid
graph TB
    subgraph "Type Aliases"
        ud_type_t["typedef enum ud_type ud_type_t"]
        ud_mnemonic_code_t["typedef enum ud_mnemonic_code ud_mnemonic_code_t"]
        ud_t["typedef struct ud ud_t"]
        ud_operand_t["typedef struct ud_operand ud_operand_t"]
    end
    
    subgraph "Syntax Constants"
        SYN_INTEL["UD_SYN_INTEL<br/>ud_translate_intel"]
        SYN_ATT["UD_SYN_ATT<br/>ud_translate_att"]
    end
    
    subgraph "Configuration Constants"
        EOI["UD_EOI (-1)<br/>End of input marker"]
        CACHE_SZ["UD_INP_CACHE_SZ (32)<br/>Input cache size"]
        VENDOR_AMD["UD_VENDOR_AMD (0)"]
        VENDOR_INTEL["UD_VENDOR_INTEL (1)"]
        VENDOR_ANY["UD_VENDOR_ANY (2)"]
    end
```

*Sources: [libudis86/types.h:242-254]()*

## Platform Abstraction

The data structures include platform-specific considerations through compiler-specific macros and conditional compilation:

| Macro | Purpose | Definition |
|-------|---------|------------|
| `UD_ATTR_PACKED` | Structure packing | `__attribute__((packed))` for GCC |
| `__UD_STANDALONE__` | Kernel mode support | Excludes stdio dependencies |
| `FMT64` | 64-bit printf formatting | Platform-specific format strings |
| `UD_INLINE` | Inline function support | `__inline` for MSVC, `inline` for others |

*Sources: [libudis86/types.h:29-52](), [libudis86/udint.h:75-97]()*

The data structures are designed to be efficient and portable across different platforms while providing comprehensive representation of x86 instruction complexity.

---

# Page: Instruction Decoding

# Instruction Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libudis86/decode.c](libudis86/decode.c)
- [libudis86/decode.h](libudis86/decode.h)
- [libudis86/types.h](libudis86/types.h)

</details>



## Purpose and Scope

This document covers the core instruction decoding process in udis86, which transforms raw x86 machine code bytes into structured instruction representations. The decoding system handles the complex x86 instruction encoding including prefixes, opcodes, and operands. For information about the data structures used during decoding, see [Data Structures](#4.1). For details about the instruction definition tables that drive the decoding process, see [Instruction Definition System](#5).

## Overview

The instruction decoding system is the central component that processes raw x86 machine code and produces structured representations of instructions. It handles the complete x86 instruction format including legacy prefixes, REX prefixes, VEX prefixes, opcodes, ModR/M bytes, SIB bytes, and immediate values.

## Main Decoding Flow

### Primary Decoding Function

The `ud_decode` function orchestrates the entire decoding process:

```mermaid
flowchart TD
    A["ud_decode()"] --> B["inp_start()"]
    B --> C["clear_insn()"]
    C --> D["decode_prefixes()"]
    D --> E["decode_opcode()"]
    E --> F["Error Handling"]
    F --> G["Update Program Counter"]
    G --> H["Return Bytes Decoded"]
    
    F --> I{"Error?"}
    I -->|"Yes"| J["Set ud_itab[0]<br/>(invalid instruction)"]
    I -->|"No"| K["Valid Instruction"]
```

Sources: [libudis86/decode.c:1231-1262]()

## Input Processing System

### Input Abstraction Layer

The decoder supports multiple input sources through a unified interface:

```mermaid
flowchart TD
    A["Input Sources"] --> B["Buffer Input<br/>inp_buf"]
    A --> C["Hook Function<br/>inp_hook"]
    
    B --> D["inp_next()"]
    C --> D
    D --> E["inp_uint8()"]
    D --> F["inp_uint16()"]
    D --> G["inp_uint32()"]
    D --> H["inp_uint64()"]
    
    I["inp_peek()"] --> J["Look-ahead Reading"]
    D --> K["inp_curr()"]
```

The input functions handle little-endian byte order conversion and maintain session tracking for instruction boundaries.

Sources: [libudis86/decode.c:82-192]()

## Prefix Decoding

### Prefix Recognition and Processing

The `decode_prefixes` function handles various x86 instruction prefixes with specific precedence rules:

```mermaid
flowchart TD
    A["decode_prefixes()"] --> B["Read Next Byte"]
    B --> C{"Prefix Type?"}
    
    C -->|"0x2E,0x36,0x3E,0x26,0x64,0x65"| D["Segment Override<br/>pfx_seg"]
    C -->|"0x67"| E["Address Size<br/>pfx_adr"]
    C -->|"0x66"| F["Operand Size<br/>pfx_opr"]
    C -->|"0xF0"| G["Lock Prefix<br/>pfx_lock"]
    C -->|"0xF2,0xF3"| H["String Prefix<br/>pfx_str"]
    C -->|"0x40-0x4F"| I["REX Prefix<br/>(64-bit mode only)"]
    C -->|"Other"| J["End Prefix Scan"]
    
    D --> K{"Max Prefixes?"}
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    K -->|"< 15"| B
    K -->|"≥ 15"| L["Error: Too Many Prefixes"]
```

**REX Prefix Handling**: In 64-bit mode, REX prefixes must be the last prefix and are processed specially to extract the W, R, X, B bits.

Sources: [libudis86/decode.c:228-289](), [libudis86/decode.c:38-46]()

## Opcode Decoding and Table Lookup

### Multi-Level Table Navigation

The opcode decoding uses a sophisticated table lookup system that handles various encoding complexities:

```mermaid
flowchart TD
    A["decode_opcode()"] --> B["Current Byte from Input"]
    B --> C["ud_lookup_table_list[0]"]
    C --> D["decode_ext()"]
    
    D --> E{"Table Type?"}
    E -->|"UD_TAB__OPC_TABLE"| F["Next Opcode Byte<br/>inp_next()"]
    E -->|"UD_TAB__OPC_MOD"| G["ModR/M.mod<br/>(MODRM_MOD)"]
    E -->|"UD_TAB__OPC_REG"| H["ModR/M.reg<br/>(MODRM_REG)"]
    E -->|"UD_TAB__OPC_RM"| I["ModR/M.rm<br/>(MODRM_RM)"]
    E -->|"UD_TAB__OPC_SSE"| J["decode_ssepfx()"]
    E -->|"UD_TAB__OPC_VEX"| K["decode_vex()"]
    E -->|"UD_TAB__OPC_3DNOW"| L["decode_3dnow()"]
    E -->|"Direct Entry"| M["decode_insn()"]
    
    F --> N["Recursive decode_ext()"]
    G --> N
    H --> N
    I --> N
```

**SSE Prefix Disambiguation**: The `decode_ssepfx` function handles the complex interaction between string prefixes (F2h, F3h) and operand-size prefix (66h) for SSE instruction disambiguation.

Sources: [libudis86/decode.c:1215-1223](), [libudis86/decode.c:1145-1212](), [libudis86/decode.c:1073-1107]()

### VEX Prefix Handling

VEX prefixes provide extended encoding for AVX instructions:

```mermaid
flowchart TD
    A["decode_vex()"] --> B{"VEX Format?"}
    B -->|"0xC4"| C["3-byte VEX<br/>vex_b1, vex_b2"]
    B -->|"0xC5"| D["2-byte VEX<br/>vex_b1 only"]
    
    C --> E["Extract m-mmmm<br/>(vex_b1 & 0x1f)"]
    C --> F["Extract pp<br/>(vex_b2 & 0x3)"]
    E --> G["Table Index:<br/>(pp << 2) | m"]
    
    D --> H["Table Index:<br/>0x1 | ((vex_b1 & 0x3) << 2)"]
```

Sources: [libudis86/decode.c:1111-1137]()

## Operand Decoding System

### Operand Type Processing

The `decode_operand` function handles various operand types through a unified interface:

| Operand Code | Description | Handler Function |
|-------------|-------------|------------------|
| `OP_E` | ModR/M r/m (reg or mem) | `decode_modrm_rm()` |
| `OP_G` | ModR/M reg field | `decode_modrm_reg()` |
| `OP_I` | Immediate value | `decode_imm()` |
| `OP_M` | Memory only (mod≠3) | `decode_modrm_rm()` |
| `OP_O` | Offset only | `decode_moffset()` |
| `OP_A` | Direct address | `decode_a()` |
| `OP_R0-OP_R7` | Specific registers | `decode_reg()` |

Sources: [libudis86/decode.c:727-886](), [libudis86/decode.h:72-102]()

### ModR/M and SIB Byte Processing

Complex memory addressing modes are decoded through ModR/M and SIB byte analysis:

```mermaid
flowchart TD
    A["decode_modrm_rm()"] --> B["modrm()"]
    B --> C["Extract mod, rm"]
    C --> D{"mod == 3?"}
    
    D -->|"Yes"| E["Register Operand<br/>decode_reg()"]
    D -->|"No"| F["Memory Operand"]
    
    F --> G{"Address Mode?"}
    G -->|"16-bit"| H["16-bit Addressing<br/>Fixed base+index"]
    G -->|"32/64-bit"| I{"rm == 4?"}
    
    I -->|"Yes"| J["SIB Byte Required<br/>inp_next()"]
    I -->|"No"| K["Direct Register Base"]
    
    J --> L["SIB_S(scale)<br/>SIB_I(index)<br/>SIB_B(base)"]
    L --> M["Handle Special Cases:<br/>ESP index = none<br/>EBP/R13 base + mod"]
```

**SIB Byte Format**: Scale-Index-Base encoding where scale = 2^(SS), index register, and base register are encoded in separate 2-bit and 3-bit fields.

Sources: [libudis86/decode.c:541-676](), [libudis86/decode.c:48-57]()

### Register Classification and Resolution

The register decoding system handles multiple register classes:

```mermaid
flowchart TD
    A["decode_reg()"] --> B{"Register Class?"}
    B -->|"REGCLASS_GPR"| C["decode_gpr()<br/>General Purpose"]
    B -->|"REGCLASS_MMX"| D["MMX: UD_R_MM0 + num"]
    B -->|"REGCLASS_XMM"| E["XMM/YMM Selection"]
    B -->|"REGCLASS_CR"| F["Control: UD_R_CR0 + num"]
    B -->|"REGCLASS_DB"| G["Debug: UD_R_DR0 + num"]
    B -->|"REGCLASS_SEG"| H["Segment: UD_R_ES + num"]
    
    C --> I["Size Resolution:<br/>8→AL+rm, 16→AX+rm<br/>32→EAX+rm, 64→RAX+rm"]
    C --> J{"64-bit + REX?"}
    J -->|"Yes"| K["High byte regs:<br/>SPL,BPL,SIL,DIL"]
    
    E --> L{"VEX.L?"}
    L -->|"1"| M["YMM0-15"]
    L -->|"0"| N["XMM0-15"]
```

Sources: [libudis86/decode.c:427-463](), [libudis86/decode.c:401-425](), [libudis86/decode.c:62-69]()

## Mode Resolution and Validation

### Effective Size Calculation

The `resolve_mode` function determines effective operand and address sizes:

```mermaid
flowchart TD
    A["resolve_mode()"] --> B{"Processor Mode?"}
    
    B -->|"64-bit"| C["64-bit Mode"]
    B -->|"32-bit"| D["32-bit Mode"]
    B -->|"16-bit"| E["16-bit Mode"]
    
    C --> F["Check P_INV64<br/>(Invalid in 64-bit)"]
    F --> G["REX Processing<br/>_rex = REX & mask"]
    G --> H{"REX.W?"}
    H -->|"1"| I["opr_mode = 64"]
    H -->|"0"| J{"pfx_opr?"}
    J -->|"1"| K["opr_mode = 16"]
    J -->|"0"| L{"P_DEF64?"}
    L -->|"1"| M["opr_mode = 64"]
    L -->|"0"| N["opr_mode = 32"]
    
    D --> O["opr_mode = pfx_opr ? 16 : 32"]
    E --> P["opr_mode = pfx_opr ? 32 : 16"]
```

**Default64 Instructions**: Some instructions have a default 64-bit operand size in 64-bit mode, encoded in the instruction table prefix field.

Sources: [libudis86/decode.c:966-1028](), [libudis86/decode.c:195-220]()

### Instruction Validation and Mnemonic Resolution

Final instruction processing handles special cases and validation:

```mermaid
flowchart TD
    A["resolve_mnemonic()"] --> B{"Special Cases?"}
    
    B -->|"UD_I3dnow"| C["3DNow Instructions<br/>Read final imm8<br/>ud_itab[table[imm8]]"]
    B -->|"UD_Iswapgs"| D{"64-bit mode?"}
    D -->|"No"| E["Error: Invalid"]
    B -->|"UD_Ixchg"| F{"AX,AX or EAX,EAX?"}
    F -->|"Yes"| G["Convert to UD_Inop"]
    B -->|"UD_Inop + REP"| H["Convert to UD_Ipause"]
    B -->|"Normal"| I["Use Table Mnemonic"]
```

Sources: [libudis86/decode.c:344-372]()

## Error Handling and Recovery

### Comprehensive Error Detection

The decoding system includes multiple error detection mechanisms:

- **Input Validation**: End-of-input detection via `inp_end` flag
- **Length Limits**: `MAX_INSN_LENGTH` (15 bytes) enforcement  
- **Invalid Instructions**: Entry 0 in `ud_itab` represents invalid opcodes
- **Mode Validation**: Architecture-specific instruction validity checks

**Error Recovery**: When decoding fails, the system clears the instruction structure and marks it as invalid while still returning the number of bytes consumed.

Sources: [libudis86/decode.c:1240-1246](), [libudis86/decode.h:33](), [libudis86/decode.c:924-947]()

---

# Page: Syntax Translation

# Syntax Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libudis86/syn-att.c](libudis86/syn-att.c)
- [libudis86/syn-intel.c](libudis86/syn-intel.c)
- [libudis86/syn.c](libudis86/syn.c)
- [libudis86/syn.h](libudis86/syn.h)
- [udcli/udcli.c](udcli/udcli.c)

</details>



The Syntax Translation system converts decoded x86 instruction data into human-readable assembly text. It supports two major assembly syntaxes: Intel/NASM syntax and AT&T/GAS syntax. The system takes a populated `ud_t` structure containing decoded instruction information and generates formatted assembly strings in the user's chosen syntax.

For information about the instruction decoding process that precedes syntax translation, see [Instruction Decoding](#4.2). For details about the public API functions that control syntax selection, see [Public API Reference](#4.4).

## Architecture Overview

The syntax translation system consists of a common formatting infrastructure shared between two syntax-specific translators:

```mermaid
flowchart TB
    subgraph "Input"
        UD_T["ud_t struct<br/>Decoded instruction + operands"]
    end
    
    subgraph "Common Infrastructure"
        SYN_C["syn.c<br/>ud_asmprintf()<br/>ud_syn_print_addr()<br/>ud_syn_print_imm()<br/>ud_syn_print_mem_disp()"]
        REG_TAB["ud_reg_tab[]<br/>Register name strings"]
    end
    
    subgraph "Syntax Translators"
        INTEL_T["syn-intel.c<br/>ud_translate_intel()<br/>gen_operand()<br/>opr_cast()"]
        ATT_T["syn-att.c<br/>ud_translate_att()<br/>gen_operand()<br/>opr_cast()"]
    end
    
    subgraph "Output"
        ASM_BUF["Assembly string buffer<br/>Human-readable text"]
    end
    
    UD_T --> SYN_C
    UD_T --> INTEL_T
    UD_T --> ATT_T
    SYN_C --> INTEL_T
    SYN_C --> ATT_T
    REG_TAB --> INTEL_T
    REG_TAB --> ATT_T
    INTEL_T --> ASM_BUF
    ATT_T --> ASM_BUF
```

Sources: [libudis86/syn.c:1-213](), [libudis86/syn-intel.c:1-225](), [libudis86/syn-att.c:1-229](), [libudis86/syn.h:1-54]()

## Common Infrastructure

### Register Name Table

The `ud_reg_tab` array provides string representations for all x86 registers, organized by register class and size:

| Register Class | Size | Examples |
|----------------|------|----------|
| General Purpose 8-bit | 8 | al, cl, dl, bl, r8b-r15b |
| General Purpose 16-bit | 16 | ax, cx, dx, bx, r8w-r15w |
| General Purpose 32-bit | 32 | eax, ecx, edx, ebx, r8d-r15d |
| General Purpose 64-bit | 64 | rax, rcx, rdx, rbx, r8-r15 |
| Segment | 16 | es, cs, ss, ds, fs, gs |
| Control | 32/64 | cr0-cr15 |
| Debug | 32/64 | dr0-dr15 |
| MMX | 64 | mm0-mm7 |
| x87 FPU | 80 | st0-st7 |
| SSE | 128 | xmm0-xmm15 |
| AVX | 256 | ymm0-ymm15 |

The table order matches the register enumeration in `types.h`, allowing direct indexing using `op->base - UD_R_AL`.

Sources: [libudis86/syn.c:35-88]()

### Assembly Output Functions

#### ud_asmprintf()

Printf-style function for writing formatted text to the assembly buffer:

```c
int ud_asmprintf(struct ud *u, const char *fmt, ...)
```

Handles buffer overflow protection and maintains the current fill position in `u->asm_buf_fill`.

Sources: [libudis86/syn.c:112-128]()

#### Address and Value Formatting

| Function | Purpose | Behavior |
|----------|---------|----------|
| `ud_syn_print_addr()` | Format addresses | Supports symbol resolution via `u->sym_resolver` callback |
| `ud_syn_print_imm()` | Format immediate values | Handles sign extension for operand size differences |
| `ud_syn_print_mem_disp()` | Format memory displacements | Distinguishes between absolute and relative addressing |

Sources: [libudis86/syn.c:131-208](), [libudis86/syn.h:45-47]()

## Intel Syntax Translation

The Intel syntax translator in `ud_translate_intel()` generates NASM-compatible assembly output:

```mermaid
flowchart LR
    subgraph "Input Processing"
        PREFIXES["Prefix Analysis<br/>P_OSO, P_ASO checks<br/>pfx_lock, pfx_rep, etc."]
        MNEMONIC["Mnemonic Output<br/>ud_lookup_mnemonic()"]
    end
    
    subgraph "Operand Generation"
        OP0["Operand 0<br/>gen_operand()<br/>Cast logic"]
        OP1["Operand 1<br/>gen_operand()<br/>Size matching"]
        OP2_3["Operands 2-3<br/>gen_operand()"]
    end
    
    subgraph "Operand Types"
        REG["UD_OP_REG<br/>Register names"]
        MEM["UD_OP_MEM<br/>[base+index*scale+disp]"]
        IMM["UD_OP_IMM<br/>Immediate values"]
        JIMM["UD_OP_JIMM<br/>Jump targets"]
        PTR["UD_OP_PTR<br/>Far pointers"]
    end
    
    PREFIXES --> MNEMONIC
    MNEMONIC --> OP0
    OP0 --> OP1
    OP1 --> OP2_3
    OP0 -.-> REG
    OP0 -.-> MEM
    OP0 -.-> IMM
    OP1 -.-> JIMM
    OP2_3 -.-> PTR
```

### Intel Syntax Features

- **Memory Addressing**: `[base+index*scale+displacement]`
- **Size Casts**: `byte ptr`, `word ptr`, `dword ptr`, `qword ptr`
- **Register Names**: Plain names without prefixes (`eax`, `ebx`)
- **Operand Order**: Destination first, source second
- **Immediate Values**: Plain hexadecimal (`0x12345678`)

Sources: [libudis86/syn-intel.c:126-220](), [libudis86/syn-intel.c:59-120]()

## AT&T Syntax Translation

The AT&T syntax translator in `ud_translate_att()` generates GAS-compatible assembly output:

```mermaid
flowchart LR
    subgraph "AT&T Specific Processing"
        PREFIXES["Prefix Processing<br/>o32, o16, a32, a16<br/>lock, rep variants"]
        MNEMONICS["Special Mnemonics<br/>retf -> lret<br/>Size suffixes"]
    end
    
    subgraph "Operand Generation"
        REVERSE["Reverse Order<br/>Source to Destination<br/>operand[3] to operand[0]"]
        ATT_OP["gen_operand()<br/>AT&T formatting"]
    end
    
    subgraph "AT&T Operand Formats"
        ATT_REG["%register<br/>Percent prefix"]
        ATT_MEM["disp(%base,%index,scale)<br/>AT&T memory syntax"]
        ATT_IMM["$immediate<br/>Dollar prefix"]
        ATT_CAST["*indirect<br/>Indirect calls/jumps"]
    end
    
    PREFIXES --> MNEMONICS
    MNEMONICS --> REVERSE
    REVERSE --> ATT_OP
    ATT_OP -.-> ATT_REG
    ATT_OP -.-> ATT_MEM
    ATT_OP -.-> ATT_IMM
    ATT_OP -.-> ATT_CAST
```

### AT&T Syntax Features

- **Memory Addressing**: `displacement(%base,%index,scale)`
- **Register Names**: Percent prefix (`%eax`, `%ebx`)
- **Operand Order**: Source first, destination second (reversed from Intel)
- **Immediate Values**: Dollar prefix (`$0x12345678`)
- **Size Suffixes**: `b` (byte), `w` (word), `l` (long), `q` (quad)
- **Indirect Operations**: Asterisk prefix (`*%eax` for indirect jumps)

Sources: [libudis86/syn-att.c:122-224](), [libudis86/syn-att.c:51-116]()

## Syntax Selection and Integration

The syntax system integrates with the main disassembler through function pointers:

```mermaid
flowchart TB
    subgraph "Public API"
        SET_SYN["ud_set_syntax()<br/>UD_SYN_INTEL or UD_SYN_ATT"]
    end
    
    subgraph "ud_t Context"
        TRANSLATOR["u->translator<br/>Function pointer"]
        ASM_BUF["u->asm_buf<br/>Output buffer"]
        BUF_SIZE["u->asm_buf_size<br/>u->asm_buf_fill"]
    end
    
    subgraph "Translation Functions"
        INTEL_FUNC["ud_translate_intel()"]
        ATT_FUNC["ud_translate_att()"]
    end
    
    subgraph "Usage"
        DISASM["ud_disassemble()<br/>Calls u->translator"]
        INSN_ASM["ud_insn_asm()<br/>Returns asm_buf"]
    end
    
    SET_SYN --> TRANSLATOR
    TRANSLATOR -.-> INTEL_FUNC
    TRANSLATOR -.-> ATT_FUNC
    INTEL_FUNC --> ASM_BUF
    ATT_FUNC --> ASM_BUF
    DISASM --> TRANSLATOR
    ASM_BUF --> INSN_ASM
```

Sources: [udcli/udcli.c:128-131](), [libudis86/syn.h:34-48]()

## Symbol Resolution Support

The syntax system supports symbolic address resolution through a user-provided callback:

```c
typedef const char* (*ud_translate_t) (struct ud*, uint64_t addr, int64_t *offset);
```

When printing addresses, `ud_syn_print_addr()` calls the resolver and formats output as either:
- `symbol+offset` (when offset is non-zero)
- `symbol` (when offset is zero)  
- `0x12345678` (when no symbol is found)

Sources: [libudis86/syn.c:131-148]()

## Error Handling and Buffer Management

The translation system includes robust buffer overflow protection:

- `ud_asmprintf()` checks available buffer space before writing
- Truncates output and sets fill to maximum on overflow
- Always null-terminates the output buffer
- Returns negative values to indicate overflow conditions

Sources: [libudis86/syn.c:119-125]()

---

# Page: Public API Reference

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/libudis86.rst](docs/manual/libudis86.rst)
- [libudis86/extern.h](libudis86/extern.h)
- [libudis86/udis86.c](libudis86/udis86.c)
- [tests/libcheck.c](tests/libcheck.c)

</details>



This document provides a comprehensive reference for all public functions in the libudis86 library. These functions constitute the complete interface for using udis86 as a disassembler library in C/C++ applications.

For information about the internal data structures used by these APIs, see [Data Structures](#4.1). For details about the disassembly process itself, see [Instruction Decoding](#4.2). For assembly output formatting, see [Syntax Translation](#4.3).

## API Function Groups

The libudis86 public API consists of 26 functions organized into logical categories. All functions operate on the central `ud_t` context structure and follow consistent naming conventions.

```mermaid
graph TB
    subgraph "Initialization"
        ud_init["ud_init()"]
    end
    
    subgraph "Configuration"
        ud_set_mode["ud_set_mode()"]
        ud_set_pc["ud_set_pc()"]
        ud_set_vendor["ud_set_vendor()"]
        ud_set_syntax["ud_set_syntax()"]
    end
    
    subgraph "Input Management"
        ud_set_input_hook["ud_set_input_hook()"]
        ud_set_input_buffer["ud_set_input_buffer()"]
        ud_set_input_file["ud_set_input_file()"]
        ud_input_skip["ud_input_skip()"]
        ud_input_end["ud_input_end()"]
    end
    
    subgraph "Core Disassembly"
        ud_decode["ud_decode()"]
        ud_disassemble["ud_disassemble()"]
        ud_translate_intel["ud_translate_intel()"]
        ud_translate_att["ud_translate_att()"]
    end
    
    subgraph "Instruction Access"
        ud_insn_asm["ud_insn_asm()"]
        ud_insn_ptr["ud_insn_ptr()"]
        ud_insn_off["ud_insn_off()"]
        ud_insn_hex["ud_insn_hex()"]
        ud_insn_len["ud_insn_len()"]
        ud_insn_mnemonic["ud_insn_mnemonic()"]
        ud_lookup_mnemonic["ud_lookup_mnemonic()"]
    end
    
    subgraph "Operand Inspection"
        ud_insn_opr["ud_insn_opr()"]
        ud_opr_is_sreg["ud_opr_is_sreg()"]
        ud_opr_is_gpr["ud_opr_is_gpr()"]
    end
    
    subgraph "Utility Functions"
        ud_set_user_opaque_data["ud_set_user_opaque_data()"]
        ud_get_user_opaque_data["ud_get_user_opaque_data()"]
        ud_set_asm_buffer["ud_set_asm_buffer()"]
        ud_set_sym_resolver["ud_set_sym_resolver()"]
    end

    ud_init --> ud_set_mode
    ud_init --> ud_set_pc
    ud_init --> ud_set_vendor
    ud_init --> ud_set_syntax
    ud_init --> ud_set_input_buffer
    ud_set_mode --> ud_disassemble
    ud_set_input_buffer --> ud_disassemble
    ud_disassemble --> ud_insn_asm
    ud_disassemble --> ud_insn_opr
```

**Sources:** [libudis86/extern.h:45-108]()

## Typical API Usage Flow

The standard workflow for using libudis86 follows a clear sequence of initialization, configuration, and iterative disassembly.

```mermaid
sequenceDiagram
    participant Client
    participant "ud_t context" as Context 
    participant "Input Source" as Input
    participant "Instruction Tables" as Tables

    Client->>Context: ud_init(&ud_obj)
    Note over Context: Initialize to defaults:<br/>16-bit mode, pc=0
    
    Client->>Context: ud_set_mode(&ud_obj, 32)
    Client->>Context: ud_set_syntax(&ud_obj, UD_SYN_INTEL)
    Client->>Context: ud_set_input_buffer(&ud_obj, buf, size)
    
    loop "Disassembly Loop"
        Client->>Context: ud_disassemble(&ud_obj)
        Context->>Input: Read next bytes
        Context->>Tables: Lookup instruction
        Context-->>Client: Return bytes consumed
        
        Client->>Context: ud_insn_asm(&ud_obj)
        Context-->>Client: Return assembly string
        
        Client->>Context: ud_insn_opr(&ud_obj, 0)
        Context-->>Client: Return first operand
        
        Client->>Context: ud_insn_mnemonic(&ud_obj)
        Context-->>Client: Return mnemonic code
    end
```

**Sources:** [libudis86/udis86.c:44-56](), [tests/libcheck.c:216-222]()

## Initialization and Setup

### ud_init

```c
void ud_init(struct ud* u)
```

Initializes a `ud_t` disassembler context to default values. Must be called before using any other API functions.

**Default initialization values:**
- Mode: 16-bit disassembly 
- Program counter: 0
- Input source: `stdin` (non-standalone builds)
- Syntax translator: None (NULL)
- Mnemonic: `UD_Iinvalid`
- Assembly buffer: Internal 256-byte buffer

**Sources:** [libudis86/udis86.c:44-56](), [libudis86/extern.h:47]()

## Configuration Functions

### ud_set_mode

```c
void ud_set_mode(struct ud* u, uint8_t mode_bits)
```

Sets the processor mode for disassembly. Affects instruction decoding semantics and default operand sizes.

**Parameters:**
- `mode_bits`: 16, 32, or 64. Invalid values default to 16-bit mode.

**Sources:** [libudis86/udis86.c:86-95](), [libudis86/extern.h:49]()

### ud_set_pc

```c
void ud_set_pc(struct ud* u, uint64_t pc)
```

Sets the program counter (instruction pointer) base address. Affects the offset values returned by `ud_insn_off()` and relative branch target calculations.

**Sources:** [libudis86/udis86.c:120-124](), [libudis86/extern.h:51]()

### ud_set_vendor

```c
void ud_set_vendor(struct ud* u, unsigned vendor)
```

Selects vendor-specific instruction sets for disambiguation.

**Vendor constants:**
- `UD_VENDOR_INTEL`: Intel instruction set
- `UD_VENDOR_AMD`: AMD instruction set (default for invalid values)  
- `UD_VENDOR_ANY`: Accept instructions from either vendor

**Sources:** [libudis86/udis86.c:101-114](), [libudis86/extern.h:61]()

### ud_set_syntax

```c
void ud_set_syntax(struct ud* u, void (*translator)(struct ud*))
```

Sets the function used to translate decoded instructions to assembly text.

**Built-in translators:**
- `UD_SYN_INTEL`: Intel/NASM-style syntax
- `UD_SYN_ATT`: AT&T/GAS-style syntax  
- `NULL`: Disable assembly text generation

**Sources:** [libudis86/udis86.c:130-134](), [libudis86/extern.h:63]()

## Input Management

### ud_set_input_buffer

```c
void ud_set_input_buffer(struct ud* u, const uint8_t* buffer, size_t size)
```

Sets a memory buffer as the input source for disassembly. Resets the input system state.

**Sources:** [libudis86/udis86.c:380-387](), [libudis86/extern.h:55]()

### ud_set_input_file

```c
void ud_set_input_file(struct ud* u, FILE* file)
```

Sets a standard C library FILE pointer as the input source. Available only in non-standalone builds.

**Sources:** [libudis86/udis86.c:402-408](), [libudis86/extern.h:58]()

### ud_set_input_hook

```c
void ud_set_input_hook(struct ud* u, int (*hook)(struct ud*))
```

Sets a callback function to provide input bytes. The callback should return the next byte or `UD_EOI` for end-of-input.

**Sources:** [libudis86/udis86.c:368-373](), [libudis86/extern.h:53]()

### ud_input_skip

```c
void ud_input_skip(struct ud* u, size_t n)
```

Skips ahead `n` bytes in the input stream without processing them.

**Sources:** [libudis86/udis86.c:417-444](), [libudis86/extern.h:65]()

### ud_input_end

```c
int ud_input_end(const struct ud* u)
```

Returns non-zero if the input stream has reached end-of-input.

**Sources:** [libudis86/udis86.c:452-456](), [libudis86/extern.h:67]()

## Core Disassembly Operations

### ud_disassemble

```c
unsigned int ud_disassemble(struct ud* u)
```

The primary disassembly function. Decodes the next instruction from the input stream and optionally generates assembly text.

**Returns:** Number of bytes consumed, or 0 for end-of-input.

**Behavior:**
1. Calls `ud_decode()` to parse instruction bytes
2. If a translator is set via `ud_set_syntax()`, generates assembly text
3. Updates instruction offset based on program counter

**Sources:** [libudis86/udis86.c:65-79](), [libudis86/extern.h:71]()

### ud_decode

```c
unsigned int ud_decode(struct ud* u)
```

Low-level instruction decoding function. Parses instruction bytes and populates the `ud_t` structure but does not generate assembly text.

**Sources:** [libudis86/extern.h:69]()

### Built-in Syntax Translators

```c
void ud_translate_intel(struct ud* u)
void ud_translate_att(struct ud* u)
```

Built-in assembly syntax translator functions. These are referenced by the `UD_SYN_INTEL` and `UD_SYN_ATT` constants.

**Sources:** [libudis86/extern.h:73-75]()

## Instruction Information Access

After successful disassembly, these functions provide access to various aspects of the decoded instruction.

### ud_insn_asm

```c
const char* ud_insn_asm(const struct ud* u)
```

Returns a pointer to the assembly text representation of the instruction. Only valid if a syntax translator was set.

**Sources:** [libudis86/udis86.c:140-144](), [libudis86/extern.h:77]()

### ud_insn_ptr

```c
const uint8_t* ud_insn_ptr(const struct ud* u)
```

Returns a pointer to the raw instruction bytes. Use `ud_insn_len()` to determine the buffer size.

**Sources:** [libudis86/udis86.c:187-192](), [libudis86/extern.h:79]()

### ud_insn_len

```c
unsigned int ud_insn_len(const struct ud* u)
```

Returns the length of the decoded instruction in bytes.

**Sources:** [libudis86/udis86.c:200-204](), [libudis86/extern.h:85]()

### ud_insn_off

```c
uint64_t ud_insn_off(const struct ud* u)
```

Returns the offset/address of the instruction based on the program counter set by `ud_set_pc()`.

**Sources:** [libudis86/udis86.c:150-154](), [libudis86/extern.h:81]()

### ud_insn_hex

```c
const char* ud_insn_hex(struct ud* u)
```

Returns a hexadecimal string representation of the instruction bytes.

**Sources:** [libudis86/udis86.c:161-178](), [libudis86/extern.h:83]()

### ud_insn_mnemonic

```c
enum ud_mnemonic_code ud_insn_mnemonic(const struct ud* u)
```

Returns the instruction mnemonic as an enumerated constant (e.g., `UD_Imov`, `UD_Iadd`).

**Sources:** [libudis86/udis86.c:320-324](), [libudis86/extern.h:93]()

### ud_lookup_mnemonic

```c
const char* ud_lookup_mnemonic(enum ud_mnemonic_code c)
```

Converts a mnemonic code to its string representation. Returns `NULL` for invalid codes.

**Sources:** [libudis86/udis86.c:333-341](), [libudis86/extern.h:95]()

## Operand Inspection Functions

### ud_insn_opr

```c
const struct ud_operand* ud_insn_opr(const struct ud* u, unsigned int n)
```

Returns a pointer to the nth operand (0-based indexing) of the decoded instruction. Returns `NULL` if the operand doesn't exist.

**Maximum operands:** 4 (indexes 0-3)

**Sources:** [libudis86/udis86.c:214-222](), [libudis86/extern.h:87]()

### ud_opr_is_sreg

```c
int ud_opr_is_sreg(const struct ud_operand* opr)
```

Returns non-zero if the operand is a segment register (`ES`, `CS`, `SS`, `DS`, `FS`, `GS`).

**Sources:** [libudis86/udis86.c:230-236](), [libudis86/extern.h:89]()

### ud_opr_is_gpr

```c
int ud_opr_is_gpr(const struct ud_operand* opr)
```

Returns non-zero if the operand is a general-purpose register (8, 16, 32, or 64-bit variants).

**Sources:** [libudis86/udis86.c:245-251](), [libudis86/extern.h:91]()

## Utility Functions

### ud_set_user_opaque_data / ud_get_user_opaque_data

```c
void ud_set_user_opaque_data(struct ud* u, void* opaque)
void* ud_get_user_opaque_data(const struct ud* u)
```

Associates arbitrary user data with the disassembler context. Commonly used with input hook callbacks.

**Sources:** [libudis86/udis86.c:260-270](), [libudis86/extern.h:97-99]()

### ud_set_asm_buffer

```c
void ud_set_asm_buffer(struct ud* u, char* buf, size_t size)
```

Sets a custom buffer for assembly text output. Pass `NULL` to revert to the internal buffer.

**Sources:** [libudis86/udis86.c:279-288](), [libudis86/extern.h:101]()

### ud_set_sym_resolver

```c
void ud_set_sym_resolver(struct ud* u, 
                         const char* (*resolver)(struct ud*, uint64_t addr, int64_t* offset))
```

Sets a callback function to resolve addresses to symbolic names for branch targets and memory references.

**Resolver function:**
- `addr`: Target address to resolve
- `offset`: Optional pointer to receive offset from symbol
- Returns: Symbol name string or `NULL`

**Sources:** [libudis86/udis86.c:306-312](), [libudis86/extern.h:103-106]()

## API Usage Patterns

### Basic Disassembly Loop

The most common usage pattern involves iterating through instructions until end-of-input:

```mermaid
flowchart TB
    start["ud_init(&ud_obj)<br/>ud_set_mode(&ud_obj, 32)<br/>ud_set_input_buffer(&ud_obj, buf, size)"]
    
    loop_check{"ud_disassemble(&ud_obj)"}
    
    process["Process instruction:<br/>• ud_insn_asm(&ud_obj)<br/>• ud_insn_mnemonic(&ud_obj)<br/>• ud_insn_opr(&ud_obj, n)"]
    
    end_disasm["End of disassembly"]
    
    start --> loop_check
    loop_check -->|"> 0 bytes"| process
    process --> loop_check
    loop_check -->|"0 bytes"| end_disasm
```

**Sources:** [tests/libcheck.c:176-183](), [docs/manual/libudis86.rst:176-182]()

### Error Handling Considerations

The API uses return values and state flags for error indication:

| Function | Error Indication |
|----------|------------------|
| `ud_disassemble()` | Returns 0 for end-of-input |
| `ud_insn_opr()` | Returns `NULL` for invalid operand index |
| `ud_lookup_mnemonic()` | Returns `NULL` for invalid mnemonic code |
| `ud_input_end()` | Returns non-zero when input exhausted |

**Sources:** [libudis86/udis86.c:65-79](), [libudis86/udis86.c:214-222](), [libudis86/udis86.c:333-341]()

---

# Page: Instruction Definition System

# Instruction Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/x86/optable.xml](docs/x86/optable.xml)
- [scripts/ud_itab.py](scripts/ud_itab.py)
- [scripts/ud_opcode.py](scripts/ud_opcode.py)
- [tests/oprgen.py](tests/oprgen.py)

</details>



The Instruction Definition System is the core mechanism by which udis86 manages the complexity of the x86 instruction set. This system transforms human-readable XML instruction definitions into efficient C lookup tables used by the disassembler at runtime. The system handles the full complexity of x86 instructions including multiple operand forms, prefixes, addressing modes, and processor feature requirements.

For information about the runtime instruction decoding process that uses these tables, see [Instruction Decoding](#4.2). For details about the generated lookup table code, see [Code Generation Pipeline](#5.2).

## Overview

The instruction definition system operates through a build-time transformation pipeline that converts structured XML instruction definitions into optimized C code. This approach separates the complexity of x86 instruction encoding from the runtime disassembler, allowing for comprehensive instruction set coverage while maintaining performance.

## Data Flow Architecture

```mermaid
flowchart TD
    XML["docs/x86/optable.xml<br/>Human-readable definitions"]
    OPCODE["scripts/ud_opcode.py<br/>UdOpcodeTables parser"]
    ITAB["scripts/ud_itab.py<br/>C code generator"]
    OPRGEN["tests/oprgen.py<br/>Test generator"]
    
    ITAB_C["libudis86/itab.c<br/>Lookup tables"]
    ITAB_H["libudis86/itab.h<br/>Type definitions"]
    TESTS["tests/asm/<br/>Generated tests"]
    
    DECODE["libudis86/decode.c<br/>Runtime decoder"]
    
    XML --> OPCODE
    OPCODE --> ITAB
    OPCODE --> OPRGEN
    
    ITAB --> ITAB_C
    ITAB --> ITAB_H
    OPRGEN --> TESTS
    
    ITAB_C --> DECODE
    ITAB_H --> DECODE
```

**Sources:** [docs/x86/optable.xml:1-100](), [scripts/ud_opcode.py:306-331](), [scripts/ud_itab.py:368-379]()

## XML Instruction Format

The `optable.xml` file defines x86 instructions using a structured XML schema. Each instruction consists of a mnemonic and one or more definitions that specify different encoding variants.

### Basic Instruction Structure

```mermaid
graph TD
    INST["&lt;instruction&gt;"]
    MNEM["&lt;mnemonic&gt;<br/>Instruction name"]
    DEF1["&lt;def&gt;<br/>Encoding variant 1"]
    DEF2["&lt;def&gt;<br/>Encoding variant 2"]
    
    PFX["&lt;pfx&gt;<br/>Valid prefixes"]
    OPC["&lt;opc&gt;<br/>Opcode sequence"]
    OPR["&lt;opr&gt;<br/>Operand types"]
    CPUID["&lt;cpuid&gt;<br/>Feature flags"]
    MODE["&lt;mode&gt;<br/>Mode restrictions"]
    
    INST --> MNEM
    INST --> DEF1
    INST --> DEF2
    
    DEF1 --> PFX
    DEF1 --> OPC
    DEF1 --> OPR
    DEF1 --> CPUID
    DEF1 --> MODE
```

**Sources:** [docs/x86/optable.xml:104-186](), [docs/x86/optable.xml:5-102]()

### Instruction Definition Elements

| Element | Purpose | Example |
|---------|---------|---------|
| `<pfx>` | Valid prefixes | `aso rexr rexx rexb` |
| `<opc>` | Opcode bytes and extensions | `0f 58`, `/sse=66 0f c2` |
| `<opr>` | Operand specifications | `Eb Gb`, `V H W Ib` |
| `<cpuid>` | Required CPU features | `sse2 avx` |
| `<mode>` | Mode-specific behavior | `inv64`, `def64` |

### Opcode Extensions

The system supports complex opcode matching through extensions that specify additional decode constraints:

```mermaid
graph LR
    BASIC["Basic Opcode<br/>0f 58"]
    SSE["/sse=66<br/>SSE prefix"]
    REG["/reg=2<br/>ModR/M reg field"]
    MOD["/mod=!11<br/>ModR/M mod field"]
    MODE["/m=!64<br/>CPU mode"]
    
    BASIC --> SSE
    BASIC --> REG  
    BASIC --> MOD
    BASIC --> MODE
```

**Sources:** [docs/x86/optable.xml:36-50](), [scripts/ud_opcode.py:119-149]()

## Processing Pipeline

The Python processing pipeline consists of two main components that transform XML definitions into C code.

### UdOpcodeTables Parser

The `ud_opcode.py` script implements the core parsing logic through several key classes:

```mermaid
classDiagram
    class UdInsnDef {
        +mnemonic: str
        +prefixes: list
        +opcodes: list
        +operands: list
        +cpuid: list
        +lookupPrefix(pfx)
    }
    
    class UdOpcodeTable {
        +typ: str
        +entries: dict
        +size(): int
        +add(opc, obj)
        +lookup(opc)
        +entryAt(index)
    }
    
    class UdOpcodeTables {
        +root: UdOpcodeTable
        +tables: list
        +insns: list
        +addInsnDef(insnDef)
        +mkTrie(opcodes, obj)
        +map(tbl, opcodes, obj)
    }
    
    UdOpcodeTables --> UdOpcodeTable
    UdOpcodeTable --> UdInsnDef
```

**Sources:** [scripts/ud_opcode.py:35-74](), [scripts/ud_opcode.py:76-252](), [scripts/ud_opcode.py:254-575]()

### Table Construction Process

The parser builds a trie structure where each path from root to leaf represents a complete instruction encoding:

```mermaid
flowchart TD
    ROOT["Root Table<br/>256 entries<br/>indexed by opcode"]
    
    SSE_TBL["/sse Table<br/>4 entries<br/>none, f2, f3, 66"]
    REG_TBL["/reg Table<br/>8 entries<br/>ModR/M reg field"]
    MODE_TBL["/m Table<br/>2 entries<br/>!64, 64"]
    
    INSN["UdInsnDef<br/>add eax, ebx"]
    
    ROOT -->|"0x81"| SSE_TBL
    SSE_TBL -->|"none"| REG_TBL  
    REG_TBL -->|"0"| MODE_TBL
    MODE_TBL -->|"any"| INSN
```

**Sources:** [scripts/ud_opcode.py:268-304](), [scripts/ud_opcode.py:375-414]()

### AVX Instruction Processing

The system handles AVX instructions through automatic promotion of SSE definitions:

```mermaid
flowchart LR
    SSE_DEF["SSE Definition<br/>/sse=66 0f 58<br/>addpd xmm1, xmm2"]
    
    SSE_INSN["SSE Instruction<br/>addpd"]
    AVX_INSN["AVX Instruction<br/>vaddpd"]
    
    SSE_DEF --> SSE_INSN
    SSE_DEF --> AVX_INSN
    
    SSE_INSN --> SSE_OPCODES["Legacy opcodes<br/>66 0f 58"]
    AVX_INSN --> AVX_OPCODES["VEX opcodes<br/>c4 /vex=66_0f 58"]
```

**Sources:** [scripts/ud_opcode.py:475-532](), [docs/x86/optable.xml:69-101]()

## Code Generation

The `ud_itab.py` script generates C lookup tables from the parsed instruction definitions.

### Generated File Structure

```mermaid
graph TD
    ITAB_H["itab.h"]
    ITAB_C["itab.c"] 
    
    ENUM_TBL["enum ud_table_type<br/>Table type constants"]
    ENUM_MNE["enum ud_mnemonic_code<br/>Mnemonic constants"]
    
    TBL_ARRAYS["Opcode Tables<br/>uint16_t arrays"]
    TBL_INDEX["Table Index<br/>ud_lookup_table_list"]
    INSN_ARRAY["Instruction Table<br/>ud_itab entries"]
    MNE_ARRAY["Mnemonic Strings<br/>ud_mnemonics_str"]
    
    ITAB_H --> ENUM_TBL
    ITAB_H --> ENUM_MNE
    
    ITAB_C --> TBL_ARRAYS
    ITAB_C --> TBL_INDEX
    ITAB_C --> INSN_ARRAY
    ITAB_C --> MNE_ARRAY
```

**Sources:** [scripts/ud_itab.py:301-331](), [scripts/ud_itab.py:333-363]()

### Operand Encoding

The system maps XML operand specifications to C constants through the `OperandDict`:

| XML Operand | C Operation | C Size | Description |
|-------------|-------------|---------|-------------|
| `Eb` | `OP_E` | `SZ_B` | ModR/M byte register/memory |
| `Gv` | `OP_G` | `SZ_V` | ModR/M general register |
| `Ib` | `OP_I` | `SZ_B` | Immediate byte |
| `V` | `OP_V` | `SZ_DQ` | VEX register operand |
| `H` | `OP_H` | `SZ_X` | VEX H field register |

**Sources:** [scripts/ud_itab.py:32-176]()

### Runtime Table Structure

The generated tables create a hierarchical lookup structure used by the decoder:

```mermaid
flowchart TD
    ROOT_TBL["ud_itab__0[]<br/>Root opcode table"]
    GRP_TBL["ud_itab__N[]<br/>Group table"]
    INSN_ENTRY["ud_itab[M]<br/>Instruction entry"]
    
    LOOKUP["ud_lookup_table_list[]<br/>Table metadata"]
    
    ROOT_TBL -->|"GROUP(N)"| GRP_TBL
    GRP_TBL -->|"M"| INSN_ENTRY
    
    LOOKUP --> ROOT_TBL
    LOOKUP --> GRP_TBL
    
    INSN_ENTRY --> MNEMONIC["UD_Iadd"]
    INSN_ENTRY --> OPERANDS["O_Ev, O_Gv"]
    INSN_ENTRY --> PREFIXES["P_aso | P_rexr"]
```

**Sources:** [scripts/ud_itab.py:221-241](), [scripts/ud_itab.py:262-285]()

## Test Generation Integration

The instruction definitions drive comprehensive test generation through `oprgen.py`:

```mermaid
flowchart LR
    XML_DEFS["XML Instruction<br/>Definitions"]
    TEST_GEN["UdTestGenerator<br/>oprgen.py"]
    ASM_TESTS["Generated Assembly<br/>tests/asm/"]
    
    YASM["YASM Assembler"]
    BINARY["Binary Output"]
    UDCLI["udcli Disassembler"]
    VALIDATION["Test Validation"]
    
    XML_DEFS --> TEST_GEN
    TEST_GEN --> ASM_TESTS
    ASM_TESTS --> YASM
    YASM --> BINARY
    BINARY --> UDCLI
    UDCLI --> VALIDATION
```

**Sources:** [tests/oprgen.py:51-67](), [tests/oprgen.py:941-998]()

The instruction definition system provides the foundation for udis86's comprehensive x86 disassembly capabilities, transforming the complexity of the x86 instruction set into efficient runtime lookup structures while maintaining accuracy and completeness across all supported processor features.

---

# Page: XML Instruction Format

# XML Instruction Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/x86/avx.xml](docs/x86/avx.xml)
- [docs/x86/optable.xml](docs/x86/optable.xml)
- [tests/oprgen.py](tests/oprgen.py)

</details>



This document describes the XML instruction definition format used in [docs/x86/optable.xml](). This format defines the complete x86/x86-64 instruction set that udis86 can disassemble. The XML definitions are processed by the code generation pipeline to create lookup tables and instruction metadata used by the core disassembly engine.

For information about how these definitions are processed into C code, see [Code Generation Pipeline](#5.2). For details about the runtime instruction decoding process, see [Instruction Decoding](#4.2).

## XML File Structure

The instruction definitions are contained in a single XML file with a root `<x86optable>` element containing multiple `<instruction>` elements.

```mermaid
graph TB
    subgraph "optable.xml Structure"
        ROOT["&lt;x86optable&gt;<br/>Root element"]
        INSTR1["&lt;instruction&gt;<br/>First instruction"]
        INSTR2["&lt;instruction&gt;<br/>Second instruction"]
        INSTRN["&lt;instruction&gt;<br/>...more instructions"]
        
        ROOT --> INSTR1
        ROOT --> INSTR2
        ROOT --> INSTRN
        
        subgraph "Instruction Element"
            MNEM["&lt;mnemonic&gt;<br/>Instruction name"]
            DEF1["&lt;def&gt;<br/>First definition"]
            DEF2["&lt;def&gt;<br/>Second definition"]
            VENDOR["&lt;vendor&gt;<br/>Optional vendor"]
            CPUID_INSTR["&lt;cpuid&gt;<br/>Optional instruction-level"]
            
            INSTR1 --> MNEM
            INSTR1 --> DEF1
            INSTR1 --> DEF2
            INSTR1 --> VENDOR
            INSTR1 --> CPUID_INSTR
        end
        
        subgraph "Definition Element"
            PFX["&lt;pfx&gt;<br/>Prefix specification"]
            OPC["&lt;opc&gt;<br/>Opcode specification"]
            OPR["&lt;opr&gt;<br/>Operand specification"]
            MODE["&lt;mode&gt;<br/>Mode constraints"]
            CPUID_DEF["&lt;cpuid&gt;<br/>CPUID requirements"]
            
            DEF1 --> PFX
            DEF1 --> OPC
            DEF1 --> OPR
            DEF1 --> MODE
            DEF1 --> CPUID_DEF
        end
    end
```

Sources: [docs/x86/optable.xml:1-103]()

## Instruction Element Format

Each instruction is defined using an `<instruction>` element containing a mnemonic and one or more definition variants. Instructions can have multiple definitions to handle different operand combinations, addressing modes, or processor modes.

### Basic Structure

| Element | Purpose | Required |
|---------|---------|----------|
| `<mnemonic>` | Instruction name (e.g., "add", "mov") | Yes |
| `<def>` | Instruction definition variant | Yes (1+) |
| `<vendor>` | Vendor-specific instruction (e.g., "amd") | No |
| `<cpuid>` | Instruction-level CPUID requirements | No |

### Definition Elements

Each `<def>` element specifies how to encode/decode a specific variant of the instruction:

| Element | Purpose | Format |
|---------|---------|---------|
| `<pfx>` | Valid prefixes | Space-separated keywords |
| `<opc>` | Opcode bytes and constraints | Hex bytes with modifiers |
| `<opr>` | Operand specification | Space-separated operand codes |
| `<mode>` | Mode-specific behavior | "inv64", "def64" |
| `<cpuid>` | Required CPU features | Space-separated feature names |

Sources: [docs/x86/optable.xml:104-186]()

## Opcode Specification Format

The `<opc>` element uses a flexible format combining hex bytes with constraint modifiers:

```mermaid
graph LR
    subgraph "Opcode Components"
        HEX["Hex Bytes<br/>37, 0f, 58"]
        SSE["/sse=66,f3,f2<br/>SSE prefix"]
        ADDR["/a=16,32,64<br/>Address size"]
        MODE_OPC["/m=16,32,64,!64<br/>CPU mode"]
        OPSIZE["/o=16,32,64<br/>Operand size"]
        MODRM["/mod=11,!11<br/>ModR/M mod field"]
        REG["/reg=0-7<br/>ModR/M reg field"]
        RM["/rm=0-7<br/>ModR/M r/m field"]
        X87["/x87=00-3f<br/>X87 opcode"]
        TDNOW["/3dnow=00-ff<br/>3DNow! opcode"]
    end
    
    subgraph "Example Opcodes"
        EX1["37 /m=!64<br/>AAA instruction"]
        EX2["/sse=66 0f 58<br/>ADDPD with 66 prefix"]
        EX3["0f 40<br/>CMOVO basic form"]
        EX4["80 /reg=2<br/>ADC with ModR/M"]
    end
```

### Opcode Modifiers

| Modifier | Description | Example |
|----------|-------------|---------|
| `/sse=66,f3,f2` | Required SSE prefix | `/sse=66 0f 58` |
| `/3dnow=XX` | 3DNow! instruction | `0f 0f /3dnow=bf` |
| `/a=16,32,64` | Address size constraint | `67 /a=32` |
| `/m=16,32,64,!64` | CPU mode constraint | `37 /m=!64` |
| `/o=16,32,64` | Operand size constraint | `98 /o=16` |
| `/mod=11,!11` | ModR/M mod field | `0f ae /mod=!11` |
| `/reg=0-7` | ModR/M reg field | `80 /reg=2` |
| `/rm=0-7` | ModR/M r/m field | `0f 01 /rm=5` |
| `/x87=00-3f` | X87 instruction code | `d9 /x87=30` |

Sources: [docs/x86/optable.xml:35-50]()

## Operand Specification

The `<opr>` element specifies operands using a compact notation that combines location and size information:

```mermaid
graph TB
    subgraph "Operand Format"
        LOCATION["Location Code<br/>E, G, I, M, etc."]
        SIZE["Size Code<br/>b, w, d, q, v, etc."]
        COMBINED["Combined Code<br/>Eb, Gv, Iz, etc."]
        
        LOCATION --> COMBINED
        SIZE --> COMBINED
    end
    
    subgraph "Common Location Codes"
        E["E = ModR/M r/m field<br/>(register or memory)"]
        G["G = ModR/M reg field<br/>(register)"]
        I["I = Immediate value"]
        M["M = Memory only"]
        V["V = VEX/XMM register"]
        W["W = VEX operand<br/>(register or memory)"]
        H["H = VEX.vvvv field"]
    end
    
    subgraph "Common Size Codes"
        B["b = byte (8-bit)"]
        W_SIZE["w = word (16-bit)"]
        D["d = dword (32-bit)"]
        Q["q = qword (64-bit)"]
        V_SIZE["v = variable size"]
        Z["z = word or dword"]
    end
```

### Operand Examples

| Code | Meaning | Usage |
|------|---------|-------|
| `Eb` | Byte register or memory | `add byte [eax], bl` |
| `Gv` | Variable-size register | `add eax, ebx` |
| `Iz` | Word or dword immediate | `add eax, 0x1234` |
| `V` | XMM/YMM register | `addps xmm0, xmm1` |
| `W` | XMM/YMM register or memory | `addps xmm0, [eax]` |
| `H` | VEX.vvvv source register | AVX three-operand form |

Sources: [docs/x86/optable.xml:51-55](), [tests/oprgen.py:275-612]()

## Prefix Specification

The `<pfx>` element specifies which prefixes are valid for an instruction using space-separated keywords:

### Prefix Types

| Prefix | Description | Usage |
|--------|-------------|-------|
| `aso` | Address size override (67h) | 16-bit addressing in 32/64-bit mode |
| `oso` | Operand size override (66h) | 16-bit operands in 32-bit mode |
| `seg` | Segment override | DS:, ES:, FS:, GS:, SS: prefixes |
| `repz` | REP/REPE/REPZ prefix | String instructions |
| `rexw` | REX.W bit (64-bit operand) | 64-bit mode only |
| `rexr` | REX.R bit (register extension) | 64-bit mode register extension |
| `rexx` | REX.X bit (index extension) | 64-bit mode index extension |
| `rexb` | REX.B bit (base extension) | 64-bit mode base extension |
| `vexl` | VEX.L bit (vector length) | AVX 256-bit operations |

```mermaid
graph TB
    subgraph "Prefix Processing"
        INPUT["Instruction Bytes"]
        PREFIX_PARSE["Parse Prefixes<br/>aso, oso, seg, rex, vex"]
        VALIDATE["Validate Against<br/>&lt;pfx&gt; specification"]
        DECODE["Continue Opcode<br/>Decoding"]
        
        INPUT --> PREFIX_PARSE
        PREFIX_PARSE --> VALIDATE
        VALIDATE --> DECODE
    end
    
    subgraph "Prefix Categories"
        LEGACY["Legacy Prefixes<br/>aso, oso, seg, repz"]
        REX["REX Prefixes<br/>rexw, rexr, rexx, rexb"]
        VEX["VEX/AVX Prefixes<br/>vexl"]
    end
```

Sources: [docs/x86/optable.xml:11-24]()

## Mode and CPUID Constraints

Instructions can be constrained by processor mode and required CPU features:

### Mode Constraints

| Mode | Description | Example |
|------|-------------|---------|
| `inv64` | Invalid in 64-bit mode | Legacy instructions |
| `def64` | Default 64-bit operand size | CALL, ENTER |

### CPUID Requirements

The `<cpuid>` element specifies required processor features:

| Feature | Description |
|---------|-------------|
| `sse` | Streaming SIMD Extensions |
| `sse2` | SSE2 extensions |
| `sse3` | SSE3 extensions |
| `sse4.1` | SSE4.1 extensions |
| `sse4.2` | SSE4.2 extensions |
| `avx` | Advanced Vector Extensions |
| `aesni` | AES New Instructions |
| `X87` | x87 floating-point |

Sources: [docs/x86/optable.xml:57-67]()

## AVX and VEX Extensions

AVX instructions use special handling for VEX encoding and can be defined in two ways:

### Automatic AVX Promotion

When an SSE instruction includes `cpuid="avx"`, the code generator automatically creates both SSE and AVX variants:

```mermaid
graph LR
    subgraph "AVX Instruction Processing"
        XML_DEF["XML Definition<br/>cpuid='sse2 avx'<br/>/sse=66 0f 58"]
        
        SSE_GEN["Generated SSE<br/>Remove vexl, H, L operands<br/>Remove 'avx' from cpuid"]
        AVX_GEN["Generated AVX<br/>Add c4 prefix<br/>Convert /sse to /vex<br/>Mark V,W,H,U with 'x' suffix"]
        
        XML_DEF --> SSE_GEN
        XML_DEF --> AVX_GEN
    end
```

### VEX Operand Codes

| Code | AVX Meaning |
|------|-------------|
| `V` | VEX.vvvv destination register |
| `H` | VEX.vvvv source register |
| `W` | VEX r/m source (register or memory) |
| `U` | VEX r/m source (register only) |
| `L` | VEX.L-dependent operand |

Sources: [docs/x86/optable.xml:69-101]()

## Complete Example

Here's a complete instruction definition showing all major elements:

```xml
<instruction>
    <mnemonic>addpd</mnemonic>
    <def>
        <pfx>aso rexr rexx rexb vexl</pfx>
        <opc>/sse=66 0f 58</opc>
        <opr>V H W</opr>
        <cpuid>sse2 avx</cpuid>
    </def>
</instruction>
```

This defines:
- Instruction name: `addpd`
- Valid prefixes: address size override, REX extensions, VEX.L
- Opcode: 66h prefix + 0F 58h
- Operands: VEX destination, VEX source, VEX r/m source
- Requirements: SSE2 and AVX capable processor

The code generator will create both SSE and AVX variants automatically.

Sources: [docs/x86/optable.xml:243-250]()

---

# Page: Code Generation Pipeline

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libudis86/Makefile.am](libudis86/Makefile.am)
- [scripts/Makefile.am](scripts/Makefile.am)
- [scripts/ud_itab.py](scripts/ud_itab.py)
- [scripts/ud_opcode.py](scripts/ud_opcode.py)

</details>



This document covers the automated code generation system that transforms XML instruction definitions into efficient C lookup tables and data structures. The pipeline consists of Python scripts that parse the instruction definitions and generate optimized C code for runtime disassembly operations.

For information about the XML instruction format itself, see [XML Instruction Format](#5.1). For details about how the generated tables are used during disassembly, see [Instruction Decoding](#4.2).

## Overview

The code generation pipeline transforms human-readable instruction definitions into efficient runtime lookup structures through a multi-stage process involving XML parsing, trie construction, and C code generation.

```mermaid
flowchart TD
    XML["docs/x86/optable.xml<br/>Human-readable instruction definitions"]
    
    subgraph "Python Processing"
        PARSE["UdOpcodeTables.parseOptableXML()<br/>XML parsing"]
        TRIE["UdOpcodeTables.mkTrie()<br/>Trie construction"]
        GEN["UdItabGenerator<br/>C code generation"]
    end
    
    subgraph "Generated C Code"
        ITAB_C["libudis86/itab.c<br/>Lookup tables"]
        ITAB_H["libudis86/itab.h<br/>Enumerations & declarations"]
    end
    
    subgraph "Build Integration"
        MAKE["Makefile.am rules<br/>Build automation"]
        LIB["libudis86.so/a<br/>Compiled library"]
    end
    
    XML --> PARSE
    PARSE --> TRIE
    TRIE --> GEN
    GEN --> ITAB_C
    GEN --> ITAB_H
    MAKE --> GEN
    ITAB_C --> LIB
    ITAB_H --> LIB
```

Sources: [scripts/ud_opcode.py:578-622](), [scripts/ud_itab.py:333-364](), [libudis86/Makefile.am:42-45]()

## Core Data Structures

The pipeline operates on several key data structures that represent instructions and opcode tables at different stages of processing.

```mermaid
classDiagram
    class UdInsnDef {
        +mnemonic: str
        +prefixes: list
        +opcodes: list
        +operands: list
        +_cpuid: list
        +_opcexts: dict
        +lookupPrefix(pfx)
        +isDef64()
        +vendor: property
        +mode: property
        +osize: property
    }
    
    class UdOpcodeTable {
        +_typ: str
        +_entries: dict
        +size()
        +add(opc, obj)
        +lookup(opc)
        +entryAt(index)
        +setEntryAt(index, obj)
        +getOpcodeTyp(opc)
        +getOpcodeIdx(opc)
    }
    
    class UdOpcodeTables {
        +_tables: list
        +_insns: list
        +_mnemonics: dict
        +root: UdOpcodeTable
        +invalidInsn: UdInsnDef
        +newTable(typ)
        +mkTrie(opcodes, obj)
        +walk(tbl, opcodes)
        +map(tbl, opcodes, obj)
        +addInsnDef(insnDef)
        +parseOptableXML(xml)
    }
    
    class UdItabGenerator {
        +tables: UdOpcodeTables
        +_insnIndexMap: dict
        +_tableIndexMap: dict
        +OperandDict: dict
        +PrefixDict: dict
        +genOpcodeTable(table)
        +genInsnTable()
        +genMnemonicsList()
        +genItabC(filePath)
        +genItabH(filePath)
    }
    
    UdOpcodeTables --> UdOpcodeTable : contains
    UdOpcodeTables --> UdInsnDef : contains
    UdItabGenerator --> UdOpcodeTables : processes
```

Sources: [scripts/ud_opcode.py:35-74](), [scripts/ud_opcode.py:76-252](), [scripts/ud_opcode.py:254-576](), [scripts/ud_itab.py:30-219]()

## XML Processing Stage

The pipeline begins by parsing the XML instruction definitions into internal data structures using the `parseOptableXML` method.

| Component | Responsibility | Key Methods |
|-----------|----------------|-------------|
| `parseOptableXML` | Parse XML into instruction definitions | `minidom.parse()`, extract elements |
| `addInsnDef` | Process individual instruction definitions | Opcode canonicalization, extension handling |
| `addInsn` | Add instruction to trie structure | Opcode ordering, collision detection |

The XML parsing process extracts instruction elements and converts them into `UdInsnDef` objects with normalized opcode sequences and operand specifications.

```mermaid
flowchart TD
    XML["optable.xml"]
    
    subgraph "Parsing Process"
        MINIDOM["minidom.parse()<br/>XML DOM creation"]
        EXTRACT["Extract instruction nodes<br/>mnemonic, opcodes, operands"]
        NORMALIZE["Canonicalize opcodes<br/>Handle extensions"]
    end
    
    subgraph "Data Structures"
        INSNDEF["UdInsnDef objects<br/>Structured instruction data"]
        OPCEXTS["Opcode extensions<br/>/vex, /sse, /mod, etc."]
    end
    
    XML --> MINIDOM
    MINIDOM --> EXTRACT
    EXTRACT --> NORMALIZE
    NORMALIZE --> INSNDEF
    NORMALIZE --> OPCEXTS
```

Sources: [scripts/ud_opcode.py:578-622](), [scripts/ud_opcode.py:417-473](), [scripts/ud_opcode.py:375-415]()

## Trie Construction Stage

The core of the pipeline constructs a trie (prefix tree) structure that efficiently maps opcode sequences to instruction definitions. This trie becomes the foundation for the generated lookup tables.

### Trie Building Process

The `mkTrie` method recursively constructs trie branches by creating `UdOpcodeTable` objects for each opcode type and linking them together.

```mermaid
flowchart TD
    subgraph "Trie Construction"
        START["mkTrie(opcodes, insn)"]
        CHECK{"len(opcodes) == 0?"}
        RETURN["return insn"]
        NEWT["newTable(getOpcodeTyp(opc))"]
        ADD["tbl.add(opc, mkTrie(rest, insn))"]
        RECURSE["Recursive call"]
    end
    
    subgraph "Table Types"
        OPCTBL["'opctbl'<br/>256-entry main table"]
        SSE["'/sse'<br/>4-entry SSE prefix table"]
        REG["'/reg'<br/>8-entry register table"]
        MOD["'/mod'<br/>2-entry ModR/M table"]
        VEX["'/vex'<br/>16-entry VEX table"]
    end
    
    START --> CHECK
    CHECK -->|Yes| RETURN
    CHECK -->|No| NEWT
    NEWT --> ADD
    ADD --> RECURSE
    RECURSE --> START
    
    NEWT --> OPCTBL
    NEWT --> SSE
    NEWT --> REG
    NEWT --> MOD
    NEWT --> VEX
```

Sources: [scripts/ud_opcode.py:268-277](), [scripts/ud_opcode.py:152-167](), [scripts/ud_opcode.py:230-245]()

### Opcode Extension Mapping

The pipeline handles various opcode extensions through the `OpcExtMap` dictionary, which maps extension types to their numerical representations.

| Extension | Purpose | Mapping Function |
|-----------|---------|------------------|
| `/rm` | ModR/M register field | `int(v, 16)` |
| `/reg` | ModR/M reg field | `int(v, 16)` |
| `/mod` | ModR/M mod field | `0 if v == '!11' else 1` |
| `/sse` | SSE prefix encoding | `((int(v, 16) & 0xf) + 1) / 2` |
| `/vex` | VEX prefix encoding | `vex2idx(v)` |
| `/m` | Disassembly mode | `1 if v == '64' else 0` |
| `/vendor` | CPU vendor | `vendor2idx(v)` |

Sources: [scripts/ud_opcode.py:121-149](), [scripts/ud_opcode.py:88-117]()

## C Code Generation Stage

The `UdItabGenerator` class transforms the trie structure into optimized C code with lookup tables, instruction definitions, and enumeration constants.

### Generated Components

```mermaid
flowchart TD
    subgraph "UdItabGenerator Methods"
        GENTABLES["genOpcodeTables()<br/>Generate lookup tables"]
        GENINSNS["genInsnTable()<br/>Generate instruction entries"]
        GENMNEMS["genMnemonicsList()<br/>Generate mnemonic strings"]
        GENINDEX["genOpcodeTablesLookupIndex()<br/>Generate table metadata"]
    end
    
    subgraph "Generated C Code"
        TABLES["uint16_t ud_itab__N[]<br/>Opcode lookup tables"]
        INSNS["ud_itab_entry ud_itab[]<br/>Instruction definitions"]
        MNEMS["char* ud_mnemonics_str[]<br/>Mnemonic strings"]
        LOOKUP["ud_lookup_table_list[]<br/>Table metadata"]
    end
    
    subgraph "Generated Headers"
        ENUMS["enum ud_table_type<br/>Table type constants"]
        MNEMENUM["enum ud_mnemonic_code<br/>Mnemonic constants"]
        DECLS["Function declarations"]
    end
    
    GENTABLES --> TABLES
    GENINSNS --> INSNS
    GENMNEMS --> MNEMS
    GENINDEX --> LOOKUP
    
    GENTABLES --> ENUMS
    GENMNEMS --> MNEMENUM
    GENINDEX --> DECLS
```

Sources: [scripts/ud_itab.py:244-248](), [scripts/ud_itab.py:262-285](), [scripts/ud_itab.py:293-298](), [scripts/ud_itab.py:250-259]()

### Operand and Prefix Encoding

The generator uses dictionaries to map operand codes and prefixes to their C constant representations.

**Operand Dictionary Sample:**
```
"Eb"  : ["OP_E", "SZ_B"]     # ModR/M byte operand
"Gv"  : ["OP_G", "SZ_V"]     # General register, operand size
"Iv"  : ["OP_I", "SZ_V"]     # Immediate, operand size
"Jb"  : ["OP_J", "SZ_B"]     # Relative jump byte
```

**Prefix Dictionary Sample:**
```
"rep"   : "P_str"    # String repeat prefix
"rexw"  : "P_rexw"   # REX.W prefix
"vexl"  : "P_vexl"   # VEX.L prefix
"def64" : "P_def64"  # Default 64-bit operation
```

Sources: [scripts/ud_itab.py:32-176](), [scripts/ud_itab.py:181-196]()

## Build Integration

The build system integrates code generation through Makefile rules that automatically regenerate the C code when the XML definitions or Python scripts change.

### Makefile Dependencies

The build system defines explicit dependencies to ensure proper regeneration:

```makefile
itab.c itab.h: $(OPTABLE) \
               $(top_srcdir)/scripts/ud_itab.py \
               $(top_srcdir)/scripts/ud_opcode.py
	$(PYTHON) $(top_srcdir)/scripts/ud_itab.py $(OPTABLE) $(srcdir)
```

### Build Process Flow

```mermaid
flowchart TD
    subgraph "Source Files"
        XML["docs/x86/optable.xml"]
        PY1["scripts/ud_itab.py"]
        PY2["scripts/ud_opcode.py"]
    end
    
    subgraph "Build System"
        MAKE["Makefile.am rules"]
        PYTHON["Python interpreter"]
        CMD["ud_itab.py optable.xml libudis86/"]
    end
    
    subgraph "Generated Files"
        ITAB_C["libudis86/itab.c"]
        ITAB_H["libudis86/itab.h"]
    end
    
    subgraph "Compilation"
        GCC["C compiler"]
        LIB["libudis86.so/a"]
    end
    
    XML --> MAKE
    PY1 --> MAKE
    PY2 --> MAKE
    MAKE --> PYTHON
    PYTHON --> CMD
    CMD --> ITAB_C
    CMD --> ITAB_H
    ITAB_C --> GCC
    ITAB_H --> GCC
    GCC --> LIB
```

Sources: [libudis86/Makefile.am:42-45](), [libudis86/Makefile.am:30-32](), [scripts/ud_itab.py:368-377]()

## Generated Output Structure

The pipeline produces two main output files with specific responsibilities and interdependencies.

### itab.c Structure

| Section | Purpose | Generated By |
|---------|---------|--------------|
| Lookup Tables | `uint16_t ud_itab__N[]` arrays | `genOpcodeTable()` |
| Table Index | `ud_lookup_table_list[]` metadata | `genOpcodeTablesLookupIndex()` |
| Operand Macros | `#define O_operand` shortcuts | Operand dictionary processing |
| Instruction Table | `ud_itab_entry ud_itab[]` | `genInsnTable()` |
| Mnemonic Strings | `ud_mnemonics_str[]` | `genMnemonicsList()` |

### itab.h Structure

| Section | Purpose | Generated By |
|---------|---------|--------------|
| Table Types | `enum ud_table_type` | `UdOpcodeTable.getLabels()` |
| Mnemonics | `enum ud_mnemonic_code` | `getMnemonicsList()` |
| Declarations | External function declarations | Header generation logic |

The generated files are designed to be included in the main library build and provide all the lookup tables and constants needed for efficient instruction decoding at runtime.

Sources: [scripts/ud_itab.py:333-359](), [scripts/ud_itab.py:301-330](), [scripts/ud_itab.py:221-241]()

---

# Page: Command Line Tool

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [tests/Makefile.am](tests/Makefile.am)

</details>



This document covers the build configuration system for udis86, including dependency management, cross-platform support, and the orchestration of code generation and compilation processes. For information about the code generation pipeline that transforms XML definitions into C code, see [Code Generation Pipeline](#5.2). For details about test execution and validation, see [Testing Framework](#8).

## Overview

The udis86 build system uses GNU Autotools (autoconf/automake) to provide cross-platform compilation support and manage the complex dependencies between generated code, external tools, and multiple build targets. The system handles library compilation, command-line tool building, test execution, and documentation generation.

**Build Configuration Flow**
```mermaid
flowchart TD
    subgraph "Configuration Phase"
        AC["configure.ac<br/>Build Configuration"]
        M4["m4/ macros<br/>AX_* custom macros"]
        CFG["./configure<br/>Generated configure script"]
        
        AC --> CFG
        M4 --> CFG
    end
    
    subgraph "Dependency Detection"
        PYTHON_CHECK["AX_WITH_PYTHON<br/>Python detection"]
        YASM_CHECK["AX_PROG_YASM_VERSION<br/>YASM >= 1.2.0"]
        SPHINX_CHECK["AX_PROG_SPHINX<br/>Sphinx >= 1.1.3"]
        
        CFG --> PYTHON_CHECK
        CFG --> YASM_CHECK
        CFG --> SPHINX_CHECK
    end
    
    subgraph "Generated Makefiles"
        MAIN_MK["Makefile<br/>Top-level orchestration"]
        SCRIPTS_MK["scripts/Makefile<br/>Code generation"]
        LIB_MK["libudis86/Makefile<br/>Library build"]
        CLI_MK["udcli/Makefile<br/>Tool build"]
        TEST_MK["tests/Makefile<br/>Test execution"]
        
        PYTHON_CHECK --> SCRIPTS_MK
        SCRIPTS_MK --> LIB_MK
        LIB_MK --> CLI_MK
        LIB_MK --> TEST_MK
        MAIN_MK --> SCRIPTS_MK
        MAIN_MK --> LIB_MK
        MAIN_MK --> CLI_MK
        MAIN_MK --> TEST_MK
    end
```

Sources: [configure.ac:1-84](), [Makefile.am:1-39]()

## Configuration System

The build configuration is managed through `configure.ac`, which defines package metadata, detects build environment capabilities, and generates appropriate Makefiles for the target platform.

### Package Definition and Metadata

The configuration begins with package identification and version management:

```
AC_INIT([udis86], [1.7.2], [vivek.mt@gmail.com])
```

The system uses autoconf 2.60 or higher and configures several build directories and macro locations for consistent builds across platforms.

Sources: [configure.ac:4-8]()

### Platform Detection and Support

The build system detects the target operating system and applies platform-specific configuration:

**Platform Detection Logic**
```mermaid
flowchart LR
    subgraph "Host Detection"
        CANONICAL["AC_CANONICAL_HOST<br/>Platform detection"]
        HOST_OS["host_os variable<br/>Operating system type"]
        
        CANONICAL --> HOST_OS
    end
    
    subgraph "Windows Support"
        MINGW_CHECK["mingw32* pattern match"]
        TARGET_OS["TARGET_OS=windows"]
        WIN32_DLL["AC_LIBTOOL_WIN32_DLL<br/>DLL build support"]
        
        HOST_OS --> MINGW_CHECK
        MINGW_CHECK --> TARGET_OS
        MINGW_CHECK --> WIN32_DLL
    end
    
    subgraph "Automake Conditionals"
        TARGET_WINDOWS["AM_CONDITIONAL<br/>TARGET_WINDOWS"]
        
        TARGET_OS --> TARGET_WINDOWS
    end
```

The `TARGET_WINDOWS` conditional is used throughout the build system to enable Windows-specific build rules and DLL generation support.

Sources: [configure.ac:20-31](), [configure.ac:41]()

### Compiler Configuration

The system configures the C compiler with appropriate flags and enables libtool for shared library support:

- Enables GNU compiler warnings with `-Wall` for gcc
- Configures libtool for shared library building
- Disables static library generation by default
- Enables automake silent rules for cleaner build output

Sources: [configure.ac:43-51]()

## Dependency Management

The build system uses custom autoconf macros to detect and validate external tool dependencies required for different aspects of the build process.

### Required Dependencies

**Python Detection and Validation**
```mermaid
flowchart TD
    subgraph "Python Requirement"
        PYTHON_MACRO["AX_WITH_PYTHON<br/>Python detection macro"]
        PYTHON_VAR["PYTHON variable<br/>Path to python binary"]
        PYTHON_ERROR["AC_MSG_ERROR<br/>Build failure if not found"]
        
        PYTHON_MACRO --> PYTHON_VAR
        PYTHON_VAR --> PYTHON_ERROR
    end
    
    subgraph "Usage in Build"
        SCRIPTS_BUILD["scripts/Makefile<br/>Code generation rules"]
        OPRGEN["tests/oprgen.py<br/>Test generation"]
        
        PYTHON_VAR --> SCRIPTS_BUILD
        PYTHON_VAR --> OPRGEN
    end
```

Python is a hard requirement because the code generation system depends on Python scripts to transform XML instruction definitions into C lookup tables.

Sources: [configure.ac:54-57]()

### Optional Dependencies

**YASM Assembler Detection**
The build system checks for YASM version 1.2.0 or higher for assembly test validation:

```
AX_PROG_YASM_VERSION([1.2.0],[ac_have_yasm_version=1],[])
AM_CONDITIONAL(HAVE_YASM, [test -n "$ac_have_yasm_version"])
```

When YASM is available, the test system can assemble test cases and validate disassembly output. Without YASM, tests run with reduced coverage.

**Sphinx Documentation Generator**
Sphinx version 1.1.3 or higher is detected for documentation building:

```
AX_PROG_SPHINX([1.1.3],[ac_have_sphinx_version=1],[])
AM_CONDITIONAL(HAVE_SPHINX_DOC, [test -n "$ac_have_sphinx_version"])
```

Sources: [configure.ac:59-67]()

## Build Orchestration

The top-level Makefile coordinates building across multiple subdirectories with proper dependency ordering.

### Subdirectory Build Order

**Build Dependency Chain**
```mermaid
flowchart TD
    subgraph "Build Phases"
        SCRIPTS["scripts/<br/>XML to C generation"]
        LIBUDIS86["libudis86/<br/>Core library build"]
        UDCLI["udcli/<br/>Command-line tool"]
        TESTS["tests/<br/>Test execution"]
        DOCS["docs/<br/>Documentation"]
    end
    
    subgraph "Dependencies"
        SCRIPTS --> LIBUDIS86
        LIBUDIS86 --> UDCLI
        LIBUDIS86 --> TESTS
    end
    
    subgraph "Parallel Builds"
        LIBUDIS86 -.-> DOCS
    end
```

The build order ensures that:
1. Code generation happens first to create required C files
2. The core library builds with generated files
3. Command-line tool and tests build against the library
4. Documentation can build independently

Sources: [Makefile.am:3](), [Makefile.am:27-32]()

### Generated File Management

The build system includes comprehensive cleanup rules for different maintenance scenarios:

| Cleanup Level | Files Removed | Purpose |
|---------------|---------------|---------|
| `clean` | Build artifacts (*.o, *.la) | Normal cleanup |
| `distclean` | + configured files | Prepare for distribution |
| `maintainerclean` | + generated autotools files | Full reset to source state |

The `MAINTAINERCLEANFILES` variable lists all autotools-generated files that should be removed during maintainer cleanup.

Sources: [Makefile.am:5-20](), [Makefile.am:35-38]()

## Test System Integration

The test build system integrates multiple testing approaches and handles conditional compilation based on available tools.

### Test Program Compilation

**Test Executable Build**
```mermaid
flowchart LR
    subgraph "Test Programs"
        SYMRESOLVE["symresolve<br/>Symbol resolution test"]
        LIBCHECK["libcheck<br/>Library validation test"]
    end
    
    subgraph "Build Configuration"
        SOURCES["*.c source files"]
        LDADD["libudis86.la linkage"]
        CFLAGS["Include paths"]
        
        SOURCES --> SYMRESOLVE
        SOURCES --> LIBCHECK
        LDADD --> SYMRESOLVE
        LDADD --> LIBCHECK
        CFLAGS --> SYMRESOLVE
        CFLAGS --> LIBCHECK
    end
```

Both test programs link against the main udis86 library and include the library headers for API access.

### Conditional Test Execution

The test system adapts to available tools:

```makefile
if HAVE_YASM
tests: difftest test-sym-resolver test-libcheck
else
tests: warn_no_yasm test-sym-resolver test-libcheck
endif
```

When YASM is not available, the system displays a warning about reduced test coverage but continues with available tests.

Sources: [tests/Makefile.am:4-15](), [tests/Makefile.am:31-35]()

### Test Generation Pipeline

**Assembly Test Generation Flow**
```mermaid
flowchart TD
    subgraph "Test Generation"
        OPRGEN_PY["oprgen.py<br/>Test case generator"]
        OPTABLE_XML["optable.xml<br/>Instruction definitions"]
        SEED["SEED=1984<br/>Deterministic generation"]
        
        OPTABLE_XML --> OPRGEN_PY
        SEED --> OPRGEN_PY
    end
    
    subgraph "Architecture-Specific Tests"
        ASM_16["_results/asm/16/<br/>16-bit test cases"]
        ASM_32["_results/asm/32/<br/>32-bit test cases"]
        ASM_64["_results/asm/64/<br/>64-bit test cases"]
        
        OPRGEN_PY --> ASM_16
        OPRGEN_PY --> ASM_32
        OPRGEN_PY --> ASM_64
    end
    
    subgraph "Test Execution"
        DIFFTEST_SH["difftest.sh<br/>Validation script"]
        
        ASM_16 --> DIFFTEST_SH
        ASM_32 --> DIFFTEST_SH
        ASM_64 --> DIFFTEST_SH
    end
```

The test generation uses a fixed seed for reproducible test cases and generates architecture-specific assembly tests that exercise different instruction encodings and operand combinations.

Sources: [tests/Makefile.am:52-68](), [tests/Makefile.am:37]()

## Installation and Distribution

The build system provides installation and distribution validation through specialized targets that verify the built library can be properly installed and used by external applications.

### Installation Validation

The `installcheck-local` target compiles a test program against the installed library to verify correct installation:

```makefile
installcheck-local:
	@$(CC) $(srcdir)/installcheck.c -o installcheck.bin -I$(includedir) -L$(libdir) -ludis86
	@echo "$@: passed"
```

This ensures that header files are installed in the correct location and the library can be linked by external applications.

Sources: [tests/Makefile.am:82-84]()

---

# Page: Configuration and Dependencies

# Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [libudis86/Makefile.am](libudis86/Makefile.am)
- [scripts/Makefile.am](scripts/Makefile.am)
- [tests/Makefile.am](tests/Makefile.am)

</details>



This page documents the build configuration system for udis86, including dependency detection, platform-specific settings, and the autotools-based build infrastructure. It covers the `configure.ac` script, external tool requirements, and how configuration variables flow through the build system.

For information about the cross-platform build files and Visual Studio support, see [Cross-Platform Support](#7.2). For details about the testing infrastructure that depends on these configuration settings, see [Test Infrastructure](#8.1).

## Build Configuration Overview

The udis86 build system uses GNU autotools to detect dependencies, configure platform-specific settings, and generate makefiles. The configuration process determines which optional features can be enabled based on available tools.

**Configuration and Dependency Flow**
```mermaid
flowchart TD
    configure_ac["configure.ac<br/>Main configuration script"]
    m4_macros["m4/ directory<br/>Custom autoconf macros"]
    
    configure_ac --> python_detect["AX_WITH_PYTHON<br/>Python detection"]
    configure_ac --> yasm_detect["AX_PROG_YASM_VERSION<br/>YASM detection (>=1.2.0)"]
    configure_ac --> sphinx_detect["AX_PROG_SPHINX<br/>Sphinx detection (>=1.1.3)"]
    configure_ac --> platform_detect["AC_CANONICAL_HOST<br/>Platform detection"]
    
    python_detect --> python_required["Python required<br/>Code generation fails without it"]
    yasm_detect --> yasm_conditional["HAVE_YASM conditional<br/>Controls test execution"]
    sphinx_detect --> sphinx_conditional["HAVE_SPHINX_DOC conditional<br/>Controls documentation build"]
    platform_detect --> windows_conditional["TARGET_WINDOWS conditional<br/>Windows-specific build rules"]
    
    python_required --> code_generation["scripts/ud_itab.py<br/>Table generation"]
    yasm_conditional --> test_execution["tests/difftest.sh<br/>Assembly testing"]
    sphinx_conditional --> doc_build["docs/manual/<br/>Documentation generation"]
    windows_conditional --> dll_build["libudis86.dll<br/>Windows library"]
    
    code_generation --> built_sources["BUILT_SOURCES<br/>itab.c, itab.h"]
    built_sources --> library_build["libudis86.la<br/>Core library"]
```

Sources: [configure.ac:1-84]()

## Required Dependencies

### Python Interpreter

Python is mandatory for the build process as it runs the code generation scripts that convert XML instruction definitions into C lookup tables.

| Component | Requirement | Detection Method | Usage |
|-----------|-------------|------------------|-------|
| Python | Any version | `AX_WITH_PYTHON` macro | Runs `ud_itab.py` and `ud_opcode.py` |

The configuration script enforces this requirement and fails if Python is not found:

```bash
# Configuration fails with error if Python not detected
if test "x$PYTHON" = "x"; then
    AC_MSG_ERROR([Python not found. Use --with-python to specify path to python binary])
fi
```

Sources: [configure.ac:53-57]()

### C Compiler and Build Tools

The standard autotools detection handles C compiler requirements:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| C Compiler | Compiles library and tools | `AC_PROG_CC` with `-Wall` for GCC |
| Libtool | Builds shared/static libraries | `AC_PROG_LIBTOOL` with Windows DLL support |
| Make | Executes build rules | `AM_INIT_AUTOMAKE` with silent rules |

Sources: [configure.ac:43-51]()

## Optional Dependencies

### YASM Assembler

YASM is required for comprehensive testing but not for basic library functionality. When available, it enables assembly validation tests.

| Component | Version | Detection | Impact |
|-----------|---------|-----------|---------|
| YASM | >= 1.2.0 | `AX_PROG_YASM_VERSION` | Enables `difftest` target |

The build system adapts based on YASM availability:

```makefile
# Conditional test execution based on YASM presence
if HAVE_YASM
tests: difftest test-sym-resolver test-libcheck
else
tests: warn_no_yasm test-sym-resolver test-libcheck
endif
```

Sources: [configure.ac:59-62](), [tests/Makefile.am:31-35]()

### Sphinx Documentation Generator

Sphinx enables building comprehensive documentation from reStructuredText sources.

| Component | Version | Detection | Impact |
|-----------|---------|-----------|---------|
| Sphinx | >= 1.1.3 | `AX_PROG_SPHINX` | Enables documentation build |

Sources: [configure.ac:64-67]()

## Platform-Specific Configuration

The build system detects the host platform and applies appropriate settings, particularly for Windows builds using MinGW.

**Platform Detection and Configuration**
```mermaid
flowchart LR
    canonical_host["AC_CANONICAL_HOST<br/>Platform detection"]
    
    canonical_host --> mingw_check["host_os = mingw32*<br/>Windows detection"]
    canonical_host --> other_platforms["Other platforms<br/>Default settings"]
    
    mingw_check --> windows_settings["TARGET_OS=windows<br/>AC_LIBTOOL_WIN32_DLL"]
    other_platforms --> unix_settings["Standard Unix build"]
    
    windows_settings --> dll_flags["libudis86_la_LDFLAGS<br/>-no-undefined -version-info"]
    unix_settings --> standard_flags["Standard library flags"]
    
    dll_flags --> windows_lib["libudis86.dll<br/>Windows shared library"]
    standard_flags --> unix_lib["libudis86.so<br/>Unix shared library"]
```

The Windows-specific configuration ensures proper DLL generation:

```autoconf
case "$host_os" in
    mingw32* )
        TARGET_OS=windows
        AC_LIBTOOL_WIN32_DLL
        ;;
esac
```

Sources: [configure.ac:24-31](), [configure.ac:41]()

## Configuration Variables and Substitutions

The configuration process sets variables that are substituted into makefiles and scripts throughout the build system.

| Variable | Source | Substituted Into | Purpose |
|----------|--------|------------------|---------|
| `@PYTHON@` | `AX_WITH_PYTHON` | `libudis86/Makefile.am`, `tests/Makefile.am` | Code generation scripts |
| `@YASM@` | `AX_WITH_PROG(YASM,yasm)` | `tests/Makefile.am` | Assembly testing |
| `@SPHINX_BUILD@` | `AX_WITH_PROG(SPHINX_BUILD,sphinx-build)` | Documentation makefiles | Documentation generation |
| `@top_srcdir@` | Autotools | All makefiles | Source directory paths |

**Variable Flow Through Build System**
```mermaid
flowchart TD
    configure_script["configure script<br/>Runtime configuration"]
    
    configure_script --> python_var["PYTHON variable<br/>@PYTHON@ substitution"]
    configure_script --> yasm_var["YASM variable<br/>@YASM@ substitution"] 
    configure_script --> paths["Path variables<br/>@top_srcdir@, @builddir@"]
    
    python_var --> itab_generation["libudis86/Makefile.am:45<br/>$(PYTHON) $(top_srcdir)/scripts/ud_itab.py"]
    python_var --> test_generation["tests/Makefile.am:55<br/>PYTHONPATH=$(top_srcdir)/scripts $(PYTHON)"]
    
    yasm_var --> test_makefile["tests/Makefile.am:20<br/>YASM = @YASM@"]
    
    paths --> optable_path["libudis86/Makefile.am:6<br/>OPTABLE = @top_srcdir@/docs/x86/optable.xml"]
    paths --> script_paths["tests/Makefile.am:22<br/>TESTDIS = $(top_builddir)/udcli/udcli"]
```

Sources: [configure.ac:71-81](), [libudis86/Makefile.am:5-6](), [tests/Makefile.am:20-22]()

## Generated Configuration Files

The configuration process generates multiple makefiles and scripts that coordinate the build:

| Generated File | Purpose | Key Dependencies |
|----------------|---------|------------------|
| `Makefile` | Root makefile | All subdirectory targets |
| `scripts/Makefile` | Code generation rules | Python, XML optable |
| `libudis86/Makefile` | Library build | Python, generated tables |
| `udcli/Makefile` | CLI tool build | Built library |
| `tests/Makefile` | Test execution | YASM, Python, built tools |
| `tests/difftest.sh` | Test script | YASM, udcli binary |

The dependency chain ensures proper build ordering - code generation must complete before library compilation, and tools must be built before testing.

Sources: [configure.ac:71-81](), [tests/Makefile.am:18]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BuildVS2010/libudis86.vcxproj](BuildVS2010/libudis86.vcxproj)
- [BuildVS2010/libudis86.vcxproj.filters](BuildVS2010/libudis86.vcxproj.filters)
- [configure.ac](configure.ac)
- [tests/Makefile.am](tests/Makefile.am)

</details>



This document covers the cross-platform build infrastructure and platform-specific considerations for udis86. The library is designed to build and run on multiple operating systems and architectures, with primary support for Unix-like systems and Windows.

For information about build configuration and external dependencies, see [Configuration and Dependencies](#7.1).

## Platform Support Overview

udis86 provides cross-platform support through two primary build systems:

| Platform | Build System | Architecture Support |
|----------|--------------|---------------------|
| Unix/Linux/macOS | Autotools (configure/make) | x86, x86-64 |
| Windows | Visual Studio Projects | Win32, x64 |
| Windows | MinGW/MSYS | x86, x86-64 |

The library core is written in portable C code with minimal platform-specific dependencies, making it suitable for embedded and cross-compilation scenarios.

Sources: [configure.ac:1-84](), [BuildVS2010/libudis86.vcxproj:1-294]()

## Unix-like Systems Build Support

The primary build system uses GNU Autotools for maximum portability across Unix-like platforms:

```mermaid
graph TB
    subgraph "Platform Detection"
        HOST[AC_CANONICAL_HOST] --> HOSTDET["Host OS Detection"]
        HOSTDET --> MINGW["mingw32* check"]
        HOSTDET --> UNIX["Unix-like systems"]
    end
    
    subgraph "Configuration"
        MINGW --> WINCONF["TARGET_OS=windows<br/>AC_LIBTOOL_WIN32_DLL"]
        UNIX --> UNIXCONF["Standard autotools<br/>configuration"]
    end
    
    subgraph "Build Outputs"
        WINCONF --> WINDLL["Windows DLL support"]
        UNIXCONF --> UNIXLIB["Shared/static libraries"]
    end
    
    subgraph "Automake Conditionals"
        WINCONF --> AMWIN["AM_CONDITIONAL<br/>TARGET_WINDOWS"]
        UNIXCONF --> AMUNIX["Standard AM rules"]
    end
```

Platform Detection and Configuration

The configure script automatically detects the target platform and applies appropriate settings:

- **Host detection**: Uses `AC_CANONICAL_HOST` to identify the build environment
- **Windows detection**: Special handling for `mingw32*` environments  
- **DLL support**: Enables `AC_LIBTOOL_WIN32_DLL` for Windows builds
- **Conditional compilation**: Sets `TARGET_WINDOWS` automake conditional

Sources: [configure.ac:20-41]()

## Windows Build System

Windows builds are supported through Visual Studio project files that provide native Windows development experience:

```mermaid
graph TB
    subgraph "VS2010 Project Structure"
        PROJ["libudis86.vcxproj"] --> CONFIGS["Build Configurations"]
        PROJ --> PLATFORMS["Target Platforms"]
        PROJ --> SOURCES["Source File Organization"]
    end
    
    subgraph "Build Configurations"
        CONFIGS --> DEBUG["Debug<br/>Debug-DLL"]
        CONFIGS --> RELEASE["Release<br/>Release-DLL"]
    end
    
    subgraph "Target Platforms"
        PLATFORMS --> WIN32["Win32 (x86)"]
        PLATFORMS --> X64["x64"]
    end
    
    subgraph "Output Types"
        DEBUG --> STATICLIB["Static Libraries<br/>(.lib)"]
        DEBUG --> DYNAMICLIB["Dynamic Libraries<br/>(.dll)"]
        RELEASE --> STATICLIB
        RELEASE --> DYNAMICLIB
    end
    
    subgraph "File Organization"
        SOURCES --> COREFILES["Core libudis86 sources"]
        SOURCES --> GENFILES["Generated files<br/>(itab.c/itab.h)"]
        SOURCES --> HEADERS["Header files"]
    end
```

Visual Studio Configuration Matrix

The Visual Studio project supports multiple build configurations:

| Configuration | Platform | Output Type | Output Directory |
|---------------|----------|-------------|------------------|
| Debug | Win32 | Static Library | `Build/Lib/Debug/x86/` |
| Debug-DLL | Win32 | Dynamic Library | `Build/Bin/Debug/x86/` |
| Release | Win32 | Static Library | `Build/Lib/x86/` |
| Release-DLL | Win32 | Dynamic Library | `Build/Bin/x86/` |
| Debug | x64 | Static Library | `Build/Lib/Debug/x64/` |
| Debug-DLL | x64 | Dynamic Library | `Build/Bin/Debug/x64/` |
| Release | x64 | Static Library | `Build/Lib/x64/` |
| Release-DLL | x64 | Dynamic Library | `Build/Bin/x64/` |

Sources: [BuildVS2010/libudis86.vcxproj:3-150]()

## Architecture Support

Both build systems support multiple target architectures with appropriate compiler and linker settings:

```mermaid
graph LR
    subgraph "Source Code"
        CORE["Core C Sources<br/>decode.c, udis86.c<br/>syn*.c"]
        GEN["Generated Tables<br/>itab.c, itab.h"]
        HEADERS["Headers<br/>types.h, extern.h"]
    end
    
    subgraph "32-bit Builds"
        CORE --> WIN32["Win32 (Visual Studio)"]
        CORE --> I386["i386 (Unix)"]
        GEN --> WIN32
        GEN --> I386
    end
    
    subgraph "64-bit Builds"  
        CORE --> X64["x64 (Visual Studio)"]
        CORE --> X86_64["x86_64 (Unix)"]
        GEN --> X64
        GEN --> X86_64
    end
    
    subgraph "Output Libraries"
        WIN32 --> WIN32LIB["libudis86.lib/.dll"]
        I386 --> UNIXLIB32["libudis86.so/.a"]
        X64 --> WIN64LIB["libudis86.lib/.dll"]
        X86_64 --> UNIXLIB64["libudis86.so/.a"]
    end
```

Architecture-Specific Considerations

The library handles architecture differences through:

- **Portable C code**: Core disassembly logic is architecture-neutral
- **Generated tables**: Instruction tables work across all supported architectures  
- **Compiler flags**: Architecture-specific optimization and ABI settings
- **Testing**: Platform-specific test execution with architecture validation

Sources: [BuildVS2010/libudis86.vcxproj:4-35](), [configure.ac:43-51]()

## Platform-Specific Build Features

### Windows-Specific Features

The Windows build system includes several platform-specific optimizations:

- **DLL export handling**: Proper `LIBUDIS86_EXPORTS` preprocessor definitions
- **Unicode support**: `CharacterSet=Unicode` for all configurations
- **Optimization levels**: `MaxSpeed` optimization for release builds with function-level linking
- **Debug support**: Full debug information generation for all build types

### Unix-Specific Features

The autotools build system provides Unix-standard features:

- **Shared library versioning**: Proper libtool versioning for library management
- **Installation paths**: Standard GNU directory layout support
- **Compiler detection**: Automatic GCC optimization flag detection (`-Wall`)
- **Cross-compilation**: Support for cross-compilation through autotools

Sources: [BuildVS2010/libudis86.vcxproj:151-274](), [configure.ac:48-51]()

## Testing Cross-Platform Compatibility

The test infrastructure accommodates platform differences while maintaining consistent validation:

```mermaid
graph TB
    subgraph "Test Platform Detection"
        MAKETEST["tests/Makefile.am"] --> YASM_CHECK["HAVE_YASM conditional"]
        MAKETEST --> PYTHON_CHECK["Python availability"]
    end
    
    subgraph "Cross-Platform Test Execution"
        YASM_CHECK --> FULL_TESTS["Full assembly tests<br/>(with YASM)"]
        YASM_CHECK --> LIMITED_TESTS["Limited tests<br/>(without YASM)"]
        PYTHON_CHECK --> OPRGEN["oprgen.py test generation"]
    end
    
    subgraph "Platform-Specific Outputs"
        FULL_TESTS --> DIFFTEST["difftest.sh validation"]
        LIMITED_TESTS --> LIBCHECK["libcheck validation"]
        OPRGEN --> ASM_TESTS["Architecture-specific<br/>assembly tests"]
    end
```

Test System Platform Adaptations

The testing framework handles platform differences through:

- **Tool availability**: Graceful degradation when YASM is not available
- **Python compatibility**: Cross-platform Python script execution
- **Shell scripts**: Platform-appropriate test execution scripts
- **Path handling**: Proper path separator and executable handling

Sources: [tests/Makefile.am:31-78]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/manual/libudis86.rst](docs/manual/libudis86.rst)
- [tests/difftest.sh.in](tests/difftest.sh.in)
- [tests/libcheck.c](tests/libcheck.c)

</details>



The udis86 testing framework provides comprehensive validation of the disassembler library through multiple testing approaches: unit tests for library functionality, assembly validation tests that verify disassembly accuracy against reference outputs, and automated test generation from instruction definitions. This system ensures correctness across different x86 architectures (16/32/64-bit) and vendor-specific instruction sets.

For information about the specific test infrastructure scripts and execution flow, see [Test Infrastructure](#8.1). For details about the unit test implementation and library validation, see [Unit and Integration Tests](#8.2). For information about the assembly test files and architecture-specific validation, see [Assembly Test Suite](#8.3).

## Testing Architecture Overview

The testing framework consists of three primary components that work together to validate udis86's functionality across different dimensions:

```mermaid
graph TB
    subgraph "Test Generation"
        XML[docs/x86/optable.xml]
        OPRGEN[tests/oprgen.py]
        XML --> OPRGEN
    end
    
    subgraph "Unit Testing"
        LIBCHECK[tests/libcheck.c]
        TEST_DIS[tests/test_dis]
        SYM_RESOLVER[tests/sym_resolver]
        OVRRUN[tests/ovrrun]
    end
    
    subgraph "Assembly Validation Testing"
        DIFFTEST[tests/difftest.sh]
        ASM_16[tests/asm/16/]
        ASM_32[tests/asm/32/]
        ASM_64[tests/asm/64/]
        REF_FILES[".ref and .Sref files"]
    end
    
    subgraph "Test Execution Tools"
        YASM[yasm assembler]
        UDCLI[udcli disassembler]
        RESULTS[tests/_results/]
    end
    
    subgraph "Core Library"
        LIBUDIS86[libudis86]
    end
    
    OPRGEN --> ASM_16
    OPRGEN --> ASM_32
    OPRGEN --> ASM_64
    
    LIBCHECK --> LIBUDIS86
    TEST_DIS --> LIBUDIS86
    SYM_RESOLVER --> LIBUDIS86
    OVRRUN --> LIBUDIS86
    
    DIFFTEST --> YASM
    DIFFTEST --> UDCLI
    YASM --> UDCLI
    UDCLI --> RESULTS
    
    ASM_16 --> DIFFTEST
    ASM_32 --> DIFFTEST
    ASM_64 --> DIFFTEST
    REF_FILES --> DIFFTEST
    
    UDCLI --> LIBUDIS86
```

Sources: [tests/libcheck.c:1-233](), [tests/difftest.sh.in:1-145](), [.gitignore:27-38]()

## Test Data Flow

The testing process follows a systematic flow from instruction definitions through code generation, assembly, disassembly, and validation:

```mermaid
flowchart LR
    subgraph "Source Definitions"
        A[optable.xml<br/>"Instruction definitions"]
    end
    
    subgraph "Test Generation"
        B[oprgen.py<br/>"Assembly test generator"]
        C[".asm files<br/>Generated test cases"]
    end
    
    subgraph "Assembly Pipeline"
        D[yasm<br/>"YASM assembler"]
        E[".bin files<br/>Binary executables"]
    end
    
    subgraph "Disassembly Pipeline"
        F[udcli<br/>"udis86 CLI tool"]
        G[".out files<br/>Disassembly output"]
    end
    
    subgraph "Validation"
        H[".ref/.Sref files<br/>Reference outputs"]
        I[diff<br/>"Comparison tool"]
        J["PASS/FAIL results"]
    end
    
    subgraph "Unit Testing"
        K[libcheck.c<br/>"Unit test framework"]
        L[test execution<br/>"Direct library calls"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> I
    H --> I
    I --> J
    
    K --> L
    L --> J
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
    style J fill:#e6ffe6
```

Sources: [tests/difftest.sh.in:88-103](), [tests/libcheck.c:95-175]()

## Test Framework Components

### Unit Test Framework

The unit testing system is implemented in `libcheck.c` and provides a custom testing framework with macros for test case definition and assertion checking:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `TEST_DECL(name)` | Declares a test case name | Test identification |
| `TEST_CHECK(cond)` | Validates boolean conditions | Basic assertions |
| `TEST_CHECK_INT(expr, val)` | Validates integer equality | Numeric comparisons |
| `TEST_CHECK_OP_REG(o, n, r)` | Validates operand registers | Instruction validation |

The framework tracks test execution through global counters:
- `testcase_check_count` - Total number of checks executed
- `testcase_check_fails` - Number of failed checks

Sources: [tests/libcheck.c:30-75]()

### Assembly Diff Testing System

The `difftest.sh` script provides automated assembly validation testing across multiple architectures and vendors:

```mermaid
graph TB
    subgraph "Test Configuration"
        MODES["16/32/64-bit modes"]
        VENDORS["amd/intel/any vendors"]
        ORG_OPTS["org directives"]
    end
    
    subgraph "Test Execution Functions"
        FOR_EACH_ASM["for_each_asm()"]
        DIFF_TEST["diff_test()"]
        UPDATE_REF["update_ref()"]
        ASM_ORG["asm_org()"]
        VENDOR_OPT["vendor_opt()"]
        ORG_OPT["org_opt()"]
    end
    
    subgraph "File Processing"
        ASM_FILES[".asm source files"]
        BIN_FILES[".bin assembled files"]
        OUT_FILES[".out disassembly files"]
        REF_FILES[".ref/.Sref reference files"]
        DIFF_LOGS[".diff.log comparison results"]
    end
    
    MODES --> FOR_EACH_ASM
    VENDORS --> FOR_EACH_ASM
    FOR_EACH_ASM --> DIFF_TEST
    FOR_EACH_ASM --> UPDATE_REF
    
    DIFF_TEST --> ASM_ORG
    DIFF_TEST --> VENDOR_OPT
    DIFF_TEST --> ORG_OPT
    
    ASM_FILES --> DIFF_TEST
    DIFF_TEST --> BIN_FILES
    BIN_FILES --> OUT_FILES
    OUT_FILES --> REF_FILES
    REF_FILES --> DIFF_LOGS
```

Sources: [tests/difftest.sh.in:106-137](), [tests/difftest.sh.in:79-103]()

### Test Directory Structure

The testing system organizes test files in a hierarchical directory structure that maps to different x86 architectures and vendors:

| Directory Path | Contents | Purpose |
|----------------|----------|---------|
| `tests/asm/16/` | 16-bit assembly tests | Real mode validation |
| `tests/asm/32/` | 32-bit assembly tests | Protected mode validation |
| `tests/asm/64/` | 64-bit assembly tests | Long mode validation |
| `tests/asm/{mode}/amd/` | AMD-specific tests | Vendor-specific instructions |
| `tests/asm/{mode}/intel/` | Intel-specific tests | Vendor-specific instructions |
| `tests/_results/` | Test output files | Generated during test execution |

Sources: [tests/difftest.sh.in:110-118](), [.gitignore:33-35]()

## Test Execution Flow

The testing framework supports both automated batch testing and individual test case execution:

### Batch Test Execution

The `for_each_asm` function iterates through all test combinations:

1. **Mode Iteration**: Tests each architecture (16, 32, 64-bit)
2. **Vendor Iteration**: Tests each vendor configuration (amd, intel, any)
3. **File Discovery**: Finds all `.asm` files in relevant directories
4. **Test Execution**: Runs either `diff_test` or `update_ref` on each file

### Individual Test Validation

The `diff_test` function performs the complete validation cycle:

1. **Assembly**: Uses `yasm` to convert `.asm` to `.bin`
2. **Disassembly**: Uses `udcli` to convert `.bin` to `.out`
3. **Comparison**: Uses `diff` to compare `.out` with reference files
4. **Reporting**: Generates pass/fail results and difference logs

Sources: [tests/difftest.sh.in:79-103](), [tests/difftest.sh.in:106-137]()

## Integration with Build System

The testing framework integrates with the autotools build system through template processing and dependency management:

- **Template Processing**: `difftest.sh.in` is processed by autoconf to generate `difftest.sh`
- **Tool Detection**: Configure script detects required tools (`yasm`, `python`)
- **Path Configuration**: Build paths are substituted into test scripts
- **Dependency Tracking**: Test execution depends on successful library and tool builds

The `.gitignore` configuration excludes generated test artifacts while preserving source test files and reference outputs.

Sources: [tests/difftest.sh.in:27-31](), [.gitignore:27-38]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/x86/optable.xml](docs/x86/optable.xml)
- [tests/difftest.sh.in](tests/difftest.sh.in)
- [tests/oprgen.py](tests/oprgen.py)

</details>



## Purpose and Scope

The test infrastructure validates the correctness of udis86's disassembly engine by generating comprehensive assembly test cases, assembling them to binary form, disassembling with udis86, and comparing outputs against reference files. This system ensures that udis86 correctly handles the full range of x86 instruction encodings across different processor modes and vendor extensions.

For information about the instruction definition system that provides the foundation for test generation, see [XML Instruction Format](#5.1). For details about the udcli command-line tool used in testing, see [Command Line Tool](#6).

## Test Execution Architecture

The test infrastructure consists of three main components: test generation, binary assembly, and differential validation.

```mermaid
graph TB
    subgraph "Test Generation"
        XML["docs/x86/optable.xml<br/>Instruction Definitions"]
        OPRGEN["tests/oprgen.py<br/>UdTestGenerator"]
        GENASM["Generated .asm Files<br/>tests/asm/{16,32,64}/"]
    end
    
    subgraph "Binary Assembly"
        YASM["YASM Assembler<br/>External Tool"]
        BINFILES["Binary Files<br/>.bin outputs"]
    end
    
    subgraph "Disassembly & Validation"
        UDCLI["udcli Tool<br/>udcli/udcli"]
        OUTFILES[".out Files<br/>Disassembly Output"]
        REFFILES[".ref/.Sref Files<br/>Reference Output"]
        DIFFTEST["tests/difftest.sh<br/>Differential Testing"]
    end
    
    XML --> OPRGEN
    OPRGEN --> GENASM
    GENASM --> YASM
    YASM --> BINFILES
    BINFILES --> UDCLI
    UDCLI --> OUTFILES
    OUTFILES --> DIFFTEST
    REFFILES --> DIFFTEST
```

Sources: [tests/difftest.sh.in:79-103](), [tests/oprgen.py:941-998]()

## Test Generation System

The `UdTestGenerator` class in `oprgen.py` inherits from `ud_opcode.UdOpcodeTables` and generates assembly test cases by parsing instruction definitions and creating randomized operand combinations.

```mermaid
graph LR
    subgraph "oprgen.py Components"
        UDTESTGEN["UdTestGenerator<br/>Class"]
        OPRTABLE["OprTable<br/>Operand Combinations"]
        EXCLUDELIST["ExcludeList<br/>Problematic Instructions"]
    end
    
    subgraph "Operand Generators"
        OPRMEM["OprMem()<br/>Memory Operands"]
        OPRIMM["OprImm()<br/>Immediate Values"]
        GPR["Gpr()<br/>General Purpose Registers"]
        XMM["Xmm()<br/>XMM Registers"]
        YMM["Ymm()<br/>YMM Registers"]
    end
    
    subgraph "Instruction Generators"
        INSNFUNCS["Insn_* Functions<br/>Specific Operand Patterns"]
        GENERATE["generate_yasm()<br/>Main Generation Loop"]
    end
    
    UDTESTGEN --> OPRMEM
    UDTESTGEN --> OPRIMM
    UDTESTGEN --> GPR
    UDTESTGEN --> XMM
    UDTESTGEN --> YMM
    UDTESTGEN --> INSNFUNCS
    INSNFUNCS --> GENERATE
```

The generator supports different processor modes (16-bit, 32-bit, 64-bit) and creates architecture-appropriate register selections and memory addressing modes. For example, 64-bit mode includes extended registers like `r8-r15` while 16-bit mode uses different addressing formats.

Sources: [tests/oprgen.py:51-67](), [tests/oprgen.py:91-108](), [tests/oprgen.py:941-998]()

## Differential Testing Framework

The `difftest.sh` script orchestrates the complete testing process across multiple dimensions: processor modes, vendor instruction sets, and syntax formats.

```mermaid
graph TB
    subgraph "Test Execution Loop"
        FOREACH["for_each_asm()<br/>Iterator Function"]
        MODES["Modes: 16, 32, 64"]
        VENDORS["Vendors: amd, intel, any"]
        ASMFILES["Assembly Files<br/>*.asm in test directories"]
    end
    
    subgraph "Test Operations"
        DIFFTEST_FUNC["diff_test()<br/>Main Test Function"]
        UPDATEREF["update_ref()<br/>Reference Update"]
        YASMASSEMBLE["YASM Assembly<br/>*.asm → *.bin"]
        UDCLIDISASM["udcli Disassembly<br/>*.bin → *.out"]
        DIFFCOMPARE["diff Comparison<br/>*.ref vs *.out"]
    end
    
    subgraph "Output Management"
        RESULTS["_results/ Directory<br/>Test Outputs"]
        DIFFLOGS["*.diff.log Files<br/>Failure Details"]
        REFFILES_INTEL[".ref Files<br/>Intel Syntax References"]
        REFFILES_ATT[".Sref Files<br/>AT&T Syntax References"]
    end
    
    FOREACH --> MODES
    FOREACH --> VENDORS
    FOREACH --> ASMFILES
    FOREACH --> DIFFTEST_FUNC
    DIFFTEST_FUNC --> YASMASSEMBLE
    YASMASSEMBLE --> UDCLIDISASM
    UDCLIDISASM --> DIFFCOMPARE
    DIFFCOMPARE --> RESULTS
    UPDATEREF --> REFFILES_INTEL
    UPDATEREF --> REFFILES_ATT
```

The framework supports two primary syntax formats: Intel syntax (stored in `.ref` files) and AT&T syntax (stored in `.Sref` files). The `udcli` tool is invoked with different flags (`-att` for AT&T syntax) to generate both output formats.

Sources: [tests/difftest.sh.in:106-137](), [tests/difftest.sh.in:79-103](), [tests/difftest.sh.in:55-75]()

## Test File Organization

The test infrastructure organizes files hierarchically by processor mode and vendor-specific instruction sets.

| Directory Structure | Purpose |
|-------------------|---------|
| `tests/asm/16/` | 16-bit mode assembly tests |
| `tests/asm/32/` | 32-bit mode assembly tests |
| `tests/asm/64/` | 64-bit mode assembly tests |
| `tests/asm/{mode}/amd/` | AMD-specific instruction tests |
| `tests/asm/{mode}/intel/` | Intel-specific instruction tests |
| `tests/_results/` | Generated test outputs and logs |

The `asm_org` function extracts origin addresses from assembly files using the pattern `[org address]`, while `vendor_opt` and `org_opt` generate appropriate command-line options for the `udcli` tool.

Sources: [tests/difftest.sh.in:33-52](), [tests/difftest.sh.in:110-137]()

## Test Coverage and Exclusions

The test generator tracks coverage statistics by monitoring operand combination patterns and identifying untested instruction variants.

```mermaid
graph LR
    subgraph "Coverage Tracking"
        OPRCOMBOS["opr_combos Dictionary<br/>Operand Pattern Tracking"]
        FUSEDNAME["fusedName<br/>Operand Pattern Key"]
        COVERED["covered Flag<br/>Test Generation Success"]
        FREQ["freq Counter<br/>Pattern Frequency"]
    end
    
    subgraph "Exclusion System"
        EXCLUDELIST_DETAIL["ExcludeList Tuple<br/>Problematic Instructions"]
        EXAMPLES["Examples:<br/>fcomp3, movd, pmulhrw"]
        YASMBUGS["YASM Compatibility<br/>Issues"]
    end
    
    OPRCOMBOS --> FUSEDNAME
    FUSEDNAME --> COVERED
    FUSEDNAME --> FREQ
    EXCLUDELIST_DETAIL --> EXAMPLES
    EXCLUDELIST_DETAIL --> YASMBUGS
```

The `ExcludeList` contains instructions that are skipped during test generation due to various issues: YASM assembler bugs, operand casting problems, or instruction variants that conflict with the test framework.

Sources: [tests/oprgen.py:55-62](), [tests/oprgen.py:967-984](), [tests/oprgen.py:986-997]()

## Test Execution Workflow

The complete test execution follows a systematic pipeline from instruction definitions to validation results.

```mermaid
sequenceDiagram
    participant XML as "optable.xml"
    participant OPRGEN as "oprgen.py"
    participant ASM as "*.asm files"
    participant YASM as "YASM"
    participant BIN as "*.bin files"
    participant UDCLI as "udcli"
    participant OUT as "*.out files"
    participant REF as "*.ref files"
    participant DIFF as "diff"
    
    XML->>OPRGEN: "Instruction definitions"
    OPRGEN->>ASM: "Generated test cases"
    ASM->>YASM: "Assembly source"
    YASM->>BIN: "Machine code"
    BIN->>UDCLI: "Binary input"
    UDCLI->>OUT: "Disassembly output"
    OUT->>DIFF: "Test output"
    REF->>DIFF: "Reference output"
    DIFF->>DIFF: "Validation result"
```

Test failures generate detailed log files in the `_results` directory, with `.diff.log` files containing the specific differences between expected and actual disassembly output. The framework reports overall coverage statistics showing the percentage of operand combinations successfully tested.

Sources: [tests/difftest.sh.in:88-102](), [tests/oprgen.py:986-997]()

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/libudis86.rst](docs/manual/libudis86.rst)
- [libudis86/types.h](libudis86/types.h)
- [tests/libcheck.c](tests/libcheck.c)

</details>



This document covers the unit and integration testing system for the udis86 library core functionality. The tests validate the public API, instruction decoding accuracy, and library behavior under various input conditions.

For information about the broader test infrastructure and execution framework, see [Test Infrastructure](#8.1). For details about assembly validation tests, see [Assembly Test Suite](#8.3).

## Test Framework Architecture

The udis86 project implements a lightweight custom testing framework built around C macros that provide test case declaration, assertion checking, and failure reporting. The primary test executable validates core library functionality through direct API calls.

```mermaid
graph TB
    subgraph "Custom Test Framework"
        MACROS[TEST_DECL<br/>TEST_CASE<br/>TEST_CHECK<br/>TEST_CHECK_INT]
        COUNTER[testcase_check_count<br/>testcase_check_fails]
        MACROS --> COUNTER
    end
    
    subgraph "Unit Test Categories"
        INPUT_TESTS[check_input<br/>• Buffer validation<br/>• Hook callbacks<br/>• Input skipping<br/>• End-of-input handling]
        MODE_TESTS[check_mode<br/>• Architecture modes<br/>• Register validation]
        DISASM_TESTS[check_disasm<br/>• Basic disassembly<br/>• PC tracking<br/>• Mnemonic lookup]
    end
    
    subgraph "Core Library Under Test"
        UDIS86_API[ud_init<br/>ud_disassemble<br/>ud_set_input_buffer<br/>ud_set_mode<br/>ud_insn_*]
        UD_T_STRUCT[ud_t context<br/>ud_operand_t<br/>Register enums]
    end
    
    MACROS --> INPUT_TESTS
    MACROS --> MODE_TESTS  
    MACROS --> DISASM_TESTS
    
    INPUT_TESTS --> UDIS86_API
    MODE_TESTS --> UDIS86_API
    DISASM_TESTS --> UDIS86_API
    
    UDIS86_API --> UD_T_STRUCT
```

Sources: [tests/libcheck.c:30-75](), [tests/libcheck.c:214-230]()

## Test Framework Implementation

The testing system uses a set of C macros that provide structured test case execution with automatic failure counting and reporting. Each test function declares its name and uses standardized assertion macros.

### Core Test Macros

| Macro | Purpose | Usage |
|-------|---------|-------|
| `TEST_DECL(name)` | Declares test case name | Sets `__testcase_name` variable |
| `TEST_CASE()` | Begins test case block | Increments test counter |
| `TEST_CHECK(cond)` | Boolean assertion | Fails if condition is false |
| `TEST_CHECK_INT(expr, val)` | Integer comparison | Fails if expression != value |
| `TEST_CHECK_OP_REG(o, n, r)` | Operand register validation | Checks operand type and register |

The framework maintains global counters for total checks and failures, providing summary reporting at test completion.

```mermaid
flowchart LR
    subgraph "Test Execution Flow"
        START[main function] --> INIT[ud_init<br/>ud_set_syntax]
        INIT --> INPUT[check_input]
        INPUT --> MODE[check_mode] 
        MODE --> DISASM[check_disasm]
        DISASM --> REPORT[Failure Report<br/>Exit Code]
    end
    
    subgraph "Per-Test Pattern"
        TEST_DECL --> TEST_CASES[Multiple TEST_CHECK calls]
        TEST_CASES --> FAIL_COUNT[Update testcase_check_fails]
        FAIL_COUNT --> CONTINUE[Continue execution]
    end
    
    INPUT --> TEST_DECL
    MODE --> TEST_DECL
    DISASM --> TEST_DECL
```

Sources: [tests/libcheck.c:33-78](), [tests/libcheck.c:224-229]()

## Unit Test Categories

### Input Handling Tests (`check_input`)

Validates all input methods supported by the library including buffer input, callback hooks, and input stream manipulation.

**Buffer Input Validation:**
- Tests truncated buffer handling with incomplete instructions
- Validates buffer boundary conditions and error states
- Verifies instruction length reporting for partial data

**Input Hook Testing:**
- Tests callback-based input with custom data providers
- Validates end-of-input signaling via `UD_EOI` return value
- Tests input hook state management and reset behavior

**Input Stream Navigation:** 
- Tests `ud_input_skip` functionality for advancing through data
- Validates skip bounds checking and error handling
- Tests interaction between skip operations and disassembly state

```mermaid
graph TB
    subgraph "Input Test Scenarios"
        BUF_TESTS[Buffer Tests<br/>• Truncated buffers<br/>• Boundary conditions<br/>• Invalid instruction handling]
        
        HOOK_TESTS[Hook Tests<br/>• Custom input callbacks<br/>• UD_EOI signaling<br/>• User data passing]
        
        SKIP_TESTS[Skip Tests<br/>• Forward navigation<br/>• Bounds validation<br/>• State consistency]
        
        OVERRUN_TESTS[Buffer Overrun Test<br/>• Complex prefix sequences<br/>• Known problematic cases]
    end
    
    subgraph "API Functions Under Test"
        SET_BUF[ud_set_input_buffer]
        SET_HOOK[ud_set_input_hook]
        SKIP[ud_input_skip] 
        INPUT_END[ud_input_end]
        DISASM[ud_disassemble]
    end
    
    BUF_TESTS --> SET_BUF
    HOOK_TESTS --> SET_HOOK
    SKIP_TESTS --> SKIP
    OVERRUN_TESTS --> DISASM
    
    SET_BUF --> DISASM
    SET_HOOK --> DISASM
    SKIP --> INPUT_END
```

Sources: [tests/libcheck.c:93-175]()

### Mode and Architecture Tests (`check_mode`)

Validates processor mode settings and their effect on instruction decoding, particularly register size interpretation.

The test uses a simple `mov eax, ecx` instruction to verify that 32-bit mode correctly identifies 32-bit general purpose registers rather than their 16-bit or 64-bit variants.

**Test Coverage:**
- Mode setting via `ud_set_mode` 
- Register size interpretation based on architecture mode
- Operand type validation for register operands

Sources: [tests/libcheck.c:177-187]()

### Core Disassembly Tests (`check_disasm`)

Tests fundamental disassembly operations including instruction decoding, program counter tracking, and mnemonic identification.

**Instruction Processing:**
- Tests multi-instruction sequences with different lengths
- Validates instruction byte extraction and hexadecimal representation  
- Tests program counter advancement and offset tracking

**Mnemonic Validation:**
- Tests mnemonic code extraction from decoded instructions
- Validates mnemonic-to-string lookup functionality
- Ensures consistency between internal codes and string representations

```mermaid
graph TB
    subgraph "Disassembly Test Data"
        CODE_SEQ["Test Sequence:<br/>0x89, 0xc8 (mov eax, ecx)<br/>0x90 (nop)"]
        PC_START[Initial PC: 0x100]
    end
    
    subgraph "Validation Points"
        LEN_CHECK[Instruction Length<br/>mov: 2 bytes<br/>nop: 1 byte]
        
        OFFSET_CHECK[PC Tracking<br/>First: 0x100<br/>Second: 0x102]
        
        BYTES_CHECK[Raw Bytes<br/>ud_insn_ptr validation<br/>Hex representation]
        
        MNEM_CHECK[Mnemonic Codes<br/>UD_Imov<br/>UD_Inop]
        
        LOOKUP_CHECK[String Lookup<br/>mov → "mov"<br/>nop → "nop"]
    end
    
    CODE_SEQ --> LEN_CHECK
    PC_START --> OFFSET_CHECK
    CODE_SEQ --> BYTES_CHECK
    CODE_SEQ --> MNEM_CHECK
    MNEM_CHECK --> LOOKUP_CHECK
```

Sources: [tests/libcheck.c:189-211]()

## Integration Test Approach

The unit tests function as integration tests by exercising the complete API surface through the public interface defined in the udis86 headers. Tests validate end-to-end functionality from input setup through instruction decoding to output generation.

### API Integration Points

The tests exercise integration between multiple library components:

| Component Integration | Test Coverage |
|----------------------|---------------|
| Input → Decoder | Buffer/hook input feeding decode engine |
| Decoder → Operands | Instruction parsing producing operand structures |
| Context → State | ud_t state management across decode operations |
| Mnemonics → Lookup | Instruction codes mapping to string representations |

### Cross-Component Validation

Rather than testing individual functions in isolation, the test suite validates complete workflows that span multiple internal systems:

1. **Input System Integration**: Tests input methods working with the decode engine
2. **State Management Integration**: Validates ud_t context preservation across operations  
3. **Output System Integration**: Tests decoded instruction data accessibility via API functions

Sources: [tests/libcheck.c:214-230](), [libudis86/types.h:171-236]()

## Test Execution and Reporting

The test framework provides simple pass/fail reporting with detailed failure information including expected vs actual values for failed assertions.

### Execution Model

```mermaid
flowchart TD
    START[Test Execution] --> INIT_UD[Initialize ud_t object]
    INIT_UD --> SET_SYNTAX[Set Intel syntax]
    SET_SYNTAX --> RUN_TESTS[Execute test functions]
    
    RUN_TESTS --> INPUT_T[check_input]
    RUN_TESTS --> MODE_T[check_mode]  
    RUN_TESTS --> DISASM_T[check_disasm]
    
    INPUT_T --> COLLECT[Collect Results]
    MODE_T --> COLLECT
    DISASM_T --> COLLECT
    
    COLLECT --> SUMMARY[Print Summary]
    SUMMARY --> EXIT_CODE[Return 0=pass, 1=fail]
```

### Failure Reporting

When tests fail, the framework provides:
- Test case name identification
- Source code line number of failure
- Expected vs actual values for comparison failures
- Total check count and failure summary

**Output Format:**
```
Testcase <name>: failure at line <number>
Testcase <name>:    expected = <value>
Testcase <name>:    actual   = <value>
libcheck result: <total_checks> checks, <failures> failures
```

Sources: [tests/libcheck.c:42-74](), [tests/libcheck.c:224-230]()

---

# Page: Assembly Test Suite

# Assembly Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/asm/32/avx.asm](tests/asm/32/avx.asm)
- [tests/asm/32/avx.asm.Sref](tests/asm/32/avx.asm.Sref)
- [tests/asm/32/avx.asm.ref](tests/asm/32/avx.asm.ref)
- [tests/asm/32/test32.asm](tests/asm/32/test32.asm)
- [tests/asm/64/avx.asm](tests/asm/64/avx.asm)
- [tests/asm/64/avx.asm.ref](tests/asm/64/avx.asm.ref)
- [tests/asm/64/test64.asm](tests/asm/64/test64.asm)

</details>



The Assembly Test Suite provides comprehensive validation of udis86's disassembler accuracy through hand-crafted assembly test cases covering the full x86 instruction set. These tests verify that udis86 correctly decodes and formats instructions across different architectures (16-bit, 32-bit, 64-bit) and output syntaxes (Intel, AT&T).

For information about test execution infrastructure, see [Test Infrastructure](#8.1). For unit testing of the library components, see [Unit and Integration Tests](#8.2).

## Directory Structure and Organization

The assembly tests are organized by target architecture and instruction category within the `tests/asm/` directory:

```mermaid
graph TD
    TestsAsm["tests/asm/"]
    
    Dir16["16/"]
    Dir32["32/"]
    Dir64["64/"]
    
    Test32["test32.asm"]
    AVX32["avx.asm"]
    Test64["test64.asm"]
    AVX64["avx.asm"]
    
    Ref32["test32.asm.ref"]
    AVXRef32["avx.asm.ref"]
    Ref64["test64.asm.ref"]  
    AVXRef64["avx.asm.ref"]
    
    SRef32["test32.asm.Sref"]
    AVXSRef32["avx.asm.Sref"]
    SRef64["test64.asm.Sref"]
    AVXSRef64["avx.asm.Sref"]
    
    TestsAsm --> Dir16
    TestsAsm --> Dir32
    TestsAsm --> Dir64
    
    Dir32 --> Test32
    Dir32 --> AVX32
    Dir32 --> Ref32
    Dir32 --> AVXRef32
    Dir32 --> SRef32
    Dir32 --> AVXSRef32
    
    Dir64 --> Test64
    Dir64 --> AVX64
    Dir64 --> Ref64
    Dir64 --> AVXRef64
    Dir64 --> SRef64
    Dir64 --> AVXSRef64
```

**Architecture-Specific Test Directories:**
- `tests/asm/16/` - 16-bit x86 instruction tests
- `tests/asm/32/` - 32-bit x86 instruction tests  
- `tests/asm/64/` - 64-bit x86-64 instruction tests

**Test File Types:**
- `.asm` - NASM-format assembly source files
- `.ref` - Expected disassembly output in Intel syntax
- `.Sref` - Expected disassembly output in AT&T syntax

Sources: [tests/asm/32/test32.asm:1-283](), [tests/asm/64/test64.asm:1-159](), [tests/asm/32/avx.asm:1-19](), [tests/asm/64/avx.asm:1-6]()

## Test File Structure and Format

### Assembly Source Files

Assembly test files use NASM syntax with architecture-specific bit directives:

| Architecture | Directive | Example File |
|--------------|-----------|--------------|
| 32-bit | `[bits 32]` | `test32.asm` |
| 64-bit | `[bits 64]` | `test64.asm` |

Each test file contains sequences of instructions designed to exercise specific disassembly scenarios:

```
[bits 64]
    mov rax, 0x102030405060708
    mov [eax+0x10], ax
    mov [r12], eax
    call qword [r8]
```

Sources: [tests/asm/64/test64.asm:1-4](), [tests/asm/32/test32.asm:1-2]()

### Reference Output Files

Reference files contain the expected hexadecimal machine code and corresponding disassembled text output:

**Intel Syntax (.ref files):**
```
0000000000000000 48b80807060504030201 mov rax, 0x102030405060708
0000000000000004 66894010         mov [eax+0x10], ax
```

**AT&T Syntax (.Sref files):**  
```
0000000000000000 c5eb58cc         vaddsd %xmm4, %xmm2, %xmm1
0000000000000004 c5e35810         vaddsd (%eax), %xmm3, %xmm2
```

Sources: [tests/asm/32/avx.asm.ref:1-4](), [tests/asm/32/avx.asm.Sref:1-4]()

## Instruction Set Coverage

### General x86 Instructions

The main test files (`test32.asm`, `test64.asm`) provide comprehensive coverage of core x86 instruction categories:

```mermaid
graph LR
    TestFiles["test32.asm<br/>test64.asm"]
    
    DataMovement["Data Movement<br/>• mov, lea, xchg<br/>• push, pop<br/>• movzx, movsx"]
    
    Arithmetic["Arithmetic<br/>• add, sub, mul, div<br/>• inc, dec<br/>• imul, idiv"]
    
    Logic["Logic & Bit<br/>• and, or, xor<br/>• bt, btr, bts, btc<br/>• shl, shr, rol, ror"]
    
    Control["Control Flow<br/>• jmp, call, ret<br/>• conditional moves<br/>• loops, branches"]
    
    System["System<br/>• mov cr/dr<br/>• cpuid, rdtsc<br/>• privileged ops"]
    
    Memory["Memory<br/>• all addressing modes<br/>• segment overrides<br/>• prefixes"]
    
    TestFiles --> DataMovement
    TestFiles --> Arithmetic  
    TestFiles --> Logic
    TestFiles --> Control
    TestFiles --> System
    TestFiles --> Memory
```

**64-bit Specific Features:**
- REX prefix handling for extended registers (`r8`-`r15`)
- RIP-relative addressing: `mov [rip+0x200], rax`
- 64-bit immediate values: `mov rax, 0x102030405060708`
- Extended register operations: `mov [r12], eax`

Sources: [tests/asm/64/test64.asm:2-14](), [tests/asm/64/test64.asm:137-139]()

### SIMD and Vector Instructions

Dedicated AVX test files validate Advanced Vector Extensions and SSE instructions:

**AVX Instructions Tested:**
- Vector arithmetic: `vaddsd`, `vaddps`, `vminsd`
- Data conversion: `vcvtpd2ps`, `vcvtpd2dq`, `vcvttpd2dq`  
- Blending operations: `vblendpd`
- Memory operand variants: XMM, YMM registers

**32-bit AVX Example:**
```
vaddsd xmm1, xmm2, xmm4
vaddps ymm1, ymm2, ymm3
vblendpd ymm1, ymm7, ymm4, 0x42
```

**64-bit AVX with Extended Registers:**
```
vaddsd xmm12, xmm4, xmm1
vminsd xmm13, xmm15, qword [rbx+r8-0x10]
vaddps ymm8, ymm3, ymm14
```

Sources: [tests/asm/32/avx.asm:2-6](), [tests/asm/64/avx.asm:2-5]()

## Test Validation Process

The assembly test suite integrates with the testing framework through a validation pipeline:

```mermaid
flowchart TD
    AsmSource[".asm source files<br/>Hand-written assembly"]
    
    YasmAssemble["YASM Assembler<br/>Converts to machine code"]
    
    BinaryOutput["Binary machine code<br/>.bin files"]
    
    UdcliDisasm["udcli disassembler<br/>-x intel / -x att syntax"]
    
    ActualOutput["Actual disassembly<br/>Generated output"]
    
    RefFiles[".ref / .Sref files<br/>Expected output"]
    
    DiffComparison["diff comparison<br/>Pass/Fail validation"]
    
    TestResults["Test Results<br/>Success/Failure reports"]
    
    AsmSource --> YasmAssemble
    YasmAssemble --> BinaryOutput
    BinaryOutput --> UdcliDisasm
    UdcliDisasm --> ActualOutput
    ActualOutput --> DiffComparison
    RefFiles --> DiffComparison
    DiffComparison --> TestResults
```

**Validation Steps:**
1. YASM assembles `.asm` files to binary machine code
2. `udcli` disassembles the binary with specified syntax
3. Output compared against reference files using `diff`
4. Mismatches indicate disassembler bugs or reference file errors

Sources: Referenced from testing framework integration patterns

## Architecture-Specific Test Features

### 32-bit Test Characteristics

The 32-bit test suite focuses on legacy x86 features and compatibility:

- **Addressing Modes:** `[bx+si]`, `[bp+di+0x10]`, `[ebx+ecx*4]`
- **Segment Registers:** `mov [cs:0x100000], 0x10`
- **Legacy Instructions:** `bound`, `daa`, `das`, `salc`
- **FPU Operations:** Comprehensive x87 floating point coverage

Sources: [tests/asm/32/test32.asm:5-17](), [tests/asm/32/test32.asm:95](), [tests/asm/32/test32.asm:224-232]()

### 64-bit Test Characteristics  

The 64-bit test suite validates x86-64 extensions and modern instruction handling:

- **Extended Registers:** Tests for `r8`-`r15` in various contexts
- **REX Prefix Handling:** Ensures proper encoding/decoding
- **64-bit Operands:** Large immediate values and memory references
- **RIP-Relative Addressing:** Position-independent code patterns

Sources: [tests/asm/64/test64.asm:9-11](), [tests/asm/64/test64.asm:17-18](), [tests/asm/64/test64.asm:137-139]()

## Reference File Maintenance

Reference files serve as the source of truth for expected disassembly output and require careful maintenance:

**Format Standards:**
- Hexadecimal addresses: `0000000000000000`  
- Machine code bytes: Space-separated hex bytes
- Disassembly text: Exact syntax formatting required

**Syntax Differences:**
- Intel syntax: `mov [eax+0x10], ax`
- AT&T syntax: `movw %ax, 0x10(%eax)`
- Register prefixes: Intel uses no prefix, AT&T uses `%`
- Memory syntax: Intel `[base+index*scale+disp]`, AT&T `disp(%base,%index,scale)`

Sources: [tests/asm/32/avx.asm.ref:1-2](), [tests/asm/32/avx.asm.Sref:1-2]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile.am](docs/Makefile.am)
- [docs/manual/Makefile.am](docs/manual/Makefile.am)
- [docs/manual/static/udis86.css](docs/manual/static/udis86.css)
- [docs/x86/Makefile.am](docs/x86/Makefile.am)

</details>



## Purpose and Scope

The Documentation System manages the generation and presentation of udis86's user documentation using Sphinx. This system converts reStructuredText source files into multiple output formats including HTML and GNU Info pages, with custom styling and integrated build process management.

For information about the instruction definition XML files that serve as reference documentation, see [Instruction Definition System](#5). For details about the testing documentation generation, see [Testing Framework](#8).

## Architecture Overview

The documentation system consists of three main components: source management, build pipeline, and output generation. The system is integrated into the project's autotools build system with conditional Sphinx support.

```mermaid
graph TB
    subgraph "Documentation Sources"
        RST["RST Source Files<br/>docs/manual/*.rst"]
        CONF["conf.py<br/>Sphinx Configuration"]
        CSS["static/udis86.css<br/>Custom Styling"]
        XML["docs/x86/optable.xml<br/>Instruction Reference"]
    end
    
    subgraph "Build System Integration"
        MAKEFILE["docs/manual/Makefile.am<br/>Build Rules"]
        CONFIGURE["configure.ac<br/>Sphinx Detection"]
        SPHINX_BUILD["sphinx-build<br/>Documentation Generator"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation<br/>docs/manual/html/"]
        TEXINFO["TeXinfo Output<br/>docs/manual/texinfo/"]
        INFO["udis86.info<br/>GNU Info Pages"]
    end
    
    RST --> SPHINX_BUILD
    CONF --> SPHINX_BUILD
    CSS --> HTML
    MAKEFILE --> SPHINX_BUILD
    CONFIGURE --> MAKEFILE
    SPHINX_BUILD --> HTML
    SPHINX_BUILD --> TEXINFO
    TEXINFO --> INFO
    XML --> HTML
```

Sources: [docs/manual/Makefile.am:1-57](), [docs/Makefile.am:1-3](), [docs/x86/Makefile.am:1-5]()

## Documentation Build Process

The build process uses Sphinx with conditional availability checking. When Sphinx is available, the system generates both HTML and Info documentation. Without Sphinx, users receive guidance to install it or use online documentation.

```mermaid
flowchart TD
    START["make html-local"]
    CHECK["HAVE_SPHINX_DOC<br/>configure check"]
    BUILD_HTML["sphinx-build -b html<br/>Generate HTML"]
    BUILD_TEXINFO["sphinx-build -b texinfo<br/>Generate TeXinfo"]
    MAKEINFO["makeinfo<br/>Create .info files"]
    ERROR["Display Sphinx<br/>installation message"]
    DONE["Documentation Ready"]
    
    START --> CHECK
    CHECK -->|"Sphinx Available"| BUILD_HTML
    CHECK -->|"No Sphinx"| ERROR
    BUILD_HTML --> BUILD_TEXINFO
    BUILD_TEXINFO --> MAKEINFO
    MAKEINFO --> DONE
    ERROR --> DONE
```

### Build Targets and Rules

The documentation system provides several build targets managed through `Makefile.am`:

| Target | Purpose | Dependency |
|--------|---------|------------|
| `html-local` | Generate HTML documentation | Sphinx available |
| `udis86.info` | Create GNU Info pages | RST sources |
| `check-local` | Validation after HTML build | `html-local` |
| `install-info-local` | Install Info pages | `udis86.info` |
| `clean-local` | Remove generated files | None |

Sources: [docs/manual/Makefile.am:22-56]()

## Documentation Structure

The documentation source files are organized in a hierarchical structure with specific roles:

```mermaid
graph TB
    subgraph "RST Sources"
        INDEX["index.rst<br/>Main Documentation Index"]
        GETSTARTED["getstarted.rst<br/>Getting Started Guide"]
        LIBUDIS86["libudis86.rst<br/>Library API Reference"]
    end
    
    subgraph "Configuration"
        CONF_PY["conf.py<br/>Sphinx Configuration<br/>• Project metadata<br/>• Extension settings<br/>• Theme configuration"]
    end
    
    subgraph "Static Assets"
        CSS_STATIC["static/<br/>• udis86.css<br/>• Custom styling"]
    end
    
    subgraph "Distribution Files"
        EXTRA_DIST["EXTRA_DIST<br/>• All RST sources<br/>• Pre-built udis86.info<br/>• Configuration files<br/>• Static assets"]
    end
    
    INDEX --> CONF_PY
    GETSTARTED --> CONF_PY
    LIBUDIS86 --> CONF_PY
    CONF_PY --> CSS_STATIC
    INDEX --> EXTRA_DIST
    GETSTARTED --> EXTRA_DIST
    LIBUDIS86 --> EXTRA_DIST
    CONF_PY --> EXTRA_DIST
    CSS_STATIC --> EXTRA_DIST
```

Sources: [docs/manual/Makefile.am:3-16]()

## Styling and Presentation

The documentation uses custom CSS styling that overrides the default Sphinx theme. The styling system provides consistent visual presentation across all documentation formats.

### CSS Architecture

The styling system layers custom definitions over the base Pyramid theme:

```mermaid
graph LR
    subgraph "Style Layers"
        PYRAMID["pyramid.css<br/>Base Theme"]
        UDIS86_CSS["udis86.css<br/>Project Overrides"]
    end
    
    subgraph "Style Categories"
        LAYOUT["Layout Styles<br/>• 840px width<br/>• Centered alignment<br/>• Border radius"]
        TYPOGRAPHY["Typography<br/>• Arial font family<br/>• Monospace code<br/>• Font weights"]
        COLORS["Color Scheme<br/>• Background #e8ecef<br/>• Borders #bbb<br/>• Text #000"]
        LINKS["Link Styling<br/>• Subtle underlines<br/>• Hover effects<br/>• Color transitions"]
    end
    
    PYRAMID --> UDIS86_CSS
    UDIS86_CSS --> LAYOUT
    UDIS86_CSS --> TYPOGRAPHY
    UDIS86_CSS --> COLORS
    UDIS86_CSS --> LINKS
```

### Key Styling Features

The custom styling provides several enhancements:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Fixed Width Layout | `width: 840px; margin: auto` | Consistent readability |
| Rounded Borders | `border-radius: 5px` | Modern appearance |
| Monospace Code | `font-family: 'Consolas', 'Deja Vu Sans Mono'` | Code readability |
| Subtle Link Styling | `border-bottom: 1px solid #eee` | Non-intrusive navigation |

Sources: [docs/manual/static/udis86.css:1-116]()

## Dependencies and Configuration

The documentation system integrates with the project's build configuration through autotools detection and conditional compilation.

### Sphinx Detection

The build system detects Sphinx availability during configuration:

```mermaid
graph TB
    CONFIGURE["configure.ac<br/>Sphinx Detection"]
    HAVE_SPHINX["HAVE_SPHINX_DOC<br/>Conditional Variable"]
    BUILD_WITH["Build with Sphinx<br/>Full Documentation"]
    BUILD_WITHOUT["Build without Sphinx<br/>Error Message Only"]
    FALLBACK["Fallback Message<br/>• Installation instructions<br/>• Online documentation URL<br/>• Version requirements"]
    
    CONFIGURE --> HAVE_SPHINX
    HAVE_SPHINX -->|"true"| BUILD_WITH
    HAVE_SPHINX -->|"false"| BUILD_WITHOUT
    BUILD_WITHOUT --> FALLBACK
```

### Error Handling

When Sphinx is unavailable, the system provides helpful guidance:

- Minimum version requirement: Sphinx 1.1.3 or above
- Installation reference: sphinx-doc.org
- Fallback documentation: http://udis86.sourceforge.net/
- Clear installation instructions for users

Sources: [docs/manual/Makefile.am:35-48]()

## Integration with Build System

The documentation system integrates seamlessly with the broader project build infrastructure through makefile hierarchies and distribution management.

```mermaid
graph TB
    subgraph "Top Level"
        TOP_MAKE["docs/Makefile.am<br/>SUBDIRS = x86 manual"]
    end
    
    subgraph "Manual Documentation"
        MANUAL_MAKE["docs/manual/Makefile.am<br/>• RST processing<br/>• Sphinx integration<br/>• Output generation"]
    end
    
    subgraph "Reference Documentation"
        X86_MAKE["docs/x86/Makefile.am<br/>• optable.xml distribution<br/>• XSL transformation"]
    end
    
    subgraph "Maintenance"
        MAINTAINER_CLEAN["MAINTAINERCLEANFILES<br/>• Makefile.in cleanup<br/>• Generated file removal"]
    end
    
    TOP_MAKE --> MANUAL_MAKE
    TOP_MAKE --> X86_MAKE
    MANUAL_MAKE --> MAINTAINER_CLEAN
    X86_MAKE --> MAINTAINER_CLEAN
```

Sources: [docs/Makefile.am:1-3](), [docs/manual/Makefile.am:18-20](), [docs/x86/Makefile.am:4-5]()