<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff.py](diff.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

asm-differ is a command-line utility for comparing assembly code, primarily designed for decompilation projects where developers need to verify that their reconstructed source code produces the same assembly as the original binary. The tool disassembles binaries, normalizes the assembly output, performs intelligent diffing with scoring metrics, and presents results in multiple formats (terminal colors, HTML, JSON).

This page provides a high-level overview of the repository structure, main components, and system architecture. For detailed information about:
- Installation and basic usage, see [Getting Started](#2)
- Internal architecture and implementation details, see [Core Architecture](#3)
- Command-line options, see [Command-Line Interface](#4)
- Configuration files and project setup, see [Configuration Guide](#5)

**Sources:** [README.md:1-58](), [diff.py:1-30]()

---

## Repository Structure

The repository consists of a single dominant Python file with supporting configuration, testing, and documentation:

| File/Directory | Purpose | Lines of Code |
|----------------|---------|---------------|
| `diff.py` | Main executable containing all core logic | ~8000 |
| `diff_settings.py` | User-created project configuration (not in repo) | N/A |
| `test.py` | Unit tests for assembly processors | ~400 |
| `README.md` | User documentation and setup instructions | ~60 |
| `pyproject.toml` | Python dependencies managed via Poetry | ~20 |
| `poetry.lock` | Locked dependency versions | ~800 |
| `mypy.ini` | Type checking configuration | ~10 |
| `.pre-commit-config.yaml` | Code formatting hooks | ~15 |
| `.github/workflows/` | CI/CD automation | ~100 |
| `diff-stylesheet.css` | Styling for HTML output | ~130 |

The monolithic design of `diff.py` (importance score 349.78, 16× higher than any other component) means nearly all functionality resides in a single file.

**Sources:** [diff.py:1-8500](), [README.md:1-58](), [pyproject.toml:1-21]()

---

## Main Execution Flow

```mermaid
graph TB
    User["User invokes:<br/>./diff.py function_name"]
    
    ArgParse["argparse.ArgumentParser<br/>[diff.py:67-394]"]
    DiffSettings["diff_settings.apply()<br/>User's diff_settings.py"]
    
    ConfigCreate["create_config()<br/>[diff.py:532-591]"]
    ProjectCreate["create_project_settings()<br/>[diff.py:505-529]"]
    
    Main["main() function<br/>[diff.py:8160-8500]"]
    
    subgraph "Dump Phase"
        DumpObjfile["dump_objfile()<br/>[diff.py:1520-1557]"]
        DumpBinary["dump_binary()<br/>[diff.py:1560-1592]"]
        DumpElf["dump_elf()<br/>[diff.py:1472-1517]"]
        
        RunObjdump["run_objdump()<br/>[diff.py:1151-1177]"]
        Preprocess["preprocess_objdump_out()<br/>[diff.py:1180-1207]"]
    end
    
    subgraph "Processing Phase"
        Process["process()<br/>[diff.py:2750-3067]"]
        AsmProc["AsmProcessor subclasses<br/>[diff.py:1596-2084]"]
    end
    
    subgraph "Diffing Phase"
        DoDiff["do_diff()<br/>[diff.py:7478-7794]"]
        DiffLines["diff_lines()<br/>[diff.py:6824-6989]"]
        ScoreDiff["score_diff_lines()<br/>[diff.py:6991-7100]"]
    end
    
    subgraph "Output Phase"
        AlignDiffs["align_diffs()<br/>[diff.py:7102-7476]"]
        Formatters["Formatter.table()<br/>[diff.py:765-999]"]
        Display["Display.run_less()<br/>[diff.py:8080-8148]"]
    end
    
    User --> ArgParse
    ArgParse --> DiffSettings
    DiffSettings --> ProjectCreate
    ArgParse --> ConfigCreate
    ProjectCreate --> ConfigCreate
    
    ConfigCreate --> Main
    
    Main --> DumpObjfile
    Main --> DumpBinary
    Main --> DumpElf
    
    DumpObjfile --> RunObjdump
    DumpBinary --> RunObjdump
    DumpElf --> RunObjdump
    
    RunObjdump --> Preprocess
    Preprocess --> Process
    Process --> AsmProc
    AsmProc --> DoDiff
    
    DoDiff --> DiffLines
    DiffLines --> ScoreDiff
    ScoreDiff --> AlignDiffs
    AlignDiffs --> Formatters
    Formatters --> Display
    Display --> User
```

**Execution Flow Description:**

1. **Argument Parsing**: The `ArgumentParser` [diff.py:67-394]() parses command-line flags and arguments
2. **Configuration Loading**: `diff_settings.apply()` from user's project directory loads project-specific settings
3. **Configuration Creation**: `create_config()` [diff.py:532-591]() and `create_project_settings()` [diff.py:505-529]() merge settings into `Config` and `ProjectSettings` dataclasses
4. **Dump Selection**: Based on flags (`-o`, `-e`, or neither), `main()` calls `dump_objfile()`, `dump_elf()`, or `dump_binary()` to determine what to disassemble
5. **Disassembly**: `run_objdump()` [diff.py:1151-1177]() invokes objdump with architecture-specific flags
6. **Preprocessing**: `preprocess_objdump_out()` [diff.py:1180-1207]() normalizes raw objdump output
7. **Assembly Processing**: `process()` [diff.py:2750-3067]() parses assembly into `Line` objects, using architecture-specific `AsmProcessor` subclasses [diff.py:1596-2084]()
8. **Diffing**: `do_diff()` [diff.py:7478-7794]() orchestrates the comparison, calling `diff_lines()` [diff.py:6824-6989]() for algorithm execution and `score_diff_lines()` [diff.py:6991-7100]() for quality metrics
9. **Alignment**: `align_diffs()` [diff.py:7102-7476]() formats the diff for multi-column display
10. **Output**: A `Formatter` subclass formats the output, and `Display` [diff.py:8080-8148]() pipes it to a pager or stdout

**Sources:** [diff.py:67-8500]()

---

## Key System Components

### Configuration System

```mermaid
graph LR
    subgraph "Data Structures"
        ProjectSettings["ProjectSettings<br/>dataclass<br/>[diff.py:440-456]"]
        Config["Config<br/>dataclass<br/>[diff.py:466-502]"]
        ArchSettings["ArchSettings<br/>dataclass<br/>[diff.py:2086-2104]"]
    end
    
    subgraph "Sources"
        CLI["Command-line args<br/>argparse.Namespace"]
        DiffSettingsPy["diff_settings.py<br/>apply() function"]
    end
    
    subgraph "Factory Functions"
        CreateProject["create_project_settings()<br/>[diff.py:505-529]"]
        CreateConfig["create_config()<br/>[diff.py:532-591]"]
        GetArch["get_arch()<br/>[diff.py:624-628]"]
    end
    
    CLI --> CreateConfig
    DiffSettingsPy --> CreateProject
    CreateProject --> CreateConfig
    
    CreateConfig --> Config
    Config --> ArchSettings
    GetArch --> ArchSettings
```

**Configuration Components:**

- **`ProjectSettings`** [diff.py:440-456](): Contains project-specific paths and build configuration (`arch_str`, `objdump_executable`, `build_command`, `mapfile`, `baseimg`, `myimg`, etc.)
- **`Config`** [diff.py:466-502](): Runtime configuration merging command-line arguments with project settings (includes `arch`, `formatter`, `diff_mode`, `algorithm`, scoring penalties, etc.)
- **`ArchSettings`** [diff.py:2086-2104](): Architecture-specific configuration with regex patterns and processor class references

**Sources:** [diff.py:440-628]()

---

### Architecture Support System

```mermaid
graph TB
    subgraph "Architecture Definitions"
        ARCH_MIPS["MIPS_SETTINGS<br/>[diff.py:2385-2424]"]
        ARCH_PPC["PPC_SETTINGS<br/>[diff.py:2426-2465]"]
        ARCH_AARCH64["AARCH64_SETTINGS<br/>[diff.py:2467-2508]"]
        ARCH_ARM32["ARM32_SETTINGS<br/>[diff.py:2510-2548]"]
        ARCH_X86["X86_SETTINGS<br/>[diff.py:2550-2585]"]
        ARCH_SH["SH_SETTINGS<br/>[diff.py:2587-2625]"]
        ARCH_M68K["M68K_SETTINGS<br/>[diff.py:2627-2665]"]
    end
    
    BaseProc["AsmProcessor<br/>base class<br/>[diff.py:1596-1628]"]
    
    subgraph "Processor Implementations"
        ProcMIPS["AsmProcessorMIPS<br/>[diff.py:1631-1682]"]
        ProcPPC["AsmProcessorPPC<br/>[diff.py:1685-1785]"]
        ProcAArch64["AsmProcessorAArch64<br/>[diff.py:2009-2054]"]
        ProcARM32["AsmProcessorARM32<br/>[diff.py:1808-2007]"]
        ProcX86["AsmProcessorX86<br/>[diff.py:2057-2081]"]
        ProcM68k["AsmProcessorM68k<br/>[diff.py:2084]"]
    end
    
    GetArch["get_arch()<br/>[diff.py:624-628]"]
    
    ARCH_MIPS -.-> GetArch
    ARCH_PPC -.-> GetArch
    ARCH_AARCH64 -.-> GetArch
    ARCH_ARM32 -.-> GetArch
    ARCH_X86 -.-> GetArch
    ARCH_SH -.-> GetArch
    ARCH_M68K -.-> GetArch
    
    GetArch --> BaseProc
    
    BaseProc --> ProcMIPS
    BaseProc --> ProcPPC
    BaseProc --> ProcAArch64
    BaseProc --> ProcARM32
    BaseProc --> ProcX86
    BaseProc --> ProcM68k
```

**Architecture System:**

Each supported architecture has:
1. **`ArchSettings` instance** [diff.py:2385-2665]() containing:
   - `name`: Architecture identifier (e.g., `"mips"`, `"ppc"`)
   - `re_int`, `re_comment`, `re_reg`, etc.: Regex patterns for parsing
   - `arch_flags`: objdump flags (e.g., `["-mmips:4300"]`)
   - `branch_instructions`: Set of branch mnemonics
   - `proc`: Reference to processor class

2. **`AsmProcessor` subclass** [diff.py:1596-2084]() implementing:
   - `preprocess_objdump()`: Pre-diff normalization
   - `pre_process()`: Per-line preprocessing before relocation handling
   - `process_reloc()`: Relocation symbol resolution
   - `normalize()`: Instruction normalization
   - `is_end_of_function()`: Function boundary detection

The `get_arch()` factory [diff.py:624-628]() returns the appropriate `ArchSettings` based on the architecture string.

**Sources:** [diff.py:624-628](), [diff.py:1596-2084](), [diff.py:2086-2665]()

---

### Diffing Engine

```mermaid
graph TB
    subgraph "Main Orchestration"
        DoDiff["do_diff()<br/>[diff.py:7478-7794]"]
    end
    
    subgraph "Algorithm Selection"
        DiffLines["diff_lines()<br/>[diff.py:6824-6989]"]
        DiffLib["difflib.SequenceMatcher<br/>Python stdlib"]
        Levenshtein["Levenshtein.opcodes()<br/>External library"]
    end
    
    subgraph "Scoring"
        ScoreDiffLines["score_diff_lines()<br/>[diff.py:6991-7100]"]
        DiffSameline["diff_sameline()<br/>[diff.py:7240-7279]"]
        ScoreInstr["score_instruction()<br/>[diff.py:7281-7338]"]
    end
    
    subgraph "Data Structures"
        Line["Line dataclass<br/>[diff.py:2668-2687]"]
        DiffResult["DiffResult NamedTuple<br/>[diff.py:6822]"]
    end
    
    DoDiff --> DiffLines
    DiffLines --> DiffLib
    DiffLines --> Levenshtein
    DiffLines --> DiffResult
    
    DoDiff --> ScoreDiffLines
    ScoreDiffLines --> DiffSameline
    ScoreDiffLines --> ScoreInstr
    
    Line --> DiffLines
    DiffResult --> ScoreDiffLines
```

**Diffing Components:**

- **`do_diff()`** [diff.py:7478-7794](): Main orchestration function that:
  - Handles different diff modes (normal, single, threeway)
  - Calls `diff_lines()` for each comparison
  - Invokes scoring and alignment
  - Returns formatted output

- **`diff_lines()`** [diff.py:6824-6989](): Selects between algorithms:
  - **Levenshtein** (default): Minimum edit distance via `Levenshtein.opcodes()`
  - **difflib**: Python's built-in diff for longer matching sections

- **`score_diff_lines()`** [diff.py:6991-7100](): Computes quality metrics with penalties:
  - `penalty_stackdiff` = 1 (stack pointer differences)
  - `penalty_regalloc` = 5 (register allocation differences)
  - `penalty_reordering` = 60 (reordered instructions)
  - `penalty_insertion` = 100 (missing instructions)
  - `penalty_deletion` = 100 (extra instructions)

- **`Line` dataclass** [diff.py:2668-2687](): Represents a single assembly line with fields:
  - `mnemonic`: Instruction name
  - `diff_row`: Formatted display text
  - `normalized`: Normalized version for comparison
  - `branch_target`: Branch destination label
  - `symbol`, `line_num`, `source_lines`: Source mapping metadata

**Sources:** [diff.py:2668-2687](), [diff.py:6822-7794]()

---

### Output System

```mermaid
graph TB
    subgraph "Formatter Hierarchy"
        FormatterBase["Formatter ABC<br/>[diff.py:765-782]"]
        
        PlainFormatter["PlainFormatter<br/>[diff.py:785-795]"]
        AnsiFormatter["AnsiFormatter<br/>[diff.py:799-874]"]
        HtmlFormatter["HtmlFormatter<br/>[diff.py:877-917]"]
        PythonFormatter["PythonFormatter<br/>[diff.py:920-992]"]
        JsonFormatter["JsonFormatter<br/>[diff.py:995-999]"]
    end
    
    subgraph "Text Formatting"
        Text["Text class<br/>[diff.py:673-746]"]
        BasicFormat["BasicFormat enum<br/>[diff.py:646-659]"]
        RotationFormat["RotationFormat<br/>[diff.py:663-666]"]
    end
    
    subgraph "Display Management"
        Display["Display class<br/>[diff.py:8080-8148]"]
        Pager["less pager<br/>subprocess"]
    end
    
    FormatterBase --> PlainFormatter
    FormatterBase --> AnsiFormatter
    FormatterBase --> HtmlFormatter
    FormatterBase --> PythonFormatter
    PythonFormatter --> JsonFormatter
    
    Text --> FormatterBase
    BasicFormat --> Text
    RotationFormat --> Text
    
    FormatterBase --> Display
    Display --> Pager
```

**Output Components:**

- **`Formatter` ABC** [diff.py:765-782](): Abstract base defining:
  - `apply_format()`: Apply styling to text chunks
  - `table()`: Format multi-column diff table
  - `apply()`: Process `Text` segments

- **Formatter Implementations:**
  - **`PlainFormatter`** [diff.py:785-795](): Unformatted text output
  - **`AnsiFormatter`** [diff.py:799-874](): Terminal colors via colorama
  - **`HtmlFormatter`** [diff.py:877-917](): HTML table with CSS classes
  - **`JsonFormatter`** [diff.py:995-999](): Structured JSON for programmatic use

- **`Text` class** [diff.py:673-746](): Represents styled text as list of `(segment, format)` tuples, supporting:
  - Addition and concatenation
  - Pattern substitution with `sub()`
  - Format-aware manipulation

- **`Display` class** [diff.py:8080-8148](): Manages interactive pager:
  - `run_less()`: Spawns `less -SRic` subprocess
  - `write()`: Writes to pager stdin
  - `terminate()`: Cleanup on exit
  - Used in watch mode for live updates

**Sources:** [diff.py:646-999](), [diff.py:8080-8148]()

---

## External Dependencies

The tool relies on four external Python libraries (managed via Poetry [pyproject.toml:10-16]()):

| Dependency | Version | Purpose | Usage in Code |
|------------|---------|---------|---------------|
| `colorama` | ^0.4.6 | Terminal color codes | `AnsiFormatter` [diff.py:799-874]() uses `Fore`, `Back`, `Style` |
| `watchdog` | ^6.0.0 | File system monitoring | Watch mode [diff.py:8150-8158]() uses `Observer`, event handlers |
| `levenshtein` | ^0.27.1 | Edit distance algorithm | `diff_lines()` [diff.py:6958-6961]() calls `Levenshtein.opcodes()` |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling | Source display [diff.py:3274-3276]() calls `cxxfilt.demangle()` |

Additionally, the system requires:
- **objdump** (from binutils or llvm): External binary disassembler invoked via subprocess [diff.py:1154-1164]()
- **less**: Pager for interactive display [diff.py:8080-8148]()
- **make**: Optional build system integration [diff.py:1103-1114]()

**Sources:** [pyproject.toml:10-16](), [diff.py:431-434](), [diff.py:1103-1177](), [diff.py:8080-8158]()

---

## Watch Mode and Live Updates

Watch mode (`-w` flag) provides continuous diff updates when source files change:

```mermaid
sequenceDiagram
    participant User
    participant Main["main()<br/>[diff.py:8160-8500]"]
    participant Observer["watchdog.Observer<br/>[diff.py:8150-8158]"]
    participant Display["Display.run_less()<br/>[diff.py:8080-8148]"]
    participant Queue["queue.Queue<br/>[diff.py:8231]"]
    
    User->>Main: ./diff.py -w function
    Main->>Display: Spawn less pager
    Main->>Observer: Start monitoring filesystem
    Main->>Main: Run initial diff
    Main->>Display: Write output to pager
    
    loop File System Monitoring
        Observer->>Queue: File modified event
        Note over Queue: Debounce delay 0.1s
        Queue->>Main: Trigger rebuild
        alt --make flag set
            Main->>Main: run_make()
        end
        Main->>Main: Re-run diff
        Main->>Display: Update pager with new output
    end
    
    User->>Main: Ctrl+C
    Main->>Observer: Stop monitoring
    Main->>Display: Terminate pager
```

**Watch Mode Implementation:**

- **Filesystem Monitoring**: `watchdog.Observer` [diff.py:8150-8158]() monitors project directories specified in `source_directories`
- **Event Queue**: `queue.Queue` [diff.py:8231]() collects file modification events with debouncing [diff.py:640]() (0.1s delay)
- **Automatic Rebuild**: If `--make` flag is set, `run_make()` [diff.py:1103-1104]() rebuilds the target before re-diffing
- **Live Display**: `Display` class maintains persistent `less` pager process, writing updates to stdin [diff.py:8141-8143]()
- **Threeway Modes**: `-3` flag shows three columns: base, current, and previous (snapshot at watch start or before last rebuild)

**Sources:** [diff.py:640](), [diff.py:1103-1114](), [diff.py:8080-8158](), [diff.py:8150-8500]()

---

## Quality Assurance

The repository includes multiple layers of quality enforcement:

| Tool | Configuration | Purpose | CI Status |
|------|---------------|---------|-----------|
| `mypy` | [mypy.ini:1-10]() | Static type checking | Required ✓ |
| `black` | [.pre-commit-config.yaml:1-15]() | Code formatting | Required ✓ |
| `test.py` | [test.py:1-400]() | Unit tests | Required ✓ |
| Poetry | [poetry.lock:1-800]() | Dependency locking | Sync check ✓ |

**Type Checking**: All functions include type annotations [diff.py:5-21](), validated by `mypy` with strict settings [mypy.ini:2-6]()

**Testing**: Test cases in `test.py` verify architecture-specific assembly processing, particularly for SH2 processor [test.py:1-400]()

**CI/CD**: GitHub Actions workflows [.github/workflows/]() run on every commit, enforcing all quality checks before merge

**Sources:** [mypy.ini:1-10](), [.pre-commit-config.yaml:1-15](), [test.py:1-400](), [README.md:42-53]()

---

