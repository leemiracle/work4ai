<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 5 Configuration Guide · fetched 2026-11-16 -->

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)
- [diff_settings.py](diff_settings.py)

</details>



This guide explains how to configure asm-differ for specific projects and use cases. It covers both **project-specific configuration** (the `diff_settings.py` file) and **runtime configuration** (command-line arguments), and describes how these two configuration sources interact to control the tool's behavior.

For detailed information on specific configuration options, see:
- **Project settings file format and options**: [Project Settings (diff_settings.py)](#5.1)
- **Command-line argument reference and precedence**: [Runtime Configuration Options](#5.2)
- **Complete command-line interface documentation**: [Command-Line Interface](#4)

## Configuration System Overview

asm-differ uses a two-tier configuration system that separates project-specific defaults from runtime customization:

1. **Project Configuration** (`diff_settings.py`): Persistent settings shared across all users of a project, such as binary paths, map file formats, and architecture specifications
2. **Runtime Configuration** (command-line arguments): Session-specific overrides and operational flags like watch mode, output format, and display options

**Configuration Flow Diagram**

```mermaid
graph TB
    DiffSettingsPy["diff_settings.py<br/>apply(config, args)"]
    CLIArgs["Command-Line Arguments<br/>(parsed by argparse)"]
    
    ConfigDict["config: Dict[str, Any]"]
    ArgsNamespace["args: argparse.Namespace"]
    
    CreatePS["create_project_settings()<br/>diff.py:505-529"]
    CreateConfig["create_config()<br/>diff.py:532-591"]
    
    ProjectSettings["ProjectSettings dataclass<br/>arch_str, baseimg, myimg,<br/>mapfile, build_command, etc."]
    Config["Config dataclass<br/>arch, formatter, diff_mode,<br/>show_branches, etc."]
    
    DiffingPipeline["Diffing Pipeline<br/>(run_objdump, process, do_diff)"]
    
    DiffSettingsPy -->|populates| ConfigDict
    CLIArgs -->|parsed into| ArgsNamespace
    
    ConfigDict -->|passed to| CreatePS
    ArgsNamespace -->|used by| DiffSettingsPy
    
    CreatePS -->|constructs| ProjectSettings
    ProjectSettings -->|passed to| CreateConfig
    ArgsNamespace -->|passed to| CreateConfig
    
    CreateConfig -->|constructs| Config
    Config -->|controls| DiffingPipeline
```

Sources: [diff.py:53-60](), [diff.py:439-457](), [diff.py:465-502](), [diff.py:505-591](), [diff_settings.py:1-12]()

## Configuration Sources and Priority

The configuration system merges settings from multiple sources with the following precedence (highest to lowest):

| Priority | Source | Purpose | Examples |
|----------|--------|---------|----------|
| 1 (Highest) | Command-line arguments | Runtime overrides | `--format=html`, `-w`, `--algorithm=difflib` |
| 2 | `diff_settings.py` via `args` | Dynamic project settings | Using `args.diff_obj` to set different paths |
| 3 (Lowest) | `diff_settings.py` defaults | Static project settings | `config["baseimg"] = "target.bin"` |

**Configuration Merging Diagram**

```mermaid
graph LR
    subgraph "Project Level"
        DS[diff_settings.py]
    end
    
    subgraph "Runtime Level"
        CLI[Command-Line Args]
    end
    
    subgraph "Intermediate Objects"
        Dict[config dict]
        Args[args namespace]
    end
    
    subgraph "Final Configuration"
        PS[ProjectSettings]
        Cfg[Config]
    end
    
    DS -->|apply function| Dict
    CLI --> Args
    Args -.->|available to| DS
    
    Dict -->|create_project_settings| PS
    PS -->|input to| Cfg
    Args -->|create_config| Cfg
    
    Cfg -->|final config| Pipeline[diff.py pipeline]
```

Sources: [diff.py:53-60](), [diff.py:505-591](), [diff_settings.py:1-12]()

### How Settings Are Applied

The configuration process follows this sequence:

1. **Load `diff_settings.py`**: The file is imported from the current working directory
2. **Parse command-line arguments**: The `argparse` parser processes `sys.argv`
3. **Invoke `apply()` function**: `diff_settings.apply(config, args)` populates a dictionary
4. **Create `ProjectSettings`**: `create_project_settings()` converts the dictionary to a dataclass
5. **Create `Config`**: `create_config()` merges `ProjectSettings` and `args` into the final configuration
6. **Run diffing pipeline**: All components use the `Config` object

Sources: [diff.py:53-60](), [diff.py:67-398](), [diff.py:505-591]()

## Configuration Dataclasses

### ProjectSettings Structure

The `ProjectSettings` dataclass stores project-specific configuration that rarely changes:

```mermaid
classDiagram
    class ProjectSettings {
        +str arch_str
        +str objdump_executable
        +List~str~ objdump_flags
        +List~str~ build_command
        +str map_format
        +str build_dir
        +int map_address_offset
        +Optional~str~ baseimg
        +Optional~str~ myimg
        +Optional~str~ mapfile
        +Optional~List~str~~ source_directories
        +List~str~ source_extensions
        +bool show_line_numbers_default
        +bool disassemble_all
        +Dict~str,int~ reg_categories
        +str expected_dir
    }
```

| Field | Type | Purpose | Default/Example |
|-------|------|---------|-----------------|
| `arch_str` | `str` | Architecture identifier | `"mips"`, `"ppc"`, `"aarch64"`, `"arm32"`, `"x86"`, `"sh2"`, `"sh4"`, `"m68k"` |
| `baseimg` | `Optional[str]` | Path to target binary | `"target.bin"` |
| `myimg` | `Optional[str]` | Path to current binary | `"source.bin"` |
| `mapfile` | `Optional[str]` | Path to linker map | `"build.map"` |
| `objdump_executable` | `str` | objdump binary to use | Auto-detected or `"mips-linux-gnu-objdump"` |
| `objdump_flags` | `List[str]` | Extra objdump flags | `[]` |
| `build_command` | `List[str]` | Build system invocation | `["make"]` or `["make", "-j4"]` |
| `map_format` | `str` | Map file format | `"gnu"`, `"mw"`, `"ms"` |
| `build_dir` | `str` | Build output directory | `"build/"` |
| `expected_dir` | `str` | Expected/OK object files | `"expected/"` |
| `source_directories` | `Optional[List[str]]` | Source code locations | `["."]`, `["src", "include"]` |
| `source_extensions` | `List[str]` | Source file extensions | `[".c", ".h", ".cpp", ".hpp", ".s"]` |
| `show_line_numbers_default` | `bool` | Default line number display | `True` |
| `disassemble_all` | `bool` | Use `-D` instead of `-d` | `False` |
| `reg_categories` | `Dict[str, int]` | Register grouping penalties | `{}` |
| `map_address_offset` | `int` | Address adjustment for map | `0` |

Sources: [diff.py:439-457]()

### Config Structure

The `Config` dataclass represents the final runtime configuration after merging:

```mermaid
classDiagram
    class Config {
        +ArchSettings arch
        +bool diff_obj
        +Optional~str~ file
        +bool make
        +bool source_old_binutils
        +str diff_section
        +bool inlines
        +int max_function_size_lines
        +int max_function_size_bytes
        +Formatter formatter
        +DiffMode diff_mode
        +int base_shift
        +int skip_lines
        +Optional~Compress~ compress
        +bool show_rodata_refs
        +bool show_branches
        +bool show_line_numbers
        +bool show_source
        +Optional~int~ stop_at_ret
        +bool ignore_large_imms
        +bool ignore_addr_diffs
        +str algorithm
        +Dict~str,int~ reg_categories
        +bool diff_function_symbols
        +bool score_stack_differences
        +int penalty_stackdiff
        +int penalty_regalloc
        +int penalty_reordering
        +int penalty_insertion
        +int penalty_deletion
    }
    
    class ArchSettings {
        +str name
        +Pattern re_int
        +Pattern re_comment
        +Pattern re_reg
        +Pattern re_sprel
        +Pattern re_large_imm
        +Pattern re_imm
        +Pattern re_reloc
        +Set~str~ branch_instructions
        +Set~str~ instructions_with_address_immediates
        +Set~str~ forbidden
        +List~str~ arch_flags
        +Set~str~ branch_likely_instructions
        +Type~AsmProcessor~ proc
        +Optional~bool~ big_endian
        +Set~str~ delay_slot_instructions
    }
    
    class Formatter {
        <<abstract>>
        +apply_format(chunk, f) str
        +table(data) str
        +apply(text) str
    }
    
    class DiffMode {
        <<enumeration>>
        SINGLE
        SINGLE_BASE
        NORMAL
        THREEWAY_PREV
        THREEWAY_BASE
    }
    
    Config --> ArchSettings
    Config --> Formatter
    Config --> DiffMode
```

Sources: [diff.py:465-502](), [diff.py:2632-2649](), [diff.py:43-48](), [diff.py:765-783]()

## Key Configuration Categories

### Architecture Configuration

Architecture settings are selected by the `arch_str` field in `ProjectSettings` and determine assembly syntax, relocation handling, and processor-specific behaviors:

```mermaid
graph TB
    ArchStr["config['arch'] = 'mips'"]
    GetArch["get_arch(arch_str)<br/>diff.py:624-628"]
    
    ArchSettings["ArchSettings instance<br/>MIPS_SETTINGS"]
    
    Processor["AsmProcessor subclass<br/>e.g., AsmProcessorMIPS"]
    
    Patterns["Regex Patterns<br/>re_int, re_reg, re_reloc, etc."]
    Flags["objdump Flags<br/>arch_flags"]
    Instructions["Instruction Sets<br/>branch_instructions,<br/>delay_slot_instructions"]
    
    ArchStr -->|passed to| GetArch
    GetArch -->|returns| ArchSettings
    
    ArchSettings --> Processor
    ArchSettings --> Patterns
    ArchSettings --> Flags
    ArchSettings --> Instructions
    
    Processor -->|used in| ProcessingPipeline[Assembly Processing]
    Patterns -->|used in| ProcessingPipeline
    Flags -->|used in| Objdump[run_objdump]
    Instructions -->|used in| NormalizationLogic[Normalization]
```

**Supported Architectures:**

| `arch_str` Value | Architecture | Processor Class | Notes |
|------------------|--------------|-----------------|-------|
| `"mips"` | MIPS | `AsmProcessorMIPS` | Default, supports MIPS32/64 |
| `"ppc"` | PowerPC | `AsmProcessorPPC` | GameCube, Wii, PS3 |
| `"aarch64"` | ARM64 | `AsmProcessorAArch64` | Modern ARM (64-bit) |
| `"arm32"` | ARM32 | `AsmProcessorARM32` | Classic ARM (32-bit) |
| `"x86"` | x86/x86_64 | `AsmProcessorX86` | Intel/AMD |
| `"sh2"` | SH-2 | `AsmProcessorSH2` | SuperH, also used for SH-4 |
| `"sh4"` | SH-4 | `AsmProcessorSH2` | Uses SH-2 processor |
| `"m68k"` | Motorola 68000 | `AsmProcessorM68k` | 68k family |

Sources: [diff.py:624-628](), [diff.py:2632-2649](), [diff.py:1631-2629]()

### Build and Object Dump Configuration

These settings control how binaries are built and disassembled:

| Configuration | Field/Argument | Purpose | Values |
|---------------|----------------|---------|--------|
| **Build system** | `build_command` | Command to rebuild | `["make"]`, `["ninja"]` |
| **objdump binary** | `objdump_executable` | Disassembler tool | Auto-detected or explicit path |
| **objdump flags** | `objdump_flags` | Extra disassembly flags | `[]`, `["--prefix=/path"]` |
| **Diff mode** | `-o`/`--diff_obj` | Object file diffing | Boolean flag |
| **ELF symbol** | `-e`/`--diff_elf_symbol` | ELF function diffing | Symbol name |
| **Section** | `-j`/`--section` | Output section to diff | `".text"` (default) |
| **Auto-build** | `-m`/`--make` | Run build before diff | Boolean flag |

Sources: [diff.py:136-142](), [diff.py:152-159](), [diff.py:176-182](), [diff.py:218-223](), [diff_settings.py:1-12]()

### Display and Output Configuration

Control how diffs are formatted and displayed:

```mermaid
graph LR
    subgraph "Output Format Selection"
        FormatArg["--format argument"]
        
        FormatArg --> PlainFmt[PlainFormatter]
        FormatArg --> AnsiFmt[AnsiFormatter]
        FormatArg --> HtmlFmt[HtmlFormatter]
        FormatArg --> JsonFmt[JsonFormatter]
    end
    
    subgraph "Display Options"
        ShowSource["--source<br/>show_source"]
        ShowLineNums["--line-numbers<br/>show_line_numbers"]
        ShowBranches["--show-branches<br/>show_branches"]
        ShowRodata["--show-rodata-refs<br/>show_rodata_refs"]
    end
    
    subgraph "Compression"
        CompressMatch["-U N<br/>compress_matching"]
        CompressSame["-V N<br/>compress_sameinstr"]
    end
    
    PlainFmt --> OutputPipeline[Output Generation]
    AnsiFmt --> OutputPipeline
    HtmlFmt --> OutputPipeline
    JsonFmt --> OutputPipeline
    
    ShowSource --> Rendering[Line Rendering]
    ShowLineNums --> Rendering
    ShowBranches --> Rendering
    ShowRodata --> Rendering
    
    CompressMatch --> Filtering[Output Filtering]
    CompressSame --> Filtering
```

**Formatter Options:**

| Format | Class | Use Case | Pager Compatible |
|--------|-------|----------|------------------|
| `color` | `AnsiFormatter` | Terminal viewing (default) | Yes |
| `plain` | `PlainFormatter` | Plain text, scripts | Yes |
| `html` | `HtmlFormatter` | Web pages, reports | No (implies `--no-pager`) |
| `json` | `JsonFormatter` | Machine processing, APIs | No (implies `--no-pager`) |

**Display Flags:**

| Flag | Default | Purpose |
|------|---------|---------|
| `-c`/`--source` | Off | Show source code alongside assembly |
| `-C`/`--source-old-binutils` | Off | Legacy binutils source support |
| `-L`/`--line-numbers` | Per project | Show source line numbers |
| `-B`/`--no-show-branches` | Show | Hide branch visualization |
| `-R`/`--no-show-rodata-refs` | Show | Hide .rodata references |
| `-U N`/`--compress-matching` | Off | Compress N-line matching sections |
| `-V N`/`--compress-sameinstr` | Off | Compress same-instruction sections |

Sources: [diff.py:161-204](), [diff.py:256-268](), [diff.py:363-386](), [diff.py:532-591]()

### Diff Algorithm Configuration

Configure how differences are computed and scored:

```mermaid
graph TB
    Algorithm["--algorithm<br/>(levenshtein|difflib)"]
    
    Levenshtein["levenshtein<br/>Minimum edit distance"]
    Difflib["difflib<br/>Long equal sections"]
    
    Algorithm --> Levenshtein
    Algorithm --> Difflib
    
    Levenshtein --> DiffLines["diff_lines()<br/>diff.py"]
    Difflib --> DiffLines
    
    Scoring["Scoring Penalties"]
    
    StackDiff["penalty_stackdiff = 1"]
    RegAlloc["penalty_regalloc = 5"]
    Reorder["penalty_reordering = 60"]
    Insert["penalty_insertion = 100"]
    Delete["penalty_deletion = 100"]
    
    Scoring --> StackDiff
    Scoring --> RegAlloc
    Scoring --> Reorder
    Scoring --> Insert
    Scoring --> Delete
    
    DiffLines --> ScoreDiff["score_diff_lines()"]
    Scoring --> ScoreDiff
    
    ScoreDiff --> FinalScore[Diff Score Output]
```

**Algorithm Comparison:**

| Algorithm | Strategy | Best For |
|-----------|----------|----------|
| `levenshtein` | Minimum edit distance | Precise, minimal diffs |
| `difflib` | Longest common subsequence | Emphasizing unchanged blocks |

**Normalization Options:**

| Flag | Purpose | Effect |
|------|---------|--------|
| `-i`/`--ignore-large-imms` | Ignore large immediates | Treats all large constants as equal |
| `-I`/`--ignore-addr-diffs` | Ignore address differences | AArch64/ARM32 ADRP+LDR pair normalization |

**Penalty Configuration** (currently hard-coded in `Config` dataclass):

| Penalty | Default Value | Applies To |
|---------|---------------|------------|
| `penalty_stackdiff` | 1 | Stack offset differences |
| `penalty_regalloc` | 5 | Register allocation changes |
| `penalty_reordering` | 60 | Instruction reordering |
| `penalty_insertion` | 100 | Inserted instructions |
| `penalty_deletion` | 100 | Deleted instructions |

Sources: [diff.py:340-346](), [diff.py:242-254](), [diff.py:496-502]()

## Map File Configuration

Map files enable symbol name resolution. The format varies by linker:

**Map Format Configuration Flow**

```mermaid
graph TB
    MapFile["config['mapfile'] = 'build.map'"]
    MapFormat["config['map_format'] = 'gnu'"]
    BuildDir["config['build_dir'] = 'build/'"]
    
    SearchFunc["search_map_file()<br/>diff.py:1229-1350"]
    
    GNU["GNU ld Format<br/>Searches for 'load address'"]
    MW["Metrowerks Format<br/>Regex pattern matching"]
    MS["Microsoft Format<br/>Load address + segment"]
    
    MapFile --> SearchFunc
    MapFormat --> SearchFunc
    BuildDir --> MW
    
    SearchFunc --> GNU
    SearchFunc --> MW
    SearchFunc --> MS
    
    GNU --> Result["(objfile, rom_offset)"]
    MW --> Result
    MS --> Result
```

**Map Format Details:**

| Format | Linker | Configuration Fields | Used By |
|--------|--------|----------------------|---------|
| `"gnu"` | GNU ld | `mapfile` | Most projects |
| `"mw"` | Metrowerks CodeWarrior | `mapfile`, `build_dir` | GameCube, Wii, DS |
| `"ms"` | Microsoft LINK | `mapfile`, `build_dir`, `map_address_offset` | Windows, Xbox |

**Example Configurations:**

```python
# GNU ld
config["map_format"] = "gnu"
config["mapfile"] = "build/output.map"

# Metrowerks
config["map_format"] = "mw"
config["mapfile"] = "build/game.MAP"
config["build_dir"] = "build/"

# Microsoft
config["map_format"] = "ms"
config["mapfile"] = "build/project.map"
config["map_address_offset"] = 0x10000000
```

Sources: [diff.py:1229-1350](), [diff_settings.py:8]()

## Common Configuration Patterns

### Pattern 1: Basic MIPS Decompilation Project

```python
# diff_settings.py
def apply(config, args):
    config["arch"] = "mips"
    config["baseimg"] = "baserom.z64"
    config["myimg"] = "build/output.z64"
    config["mapfile"] = "build/symbols.map"
    config["source_directories"] = ["src", "include", "asm"]
    config["map_format"] = "gnu"
```

**Usage:** `./diff.py main`

Sources: [diff_settings.py:1-12]()

### Pattern 2: GameCube/Wii PowerPC with Object Files

```python
# diff_settings.py
def apply(config, args):
    config["arch"] = "ppc"
    config["myimg"] = "build/game.dol"
    config["baseimg"] = "orig/game.dol"
    config["mapfile"] = "build/game.MAP"
    config["map_format"] = "mw"
    config["build_dir"] = "build/"
    config["expected_dir"] = "expected/"
    config["makeflags"] = ["-j8"]
    config["show_line_numbers_default"] = True
```

**Usage:** `./diff.py -o -c MyFunction`

Sources: [diff_settings.py:1-12](), [diff.py:136-142](), [diff.py:161-167]()

### Pattern 3: ARM32 with Custom objdump

```python
# diff_settings.py
def apply(config, args):
    config["arch"] = "arm32"
    config["baseimg"] = "target/game.gba"
    config["myimg"] = "build/game.gba"
    config["mapfile"] = "build/game.map"
    config["objdump_executable"] = "arm-none-eabi-objdump"
    config["objdump_flags"] = ["-M", "reg-names-std"]
    config["source_directories"] = ["src", "data"]
```

**Usage:** `./diff.py -m -w 0x8000100`

Sources: [diff_settings.py:1-12]()

### Pattern 4: Dynamic Configuration Based on Arguments

```python
# diff_settings.py
def apply(config, args):
    config["arch"] = "mips"
    
    # Different paths for object file vs binary diffing
    if args.diff_obj:
        config["build_dir"] = "build/"
        config["expected_dir"] = "expected/"
    else:
        config["myimg"] = "build/rom.n64"
        config["baseimg"] = "baserom.n64"
    
    config["mapfile"] = "build/symbols.map"
    config["makeflags"] = ["-j4"] if args.make else []
```

**Usage:**
- Binary mode: `./diff.py main`
- Object mode: `./diff.py -o -m main`

Sources: [diff_settings.py:1-12](), [diff.py:136-142]()

### Pattern 5: Multi-Architecture Project

```python
# diff_settings.py
def apply(config, args):
    # Determine architecture from environment or custom flag
    import os
    arch = os.environ.get("PLATFORM", "mips")
    
    config["arch"] = arch
    config["mapfile"] = f"build/{arch}/symbols.map"
    config["myimg"] = f"build/{arch}/output.bin"
    config["baseimg"] = f"orig/{arch}/baserom.bin"
    config["build_dir"] = f"build/{arch}/"
```

**Usage:** `PLATFORM=ppc ./diff.py MyFunction`

Sources: [diff_settings.py:1-12]()

## Configuration Error Handling

The configuration system performs validation and provides helpful error messages:

**Missing Configuration:**
```python
# If diff_settings.py is not found
# Output: "Unable to find diff_settings.py in the same directory."
```

**Missing Binaries:**
```python
# If baseimg/myimg not configured when needed
# Output: "Missing myimg/baseimg in config."
```

**Invalid Architecture:**
```python
# If arch_str not recognized
# Output: "Unknown architecture: invalid_arch"
```

**Missing objdump:**
```python
# If objdump not found and not configured
# Output: "Missing binutils; please ensure mips-linux-gnu-objdump or ... exists,
#          or configure objdump_executable."
```

Sources: [diff.py:24-26](), [diff.py:53-60](), [diff.py:594-621](), [diff.py:624-628]()

## Configuration Best Practices

1. **Use Version Control for `diff_settings.py`**: Commit project-specific settings so all contributors use consistent configuration

2. **Keep Binaries Out of Config**: Reference binaries by relative paths, don't hardcode absolute paths

3. **Document Custom Settings**: Add comments explaining non-obvious configuration choices

4. **Use `args` for Conditional Config**: Access parsed arguments in `apply()` to enable mode-specific settings

5. **Test Configuration**: Run `./diff.py --help` to verify command-line arguments parse correctly

6. **Architecture-Specific Settings**: Use separate config files or environment variables for multi-architecture projects

7. **Source Directories**: Configure `source_directories` to enable `--source` functionality

8. **Expected Directory**: Set `expected_dir` when using `-o` for object file diffing

Sources: [diff.py:53-60](), [diff.py:505-591](), [diff_settings.py:1-12]()

---

