<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Hello World Task · fetched 2026-11-16 -->

# Hello World Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/hello_world/samples/hello_world.armv7](tasks/hello_world/samples/hello_world.armv7)
- [tasks/hello_world/task.md](tasks/hello_world/task.md)
- [tasks/keygenning_1/samples/keygenning.armv7](tasks/keygenning_1/samples/keygenning.armv7)

</details>



## Purpose and Scope

This page documents the `hello_world` task, the introductory exercise in the workshop's "ELF Basics" section. This task teaches students fundamental binary analysis techniques using command-line tools and introduces graphical reverse engineering environments (Ghidra and Binary Ninja). It serves as the foundation for all subsequent workshop tasks by establishing core skills in ELF file analysis, symbol table interpretation, and disassembly navigation.

For information about setting up the workshop environment required to complete this task, see [Getting Started](#2). For details on the specific reverse engineering tools mentioned in this task, see [Prerequisites and Tool Installation](#2.1).

**Sources:** [tasks/hello_world/task.md:1-63]()

## Learning Objectives

The hello_world task progressively builds competency across three analysis domains:

| Domain | Skills Developed | Task Steps |
|--------|-----------------|------------|
| **Metadata Extraction** | File type identification, string analysis, import/export tables, ELF headers, build metadata | Steps 1-10 |
| **Symbol-Based Analysis** | Function disassembly, control flow understanding, calling conventions | Steps 11-12 |
| **Symbol-Independent Analysis** | Working with stripped binaries, pattern recognition, tool-based recovery | Steps 13-14 |
| **Unified RE Tools** | Ghidra and Binary Ninja workflows, decompilation, cross-referencing | Steps 15-16 |

**Sources:** [tasks/hello_world/task.md:3-62]()

## Task Structure and Workflow

The task follows a structured progression from simple metadata extraction to sophisticated tool-based analysis:

```mermaid
flowchart TD
    START["Student receives hello_world binary"]
    
    subgraph PHASE1["Phase 1: Command-Line Metadata Analysis"]
        FILE["file command<br/>Architecture identification"]
        STRINGS["strings command<br/>Extract readable text"]
        READELF_W["readelf -Ws<br/>Symbol table & imports"]
        READELF_L["readelf -l<br/>Program headers & INTERP"]
        READELF_H["readelf -h<br/>ELF header & entry point"]
        READELF_S["readelf -S<br/>Section headers"]
        READELF_D["readelf -d<br/>Dynamic section"]
        READELF_P["readelf -p .comment<br/>Build metadata"]
        XXD["xxd command<br/>Raw section inspection"]
    end
    
    subgraph PHASE2["Phase 2: Disassembly with Symbols"]
        OBJDUMP_MAIN["objdump -d --disassemble=main<br/>Disassemble main function"]
        OBJDUMP_COMPUTE["objdump -d --disassemble=compute<br/>Disassemble compute function"]
    end
    
    subgraph PHASE3["Phase 3: Stripped Binary Analysis"]
        STRIP["strip command<br/>Remove symbols"]
        COMPARE["Compare symbol tables<br/>before/after stripping"]
        OBJDUMP_TEXT["objdump -d -j .text<br/>Disassemble entire .text section"]
        IDENTIFY["Manual function identification<br/>by PLT references"]
    end
    
    subgraph PHASE4["Phase 4: Unified RE Tools"]
        GHIDRA["Ghidra Analysis<br/>Import, analyze, decompile"]
        BINJA["Binary Ninja Analysis<br/>Use .armv7 for Free version"]
        COMPARE_TOOLS["Compare workflows<br/>& decompiler output"]
    end
    
    START --> PHASE1
    FILE --> STRINGS
    STRINGS --> READELF_W
    READELF_W --> READELF_L
    READELF_L --> READELF_H
    READELF_H --> READELF_S
    READELF_S --> XXD
    XXD --> READELF_D
    READELF_D --> READELF_P
    
    PHASE1 --> PHASE2
    OBJDUMP_MAIN --> OBJDUMP_COMPUTE
    
    PHASE2 --> PHASE3
    STRIP --> COMPARE
    COMPARE --> OBJDUMP_TEXT
    OBJDUMP_TEXT --> IDENTIFY
    
    PHASE3 --> PHASE4
    GHIDRA --> BINJA
    BINJA --> COMPARE_TOOLS
```

**Sources:** [tasks/hello_world/task.md:1-63]()

## Command-Line Tools and Their Roles

The task employs specific Unix utilities to extract different aspects of the ELF binary:

```mermaid
graph TB
    BINARY["hello_world<br/>AArch64 ELF binary"]
    
    subgraph TOOLS["Analysis Tools"]
        FILE_CMD["file<br/>Magic number identification"]
        STRINGS_CMD["strings -a<br/>Printable string extraction"]
        READELF_CMD["readelf<br/>ELF structure parser"]
        OBJDUMP_CMD["objdump<br/>Disassembler"]
        XXD_CMD["xxd<br/>Hex dump utility"]
        STRIP_CMD["strip<br/>Symbol table remover"]
    end
    
    subgraph READELF_FLAGS["readelf Flag Variations"]
        WS["-Ws: Wide symbol table"]
        L["-l: Program headers"]
        H["-h: ELF header"]
        S["-S: Section headers"]
        D["-d: Dynamic section"]
        P["-p: String dump"]
    end
    
    subgraph OBJDUMP_FLAGS["objdump Flag Variations"]
        D_FLAG["-d: Disassemble"]
        T_FLAG["-T: Dynamic symbols"]
        J_FLAG["-j .text: Section filter"]
        DISASM["--disassemble=SYMBOL"]
    end
    
    BINARY --> FILE_CMD
    BINARY --> STRINGS_CMD
    BINARY --> READELF_CMD
    BINARY --> OBJDUMP_CMD
    BINARY --> XXD_CMD
    BINARY --> STRIP_CMD
    
    READELF_CMD --> WS
    READELF_CMD --> L
    READELF_CMD --> H
    READELF_CMD --> S
    READELF_CMD --> D
    READELF_CMD --> P
    
    OBJDUMP_CMD --> D_FLAG
    OBJDUMP_CMD --> T_FLAG
    OBJDUMP_CMD --> J_FLAG
    OBJDUMP_CMD --> DISASM
```

**Sources:** [tasks/hello_world/task.md:5-46]()

## ELF File Structure Explored

The task guides students through a systematic exploration of the ELF file format:

```mermaid
graph LR
    subgraph ELF_FILE["hello_world ELF Structure"]
        MAGIC["ELF Magic<br/>0x7f 'E' 'L' 'F'"]
        
        subgraph HEADERS["Headers"]
            ELF_HEADER["ELF Header<br/>e_type, e_machine,<br/>e_entry, e_phoff"]
            PROG_HEADERS["Program Headers<br/>PT_LOAD, PT_INTERP,<br/>PT_DYNAMIC"]
            SECT_HEADERS["Section Headers<br/>.text, .data, .dynsym,<br/>.dynstr, .comment"]
        end
        
        subgraph SECTIONS["Key Sections"]
            INTERP[".interp<br/>Dynamic loader path"]
            DYNSYM[".dynsym<br/>Dynamic symbol table"]
            DYNSTR[".dynstr<br/>Symbol name strings"]
            TEXT[".text<br/>Executable code"]
            RODATA[".rodata<br/>Read-only data"]
            DYNAMIC[".dynamic<br/>DT_NEEDED entries"]
            COMMENT[".comment<br/>Compiler metadata"]
        end
        
        subgraph SYMBOLS["Symbol Table"]
            MAIN_SYM["main symbol"]
            COMPUTE_SYM["compute symbol"]
            PLT_SYMS["atoi, printf<br/>PLT entries"]
        end
    end
    
    subgraph ANALYSIS_STEPS["Task Step Mapping"]
        STEP1["Step 1: file → e_machine"]
        STEP2["Step 2: strings → .rodata"]
        STEP3["Step 3: readelf -Ws → .dynsym"]
        STEP4["Step 4: readelf -l → PT_INTERP"]
        STEP5["Step 5: readelf -h → e_type"]
        STEP6["Step 6: readelf -h → e_entry"]
        STEP7["Step 7: readelf -S → section offsets"]
        STEP8["Step 8: readelf -d → DT_NEEDED"]
        STEP9["Step 9: readelf -p → .comment"]
        STEP11["Step 11: objdump → main"]
        STEP12["Step 12: objdump → compute"]
    end
    
    MAGIC --> ELF_HEADER
    ELF_HEADER --> PROG_HEADERS
    ELF_HEADER --> SECT_HEADERS
    
    PROG_HEADERS --> INTERP
    SECT_HEADERS --> DYNSYM
    SECT_HEADERS --> DYNSTR
    SECT_HEADERS --> TEXT
    SECT_HEADERS --> RODATA
    SECT_HEADERS --> DYNAMIC
    SECT_HEADERS --> COMMENT
    
    DYNSYM --> MAIN_SYM
    DYNSYM --> COMPUTE_SYM
    DYNSYM --> PLT_SYMS
    
    ELF_HEADER -.-> STEP1
    RODATA -.-> STEP2
    DYNSYM -.-> STEP3
    INTERP -.-> STEP4
    ELF_HEADER -.-> STEP5
    ELF_HEADER -.-> STEP6
    SECT_HEADERS -.-> STEP7
    DYNAMIC -.-> STEP8
    COMMENT -.-> STEP9
    MAIN_SYM -.-> STEP11
    COMPUTE_SYM -.-> STEP12
```

**Sources:** [tasks/hello_world/task.md:5-23]()

## Symbol Stripping and Recovery

Steps 13-14 introduce the challenge of analyzing binaries without symbol information:

```mermaid
sequenceDiagram
    participant Student
    participant Original as hello_world<br/>(with symbols)
    participant Stripped as hello_world_stripped<br/>(no symbols)
    participant Analysis as Analysis Process
    
    Student->>Original: readelf -Ws
    Original-->>Student: Symbol table:<br/>main, compute, atoi@plt, printf@plt
    
    Student->>Student: cp hello_world hello_world_stripped
    Student->>Stripped: strip command
    Note over Stripped: Symbol table removed
    
    Student->>Stripped: readelf -Ws
    Stripped-->>Student: Empty/minimal symbol table
    
    Student->>Stripped: objdump -d --disassemble=main
    Stripped-->>Student: ERROR: Symbol 'main' not found
    
    Student->>Stripped: objdump -d -j .text
    Stripped-->>Student: Complete .text disassembly
    
    Student->>Analysis: Identify functions by:<br/>- PLT call patterns<br/>- Function prologues<br/>- Code structure
    Analysis-->>Student: main at 0xXXXX<br/>compute at 0xYYYY
```

**Sources:** [tasks/hello_world/task.md:33-45]()

## Reverse Engineering Tool Integration

The final phase transitions from command-line utilities to integrated reverse engineering environments:

| Tool | Binary Variant | Architecture Support | Key Features Used |
|------|---------------|---------------------|-------------------|
| **Ghidra** | `hello_world` (AArch64) | Full AArch64 support | Project creation, auto-analysis (AARCH64:LE:64), decompiler, string browser, cross-references |
| **Binary Ninja** | `hello_world.armv7` (ARMv7) | Free: ARMv7 only<br/>Licensed: All | Function navigation, IL/HLIL views, API imports analysis, decompiler comparison |

The task explicitly notes the architecture constraint for Binary Ninja Free users:

```mermaid
flowchart LR
    subgraph BINARIES["Available Binaries"]
        AARCH64["hello_world<br/>AArch64 (64-bit ARM)"]
        ARMV7["hello_world.armv7<br/>ARMv7 (32-bit ARM)"]
    end
    
    subgraph TOOLS["Analysis Tools"]
        GHIDRA_TOOL["Ghidra<br/>Free & Open Source"]
        BINJA_FREE["Binary Ninja Free<br/>Limited architectures"]
        BINJA_FULL["Binary Ninja Licensed<br/>All architectures"]
    end
    
    AARCH64 --> GHIDRA_TOOL
    AARCH64 --> BINJA_FULL
    ARMV7 --> GHIDRA_TOOL
    ARMV7 --> BINJA_FREE
    ARMV7 --> BINJA_FULL
    
    GHIDRA_TOOL -.->|Step 15| ANALYSIS1["Navigate to main/compute<br/>Use decompiler<br/>Compare to source"]
    BINJA_FREE -.->|Step 16| ANALYSIS2["Navigate to main/compute<br/>Use HLIL view<br/>Compare workflows"]
    
    AARCH64 x--x|Not supported| BINJA_FREE
```

**Sources:** [tasks/hello_world/task.md:50-63]()

## Task Deliverables and Assessment

The task is structured around 16 specific questions that require students to:

1. **Extract and report metadata** (Steps 1-10): Architecture, strings, imports, loader, executable type, entry point, section locations, shared libraries, compiler version
2. **Demonstrate disassembly skills** (Steps 11-12): Show disassembly of specific functions using symbols
3. **Work without symbols** (Steps 13-14): Explain the effect of stripping, locate functions by pattern recognition
4. **Use professional tools** (Steps 15-16): Navigate and explain program behavior using Ghidra and Binary Ninja decompilers

The task emphasizes understanding over memorization by requiring students to explain what they observe and justify their analytical choices (e.g., "briefly justify your choice" in Step 14).

**Sources:** [tasks/hello_world/task.md:5-62]()

## Connection to Workshop Progression

This task serves as the foundation for the entire workshop curriculum:

```mermaid
graph TD
    HELLO["4.1.1: Hello World Task<br/>ELF basics, tooling fundamentals"]
    
    subgraph BASIC["4.2: Basic Reverse Engineering"]
        LICENSE["4.2.1: License Check<br/>Uses: strings, readelf, patching"]
        GAME["4.2.2: Game Cracking<br/>Uses: symbol navigation, logic analysis"]
    end
    
    subgraph INTERMEDIATE["4.3: Intermediate Techniques"]
        KEYGEN1["4.3.1: Keygenning 1<br/>Uses: function analysis, algorithm reversal"]
        KEYGEN2["4.3.2: Keygenning 2<br/>Uses: advanced symbol interpretation"]
        STRING_ENC["4.3.3: String Encryption<br/>Uses: .rodata analysis, decryption identification"]
    end
    
    subgraph ADVANCED["4.4: Advanced Topics"]
        CRYPTO["4.4.1: Crypto Detection<br/>Uses: library call identification"]
        ANTI["4.4.2: Anti-Patching<br/>Uses: code integrity analysis"]
        OBFUSC["4.4.3: Obfuscation<br/>Uses: control flow reconstruction"]
    end
    
    HELLO -->|Teaches foundational skills| BASIC
    HELLO -->|Enables| INTERMEDIATE
    HELLO -->|Required for| ADVANCED
    
    HELLO -.->|ELF structure knowledge| LICENSE
    HELLO -.->|Disassembly skills| GAME
    HELLO -.->|Symbol table understanding| KEYGEN1
    HELLO -.->|Tool proficiency| OBFUSC
```

Students who cannot complete the hello_world task will struggle with all subsequent exercises, as this task establishes:
- The vocabulary of ELF analysis (sections, symbols, PLT, GOT)
- The workflow of iterative analysis (metadata → disassembly → decompilation)
- The muscle memory of tool invocation and output interpretation

**Sources:** [tasks/hello_world/task.md:1-3]()

---

