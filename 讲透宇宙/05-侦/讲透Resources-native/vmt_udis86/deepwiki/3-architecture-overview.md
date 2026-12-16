<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 3 Architecture Overview · fetched 2026-11-16 -->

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

