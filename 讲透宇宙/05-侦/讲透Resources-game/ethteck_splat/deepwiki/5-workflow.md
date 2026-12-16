<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 5 Workflow · fetched 2026-11-16 -->

# Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [README.md](README.md)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)

</details>



This page describes the typical workflow when using splat for decompilation projects. It outlines the iterative process of configuring, splitting, and decompiling binary files to produce maintainable source code. For information about the specific phases of splat's operation, see [Scan and Split Phases](#5.1).

Sources: [docs/General-Workflow.md:1-2](), [docs/Home.md:16-20]()

## Splat Operation Overview

Splat operates in two distinct phases:

1. **Scan Phase**: Makes a first pass over the data, performing initial disassembly of code and data
2. **Split Phase**: Uses information gathered during the scan phase to write files and data to disk

After these phases complete, splat outputs a linker script that can be used to rebuild the input file.

```mermaid
flowchart TD
    subgraph "Input"
        ROM["ROM/Binary File"]
        CONFIG["YAML Configuration"]
        SYMBOLS["Symbol Addresses (Optional)"]
    end

    subgraph "Splat Process"
        SCAN["Scan Phase"]
        SPLIT["Split Phase"]
        LS["Linker Script Generation"]
    end

    subgraph "Output"
        ASM["Assembly Files (.s)"]
        C["C Files (.c)"]
        DATA["Data Files (.data.s)"]
        RODATA["Rodata Files (.rodata.s)"]
        BSS["BSS Files (.bss.s)"]
        LDSCRIPT["Linker Script (.ld)"]
        ASSETS["Asset Files (.png, etc.)"]
    end

    ROM --> SCAN
    CONFIG --> SCAN
    SYMBOLS --> SCAN
    
    SCAN --> SPLIT
    SPLIT --> LS
    
    SPLIT --> ASM
    SPLIT --> C
    SPLIT --> DATA
    SPLIT --> RODATA
    SPLIT --> BSS
    SPLIT --> ASSETS
    
    LS --> LDSCRIPT
```

Sources: [docs/Home.md:16-20]()

## General Workflow Steps

The workflow with splat typically follows an iterative process as you gradually migrate code from binary to source:

```mermaid
flowchart LR
    subgraph "Initial Setup"
        INITIAL["Create Initial Configuration"]
    end
    
    subgraph "Segment Analysis"
        PAIR["Pair Rodata with ASM Sections"]
    end
    
    subgraph "Disassembly"
        DISASM["Disassemble Text, Data, Rodata"]
    end
    
    subgraph "Decompilation"
        DECOMP_TEXT["Decompile Text (Functions)"]
        DECOMP_DATA["Decompile Data/Rodata"]
        DECOMP_BSS["Decompile BSS"]
    end
    
    INITIAL --> PAIR
    PAIR --> DISASM
    DISASM --> DECOMP_TEXT
    DECOMP_TEXT --> DECOMP_DATA
    DECOMP_DATA --> DECOMP_BSS
    
    DECOMP_BSS -->|"Iterate for next segment"| PAIR
```

Sources: [docs/General-Workflow.md:5-267]()

## 1. Initial Configuration

After installing splat and setting up your project, you'll start with an initial configuration file in YAML format. This specifies how to split your binary into code, data, rodata, and bss segments.

```yaml
- name: main
  type: code
  start: 0x1060
  vram: 0x80070C60
  follows_vram: entry
  bss_size: 0x3AE70
  subsegments:
      - [0x1060, asm]
      # ... additional `asm` sections
      - [0x25C20, asm, energy_orb_wave]
      # ... additional `asm` sections
      - [0x2E450, data]
      - [0x3E330, rodata]
      # ... additional `rodata` sections
      - { start: 0x3F1B0, type: bss, vram: 0x800E9C20 }

- [0x3F1B0, bin]
```

The initial configuration typically contains:
- Code segments broken down into `asm` subsegments
- `data` segments for initialized data
- `rodata` segments for read-only data
- `bss` segments for uninitialized data

Sources: [docs/General-Workflow.md:5-29]()

## 2. Matching Rodata to ASM Sections

