<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 4 Core Library · fetched 2026-11-16 -->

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

