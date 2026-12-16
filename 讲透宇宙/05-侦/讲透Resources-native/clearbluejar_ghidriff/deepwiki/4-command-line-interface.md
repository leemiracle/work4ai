<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidriff/__main__.py](ghidriff/__main__.py)
- [setup.cfg](setup.cfg)
- [tests/test_gdt.py](tests/test_gdt.py)
- [tests/test_gzfs.py](tests/test_gzfs.py)

</details>



The Command Line Interface (CLI) provides the primary user interface for ghidriff, enabling binary diffing operations through a single command. This document covers the argument parsing system, configuration options, and execution workflow from command invocation to diff output generation.

For information about the underlying diffing engines, see [Diffing Implementations](#3). For development environment setup, see [Development Environment](#5).

## CLI Architecture and Flow

The ghidriff CLI follows a structured workflow from argument parsing through engine execution to output generation.

### Command Line Entry Point Flow

```mermaid
flowchart TD
    CLI["ghidriff command"] --> MAIN["__main__.py:main()"]
    MAIN --> PARSER["get_parser()"]
    PARSER --> GHIDRA_ARGS["GhidraDiffEngine.add_ghidra_args_to_parser()"]
    GHIDRA_ARGS --> PARSE["parser.parse_args()"]
    PARSE --> VALIDATE["Binary Path Validation"]
    VALIDATE --> PATHS["Path Resolution & Setup"]
    PATHS --> ENGINE["Engine Class Selection"]
    ENGINE --> INSTANTIATE["DiffEngine Instantiation"]
    INSTANTIATE --> SETUP["d.setup_project()"]
    SETUP --> ANALYZE["d.analyze_project()"]
    ANALYZE --> DIFF["d.diff_bins()"]
    DIFF --> OUTPUT["d.dump_pdiff_to_path()"]
```

**Sources:** [ghidriff/__main__.py:1-112](), [ghidriff/parser.py](), [README.md:140-224]()

### Argument Parser Architecture

The CLI uses a modular argument parsing system that separates core ghidriff options from Ghidra-specific configuration.

```mermaid
flowchart LR
    subgraph "Argument Processing"
        GET_PARSER["get_parser()"] --> BASE_ARGS["Base Arguments<br/>• engine<br/>• output_path<br/>• summary"]
        BASE_ARGS --> GHIDRA_ARGS["add_ghidra_args_to_parser()"]
        GHIDRA_ARGS --> FULL_PARSER["Complete ArgumentParser"]
    end
    
    subgraph "Engine Classes"
        GET_ENGINES["get_engine_classes()"] --> ENGINE_MAP["engines = {<br/>'SimpleDiff': SimpleDiff,<br/>'StructualGraphDiff': StructualGraphDiff,<br/>'VersionTrackingDiff': VersionTrackingDiff<br/>}"]
    end
    
    FULL_PARSER --> ARGS["args = parser.parse_args()"]
    ENGINE_MAP --> SELECT["DiffEngine = engines[args.engine]"]
```

**Sources:** [ghidriff/__main__.py:14-18](), [ghidriff/parser.py:6](), [ghidriff/__main__.py:55-56]()

## Basic Usage Pattern

The fundamental ghidriff command requires only two binary paths:

```bash
ghidriff old_binary new_binary
```

The CLI automatically handles project creation, binary analysis, and diff output generation. All configuration uses sensible defaults while allowing extensive customization through optional parameters.

### Positional Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `old` | Path to old version of binary | `ntoskrnl.exe.old` |
| `new` | Path(s) to new version(s) of binary | `ntoskrnl.exe.new` |

Multiple new binaries can be provided for sequential diffing, with each compared against the previous version in chronological order.

**Sources:** [README.md:152-154](), [ghidriff/__main__.py:45-47]()

## Command Line Options

### Core Options

```mermaid
graph TD
    subgraph "Engine Selection"
        ENGINE["--engine"] --> SIMPLE["SimpleDiff"]
        ENGINE --> STRUCT["StructualGraphDiff"]  
        ENGINE --> VERSION["VersionTrackingDiff<br/>(default)"]
    end
    
    subgraph "Output Configuration"
        OUTPUT_PATH["-o, --output-path"] --> OUTPUT_DIR["ghidriffs/"]
        SUMMARY["--summary"] --> SUMMARY_DIFF["Add summary diff"]
        MD_TITLE["--md-title"] --> TITLE_OVERRIDE["Custom markdown title"]
        SXS["--sxs"] --> SIDE_BY_SIDE["Side-by-side HTML output"]
    end
    
    subgraph "Analysis Control"
        FORCE_ANALYSIS["--force-analysis"] --> REANALYZE["Force new analysis"]
        FORCE_DIFF["--force-diff"] --> IGNORE_MISMATCH["Ignore arch/symbol mismatch"]
        NO_SYMBOLS["--no-symbols"] --> DISABLE_SYMBOLS["Turn off symbol analysis"]
    end
```

**Sources:** [README.md:158-163](), [ghidriff/__main__.py:20-21]()

### Ghidra Project Options

The CLI provides extensive control over Ghidra project configuration and binary analysis settings.

| Option | Default | Description |
|--------|---------|-------------|
| `-p, --project-location` | `ghidra_projects` | Ghidra project directory |
| `-n, --project-name` | `ghidriff` | Base project name |
| `-s, --symbols-path` | `symbols` | Symbol store directory |
| `-g, --gzfs-path` | `gzfs` | GZF storage location |
| `--ba, --base-address` | None | Custom base address (hex or decimal) |
| `--program-options` | None | JSON file with analyzer settings |

**Sources:** [README.md:174-187](), [ghidriff/__main__.py:30-43]()

### Engine and Analysis Options

| Option | Default | Description |
|--------|---------|-------------|
| `--threaded/--no-threaded` | True | Enable threaded execution |
| `--min-func-len` | 10 | Minimum function length for diffing |
| `--use-calling-counts/--no-use-calling-counts` | False | Include call reference counts |
| `--bsim/--no-bsim` | True | Use BSIM correlation |
| `--bsim-full/--no-bsim-full` | False | Full BSIM matching (slower) |
| `--gdt` | [] | GDT files for analysis |

**Sources:** [README.md:188-206](), [tests/test_gdt.py:45-46]()

## Path Resolution and Configuration

The CLI implements intelligent path resolution that creates output-relative paths when defaults are used, while respecting absolute paths when explicitly provided.

### Path Resolution Logic

```mermaid
flowchart TD
    subgraph "Path Processing"
        CHECK_DEFAULT{"Is default value?"}
        CHECK_DEFAULT -->|Yes| RELATIVE["output_path / default"]
        CHECK_DEFAULT -->|No| ABSOLUTE["Path(args.path)"]
        
        RELATIVE --> PROJECT_PATH["project_path"]
        RELATIVE --> SYMBOLS_PATH["symbols_path"] 
        RELATIVE --> GZFS_PATH["gzfs_path"]
        RELATIVE --> LOG_PATH["engine_log_path"]
        
        ABSOLUTE --> PROJECT_PATH
        ABSOLUTE --> SYMBOLS_PATH
        ABSOLUTE --> GZFS_PATH
        ABSOLUTE --> LOG_PATH
    end
    
    subgraph "Binary Validation"
        BINARY_PATHS["binary_paths = args.old + args.new"]
        BINARY_PATHS --> EXISTS_CHECK["Path.exists() for all"]
        EXISTS_CHECK -->|Missing| ERROR["FileNotFoundError"]
        EXISTS_CHECK -->|Valid| PROJECT_NAME["Generate project_name"]
    end
```

**Sources:** [ghidriff/__main__.py:23-43](), [ghidriff/__main__.py:49-53]()

## Engine Instantiation and Configuration

The CLI creates a fully configured diffing engine instance with all parsed arguments, handling complex parameter mapping between CLI options and engine constructor parameters.

### Engine Configuration Mapping

```mermaid
graph LR
    subgraph "CLI Arguments"
        ARGS["Parsed Arguments"] --> ENGINE_ARGS["Engine Constructor Args"]
    end
    
    subgraph "Engine Constructor"
        ENGINE_ARGS --> VERBOSE["verbose=True"]
        ENGINE_ARGS --> THREADED["threaded=args.threaded"]
        ENGINE_ARGS --> RAM["max_ram_percent=args.max_ram_percent"]
        ENGINE_ARGS --> JVM_FLAGS["print_jvm_flags=args.print_flags"]
        ENGINE_ARGS --> JVM_ARGS["jvm_args=args.jvm_args"]
        ENGINE_ARGS --> FORCE_ANALYSIS["force_analysis=args.force_analysis"]
        ENGINE_ARGS --> FORCE_DIFF["force_diff=args.force_diff"]
        ENGINE_ARGS --> LOG_LEVEL["engine_log_level=args.log_level"]
        ENGINE_ARGS --> BASE_ADDR["base_address=args.base_address"]
    end
    
    subgraph "Engine Instance"
        VERBOSE --> DIFF_ENGINE["DiffEngine Instance"]
        THREADED --> DIFF_ENGINE
        RAM --> DIFF_ENGINE
        JVM_FLAGS --> DIFF_ENGINE
        JVM_ARGS --> DIFF_ENGINE
        FORCE_ANALYSIS --> DIFF_ENGINE
        FORCE_DIFF --> DIFF_ENGINE
        LOG_LEVEL --> DIFF_ENGINE
        BASE_ADDR --> DIFF_ENGINE
    end
```

**Sources:** [ghidriff/__main__.py:58-78]()

## Execution Workflow

Once configured, the CLI orchestrates the complete diffing workflow through the engine instance.

### Project Setup and Analysis Pipeline

```mermaid
sequenceDiagram
    participant CLI as "CLI Main"
    participant Engine as "DiffEngine"
    participant Ghidra as "Ghidra Project"
    participant Output as "Output Generation"
    
    CLI->>Engine: setup_project(binary_paths, project_path, project_name, symbols_path, gzfs_path)
    Engine->>Ghidra: Create/Open Project
    Ghidra->>Engine: Project Ready
    
    CLI->>Engine: analyze_project()
    Engine->>Ghidra: Import Binaries
    Engine->>Ghidra: Run Analysis
    Ghidra->>Engine: Analysis Complete
    
    loop For each diff pair
        CLI->>Engine: diff_bins(old_path, new_path)
        Engine->>Engine: Run Correlators
        Engine->>CLI: pdiff object
        
        CLI->>CLI: json.dumps(pdiff)
        CLI->>Engine: validate_diff_json(pdiff_json)
        CLI->>Engine: dump_pdiff_to_path(diff_name, pdiff, output_path, options)
        Engine->>Output: Generate .md, .json, .html files
    end
```

**Sources:** [ghidriff/__main__.py:80-108]()

## Advanced Configuration Examples

### Custom Base Address for Firmware

For firmware or bootloader analysis requiring specific memory layout:

```bash
ghidriff --base-address 0x80000 firmware_v1.bin firmware_v2.bin
```

**Sources:** [README.md:276-278]()

### Custom Analyzer Settings

Using program options JSON file for specific analyzer configuration:

```bash
ghidriff --program-options custom_analyzers.json binary1 binary2
```

The program options file structure supports full Ghidra analyzer configuration with nested settings for each analyzer component.

**Sources:** [README.md:232-270]()

### JVM Memory Tuning

For large binary analysis requiring additional memory allocation:

```bash
ghidriff --max-ram-percent 80 --print-flags ntoskrnl_old.exe ntoskrnl_new.exe
```

**Sources:** [README.md:213-217]()

## Output Generation and Validation

The CLI automatically generates multiple output formats and validates the resulting JSON structure before writing files.

### Output File Generation

```mermaid
graph TD
    PDIFF["pdiff object"] --> JSON_DUMP["json.dumps(pdiff)"]
    JSON_DUMP --> VALIDATE["validate_diff_json()"]
    VALIDATE --> DIFF_NAME["Generate diff_name"]
    DIFF_NAME --> DUMP["dump_pdiff_to_path()"]
    
    subgraph "Output Files"
        DUMP --> MD_FILE[".ghidriff.md"]
        DUMP --> JSON_FILE[".ghidriff.json"] 
        DUMP --> HTML_FILE[".side-by-side.html<br/>(if --sxs)"]
    end
```

**Sources:** [ghidriff/__main__.py:95-107]()

---

