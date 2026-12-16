<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · page 5 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [README.md](README.md)
- [objdiff-cli/src/cmd/diff.rs](objdiff-cli/src/cmd/diff.rs)
- [objdiff-cli/src/cmd/report.rs](objdiff-cli/src/cmd/report.rs)
- [objdiff-core/README.md](objdiff-core/README.md)
- [objdiff-core/src/diff/display.rs](objdiff-core/src/diff/display.rs)

</details>



This guide explains how to effectively use objdiff for comparing object files in decompilation projects. It covers basic and advanced usage patterns for both the CLI and GUI interfaces. For project configuration details, see [Project Configuration](#5.1), and for specific workflow examples, see [Workflow Examples](#5.2).

## Basic Usage Concepts

objdiff is designed to compare two versions of an object file:

1. **Target object** (expected/reference) - typically from an assembly build or original binary
2. **Base object** (actual/current) - built from your source code

This comparison helps you determine how closely your decompiled code matches the original binary.

```mermaid
flowchart LR
    subgraph "Input"
        Target["Target Object\n(Expected result)"]
        Base["Base Object\n(Current source code)"]
    end
    
    subgraph "objdiff"
        Diff["Diffing Engine"]
    end
    
    subgraph "Output"
        Results["Diff Results\n- Function matches\n- Data matches\n- Match percentages"]
    end
    
    Target --> Diff
    Base --> Diff
    Diff --> Results
```

Sources: [README.md:52-67]()

## Command-Line Interface

The CLI offers two main commands: `diff` and `report`.

### Diff Command

The `diff` command compares two object files and can operate in two modes:

1. **Interactive mode**: Launches a terminal UI for exploring differences
2. **One-shot mode**: Generates a JSON/Protobuf output file

Basic syntax:

```
objdiff-cli diff [OPTIONS] [SYMBOL]
```

Key options:

- `-1, --target <PATH>`: Path to target (expected) object
- `-2, --base <PATH>`: Path to base (actual) object
- `-p, --project <PATH>`: Project directory containing objdiff.json
- `-u, --unit <NAME>`: Unit name within project
- `-o, --output <PATH>`: Output file for one-shot mode (use "-" for stdout)
- `-f, --format <FORMAT>`: Output format (json, json-pretty, proto)
- `-c, --config <KEY=VALUE>`: Configuration property
- `-m, --mapping <TARGET=BASE>`: Symbol mapping

Example (interactive mode):
```
objdiff-cli diff -1 build/asm/MetroTRK/mslsupp.o -2 build/src/MetroTRK/mslsupp.o __init_uart
```

Example (one-shot mode):
```
objdiff-cli diff -1 build/asm/MetroTRK/mslsupp.o -2 build/src/MetroTRK/mslsupp.o -o diff.json __init_uart
```

Sources: [objdiff-cli/src/cmd/diff.rs:24-87](), [objdiff-cli/src/cmd/diff.rs:89-178]()

### Report Command

The `report` command generates progress reports for a project:

```
objdiff-cli report generate [OPTIONS]
objdiff-cli report changes [OPTIONS] <PREVIOUS> <CURRENT>
```

Key options for `generate`:
- `-p, --project <PATH>`: Project directory
- `-o, --output <PATH>`: Output file
- `-d, --deduplicate`: Deduplicate global and weak symbols
- `-f, --format <FORMAT>`: Output format (json, json-pretty, proto)

Key options for `changes`:
- `<PREVIOUS>`: Previous report file
- `<CURRENT>`: Current report file
- `-o, --output <PATH>`: Output file
- `-f, --format <FORMAT>`: Output format

Example (generate):
```
objdiff-cli report generate -p ~/my-project -o report.json
```

Example (changes):
```
objdiff-cli report changes previous-report.json current-report.json -o changes.json
```

Sources: [objdiff-cli/src/cmd/report.rs:24-76](), [objdiff-cli/src/cmd/report.rs:78-157]()

## Graphical User Interface

The GUI provides a more user-friendly interface for navigating diffs. Launch it by running `objdiff` without command-line arguments. You'll then need to open a project or select object files to compare.

```mermaid
flowchart TD
    Start["Start objdiff GUI"] --> OpenProject["Open Project\n(objdiff.json)"]
    Start --> SelectFiles["Select Target and Base Files"]
    
    OpenProject --> ViewSymbols["View Symbol List"]
    SelectFiles --> ViewSymbols
    
    ViewSymbols --> SelectSymbol["Select Symbol to Diff"]
    SelectSymbol --> FunctionDiff["Function Diff View"]
    
    FunctionDiff --> Highlighting["Highlight Arguments/\nRegisters/Values"]
    FunctionDiff --> Navigation["Navigate to Other Functions"]
    FunctionDiff --> Search["Search for Symbols"]

    subgraph "Project Workflow"
        Rebuild["Automatic Rebuild\non Source Changes"]
        Rebuild --> RefreshDiff["Refresh Diff"]
        RefreshDiff --> FunctionDiff
    end
```

Sources: [README.md:9-16](), [README.md:68-71]()

## Understanding Diff Results

When comparing objects, objdiff analyzes:

1. **Symbols**: Functions and data symbols are compared for matching
2. **Code**: Assembly instructions are compared for exact/fuzzy matching
3. **Data**: Data sections are compared for exact matching

The diff display shows:

- Line numbers (if available)
- Instruction addresses
- Assembly opcodes and arguments
- Highlighting for mismatches
- Color coding for inserted/deleted/replaced content
- Branch indicators

### Diff Color Coding

In the output:
- Normal: Matching content
- Red: Deleted content (in target but not base)
- Green: Inserted content (in base but not target)
- Blue: Replaced content (different between target and base)

Sources: [objdiff-core/src/diff/display.rs:22-44](), [objdiff-core/src/diff/display.rs:45-56]()

## Diffing Modes and Configuration

objdiff offers several configuration options to customize how diffs are displayed and analyzed:

### Common Configuration Options

You can pass these options using the `-c` flag or in `objdiff.json`:

- `separator`: Character to use between instruction operands
- `combine_data_sections`: Combine data sections with the same name
- `combine_text_sections`: Combine text sections with the same name
- `ppc_calculate_pool_relocations`: Calculate pool relocations (PPC)
- `function_reloc_diffs`: How to handle relocations in functions

```
objdiff-cli diff -c separator="," -c combine_data_sections=false ...
```

Sources: [objdiff-cli/src/cmd/diff.rs:181-195](), [objdiff-cli/src/cmd/report.rs:85-93]()

## Interactive Mode Navigation

In interactive mode (TUI), objdiff provides:

- Function name and overall match percentage
- Side-by-side assembly comparison
- Highlighting of differences
- Navigation between functions
- Ability to search for symbols
- Context menus with additional information

The typical interaction flow is:

1. Navigate to a function in the symbol list
2. View the function diff
3. Examine differences between implementation
4. Make changes to source code
5. Rebuild (automatic if using watch patterns)
6. View updated diff

### Keyboard Shortcuts

- Arrow keys: Navigate function list/diff view
- Enter: Select item
- `/`: Search
- F5: Reload/rebuild
- Esc: Go back/exit

Sources: [objdiff-cli/src/cmd/diff.rs:354-453]()

## Generating Reports

For tracking progress, objdiff can generate reports showing:

1. Match percentages for each function
2. Overall project completion status
3. Data section matches
4. Comparison between reports to track changes

Reports can be used to:
- Track decompilation progress over time
- Identify functions that need work
- Generate statistics for project status

```mermaid
flowchart LR
    subgraph "Project"
        Objects["Object Files"]
    end
    
    subgraph "objdiff"
        ReportGenerator["Report Generator"]
    end
    
    subgraph "Output"
        ReportFile["Report File\n- Per-function metrics\n- Overall completion\n- Data metrics"]
    end
    
    Objects --> ReportGenerator
    ReportGenerator --> ReportFile
    
    OldReport["Previous Report"] --> ChangeDetector["Change Detector"]
    ReportFile --> ChangeDetector
    ChangeDetector --> ChangeReport["Change Report\n- Added functions\n- Removed functions\n- Modified functions"]
```

Sources: [objdiff-cli/src/cmd/report.rs:157-311](), [objdiff-cli/src/cmd/report.rs:312-440]()

## Practical Workflow

A typical decompilation workflow with objdiff:

1. **Setup**: Configure objdiff.json with object paths and build settings
2. **Initial Comparison**: Compare original object with current implementation
3. **Iterative Development**:
   - Edit source code
   - objdiff automatically rebuilds on file changes
   - View updated diff in real-time
4. **Progress Tracking**: Generate reports periodically

### Automatic Rebuilding

objdiff can watch source files for changes and automatically trigger rebuilds:

```
# Example trigger sequence
1. Edit source file (e.g., mslsupp.c)
2. Save file
3. objdiff detects change in watched file
4. objdiff executes: make build/src/MetroTRK/mslsupp.o
5. objdiff reloads the diff
```

Sources: [objdiff-cli/src/cmd/diff.rs:354-395](), [README.md:133-142]()

## Cross-Platform Support

objdiff works on multiple platforms:

- Windows
- Linux
- macOS

And supports multiple CPU architectures:

- ARM (GBA, DS, 3DS)
- ARM64 (Switch)
- MIPS (N64, PS1, PS2, PSP)
- PowerPC (GameCube, Wii)
- SuperH (Saturn, Dreamcast)
- x86 (COFF only)

Sources: [.github/workflows/build.yaml:97-143](), [README.md:17-25]()

## Output Formats

When using one-shot mode or the report command, objdiff can output in various formats:

- **JSON**: Compact JSON output
- **JSON-pretty**: Formatted JSON for readability
- **Protobuf**: Binary protocol buffer format

These formats are useful for:
- Integration with other tools
- Saving diff results for later analysis
- Automating decompilation workflows

Sources: [objdiff-cli/src/cmd/diff.rs:196-221](), [objdiff-cli/src/cmd/report.rs:154-156]()

## Conclusion

objdiff provides powerful tools for comparing object files, which is essential for decompilation projects. By leveraging the approaches detailed in this guide, you can efficiently track your progress, identify differences between your implementation and the target, and streamline your decompilation workflow.

For more detailed information on configuring objdiff projects, see [Project Configuration](#5.1), and for specific decompilation workflow examples, refer to [Workflow Examples](#5.2).

---

