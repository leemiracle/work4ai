<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/mapfile_parser · page 5 CLI Frontends · fetched 2026-11-16 -->

# CLI Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mapfile_parser/__main__.py](src/mapfile_parser/__main__.py)
- [src/mapfile_parser/frontends/__init__.py](src/mapfile_parser/frontends/__init__.py)

</details>



The `mapfile_parser` library includes a suite of command-line utilities designed to facilitate decompilation workflows. These frontends provide high-level functionality such as progress tracking, symbol lookup, and binary comparison by leveraging the underlying parsing engine.

### Dispatch Mechanism

The CLI is unified under a single entry point: `mapfile_parser.__main__.py`. This script uses `argparse` to dispatch commands to specific frontend modules.

*   **Subparser Pattern**: Each frontend module must implement an `addSubparser` function. This function registers the frontend's specific arguments and flags to the main parser [src/mapfile_parser/__main__.py:51-59]().
*   **Execution Flow**: When a command is invoked, the `mapfileParserMain` function parses the arguments and executes the callback associated with the selected subparser (stored in `args.func`) [src/mapfile_parser/__main__.py:61-62]().

### Auto-Configuration with decomp.yaml

A key feature of the CLI is its integration with the `decomp_settings` project. The dispatcher automatically attempts to locate a `decomp.yaml` file in the working directory [src/mapfile_parser/__main__.py:16-19]().

If a configuration is found:
1.  **Argument Inference**: Parameters like map file paths, expected ROM paths, and base directory structures are automatically filled [src/mapfile_parser/__main__.py:27-29]().
2.  **Version Selection**: For projects targeting multiple versions of a binary, a `--version` argument is added to allow switching between configurations defined in the YAML [src/mapfile_parser/__main__.py:30-32]().

#### CLI Dispatch Architecture

The following diagram illustrates how the `__main__` entry point delegates tasks to specialized frontends.

**CLI Command Routing**
```mermaid
graph TD
    subgraph "Entry Point Space"
        MAIN["__main__.py"]
        CONFIG["decomp_settings.scan_for_config()"]
    end

    subgraph "Frontend Space"
        subgraph "Analysis & Diffing"
            SYM["sym_info"]
            DIFF["first_diff"]
        end
        
        subgraph "Progress & Reporting"
            PROG["progress"]
            FROG["upload_frogress"]
            OBJ["objdiff_report"]
        end
        
        subgraph "Export & Validation"
            JSON["jsonify"]
            CSV["symbol_sizes_csv"]
            BSS["bss_check"]
            PJ64["pj64_syms"]
        end
    end

    MAIN --> CONFIG
    MAIN -- "args.func(args, decompConfig)" --> SYM
    MAIN -- "args.func(args, decompConfig)" --> DIFF
    MAIN -- "args.func(args, decompConfig)" --> PROG
    MAIN -- "args.func(args, decompConfig)" --> FROG
    MAIN -- "args.func(args, decompConfig)" --> OBJ
    MAIN -- "args.func(args, decompConfig)" --> JSON
    MAIN -- "args.func(args, decompConfig)" --> CSV
    MAIN -- "args.func(args, decompConfig)" --> BSS
    MAIN -- "args.func(args, decompConfig)" --> PJ64
```
Sources: [src/mapfile_parser/__main__.py:14-63](), [src/mapfile_parser/frontends/__init__.py:9-17]()

---

### Frontend Groups

The frontends are categorized based on their primary role in a decompilation project.

#### [Symbol Lookup and Binary Diffing (sym_info, first_diff)](#5.1)
These tools focus on inspecting the map file and comparing the resulting binary against a target. `sym_info` allows for rapid querying of VRAM/VROM addresses, while `first_diff` identifies the exact point where a built ROM diverges from the base ROM.

#### [Progress Tracking and Symbol Export (progress, pj64_syms)](#5.2)
Tools for measuring project completion. `progress` calculates statistics by checking for the existence of assembly files vs. compiled C files. `pj64_syms` exports the map data into a format compatible with the Project64 emulator debugger.

#### [Data Export (jsonify, symbol_sizes_csv)](#5.3)
Utility scripts for converting complex map file structures into standard data formats. `jsonify` provides a full JSON representation of the `MapFile` object, and `symbol_sizes_csv` generates summaries of file and symbol sizes for spreadsheet analysis.

#### [BSS Validation and Objdiff Reporting (bss_check, objdiff_report)](#5.4)
Validation tools for ensuring binary consistency. `bss_check` ensures that the BSS section (uninitialized data) has not been reordered, which is critical for matching. `objdiff_report` generates reports compatible with `objdiff` and GitHub Actions to track function-level matching status.

#### [Frogress Integration (upload_frogress)](#5.5)
A specialized wrapper for the `progress` tool that formats the resulting statistics and uploads them to a `frogress` server instance for public progress tracking.

---

### Implementation Pattern

Every frontend follows a consistent internal structure to remain compatible with the main dispatcher:

| Component | Role |
| :--- | :--- |
| `addSubparser(subparsers, decompConfig)` | Defines the CLI flags. Uses `decompConfig` to set default values. |
| `processArguments(args)` | Extracts and validates the arguments from the `argparse.Namespace`. |
| `do[FrontendName](...)` | The core logic function that performs the work (e.g., `doJsonify`). |

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Layer"
        CLI_ARGS["argparse.Namespace"]
    end

    subgraph "Frontend Implementation"
        SUB["addSubparser()"]
        PROC["processArguments()"]
        LOGIC["doAction()"]
    end

    subgraph "Core Library"
        MAP["MapFile"]
    end

    CLI_ARGS --> PROC
    PROC --> LOGIC
    LOGIC --> MAP
```
Sources: [src/mapfile_parser/__main__.py:51-62](), [README.md:92-127]()

---

