<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 6 Advanced Features · fetched 2026-11-16 -->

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

