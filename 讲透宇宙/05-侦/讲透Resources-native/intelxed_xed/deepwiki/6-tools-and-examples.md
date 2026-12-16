<!-- source: DeepWiki mcp.deepwiki.com · repo intelxed/xed · page 6 Tools and Examples · fetched 2026-11-16 -->

## Python Analysis Tools Usage

The Python analysis tools provide detailed information about the XED instruction database and chip support. These tools are valuable for understanding the x86 instruction set architecture and how different chips implement it.

### Instruction Listing Tool

The `gen_inst_list.py` tool generates a detailed list of instructions supported by a specific chip:

```bash
python pysrc/gen_inst_list.py obj/dgen --chip SKYLAKE
```

This produces a CSV-formatted output with detailed information about each instruction:

```
iclass, explicit-operands, implicit-operands, memop, public/undoc, isa_set, vl, space, prefix, map, opcode, modrm.mod, modrm.reg, modrm.rm, wbit, mode
AESDEC, XMM_B-XMM_N, , RW-R, PUBLIC, AESNI, N/A, legacy, 66, 0F38, DC, *, *, *, *, *
...
```

### Chip Comparison Tool

The `gen_newer_inst_list.py` tool compares instruction support between two chips:

```bash
python pysrc/gen_newer_inst_list.py obj/dgen --basechip SKYLAKE --newchip ICELAKE
```

This shows instructions added or removed between chip generations:

```
+VPCOMPRESSB   AVX512_VBMI2    evex 128
+VPCOMPRESSW   AVX512_VBMI2    evex 128
...
-PCLMULQDQ     PCLMULQDQ       legacy N/A
```

### CPUID Information Tool

The `gen_cpuid.py` tool shows CPUID feature bits required for instructions:

```bash
python pysrc/gen_cpuid.py obj/dgen
```

Output example:
```
AESDEC: legacy: CPUID_BIT_AES
VAESDEC: vex/128: CPUID_BIT_AVX, CPUID_BIT_AES
```

Sources: [pysrc/gen_inst_list.py:1-177](), [pysrc/gen_newer_inst_list.py:1-110](), [pysrc/gen_cpuid.py:1-55](), [pysrc/gen_setup.py:1-85]()
# Tools and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/xed-nops.txt](datafiles/xed-nops.txt)
- [examples/xed-examples-util.c](examples/xed-examples-util.c)
- [examples/xed-examples-util.h](examples/xed-examples-util.h)
- [examples/xed.c](examples/xed.c)
- [pysrc/gen_chip_list.py](pysrc/gen_chip_list.py)
- [pysrc/gen_cpuid.py](pysrc/gen_cpuid.py)
- [pysrc/gen_cpuid_per_chip.py](pysrc/gen_cpuid_per_chip.py)
- [pysrc/gen_dump.py](pysrc/gen_dump.py)
- [pysrc/gen_flags.py](pysrc/gen_flags.py)
- [pysrc/gen_inst_list.py](pysrc/gen_inst_list.py)
- [pysrc/gen_newer_inst_list.py](pysrc/gen_newer_inst_list.py)
- [pysrc/gen_operands.py](pysrc/gen_operands.py)
- [pysrc/gen_setup.py](pysrc/gen_setup.py)
- [src/common/xed-version.c](src/common/xed-version.c)

</details>



This document covers the command-line tools and example programs that demonstrate XED's capabilities for instruction encoding, decoding, and analysis. These tools serve both as practical utilities for developers and as reference implementations showing how to use XED's APIs effectively.