Before converting `asm` sections to `c` files, it's recommended to pair `rodata` sections with their corresponding `asm` sections. Splat provides hints about which `rodata` segments are referenced by which `asm` segments:

```
Rodata segment '3EE10' may belong to the text segment 'energy_orb_wave'
    Based on the usage from the function func_0xXXXXXXXX to the symbol D_800AEA10
```

To pair these sections, add the name of the text segment to the `rodata` segment:

```yaml
- [0x3EE10, rodata, energy_orb_wave] # paired with text segment named "energy_orb_wave"
```

This process can involve troubleshooting multiple rodata segments for a single text segment or multiple text segments referring to the same rodata segment.

```mermaid
flowchart TD
    subgraph "Before Pairing"
        TEXT1["Text Segment (energy_orb_wave)"]
        RODATA1["Rodata Segment (3EE10)"]
        TEXT1 -.->|"references"| RODATA1
    end
    
    subgraph "After Pairing"
        TEXT2["Text Segment (energy_orb_wave)"]
        RODATA2["Rodata Segment (3EE10, energy_orb_wave)"]
        TEXT2 -->|"paired with"| RODATA2
    end
```

Sources: [docs/General-Workflow.md:31-92]()

## 3. Disassembly of Text, Data, and Rodata

Once segments are properly paired, you can begin the disassembly process by changing `asm` segments to `c` segments:

```yaml
- [0x25C20, c, energy_orb_wave]
# ...
- [0x3EE10, rodata, energy_orb_wave]
```

This will:
1. Disassemble the ROM at the specified address as code
2. Create individual `.s` files for each function found in `{asm_path}/nonmatchings/energy_orb_wave/<function_name>.s`
3. Generate data and rodata files at `{asm_path}/energy_orb_wave.data.s` and `{asm_path}/energy_orb_wave.rodata.s`
4. Generate a C file at `{src_path}/energy_orb_wave.c` containing macros to include the disassembled function assembly

```mermaid
flowchart TD
    subgraph "Configuration Change"
        CONFIG["Change 'asm' to 'c' in YAML"]
    end
    
    subgraph "Splat Processing"
        DISASM["Run Splat"]
    end
    
    subgraph "Output Files"
        FUNC_ASM["Function Assembly Files
        {asm_path}/nonmatchings/energy_orb_wave/*.s"]
        
        DATA_ASM["Data Assembly File
        {asm_path}/energy_orb_wave.data.s"]
        
        RODATA_ASM["Rodata Assembly File
        {asm_path}/energy_orb_wave.rodata.s"]
        
        C_FILE["C File with Assembly Macros
        {src_path}/energy_orb_wave.c"]
    end
    
    CONFIG --> DISASM
    DISASM --> FUNC_ASM
    DISASM --> DATA_ASM
    DISASM --> RODATA_ASM
    DISASM --> C_FILE
```

