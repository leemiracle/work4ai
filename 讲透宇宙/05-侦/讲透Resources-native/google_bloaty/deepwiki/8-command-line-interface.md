<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 8 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/using.md](doc/using.md)
- [regen-readme.py](regen-readme.py)
- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.proto](src/bloaty.proto)
- [src/bloaty_package.bloaty](src/bloaty_package.bloaty)
- [src/main.cc](src/main.cc)
- [tests/README.md](tests/README.md)
- [tests/bloaty_misc_test.cc](tests/bloaty_misc_test.cc)
- [tests/bloaty_test.cc](tests/bloaty_test.cc)
- [tests/test.h](tests/test.h)
- [tests/testdata/fuzz_corpus/7069a01603ddcf775682ee40d6814f4e5559bb5a](tests/testdata/fuzz_corpus/7069a01603ddcf775682ee40d6814f4e5559bb5a)
- [tests/testdata/misc/04-go-binary-with-ref-addr.bin](tests/testdata/misc/04-go-binary-with-ref-addr.bin)
- [tests/testdata/misc/05-implicit-const-and-line-strp.bin](tests/testdata/misc/05-implicit-const-and-line-strp.bin)

</details>



This page documents the command line interface for Bloaty McBloatface, a binary size analyzer. It covers command line options, argument processing, and usage patterns to help you effectively use Bloaty for analyzing binary files. For information about the internal workings of Bloaty, see [Core Architecture](#2).

## Overview

Bloaty McBloatface can be invoked from the command line to analyze binary files and understand what contributes to their size. Its command line interface supports various options for analysis configuration, output formatting, and debugging.

```
bloaty [OPTION]... FILE... [-- BASE_FILE...]
```

The main command line processing flow is as follows:

```mermaid
flowchart TD
    A["Command line arguments"] --> B["ParseOptions()"]
    B --> C["Options & OutputOptions objects"]
    C --> D["BloatyMain()"]
    D --> E["RollupOutput"]
    E --> F["Output.Print()"]
    F --> G["Formatted results"]
```

Sources: [src/main.cc:20-47]()

## Command Line Arguments

### Input Files

Input files are specified as positional arguments. You can provide multiple files to analyze them together:

```
bloaty file1.o file2.o file3.o
```

For diff mode, separate base files with a double dash:

```
bloaty new_binary -- old_binary
```

Sources: [src/bloaty.proto:20-25](), [doc/using.md:143-179]()

### Basic Options

| Option | Description |
|--------|-------------|
| `-d SOURCE[,SOURCE...]` | Comma-separated list of data sources to scan (e.g., symbols, sections) |
| `-n NUM` | Number of rows to show per level before collapsing others (0 for unlimited, default: 20) |
| `-s SORTBY` | Sort by VM size (`vm`), file size (`file`), or both (`both`, default) |
| `-w` | Wide output; don't truncate long labels |
| `-c FILE` | Load configuration from the specified file |
| `--help` | Display help message and exit |
| `--list-sources` | Show available data sources and exit |

Sources: [doc/using.md:86-128](), [src/bloaty.proto:39-59]()

### Output Format Options

| Option | Description |
|--------|-------------|
| `--csv` | Output in CSV format instead of human-readable |
| `--tsv` | Output in TSV format instead of human-readable |
| `--domain=DOMAIN` | Which domains to show: `vm`, `file`, or `both` (default) |

Sources: [doc/using.md:97-117](), [src/bloaty.cc:690-705]()

### Analysis Options

| Option | Description |
|--------|-------------|
| `--debug-file=FILE` | Use this file for debug symbols and/or symbol table |
| `--source-map=ID=FILE` | Use this source map file for the binary |
| `-C MODE` or `--demangle=MODE` | How to demangle symbols: `none`, `short` (default), or `full` |
| `--disassemble=FUNCTION` | Disassemble the specified function (experimental) |
| `--source-filter=PATTERN` | Only show keys with names matching this pattern |

Sources: [doc/using.md:98-130](), [src/bloaty.proto:30-80]()

### Debug Options

| Option | Description |
|--------|-------------|
| `--debug-vmaddr=ADDR` | Print extended debugging for the given VM address |
| `--debug-fileoff=OFF` | Print extended debugging for the given file offset |
| `-v` | Verbose output; add more v's (-vv, -vvv) for even more detail |
| `--dump-raw-map` | Dump raw memory map instead of printing normal output |

Sources: [doc/using.md:132-140](), [src/bloaty.proto:66-80]()

## CLI Processing Architecture

The command line interface is implemented with the following components:

```mermaid
flowchart TD
    A["main()\nsrc/main.cc"] --> B["ParseOptions()\nParse CLI arguments"]
    B --> C["Options\nsrc/bloaty.proto"]
    B --> D["OutputOptions"]
    
    C --> E["BloatyMain()\nMain analysis function"]
    D --> F["RollupOutput.Print()\nFormat and display results"]
    
    E --> G["InputFileFactory\nOpens binary files"]
    E --> H["RollupOutput\nStores analysis results"]
    
    subgraph "CLI Processing Flow"
        A
        B
        C
        D
    end
    
    subgraph "Core Analysis"
        E
        G
        H
    end
    
    subgraph "Output Generation"
        F
    end
```

Sources: [src/main.cc:20-47](), [src/bloaty.cc:583-887]()

## CLI to Core Data Structures

The command line options are mapped to internal data structures that control Bloaty's behavior:

```mermaid
flowchart LR
    subgraph "Command Line Arguments"
        A["Input Files"]
        B["Data Sources (-d)"]
        C["Output Format (--csv)"]
        D["Analysis Options"]
    end
    
    subgraph "Core Data Structures"
        E["Options\n(src/bloaty.proto)"]
        F["OutputOptions"]
        G["RollupOutput"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> E
    
    E --> H["BloatyMain()\nsrc/bloaty.cc"]
    F --> I["RollupOutput.Print()\nsrc/bloaty.cc"]
    
    H --> G
    G --> I
```

Sources: [src/bloaty.proto:19-81](), [src/main.cc:20-47]()

## Common Usage Patterns

### Basic Analysis

Analyze a binary to see what's contributing to its size:

```
bloaty binary_file
```

This will use the default "sections" data source and display results in a human-readable format.

### Using Different Data Sources

Analyze with specific data sources:

```
bloaty -d symbols,compileunits binary_file
```

This creates a hierarchical breakdown by symbols within compile units.

### Differential Analysis

Compare sizes between two binaries:

```
bloaty new_binary -- old_binary
```

This shows what changed in size between old_binary and new_binary.

### Using Debug Information

Analyze a stripped binary with separate debug information:

```
bloaty --debug-file=binary.debug binary.stripped
```

### Custom Output Format

Customize the output with various options:

```
bloaty -n 30 -s vm --csv binary_file
```

This shows up to 30 items per level, sorted by VM size, in CSV format.

Sources: [doc/using.md:35-180](), [README.md:36-54]()

## Examples

### Basic Size Analysis

```
$ bloaty bloaty
    FILE SIZE        VM SIZE    
 --------------  -------------- 
  30.0%  8.85Mi   0.0%       0    .debug_info
  24.7%  7.29Mi   0.0%       0    .debug_loc
  12.8%  3.79Mi   0.0%       0    .debug_str
   9.7%  2.86Mi  42.8%  2.86Mi    .rodata
   6.9%  2.03Mi  30.3%  2.03Mi    .text
   # ... other sections ...
 100.0%  29.5Mi 100.0%  6.69Mi    TOTAL
```

### Hierarchical Analysis

```
$ bloaty -d segments,sections bloaty
    FILE SIZE        VM SIZE    
 --------------  -------------- 
  80.7%  23.8Mi   0.0%       0    [Unmapped]
    37.2%  8.85Mi   NAN%       0    .debug_info
    30.6%  7.29Mi   NAN%       0    .debug_loc
    # ... other unmapped sections ...
  10.9%  3.21Mi  47.9%  3.21Mi    LOAD #4 [R]
    89.3%  2.86Mi  89.3%  2.86Mi    .rodata
    # ... other sections in this segment ...
  # ... other segments ...
 100.0%  29.5Mi 100.0%  6.69Mi    TOTAL
```

### Size Diff

```
$ bloaty new_binary -- old_binary
     VM SIZE                     FILE SIZE
 --------------               --------------
   +19%  +349Ki .text          +349Ki   +19%
  +3.5% +57.1Ki .rodata       +57.1Ki  +3.5%
 +28e3% +53.9Ki .data         +53.9Ki +28e3%
  # ... other changed sections ...
   +11%  +544Ki TOTAL         +1.52Mi  +4.6%
```

Sources: [doc/using.md:8-179]()

## Integration with the Rest of Bloaty

The Command Line Interface sits at the top level of Bloaty's architecture, providing a way for users to invoke the core functionality:

```mermaid
flowchart TD
    A["Command Line Interface\nsrc/main.cc"] --> B["Option Parsing\nParseOptions()"]
    B --> C["BloatyMain()\nsrc/bloaty.cc"]
    
    C --> D["File Format Parsers\nELF, Mach-O, PE, WASM"]
    C --> E["Data Sources\nSegments, Sections, Symbols, etc."]
    C --> F["Memory Map Analysis\nRangeMap, DualMap"]
    
    D --> G["Hierarchical Rollup\nRollupOutput"]
    E --> G
    F --> G
    
    G --> H["Output Formatting\nPretty Print, CSV, TSV"]
```

Sources: [src/main.cc:20-47](), [src/bloaty.cc:590-887]()

## Configuration Files

For complex use cases, you can place options in a configuration file using Protocol Buffers text format and load it with `-c FILE`:

```
# Example config file (my_config.bloaty)
filename: "path/to/binary1"
filename: "path/to/binary2"
data_source: "symbols"
data_source: "sections"
max_rows_per_level: 30
```

Usage:
```
bloaty -c my_config.bloaty
```

Configuration files are especially useful for:
1. When you have too many input files to list on the command line
2. Creating reusable custom data sources

Sources: [doc/using.md:335-362](), [src/bloaty_package.bloaty:1-13]()