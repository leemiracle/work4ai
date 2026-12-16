<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)

</details>



This document provides a comprehensive technical overview of `diff.py`'s internal architecture. It explains the core systems, data structures, and execution flow from binary input to formatted output. The architecture is designed as a modular pipeline that supports multiple CPU architectures, diffing algorithms, and output formats.

For information about specific command-line options and their usage, see [Command-Line Interface](#4). For guidance on configuring the system for specific projects, see [Configuration Guide](#5). For advanced features like watch mode and HTML generation, see [Advanced Features](#6).

## System Overview

The `diff.py` architecture is organized as a pipeline with six major stages:

```mermaid
graph LR
    A["main()"]
    B["run_objdump()"]
    C["preprocess_objdump_out()"]
    D["process()"]
    E["do_diff()"]
    F["Formatter.table()"]
    G["Display"]
    
    A -->|"ObjdumpCommand"| B
    B -->|"raw assembly string"| C
    C -->|"normalized string"| D
    D -->|"List[Line]"| E
    E -->|"Diff"| F
    F -->|"formatted string"| G
    
    H["Config"]
    I["ProjectSettings"]
    J["ArchSettings"]
    
    H -.->|"configures"| B
    H -.->|"configures"| D
    H -.->|"configures"| E
    I -.->|"merged into"| H
    J -.->|"part of"| H
```

**Sources**: [diff.py:4406-4524](), [diff.py:532-592]()

## Core Data Structures

The system uses several key dataclasses to manage configuration and represent assembly instructions:

### Configuration Objects

```mermaid
classDiagram
    class ProjectSettings {
        +str arch_str
        +str objdump_executable
        +List[str] objdump_flags
        +List[str] build_command
        +str map_format
        +Optional[str] baseimg
        +Optional[str] myimg
        +Optional[str] mapfile
    }
    
    class Config {
        +ArchSettings arch
        +bool diff_obj
        +bool make
        +Formatter formatter
        +DiffMode diff_mode
        +int base_shift
        +str algorithm
        +Optional[Compress] compress
    }
    
    class ArchSettings {
        +str name
        +Pattern re_int
        +Pattern re_reg
        +Pattern re_imm
        +Pattern re_reloc
        +Set[str] branch_instructions
        +Type[AsmProcessor] proc
        +List[str] arch_flags
    }
    
    ProjectSettings --> Config : "merged into"
    Config --> ArchSettings : "contains"
```

The `ProjectSettings` dataclass [diff.py:439-457]() encapsulates project-specific configuration loaded from `diff_settings.py`, including paths to binaries, build commands, and objdump settings. The `create_project_settings()` function [diff.py:505-529]() constructs this from a settings dictionary.

The `Config` dataclass [diff.py:465-503]() holds runtime configuration that controls all aspects of the diffing process. It is constructed by `create_config()` [diff.py:532-592]() which merges command-line arguments with project settings. Key fields include:
- `arch`: The `ArchSettings` for the target architecture
- `formatter`: The output formatter (Plain, ANSI, HTML, or JSON)
- `diff_mode`: Controls single/normal/threeway diffing
- `algorithm`: Diffing algorithm ("levenshtein" or "difflib")

The `ArchSettings` dataclass [diff.py:2632-2650]() defines architecture-specific parameters including regex patterns for parsing assembly, instruction sets, and the `AsmProcessor` class to use. Instances are defined globally [diff.py:2876-3095]() for MIPS, ARM, x86, PowerPC, SH2/SH4, and m68k.

**Sources**: [diff.py:439-503](), [diff.py:505-592](), [diff.py:2632-2650](), [diff.py:2876-3095]()

### Assembly Line Representation

```mermaid
classDiagram
    class Line {
        +str mnemonic
        +str diff_row
        +str original
        +str normalized_original
        +str scorable_line
        +Optional[str] symbol
        +Optional[int] line_num
        +int line_group
        +Optional[int] branch_target
        +Optional[int] data_pool_addr
        +List[str] source_lines
    }
```

The `Line` dataclass [diff.py:3180-3196]() is the fundamental unit representing a single assembly instruction after parsing. It contains multiple representations of the same instruction:
- `original`: The instruction as it appears with relocations applied
- `normalized_original`: Normalized for architecture-specific features
- `diff_row`: Highly normalized (registers→`<reg>`, immediates→`<imm>`)
- `scorable_line`: Used for computing diff scores

This multi-level representation enables both precise comparison and flexible scoring strategies.

**Sources**: [diff.py:3180-3196]()

## Main Execution Flow

The `main()` function [diff.py:4406-4524]() orchestrates the entire execution:

```mermaid
flowchart TD
    A["main()"] --> B["parse_args()"]
    B --> C["diff_settings.apply()"]
    C --> D["create_project_settings()"]
    D --> E["create_config()"]
    
    E --> F{"Determine dump mode"}
    
    F -->|"--diff-elf-symbol"| G["dump_elf()"]
    F -->|"--diff-obj"| H["dump_objfile()"]
    F -->|"binary"| I["dump_binary()"]
    
    G --> J["run_objdump() base"]
    H --> J
    I --> J
    
    J --> K["run_objdump() my"]
    
    K --> L["Display(basedump, mydump)"]
    
    L --> M{"Output mode?"}
    
    M -->|"--no-pager"| N["display.run_diff()"]
    M -->|"--watch"| O["display.run_async()"]
    M -->|"normal"| P["display.run_sync()"]
    
    N --> Q[["print()"]]
    O --> R[["async loop"]]
    P --> S[["less pager"]]
```

The execution has three phases:

1. **Configuration Phase** [diff.py:4407-4417](): Parse command-line arguments, apply project settings from `diff_settings.py`, and create `Config` object.

2. **Dump Phase** [diff.py:4437-4467](): Based on the diffing mode, call one of:
   - `dump_elf()` [diff.py:1472-1517](): For diffing ELF files with `--diff-elf-symbol`
   - `dump_objfile()` [diff.py:1520-1557](): For object file diffing with `-o`
   - `dump_binary()` [diff.py:1560-1592](): For binary diffing (default)
   
   Each returns a tuple `(make_target, base_cmd, my_cmd)` containing `ObjdumpCommand` objects.

3. **Display Phase** [diff.py:4469-4521](): Create a `Display` object and run in one of three modes:
   - Direct output (`--no-pager` or `--format=html/json`)
   - Synchronous with pager (`display.run_sync()`)
   - Asynchronous watch mode (`display.run_async()`)

**Sources**: [diff.py:4406-4524](), [diff.py:1472-1592](), [diff.py:4269-4404]()

## Assembly Processing Pipeline

The assembly processing pipeline transforms raw objdump output into structured `Line` objects:

```mermaid
graph TB
    A["run_objdump()"]
    B["subprocess.run()"]
    C["preprocess_objdump_out()"]
    D["AsmProcessor.preprocess_objdump()"]
    E["process()"]
    F["parse line-by-line"]
    G["AsmProcessor.pre_process()"]
    H["AsmProcessor.process_reloc()"]
    I["AsmProcessor.normalize()"]
    J["AsmProcessor.post_process()"]
    K["List[Line]"]
    
    A --> B
    B -->|"raw objdump string"| C
    C -->|"restrict to function"| D
    D -->|"arch-specific prep"| E
    E --> F
    F --> G
    G -->|"for each reloc"| H
    H --> I
    I -->|"create Line"| E
    E -->|"all lines"| J
    J --> K
```

### run_objdump()

The `run_objdump()` function [diff.py:1151-1177]() executes objdump as a subprocess:

```python
# Constructs command:
[objdump_executable] + arch_flags + objdump_flags + flags + [target]
```

It passes the output to `preprocess_objdump_out()` along with optional binary data for relocation parsing.

**Sources**: [diff.py:1151-1177]()

### preprocess_objdump_out()

The `preprocess_objdump_out()` function [diff.py:1180-1207]() performs three tasks:
1. Restricts output to a specific function if `restrict` parameter is provided [diff.py:1193-1194]()
2. Strips the 6-line objdump header for full binary dumps [diff.py:1196-1198]()
3. Prepends `DATAREF` lines for object files with `.rodata` references [diff.py:1200-1204]()

It then delegates to the architecture-specific `AsmProcessor.preprocess_objdump()` [diff.py:1206-1207]() for any architecture-specific normalization (e.g., ARM32 jump table expansion [diff.py:1816-1846](), SH2 literal pool detection [diff.py:2232-2281]()).

**Sources**: [diff.py:1180-1207](), [diff.py:1816-1846](), [diff.py:2232-2281]()

### process()

The `process()` function [diff.py:3198-3455]() is the main parsing loop. For each line of assembly:

1. **Header/metadata detection** [diff.py:3222-3248](): Detects function labels, `DATAREF` lines, source file annotations
2. **Line number extraction** [diff.py:3288-3291](): Parses the hex address from the line
3. **Mnemonic/args splitting** [diff.py:3320-3327](): Separates instruction from arguments
4. **Pre-processing** [diff.py:3330](): Calls `AsmProcessor.pre_process()` for architecture-specific fixups
5. **Integer hexification** [diff.py:3340](): Converts decimal immediates to hex
6. **Relocation processing** [diff.py:3349-3359](): Processes any relocation lines following the instruction
7. **Normalization** [diff.py:3372](): Calls `AsmProcessor.normalize()` to create normalized versions
8. **Branch target detection** [diff.py:3387-3411](): Extracts branch target addresses

The result is a `Line` object [diff.py:3428-3445]() containing multiple representations.

After parsing all lines, `AsmProcessor.post_process()` [diff.py:3454]() performs final fixups like resolving data pool addresses [diff.py:1951-1968](), [diff.py:2554-2574]().

**Sources**: [diff.py:3198-3455](), [diff.py:1605-1629](), [diff.py:1951-1971]()

### AsmProcessor Hierarchy

Each architecture has a specialized `AsmProcessor` subclass:

```mermaid
classDiagram
    class AsmProcessor {
        <<base>>
        +preprocess_objdump(str) str
        +pre_process(str, str, Optional[str], Optional[str]) Tuple[str, str]
        +process_reloc(str, str) Tuple[str, Optional[str]]
        +normalize(str, str) str
        +post_process(List[Line]) None
        +is_end_of_function(str, str) bool
    }
    
    class AsmProcessorMIPS {
        +process_reloc()
        +is_end_of_function()
    }
    
    class AsmProcessorPPC {
        +pre_process()
        +process_reloc()
        +is_end_of_function()
    }
    
    class AsmProcessorARM32 {
        +preprocess_objdump()
        +process_reloc()
        +post_process()
    }
    
    class AsmProcessorAArch64 {
        +normalize()
    }
    
    class AsmProcessorSH2 {
        +preprocess_objdump()
        +process_reloc()
        +post_process()
    }
    
    AsmProcessor <|-- AsmProcessorMIPS
    AsmProcessor <|-- AsmProcessorPPC
    AsmProcessor <|-- AsmProcessorARM32
    AsmProcessor <|-- AsmProcessorAArch64
    AsmProcessor <|-- AsmProcessorSH2
```

- `AsmProcessorMIPS` [diff.py:1631-1683](): Handles MIPS relocations (`R_MIPS_LO16`, `R_MIPS_HI16`, etc.)
- `AsmProcessorPPC` [diff.py:1685-1786](): Normalizes `sda21` relocations, handles branch relocations
- `AsmProcessorARM32` [diff.py:1808-1972](): Preprocesses jump tables, handles data pool references
- `AsmProcessorAArch64` [diff.py:1974-2022](): Normalizes ADRP+LDR/ADD pairs for GOT access
- `AsmProcessorSH2` [diff.py:2214-2581](): Complex preprocessing for literal pools and jump tables
- `AsmProcessorX86` [diff.py:2024-2193](), `AsmProcessorM68k` [diff.py:2583-2630]()

**Sources**: [diff.py:1595-1630](), [diff.py:1631-2630](), [diff.py:2632-2650]()

## Diffing Engine

The diffing engine compares two lists of `Line` objects and produces a scored diff:

```mermaid
graph TB
    A["do_diff(lines1, lines2)"]
    B["diff_lines()"]
    C["diff_sequences()"]
    D["Levenshtein.opcodes() / difflib"]
    E["align pairs"]
    F["format_fields()"]
    G["score_diff_lines()"]
    H["diff_sameline()"]
    I["Diff object"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### diff_lines()

The `diff_lines()` function [diff.py:3566-3589]() is the entry point. It:
1. Calls `diff_sequences()` [diff.py:3531-3563]() to compute edit operations
2. Uses the Levenshtein library [diff.py:3560-3562]() or Python's difflib [diff.py:3524-3528]()
3. Returns a list of `(Optional[Line], Optional[Line])` pairs

The algorithm choice is controlled by `config.algorithm` [diff.py:340-345]().

**Sources**: [diff.py:3531-3589](), [diff.py:3524-3528]()

### do_diff()

The `do_diff()` function [diff.py:3756-4041]() processes the aligned line pairs:

1. **Branch target resolution** [diff.py:3773-3782](): Builds branch target sets for visualization
2. **Trim NOPs** [diff.py:3784-3785](): Removes trailing NOPs from both sides
3. **Line number mapping** [diff.py:3789-3799](): Creates mapping from target to base line numbers
4. **Format each pair** [diff.py:3801-4035](): For each `(line1, line2)` pair:
   - Determine the format color based on difference type [diff.py:3802-3803]()
   - Apply field-level formatting [diff.py:3834-3912](): Compares registers, immediates, stack offsets
   - Handle branch target retargeting [diff.py:3838-3860](): Adjusts branch targets for alignment
   - Call `diff_sameline()` [diff.py:3865-3869]() to check for regalloc/stack differences
5. **Compute score** [diff.py:4039](): Call `score_diff_lines()`

**Sources**: [diff.py:3756-4041](), [diff.py:3592-3653]()

### Scoring System

The `score_diff_lines()` function [diff.py:3655-3724]() implements the scoring algorithm:

```mermaid
graph TD
    A["score_diff_lines()"]
    B["For each line pair"]
    C{"Same mnemonic?"}
    D["diff_sameline()"]
    E["Count penalties"]
    F["Track deletions/insertions"]
    G["Match common items"]
    H["Compute final score"]
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| F
    D --> E
    E --> B
    F --> B
    B --> G
    G --> H
```

The scoring considers:
- **Stack differences** [diff.py:3605-3612](): Compares stack pointer offsets, penalty = offset difference × `penalty_stackdiff`
- **Regalloc differences** [diff.py:3635-3650](): Counts field mismatches, penalty = count × `penalty_regalloc`
- **Reordering** [diff.py:3708-3716](): Instructions present in both but at different positions, penalty × `penalty_reordering`
- **Insertions/deletions** [diff.py:3713-3715](): New or removed instructions, penalty × `penalty_insertion/deletion`

Default penalties are defined in `Config` [diff.py:497-502]():
```python
penalty_stackdiff = 1
penalty_regalloc = 5
penalty_reordering = 60
penalty_insertion = 100
penalty_deletion = 100
```

**Sources**: [diff.py:3655-3724](), [diff.py:3592-3653](), [diff.py:497-502]()

## Output Generation

The output system converts the diff into formatted text:

```mermaid
graph LR
    A["Diff object"]
    B["align_diffs()"]
    C["TableData"]
    D["Formatter.table()"]
    E["formatted string"]
    F["Display"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

### Formatter Hierarchy

```mermaid
classDiagram
    class Formatter {
        <<abstract>>
        +apply_format(str, Format) str
        +table(TableData) str
        +apply(Text) str
    }
    
    class PlainFormatter {
        +int column_width
        +apply_format() str
        +table() str
    }
    
    class AnsiFormatter {
        +int column_width
        +apply_format() str
        +table() str
    }
    
    class HtmlFormatter {
        +apply_format() str
        +table() str
    }
    
    class JsonFormatter {
        +str arch_str
        +table() str
        +raw() Dict
    }
    
    Formatter <|-- PlainFormatter
    Formatter <|-- AnsiFormatter
    Formatter <|-- HtmlFormatter
    Formatter <|-- PythonFormatter
    PythonFormatter <|-- JsonFormatter
```

The `Formatter` abstract base class [diff.py:765-782]() defines the interface:
- `apply_format(chunk, Format)`: Apply formatting to a text chunk
- `table(TableData)`: Format the entire diff table
- `apply(Text)`: Apply formatting to a `Text` object

Implementations:
- `PlainFormatter` [diff.py:784-795](): No formatting, plain text
- `AnsiFormatter` [diff.py:798-874](): Terminal colors using colorama [diff.py:807-839]()
- `HtmlFormatter` [diff.py:877-917](): HTML with CSS classes
- `JsonFormatter` [diff.py:995-999](): JSON output extending `PythonFormatter` [diff.py:921-992]()

The formatter is selected in `create_config()` based on `--format` [diff.py:535-545]().

**Sources**: [diff.py:765-999](), [diff.py:535-545]()

### align_diffs()

The `align_diffs()` function [diff.py:4102-4189]() handles multi-column alignment for threeway diffs:

1. **Normal/Twoway mode** [diff.py:4158-4166](): Simply pairs each line with itself (TARGET | CURRENT)
2. **Threeway mode** [diff.py:4107-4146](): Chunks insertions/deletions and interdiffs them
   - Uses `chunk_diff_lines()` [diff.py:4044-4060]() to identify insertion chunks
   - Runs `difflib.SequenceMatcher` [diff.py:4120-4132]() to align the chunks
   - Produces (TARGET | CURRENT | PREVIOUS) columns
3. **Single mode** [diff.py:4150-4157](): Single column view
4. **Apply compression** [diff.py:4167-4168](): Calls `compress_matching()` [diff.py:4063-4099]() if enabled

The result is a `TableData` object [diff.py:756-762]() containing headers and formatted line tuples.

**Sources**: [diff.py:4102-4189](), [diff.py:4044-4099](), [diff.py:756-762]()

### Display Class

The `Display` class [diff.py:4269-4403]() manages the interactive pager:

```mermaid
stateDiagram-v2
    [*] --> Initialized: Display(basedump, mydump)
    Initialized --> Diffing: run_diff()
    Diffing --> Formatted: formatter.table()
    Formatted --> Pager: run_less()
    
    state Pager {
        [*] --> Buffer: tail subprocess
        Buffer --> Less: less subprocess
    }
    
    Pager --> [*]: user exits
    Pager --> Diffing: file change (watch mode)
```

Key methods:
- `run_diff()` [diff.py:4289-4314](): Processes dumps and returns formatted output
- `run_less()` [diff.py:4316-4332](): Pipes output through `tail` then `less` [diff.py:4323-4326]()
- `run_sync()` [diff.py:4334-4338](): Synchronous one-shot display
- `run_async()` [diff.py:4340-4349](): Asynchronous watch mode with `display_thread()` [diff.py:4350-4372]()
- `update()` [diff.py:4379-4397](): Refreshes the display when files change

In watch mode, the `Display` object receives file change notifications via a queue [diff.py:4278]() populated by `debounced_fs_watch()` [diff.py:4192-4266]() using the watchdog library.

**Sources**: [diff.py:4269-4403](), [diff.py:4192-4266](), [diff.py:631-638]()

---