The generated C file includes macros to incorporate the assembly code. Different compilers require different macros:
- **GCC**: `INCLUDE_ASM` & `INCLUDE_RODATA` (for text/rodata respectively)
- **IDO**: `GLOBAL_ASM`
- **MWCC**: Requires special tools like [mwccgap](https://github.com/mkst/mwccgap)

Additionally, the disassembly process relies on assembly macros like `glabel`, `dlabel`, and `jlabel` typically defined in an `include/macro.inc` file.

Sources: [docs/General-Workflow.md:94-208]()

## 4. Decompiling Text (Functions)

The decompilation process involves an iterative back-and-forth between `.c` and `.s` files:

1. Edit the `data.s` and `rodata.s` files to add/fix symbols at the proper locations
2. Decompile functions one by one in the C file
3. Declare necessary external symbols (`extern`s) in the C file

During this process, the linker script links:
- `.text` (only) from the `.o` built from your C file
- `.data` (only) from the `.o` built from your data assembly file
- `.rodata` (only) from the `.o` built from your rodata assembly file

```mermaid
flowchart TD
    subgraph "Manual Work"
        EDIT_ASM["Edit Assembly Files
        - Add/Fix Symbols
        - Adjust Labels"]
        
        DECOMP["Decompile Functions in C File
        - Convert Assembly to C
        - Declare External Symbols"]
        
        TEST["Test Compilation
        - Fix Errors
        - Verify Binary Match"]
    end
    
    subgraph "Linking Process"
        COMPILE["Compile Source Files"]
        LINK["Link Object Files"]
    end
    
    EDIT_ASM --> DECOMP
    DECOMP --> TEST
    TEST -->|"Errors"| EDIT_ASM
    TEST -->|"Success"| NEXT["Move to Next Function"]
    
    TEST --> COMPILE
    COMPILE --> LINK
```

Sources: [docs/General-Workflow.md:214-225]()

## 5. Decompiling Data and Rodata

Once functions are decompiled, you can migrate data to the C file using raw values, arrays, or structs as appropriate. To link the data/rodata from the compiled C file (instead of from assembly), change the subsegments in your YAML from:

```yaml
- [0x42100, c, energy_orb_wave]
- [0x42200, data, energy_orb_wave]     # extract data as energy_orb_wave.data.s
- [0x42300, rodata, energy_orb_wave]   # extract rodata as energy_orb_wave.rodata.s
```

to:

```yaml
- [0x42100, c, energy_orb_wave]
- [0x42200, .data, energy_orb_wave]    # take .data from compiled energy_orb_wave.c
- [0x42300, .rodata, energy_orb_wave]  # take .rodata from compiled energy_orb_wave.c
```

If you've enabled `auto_link_sections` and data is fully migrated, you can simplify further:

```yaml
- [0x42100, c, energy_orb_wave]
- [0x42200]  # Splat will add appropriate linker script entries
```

Sources: [docs/General-Workflow.md:226-256]()

## 6. Decompiling BSS

BSS (Block Started by Symbol) segments contain uninitialized data and work similarly to data/rodata segments. However, since BSS is usually discarded from the final binary, it can be trickier to migrate.

The BSS segment initially creates assembly files containing `space` directives. To use the BSS section from your C file, use the `.bss` segment type in your YAML configuration.

Sources: [docs/General-Workflow.md:258-265]()

## Completion

When the process is complete:
- `.text`, `.data`, `.rodata`, and `.bss` are linked from the object file built from your C file
- The original assembly files (function .s files, data.s, and rodata.s files) can be deleted

This process is repeated for each segment in your binary until the entire file is decompiled.

```mermaid
flowchart LR
    subgraph "Initial State"
        BINARY["Binary ROM/Executable"]
    end
    
    subgraph "Intermediate State"
        C_ASM["Mix of C and Assembly"]
    end
    
    subgraph "Final State"
        C_ONLY["Pure C Implementation"]
    end
    
    BINARY -->|"Disassembly"| C_ASM
    C_ASM -->|"Decompilation"| C_ONLY
    C_ONLY -->|"Compiles to"| REBUILD["Binary that matches original"]
```

Sources: [docs/General-Workflow.md:267]()

## Segment Type Transformation During Workflow

As you progress through the workflow, segment types evolve:

```mermaid
flowchart LR
    subgraph "Initial Configuration"
        ASM["asm"]
        DATA1["data"]
        RODATA1["rodata"]
        BSS1["bss"]
    end
    
    subgraph "Disassembly Phase"
        C1["c"]
        DATA2["data"]
        RODATA2["rodata"]
        BSS2["bss"]
    end
    
    subgraph "Decompilation Phase"
        C2["c"]
        DATA3[".data"]
        RODATA3[".rodata"]
        BSS3[".bss"]
    end
    
    subgraph "Complete Decompilation"
        C3["c"]
        AUTO["auto_link_sections"]
    end
    
    ASM --> C1
    DATA1 --> DATA2
    RODATA1 --> RODATA2
    BSS1 --> BSS2
    
    C1 --> C2
    DATA2 --> DATA3
    RODATA2 --> RODATA3
    BSS2 --> BSS3
    
    C2 --> C3
    DATA3 --> AUTO
    RODATA3 --> AUTO
    BSS3 --> AUTO
```

This diagram shows how segment types transform from the initial configuration through complete decompilation, with the dot-prefixed types (`.data`, `.rodata`, `.bss`) indicating that those sections come from the compiled C file rather than from assembly.

Sources: [docs/General-Workflow.md]()

---

