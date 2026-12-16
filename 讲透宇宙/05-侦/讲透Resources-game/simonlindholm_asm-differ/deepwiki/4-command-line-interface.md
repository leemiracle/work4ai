<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 4 Command-Line Interface · fetched 2026-11-16 -->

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

