# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff_settings.py](diff_settings.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page guides you through installing asm-differ, setting up a project configuration, and running your first assembly comparison. It covers dependency installation, creating a minimal `diff_settings.py` configuration file, and basic command-line usage.

For detailed information about configuration options beyond basic setup, see [Configuration Guide](#5). For advanced features like watch mode and HTML output, see [Advanced Features](#6).

---

## System Dependencies

The asm-differ tool requires Python and several external libraries for its core functionality. The dependency structure is defined in [pyproject.toml:10-15]() and locked in [poetry.lock:1-290]().

### Required Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | >= 3.9 | Runtime environment (minimum 3.6 supported per README) |
| `colorama` | ^0.4.6 | Cross-platform colored terminal text output |
| `watchdog` | ^6.0.0 | Filesystem monitoring for watch mode |
| `levenshtein` | ^0.27.1 | String distance calculation for diff scoring |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling |

```mermaid
graph TB
    subgraph "asm-differ Runtime"
        DiffPy["diff.py<br/>(main executable)"]
    end
    
    subgraph "Core Dependencies"
        Colorama["colorama<br/>Terminal coloring"]
        Watchdog["watchdog<br/>File monitoring"]
        Levenshtein["levenshtein<br/>String distance"]
        Cxxfilt["cxxfilt<br/>C++ demangling"]
    end
    
    subgraph "Transitive Dependencies"
        Rapidfuzz["rapidfuzz<br/>(via levenshtein)"]
    end
    
    DiffPy --> Colorama
    DiffPy --> Watchdog
    DiffPy --> Levenshtein
    DiffPy --> Cxxfilt
    Levenshtein --> Rapidfuzz
```

**Dependency Graph: Core Runtime Requirements**

Sources: [pyproject.toml:10-15](), [poetry.lock:1-290](), [README.md:7-10]()

---

## Installation Methods

### Method 1: Using pip (Quick Start)

The traditional installation method uses pip to install dependencies directly:

```bash
python3 -m pip install --user colorama watchdog levenshtein cxxfilt
```

For Python 3.6 users, the `dataclasses` backport is also required:

```bash
python3 -m pip install --user dataclasses
```

After installing dependencies, clone or download the repository and run `diff.py` directly.

Sources: [README.md:9-10]()

### Method 2: Using Poetry (Recommended for Development)

Poetry provides dependency management with locked versions. This method is recommended for contributors and users who want reproducible builds:

```bash
# Install Poetry (if not already installed)
curl -sSL https://install.python-poetry.org | python3 -

# Clone the repository
git clone https://github.com/simonlindholm/asm-differ.git
cd asm-differ

# Install dependencies
poetry install

# Run diff.py within the Poetry environment
poetry run python diff.py --help
```

The Poetry configuration defines the project metadata and dependencies:

- Package name: `asm-differ` [pyproject.toml:2]()
- License: `UNLICENSE` (public domain) [pyproject.toml:6]()
- Python version constraint: `^3.9` [pyproject.toml:11]()

Sources: [pyproject.toml:1-21](), [poetry.lock:1-290]()

---

## Creating Your First Configuration File

The `diff_settings.py` file configures asm-differ for your specific project. This file must exist in the directory from which you run `diff.py`.

### Minimal Configuration Structure

```mermaid
graph LR
    User["User runs<br/>./diff.py"]
    DiffSettings["diff_settings.py<br/>(in current directory)"]
    Apply["apply function<br/>def apply(config, args)"]
    Config["config dictionary<br/>(populated)"]
    
    User -->|"reads"| DiffSettings
    DiffSettings -->|"contains"| Apply
    Apply -->|"populates"| Config
    Config -->|"used by"| User
```

**Configuration Loading Flow**

The `apply` function is the entry point that `diff.py` calls to load project-specific settings. It receives two parameters:
- `config`: A dictionary to populate with configuration values
- `args`: Command-line arguments passed to `diff.py`

Sources: [diff_settings.py:1-12]()

### Required Configuration Fields

Create a file named `diff_settings.py` with the following minimal content:

```python
def apply(config, args):
    config["baseimg"] = "target.bin"      # Reference binary
    config["myimg"] = "source.bin"        # Binary being worked on
    config["mapfile"] = "build.map"       # Symbol map file
    config["source_directories"] = ["."]  # Source code locations
```

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `baseimg` | str | Path to the target/reference binary to compare against | `"target.bin"` |
| `myimg` | str | Path to the binary being decompiled/modified | `"source.bin"` |
| `mapfile` | str | Path to the linker map file containing symbol addresses | `"build.map"` |
| `source_directories` | list[str] | Directories to search for source files | `["."]` or `["src", "lib"]` |

Sources: [diff_settings.py:2-5]()

### Optional Configuration Fields

Additional settings can be uncommented and configured as needed:

```python
def apply(config, args):
    # ... required fields ...
    
    # Optional settings (commented out by default)
    # config["show_line_numbers_default"] = True
    # config["arch"] = "mips"
    # config["map_format"] = "gnu"  # gnu, mw, ms
    # config["build_dir"] = "build/"
    # config["expected_dir"] = "expected/"
    # config["makeflags"] = []
    # config["objdump_executable"] = ""
```

| Optional Field | Type | Purpose | Default Behavior |
|----------------|------|---------|------------------|
| `show_line_numbers_default` | bool | Show line numbers in diff output | Auto-detected |
| `arch` | str | Target architecture (`mips`, `ppc`, `aarch64`, `arm32`, `x86`, `sh`, `m68k`) | Auto-detected from binary |
| `map_format` | str | Linker map format (`gnu`, `mw`, `ms`) | `"gnu"` |
| `build_dir` | str | Build output directory (for mw/ms formats) | `None` |
| `expected_dir` | str | Expected assembly directory (for `-o` flag) | `None` |
| `makeflags` | list[str] | Additional flags for `make` command | `[]` |
| `objdump_executable` | str | Custom objdump binary path | Auto-detected |

Sources: [diff_settings.py:6-12]()

---

## Running Your First Diff

### Basic Command Syntax

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant DiffPy["diff.py (main)"]
    participant DiffSettings["diff_settings.py"]
    participant Objdump["run_objdump"]
    participant Output["Formatted Output"]
    
    User->>Shell: ./diff.py [flags] function_name
    Shell->>DiffPy: Execute with arguments
    DiffPy->>DiffSettings: Load apply() function
    DiffSettings->>DiffPy: Return config dict
    DiffPy->>Objdump: Disassemble baseimg and myimg
    Objdump->>DiffPy: Return assembly text
    DiffPy->>DiffPy: Process and diff
    DiffPy->>Output: Format diff
    Output->>User: Display in pager/terminal
```

**Execution Flow: Running a Diff**

Sources: [README.md:12-20](), [diff_settings.py:1-12]()

### Command Line Format

From the directory containing `diff_settings.py`:

```bash
/path/to/diff.py [flags] (function_name|rom_address)
```

Arguments can specify either:
- **Function name**: A symbol name from the map file (e.g., `main`, `PlayerUpdate`)
- **ROM address**: A hexadecimal address (e.g., `0x80001234`)

### Example Invocations

**Compare a specific function:**
```bash
./diff.py calculate_damage
```

**Compare by ROM address:**
```bash
./diff.py 0x80001000
```

**With recommended flags (`-mwo`):**
```bash
./diff.py -mwo PlayerUpdate
```

Where:
- `-m`: Automatically run `make` when source files change (requires watch mode)
- `-w`: Enable watch mode (continuous monitoring and updating)
- `-o`: Include symbols/labels in the diff output

Sources: [README.md:14-20]()

---

## Common Usage Patterns

### Recommended Flag Combinations

```mermaid
graph TB
    BasicUsage["Basic Usage<br/>./diff.py function_name"]
    
    WatchMode["Watch Mode<br/>-w flag"]
    AutoMake["Auto Make<br/>-m flag"]
    ShowSymbols["Show Symbols<br/>-o flag"]
    
    Recommended["Recommended<br/>./diff.py -mwo function_name"]
    
    BasicUsage --> WatchMode
    BasicUsage --> ShowSymbols
    WatchMode --> AutoMake
    WatchMode --> Recommended
    ShowSymbols --> Recommended
    AutoMake --> Recommended
```

**Common Flag Combinations**

| Pattern | Flags | Use Case |
|---------|-------|----------|
| Basic one-shot | `./diff.py func` | Quick comparison, no monitoring |
| With symbols | `./diff.py -o func` | Include jump labels and symbol names |
| Watch mode | `./diff.py -w func` | Monitor files and auto-refresh |
| Full development | `./diff.py -mwo func` | Auto-rebuild + watch + symbols |

Sources: [README.md:20]()

### Understanding the Output

When you run a diff, the output shows:
- **Green lines**: Code that matches between binaries
- **Red lines**: Instructions present only in the base/target
- **Blue lines**: Instructions present only in your binary
- **Colored differences**: Specific instruction/operand differences highlighted

The output is displayed in a pager (typically `less`) by default for easy navigation.

---

## Next Steps

After successfully running your first diff:

1. **Explore configuration options** - See [Project Settings (diff_settings.py)](#5.1) for detailed configuration
2. **Learn watch mode** - See [Watch Mode](#6.1) for automated rebuilding and monitoring
3. **Try different output formats** - See [HTML Output Generation](#6.2) for shareable diffs
4. **Set up tab completion** - See [Tab Completion Setup](#6.3) for improved command-line experience
5. **Understand architecture support** - See [Architecture-Specific Details](#7) for platform-specific behavior

---

## Troubleshooting Common Issues

### "No module named 'colorama'" or similar

**Solution**: Install dependencies using pip or Poetry as described in [Installation Methods](#installation-methods).

### "Could not find diff_settings.py"

**Solution**: Ensure `diff_settings.py` exists in the current working directory when running `diff.py`.

### "objdump: command not found"

**Solution**: Install GNU binutils for your target architecture (e.g., `mips-linux-gnu-objdump` for MIPS).

### Binary files not found

**Solution**: Verify that the paths in `config["baseimg"]` and `config["myimg"]` are correct relative to the directory where you run `diff.py`.

Sources: [diff_settings.py:1-12](), [README.md:9-10]()

---

# Page: Core Architecture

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

# Page: Main Execution Pipeline

# Main Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)

</details>



This page details the main execution flow of `diff.py` from command-line invocation through final output generation. It covers the sequential stages that transform binary files into formatted assembly diffs, including argument parsing, configuration setup, binary disassembly, assembly processing, diffing algorithms, and output formatting.

For information about specific configuration options, see [Configuration System](#3.2). For details on architecture-specific processing, see [Architecture Support System](#3.3). For the internal mechanics of assembly parsing, see [Assembly Processing Pipeline](#3.4). For diffing algorithm details, see [Diffing Engine](#3.5).

## Execution Flow Overview

The main execution pipeline follows a linear flow through six distinct stages, orchestrated by the `main()` function.

```mermaid
graph TB
    Start["User invokes<br/>./diff.py start [end]"]
    
    subgraph "Stage 1: Initialization"
        ArgParse["parse_args()<br/>Parse command-line arguments"]
        LoadSettings["diff_settings.apply()<br/>Load project settings"]
        CreateConfig["create_config()<br/>Build Config object"]
    end
    
    subgraph "Stage 2: Determine Dump Strategy"
        CheckMode{"Dump mode?"}
        DumpELF["dump_elf()<br/>Returns: (target, basecmd, mycmd)"]
        DumpObj["dump_objfile()<br/>Returns: (target, basecmd, mycmd)"]
        DumpBin["dump_binary()<br/>Returns: (target, basecmd, mycmd)"]
    end
    
    subgraph "Stage 3: Binary Disassembly"
        RunBase["run_objdump(basecmd)<br/>Disassemble base binary"]
        RunMy["run_objdump(mycmd)<br/>Disassemble current binary"]
        Preprocess["preprocess_objdump_out()<br/>Normalize objdump output"]
    end
    
    subgraph "Stage 4: Assembly Processing"
        Process["process()<br/>Parse to List[Line] objects"]
    end
    
    subgraph "Stage 5: Diffing"
        DoDiff["do_diff()<br/>Compare Line lists"]
        AlignDiffs["align_diffs()<br/>Format for display"]
    end
    
    subgraph "Stage 6: Output"
        CheckPager{"Pager mode?"}
        Display["Display.run_sync()<br/>or Display.run_async()"]
        Print["Print to stdout"]
    end
    
    Start --> ArgParse
    ArgParse --> LoadSettings
    LoadSettings --> CreateConfig
    CreateConfig --> CheckMode
    
    CheckMode -->|"--diff-elf-symbol"| DumpELF
    CheckMode -->|"-o (diff_obj)"| DumpObj
    CheckMode -->|"binary mode"| DumpBin
    
    DumpELF --> RunBase
    DumpObj --> RunBase
    DumpBin --> RunBase
    
    RunBase --> RunMy
    RunMy --> Preprocess
    Preprocess --> Process
    Process --> DoDiff
    DoDiff --> AlignDiffs
    AlignDiffs --> CheckPager
    
    CheckPager -->|"--watch"| Display
    CheckPager -->|"--no-pager"| Print
    CheckPager -->|"default"| Display
```

**Sources:** [diff.py:4406-4524]()

## Stage 1: Initialization and Configuration

The pipeline begins in the `main()` function, which coordinates all subsequent stages.

### Argument Parsing

Command-line arguments are parsed using `argparse.ArgumentParser` configured at module load time (lines 53-402). The parser is constructed before imports to optimize autocomplete performance.

```mermaid
graph LR
    User["User Command:<br/>./diff.py func_name"]
    Parser["ArgumentParser<br/>(lines 67-393)"]
    Args["args: Namespace<br/>Contains all CLI flags"]
    
    User --> Parser
    Parser --> Args
```

Key argument groups:
- **Positional:** `start` (required), `end` (optional)
- **Mode flags:** `-o` (diff objects), `-e` (diff ELF symbols)
- **Display flags:** `-w` (watch), `--format`, `--no-pager`
- **Diff options:** `--algorithm`, `-l` (skip lines), `-s` (stop at ret)
- **Source flags:** `-c` (show source), `-L` (line numbers)

**Sources:** [diff.py:67-393]()

### Project Settings Loading

The `diff_settings` module (assumed to exist in the current directory) is imported and its `apply()` function is called to populate project-specific configuration.

```mermaid
graph TB
    DiffSettings["diff_settings.py<br/>(user project file)"]
    Apply["diff_settings.apply(settings, args)"]
    SettingsDict["settings: Dict[str, Any]<br/>Raw configuration"]
    ProjectSettings["create_project_settings()<br/>Returns: ProjectSettings dataclass"]
    
    DiffSettings --> Apply
    Apply --> SettingsDict
    SettingsDict --> ProjectSettings
```

The `ProjectSettings` dataclass contains:
- `arch_str`: Target architecture ("mips", "arm32", etc.)
- `objdump_executable`: Path to objdump binary
- `baseimg`, `myimg`: Base and current binary paths
- `mapfile`: Symbol map file path
- `build_command`: Command to run make
- `source_directories`: Paths for watch mode

**Sources:** [diff.py:439-457](), [diff.py:505-529]()

### Config Object Creation

The `create_config()` function merges command-line arguments with project settings to create a `Config` object that controls all subsequent behavior.

```mermaid
graph TB
    Args["args: Namespace"]
    Project["project: ProjectSettings"]
    CreateConfig["create_config(args, project)"]
    
    subgraph "Config Construction"
        GetArch["get_arch(arch_str)<br/>Returns: ArchSettings"]
        SelectFormatter["Select Formatter<br/>Plain/ANSI/HTML/JSON"]
        BuildConfig["Assemble Config dataclass"]
    end
    
    Config["config: Config<br/>Contains all runtime settings"]
    
    Args --> CreateConfig
    Project --> CreateConfig
    CreateConfig --> GetArch
    CreateConfig --> SelectFormatter
    GetArch --> BuildConfig
    SelectFormatter --> BuildConfig
    BuildConfig --> Config
```

**Sources:** [diff.py:532-591](), [diff.py:466-503]()

## Stage 2: Determining Dump Strategy

Based on mode flags, `main()` calls one of three functions to determine which binaries to disassemble and how.

```mermaid
graph TB
    Main["main() checks mode flags"]
    
    ELFMode{"args.diff_elf_symbol<br/>is set?"}
    ObjMode{"config.diff_obj<br/>is True?"}
    
    DumpELF["dump_elf(start, end, symbol)"]
    DumpObj["dump_objfile(start, end)"]
    DumpBin["dump_binary(start, end)"]
    
    Return["Returns tuple:<br/>(make_target: str,<br/>basecmd: ObjdumpCommand,<br/>mycmd: ObjdumpCommand)"]
    
    Main --> ELFMode
    ELFMode -->|Yes| DumpELF
    ELFMode -->|No| ObjMode
    ObjMode -->|Yes| DumpObj
    ObjMode -->|No| DumpBin
    
    DumpELF --> Return
    DumpObj --> Return
    DumpBin --> Return
```

**Sources:** [diff.py:4437-4446]()

### ObjdumpCommand Structure

Each function returns three values:
- `make_target`: File path to build with make
- `basecmd`: Tuple of `(flags: List[str], target: str, restrict: Optional[str])`
- `mycmd`: Similar tuple for current binary

The `restrict` parameter is the function name to disassemble (for object files).

### dump_objfile()

When `-o` flag is used, this function locates object files in the build directory.

**Key operations:**
1. Search map file for function → object file mapping via `search_map_file()`
2. Construct objdump flags: `["-d" or "-D", "-rz", "-j", section]`
3. Add source flags if `--source` is enabled via `maybe_get_objdump_source_flags()`
4. Returns commands to disassemble both expected and current `.o` files

**Sources:** [diff.py:1520-1557](), [diff.py:1229-1350]()

### dump_elf()

When `-e SYMBOL` is used, disassembles a specific symbol from stripped vs. non-stripped ELF files.

**Key operations:**
1. Parse `start` as address, compute `end` address (or use `max_function_size_bytes`)
2. Use `--start-address`/`--stop-address` for base binary
3. Use `--disassemble-symbols=SYMBOL` for current binary
4. Compatible with LLVM objdump

**Sources:** [diff.py:1472-1517]()

### dump_binary()

Default mode for whole binary disassembly.

**Key operations:**
1. Resolve function name to address via `search_map_file()` if needed
2. Compute address range with optional `base_shift` offset
3. Use `-Dz -bbinary` flags and endianness flags (`-EB`/`-EL`)

**Sources:** [diff.py:1560-1592]()

## Stage 3: Binary Disassembly

The `run_objdump()` function executes objdump and preprocesses its output.

```mermaid
graph TB
    Cmd["ObjdumpCommand:<br/>(flags, target, restrict)"]
    
    subgraph "run_objdump()"
        BuildCmd["Construct full command:<br/>objdump + arch_flags + flags + target"]
        Execute["subprocess.run()"]
        RawOutput["stdout: str<br/>Raw objdump output"]
        ReadObj["Read object file bytes<br/>(if diff_obj mode)"]
        Preprocess["preprocess_objdump_out()"]
    end
    
    ProcessedOutput["Preprocessed assembly string"]
    
    Cmd --> BuildCmd
    BuildCmd --> Execute
    Execute --> RawOutput
    RawOutput --> ReadObj
    ReadObj --> Preprocess
    Preprocess --> ProcessedOutput
```

**Sources:** [diff.py:1151-1178]()

### preprocess_objdump_out()

This function normalizes objdump output before main processing:

1. **Function restriction:** If `restrict` is set, extract only the specified function via `restrict_to_function()`
2. **Header stripping:** Remove first 6 lines of objdump header (file format, architecture, etc.)
3. **Data reference injection:** If processing object files with `--show-rodata-refs`, parse ELF relocations via `parse_elf_rodata_references()` and prepend "DATAREF" lines
4. **Architecture preprocessing:** Call `processor.preprocess_objdump()` for arch-specific transformations (e.g., ARM32 jump table reformatting)

**Sources:** [diff.py:1180-1208]()

### Architecture-Specific Preprocessing

The `AsmProcessor.preprocess_objdump()` method allows architectures to normalize objdump output before main processing. Example: `AsmProcessorARM32` reformats jump table entries from word/short format to uniform short format with branch target comments.

**Sources:** [diff.py:1602-1603](), [diff.py:1816-1846]()

## Stage 4: Assembly Processing

The `process()` function transforms preprocessed assembly text into structured `Line` objects.

```mermaid
graph TB
    Input["Preprocessed assembly string"]
    
    subgraph "process() - Line-by-Line Parsing"
        Split["Split by newlines"]
        Loop["For each line:"]
        
        CheckEmpty{"Empty line?"}
        CheckLabel{"Function label?"}
        CheckDataRef{"DATAREF line?"}
        CheckInstr{"Instruction?"}
        
        ParseInstr["Parse instruction fields:<br/>address, bytes, mnemonic, args"]
        PreProcess["processor.pre_process()<br/>Normalize mnemonic/args"]
        ExtractAddr["Extract address immediates"]
        Hexify["Convert decimals to hex"]
        
        subgraph "Relocation Processing"
            CheckReloc{"Next line is relocation?"}
            ProcessReloc["processor.process_reloc()<br/>Apply relocation symbol"]
        end
        
        Normalize["processor.normalize()<br/>Generate normalized_original"]
        SubstituteRegs["Substitute registers with &lt;reg&gt;"]
        SubstituteImms["Substitute immediates with &lt;imm&gt;"]
        
        CreateLine["Create Line object:<br/>mnemonic, original, normalized_original,<br/>scorable_line, symbol, branch_target"]
    end
    
    PostProcess["processor.post_process()<br/>Fix branch targets, data pools"]
    Output["List[Line]"]
    
    Input --> Split
    Split --> Loop
    Loop --> CheckEmpty
    CheckEmpty -->|No| CheckLabel
    CheckLabel -->|No| CheckDataRef
    CheckDataRef -->|No| CheckInstr
    
    CheckInstr -->|Yes| ParseInstr
    ParseInstr --> PreProcess
    PreProcess --> ExtractAddr
    ExtractAddr --> Hexify
    Hexify --> CheckReloc
    CheckReloc -->|Yes| ProcessReloc
    CheckReloc -->|No| Normalize
    ProcessReloc --> Normalize
    Normalize --> SubstituteRegs
    SubstituteRegs --> SubstituteImms
    SubstituteImms --> CreateLine
    CreateLine --> Loop
    
    Loop -->|Done| PostProcess
    PostProcess --> Output
```

**Sources:** [diff.py:3198-3456]()

### Line Object Structure

Each `Line` dataclass represents one assembly instruction with multiple representations:

| Field | Type | Purpose |
|-------|------|---------|
| `mnemonic` | `str` | Instruction opcode (e.g., "addi", "lw") |
| `diff_row` | `str` | Highly normalized version for diffing (registers → `<reg>`, immediates → `<imm>`) |
| `original` | `str` | Human-readable with relocations applied |
| `normalized_original` | `str` | Like original, but immediates as hex |
| `scorable_line` | `str` | Like normalized_original, optionally with stack offsets replaced |
| `symbol` | `Optional[str]` | Relocation symbol if present |
| `line_num` | `Optional[int]` | Address of instruction |
| `branch_target` | `Optional[int]` | Target address for branch instructions |
| `source_lines` | `List[str]` | Source code lines (if `--source` used) |

**Sources:** [diff.py:3180-3196]()

### Relocation Processing

When objdump emits relocation lines (e.g., "R_MIPS_HI16"), the `processor.process_reloc()` method converts raw immediates into symbolic form:

```
Before:  lui    $v0, 0x0
Reloc:   R_MIPS_HI16  .rodata
After:   lui    $v0, %hi(.rodata)
```

Each architecture has custom relocation logic in its `AsmProcessor` subclass.

**Sources:** [diff.py:3348-3359]()

## Stage 5: Diffing

The `do_diff()` function compares two lists of `Line` objects and generates a scored, formatted diff.

```mermaid
graph TB
    Base["lines1: List[Line]<br/>(base/target)"]
    Current["lines2: List[Line]<br/>(current)"]
    
    subgraph "do_diff()"
        TrimNops["trim_nops()<br/>Remove trailing NOPs"]
        DiffLines["diff_lines()<br/>Sequence matching algorithm"]
        
        subgraph "For each line pair:"
            CompareRows{"diff_row<br/>equal?"}
            SameRow["Fast path:<br/>No coloring needed"]
            FormatFields["format_fields()<br/>Color differences in imms/regs/stack"]
            CheckBranch{"Branch<br/>instruction?"}
            NormalizeBranch["Adjust branch targets<br/>for alignment"]
        end
        
        Score["score_diff_lines()<br/>Compute penalty score"]
        OutputLines["Generate OutputLine objects<br/>with formatted Text"]
    end
    
    DiffResult["Diff object:<br/>lines, score, max_score"]
    AlignFunc["align_diffs()<br/>Format for multi-column display"]
    TableData["TableData object:<br/>headers, lines, scores"]
    
    Base --> TrimNops
    Current --> TrimNops
    TrimNops --> DiffLines
    DiffLines --> CompareRows
    CompareRows -->|Yes| SameRow
    CompareRows -->|No| FormatFields
    FormatFields --> CheckBranch
    CheckBranch -->|Yes| NormalizeBranch
    CheckBranch -->|No| OutputLines
    NormalizeBranch --> OutputLines
    SameRow --> OutputLines
    OutputLines --> Score
    Score --> DiffResult
    DiffResult --> AlignFunc
    AlignFunc --> TableData
```

**Sources:** [diff.py:3756-4042](), [diff.py:4102-4190]()

### Sequence Matching: diff_lines()

The `diff_lines()` function uses either `difflib.SequenceMatcher` or the Levenshtein library to find the optimal alignment of two instruction sequences. It compares using the `mnemonic` field only, then pairs up instructions as `(Optional[Line], Optional[Line])` tuples.

**Sources:** [diff.py:3566-3589](), [diff.py:3531-3563]()

### Scoring: score_diff_lines()

The scoring function assigns penalties for different types of changes:

| Penalty Type | Default Weight | Description |
|--------------|----------------|-------------|
| Stack differences | 1 | Different stack offsets |
| Register allocation | 5 | Different registers |
| Reordering | 60 | Same instruction, different position |
| Insertion | 100 | Instruction only in new version |
| Deletion | 100 | Instruction only in old version |

**Sources:** [diff.py:3655-3724]()

### Output Formatting: align_diffs()

For threeway diffs, `align_diffs()` interdiffs the insertions between two diffs to align them properly. It handles different `DiffMode` values:

- **NORMAL:** Two columns (target, current)
- **SINGLE/SINGLE_BASE:** One column (current or base only)
- **THREEWAY_PREV:** Three columns (target, current, previous)
- **THREEWAY_BASE:** Three columns (target, current, initial)

**Sources:** [diff.py:4102-4190]()

## Stage 6: Output Generation

The final stage presents the diff to the user through one of several output modes.

```mermaid
graph TB
    TableData["TableData object"]
    
    CheckFormat{"config.format"}
    CheckPager{"--no-pager<br/>or format in<br/>(html, json)?"}
    CheckWatch{"--watch<br/>flag?"}
    
    FormatPlain["PlainFormatter.table()"]
    FormatANSI["AnsiFormatter.table()"]
    FormatHTML["HtmlFormatter.table()"]
    FormatJSON["JsonFormatter.table()"]
    
    DirectOutput["Print to stdout<br/>sys.exit(0)"]
    SyncDisplay["Display.run_sync()<br/>Run less once"]
    AsyncDisplay["Display.run_async()<br/>Run less continuously"]
    
    TableData --> CheckFormat
    CheckFormat -->|"plain"| FormatPlain
    CheckFormat -->|"color"| FormatANSI
    CheckFormat -->|"html"| FormatHTML
    CheckFormat -->|"json"| FormatJSON
    
    FormatPlain --> CheckPager
    FormatANSI --> CheckPager
    FormatHTML --> DirectOutput
    FormatJSON --> DirectOutput
    
    CheckPager -->|Yes| DirectOutput
    CheckPager -->|No| CheckWatch
    
    CheckWatch -->|Yes| AsyncDisplay
    CheckWatch -->|No| SyncDisplay
```

**Sources:** [diff.py:4471-4520]()

### Formatter Hierarchy

Each formatter implements the `Formatter` abstract class:

**PlainFormatter:** No colors, just plain text in columns
- `apply_format()`: Returns text unchanged
- `table()`: Formats with column width padding

**AnsiFormatter:** Terminal colors using colorama library
- `apply_format()`: Wraps text in ANSI escape codes based on `BasicFormat` or `RotationFormat`
- `table()`: Adds ANSI codes for colors and styles

**HtmlFormatter:** HTML table with CSS classes
- `apply_format()`: Wraps text in `<span>` tags with class names
- `table()`: Generates `<table class='diff'>` structure

**JsonFormatter:** Machine-readable JSON output
- `raw()`: Serializes TableData to nested dictionaries
- `table()`: Returns JSON string via `json.dumps()`

**Sources:** [diff.py:784-999]()

### Display Class: Pager Management

The `Display` class manages interaction with the `less` pager for interactive viewing.

```mermaid
graph TB
    subgraph "Display Class Methods"
        Init["__init__(basedump, mydump, config)<br/>Process base assembly once"]
        RunDiff["run_diff()<br/>Process my assembly,<br/>compute diff, format"]
        RunLess["run_less(output)<br/>Pipe to tail | less"]
        RunSync["run_sync()<br/>Run once, wait for exit"]
        RunAsync["run_async(watch_queue)<br/>Run in thread,<br/>handle updates"]
        Update["update(text, error)<br/>Refresh display<br/>if diff changed"]
    end
    
    Init --> RunDiff
    RunDiff --> RunLess
    RunLess --> RunSync
    RunLess --> RunAsync
    RunAsync --> Update
    Update --> RunDiff
```

**Sources:** [diff.py:4269-4404]()

#### Synchronous Mode (run_sync)

Called when `--watch` is not specified:
1. Run diff once via `run_diff()`
2. Pipe output through `tail -c 1000000000 | less -SRic`
3. Wait for user to quit less
4. Exit program

**Sources:** [diff.py:4334-4338]()

#### Asynchronous Mode (run_async)

Called when `--watch` is specified:
1. Start `display_thread()` which runs less in background
2. Monitor `watch_queue` for filesystem change notifications
3. When file changes detected:
   - Run make if `--make` specified
   - Re-run objdump
   - Call `update()` to recompute diff
   - If diff changed, kill and restart less with new output
4. Continue until user quits less

**Sources:** [diff.py:4340-4403]()

## Watch Mode: Continuous Monitoring

When `--watch` flag is used, the pipeline enters a continuous loop that monitors the filesystem and automatically updates the diff.

```mermaid
graph TB
    Main["main() after initial display"]
    
    subgraph "Filesystem Monitoring"
        Debounce["debounced_fs_watch()<br/>Thread monitors source_directories"]
        Watchdog["watchdog.observers.Observer<br/>Filesystem events"]
        Queue["watch_queue: Queue[float]<br/>Debounced timestamps"]
    end
    
    subgraph "Main Loop"
        Wait["wait for watch_queue.get()"]
        CheckMake{"--make<br/>flag?"}
        RunMake["run_make_capture_output()"]
        CheckError{"make<br/>failed?"}
        ShowError["display.update(stderr, error=True)"]
        RunObjdump["run_objdump(mycmd)"]
        UpdateDisplay["display.update(mydump, error=False)"]
    end
    
    Main --> Debounce
    Debounce --> Watchdog
    Watchdog --> Queue
    Queue --> Wait
    
    Wait --> CheckMake
    CheckMake -->|Yes| RunMake
    CheckMake -->|No| RunObjdump
    RunMake --> CheckError
    CheckError -->|Yes| ShowError
    CheckError -->|No| RunObjdump
    ShowError --> Wait
    RunObjdump --> UpdateDisplay
    UpdateDisplay --> Wait
```

**Sources:** [diff.py:4475-4520](), [diff.py:4192-4267]()

### Debouncing Logic

The `debounced_fs_watch()` function prevents rapid successive updates:
1. Filesystem events are queued immediately
2. A debounce thread waits `DEBOUNCE_DELAY` (0.1 seconds) after last event
3. Only then does it push a timestamp to the output queue
4. Main loop processes at most one update per timestamp

This prevents redundant builds when multiple files are saved simultaneously.

**Sources:** [diff.py:4192-4267](), [diff.py:640]()

## Data Transformation Summary

The pipeline transforms data through several representations:

```mermaid
graph LR
    Binary["Binary File<br/>(ELF or object)"]
    Raw["Raw Assembly<br/>(objdump stdout)"]
    Preprocessed["Preprocessed<br/>(normalized format)"]
    Lines["List[Line]<br/>(structured objects)"]
    Diff["List[(Line, Line)]<br/>(paired for diff)"]
    Output["List[OutputLine]<br/>(formatted with colors)"]
    Table["TableData<br/>(multi-column)"]
    String["String<br/>(final output)"]
    
    Binary -->|"run_objdump()<br/>subprocess.run()"| Raw
    Raw -->|"preprocess_objdump_out()<br/>restrict, strip, inject DATAREFs"| Preprocessed
    Preprocessed -->|"process()<br/>parse instructions,<br/>apply relocations"| Lines
    Lines -->|"diff_lines()<br/>sequence matching"| Diff
    Diff -->|"do_diff()<br/>score and format"| Output
    Output -->|"align_diffs()<br/>handle threeway"| Table
    Table -->|"formatter.table()<br/>Plain/ANSI/HTML/JSON"| String
```

**Sources:** [diff.py:1151-1178](), [diff.py:1180-1208](), [diff.py:3198-3456](), [diff.py:3566-3589](), [diff.py:3756-4042](), [diff.py:4102-4190](), [diff.py:784-999]()

## Key Code Entities Reference

This table maps pipeline stages to their primary code entities:

| Stage | Function/Class | Lines | Purpose |
|-------|---------------|-------|---------|
| Main | `main()` | 4406-4524 | Orchestrates entire pipeline |
| Config | `create_config()` | 532-591 | Build Config from args + settings |
| Dump Strategy | `dump_elf()` | 1472-1517 | Determine ELF disassembly commands |
| Dump Strategy | `dump_objfile()` | 1520-1557 | Determine object file commands |
| Dump Strategy | `dump_binary()` | 1560-1592 | Determine binary disassembly commands |
| Disassembly | `run_objdump()` | 1151-1178 | Execute objdump subprocess |
| Preprocessing | `preprocess_objdump_out()` | 1180-1208 | Normalize objdump output |
| Parsing | `process()` | 3198-3456 | Parse assembly to Line objects |
| Diffing | `diff_lines()` | 3566-3589 | Sequence matching algorithm |
| Diffing | `do_diff()` | 3756-4042 | Compare and format lines |
| Formatting | `align_diffs()` | 4102-4190 | Multi-column alignment |
| Output | `Formatter.table()` | 791-999 | Format TableData to string |
| Display | `Display` class | 4269-4404 | Manage less pager |
| Watch | `debounced_fs_watch()` | 4192-4267 | Monitor filesystem changes |

**Sources:** [diff.py:4406-4524](), [diff.py:532-591](), [diff.py:1472-1592](), [diff.py:1151-1208](), [diff.py:3198-3456](), [diff.py:3566-4042](), [diff.py:4102-4190](), [diff.py:784-999](), [diff.py:4269-4404](), [diff.py:4192-4267]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)
- [diff_settings.py](diff_settings.py)

</details>



This page explains how asm-differ's configuration system works internally, describing the `Config` and `ProjectSettings` dataclasses, how they are populated from `diff_settings.py` and command-line arguments, and what parameters control system behavior.

For guidance on how to configure asm-differ for specific projects, see [Project Settings (diff_settings.py)](#5.1). For information on command-line options, see [Command-Line Interface](#4).

## Overview

asm-differ uses a two-tier configuration system that separates project-specific settings from runtime options:

1. **Project Settings** (`diff_settings.py`) - Persistent configuration for a specific project (binary paths, architecture, build commands)
2. **Runtime Configuration** (command-line arguments) - Per-invocation options that control diffing behavior (display modes, formatting, algorithms)

These two configuration sources are merged at runtime to produce a complete configuration that controls all aspects of the diffing process.

**Configuration Flow**

```mermaid
graph TB
    DiffSettings["diff_settings.py<br/>apply() function"]
    CLI["Command-Line Arguments<br/>argparse.Namespace"]
    ConfigDict["config: Dict[str, Any]"]
    
    ProjSettings["ProjectSettings dataclass<br/>(lines 439-457)"]
    ConfigObj["Config dataclass<br/>(lines 465-503)"]
    
    ArchSettings["ArchSettings<br/>get_arch()"]
    Formatter["Formatter instance<br/>(Plain/ANSI/HTML/JSON)"]
    
    DiffSettings -->|"populate"| ConfigDict
    ConfigDict -->|"create_project_settings()"| ProjSettings
    CLI -->|"parsed by argparse"| CLI
    
    ProjSettings -->|"create_config()<br/>(lines 532-591)"| ConfigObj
    CLI -->|"create_config()"| ConfigObj
    
    ProjSettings -->|"arch_str"| ArchSettings
    ArchSettings -->|"stored in"| ConfigObj
    
    CLI -->|"--format flag"| Formatter
    Formatter -->|"stored in"| ConfigObj
    
    ConfigObj -->|"controls"| Pipeline["Diffing Pipeline"]
    ProjSettings -->|"controls"| Build["Build & Objdump"]
```

Sources: [diff.py:439-503](), [diff.py:505-591](), [diff_settings.py:1-13]()

## ProjectSettings Dataclass

The `ProjectSettings` dataclass holds project-specific configuration that typically remains constant across multiple invocations for the same project.

**Definition and Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `arch_str` | `str` | Architecture name (`"mips"`, `"ppc"`, `"aarch64"`, etc.) |
| `objdump_executable` | `str` | Path to objdump binary (e.g., `"mips-linux-gnu-objdump"`) |
| `objdump_flags` | `List[str]` | Additional flags to pass to objdump |
| `build_command` | `List[str]` | Command to build the project (default: `["make"]`) |
| `map_format` | `str` | Linker map format (`"gnu"`, `"mw"`, `"ms"`) |
| `build_dir` | `str` | Directory containing build artifacts |
| `map_address_offset` | `int` | Offset to apply when reading addresses from map file |
| `baseimg` | `Optional[str]` | Path to target/reference binary |
| `myimg` | `Optional[str]` | Path to current/working binary |
| `mapfile` | `Optional[str]` | Path to linker map file |
| `source_directories` | `Optional[List[str]]` | Directories containing source code |
| `source_extensions` | `List[str]` | File extensions to consider as source files |
| `show_line_numbers_default` | `bool` | Whether to show line numbers by default |
| `disassemble_all` | `bool` | Use `-D` instead of `-d` for objdump |
| `reg_categories` | `Dict[str, int]` | Custom register categories for scoring |
| `expected_dir` | `str` | Directory for expected/reference object files |

Sources: [diff.py:439-457]()

**Creation Process**

```mermaid
graph LR
    UserDict["config dict<br/>from diff_settings.py"]
    CreateFunc["create_project_settings()<br/>(lines 505-529)"]
    ProjSettings["ProjectSettings object"]
    
    UserDict -->|"get() with defaults"| CreateFunc
    CreateFunc -->|"constructs"| ProjSettings
    
    subgraph "Default Value Resolution"
        GetObjdump["get_objdump_executable()<br/>(lines 594-621)"]
    end
    
    CreateFunc -->|"calls if needed"| GetObjdump
```

Sources: [diff.py:505-529](), [diff.py:594-621]()

The `create_project_settings()` function converts the dictionary populated by `diff_settings.py` into a `ProjectSettings` object, applying defaults where values are not specified:

```python
# Key default values applied during creation:
arch_str = settings.get("arch", "mips")
build_command = settings.get("make_command", ["make", *settings.get("makeflags", [])])
source_extensions = settings.get("source_extensions", [".c", ".h", ".cpp", ".hpp", ".s"])
map_format = settings.get("map_format", "gnu")
show_line_numbers_default = settings.get("show_line_numbers_default", True)
expected_dir = settings.get("expected_dir", "expected/")
```

Sources: [diff.py:505-529]()

## Config Dataclass

The `Config` dataclass holds runtime configuration that controls the behavior of a specific diff operation. It contains all display options, build options, and algorithm parameters.

**Structure Overview**

```mermaid
graph TB
    Config["Config dataclass"]
    
    subgraph "Architecture"
        Arch["arch: ArchSettings"]
    end
    
    subgraph "Build/Objdump Options"
        DiffObj["diff_obj: bool"]
        File["file: Optional[str]"]
        Make["make: bool"]
        SourceOld["source_old_binutils: bool"]
        DiffSection["diff_section: str"]
        Inlines["inlines: bool"]
        MaxSize["max_function_size_lines: int<br/>max_function_size_bytes: int"]
    end
    
    subgraph "Display Options"
        Formatter["formatter: Formatter"]
        DiffMode["diff_mode: DiffMode"]
        BaseShift["base_shift: int"]
        SkipLines["skip_lines: int"]
        Compress["compress: Optional[Compress]"]
        ShowRefs["show_rodata_refs: bool"]
        ShowBranch["show_branches: bool"]
        ShowLineNum["show_line_numbers: bool"]
        ShowSource["show_source: bool"]
        StopRet["stop_at_ret: Optional[int]"]
        IgnoreImms["ignore_large_imms: bool"]
        IgnoreAddr["ignore_addr_diffs: bool"]
        Algorithm["algorithm: str"]
        RegCat["reg_categories: Dict[str, int]"]
        DiffFuncSym["diff_function_symbols: bool"]
    end
    
    subgraph "Score Options"
        ScoreStack["score_stack_differences = True"]
        PenaltyStack["penalty_stackdiff = 1"]
        PenaltyReg["penalty_regalloc = 5"]
        PenaltyReorder["penalty_reordering = 60"]
        PenaltyInsert["penalty_insertion = 100"]
        PenaltyDelete["penalty_deletion = 100"]
    end
    
    Config --> Arch
    Config --> DiffObj
    Config --> Formatter
    Config --> ScoreStack
```

Sources: [diff.py:465-503]()

**Field Categories**

### Build/Objdump Options

These control how binaries are disassembled:

| Field | Type | Description |
|-------|------|-------------|
| `diff_obj` | `bool` | Diff `.o` files instead of whole binaries (`-o` flag) |
| `file` | `Optional[str]` | Specific file to diff (`-f` flag) |
| `make` | `bool` | Run make before diffing (`-m` flag) |
| `source_old_binutils` | `bool` | Use old binutils source mode (`-C` flag) |
| `diff_section` | `str` | Section to diff (default: `".text"`, `-j` flag) |
| `inlines` | `bool` | Show inline function calls (`--inlines` flag) |
| `max_function_size_lines` | `int` | Maximum lines to diff (`--max-lines` flag) |
| `max_function_size_bytes` | `int` | Maximum bytes to diff (computed from lines) |

### Display Options

These control how diffs are formatted and displayed:

| Field | Type | Description |
|-------|------|-------------|
| `formatter` | `Formatter` | Output formatter (Plain/ANSI/HTML/JSON) |
| `diff_mode` | `DiffMode` | Diff mode (NORMAL/SINGLE/SINGLE_BASE/THREEWAY_*) |
| `base_shift` | `int` | Address offset for base comparison (`-S` flag) |
| `skip_lines` | `int` | Skip first N lines of output (`-l` flag) |
| `compress` | `Optional[Compress]` | Compression settings for matching lines |
| `show_rodata_refs` | `bool` | Show .rodata references (`-R` flag) |
| `show_branches` | `bool` | Visualize branches (`-B` flag) |
| `show_line_numbers` | `bool` | Show source line numbers (`-L` flag) |
| `show_source` | `bool` | Show source code (`-c` flag) |
| `stop_at_ret` | `Optional[int]` | Stop at Nth return instruction (`-s` flag) |
| `ignore_large_imms` | `bool` | Treat large immediates as equal (`-i` flag) |
| `ignore_addr_diffs` | `bool` | Ignore address differences (`-I` flag) |
| `algorithm` | `str` | Diff algorithm (`"levenshtein"` or `"difflib"`) |
| `reg_categories` | `Dict[str, int]` | Register category scoring weights |
| `diff_function_symbols` | `bool` | Include function symbols in diff (`-d` flag) |

### Score Options

These are hard-coded constants that control diff scoring:

| Field | Value | Purpose |
|-------|-------|---------|
| `score_stack_differences` | `True` | Whether to penalize stack differences |
| `penalty_stackdiff` | `1` | Penalty for different stack offsets |
| `penalty_regalloc` | `5` | Penalty for different register allocation |
| `penalty_reordering` | `60` | Penalty for reordered instructions |
| `penalty_insertion` | `100` | Penalty for inserted instructions |
| `penalty_deletion` | `100` | Penalty for deleted instructions |

Sources: [diff.py:465-503]()

## Configuration Creation Flow

The `create_config()` function merges command-line arguments with project settings to produce a `Config` object.

```mermaid
graph TB
    Args["args: argparse.Namespace<br/>(command-line)"]
    Project["project: ProjectSettings"]
    
    CreateConfig["create_config()<br/>(lines 532-591)"]
    
    GetArch["get_arch(project.arch_str)<br/>(lines 624-628)"]
    CreateFormatter["Create Formatter<br/>based on args.format"]
    CreateCompress["Create Compress<br/>from args flags"]
    
    ConfigOut["Config object"]
    
    Args --> CreateConfig
    Project --> CreateConfig
    
    CreateConfig --> GetArch
    CreateConfig --> CreateFormatter
    CreateConfig --> CreateCompress
    
    GetArch -->|"returns ArchSettings"| ConfigOut
    CreateFormatter -->|"Plain/ANSI/HTML/JSON"| ConfigOut
    CreateCompress -->|"Optional[Compress]"| ConfigOut
    CreateConfig --> ConfigOut
```

Sources: [diff.py:532-591](), [diff.py:624-628]()

**Key Configuration Logic**

1. **Architecture Resolution**: The `arch_str` from `ProjectSettings` is used to look up the appropriate `ArchSettings` object via `get_arch()`.

2. **Formatter Selection**: Based on `args.format`, one of four formatter types is instantiated:
   - `"plain"` → `PlainFormatter` (lines 537)
   - `"color"` → `AnsiFormatter` (lines 539)
   - `"html"` → `HtmlFormatter` (lines 541)
   - `"json"` → `JsonFormatter` (lines 543)

3. **Compression Settings**: The mutually exclusive `--compress-matching` and `--compress-sameinstr` flags are converted to a `Compress` object (lines 547-555).

4. **Line Number Display**: If `args.show_line_numbers` is `None` (not specified), it defaults to `project.show_line_numbers_default` (lines 557-559).

5. **Source Old Binutils**: Automatically enabled if the objdump executable contains `"llvm-"` (lines 567-568).

Sources: [diff.py:532-591]()

## ArchSettings and Architecture Selection

The `ArchSettings` dataclass defines architecture-specific behavior and is selected based on the `arch_str` field in `ProjectSettings`.

**ArchSettings Structure**

```mermaid
classDiagram
    class ArchSettings {
        +str name
        +Pattern[str] re_int
        +Pattern[str] re_comment
        +Pattern[str] re_reg
        +Pattern[str] re_sprel
        +Pattern[str] re_large_imm
        +Pattern[str] re_imm
        +Pattern[str] re_reloc
        +Set[str] branch_instructions
        +Set[str] instructions_with_address_immediates
        +Set[str] forbidden
        +List[str] arch_flags
        +Set[str] branch_likely_instructions
        +Type[AsmProcessor] proc
        +Optional[bool] big_endian
        +Set[str] delay_slot_instructions
    }
    
    class AsmProcessor {
        <<abstract>>
        +preprocess_objdump()
        +pre_process()
        +process_reloc()
        +normalize()
        +post_process()
        +is_end_of_function()
    }
    
    ArchSettings --> AsmProcessor : proc reference
```

Sources: [diff.py:2632-2649]()

**Architecture Selection Process**

```mermaid
graph LR
    ArchStr["arch_str from ProjectSettings<br/>(e.g., 'mips', 'ppc')"]
    GetArch["get_arch(arch_str)<br/>(lines 624-628)"]
    ArchList["ARCH_SETTINGS list<br/>(global constant)"]
    Matched["Matching ArchSettings object"]
    
    ArchStr --> GetArch
    GetArch -->|"searches"| ArchList
    ArchList -->|"finds match by name"| Matched
    GetArch -->|"returns"| Matched
```

The `get_arch()` function iterates through the `ARCH_SETTINGS` list (containing pre-configured `ArchSettings` for MIPS, PPC, AArch64, ARM32, x86, SH2, M68k) and returns the one matching the requested architecture name.

Sources: [diff.py:624-628]()

## Compress Dataclass

The `Compress` dataclass controls how consecutive matching or similar lines are compressed in the output.

**Definition**

```python
@dataclass
class Compress:
    context: int        # Number of context lines to show around differences
    same_instr: bool    # Whether to compress same-instruction (different regalloc) lines
```

**Creation Logic**

- If `--compress-matching=N` is specified: `Compress(context=N, same_instr=False)`
- If `--compress-sameinstr=N` is specified: `Compress(context=N, same_instr=True)`
- Otherwise: `None` (no compression)

The flags are mutually exclusive and will raise an error if both are specified.

Sources: [diff.py:460-462](), [diff.py:547-555]()

## Configuration Merging and Precedence

The configuration system follows a clear precedence order:

**Precedence Hierarchy**

```mermaid
graph TB
    Hard["Hard-coded Defaults<br/>(in create_project_settings)"]
    User["User Settings<br/>(diff_settings.py)"]
    CLI["Command-Line Arguments"]
    
    Final["Final Config"]
    
    Hard -->|"lowest priority"| User
    User -->|"overrides"| CLI
    CLI -->|"highest priority"| Final
    
    style Final fill:#f9f9f9
```

1. **Hard-coded defaults** - Built into `create_project_settings()` (e.g., `arch="mips"`)
2. **User settings** - Values from `diff_settings.py` override defaults
3. **Command-line arguments** - Override both defaults and user settings

**Example: Line Number Display**

```
1. Default: show_line_numbers_default=True (hard-coded)
2. diff_settings.py: config["show_line_numbers_default"] = False (overrides #1)
3. Command-line: -L or --no-line-numbers (overrides #2)
```

Sources: [diff.py:505-591]()

## Configuration Access Patterns

Throughout the codebase, configuration is accessed via the `Config` and `ProjectSettings` objects passed to various functions.

**Common Access Patterns**

```mermaid
graph LR
    Main["main()"]
    Config["config: Config"]
    Project["project: ProjectSettings"]
    
    RunObjdump["run_objdump(cmd, config, project)"]
    Process["process()"]
    DoDiff["do_diff()"]
    
    Main -->|"creates"| Config
    Main -->|"creates"| Project
    
    Config -->|"passed to"| RunObjdump
    Project -->|"passed to"| RunObjdump
    
    Config -->|"passed to"| Process
    Config -->|"passed to"| DoDiff
    
    subgraph "Architecture-Specific"
        Proc["config.arch.proc(config)"]
        ArchProc["AsmProcessor instance"]
    end
    
    Config -->|"config.arch"| Proc
    Proc --> ArchProc
```

**Key Usage Points**

1. **Objdump execution**: Both `config` and `project` are needed (lines 1151-1177)
   - `project.objdump_executable` - which objdump binary to use
   - `config.arch.arch_flags` - architecture-specific flags
   - `project.objdump_flags` - user-specified additional flags

2. **Assembly processing**: `config.arch.proc(config)` creates an architecture-specific processor (line 1206)
   - The processor accesses various `config` fields during normalization

3. **Diffing**: The `config` object controls algorithm selection, scoring, and display (lines 532-591)
   - `config.algorithm` - which diff algorithm to use
   - `config.penalty_*` - scoring weights
   - `config.formatter` - output formatting

4. **Building**: `project.build_command` used when `config.make` is true (lines 1103-1114)

Sources: [diff.py:1151-1207](), [diff.py:532-591](), [diff.py:1103-1114]()

## Configuration Validation

Several validation checks occur during configuration creation:

**Validation Points**

| Check | Location | Error Condition |
|-------|----------|----------------|
| Both compress flags | lines 551-554 | `--compress-matching` and `--compress-sameinstr` both specified |
| Unsupported format | line 545 | `args.format` not in `{"plain", "color", "html", "json"}` |
| Unknown architecture | line 628 | `arch_str` doesn't match any `ArchSettings.name` |
| Invalid base shift | lines 576-577 | `args.base_shift` can't be parsed as integer expression |
| Binutils source mode | line 1169 | Old binutils doesn't support `--source-comment` |

Sources: [diff.py:545-555](), [diff.py:576-577](), [diff.py:624-628](), [diff.py:1169]()

## Summary

The configuration system provides a clean separation between:

- **Project Settings** (`ProjectSettings`) - Persistent, project-specific configuration loaded from `diff_settings.py`
- **Runtime Configuration** (`Config`) - Per-invocation options from command-line arguments
- **Architecture Settings** (`ArchSettings`) - Architecture-specific patterns and processors

These are merged by `create_config()` with clear precedence (CLI > user settings > defaults) to produce a complete configuration that controls all aspects of the diffing process.

Sources: [diff.py:439-591](), [diff_settings.py:1-13]()

---

# Page: Architecture Support System

# Architecture Support System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)
- [test.py](test.py)

</details>



## Purpose and Scope

This document describes the multi-architecture design of asm-differ's core diffing engine. It explains how the system supports multiple instruction set architectures (MIPS, PowerPC, AArch64, ARM32, x86, SH2/SH4, m68k) through a plugin-like architecture using the `ArchSettings` configuration dataclass and the `AsmProcessor` class hierarchy. For information about configuring architecture settings in your project, see [Project Settings (diff_settings.py)](#5.1).

The architecture support system has two primary layers:

1. **Configuration Layer**: `ArchSettings` dataclass that defines architecture-specific parameters, regex patterns, and instruction sets
2. **Processing Layer**: `AsmProcessor` class hierarchy that implements architecture-specific assembly parsing, normalization, and relocation handling

## System Overview

The architecture support system enables asm-differ to handle different CPU architectures by abstracting architecture-specific behavior into pluggable components. When processing assembly code, the system selects the appropriate architecture configuration and processor implementation based on the `arch_str` specified in the project settings.

```mermaid
graph TB
    ProjectSettings["ProjectSettings<br/>(arch_str field)"]
    GetArch["get_arch()<br/>Factory Function"]
    ArchSettings["ArchSettings<br/>Dataclass"]
    AsmProcessor["AsmProcessor<br/>Base Class"]
    
    ProcMIPS["AsmProcessorMIPS"]
    ProcPPC["AsmProcessorPPC"]
    ProcAArch64["AsmProcessorAArch64"]
    ProcARM32["AsmProcessorARM32"]
    ProcX86["AsmProcessorX86"]
    ProcSH2["AsmProcessorSH2"]
    ProcM68k["AsmProcessorM68k"]
    
    Config["Config<br/>(arch field)"]
    Process["process()<br/>Line-by-line parsing"]
    
    ProjectSettings -->|"arch_str"| GetArch
    GetArch -->|"returns"| ArchSettings
    ArchSettings -->|"references"| AsmProcessor
    ArchSettings -->|"stored in"| Config
    
    AsmProcessor <-."|implements"| ProcMIPS
    AsmProcessor <-."|implements"| ProcPPC
    AsmProcessor <-."|implements"| ProcAArch64
    AsmProcessor <-."|implements"| ProcARM32
    AsmProcessor <-."|implements"| ProcX86
    AsmProcessor <-."|implements"| ProcSH2
    AsmProcessor <-."|implements"| ProcM68k
    
    Config -->|"provides arch to"| Process
    Process -->|"instantiates"| AsmProcessor
```

**Diagram: Architecture Support System Components**

Sources: [diff.py:624-628](), [diff.py:2632-2650](), [diff.py:1596-1629]()

## ArchSettings Dataclass

The `ArchSettings` dataclass serves as the central configuration object for each supported architecture. It contains all architecture-specific parameters needed for parsing and processing assembly code.

### Structure

```mermaid
classDiagram
    class ArchSettings {
        +str name
        +Pattern~str~ re_int
        +Pattern~str~ re_comment
        +Pattern~str~ re_reg
        +Pattern~str~ re_sprel
        +Pattern~str~ re_large_imm
        +Pattern~str~ re_imm
        +Pattern~str~ re_reloc
        +Set~str~ branch_instructions
        +Set~str~ instructions_with_address_immediates
        +Set~str~ forbidden
        +List~str~ arch_flags
        +Set~str~ branch_likely_instructions
        +Type~AsmProcessor~ proc
        +Optional~bool~ big_endian
        +Set~str~ delay_slot_instructions
    }
```

**Diagram: ArchSettings Dataclass Fields**

Sources: [diff.py:2632-2650]()

### Key Fields

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Architecture identifier (e.g., "mips", "ppc", "aarch64") |
| `re_int` | `Pattern[str]` | Regex to match integer immediates |
| `re_comment` | `Pattern[str]` | Regex to extract comments from assembly lines |
| `re_reg` | `Pattern[str]` | Regex to match register names |
| `re_sprel` | `Pattern[str]` | Regex to match stack pointer-relative addressing |
| `re_large_imm` | `Pattern[str]` | Regex to match large immediates (for normalization) |
| `re_imm` | `Pattern[str]` | Regex to match general immediates |
| `re_reloc` | `Pattern[str]` | Regex to identify relocation entries |
| `branch_instructions` | `Set[str]` | Set of branch/jump instruction mnemonics |
| `instructions_with_address_immediates` | `Set[str]` | Instructions that use address immediates |
| `forbidden` | `Set[str]` | Characters forbidden in symbol names |
| `arch_flags` | `List[str]` | Command-line flags to pass to objdump |
| `branch_likely_instructions` | `Set[str]` | Branch instructions with likely variants (MIPS) |
| `proc` | `Type[AsmProcessor]` | Reference to processor class for this architecture |
| `big_endian` | `Optional[bool]` | Endianness of the architecture |
| `delay_slot_instructions` | `Set[str]` | Instructions with delay slots |

Sources: [diff.py:2632-2650]()

### Factory Function: get_arch()

The `get_arch()` function acts as a factory that returns the appropriate `ArchSettings` instance for a given architecture string.

```mermaid
graph LR
    Input["arch_str<br/>(e.g. 'mips')"]
    GetArch["get_arch()"]
    Loop["Iterate ARCH_SETTINGS list"]
    Match{"name == arch_str?"}
    Return["Return ArchSettings"]
    Error["Raise ValueError"]
    
    Input --> GetArch
    GetArch --> Loop
    Loop --> Match
    Match -->|"Yes"| Return
    Match -->|"No"| Loop
    Loop -->|"None found"| Error
```

**Diagram: get_arch() Factory Function Flow**

Sources: [diff.py:624-628]()

The function iterates through the global `ARCH_SETTINGS` list (defined later in the file) and returns the first `ArchSettings` instance whose `name` field matches the requested architecture string. If no match is found, it raises a `ValueError`.

## AsmProcessor Class Hierarchy

The `AsmProcessor` class hierarchy provides the processing logic for architecture-specific assembly code handling. Each architecture implements a subclass that overrides specific methods to handle its unique characteristics.

### Base Class: AsmProcessor

The `AsmProcessor` base class defines the interface that all architecture-specific processors must implement (though most methods have default no-op implementations).

```mermaid
classDiagram
    class AsmProcessor {
        +Config config
        +__init__(config: Config)
        +preprocess_objdump(objdump: str) str
        +pre_process(mnemonic, args, next_row, comment) Tuple
        +process_reloc(row, prev) Tuple
        +normalize(mnemonic, row) str
        #_normalize_arch_specific(mnemonic, row) str
        +post_process(lines: List~Line~) None
        +is_end_of_function(mnemonic, args) bool
    }
```

**Diagram: AsmProcessor Base Class Methods**

Sources: [diff.py:1596-1629]()

### Method Responsibilities

| Method | When Called | Purpose |
|--------|-------------|---------|
| `preprocess_objdump()` | During `run_objdump()`, before parsing | Architecture-specific normalization of raw objdump output |
| `pre_process()` | During line parsing, before normalization | Adjust mnemonic/args before processing, inspect next line for context |
| `process_reloc()` | When a relocation line is encountered | Parse and apply relocation to previous instruction |
| `normalize()` | For each instruction line | Normalize instruction format for comparison |
| `_normalize_arch_specific()` | Called by `normalize()` | Architecture-specific normalization logic |
| `post_process()` | After all lines parsed | Perform multi-line analysis (e.g., jump tables, data pools) |
| `is_end_of_function()` | During parsing | Detect function return instructions |

Sources: [diff.py:1596-1629]()

### Inheritance Hierarchy

```mermaid
graph TB
    Base["AsmProcessor<br/>(Base Class)"]
    
    MIPS["AsmProcessorMIPS<br/>Lines 1631-1683"]
    PPC["AsmProcessorPPC<br/>Lines 1685-1786"]
    ARM32["AsmProcessorARM32<br/>Lines 1808-1972"]
    AArch64["AsmProcessorAArch64<br/>Lines 1974-2022"]
    X86["AsmProcessorX86<br/>Lines 2024-2193"]
    SH2["AsmProcessorSH2<br/>Lines 2214-2581"]
    M68k["AsmProcessorM68k<br/>Lines 2583-2630"]
    
    Base --> MIPS
    Base --> PPC
    Base --> ARM32
    Base --> AArch64
    Base --> X86
    Base --> SH2
    Base --> M68k
```

**Diagram: AsmProcessor Inheritance Hierarchy**

Sources: [diff.py:1596-1629](), [diff.py:1631-1683](), [diff.py:1685-1786](), [diff.py:1808-1972](), [diff.py:1974-2022](), [diff.py:2024-2193](), [diff.py:2214-2581](), [diff.py:2583-2630]()

## Architecture-Specific Implementations

Each architecture implements a subset of the `AsmProcessor` methods based on its unique requirements. Below is a breakdown of which methods each architecture overrides:

### Method Override Matrix

| Architecture | `preprocess_objdump` | `pre_process` | `process_reloc` | `_normalize_arch_specific` | `post_process` | `is_end_of_function` |
|--------------|---------------------|---------------|----------------|---------------------------|----------------|---------------------|
| **MIPS** | No | No | Yes | No | No | Yes |
| **PPC** | No | Yes | Yes | No | No | Yes |
| **ARM32** | Yes | No | Yes | Yes | Yes | No |
| **AArch64** | No | No | No | Yes | No | No |
| **x86** | No | Yes | Yes | No | No | Yes |
| **SH2** | Yes | No | Yes | Yes | Yes | Yes |
| **m68k** | No | Yes | Yes | No | No | Yes |

Sources: [diff.py:1631-2630]()

### Example: MIPS Architecture Implementation

The MIPS processor demonstrates a typical architecture implementation with relocation handling and function end detection.

```mermaid
graph TB
    Start["AsmProcessorMIPS<br/>instantiated"]
    Init["__init__()<br/>self.seen_jr_ra = False"]
    
    ProcessReloc["process_reloc()<br/>Handle R_MIPS_* relocations"]
    RelTypes["Parse relocation types:<br/>R_MIPS_LO16<br/>R_MIPS_HI16<br/>R_MIPS_26<br/>R_MIPS_GPREL16<br/>etc."]
    ReplaceImm["Replace immediate<br/>with symbol + addend"]
    
    EndFunc["is_end_of_function()"]
    CheckRa{"mnemonic == 'jr'<br/>AND args == 'ra'?"}
    SetFlag["seen_jr_ra = True"]
    ReturnTrue["Return True if<br/>seen_jr_ra"]
    
    Start --> Init
    Init --> ProcessReloc
    ProcessReloc --> RelTypes
    RelTypes --> ReplaceImm
    
    Init --> EndFunc
    EndFunc --> CheckRa
    CheckRa -->|Yes| SetFlag
    CheckRa -->|No| ReturnTrue
    SetFlag --> ReturnTrue
```

**Diagram: AsmProcessorMIPS Implementation Flow**

Sources: [diff.py:1631-1683]()

The MIPS processor handles various relocation types (LO16, HI16, GOT16, etc.) and tracks `jr ra` instructions to detect function boundaries. The `seen_jr_ra` flag handles delay slots—the function ends after the instruction following the `jr ra`.

### Example: ARM32 Complex Processing

ARM32 demonstrates the most complex processing with jump table normalization, requiring extensive preprocessing and post-processing.

```mermaid
graph TB
    Preprocess["preprocess_objdump()"]
    Iterator["_lines_iterator()"]
    JumpTable{"Detect jump table?<br/>ARM32_JUMP_TABLE_START"}
    CountEntries["_jump_table_entries_count()<br/>Find cmp instruction"]
    Transform["Transform .word entries<br/>to .short entries<br/>with branch targets"]
    
    PostProcess["post_process()"]
    JumpPost["_post_process_jump_tables()<br/>Set branch_target field"]
    PoolPost["_post_process_data_pools()<br/>Annotate data pool loads"]
    
    Normalize["_normalize_arch_specific()"]
    NormBl["_normalize_bl()<br/>Ignore bl addresses"]
    NormPool["_normalize_data_pool()<br/>Remove pool addresses"]
    
    Preprocess --> Iterator
    Iterator --> JumpTable
    JumpTable -->|Yes| CountEntries
    CountEntries --> Transform
    
    PostProcess --> JumpPost
    PostProcess --> PoolPost
    
    Normalize --> NormBl
    Normalize --> NormPool
```

**Diagram: AsmProcessorARM32 Processing Pipeline**

Sources: [diff.py:1808-1972]()

ARM32's complexity stems from:
1. **Jump Tables**: Detected via `add pc, r1` patterns and associated `cmp` instructions, normalized to consistent format
2. **Data Pools**: PC-relative loads (`ldr r4, [pc, #56]`) that reference literal pools, tracked and annotated
3. **Address Normalization**: When `ignore_addr_diffs` is enabled, normalizes `bl` instructions and ADRP/LDR pairs

### Example: SH2 Endianness and Data Handling

The SH2 processor implements the most sophisticated preprocessing due to objdump's inability to distinguish code from data in the instruction stream.

```mermaid
graph TB
    Preprocess["preprocess_objdump()"]
    TestEndian["_test_endian()<br/>Detect big/little endian"]
    Collect["_collect_and_normalize()<br/>First pass through lines"]
    
    CatalogRelocs["Catalog all R_SH_* relocations"]
    DetectImms["Detect mov.l/mov.w<br/>immediate loads"]
    DetectJtbl["Detect jump tables<br/>via braf/jmp + mova"]
    
    FixData["Second pass:<br/>Fix data mistaken as code"]
    LongWord[".long entries for 32-bit data"]
    ShortWord[".word entries for 16-bit data"]
    JtblEntries["Jump table entries<br/>with branch targets"]
    
    Preprocess --> TestEndian
    TestEndian --> Collect
    Collect --> CatalogRelocs
    Collect --> DetectImms
    Collect --> DetectJtbl
    Collect --> FixData
    FixData --> LongWord
    FixData --> ShortWord
    FixData --> JtblEntries
```

**Diagram: AsmProcessorSH2 Preprocessing Pipeline**

Sources: [diff.py:2214-2581]()

SH2's preprocessing challenges:
1. **Endianness Detection**: Examines `mov` instruction byte patterns to determine endianness
2. **Data vs Code**: Literal pools and jump tables appear as instructions; must be rewritten as `.word`/`.long`
3. **Jump Table Detection**: Searches backward for `cmp` instructions to determine table size, correlates with `mova` and `braf`/`jmp`
4. **PC-Relative Loads**: Normalizes `mov.l @(offset,pc),rN` patterns to consistent format

## Architecture Constants and Patterns

Each architecture defines sets of instructions and regex patterns used by the processing system. These are defined as module-level constants.

### MIPS Constants

```
MIPS_BRANCH_LIKELY_INSTRUCTIONS = {
    "beql", "bnel", "beqzl", "bnezl", 
    "bgezl", "bgtzl", "blezl", "bltzl",
    "bc1tl", "bc1fl"
}

MIPS_BRANCH_INSTRUCTIONS = MIPS_BRANCH_LIKELY_INSTRUCTIONS.union({
    "b", "beq", "bne", "beqz", "bnez",
    "bgez", "bgtz", "blez", "bltz",
    "bc1t", "bc1f"
})
```

Sources: [diff.py:2652-2678]()

### ARM32 Constants

ARM32 generates branch instructions dynamically by combining prefixes, conditions, and suffixes:

```
ARM32_PREFIXES = {"b", "bl"}
ARM32_CONDS = {
    "", "eq", "ne", "cs", "cc", "mi", "pl",
    "vs", "vc", "hi", "ls", "ge", "lt", "gt", "le", "al"
}
ARM32_SUFFIXES = {"", ".n", ".w"}

ARM32_BRANCH_INSTRUCTIONS = {
    f"{prefix}{cond}{suffix}"
    for prefix in ARM32_PREFIXES
    for cond in ARM32_CONDS
    for suffix in ARM32_SUFFIXES
}
```

This generates all valid combinations like `b`, `beq`, `bne.w`, `bleq`, etc.

Sources: [diff.py:2680-2705]()

### Architecture-Specific Regex Patterns

Each architecture defines regex patterns for parsing assembly constructs. Examples:

**ARM32 Patterns:**
- `ARM32_COMPARE_IMM_PATTERN`: `r"cmp\s+(r[0-9]|1[0-3]),\s+#(\w+)"`
- `ARM32_JUMP_TABLE_START`: `r"add\s+pc,\s*r"`
- `ARM32_LOAD_POOL_PATTERN`: Pattern to match `ldr` from PC-relative pools

**SH2 Patterns:**
- `SH_POOL_PATTERN`: Matches `mov.l/mov.w` PC-relative loads
- `SH_POOL_PATTERN_NORM`: Normalized version with PC-relative notation

Sources: [diff.py:1789-1806](), [diff.py:2200-2211]()

## ArchSettings Instances

The file defines global `ArchSettings` instances for each supported architecture. Each instance is constructed with architecture-specific parameters and added to the `ARCH_SETTINGS` list.

### Example: MIPS_SETTINGS

```
MIPS_SETTINGS = ArchSettings(
    name="mips",
    re_int=re.compile(...),
    re_comment=re.compile(...),
    re_reg=re.compile(...),
    re_sprel=re.compile(...),
    re_large_imm=re.compile(...),
    re_imm=re.compile(...),
    re_reloc=re.compile(...),
    branch_instructions=MIPS_BRANCH_INSTRUCTIONS,
    instructions_with_address_immediates=MIPS_BRANCH_INSTRUCTIONS | {"jal", "j"},
    branch_likely_instructions=MIPS_BRANCH_LIKELY_INSTRUCTIONS,
    proc=AsmProcessorMIPS,
    big_endian=True,
    delay_slot_instructions=MIPS_BRANCH_INSTRUCTIONS | {"jal", "j", "jalr", "jr"}
)
```

Sources: [diff.py:2707-2878]() (approximate range for architecture settings definitions)

### Complete Architecture List

The `ARCH_SETTINGS` list contains instances for:

1. **MIPS_SETTINGS** - Big-endian MIPS with delay slots
2. **PPC_SETTINGS** - PowerPC with complex relocations
3. **AARCH64_SETTINGS** - 64-bit ARM
4. **ARM32_SETTINGS** - 32-bit ARM with Thumb support
5. **X86_SETTINGS** - x86/x86_64 with various relocation types
6. **SH2_SETTINGS** - SuperH SH2 with endianness detection
7. **SH4_SETTINGS** - SuperH SH4 (shares SH2 processor)
8. **M68K_SETTINGS** - Motorola 68000

Sources: [diff.py:2707-2878]() (approximate range)

## Integration with Main Processing Pipeline

The architecture support system integrates with the main diff pipeline at several key points:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Create as "create_config()"
    participant GetArch as "get_arch()"
    participant RunObj as "run_objdump()"
    participant Preproc as "preprocess_objdump_out()"
    participant Process as "process()"
    participant Proc as "AsmProcessor instance"
    
    Main->>Create: args, project
    Create->>GetArch: project.arch_str
    GetArch-->>Create: ArchSettings
    Note over Create: Config.arch = ArchSettings
    Create-->>Main: Config
    
    Main->>RunObj: cmd, config, project
    Note over RunObj: Calls objdump with<br/>config.arch.arch_flags
    RunObj->>Preproc: objdump_out, config
    Preproc->>Proc: config.arch.proc(config)
    Note over Proc: Instantiate processor
    Proc->>Proc: preprocess_objdump()
    Proc-->>Preproc: normalized output
    Preproc-->>RunObj: preprocessed asm
    
    RunObj->>Process: asm_lines, config
    Process->>Proc: pre_process(mnemonic, args)
    Process->>Proc: process_reloc(row, prev)
    Process->>Proc: normalize(mnemonic, row)
    Process->>Proc: is_end_of_function()
    Note over Process: Build Line objects
    Process->>Proc: post_process(lines)
    Proc-->>Process: processed lines
```

**Diagram: Architecture System Integration in Processing Pipeline**

Sources: [diff.py:532-592](), [diff.py:624-628](), [diff.py:1151-1208](), [diff.py:3198-3499]()

### Key Integration Points

1. **Configuration Creation** [diff.py:532-592](): The `create_config()` function calls `get_arch()` to populate `Config.arch` with the appropriate `ArchSettings` instance.

2. **Objdump Execution** [diff.py:1151-1177](): The `run_objdump()` function uses `config.arch.arch_flags` to pass architecture-specific flags to objdump.

3. **Preprocessing** [diff.py:1180-1208](): The `preprocess_objdump_out()` function instantiates the processor via `config.arch.proc(config)` and calls `preprocess_objdump()`.

4. **Line-by-Line Processing** [diff.py:3198-3499](): The `process()` function uses the processor for relocation handling, normalization, and function boundary detection.

5. **Post-Processing**: After all lines are parsed, `post_process()` is called for multi-line analysis like jump table and data pool annotation.

## Adding New Architectures

To add support for a new architecture, follow these steps:

### Step 1: Define Instruction Sets

Create module-level constants for branch instructions and other architecture-specific instruction categories:

```python
NEW_ARCH_BRANCH_INSTRUCTIONS = {"b", "beq", "bne", ...}
NEW_ARCH_CALL_INSTRUCTIONS = {"bl", "jal", ...}
```

### Step 2: Create AsmProcessor Subclass

Implement a new processor class, overriding methods as needed:

```python
class AsmProcessorNewArch(AsmProcessor):
    def process_reloc(self, row: str, prev: str) -> Tuple[str, Optional[str]]:
        # Handle NEW_ARCH relocations
        ...
    
    def is_end_of_function(self, mnemonic: str, args: str) -> bool:
        # Detect return instructions
        return mnemonic == "ret"
```

### Step 3: Define ArchSettings Instance

Create an `ArchSettings` instance with all required parameters:

```python
NEW_ARCH_SETTINGS = ArchSettings(
    name="newarch",
    re_int=re.compile(r"..."),
    re_comment=re.compile(r"..."),
    re_reg=re.compile(r"..."),
    re_sprel=re.compile(r"..."),
    re_large_imm=re.compile(r"..."),
    re_imm=re.compile(r"..."),
    re_reloc=re.compile(r"..."),
    branch_instructions=NEW_ARCH_BRANCH_INSTRUCTIONS,
    instructions_with_address_immediates=NEW_ARCH_CALL_INSTRUCTIONS,
    proc=AsmProcessorNewArch,
    big_endian=True,  # or False
)
```

### Step 4: Add to ARCH_SETTINGS List

Add the new settings to the `ARCH_SETTINGS` list so `get_arch()` can find it:

```python
ARCH_SETTINGS = [
    MIPS_SETTINGS,
    PPC_SETTINGS,
    # ... existing architectures ...
    NEW_ARCH_SETTINGS,  # Add here
]
```

### Step 5: Update Documentation

Update the command-line help text in the argument parser to mention the new architecture:

```python
parser = argparse.ArgumentParser(
    description="Diff MIPS, PPC, AArch64, ARM32, SH2, SH4, m68k, or newarch assembly."
)
```

Sources: [diff.py:67-69]()

### Testing New Architectures

The test suite in `test.py` demonstrates architecture-specific testing patterns. For a new architecture:

1. Create test cases that construct a `Config` with your `ArchSettings`
2. Test processor methods with representative assembly snippets
3. Verify regex patterns match expected instruction formats
4. Test relocation handling with actual relocation entries

Sources: [test.py:1-191]()

## Architecture-Specific Challenges

### Delay Slots (MIPS, SH2)

MIPS and SH2 have delay slots—the instruction after a branch executes before the branch takes effect. The `is_end_of_function()` method must account for this by tracking when a return instruction has been seen and ending the function after the next instruction.

Sources: [diff.py:1677-1682](), [diff.py:2579-2580]()

### Jump Tables (ARM32, SH2)

ARM32 and SH2 require sophisticated jump table detection:
- **ARM32**: Searches backward for `cmp` instructions, detects `add pc, rN` patterns
- **SH2**: Correlates `braf`/`jmp` with preceding `mova` and `cmp` instructions

Sources: [diff.py:1878-1893](), [diff.py:2409-2466]()

### Literal Pools (ARM32, SH2)

PC-relative loads that reference data pools require special handling to annotate instructions with the actual data values being loaded.

Sources: [diff.py:1951-1971](), [diff.py:2554-2577]()

### Complex Relocations (PPC, x86)

PowerPC and x86 have numerous relocation types with different semantics. Each processor must handle all relevant relocation types and apply appropriate symbol transformations.

Sources: [diff.py:1739-1782](), [diff.py:2043-2189]()

### Endianness (SH2, MIPS)

Some architectures require endianness detection or configuration. SH2 auto-detects endianness from instruction byte patterns, while MIPS is configured as big-endian by default.

Sources: [diff.py:2468-2495](), [diff.py:2632-2650]()

---

# Page: Assembly Processing Pipeline

# Assembly Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)
- [test.py](test.py)

</details>



## Purpose and Scope

This page details how raw objdump output is transformed into structured `Line` objects through a multi-stage processing pipeline. The pipeline handles preprocessing, parsing, relocation handling, normalization, and post-processing to prepare assembly code for diffing.

For information about the overall execution flow, see [Main Execution Pipeline](#3.1). For details about architecture-specific implementations, see [Architecture Support System](#3.3). For how the resulting Line objects are diffed, see [Diffing Engine](#3.5).

## Pipeline Overview

The assembly processing pipeline transforms raw objdump text into structured data through five sequential stages:

```mermaid
graph TB
    Raw["Raw objdump output<br/>(subprocess stdout)"]
    Preprocess["preprocess_objdump_out()<br/>Function restriction, header stripping,<br/>DATAREF injection"]
    ArchPreprocess["AsmProcessor.preprocess_objdump()<br/>Architecture-specific preprocessing"]
    Parse["process() function<br/>Line-by-line parsing"]
    PostProcess["AsmProcessor.post_process()<br/>Jump tables, data pools, etc."]
    Lines["List[Line]<br/>Structured assembly data"]
    
    Raw --> Preprocess
    Preprocess --> ArchPreprocess
    ArchPreprocess --> Parse
    Parse --> PostProcess
    PostProcess --> Lines
    
    subgraph "Stage 1: Initial Preprocessing"
        Preprocess
    end
    
    subgraph "Stage 2: Architecture Preprocessing"
        ArchPreprocess
    end
    
    subgraph "Stage 3-4: Per-Line Processing"
        Parse
        ParseSub1["• Address/bytes extraction"]
        ParseSub2["• Mnemonic/args parsing"]
        ParseSub3["• AsmProcessor.pre_process()"]
        ParseSub4["• Relocation handling (process_reloc)"]
        ParseSub5["• Normalization (normalize)"]
        ParseSub6["• Line object creation"]
        
        Parse -.contains.- ParseSub1
        Parse -.contains.- ParseSub2
        Parse -.contains.- ParseSub3
        Parse -.contains.- ParseSub4
        Parse -.contains.- ParseSub5
        Parse -.contains.- ParseSub6
    end
    
    subgraph "Stage 5: Post-Processing"
        PostProcess
    end
```

**Sources:** [diff.py:1151-1207](), [diff.py:1596-1629]()

## Stage 1: Objdump Execution and Initial Preprocessing

### run_objdump Function

The `run_objdump()` function executes the objdump binary and returns preprocessed assembly text:

```mermaid
graph LR
    Cmd["ObjdumpCommand<br/>(flags, target, restrict)"]
    Subprocess["subprocess.run()<br/>objdump executable"]
    Stdout["Raw objdump output"]
    Preprocess["preprocess_objdump_out()"]
    Result["Preprocessed string"]
    
    Cmd --> Subprocess
    Subprocess --> Stdout
    Stdout --> Preprocess
    Preprocess --> Result
```

The function constructs the objdump command using:
- `project.objdump_executable` (e.g., `mips-linux-gnu-objdump`)
- `config.arch.arch_flags` (architecture-specific flags)
- `project.objdump_flags` (user-specified flags)
- Command-specific flags (e.g., `--start-address`, `--stop-address`)

**Sources:** [diff.py:1151-1177]()

### preprocess_objdump_out Function

The `preprocess_objdump_out()` function performs three preprocessing operations:

| Operation | Condition | Description |
|-----------|-----------|-------------|
| Function restriction | `restrict is not None` | Calls `restrict_to_function()` to extract only the specified function |
| Header stripping | `restrict is None` | Removes the first 6 lines of objdump output (file metadata) |
| DATAREF injection | `obj_data and config.show_rodata_refs` | Prepends lines describing .rodata → .text references for jump tables |
| Architecture preprocessing | Always | Calls `processor.preprocess_objdump(out)` |

```mermaid
graph TB
    Input["objdump output string"]
    CheckRestrict{"restrict != None?"}
    RestrictFunc["restrict_to_function()<br/>Extract single function"]
    StripHeader["Strip 6 header lines"]
    CheckRodata{"obj_data and<br/>show_rodata_refs?"}
    AddDatarefs["parse_elf_rodata_references()<br/>serialize_rodata_references()<br/>Prepend DATAREF lines"]
    ArchPreproc["processor.preprocess_objdump()"]
    Output["Preprocessed string"]
    
    Input --> CheckRestrict
    CheckRestrict -->|yes| RestrictFunc
    CheckRestrict -->|no| StripHeader
    RestrictFunc --> CheckRodata
    StripHeader --> CheckRodata
    CheckRodata -->|yes| AddDatarefs
    CheckRodata -->|no| ArchPreproc
    AddDatarefs --> ArchPreproc
    ArchPreproc --> Output
```

**DATAREF Format:** Lines like `DATAREF <text_offset> <from_offset> <from_section>` indicate that a data section (e.g., `.rodata`) at `from_offset` references code at `text_offset`.

**Sources:** [diff.py:1180-1207](), [diff.py:1117-1130](), [diff.py:1353-1469]()

## Stage 2: Architecture-Specific Preprocessing

Each `AsmProcessor` subclass can implement `preprocess_objdump()` to perform bulk transformations before line-by-line parsing.

### AsmProcessor.preprocess_objdump()

The base class is a no-op, but architecture-specific processors override it:

| Processor | Implementation | Purpose |
|-----------|---------------|---------|
| `AsmProcessor` | No-op | Default behavior [diff.py:1602-1603]() |
| `AsmProcessorARM32` | Jump table normalization | Converts `.word` entries to `.short` pairs, adds branch targets [diff.py:1816-1846]() |
| `AsmProcessorSH2` | Complex preprocessing | Detects and reformats jump tables, literal pools, and relocations [diff.py:2232-2281]() |
| Other processors | No-op | Use default implementation |

### ARM32 Example: Jump Table Preprocessing

ARM32's `preprocess_objdump()` transforms jump table entries from `.word` format to `.short` format with computed branch targets:

```mermaid
graph TB
    Input["Raw objdump lines"]
    Detect["_lines_iterator()<br/>Detect 'add pc, r' instruction"]
    Count["_jump_table_entries_count()<br/>Find 'cmp' instruction<br/>Extract entry count"]
    Transform["Convert .word → .short pairs<br/>Calculate branch targets<br/>Add comments"]
    Output["Normalized lines"]
    
    Input --> Detect
    Detect --> Count
    Count --> Transform
    Transform --> Output
    
    Example1["Example Input:<br/>44: 00060032 .word 0x00060032"]
    Example2["Example Output:<br/>44: 0032 .short 0x0032 ; 0x64<br/>46: 0006 .short 0x0006 ; 0x66"]
    
    Transform -.produces.- Example2
    Example1 -.feeds.- Transform
```

**Sources:** [diff.py:1816-1893]()

### SH2 Example: Literal Pool and Jump Table Detection

SH2's `preprocess_objdump()` is the most complex, handling:
1. Endianness detection via instruction byte patterns
2. PC-relative move instruction normalization
3. Jump table detection and formatting
4. Relocation cataloging

**Sources:** [diff.py:2232-2437]()

## Stage 3: Line-by-Line Parsing

The `process()` function (implementation details in full codebase) iterates through preprocessed lines and creates `Line` objects. For each line, it performs:

```mermaid
graph TB
    LineInput["Preprocessed line string"]
    ParseAddr["Extract address and bytes<br/>(regex matching)"]
    ParseInst["Parse mnemonic and arguments<br/>(split on tabs/spaces)"]
    ParseComment["Extract comment<br/>(after '#', ';', or '!')"]
    CheckReloc{"Next line is<br/>relocation?"}
    PreProcess["processor.pre_process()<br/>(mnemonic, args, next_row, comment)"]
    ProcessReloc["processor.process_reloc()<br/>(reloc_line, current_line)"]
    Normalize["processor.normalize()<br/>(mnemonic, row)"]
    CreateLine["Create Line object"]
    
    LineInput --> ParseAddr
    ParseAddr --> ParseInst
    ParseInst --> ParseComment
    ParseComment --> CheckReloc
    CheckReloc -->|yes| PreProcess
    CheckReloc -->|no| PreProcess
    PreProcess --> ProcessReloc
    ProcessReloc --> Normalize
    Normalize --> CreateLine
```

**Sources:** [diff.py:2858-3141]() (referenced, implementation in full codebase)

## Stage 4: Relocation Handling

### Relocation Line Format

Relocations appear as separate lines after the instruction they modify. The format varies by architecture:

**MIPS Example:**
```
4: 3c010000    lui     at,0x0
           4: R_MIPS_HI16  symbol_name
```

**PPC Example:**
```
0: 3c 60 00 00    lis     r3,0
           0: R_PPC_ADDR16_HA symbol_name
```

**ARM32 Example:**
```
0: e59f0000    ldr     r0, [pc]
           0: R_ARM_ABS32  symbol_name
```

### process_reloc Method

Each `AsmProcessor` implements `process_reloc(row, prev)` to replace placeholder immediates with symbolic names:

```mermaid
graph LR
    Inputs["row: relocation line<br/>prev: instruction line"]
    ParseReloc["Extract relocation type<br/>and symbol name"]
    ParseImm["parse_relocated_line()<br/>Extract immediate from prev"]
    CalcAddend["reloc_addend_from_imm()<br/>Calculate addend"]
    Format["Format based on relocation type<br/>e.g., %hi, %lo, @ha, @l"]
    Replace["Replace immediate with symbol"]
    Output["(modified_line, symbol)"]
    
    Inputs --> ParseReloc
    Inputs --> ParseImm
    ParseImm --> CalcAddend
    ParseReloc --> Format
    CalcAddend --> Format
    Format --> Replace
    Replace --> Output
```

### Relocation Type Handling by Architecture

| Architecture | Method | Key Relocation Types |
|--------------|--------|---------------------|
| MIPS | `AsmProcessorMIPS.process_reloc()` | `R_MIPS_HI16`, `R_MIPS_LO16`, `R_MIPS_26`, `R_MIPS_GPREL16` [diff.py:1636-1675]() |
| PPC | `AsmProcessorPPC.process_reloc()` | `R_PPC_ADDR16_HI/HA/LO`, `R_PPC_EMB_SDA21`, `R_PPC_REL24` [diff.py:1739-1782]() |
| ARM32 | `AsmProcessorARM32.process_reloc()` | `R_ARM_ABS32`, `R_ARM_V4BX` [diff.py:1895-1916]() |
| x86 | `AsmProcessorX86.process_reloc()` | `R_386_32`, `R_386_PC32`, `R_386_GOT32`, `R_386_PLT32` [diff.py:2043-2189]() |
| SH2 | `AsmProcessorSH2.process_reloc()` | `R_SH_DIR32`, `R_SH_DIR16`, `R_SH_IND12W`, `R_SH_DIR8WPL` [diff.py:2497-2538]() |
| M68k | `AsmProcessorM68k.process_reloc()` | `R_68K_32`, `R_68K_16`, `R_68K_GOT32O` [diff.py:2594-2626]() |

**Sources:** [diff.py:1610-1611](), [diff.py:1636-1675](), [diff.py:1739-1782](), [diff.py:1895-1916](), [diff.py:2043-2189](), [diff.py:2497-2538](), [diff.py:2594-2626]()

## Stage 5: Normalization

### normalize Method

The `normalize()` method is called exactly once per line to standardize representation for diffing. It applies two transformations:

1. **Architecture-specific normalization** via `_normalize_arch_specific()`
2. **Large immediate suppression** (if `config.ignore_large_imms` is set)

```mermaid
graph TB
    Input["mnemonic, row"]
    ArchNorm["_normalize_arch_specific()<br/>Architecture-specific rules"]
    CheckIgnore{"ignore_large_imms<br/>and not branch?"}
    SuppressImm["Replace large immediates<br/>with '<imm>' using re_large_imm"]
    Output["Normalized row"]
    
    Input --> ArchNorm
    ArchNorm --> CheckIgnore
    CheckIgnore -->|yes| SuppressImm
    CheckIgnore -->|no| Output
    SuppressImm --> Output
```

**Sources:** [diff.py:1613-1622]()

### Architecture-Specific Normalization Examples

**AArch64: ADRP/LDR Pair Suppression** (`config.ignore_addr_diffs`)

When enabled, `AsmProcessorAArch64._normalize_adrp_differences()` suppresses address differences in ADRP + LDR/ADD pairs used for GOT access:

```
adrp x0, 0x12345000          →  adrp x0, <ignore>
ldr x0, [x0, #0x678]         →  ldr x0, [x0, <imm>]
```

**Sources:** [diff.py:1979-2021]()

**ARM32: BL and Data Pool Normalization** (`config.ignore_addr_diffs`)

- `_normalize_bl()`: Replaces branch target addresses with `<ignore>`
- `_normalize_data_pool()`: Strips data pool address from load instructions

**Sources:** [diff.py:1918-1933]()

**SH2: PC-Relative Load Normalization**

Strips the literal pool address from normalized pc-relative loads:

```
mov.l   @(0x10,pc),r4 ! 150  →  mov.l   @(0x10,pc),r4 !
```

**Sources:** [diff.py:2540-2546]()

**x86: Call Target Substitution**

For `call` instructions without relocations, replaces arguments with comment contents when the comment doesn't match `.text+0x...` pattern.

**Sources:** [diff.py:2025-2041]()

## Stage 6: Post-Processing

### post_process Method

After all `Line` objects are created, the `post_process()` method performs whole-function analysis to add information that requires context:

```mermaid
graph TB
    Lines["List[Line]<br/>All parsed lines"]
    JumpTables["_post_process_jump_tables()<br/>Add branch_target to jump table entries"]
    DataPools["_post_process_data_pools()<br/>Add data values to load instructions"]
    Output["Enhanced List[Line]"]
    
    Lines --> JumpTables
    JumpTables --> DataPools
    DataPools --> Output
    
    Note1["ARM32, SH2 implement both"]
    Note2["Base AsmProcessor is no-op"]
    
    JumpTables -.applies to.- Note1
    DataPools -.applies to.- Note1
```

### ARM32 Post-Processing

**Jump Tables:** Sets `line.branch_target` on jump table entries based on precomputed values from `preprocess_objdump()`.

**Data Pools:** For `ldr` instructions with `data_pool_addr`, looks up the value at that address and appends it to `line.original`:

```
ldr r4, [pc, #56]    →  ldr r4, [pc, #56]=0x1234 (4c)
```

**Sources:** [diff.py:1935-1971]()

### SH2 Post-Processing

Similar to ARM32, but adapted for SH2 assembly syntax:
- Jump tables use `! tgt 0x...` comment format
- Data pools handle `mov.l`, `mov.w`, and `mova` instructions

**Sources:** [diff.py:2548-2577]()

## Line Data Structure

The `Line` dataclass represents a single parsed assembly instruction:

```mermaid
classDiagram
    class Line {
        +str original
        +str normalized_original
        +Optional~int~ line_num
        +Optional~str~ mnemonic
        +Optional~str~ symbol
        +Optional~int~ branch_target
        +Optional~int~ data_pool_addr
        +List~str~ source_lines
        +Optional~str~ comment
        +Optional~int~ source_line_num
    }
    
    note for Line "Created by process() function\nfor each assembly instruction"
```

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `original` | `str` | Display text with data pool values, branch targets |
| `normalized_original` | `str` | Text before post-processing adds annotations |
| `line_num` | `Optional[int]` | Instruction address (e.g., `0x1234`) |
| `mnemonic` | `Optional[str]` | Instruction opcode (e.g., `"mov"`, `"add"`) |
| `symbol` | `Optional[str]` | Symbol name extracted from relocations |
| `branch_target` | `Optional[int]` | Target address for branches and jump tables |
| `data_pool_addr` | `Optional[int]` | Address of literal pool data for load instructions |
| `source_lines` | `List[str]` | Source code lines (from `--source`) |
| `comment` | `Optional[str]` | Instruction comment (architecture-dependent) |
| `source_line_num` | `Optional[int]` | Source file line number (from `--line-numbers`) |

**Sources:** [diff.py:2754-2786]() (referenced, full structure in codebase)

## Helper Functions

### parse_relocated_line

Extracts the immediate value from an instruction line that will be replaced by relocation processing:

```python
before, imm, after = parse_relocated_line(prev)
# Example: "lui at,0x1234" → ("lui at,", "0x1234", "")
```

**Sources:** Referenced throughout process_reloc methods

### reloc_addend_from_imm

Calculates the addend to append to a symbol based on the immediate value:

```python
addend = reloc_addend_from_imm(imm, before, arch)
# Example: imm="0x10" → "+0x10" or ""
```

**Sources:** Referenced throughout process_reloc methods

### split_off_address

Splits an instruction line at the address field, used for normalization:

```python
row_without_addr, addr = split_off_address(row)
# Example: "bl 0x1234 <func>" → ("bl ", "0x1234 <func>")
```

**Sources:** [diff.py:1928](), [diff.py:1989]()

### normalize_imms

Replaces immediate values matching architecture patterns with `<imm>`:

```python
row = normalize_imms(row, arch_settings)
```

**Sources:** [diff.py:2013](), [diff.py:2019]()

## Summary of Pipeline Flow

```mermaid
sequenceDiagram
    participant Main as "Main Execution"
    participant RO as "run_objdump()"
    participant PO as "preprocess_objdump_out()"
    participant AP as "AsmProcessor"
    participant PR as "process() function"
    participant Line as "Line objects"
    
    Main->>RO: Execute objdump
    RO->>RO: subprocess.run()
    RO->>PO: Raw stdout
    PO->>PO: restrict/strip/DATAREF
    PO->>AP: preprocess_objdump()
    AP->>PO: Preprocessed string
    PO->>PR: Preprocessed string
    
    loop For each line
        PR->>PR: Parse address, mnemonic, args
        PR->>AP: pre_process()
        AP->>PR: Modified mnemonic, args
        PR->>AP: process_reloc() if relocation
        AP->>PR: Modified line with symbol
        PR->>AP: normalize()
        AP->>PR: Normalized line
        PR->>Line: Create Line object
    end
    
    PR->>AP: post_process(lines)
    AP->>AP: Add jump targets, data values
    AP->>Main: List[Line]
```

**Sources:** [diff.py:1151-1207](), [diff.py:1596-1629](), [diff.py:2858-3141]()

---

# Page: Diffing Engine

# Diffing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)

</details>



This page documents the core diffing algorithms and scoring logic in `diff.py`. The diffing engine is responsible for comparing two lists of parsed assembly `Line` objects, identifying differences, computing a quality score, and preparing formatted output with color-coded changes.

For information about how assembly is parsed into `Line` objects, see [Assembly Processing Pipeline](#3.4). For details on how diff output is formatted and displayed, see [Output and Formatting System](#3.6).

## Overview

The diffing engine operates on lists of `Line` objects produced by the assembly processing pipeline. It uses two possible algorithms (Levenshtein or difflib) to align instruction sequences, then performs detailed comparison of matched lines to detect register allocation differences, stack offset changes, and immediate value mismatches. A scoring system quantifies the quality of the match.

**Key Components:**
- `diff_sequences()` - selects and invokes the appropriate diffing algorithm
- `diff_lines()` - aligns two lists of `Line` objects into pairs
- `diff_sameline()` - compares two lines with the same mnemonic
- `score_diff_lines()` - calculates a numeric quality score
- `do_diff()` - orchestrates the entire diffing process

Sources: [diff.py:3524-4041]()

## Algorithm Selection and Sequence Diffing

### Supported Algorithms

The system supports two sequence diffing algorithms, selectable via the `--algorithm` command-line flag:

| Algorithm | Library | Behavior | Default |
|-----------|---------|----------|---------|
| `levenshtein` | `Levenshtein` | Minimum edit distance (optimal) | Yes |
| `difflib` | Python stdlib | Longest common subsequence | No |

The `levenshtein` algorithm produces minimal diffs by finding the smallest number of insertions, deletions, and replacements needed to transform one sequence into another. The `difflib` algorithm prioritizes finding long runs of matching opcodes, which can sometimes produce more readable diffs.

Sources: [diff.py:340-345](), [diff.py:492]()

### Algorithm Implementation

```mermaid
graph TB
    diff_sequences["diff_sequences(seq1, seq2, algorithm)"]
    check_algo{"algorithm ==<br/>'levenshtein'?"}
    difflib_path["diff_sequences_difflib()"]
    lev_path["Levenshtein path"]
    remap["Remap sequences<br/>to string format"]
    check_size{"Total unique<br/>elements < 0x110000?"}
    fallback["Fallback to difflib"]
    lev_lib["Levenshtein.opcodes()"]
    stdlib["difflib.SequenceMatcher"]
    opcodes["Return opcodes:<br/>(tag, i1, i2, j1, j2)"]
    
    diff_sequences --> check_algo
    check_algo -->|No| difflib_path
    check_algo -->|Yes| lev_path
    
    lev_path --> remap
    remap --> check_size
    check_size -->|No| fallback
    check_size -->|Yes| lev_lib
    
    fallback --> stdlib
    difflib_path --> stdlib
    lev_lib --> opcodes
    stdlib --> opcodes
```

**Diagram: Algorithm Selection Flow**

The `diff_sequences()` function wraps the two algorithms with a common interface. For Levenshtein, it performs a string conversion because the library expects strings, not lists. Each unique list element is mapped to a character using `chr()`. If there are too many unique elements (>= 1,114,112, the Unicode code point limit), it falls back to difflib.

Sources: [diff.py:3531-3563]()

### Remapping Logic

The Levenshtein library works on strings, but we need to diff lists of mnemonics. The remapping creates a bidirectional mapping:

```python
remapping: Dict[str, str] = {}  # Maps list elements to characters

def remap(seq: List[str]) -> str:
    seq = seq[:]
    for i in range(len(seq)):
        val = remapping.get(seq[i])
        if val is None:
            val = chr(len(remapping))  # Assign next available character
            remapping[seq[i]] = val
        seq[i] = val
    return "".join(seq)
```

This allows the Levenshtein algorithm to operate on pseudo-strings where each character represents a unique mnemonic.

Sources: [diff.py:3538-3558]()

## Line-by-Line Diffing

### diff_lines Function

The `diff_lines()` function is the primary entry point for comparing two lists of `Line` objects. It uses mnemonic strings as the basis for alignment.

```mermaid
graph LR
    lines1["lines1: List[Line]"]
    lines2["lines2: List[Line]"]
    extract1["Extract mnemonics:<br/>[line.mnemonic for line in lines1]"]
    extract2["Extract mnemonics:<br/>[line.mnemonic for line in lines2]"]
    diff_seq["diff_sequences()<br/>Returns opcodes"]
    process["Process opcodes:<br/>pair lines by tag"]
    output["List[Tuple[Optional[Line],<br/>Optional[Line]]]"]
    
    lines1 --> extract1
    lines2 --> extract2
    extract1 --> diff_seq
    extract2 --> diff_seq
    diff_seq --> process
    process --> output
```

**Diagram: diff_lines Processing Flow**

The function returns a list of line pairs. Each pair is a tuple `(line1, line2)` where:
- Both are `Line` objects for matched or replaced lines
- `line1` is `None` for insertions
- `line2` is `None` for deletions

Sources: [diff.py:3566-3589]()

### Opcode Processing

The diff algorithms return opcodes in the format `(tag, i1, i2, j1, j2)` where:
- `tag`: one of "equal", "replace", "insert", "delete"
- `i1:i2`: slice range in the first sequence
- `j1:j2`: slice range in the second sequence

The `diff_lines()` function uses `itertools.zip_longest()` to pair up lines from the two slices. When sequences have different lengths, `None` is filled in for the shorter sequence:

```python
for line1, line2 in itertools.zip_longest(lines1[i1:i2], lines2[j1:j2]):
    if tag == "replace":
        if line1 is None:
            tag = "insert"
        elif line2 is None:
            tag = "delete"
    ret.append((line1, line2))
```

Sources: [diff.py:3571-3588]()

## Same-Line Comparison

### diff_sameline Function

When two lines have the same mnemonic, `diff_sameline()` performs detailed field-by-field comparison to detect subtle differences like register allocation or stack offsets.

```mermaid
graph TB
    input["old_line, new_line:<br/>Both Line objects"]
    check_equal{"scorable_line<br/>equal?"}
    return_zero["Return (0, 0, False)"]
    
    check_stack["Check stack offset<br/>differences"]
    split_fields["Split instruction<br/>into fields"]
    compare_fields["Compare each field<br/>pair-wise"]
    
    check_symbol{"Field matches<br/>symbol pattern?"}
    check_mismatch["check_for_symbol_mismatch()"]
    flag_mismatch["has_symbol_mismatch = True"]
    inc_regalloc["num_regalloc_penalties++"]
    
    count_extra["Count extra fields<br/>in either line"]
    return_vals["Return (stack_penalties,<br/>regalloc_penalties,<br/>has_symbol_mismatch)"]
    
    input --> check_equal
    check_equal -->|Yes| return_zero
    check_equal -->|No| check_stack
    check_stack --> split_fields
    split_fields --> compare_fields
    compare_fields --> check_symbol
    check_symbol -->|Yes| check_mismatch
    check_symbol -->|No| inc_regalloc
    check_mismatch --> flag_mismatch
    flag_mismatch --> count_extra
    inc_regalloc --> count_extra
    count_extra --> return_vals
```

**Diagram: diff_sameline Logic Flow**

Sources: [diff.py:3592-3652]()

### Field Splitting Strategy

The function splits instruction operands on commas, then further splits parenthesized suffixes:

```python
oldfields = old_parts[1].split(",") if len(old_parts) > 1 else []
# Split parenthesized parts: "0x38(r7)" -> ["0x38", "r7)"]
re_paren = re.compile(r"(?<!%hi)(?<!%lo)(?<!%got)(?<!%call16)(?<!%gp_rel)\(")
oldfields = oldfields[:-1] + (
    re_paren.split(oldfields[-1]) if len(oldfields) > 0 else []
)
```

The negative lookbehinds prevent splitting MIPS-specific macros like `%lo(.data)`.

Sources: [diff.py:3626-3633]()

### Symbol Mismatch Detection

When a field contains a symbol, the function checks if it matches the expected symbol using `field_matches_any_symbol()` [diff.py:3484-3510](). This function implements architecture-specific heuristics:

**MIPS:** Symbols containing `.` or matching `%hi(@\d+)` / `%lo(@\d+)` patterns  
**PowerPC:** Symbols containing `...` or matching `@\d+` patterns  
**ARM32:** Symbols containing `.`

The `check_for_symbol_mismatch()` function maintains a `symbol_map` dictionary that tracks which symbols in the base version correspond to which symbols in the current version. If a symbol maps inconsistently, a mismatch is flagged.

Sources: [diff.py:3466-3481](), [diff.py:3635-3646]()

## Scoring System

### Penalty Configuration

The `Config` dataclass defines five penalty weights:

| Penalty Type | Field | Default Value | Description |
|--------------|-------|---------------|-------------|
| Stack differences | `penalty_stackdiff` | 1 | Stack offset mismatch |
| Register allocation | `penalty_regalloc` | 5 | Different register used |
| Reordering | `penalty_reordering` | 60 | Instruction order changed |
| Insertion | `penalty_insertion` | 100 | New instruction added |
| Deletion | `penalty_deletion` | 100 | Instruction removed |

These weights reflect the relative "badness" of each type of difference. A single insertion/deletion is much worse than a register allocation difference.

Sources: [diff.py:497-502]()

### score_diff_lines Function

The `score_diff_lines()` function computes the total score by accumulating penalties across all line pairs:

```mermaid
graph TB
    init["Initialize counters:<br/>stack, regalloc, reordering,<br/>insertion, deletion"]
    
    find_trunc["Find truncation point:<br/>Last long streak of matches"]
    
    iterate["Iterate through line pairs"]
    check_type{"Line pair type?"}
    
    both_match["Both present,<br/>mnemonics match"]
    call_sameline["Call diff_sameline()"]
    add_penalties["Add stack/regalloc<br/>penalties"]
    
    else_branch["Insertion, deletion,<br/>or mismatch"]
    defer["Add to insertions/<br/>deletions lists"]
    
    count_common["Count common items<br/>in insertions/deletions"]
    compute["Compute final score:<br/>weighted sum"]
    
    init --> find_trunc
    find_trunc --> iterate
    iterate --> check_type
    check_type --> both_match
    check_type --> else_branch
    both_match --> call_sameline
    call_sameline --> add_penalties
    add_penalties --> iterate
    else_branch --> defer
    defer --> iterate
    iterate -->|Done| count_common
    count_common --> compute
```

**Diagram: Scoring Algorithm**

Sources: [diff.py:3655-3724]()

### Reordering Detection

The scorer defers classification of insertions and deletions until all lines are processed. Then it uses `Counter` objects to find common elements:

```python
insertions_co = Counter(insertions)
deletions_co = Counter(deletions)
for item in insertions_co + deletions_co:
    ins = insertions_co[item]
    dels = deletions_co[item]
    common = min(ins, dels)
    num_insertion_penalties += ins - common
    num_deletion_penalties += dels - common
    num_reordering_penalties += common
```

If the same instruction appears in both the insertions and deletions lists, it's likely a reordering rather than a true insertion/deletion pair. This reduces the penalty significantly (60 vs 200).

Sources: [diff.py:3708-3716]()

### Truncation Handling

When objdump output is truncated (indicated by "..." lines), the scorer attempts to find the last long streak of matching instructions and only scores up to that point. This prevents misalignment at the end from dominating the score:

```python
for index, (line1, line2) in enumerate(lines):
    if (line1 and line1.original == "...") or (line2 and line2.original == "..."):
        lines_were_truncated = True
    if line1 and line2 and line1.mnemonic == line2.mnemonic:
        if index - last_mismatch >= 50:
            max_index = index
    else:
        last_mismatch = index
```

Sources: [diff.py:3679-3693]()

## Main Orchestration: do_diff

### Function Overview

The `do_diff()` function is the top-level orchestrator that combines all diffing components and produces formatted output. It takes two lists of `Line` objects and a `Config` object, returning a `Diff` dataclass.

```mermaid
graph TB
    input["lines1, lines2: List[Line]<br/>config: Config"]
    
    setup["Setup symbol formatters<br/>for coloring"]
    
    branches["Collect branch targets<br/>if show_branches enabled"]
    
    trim["trim_nops():<br/>Remove trailing NOPs"]
    
    diff_call["diff_lines():<br/>Align sequences"]
    
    map_line_nums["Build line number mapping<br/>for branch target adjustment"]
    
    iterate["Iterate through<br/>line pairs"]
    
    format_line["Format each line:<br/>- Apply colors<br/>- Handle symbols<br/>- Format immediates<br/>- Show branches"]
    
    source_code["Insert source code<br/>if show_source enabled"]
    
    skip["Apply skip_lines"]
    
    score["Call score_diff_lines()"]
    
    output["Return Diff(lines, score, max_score)"]
    
    input --> setup
    setup --> branches
    branches --> trim
    trim --> diff_call
    diff_call --> map_line_nums
    map_line_nums --> iterate
    iterate --> format_line
    format_line --> source_code
    source_code --> iterate
    iterate -->|Done| skip
    skip --> score
    score --> output
```

**Diagram: do_diff Orchestration Flow**

Sources: [diff.py:3756-4041]()

### Symbol Formatting

The function creates six symbol formatters (using `symbol_formatter()`) for different contexts:

| Formatter | Group | Usage |
|-----------|-------|-------|
| `sc1` | `"base-reg"` | Registers in base version |
| `sc2` | `"my-reg"` | Registers in current version |
| `sc3` | `"base-stack"` | Stack offsets in base version |
| `sc4` | `"my-stack"` | Stack offsets in current version |
| `sc5` | `"base-branch"` | Branch targets in base version |
| `sc6` | `"my-branch"` | Branch targets in current version |

Each formatter assigns a unique rotation color index to each symbol it encounters, enabling consistent coloring across the diff.

Sources: [diff.py:3764-3769](), [diff.py:1026-1039]()

### Branch Target Collection

If `config.show_branches` is enabled, the function collects all branch targets into sets `bts1` and `bts2`:

```python
for lines, btset, sc in [(lines1, bts1, sc5), (lines2, bts2, sc6)]:
    for line in lines:
        bt = line.branch_target
        if bt is not None:
            btset.add((line.line_group, bt))
            sc(str(bt))
```

Branch targets are stored as `(line_group, address)` tuples to handle disassembly wrapping.

Sources: [diff.py:3773-3782]()

### Line Number Mapping

To properly visualize branches, the function builds a mapping from line numbers in the current version to equivalent line numbers in the base version:

```python
line_num_2to1 = {}
for line1, line2 in diffed_lines:
    if line1 is not None and line1.line_num is not None:
        line_num_base = line1.line_num
        line_num_offset = 0
    else:
        line_num_offset += 1
    if line2 is not None and line2.line_num is not None:
        line_num_2to1[line2.line_num] = (line_num_base, line_num_offset)
```

This mapping allows branch targets in the current version to be adjusted to match base version addresses, making branches comparable.

Sources: [diff.py:3788-3799]()

### Line Formatting Logic

The main loop processes each line pair, determining colors and formatting. The logic is complex with many special cases:

**Fast Path:** If `line1.normalized_original == line2.normalized_original` and there's no branch, skip detailed comparison.

**Detailed Comparison:** Split off addresses, format immediates, check symbol mismatches, and determine the appropriate color:
- `BasicFormat.NONE` - No differences
- `BasicFormat.IMMEDIATE` - Immediate value differences only
- `BasicFormat.STACK` - Stack offset differences only  
- `BasicFormat.REGISTER` - Register allocation differences
- `BasicFormat.REGISTER_CATEGORY` - Register category differences (if configured)

**Branch Target Adjustment:** When `line2.branch_target` is not None, the target is mapped through `line_num_2to1` and the normalized/scorable strings are updated to use the mapped address. This ensures branches are scored correctly even when line numbers differ.

Sources: [diff.py:3801-3935]()

### Output Structure

Each line pair is converted to an `OutputLine` dataclass:

```python
@dataclass(frozen=True)
class OutputLine:
    base: Optional[Text]           # Formatted base line (or None for insertions)
    fmt2: Text                     # Formatted current line with prefix
    key2: Optional[str]            # Key for compression/alignment
    boring: bool                   # True if no interesting differences
    is_data_ref: bool              # True for .rodata reference lines
    line1: Optional[Line]          # Original Line object (base)
    line2: Optional[Line]          # Original Line object (current)
```

The `fmt2` field includes a line prefix character:
- `" "` - Lines match
- `"i"` - Immediate difference
- `"s"` - Stack difference
- `"r"` - Register difference
- `"R"` - Register category difference
- `"|"` - Complete mismatch (different mnemonics)
- `"<"` - Deletion
- `">"` - Insertion

Sources: [diff.py:3727-3735](), [diff.py:4025-4035]()

### Final Score Calculation

After all lines are processed and formatted, the function calls `score_diff_lines()` to compute the numeric score and max score:

```python
score = score_diff_lines(diffed_lines, config, symbol_map)
max_score = len(lines1) * config.penalty_deletion
return Diff(lines=output, score=score, max_score=max_score)
```

The `max_score` represents the worst possible score if every instruction in the base version were deleted.

Sources: [diff.py:4039-4041]()

---

# Page: Output and Formatting System

# Output and Formatting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff-stylesheet.css](diff-stylesheet.css)
- [diff.py](diff.py)

</details>



## Purpose and Scope

The Output and Formatting System transforms structured diff data into human-readable output in various formats (plain text, ANSI-colored terminal output, HTML, and JSON). This page covers the `Text` class for representing formatted text, the `Format` type system, the `Formatter` hierarchy and its implementations, the `TableData` structure for organizing diff results, and the `Display` class for managing pager output.

For information about how diff data is generated before formatting, see [Diffing Engine](#3.5). For details on command-line output format selection, see [Command-Line Interface](#4).

Sources: [diff.py:643-1000]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Input: Diff Results"
        TableData["TableData<br/>(headers, lines, scores)"]
        TableLine["TableLine[]<br/>(cells with Text + Line)"]
    end
    
    subgraph "Text Representation Layer"
        Text["Text class<br/>(segments: List[Tuple[str, Format]])"]
        BasicFormat["BasicFormat enum<br/>(NONE, IMMEDIATE, REGISTER, etc.)"]
        RotationFormat["RotationFormat dataclass<br/>(group, index, key)"]
    end
    
    subgraph "Formatter Hierarchy"
        Formatter["Formatter (ABC)<br/>apply_format(), table()"]
        PlainFormatter["PlainFormatter<br/>(strips formatting)"]
        AnsiFormatter["AnsiFormatter<br/>(terminal colors)"]
        HtmlFormatter["HtmlFormatter<br/>(HTML spans)"]
        JsonFormatter["JsonFormatter<br/>(JSON output)"]
        PythonFormatter["PythonFormatter<br/>(raw dict)"]
    end
    
    subgraph "Output Destinations"
        Stdout["stdout<br/>(plain/JSON)"]
        Display["Display class<br/>(pager: less)"]
        HTMLFile["HTML file"]
    end
    
    TableData --> TableLine
    TableLine --> Text
    Text --> BasicFormat
    Text --> RotationFormat
    
    Formatter --> PlainFormatter
    Formatter --> AnsiFormatter
    Formatter --> HtmlFormatter
    PythonFormatter --> JsonFormatter
    
    TableData --> Formatter
    PlainFormatter --> Stdout
    PlainFormatter --> Display
    AnsiFormatter --> Display
    HtmlFormatter --> HTMLFile
    JsonFormatter --> Stdout
    
    style Formatter fill:#f9f9f9
    style TableData fill:#f9f9f9
```

**Architecture Overview: Output and Formatting System**

The system operates in layers: diff results are packaged into `TableData`, which contains `TableLine` objects with `Text` instances. Each `Text` contains segments annotated with `Format` types. A `Formatter` implementation transforms this structure into the target output format.

Sources: [diff.py:643-1000]()

---

## Text Representation System

### Text Class

The `Text` class [diff.py:673-747]() represents text with associated formatting metadata. Unlike simple strings, `Text` objects maintain a list of segments where each segment is a tuple of `(str, Format)`.

| Property | Type | Description |
|----------|------|-------------|
| `segments` | `List[Tuple[str, Format]]` | List of text chunks with their formatting |

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `plain()` | Returns the unformatted string by concatenating all segments |
| `reformat(f: Format)` | Creates a new `Text` with the entire content under format `f` |
| `__add__` | Concatenates `Text` objects, merging adjacent segments with identical formatting |
| `sub(pat, sub_fn)` | Applies regex substitution while preserving formatting structure |
| `finditer(pat)` | Finds regex matches in the plain text |
| `ljust(column_width)` | Pads text to specified width with spaces |

```mermaid
graph LR
    subgraph "Text Object Structure"
        TextObj["Text"]
        Segments["segments: List[]"]
        Seg1["('mov', NONE)"]
        Seg2["('r4', REGISTER)"]
        Seg3["(',', NONE)"]
        Seg4["('0x10', IMMEDIATE)"]
    end
    
    TextObj --> Segments
    Segments --> Seg1
    Segments --> Seg2
    Segments --> Seg3
    Segments --> Seg4
    
    PlainMethod["plain() → 'mov r4, 0x10'"]
    TextObj -.-> PlainMethod
```

**Text Class Internal Structure**

The `Text` class stores formatting information per-segment. The `__add__` operator merges adjacent segments with identical formats for efficiency [diff.py:697-714]().

Sources: [diff.py:673-747]()

### Format Merging Example

When concatenating `Text("mov ", BasicFormat.NONE)` + `Text("r4", BasicFormat.REGISTER)`, the result has two segments. However, if both have the same format, they are merged into a single segment to optimize storage [diff.py:702-711]().

Sources: [diff.py:697-714]()

---

## Format Types

### BasicFormat Enum

The `BasicFormat` enum [diff.py:645-660]() defines standard formatting categories:

| Format | Purpose | Typical Use |
|--------|---------|-------------|
| `NONE` | No formatting | Default text |
| `IMMEDIATE` | Numeric constants | `0x10`, `#42` |
| `STACK` | Stack-relative addresses | `0x10(sp)` |
| `REGISTER` | Register names | `r4`, `%eax` |
| `REGISTER_CATEGORY` | Register groups | Similar registers across versions |
| `DELAY_SLOT` | Delay slot instructions | MIPS/SH delay slots |
| `DIFF_CHANGE` | Modified lines | Changed instructions |
| `DIFF_ADD` | Added lines | New instructions |
| `DIFF_REMOVE` | Removed lines | Deleted instructions |
| `SOURCE_FILENAME` | Source file names | `main.c` |
| `SOURCE_FUNCTION` | Function names | `AddCoins` |
| `SOURCE_LINE_NUM` | Line numbers | `42` |
| `SOURCE_OTHER` | Other source info | Comments, paths |

Sources: [diff.py:645-660]()

### RotationFormat

`RotationFormat` [diff.py:662-667]() is used for highlighting different symbols with rotating colors. This is particularly useful for distinguishing multiple function calls or labels in a diff.

| Field | Type | Purpose |
|-------|------|---------|
| `group` | `str` | Categorizes related symbols (e.g., "symbol", "label") |
| `index` | `int` | Color rotation index |
| `key` | `str` | The actual symbol being formatted |

The `symbol_formatter` function [diff.py:1026-1039]() creates `RotationFormat` instances for symbols, assigning indices sequentially to rotate through available colors.

```mermaid
graph TB
    Format["Format = Union[BasicFormat, RotationFormat]"]
    BasicFormat["BasicFormat<br/>(enum)"]
    RotationFormat["RotationFormat<br/>(dataclass)"]
    
    Format --> BasicFormat
    Format --> RotationFormat
    
    BasicFormat --> NONE["NONE"]
    BasicFormat --> IMMEDIATE["IMMEDIATE"]
    BasicFormat --> REGISTER["REGISTER"]
    BasicFormat --> DIFF_CHANGE["DIFF_CHANGE"]
    BasicFormat --> SOURCE_FILENAME["SOURCE_FILENAME"]
    
    RotationFormat --> group["group: str"]
    RotationFormat --> index["index: int"]
    RotationFormat --> key["key: str"]
```

**Format Type Hierarchy**

Sources: [diff.py:645-669]()

---

## Formatter Hierarchy

### Base Formatter Class

The `Formatter` abstract base class [diff.py:765-782]() defines the interface for all formatters:

| Abstract Method | Signature | Purpose |
|----------------|-----------|---------|
| `apply_format` | `(chunk: str, f: Format) -> str` | Applies formatting to a text chunk and escapes it |
| `table` | `(data: TableData) -> str` | Formats a complete diff table |

| Concrete Method | Purpose |
|----------------|---------|
| `apply` | Applies formatting to all segments in a `Text` object |
| `outputline_texts` | Extracts `Text` objects from a `TableLine` |

```mermaid
classDiagram
    class Formatter {
        <<abstract>>
        +apply_format(chunk: str, f: Format) str*
        +table(data: TableData) str*
        +apply(text: Text) str
        +outputline_texts(line: TableLine) Tuple~Text~
    }
    
    class PlainFormatter {
        +column_width: int
        +apply_format(chunk, f) str
        +table(data) str
    }
    
    class AnsiFormatter {
        +column_width: int
        +BASIC_ANSI_CODES: Dict
        +ROTATION_ANSI_COLORS: List
        +apply_format(chunk, f) str
        +table(data) str
    }
    
    class HtmlFormatter {
        +rotation_formats: int
        +apply_format(chunk, f) str
        +table(data) str
    }
    
    class PythonFormatter {
        +arch_str: str
        +apply_format(chunk, f) str
        +table(data) str
        +raw(data) Dict
    }
    
    class JsonFormatter {
        +table(data) str
    }
    
    Formatter <|-- PlainFormatter
    Formatter <|-- AnsiFormatter
    Formatter <|-- HtmlFormatter
    Formatter <|-- PythonFormatter
    PythonFormatter <|-- JsonFormatter
```

**Formatter Class Hierarchy**

Sources: [diff.py:765-1000]()

---

## Formatter Implementations

### PlainFormatter

`PlainFormatter` [diff.py:784-795]() produces unformatted text output, stripping all formatting metadata.

**Configuration:**
- `column_width`: Width of each column for padding

**Implementation:**
- `apply_format()`: Returns the raw chunk without modification
- `table()`: Renders rows by left-justifying each cell to `column_width`

The output is a simple text table with columns separated by padding.

Sources: [diff.py:784-795]()

### AnsiFormatter

`AnsiFormatter` [diff.py:798-874]() produces terminal output with ANSI escape codes for colors and styles.

**Configuration:**
- `column_width`: Width of each column
- `BASIC_ANSI_CODES`: Maps `BasicFormat` to ANSI codes (e.g., `IMMEDIATE → Fore.LIGHTBLUE_EX`)
- `ROTATION_ANSI_COLORS`: List of colors for rotating symbol highlights
- Custom ANSI codes: `STYLE_UNDERLINE`, `STYLE_INVERT` for special effects

**Key Features:**
- Uses `colorama` library constants for cross-platform terminal colors
- Data references (e.g., jump table entries) are inverted with `STYLE_INVERT` [diff.py:868-870]()
- Rotation colors cycle through 9 predefined colors [diff.py:829-839]()

**ANSI Color Mappings:**

| Format | ANSI Code |
|--------|-----------|
| `IMMEDIATE` | `Fore.LIGHTBLUE_EX` |
| `STACK` | `Fore.YELLOW` |
| `REGISTER` | `Fore.YELLOW` |
| `DIFF_CHANGE` | `Fore.LIGHTBLUE_EX` |
| `DIFF_ADD` | `Fore.GREEN` |
| `DIFF_REMOVE` | `Fore.RED` |

Sources: [diff.py:798-874]()

### HtmlFormatter

`HtmlFormatter` [diff.py:877-917]() generates HTML output with CSS classes for styling.

**Configuration:**
- `rotation_formats`: Number of rotation color classes (default: 9)

**Implementation:**
- `apply_format()`: Wraps text in `<span class="...">` with appropriate CSS classes
- Escapes HTML entities using `html.escape()`
- For `RotationFormat`, adds `data-rotation` attribute with `group;key` for potential JavaScript interactivity
- `table()`: Generates `<table class='diff'>` with `<thead>` and `<tbody>` structure

**CSS Class Mapping:**

| Format | CSS Class | Example |
|--------|-----------|---------|
| `BasicFormat.IMMEDIATE` | `immediate` | `<span class='immediate'>0x10</span>` |
| `BasicFormat.DIFF_ADD` | `diff-add` | `<span class='diff-add'>+</span>` |
| `RotationFormat(index=3)` | `rotation-3` | `<span class='rotation-3' data-rotation="symbol;malloc">malloc</span>` |

The generated HTML is styled by [diff-stylesheet.css:1-68](), which defines colors for each class.

Sources: [diff.py:877-917](), [diff-stylesheet.css:1-68]()

### PythonFormatter and JsonFormatter

`PythonFormatter` [diff.py:920-992]() converts `TableData` to a Python dictionary structure suitable for programmatic consumption.

**Key Method:**
- `raw(data: TableData) -> Dict[str, Any]`: Serializes diff data to a dictionary

**Output Structure:**
```
{
  "arch_str": str,
  "header": {"base": [...], "current": [...], "previous": [...]},
  "current_score": int,
  "max_score": int,
  "previous_score": Optional[int],
  "rows": [
    {
      "key": str,
      "is_data_ref": bool,
      "base": {"text": [...], "mnemonic": str, "symbol": str, ...},
      "current": {...},
      "previous": {...}
    }
  ]
}
```

Each text segment is serialized as:
- `{"text": str}` for `BasicFormat.NONE`
- `{"text": str, "format": str}` for `BasicFormat`
- `{"text": str, "format": "rotation", "group": str, "index": int, "key": str}` for `RotationFormat`

`JsonFormatter` [diff.py:995-999]() extends `PythonFormatter` and simply calls `json.dumps()` on the dictionary.

Sources: [diff.py:920-999]()

---

## Table Structure

### TableData

`TableData` [diff.py:756-763]() is the top-level structure passed to formatters:

| Field | Type | Purpose |
|-------|------|---------|
| `headers` | `Tuple[Text, ...]` | Column headers (e.g., "Base", "Current", "Previous") |
| `current_score` | `int` | Current diff score |
| `max_score` | `int` | Maximum possible score (perfect match) |
| `previous_score` | `Optional[int]` | Score from previous run (watch mode) |
| `lines` | `List[TableLine]` | Individual diff lines |

### TableLine

`TableLine` [diff.py:750-753]() represents a single row in the diff:

| Field | Type | Purpose |
|-------|------|---------|
| `key` | `Optional[str]` | Unique identifier for the line |
| `is_data_ref` | `bool` | Whether this is a data reference (e.g., jump table entry) |
| `cells` | `Tuple[Tuple[Text, Optional[Line]], ...]` | Cells for each column (formatted text + original `Line` object) |

The `cells` tuple contains one entry per column (base, current, previous in three-way diffs). Each cell is a pair of the formatted `Text` and the original `Line` object from the assembly processing stage.

```mermaid
graph TB
    TableData["TableData"]
    Headers["headers: Tuple[Text, ...]"]
    Scores["current_score, max_score,<br/>previous_score"]
    Lines["lines: List[TableLine]"]
    
    TableData --> Headers
    TableData --> Scores
    TableData --> Lines
    
    Lines --> TableLine1["TableLine"]
    Lines --> TableLine2["TableLine"]
    Lines --> TableLineN["..."]
    
    TableLine1 --> Key["key: Optional[str]"]
    TableLine1 --> IsDataRef["is_data_ref: bool"]
    TableLine1 --> Cells["cells: Tuple[...]"]
    
    Cells --> Cell1["(Text, Optional[Line])"]
    Cells --> Cell2["(Text, Optional[Line])"]
    Cells --> Cell3["(Text, Optional[Line])"]
    
    Cell1 --> Text1["Text<br/>(formatted display)"]
    Cell1 --> Line1["Line<br/>(original data)"]
```

**TableData and TableLine Structure**

Sources: [diff.py:750-763]()

---

## Text Formatting Utilities

### format_fields

The `format_fields` function [diff.py:1002-1023]() applies formatting to fields that differ between two `Text` objects:

```
def format_fields(
    pat: Pattern[str],
    out1: Text,
    out2: Text,
    color1: FormatFunction,
    color2: Optional[FormatFunction] = None,
) -> Tuple[Text, Text]
```

**Algorithm:**
1. Find all regex matches in both texts
2. Compare corresponding matches to identify differences
3. Apply `color1` to differing fields in `out1`
4. Apply `color2` (or `color1` if not specified) to differing fields in `out2`
5. Return modified `Text` objects

This is used to highlight register differences, immediate value changes, etc.

Sources: [diff.py:1002-1023]()

### symbol_formatter

The `symbol_formatter` function [diff.py:1026-1039]() creates a closure that assigns consistent `RotationFormat` to symbols:

```python
def symbol_formatter(group: str, base_index: int) -> FormatFunction:
    symbol_formats: Dict[str, Format] = {}
    
    def symbol_format(s: str) -> Format:
        f = symbol_formats.get(s)
        if f is None:
            index = len(symbol_formats) + base_index
            f = RotationFormat(key=s, index=index, group=group)
            symbol_formats[s] = f
        return f
    
    return symbol_format
```

Each unique symbol gets a unique index, causing it to be highlighted with a distinct color. The `base_index` offsets the color rotation for different symbol groups.

Sources: [diff.py:1026-1039]()

---

## Display System

The `Display` class (referenced in the architecture overview but implementation details are in sections beyond the visible code) manages output to the pager in interactive mode.

**Key Responsibilities:**
- Spawns and manages `less` pager process [diff.py:638]()
- Handles watch mode updates, rewriting pager content
- Manages the buffer command `tail -c` for handling large outputs [diff.py:631]()
- Supports debounced file system events [diff.py:640]()

**Less Configuration:**
The pager is invoked with specific flags [diff.py:638]():
- `-S`: Truncate long lines instead of wrapping
- `-R`: Interpret ANSI color codes
- `-i`: Case-insensitive search
- `-c`: Screen refresh behavior
- `-+F`: Disable initial follow mode
- `-+X`: Disable alternate screen
- `-#6`: Horizontal scroll step of 6 characters

Sources: [diff.py:631-640]()

---

## CSS Styling Reference

The HTML output is styled using [diff-stylesheet.css:1-68](). Key style definitions:

| CSS Class | Color | Purpose |
|-----------|-------|---------|
| `.immediate` | lightblue | Immediate values |
| `.stack` | yellow | Stack references |
| `.register` | yellow | Register names |
| `.diff-change` | lightblue | Changed instructions |
| `.diff-add` | green | Added instructions |
| `.diff-remove` | red | Removed instructions |
| `.source-filename` | bold | Source file names |
| `.source-function` | bold, underlined | Function names |
| `.rotation-0` through `.rotation-8` | Various | Rotating symbol colors |
| `tr.data-ref` | gray background | Data reference rows |

The table itself has `border: none`, `font-family: Monospace`, and `white-space: pre` to maintain alignment.

Sources: [diff-stylesheet.css:1-68]()

---

## Output Format Selection

The formatter is selected at configuration time in `create_config()` based on the `--format` argument:

| Format Argument | Formatter Class | Use Case |
|----------------|-----------------|----------|
| `plain` | `PlainFormatter` | Plain text, no colors |
| `color` (default) | `AnsiFormatter` | Terminal output with colors |
| `html` | `HtmlFormatter` | HTML file generation |
| `json` | `JsonFormatter` | Programmatic consumption, tooling integration |

The selected formatter is stored in the `Config.formatter` field [diff.py:480]() and used throughout the diffing process.

Sources: [diff.py:532-545]()

---

## Summary

The Output and Formatting System provides a flexible architecture for transforming diff results into multiple output formats:

1. **Text Representation**: The `Text` class with segmented formatting enables format-aware text manipulation
2. **Format Types**: `BasicFormat` and `RotationFormat` provide semantic categorization of text elements
3. **Formatter Hierarchy**: Abstract `Formatter` base class with concrete implementations for each output format
4. **Table Structure**: `TableData` and `TableLine` organize diff results for formatting
5. **Utilities**: Helper functions like `format_fields` and `symbol_formatter` assist in creating formatted output
6. **Display Management**: The `Display` class handles pager interaction for terminal output

This design allows the same diff data to be rendered as colored terminal output, HTML for web viewing, or JSON for programmatic analysis without duplicating diff logic.

Sources: [diff.py:643-1000](), [diff-stylesheet.css:1-68]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff.py](diff.py)

</details>



This page provides a comprehensive reference for all command-line arguments, flags, and options available in `diff.py`. For information about configuring project-specific settings through `diff_settings.py`, see [Project Settings (diff_settings.py)](#5.1). For details on the execution pipeline and how these arguments affect the internal system, see [Core Architecture](#3).

## Overview

The `diff.py` script is invoked from the command line with the following basic syntax:

```bash
./diff.py [OPTIONS] <start> [end]
```

The script parses command-line arguments using Python's `argparse` module and merges them with project settings from `diff_settings.py` to create a `Config` object that controls the entire diffing process. Arguments provided on the command line take precedence over default settings.

Sources: [diff.py:67-402]()

## Argument Parsing Flow

```mermaid
graph TB
    CLI["Command Line Invocation<br/>'./diff.py [OPTIONS] start [end]'"]
    ArgParse["argparse.ArgumentParser<br/>(diff.py:67-402)"]
    DiffSettings["diff_settings.py<br/>apply() function"]
    ParsedArgs["argparse.Namespace<br/>args object"]
    ProjectSettings["ProjectSettings<br/>dataclass"]
    CreateConfig["create_config()<br/>(diff.py:532-592)"]
    ConfigObj["Config<br/>dataclass"]
    
    CLI --> ArgParse
    ArgParse --> ParsedArgs
    ParsedArgs --> CreateConfig
    DiffSettings --> ProjectSettings
    ProjectSettings --> CreateConfig
    CreateConfig --> ConfigObj
    
    ConfigObj --> MainPipeline["Main Execution<br/>Pipeline"]
```

**Argument Processing Flow**

This diagram shows how command-line arguments are parsed and merged with project settings to create the final `Config` object that controls execution.

Sources: [diff.py:67-402](), [diff.py:532-592]()

## Positional Arguments

### start

**Type:** String (required)  
**Description:** Function name or address to start diffing from.

The `start` argument can be either:
- A function name (e.g., `main`, `process_data`)
- A hexadecimal address (e.g., `0x8000100`)
- An integer expression (evaluated with `eval_expr`)

When a function name is provided without `-o` or `-e`, the script searches the map file to locate the function's address. With `-o`, the function name is used to restrict `objdump` output to that specific function.

**Tab Completion:** If `argcomplete` is installed, function names can be tab-completed based on symbols in the configured map file.

Sources: [diff.py:71-74](), [diff.py:78-127]()

### end

**Type:** String (optional)  
**Description:** Address to end diff at.

When provided, specifies the ending address for the diff. Must be an integer expression. If omitted, the diff continues for `max_function_size_bytes` (derived from `--max-lines`).

Not supported together with `-o` (diff object files).

Sources: [diff.py:131-135]()

## Build and Objdump Options

| Flag | Long Form | Type | Description |
|------|-----------|------|-------------|
| `-o` | N/A | Boolean | Diff `.o` files rather than whole binary (recommended for symbol names) |
| `-f` | `--file FILE` | String | File path for file being diffed (bypasses map file search) |
| `-e` | `--elf SYMBOL` | String | Diff a function in two ELFs (stripped vs non-stripped), requires objdump 2.33+ |
| `-m` | `--make` | Boolean | Automatically run `make` before diffing |
| `-j` | `--section SECTION` | String | Diff restricted to given output section (default: `.text`) |

### -o, --diff_obj

Enables object file mode. Instead of diffing entire binaries, diffs individual `.o` files. This mode:
- Allows symbol names to be visible
- Uses the `expected/` directory for baseline `.o` files
- Restricts output to a specific function via the `start` argument
- Enables relocation information processing

Recommended for most use cases.

Sources: [diff.py:136-142](), [diff.py:1520-1558]()

### -f, --file FILE

Specifies an explicit file path to diff instead of searching the map file. Useful for:
- Dynamically linked libraries
- Custom file locations
- Bypassing automatic file discovery

Sources: [diff.py:143-151]()

### -e, --elf SYMBOL

Diff mode for comparing a function between two ELF files (typically stripped vs non-stripped). Requires:
- `baseimg` and `myimg` configured in `diff_settings.py`
- GNU binutils objdump 2.33+ (or LLVM objdump)
- Function symbol name as the argument

Sources: [diff.py:152-159](), [diff.py:1472-1518]()

### -m, --make

Automatically runs the configured build command before diffing. The build target is:
- The `.o` file path when using `-o`
- The binary path otherwise

Build command is specified via `build_command` in `diff_settings.py`.

Sources: [diff.py:217-223](), [diff.py:1103-1104]()

### -j, --section SECTION

Restricts diffing to a specific output section. Default is `.text`. Other common values include `.init`, `.rodata`, etc.

Sources: [diff.py:175-182]()

## Source Code Display Options

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-c` | `--source` | Show source code interleaved with assembly |
| `-C` | `--source-old-binutils` | Enable source with binutils < 2.33 compatibility |
| `-L` | `--line-numbers` | Show source line numbers when available |
| N/A | `--no-line-numbers` | Hide source line numbers |
| N/A | `--inlines` | Show inline function calls |

### -c, --source

Enables source code display by passing `--source` to objdump. Only works with `-o` or `-e` modes. Displays source code lines interleaved with assembly instructions.

Sources: [diff.py:160-166](), [diff.py:1133-1148]()

### -C, --source-old-binutils

Enables source code display with compatibility for older binutils versions (< 2.33). Automatically implies `--source`. Required when objdump doesn't support the `--source-comment` flag.

Sources: [diff.py:167-174]()

### -L, --line-numbers / --no-line-numbers

Controls whether source line numbers are displayed in the output. Default behavior depends on `show_line_numbers_default` in `diff_settings.py`.

Sources: [diff.py:183-198](), [diff.py:557-559]()

### --inlines

Shows inline function calls when source information is available. Only works with `-o` or `-e` modes.

Sources: [diff.py:199-204]()

## Display and Visualization Options

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-i` | `--ignore-large-imms` | Treat all large immediates as equivalent |
| `-I` | `--ignore-addr-diffs` | Ignore address differences (AArch64/ARM32 only) |
| `-B` | `--no-show-branches` | Don't visualize branches/branch targets |
| `-R` | `--no-show-rodata-refs` | Don't show .rodata → .text references |
| `-l` | `--skip-lines LINES` | Skip first LINES lines of output |
| `-s` | `--stop-at-ret` | Stop at first (or Nth) return instruction |
| N/A | `--width COLS` | Set column width (default: 50) |

### -i, --ignore-large-imms

Normalizes large immediate values by replacing them with `<imm>`. This helps identify functional equivalence when absolute addresses differ but relative logic is the same.

Sources: [diff.py:241-247](), [diff.py:1615-1619]()

### -I, --ignore-addr-diffs

Architecture-specific normalization that ignores address differences. Currently affects:
- **AArch64:** ADRP+LDR/ADD pairs used for GOT access
- **ARM32:** `bl` instruction target addresses and data pool references

Sources: [diff.py:248-254](), [diff.py:1918-1933](), [diff.py:1979-2021]()

### -B, --no-show-branches

Disables branch visualization. By default, the differ shows branch targets and visualizes control flow.

Sources: [diff.py:255-261]()

### -R, --no-show-rodata-refs

Disables display of references from `.rodata` section to `.text` section, typically from jump tables. These are extracted during ELF parsing.

Sources: [diff.py:262-268](), [diff.py:1353-1469]()

### -l, --skip-lines LINES

Skips the first N lines of diff output. Useful for focusing on later parts of large functions.

Sources: [diff.py:224-232]()

### -s, --stop-at-ret

Stops disassembly at return instructions. Can be specified multiple times (e.g., `-ss`) to stop at the second return, third return, etc. Architecture-specific return instructions:
- **MIPS:** `jr ra`
- **PPC:** `blr`
- **ARM32/AArch64:** (handled implicitly)
- **x86:** `ret`
- **SH2/SH4:** `rts`
- **m68k:** `rts`, `rte`, `rtr`

Sources: [diff.py:233-240](), [diff.py:1677-1682](), [diff.py:1784-1785](), [diff.py:2191-2192](), [diff.py:2579-2580](), [diff.py:2628-2629]()

### --width COLS

Sets the width of the left and right columns in the diff output. Default is 50 characters.

Sources: [diff.py:331-338]()

## Diff Mode Options

```mermaid
graph LR
    Normal["DiffMode.NORMAL<br/>(default)<br/>Two-column diff"]
    Single["DiffMode.SINGLE<br/>(-1)<br/>Current only"]
    SingleBase["DiffMode.SINGLE_BASE<br/>(-0)<br/>Base only"]
    ThreewayPrev["DiffMode.THREEWAY_PREV<br/>(-3)<br/>Base | Current | Previous"]
    ThreewayBase["DiffMode.THREEWAY_BASE<br/>(-b)<br/>Base | Current | Start"]
```

**Diff Mode Options**

The differ supports multiple viewing modes controlled by flags.

| Flag | Mode | Description |
|------|------|-------------|
| (none) | `NORMAL` | Standard two-column diff (base vs current) |
| `-0` | `SINGLE_BASE` | View base assembly only |
| `-1` | `SINGLE` | View current assembly only |
| `-3` | `THREEWAY_PREV` | Three-way diff showing previous state (requires `-w`) |
| `-b` | `THREEWAY_BASE` | Three-way diff showing initial state (requires `-w`) |

Sources: [diff.py:43-48](), [diff.py:297-330]()

## Watch Mode and Automation

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-w` | `--watch` | Auto-update when source/object files change |
| `-y` | `--yes` | Auto-agree to prompts (for `-w` without `-m`) |

### -w, --watch

Enables watch mode, which:
1. Uses the `watchdog` library to monitor filesystem changes
2. Automatically re-runs diffs when relevant files change
3. Updates the display in a persistent `less` pager
4. Debounces file events with a 0.1s delay

Recommended in combination with `-m` for automatic rebuilds. See [Watch Mode](#6.1) for details.

Sources: [diff.py:281-288]()

### -y, --yes

Automatically agrees to any yes/no prompts. Primarily useful when using `-w` without `-m`, which prompts for confirmation about monitoring without automatic builds.

Sources: [diff.py:289-296]()

## Output Format Options

| Flag | Argument | Description |
|------|----------|-------------|
| `--format` | `color` | ANSI colored output (default) |
| `--format` | `plain` | Plain text output |
| `--format` | `html` | HTML output |
| `--format` | `json` | JSON structured output |
| `--no-pager` | N/A | Disable pager, write to stdout |

### --format

Controls the output formatter. Options:
- **`color`** (default): Uses `AnsiFormatter` with colorama for terminal colors
- **`plain`**: Uses `PlainFormatter` with no colors
- **`html`**: Uses `HtmlFormatter` for web display (implies `--no-pager`)
- **`json`**: Uses `JsonFormatter` for programmatic consumption (implies `--no-pager`)

Sources: [diff.py:363-368](), [diff.py:532-546]()

### --no-pager

Disables the pager (typically `less`) and writes output directly to stdout. Automatically enabled for `html` and `json` formats. Incompatible with `--watch`.

Sources: [diff.py:356-362]()

## Compression Options

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-U` | `--compress-matching N` | Compress matching lines, keep N context |
| `-V` | `--compress-sameinstr N` | Compress same-instruction lines, keep N context |

### -U, --compress-matching N

Compresses consecutive matching lines, showing only N lines of context around differences. Useful for focusing on changes in large functions.

Sources: [diff.py:369-377](), [diff.py:547-555]()

### -V, --compress-sameinstr N

Compresses lines with identical instructions but different register allocation, showing only N lines of context around other differences.

Sources: [diff.py:378-386](), [diff.py:547-555]()

## Algorithm and Scoring Options

| Flag | Argument | Description |
|------|----------|-------------|
| `--algorithm` | `levenshtein` | Minimum edit distance (default) |
| `--algorithm` | `difflib` | Python difflib (prefers long equal sequences) |
| `--max-lines` | N | Maximum diff length (default: 1024) |

### --algorithm

Selects the diff algorithm:
- **`levenshtein`**: Uses the `levenshtein` library for minimum edit distance. Produces the smallest diff but may break up long matching sequences.
- **`difflib`**: Uses Python's standard `difflib`. Aims for long sections of equal opcodes, which may be more readable.

Sources: [diff.py:339-346]()

### --max-lines

Sets the maximum length of the diff in lines. Also determines `max_function_size_bytes` as `max_lines * 4`. Default is 1024 lines.

Sources: [diff.py:347-355](), [diff.py:571-572]()

## Advanced Options

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-S` | `--base-shift N` | Shift base image by N bytes |
| N/A | `--base-asm FILE` | Read base assembly from file |
| N/A | `--write-asm FILE` | Write current assembly to file |
| `-d` | `--diff-function-symbols` | Include function symbols in diff |

### -S, --base-shift N

Diffs position N in the current image against position N + shift in the base image. Accepts arithmetic expressions (e.g., `-S "0x1234 - 0x4321"`). Not supported with `-o`.

Sources: [diff.py:269-280](), [diff.py:576-578]()

### --base-asm FILE

Reads base assembly from a file instead of running objdump on the configured base image. Useful for comparing against previously saved output.

Sources: [diff.py:205-210]()

### --write-asm FILE

Writes the current assembly output to a file (after preprocessing). Can be used with `--base-asm` for reproducible comparisons.

Sources: [diff.py:211-216]()

### -d, --diff-function-symbols

Includes and diffs function symbol names in addition to the assembly instructions.

Sources: [diff.py:387-393]()

## Argument to Config Mapping

```mermaid
graph TB
    subgraph "Command-Line Arguments"
        ArgObj["args: argparse.Namespace"]
        ArgDiffObj["args.diff_obj"]
        ArgFile["args.file"]
        ArgMake["args.make"]
        ArgFormat["args.format"]
        ArgDiffMode["args.diff_mode"]
        ArgAlgorithm["args.algorithm"]
        ArgCompressMatch["args.compress_matching"]
        ArgCompressSame["args.compress_sameinstr"]
        ArgShowSource["args.show_source"]
        ArgStopAtRet["args.stop_at_ret"]
    end
    
    subgraph "Config Dataclass Fields"
        ConfigObj["Config<br/>(diff.py:466-503)"]
        ConfigDiffObj["config.diff_obj"]
        ConfigFile["config.file"]
        ConfigMake["config.make"]
        ConfigFormatter["config.formatter"]
        ConfigDiffMode["config.diff_mode"]
        ConfigAlgorithm["config.algorithm"]
        ConfigCompress["config.compress"]
        ConfigShowSource["config.show_source"]
        ConfigStopAtRet["config.stop_at_ret"]
    end
    
    CreateConfig["create_config()<br/>(diff.py:532-592)"]
    
    ArgObj --> CreateConfig
    ArgDiffObj --> CreateConfig
    ArgFile --> CreateConfig
    ArgMake --> CreateConfig
    ArgFormat --> CreateConfig
    ArgDiffMode --> CreateConfig
    ArgAlgorithm --> CreateConfig
    ArgCompressMatch --> CreateConfig
    ArgCompressSame --> CreateConfig
    ArgShowSource --> CreateConfig
    ArgStopAtRet --> CreateConfig
    
    CreateConfig --> ConfigObj
    CreateConfig --> ConfigDiffObj
    CreateConfig --> ConfigFile
    CreateConfig --> ConfigMake
    CreateConfig --> ConfigFormatter
    CreateConfig --> ConfigDiffMode
    CreateConfig --> ConfigAlgorithm
    CreateConfig --> ConfigCompress
    CreateConfig --> ConfigShowSource
    CreateConfig --> ConfigStopAtRet
```

**CLI Arguments to Config Mapping**

This diagram shows how selected command-line arguments are mapped to fields in the `Config` dataclass by the `create_config()` function.

Sources: [diff.py:466-503](), [diff.py:532-592]()

## Common Usage Patterns

### Pattern 1: Basic Object File Diff

```bash
./diff.py -o function_name
```

Most common usage pattern. Diffs the specified function in object file mode, showing symbol names.

### Pattern 2: Auto-rebuild on Changes

```bash
./diff.py -mwo function_name
```

Enables make (`-m`), watch mode (`-w`), and object file mode (`-o`). Automatically rebuilds and updates the diff when source files change.

### Pattern 3: HTML Output for Documentation

```bash
./diff.py -o --format=html function_name > output.html
```

Generates an HTML diff suitable for documentation or sharing. The `--format=html` flag automatically enables `--no-pager`.

### Pattern 4: Binary Address Range Diff

```bash
./diff.py 0x80001000 0x80001100
```

Diffs a specific address range in the binary. Requires `baseimg` and `myimg` configured in `diff_settings.py`.

### Pattern 5: Source Code Context

```bash
./diff.py -co --inlines function_name
```

Shows source code (`-c`) interleaved with assembly, including inline function calls (`--inlines`), in object file mode (`-o`).

### Pattern 6: Focus on Differences

```bash
./diff.py -o -U 2 function_name
```

Compresses matching lines, showing only 2 lines of context around differences. Useful for large functions.

### Pattern 7: JSON for Tooling

```bash
./diff.py -o --format=json function_name | jq .
```

Outputs structured JSON for programmatic analysis or integration with other tools.

Sources: [diff.py:67-402](), [README.md:12-20]()

## Custom Project Arguments

Projects can define custom command-line arguments by implementing an `add_custom_arguments()` function in `diff_settings.py`:

```python
def add_custom_arguments(parser):
    parser.add_argument('--custom-flag', action='store_true',
                       help='Custom project-specific flag')
```

These arguments are added to the parser before argument parsing begins and are accessible in the `args` namespace.

Sources: [diff.py:395-398]()

## Tab Completion Setup

The script supports bash tab completion via `argcomplete`. To enable:

1. Install argcomplete: `pip install argcomplete`
2. Add to `.bashrc`:
   ```bash
   eval "$(register-python-argcomplete ./diff.py)"
   ```
3. Restart shell

Tab completion provides:
- Option completion (e.g., `--for<TAB>` → `--format`)
- Symbol name completion from the map file (for the `start` argument)

The symbol completion implementation reads the map file efficiently using memory mapping and completes symbols that start with the typed prefix.

Sources: [diff.py:76-127](), [README.md:22-40]()

## Argument Validation and Precedence

```mermaid
graph TB
    Parse["argparse.parse_args()"]
    CheckConflicts{"Validate<br/>Conflicts"}
    ApplySettings["Apply diff_settings.py<br/>via apply()"]
    MergeArgs["Merge into<br/>ProjectSettings"]
    CreateCfg["create_config()"]
    FinalConfig["Final Config<br/>Object"]
    
    Parse --> CheckConflicts
    CheckConflicts -->|"Incompatible flags"| Error["fail() with error"]
    CheckConflicts -->|"Valid"| ApplySettings
    ApplySettings --> MergeArgs
    MergeArgs --> CreateCfg
    CreateCfg --> FinalConfig
    
    Note1["Examples:<br/>• --watch incompatible with --no-pager<br/>• --base-shift incompatible with -o, -e<br/>• --compress-matching and --compress-sameinstr mutual exclusive"]
    CheckConflicts -.-> Note1
```

**Argument Validation Flow**

This shows how arguments are validated and merged with project settings.

### Validation Rules

The following argument combinations are invalid and will cause errors:

1. `--watch` with `--no-pager` (watch requires pager for live updates)
2. `--base-shift` with `-o` (object file mode doesn't support shifting)
3. `--base-shift` with `-e` (ELF mode doesn't support shifting)
4. `--compress-matching` with `--compress-sameinstr` (mutually exclusive)
5. `-3` or `-b` without `--watch` (threeway modes require watch mode)

### Precedence

When the same setting is specified in multiple places:
1. Command-line arguments (highest priority)
2. `diff_settings.py` configuration
3. Hard-coded defaults (lowest priority)

Sources: [diff.py:532-592](), [diff.py:547-555](), [diff.py:1481-1482](), [diff.py:1523-1524]()

---

# Page: Configuration Guide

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

# Page: Project Settings (diff_settings.py)

# Project Settings (diff_settings.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)
- [diff_settings.py](diff_settings.py)

</details>



## Purpose and Scope

This page documents the `diff_settings.py` configuration file, which provides project-specific settings for asm-differ. This file allows you to configure paths, architecture settings, build commands, and other project-level defaults without passing command-line arguments on every invocation.

For information about command-line options that can override these settings at runtime, see [Runtime Configuration Options](#5.2). For the overall system architecture and how configuration flows through the system, see [Configuration System](#3.2).

---

## Overview

The `diff_settings.py` file must exist in the directory where you run `diff.py`. It defines an `apply()` function that populates a configuration dictionary with project-specific values. This dictionary is then transformed into a `ProjectSettings` dataclass that controls system behavior.

**Sources:** [diff.py:53-60](), [diff.py:86](), [diff_settings.py:1-13]()

### File Location and Loading

```mermaid
graph LR
    WorkDir["Working Directory"]
    DiffSettings["diff_settings.py"]
    MainExec["diff.py main()"]
    ApplyFunc["apply(config, args)"]
    ConfigDict["config: Dict[str, Any]"]
    ProjectSettings["ProjectSettings dataclass"]
    
    WorkDir --> DiffSettings
    MainExec -->|"sys.path.insert(0, '.')"| DiffSettings
    MainExec -->|"import diff_settings"| DiffSettings
    DiffSettings -->|"provides"| ApplyFunc
    MainExec -->|"calls"| ApplyFunc
    ApplyFunc -->|"populates"| ConfigDict
    ConfigDict -->|"create_project_settings()"| ProjectSettings
    
    style DiffSettings fill:#f9f9f9
    style ApplyFunc fill:#f9f9f9
    style ProjectSettings fill:#f9f9f9
```

**Diagram: diff_settings.py Loading Mechanism**

The `diff.py` script explicitly prioritizes `diff_settings.py` from the current working directory by prepending `"."` to `sys.path` before importing. If the file is missing, execution fails immediately.

**Sources:** [diff.py:53-60]()

---

## The apply() Function

The `apply()` function is the only required interface in `diff_settings.py`. It receives two parameters and modifies the configuration dictionary in place.

### Function Signature

```python
def apply(config: Dict[str, Any], args: argparse.Namespace) -> None:
    # Populate config dictionary
    config["baseimg"] = "path/to/base.bin"
    config["myimg"] = "path/to/my.bin"
    # ... more settings
```

**Parameters:**
- `config`: Dictionary to populate with configuration key-value pairs
- `args`: Parsed command-line arguments (allows conditional configuration based on CLI flags)

**Sources:** [diff_settings.py:1](), [diff.py:86]()

### Minimal Example

```python
def apply(config, args):
    config["baseimg"] = "target.bin"
    config["myimg"] = "source.bin"
    config["mapfile"] = "build.map"
    config["source_directories"] = ["."]
```

This minimal configuration provides the essential paths needed for basic diffing operations.

**Sources:** [diff_settings.py:1-5]()

---

## Configuration Options Reference

All configuration keys are optional unless marked as required. The following tables document all available options, organized by category.

### Core Binary Paths

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `baseimg` | `Optional[str]` | `None` | Path to the reference/target binary to diff against |
| `myimg` | `Optional[str]` | `None` | Path to the current/source binary being developed |
| `mapfile` | `Optional[str]` | `None` | Path to the linker map file for symbol lookup |

These paths are used by `dump_binary()` and `dump_elf()` functions to locate binaries for disassembly.

**Sources:** [diff.py:448-450](), [diff.py:505-510]()

### Architecture Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `arch` | `str` | `"mips"` | Target architecture: `"mips"`, `"ppc"`, `"aarch64"`, `"arm32"`, `"x86"`, `"sh2"`, `"sh4"`, `"m68k"` |

The architecture determines which `AsmProcessor` subclass and `ArchSettings` are used for instruction parsing and normalization.

**Sources:** [diff.py:441](), [diff.py:507](), [diff.py:624-628]()

### Build Configuration

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `make_command` | `List[str]` | Constructed from `makeflags` | Full build command (e.g., `["ninja", "-C", "build"]`) |
| `makeflags` | `List[str]` | `[]` | Flags appended to `make` (used if `make_command` not specified) |
| `build_dir` | `str` | `"build/"` | Directory containing compiled object files (for `mw`/`ms` map formats) |

The build command is invoked when `--make` (`-m`) is used, typically before disassembly in watch mode.

**Sources:** [diff.py:444](), [diff.py:446](), [diff.py:511-513](), [diff.py:525]()

### Map File Format

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `map_format` | `str` | `"gnu"` | Linker map format: `"gnu"`, `"mw"` (Metrowerks), or `"ms"` (Microsoft) |
| `map_address_offset` | `int` | `0` | Offset to add to addresses read from map file |

Different linkers produce different map file formats. The `search_map_file()` function uses this setting to parse symbols correctly.

**Sources:** [diff.py:445](), [diff.py:447](), [diff.py:521-524](), [diff.py:1229-1350]()

### Source Code Integration

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `source_directories` | `Optional[List[str]]` | `None` | List of directories to search for source files when using `--source` |
| `source_extensions` | `List[str]` | `[".c", ".h", ".cpp", ".hpp", ".s"]` | File extensions considered as source files |
| `show_line_numbers_default` | `bool` | `True` | Whether to show source line numbers by default |

These settings control source code display when using `--source` (`-c`) or `--line-numbers` (`-L`).

**Sources:** [diff.py:451-453](), [diff.py:514-517](), [diff.py:526]()

### Objdump Configuration

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `objdump_executable` | `Optional[str]` | Auto-detected | Path to objdump binary (e.g., `"mips-linux-gnu-objdump"`) |
| `objdump_flags` | `List[str]` | `[]` | Additional flags passed to objdump |

If `objdump_executable` is not specified, `get_objdump_executable()` attempts to locate a suitable binary.

**Sources:** [diff.py:442-443](), [diff.py:518-519](), [diff.py:594-621]()

### Advanced Options

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `expected_dir` | `str` | `"expected/"` | Directory containing reference `.o` files for `-o` mode |
| `disassemble_all` | `bool` | `False` | Use `-D` instead of `-d` in objdump (disassemble all sections) |
| `reg_categories` | `Dict[str, int]` | `{}` | Architecture-specific register category weights for scoring |

**Sources:** [diff.py:454-456](), [diff.py:520](), [diff.py:527-528]()

---

## Configuration Flow Diagram

```mermaid
graph TB
    subgraph "User Space"
        UserFile["diff_settings.py<br/>apply(config, args)"]
    end
    
    subgraph "diff.py Initialization"
        Import["import diff_settings"]
        ArgParse["argparse.ArgumentParser"]
        ParseArgs["args = parser.parse_args()"]
    end
    
    subgraph "Configuration Construction"
        ConfigDict["config: Dict[str, Any] = {}"]
        ApplyCall["diff_settings.apply(config, args)"]
        CreatePS["create_project_settings(config)"]
        ProjectSettingsDS["ProjectSettings dataclass"]
        CreateConfig["create_config(args, project)"]
        ConfigDS["Config dataclass"]
    end
    
    subgraph "Runtime Usage"
        Objdump["run_objdump()"]
        Process["process()"]
        DoDiff["do_diff()"]
    end
    
    UserFile -->|"loaded by"| Import
    Import --> ArgParse
    ArgParse --> ParseArgs
    ParseArgs --> ConfigDict
    ConfigDict --> ApplyCall
    UserFile -.->|"implements"| ApplyCall
    ApplyCall -->|"populates"| ConfigDict
    ConfigDict --> CreatePS
    CreatePS --> ProjectSettingsDS
    ProjectSettingsDS --> CreateConfig
    ParseArgs --> CreateConfig
    CreateConfig --> ConfigDS
    
    ConfigDS --> Objdump
    ConfigDS --> Process
    ConfigDS --> DoDiff
    ProjectSettingsDS --> Objdump
    
    style UserFile fill:#f9f9f9
    style ConfigDict fill:#e8f4f8
    style ProjectSettingsDS fill:#e8f4f8
    style ConfigDS fill:#e8f4f8
```

**Diagram: Configuration Data Flow from diff_settings.py to Runtime**

This diagram shows how `diff_settings.py` integrates into the configuration system. The `apply()` function populates a dictionary that is transformed into structured dataclasses used throughout the codebase.

**Sources:** [diff.py:53-60](), [diff.py:505-529](), [diff.py:532-591]()

---

## ProjectSettings Dataclass Structure

The configuration dictionary is transformed into a strongly-typed `ProjectSettings` dataclass by the `create_project_settings()` function.

### Dataclass Definition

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
    
    class DiffSettingsDict {
        <<interface>>
        +apply(config, args)
    }
    
    class Config {
        +ArchSettings arch
        +bool diff_obj
        +Formatter formatter
        +DiffMode diff_mode
        +...
    }
    
    DiffSettingsDict -->|"populates dict"| ProjectSettings : create_project_settings()
    ProjectSettings -->|"merged with args"| Config : create_config()
```

**Diagram: ProjectSettings Dataclass and Relationships**

**Sources:** [diff.py:439-457](), [diff.py:505-529](), [diff.py:532-591]()

### Field Mapping

The `create_project_settings()` function applies the following transformations:

| Config Dict Key | ProjectSettings Field | Transformation |
|----------------|----------------------|----------------|
| `arch` | `arch_str` | Direct |
| `baseimg` | `baseimg` | Direct |
| `myimg` | `myimg` | Direct |
| `mapfile` | `mapfile` | Direct |
| `make_command` | `build_command` | Falls back to `["make", *makeflags]` |
| `makeflags` | (composite) | Combined into `build_command` |
| `source_directories` | `source_directories` | Direct |
| `source_extensions` | `source_extensions` | Defaults to `[".c", ".h", ".cpp", ".hpp", ".s"]` |
| `objdump_executable` | `objdump_executable` | Passed through `get_objdump_executable()` |
| `objdump_flags` | `objdump_flags` | Defaults to `[]` |
| `expected_dir` | `expected_dir` | Defaults to `"expected/"` |
| `map_format` | `map_format` | Defaults to `"gnu"` |
| `map_address_offset` | `map_address_offset` | Falls back to `ms_map_address_offset`, then `0` |
| `build_dir` | `build_dir` | Falls back to `mw_build_dir`, then `"build/"` |
| `show_line_numbers_default` | `show_line_numbers_default` | Defaults to `True` |
| `disassemble_all` | `disassemble_all` | Defaults to `False` |
| `reg_categories` | `reg_categories` | Defaults to `{}` |

**Sources:** [diff.py:505-529]()

---

## Architecture-Specific Examples

### MIPS Example

```python
def apply(config, args):
    config["arch"] = "mips"
    config["objdump_executable"] = "mips-linux-gnu-objdump"
    config["baseimg"] = "baserom.z64"
    config["myimg"] = "build/rom.z64"
    config["mapfile"] = "build/rom.map"
    config["map_format"] = "gnu"
    config["source_directories"] = ["src", "include"]
    config["makeflags"] = ["-j4"]
```

**Sources:** [diff.py:507](), [diff.py:624-628]()

### PowerPC (GameCube/Wii) Example

```python
def apply(config, args):
    config["arch"] = "ppc"
    config["objdump_executable"] = "powerpc-eabi-objdump"
    config["baseimg"] = "baserom.dol"
    config["myimg"] = "build/main.dol"
    config["mapfile"] = "build/main.map"
    config["map_format"] = "mw"  # Metrowerks CodeWarrior
    config["build_dir"] = "build/"
    config["expected_dir"] = "expected/"
    config["makeflags"] = []
```

**Sources:** [diff.py:507](), [diff.py:1282-1309]()

### ARM32 Example

```python
def apply(config, args):
    config["arch"] = "arm32"
    config["objdump_executable"] = "arm-none-eabi-objdump"
    config["baseimg"] = "target.gba"
    config["myimg"] = "build/rom.gba"
    config["mapfile"] = "build/rom.map"
    config["map_format"] = "gnu"
    config["source_directories"] = ["src", "asm"]
    config["source_extensions"] = [".c", ".s"]
```

**Sources:** [diff.py:507](), [diff.py:1808-1972]()

### AArch64 Example

```python
def apply(config, args):
    config["arch"] = "aarch64"
    config["objdump_executable"] = "aarch64-linux-gnu-objdump"
    config["baseimg"] = "target.elf"
    config["myimg"] = "build/main.elf"
    config["mapfile"] = "build/main.map"
    config["map_format"] = "gnu"
    config["ignore_addr_diffs"] = True  # Common for AArch64 GOT/PLT
```

**Sources:** [diff.py:507](), [diff.py:1974-2022]()

### x86 Example

```python
def apply(config, args):
    config["arch"] = "x86"
    config["objdump_executable"] = "objdump"
    config["baseimg"] = "original.exe"
    config["myimg"] = "build/main.exe"
    config["mapfile"] = "build/main.map"
    config["map_format"] = "ms"  # Microsoft linker
```

**Sources:** [diff.py:507](), [diff.py:2024-2193]()

### SH2/SH4 Example

```python
def apply(config, args):
    config["arch"] = "sh2"  # or "sh4"
    config["objdump_executable"] = "sh-elf-objdump"
    config["baseimg"] = "target.bin"
    config["myimg"] = "build/main.bin"
    config["mapfile"] = "build/main.map"
    config["map_format"] = "gnu"
```

**Sources:** [diff.py:507](), [diff.py:2214-2581]()

---

## Advanced Feature: add_custom_arguments()

Beyond the `apply()` function, `diff_settings.py` can optionally define an `add_custom_arguments()` function to add project-specific command-line arguments.

### Function Signature

```python
def add_custom_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--custom-flag",
        dest="custom_flag",
        action="store_true",
        help="Project-specific custom flag"
    )
```

### Integration Mechanism

```mermaid
graph LR
    MainInit["diff.py main block"]
    GetAttr["getattr(diff_settings,<br/>'add_custom_arguments', None)"]
    HasFunc{"Function<br/>exists?"}
    CallFunc["add_custom_arguments(parser)"]
    Parser["argparse.ArgumentParser"]
    
    MainInit --> GetAttr
    GetAttr --> HasFunc
    HasFunc -->|"Yes"| CallFunc
    HasFunc -->|"No"| Parser
    CallFunc --> Parser
    
    style GetAttr fill:#f9f9f9
    style CallFunc fill:#f9f9f9
```

**Diagram: add_custom_arguments() Optional Hook**

**Sources:** [diff.py:396-398]()

### Example Usage

```python
def add_custom_arguments(parser):
    parser.add_argument(
        "--version",
        choices=["us", "jp", "eu"],
        default="us",
        help="ROM version to compare against"
    )

def apply(config, args):
    # Access custom argument
    version = args.version
    config["baseimg"] = f"baseroms/{version}.z64"
    config["myimg"] = "build/rom.z64"
    config["mapfile"] = f"build/{version}.map"
```

The custom arguments are available in the `args` parameter passed to `apply()`, allowing conditional configuration.

**Sources:** [diff.py:396-398]()

---

## Tab Completion Integration

The `diff_settings.py` configuration is also used during tab completion to enable symbol name autocompletion.

### Completion Flow

```mermaid
sequenceDiagram
    participant User
    participant Shell["Bash Shell"]
    participant ArgComplete["argcomplete"]
    participant CompleteSymbol["complete_symbol()"]
    participant Apply["diff_settings.apply()"]
    participant Mapfile["Map File"]
    
    User->>Shell: diff.py func<TAB>
    Shell->>ArgComplete: Request completion
    ArgComplete->>CompleteSymbol: complete_symbol(prefix, args)
    CompleteSymbol->>Apply: diff_settings.apply(config, args)
    Apply-->>CompleteSymbol: config populated
    CompleteSymbol->>Mapfile: Read and search mapfile
    Mapfile-->>CompleteSymbol: Matching symbols
    CompleteSymbol-->>ArgComplete: ["function1", "function2"]
    ArgComplete-->>Shell: Completion candidates
    Shell-->>User: Display completions
```

**Diagram: Tab Completion Using diff_settings.py**

The `complete_symbol()` function calls `diff_settings.apply()` to get the mapfile path, then searches it for symbol names matching the user's prefix.

**Sources:** [diff.py:78-127]()

### Implementation Details

The tab completion logic:
1. Checks if the prefix starts with `-` (skip if it's a flag)
2. Creates an empty config dictionary
3. Calls `diff_settings.apply(config, args)` to populate it
4. Extracts the `mapfile` path from config
5. Uses `mmap` to efficiently search the mapfile for symbols starting with the prefix
6. Returns matching symbol names

**Sources:** [diff.py:78-127]()

---

## Error Handling

### Missing diff_settings.py

If `diff_settings.py` cannot be found in the current directory, execution fails immediately:

```
Unable to find diff_settings.py in the same directory.
```

**Sources:** [diff.py:56-59]()

### Missing Required Settings

If essential settings like `baseimg`, `myimg`, or `mapfile` are missing when required by the operation mode, specific error messages are displayed:

- `dump_elf()`: "Missing myimg/baseimg in config." [diff.py:1479-1480]()
- `dump_binary()`: "Missing myimg/baseimg in config." [diff.py:1564-1565]()
- `search_map_file()`: "No map file configured; cannot find function {fn_name}." [diff.py:1233]()

**Sources:** [diff.py:1479-1480](), [diff.py:1564-1565](), [diff.py:1232-1233]()

---

## Best Practices

### Organize by Project Type

For projects with multiple build configurations, use `args` to select appropriate settings:

```python
def apply(config, args):
    # Default to debug build
    build_type = getattr(args, "build_type", "debug")
    
    config["myimg"] = f"build/{build_type}/rom.z64"
    config["mapfile"] = f"build/{build_type}/rom.map"
    
    # Shared settings
    config["baseimg"] = "baserom.z64"
    config["arch"] = "mips"
```

### Version Control Considerations

Commit `diff_settings.py` with project-relative paths:
```python
config["baseimg"] = "baserom.z64"  # Good: relative to project root
config["myimg"] = "build/rom.z64"
```

Avoid absolute paths:
```python
config["baseimg"] = "/home/user/project/baserom.z64"  # Bad: user-specific
```

### Conditional Objdump Flags

Adjust objdump flags based on detected tools:

```python
def apply(config, args):
    config["objdump_executable"] = "llvm-objdump"
    
    # LLVM objdump uses different syntax
    if "llvm-" in config["objdump_executable"]:
        config["objdump_flags"] = ["--no-show-raw-insn"]
```

**Sources:** [diff.py:518-519](), [diff.py:1501-1502]()

---

## Summary

The `diff_settings.py` file provides project-specific configuration through:

1. **Required `apply()` function**: Populates configuration dictionary with paths, architecture, and options
2. **Optional `add_custom_arguments()` hook**: Extends command-line parser with project-specific flags
3. **Structured transformation**: Dictionary values are validated and transformed into `ProjectSettings` dataclass
4. **Integration with runtime**: Settings merge with command-line arguments to form final `Config` object

All configuration keys are optional with sensible defaults, allowing minimal configurations for simple projects while supporting complex multi-platform builds.

**Sources:** [diff.py:53-60](), [diff.py:396-398](), [diff.py:505-529](), [diff.py:532-591](), [diff_settings.py:1-13]()

---

# Page: Runtime Configuration Options

# Runtime Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff.py](diff.py)

</details>



## Purpose and Scope

This page explains how asm-differ constructs its runtime configuration from command-line arguments and how these arguments interact with project settings. Runtime configuration controls the behavior of a single diff execution, including display options, algorithm selection, and output formatting.

For information about project-specific configuration files, see [Project Settings (diff_settings.py)](#5.1). For details on individual command-line flags and their usage, see [Command-Line Interface](#4).

---

## Configuration Architecture Overview

Runtime configuration in asm-differ follows a two-tier merge pattern where command-line arguments override project defaults. The system constructs a `Config` object that serves as the single source of truth for all runtime behavior.

### Configuration Data Flow

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>(argparse.Namespace)"]
    DiffSettings["diff_settings.py<br/>apply() function"]
    SettingsDict["Settings Dictionary"]
    
    CLI --> CreateConfig["create_config()<br/>(diff.py:532-591)"]
    DiffSettings --> SettingsDict
    SettingsDict --> CreateProjectSettings["create_project_settings()<br/>(diff.py:505-529)"]
    CreateProjectSettings --> ProjectSettings["ProjectSettings<br/>dataclass"]
    ProjectSettings --> CreateConfig
    
    CreateConfig --> Config["Config<br/>dataclass<br/>(diff.py:465-503)"]
    
    Config --> ArchSettings["ArchSettings<br/>via get_arch()"]
    Config --> Formatter["Formatter<br/>instance"]
    Config --> Compress["Compress<br/>dataclass"]
    
    style Config fill:#f9f9f9
    style CreateConfig fill:#e8e8e8
```

**Sources:** [diff.py:53-60](), [diff.py:439-457](), [diff.py:465-503](), [diff.py:505-529](), [diff.py:532-591]()

---

## The Config Dataclass

The `Config` dataclass defined at [diff.py:465-503]() contains all runtime configuration parameters grouped into logical categories.

### Config Structure

| Category | Fields | Purpose |
|----------|--------|---------|
| **Architecture** | `arch: ArchSettings` | Architecture-specific settings and processor |
| **Build/Objdump** | `diff_obj`, `file`, `make`, `source_old_binutils`, `diff_section`, `inlines`, `max_function_size_lines`, `max_function_size_bytes` | Control binary dumping and disassembly |
| **Display** | `formatter`, `diff_mode`, `base_shift`, `skip_lines`, `compress`, `show_rodata_refs`, `show_branches`, `show_line_numbers`, `show_source`, `stop_at_ret`, `ignore_large_imms`, `ignore_addr_diffs` | Control output appearance and filtering |
| **Algorithm** | `algorithm`, `reg_categories` | Control diff computation |
| **Scoring** | `score_stack_differences`, `penalty_stackdiff`, `penalty_regalloc`, `penalty_reordering`, `penalty_insertion`, `penalty_deletion` | Control diff quality metrics |
| **Symbols** | `diff_function_symbols` | Control function symbol diffing |

**Sources:** [diff.py:465-503]()

---

## Configuration Construction Pipeline

The `create_config()` function at [diff.py:532-591]() implements the merge logic that combines command-line arguments with project settings.

### Construction Steps

```mermaid
sequenceDiagram
    participant Main as main()
    participant Parser as argparse.ArgumentParser
    participant Apply as diff_settings.apply()
    participant CreatePS as create_project_settings()
    participant CreateC as create_config()
    participant GetArch as get_arch()
    
    Main->>Parser: parse_args()
    Parser-->>Main: Namespace
    Main->>Apply: apply(config_dict, args)
    Apply-->>Main: Modified config_dict
    Main->>CreatePS: create_project_settings(config_dict)
    CreatePS-->>Main: ProjectSettings
    Main->>CreateC: create_config(args, project)
    CreateC->>GetArch: get_arch(project.arch_str)
    GetArch-->>CreateC: ArchSettings
    CreateC->>CreateC: Initialize Formatter
    CreateC->>CreateC: Handle compress options
    CreateC->>CreateC: Compute derived values
    CreateC-->>Main: Config
```

**Sources:** [diff.py:532-591](), [diff.py:505-529](), [diff.py:624-628]()

### Key Construction Logic

The `create_config()` function performs several important transformations:

1. **Architecture Selection**: Calls `get_arch(project.arch_str)` to obtain architecture-specific settings
2. **Formatter Instantiation**: Creates the appropriate `Formatter` subclass based on `args.format`
3. **Compress Options**: Converts `--compress-matching` or `--compress-sameinstr` into a `Compress` dataclass
4. **Line Numbers Default**: Falls back to `project.show_line_numbers_default` if not explicitly set
5. **Source Mode Detection**: Enables `source_old_binutils` if LLVM objdump is detected
6. **Derived Values**: Computes `max_function_size_bytes` from `max_function_size_lines`

**Sources:** [diff.py:532-591]()

---

## Argument Priority and Override Behavior

Command-line arguments have priority over project settings, but the interaction is nuanced:

### Direct Overrides

Most command-line flags directly set corresponding `Config` fields:

```python
# From create_config() at diff.py:532-591
Config(
    diff_obj=args.diff_obj,              # -o flag
    make=args.make,                       # -m flag
    show_branches=args.show_branches,     # -B flag (negation)
    show_rodata_refs=args.show_rodata_refs, # -R flag (negation)
    stop_at_ret=args.stop_at_ret,        # -s flag (count)
    # ... etc
)
```

### Conditional Overrides

Some settings use conditional logic:

| Setting | Logic |
|---------|-------|
| `show_line_numbers` | Uses `args.show_line_numbers` if set, else `project.show_line_numbers_default` |
| `source_old_binutils` | Set if `args.source_old_binutils` OR if `"llvm-"` detected in objdump executable |
| `show_source` | Set if `args.show_source` OR `args.source_old_binutils` |
| `base_shift` | Parsed as arithmetic expression via `eval_int()` |

**Sources:** [diff.py:557-590]()

### Mutually Exclusive Options

The function enforces mutual exclusivity for some options:

```python
# At diff.py:547-555
compress = None
if args.compress_matching is not None:
    compress = Compress(args.compress_matching, False)
if args.compress_sameinstr is not None:
    if compress is not None:
        raise ValueError(
            "Cannot pass both --compress-matching and --compress-sameinstr"
        )
    compress = Compress(args.compress_sameinstr, True)
```

**Sources:** [diff.py:547-555]()

---

## Formatter Selection and Instantiation

The formatter is selected based on the `--format` argument and determines output styling:

### Formatter Decision Tree

```mermaid
graph TD
    Format["args.format value"]
    
    Format -->|"'plain'"| Plain["PlainFormatter<br/>(column_width)"]
    Format -->|"'color'"| ANSI["AnsiFormatter<br/>(column_width)"]
    Format -->|"'html'"| HTML["HtmlFormatter<br/>(no args)"]
    Format -->|"'json'"| JSON["JsonFormatter<br/>(arch_str)"]
    
    Plain --> Config["Config.formatter"]
    ANSI --> Config
    HTML --> Config
    JSON --> Config
    
    ANSI -.-> NoPager["Implies --no-pager=False"]
    HTML -.-> ImpliesNoPager["Implies --no-pager=True"]
    JSON -.-> ImpliesNoPager
```

**Sources:** [diff.py:535-545]()

### Formatter Characteristics

| Formatter | Constructor Args | Output Type | Pager Compatible |
|-----------|-----------------|-------------|------------------|
| `PlainFormatter` | `column_width` | Plain text | Yes |
| `AnsiFormatter` | `column_width` | ANSI escape codes | Yes |
| `HtmlFormatter` | None | HTML table | No |
| `JsonFormatter` | `arch_str` | JSON | No |

The `column_width` parameter comes from `args.column_width` (default: 50), set via the `--width` flag.

**Sources:** [diff.py:535-545](), [diff.py:784-796](), [diff.py:798-874](), [diff.py:877-917](), [diff.py:995-999]()

---

## Architecture Configuration

Architecture settings are obtained through the `get_arch()` factory function and stored in `Config.arch`:

### Architecture Selection Flow

```mermaid
graph LR
    ProjectSettings["ProjectSettings.arch_str<br/>(from diff_settings.py)"]
    ProjectSettings --> GetArch["get_arch()<br/>(diff.py:624-628)"]
    
    GetArch --> Search["Search ARCH_SETTINGS list"]
    Search --> MIPS["MIPS_SETTINGS"]
    Search --> PPC["PPC_SETTINGS"]
    Search --> AArch64["AARCH64_SETTINGS"]
    Search --> ARM32["ARM32_SETTINGS"]
    Search --> x86["X86_SETTINGS"]
    Search --> SH2["SH_SETTINGS"]
    Search --> M68K["M68K_SETTINGS"]
    
    MIPS --> Return["Return ArchSettings"]
    PPC --> Return
    AArch64 --> Return
    ARM32 --> Return
    x86 --> Return
    SH2 --> Return
    M68K --> Return
    
    Return --> ConfigArch["Config.arch"]
```

**Sources:** [diff.py:624-628](), [diff.py:2632-2649]()

Each `ArchSettings` instance contains architecture-specific regex patterns, instruction sets, and a reference to the appropriate `AsmProcessor` subclass.

**Sources:** [diff.py:2632-2649]()

---

## Common Configuration Patterns

### Watch Mode with Auto-Build

```bash
diff.py -mwo function_name
```

Runtime configuration:
- `Config.make = True` (auto-run make)
- `Config.diff_obj = True` (diff object files)
- Watch mode enabled via separate logic in main()

**Sources:** [diff.py:220-223](), [diff.py:137-141]()

### HTML Output Generation

```bash
diff.py --format=html function_name > output.html
```

Runtime configuration:
- `Config.formatter = HtmlFormatter()`
- Implies `no_pager = True` (checked in main, not Config)

**Sources:** [diff.py:540-541](), [diff.py:363-367]()

### Compressed Diff with Context

```bash
diff.py -U 3 function_name
```

Runtime configuration:
- `Config.compress = Compress(context=3, same_instr=False)`

**Sources:** [diff.py:370-376](), [diff.py:547-555]()

### Three-Way Diff (Watch Mode)

```bash
diff.py -w -3 function_name
```

Runtime configuration:
- `Config.diff_mode = DiffMode.THREEWAY_PREV`
- Requires watch mode to be enabled

**Sources:** [diff.py:314-320](), [diff.py:43-48]()

---

## Derived and Computed Values

Some `Config` fields are computed from other values:

### Max Function Size

```python
# At diff.py:571-572
max_function_size_lines=args.max_lines,  # Default: 1024
max_function_size_bytes=args.max_lines * 4,  # Assumes 4-byte instructions
```

**Sources:** [diff.py:571-572]()

### Base Shift Evaluation

The `--base-shift` argument accepts arithmetic expressions:

```python
# At diff.py:576-578
base_shift=eval_int(
    args.base_shift, "Failed to parse --base-shift (-S) argument as an integer."
),
```

This allows expressions like `"0x1234 - 0x4321"` to be evaluated at runtime using `eval_int()` at [diff.py:1096-1100]().

**Sources:** [diff.py:576-578](), [diff.py:1096-1100]()

---

## Configuration Validation

Certain configuration combinations are invalid and caught during construction or later in the pipeline:

### Validation Points

| Validation | Location | Error Message |
|------------|----------|---------------|
| Compress mutual exclusion | `create_config()` | "Cannot pass both --compress-matching and --compress-sameinstr" |
| Base shift with `-o` | `dump_objfile()` | "--base-shift not compatible with -o" |
| Base shift with `-e` | `dump_elf()` | "--base-shift not compatible with -e" |
| Three-way without watch | main() logic | Requires `-w` flag |

**Sources:** [diff.py:551-554](), [diff.py:1523-1524](), [diff.py:1481-1482]()

---

## Config Object Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: Command-line invoked
    ParseArgs --> ApplySettings: args Namespace created
    ApplySettings --> CreateProject: Settings dict populated
    CreateProject --> CreateConfig: ProjectSettings ready
    CreateConfig --> Config: Config object created
    
    Config --> UsedByDump: run_objdump()
    Config --> UsedByProcess: process()
    Config --> UsedByDiff: do_diff()
    Config --> UsedByFormat: Formatter methods
    
    UsedByDump --> [*]
    UsedByProcess --> [*]
    UsedByDiff --> [*]
    UsedByFormat --> [*]
    
    note right of Config
        Immutable after creation
        Used throughout pipeline
    end note
```

Once created, the `Config` object is passed through the entire diffing pipeline and is not modified. This immutability ensures predictable behavior.

**Sources:** [diff.py:532-591]()

---

## Integration with ProjectSettings

The `ProjectSettings` object provides defaults that `Config` can reference:

### ProjectSettings Fields Used by create_config()

- `arch_str` → used to get `ArchSettings`
- `show_line_numbers_default` → fallback for `show_line_numbers`
- `objdump_executable` → checked for "llvm-" to set `source_old_binutils`
- `reg_categories` → copied to `Config.reg_categories`
- `disassemble_all` → used by dump functions, not stored in Config

**Sources:** [diff.py:439-457](), [diff.py:532-591]()

---

## Summary

Runtime configuration in asm-differ follows a clear construction pipeline:

1. Command-line arguments are parsed into an `argparse.Namespace`
2. `diff_settings.apply()` produces a settings dictionary
3. `create_project_settings()` converts the dict to `ProjectSettings`
4. `create_config()` merges arguments with project settings into `Config`
5. The immutable `Config` object controls all runtime behavior

This architecture provides flexibility for both one-off diffs (via CLI arguments) and repeatable project configurations (via `diff_settings.py`), with clear priority rules for overrides.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff.py](diff.py)

</details>



This page covers advanced usage patterns and features beyond basic assembly diffing. These features enhance productivity through continuous monitoring, provide alternative output formats for integration with other tools, and offer specialized diffing modes for specific use cases.

For basic usage and command-line options, see [Command-Line Interface](#4). For configuration details, see [Configuration Guide](#5).

---

## Overview of Advanced Features

The asm-differ tool includes several advanced capabilities organized into the following categories:

| Feature Category | Key Capabilities | Primary Use Cases |
|-----------------|------------------|-------------------|
| **Watch Mode** | Filesystem monitoring, automatic rebuilds, live updates | Iterative development, real-time feedback |
| **Output Formats** | HTML, JSON, ANSI color, plain text | Integration with web tools, scripting, CI/CD |
| **Diff Modes** | Single-side view, three-way diffs, base comparisons | Tracking progress, comparing multiple versions |
| **Algorithm Options** | Levenshtein, difflib | Optimizing diff quality vs performance |
| **Display Compression** | Matching line compression, same-instruction compression | Focusing on relevant differences |
| **Tab Completion** | Bash symbol completion via argcomplete | Faster command-line workflows |

The following sections provide high-level overviews of each feature, with detailed information available in the linked subsection pages.

**Sources:** [diff.py:43-393]()

---

## Watch Mode

Watch mode enables continuous monitoring of source files and automatic re-diffing when changes are detected. When enabled with the `-w` flag, asm-differ enters a long-running process that watches the filesystem for changes and updates the diff output in real-time.

```mermaid
stateDiagram-v2
    [*] --> WatchInit: "User runs with -w flag"
    WatchInit --> SetupWatchdog: "Initialize watchdog.Observer"
    SetupWatchdog --> InitialDiff: "Run first diff"
    InitialDiff --> DisplayInPager: "Display in less -+F"
    DisplayInPager --> MonitorFS: "Watch filesystem"
    
    MonitorFS --> Debounce: "File change detected"
    Debounce --> CheckMake: "Wait DEBOUNCE_DELAY"
    CheckMake --> Rebuild: "If -m flag set"
    CheckMake --> Rediff: "If no -m flag"
    Rebuild --> Rediff: "run_make()"
    Rediff --> UpdatePager: "Rerun diff pipeline"
    UpdatePager --> MonitorFS: "Update less display"
    
    MonitorFS --> [*]: "User quits (Ctrl+C)"
    
    note right of Debounce
        DEBOUNCE_DELAY = 0.1s
        Prevents redundant rebuilds
    end note
```

### Key Components

The watch mode implementation relies on several key code entities:

- **`watchdog` library**: Provides filesystem event monitoring through the `Observer` and `FileSystemEventHandler` classes
- **Debouncing**: Uses `DEBOUNCE_DELAY` constant (0.1 seconds) to prevent redundant rebuilds from rapid file changes [diff.py:640]()
- **Pager integration**: Uses `LESS_CMD` to maintain a persistent `less` process with specific flags [diff.py:638]()
- **Make integration**: When `-m` flag is used, automatically runs `run_make()` before each diff [diff.py:218-222]()

Watch mode pairs naturally with the `-m` (make) flag for automatic rebuilds and works with any output format except `--no-pager` mode.

For detailed information about watch mode implementation, filesystem monitoring patterns, and the Display class, see [Watch Mode](#6.1).

**Sources:** [diff.py:282-287](), [diff.py:638-640]()

---

## Output Format Options

The asm-differ tool supports four distinct output formats, each optimized for different use cases. The format is selected using the `--format` flag.

```mermaid
graph TB
    ArgParser["argparse: --format flag"]
    CreateConfig["create_config()"]
    
    ArgParser -->|"args.format"| CreateConfig
    
    CreateConfig -->|"'color'"| AnsiFormatter["AnsiFormatter<br/>Terminal color output"]
    CreateConfig -->|"'plain'"| PlainFormatter["PlainFormatter<br/>No formatting"]
    CreateConfig -->|"'html'"| HtmlFormatter["HtmlFormatter<br/>Styled HTML tables"]
    CreateConfig -->|"'json'"| JsonFormatter["JsonFormatter<br/>Structured data"]
    
    AnsiFormatter --> Pager["Display.show()<br/>Output to pager"]
    PlainFormatter --> Pager
    HtmlFormatter --> Stdout["Direct to stdout"]
    JsonFormatter --> Stdout
    
    note right of HtmlFormatter
        Implies --no-pager
        Uses diff-stylesheet.css
    end note
    
    note right of JsonFormatter
        Implies --no-pager
        Includes metadata
    end note
```

### Formatter Hierarchy

All formatters inherit from the abstract `Formatter` base class [diff.py:765-782]():

- **`apply_format(chunk: str, f: Format) -> str`**: Applies formatting to individual text segments
- **`table(data: TableData) -> str`**: Formats the complete diff table with headers and rows

| Formatter | Output Style | Use Case | Pager Support |
|-----------|-------------|----------|---------------|
| `AnsiFormatter` | ANSI escape codes for terminal colors | Interactive terminal use (default) | Yes |
| `PlainFormatter` | Unformatted text | Piping to files, basic terminals | Yes |
| `HtmlFormatter` | HTML tables with CSS classes | Web integration, documentation | No (auto-disabled) |
| `JsonFormatter` | Structured JSON | API integration, machine processing | No (auto-disabled) |

**Sources:** [diff.py:364-368](), [diff.py:532-591](), [diff.py:765-999]()

### HTML Output

The `HtmlFormatter` generates HTML tables with semantic CSS classes for styling. Each formatted element receives appropriate class names based on its `Format` type.

For complete details on HTML generation, styling, and integration with `diff-stylesheet.css`, see [HTML Output Generation](#6.2).

**Sources:** [diff.py:877-917]()

### JSON Output

The `JsonFormatter` extends `PythonFormatter` to produce structured JSON output suitable for programmatic consumption:

```json
{
  "arch_str": "mips",
  "header": {
    "base": [...],
    "current": [...],
    "previous": [...]
  },
  "current_score": 1234,
  "max_score": 5678,
  "rows": [
    {
      "key": "line_identifier",
      "is_data_ref": false,
      "base": {
        "text": [...],
        "mnemonic": "addiu",
        "symbol": "function_name",
        "line": 42,
        "branch": 0x1234
      }
    }
  ]
}
```

The JSON format includes:
- **Architecture metadata**: `arch_str` field identifies the target architecture
- **Score information**: Current and maximum diff scores for quantifying difference
- **Rich line data**: Each row includes mnemonic, symbol, line numbers, branch targets when available
- **Formatted segments**: Text is split into segments with format annotations (register, immediate, etc.)

The `PythonFormatter.raw()` method [diff.py:930-992]() handles serialization logic, with `JsonFormatter` providing the JSON encoding wrapper [diff.py:995-999]().

**Sources:** [diff.py:920-999]()

---

## Tab Completion Setup

Tab completion for function names and command-line options is provided through the optional `argcomplete` library. When installed, it enables bash shell completion for symbol names read from the linker map file.

The completion system includes:

- **Symbol completion**: The `complete_symbol()` function [diff.py:78-127]() uses memory-mapped file access to efficiently search large map files
- **Lazy loading**: Map file is only read when the user presses tab, avoiding startup overhead
- **Prefix filtering**: Only symbols matching the current prefix are returned as completions
- **Magic comment**: The `# PYTHON_ARGCOMPLETE_OK` marker [diff.py:2]() signals argcomplete support

```mermaid
sequenceDiagram
    participant User
    participant Bash["Bash Shell"]
    participant Argcomplete["argcomplete library"]
    participant CompleteSymbol["complete_symbol()"]
    participant MapFile["Linker Map File"]
    
    User->>Bash: "Type './diff.py func<TAB>'"
    Bash->>Argcomplete: "Request completions"
    Argcomplete->>CompleteSymbol: "Call completer(prefix='func')"
    
    alt Prefix starts with '-'
        CompleteSymbol->>Argcomplete: "Return [] (skip map)"
    else Valid prefix
        CompleteSymbol->>MapFile: "mmap() for fast access"
        MapFile->>CompleteSymbol: "Memory-mapped data"
        CompleteSymbol->>CompleteSymbol: "Search for ' func' pattern"
        CompleteSymbol->>Argcomplete: "Return matching symbols"
    end
    
    Argcomplete->>Bash: "Completion suggestions"
    Bash->>User: "Display options"
```

For detailed setup instructions, shell configuration, and troubleshooting, see [Tab Completion Setup](#6.3).

**Sources:** [diff.py:2](), [diff.py:63-130](), [README.md:22-40]()

---

## Diff Algorithm Selection

The `--algorithm` flag selects between two different diffing algorithms, each with distinct characteristics:

| Algorithm | Behavior | Advantages | Disadvantages |
|-----------|----------|------------|---------------|
| `levenshtein` | Minimum edit distance | Guaranteed minimal diff | May show scattered changes |
| `difflib` | Longest common subsequence | Groups similar instructions | May not be globally minimal |

The algorithm is specified in the `Config` object [diff.py:492]() and used by the `diff_lines()` function to compute the optimal alignment between base and current assembly.

### Levenshtein Algorithm

Uses the `levenshtein` Python package to compute minimum edit distance. This algorithm guarantees finding the diff with the smallest number of insertions, deletions, and changes.

### Difflib Algorithm

Uses Python's built-in `difflib.SequenceMatcher` to find the longest contiguous matching subsequences. This tends to produce diffs with longer sections of unchanged code, which can be more readable when there are large blocks of identical instructions.

The algorithm choice affects how the `diff_lines()` function aligns the assembly listings but does not change the scoring logic handled by `score_diff_lines()`.

**Sources:** [diff.py:340-346](), [diff.py:492]()

---

## Display Compression

Display compression reduces diff output size by collapsing runs of similar lines, making it easier to focus on the important differences. Two compression modes are available:

```mermaid
graph LR
    CompressFlag["Command-line flags"]
    CompressConfig["Config.compress<br/>Optional[Compress]"]
    AlignDiffs["align_diffs()"]
    
    CompressFlag -->|"-U N"| MatchingMode["Compress matching lines<br/>context=N, same_instr=False"]
    CompressFlag -->|"-V N"| SameInstrMode["Compress same-instr lines<br/>context=N, same_instr=True"]
    
    MatchingMode --> CompressConfig
    SameInstrMode --> CompressConfig
    
    CompressConfig --> AlignDiffs
    AlignDiffs --> Output["Compressed output<br/>with '...' separators"]
```

### Compress Matching Lines (`-U` / `--compress-matching`)

Collapses consecutive lines that are identical in both base and current assembly, leaving N lines of context around differences. Configured with the `-U N` flag [diff.py:370-377]().

### Compress Same-Instruction Lines (`-V` / `--compress-sameinstr`)

Collapses consecutive lines where the instruction mnemonic is the same but register allocation may differ. Useful for focusing on algorithmic differences while ignoring register allocation changes. Configured with the `-V N` flag [diff.py:378-386]().

The compression configuration is stored in the `Compress` dataclass [diff.py:460-462]():
- `context: int` - Number of context lines to preserve around differences
- `same_instr: bool` - Whether to compress based on same instruction (True) or exact match (False)

Both modes are mutually exclusive - only one can be active at a time [diff.py:547-555]().

**Sources:** [diff.py:370-386](), [diff.py:460-462](), [diff.py:547-555]()

---

## Diff Modes

The `DiffMode` enum [diff.py:43-48]() defines five different viewing modes for comparing assembly:

```mermaid
graph TB
    subgraph "Two-Way Modes"
        Normal["NORMAL<br/>Base vs Current<br/>Standard side-by-side"]
        Single["SINGLE (-1)<br/>Current only<br/>No comparison"]
        SingleBase["SINGLE_BASE (-0)<br/>Base only<br/>No comparison"]
    end
    
    subgraph "Three-Way Modes"
        ThreewayPrev["THREEWAY_PREV (-3)<br/>Base | Current | Previous<br/>Shows progress"]
        ThreewayBase["THREEWAY_BASE (-b)<br/>Base | Current | Initial<br/>Shows total progress"]
    end
    
    Normal -.->|"requires"| WatchOff["Watch mode optional"]
    Single -.->|"requires"| WatchOff2["Watch mode optional"]
    SingleBase -.->|"requires"| WatchOff3["Watch mode optional"]
    ThreewayPrev -.->|"requires"| WatchOn["Watch mode required"]
    ThreewayBase -.->|"requires"| WatchOn2["Watch mode required"]
```

### Two-Way Diff Modes

- **`NORMAL`** (default): Standard side-by-side comparison of base (expected) and current assembly
- **`SINGLE`** (`-1` flag): Shows only current assembly without comparison [diff.py:306-311]()
- **`SINGLE_BASE`** (`-0` flag): Shows only base assembly without comparison [diff.py:298-304]()

### Three-Way Diff Modes

Three-way modes are only available with watch mode (`-w`) and show three columns of assembly:

- **`THREEWAY_PREV`** (`-3` flag): Shows base, current, and the previous version from the last rebuild [diff.py:314-320]()
  - Useful for tracking incremental progress during development
  - The "previous" column updates each time the code is rebuilt
  
- **`THREEWAY_BASE`** (`-b` flag): Shows base, current, and the initial version when diff.py started [diff.py:322-329]()
  - Useful for seeing total progress since starting a work session
  - The "initial" column remains static throughout the watch session

The diff mode is stored in `Config.diff_mode` [diff.py:481]() and affects the table layout produced by formatters.

**Sources:** [diff.py:43-48](), [diff.py:298-329](), [diff.py:481]()

---

## Base Shift

Base shift allows comparing assembly at different offsets in the base and current binaries, useful when code has been relocated or when binary layouts don't align perfectly.

The `--base-shift` (`-S`) flag accepts arithmetic expressions to specify the offset [diff.py:271-280]():

```bash
# Shift base by 0x1000 bytes forward
./diff.py -S 0x1000 function_name

# Complex expression: sync position 0x1234 in base with 0x4321 in current
./diff.py -S "0x1234 - 0x4321" function_name
```

### How Base Shift Works

```mermaid
graph TB
    BaseShiftArg["--base-shift expression"]
    EvalExpr["eval_int()<br/>Parse arithmetic"]
    ConfigShift["Config.base_shift"]
    
    BaseShiftArg --> EvalExpr
    EvalExpr --> ConfigShift
    
    ConfigShift --> DumpBinary["dump_binary()"]
    DumpBinary --> BaseFlags["Base objdump flags:<br/>--start-address=addr+shift<br/>--stop-address=end+shift"]
    DumpBinary --> CurrentFlags["Current objdump flags:<br/>--start-address=addr<br/>--stop-address=end"]
    
    BaseFlags --> BaseDisasm["Base disassembly<br/>at shifted offset"]
    CurrentFlags --> CurrentDisasm["Current disassembly<br/>at original offset"]
```

The shift value is parsed using `eval_int()` [diff.py:1096-1100](), which supports arithmetic expressions including addition, subtraction, multiplication, and hexadecimal literals.

### Restrictions

- **Not compatible with `-o` (object file mode)**: Base shift only works with full binaries [diff.py:1523-1524]()
- **Not compatible with `-e` (ELF symbol mode)**: ELF symbol diffing doesn't support shifting [diff.py:1481-1482]()
- **Binary mode only**: Applied in `dump_binary()` [diff.py:1582-1586]() by adjusting objdump address ranges

The base shift is applied to objdump's `--start-address` and `--stop-address` flags for the base binary, causing it to disassemble a different region than the current binary.

**Sources:** [diff.py:271-280](), [diff.py:1065-1100](), [diff.py:1560-1592]()

---

## Summary

The advanced features of asm-differ provide powerful capabilities for specialized workflows:

- **Watch mode** enables iterative development with automatic updates
- **Multiple output formats** support both interactive use and tool integration
- **Tab completion** accelerates command-line workflows
- **Algorithm selection** allows tuning diff quality vs. readability
- **Compression options** help focus on relevant changes in large functions
- **Diff modes** provide different views for tracking progress
- **Base shift** handles misaligned binary layouts

These features build upon the core diffing engine to create a flexible tool suitable for various decompilation workflows. For implementation details about specific features, refer to the linked subsection pages.

**Sources:** [diff.py:1-640](), [README.md:1-58]()

---

# Page: Watch Mode

# Watch Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff.py](diff.py)
- [poetry.lock](poetry.lock)

</details>



## Purpose and Scope

This page documents watch mode functionality in asm-differ, which enables continuous monitoring of source and object files to automatically re-run diffs when changes are detected. Watch mode creates a long-running process that integrates filesystem monitoring, automatic builds, debounced updates, and persistent pager display.

For information about basic diff execution without watch mode, see [Main Execution Pipeline](#3.1). For configuration of build commands used with watch mode, see [Project Settings (diff_settings.py)](#5.1).

---

## Overview

Watch mode transforms asm-differ from a one-shot comparison tool into a continuous development aid. When enabled, the tool monitors the filesystem for changes to source or object files, automatically rebuilds targets when using the `--make` flag, re-runs the diff, and updates a persistent `less` pager with new results. This workflow is particularly valuable during active decompilation work where frequent recompilation and comparison is needed.

Sources: [diff.py:282-288](), [README.md:20]()

---

## Activation and Basic Usage

### Command-Line Flags

Watch mode is activated using the `-w` or `--watch` flag:

```bash
./diff.py -w function_name
```

Watch mode is commonly combined with the `-m` or `--make` flag for automatic rebuilding:

```bash
./diff.py -mw function_name
```

Additional flags control watch mode behavior:

| Flag | Purpose |
|------|---------|
| `-w`, `--watch` | Enable watch mode with filesystem monitoring |
| `-m`, `--make` | Automatically run make before each diff |
| `-y`, `--yes` | Skip confirmation prompts (useful with watch mode) |
| `--no-pager` | Incompatible with watch mode; will cause failure |

Sources: [diff.py:282-296](), [diff.py:357-361]()

---

## Execution Mode State Machine

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: "User invokes diff.py"
    ParseArgs --> CheckWatchFlag: "args parsed into Config"
    
    CheckWatchFlag --> OneShotMode: "args.watch == False"
    CheckWatchFlag --> WatchMode: "args.watch == True"
    
    state OneShotMode {
        [*] --> RunObjdump: "run_objdump()"
        RunObjdump --> ProcessAsm: "process()"
        ProcessAsm --> DoDiff: "do_diff()"
        DoDiff --> Format: "formatter.table()"
        Format --> Output: "Display.print() or stdout"
        Output --> [*]
    }
    
    state WatchMode {
        [*] --> InitDisplay: "Display.__init__()"
        InitDisplay --> InitWatchdog: "Setup watchdog.Observer"
        InitWatchdog --> FirstRun: "Initial diff"
        FirstRun --> ShowInPager: "Display.print_less()"
        ShowInPager --> MonitorFiles: "watchdog monitors filesystem"
        MonitorFiles --> FileChanged: "Event detected"
        FileChanged --> Debounce: "Queue event + delay"
        Debounce --> MaybeRebuild: "Check args.make"
        MaybeRebuild --> RerunDiff: "run_objdump() + process()"
        RerunDiff --> UpdatePager: "Display.print_less()"
        UpdatePager --> MonitorFiles
        MonitorFiles --> UserQuit: "User exits less"
        UserQuit --> [*]
    }
    
    OneShotMode --> [*]
```

Sources: [diff.py:282-296]()

---

## Filesystem Monitoring with Watchdog

### Watchdog Library Integration

Watch mode uses the `watchdog` library to monitor filesystem events. The `watchdog.observers.Observer` class provides cross-platform filesystem monitoring through operating system APIs (inotify on Linux, FSEvents on macOS, ReadDirectoryChangesW on Windows).

```mermaid
graph TB
    subgraph "Filesystem Monitoring System"
        Observer["watchdog.observers.Observer"]
        EventHandler["Custom EventHandler"]
        FileSystem["File System<br/>(OS kernel)"]
        SourceDirs["source_directories<br/>(from ProjectSettings)"]
        EventQueue["threading.Queue<br/>(event queue)"]
    end
    
    subgraph "Main Thread"
        MainLoop["Main Watch Loop"]
        Debouncer["Debounce Logic<br/>(DEBOUNCE_DELAY)"]
        DiffRunner["run_objdump()<br/>+ do_diff()"]
        DisplayUpdate["Display.print_less()"]
    end
    
    SourceDirs -->|"observe paths"| Observer
    Observer -->|"monitors"| FileSystem
    FileSystem -->|"file events"| Observer
    Observer -->|"triggers"| EventHandler
    EventHandler -->|"puts event"| EventQueue
    
    MainLoop -->|"polls"| EventQueue
    EventQueue -->|"event data"| Debouncer
    Debouncer -->|"after delay"| DiffRunner
    DiffRunner -->|"new output"| DisplayUpdate
```

### Event Filtering

The event handler monitors files matching configured extensions. By default, it watches for changes to source files with extensions defined in `ProjectSettings.source_extensions`:

- `.c`, `.h` - C source and headers
- `.cpp`, `.hpp` - C++ source and headers  
- `.s` - Assembly source

The monitoring also includes object files (`.o`) in the build directory when relevant.

Sources: [diff.py:432](), [diff.py:515-517](), [poetry.lock:245-285]()

---

## Debouncing Mechanism

### DEBOUNCE_DELAY Constant

Watch mode implements debouncing to prevent excessive re-runs when multiple filesystem events occur in rapid succession (e.g., when an editor saves multiple files or a build system generates multiple outputs).

```python
DEBOUNCE_DELAY: float = 0.1  # 100 milliseconds
```

### Debouncing Algorithm

```mermaid
sequenceDiagram
    participant FS as "File System"
    participant WD as "Watchdog Handler"
    participant Q as "Event Queue"
    participant ML as "Main Loop"
    participant T as "Timer"
    
    FS->>WD: "file modified (t=0ms)"
    WD->>Q: "queue event"
    FS->>WD: "file modified (t=20ms)"
    WD->>Q: "queue event"
    FS->>WD: "file modified (t=45ms)"
    WD->>Q: "queue event"
    
    ML->>Q: "dequeue all events"
    ML->>T: "start timer (100ms)"
    
    Note over ML,T: "Wait for DEBOUNCE_DELAY"
    
    FS->>WD: "file modified (t=80ms)"
    WD->>Q: "queue event"
    ML->>T: "reset timer (100ms)"
    
    Note over ML,T: "Timer expires at t=180ms"
    
    T->>ML: "timer expired"
    ML->>ML: "run_make() if --make"
    ML->>ML: "run_objdump() + process()"
    ML->>ML: "do_diff()"
    ML->>ML: "Display.print_less()"
```

The debouncing ensures that:
1. Multiple rapid changes trigger only one diff re-run
2. The delay is short enough for responsive feedback (100ms)
3. Resource usage is minimized during active editing or building

Sources: [diff.py:640]()

---

## Display Class and Pager Management

### Display Class Responsibilities

The `Display` class manages output in watch mode through a persistent `less` pager process. This allows:
- Continuous viewing of diff results without terminal scrolling
- Navigation through large diffs using `less` commands
- Automatic updates when new diff results are available

### LESS_CMD Configuration

```python
LESS_CMD: List[str] = ["less", "-SRic", "-+F", "-+X", "-#6"]
```

Flag meanings:
- `-S`: Truncate long lines instead of wrapping (preserves column alignment)
- `-R`: Interpret ANSI color escape sequences
- `-i`: Case-insensitive search
- `-c`: Redraw from top (improves update behavior)
- `-+F`: Disable follow mode by default
- `-+X`: Disable terminal initialization (keeps output after exit)
- `-#6`: Horizontal scroll by 6 characters with arrow keys

### Display Update Flow

```mermaid
graph TB
    subgraph "Display Class"
        PrintLess["print_less()"]
        Subprocess["subprocess.Popen"]
        LessProcess["less process<br/>(persistent)"]
        Stdin["stdin pipe"]
    end
    
    subgraph "Formatter Output"
        Formatter["Formatter.table()"]
        Output["Formatted string<br/>(ANSI/Plain)"]
    end
    
    subgraph "User Interaction"
        Terminal["Terminal"]
        User["User commands<br/>(j/k, /, G, q)"]
    end
    
    Formatter -->|"generates"| Output
    Output -->|"passed to"| PrintLess
    PrintLess -->|"writes to"| Stdin
    Stdin -->|"pipes to"| LessProcess
    LessProcess -->|"displays in"| Terminal
    User -->|"interacts with"| LessProcess
    
    PrintLess -->|"on file change"| Stdin
    
    note1["Note: less process<br/>persists across updates"]
```

The `Display` class maintains the `less` subprocess across multiple diff updates, allowing the user to maintain their position and context while new results stream in.

Sources: [diff.py:638]()

---

## Automatic Make Integration

### Build Command Execution

When the `--make` flag is combined with `--watch`, the tool automatically invokes the configured build command before each diff re-run. This ensures that object files are always up-to-date with source changes.

### Build Command Configuration

The build command is specified in `diff_settings.py`:

```python
# In diff_settings.py
config = {
    "make_command": ["make", "TARGET=debug"],  # Custom make invocation
    # Or use legacy format:
    "makeflags": ["-j4", "VERBOSE=1"],  # Converted to: make -j4 VERBOSE=1
}
```

### Build Error Handling

```mermaid
sequenceDiagram
    participant WL as "Watch Loop"
    participant Make as "run_make()"
    participant Subprocess as "subprocess.check_call"
    participant Display as "Display.print_less()"
    
    WL->>Make: "File changed, rebuild"
    Make->>Subprocess: "project.build_command + [target]"
    
    alt "Build succeeds"
        Subprocess-->>Make: "exit code 0"
        Make-->>WL: "success"
        WL->>WL: "run_objdump()"
        WL->>WL: "do_diff()"
        WL->>Display: "Show new diff"
    else "Build fails"
        Subprocess-->>Make: "CalledProcessError"
        Make-->>WL: "exception"
        WL->>Display: "Show error message"
        WL->>WL: "Continue watching"
    end
```

When a build fails, watch mode continues running, allowing the user to fix errors and save again without restarting the tool.

Sources: [diff.py:219-222](), [diff.py:1103-1104](), [diff.py:511-513]()

---

## Three-Way Diff Modes in Watch Mode

Watch mode enables special three-way diff modes that show comparisons across three versions of the assembly. These modes are only available when `--watch` is enabled.

### Available Three-Way Modes

| Flag | Mode | Columns Displayed |
|------|------|-------------------|
| `-3` or `--threeway=prev` | `THREEWAY_PREV` | Base (target), Current, Previous (before last rebuild) |
| `-b` or `--threeway=base` | `THREEWAY_BASE` | Base (target), Current, Original (at startup) |

### Three-Way Mode State Management

```mermaid
stateDiagram-v2
    [*] --> Startup: "diff.py -w -3 function"
    
    state "Watch Loop" as Loop {
        Startup --> CaptureBase: "First diff run"
        CaptureBase --> StorePrevious: "Store as 'base' or 'previous'"
        StorePrevious --> WaitChange: "Monitor filesystem"
        
        WaitChange --> FileModified: "File change event"
        FileModified --> BuildAndDiff: "run_make() + do_diff()"
        
        state BuildAndDiff {
            [*] --> SaveOld: "Copy current to previous"
            SaveOld --> RunNew: "Generate new current"
            RunNew --> ThreeWayAlign: "align_diffs(base, current, previous)"
        }
        
        BuildAndDiff --> DisplayThree: "Show 3-column output"
        DisplayThree --> WaitChange
    }
    
    Loop --> [*]: "User quits"
```

### Mode-Specific Behavior

**THREEWAY_PREV Mode** (`-3`):
- Tracks assembly output before each rebuild
- Useful for seeing incremental changes between successive edits
- "Previous" column shows what the code looked like before the last file save

**THREEWAY_BASE Mode** (`-b`):
- Maintains the original assembly from when `diff.py` started
- Useful for tracking total progress over a work session
- "Original" column remains static throughout watch mode

Sources: [diff.py:313-330]()

---

## Thread Safety and Async Considerations

### Queue-Based Communication

Watch mode uses Python's `queue.Queue` for thread-safe communication between the watchdog event handler thread and the main diff loop thread:

```mermaid
graph LR
    subgraph "Watchdog Thread"
        Handler["Event Handler<br/>(on_modified)"]
        Put["queue.put()"]
    end
    
    subgraph "Main Thread"
        Get["queue.get()"]
        Process["Process Event<br/>+ Debounce"]
        Diff["Run Diff Pipeline"]
    end
    
    Handler -->|"file event"| Put
    Put -->|"thread-safe"| Queue["queue.Queue"]
    Queue -->|"thread-safe"| Get
    Get --> Process
    Process --> Diff
```

The queue ensures that filesystem events detected by watchdog's background thread are safely communicated to the main thread that performs diff operations.

Sources: [diff.py:415](), [diff.py:420]()

---

## Limitations and Considerations

### Incompatibilities

Watch mode has specific incompatibility constraints:

| Feature | Compatibility | Reason |
|---------|--------------|--------|
| `--no-pager` | ❌ Incompatible | Watch mode requires persistent pager for updates |
| `--format=html` | ❌ Incompatible | HTML output implies `--no-pager` |
| `--format=json` | ❌ Incompatible | JSON output implies `--no-pager` |
| `--format=plain` | ⚠️ Limited | Works but loses ANSI color benefits |
| `-o` (diff obj) | ✅ Compatible | Recommended with `-m` |
| `-e` (diff elf) | ✅ Compatible | Works with symbol-based monitoring |

### Performance Considerations

**Debounce Delay Trade-offs**:
- Current value: 100ms (`DEBOUNCE_DELAY = 0.1`)
- Shorter delay: More responsive but higher CPU usage during rapid changes
- Longer delay: More efficient but less responsive feedback

**File Monitoring Overhead**:
- Watchdog uses OS-native APIs (low overhead)
- Event handler must process all filesystem events in monitored directories
- Large source trees may generate many irrelevant events

### User Experience Notes

**Terminal Behavior**:
- The `less` pager captures keyboard input; `q` exits watch mode entirely
- Some terminal emulators may have issues with persistent subprocess output
- ANSI color support required for optimal display (`--format=color`)

**Build Integration**:
- Failed builds don't stop watch mode; it continues monitoring
- Build output is typically not displayed; errors may be silent
- Consider checking build logs separately for detailed error diagnosis

Sources: [diff.py:357-368](), [diff.py:640]()

---

## Example Workflows

### Basic Watch Mode

```bash
# Watch for changes and re-run diff automatically
./diff.py -w my_function
```

### Watch with Automatic Rebuild

```bash
# Most common workflow: watch, rebuild on change, compare object files
./diff.py -mwo my_function
```

### Three-Way Progressive Monitoring

```bash
# Track incremental changes during active development
./diff.py -mwo -3 my_function
```

### Watch with Source Display

```bash
# See source code alongside assembly during development
./diff.py -mwoc my_function
```

Sources: [README.md:20](), [diff.py:282-330]()

---

# Page: HTML Output Generation

# HTML Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff-stylesheet.css](diff-stylesheet.css)
- [diff.py](diff.py)

</details>



This page describes how to generate HTML-formatted diff output and explains the implementation of the `HtmlFormatter` class and its associated CSS styling system.

For information about other output formats (plain text, ANSI color, JSON), see the Output and Formatting System section [3.6](#3.6). For details about the command-line interface that enables HTML output, see [4](#4).

---

## Overview

The HTML output generation system produces side-by-side assembly comparisons as self-contained HTML tables with syntax highlighting. This format is useful for:

- Embedding diff results in web pages or documentation
- Archiving comparison results with preserved formatting
- Viewing diffs in browsers without terminal emulation
- Sharing diff results with team members who may not have the tool installed

The HTML output uses the `HtmlFormatter` class to convert formatted text into HTML with CSS classes, which are styled by the `diff-stylesheet.css` file.

**Sources:** [diff.py:877-918](), [diff-stylesheet.css:1-68]()

---

## Generating HTML Output

To generate HTML output, use the `--format=html` command-line flag:

```bash
python3 diff.py --format=html function_name > output.html
```

Key behaviors when using HTML format:
- Automatically implies `--no-pager` (output goes to stdout)
- Output is a standalone HTML table element
- Requires linking to `diff-stylesheet.css` for proper styling
- HTML entities are automatically escaped for safety

**Example workflow:**

```bash
# Generate HTML output
python3 diff.py --format=html myFunction > diff.html

# Create complete HTML document
cat <<EOF > complete.html
<!DOCTYPE html>
<html>
<head>
    <link rel="stylesheet" href="diff-stylesheet.css">
</head>
<body>
$(cat diff.html)
</body>
</html>
EOF
```

**Sources:** [diff.py:364-368](), [diff.py:540-541]()

---

## HtmlFormatter Implementation

The `HtmlFormatter` class implements the abstract `Formatter` interface and is responsible for converting `Text` objects (with format annotations) into HTML strings with appropriate CSS classes.

```mermaid
graph TB
    Text["Text objects<br/>(segments with Format)"]
    HtmlFormatter["HtmlFormatter"]
    HTML["HTML string<br/>(with CSS classes)"]
    
    Text -->|"apply_format(chunk, f)"| HtmlFormatter
    HtmlFormatter -->|"&lt;span class='...'&gt;...&lt;/span&gt;"| HTML
    
    TableData["TableData<br/>(headers, lines, scores)"]
    TableData -->|"table(data)"| HtmlFormatter
    HtmlFormatter -->|"&lt;table class='diff'&gt;...&lt;/table&gt;"| HTMLTable["HTML table"]
```

### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `apply_format(chunk, f)` | Convert a text chunk with format annotation to HTML | `str` |
| `table(data)` | Convert TableData to complete HTML table structure | `str` |

The `HtmlFormatter` class has one configuration attribute:

- `rotation_formats: int = 9` - Number of rotation color classes available (rotation-0 through rotation-8)

**Sources:** [diff.py:877-918](), [diff.py:765-777]()

---

## Format Annotation System

The HTML formatter processes two types of format annotations:

### BasicFormat Enumeration

`BasicFormat` defines semantic formatting types for assembly elements:

| BasicFormat Value | CSS Class | Purpose |
|-------------------|-----------|---------|
| `NONE` | (no class) | Unformatted text |
| `IMMEDIATE` | `immediate` | Immediate values |
| `STACK` | `stack` | Stack references |
| `REGISTER` | `register` | Register names |
| `REGISTER_CATEGORY` | `register-category` | Register category indicators |
| `DELAY_SLOT` | `delay-slot` | Delay slot instructions |
| `DIFF_CHANGE` | `diff-change` | Changed lines in diff |
| `DIFF_ADD` | `diff-add` | Added lines |
| `DIFF_REMOVE` | `diff-remove` | Removed lines |
| `SOURCE_FILENAME` | `source-filename` | Source file names |
| `SOURCE_FUNCTION` | `source-function` | Function names in source |
| `SOURCE_LINE_NUM` | `source-line-num` | Line numbers |
| `SOURCE_OTHER` | `source-other` | Other source metadata |

### RotationFormat

`RotationFormat` is used for symbols and labels that need distinct coloring:

```python
@dataclass(frozen=True)
class RotationFormat:
    group: str    # Category (e.g., "register", "symbol")
    index: int    # Rotation index for color selection
    key: str      # The actual symbol value
```

The HTML formatter maps rotation indices to CSS classes `rotation-0` through `rotation-8` using modulo arithmetic.

**Sources:** [diff.py:645-669](), [diff.py:881-894]()

---

## HTML Generation Process

```mermaid
sequenceDiagram
    participant Config as "Config"
    participant Main as "main()"
    participant HtmlFormatter as "HtmlFormatter"
    participant Display as "Display"
    
    Config->>Main: format='html'
    Main->>HtmlFormatter: create instance
    Note over HtmlFormatter: column_width not used<br/>for HTML output
    
    Main->>HtmlFormatter: table(TableData)
    
    loop For each row
        HtmlFormatter->>HtmlFormatter: outputline_texts(line)
        loop For each cell text
            HtmlFormatter->>HtmlFormatter: apply(text)
            loop For each segment
                HtmlFormatter->>HtmlFormatter: apply_format(chunk, format)
                Note over HtmlFormatter: Escape HTML entities<br/>Wrap in span with CSS class
            end
        end
        HtmlFormatter->>HtmlFormatter: Add to table row
    end
    
    HtmlFormatter-->>Main: Complete HTML table string
    Main->>Display: write to stdout (no pager)
```

### apply_format Method Implementation

The `apply_format` method [diff.py:881-894]() performs three key operations:

1. **HTML Escaping**: Uses `html.escape(chunk)` to convert special characters (`<`, `>`, `&`, etc.)

2. **Format Type Handling**:
   - For `BasicFormat`: Converts enum name to kebab-case CSS class (e.g., `DIFF_CHANGE` → `diff-change`)
   - For `RotationFormat`: Uses `rotation-{index % 9}` class and adds `data-rotation` attribute

3. **HTML Generation**: Wraps text in `<span>` element with appropriate class and attributes

Example transformation:
```
Input:  ("lw", BasicFormat.REGISTER)
Output: "<span class='register'>lw</span>"

Input:  ("mySymbol", RotationFormat(group="symbol", index=5, key="mySymbol"))
Output: "<span class='rotation-5' data-rotation='symbol;mySymbol'>mySymbol</span>"
```

**Sources:** [diff.py:881-894]()

---

## HTML Table Structure

The `table` method [diff.py:896-917]() generates a structured HTML table:

```html
<table class='diff'>
  <thead>
    <tr>
      <th><!-- Base column header --></th>
      <th><!-- Current column header --></th>
      <th><!-- Previous column header (if applicable) --></th>
    </tr>
  </thead>
  <tbody>
    <tr><!-- or <tr class='data-ref'> for data references -->
      <td><!-- Base assembly cell --></td>
      <td><!-- Current assembly cell --></td>
      <td><!-- Previous assembly cell (if applicable) --></td>
    </tr>
    <!-- More rows... -->
  </tbody>
</table>
```

### Data Reference Highlighting

Lines marked as data references (e.g., rodata → text references) are rendered with `class='data-ref'` on the `<tr>` element, which applies special styling via CSS.

**Sources:** [diff.py:896-917]()

---

## CSS Styling System

The `diff-stylesheet.css` file defines all visual styling for HTML output. It must be included in the HTML document that contains the diff table.

### Table and Structure Styles

```css
table.diff {
    border: none;
    font-family: Monospace;
    white-space: pre;
}
tr.data-ref {
    background-color: gray;
}
```

### Format-Specific Styles

| CSS Class | Color | Used For |
|-----------|-------|----------|
| `.immediate` | lightblue | Immediate values |
| `.stack` | yellow | Stack references |
| `.register` | yellow | Registers |
| `.delay-slot` | gray (bold) | MIPS/other delay slots |
| `.diff-change` | lightblue | Modified instructions |
| `.diff-add` | green | Added lines |
| `.diff-remove` | red | Removed lines |
| `.source-filename` | (bold) | Source filenames |
| `.source-function` | (bold + underline) | Function names |
| `.source-other` | (italic) | Other source info |

### Rotation Color Palette

The stylesheet defines 9 rotation colors for distinguishing symbols:

| Class | Color |
|-------|-------|
| `.rotation-0` | magenta |
| `.rotation-1` | cyan |
| `.rotation-2` | green |
| `.rotation-3` | red |
| `.rotation-4` | yellow |
| `.rotation-5` | pink |
| `.rotation-6` | blue |
| `.rotation-7` | lime |
| `.rotation-8` | gray |

These colors cycle as symbols are encountered, providing visual distinction without semantic meaning (unlike diff colors).

**Sources:** [diff-stylesheet.css:1-68]()

---

## Comparison with Other Formatters

```mermaid
graph TB
    subgraph Formatter["Formatter Hierarchy"]
        Base["Formatter (ABC)"]
        Plain["PlainFormatter"]
        Ansi["AnsiFormatter"]
        Html["HtmlFormatter"]
        Json["JsonFormatter"]
    end
    
    Base -.->|implements| Plain
    Base -.->|implements| Ansi
    Base -.->|implements| Html
    Base -.->|implements| Json
    
    Plain -->|"No formatting"| PlainOut["Plain text output"]
    Ansi -->|"ANSI escape codes"| AnsiOut["Colored terminal"]
    Html -->|"HTML + CSS classes"| HtmlOut["Browser-viewable"]
    Json -->|"Structured data"| JsonOut["Machine-readable"]
```

| Formatter | Output Format | Pager | Primary Use Case |
|-----------|---------------|-------|------------------|
| `PlainFormatter` | Plain text | Yes | Simple text output, piping |
| `AnsiFormatter` | ANSI escape codes | Yes | Interactive terminal viewing |
| `HtmlFormatter` | HTML table | No | Web embedding, archival |
| `JsonFormatter` | JSON | No | Programmatic processing |

### HtmlFormatter Characteristics

**Advantages:**
- Preserves all formatting without terminal dependencies
- Portable across systems and browsers
- Archival format with visual fidelity
- Can be embedded in documentation

**Limitations:**
- Requires external CSS file for styling
- No interactive features (unlike terminal with pager)
- Larger file size than plain text
- Not suitable for direct viewing in terminals

**Sources:** [diff.py:784-918](), [diff.py:532-545]()

---

## Integration Points

The HTML formatter integrates with the broader asm-differ system at several points:

```mermaid
graph LR
    CLI["Command-line<br/>--format=html"]
    Config["create_config()"]
    HtmlFormatter["HtmlFormatter<br/>instance"]
    DoDiff["do_diff()"]
    AlignDiffs["align_diffs()"]
    TableData["TableData"]
    Output["HTML output"]
    
    CLI --> Config
    Config -->|"formatter = HtmlFormatter()"| HtmlFormatter
    DoDiff --> AlignDiffs
    AlignDiffs -->|creates| TableData
    TableData --> HtmlFormatter
    HtmlFormatter -->|"table(data)"| Output
```

### Configuration

When `--format=html` is specified, the configuration system creates an `HtmlFormatter` instance [diff.py:540-541]():

```python
elif args.format == "html":
    formatter = HtmlFormatter()
```

Note that `HtmlFormatter` does not use `column_width` (unlike `PlainFormatter` and `AnsiFormatter`), as HTML rendering handles layout dynamically.

### Output Handling

HTML format automatically sets `--no-pager` behavior since HTML is meant for file output or piping, not direct terminal viewing [diff.py:367]().

**Sources:** [diff.py:532-545](), [diff.py:364-368]()

---

## Data Attributes for JavaScript Integration

The `HtmlFormatter` adds `data-rotation` attributes to rotation-formatted spans [diff.py:890-891]():

```html
<span class='rotation-5' data-rotation="symbol;mySymbol">mySymbol</span>
```

This attribute contains:
- **Group**: The format group (e.g., "symbol", "register")
- **Key**: The actual symbol or register name

These attributes enable JavaScript-based interactivity (e.g., highlighting all instances of a symbol on hover), though asm-differ itself does not provide such JavaScript.

**Sources:** [diff.py:888-891]()

---

## Complete Example

Given this assembly comparison:

```
Base:     lw   $v0, 0x10($sp)
Current:  lw   $v1, 0x10($sp)
```

The HTML formatter would generate (simplified):

```html
<table class='diff'>
  <thead>
    <tr><th>Base</th><th>Current</th></tr>
  </thead>
  <tbody>
    <tr>
      <td>
        lw   
        <span class='register'>$v0</span>, 
        <span class='immediate'>0x10</span>(<span class='register'>$sp</span>)
      </td>
      <td>
        lw   
        <span class='diff-change'><span class='register'>$v1</span></span>, 
        <span class='immediate'>0x10</span>(<span class='register'>$sp</span>)
      </td>
    </tr>
  </tbody>
</table>
```

With `diff-stylesheet.css` linked, the browser renders:
- `$v0` and `$v1` in yellow (register class)
- `$v1` in lightblue (diff-change overlay)
- `0x10` in lightblue (immediate class)
- Monospace font for all text
- Side-by-side table layout

**Sources:** [diff.py:877-918](), [diff-stylesheet.css:1-68]()

---

# Page: Tab Completion Setup

# Tab Completion Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diff.py](diff.py)

</details>



This page explains how to enable and configure bash tab completion for asm-differ, which provides autocompletion for command-line options and symbol names from the linker map file.

For general command-line usage information, see [Command-Line Interface](#4). For project configuration options, see [Project Settings (diff_settings.py)](#5.1).

---

## Overview

The asm-differ tool supports optional bash tab completion through the `argcomplete` library. When enabled, pressing Tab in the shell will autocomplete:
- Command-line flags and options (e.g., `-m`, `--watch`)
- Function symbol names read from the configured mapfile

The completion system reads symbols directly from the linker map file at completion time, enabling dynamic symbol lookup without requiring a pre-generated symbol database.

Sources: [README.md:22-41](), [diff.py:2](), [diff.py:62-65]()

---

## Installation Requirements

### Install argcomplete

```bash
python3 -m pip install argcomplete
```

The argcomplete library is an optional dependency. If not installed, asm-differ will function normally but without tab completion support.

### Verification in Code

The import check at the script entry point determines whether tab completion features are available:

```python
try:
    import argcomplete
except ModuleNotFoundError:
    argcomplete = None  # type: ignore
```

If the import fails, the variable is set to `None`, and all completion-related code blocks are skipped via conditional checks.

Sources: [diff.py:62-65](), [diff.py:400-401]()

---

## System Architecture

### Completion Flow

```mermaid
flowchart TB
    User["User types:<br/>./diff.py func<Tab>"]
    Shell["Bash Shell"]
    ArgComplete["argcomplete library"]
    Parser["ArgumentParser"]
    Completer["complete_symbol function"]
    MapFile["Linker Map File<br/>(from diff_settings.py)"]
    Results["Completion Results"]
    
    User --> Shell
    Shell --> ArgComplete
    ArgComplete --> Parser
    Parser --> Completer
    Completer --> MapFile
    MapFile --> Completer
    Completer --> Results
    Results --> ArgComplete
    ArgComplete --> Shell
    Shell --> User
```

Sources: [diff.py:76-129](), [diff.py:400-401]()

### Code Components

```mermaid
graph LR
    subgraph "diff.py Entry Point"
        Comment["# PYTHON_ARGCOMPLETE_OK<br/>Line 2"]
        Import["argcomplete import<br/>Lines 62-65"]
        Parser["ArgumentParser setup<br/>Lines 67-398"]
    end
    
    subgraph "Completion Logic"
        StartArg["start argument<br/>Lines 71-74"]
        CompleterFunc["complete_symbol()<br/>Lines 78-127"]
        Attach["setattr completer<br/>Line 129"]
        Activate["autocomplete(parser)<br/>Line 401"]
    end
    
    subgraph "External Dependencies"
        ArgcompleteLib["argcomplete library"]
        MapFileConfig["diff_settings.py<br/>mapfile config"]
    end
    
    Comment --> ArgcompleteLib
    Import --> ArgcompleteLib
    Parser --> StartArg
    StartArg --> CompleterFunc
    CompleterFunc --> Attach
    Attach --> Activate
    CompleterFunc --> MapFileConfig
```

Sources: [diff.py:2](), [diff.py:62-65](), [diff.py:71-74](), [diff.py:78-127](), [diff.py:129](), [diff.py:401]()

---

## Shell Configuration

### Basic Setup

Add the following line to your `~/.bashrc`:

```bash
eval "$(register-python-argcomplete ./diff.py)"
```

This command registers the completion hook for the exact invocation path `./diff.py`. After adding this line, restart your shell or run:

```bash
source ~/.bashrc
```

### Alternative Setup (Manual Registration)

If the `eval` approach doesn't work, manually register the completion:

1. Run the registration command:
   ```bash
   register-python-argcomplete ./diff.py
   ```

2. Copy the output (which will be a `complete` command)

3. Paste the output into your `~/.bashrc`

4. Restart the shell

Sources: [README.md:26-32]()

---

## Implementation Details

### The PYTHON_ARGCOMPLETE_OK Marker

Line 2 of `diff.py` contains a special comment:

```python
# PYTHON_ARGCOMPLETE_OK
```

This marker signals to argcomplete that the script supports completion. The library scans for this comment when determining whether to enable completion features.

Sources: [diff.py:2]()

### Symbol Completion Function

The `complete_symbol` function provides intelligent symbol name completion:

```mermaid
flowchart TD
    Start["complete_symbol() called"]
    CheckPrefix{"prefix starts<br/>with '-'?"}
    LoadConfig["Load diff_settings config"]
    GetMapfile{"mapfile<br/>configured?"}
    OpenFile["Open mapfile with mmap"]
    Search["Search for ' {prefix}' pattern"]
    Extract["Extract symbol names"]
    Return["Return completion list"]
    EmptyList["Return []"]
    
    Start --> CheckPrefix
    CheckPrefix -->|Yes| EmptyList
    CheckPrefix -->|No| LoadConfig
    LoadConfig --> GetMapfile
    GetMapfile -->|No| EmptyList
    GetMapfile -->|Yes| OpenFile
    OpenFile --> Search
    Search --> Extract
    Extract --> Return
```

Sources: [diff.py:78-127]()

### Key Implementation Details

| Aspect | Implementation | Lines |
|--------|---------------|-------|
| **Pattern Matching** | Searches for symbols prefixed with a space character: `f" {prefix}"` | [diff.py:105]() |
| **File Access** | Uses `mmap` for efficient large file scanning | [diff.py:101-103]() |
| **Encoding** | Uses `MAPFILE_ENCODING` (UTF-8) with replace error handler | [diff.py:36-40](), [diff.py:91-98]() |
| **Symbol Boundaries** | Symbols delimited by space or newline characters | [diff.py:110-126]() |
| **Performance** | Processes file as bytes, not decoded text, for speed | [diff.py:96-98]() |

Sources: [diff.py:78-127]()

### Attachment to Argument Parser

The completion function is attached to the `start` argument, which expects a function name or address:

```python
start_argument = parser.add_argument(
    "start",
    help="Function name or address to start diffing from.",
)

if argcomplete:
    def complete_symbol(prefix: str, parsed_args: argparse.Namespace, **kwargs: object) -> List[str]:
        # ... implementation ...
        return completes

    setattr(start_argument, "completer", complete_symbol)
```

This attachment tells argcomplete to call `complete_symbol` when the user attempts to complete the first positional argument.

Sources: [diff.py:71-74](), [diff.py:78-129]()

### Activation

At the end of argument parser setup, argcomplete is activated:

```python
if argcomplete:
    argcomplete.autocomplete(parser)
```

This call must occur after all arguments are defined but before `parse_args()` is called. The function intercepts shell completion requests and returns results before normal argument parsing occurs.

Sources: [diff.py:400-401]()

---

## Verification

### Check Completion Registration

After configuring your shell, verify the setup with:

```bash
complete | grep ./diff.py
```

Expected output:

```bash
complete -o bashdefault -o default -o nospace -F _python_argcomplete ./diff.py
```

This indicates bash is correctly routing completion requests for `./diff.py` to the `_python_argcomplete` function.

### Test Completion

With the setup complete, test symbol completion:

1. Navigate to a directory with a `diff_settings.py` file that configures a `mapfile`
2. Type: `./diff.py func<Tab>`
3. Symbols starting with "func" from the map file should appear

Sources: [README.md:34-38]()

---

## Troubleshooting

### Enable Debug Output

Argcomplete can output diagnostic information during completion:

```bash
export _ARC_DEBUG=
```

With this environment variable set, completion attempts will display error messages that are normally suppressed. This is useful for diagnosing:
- Import errors
- Configuration file issues
- Mapfile access problems

To disable debug output:

```bash
unset _ARC_DEBUG
# or restart the terminal
```

Sources: [README.md:40]()

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **No completion at all** | argcomplete not installed | Run `python3 -m pip install argcomplete` |
| **Options complete but not symbols** | No mapfile configured | Add `mapfile` setting to `diff_settings.py` |
| **Wrong symbols shown** | Wrong mapfile path | Verify `mapfile` path in `diff_settings.py` |
| **"complete" check shows nothing** | Shell not configured | Add registration to `.bashrc` and restart shell |
| **Permission errors during completion** | Mapfile not readable | Check file permissions on the mapfile |

### Performance Considerations

Symbol completion performs a linear scan of the mapfile using `mmap` for efficiency. Large mapfiles (>100MB) may cause noticeable completion delays. The search algorithm:

1. Assumes ASCII or UTF-8 encoding (self-synchronizing)
2. Searches for space-prefixed symbols to reduce false matches
3. Stops at symbol boundaries (space or newline)

Sources: [diff.py:92-98](), [diff.py:100-126]()

---

## Integration with Project Configuration

The completion system integrates with project settings to access the mapfile path:

```mermaid
flowchart LR
    DiffSettings["diff_settings.py"]
    ApplyFunc["apply() function"]
    Config["config dict"]
    Mapfile["mapfile path"]
    CompleteSymbol["complete_symbol()"]
    
    DiffSettings --> ApplyFunc
    ApplyFunc --> Config
    Config --> Mapfile
    Mapfile --> CompleteSymbol
```

The `complete_symbol` function calls `diff_settings.apply(config, parsed_args)` to retrieve configuration including the mapfile path, ensuring completion uses the same mapfile as the diff operation would use.

Sources: [diff.py:85-87]()

---

## API Reference

### complete_symbol Function

**Location**: [diff.py:78-127]()

**Signature**:
```python
def complete_symbol(
    prefix: str,
    parsed_args: argparse.Namespace,
    **kwargs: object
) -> List[str]
```

**Parameters**:
- `prefix`: The partial symbol name the user has typed
- `parsed_args`: Parsed command-line arguments (used to get project config)
- `**kwargs`: Additional arguments from argcomplete (unused)

**Returns**:
- List of matching symbol names from the mapfile

**Behavior**:
- Returns empty list if `prefix` starts with `-` (to avoid slow mapfile scan for option flags)
- Returns empty list if no mapfile is configured
- Searches for symbols prefixed with a space in the mapfile
- Returns all matching symbols (may be multiple if symbol appears in multiple sections)

**Encoding Details**:
- Uses `MAPFILE_ENCODING` constant (`"UTF-8"`)
- Processes file as bytes for performance
- Assumes encoding is self-synchronizing (true for ASCII and UTF-8)

Sources: [diff.py:78-127](), [diff.py:36-40]()

---

# Page: Architecture-Specific Details

# Architecture-Specific Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)
- [test.py](test.py)

</details>



This page provides detailed technical information about how asm-differ handles each supported processor architecture. It covers the architecture-specific processing pipeline, relocation handling, normalization rules, and special features for MIPS, PowerPC, AArch64, ARM32, x86, SH2/SH4, and m68k.

For general information about the overall architecture support system design, see [Core Architecture](#3). For configuration of architecture-specific settings in `diff_settings.py`, see [Project Settings](#5.1).

## Overview

asm-differ supports multiple processor architectures through a plugin-style system where each architecture implements its own processor class and settings. The system handles architecture-specific assembly syntax, relocation types, branch detection, and normalization rules.

**Supported Architectures:**
- MIPS (32-bit and 64-bit)
- PowerPC (PPC)
- AArch64 (ARM 64-bit)
- ARM32
- x86 (16-bit and 32-bit)
- SH2 and SH4 (SuperH)
- m68k (Motorola 68000)

Sources: [diff.py:68-68](), [diff.py:624-628]()

## Architecture Support Framework

### Base Components

The architecture support system consists of three main components that work together:

```mermaid
graph TB
    getArch["get_arch(arch_str)<br/>Factory Function"]
    ArchSettings["ArchSettings<br/>Dataclass"]
    AsmProcessor["AsmProcessor<br/>Base Class"]
    
    subgraph "Architecture-Specific Implementations"
        ProcMIPS["AsmProcessorMIPS"]
        ProcPPC["AsmProcessorPPC"]
        ProcAArch64["AsmProcessorAArch64"]
        ProcARM32["AsmProcessorARM32"]
        ProcX86["AsmProcessorX86"]
        ProcSH2["AsmProcessorSH2"]
        ProcM68k["AsmProcessorM68k"]
    end
    
    getArch -->|"returns"| ArchSettings
    ArchSettings -->|"references proc"| AsmProcessor
    
    AsmProcessor <|-- ProcMIPS
    AsmProcessor <|-- ProcPPC
    AsmProcessor <|-- ProcAArch64
    AsmProcessor <|-- ProcARM32
    AsmProcessor <|-- ProcX86
    AsmProcessor <|-- ProcSH2
    AsmProcessor <|-- ProcM68k
```

Sources: [diff.py:624-628](), [diff.py:1595-1630](), [diff.py:2632-2650]()

### ArchSettings Dataclass

The `ArchSettings` dataclass defines architecture-specific configuration including regex patterns and instruction sets:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Architecture identifier (e.g., "mips", "ppc") |
| `re_int` | `Pattern[str]` | Regex for matching integer literals |
| `re_comment` | `Pattern[str]` | Regex for matching assembly comments |
| `re_reg` | `Pattern[str]` | Regex for matching register names |
| `re_sprel` | `Pattern[str]` | Regex for matching stack pointer relative addressing |
| `re_large_imm` | `Pattern[str]` | Regex for matching large immediate values |
| `re_imm` | `Pattern[str]` | Regex for matching immediate values |
| `re_reloc` | `Pattern[str]` | Regex for matching relocation lines from objdump |
| `branch_instructions` | `Set[str]` | Set of branch/jump instruction mnemonics |
| `instructions_with_address_immediates` | `Set[str]` | Instructions that use address immediates |
| `arch_flags` | `List[str]` | Additional objdump flags for this architecture |
| `branch_likely_instructions` | `Set[str]` | Branch-likely instructions (MIPS) |
| `proc` | `Type[AsmProcessor]` | Reference to processor class |
| `big_endian` | `Optional[bool]` | Endianness indicator |
| `delay_slot_instructions` | `Set[str]` | Instructions with delay slots |

Sources: [diff.py:2632-2650]()

### AsmProcessor Base Class

The `AsmProcessor` base class defines the interface for architecture-specific processing:

**Key Methods:**

| Method | Purpose | When Called |
|--------|---------|-------------|
| `preprocess_objdump(objdump: str)` | Early normalization of objdump output | During `run_objdump()` before parsing |
| `pre_process(mnemonic, args, next_row, comment)` | Pre-parse instruction normalization | Before creating `Line` objects |
| `process_reloc(row, prev)` | Handle relocation annotations | When relocation line is encountered |
| `normalize(mnemonic, row)` | Apply architecture-specific normalization | Once per instruction line |
| `post_process(lines)` | Final processing after all lines parsed | After complete function parsed |
| `is_end_of_function(mnemonic, args)` | Detect function end | For `--stop-at-ret` feature |

Sources: [diff.py:1595-1630]()

### Processing Pipeline

```mermaid
sequenceDiagram
    participant objdump as objdump output
    participant preproc as preprocess_objdump
    participant parse as process function
    participant pre as pre_process
    participant reloc as process_reloc
    participant norm as normalize
    participant post as post_process
    participant lines as Line objects
    
    objdump->>preproc: Raw assembly text
    preproc->>parse: Normalized text
    
    loop For each line
        parse->>pre: mnemonic, args
        pre->>parse: Modified mnemonic, args
        
        alt Relocation line
            parse->>reloc: reloc line, prev line
            reloc->>parse: Modified line
        end
        
        parse->>norm: mnemonic, row
        norm->>parse: Normalized row
    end
    
    parse->>post: All Line objects
    post->>lines: Final processed lines
```

Sources: [diff.py:1595-1630](), [diff.py:1180-1208]()

## MIPS Architecture

### Overview

MIPS support includes both 32-bit and 64-bit variants with comprehensive relocation handling and branch delay slot detection.

**Architecture Identifier:** `"mips"`

**Processor Class:** `AsmProcessorMIPS`

Sources: [diff.py:1631-1683]()

### Relocation Types

The MIPS processor handles the following relocation types:

| Relocation Type | Format | Purpose |
|----------------|--------|---------|
| `R_MIPS_LO16` | `%lo(symbol)` | Low 16 bits of address |
| `R_MIPS_HI16` | `%hi(symbol)` | High 16 bits of address |
| `R_MIPS_26` | `symbol` | 26-bit function call target |
| `R_MIPS_PC16` | `symbol` | PC-relative 16-bit branch |
| `R_MIPS_GPREL16` | `%gp_rel(symbol)` | GP-relative addressing |
| `R_MIPS_GOT16` | `%got(symbol)` | Global Offset Table entry |
| `R_MIPS_CALL16` | `%call16(symbol)` | GOT entry for function call |
| `R_MIPS_LITERAL` | Special handling | Float literals (MWCC) |
| `R_MIPS_NONE` | Ignored | No-op relocation |
| `R_MIPS_JALR` | Ignored | Jump-and-link optimization hint |

Sources: [diff.py:1636-1676]()

### Branch Instructions

MIPS branch instructions are divided into two categories:

**Standard Branch Instructions:**
```
b, beq, bne, beqz, bnez, bgez, bgtz, blez, bltz, bc1t, bc1f
```

**Branch-Likely Instructions:**
```
beql, bnel, beqzl, bnezl, bgezl, bgtzl, blezl, bltzl, bc1tl, bc1fl
```

Branch-likely instructions have their delay slot marked differently when the branch is not taken.

Sources: [diff.py:2652-2678]()

### Function End Detection

MIPS functions are detected to end at `jr ra` instructions (jump register to return address). The processor tracks when it has seen `jr ra` and marks the following instruction (delay slot) as the true end.

Sources: [diff.py:1677-1683]()

### Special Handling

**MWCC Literal Relocations:** The MW CodeWarrior compiler (MWCC) emits `R_MIPS_LITERAL` relocations for float literals with a different structure than GCC. The processor removes redundant addends in these cases.

Sources: [diff.py:1667-1673]()

## PowerPC (PPC) Architecture

### Overview

PowerPC support includes handling of SDA21 (Small Data Area) relocations and various addressing modes.

**Architecture Identifier:** `"ppc"`

**Processor Class:** `AsmProcessorPPC`

Sources: [diff.py:1685-1786]()

### Pre-Processing

PPC requires significant pre-processing to normalize variations in assembly output:

```mermaid
graph LR
    Input["Raw PPC Assembly"]
    SDA21["SDA21 Normalization<br/>r2/r13 → r0"]
    RelBranch["REL24/REL14<br/>Branch Fixup"]
    BLComment["bl Comment<br/>Substitution"]
    Output["Normalized Assembly"]
    
    Input --> SDA21
    SDA21 --> RelBranch
    RelBranch --> BLComment
    BLComment --> Output
```

Sources: [diff.py:1686-1737]()

### SDA21 Relocation Handling

The `R_PPC_EMB_SDA21` relocation causes the linker to transform register `r0` into `r2` or `r13` for small data area access. The processor normalizes both forms to use `r0` for consistent diffing:

- `(r2)` → `(0)`
- `(r13)` → `(0)`
- `,r2,` → `,0,`
- `,r13,` → `,0,`

Additionally, `li` and `lis` pseudo-instructions with SDA21 relocations are converted to `addi` with a `0` base register.

Sources: [diff.py:1689-1708]()

### Relocation Types

| Relocation Type | Format | Purpose |
|----------------|--------|---------|
| `R_PPC_REL24` | `symbol` | 24-bit relative branch |
| `R_PPC_REL14` | `symbol` | 14-bit conditional branch |
| `R_PPC_ADDR16_HI` | `symbol@h` | High 16 bits |
| `R_PPC_ADDR16_HA` | `symbol@ha` | High-adjusted 16 bits |
| `R_PPC_ADDR16_LO` | `symbol@l` | Low 16 bits |
| `R_PPC_ADDR16` | `symbol` | 16-bit absolute address |
| `R_PPC_EMB_SDA21` | `symbol@sda21` | Small data area access |

Sources: [diff.py:1739-1783]()

### Branch Instructions

PowerPC branch instruction set:

```
b, ba, bl, bla, bc, bca, bcl, bcla, bcctr, bcctrl, bclr, bclrl,
beq, beqa, beql, beqla, beqctr, beqctrl, beqlr, beqlrl,
bne, bnea, bnel, bnela, bnectr, bnectrl, bnelr, bnelrl,
blt, blta, bltl, bltla, bltctr, bltctrl, bltlr, bltlrl,
ble, blea, blel, blela, blectr, blectrl, blelr, blelrl,
bgt, bgta, bgtl, bgtla, bgtctr, bgtctrl, bgtlr, bgtlrl,
bge, bgea, bgel, bgela, bgectr, bgectrl, bgelr, bgelrl
```

Sources: [diff.py:2707-2734]()

### Function End Detection

PPC functions end at `blr` (branch to link register) instructions.

Sources: [diff.py:1784-1786]()

## AArch64 Architecture

### Overview

AArch64 (ARM 64-bit) support focuses on normalizing GOT (Global Offset Table) access patterns.

**Architecture Identifier:** `"aarch64"`

**Processor Class:** `AsmProcessorAArch64`

Sources: [diff.py:1974-2022]()

### ADRP Pair Normalization

When `--ignore-addr-diffs` is enabled, the processor normalizes ADRP + LDR/ADD instruction pairs used for GOT access:

```mermaid
stateDiagram-v2
    [*] --> Scan
    Scan --> AdrpFound: adrp x0, <addr>
    AdrpFound --> RegisterTracked: Track register x0
    RegisterTracked --> PairComplete: ldr/add uses x0
    PairComplete --> [*]: Normalize both instructions
```

**Pattern Detection:**
1. When `adrp` instruction is seen, the destination register is tracked
2. When a subsequent `ldr` or `add` instruction uses the tracked register, the pair is recognized
3. Both instructions have their addresses normalized to `<ignore>`

Sources: [diff.py:1975-2021]()

### Example Normalization

**Original:**
```assembly
adrp  x0, 0x12340000
ldr   x1, [x0, #0x120]
```

**Normalized (with --ignore-addr-diffs):**
```assembly
adrp  x0, <ignore>
ldr   x1, [x0, #<imm>]
```

Sources: [diff.py:1992-2019]()

### Branch Instructions

AArch64 branch instruction set includes conditional and unconditional variants:

```
b, bl, br, blr, ret, cbz, cbnz, tbz, tbnz,
b.eq, b.ne, b.cs, b.cc, b.mi, b.pl, b.vs, b.vc,
b.hi, b.ls, b.ge, b.lt, b.gt, b.le, b.al
```

Sources: [diff.py:2707-2734]()

## ARM32 Architecture

### Overview

ARM32 support includes sophisticated jump table detection and data pool handling.

**Architecture Identifier:** `"arm32"`

**Processor Class:** `AsmProcessorARM32`

Sources: [diff.py:1808-1972]()

### Jump Table Processing

ARM32 uses a sophisticated algorithm to detect and process jump tables:

```mermaid
graph TB
    Start["Scan Assembly"]
    FindAdd["Find 'add pc, r<n>'"]
    FindCmp["Search Backwards<br/>for 'cmp r<n>, #<count>'"]
    CountEntries["Calculate Entry Count"]
    ProcessTable["Process Table Entries"]
    SplitWord["Split .word into<br/>Two .short Entries"]
    AddTarget["Add Branch Target<br/>Annotation"]
    
    Start --> FindAdd
    FindAdd --> FindCmp
    FindCmp --> CountEntries
    CountEntries --> ProcessTable
    ProcessTable --> SplitWord
    SplitWord --> AddTarget
```

Sources: [diff.py:1816-1893]()

### Jump Table Detection Algorithm

1. **Find Jump Table Start:** Look for `add pc, r<reg>` instruction
2. **Count Entries:** Search backwards for most recent `cmp r<reg>, #<value>` instruction
3. **Parse Entries:** Following the `add pc` instruction, parse `.word` and `.short` entries
4. **Normalize Format:** Convert all `.word` entries into two `.short` entries
5. **Calculate Targets:** Add branch target addresses as comments

**Entry Format:**
```assembly
; Original .word entry at address 0x44:
44:   00060032    .word   0x00060032

; Converted to .short entries:
44:   0032        .short  0x0032  ; 0x<target_addr>
46:   0006        .short  0x0006  ; 0x<target_addr>
```

Sources: [diff.py:1816-1893]()

### Data Pool Handling

ARM32 uses PC-relative `ldr` instructions to access data pools (literal pools). The processor:

1. **Detects Pool Loads:** Matches pattern `ldr r<n>, [pc, #<offset>]`
2. **Resolves Addresses:** Extracts target address from comment
3. **Post-Processes:** Adds data value and address to instruction display

**Pattern Matching:**
```
ldr r4, [pc, #56]    ; (4c <AddCoins+0x4c>)
```

Sources: [diff.py:1803-1806](), [diff.py:1951-1968]()

### Relocation Types

| Relocation Type | Handling | Notes |
|----------------|----------|-------|
| `R_ARM_V4BX` | Ignored | Converts `bx <reg>` to `mov pc,<reg>` |
| `R_ARM_ABS32` | Symbol reference | Special handling for code vs data |

Sources: [diff.py:1895-1917]()

### Normalization Features

**Data Pool Normalization:** When `--ignore-addr-diffs` is disabled, the processor still normalizes data pool loads by removing address information, keeping only the register and offset.

**Branch Normalization:** When `--ignore-addr-diffs` is enabled, `bl` (branch-and-link) instructions have their target addresses replaced with `<ignore>`.

Sources: [diff.py:1918-1934]()

### Branch Instructions

ARM32 has conditional branch variants using suffix conditions:

```
b, beq, bne, bcs, bcc, bmi, bpl, bvs, bvc, bhi, bls, bge, blt, bgt, ble, bal,
bl, bleq, blne, blcs, blcc, blmi, blpl, blvs, blvc, blhi, blls, blge, bllt, blgt, blle, blal
```

Plus Thumb variants with `.n` and `.w` suffixes.

Sources: [diff.py:2680-2705]()

### Post-Processing

After parsing, ARM32 performs two post-processing passes:

1. **Jump Table Post-Processing:** Sets `branch_target` field on jump table entry lines
2. **Data Pool Post-Processing:** Adds data values and addresses to pool load instructions

Sources: [diff.py:1969-1972](), [diff.py:1935-1950](), [diff.py:1951-1968]()

## x86 Architecture

### Overview

x86 support handles 16-bit and 32-bit x86 architectures with complex relocation matching.

**Architecture Identifier:** `"x86"`

**Processor Class:** `AsmProcessorX86`

Sources: [diff.py:2024-2193]()

### Pre-Processing

x86 pre-processing handles function call argument substitution from comments:

**Pattern:** If a `call` instruction has a comment that doesn't match `<.text+0x...>`, replace the arguments with the comment contents.

Sources: [diff.py:2025-2041]()

### Relocation Types

x86 supports numerous relocation types due to its long history:

| Relocation Type | Purpose |
|----------------|---------|
| `R_386_32` | 32-bit absolute address |
| `R_386_PC32` | 32-bit PC-relative |
| `R_386_16` | 16-bit absolute |
| `R_386_PC16` | 16-bit PC-relative |
| `R_386_8` | 8-bit absolute |
| `R_386_PC8` | 8-bit PC-relative |
| `R_386_GOT32` | GOT entry |
| `R_386_PLT32` | PLT entry |
| `R_386_GOTOFF` | GOT-relative offset |
| `R_386_GOTPC` | GOT PC-relative |
| `dir32`, `DISP32` | Direct 32-bit (OMF) |
| `OFF16`, `OFF32` | Offset (OMF) |
| `OFFPC16`, `OFFPC32` | PC-relative offset (OMF) |
| `FAR16` | Far pointer |
| `SEG` | Segment value |

Sources: [diff.py:2043-2179]()

### Address Immediate Matching

The x86 processor uses a complex cascade of regex patterns to locate address immediates in various instruction formats:

1. **Function Calls:** `lcall`, `call`, `jmp` instructions
2. **Direct Relocations:** Simple `0x0` or `0` at end of arguments
3. **Parenthesized:** `0x0(%si)` patterns
4. **Prefixed Forms:** `$0x0`, `*0x0` patterns
5. **Offset Forms:** With negative and hex values

Sources: [diff.py:2068-2128]()

### Branch Instructions

x86 branch instructions include unconditional and conditional jumps:

```
jmp, ja, jae, jb, jbe, jc, jcxz, jecxz, je, jg, jge, jl, jle, jna, jnae,
jnb, jnbe, jnc, jne, jng, jnge, jnl, jnle, jno, jnp, jns, jnz, jo, jp,
jpe, jpo, js, jz, loop, loope, loopne, loopnz, loopz
```

Sources: [diff.py:2736-2745]()

### Function End Detection

x86 functions end at `ret` instructions.

Sources: [diff.py:2191-2193]()

## SH2/SH4 Architecture

### Overview

SuperH (SH2 and SH4) support includes the most complex preprocessing logic to handle literal pools and jump tables that objdump may misinterpret as code.

**Architecture Identifier:** `"sh2"` (also used for SH4)

**Processor Class:** `AsmProcessorSH2`

Sources: [diff.py:2214-2581]()

### Preprocessing Overview

SH2 preprocessing is the most sophisticated of all architectures because objdump may decode literal pool data as instructions. The processor:

1. **Detects Endianness** from instruction byte patterns
2. **Collects Relocations** in first pass
3. **Identifies Literal Pools** by scanning for PC-relative `mov` instructions
4. **Detects Jump Tables** by analyzing `braf`/`jmp` with preceding `mova` instructions
5. **Reconstructs Data** by replacing misinterpreted instructions with correct `.word`/`.long` directives

```mermaid
graph TB
    Input["Raw objdump Output"]
    Endian["Detect Endianness"]
    Collect["Collect Relocations<br/>Immediates & Jump Tables"]
    Normalize["Normalize mov Instructions<br/>to PC-Relative Notation"]
    Reconstruct["Reconstruct Literal Pools<br/>and Jump Tables"]
    Output["Corrected Assembly"]
    
    Input --> Endian
    Endian --> Collect
    Collect --> Normalize
    Normalize --> Reconstruct
    Reconstruct --> Output
```

Sources: [diff.py:2232-2282]()

### Endianness Detection

The processor automatically detects endianness by examining PC-relative `mov` instruction encodings:

**Detection Algorithm:**
- For `mov.l`: Check if instruction bits match big-endian encoding
- For `mov.w`: Check if instruction bits match big-endian encoding  
- For `mova`: Check if instruction bits match big-endian encoding

Sources: [diff.py:2468-2495]()

### Literal Pool Handling

**PC-Relative Load Pattern:**
```
mov.l   150 <_bar+0x12>,r4     ! 154 <_main>
```

**Normalized to:**
```
mov.l   @(0x10,pc),r4 ! 150
```

The processor:
1. Detects PC-relative `mov.l`, `mov.w`, and `mova` instructions
2. Converts to `@(offset,pc)` notation for consistency
3. Tracks literal pool locations
4. Reconstructs misinterpreted pool data as `.word` or `.long` directives

Sources: [diff.py:2200-2212](), [diff.py:2371-2406]()

### Jump Table Detection

SH2 jump tables use the following pattern:

```assembly
cmp/hs  #<count>,r1    ; Compare with case count
bt      <beyond_table>  ; Branch if out of range
mova    @(<table>,pc),r0 ; Get table address
mov.w   @(r0,r1),r1    ; Load table entry
braf    r1              ; Jump to target
nop
; Table entries follow
```

**Detection Algorithm:**
1. Find `braf` or `jmp` instruction
2. Search 4 instructions backwards for `mova`
3. If found, search up to 10 instructions backwards for `cmp` with immediate
4. Extract entry count from `cmp` immediate (adjust for `gt`/`hi` vs `ge`/`hs`)
5. Mark table region and process entries

Sources: [diff.py:2408-2437](), [diff.py:2439-2466]()

### Relocation Types

| Relocation Type | Purpose | Handling |
|----------------|---------|----------|
| `R_SH_DIR32` | 32-bit absolute | Add symbol with addend |
| `R_SH_DIR16` | 16-bit absolute | Add symbol with addend |
| `R_SH_IND12W` | 12-bit branch | Ignore (already in instruction) |
| `R_SH_DIR8WPL` | PC-relative mov.l | Ignore (already normalized) |
| `R_SH_DIR8WPN` | Branch with PC | Ignore (bt instruction) |
| `R_SH_DIR8WPZ` | PC-relative mov.w | Ignore (already normalized) |
| `R_SH_CODE` | GNU marker | Ignore |
| `R_SH_DATA` | GNU marker | Ignore |
| `R_SH_LABEL` | GNU marker | Ignore |
| `R_SH_ALIGN` | GNU alignment | Ignore |

Sources: [diff.py:2497-2538]()

### Post-Processing

SH2 performs two post-processing passes:

1. **Jump Table Post-Processing:** Sets `branch_target` for entries marked with `! tgt <addr>` comments
2. **Data Pool Post-Processing:** Adds literal values and addresses to PC-relative load instructions

Sources: [diff.py:2548-2577]()

### Function End Detection

SH2/SH4 functions end at `rts` (return from subroutine) instructions.

Sources: [diff.py:2579-2581]()

### Test Coverage

The SH2 processor has comprehensive test coverage in the test suite, covering:
- Comment parsing edge cases
- Immediate value parsing (signed/unsigned, various ranges)
- Branch target detection

Sources: [test.py:6-187]()

## m68k Architecture

### Overview

Motorola 68000 (m68k) support includes AT&T syntax normalization for pointer accesses.

**Architecture Identifier:** `"m68k"`

**Processor Class:** `AsmProcessorM68k`

Sources: [diff.py:2583-2630]()

### Pre-Processing: Syntax Normalization

The processor converts objdump's pointer access syntax to AT&T syntax for better readability:

**Conversion Pattern:**
```
%sp@(offset)     →  offset(%sp)
%a0@+            →  (%a0)+
%a1@-            →  -(%a1)
%pc@(offset,%d0) →  offset(%pc,%d0)
```

**Regex Pattern:**
```
%<reg>@(?:(?:\((<offset>) *(,%d<n>:[wl])?\))|(\+)|(-))?
```

Converted to:
```
\5\2(%<reg>\3)\4
```

Where:
- `\5` = pre-decrement `-`
- `\2` = offset value
- `%<reg>` = register name
- `\3` = index register part
- `\4` = post-increment `+`

Sources: [diff.py:2584-2593]()

### Relocation Types

| Relocation Type | Format | Purpose |
|----------------|--------|---------|
| `R_68K_NONE` | N/A | No-op |
| `R_68K_32` | `symbol` | 32-bit absolute |
| `R_68K_16` | `symbol` | 16-bit absolute |
| `R_68K_8` | `symbol` | 8-bit absolute |
| `R_68K_GOT32O` | `@GOT` | GOT offset 32-bit |
| `R_68K_GOT16O` | `symbol@GOT` | GOT offset 16-bit |
| `R_68K_GOT8O` | `symbol@GOT` | GOT offset 8-bit |
| `R_68K_GOT32` | `symbol@GOTPC` | GOT PC-relative 32-bit |
| `R_68K_GOT16` | `symbol@GOTPC` | GOT PC-relative 16-bit |
| `R_68K_GOT8` | `symbol@GOTPC` | GOT PC-relative 8-bit |

Sources: [diff.py:2594-2626]()

### Function End Detection

m68k functions can end at three different return instructions:
- `rts` - Return from subroutine
- `rte` - Return from exception
- `rtr` - Return and restore condition codes

Sources: [diff.py:2628-2630]()

### Address Immediate Matching

The processor looks for address immediates that are not prefixed with `#` (immediate marker) or register prefixes `d`/`a`:

**Pattern:** `(?<![#da])(0x[0-9a-f]+|[0-9]+) ?`

This matches bare numeric values that represent addresses rather than immediate constants or register numbers.

Sources: [diff.py:2598-2601]()

## Adding a New Architecture

To add support for a new architecture:

1. **Create ArchSettings:** Define an `ArchSettings` instance with appropriate regex patterns and instruction sets at the end of [diff.py]()

2. **Create AsmProcessor Subclass:** Implement a new class inheriting from `AsmProcessor` with architecture-specific methods:
   - `preprocess_objdump()` - if early normalization needed
   - `pre_process()` - for argument/mnemonic adjustments
   - `process_reloc()` - for relocation handling (required)
   - `_normalize_arch_specific()` - for architecture-specific normalization
   - `post_process()` - for jump tables, data pools, etc.
   - `is_end_of_function()` - for `--stop-at-ret` support

3. **Define Instruction Sets:** Create constants for branch instructions and other instruction categories

4. **Register Architecture:** Add the `ArchSettings` instance to the `ARCH_SETTINGS` list so `get_arch()` can find it

5. **Update Documentation:** Update the command-line help text and README to mention the new architecture

Sources: [diff.py:624-628](), [diff.py:1595-1630](), [diff.py:2632-2650]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the development practices, tools, and workflows for contributing to the asm-differ project. It covers the essential setup requirements, code quality standards, and contribution process.

For detailed information on specific topics, see:
- [Development Environment Setup](#8.1) - Installing dependencies and setting up Poetry
- [Code Quality and Type Checking](#8.2) - black, mypy, and pre-commit hooks
- [Testing](#8.3) - Running and writing tests
- [CI/CD Pipeline](#8.4) - GitHub Actions workflows

**Sources:** [README.md:42-58]()

## Overview

The asm-differ project follows modern Python development practices with automated quality checks at multiple stages. The project uses Poetry for dependency management, enforces type safety with mypy, maintains consistent formatting with black, and validates changes through automated CI/CD pipelines.

The targeted Python version is 3.7, though the project currently requires Python >= 3.9 in `pyproject.toml`.

**Sources:** [README.md:42-58](), [pyproject.toml:11]()

## Development Workflow

```mermaid
graph TB
    Clone["Clone Repository<br/>github.com/simonlindholm/asm-differ"]
    Install["Install Dependencies<br/>poetry install"]
    Code["Write Code in diff.py"]
    Format["Format Code<br/>black diff.py"]
    TypeCheck["Type Check<br/>mypy diff.py"]
    Test["Run Tests<br/>python test.py"]
    Commit["git commit"]
    PreCommit["Pre-commit Hook<br/>.pre-commit-config.yaml"]
    Push["git push"]
    CI["GitHub Actions CI<br/>.github/workflows/"]
    
    Clone --> Install
    Install --> Code
    Code --> Format
    Format --> TypeCheck
    TypeCheck --> Test
    Test --> Commit
    Commit --> PreCommit
    PreCommit -->|"Pass"| Push
    PreCommit -->|"Fail"| Format
    Push --> CI
    CI -->|"Pass"| Merge["Ready to Merge"]
    CI -->|"Fail"| Code
    
    style Clone fill:#f9f9f9
    style Install fill:#f9f9f9
    style CI fill:#f9f9f9
    style Merge fill:#f9f9f9
```

**Sources:** [README.md:42-58]()

## Development Tools and Infrastructure

The project uses several tools to maintain code quality and consistency. The following diagram maps development activities to specific files and tools in the codebase:

```mermaid
graph LR
    subgraph "Dependency Management"
        PyProject["pyproject.toml<br/>Package metadata<br/>Dependencies"]
        PoetryLock["poetry.lock<br/>Locked versions"]
    end
    
    subgraph "Code Quality Tools"
        Black["black<br/>Code formatter"]
        Mypy["mypy<br/>Type checker<br/>mypy.ini config"]
        PreCommit[".pre-commit-config.yaml<br/>Pre-commit hooks"]
    end
    
    subgraph "Testing"
        TestPy["test.py<br/>Unit tests"]
    end
    
    subgraph "CI/CD"
        GHActions[".github/workflows/<br/>Automated checks"]
    end
    
    subgraph "Source Code"
        DiffPy["diff.py<br/>Main source file"]
        DiffSettings["diff_settings.py<br/>Project config"]
    end
    
    PyProject -->|"defines"| PoetryLock
    Black -->|"formats"| DiffPy
    Mypy -->|"type-checks"| DiffPy
    PreCommit -->|"runs"| Black
    TestPy -->|"validates"| DiffPy
    GHActions -->|"runs"| Black
    GHActions -->|"runs"| Mypy
    GHActions -->|"runs"| TestPy
```

**Sources:** [README.md:42-58](), [pyproject.toml:1-21]()

## Required Tools

| Tool | Purpose | Configuration File |
|------|---------|-------------------|
| Poetry | Dependency management and packaging | `pyproject.toml`, `poetry.lock` |
| black | Code formatting (enforces PEP 8 style) | (uses defaults) |
| mypy | Static type checking | `mypy.ini` |
| pre-commit | Git hook management | `.pre-commit-config.yaml` |

**Sources:** [README.md:42-58](), [pyproject.toml:1-21]()

## Core Dependencies

The project depends on the following external libraries defined in `pyproject.toml`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `colorama` | ^0.4.6 | Cross-platform colored terminal output |
| `watchdog` | ^6.0.0 | Filesystem event monitoring for watch mode |
| `levenshtein` | ^0.27.1 | String edit distance calculations (via `rapidfuzz`) |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling |

The `levenshtein` package depends on `rapidfuzz` (version ^3.9.0) for its implementation.

**Sources:** [pyproject.toml:10-15](), [poetry.lock:1-290]()

## Code Quality Standards

The project enforces strict code quality standards through automated tools:

```mermaid
graph TD
    Code["Code Changes"]
    
    subgraph "Local Checks (Optional)"
        ManualBlack["black diff.py"]
        ManualMypy["mypy diff.py"]
        ManualTest["python test.py"]
    end
    
    subgraph "Pre-commit Hooks"
        PreBlack["black formatting"]
    end
    
    subgraph "CI Checks (Required)"
        CIBlack["black --check"]
        CIMypy["mypy type checking"]
        CITest["test.py execution"]
        CIPoetry["poetry lock --check"]
    end
    
    Code --> ManualBlack
    ManualBlack --> ManualMypy
    ManualMypy --> ManualTest
    ManualTest --> GitCommit["git commit"]
    
    Code --> GitCommit
    GitCommit --> PreBlack
    PreBlack -->|"Pass"| GitPush["git push"]
    PreBlack -->|"Fail"| Code
    
    GitPush --> CIBlack
    CIBlack --> CIMypy
    CIMypy --> CITest
    CITest --> CIPoetry
    CIPoetry -->|"All Pass"| Success["CI Success"]
    CIPoetry -->|"Any Fail"| Failure["CI Failure"]
```

**Sources:** [README.md:46-52]()

### Type Annotations

All Python code must include type annotations. The `mypy` type checker must pass without errors. This is enforced both locally (if configured) and in CI.

Example from the main codebase:
```python
def process(src_file: str, ...) -> Optional[Function]:
```

**Sources:** [README.md:52]()

### Code Formatting

The project uses `black` for consistent code formatting. You can either:

1. **Run manually:** `black diff.py` before committing
2. **Use pre-commit hooks:** Automatically format on commit

To set up pre-commit hooks:
```bash
pip install pre-commit black
pre-commit install
```

**Sources:** [README.md:46-50]()

## Testing Strategy

The project includes unit tests in `test.py`. While a comprehensive regression test suite is still missing, there are plans to add one using decomp.me scratches as a corpus.

See [Testing](#8.3) for detailed information on running and writing tests.

**Sources:** [README.md:54-55]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant PreCommit as "Pre-commit Hooks"
    participant GH as "GitHub"
    participant CI as "CI Pipeline"
    
    Dev->>Local: "Clone repository"
    Dev->>Local: "poetry install"
    Dev->>Local: "Make code changes"
    
    opt Optional Local Validation
        Dev->>Local: "black diff.py"
        Dev->>Local: "mypy diff.py"
        Dev->>Local: "python test.py"
    end
    
    Dev->>Local: "git add & commit"
    Local->>PreCommit: "Trigger hooks"
    PreCommit->>PreCommit: "Run black formatter"
    
    alt Formatting Issues
        PreCommit-->>Dev: "Abort commit, fix formatting"
    else Formatted Correctly
        PreCommit->>Local: "Allow commit"
        Dev->>GH: "git push / create PR"
        GH->>CI: "Trigger workflows"
        
        par Parallel CI Checks
            CI->>CI: "black --check"
            CI->>CI: "mypy"
            CI->>CI: "python test.py"
            CI->>CI: "poetry lock --check"
        end
        
        alt Any Check Fails
            CI-->>GH: "Mark PR as failing"
            GH-->>Dev: "Review failures"
        else All Checks Pass
            CI->>GH: "Mark PR as passing"
            GH->>Dev: "Ready for review/merge"
        end
    end
```

**Sources:** [README.md:42-58]()

## Quick Start for Contributors

To start contributing to asm-differ:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/simonlindholm/asm-differ.git
   cd asm-differ
   ```

2. **Install Poetry** (if not already installed):
   ```bash
   pip install poetry
   ```

3. **Install dependencies:**
   ```bash
   poetry install
   ```

4. **Set up pre-commit hooks** (optional but recommended):
   ```bash
   pip install pre-commit
   pre-commit install
   ```

5. **Make your changes** and ensure quality:
   ```bash
   black diff.py
   mypy diff.py
   python test.py
   ```

6. **Commit and push:**
   ```bash
   git add .
   git commit -m "Description of changes"
   git push
   ```

For detailed instructions on each step, see:
- [Development Environment Setup](#8.1)
- [Code Quality and Type Checking](#8.2)
- [Testing](#8.3)

**Sources:** [README.md:42-50](), [pyproject.toml:1-21]()

## File Organization

The key files for development are:

| File | Purpose |
|------|---------|
| `diff.py` | Main source file containing all core logic |
| `test.py` | Unit test suite |
| `diff_settings.py` | Example project configuration |
| `pyproject.toml` | Poetry package configuration and dependencies |
| `poetry.lock` | Locked dependency versions |
| `mypy.ini` | Type checker configuration |
| `.pre-commit-config.yaml` | Pre-commit hook configuration |
| `.github/workflows/` | CI/CD workflow definitions |

**Sources:** [README.md:1-58](), [pyproject.toml:1-21]()

## Next Steps

For detailed information on specific development topics:

- **[Development Environment Setup](#8.1)** - Complete guide to installing Poetry and dependencies
- **[Code Quality and Type Checking](#8.2)** - Detailed documentation on black, mypy, and pre-commit configuration
- **[Testing](#8.3)** - How to run tests, write new tests, and understand the test structure
- **[CI/CD Pipeline](#8.4)** - Documentation of GitHub Actions workflows and automated checks

**Sources:** [README.md:42-58]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page explains how to set up a development environment for contributing to asm-differ. It covers installing Poetry, managing dependencies, and verifying the installation. For information about code quality tools (black, mypy) and pre-commit hooks, see [Code Quality and Type Checking](#8.2). For running tests, see [Testing](#8.3).

---

## Overview

The asm-differ project uses **Poetry** for dependency management in development environments. While end users can install dependencies directly via `pip`, contributors should use Poetry to ensure consistent dependency versions and to facilitate development workflows.

### Two Installation Approaches

| Approach | Use Case | Dependency Source |
|----------|----------|-------------------|
| **pip** (manual) | End users, quick testing | [README.md:10]() |
| **Poetry** (recommended) | Contributors, development | [pyproject.toml:1-21]() |

---

## Prerequisites

**Required:**
- Python 3.9 or higher (as specified in [pyproject.toml:11]())

**Note:** The README mentions Python >= 3.6 and targets Python 3.7 ([README.md:9](), [README.md:57]()), but the Poetry configuration requires Python 3.9+ ([pyproject.toml:11]()). Contributors should use Python 3.9+ for development.

---

## Installing Poetry

Poetry is a Python dependency management and packaging tool. Install it using the official installer:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Or via pip:

```bash
pip install poetry
```

Verify the installation:

```bash
poetry --version
```

**Sources:** Standard Poetry installation procedure (not in repository files)

---

## Setting Up the Development Environment

### Step 1: Clone the Repository

```bash
git clone https://github.com/simonlindholm/asm-differ.git
cd asm-differ
```

### Step 2: Install Dependencies with Poetry

```bash
poetry install
```

This command:
1. Creates a virtual environment (if not already present)
2. Installs all dependencies from [poetry.lock:1-291]()
3. Installs the project in editable mode

### Step 3: Activate the Virtual Environment

```bash
poetry shell
```

Alternatively, prefix commands with `poetry run`:

```bash
poetry run python diff.py --help
```

### Step 4: Verify Installation

Confirm that `diff.py` can be executed:

```bash
poetry run python diff.py --help
```

This should display the help message without errors.

**Sources:** [README.md:14-18](), [pyproject.toml:1-21]()

---

## Dependency Structure

### Development Environment Workflow

```mermaid
graph TB
    Dev["Developer"]
    Poetry["poetry CLI"]
    PyProject["pyproject.toml"]
    PoetryLock["poetry.lock"]
    VEnv["Virtual Environment"]
    Deps["Installed Dependencies"]
    
    Dev -->|"runs"| Poetry
    Poetry -->|"reads"| PyProject
    Poetry -->|"reads"| PoetryLock
    Poetry -->|"creates"| VEnv
    Poetry -->|"installs into"| VEnv
    VEnv -->|"contains"| Deps
    
    PyProject -->|"defines versions"| Deps
    PoetryLock -->|"locks exact versions"| Deps
```

**Sources:** [pyproject.toml:1-21](), [poetry.lock:1-291]()

---

### Direct Dependencies

The project has four direct runtime dependencies defined in [pyproject.toml:10-15]():

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `colorama` | ^0.4.6 | Cross-platform colored terminal text |
| `watchdog` | ^6.0.0 | Filesystem event monitoring for watch mode |
| `levenshtein` | ^0.27.1 | String edit distance calculations for diffing |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling |

### Transitive Dependencies

```mermaid
graph LR
    subgraph "Direct Dependencies"
        colorama["colorama<br/>0.4.6"]
        watchdog["watchdog<br/>6.0.0"]
        levenshtein["levenshtein<br/>0.27.1"]
        cxxfilt["cxxfilt<br/>0.3.0"]
    end
    
    subgraph "Transitive Dependencies"
        rapidfuzz["rapidfuzz<br/>3.9.0-4.0.0"]
    end
    
    levenshtein -->|"depends on"| rapidfuzz
    
    colorama -.->|"no deps"| none1[" "]
    watchdog -.->|"no deps"| none2[" "]
    cxxfilt -.->|"no deps"| none3[" "]
    
    style none1 fill:none,stroke:none
    style none2 fill:none,stroke:none
    style none3 fill:none,stroke:none
```

**Note:** The `levenshtein` package depends on `rapidfuzz` ([poetry.lock:134-135]()), which is automatically installed as a transitive dependency.

**Sources:** [pyproject.toml:10-15](), [poetry.lock:3-239]()

---

## Understanding poetry.lock

The [poetry.lock:1-291]() file contains pinned versions of all dependencies and transitive dependencies. This ensures reproducible builds across development environments.

### Lock File Structure

Each dependency entry includes:
- Package name and exact version
- Description
- Python version compatibility
- Multiple wheel files for different platforms (OS/architecture combinations)
- Dependency relationships

Example structure from [poetry.lock:15-28]():

```
[[package]]
name = "cxxfilt"
version = "0.3.0"
description = "Python interface to c++filt / abi::__cxa_demangle"
optional = false
python-versions = "*"
groups = ["main"]
files = [
    {file = "cxxfilt-0.3.0-py2.py3-none-any.whl", ...},
    {file = "cxxfilt-0.3.0.tar.gz", ...}
]
```

### Platform Support

The lock file includes pre-built wheels for:
- **macOS:** x86_64, arm64 (Apple Silicon)
- **Linux:** x86_64, i686, aarch64, ppc64le, s390x, armv7l
- **Windows:** win32, win_amd64, win_arm64, win_ia64
- **PyPy:** Various versions and platforms

This extensive platform coverage is particularly important for `levenshtein` ([poetry.lock:31-132]()) and `rapidfuzz` ([poetry.lock:138-239]()), which are compiled C extensions.

**Sources:** [poetry.lock:1-291]()

---

## Manual Dependency Installation (Alternative)

For users who prefer not to use Poetry, dependencies can be installed directly with pip as documented in [README.md:10]():

```bash
python3 -m pip install --user colorama watchdog levenshtein cxxfilt
```

**Important:** This approach installs the latest compatible versions, not the pinned versions from `poetry.lock`. Development should use Poetry to ensure consistency with CI/CD.

**Sources:** [README.md:10]()

---

## Verifying Dependency Installation

### Check Installed Packages

```bash
poetry run pip list
```

Expected packages:
- `colorama`
- `watchdog`
- `levenshtein`
- `cxxfilt`
- `rapidfuzz` (transitive dependency)

### Test Core Functionality

Run the diff tool on itself to verify all dependencies work:

```bash
poetry run python diff.py diff.py diff.py
```

This tests:
- ✓ `colorama` - terminal color output
- ✓ `cxxfilt` - symbol demangling
- ✓ `levenshtein` - string matching algorithms

Watch mode can be tested with:

```bash
poetry run python diff.py -w diff.py diff.py
```

This additionally tests:
- ✓ `watchdog` - filesystem monitoring

**Sources:** [pyproject.toml:10-15]()

---

## Project Metadata

The [pyproject.toml:1-9]() file defines project metadata:

```toml
[tool.poetry]
name = "asm-differ"
version = "0.1.0"
description = ""
authors = ["Simon Lindholm <simon.lindholm10@gmail.com>"]
license = "UNLICENSE"
readme = "README.md"
packages = [{ include = "diff.py" }]
```

### Build System Configuration

[pyproject.toml:18-20]() specifies the build backend:

```toml
[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

This uses `poetry-core` for building distributable packages, though asm-differ is primarily used as a standalone script.

**Sources:** [pyproject.toml:1-21]()

---

## Common Tasks

### Update Dependencies

Update all dependencies to latest compatible versions:

```bash
poetry update
```

Update a specific dependency:

```bash
poetry update levenshtein
```

### Add a New Dependency

```bash
poetry add <package-name>
```

This automatically updates both `pyproject.toml` and `poetry.lock`.

### Remove a Dependency

```bash
poetry remove <package-name>
```

### Lock Dependencies Without Installing

```bash
poetry lock --no-update
```

**Sources:** Standard Poetry commands (not in repository files)

---

## Next Steps

After setting up the development environment:

1. **Configure code quality tools** - See [Code Quality and Type Checking](#8.2) for setting up `black`, `mypy`, and pre-commit hooks
2. **Run tests** - See [Testing](#8.3) for running the test suite
3. **Understand CI/CD** - See [CI/CD Pipeline](#8.4) for automated validation workflows

**Sources:** Table of contents structure

---

## Troubleshooting

### Poetry Not Found After Installation

Add Poetry to your PATH. The installer typically adds it to `~/.local/bin` on Unix or `%APPDATA%\Python\Scripts` on Windows.

### Python Version Mismatch

If Poetry reports a Python version error, ensure you're using Python 3.9+:

```bash
python3 --version
```

Configure Poetry to use a specific Python version:

```bash
poetry env use python3.9
```

### Dependency Installation Fails

Clear Poetry's cache and retry:

```bash
poetry cache clear pypi --all
poetry install
```

### Module Not Found Errors

Ensure you're running commands within the Poetry environment:

```bash
poetry shell
python diff.py --help
```

Or prefix with `poetry run`:

```bash
poetry run python diff.py --help
```

**Sources:** Common Poetry troubleshooting patterns (not in repository files)

---

# Page: Code Quality and Type Checking

# Code Quality and Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [mypy.ini](mypy.ini)

</details>



This document describes the code quality enforcement mechanisms used in asm-differ, specifically the type checking system with mypy and code formatting with black. These tools ensure code consistency, catch type errors early, and maintain a uniform code style across contributions.

For information about the CI/CD automation that enforces these quality checks, see [CI/CD Pipeline](#8.4). For the testing framework, see [Testing](#8.3).

## Overview

The asm-differ project uses two primary quality enforcement tools:

1. **mypy** - Static type checker that validates type annotations
2. **black** - Opinionated code formatter that enforces consistent style

These tools can be run manually, through pre-commit hooks, or automatically via GitHub Actions CI. The project requires all Python code to pass type checking and be formatted correctly before merging.

**Sources:** [README.md:42-52]()

## Type Checking with mypy

### Configuration

The mypy type checker is configured through `mypy.ini` at the repository root. The configuration enables strict type checking with comprehensive validation settings.

```mermaid
graph TB
    subgraph "mypy Configuration"
        MypyIni["mypy.ini"]
    end
    
    subgraph "Checked Files"
        DiffPy["diff.py"]
        TestPy["test.py"]
    end
    
    subgraph "Ignored Files"
        DiffSettings["diff_settings.py<br/>(ignore_errors = True)"]
    end
    
    subgraph "Strict Settings"
        CheckUntyped["check_untyped_defs"]
        DisallowGenerics["disallow_any_generics"]
        DisallowIncompleteDefs["disallow_incomplete_defs"]
        DisallowUntypedCalls["disallow_untyped_calls"]
        DisallowUntypedDec["disallow_untyped_decorators"]
        DisallowUntypedDefs["disallow_untyped_defs"]
        NoImplicitOpt["no_implicit_optional"]
        WarnRedundantCasts["warn_redundant_casts"]
        WarnReturnAny["warn_return_any"]
        IgnoreMissingImports["ignore_missing_imports"]
    end
    
    MypyIni --> DiffPy
    MypyIni --> TestPy
    MypyIni -.-> DiffSettings
    
    MypyIni --> CheckUntyped
    MypyIni --> DisallowGenerics
    MypyIni --> DisallowIncompleteDefs
    MypyIni --> DisallowUntypedCalls
    MypyIni --> DisallowUntypedDec
    MypyIni --> DisallowUntypedDefs
    MypyIni --> NoImplicitOpt
    MypyIni --> WarnRedundantCasts
    MypyIni --> WarnReturnAny
    MypyIni --> IgnoreMissingImports
```

**Sources:** [mypy.ini:1-16]()

### Strict Type Checking Settings

The `mypy.ini` configuration enforces strict type safety through the following settings:

| Setting | Purpose |
|---------|---------|
| `check_untyped_defs = True` | Type-checks the body of functions without type annotations |
| `disallow_any_generics = True` | Disallows usage of generic types without explicit type parameters |
| `disallow_incomplete_defs = True` | Disallows functions with incomplete type annotations |
| `disallow_untyped_calls = True` | Disallows calling untyped functions from typed functions |
| `disallow_untyped_decorators = True` | Disallows decorators without type annotations |
| `disallow_untyped_defs = True` | Disallows functions without type annotations |
| `no_implicit_optional = True` | Disallows implicit `Optional` types (requires explicit `Optional[T]`) |
| `warn_redundant_casts = True` | Warns about unnecessary type casts |
| `warn_return_any = True` | Warns when returning `Any` from typed functions |
| `ignore_missing_imports = True` | Ignores import errors for external libraries without type stubs |

**Sources:** [mypy.ini:2-11]()

### Target Python Version

The mypy configuration specifies `python_version = 3.8`, which means type checking validates against Python 3.8 semantics. Note that the README states the targeted Python version is 3.7, but mypy checks against 3.8 for type compatibility.

**Sources:** [mypy.ini:12](), [README.md:57]()

### Checked and Ignored Files

The configuration explicitly specifies which files to check:

- **Checked:** `diff.py` and `test.py` are subject to full type checking
- **Ignored:** `diff_settings` (the user-created configuration file) has `ignore_errors = True`, allowing users to write project-specific settings without strict type requirements

**Sources:** [mypy.ini:13-16]()

### Running mypy

To run mypy manually from the repository root:

```bash
mypy diff.py test.py
```

Or simply:

```bash
mypy
```

The configuration file `mypy.ini` is automatically detected and applied. The command must complete with zero errors for code to be mergeable.

**Sources:** [mypy.ini:13]()

## Code Formatting with black

### Black Configuration

The `black` code formatter is configured through `.pre-commit-config.yaml`. Black enforces a consistent, opinionated code style with minimal configuration options.

```mermaid
graph TB
    subgraph "black Formatter"
        BlackConfig[".pre-commit-config.yaml<br/>rev: 24.4.2"]
        BlackMirror["psf/black-pre-commit-mirror<br/>GitHub repo"]
    end
    
    subgraph "Formatting Target"
        PythonFiles["All Python files<br/>(*.py)"]
    end
    
    subgraph "Execution Modes"
        Manual["Manual:<br/>black diff.py"]
        PreCommit["Pre-commit hook:<br/>Automatic on git commit"]
        CI["CI Pipeline:<br/>GitHub Actions check"]
    end
    
    BlackMirror --> BlackConfig
    BlackConfig --> Manual
    BlackConfig --> PreCommit
    BlackConfig --> CI
    
    Manual --> PythonFiles
    PreCommit --> PythonFiles
    CI --> PythonFiles
```

**Sources:** [.pre-commit-config.yaml:1-6](), [README.md:46-50]()

### Running black Manually

To format code manually:

```bash
black diff.py
```

This reformats `diff.py` in place according to black's opinionated style. You can also format all Python files:

```bash
black .
```

**Sources:** [README.md:46]()

### Black Version

The pre-commit configuration uses black version `24.4.2`, specified by the `rev` field in `.pre-commit-config.yaml`.

**Sources:** [.pre-commit-config.yaml:3]()

## Pre-commit Hooks

### Setup

Pre-commit hooks automatically run black formatting before each git commit, preventing unformatted code from being committed.

To install pre-commit hooks:

```bash
pip install pre-commit black
pre-commit install
```

**Sources:** [README.md:47-50]()

### Pre-commit Hook Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "git commit"
    participant PreCommit as "pre-commit hook"
    participant Black as "black formatter"
    participant Repo as "Git Repository"
    
    Dev->>Git: "git add ."<br/>"git commit -m 'message'"
    Git->>PreCommit: Trigger pre-commit hooks
    PreCommit->>Black: Run black on staged files
    
    alt "Files not formatted"
        Black->>Black: Reformat files
        Black-->>PreCommit: Modified files
        PreCommit-->>Git: Abort commit
        Git-->>Dev: "Files reformatted.<br/>Please review and commit again."
        Dev->>Dev: Review changes
        Dev->>Git: "git add ."<br/>"git commit -m 'message'"
    else "Files already formatted"
        Black-->>PreCommit: No changes needed
        PreCommit->>Git: Allow commit
        Git->>Repo: Commit successful
        Repo-->>Dev: Commit created
    end
```

**Sources:** [.pre-commit-config.yaml:1-6](), [README.md:47-50]()

### Hook Configuration Details

The `.pre-commit-config.yaml` configures the hook with:

- **Repository:** `https://github.com/psf/black-pre-commit-mirror` - Official black mirror repository for pre-commit
- **Revision:** `24.4.2` - Specific black version to use
- **Hook ID:** `black` - Identifies the black formatter hook

When installed, the pre-commit framework will automatically download the specified version of black and execute it on staged Python files before each commit.

**Sources:** [.pre-commit-config.yaml:1-6]()

## Quality Enforcement Workflow

The following diagram shows how type checking and formatting enforcement works across development stages:

```mermaid
graph LR
    subgraph "Local Development"
        Write["Write code"]
        ManualCheck["Optional:<br/>mypy + black"]
    end
    
    subgraph "Git Commit"
        Stage["git add"]
        Commit["git commit"]
        PreCommitHook["pre-commit hook<br/>runs black"]
    end
    
    subgraph "GitHub CI"
        Push["git push"]
        BlackCheck["black --check"]
        MypyCheck["mypy"]
        OtherChecks["tests + poetry check"]
    end
    
    subgraph "Merge Decision"
        AllPass["All checks pass"]
        Merge["PR mergeable"]
        Fail["Checks fail"]
        FixRequired["Fix required"]
    end
    
    Write --> ManualCheck
    ManualCheck --> Stage
    Write --> Stage
    
    Stage --> Commit
    Commit --> PreCommitHook
    
    PreCommitHook -->|"formatted"| Push
    PreCommitHook -->|"not formatted"| Write
    
    Push --> BlackCheck
    Push --> MypyCheck
    Push --> OtherChecks
    
    BlackCheck --> AllPass
    MypyCheck --> AllPass
    OtherChecks --> AllPass
    
    BlackCheck --> Fail
    MypyCheck --> Fail
    OtherChecks --> Fail
    
    AllPass --> Merge
    Fail --> FixRequired
    FixRequired --> Write
```

**Sources:** [README.md:42-55](), [mypy.ini:1-16](), [.pre-commit-config.yaml:1-6]()

## Integration with CI/CD

The GitHub Actions CI pipeline (detailed in [CI/CD Pipeline](#8.4)) automatically runs both mypy and black checks on every pull request:

| Check | Command | Purpose |
|-------|---------|---------|
| Black formatting | `black --check diff.py` | Verifies code is formatted correctly |
| mypy type checking | `mypy` | Validates type annotations |
| Unit tests | `python test.py` | Runs test suite |
| Poetry lock sync | `poetry check` | Ensures dependencies are synchronized |

All checks must pass before a pull request can be merged. The CI configuration ensures that code quality standards are enforced even if developers skip local checks or pre-commit hooks.

**Sources:** [README.md:52]()

## Code Quality Standards

The project enforces the following code quality standards:

### Type Annotations

All functions in `diff.py` and `test.py` must have complete type annotations:

- Function parameters must have type hints
- Return types must be explicitly declared
- Generic types must include type parameters (e.g., `List[str]` not `List`)
- No implicit `Optional` types (use `Optional[T]` explicitly)

**Sources:** [mypy.ini:2-11]()

### Code Formatting

All Python code must conform to black's opinionated style:

- Line length: 88 characters (black default)
- Double quotes for strings
- Consistent indentation
- Trailing commas in multi-line structures

**Sources:** [.pre-commit-config.yaml:4-5](), [README.md:46]()

### Exception: diff_settings.py

User-created `diff_settings.py` files are exempt from strict type checking (`ignore_errors = True` in mypy.ini). This allows users to configure projects without requiring deep knowledge of asm-differ's type system.

**Sources:** [mypy.ini:15-16]()

## Development Workflow Recommendations

For contributors, the recommended workflow is:

1. **Install pre-commit hooks** during initial setup:
   ```bash
   pip install pre-commit black
   pre-commit install
   ```

2. **Write code** with type annotations from the start

3. **Run mypy locally** before committing (optional but recommended):
   ```bash
   mypy
   ```

4. **Commit changes** - pre-commit hook will automatically format with black

5. **Push to GitHub** - CI will validate all checks

This workflow catches most issues locally, reducing the iteration cycle for pull requests.

**Sources:** [README.md:44-55]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [test.py](test.py)

</details>



## Purpose and Scope

This document describes the test suite for asm-differ, explaining how to run tests, the structure of test cases, and how to write new tests. The test suite validates architecture-specific assembly parsing, immediate value normalization, comment extraction, and branch detection.

For information about the CI/CD pipeline that automatically runs these tests, see [CI/CD Pipeline](#8.4). For details on setting up the development environment before running tests, see [Development Environment Setup](#8.1).

---

## Test Suite Structure

The asm-differ test suite uses Python's standard `unittest` framework. All tests are contained in a single file: [test.py:1-191]().

```mermaid
graph TB
    TestPy["test.py"]
    UnittestFramework["unittest.TestCase"]
    TestSh2Class["TestSh2"]
    
    TestPy -->|"contains"| TestSh2Class
    TestSh2Class -->|"inherits from"| UnittestFramework
    
    TestSh2Class -->|"has method"| GetConfig["get_config()"]
    TestSh2Class -->|"has method"| TestComment["test_sh2_comment()"]
    TestSh2Class -->|"has method"| TestImm["test_sh2_immediates()"]
    TestSh2Class -->|"has method"| TestMoreImm["test_more_sh2_immediates()"]
    TestSh2Class -->|"has method"| TestBranch["test_branch()"]
    
    GetConfig -->|"returns"| Config["diff.Config"]
    TestComment -->|"validates"| CommentParsing["Comment extraction"]
    TestImm -->|"validates"| ImmParsing["Immediate value formatting"]
    TestMoreImm -->|"validates"| BoundaryImm["Boundary immediate values"]
    TestBranch -->|"validates"| BranchDetection["Branch arrow detection"]
```

**Sources:** [test.py:1-191]()

### Current Test Coverage

Currently, the test suite focuses exclusively on the SH2 architecture through the `TestSh2` class [test.py:6-187](). The tests validate:

| Test Method | Purpose | Lines |
|-------------|---------|-------|
| `get_config()` | Helper method that creates a standardized `Config` object for SH2 testing | [test.py:7-36]() |
| `test_sh2_comment()` | Validates comment extraction and parsing regex for SH2 assembly | [test.py:41-59]() |
| `test_sh2_immediates()` | Tests immediate value parsing and hex formatting | [test.py:61-95]() |
| `test_more_sh2_immediates()` | Tests boundary cases for immediate value regex matching | [test.py:97-155]() |
| `test_branch()` | Validates branch instruction detection and arrow generation | [test.py:157-186]() |

---

## Running Tests

### Local Execution

To run the test suite locally:

```bash
python3 test.py
```

This executes all test methods in the `TestSh2` class using Python's unittest framework [test.py:189-190]().

### Expected Output

Successful test execution produces output similar to:

```
....
----------------------------------------------------------------------
Ran 4 tests in 0.XXXs

OK
```

Each dot represents one passing test method.

**Sources:** [test.py:189-190]()

### Dependencies

The tests require the same runtime dependencies as diff.py itself:
- `colorama` - Terminal color support
- `watchdog` - Filesystem monitoring
- `levenshtein` - String distance algorithms
- `cxxfilt` - C++ symbol demangling

These can be installed via pip or Poetry. See [Development Environment Setup](#8.1) for details.

**Sources:** [.github/workflows/unit-tests.yml:14]()

---

## Test Architecture

The following diagram illustrates how tests interact with the core diff.py system:

```mermaid
graph TB
    TestMethod["Test Method<br/>(e.g., test_sh2_comment)"]
    GetConfig["get_config()"]
    
    subgraph "diff.py Core Components"
        GetArch["diff.get_arch()"]
        ArchSettings["ArchSettings"]
        Config["diff.Config"]
        JsonFormatter["diff.JsonFormatter"]
        Display["diff.Display"]
        RunDiff["display.run_diff()"]
    end
    
    subgraph "Test Validation"
        JsonOutput["JSON output string"]
        JsonParse["json.loads()"]
        ParsedData["Python dict/list"]
        Assertions["assert statements"]
    end
    
    TestMethod -->|"calls"| GetConfig
    GetConfig -->|"calls"| GetArch
    GetArch -->|"returns"| ArchSettings
    GetConfig -->|"creates"| JsonFormatter
    GetConfig -->|"creates"| Config
    
    TestMethod -->|"creates"| Display
    Config -->|"passed to"| Display
    
    Display -->|"calls"| RunDiff
    RunDiff -->|"returns"| JsonOutput
    JsonOutput -->|"parsed by"| JsonParse
    JsonParse -->|"produces"| ParsedData
    ParsedData -->|"validated by"| Assertions
```

**Sources:** [test.py:6-187]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Test as "Test Method"
    participant Helper as "get_config()"
    participant Display as "diff.Display"
    participant Diff as "Diff Engine"
    participant Formatter as "JsonFormatter"
    
    Test->>Helper: Call get_config()
    Helper->>Helper: Create arch=diff.get_arch("sh2")
    Helper->>Helper: Create JsonFormatter
    Helper->>Helper: Create Config with settings
    Helper-->>Test: Return Config object
    
    Test->>Test: Prepare input assembly strings
    Test->>Display: Display(theirs, ours, config)
    Test->>Display: run_diff()
    
    Display->>Diff: Process assembly through pipeline
    Diff->>Formatter: Format results as JSON
    Formatter-->>Display: JSON string
    Display-->>Test: Return JSON string
    
    Test->>Test: json.loads() to parse
    Test->>Test: Navigate to specific fields
    Test->>Test: assert expected == actual
```

**Sources:** [test.py:6-187]()

---

## The `get_config()` Helper Method

All tests in `TestSh2` use the `get_config()` helper method [test.py:7-36]() to create a standardized configuration. This method:

1. **Obtains SH2 architecture settings** using `diff.get_arch("sh2")` [test.py:8]()
2. **Creates a JsonFormatter** for structured output validation [test.py:9]()
3. **Constructs a Config object** with specific settings [test.py:10-35]()

### Key Configuration Parameters

The `Config` object is initialized with these critical test settings:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `arch` | SH2 ArchSettings | Specifies architecture-specific parsing rules |
| `formatter` | JsonFormatter | Enables structured output for validation |
| `diff_obj` | `True` | Compare object files |
| `source_old_binutils` | `True` | Handle older binutils output format |
| `diff_section` | `".text"` | Focus on code section |
| `ignore_addr_diffs` | `True` | Ignore address differences in output |
| `algorithm` | `"levenshtein"` | Use Levenshtein string distance for diffing |
| `show_branches` | `True` | Enable branch arrow detection |

**Sources:** [test.py:7-36]()

---

## Test Pattern: Validating JSON Output

All tests in `TestSh2` follow a common pattern:

### 1. Prepare Input Assembly

Tests create assembly strings representing objdump output. For example, [test.py:45-50]():

```python
sh2_theirs = "  16:\td1 0b       \tmov.l\t44 <func_060E8780+0x44>,r1\t! 60e87d0\n"
sh2_ours = "  16:\td1 0b       \tmov.l\t44 <_func_060E8780+0x44>,r1\t! 0 <_func_060E8780>\n"
```

### 2. Create Display and Run Diff

Tests instantiate `Display` with the assembly strings and configuration, then call `run_diff()` [test.py:53-54]():

```python
display = diff.Display(sh2_theirs, sh2_ours, config)
loaded = json.loads(display.run_diff()[0])
```

The `JsonFormatter` returns structured data that can be parsed and validated.

### 3. Navigate JSON Structure

The JSON output has this structure:

```
{
  "rows": [
    {
      "base": {
        "text": [
          {"text": "...", "key": "..."},
          ...
        ]
      },
      "current": {
        "text": [...],
        "src_comment": "..."
      }
    },
    ...
  ]
}
```

### 4. Assert Expected Values

Tests navigate to specific fields and validate them. For example, [test.py:56-59]():

```python
curr = loaded["rows"][0]["current"]["src_comment"]
assert curr != "<_func_060E8780+0x44>,r1     ! 0 <_func_060E8780>"
assert curr == "<_func_060E8780+0x44>"
```

**Sources:** [test.py:41-95]()

---

## Test Case Examples

### Example 1: Comment Parsing (`test_sh2_comment`)

This test validates that the SH2 comment regex correctly extracts comments from assembly [test.py:41-59]().

**Purpose:** Ensure the comment regex has `?` to avoid overly greedy matching. The instruction `mov.l 44 <func_060E8780+0x44>,r1 ! 60e87d0` should extract only `<func_060E8780+0x44>` as the source comment, not the entire `<func_060E8780+0x44>,r1 ! 60e87d0`.

**Validation:** Asserts that `loaded["rows"][0]["current"]["src_comment"]` equals `"<_func_060E8780+0x44>"`.

**Sources:** [test.py:41-59]()

### Example 2: Immediate Value Formatting (`test_sh2_immediates`)

This test validates immediate value parsing and hex normalization [test.py:61-95]().

**Input:** Assembly with various immediate values:
```
mov #1,r12
add #1,r1
mov #-1,r12
add #-1,r1
```

**Expected Output:** All immediates normalized to hex format with `0x` prefix:
```
mov #0x1,r12
add #0x1,r1
mov #0xff,r12
add #0xff,r1
```

**Validation:** Iterates through `loaded["rows"]` and compares `text["base"]["text"][0]["text"]` against expected values [test.py:92-95]().

**Sources:** [test.py:61-95]()

### Example 3: Branch Detection (`test_branch`)

This test validates branch instruction detection and arrow generation [test.py:157-186]().

**Purpose:** Verify that branch instructions (`bt.s`, `bra`) are annotated with `~>` arrows and correct target addresses.

**Input:** Assembly with conditional and unconditional branches:
```
bt.s    8 <lab_0606B780>
bra     a <lab_0606B8E0>
```

**Expected Output:**
- First instruction has arrow with `text` == `"~>"` and `key` == `"8"`
- Third instruction has arrow with `text` == `"~>"` and `key` == `"10"` (hex 'a')

**Validation:** Checks `loaded["rows"][0]["base"]["text"][1]` and `loaded["rows"][2]["base"]["text"][1]` for arrow properties [test.py:180-186]().

**Sources:** [test.py:157-186]()

---

## Writing New Tests

To add new test cases, follow this pattern:

### 1. Add a Test Method to TestSh2

```python
def test_new_feature(self) -> None:
    # Create test assembly strings
    sh2_theirs = "..."
    sh2_ours = "..."
    
    # Get standard config
    config = self.get_config()
    
    # Run diff
    display = diff.Display(sh2_theirs, sh2_ours, config)
    loaded = json.loads(display.run_diff()[0])
    
    # Validate output
    assert loaded["rows"][0]["base"]["text"][0]["text"] == "expected"
```

### 2. Testing Other Architectures

To test architectures other than SH2, create a new test class:

```python
class TestMIPS(unittest.TestCase):
    def get_config(self) -> diff.Config:
        arch = diff.get_arch("mips")
        formatter = diff.JsonFormatter(arch_str="mips")
        # ... configure for MIPS
        return config
```

### 3. Test Method Naming

Follow the `test_*` naming convention required by unittest. Methods must start with `test_` to be automatically discovered and executed [test.py:41-157]().

### 4. Assembly String Format

Test assembly strings should match objdump output format:
- Tab-separated fields
- Hex addresses and opcodes
- Proper spacing for instruction mnemonics
- Include comments with `!` or other architecture-specific delimiters

Example from [test.py:44-46]():
```python
sh2_theirs = "  16:\td1 0b       \tmov.l\t44 <func_060E8780+0x44>,r1\t! 60e87d0\n"
```

**Sources:** [test.py:6-187]()

---

## CI Integration

The GitHub Actions workflow automatically runs tests on every push and pull request [.github/workflows/unit-tests.yml:1-16]().

### Workflow Steps

```mermaid
graph LR
    Trigger["Push or PR"]
    Checkout["Checkout Code"]
    InstallDeps["Install Dependencies"]
    RunTests["python3 test.py"]
    Result["Pass/Fail Status"]
    
    Trigger -->|"triggers"| Checkout
    Checkout -->|"actions/checkout@v3"| InstallDeps
    InstallDeps -->|"pip install"| RunTests
    RunTests -->|"unittest output"| Result
```

**Sources:** [.github/workflows/unit-tests.yml:1-16]()

### Workflow Configuration

The workflow runs on `ubuntu-latest` and performs:

1. **Checkout:** Uses `actions/checkout@v3` to clone the repository [.github/workflows/unit-tests.yml:13]()
2. **Install Dependencies:** Installs runtime dependencies via pip [.github/workflows/unit-tests.yml:14]()
3. **Run Tests:** Executes `python3 test.py` [.github/workflows/unit-tests.yml:15]()

### Viewing Test Results

Test results appear in the GitHub Actions tab of pull requests. Failed tests block merging until resolved.

**Sources:** [.github/workflows/unit-tests.yml:1-16]()

---

## Test Coverage Gaps

The current test suite has limited coverage:

| Area | Status | Notes |
|------|--------|-------|
| SH2 architecture | ✅ Covered | 4 test methods |
| MIPS architecture | ❌ Not covered | No test class exists |
| PPC architecture | ❌ Not covered | No test class exists |
| AArch64 architecture | ❌ Not covered | No test class exists |
| ARM32 architecture | ❌ Not covered | No test class exists |
| x86 architecture | ❌ Not covered | No test class exists |
| m68k architecture | ❌ Not covered | No test class exists |
| Watch mode | ❌ Not covered | No integration tests |
| HTML formatter | ❌ Not covered | Only JSON tested |
| Symbol completion | ❌ Not covered | No argcomplete tests |

Contributions that expand test coverage to other architectures or features are welcome.

**Sources:** [test.py:1-191]()

---

## Best Practices

When writing tests for asm-differ:

1. **Use JsonFormatter for validation** - Structured output is easier to parse than plain text [test.py:9]()
2. **Create helper methods** - Use `get_config()` pattern to avoid duplication [test.py:7-36]()
3. **Test realistic assembly** - Use actual objdump output format with proper tab spacing [test.py:44-50]()
4. **Test boundary cases** - Include edge cases like boundary immediate values [test.py:97-155]()
5. **Add descriptive comments** - Explain what assembly features each test validates [test.py:38-40]()
6. **Keep tests fast** - Tests run on every commit, so avoid long-running operations
7. **Validate specific fields** - Navigate to exact JSON fields rather than checking entire output [test.py:56-59]()

**Sources:** [test.py:1-191]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/check-poetry-lock.yml](.github/workflows/check-poetry-lock.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)

</details>



## Purpose and Scope

This document describes the GitHub Actions-based CI/CD pipeline that enforces code quality standards for the asm-differ repository. The pipeline consists of four automated workflows that run on every push and pull request to validate code formatting, type correctness, dependency integrity, and functional correctness.

For information about local development tools like pre-commit hooks, see [Code Quality and Type Checking](#8.2). For information about the test suite itself, see [Testing](#8.3).

## Overview

The CI/CD pipeline implements a defense-in-depth quality assurance strategy through four parallel GitHub Actions workflows. All workflows must pass before a pull request can be merged, ensuring that code entering the main branch meets quality standards.

| Workflow | File | Purpose | Key Tool |
|----------|------|---------|----------|
| Code Formatting | `.github/workflows/black.yml` | Enforces consistent Python code style | `black==24.4.2` |
| Type Checking | `.github/workflows/mypy.yml` | Validates type annotations and catches type errors | `mypy==1.10.0` |
| Unit Tests | `.github/workflows/unit-tests.yml` | Runs functional tests to verify correctness | `test.py` |
| Dependency Validation | `.github/workflows/check-poetry-lock.yml` | Ensures `poetry.lock` is synchronized with `pyproject.toml` | `poetry` via Nix |

Sources: [.github/workflows/black.yml:1-16](), [.github/workflows/mypy.yml:1-16](), [.github/workflows/unit-tests.yml:1-16](), [.github/workflows/check-poetry-lock.yml:1-21]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push event"]
        PR["pull_request event"]
    end
    
    subgraph "GitHub Actions Workflows"
        BlackWF["black.yml<br/>Code Formatting Check"]
        MypyWF["mypy.yml<br/>Type Checking"]
        TestWF["unit-tests.yml<br/>Functional Tests"]
        PoetryWF["check-poetry-lock.yml<br/>Dependency Sync"]
    end
    
    subgraph "Validation Steps"
        BlackJob["black job<br/>runs-on: ubuntu-latest"]
        MypyJob["mypy job<br/>runs-on: ubuntu-latest"]
        TestJob["tests job<br/>runs-on: ubuntu-latest"]
        PoetryJob["poetry job<br/>runs-on: ubuntu-latest"]
    end
    
    subgraph "Quality Gates"
        BlackCheck["black --check ."]
        MypyCheck["mypy"]
        TestCheck["test.py"]
        PoetryCheck["poetry lock --check"]
    end
    
    Push --> BlackWF
    Push --> MypyWF
    Push --> TestWF
    Push --> PoetryWF
    
    PR --> BlackWF
    PR --> MypyWF
    PR --> TestWF
    PR --> PoetryWF
    
    BlackWF --> BlackJob
    MypyWF --> MypyJob
    TestWF --> TestJob
    PoetryWF --> PoetryJob
    
    BlackJob --> BlackCheck
    MypyJob --> MypyCheck
    TestJob --> TestCheck
    PoetryJob --> PoetryCheck
    
    BlackCheck --> Result["All Pass → PR Mergeable"]
    MypyCheck --> Result
    TestCheck --> Result
    PoetryCheck --> Result
```

**Diagram: CI/CD Workflow Execution Flow**

All four workflows execute in parallel when triggered by push or pull request events. Each workflow runs on a fresh Ubuntu Linux environment and must pass for the overall check to succeed.

Sources: [.github/workflows/black.yml:3-11](), [.github/workflows/mypy.yml:3-11](), [.github/workflows/unit-tests.yml:3-11](), [.github/workflows/check-poetry-lock.yml:3-11]()

## Black Code Formatting Workflow

The `black.yml` workflow enforces consistent Python code formatting using the Black code formatter.

### Configuration

```mermaid
graph LR
    Checkout["actions/checkout@v4<br/>Clone repository"]
    InstallDeps["pip install<br/>colorama watchdog<br/>levenshtein cxxfilt<br/>black==24.4.2"]
    RunBlack["black --check .<br/>Verify formatting"]
    
    Checkout --> InstallDeps
    InstallDeps --> RunBlack
    RunBlack --> Pass["Exit 0: Pass"]
    RunBlack --> Fail["Exit 1: Fail<br/>Files need formatting"]
```

**Diagram: Black Workflow Steps**

The workflow executes three steps:

1. **Checkout**: Uses `actions/checkout@v4` to clone the repository at the commit being tested
2. **Install Dependencies**: Installs all runtime dependencies plus `black==24.4.2` via pip
3. **Format Check**: Runs `black --check .` which verifies all Python files are formatted correctly without modifying them

The `--check` flag makes Black exit with code 1 if any files would be reformatted, causing the workflow to fail.

### Dependency Installation

The workflow installs the same runtime dependencies as production (`colorama`, `watchdog`, `levenshtein`, `cxxfilt`) plus Black itself. This ensures Black can import and analyze `diff.py` correctly.

Sources: [.github/workflows/black.yml:1-16]()

## Mypy Type Checking Workflow

The `mypy.yml` workflow validates type annotations throughout the codebase using the mypy static type checker.

### Configuration

```mermaid
graph LR
    Checkout["actions/checkout@v4<br/>Clone repository"]
    InstallDeps["pip install<br/>colorama watchdog<br/>levenshtein cxxfilt<br/>mypy==1.10.0"]
    RunMypy["mypy<br/>Type check diff.py"]
    
    Checkout --> InstallDeps
    InstallDeps --> RunMypy
    RunMypy --> Pass["Exit 0: Pass"]
    RunMypy --> Fail["Exit 1: Fail<br/>Type errors found"]
```

**Diagram: Mypy Workflow Steps**

The workflow structure mirrors the Black workflow but executes `mypy` instead. Mypy reads configuration from `mypy.ini` in the repository root and type-checks the entire codebase.

### Type Checking Behavior

When executed without arguments, `mypy` automatically:
- Reads configuration from `mypy.ini` (see [Code Quality and Type Checking](#8.2))
- Discovers Python files to check
- Validates type annotations against inferred types
- Reports any type inconsistencies as errors

Sources: [.github/workflows/mypy.yml:1-16]()

## Unit Tests Workflow

The `unit-tests.yml` workflow executes the functional test suite defined in `test.py`.

### Configuration

```mermaid
graph LR
    Checkout["actions/checkout@v3<br/>Clone repository"]
    InstallDeps["pip install<br/>colorama watchdog<br/>levenshtein cxxfilt"]
    RunTests["python3 test.py<br/>Execute test suite"]
    
    Checkout --> InstallDeps
    InstallDeps --> RunTests
    RunTests --> Pass["Exit 0: Pass"]
    RunTests --> Fail["Exit 1: Fail<br/>Tests failed"]
```

**Diagram: Unit Tests Workflow Steps**

This workflow differs from the others in that it only installs runtime dependencies, not additional development tools. The `test.py` module contains the test suite and is executed directly.

### Test Execution

The workflow runs `python3 test.py`, which:
- Executes all test cases defined in `test.py`
- Tests architecture-specific parsing logic (especially SH2 in `TestSh2`)
- Validates core diffing algorithms
- Returns exit code 0 only if all tests pass

For details on the test suite structure, see [Testing](#8.3).

Sources: [.github/workflows/unit-tests.yml:1-16]()

## Poetry Lock Check Workflow

The `check-poetry-lock.yml` workflow ensures the `poetry.lock` file remains synchronized with `pyproject.toml`, preventing dependency drift.

### Configuration

```mermaid
graph LR
    Checkout["actions/checkout@v3<br/>Clone repository"]
    InstallNix["install-nix-action@v20<br/>Install Nix package manager"]
    RunPoetry["nix run poetry<br/>poetry lock --check"]
    
    Checkout --> InstallNix
    InstallNix --> RunPoetry
    RunPoetry --> Pass["Exit 0: Pass<br/>Lock file in sync"]
    RunPoetry --> Fail["Exit 1: Fail<br/>Lock file out of sync"]
```

**Diagram: Poetry Lock Check Workflow Steps**

This workflow uses a unique approach compared to the others: it installs Nix to obtain a stable version of Poetry rather than installing Poetry via pip.

### Nix-Based Installation

The workflow uses `cachix/install-nix-action@v20` to install the Nix package manager, then executes Poetry through Nix:

```
nix run github:NixOS/nixpkgs/22.11#poetry -- lock --check
```

This ensures:
- A consistent Poetry version (from nixpkgs 22.11)
- Reproducible behavior across different Ubuntu environments
- No interference with system Python packages

### Lock File Validation

The `poetry lock --check` command verifies that:
- All dependencies in `poetry.lock` match the version constraints in `pyproject.toml`
- No manual edits have desynchronized the two files
- The lock file would not change if regenerated

If the check fails, developers must run `poetry lock` locally to regenerate the lock file.

Sources: [.github/workflows/check-poetry-lock.yml:1-21]()

## Workflow Triggers and Permissions

All four workflows share common trigger and permission configurations.

### Trigger Events

```yaml
on:
  pull_request:
  push:
```

Each workflow triggers on:
- **`pull_request`**: When a PR is opened, updated, or synchronized
- **`push`**: When commits are pushed to any branch

This ensures validation occurs both during development (PRs) and on the main branch (direct pushes).

### Permission Model

All workflows declare:

```yaml
permissions: read-all
```

This grants read-only access to repository contents, following the principle of least privilege. The workflows do not require write access since they only perform checks without modifying code.

Sources: [.github/workflows/black.yml:3-7](), [.github/workflows/mypy.yml:3-7](), [.github/workflows/unit-tests.yml:3-7](), [.github/workflows/check-poetry-lock.yml:3-7]()

## Dependency Management in CI

The CI workflows handle dependencies differently based on their requirements:

| Workflow | Dependencies Installed | Source | Rationale |
|----------|----------------------|--------|-----------|
| Black | Runtime deps + `black==24.4.2` | pip | Black needs to import `diff.py` |
| Mypy | Runtime deps + `mypy==1.10.0` | pip | Mypy needs type stubs for dependencies |
| Unit Tests | Runtime deps only | pip | Tests execute actual code |
| Poetry Lock | None (Poetry via Nix) | Nix | Only checks lock file, doesn't run code |

### Runtime Dependencies

Three workflows install the same set of runtime dependencies:
- `colorama`: Terminal color support
- `watchdog`: Filesystem monitoring
- `levenshtein`: String distance calculation
- `cxxfilt`: C++ symbol demangling

These match the dependencies declared in `pyproject.toml` and are necessary for `diff.py` to function.

### Version Pinning

Development tools are pinned to specific versions:
- `black==24.4.2` ensures consistent formatting rules
- `mypy==1.10.0` ensures consistent type checking behavior

Runtime dependencies are not pinned in the workflow files, allowing pip to install versions compatible with `pyproject.toml` constraints.

Sources: [.github/workflows/black.yml:14](), [.github/workflows/mypy.yml:14](), [.github/workflows/unit-tests.yml:14]()

## CI/CD Integration with Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Local as Local Environment
    participant GH as GitHub
    participant CI as CI Workflows
    
    Dev->>Local: Modify diff.py
    Dev->>Local: git commit
    
    opt Pre-commit hooks installed
        Local->>Local: Run black formatter
        Local-->>Dev: Abort if formatting fails
    end
    
    Dev->>GH: git push / open PR
    
    par Parallel CI Execution
        GH->>CI: Trigger black.yml
        GH->>CI: Trigger mypy.yml
        GH->>CI: Trigger unit-tests.yml
        GH->>CI: Trigger check-poetry-lock.yml
    end
    
    CI->>CI: Install dependencies
    CI->>CI: Run checks
    
    alt Any workflow fails
        CI-->>GH: Report failure
        GH-->>Dev: Block merge, show errors
        Dev->>Local: Fix issues
        Dev->>GH: Push fixes
        GH->>CI: Re-run workflows
    else All workflows pass
        CI-->>GH: Report success
        GH-->>Dev: Allow merge
    end
```

**Diagram: CI/CD Integration in Development Flow**

The CI/CD pipeline provides automated validation at the GitHub level, complementing local development tools. Pre-commit hooks (see [Code Quality and Type Checking](#8.2)) provide fast feedback locally, while GitHub Actions provide authoritative validation before merge.

Sources: All workflow files

## Failure Scenarios and Debugging

Each workflow can fail for specific reasons:

### Black Workflow Failures

**Symptom**: `black --check .` exits with code 1

**Cause**: One or more Python files would be reformatted by Black

**Resolution**: Run `black .` locally to reformat files, then commit the changes

### Mypy Workflow Failures

**Symptom**: `mypy` reports type errors

**Cause**: Type annotations are incorrect or missing, or code has type-unsafe operations

**Resolution**: Fix type errors according to mypy output. Common issues include:
- Missing return type annotations
- Incorrect argument types
- Using `Any` where specific types are expected

### Unit Tests Workflow Failures

**Symptom**: `test.py` exits with non-zero code

**Cause**: One or more test cases failed

**Resolution**: Run `python3 test.py` locally to identify failing tests. See [Testing](#8.3) for debugging guidance.

### Poetry Lock Workflow Failures

**Symptom**: `poetry lock --check` exits with code 1

**Cause**: `poetry.lock` is out of sync with `pyproject.toml`

**Resolution**: Run `poetry lock` locally to regenerate the lock file, then commit the updated file

## Maintenance and Updates

### Updating Tool Versions

To update Black or mypy versions:

1. Update the version constraint in the workflow file (e.g., `black==24.4.2` → `black==24.8.0`)
2. Update local development dependencies to match
3. Test locally before committing
4. Commit the workflow file change

### Updating Actions Versions

The workflows use GitHub Actions with version pins:
- `actions/checkout@v4` (Black, mypy)
- `actions/checkout@v3` (Unit tests, Poetry lock)
- `cachix/install-nix-action@v20` (Poetry lock)

To update action versions, change the version tag (e.g., `@v4` → `@v5`) and verify the action's changelog for breaking changes.

### Adding New Workflows

To add a new quality check:

1. Create a new workflow file in `.github/workflows/`
2. Follow the existing pattern: checkout → install dependencies → run check
3. Set `on: [pull_request, push]` triggers
4. Set `permissions: read-all`
5. Test on a feature branch before merging

Sources: [.github/workflows/black.yml:13](), [.github/workflows/check-poetry-lock.yml:16]()

---

# Page: Dependencies Reference

# Dependencies Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive reference for all external Python dependencies used by asm-differ. It describes each dependency's purpose, version requirements, how it integrates into the system, and installation procedures.

For information about configuring asm-differ itself, see [Configuration Guide](#5). For development environment setup including dependency installation, see [Development Environment Setup](#8.1).

---

## Overview

asm-differ relies on four core Python dependencies and one optional dependency. All dependencies are declared in [pyproject.toml:10-15]() and locked in [poetry.lock]().

### Core Dependencies Summary

| Dependency | Version | Purpose | Primary Usage Location |
|------------|---------|---------|----------------------|
| `colorama` | ^0.4.6 | Cross-platform terminal colors | Output formatting (ANSI formatter) |
| `watchdog` | ^6.0.0 | Filesystem event monitoring | Watch mode file detection |
| `levenshtein` | ^0.27.1 | String edit distance computation | Diff algorithm scoring |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling | Architecture-specific processors |

### Optional Dependencies

| Dependency | Purpose | Documentation |
|------------|---------|---------------|
| `argcomplete` | Bash tab completion | [Tab Completion Setup](#6.3) |

**Sources:** [pyproject.toml:10-15](), [README.md:7-10]()

---

## Dependency Architecture

### Dependency Graph

```mermaid
graph TB
    subgraph "Direct Dependencies"
        colorama["colorama<br/>^0.4.6"]
        watchdog["watchdog<br/>^6.0.0"]
        levenshtein["levenshtein<br/>^0.27.1"]
        cxxfilt["cxxfilt<br/>^0.3.0"]
    end
    
    subgraph "Transitive Dependencies"
        rapidfuzz["rapidfuzz<br/>^3.9.0"]
    end
    
    subgraph "Optional Dependencies"
        argcomplete["argcomplete<br/>(optional)"]
    end
    
    diffpy["diff.py"]
    
    diffpy --> colorama
    diffpy --> watchdog
    diffpy --> levenshtein
    diffpy --> cxxfilt
    diffpy -.-> argcomplete
    
    levenshtein --> rapidfuzz
```

**Sources:** [pyproject.toml:10-15](), [poetry.lock:134-135]()

### Integration Points in diff.py

```mermaid
graph LR
    subgraph "diff.py Components"
        AnsiFormatter["AnsiFormatter class<br/>(ANSI output)"]
        Display["Display class<br/>(pager management)"]
        WatchMode["watch mode<br/>(filesystem monitoring)"]
        DiffLines["diff_lines function<br/>(diffing algorithm)"]
        AsmProcessor["AsmProcessor classes<br/>(symbol parsing)"]
    end
    
    subgraph "External Dependencies"
        colorama["colorama"]
        watchdog["watchdog"]
        levenshtein["levenshtein"]
        cxxfilt["cxxfilt"]
    end
    
    AnsiFormatter --> colorama
    Display --> colorama
    WatchMode --> watchdog
    DiffLines --> levenshtein
    AsmProcessor --> cxxfilt
```

**Sources:** High-level architecture diagrams (Diagram 2), [README.md:7-10]()

---

## colorama

### Purpose

Provides cross-platform ANSI color code support for terminal output. Enables colored diff output on Windows, macOS, and Linux terminals without platform-specific code.

### Version Specification

```toml
colorama = "^0.4.6"
```

Locked version in poetry.lock: `0.4.6`

**Sources:** [pyproject.toml:12](), [poetry.lock:4-13]()

### Usage in asm-differ

The `colorama` library is used by:

1. **ANSI Formatter** - Applies color codes to diff output for terminal display
2. **Display Class** - Manages colored output to pagers (e.g., `less -R`)

According to the high-level architecture diagrams, colorama is integrated into the output formatting pipeline after diff scoring and alignment.

### Platform Support

From [poetry.lock:8]():
```
python-versions = "!=3.0.*,!=3.1.*,!=3.2.*,!=3.3.*,!=3.4.*,!=3.5.*,!=3.6.*,>=2.7"
```

Supports Python 2.7 and Python 3.7+, ensuring compatibility across asm-differ's target environments.

### Installation

```bash
python3 -m pip install colorama
```

**Sources:** [README.md:10](), [poetry.lock:4-13]()

---

## watchdog

### Purpose

Monitors filesystem events to enable automatic re-diffing when source files or binaries change. Powers the watch mode feature (`-w` flag).

### Version Specification

```toml
watchdog = "^6.0.0"
```

Locked version in poetry.lock: `6.0.0`

**Sources:** [pyproject.toml:13](), [poetry.lock:245-282]()

### Usage in asm-differ

The `watchdog` library enables watch mode functionality described in [Watch Mode](#6.1):

1. Monitors specified files and directories for modifications
2. Debounces file change events to avoid excessive re-runs
3. Triggers automatic recompilation (when `--make` flag is present)
4. Re-runs diff pipeline and updates the pager display

From Diagram 5 (Runtime Execution Modes), watchdog is used exclusively in watch mode state transitions.

### Platform Support

From [poetry.lock:249]():
```
python-versions = ">=3.9"
```

Multiple platform-specific wheels are provided for macOS (x86_64, ARM64), Linux (various architectures), and Windows.

### Optional Features

The watchdog package includes an optional `watchmedo` CLI tool:

```toml
[package.extras]
watchmedo = ["PyYAML (>=3.10)"]
```

This is not used by asm-differ.

**Sources:** [poetry.lock:245-286](), [README.md:10]()

---

## levenshtein

### Purpose

Computes Levenshtein edit distance between strings, which quantifies how similar two assembly instruction sequences are. Used by the diffing engine to score line-by-line matches.

### Version Specification

```toml
levenshtein = "^0.27.1"
```

Locked version in poetry.lock: `0.27.1`

**Sources:** [pyproject.toml:14](), [poetry.lock:31-132]()

### Transitive Dependency: rapidfuzz

The `levenshtein` package depends on `rapidfuzz` for its implementation:

```toml
[package.dependencies]
rapidfuzz = ">=3.9.0,<4.0.0"
```

From [poetry.lock:134-135](), the locked version is `rapidfuzz 3.13.0`.

### Dependency Chain Diagram

```mermaid
graph TD
    diffpy["diff.py<br/>diff_lines function"]
    lev["levenshtein package<br/>0.27.1"]
    rapid["rapidfuzz package<br/>3.13.0<br/>(transitive)"]
    
    diffpy --> lev
    lev --> rapid
    
    rapid_note["High-performance<br/>string matching<br/>implementation"]
    rapid -.-> rapid_note
```

**Sources:** [poetry.lock:31-135](), [poetry.lock:138-239]()

### Usage in asm-differ

According to Diagram 2 (Core diff.py System Architecture), `levenshtein` is called by the `diff_lines` function during the diffing engine phase:

1. **String Distance Calculation** - Computes edit distance between assembly instructions
2. **Algorithm Selection** - Provides one of two available diff algorithms (Levenshtein vs difflib)
3. **Scoring** - Feeds into `score_diff_lines` to evaluate match quality

### Platform Support

The `levenshtein` package provides pre-built wheels for:
- CPython 3.9-3.13
- PyPy 3.9-3.11
- Multiple architectures: x86_64, ARM64, i686, PPC64LE, s390x
- Multiple operating systems: macOS, Linux (glibc and musl), Windows

From [poetry.lock:35]():
```
python-versions = ">=3.9"
```

This aligns with asm-differ's Python 3.9+ requirement in [pyproject.toml:11]().

### Performance Characteristics

The underlying `rapidfuzz` library is described as "rapid fuzzy string matching" ([poetry.lock:140]()), providing optimized C++ implementations for performance-critical string operations.

**Sources:** [poetry.lock:31-239](), [README.md:10]()

---

## cxxfilt

### Purpose

Demangles C++ symbol names, converting mangled names like `_Z3foov` into readable forms like `foo()`. Essential for working with C++ binaries where function names are mangled by the compiler.

### Version Specification

```toml
cxxfilt = "^0.3.0"
```

Locked version in poetry.lock: `0.3.0`

**Sources:** [pyproject.toml:15](), [poetry.lock:16-25]()

### Package Details

From [poetry.lock:18]():
```
description = "Python interface to c++filt / abi::__cxa_demangle"
```

The package provides a Python wrapper around the standard C++ demangling function `abi::__cxa_demangle`.

### Usage in asm-differ

According to Diagram 2, `cxxfilt` is used by the architecture-specific `AsmProcessor` classes:

1. **Symbol Name Processing** - Demangles C++ function names during assembly parsing
2. **Architecture Integration** - Called by multiple AsmProcessor subclasses (MIPS, PPC, ARM, etc.)
3. **Symbol Resolution** - Enables readable symbol names in diff output

### Platform Support

From [poetry.lock:20]():
```
python-versions = "*"
```

Universal Python compatibility. Provides a pure-Python wheel:
```
{file = "cxxfilt-0.3.0-py2.py3-none-any.whl", ...}
```

### Testing Support

The package includes optional test dependencies:

```toml
[package.extras]
test = ["pytest (>=3.0.0)"]
```

These are not used by asm-differ.

**Sources:** [poetry.lock:16-28](), [README.md:10]()

---

## Optional Dependency: argcomplete

### Purpose

Enables bash tab completion for command-line arguments and symbol names. Not required for core functionality but enhances user experience.

### Installation

```bash
python3 -m pip install argcomplete
```

### Setup Requirements

From [README.md:24-40](), argcomplete requires additional shell configuration:

1. Install the package
2. Register the completion script in `.bashrc`:
   ```bash
   eval "$(register-python-argcomplete ./diff.py)"
   ```
3. Restart the shell or source `.bashrc`

### Verification

To verify correct setup:
```bash
complete | grep ./diff.py
```

Expected output:
```bash
complete -o bashdefault -o default -o nospace -F _python_argcomplete ./diff.py
```

### Debug Mode

From [README.md:40]():
```bash
export _ARC_DEBUG=
```

Enables debug output for troubleshooting tab completion issues.

For detailed setup instructions, see [Tab Completion Setup](#6.3).

**Sources:** [README.md:22-40]()

---

## Installation Methods

### Using pip (Simple)

From [README.md:10]():
```bash
python3 -m pip install --user colorama watchdog levenshtein cxxfilt
```

For Python 3.6, also install:
```bash
python3 -m pip install --user dataclasses
```

### Using Poetry (Development)

The repository uses Poetry for dependency management. To install all dependencies:

```bash
poetry install
```

This reads [pyproject.toml]() and [poetry.lock]() to install exact versions.

For detailed development setup, see [Development Environment Setup](#8.1).

**Sources:** [README.md:7-10](), [pyproject.toml]()

---

## Version Requirements

### Python Version

From [pyproject.toml:11]():
```toml
python = "^3.9"
```

Minimum Python version: **3.9**

Note: [README.md:57]() mentions Python 3.7 as the targeted version for development, but the actual Poetry configuration requires 3.9+.

### Dependency Version Matrix

```mermaid
graph LR
    subgraph "Minimum Python Versions"
        py39["Python 3.9"]
    end
    
    subgraph "Dependencies"
        col["colorama<br/>Python 2.7+"]
        wat["watchdog<br/>Python 3.9+"]
        lev["levenshtein<br/>Python 3.9+"]
        cxx["cxxfilt<br/>Any Python"]
    end
    
    py39 --> col
    py39 --> wat
    py39 --> lev
    py39 --> cxx
    
    wat_constraint["watchdog constrains<br/>minimum to 3.9"]
    wat --> wat_constraint
```

**Sources:** [pyproject.toml:11](), [poetry.lock:8](), [poetry.lock:35](), [poetry.lock:20](), [poetry.lock:249]()

### Lock File Metadata

From [poetry.lock:288-290]():
```toml
[metadata]
lock-version = "2.1"
python-versions = "^3.9"
content-hash = "aac13e3e7169894bec074c896e60217eb229bb8e5b49484a01dc42f4200b5532"
```

The `content-hash` ensures that installed dependencies match the exact versions specified in the lock file.

**Sources:** [poetry.lock:287-291]()

---

## Dependency Update Policy

### Semantic Versioning Constraints

All dependencies use caret (`^`) version requirements, allowing:
- Minor and patch version updates
- No breaking changes (major version updates)

Example: `colorama = "^0.4.6"` allows `0.4.7`, `0.4.8`, etc., but not `0.5.0`.

### Lock File Updates

To update dependencies while respecting constraints:
```bash
poetry update
```

To update to latest versions (may require constraint changes):
```bash
poetry update --latest
```

### CI Validation

From Diagram 3 (Development Workflow), GitHub Actions validates:
- Lock file synchronization with `pyproject.toml`
- All dependencies install correctly
- Tests pass with current versions

**Sources:** [pyproject.toml:10-15](), [.pre-commit-config.yaml (implied from Diagram 3)]()

---

## Troubleshooting

### Common Installation Issues

1. **Platform-specific wheels not found**
   - Ensure Python version is 3.9+
   - Check internet connectivity for downloading wheels
   - Consider upgrading pip: `python3 -m pip install --upgrade pip`

2. **Permission errors**
   - Use `--user` flag for user-level installation
   - Or use a virtual environment

3. **Conflicting dependencies**
   - Use `poetry install` to respect lock file
   - Check for conflicting system packages

### Verification

After installation, verify all dependencies are available:

```python
import colorama
import watchdog
import levenshtein
import cxxfilt

print("All dependencies imported successfully")
```

**Sources:** [README.md:7-10]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document presents the licensing terms for the asm-differ repository. The project uses the UNLICENSE, which is a public domain dedication that maximizes user freedom by placing the software in the public domain with no restrictions.

For information about project dependencies and their licenses, see [Dependencies Reference](#9).

---

## License Text

The asm-differ project is released under the UNLICENSE. The complete license text is stored in [LICENSE:1-25]() at the repository root:

```
This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or
distribute this software, either in source code form or as a compiled
binary, for any purpose, commercial or non-commercial, and by any
means.

In jurisdictions that recognize copyright laws, the author or authors
of this software dedicate any and all copyright interest in the
software to the public domain. We make this dedication for the benefit
of the public at large and to the detriment of our heirs and
successors. We intend this dedication to be an overt act of
relinquishment in perpetuity of all present and future rights to this
software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR
OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to <http://unlicense.org>
```

**Sources:** [LICENSE:1-25]()

---

## What Public Domain Means

The UNLICENSE places the software in the public domain, meaning the authors have waived all copyright claims to the maximum extent permitted by law. This has several practical implications:

### Rights Granted

```mermaid
graph TB
    UNLICENSE["UNLICENSE<br/>(LICENSE file)"]
    
    subgraph "Granted Rights"
        Copy["Copy"]
        Modify["Modify"]
        Publish["Publish"]
        Use["Use"]
        Compile["Compile"]
        Sell["Sell"]
        Distribute["Distribute"]
    end
    
    subgraph "Scope"
        Source["Source Code Form"]
        Binary["Compiled Binary"]
        Commercial["Commercial Purpose"]
        NonCommercial["Non-Commercial Purpose"]
    end
    
    UNLICENSE --> Copy
    UNLICENSE --> Modify
    UNLICENSE --> Publish
    UNLICENSE --> Use
    UNLICENSE --> Compile
    UNLICENSE --> Sell
    UNLICENSE --> Distribute
    
    Copy --> Source
    Copy --> Binary
    Modify --> Source
    Distribute --> Commercial
    Distribute --> NonCommercial
    Sell --> Commercial
```

The license explicitly grants permission to perform any action with the software [LICENSE:3-6]().

**Sources:** [LICENSE:3-6]()

---

## Implications for Different Users

The UNLICENSE has different practical implications depending on how you interact with the asm-differ codebase:

| User Type | What You Can Do | Obligations |
|-----------|-----------------|-------------|
| **End Users** | Run `diff.py` for any purpose, commercial or non-commercial | None |
| **Modifiers** | Fork the repository, modify code, create derivative works | None - no attribution required |
| **Distributors** | Redistribute original or modified versions in any form | None - no license preservation required |
| **Commercial Users** | Incorporate into commercial products, sell modified versions | None - no royalties or fees |
| **Contributors** | Submit pull requests and improvements | Contributions become public domain |

### Usage Decision Flow

```mermaid
flowchart TD
    Start["Want to use asm-differ"]
    
    Start --> Q1{"What do you want to do?"}
    
    Q1 -->|"Use as-is"| UseIt["Run diff.py directly"]
    Q1 -->|"Modify"| Modify["Fork and modify code"]
    Q1 -->|"Integrate"| Integrate["Incorporate into your project"]
    Q1 -->|"Redistribute"| Redistribute["Distribute to others"]
    
    UseIt --> NoRestrictions["No restrictions"]
    Modify --> NoAttribution["No attribution required"]
    Integrate --> NoLicenseConflict["No license compatibility issues"]
    Redistribute --> NoObligations["No preservation obligations"]
    
    NoRestrictions --> End["Proceed freely"]
    NoAttribution --> End
    NoLicenseConflict --> End
    NoObligations --> End
```

**Sources:** [LICENSE:3-6](), [LICENSE:8-14]()

---

## No Warranty Disclaimer

The UNLICENSE includes an explicit warranty disclaimer [LICENSE:17-22](). The software is provided "AS IS" without any guarantees:

| Warranty Type | Status |
|---------------|--------|
| MERCHANTABILITY | Not provided |
| FITNESS FOR PARTICULAR PURPOSE | Not provided |
| NONINFRINGEMENT | Not provided |
| General Warranties | None - all disclaimed |

The authors accept no liability for:
- Claims arising from software use [LICENSE:19-20]()
- Damages from software use [LICENSE:19-20]()
- Any other liability, whether contractual or tort-based [LICENSE:19-22]()

**Sources:** [LICENSE:17-22]()

---

## Copyright Dedication Details

The public domain dedication is implemented through explicit copyright relinquishment:

```mermaid
graph LR
    Authors["Authors/Copyright Holders"]
    Copyright["Copyright Interest"]
    PublicDomain["Public Domain"]
    PublicBenefit["Public at Large"]
    
    Authors -->|"dedicate"| Copyright
    Copyright -->|"to"| PublicDomain
    PublicDomain -->|"for benefit of"| PublicBenefit
    
    Authors -.->|"relinquish in perpetuity"| FutureRights["All Present and<br/>Future Rights"]
    FutureRights -.->|"under"| CopyrightLaw["Copyright Law"]
```

The dedication explicitly states [LICENSE:8-14]():

1. **Scope**: "any and all copyright interest" in the software
2. **Beneficiary**: "the public at large"
3. **Duration**: "in perpetuity" (permanent)
4. **Intent**: "overt act of relinquishment"
5. **Extent**: All present and future rights under copyright law

**Sources:** [LICENSE:8-14]()

---

## Repository Files Covered

The UNLICENSE applies to all files in the asm-differ repository:

```mermaid
graph TB
    LICENSE["LICENSE file"]
    
    subgraph "Core System"
        DiffPy["diff.py<br/>(main executable)"]
    end
    
    subgraph "Configuration"
        DiffSettings["diff_settings.py<br/>(example config)"]
        PyProject["pyproject.toml"]
        PoetryLock["poetry.lock"]
    end
    
    subgraph "Quality Assurance"
        TestPy["test.py"]
        MypyIni["mypy.ini"]
        PreCommit[".pre-commit-config.yaml"]
    end
    
    subgraph "Documentation"
        README["README.md"]
        CSS["diff-stylesheet.css"]
    end
    
    LICENSE -->|"covers"| DiffPy
    LICENSE -->|"covers"| DiffSettings
    LICENSE -->|"covers"| PyProject
    LICENSE -->|"covers"| PoetryLock
    LICENSE -->|"covers"| TestPy
    LICENSE -->|"covers"| MypyIni
    LICENSE -->|"covers"| PreCommit
    LICENSE -->|"covers"| README
    LICENSE -->|"covers"| CSS
```

**Sources:** [LICENSE:1-25]()

---

## Comparison to Other Licenses

The UNLICENSE differs from other common open-source licenses:

| License | Attribution Required | Copyleft | Patent Grant | Trademark Rights |
|---------|---------------------|----------|--------------|------------------|
| **UNLICENSE** | No | No | N/A (public domain) | No restrictions |
| MIT | Yes | No | No | No |
| Apache 2.0 | Yes | No | Yes | Yes |
| GPL v3 | Yes | Yes (strong) | Yes | No |
| BSD 3-Clause | Yes | No | No | Yes (name restrictions) |

The UNLICENSE is maximally permissive - it imposes no obligations whatsoever on users or redistributors.

**Sources:** [LICENSE:1-25]()

---

## Jurisdiction Considerations

The license text explicitly addresses jurisdictional variations [LICENSE:8-9]():

> "In jurisdictions that recognize copyright laws, the author or authors of this software dedicate any and all copyright interest in the software to the public domain."

This phrasing acknowledges that:
- Some jurisdictions may not recognize public domain dedications
- Copyright law varies internationally
- The dedication is as broad as legally possible within each jurisdiction

For jurisdictions that don't recognize public domain dedications, the permissive terms in [LICENSE:3-6]() serve as a fallback extremely permissive license.

**Sources:** [LICENSE:3-14]()

---

## Practical Guidance

### For Users

You can use asm-differ without any licensing concerns:
- No need to include the LICENSE file when distributing binaries
- No need to provide attribution
- No need to track the license in your compliance documentation

### For Contributors

When contributing to asm-differ:
- Your contributions automatically become public domain
- You waive copyright claims to contributed code
- No Contributor License Agreement (CLA) is required
- Contributions can be used by anyone without restriction

### For Forkers

If you fork asm-differ:
- You can remove or change the LICENSE file
- You can relicense under any license you choose
- You're not required to maintain the UNLICENSE
- No license compatibility issues exist

**Sources:** [LICENSE:1-25]()

---

## Reference Information

- **License Type**: Public Domain Dedication
- **SPDX Identifier**: Unlicense
- **OSI Approved**: Yes
- **Repository Location**: [LICENSE:1-25]() (repository root)
- **More Information**: http://unlicense.org (referenced in [LICENSE:24]())

**Sources:** [LICENSE:24]()