For information about the underlying runtime APIs these tools use, see [Runtime APIs](#5). For details about XED's build system that compiles these tools, see [Build System](#2).

## Tool Ecosystem Overview

XED provides a comprehensive set of command-line tools and example programs that demonstrate different aspects of x86 instruction processing. The main components include the primary XED disassembler tool and various analysis utilities.

```mermaid
graph TB
    subgraph "Command-Line Tools"
        XED["xed<br/>Main Disassembler Tool<br/>examples/xed.c"]
        INST_LIST["gen_inst_list.py<br/>Instruction Listing<br/>pysrc/gen_inst_list.py"]
        DUMP["gen_dump.py<br/>Instruction Dump<br/>pysrc/gen_dump.py"]
    end
    
    subgraph "Core Libraries"
        UTIL["xed-examples-util<br/>Common Utilities<br/>examples/xed-examples-util.c"]
        SETUP["gen_setup.py<br/>Python Utilities<br/>pysrc/gen_setup.py"]
    end
    
    subgraph "XED Runtime APIs"
        DEC["Decoding APIs<br/>xed_decode()"]
        ENC["Encoding APIs<br/>xed_encode()"]
        FMT["Formatting APIs<br/>xed_format_generic()"]
        INST["Instruction APIs<br/>xed_decoded_inst_*()"]
    end
    
    subgraph "Input/Output Formats"
        BIN["Binary Files<br/>ELF/PE/Mach-O"]
        HEX["Hex Strings<br/>Raw Bytes"]
        ASM_IN["Assembly Text<br/>Intel Syntax"]
        DISASM["Disassembly Output<br/>Multiple Formats"]
    end
    
    XED --> UTIL
    XED --> DEC
    XED --> ENC
    XED --> FMT
    XED --> INST
    
    INST_LIST --> SETUP
    DUMP --> SETUP
    
    UTIL --> DEC
    UTIL --> FMT
    
    BIN --> XED
    HEX --> XED
    
    XED --> DISASM
```

Sources: [examples/xed.c:1-977](), [examples/xed-examples-util.c:1-1439](), [pysrc/gen_inst_list.py:1-177](), [pysrc/gen_dump.py:1-56](), [pysrc/gen_setup.py:1-85]()

## XED Command-Line Tool Architecture

The main `xed` tool provides a comprehensive interface for instruction analysis, supporting multiple input formats and output options. Its architecture follows a modular design with specialized handlers for different operations.

```mermaid
graph TB
    subgraph "Input Processing"
        ARGS["Command Line Arguments<br/>main()"]
        FILE_IN["File Input<br/>-i/-ir/-ih options"]
        HEX_IN["Hex String Input<br/>-d option"]
        ASM_ENC["Assembly Encoding<br/>-e option"]
        FILTER["Filter Mode<br/>-F option"]
    end
    
    subgraph "Core Processing Functions"
        DECODE["disas_decode()<br/>Single instruction decode"]
        DECODE_BIN["disas_decode_binary()<br/>Binary data processing"]
        DECODE_ENC["disas_decode_encode()<br/>Decode then re-encode"]
        ENCODE["disas_encode()<br/>Assembly to binary"]
    end
    
    subgraph "Format Handlers"
        ELF["ELF Format<br/>xed_disas_elf()"]
        PE["PE Format<br/>xed_disas_pecoff()"]
        MACHO["Mach-O Format<br/>xed_disas_macho()"]
        RAW["Raw Binary<br/>xed_disas_raw()"]
        HEX_FMT["Hex Format<br/>xed_disas_hex()"]
    end
    
    subgraph "Output Generation"
        DISASM_OUT["disassemble()<br/>Text generation"]
        STATS["Statistics<br/>xed_print_decode_stats()"]
        DOT["Graph Output<br/>Dependency graphs"]
        EMIT["Intel Emit Format<br/>xed_print_intel_asm_emit()"]
        CHIP_CHECK["Chip Compatibility<br/>-chip-check option"]
    end
    
    ARGS --> FILE_IN
    ARGS --> HEX_IN
    ARGS --> ASM_ENC
    ARGS --> FILTER
    
    FILE_IN --> ELF
    FILE_IN --> PE
    FILE_IN --> MACHO
    FILE_IN --> RAW
    FILE_IN --> HEX_FMT
    
    ELF --> DECODE_BIN
    PE --> DECODE_BIN
    MACHO --> DECODE_BIN
    RAW --> DECODE_BIN
    HEX_FMT --> DECODE_BIN
    
    HEX_IN --> DECODE
    ASM_ENC --> ENCODE
    
    DECODE --> DECODE_ENC
    DECODE_BIN --> DISASM_OUT
    DECODE --> DISASM_OUT
    DECODE_ENC --> DISASM_OUT
    ENCODE --> EMIT
    
    DISASM_OUT --> STATS
    DISASM_OUT --> DOT
    DISASM_OUT --> CHIP_CHECK
```

Sources: [examples/xed.c:380-977](), [examples/xed-examples-util.c:629-692](), [examples/xed-examples-util.c:540-577]()

## Python Analysis Tools Workflow

XED includes several Python-based analysis tools that provide insights into the instruction set architecture. These tools read the XED database and perform various analyses on the instruction set.

```mermaid
graph TB
    subgraph "Database Access"
        SETUP["gen_setup.py<br/>Database Access Setup"]
        READ_DB["read_xed_db.py<br/>Database Reader"]
        CHIP_MODEL["chipmodel.py<br/>Chip Model Database"]
    end
    
    subgraph "Analysis Tools"
        INST_LIST["gen_inst_list.py<br/>Instruction Listing"]
        DUMP["gen_dump.py<br/>Instruction Dump"]
        CHIP_LIST["gen_chip_list.py<br/>Chip Instruction Count"]
        NEWER_INST["gen_newer_inst_list.py<br/>Chip Instruction Diff"]
        CPUID["gen_cpuid.py<br/>CPUID Information"]
        FLAGS["gen_flags.py<br/>EFLAGS Report"]
        OPERANDS["gen_operands.py<br/>Operand Analysis"]
    end
    
    subgraph "Data Sources"
        ISA_DEFS["ISA Definitions<br/>all-dec-instructions.txt"]
        CHIP_DEFS["Chip Definitions<br/>all-chip-models.txt"]
        STATE_BITS["State Bits<br/>all-state.txt"]
        CPUID_DEFS["CPUID Definitions<br/>all-cpuid.txt"]
    end
    
    subgraph "Output Formats"
        CSV["CSV Format<br/>Instruction Lists"]
        JSON["JSON Format<br/>Structured Data"]
        TEXT["Text Format<br/>Human Readable"]
    end
    
    SETUP --> READ_DB
    SETUP --> CHIP_MODEL
    
    INST_LIST --> SETUP
    DUMP --> SETUP
    CHIP_LIST --> SETUP
    NEWER_INST --> SETUP
    CPUID --> SETUP
    FLAGS --> SETUP
    OPERANDS --> SETUP
    
    ISA_DEFS --> READ_DB
    CHIP_DEFS --> CHIP_MODEL
    STATE_BITS --> READ_DB
    CPUID_DEFS --> READ_DB
    
    INST_LIST --> CSV
    DUMP --> TEXT
    CHIP_LIST --> TEXT
    NEWER_INST --> TEXT
    CPUID --> TEXT
    FLAGS --> TEXT
    OPERANDS --> TEXT
```

Sources: [pysrc/gen_setup.py:1-85](), [pysrc/gen_inst_list.py:1-177](), [pysrc/gen_dump.py:1-56](), [pysrc/gen_chip_list.py:1-116](), [pysrc/gen_newer_inst_list.py:1-110](), [pysrc/gen_cpuid.py:1-55](), [pysrc/gen_flags.py:1-64](), [pysrc/gen_operands.py:1-61]()

## Key Tool Functions and Capabilities

The XED tools provide comprehensive functionality for instruction analysis and manipulation:

| Tool | Primary Function | Key Capabilities |
|------|------------------|------------------|
| `xed` | Instruction disassembly and analysis | Multi-format file support, chip validation, performance analysis |
| `gen_inst_list.py` | Instruction listing by chip | Detailed instruction information, chip comparison |
| `gen_dump.py` | Instruction database dump | Complete field listing for all instructions |
| `gen_chip_list.py` | Instruction count by chip | Statistical analysis of instruction support |
| `gen_newer_inst_list.py` | Chip instruction differences | Comparison between chip instruction sets |
| `gen_cpuid.py` | CPUID information | CPUID feature bits for instructions |

### Main XED Tool Features

The primary XED tool supports extensive command-line options for different use cases:

- **Input Formats**: ELF, PE/COFF, Mach-O, raw binary, ASCII hex
- **Output Modes**: Intel/AT&T syntax, XML format, dependency graphs
- **Analysis Features**: Chip compatibility checking, instruction histograms, performance measurement
- **Addressing Modes**: 16-bit, 32-bit, 64-bit with appropriate defaults

Key functions in the main tool:
- `main()` - Command-line processing and dispatch [examples/xed.c:380-977]()
- `disas_decode_binary()` - Core decoding functionality [examples/xed-examples-util.c:629-692]()
- `disassemble()` - Text formatting and output [examples/xed-examples-util.c:540-577]()

### Python Analysis Tool Features

The Python analysis tools provide detailed information about the XED instruction database:

- **Instruction Listing**: Detailed information about instructions supported by specific chips
- **Chip Comparison**: Differences in instruction support between chips
- **CPUID Analysis**: CPUID feature bits required for instructions
- **Operand Analysis**: Statistics on operand types and usage
- **Flag Analysis**: EFLAGS usage by instructions

Key functions in the Python tools:
- `work()` - Main processing function in each tool
- `check()` - Instruction filtering by chip [pysrc/gen_inst_list.py:47-56]()
- `print_rec()` - Detailed instruction information output [pysrc/gen_inst_list.py:89-111]()

Sources: [examples/xed.c:221-322](), [examples/xed-examples-util.h:68-116](), [pysrc/gen_inst_list.py:47-156](), [pysrc/gen_dump.py:38-49](), [pysrc/gen_newer_inst_list.py:41-91]()

## Integration with XED Runtime

The tools demonstrate proper usage of XED's runtime APIs and serve as reference implementations for common operations. They showcase the integration between different XED subsystems:

```mermaid
graph LR
    subgraph "Tool Layer"
        CLI["Command Line Tools"]
        EXAMPLES["Example Programs"]
    end
    
    subgraph "Utility Layer"
        UTIL_FUNC["Utility Functions<br/>xed-examples-util"]
        PARSE_LIB["Parser Library<br/>xed-asmparse"]
    end
    
    subgraph "XED Runtime APIs"
        DECODE_API["xed_decode()"]
        ENCODE_API["xed_encode()"]
        FORMAT_API["xed_format_generic()"]
        TABLES_API["xed_tables_init()"]
    end
    
    CLI --> UTIL_FUNC
    EXAMPLES --> UTIL_FUNC
    EXAMPLES --> PARSE_LIB
    
    UTIL_FUNC --> DECODE_API
    UTIL_FUNC --> FORMAT_API
    UTIL_FUNC --> TABLES_API
    
    PARSE_LIB --> ENCODE_API
    PARSE_LIB --> TABLES_API
```

The tools also demonstrate proper initialization and configuration:
- `xed_tables_init()` - Initialize XED's internal tables [examples/xed.c:768]()
- `init_xedd()` - Configure decoder state [examples/xed-examples-util.c:329-363]()
- `xed_format_set_options()` - Set formatting preferences [examples/xed.c:779]()

Sources: [examples/xed.c:768-828](), [examples/xed-examples-util.c:150-174](), [examples/xed-asmparse-main.c:1035-1036]()

---

