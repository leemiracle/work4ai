<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_ida.py](sourceimp_ida.py)
- [srcbindiff.py](srcbindiff.py)

</details>



This page provides an overview of how to set up and use Pigaios for matching source code to binaries. For detailed installation instructions, see [Installation and Dependencies](#2.1). For a complete walkthrough of the workflow, see [Quick Start Tutorial](#2.2).

## Purpose and Scope

Pigaios operates in two distinct phases: **source code processing** (offline) and **binary matching** (in IDA Pro). This page introduces both phases and shows you how to get started with the basic workflow. For architectural details, see [Architecture Overview](#3).

## Prerequisites

Before using Pigaios, you need:

| Component | Required | Purpose |
|-----------|----------|---------|
| Python CLang bindings | Yes | Parse C/C++ source code AST |
| IDA Pro | Yes | Binary analysis and feature extraction |
| Colorama | No | Terminal color output |
| SciKit-Learn | No | Machine learning enhancement |

See [Installation and Dependencies](#2.1) for detailed installation steps.

**Sources:** [README.md:22-40]()

## Two-Phase Workflow

Pigaios separates source processing from binary analysis, allowing you to process source code once and match it against multiple binaries:

```mermaid
graph LR
    subgraph Phase1["Phase 1: Source Processing (Command Line)"]
        SRC["Source Code<br/>Directory"]
        CREATE["srcbindiff.py -create<br/>CSBDProject"]
        PROJ["sbd.project<br/>Configuration File"]
        EXPORT["srcbindiff.py -export<br/>CSBDExporter"]
        SRCDB["source.sqlite<br/>Features Database"]
        
        SRC --> CREATE
        CREATE --> PROJ
        PROJ --> EXPORT
        EXPORT --> SRCDB
    end
    
    subgraph Phase2["Phase 2: Binary Matching (IDA Pro)"]
        BIN["Binary in IDA<br/>.idb/.i64"]
        BINEXP["sourcexp_ida.py<br/>CBinaryToSourceExporter"]
        BINDB["binary.sqlite<br/>Features Database"]
        IMPORT["sourceimp_ida.py<br/>CIDABinaryToSourceImporter"]
        CHOOSER["CDiffChooser<br/>Interactive Results"]
        
        BIN --> BINEXP
        BINEXP --> BINDB
        SRCDB -.->|"User selects"| IMPORT
        BINDB --> IMPORT
        IMPORT --> CHOOSER
    end
```

**Sources:** [README.md:42-137](), [srcbindiff.py:1-205](), [sourceimp_ida.py:420-616]()

## Core Tools and Components

### Command-Line Tools

**srcbindiff.py** - Source code project manager and exporter

| Command | Class | Purpose |
|---------|-------|---------|
| `-create` | `CSBDProject` | Scan directory and create `sbd.project` configuration |
| `-export` | `CSBDExporter` | Parse source files and export to SQLite |
| `-project <file>` | - | Specify custom project file (default: `sbd.project`) |

Key implementation: [srcbindiff.py:50-132]()

**Sources:** [srcbindiff.py:134-156](), [srcbindiff.py:50-105]()

### IDA Pro Plugins

**sourcexp_ida.py** - Binary feature extraction (optional, auto-created if needed)

- Class: `CBinaryToSourceExporter`
- Extracts functions, callgraphs, constants from IDA database
- Creates `<idb_name>-src.sqlite` in same directory as IDB

**sourceimp_ida.py** - Main matching and import plugin

| Component | Class | Purpose |
|-----------|-------|---------|
| Configuration Dialog | `CSrcDiffDialog` | Select source DB, set thresholds, configure options |
| Matching Engine | `CIDABinaryToSourceImporter` | Find and score matches between source and binary |
| Results Viewer | `CDiffChooser` | Interactive chooser for reviewing/importing matches |

Key implementation: [sourceimp_ida.py:99-120](), [sourceimp_ida.py:420-616](), [sourceimp_ida.py:262-418]()

**Sources:** [sourceimp_ida.py:1-668]()

## Basic Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant srcbindiff
    participant sbd.project
    participant CClangExporter
    participant source.sqlite
    participant IDA
    participant sourceimp_ida
    participant CDiffChooser

    Note over User,CDiffChooser: Phase 1: Source Processing
    User->>srcbindiff: Run with -create flag
    srcbindiff->>sbd.project: Create configuration
    User->>sbd.project: Edit CFLAGS, file list
    User->>srcbindiff: Run with -export flag
    srcbindiff->>CClangExporter: Parse source files
    CClangExporter->>source.sqlite: Export features

    Note over User,CDiffChooser: Phase 2: Binary Matching
    User->>IDA: Open binary
    User->>sourceimp_ida: Run plugin
    sourceimp_ida->>User: Show CSrcDiffDialog
    User->>sourceimp_ida: Select source.sqlite
    sourceimp_ida->>CDiffChooser: Display matches
    User->>CDiffChooser: Review, diff, import symbols
```

**Sources:** [README.md:42-137](), [srcbindiff.py:158-204](), [sourceimp_ida.py:618-667]()

## Configuration Files

### Project File (sbd.project)

Generated by `srcbindiff.py -create` and structured using Python's `ConfigParser`:

| Section | Key Fields | Purpose |
|---------|------------|---------|
| `[GENERAL]` | `includes` | Clang system headers path |
| | `inlines` | Whether to analyze inline functions |
| `[PROJECT]` | `cflags`, `cxxflags` | Compiler flags for parsing |
| | `export-file` | Output SQLite database name |
| | `export-header` | Generated header file for definitions |
| `[FILES]` | `path/to/file.c` | Source files to process (1=enabled, 0=disabled) |

Implementation: [srcbindiff.py:59-105]()

**Sources:** [README.md:54-87](), [srcbindiff.py:50-105]()

### IDA Configuration Dialog (CSrcDiffDialog)

The `sourceimp_ida.py` plugin presents a configuration dialog with these options:

| Field | Type | Purpose |
|-------|------|---------|
| Database | File path | Source SQLite database to match against |
| Indent command | String | Command for formatting code (e.g., `indent -kr`) |
| Calculations ratio | Float | Minimum score to consider match valid (0=auto) |
| Display ratio | Float | Minimum score to display match (0=auto) |
| Use decompiler | Checkbox | Enable Hex-Rays for enhanced matching |
| Python script | File path | Project-specific customization hooks |

Implementation: [sourceimp_ida.py:99-120](), [sourceimp_ida.py:621-639]()

**Sources:** [sourceimp_ida.py:99-120](), [sourceimp_ida.py:618-649]()

## File Outputs and Artifacts

```mermaid
graph TB
    subgraph Inputs["Input Files"]
        SRCS["Source files<br/>.c, .cpp, .h"]
        IDB["IDA database<br/>.idb, .i64"]
    end
    
    subgraph Intermediates["Intermediate Artifacts"]
        PROJ["sbd.project<br/>ConfigParser format"]
        SRCDB["source.sqlite<br/>Source features DB"]
        BINDB["binary-src.sqlite<br/>Binary features DB"]
    end
    
    subgraph Outputs["Final Outputs"]
        EXPORTH["source-exported.h<br/>Type definitions"]
        MATCHES["Match results<br/>in CDiffChooser"]
        SYMBOLS["Imported symbols<br/>in IDA database"]
    end
    
    SRCS -->|"srcbindiff.py -create"| PROJ
    PROJ -->|"srcbindiff.py -export"| SRCDB
    SRCDB --> EXPORTH
    
    IDB -->|"sourcexp_ida.py<br/>(auto or manual)"| BINDB
    
    SRCDB -->|"sourceimp_ida.py"| MATCHES
    BINDB -->|"sourceimp_ida.py"| MATCHES
    
    MATCHES -->|"Import selected"| SYMBOLS
    SYMBOLS --> IDB
```

**Sources:** [srcbindiff.py:77-86](), [sourceimp_ida.py:488-500](), [sourceimp_ida.py:598-616]()

## Database Schema Overview

Both source and binary SQLite databases share a common schema with parallel tables:

| Table | Purpose | Populated By |
|-------|---------|--------------|
| `functions` | Function metadata (name, prototype, conditions, loops, etc.) | `CClangExporter` / `CBinaryToSourceExporter` |
| `callgraph` | Caller-callee relationships | Both exporters |
| `constants` | Literal values and external references | Both exporters |
| `definitions` | Structs, enums, typedefs | `CClangExporter` only |
| `version` | Schema version tracking | Both exporters |

The matching engine (`CIDABinaryToSourceImporter`) attaches the source database with `ATTACH` and queries across both using `src.` and `main.` prefixes.

For detailed schema documentation, see [Database Schema Reference](#10.3).

**Sources:** [sourceimp_ida.py:577-578](), Architecture diagrams

## Quick Start Checklist

1. **Install dependencies** - See [Installation and Dependencies](#2.1)
   - Python CLang bindings (required)
   - IDA Pro (required)
   - Optional: Colorama, SciKit-Learn

2. **Process source code**
   ```bash
   cd /path/to/source/code
   srcbindiff.py -create          # Generate sbd.project
   # Edit sbd.project as needed
   srcbindiff.py -export          # Create source.sqlite
   ```

3. **Match in IDA Pro**
   - Open target binary in IDA
   - Run `sourceimp_ida.py` via File → Script File
   - Select the generated `source.sqlite`
   - Review matches in `CDiffChooser`
   - Import symbols as needed

For a detailed walkthrough with example output, see [Quick Start Tutorial](#2.2).

**Sources:** [README.md:42-137](), [srcbindiff.py:134-156](), [sourceimp_ida.py:618-667]()

## Common First-Time Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Python CLang bindings aren't installed!" | Missing Clang library | Install `python-clang` or `pip install clang-5` |
| Compilation errors in export | Missing headers or wrong CFLAGS | Edit `cflags`/`cxxflags` in `sbd.project` |
| No matches found | Different versions or architectures | Check that source version matches binary |
| Empty database after export | All files disabled in `[FILES]` | Set files to `1` in `sbd.project` |
| "Cannot find source database" | Wrong file selected | Ensure you select `.sqlite` file, not `.idb` |

**Sources:** [README.md:89-119](), [srcbindiff.py:109-132]()

## Next Steps

- **For installation details:** See [Installation and Dependencies](#2.1) for platform-specific setup instructions
- **For complete workflow:** See [Quick Start Tutorial](#2.2) for a step-by-step example with Zlib
- **For architecture understanding:** See [Architecture Overview](#3) to understand the system design
- **For advanced usage:** See [Customization Hooks](#8.4) to learn about project-specific customizations

**Sources:** [README.md:1-159]()

---

