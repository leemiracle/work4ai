# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/intro.md](docs/intro.md)
- [reccmp/__init__.py](reccmp/__init__.py)
- [reccmp/compare/pinned_sequences.py](reccmp/compare/pinned_sequences.py)
- [reccmp/cvdump/runner.py](reccmp/cvdump/runner.py)
- [reccmp/difflib.py](reccmp/difflib.py)
- [reccmp/tools/cvdump.py](reccmp/tools/cvdump.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)

</details>



`reccmp` (`recompilation compare`) is a specialized toolchain designed for decompilation projects, specifically targeting C++ binaries [README.md:1-6](). It provides a suite of tools to verify the accuracy of a recompiled codebase against an original binary by matching functions, data, and virtual tables using source code annotations [README.md:8-16]().

The toolchain was originally developed for the [LEGO Island decompilation](https://github.com/isledecomp/isle) and primarily supports 32-bit x86 C++ compiled with legacy versions of MSVC (e.g., 4.20), though support for newer versions is in progress [README.md:1-20]().

### Core Workflow
The `reccmp` workflow bridges the gap between the original binary and the recompiled source code through a series of automated steps:
1.  **Annotation**: Developers add `// FUNCTION: MODULE ADDRESS` comments to the C++ source [README.md:8-14]().
2.  **Configuration**: YAML configuration files define project structure and local paths [README.md:39-44]().
3.  **Comparison**: Tools like `reccmp-reccmp` ingest debug symbols (PDB) and source annotations to generate match percentages and assembly diffs [README.md:68-72]().

Sources: [README.md:1-72]()

### Major Subsystems

The following diagram illustrates how the various components of `reccmp` interact to produce a comparison report, bridging natural language concepts to concrete code entities.

**System Architecture and Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        "Source_Code"["C++ Source (.cpp/.h)"]
        "DecompParser"["DecompParser (reccmp.parser.parser)"]
    end

    subgraph "Binary Space"
        "Orig_Bin"["Original Binary (.dll/.exe)"]
        "Recomp_Bin"["Recompiled Binary (.dll/.exe)"]
        "Recomp_PDB"["Recompiled PDB (.pdb)"]
        "Cvdump"["Cvdump Runner (reccmp.cvdump.runner.Cvdump)"]
    end

    subgraph "Comparison Engine"
        "EntityDb"["Entity Database"]
        "AsmCmp"["Assembly Comparator (reccmp.tools.asmcmp)"]
    end

    "Source_Code" -->|"Annotated Markers"| "DecompParser"
    "DecompParser" -->|"Parsed Entities"| "EntityDb"
    "Recomp_PDB" -->|"Symbol Extraction"| "Cvdump"
    "Cvdump" -->|"Symbol Metadata"| "EntityDb"
    "Orig_Bin" -->|"Raw Bytes"| "AsmCmp"
    "Recomp_Bin" -->|"Raw Bytes"| "AsmCmp"
    "EntityDb" -->|"Matched Addresses"| "AsmCmp"
    "AsmCmp" -->|"Report"| "HTML/JSON Output"
```
Sources: [README.md:8-16](), [reccmp/cvdump/runner.py:53-104]()

### Key Concepts

*   **Annotations**: Special comments (e.g., `// FUNCTION`, `// GLOBAL`, `// VTABLE`) that link source code entities to their original virtual addresses [README.md:8-16]().
*   **Targets**: Named modules defined in project configuration that group an original binary with its source and build artifacts [README.md:34-37]().
*   **Match Percentage**: A metric calculated by comparing the assembly of the recompiled function against the original, normalized for address differences [README.md:37]().

Sources: [README.md:8-45]()

### Tooling Overview

`reccmp` provides several CLI entry points defined in `setup.cfg` for different stages of the decompilation lifecycle:

| Tool | Purpose | Entry Point |
| :--- | :--- | :--- |
| `reccmp-project` | Manages configuration files and detects project targets | `reccmp.tools.project:main` [setup.cfg:37]() |
| `reccmp-reccmp` | The primary comparison tool for functions and assembly | `reccmp.tools.asmcmp:main` [setup.cfg:38]() |
| `reccmp-datacmp` | Compares global data and variables | `reccmp.tools.datacmp:main` [setup.cfg:35]() |
| `reccmp-vtable` | Asserts virtual table correctness | `reccmp.tools.vtable:main` [setup.cfg:42]() |
| `reccmp-cvdump` | Wrapper for CodeView dump extraction | `reccmp.tools.cvdump:main` [setup.cfg:34]() |

**CLI Entry Point Mapping**
```mermaid
graph LR
    "User_CLI"["Terminal / CLI"]
    
    subgraph "reccmp.tools"
        "project.py"["project:main"]
        "asmcmp.py"["asmcmp:main"]
        "datacmp.py"["datacmp:main"]
        "vtable.py"["vtable:main"]
        "cvdump.py"["cvdump:main"]
    end

    "User_CLI" -->|"reccmp-project"| "project.py"
    "User_CLI" -->|"reccmp-reccmp"| "asmcmp.py"
    "User_CLI" -->|"reccmp-datacmp"| "datacmp.py"
    "User_CLI" -->|"reccmp-vtable"| "vtable.py"
    "User_CLI" -->|"reccmp-cvdump"| "cvdump.py"
```
Sources: [setup.cfg:32-43]()

### Child Pages

For detailed technical information, please refer to the following child pages:

*   **[Getting Started](#1.1)**: Detailed instructions on installing the toolchain, initializing a new or existing project, and understanding the configuration files [README.md:22-56]().
*   **[CLI Tools Reference](#1.2)**: A comprehensive guide to all `reccmp-` prefixed commands, their arguments, and typical use cases for comparing functions, data, and vtables [README.md:58-81]().

Sources: [README.md:22-81]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [docs/project_files.md](docs/project_files.md)
- [reccmp/assets/icon.png](reccmp/assets/icon.png)
- [reccmp/assets/icon.svg](reccmp/assets/icon.svg)
- [reccmp/bin/LICENSE.cvdump.txt](reccmp/bin/LICENSE.cvdump.txt)
- [reccmp/project/create.py](reccmp/project/create.py)
- [reccmp/project/util.py](reccmp/project/util.py)
- [reccmp/tools/project.py](reccmp/tools/project.py)
- [tests/test_project.py](tests/test_project.py)

</details>



`reccmp` (recompilation compare) is a technical toolchain designed for decompilation projects, specifically targeting C++ binaries. It allows developers to verify the accuracy of their decompiled code against an original binary by using source code annotations and a multi-tier configuration system.

## Installation

The recommended way to install `reccmp` is via `pip` within a virtual environment to ensure dependencies do not conflict with other system packages.

### For Users/Contributors
To install the latest stable version from PyPI:
1. Create and activate a virtual environment in your project directory [CONTRIBUTING.md:5-5]().
2. Run: `pip install reccmp` [CONTRIBUTING.md:6-6]().

### For Developers/Contributors to reccmp
If you are modifying the `reccmp` source code itself:
1. Clone the repository and create a virtual environment [CONTRIBUTING.md:5-5]().
2. Install in editable mode: `pip install -e .` [CONTRIBUTING.md:6-6]().
3. Install development and testing dependencies: `pip install -r requirements-tests.txt` [CONTRIBUTING.md:7-7]().

**Sources:** [CONTRIBUTING.md:1-15]()

---

## Development Setup Workflow

`reccmp` provides a specialized CLI tool, `reccmp-project`, to initialize and manage the environment [reccmp/tools/project.py:29-141]().

### Project Initialization Logic
The initialization process can be automated using `reccmp-project create` [reccmp/tools/project.py:47-78](). The `create_project` function performs the following steps:
1. Validates that no project already exists in the target directory [reccmp/project/create.py:164-165]().
2. Calculates the SHA-256 hash of the provided original binaries via `get_path_sha256` to ensure consistency across all project contributors [reccmp/project/create.py:18-18]().
3. (Optional) Generates a `CMakeLists.txt` and sample C++ source/header files with `reccmp` annotations via `get_default_cmakelists_txt`, `get_default_main_hpp`, and `get_default_main_cpp` [reccmp/project/create.py:43-145]().

### System Component Mapping
The following diagram illustrates how the `create_project` function interacts with the file system and configuration models.

**Project Creation Data Flow**
```mermaid
graph TD
    subgraph "CLI Space"
        A["reccmp-project create"] --> B["create_project()"]
    end

    subgraph "Logic Space (reccmp/project/create.py)"
        B --> C["get_path_sha256()"]
        B --> D["unique_targets()"]
        B --> E["get_default_cmakelists_txt()"]
    end

    subgraph "Model Space (reccmp/project/config.py)"
        D --> F["ProjectFile"]
        D --> G["UserFile"]
    end

    subgraph "File System"
        F --> H["reccmp-project.yml"]
        G --> I["reccmp-user.yml"]
        E --> J["CMakeLists.txt"]
    end
```
**Sources:** [reccmp/project/create.py:148-189](), [reccmp/tools/project.py:47-78](), [reccmp/project/config.py:8-14]()

---

## The Three-Tier Configuration System

`reccmp` utilizes three distinct YAML files to separate shared project metadata, user-specific paths, and build-specific artifacts [docs/project_files.md:1-11]().

### 1. Project Configuration (`reccmp-project.yml`)
This file is the "source of truth" and should be committed to Version Control (Git) [docs/project_files.md:5-5](). It defines the targets and their expected integrity hashes [tests/test_project.py:44-51]().
* **Key Fields:** `targets`, `filename`, `source-root`, and `hash/sha256` [tests/test_project.py:44-51]().
* **Implementation:** Modeled by the `ProjectFile` class [reccmp/project/config.py:10]().

### 2. User Configuration (`reccmp-user.yml`)
Contains local environment settings, such as the absolute path to the original binaries on the user's machine [docs/project_files.md:6-6](). This file should be ignored by Git [docs/project_files.md:6-6]().
* **Key Fields:** `targets`, `path` (to original binary) [tests/test_project.py:77-81]().
* **Implementation:** Modeled by the `UserFile` class [reccmp/project/config.py:12]().

### 3. Build Configuration (`reccmp-build.yml`)
Generated during the build process or via `reccmp-project detect` [docs/project_files.md:7-8](). It links the project to the newly compiled artifacts [tests/test_project.py:127-133]().
* **Key Fields:** `project` (path to project root), `targets`, `path` (to recompiled binary), and `pdb` (path to symbols) [tests/test_project.py:127-133]().
* **Implementation:** Modeled by the `BuildFile` class [reccmp/project/config.py:15]().

### Configuration Merging and Resolution
The `RecCmpProject.from_directory` method is responsible for discovering these files and merging them into a unified view of the project [tests/test_project.py:38-38]().

**Target Resolution Hierarchy**
```mermaid
graph TD
    subgraph "Config Files"
        P["reccmp-project.yml"]
        U["reccmp-user.yml"]
        B["reccmp-build.yml"]
    end

    subgraph "Code Entities (reccmp/project/detect.py)"
        P --> FD["RecCmpProject.from_directory()"]
        U --> FD
        B --> FD
        FD --> PT["RecCmpPartialTarget"]
        PT --> T["RecCmpTarget"]
    end

    subgraph "Attributes"
        T -- "From Project" --> T1["SHA256 / Filename"]
        T -- "From User" --> T2["Original Binary Path"]
        T -- "From Build" --> T3["Recompiled Binary / PDB Path"]
    end
```
**Sources:** [docs/project_files.md:1-11](), [reccmp/project/detect.py:12-21](), [tests/test_project.py:33-181]()

---

## Project Initialization Workflow

To start a new project or join an existing one, follow these CLI workflows [reccmp/tools/project.py:29-141]().

| Scenario | Command | Result |
| :--- | :--- | :--- |
| **Fresh Project** | `reccmp-project create --originals <bin> --cmake-project` | Generates project configs, CMakeLists.txt, and sample source files [reccmp/tools/project.py:47-71](). |
| **Existing Project** | `reccmp-project detect --search-path <dir>` | Locates original binaries by hash and updates `reccmp-user.yml` [reccmp/tools/project.py:79-97](). |
| **Post-Build** | `reccmp-project detect --what recompiled` | Scans the build directory for recompiled binaries and creates `reccmp-build.yml` [reccmp/tools/project.py:91-97](). |

### Verification
Once configured, use the core comparison tool to verify the setup [tests/test_project.py:182-184]().

**Sources:** [reccmp/tools/project.py:29-141](), [reccmp/project/detect.py:115-135]()

---

# Page: CLI Tools Reference

# CLI Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/color.py](reccmp/color.py)
- [reccmp/project/logging.py](reccmp/project/logging.py)
- [reccmp/tools/aggregate.py](reccmp/tools/aggregate.py)
- [reccmp/tools/asmcmp.py](reccmp/tools/asmcmp.py)
- [reccmp/tools/datacmp.py](reccmp/tools/datacmp.py)
- [reccmp/tools/roadmap.py](reccmp/tools/roadmap.py)
- [reccmp/tools/stackcmp.py](reccmp/tools/stackcmp.py)
- [reccmp/tools/verexp.py](reccmp/tools/verexp.py)
- [reccmp/tools/vtable.py](reccmp/tools/vtable.py)
- [reccmp/utils.py](reccmp/utils.py)
- [tests/test_asmcmp_utils.py](tests/test_asmcmp_utils.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_report_version_1.py](tests/test_report_version_1.py)

</details>



The `reccmp` toolchain provides a suite of command-line utilities designed to automate the verification of decompiled code against original binaries. These tools range from core assembly comparison to specialized diagnostics for data structures, stack layouts, virtual tables, and project-wide progress tracking.

All tools are installed with a `reccmp-` prefix and generally require execution within a project directory containing configuration metadata [reccmp/tools/asmcmp.py:108-184](), [reccmp/tools/datacmp.py:38-71]().

## Core Comparison Tools

### reccmp-reccmp
The primary entry point for the toolchain, used to compare functions and generate match reports. It leverages the `Compare` engine to ingest PDB symbols and source annotations, then performs assembly diffing.

*   **Implementation**: Defined in `reccmp/tools/asmcmp.py`. It uses the `Compare` class [reccmp/tools/asmcmp.py:20]() and report utilities [reccmp/tools/asmcmp.py:23-31]() to execute the comparison pipeline.
*   **Key Functions**:
    *   `print_match_verbose`: Renders a detailed unified diff for a single function [reccmp/tools/asmcmp.py:54-85]().
    *   `print_match_oneline`: Outputs a single-line summary of match accuracy or stub status [reccmp/tools/asmcmp.py:87-101]().
    *   `parse_args`: Configures CLI flags such as `--verbose`, `--json`, `--html`, `--svg`, and `--total` [reccmp/tools/asmcmp.py:103-184]().
*   **Data Flow**:
    1.  Parses CLI arguments and sets up logging via `argparse_parse_logging` [reccmp/tools/asmcmp.py:181-182]().
    2.  Initializes comparison targets and computes instruction sequences.
    3.  Writes output formats including JSON summaries, HTML reports [reccmp/utils.py:101-144](), and SVG badges [reccmp/utils.py:70-98]().

Sources: [reccmp/tools/asmcmp.py:1-362](), [reccmp/utils.py:70-144]()

### reccmp-datacmp
Compares global data and variables between binaries using type-aware analysis.

*   **Implementation**: Located in `reccmp/tools/datacmp.py`.
*   **Key Components**:
    *   `VariableComparator`: Performs the actual byte-level and type-level comparison [reccmp/tools/datacmp.py:84-90]().
    *   `do_the_comparison`: Iterates through variables in the entity database and yields `ComparisonItem` results [reccmp/tools/datacmp.py:74-97]().
    *   `compared_offset_string`: Formats offset-level values and unpacking results [reccmp/tools/datacmp.py:113-138]().
*   **Behavior**: Currently supports 32-bit PE images and uses `struct` unpacking based on CodeView types to show human-readable differences in variable values [reccmp/tools/datacmp.py:74-90]().

Sources: [reccmp/tools/datacmp.py:1-192]()

### reccmp-vtable
Asserts the correctness of virtual tables and adjuster thunks (`vtordisp`).

*   **Implementation**: `reccmp/tools/vtable.py`.
*   **Logic**:
    1.  Uses `engine.compare_vtables()` to find and compare VTable entities [reccmp/tools/vtable.py:68-71]().
    2.  Identifies adjuster thunks by searching for functions containing the string `` `vtordisp `` [reccmp/tools/vtable.py:92-95]().
    3.  Validates that these thunks match 100%, as they are compiler-generated and critical for correct inheritance [reccmp/tools/vtable.py:97-104]().

Sources: [reccmp/tools/vtable.py:1-109]()

### Tool Coordination Diagram
This diagram associates CLI entry points with their underlying Python modules and core engine classes.

```mermaid
graph TD
    subgraph "CLI Layer"
        RECCMP["reccmp-reccmp [asmcmp.py]"]
        DATACMP["reccmp-datacmp [datacmp.py]"]
        VTACMP["reccmp-vtable [vtable.py]"]
    end

    subgraph "Core Logic [reccmp.compare]"
        COMP["Compare [Compare.from_target]"]
        VCOMP["VariableComparator [variables.py]"]
    end

    RECCMP -->|calls| COMP
    DATACMP -->|uses| VCOMP
    VTACMP -->|calls| COMP
    
    subgraph "Data Entities"
        F["EntityType.FUNCTION"]
        V["EntityType.VTABLE"]
        G["EntityType.GLOBAL"]
    end
    
    COMP --> F
    COMP --> V
    VCOMP --> G
```
Sources: [reccmp/tools/asmcmp.py:20](), [reccmp/tools/datacmp.py:10-16](), [reccmp/tools/vtable.py:7](), [reccmp/types.py]().

## Diagnostic and Utility Tools

### reccmp-stackcmp
A specialized tool for analyzing stack frame layouts when a function has matching instructions but different stack offsets.

*   **Implementation**: `reccmp/tools/stackcmp.py`.
*   **Key Logic**:
    *   `extract_stack_offset_from_instruction`: Uses regex `STACK_ENTRY_REGEX` to find register offset patterns like `ebp - 0x4` or `esp + 0x8` [reccmp/tools/stackcmp.py:41-43](), [reccmp/tools/stackcmp.py:95-102]().
    *   `analyze_diff`: Correlates offsets between original and recompiled blocks to identify swaps or structural mismatches [reccmp/tools/stackcmp.py:105-162]().
    *   Maps raw offsets back to local variable names using debug symbols [reccmp/tools/stackcmp.py:202-210]().

Sources: [reccmp/tools/stackcmp.py:1-366]()

### reccmp-roadmap
Analyzes the "displacement" of symbols to suggest the correct link order for CMake.

*   **Implementation**: `reccmp/tools/roadmap.py`.
*   **Key Class**: `ModuleMap` [reccmp/tools/roadmap.py:44](). Extracts section contributions and maps addresses to specific `.obj` files using `Cvdump` [reccmp/tools/roadmap.py:48-62]().
*   **Functionality**:
    *   `DeltaCollector`: Aggregates the distance (displacement) between original and recompiled symbols per module [reccmp/tools/roadmap.py:173-193]().
    *   `avg_remove_outliers`: Computes average symbol placement after filtering statistical outliers [reccmp/tools/roadmap.py:148-158]().

Sources: [reccmp/tools/roadmap.py:1-512]()

### reccmp-verexp
Compares the exported symbols of two DLL PE images.

*   **Implementation**: `reccmp/tools/verexp.py`.
*   **Functionality**: Detects PE image structures using `detect_image`, extracts export symbols, and computes a unified diff using `difflib.unified_diff` [reccmp/tools/verexp.py:48-59]().

Sources: [reccmp/tools/verexp.py:1-65]()

## Project and Integration Tools

### reccmp-aggregate
Combines multiple JSON report files into a single master report and tracks progress.

*   **Implementation**: `reccmp/tools/aggregate.py`.
*   **Features**:
    *   `combine_reports`: Merges multiple `ReccmpStatusReport` objects, selecting optimal entity scores [reccmp/tools/aggregate.py:180]() (tested in `tests/test_report.py` [tests/test_report.py:25-121]()).
    *   `diff_json`: Compares saved accuracy reports [reccmp/tools/aggregate.py:216-238]().
    *   Generates HTML reports via `write_html_report` [reccmp/tools/aggregate.py:192-193]() and SVG badges via `gen_svg` [reccmp/tools/aggregate.py:195-212]().

Sources: [reccmp/tools/aggregate.py:1-238](), [tests/test_report.py:1-121]()

### Data Flow: CLI Execution to Report Generation
This diagram illustrates the flow from tool invocation to artifact generation across the system modules.

```mermaid
graph LR
    subgraph "CLI Layer"
        CLI_ASM["reccmp-reccmp [asmcmp.py]"]
        CLI_AGG["reccmp-aggregate [aggregate.py]"]
    end

    subgraph "Processing Space"
        COMP["Compare [core.py]"]
        REP["ReccmpStatusReport [report.py]"]
        COMB["combine_reports [report.py]"]
    end

    subgraph "Output Formats"
        JSON["JSON Report [--json]"]
        HTML["HTML Report [--html]"]
        SVG["SVG Badge [--svg]"]
    end

    CLI_ASM -->|runs| COMP
    COMP -->|produces| REP
    REP --> JSON & HTML & SVG
    
    CLI_AGG -->|loads| REP
    CLI_AGG --> COMB
    COMB -->|produces aggregated| HTML & SVG
```
Sources: [reccmp/tools/asmcmp.py:187-238](), [reccmp/tools/aggregate.py:170-213](), [reccmp/compare/report.py]().

## Tool Summary Table

| Tool | Purpose | Primary Implementation |
| :--- | :--- | :--- |
| `reccmp-reccmp` | Core assembly comparison & reporting | `reccmp.tools.asmcmp` |
| `reccmp-datacmp` | Global variable/data comparison | `reccmp.tools.datacmp` |
| `reccmp-stackcmp` | Stack frame/local variable analysis | `reccmp.tools.stackcmp` |
| `reccmp-roadmap` | Module link order suggestion | `reccmp.tools.roadmap` |
| `reccmp-vtable` | Virtual table & adjuster thunk check | `reccmp.tools.vtable` |
| `reccmp-aggregate` | Merging and diffing JSON reports | `reccmp.tools.aggregate` |
| `reccmp-verexp` | Export directory comparison | `reccmp.tools.verexp` |

Sources: [reccmp/tools/asmcmp.py](), [reccmp/tools/datacmp.py](), [reccmp/tools/stackcmp.py](), [reccmp/tools/roadmap.py](), [reccmp/tools/vtable.py](), [reccmp/tools/aggregate.py](), [reccmp/tools/verexp.py]().

---

# Page: Source Code Annotations

# Source Code Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/annotations.md](docs/annotations.md)
- [docs/recommendations.md](docs/recommendations.md)
- [reccmp/compare/lines.py](reccmp/compare/lines.py)
- [reccmp/ghidra/importer/statistics.py](reccmp/ghidra/importer/statistics.py)
- [reccmp/parser/parser.py](reccmp/parser/parser.py)
- [reccmp/parser/tokenizer.py](reccmp/parser/tokenizer.py)
- [tests/test_tokenizer_ppc.py](tests/test_tokenizer_ppc.py)

</details>



The annotation system serves as the bridge between C++ source code and original binary addresses. By placing specific comment markers in the source code, developers instruct `reccmp` on which code entities (functions, variables, vtables, and strings) correspond to specific memory offsets in the original executable [docs/annotations.md:3-17](). These annotations enable the comparison engine to perform assembly diffing and accuracy scoring.

## Overview

Annotations follow a standardized comment format: `// <TYPE>: <TARGET> <ADDRESS> [OPTIONS]`. The `TARGET` corresponds to a build target module defined in the project configuration (e.g., `LEGO1`), and the `ADDRESS` specifies the hexadecimal offset within that binary [docs/annotations.md:5-17](). 

The annotation processing architecture transforms raw source text into structured code entities through tokenization and state machine parsing [reccmp/parser/tokenizer.py:1-12](), [reccmp/parser/parser.py:43-55]().

### Annotation Workflow and Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SourceFile[".cpp/.h Files"]
        Marker["// FUNCTION: LEGO1 0x100b12c0"]
    end

    subgraph "CodeEntitySpace"
        Tokenizer["tokenize_code_file()"]
        Parser["DecompParser"]
        FuncNode["ParserFunction"]
        VarNode["ParserVariable"]
        VtblNode["ParserVtable"]
    end

    SourceFile --> Marker
    Marker --> Tokenizer
    Tokenizer --> Parser
    Parser --> FuncNode
    Parser --> VarNode
    Parser --> VtblNode
```
Sources: [docs/annotations.md:3-17](), [reccmp/parser/tokenizer.py:1-12](), [reccmp/parser/parser.py:43-55]()

---

## Annotation Types and Syntax

`reccmp` defines multiple marker categories to accommodate different C++ language constructs. While primary implementations use direct function annotations, complex structures like templates, library functions, or compiler-generated code utilize dedicated comment patterns [docs/annotations.md:21-65]().

- **Primary Markers**: `FUNCTION`, `STUB`, `GLOBAL`, and `VTABLE` designate standard implementations, missing stubs, global variables, and class virtual tables respectively [docs/annotations.md:93-168]().
- **Advanced Markers**: `TEMPLATE`, `SYNTHETIC`, `LIBRARY`, and `STRING` handle templates, destructors/compiler-generated helpers, third-party library functions, and explicit string bookkeeping [docs/annotations.md:109-183]().

For a comprehensive reference on marker syntax, options such as `FOLDED` or `SYMBOL`, and formatting rules, see [Annotation Syntax and Types](#2.1).

Sources: [docs/annotations.md:21-212](), [docs/recommendations.md:5-46]()

---

## Parser and Linter Internals

The parsing pipeline is driven by `DecompParser`, which utilizes a `ReaderState` enum to track parsing phases (such as `SEARCH`, `IN_FUNC`, `IN_VTABLE`, and `IN_GLOBAL`) and process code blocks [reccmp/parser/parser.py:43-55](). Preprocessing and tokenization are handled prior to state analysis via functions like `tokenize_code_file()` and `resolve_preprocessor()` [reccmp/parser/tokenizer.py:1-12]().

### Parsing and Tokenization Pipeline

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Text["Source Text"]
    end

    subgraph "CodeEntitySpace"
        Tokenizer["tokenize_code_file()"]
        Tokens["CodeToken List"]
        Parser["DecompParser.state"]
        Symbols["ParserSymbol Collection"]

        Text --> Tokenizer
        Tokenizer --> Tokens
        Tokens --> Parser
        Parser --> Symbols
    end
```
Sources: [reccmp/parser/tokenizer.py:1-12](), [reccmp/parser/parser.py:89-132]()

For detailed documentation on the tokenizer state machine, `DecompLinter` validation rules, and symbol aggregation, see [Parser and Linter Internals](#2.2).

Sources: [reccmp/parser/parser.py:43-132](), [reccmp/parser/tokenizer.py:1-60](), [tests/test_tokenizer_ppc.py:1-40]()

---

# Page: Annotation Syntax and Types

# Annotation Syntax and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/annotations.md](docs/annotations.md)
- [docs/recommendations.md](docs/recommendations.md)
- [reccmp/compare/lines.py](reccmp/compare/lines.py)
- [reccmp/ghidra/importer/statistics.py](reccmp/ghidra/importer/statistics.py)
- [reccmp/parser/error.py](reccmp/parser/error.py)
- [reccmp/parser/marker.py](reccmp/parser/marker.py)
- [tests/parser_helpers.py](tests/parser_helpers.py)
- [tests/test_parser_common_alias.py](tests/test_parser_common_alias.py)
- [tests/test_parser_common_alignment.py](tests/test_parser_common_alignment.py)
- [tests/test_parser_common_blank_lines.py](tests/test_parser_common_blank_lines.py)
- [tests/test_parser_common_duplicate_target.py](tests/test_parser_common_duplicate_target.py)
- [tests/test_parser_common_nameref.py](tests/test_parser_common_nameref.py)
- [tests/test_parser_common_slashes.py](tests/test_parser_common_slashes.py)
- [tests/test_parser_util.py](tests/test_parser_util.py)

</details>



The annotation system serves as the primary mechanism for linking C++ source code to original binary addresses. These markers enable `reccmp` to correlate recompiled functions, variables, virtual tables, strings, and individual lines with their respective counterparts in the original executable for accuracy analysis and reporting.

## Annotation Syntax and Formatting Rules

All annotations follow a strict comment-based syntax structure parsed by `match_marker()` in `reccmp/parser/marker.py`:

```c++
// <type>: <target> <address> [extra]
```

*   **Type**: The category or alias of the entity (e.g., `FUNCTION`, `GLOBAL`).
*   **Target**: The module alias (e.g., `LEGO1`, `ISLE`) corresponding to target configurations.
*   **Address**: The hexadecimal address prefixed with `0x` (e.g., `0x100b12c0`) pointing to the original binary location.
*   **Extra**: Optional trailing flags or specifiers like `FOLDED` or `SYMBOL`.

[docs/annotations.md:5-17](), [reccmp/parser/marker.py:36-39]()

### Formatting and Linter Enforcement

The `DecompParser` and accompanying test suite enforce formatting constraints. Deviations trigger parser alerts represented by `AlertCode` in `reccmp/parser/error.py`:

*   **Case Sensitivity**: Marker types and target names must be uppercase. Hexadecimal addresses must be lowercase (`0x[a-f0-9]+`). Non-conforming cases produce formatting warnings or unrecognized annotation alerts [tests/test_parser_util.py:48-54](), [reccmp/parser/error.py:10-11]().
*   **Spacing**: Exactly one space must separate the comment slashes, marker type, target, and address [tests/test_parser_util.py:41-47]().
*   **Exact Match**: The `is_marker_exact()` function verifies whether a marker adheres strictly to format constraints without trailing whitespace or irregularities [tests/test_parser_util.py:85-87](), [reccmp/parser/marker.py:42-44]().

Sources: [docs/annotations.md:5-17](), [reccmp/parser/marker.py:36-44](), [tests/test_parser_util.py:31-87]()

---

## Marker Types and Categories

Markers are categorized internally via `MarkerCategory` and `MarkerType` enumerations in `reccmp/parser/marker.py`. They dictate how the parser associates comments and code tokens.

| Marker Type | Category | Reference Method | Description |
| :--- | :--- | :--- | :--- |
| `FUNCTION` | `FUNCTION` | Line Number | Standard implemented function matching original assembly. |
| `STUB` | `FUNCTION` | Line Number | Incomplete or placeholder implementation; skipped during comparison. |
| `TEMPLATE` | `FUNCTION` | Name Reference | Templated function or member function resolved via comment signature. |
| `SYNTHETIC` | `FUNCTION` | Name Reference | Compiler-generated functions (e.g., scalar deleting destructors). Takes precedence over template. |
| `LIBRARY` | `FUNCTION` | Name Reference | Third-party or standard library function. |
| `GLOBAL` | `VARIABLE` | Line Number / Name | Global or static variable declarations. |
| `VTABLE` | `VTABLE` | Line Number / Name | Virtual method tables tied to class or struct declarations. |
| `STRING` | `STRING` | Line Number / Name | Hardcoded string literals. |
| `LINE` | `ADDRESS` | Line Number | Individual source instruction mapping. |

[reccmp/parser/marker.py:9-34](), [docs/annotations.md:93-210]()

### Line Reference vs. Name Reference (Nameref)

The parser processes markers based on whether they point to an inline implementation or require a subsequent comment token:
*   **Line Reference (`FUNCTION`, `STUB`, `GLOBAL`, `STRING`, `VTABLE`)**: Associated directly with the subsequent C++ declaration or statement line.
*   **Name Reference (`TEMPLATE`, `SYNTHETIC`, `LIBRARY`)**: Require a subsequent comment line containing the demangled symbol name or MSVC mangled symbol (starting with `?`) [docs/annotations.md:53-64](), [tests/parser_helpers.py:18-42]().

Sources: [reccmp/parser/marker.py:9-34](), [docs/annotations.md:19-152](), [tests/parser_helpers.py:18-42]()

---

## Annotation Options

Options modify how markers are treated during codebase aggregation and verification:

*   **`FOLDED`**: Indicates identical COMDAT folding (`/OPT:ICF`), where the compiler merges redundant function bodies into a shared address. Multiple markers can share an address if tagged with `FOLDED` [docs/annotations.md:73-89]().
*   **`SYMBOL`**: Specifies that the name provided in the subsequent comment line is a raw linker symbol (mangled) rather than a demangled C++ declaration [docs/annotations.md:66-72]().

Sources: [docs/annotations.md:66-89]()

---

## Parser Validation and Alert Codes

The parser and linter emit warnings and errors defined in `AlertCode` (`reccmp/parser/error.py`) when analyzing annotation blocks:

| Alert Code | Value / Type | Description |
| :--- | :--- | :--- |
| `NOT_STRICT_FORMAT` | 101 (Warning) | Marker does not follow strict exact syntax formatting. |
| `DUPLICATE_MODULE` | 102 (Warning) | Multiple markers in sequence share the same target module. |
| `DUPLICATE_OFFSET` | 103 (Warning) | Duplicate module and offset pair detected in the file. |
| `UNKNOWN_ANNOTATION`| 104 (Warning) | Parsed string matches marker pattern but type is unknown. |
| `UNEXPECTED_BLANK_LINE` | 107 (Warning) | Blank line encountered inside a marker sequence block. |
| `MARKER_NOT_ALIGNED` | 116 (Warning) | Marker block lines do not share identical indentation/tab stops. |
| `VARYING_SLASH_DEPTH`| 117 (Warning) | Inconsistent slash counts (`//` vs `///`) across marker group lines. |
| `UNEXPECTED_MARKER` | 201 (Error) | Marker encountered in an invalid parsing state. |
| `INCOMPATIBLE_MARKER`| 202 (Error) | Marker type incompatible with preceding markers (e.g., `GLOBAL` following `FUNCTION`). |
| `FUNCTION_OUT_OF_ORDER`| 204 (Error) | Function offset appears prior to a preceding offset within the same module. |

Sources: [reccmp/parser/error.py:6-120]()

---

## Data Flow: From Source to Symbols

The data flow mapping connects natural language source comments to structured code entity objects via parser state transitions.

Title: Annotation Parsing Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["// FUNCTION: LEGO1 0x1001000"]
        B["void MxCore::getClassName() { ... }"]
        C["// SYNTHETIC: LEGO1 0x1002000"]
        D["// MxCollection::~MxCollection"]
    end

    subgraph "reccmpParserLogic"
        E["match_marker()"]
        F["DecompParserStateMachine"]
        G["resolve_alias()"]
    end

    subgraph "CodeEntitySpace"
        H["ParserFunction(offset=0x1001000, type=FUNCTION)"]
        I["ParserFunction(offset=0x1002000, type=SYNTHETIC)"]
    end

    A --> E
    E --> G
    G --> F
    B --> F
    C --> E
    D --> F
    F --> H
    F --> I
```
Sources: [reccmp/parser/parser.py:124-243](), [reccmp/parser/marker.py:109-142]()

Title: Codebase Aggregation and Pruning Pipeline
```mermaid
graph LR
    subgraph "SourceFiles"
        F1["file1.cpp"]
        F2["file2.cpp"]
    end

    subgraph "DecompCodebase"
        P["DecompParser"]
        S["MarkerDictCollection"]
        V["prune_invalid_addrs()"]
        R["prune_reused_addrs()"]
    end

    F1 --> P
    F2 --> P
    P --> S
    S --> V
    V --> R
    R --> Final["FinalSymbolSet"]
```
Sources: [reccmp/parser/codebase.py:16-58]()

---

## Implementation Details

### Alias Normalization and Resolution
Projects often define target-specific or custom aliases for marker types. The parser normalizes project aliases via `normalize_project_aliases()` and `normalize_target_aliases()`, discarding entries that attempt to overwrite built-in types or map to invalid targets [reccmp/parser/marker.py:73-107](). During parsing, `resolve_alias()` substitutes custom alias names with their canonical `MarkerType` equivalents [reccmp/parser/marker.py:109-114]().

Sources: [reccmp/parser/marker.py:73-114](), [tests/test_parser_common_alias.py:1-133]()

---

# Page: Parser and Linter Internals

# Parser and Linter Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/match_msvc.py](reccmp/compare/match_msvc.py)
- [reccmp/parser/codebase.py](reccmp/parser/codebase.py)
- [reccmp/parser/linter.py](reccmp/parser/linter.py)
- [reccmp/parser/node.py](reccmp/parser/node.py)
- [reccmp/parser/parser.py](reccmp/parser/parser.py)
- [reccmp/parser/tokenizer.py](reccmp/parser/tokenizer.py)
- [reccmp/parser/util.py](reccmp/parser/util.py)
- [tests/test_linter.py](tests/test_linter.py)
- [tests/test_parser_lexical.py](tests/test_parser_lexical.py)
- [tests/test_tokenizer_line_column.py](tests/test_tokenizer_line_column.py)
- [tests/test_tokenizer_namespaces.py](tests/test_tokenizer_namespaces.py)
- [tests/test_tokenizer_patterns.py](tests/test_tokenizer_patterns.py)
- [tests/test_tokenizer_ppc.py](tests/test_tokenizer_ppc.py)
- [tests/test_tokenizer_scopes.py](tests/test_tokenizer_scopes.py)
- [tests/test_tokenizer_scopes_ppc.py](tests/test_tokenizer_scopes_ppc.py)
- [tests/test_tokenizer_stream.py](tests/test_tokenizer_stream.py)

</details>



This page details the internal mechanics of how `reccmp` extracts, validates, and aggregates source code annotations from C++ files. The subsystem relies on a lexical tokenizer (`reccmp/parser/tokenizer.py`), a state-machine-based parser (`DecompParser` in `reccmp/parser/parser.py`), a linter (`reccmp/parser/linter.py`) to enforce cross-file and structural rules, and a codebase aggregator (`DecompCodebase` in `reccmp/parser/codebase.py`) that organizes symbols into a unified representation for comparison.

Sources: [reccmp/parser/parser.py:1-55](), [reccmp/parser/tokenizer.py:1-40](), [reccmp/parser/linter.py:1-30](), [reccmp/parser/codebase.py:1-15]()

## DecompParser State Machine and Tokenizer

The `DecompParser` scans C++ source files to identify decompilation markers (such as `// FUNCTION: MODULE ADDR`) and associates them with code signatures, variables, vtables, or strings.

### Tokenizer Pipeline

Before parsing markers, source text is processed by `tokenize_code_file()` in `reccmp/parser/tokenizer.py` [reccmp/parser/tokenizer.py:61-141](). It emits a sequence of `CodeToken` tuples `(start, end, TokenType)` using regular expression splitting (`r_codeSplitter`) [reccmp/parser/tokenizer.py:40-59](). Preprocessor directives are handled by `resolve_preprocessor()` [reccmp/parser/tokenizer.py:35](), and scope boundaries (such as `struct`, `class`, `namespace` and curly brackets) are resolved via `resolve_scopes()` [reccmp/parser/tokenizer.py:38]() and `get_namespaces_from_scopes()` [reccmp/parser/tokenizer.py:37]().

### Reader States

`DecompParser` transitions through various `ReaderState` enum values defined in `reccmp/parser/parser.py` [reccmp/parser/parser.py:43-55]():

| State | Description |
| :--- | :--- |
| `SEARCH` | Default state; scanning for markers like `// FUNCTION` or `// GLOBAL`. |
| `WANT_SIG` | A function/stub marker was found; searching for the C++ function signature. |
| `WANT_CURLY` | A signature was parsed; waiting for the opening `{`. |
| `IN_FUNC` | Inside a function body; counting curly braces to determine function boundaries. |
| `IN_TEMPLATE` / `IN_SYNTHETIC` | Looking for a name-reference comment on the following line. |
| `IN_VTABLE` / `IN_GLOBAL` | Expecting a class, struct, or global variable declaration line. |

Sources: [reccmp/parser/parser.py:43-55](), [reccmp/parser/tokenizer.py:22-40]()

### Diagram: Parser and Tokenizer Flow to Code Entities

The following diagram bridges natural language source annotations to concrete parser and tokenizer code entities.

```mermaid
graph TD
    SourceFile["TextFile"] --> Tokenize["tokenize_code_file()"]
    Tokenize --> ResolveScopes["resolve_scopes()"]
    ResolveScopes --> GetNamespaces["get_namespaces_from_scopes()"]
    GetNamespaces --> Parser["DecompParser.read()"]
    
    Parser --> StateSearch["ReaderState.SEARCH"]
    StateSearch -->|Found Marker| StateWantSig["ReaderState.WANT_SIG"]
    StateWantSig --> StateWantCurly["ReaderState.WANT_CURLY"]
    StateWantCurly --> StateInFunc["ReaderState.IN_FUNC"]
    
    StateInFunc --> ParserSymbols["ParserFunction / ParserVtable"]

    style SourceFile stroke-width:2px
    style ParserSymbols stroke-width:2px
```
Sources: [reccmp/parser/parser.py:43-55](), [reccmp/parser/tokenizer.py:61](), [reccmp/parser/node.py:6-84]()

## DecompLinter: Rules and Enforcement

The `DecompLinter` module (`reccmp/parser/linter.py`) evaluates `ReccmpParserResult` objects to ensure structural and project-wide rules are met across source and header files.

### Validation Rules

1. **`check_byname_allowed`**: Ensures that markers relying on name lookups (`lookup_by_name = True`) only appear in header files (`.h` or `.hpp`), preventing duplicate or ambiguous symbols in `.cpp` compilation units [reccmp/parser/linter.py:8-28]().
2. **`check_function_order`**: Verifies that non-folded functions within a single module in a source file appear in ascending order of their virtual addresses (`fun.offset`) [reccmp/parser/linter.py:31-78]().
3. **`check_offset_uniqueness`**: Tracks `(module, offset)` pairs across all parsed files to detect duplicate address assignments [reccmp/parser/linter.py:81-107](). Folded functions (`is_folded`) and string markers are exempt from strict uniqueness constraints under specific conditions [reccmp/parser/linter.py:87-90]().
4. **`check_string_text`**: Ensures that duplicate `STRING` marker addresses point to identical string contents [reccmp/parser/linter.py:110-137]().

Sources: [reccmp/parser/linter.py:8-137]()

### Diagram: Linter Validation Pipeline

```mermaid
graph LR
    ParserResult["ReccmpParserResult"] --> CheckOrder["check_function_order()"]
    ParserResult --> CheckByName["check_byname_allowed()"]
    ParserResult --> CheckOffset["check_offset_uniqueness()"]
    ParserResult --> CheckString["check_string_text()"]
    
    CheckOrder --> Alerts["list[ParserAlert]"]
    CheckByName --> Alerts
    CheckOffset --> Alerts
    CheckString --> Alerts

    style ParserResult stroke-width:2px
    style Alerts stroke-width:2px
```
Sources: [reccmp/parser/linter.py:12-137]()

## DecompCodebase: Symbol Aggregation

The `DecompCodebase` class (`reccmp/parser/codebase.py`) aggregates decompilation markers across an entire project directory or file collection for a targeted module [reccmp/parser/codebase.py:1-32]().

### Aggregation and Pruning Workflow

1. **Initialization**: Iterates over provided `TextFile` instances, running `DecompParser` on each and collecting symbols matching the target module [reccmp/parser/codebase.py:23-31]().
2. **Address Validation**: `prune_invalid_addrs()` filters out symbols whose addresses fail binary validity checks [reccmp/parser/codebase.py:33-42]().
3. **Duplicate Pruning**: `prune_reused_addrs()` detects address collisions within a single module, keeping the first occurrence while preserving explicitly marked `FOLDED` functions and vtables [reccmp/parser/codebase.py:44-64]().
4. **Typed Iterators**: Provides specialized accessors such as `iter_line_functions()`, `iter_name_functions()`, `iter_vtables()`, `iter_variables()`, and `iter_strings()` for consumption by the comparison engine [reccmp/parser/codebase.py:66-91]().

Sources: [reccmp/parser/codebase.py:17-91]()

### Diagram: DecompCodebase Entity Aggregation

The following diagram illustrates how raw source files and parser nodes flow through `DecompCodebase` into downstream comparison structures.

```mermaid
graph TD
    Files["Iterable[TextFile]"] --> Codebase["DecompCodebase.__init__()"]
    Codebase --> Parser["DecompParser"]
    Parser --> Symbols["_symbols: list[ParserSymbol]"]
    
    Symbols --> PruneInvalid["prune_invalid_addrs()"]
    PruneInvalid --> PruneReused["prune_reused_addrs()"]
    
    PruneReused --> LineFuncs["iter_line_functions()"]
    PruneReused --> NameFuncs["iter_name_functions()"]
    PruneReused --> Vtables["iter_vtables()"]
    PruneReused --> Variables["iter_variables()"]
    
    LineFuncs --> EntityDb["EntityDb"]
    NameFuncs --> EntityDb

    style Files stroke-width:2px
    style EntityDb stroke-width:2px
```
Sources: [reccmp/parser/codebase.py:17-91](), [reccmp/compare/db.py:1-50]()

---

# Page: Project Configuration System

# Project Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/project/config.py](reccmp/project/config.py)
- [reccmp/project/detect.py](reccmp/project/detect.py)
- [reccmp/tools/decomplint.py](reccmp/tools/decomplint.py)
- [tests/test_project_yml.py](tests/test_project_yml.py)

</details>



The Project Configuration System in `reccmp` manages project metadata, binary discovery, and target resolution by bridging shared project definitions with environment-specific paths. It implements a three-tier YAML configuration strategy.

## System Architecture

The configuration system aggregates data from three distinct file types into a unified view via `RecCmpProject` [reccmp/project/detect.py:208-220]().

| Entity | Role | Configuration File |
| :--- | :--- | :--- |
| **Project Metadata** | Shared target definitions, expected SHA-256 hashes, source roots, and Ghidra/report settings. | `reccmp-project.yml` |
| **User Environment** | Local machine paths to original binaries. | `reccmp-user.yml` |
| **Build Artifacts** | Paths to recompiled binaries and PDB debug files. | `reccmp-build.yml` |

### Code-to-Logic Mapping

Project Configuration Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ProjectRootDiscovery"]
        B["ConfigurationMerging"]
        C["TargetValidation"]
    end

    subgraph "Code Entity Space"
        D["RecCmpProject.from_directory"]
        E["RecCmpProject._load_files"]
        F["RecCmpProject.targets"]
        G["RecCmpTarget"]
        H["RecCmpPartialTarget"]
    end

    A --> D
    B --> E
    E --> F
    C --> G
    F --> H
    H -- "Validation" --> G
```
Sources: [reccmp/project/detect.py:208-210](), [reccmp/project/detect.py:246-260](), [reccmp/project/detect.py:170-175]()

## Configuration Files and Models

`reccmp` uses Pydantic models inheriting from `YmlFileModel` to parse and validate configuration files.

*   `ProjectFile`: Represents `reccmp-project.yml`, mapping `target_id` keys to `ProjectFileTarget` entries containing source roots, hashes, data sources, and ghidra configurations [reccmp/project/config.py:100-104]().
*   `UserFile`: Represents `reccmp-user.yml`, mapping target identifiers to `UserFileTarget` path references [reccmp/project/config.py:113-117]().
*   `BuildFile`: Represents `reccmp-build.yml`, defining the parent project path and `BuildFileTarget` mappings for binary and PDB output paths [reccmp/project/config.py:127-131]().

For detailed schemas, Pydantic field validators, and custom YAML extensions, see [Configuration Files and Models](#3.1).

Sources: [reccmp/project/config.py:13-131]()

## Target Detection and Resolution

Target resolution converts partial metadata into fully validated `RecCmpTarget` instances containing resolved paths for binaries, PDBs, and source directories.

### Target Resolution Pipeline
1.  **Discovery**: `find_filename_recursively` locates configuration files across parent directories [reccmp/project/detect.py:68-77]().
2.  **Merging**: Target dictionaries are merged and verified using `verify_target_names` [reccmp/project/detect.py:29-65]().
3.  **Validation**: Binaries are verified against SHA-256 checksums (`Hash`, `get_path_sha256`) [reccmp/project/detect.py:153-154](), [reccmp/project/util.py:1-20]().
4.  **Instantiation**: Partial records (`RecCmpPartialTarget`) graduate to full targets (`RecCmpTarget`) once all required paths are confirmed [reccmp/project/detect.py:133-205]().

For details on configuration discovery, hash validation, and partial-to-full target resolution, see [Target Detection and Resolution](#3.2).

### Target State Transition
```mermaid
graph LR
    subgraph "Input Files"
        P["ProjectFile"]
        U["UserFile"]
        B["BuildFile"]
    end

    subgraph "Internal Models"
        PT["RecCmpPartialTarget"]
        T["RecCmpTarget"]
    end

    P & U & B --> PT
    PT -- "verify_target_names" --> PT
    PT -- "Validation Check" --> T
```
Sources: [reccmp/project/detect.py:29-65](), [reccmp/project/detect.py:133-207]()

## Project Initialization

CLI commands assist with bootstrapping projects and detecting local artifacts:
*   `create_project`: Generates initial project structure and configuration skeletons.
*   `detect_project`: Scans directories for matching binaries to populate user configuration files.

Sources: [reccmp/project/create.py:1-200](), [reccmp/tools/project.py:1-133]()

---

# Page: Configuration Files and Models

# Configuration Files and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/project_files.md](docs/project_files.md)
- [reccmp/project/config.py](reccmp/project/config.py)
- [reccmp/project/detect.py](reccmp/project/detect.py)
- [reccmp/project/yml_extensions.py](reccmp/project/yml_extensions.py)
- [reccmp/tools/decomplint.py](reccmp/tools/decomplint.py)
- [tests/test_compare_init.py](tests/test_compare_init.py)
- [tests/test_project_yml.py](tests/test_project_yml.py)
- [tests/test_yml_extensions.py](tests/test_yml_extensions.py)

</details>



The `reccmp` project configuration system is designed to facilitate collaboration across different environments by splitting metadata into three distinct YAML files. This separation allows for shared project-wide settings, user-specific local paths, and build-specific artifacts to coexist without conflict.

## Configuration File Hierarchy

The system relies on three core files, typically located at the project root or within a build directory [docs/project_files.md:5-10]().

| File | Purpose | VCS Status |
| :--- | :--- | :--- |
| `reccmp-project.yml` | Canonical project metadata, target definitions, and expected binary hashes. | Tracked |
| `reccmp-user.yml` | Local paths to original binaries on the user's machine. | Ignored |
| `reccmp-build.yml` | Paths to recompiled binaries and PDBs generated by the compiler. | Ignored |

### Data Flow and Merging

The `RecCmpProject` class is responsible for discovering and merging these files into a unified view [reccmp/project/detect.py:208-212]().

1.  **Discovery**: `find_filename_recursively` searches the provided path and its parents for the configuration files [reccmp/project/detect.py:68-77]().
2.  **Validation**: `verify_target_names` warns if `reccmp-user.yml` or `reccmp-build.yml` contain targets not defined in the canonical `reccmp-project.yml` [reccmp/project/detect.py:29-31]().
3.  **Target Resolution**: Data is aggregated into `RecCmpPartialTarget` objects, which are promoted to `RecCmpTarget` once all mandatory paths (original binary, recompiled binary, and PDB) are resolved [reccmp/project/detect.py:126-207]().

**Project Configuration Data Flow**

Title: Configuration Model Merging
```mermaid
graph TD
    subgraph "Filesystem Space"
        P_YML["reccmp-project.yml"]
        U_YML["reccmp-user.yml"]
        B_YML["reccmp-build.yml"]
    end

    subgraph "Code Entity Space (reccmp.project.config)"
        PF["ProjectFile"]
        UF["UserFile"]
        BF["BuildFile"]
    end

    subgraph "Code Entity Space (reccmp.project.detect)"
        RCP["RecCmpProject"]
        RPT["RecCmpPartialTarget"]
        RT["RecCmpTarget"]
    end

    P_YML -->|ProjectFile.from_file| PF
    U_YML -->|UserFile.from_file| UF
    B_YML -->|BuildFile.from_file| BF

    PF -->|merge| RCP
    UF -->|merge| RCP
    BF -->|merge| RCP

    RCP -->|aggregate| RPT
    RPT -->|validate paths| RT
```
Sources: [reccmp/project/config.py:13-122](), [reccmp/project/detect.py:126-208](), [reccmp/project/detect.py:29-65]()

---

## Pydantic Models and Schemas

The configuration files are backed by Pydantic models (inheriting from `YmlFileModel`) to ensure strict validation and provide a clean API for the rest of the codebase [reccmp/project/config.py:13-27]().

### ProjectFile Model
The `ProjectFile` represents the `reccmp-project.yml` file. It contains a dictionary of `ProjectFileTarget` objects [reccmp/project/config.py:100-104]().

*   **`filename`**: The base name of the binary (e.g., `LEGO1.DLL`) [reccmp/project/config.py:81]().
*   **`source_root`**: A `PathSequence` containing one or more directories for source code scanning [reccmp/project/config.py:82-85]().
*   **`hash`**: Contains the `sha256` string used to verify the original binary via the `Hash` dataclass [reccmp/project/config.py:73-76](), [reccmp/project/config.py:86]().
*   **`ghidra`**: A `YmlGhidraConfig` object for tool-specific settings [reccmp/project/config.py:92]().
*   **`data_sources`**: List of paths for additional data or CSV files [reccmp/project/config.py:87-90]().

### YAML Extensions: PathSequence
To support both single strings and lists of paths in YAML, `reccmp` uses a custom Pydantic type called `PathSequence` defined using `Annotated`, `BeforeValidator`, and `PlainSerializer` [reccmp/project/yml_extensions.py:26-33]().

*   **Coercion**: `coerce_sequence` wraps a single string into a tuple of `Path` objects during deserialization [reccmp/project/yml_extensions.py:7-15]().
*   **Reduction**: `reduce_sequence` unwraps a single-item tuple back into a string during serialization to keep the YAML clean [reccmp/project/yml_extensions.py:18-23]().

### Configuration Classes

Title: Configuration Schema Relationships
```mermaid
classDiagram
    class YmlFileModel {
        +from_file(Path)
        +from_str(str)
        +write_file(Path)
    }
    class ProjectFile {
        +dict targets
    }
    class ProjectFileTarget {
        +str filename
        +PathSequence source_root
        +Hash hash
        +list data_sources
        +YmlGhidraConfig ghidra
        +YmlReportConfig report
        +dict marker_aliases
    }
    class YmlGhidraConfig {
        +list ignore_types
        +list ignore_functions
        +list name_substitutions
        +bool allow_hash_mismatch
    }
    class UserFile {
        +dict targets
    }
    class BuildFile {
        +Path project
        +dict targets
    }
    
    YmlFileModel <|-- ProjectFile
    YmlFileModel <|-- UserFile
    YmlFileModel <|-- BuildFile
    ProjectFile *-- ProjectFileTarget
    ProjectFileTarget *-- YmlGhidraConfig
```
Sources: [reccmp/project/config.py:13-131](), [reccmp/project/yml_extensions.py:26-33]()

---

## Specialized Config Options

### GhidraConfig
The `GhidraConfig` class (and its YAML counterpart `YmlGhidraConfig`) controls how metadata is imported into Ghidra [reccmp/project/detect.py:81-118](), [reccmp/project/config.py:28-54]().

*   **`ignore_types`**: List of C++ type names to skip during import [reccmp/project/detect.py:82-86]().
*   **`ignore_functions`**: List of original addresses to skip [reccmp/project/detect.py:87-91]().
*   **`name_substitutions`**: A list of regex-replacement tuples (e.g., `(r"FUN_([0-9a-f]{8})", r"LEGO1_\1")`) used to rename functions during import [reccmp/project/detect.py:92-107]().
*   **`allow_hash_mismatch`**: A safety override that permits importing even if the Ghidra database hash doesn't match the project hash [reccmp/project/detect.py:108-117]().

### ReportConfig
Used to filter the output of comparison reports and supply visual assets [reccmp/project/detect.py:121-131](), [reccmp/project/config.py:56-71]().

*   **`ignore_functions`**: List of function names to exclude from the `reccmp-reccmp` report [reccmp/project/detect.py:122-123]().
*   **`ignore_variables`**: List of variable names to exclude from the `reccmp-datacmp` report [reccmp/project/detect.py:125-126]().
*   **`icon`**: Path to an icon PNG image used in SVG and HTML reports [reccmp/project/detect.py:128-129]().

Sources: [reccmp/project/detect.py:81-131](), [reccmp/project/config.py:28-71]()

---

## Project Initialization Logic

The project initialization and detection workflow relies on utility routines to bootstrap files and scan target directories.

1.  **ID Generation**: Unique sanitized target identifiers are derived from binary filenames [reccmp/project/detect.py:144-146]().
2.  **Hash Calculation**: `get_path_sha256` reads the original binary to establish the project's canonical SHA-256 checksum [reccmp/project/detect.py:153-154](), [reccmp/project/util.py:24]()
3.  **Target Verification**: `verify_target_names` ensures target parity across project, user, and build files [reccmp/project/detect.py:29-31]().

Sources: [reccmp/project/detect.py:29-77](), [reccmp/project/util.py:1-25]()

---

# Page: Target Detection and Resolution

# Target Detection and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/project/config.py](reccmp/project/config.py)
- [reccmp/project/detect.py](reccmp/project/detect.py)
- [reccmp/project/error.py](reccmp/project/error.py)
- [reccmp/tools/decomplint.py](reccmp/tools/decomplint.py)
- [tests/binfiles_test_setup.py](tests/binfiles_test_setup.py)
- [tests/constants.py](tests/constants.py)
- [tests/test_project_detect.py](tests/test_project_detect.py)
- [tests/test_project_yml.py](tests/test_project_yml.py)

</details>



RecCmp manages target discovery and resolution through a multi-tiered configuration system. It aggregates metadata from project-wide, user-specific, and build-environment files to construct a complete execution context for binary comparison.

## Configuration Discovery and Merging

The entry point for project loading is `RecCmpProject.from_directory` [reccmp/project/detect.py:236-238](). This function performs a recursive search for the `reccmp-project.yml` file, moving up parent directories until a project root is identified [reccmp/project/detect.py:68-77]().

Once the project root is found, the system attempts to load and merge three distinct YAML files:

| File | Class | Role |
| :--- | :--- | :--- |
| `reccmp-project.yml` | `ProjectFile` | Canonical list of targets, original binary hashes, and source paths [reccmp/project/config.py:100-104](). |
| `reccmp-user.yml` | `UserFile` | User-specific local paths to original binaries [reccmp/project/config.py:113-117](). |
| `reccmp-build.yml` | `BuildFile` | Environment-specific paths to recompiled binaries and PDBs, often generated by CMake [reccmp/project/config.py:127-131](). |

### Merging Logic
The `RecCmpProject` class iterates through target IDs defined in the `ProjectFile`. For each ID, it creates a `RecCmpPartialTarget` and populates it with data found in the other two configuration files [reccmp/project/detect.py:270-300](). If a target ID is present in user or build configs but missing from the project config, `verify_target_names` issues a warning to ensure the project file remains the source of truth [reccmp/project/detect.py:29-66]().

### Data Flow: Configuration to Target
This diagram illustrates how the `RecCmpProject` class orchestrates the merging of disparate YAML models into internal target representations.

**Configuration Model Resolution**
```mermaid
graph TD
    subgraph "Filesystem"
        P_YML["reccmp-project.yml"]
        U_YML["reccmp-user.yml"]
        B_YML["reccmp-build.yml"]
    end

    subgraph "Code Entity Space (Pydantic Models)"
        PF["ProjectFile"]
        UF["UserFile"]
        BF["BuildFile"]
    end

    subgraph "Resolution Logic"
        RCP["RecCmpProject.from_directory"]
        RPT["RecCmpPartialTarget"]
        RT["RecCmpTarget"]
    end

    P_YML --> PF
    U_YML --> UF
    B_YML --> BF

    PF -- "target_id lookup" --> RCP
    UF -- "original_path" --> RCP
    BF -- "recompiled_path/pdb" --> RCP

    RCP --> RPT
    RPT -- "validate_target()" --> RT
```
Sources: [reccmp/project/detect.py:236-300](), [reccmp/project/config.py:13-131]()

---

## Binary Detection by Hash

The `detect_project` function provides an automated way to populate `reccmp-user.yml` or `reccmp-build.yml` by scanning the filesystem for binaries matching the SHA-256 hashes defined in the project configuration [reccmp/project/detect.py:343-348]().

### Implementation Details
1.  **Scanning**: The tool iterates through a provided `search_path` [reccmp/project/detect.py:355-358]().
2.  **Hashing**: For every file encountered, it calculates the SHA-256 hash using `get_path_sha256` [reccmp/project/util.py:8-11]().
3.  **Matching**: It compares the file's hash against the `ProjectFileTarget.hash.sha256` value [reccmp/project/detect.py:372-375]().
4.  **Persistence**: If a match is found, the path is saved to the relevant configuration file (User or Build) via `YmlFileModel.write_file` [reccmp/project/config.py:23-26]().

**Binary Matching Logic**
```mermaid
flowchart TD
    START["detect_project()"] --> LOOP["Iterate search_path"]
    LOOP --> HASH["get_path_sha256(file)"]
    HASH --> COMPARE{"Hash == Project Target Hash?"}
    COMPARE -- "Yes" --> SAVE["Update UserFile/BuildFile"]
    COMPARE -- "No" --> LOOP
    SAVE --> END["YmlFileModel.write_file()"]
```
Sources: [reccmp/project/detect.py:343-400](), [reccmp/project/config.py:23-26](), [reccmp/project/util.py:8-11]()

---

## Validation: Partial to Full Target

A target exists in two states: `RecCmpPartialTarget` and `RecCmpTarget`.

### RecCmpPartialTarget
This class holds potentially incomplete information [reccmp/project/detect.py:133-176](). It allows the project to load even if the user hasn't configured their local paths yet.

### RecCmpTarget
This is a strict version of the target where all critical paths (original binary, recompiled binary, and PDB) are guaranteed to be present and valid `Path` objects [reccmp/project/detect.py:179-205]().

### Validation Process
The transition occurs via `RecCmpProject.get_target(target_id)`. This method:
1.  Retrieves the `RecCmpPartialTarget` for the ID [reccmp/project/detect.py:303-308]().
2.  Checks if the `original_path`, `recompiled_path`, and `recompiled_pdb` are set [reccmp/project/detect.py:321-325]().
3.  If any are missing, it raises an `IncompleteReccmpTargetError` [reccmp/project/detect.py:326-328]().
4.  Otherwise, it returns a fully instantiated `RecCmpTarget`.

| Attribute | RecCmpPartialTarget Type | RecCmpTarget Type |
| :--- | :--- | :--- |
| `original_path` | `Path \| None` | `Path` |
| `recompiled_path` | `Path \| None` | `Path` |
| `recompiled_pdb` | `Path \| None` | `Path` |

Sources: [reccmp/project/detect.py:133-205](), [reccmp/project/detect.py:302-331]()

---

## CMake Integration

The `reccmp-build.yml` file is typically not authored by hand but generated during the build process via CMake configuration modules. It records absolute paths to recompiled binaries and PDBs for each target [reccmp/project/config.py:120-131]().

Sources: [reccmp/project/config.py:120-131]()

---

# Page: Binary Formats and Image Abstraction

# Binary Formaths and Image Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/analysis/float_const.py](reccmp/analysis/float_const.py)
- [reccmp/analysis/funcinfo.py](reccmp/analysis/funcinfo.py)
- [reccmp/analysis/imports.py](reccmp/analysis/imports.py)
- [reccmp/analysis/vtordisp.py](reccmp/analysis/vtordisp.py)
- [reccmp/formats/elf.py](reccmp/formats/elf.py)
- [reccmp/formats/lx.py](reccmp/formats/lx.py)
- [reccmp/formats/macho.py](reccmp/formats/macho.py)
- [reccmp/formats/mz.py](reccmp/formats/mz.py)
- [reccmp/formats/pe.py](reccmp/formats/pe.py)
- [tests/test_image_pe.py](tests/test_image_pe.py)

</details>



The purpose of this section is to provide a high-level overview of the multi-format binary image abstraction layer in `reccmp`. This subsystem allows the comparison engine to interact with different executable binary formats (such as PE, ELF, MachO, NE, and LX/LE) through a unified programming interface, abstracting away format-specific header layouts, section mappings, and virtual address translation mechanisms.

For deep technical details, see the child pages:
- [PE Image Parsing](#4.1)
- [Other Supported Formats](#4.2)

## Image Abstraction Layer

The base `Image` class defines the abstract interface for all binary format parsers. It provides shared utilities to read raw bytes, null-terminated strings, and wide character strings from an executable using virtual addresses (`vaddr`), independent of how those addresses map to the underlying file payload [reccmp/formats/image.py:80-90]().

### Key Code Entities

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `Image` | Abstract base class defining common binary reading and section lookup contracts. | [reccmp/formats/image.py:80]() |
| `ImageSection` | Represents an individual section of a binary image with virtual and physical address bounds. | [reccmp/formats/image.py:43]() |
| `ImageImport` | Represents a dynamically linked symbol reference (function or variable). | [reccmp/formats/image.py:72]() |
| `ImageRegion` | Generic container representing a memory block of code or data. | [reccmp/formats/image.py:20]() |

### Virtual Memory Abstraction

The core mechanism of the abstraction layer is the `seek` method, which concrete subclasses must implement to resolve a virtual address to a `memoryview` buffer and its remaining valid length [reccmp/formats/image.py:91-98]().

**Natural Language Space: Image Reading**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ReadVirtualAddress"]
        B["HandleZeroPadding"]
        C["FindTargetSection"]
    end

    subgraph "CodeEntitySpace"
        A --> D["Image.read"]
        B --> E["Image.read_uninitialized_bytes"]
        C --> F["ImageSection.contains_vaddr"]
        D --> G["Image.seek"]
    end

    subgraph "ImplementationSpace"
        G --> H["PEImage.seek"]
        H --> I["PEImageHeader"]
    end
```
Sources: [reccmp/formats/image.py:67-98](), [reccmp/formats/image.py:152-166]().

## Supported Formats

While `reccmp` was initially built for Windows PE executables, its architecture supports multiple architectures and operating system binary layouts via a factory pattern.

### PE (Portable Executable)
The `PEImage` parser handles 32-bit and 64-bit Windows PE files, managing DOS/PE headers, section alignments, relocations, imports, exports, and CodeView PDB paths [reccmp/formats/pe.py:1-12](). For details, see [PE Image Parsing](#4.1).

### ELF (Executable and Linkable Format)
The `ElfImage` parser supports Linux and Unix-like targets, incorporating robust architecture mappings such as `EM_386`, `EM_ARM`, and `EM_X86_64` [reccmp/formats/elf.py:41-87](). For details, see [Other Supported Formats](#4.2).

### Other Formats
Additional concrete image implementations include:
* **NE (New Executable):** 16-bit segmented Windows binaries.
* **LX/LE (Linear Executable):** OS/2 and DOS 32-bit linear binaries [reccmp/formats/lx.py:84]().
* **MZ:** Real-mode DOS executables [reccmp/formats/mz.py:68]().
* **MachO:** macOS and iOS binaries [reccmp/formats/macho.py:33]().

**Natural Language Space: Format Detection and Hierarchy**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DetectBinaryFormat"]
        B["ParseHeader"]
        C["InstantiateParser"]
    end

    subgraph "CodeEntitySpace"
        A --> D["detect_image"]
        B --> E["ImageDosHeader.taste"]
        C --> F["PEImage.from_memory"]
        C --> G["ElfImage.from_memory"]
        C --> H["MZImage.from_memory"]
    end

    subgraph "AbstractionSpace"
        F --> I["Image"]
        G --> I
        H --> I
    end
```
Sources: [reccmp/formats/pe.py:19](), [reccmp/formats/elf.py:11](), [reccmp/formats/mz.py:68](), [reccmp/formats/lx.py:84](), [reccmp/formats/macho.py:33]().

## Address Translation and Relocation

A critical function of the image layer is identifying whether a particular virtual address is subject to relocation. This allows the comparison engine to separate fixed absolute addresses from relocation-dependent pointers.

* **Relocation Tracking:** `PEImage` maintains an index of relocated memory addresses to support analysis passes [tests/test_image_pe.py:138-141]().
* **Section Mapping:** Sections like `.text`, `.data`, and `.rdata` are queryable via index or name [tests/test_image_pe.py:35-42]().
* **Virtual vs. Raw Size Handling:** The abstraction layer emulates runtime behavior for uninitialized data (BSS), returning zero-filled buffers where physical file size is smaller than virtual size [tests/test_image_pe.py:80-83]().

| Feature | Code Entity / Method | Reference |
| :--- | :--- | :--- |
| Relocation Verification | `Image.is_relocated_addr` | [reccmp/formats/image.py:118-119]() |
| String Extraction | `Image.read_string` | [reccmp/formats/image.py:130-138]() |
| Section Retrieval | `PEImage.get_section_by_name` | [tests/test_image_pe.py:47]() |

Sources: [reccmp/formats/image.py:118-138](), [tests/test_image_pe.py:35-50](), [tests/test_image_pe.py:80-83](), [tests/test_image_pe.py:138-148]().

## Child Pages
- [PE Image Parsing](#4.1) — Deep dive into `PEImage`: MZ/PE header parsing, section layout, virtual address translation, relocation table handling, import/export directories, thunk detection, and PDB path extraction.
- [Other Supported Formats](#4.2) — Coverage of NE (16-bit Windows), ELF (Linux), MachO (macOS), LX/LE (OS/2), and MZ (DOS) image formats, their parsers, and the `detect_image` factory function.

---

# Page: PE Image Parsing

# PE Image Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/formats/pe.py](reccmp/formats/pe.py)
- [tests/mock_types_db.py](tests/mock_types_db.py)
- [tests/raw_image.py](tests/raw_image.py)
- [tests/test_image_pe.py](tests/test_image_pe.py)
- [tests/test_image_raw.py](tests/test_image_raw.py)

</details>



The `PEImage` class is the primary abstraction for interacting with Windows Portable Executable (PE) files [reccmp/formats/pe.py]() (see `tests/test_image_pe.py` for usage examples). It provides a high-level API for translating virtual addresses to file offsets, reading initialized and uninitialized (BSS) data, and extracting metadata such as relocation tables, imports, exports, and debug information.

## Header Parsing and Structure

The parsing process begins with the `ImageDosHeader` (MZ header) to locate the PE signature [reccmp/formats/pe.py:20-21](). Once found, `PEImageFileHeader` and `PEImageOptionalHeader` are extracted to determine the machine architecture, entry point, image base, and section layout [reccmp/formats/pe.py:86-108, 182-214]().

### PE Architecture Discovery
The system supports a wide range of architectures defined in the `PEMachine` enumeration [reccmp/formats/pe.py:33-62](). During initialization, the `PEImageFileHeader.from_memory` method validates the "PE\0\0" signature and unpacks the COFF header [reccmp/formats/pe.py:97-108]().

### Entity Space Mapping: Headers to Code
The following diagram illustrates how PE header structures defined in the Windows SDK are represented as Pydantic-like dataclasses within the `reccmp.formats.pe` module.

**PE Header Data Flow**
```mermaid
graph TD
    subgraph "Binary File"
        MZ["MZHeader"]
        PE_SIG["PESignature"]
        COFF["COFFHeader"]
        OPT["OptionalHeader"]
    end

    subgraph "reccmp.formats.pe"
        DOS_H["ImageDosHeader"]
        FILE_H["PEImageFileHeader"]
        OPT_H["PEImageOptionalHeader"]
    end

    MZ --> DOS_H
    PE_SIG --> FILE_H
    COFF --> FILE_H
    OPT --> OPT_H

    FILE_H -->|"number_of_sections"| SECT["PESectionHeader"]
    OPT_H -->|"directories"| DIR["PEDataDirectoryItemHeader"]
```
Sources: [reccmp/formats/pe.py:86-108](), [reccmp/formats/pe.py:182-214](), [reccmp/formats/pe.py:20-21]()

## Section Layout and Address Translation

Sections are represented by the `ImageSection` class, which maintains both a `virtual_range` and a `physical_range` [reccmp/formats/image.py](). This distinction is critical for handling sections where the virtual size exceeds the raw data size (e.g., the `.data` section containing BSS data).

### Virtual Address Translation
The `PEImage` class implements the `seek` method to translate a Virtual Address (VA) into a buffer of bytes [reccmp/formats/image.py](). 

1.  **Validation**: The VA is checked against the loaded `sections`.
2.  **Mapping**: If the VA falls within a section's `virtual_range`, the corresponding offset in the `physical_range` is calculated.
3.  **BSS Handling**: If the VA points to uninitialized data (where `virtual_size > size_of_raw_data`), `PEImage` returns a zeroed buffer to emulate runtime behavior [tests/test_image_pe.py:80-92]().

### Virtual Memory Read Pipeline
The following diagram bridges the virtual address space queries to code functions within `PEImage` and `RawImage`.

**Virtual Address Read Flow**
```mermaid
graph TD
    subgraph "Client Request"
        VA["binfile.read(addr, size)"]
    end

    subgraph "reccmp.formats.pe"
        PE["PEImage.seek"]
        VAL["InvalidVirtualAddressError"]
        READ["PEImage.read"]
    end

    subgraph "Memory Region Types"
        INIT["Initialized Data"]
        BSS["Uninitialized BSS Padding"]
    end

    VA --> PE
    PE -->|OutOfBounds| VAL
    PE -->|InBounds| READ
    READ -->|PhysicalBytes| INIT
    READ -->|BeyondRawData| BSS
    BSS -->|ZeroPadding| OUT["Bytes Buffer"]
    INIT --> OUT
```
Sources: [reccmp/formats/pe.py](), [tests/test_image_pe.py:70-117](), [tests/test_image_raw.py:81-115]()

| Section Attribute | Description |
| :--- | :--- |
| `virtual_address` | The starting address of the section in memory [reccmp/formats/image.py](). |
| `virtual_size` | The total size of the section when loaded [reccmp/formats/image.py](). |
| `size_of_raw_data` | The size of the data stored on disk [reccmp/formats/image.py](). |
| `flags` | Permissions (READ, WRITE, EXECUTE) and type (BSS) [reccmp/formats/image.py](). |

Sources: [tests/test_image_pe.py:45-51](), [tests/test_image_pe.py:80-92]()

## Relocation and Thunk Detection

Relocation handling is essential for comparing binaries that may be loaded at different base addresses.

### Relocation Table Handling
`PEImage` parses the `BASE_RELOCATION_TABLE` directory [reccmp/formats/pe.py:157](). The method `get_relocated_addresses` identifies all unique addresses in the binary that are subject to fixups [tests/test_image_pe.py:138-141](). This is used by the comparison engine to ignore differences in absolute addresses that are simply the result of relocation [tests/test_image_pe.py:143-148]().

### Import and Export Directories
*   **Imports**: Parsed from the `IMPORT_TABLE`. The engine extracts `ImageImport` objects containing the module name, function name, and the address of the IAT entry [reccmp/formats/image.py](), [tests/test_image_pe.py:151-160]().
*   **Exports**: Parsed to identify public API boundaries, often used to find `DllMain` or exported C++ symbols [tests/test_image_pe.py:162-166]().

Sources: [reccmp/formats/pe.py:150-167](), [tests/test_image_pe.py:138-166]()

## String and Data Extraction

The `Image` base class provides utility methods for reading common data types from the virtual address space.

*   **`read_string`**: Uses a regex `r_szstring` to read null-terminated C-strings [reccmp/formats/image.py]() [tests/test_image_pe.py:129-131]().
*   **`read_widechar`**: Uses `r_widestring` to read UTF-16 LE strings, ensuring the byte count is even [reccmp/formats/image.py]() [tests/test_image_pe.py:134-135]().
*   **`read`**: A general-purpose method that handles reading across the boundary of initialized and uninitialized data by padding with null bytes [reccmp/formats/image.py]() [tests/test_image_pe.py:80-92]().

Sources: [tests/test_image_pe.py:80-136]()

## PDB Path Extraction
The `PEImage` identifies the path to the associated PDB file by locating the `IMAGE_DEBUG_DIRECTORY` of type `IMAGE_DEBUG_TYPE_CODEVIEW` [reccmp/formats/pe.py:157](). This path is crucial for the `CvdumpRunner` to locate the debug symbols required for a full comparison.

Sources: [reccmp/formats/pe.py:150-167]()

---

# Page: Other Supported Formats

# Other Supported Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/binfile-lego.yml](.github/workflows/binfile-lego.yml)
- [.github/workflows/binfile-ski.yml](.github/workflows/binfile-ski.yml)
- [.github/workflows/binfiles.yml](.github/workflows/binfiles.yml)
- [reccmp/analysis/float_const.py](reccmp/analysis/float_const.py)
- [reccmp/analysis/funcinfo.py](reccmp/analysis/funcinfo.py)
- [reccmp/analysis/imports.py](reccmp/analysis/imports.py)
- [reccmp/analysis/vtordisp.py](reccmp/analysis/vtordisp.py)
- [reccmp/compare/asm/instgen.py](reccmp/compare/asm/instgen.py)
- [reccmp/compare/asm/parse.py](reccmp/compare/asm/parse.py)
- [reccmp/formats/elf.py](reccmp/formats/elf.py)
- [reccmp/formats/image.py](reccmp/formats/image.py)
- [reccmp/formats/lx.py](reccmp/formats/lx.py)
- [reccmp/formats/macho.py](reccmp/formats/macho.py)
- [reccmp/formats/mz.py](reccmp/formats/mz.py)
- [reccmp/formats/ne.py](reccmp/formats/ne.py)
- [tests/binfiles/.gitignore](tests/binfiles/.gitignore)
- [tests/test_demangler.py](tests/test_demangler.py)
- [tests/test_image_ne.py](tests/test_image_ne.py)
- [tests/test_instgen.py](tests/test_instgen.py)
- [tests/test_sanitize32.py](tests/test_sanitize32.py)

</details>



While `reccmp` primarily focuses on Modern Windows Portable Executable (PE) binaries, it provides a comprehensive image abstraction layer for parsing and analyzing legacy and cross-platform executable formats. This architecture allows the comparison engine to process 16-bit Windows (`NE`), Linux/BSD (`ELF`), macOS (`Mach-O`), OS/2 and DOS extenders (`LX/LE`), and legacy DOS (`MZ`) binaries by projecting their internal layouts onto a unified `Image` interface [reccmp/formats/image.py:81-170]().

## Image Abstraction and Detection

All binary formats are wrapped by subclasses of the `Image` base class [reccmp/formats/image.py:81-170](), which establishes standard contracts for virtual memory translation, section management, string reading, and symbol extraction.

### The `detect_image` Factory
The entry point for binary loading is the `detect_image` factory function. It inspects file magic headers within the raw buffer to instantiate the correct image parser class:
*   **MZ / PE / NE / LE / LX**: Inspects the DOS header (`ImageDosHeader`) for the `MZ` signature [reccmp/formats/mz.py:12-24]() and checks for extended headers at the offset specified in the DOS stub.
*   **ELF**: Checks for the 4-byte `\x7fELF` magic sequence to instantiate `ElfImage` [reccmp/formats/elf.py:14-16]().
*   **Mach-O**: Inspects magic numbers like `0xFEEDFACE` or `0xFEEDFACF` to instantiate `MachOImage`.

### The `Image` Base Class API
Subclasses implement core abstract methods to support uniform memory access across disparate architectures:
*   `seek(vaddr: int)`: Resolves a virtual address to a `memoryview` stream and returns the remaining valid byte count [reccmp/formats/image.py:93-100](). Raises `InvalidVirtualAddressError` if out of bounds [reccmp/formats/image.py:99]().
*   `read(vaddr: int, size: int)`: Reads a block of bytes, automatically padding uninitialized or BSS regions with zeros if physical data is smaller than virtual size [reccmp/formats/image.py:157-170]().
*   `read_string(vaddr: int)` / `read_widechar(vaddr: int)`: Heuristically extracts null-terminated ASCII or UTF-16 LE strings from virtual memory [reccmp/formats/image.py:135-155]().

**Format Detection and Data Flow**
```mermaid
graph TD
    A["RawBinaryFile"] --> B["detect_image()"]
    B --> C{"HeaderInspection"}
    C -- "MZSignature" --> D{"ExtendedHeader"}
    D -- "PEHeader" --> E["PEImage"]
    D -- "NEHeader" --> F["NEImage"]
    D -- "LX/LEHeader" --> G["LXImage"]
    D -- "None/StubOnly" --> H["MZImage"]
    C -- "0x7fELF" --> I["ElfImage"]
    C -- "MachOMagic" --> J["MachOImage"]
    
    E & F & G & H & I & J --> K["ImageBaseClass"]
    K --> L["seek(vaddr) / read(vaddr, size)"]
    L --> M["ComparisonEngine"]
```
Sources: [reccmp/formats/image.py:81-170](), [reccmp/formats/mz.py:1-24](), [reccmp/formats/elf.py:14-16]()

---

## NE (New Executable) - 16-bit Windows

The `NEImage` format handler parses 16-bit Windows segmented binaries (such as Windows 3.1 applications).

### Segmentation and Address Translation
NE binaries use segmented memory models (`segment:offset`). `reccmp` flattens this multi-segment layout into a continuous 32-bit virtual address space to integrate with the 32-bit comparison engine:
*   Virtual addresses for segments are computed by scaling the segment index, multiplying by 8 to align with Ghidra's internal memory space expectations (`ProtectedAddressSpace::getNextOpenSegment`) [reccmp/formats/ne.py:145-149]().
*   `NESegmentTableEntry` records determine physical sectors, segment flags (`NESegmentFlags`), minimum allocation sizes, and whether relocations are present [reccmp/formats/ne.py:57-80]().

### Relocation Chain Parsing
NE relocation tables follow the physical data of each segment [reccmp/formats/ne.py:164-166](). `iter_relocations` extracts raw relocation entries [reccmp/formats/ne.py:108-121](), while `iter_reloc_chain` traverses linked lists of fixup sites within the segment buffer terminated by `0xFFFF` [reccmp/formats/ne.py:123-132](). Supported relocation types include internal references (`INTERNALREF`), import ordinals (`IMPORTORDINAL`), and import names (`IMPORTNAME`) [reccmp/formats/ne.py:82-95]().

**NE Image Processing Architecture**
```mermaid
graph LR
    subgraph "Code Entity Space"
        NE_IMG["NEImage"]
        SEG_TAB["NESegmentTableEntry"]
        REL_CHAIN["iter_reloc_chain"]
        SEC["ImageSection"]
    end

    subgraph "Natural Language Concepts"
        SEG_16["16-bit Segments"]
        FIXUP["Relocation Fixups"]
        FLAT_VA["Flattened 32-bit VA"]
    end

    SEG_16 -- "parsed into" --> SEG_TAB
    SEG_TAB -- "translates to" --> FLAT_VA
    FLAT_VA -- "creates" --> SEC
    FIXUP -- "resolved via" --> REL_CHAIN
    REL_CHAIN -- "patches" --> NE_IMG
```
Sources: [reccmp/formats/ne.py:57-192](), [tests/test_image_ne.py:36-60]()

---

## ELF (Executable and Linkable Format)

The `ElfImage` parser supports Linux and UNIX ELF binaries across 32-bit and 64-bit architectures.

### Implementation Details
*   **Architecture & Endianness**: Determines bitness via the ELF class identifier (`EI_CLASS`) and endianness (`EI_DATA`), configuring unpack formats accordingly.
*   **Machine Identification**: Utilizes the comprehensive `ElfMachine` enumeration, mapping values from `EM_386` (Intel 386) to `EM_X86_64` and `EM_ARM` [reccmp/formats/elf.py:41-172]().
*   **Section Header Parsing**: Iterates the Section Header Table to construct `ImageSection` objects, distinguishing executable code (`SHT_PROGBITS`), data segments, and uninitialized BSS storage (`SHT_NOBITS`).

Sources: [reccmp/formats/elf.py:1-172]()

---

## LX/LE (Linear Executable)

The `LXImage` parser supports Linear Executable binaries used by OS/2 2.0+ (`LX`) and Windows 3.x VxD drivers or DOS extenders (`LE`).

*   Unlike segment-based NE binaries, LX/LE formats use a flat 32-bit linear address space divided into objects and pages.
*   The parser reads the Object Table to establish base virtual memory boundaries and resolves physical file offsets using the Page Map table, handling non-contiguous page allocations.

Sources: [reccmp/formats/ne.py:1-10](), [reccmp/formats/image.py:81-100]()

---

## Mach-O (Mach Object)

The `MachOImage` parser handles macOS and iOS executable binaries.
*   Parses Mach-O file headers and load commands (such as `LC_SEGMENT` and `LC_SEGMENT_64`).
*   Extracts segment load addresses, file offsets, and protection flags to populate `ImageSection` mappings, supporting both 32-bit and 64-bit variants.

Sources: [reccmp/formats/image.py:81-100]()

---

## MZ (DOS Executable)

The `MZImage` parser handles legacy 16-bit DOS executables (`.exe`).
*   Parses the `ImageDosHeader` structure located at the start of the file [reccmp/formats/mz.py:1-24]().
*   Processes MZ relocation tables consisting of `segment:offset` pairs that adjust load-time references relative to the segment base.
*   Serves as the foundation parser for extended formats (`PE`, `NE`, `LX`) which retain the initial DOS stub and header.

Sources: [reccmp/formats/mz.py:1-40](), [reccmp/formats/ne.py:18-21]()

---

# Page: PDB and CodeView Processing

# PDB and CodeView Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/intro.md](docs/intro.md)
- [reccmp/cvdump/analysis.py](reccmp/cvdump/analysis.py)
- [reccmp/cvdump/parser.py](reccmp/cvdump/parser.py)
- [reccmp/cvdump/runner.py](reccmp/cvdump/runner.py)
- [reccmp/tools/cvdump.py](reccmp/tools/cvdump.py)
- [setup.cfg](setup.cfg)
- [tests/test_compare_ingest_cvdump.py](tests/test_compare_ingest_cvdump.py)
- [tests/test_cvdump_lines.py](tests/test_cvdump_lines.py)
- [tests/test_cvdump_sections.py](tests/test_cvdump_sections.py)

</details>



The `reccmp` toolset relies on the extraction of rich debug information from Program Database (PDB) files to perform accurate binary comparisons. This process is centered around `cvdump.exe`, a Microsoft utility that dumps CodeView records into a textual format, which is then parsed and analyzed by `reccmp` [reccmp/cvdump/runner.py:53-104]().

This system bridges the gap between raw binary addresses and the high-level semantic constructs (functions, classes, variables) used in C++ source code.

## System Architecture

The processing pipeline follows a linear flow from the PDB file to a structured collection of "nodes" representing binary entities.

### CodeView Processing Flow
The following diagram illustrates how `reccmp` transforms PDB data into internal models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PDB["PDB File (Debug Symbols)"]
        CV_TXT["CodeView Text Dump"]
    end

    subgraph "Code Entity Space"
        Runner["Cvdump Runner reccmp/cvdump/runner.py"]
        Parser["CvdumpParser reccmp/cvdump/parser.py"]
        Types["CvdumpTypesParser reccmp/cvdump/types.py"]
        Symbols["CvdumpSymbolsParser reccmp/cvdump/symbols.py"]
        Analysis["CvdumpAnalysis reccmp/cvdump/analysis.py"]
        Nodes["CvdumpNode Objects"]
    end

    PDB --> Runner
    Runner -- "invokes cvdump.exe" --> CV_TXT
    CV_TXT --> Parser
    Parser --> Types
    Parser --> Symbols
    Parser --> Analysis
    Analysis --> Nodes
```
Sources: [reccmp/cvdump/runner.py:95-104](), [reccmp/cvdump/parser.py:112-125](), [reccmp/cvdump/analysis.py:140-151]()

## Cvdump Execution and Parsing

The `Cvdump` class manages the execution of the bundled `cvdump.exe` utility [reccmp/cvdump/runner.py:53-56](). On Linux systems, it automatically prefixes the command with `wine` to ensure compatibility [reccmp/cvdump/runner.py:90-93]().

The utility is invoked with specific `DumpOpt` flags to extract different sections of the PDB:
*   `LINES`: Maps virtual addresses to source code line numbers [reccmp/cvdump/parser.py:134-153]().
*   `SYMBOLS`: Detailed information on functions, local variables, and stack frames [reccmp/cvdump/parser.py:124]().
*   `GLOBALS`: Global and static variable definitions [reccmp/cvdump/parser.py:169-182]().
*   `PUBLICS`: Mangled names for exported symbols, vtables, and string constants [reccmp/cvdump/parser.py:154-167]().
*   `TYPES`: Type definitions (classes, structs, enums) used for data comparison [reccmp/cvdump/parser.py:123]().

For details on the execution environment and section-specific regex patterns, see [Cvdump Runner and Parser](#5.1).

Sources: [reccmp/cvdump/runner.py:12-30](), [reccmp/cvdump/parser.py:112-128]()

## Type Reconstruction

A critical component of the PDB processing is the `CvdumpTypesParser`. This parser processes the `TYPES` section to reconstruct the C++ type hierarchy [reccmp/cvdump/parser.py:123](). It handles complex CodeView leaves such as classes, structures, and field lists to determine the memory layout of objects.

This information is vital for `reccmp-datacmp`, as it allows the tool to unpack raw binary data into human-readable fields based on the original struct definitions.

For details on type reconstruction and scalar mapping, see [CodeView Type System](#5.2).

Sources: [reccmp/cvdump/parser.py:123]()

## Symbol Collation and Analysis

The `CvdumpAnalysis` class acts as the final aggregator [reccmp/cvdump/analysis.py:140-142](). It takes the disparate information from the parser (addresses from `PUBLICS`, sizes from `SECTION CONTRIBUTIONS`, and names from `SYMBOLS`) and merges them into `CvdumpNode` objects [reccmp/cvdump/analysis.py:51-78]().

### Entity Classification
`CvdumpAnalysis` uses name heuristics and section data to classify entities into `EntityType` enums:
*   **Functions**: Identified via mangled names containing parameter info [reccmp/cvdump/analysis.py:112-118]().
*   **Vtables**: Detected via the `??_7` prefix in decorated names [reccmp/cvdump/analysis.py:86-89]().
*   **Strings**: Identified via `??_C@_0` (ASCII) or `??_C@_1` (Wide) prefixes [reccmp/cvdump/analysis.py:97-101]().
*   **Floats**: Identified via `__real@` prefixes, where the size is often encoded in the symbol name (e.g., `__real@4` for 4-byte floats) [reccmp/cvdump/analysis.py:103-110]().

### Symbol-to-Node Mapping
This diagram shows how different CodeView record types are associated with internal `reccmp` entities.

```mermaid
graph LR
    subgraph "CodeView Records"
        S_GPROC32["S_GPROC32 (Function)"]
        S_GDATA32["S_GDATA32 (Global)"]
        S_PUB32["S_PUB32 (Public Symbol)"]
    end

    subgraph "reccmp Analysis"
        Node["CvdumpNode reccmp/cvdump/analysis.py"]
        E_FUNC["EntityType.FUNCTION"]
        E_DATA["EntityType.DATA"]
        E_VTABLE["EntityType.VTABLE"]
    end

    S_GPROC32 --> Node
    S_GDATA32 --> Node
    S_PUB32 --> Node

    Node --> E_FUNC
    Node --> E_DATA
    Node --> E_VTABLE
```
Sources: [reccmp/cvdump/analysis.py:51-118](), [reccmp/cvdump/parser.py:80-89]()

## Child Pages
*   [Cvdump Runner and Parser](#5.1) — Detailed look at `cvdump.exe` invocation, Wine integration, and the regex-based parsing of PDB sections.
*   [CodeView Type System](#5.2) — Deep dive into the reconstruction of C++ types and the handling of forward references in CodeView.

Sources: [reccmp/cvdump/runner.py:53-104](), [reccmp/cvdump/analysis.py:140-151]()

---

# Page: Cvdump Runner and Parser

# Cvdump Runner and Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/cvdump/analysis.py](reccmp/cvdump/analysis.py)
- [reccmp/cvdump/parser.py](reccmp/cvdump/parser.py)
- [reccmp/cvdump/symbols.py](reccmp/cvdump/symbols.py)
- [reccmp/ghidra/importer/exceptions.py](reccmp/ghidra/importer/exceptions.py)
- [tests/test_compare_ingest_cvdump.py](tests/test_compare_ingest_cvdump.py)
- [tests/test_cvdump_analysis.py](tests/test_cvdump_analysis.py)
- [tests/test_cvdump_lines.py](tests/test_cvdump_lines.py)
- [tests/test_cvdump_parser.py](tests/test_cvdump_parser.py)
- [tests/test_cvdump_sections.py](tests/test_cvdump_sections.py)
- [tests/test_cvdump_symbols.py](tests/test_cvdump_symbols.py)

</details>



The **Cvdump Runner and Parser** subsystem is responsible for extracting debug information from Program Database (`.pdb`) files. It leverages the bundled `cvdump.exe` utility to produce a textual representation of CodeView data, which is then parsed into structured Python objects (`CvdumpNode`, `SymbolsEntry`, `PublicsEntry`, etc.) for binary comparison and symbol analysis.

## Cvdump Runner and Execution

The `Cvdump` class manages the execution of the `cvdump.exe` binary. Because `cvdump.exe` is a Win32 executable, the runner includes logic to invoke it via **Wine** when running on non-Windows platforms.

### DumpOptions (`DumpOpt`) and CLI Flags

| Option (`DumpOpt`) | `cvdump.exe` Flag | Description |
| :--- | :--- | :--- |
| `LINES` | `-l` | Line number to address mappings |
| `SYMBOLS` | `-s` | Local and global symbols (functions, stack vars) |
| `GLOBALS` | `-g` | Global variables and proc references |
| `PUBLICS` | `-p` | Publicly exported symbols (mangled names, vtables) |
| `SECTION_CONTRIB` | `-seccontrib` | Size and location of section contributions |
| `MODULES` | `-m` | Object and library file metadata |
| `TYPES` | `-t` | CodeView type definitions |

```mermaid
graph TD
    subgraph "Execution Layer"
    A["Cvdump"] -- "cmd_line()" --> B["subprocess.Popen"]
    B -- "wine (if Linux)" --> C["cvdump.exe"]
    end

    subgraph "Stream Processing"
    C -- "stdout" --> D["iter_cvdump_sections"]
    D -- "yield (name, text)" --> E["CvdumpParser.read_section"]
    end

    subgraph "Specialized Parsers"
    E -- "TYPES" --> F["CvdumpTypesParser"]
    E -- "SYMBOLS" --> G["CvdumpSymbolsParser"]
    E -- "LINES/GLOBALS/..." --> H["CvdumpParser Regex Logic"]
    end
```

Sources:
- `Cvdump` class definition: [reccmp/cvdump/runner.py:53-56]()
- Wine/NT command logic: [reccmp/cvdump/runner.py:86-93]()
- `DumpOpt` and flag mapping: [reccmp/cvdump/runner.py:12-30]()
- Section iteration: [reccmp/cvdump/runner.py:33-51]()

---

## CvdumpParser Sections and NamedTuples

The `CvdumpParser` [reccmp/cvdump/parser.py:112]() is the central orchestrator for processing text sections. It maintains several lists and dictionaries to store extracted metadata using typed `NamedTuple` records.

### Key Data Structures and Section Handlers
- **`lines`**: A dictionary mapping `PureWindowsPath` to lists of `LineValue` (line number, section, offset) [reccmp/cvdump/parser.py:111]().
- **`publics`**: A list of `PublicsEntry` containing mangled names, sections, offsets, and flags [reccmp/cvdump/parser.py:57]().
- **`globals`**: A list of `GdataEntry` for global and link-local variables [reccmp/cvdump/parser.py:80]().
- **`sizerefs`**: A list of `SizeRefEntry` mapped from section contributions [reccmp/cvdump/parser.py:71]().
- **`is_16bit_type_pool`**: Determined by checking for the `_CONVERT_16BIT_TYPES_MESSAGE` (`*** Converting 16-bit types to 32-bit equivalents`) in the `TYPES` section [reccmp/cvdump/parser.py:45]().

Sources:
- `CvdumpParser` class and attributes: [reccmp/cvdump/parser.py:112-133]()
- Line section parser (`_lines_section`): [reccmp/cvdump/parser.py:134-153]()
- Publics section parser (`_publics_section`): [reccmp/cvdump/parser.py:154-168]()
- Globals section parser (`_globals_section`): [reccmp/cvdump/parser.py:169-183]()
- Section contributions (`_section_contributions`): [reccmp/cvdump/parser.py:184-191]()

---

## CvdumpSymbolsParser and Symbol Records

The `CvdumpSymbolsParser` [reccmp/cvdump/symbols.py:44]() handles the complex `SYMBOLS` section, extracting function entries (`S_GPROC32`, `S_LPROC32`) [reccmp/cvdump/symbols.py:164](), stack/register variables (`S_BPREL32`, `S_REGISTER`) [reccmp/cvdump/symbols.py:179](), and local static variables (`S_LDATA32`) [reccmp/cvdump/symbols.py:102]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL_GPROC["S_GPROC32: ViewROI::IntrinsicImportance"]
    NL_BPREL["S_BPREL32: [FFFFFFD0], Type: 0x10EC, this"]
    NL_LDATA["S_LDATA32: [0003:0000B3C4], Type: T_INT4, got_it_already"]
    end

    subgraph "CodeEntitySpace"
    CE_ENTRY["SymbolsEntry(type='S_GPROC32', name='ViewROI::IntrinsicImportance')"]
    CE_STACK["StackOrRegisterSymbol(symbol_type='S_BPREL32', data_type=0x10EC, name='this')"]
    CE_LDATA["LdataEntry(section=3, offset=0xB3C4, name='got_it_already')"]
    end

    NL_GPROC --> CE_ENTRY
    NL_BPREL --> CE_STACK
    NL_LDATA --> CE_LDATA
    CE_STACK -- "appended to symbols" --> CE_ENTRY
    CE_LDATA -- "appended to static_variables" --> CE_ENTRY
```

Sources:
- `CvdumpSymbolsParser` class: [reccmp/cvdump/symbols.py:44-127]()
- `SymbolsEntry` definition: [reccmp/cvdump/symbols.py:29-41]()
- Generic line parsing: [reccmp/cvdump/symbols.py:131-200]()

---

## CvdumpAnalysis Collation

`CvdumpAnalysis` [reccmp/cvdump/analysis.py:140]() collates parsed data from `CvdumpParser` into a list of `CvdumpNode` instances [reccmp/cvdump/analysis.py:51]().

### Symbol Collation, Sizing, and Truncation
1. **Node Classification**: `CvdumpNode.set_decorated` inspects decorated names (e.g., `??_7` for vtables, `??_C@_0` for strings, `__real@` for float constants) to assign `EntityType` and friendly names [reccmp/cvdump/analysis.py:83-118]().
2. **Size Resolution**: `CvdumpNode.size()` reconciles confirmed sizes from lines/headers, estimated inter-symbol distances within sections, and `SECTION CONTRIBUTIONS` [reccmp/cvdump/analysis.py:128-138](). Unit tests validate these sizing heuristics across section boundaries [tests/test_compare_ingest_cvdump.py:26-127]().
3. **Symbol Truncation**: The `truncate_symbols` property checks `is_16bit_type_pool` to determine whether long symbol names are truncated (matching MSVC 4.x-era behavior) [reccmp/cvdump/analysis.py:148-156]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL_PUB["PUBLICS: S_PUB32: ??_7Score@@6B@"]
    NL_SYM["SYMBOLS: S_GPROC32: RegistrationBook::ReadyWorld"]
    NL_SEC["SECTION CONTRIBUTIONS: 0032 0003:0001292A 00000100"]
    end

    subgraph "CodeEntitySpace"
    CA["CvdumpAnalysis"]
    NODE["CvdumpNode(section=3, offset=0x1292A, node_type=EntityType.VTABLE)"]
    end

    NL_PUB --> CA
    NL_SYM --> CA
    NL_SEC --> CA
    CA --> NODE
```

Sources:
- `CvdumpAnalysis` class: [reccmp/cvdump/analysis.py:140-172]()
- `CvdumpNode` implementation: [reccmp/cvdump/analysis.py:50-138]()
- Size estimation test suite: [tests/test_compare_ingest_cvdump.py:26-127]()
- 16-bit type pool tests: [tests/test_cvdump_sections.py:21-40]()

---

# Page: CodeView Type System

# CodeView Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/cvdump/cvinfo.py](reccmp/cvdump/cvinfo.py)
- [reccmp/cvdump/type_leaves.py](reccmp/cvdump/type_leaves.py)
- [reccmp/cvdump/types.py](reccmp/cvdump/types.py)
- [reccmp/ghidra/importer/type_conversion.py](reccmp/ghidra/importer/type_conversion.py)
- [reccmp/ghidra/importer/type_importer.py](reccmp/ghidra/importer/type_importer.py)
- [tests/cvdump_sample/README.md](tests/cvdump_sample/README.md)
- [tests/cvdump_sample/base-padding.txt](tests/cvdump_sample/base-padding.txt)
- [tests/cvdump_sample/cpp/base_padding.cpp](tests/cvdump_sample/cpp/base_padding.cpp)
- [tests/cvdump_sample/cpp/diamond_duplicate.cpp](tests/cvdump_sample/cpp/diamond_duplicate.cpp)
- [tests/cvdump_sample/cpp/diamond_virtual.cpp](tests/cvdump_sample/cpp/diamond_virtual.cpp)
- [tests/cvdump_sample/cpp/multiple_inheritance.cpp](tests/cvdump_sample/cpp/multiple_inheritance.cpp)
- [tests/cvdump_sample/cpp/multiple_inheritance_virtual_functions.cpp](tests/cvdump_sample/cpp/multiple_inheritance_virtual_functions.cpp)
- [tests/cvdump_sample/cpp/vbase_after_base.cpp](tests/cvdump_sample/cpp/vbase_after_base.cpp)
- [tests/cvdump_sample/cpp/vbase_alignment.cpp](tests/cvdump_sample/cpp/vbase_alignment.cpp)
- [tests/test_compare_mutate_match_array.py](tests/test_compare_mutate_match_array.py)
- [tests/test_cvdump_types.py](tests/test_cvdump_types.py)

</details>



The CodeView Type System in `reccmp` is responsible for parsing and reconstructing C++ type hierarchies from the `TYPES` section of PDB files. This is primarily handled by the `CvdumpTypesParser`, which processes the output of `cvdump.exe` to build a structured representation of classes, structs, unions, enums, and pointers.

## Overview and Data Flow

The type system bridges the gap between raw CodeView leaf records and high-level C++ entities used by the comparison engine and the Ghidra importer.

### Key Components
- **`CvdumpTypesParser`**: The core state machine that parses text output from `cvdump` using regular expressions [reccmp/cvdump/types.py:144-164]().
- **`CvdumpTypeKey`**: A specialized integer wrapper (e.g., `0x1001`) used to uniquely identify types in the CodeView TPI stream [reccmp/cvdump/cvinfo.py:11-13]().
- **`CvInfoType`**: A `NamedTuple` representing primitive scalar types (e.g., `T_INT4`, `T_REAL32`) including their size and `struct.unpack` format characters [reccmp/cvdump/cvinfo.py:29-41]().

### Data Flow Diagram: Type Reconstruction

This diagram shows how raw CodeView leaf records are transformed into structured `TypeInfo` objects.

```mermaid
graph TD
    subgraph "Natural Language Space (C++ Concepts)"
        CPP_CLASS["C++ Class/Struct"]
        CPP_MEM["Member Variable"]
        CPP_PTR["Pointer/Array"]
    end

    subgraph "Code Entity Space (reccmp/cvdump/types.py)"
        C_PARSER["CvdumpTypesParser"]
        C_PARSED_TYPE["CvdumpParsedType (TypedDict)"]
        C_TYPE_INFO["TypeInfo (NamedTuple)"]
        C_SCALAR["ScalarType"]
    end

    subgraph "CodeView Leaves (PDB)"
        LF_CLASS["LF_CLASS / LF_STRUCTURE"]
        LF_FIELDLIST["LF_FIELDLIST"]
        LF_POINTER["LF_POINTER"]
        LF_ARRAY["LF_ARRAY"]
    end

    LF_CLASS --> C_PARSER
    LF_FIELDLIST --> C_PARSER
    LF_POINTER --> C_PARSER
    LF_ARRAY --> C_PARSER

    C_PARSER -->|Regex Match| C_PARSED_TYPE
    C_PARSED_TYPE -->|Resolve Dependencies| C_TYPE_INFO
    C_TYPE_INFO -->|Reconstruct Members| C_SCALAR
    
    C_TYPE_INFO -.->|Represents| CPP_CLASS
    C_SCALAR -.->|Represents| CPP_MEM
```
Sources: [reccmp/cvdump/types.py:144-164](), [reccmp/cvdump/types.py:202-222](), [reccmp/cvdump/types.py:75-92]()

---

## CvdumpTypesParser Implementation

The parser uses a collection of compiled regular expressions to identify CodeView leaf types and extract their attributes.

### Leaf Processing Logic
The parser identifies the start of a type record using `INDEX_RE` [reccmp/cvdump/types.py:149-149]() and then applies leaf-specific patterns:

| Leaf Type | Responsibility | Key Regex / Logic |
| :--- | :--- | :--- |
| `LF_CLASS` / `LF_STRUCTURE` | Reconstruct class name and size. | `CLASS_NAME_RE` [reccmp/cvdump/type_leaves.py:134-136]() |
| `LF_FIELDLIST` | Extract members, offsets, and base classes. | `LIST_RE`, `SUPERCLASS_RE` [reccmp/cvdump/type_leaves.py:103-113]() |
| `LF_ARRAY` | Determine element type and total byte length. | `LF_ARRAY_RE` [reccmp/cvdump/type_leaves.py:124-126]() |
| `LF_POINTER` | Identify the pointed-to type. | `LF_POINTER_RE` [reccmp/cvdump/type_leaves.py:147-149]() |
| `LF_ENUM` | Map enumeration names to integer values. | `LF_FIELDLIST_ENUMERATE` [reccmp/cvdump/type_leaves.py:120-122]() |

### Forward Reference Resolution
CodeView often emits `FORWARD REF` records for classes before their full definition is available. `CvdumpTypesParser` handles this by tracking `is_forward_ref` in the `CvdumpParsedType` dictionary [reccmp/cvdump/type_leaves.py:55-55](). The full definition (containing the `LF_FIELDLIST` reference) is resolved later by matching the Unique Name or UDT key [reccmp/cvdump/type_leaves.py:134-136]().

Sources: [reccmp/cvdump/types.py:144-222](), [tests/test_cvdump_types.py:72-76]()

---

## Scalar Type System and Unpacking

For binary data comparison (e.g., in `reccmp-datacmp`), the system must convert CodeView types into Python `struct.unpack` format strings.

### Scalar Mapping
Primitive types are mapped from CodeView constants (under `0x1000`) to `CvInfoType` definitions [reccmp/cvdump/cvinfo.py:11-13]().

| CodeView Name | Type Key | Footprint | Format Char |
| :--- | :--- | :--- | :--- |
| `T_INT4` | `0x0074` | 4 bytes | `i` |
| `T_REAL32` | `0x0040` | 4 bytes | `f` |
| `T_CHAR` | `0x0010` | 1 byte | `b` |
| `T_32PVOID` | `0x0403` | 4 bytes | `I` |

Sources: [reccmp/cvdump/cvinfo.py:49-100]()

### Format String Generation
The function `member_list_to_struct_string` iterates through a list of `ScalarType` members to build a gapless format string [reccmp/cvdump/types.py:120-128]().

```python
def member_list_to_struct_string(members: list[ScalarType]) -> str:
    """Create a string for use with struct.unpack"""

    format_string = "".join(m.format_char for m in members)
    if len(format_string) > 0:
        return "<" + format_string

    return ""
```
Sources: [reccmp/cvdump/types.py:120-128]()

---

## Virtual Inheritance and Base Classes

Complex C++ hierarchies involving virtual base classes are reconstructed using `LF_VBCLASS` and `LF_IVBCLASS` records found within field lists.

### Virtual Base Handling
- **`VirtualBaseClass`**: Stores the type key and index of a virtual base [reccmp/cvdump/type_leaves.py:27-31]().
- **`VirtualBasePointer`**: Tracks the offset of the virtual base pointer (`vbptr`) within the class layout [reccmp/cvdump/type_leaves.py:34-37]().

The parser uses `VBCLASS_RE` to extract the `vboffset` (offset to the vbptr) and `vbindex` (index into the vbtable) [reccmp/cvdump/type_leaves.py:116-118]().

Sources: [reccmp/cvdump/type_leaves.py:27-37](), [reccmp/cvdump/type_leaves.py:116-118]()

---

## Ghidra Integration

The reconstructed types are used by the `PdbTypeImporter` to synchronize Ghidra's `DataTypeManager` with the PDB.

### Type Mapping Logic
The `get_scalar_ghidra_type` function performs the final conversion from `CvdumpTypeKey` to Ghidra `BuiltIn` data types [reccmp/ghidra/importer/type_conversion.py:47-55]().

```mermaid
graph LR
    subgraph "reccmp Internal"
        TK["CvdumpTypeKey"]
        CI["CVInfoTypeEnum"]
    end

    subgraph "Ghidra API"
        GDT["ghidra.program.model.data.DataType"]
        GBI["BuiltIn (e.g. IntegerDataType)"]
    end

    TK --> CI
    CI -->|get_scalar_ghidra_type| GBI
    GBI --> GDT
```
Sources: [reccmp/ghidra/importer/type_conversion.py:27-44](), [reccmp/ghidra/importer/type_conversion.py:47-55]()

---

# Page: Comparison Engine

# Comparison Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/analyze.py](reccmp/compare/analyze.py)
- [reccmp/compare/core.py](reccmp/compare/core.py)
- [reccmp/compare/event.py](reccmp/compare/event.py)
- [reccmp/compare/mutate.py](reccmp/compare/mutate.py)

</details>



The Comparison Engine is the central orchestration layer of `reccmp`. It is encapsulated primarily in the `Compare` class [reccmp/compare/core.py:74-88](), which manages the lifecycle of a comparison: from ingesting debug symbols and source annotations to performing heuristic analysis and matching entities across the original and recompiled address spaces.

The engine uses a specialized `EntityDb` to store and relate `ReccmpEntity` and `ReccmpMatch` objects, providing a unified view of the two binaries.

### Comparison Pipeline Overview

The `Compare.run()` method [reccmp/compare/core.py:181-228]() executes a multi-stage pipeline. The sequence is critical because later stages (like heuristic matching) rely on the foundational data (like PDB symbols) populated in earlier stages.

#### 1. Ingestion
The engine first populates the `EntityDb` with "ground truth" data. This includes:
*   **PDB Symbols:** Loading types, symbols, and line information from the recompiled binary's PDB via `load_cvdump` [reccmp/compare/core.py:195]().
*   **Source Markers:** Parsing C++ source files for annotations to identify original addresses [reccmp/compare/core.py:200-209]().
*   **Data Sources:** Integrating external CSV or text-based symbol maps via `load_data_sources` [reccmp/compare/core.py:211]().

For details, see [Entity Database (EntityDb)](#6.1) and [Data Ingestion Pipeline](#6.2).

#### 2. Initial Matching
Once data is loaded, the engine attempts to link entities by name or line number. Functions like `match_symbols`, `match_functions`, and `match_lines` establish the primary relationship between the `ORIG` and `RECOMP` address spaces [reccmp/compare/core.py:215-217]().

#### 3. Heuristic Analysis
For entities not explicitly defined in the PDB or source code, the engine runs automated passes to discover:
*   **Floating point constants** via `create_analysis_floats` [reccmp/compare/analyze.py:96-110]().
*   **String literals** via `create_analysis_strings` [reccmp/compare/analyze.py:66-94]().
*   **Thunks and Imports** by inspecting the PE image structures [reccmp/compare/analyze.py:142-173]().
*   **MSVC-specific structures** like `vtordisp` adjusters and SEH handlers [reccmp/compare/analyze.py:112-140]().

For details, see [Static Analysis Passes](#6.3).

#### 4. Mutation and Refinement
The final stage involves resolving ambiguities and propagating names. This includes expanding array elements and naming thunks based on their targets via `name_thunks` [reccmp/compare/mutate.py:64-72]().

For details, see [Mutation and Matching](#6.4).

### System Architecture

The following diagram illustrates the flow of data from the binary/source inputs through the `Compare` class and into the `EntityDb`.

**Comparison Engine Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Compare[Compare] --> EntityDb[EntityDb]
        Compare --> LinesDb[LinesDb]
        Compare --> CvdumpAnalysis[CvdumpAnalysis]
    end

    subgraph "Input Space"
        PEImage_ORIG[PEImage_ORIG] -- "load_markers" --> Compare
        PEImage_RECOMP[PEImage_RECOMP] -- "load_cvdump" --> Compare
        SourceFiles[SourceFiles] -- "DecompParser" --> Compare
    end

    EntityDb -- "match_symbols" --> ReccmpMatch[ReccmpMatch]
    EntityDb -- "set/get" --> ReccmpEntity[ReccmpEntity]
```
Sources: [reccmp/compare/core.py:74-124](), [reccmp/compare/db.py:1-50]()

### Entity Management

The `EntityDb` acts as the "source of truth" during the comparison. It abstracts the two binaries into `ImageId.ORIG` and `ImageId.RECOMP` [reccmp/types.py:1-20]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Batch Updates** | High-performance updates using a context manager to minimize database overhead. | [reccmp/compare/db.py:1-50]() |
| **Address Lookup** | Supports exact matches or "nearest neighbor" lookups for size-based analysis. | [reccmp/compare/db.py:51-150]() |
| **Metadata** | Entities store dynamic attributes like `EntityType`, `size`, and `name`. | [reccmp/compare/db.py:1-50]() |

For details, see [Entity Database (EntityDb)](#6.1).

### Logical Pipeline Sequence

The pipeline transitions from raw data to a structured map of functional equivalents.

**Pipeline Stage Transitions**
```mermaid
stateDiagram-v2
    [*] --> Ingestion: load_cvdump_load_markers
    Ingestion --> InitialMatching: match_symbols_match_functions
    InitialMatching --> StaticAnalysis: create_analysis_floats_create_thunks
    StaticAnalysis --> Refinement: match_array_elements_name_thunks
    Refinement --> [*]: Comparison_Ready
```
Sources: [reccmp/compare/core.py:181-228]()

### Key Components

*   **`Compare`**: The coordinator. It holds references to the binary images, the PDB analysis, and the database [reccmp/compare/core.py:74-88]().
*   **`EntityDb`**: The storage layer. It handles the merging of `ORIG` and `RECOMP` entities into matches [reccmp/compare/db.py:1-50]().
*   **`FunctionComparator`**: A specialized tool used later in the process to perform the actual assembly-level diffing [reccmp/compare/core.py:130-138]().

Sources: [reccmp/compare/core.py:1-228](), [reccmp/compare/analyze.py:1-320](), [reccmp/compare/mutate.py:1-117]()

---

# Page: Entity Database (EntityDb)

# Entity Database (EntityDb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/db.py](reccmp/compare/db.py)
- [reccmp/compare/queries.py](reccmp/compare/queries.py)
- [tests/test_compare_analyze.py](tests/test_compare_analyze.py)
- [tests/test_compare_db.py](tests/test_compare_db.py)
- [tests/test_entity_obj.py](tests/test_entity_obj.py)

</details>



The **Entity Database** (`EntityDb`) serves as the central repository for all symbols, functions, and data objects discovered during the ingestion of original and recompiled binaries. It abstracts the two distinct address spaces into a unified collection of `ReccmpEntity` and `ReccmpMatch` objects, facilitating comparison, heuristic analysis, and reporting.

## Core Data Model

The database is implemented as an in-memory collection of entities, designed around relational tracking principles [reccmp/compare/db.py:1-9]().

### ReccmpEntity and ReccmpMatch
Entities represent a single logical object (like a function or a global variable) that exists in one or both binaries.

*   **`ReccmpEntity`**: The base ORM object. It stores addresses for `ImageId.ORIG` and `ImageId.RECOMP` along with a key-value store (`_kvstore`) for dynamic metadata [reccmp/compare/db.py:23-44]().
*   **`ReccmpMatch`**: A specialized subclass of `ReccmpEntity` where both the original and recompiled addresses are guaranteed to be non-null. This is used when a definitive link between the two binaries has been established [reccmp/compare/db.py:137-156]().

### Address Space Abstraction
Addresses are accessed via the `ImageId` enum to distinguish between the two binaries:
*   **`ImageId.ORIG`**: The original (baseline) binary address space.
*   **`ImageId.RECOMP`**: The recompiled (target) binary address space.

### Entity Attributes
Metadata is stored in a flexible key-value store. Common attributes include:
| Attribute | Description |
| :--- | :--- |
| `type` | The `EntityType` (e.g., FUNCTION, STRING, VTABLE, FLOAT) [reccmp/compare/db.py:63-65](). |
| `name` | The primary name, often from source annotations or PDB symbols [reccmp/compare/db.py:67-69](). |
| `computed_name` | A unique name generated to handle overloaded functions or thunks [reccmp/compare/db.py:113-120](). |
| `ref_orig` / `ref_recomp` | Pointer to another entity (e.g., a thunk pointing to its target) [reccmp/compare/db.py:185-194](). |
| `displacement` | A tuple representing offset adjustments, used in `vtordisp` thunks [reccmp/compare/queries.py:79-81](). |

Sources: [reccmp/compare/db.py:23-156]()

---

## Batch and Commit Pattern

To maintain consistency and performance, updates to the `EntityDb` are performed using a batch pattern via the `EntityBatch` class.

### Update Workflow
1.  **Open Batch**: Use `db.batch()` as a context manager.
2.  **Queue Changes**: Call `batch.set()` to update attributes or `batch.match()` to link an original address to a recompiled address [reccmp/compare/db.py:181-225]().
3.  **Commit**: Upon exiting the context manager, the batch is finalized. Duplicate recompiled addresses are ignored to prevent collisions [tests/test_compare_db.py:14-25]().

### Entity Merging Logic
When `batch.match(orig, recomp)` is called, the database attempts to combine two existing entities. If attributes conflict, the database prefers the values from the **RECOMP** entity, unless the RECOMP value is `None`, in which case it retains the **ORIG** value [tests/test_compare_db.py:199-218]().

Sources: [reccmp/compare/db.py:161-225](), [tests/test_compare_db.py:143-218]()

---

## Lookup and Search Heuristics

### Nearest-Neighbor Lookups
The `db.get(image_id, addr, exact=False)` function supports non-exact lookups. If `exact=False`, and no entity exists at the specific address, the database returns the entity at the closest preceding address [tests/test_compare_db.py:81-112](). This is critical for identifying which function or data block contains a specific internal offset.

### Size Calculation Heuristics
The `any_size()` method provides a fallback mechanism for determining entity size [reccmp/compare/db.py:79-95]():
1.  Prefer the size specific to the requested `ImageId`.
2.  If null, fallback to the size from the other `ImageId`.
3.  Default to 0.

Sources: [reccmp/compare/db.py:70-111](), [tests/test_compare_db.py:81-112]()

---

## Reference Tracking and Thunks

`EntityDb` tracks relationships between entities using references (`ref`). This is primarily used to model the relationship between a thunk and its destination function.

### Reference Structure
The `set_ref` method stores a target address and a displacement tuple [reccmp/compare/db.py:209-225]().

### Data Flow: Thunk Propagation
The following diagram illustrates how names and matches propagate through references, bridging natural language concepts to code entities.

**Diagram: Reference and Name Propagation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        FnName[""Pizza::Cook""]
        ThunkType[""Thunk of Pizza::Cook""]
    end

    subgraph "Code Entity Space"
        ParentEnt["ReccmpEntity(FUNCTION)"]
        ChildEnt["ReccmpEntity(THUNK)"]
        
        ParentEnt -->|"name: 'Pizza::Cook'"| ParentEnt
        ChildEnt -->|"ref_orig: 0x1000"| ParentEnt
        
        PropFunc["get_named_thunks()"] --> ChildEnt
        ChildEnt -->|"new name: 'Thunk of Pizza::Cook'"| ChildEnt
    end
```

Sources: [reccmp/compare/queries.py:56-136](), [reccmp/compare/db.py:209-225]()

---

## Specialized Queries

The `reccmp.compare.queries` module provides complex lookups over the database:

*   **Overloaded Functions**: Identifies functions sharing the same name and assigns an `nth` index based on address order [reccmp/compare/queries.py:15-44]().
*   **Referencing Entity Matches**: Automatically matches thunks or `vtordisps` if their parent entities are already matched and they share identical displacement values [reccmp/compare/queries.py:185-215]().
*   **Missing Data Detection**: Iterators like `get_floats_without_data` find entities created by heuristics that require a second pass to read actual values from the binary [reccmp/compare/queries.py:138-160]().

### Entity Resolution Flow
The system resolves identities by bridging mangled symbols and human-readable names.

**Diagram: Symbol to Match Resolution**
```mermaid
graph LR
    subgraph "Input Data Space"
        PDB["PDB Symbols"]
        Markers["Source Annotations"]
    end

    subgraph "Entity Database Space"
        MatchIndex["EntityIndex"]
        Batch["EntityBatch"]
    end

    PDB -->|"symbol: ??0Pizza@@..."| MatchIndex
    Markers -->|"name: Pizza::Pizza"| Batch
    
    MatchIndex -->|"match_symbols()"| FinalMatch["ReccmpMatch"]
    Batch -->|"batch.match()"| FinalMatch
```

Sources: [reccmp/compare/queries.py:15-215](), [reccmp/compare/db.py:161-225]()

---

# Page: Data Ingestion Pipeline

# Data Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/csv.md](docs/csv.md)
- [reccmp/compare/csv.py](reccmp/compare/csv.py)
- [reccmp/compare/ingest.py](reccmp/compare/ingest.py)
- [tests/test_compare_ingest_code.py](tests/test_compare_ingest_code.py)
- [tests/test_compare_ingest_csv.py](tests/test_compare_ingest_csv.py)
- [tests/test_csv.py](tests/test_csv.py)
- [tests/test_lines.py](tests/test_lines.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_sequence_match_pins.py](tests/test_sequence_match_pins.py)

</details>



The Data Ingestion Pipeline is responsible for populating the `EntityDb` and `LinesDb` with metadata from diverse sources, including PDB symbols (`load_cvdump`), source code annotations (`load_markers`), external CSV files (`load_csv`, `load_data_sources`), and lines databases (`load_cvdump_lines`). This process establishes the initial state of the comparison engine by defining what entities exist in both the original and recompiled binaries and providing a baseline for matching them.

## Overview of Ingestion Flow

The ingestion process occurs in stages, where later stages can supplement or overwrite information from earlier ones. The pipeline primarily targets the `EntityDb` class [reccmp/compare/db.py:21-21](), using the `batch()` context manager to perform atomic updates to the underlying SQLite database.

### Ingestion Sequence
1.  **PDB Ingestion**: `load_cvdump` processes symbols from the recompiled binary's PDB.
2.  **Lines Ingestion**: `load_cvdump_lines` populates the `LinesDb` mapping source lines to virtual addresses.
3.  **Marker Ingestion**: `load_markers` parses source code annotations (FUNCTION, GLOBAL, etc.) to identify entities in the original binary.
4.  **CSV Ingestion**: `load_data_sources` and `load_csv` apply external metadata, often used for library functions or manual overrides.
5.  **Static Analysis**: Pass-based discovery of strings, floats, and thunks that may not be explicitly labeled.

### Data Flow Diagram

The following diagram illustrates how natural language concepts (source code comments, CSV rows) are transformed into `EntityDb` entries and how line mappings populate `LinesDb`.

Title: Ingestion Pipeline Data Flow
```mermaid
graph TD
    subgraph "Natural Language & Source Space"
        A["// FUNCTION: ISLE 0x401000"] -- "DecompCodebase" --> B["Source Annotations"]
        C["address,name\n0x401000,MyFunc"] -- "csv_parse" --> D["CSV Data Sources"]
        E["PDB Debug Symbols"] -- "CvdumpAnalysis" --> F["CodeView Symbols"]
        E -- "CvdumpAnalysis lines" --> G["CodeView Line Numbers"]
    end

    subgraph "Code Entity Space & Lines DB"
        B --> H["load_markers()"]
        D --> I["load_data_sources()"]
        F --> J["load_cvdump()"]
        G --> K["load_cvdump_lines()"]
        
        H -- "batch.set(ImageId.ORIG, ...)" --> L[("EntityDb")]
        I -- "batch.set(ImageId.ORIG, ...)" --> L
        J -- "batch.set(ImageId.RECOMP, ...)" --> L
        K -- "add_lines() / mark_function_starts()" --> M[("LinesDb")]
    end

    subgraph "Analysis Passes"
        L --> N["create_analysis_strings()"]
        L --> O["create_analysis_floats()"]
        N -- "batch.set(...)" --> L
        O -- "batch.set(...)" --> L
    end
```
Sources: [reccmp/compare/ingest.py:38-171](), [reccmp/compare/lines.py:28-44](), [reccmp/compare/db.py:21-21]()

## PDB Ingestion (`load_cvdump`)

The `load_cvdump` function [reccmp/compare/ingest.py:38-124]() populates the recompiled side of the database (`ImageId.RECOMP`). It processes `CvdumpAnalysis` nodes, which represent symbols extracted from the PDB.

### Size Estimation Fallbacks
PDB symbols often lack explicit sizes. `reccmp` employs a robust fallback strategy to estimate entity sizes:
1.  **Section Contributions**: If `cvdump` provides a size in the section contributions block, this is preferred [reccmp/compare/ingest.py:90-96]().
2.  **Nearest Neighbor / Extent Fallback**: If a symbol's `estimated_size` is missing, the pipeline computes it based on the section extent or distance to the next symbol [reccmp/compare/ingest.py:69-72]().
3.  **String Specifics**: For `EntityType.STRING` and `EntityType.WIDECHAR`, the section contribution size is prioritized over embedded string length metrics to ensure null-containing sequences are parsed accurately [reccmp/compare/ingest.py:74-96]().

### Symbol Overwriting
In cases where multiple symbols point to the same address, `seen_addrs` deduplicates entries, ensuring the first-seen valid address mapping is committed via the database batch context [reccmp/compare/ingest.py:40-63]().

Sources: [reccmp/compare/ingest.py:38-124](), [tests/test_compare_ingest_cvdump.py:1-55]()

## Source Marker Ingestion (`load_markers`)

Markers are extracted from C++ source files using `DecompCodebase` within `load_markers` [reccmp/compare/ingest.py:148-159](). This populates the original side of the database (`ImageId.ORIG`).

### Marker Matching Logic
*   **Linerefs and Codebase**: `load_markers` registers local file paths into the `LinesDb` and initializes `DecompCodebase` with project aliases [reccmp/compare/ingest.py:158-159]().
*   **Pruning**: Invalid virtual addresses (outside the binary's valid address ranges) are pruned via `codebase.prune_invalid_addrs` and reported as `ReccmpEvent.INVALID_USER_DATA` [reccmp/compare/ingest.py:163-170]().
*   **Namerefs**: Functions are matched by name if unique. Symbols beginning with `?` are treated as mangled C++ symbols [tests/test_compare_ingest_code.py:69-87]().

Sources: [reccmp/compare/ingest.py:148-171](), [tests/test_compare_ingest_code.py:24-67]()

## CSV Ingestion (`load_csv`, `load_data_sources`)

External CSV files provide a mechanism to supplement or override metadata via `load_data_sources` and `load_csv` [reccmp/compare/ingest.py]() and `reccmp/compare/csv.py` [reccmp/compare/csv.py:1-205]().

### CSV Parser Characteristics
The `csv_parse` generator handles pre-processing, flexible dialect sniffing, and attribute mapping:
*   **Flexible Delimiters**: Supports comma, pipe (`|`), or tab via `csv.Sniffer` [reccmp/compare/csv.py:197-197]().
*   **Comments and Blank Lines**: Lines starting with `#` or `//`, as well as empty lines, are filtered out in `_csv_preprocess` [reccmp/compare/csv.py:99-113]().
*   **Column Mapping**: Extracts `address`, `name`, `symbol`, `type`, and `size` fields [reccmp/compare/csv.py:125-162]().
*   **Address Format**: Addresses are parsed as hexadecimal strings [reccmp/compare/csv.py:165-174]().

Title: CSV Ingestion Logic
```mermaid
graph LR
    subgraph "Input CSV"
        Row["0x1000|MyFunc|function|128"]
    end

    subgraph "Parser (csv_parse)"
        P1["_csv_preprocess()"]
        P2["ReccmpCsvReader / Sniffer"]
        P3["_convert_attrs()"]
    end

    subgraph "EntityDb Entry"
        E["addr: 0x1000\nname: MyFunc\ntype: FUNCTION\nsize: 128"]
    end

    Row --> P1 --> P2 --> P3 --> E
```
Sources: [reccmp/compare/csv.py:1-205](), [tests/test_compare_ingest_csv.py:15-115]()

## Lines Database (`LinesDb`)

The `LinesDb` class manages the mapping between source file lines and virtual addresses, working in tandem with `load_cvdump_lines` [reccmp/compare/lines.py]().

### Key Methods and Logic
*   `add_local_paths()`: Registers candidate source file paths (`PurePath`) for mapping [tests/test_lines.py:28-29]().
*   `add_line()`: Binds PDB line records to absolute virtual addresses [tests/test_lines.py:37-37]().
*   `mark_function_starts()`: Flags specific addresses as valid function entry points, enabling range queries via `find_function()` [tests/test_lines.py:43-44]().
*   `find_line_of_recomp_address()`: Performs reverse lookups from a recompiled address back to a source file path and line number [tests/test_lines.py:54-55]().

Sources: [reccmp/compare/lines.py:1-146](), [tests/test_lines.py:24-57]()

---

# Page: Static Analysis Passes

# Static Analysis Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/analysis/crt_startup.py](reccmp/analysis/crt_startup.py)
- [reccmp/analysis/xref.py](reccmp/analysis/xref.py)
- [reccmp/compare/db.py](reccmp/compare/db.py)
- [tests/test_analysis_crt_startup.py](tests/test_analysis_crt_startup.py)
- [tests/test_analysis_vtordisp.py](tests/test_analysis_vtordisp.py)
- [tests/test_analysis_xref.py](tests/test_analysis_xref.py)
- [tests/test_compare_analyze.py](tests/test_compare_analyze.py)
- [tests/test_compare_db.py](tests/test_compare_db.py)

</details>



The Static Analysis Passes in `reccmp` are a collection of automated heuristic functions designed to enrich the `EntityDb` after the initial ingestion of PDB symbols and source annotations. These passes scan binary images to identify entities that are often missing from debug information or are not explicitly annotated, such as floating-point constants, string literals, thunks, imports, CRT startup arrays, Structured Exception Handling (SEH) structures, and virtual dispatch displacements (`vtordisp`).

By identifying these entities, the comparison engine can provide a more granular diff and improve matching accuracy between the original and recompiled binaries.

### Analysis Pipeline Overview

The analysis passes are typically invoked during the comparison setup. They interact with the `EntityDb` using the batch API to ensure atomicity and performance.

| Pass Function | Target Entity Type | Detection Heuristic |
| :--- | :--- | :--- |
| `create_analysis_strings` | `EntityType.STRING` | Scans for null-terminated sequences in data sections. |
| `create_analysis_floats` | `EntityType.FLOAT` | Identifies memory operands in floating-point instructions. |
| `create_thunks` | `EntityType.THUNK` | Uses image-specific metadata (e.g., PE thunk table). |
| `create_imports` | `EntityType.IMPORT` | Parses the Import Address Table (IAT). |
| `create_import_thunks` | `EntityType.THUNK` | Scans for `JMP [IAT_ENTRY]` instruction patterns. |
| `create_seh_entities` | `EntityType.FUNCTION` | Identifies SEH handlers and unwind metadata. |
| `create_analysis_vtordisps` | `EntityType.VTORDISP` | Scans for MSVC-specific virtual displacement thunks. |

Sources: [reccmp/compare/analyze.py:12-21]()

---

### String and Float Discovery

These passes identify constants embedded in the binary that are frequently used but not always named in symbols.

#### create_analysis_strings
This pass iterates through the binary using `binfile.iter_string` to find sequences of characters. To minimize false positives, it applies several filters:
1. **Relocation Check**: If an address is the site of a relocation, it is skipped because it is likely a pointer, not the start of a string [tests/test_compare_analyze.py:143-153]().
2. **Encoding Heuristic**: It validates that the string conforms to Latin1 (ANSI) expectations; non-printable or control characters cause the string to be rejected [tests/test_compare_analyze.py:155-165]().
3. **No Overwrite**: It will not replace an existing entity (e.g., a `FLOAT` already at that address) [tests/test_compare_analyze.py:69-83]().

#### create_analysis_floats
This pass uses `find_float_consts` to locate floating-point values. It works by scanning the code sections for instructions that reference memory (e.g., `fld`, `fadd`).
* It distinguishes between single-precision (4 bytes) and double-precision (8 bytes).
* Multiple instructions pointing to the same address result in a single `EntityDb` entry.

Sources: [reccmp/compare/analyze.py:55-68](), [tests/test_compare_analyze.py:55-165]()

---

### Thunk, Import, and CRT Startup Analysis

Thunks are small snippets of code that redirect execution. `reccmp` categorizes them to prevent them from being treated as standard functions during comparison.

#### create_import_thunks
This pass specifically looks for "Import Thunks"—simple `JMP` instructions that point into the Import Address Table (IAT).
* **Implementation**: It scans for absolute jump patterns pointing to imported functions.
* **Logic**: It correlates the jump target with known IAT entries found via `create_imports`.

#### create_analysis_vtordisps
MSVC uses `vtordisp` thunks to handle virtual base class adjustments.
* **Detection**: Scans for specific instruction patterns that adjust the `this` pointer by a displacement before jumping to the actual function [tests/test_analysis_vtordisp.py:7-14]().
* **Entity Creation**: It creates a `VTORDISP` entity and ensures the target function also exists in the database as a `FUNCTION` [tests/test_analysis_vtordisp.py:16-27]().

#### CRT Startup Analysis
The C Runtime (CRT) startup analysis (`reccmp/analysis/crt_startup.py`) parses initializers and terminators located between boundary labels such as `___xi_a`/`___xi_z` (C initializers) and `___xc_a`/`___xc_z` (C++ initializers) [reccmp/analysis/crt_startup.py:18-27]().
* **Array Reading**: `read_crt_array` unpacks dword function pointers from the image segment [reccmp/analysis/crt_startup.py:59-69]().
* **Thunk Pattern Recognition**: `read_function_set` matches known JMP or CALL+JMP thunk sequences inside CRT arrays, unwrapping indirect targets and atexit destructors [reccmp/analysis/crt_startup.py:97-117]().
* **Xref Collection**: `collect_crt_xrefs` gathers cross-references for these initializers to assist in matching code blocks between binaries [reccmp/analysis/crt_startup.py:134-154]().

**Data Flow: From Binary Patterns to EntityDb**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""A jump to a DLL function""]
        B[""A decimal number in code""]
        C[""A text message""]
    end

    subgraph "Code Entity Space"
        direction LR
        subgraph "reccmp.analysis"
            A1["find_import_thunks()"]
            B1["find_float_consts()"]
            C1["binfile.iter_string()"]
        end

        subgraph "reccmp.compare.analyze"
            A2["create_import_thunks()"]
            B2["create_analysis_floats()"]
            C2["create_analysis_strings()"]
        end

        subgraph "reccmp.compare.db"
            DB[("EntityDb")]
        end
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 --> A2
    B1 --> B2
    C1 --> C2
    
    A2 -- "batch.set(type=THUNK)" --> DB
    B2 -- "batch.set(type=FLOAT)" --> DB
    C2 -- "batch.set(type=STRING)" --> DB
```

Sources: [reccmp/compare/analyze.py:109-121](), [reccmp/analysis/crt_startup.py:1-176](), [tests/test_analysis_vtordisp.py:1-27]()

---

### Cross-Reference (Xref) Analysis

The xref collection subsystem (`reccmp/analysis/xref.py`) scans function bodies to map interactions between functions and data entities.

* **RefType Classification**: References are categorized into `RefType.READ`, `RefType.WRITE`, and `RefType.CALL` [reccmp/analysis/xref.py:17-21]().
* **XrefCollector**: Uses `InstructGen` to parse instructions, extracting memory addresses and matching them against known entities in the `EntityDb` [reccmp/analysis/xref.py:32-71]().
* **Xref Matching**: `create_xref_matches` builds inverted indices of function xrefs to uniquely pair functions across binaries even when symbols are missing [reccmp/analysis/xref.py:125-166]().

Sources: [reccmp/analysis/xref.py:1-186](), [tests/test_analysis_xref.py:1-184]()

---

### Structured Exception Handling (SEH)

The `create_seh_entities` pass identifies metadata used by the MSVC compiler for exception handling.

1. **Handler Discovery**: It searches for patterns which denote SEH scope handlers.
2. **Unwind Maps**: It parses `UnwindMapEntry` structures which contain the previous state index and the address of the cleanup function (destructor) [reccmp/analysis/funcinfo.py:22]().
3. **Function Correlation**: It maps these handlers back to their parent functions to provide context during assembly diffing.

Sources: [reccmp/analysis/funcinfo.py:1-23]()

---

### Database Integration and Conflict Resolution

Because these passes are heuristic-based, they must not corrupt data provided by more reliable sources (like PDBs or manual annotations).

**The "Do Not Replace" Rule**
Most analysis functions check if an entity already exists at a target address before inserting. If an entity exists, the heuristic result is discarded to favor "ground truth" data [tests/test_compare_analyze.py:69-83]().

```mermaid
sequenceDiagram
    participant P as Analysis Pass
    participant B as EntityDb.batch()
    participant D as EntityDb (SQLite)

    P->>B: set(addr, type=STRING, size=10)
    B->>D: SELECT * FROM entities WHERE addr=?
    alt Entity Exists
        D-->>B: Existing Entity (type=FUNCTION)
        B->>B: Discard STRING (Prefer existing)
    else Entity Missing
        D-->>B: NULL
        B->>D: INSERT INTO entities (...)
    end
```

**Partial Data Completion**
Functions handle entities that were created (perhaps by a PDB symbol) but lack actual byte data or size. They read the binary at the known address to fill in the `ReccmpEntity` attributes [tests/test_compare_analyze.py:207-216]().

Sources: [tests/test_compare_db.py:153-165](), [tests/test_compare_analyze.py:69-83]()

---

# Page: Mutation and Matching

# Mutation and Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/verify.py](reccmp/compare/verify.py)
- [reccmp/types.py](reccmp/types.py)
- [tests/test_compare_analyze_partial_floats.py](tests/test_compare_analyze_partial_floats.py)
- [tests/test_compare_db_queries.py](tests/test_compare_db_queries.py)
- [tests/test_compare_mutate.py](tests/test_compare_mutate.py)
- [tests/test_compare_verify.py](tests/test_compare_verify.py)
- [tests/test_match_msvc.py](tests/test_match_msvc.py)

</details>



Post-ingestion refinement is a critical stage in the `reccmp` comparison pipeline where the `EntityDb` is mutated to improve match coverage, resolve name ambiguities, and verify structural integrity. This stage resolves complexities such as C++ function overloading, array expansion, thunk identification, MSVC-specific symbol matching, and structural validation that raw PDB ingestion cannot fully address.

## Overview of Post-Ingestion Refinement

The mutation process occurs after the initial data sources (PDB, markers, CSV) have been loaded into the `EntityDb`. It involves a series of passes that propagate metadata across related entities, apply MSVC-specific matching heuristics, and verify database constraints.

### Key Mutation Functions

| Function | Purpose | Implementation |
| :--- | :--- | :--- |
| `match_array_elements` | Expands `LF_ARRAY` entities into individual element matches. | [reccmp/compare/mutate.py:19-117]() |
| `name_thunks` | Propagates names from functions to their referencing thunks. | [reccmp/compare/mutate.py:117]() |
| `unique_names_for_overloaded_functions` | Disambiguates overloaded functions using demangled arguments. | [reccmp/compare/mutate.py:117]() |
| `match_symbols` | Matches entities between `ORIG` and `RECOMP` by symbol name. | [reccmp/compare/match_msvc.py:33-128]() |
| `check_vtables` | Verifies that vtable known sizes do not overrun subsequent entities. | [reccmp/compare/verify.py:12-27]() |

Sources: [reccmp/compare/mutate.py:1-117](), [reccmp/compare/match_msvc.py:33-128](), [reccmp/compare/verify.py:12-27]()

---

## Data Mutation Flow

The following diagram illustrates how the `EntityDb` (Code Entity Space) is refined by the mutation subsystem (Natural Language/Logic Space).

### Mutation Pipeline Diagram
"Mutation Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_and_Logic_Space"
        A["ArrayExpansionLogic"]
        B["ThunkNamingHeuristics"]
        C["OverloadDisambiguation"]
        D["VtableVerificationPass"]
    end

    subgraph "Code_Entity_Space_EntityDb"
        DB_RAW[("RawEntityDb")]
        E_ARRAY["LF_ARRAY Entity"]
        E_THUNK["THUNK Entity"]
        E_FUNC["FUNCTION Entity"]
        E_VTABLE["VTABLE Entity"]
    end

    DB_RAW --> E_ARRAY
    DB_RAW --> E_THUNK
    DB_RAW --> E_FUNC
    DB_RAW --> E_VTABLE

    A -- "match_array_elements" --> E_ARRAY
    B -- "name_thunks" --> E_THUNK
    C -- "unique_names_for_overloaded_functions" --> E_FUNC
    D -- "check_vtables" --> E_VTABLE

    E_ARRAY -- "Create element matches" --> DB_FINAL[("RefinedEntityDb")]
    E_THUNK -- "Propagate name" --> DB_FINAL
    E_FUNC -- "Apply computed_name" --> DB_FINAL
    E_VTABLE -- "Warn on overruns" --> DB_FINAL
```
Sources: [reccmp/compare/mutate.py:1-117](), [reccmp/compare/verify.py:12-27](), [reccmp/compare/db.py:14-110]()

---

## Specific Refinement Strategies

### Array Element Matching
The `match_array_elements` function inspects variables matched as `EntityType.DATA`. If the CodeView type is `LF_ARRAY`, it calculates the offsets for all elements [reccmp/compare/mutate.py:19-25](). If the array contains structs, it recursively identifies member offsets. This ensures that references to specific array indices in the assembly can be resolved to meaningful names.

### Thunk and Vtordisp Naming
Thunks often lack descriptive names in PDB symbols. The `name_thunks` pass uses helper logic to find entities of type `THUNK`, `VTORDISP`, or `IMPORT_THUNK` and propagates the name of the referenced function [reccmp/compare/mutate.py:117]().
- **Thunks:** Prefixed with "Thunk of" or using the parent's `computed_name` [tests/test_compare_mutate.py:20-33]().
- **Vtordisps:** Suffixed with displacement values (e.g., `vtordisp{x,y}`) [tests/test_compare_mutate.py:36-52]().
- **Import Thunks:** Inherit the name of the import descriptor directly [tests/test_compare_mutate.py:56-68]().

### Overloaded Function Disambiguation
Since the assembly sanitizer uses friendly names for replacements, overloaded functions (which share the same name) would create ambiguous lookups. `unique_names_for_overloaded_functions` solves this by:
1. Identifying functions with duplicate names via `get_overloaded_functions` [tests/test_compare_db_queries.py:55-68]().
2. Demangling the symbol to extract argument strings.
3. Assigning a `computed_name` to the entity (e.g., `MyFunc(int, float)`).

Sources: [reccmp/compare/mutate.py:19-117](), [tests/test_compare_mutate.py:18-203](), [tests/test_compare_db_queries.py:55-68]()

---

## MSVC Symbol Matching

The `match_msvc` module provides strategies for correlating entities across the `ORIG` and `RECOMP` images.

### Symbol-Based Matching
`match_symbols` performs a 1-to-1 match for entities sharing the same mangled symbol name [tests/test_match_msvc.py:33-46](). 
- **Stability:** If multiple entities share a symbol, they are matched in ascending address order to ensure deterministic results [tests/test_match_msvc.py:71-84]().
- **MSVC 4.2 Compatibility:** Supports a `truncate` option to handle cases where MSVC 4.2 truncated PDB symbols to 255 characters [tests/test_match_msvc.py:102-114]().

### Referencing Entity Matches
The query `get_referencing_entity_matches` is used to match chains of child entities (such as thunks or data references). If a referencing entity in `ORIG` and one in `RECOMP` both reference the same already-matched parent entity, they are considered a match [tests/test_compare_db_queries.py:93-115]().

### Symbol Matching Logic
"Symbol Matching Logic"
```mermaid
graph LR
    subgraph "ImageId_ORIG"
        S1["Symbol: ?func@@YAXH@Z"]
        A1["Addr: 0x100"]
    end

    subgraph "ImageId_RECOMP"
        S2["Symbol: ?func@@YAXH@Z"]
        A2["Addr: 0x400"]
    end

    subgraph "Match_Logic_match_symbols"
        M["CompareMangledNames"]
    end

    S1 --> M
    S2 --> M
    M -- "MatchFound" --> DB[("EntityDb.match_0x100_0x400")]
```
Sources: [tests/test_match_msvc.py:33-114](), [tests/test_compare_db_queries.py:93-122]()

---

## Verification Passes

The `reccmp.compare.verify` module contains checks that run over the populated `EntityDb` to report configuration problems or structural contradictions that could limit or block further analysis [reccmp/compare/verify.py:1-4]().

### Vtable Size Validation
`check_vtables` iterates over all matched vtable entities (`EntityType.VTABLE`) [reccmp/compare/verify.py:12-16](). It compares the known entity size (`match.size(ImageId.ORIG)`) against the calculated maximum allowable size (`match.max_size(ImageId.ORIG)`), which is bounded by the address of the subsequent entity in the binary [reccmp/compare/verify.py:17-23](). If the known size exceeds this maximum bound, a warning is logged indicating that the vtable data overruns the next entity [reccmp/compare/verify.py:24-27]().

Sources: [reccmp/compare/verify.py:1-27](), [tests/test_compare_verify.py:1-67]()

---

## Implementation Details

### Address Lookup and Validation
During matching and assembly comparison, the system verifies if an address is valid by checking whether it points to a known entity or relocation. This is handled by helper lookups that inspect:
1. The binary's relocation table via binary image methods.
2. The `EntityDb` for any entity containing that address.

Sources: [reccmp/compare/verify.py:1-27](), [tests/test_match_msvc.py:1-128](), [reccmp/compare/mutate.py:1-117]()

---

# Page: Assembly Comparison

# Assembly Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/asm/const.py](reccmp/compare/asm/const.py)
- [reccmp/compare/asm/replacement.py](reccmp/compare/asm/replacement.py)
- [reccmp/compare/functions.py](reccmp/compare/functions.py)
- [reccmp/compare/variables.py](reccmp/compare/variables.py)
- [tests/test_function_comparator.py](tests/test_function_comparator.py)
- [tests/test_name_replacement.py](tests/test_name_replacement.py)
- [tests/test_variable_comparator.py](tests/test_variable_comparator.py)

</details>



The assembly comparison system is the core of `reccmp`. It evaluates the functional equivalence of recompiled functions against their original counterparts by analyzing machine code, normalizing volatile data, and applying heuristic matching rules to account for compiler-induced variations.

The comparison logic is encapsulated in the `FunctionComparator` class [reccmp/compare/functions.py:68](), which coordinates ingestion, instruction parsing, sanitization, and matching.

### Comparison Pipeline

The process follows a linear pipeline to transform raw binary bytes into a structured diff report:

1.  **Ingestion**: Function code is read from the `Image` abstractions for both original and recompiled binaries [reccmp/compare/functions.py:135-136]().
2.  **Instruction Generation**: Raw opcodes are disassembled into human-readable instructions.
3.  **Sanitization**: Volatile elements (like absolute memory addresses or jump targets) are replaced with stable placeholders or symbolic names to prevent false mismatches caused by different memory layouts [reccmp/compare/functions.py:153-154]().
4.  **Effective Match Detection**: The engine applies rules to determine if differences are functional or merely aesthetic.
5.  **Diff Generation**: Sequence alignment produces the final mapping between the two instruction sets.

### System Architecture

The following diagram illustrates how the comparison components interact with the binary images and the central `EntityDb`.

**Assembly Comparison Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "OriginalBinary"
        "RecompiledBinary"
        "DiffReport"
    end

    subgraph "Code Entity Space"
        PE["PEImage"]
        FC["FunctionComparator"]
        EDB["EntityDb"]
        PA["ParseAsm"]
        EMD["find_effective_match"]
    end

    "OriginalBinary" --> PE
    "RecompiledBinary" --> PE
    PE -- "read()" --> FC
    EDB -- "queries" --> FC
    FC -- "sanitize()" --> PA
    PA -- "instructions" --> EMD
    EMD -- "match_ratio" --> "DiffReport"
    FC -- "batch()" --> EDB
```
Sources: [reccmp/compare/functions.py:68-100](), [reccmp/compare/functions.py:135-154](), [reccmp/compare/db.py:1-1]()

### Instruction Generation and Sanitization
To compare functions across different builds, `reccmp` must ignore differences that do not affect logic. The `ParseAsm.sanitize` method normalizes instructions by replacing volatile addresses with symbolic names found in the `EntityDb`. This ensures that a `CALL` to a function at one address matches a `CALL` to the same function at another address.

For details, see [Instruction Generation and Sanitization](#7.1).

### Effective Match Detection
Compiler optimizations often result in assembly that is logically identical but textually different. The `find_effective_match` logic handles these cases by identifying structural patterns such as operand swaps, register renaming, relocations, assert fixups, and jump swaps.

For details, see [Effective Match Detection](#7.2).

### Diff Output and Reporting
Once the comparison is complete, the results are stored in an `EntityCompareResult` [reccmp/compare/functions.py:10](). This data is used to generate the colorized terminal output and the JSON data required for the Web UI.

For details, see [Diff Output and Reporting](#7.3).

### Component Interaction Map
This diagram maps the technical classes to their roles in the comparison lifecycle.

**Class Responsibility Mapping**
```mermaid
classDiagram
    class FunctionComparator {
        +compare_function(match: ReccmpMatch)
        -orig_bin: Image
        -recomp_bin: Image
        -orig_sanitize: ParseAsm
        -recomp_sanitize: ParseAsm
    }
    class EntityDb {
        +get()
        +batch()
        +intersects()
    }
    class ReccmpMatch {
        +orig_addr: int
        +recomp_addr: int
        +size()
    }
    class ParseAsm {
        +parse_asm(data: bytes, addr: int)
    }

    FunctionComparator --> EntityDb : queries symbols
    FunctionComparator --> ReccmpMatch : processes
    FunctionComparator --> ParseAsm : uses
    EntityDb --> ReccmpMatch : contains
```
Sources: [reccmp/compare/functions.py:68-100](), [reccmp/compare/functions.py:110-172]()

### Summary of Comparison Metrics
The comparison results in several key metrics used for reporting:
| Metric | Description | Code Reference |
| :--- | :--- | :--- |
| **Match Ratio** | A float from 0.0 to 1.0 indicating similarity. | `diffreport.match_ratio` [tests/test_function_comparator.py:113]() |
| **Instruction Diff** | List of code block operations (`equal`, `replace`, etc.). | `diffreport.diff.codes` [tests/test_function_comparator.py:116]() |
| **Instruction Lists** | Parsed original and recompiled instructions with addresses. | `diffreport.diff.orig_inst` [tests/test_function_comparator.py:118]() |

Sources: [tests/test_function_comparator.py:113-140]()

---

# Page: Instruction Generation and Sanitization

# Instruction Generation and Sanitization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/asm/instgen.py](reccmp/compare/asm/instgen.py)
- [reccmp/compare/asm/parse.py](reccmp/compare/asm/parse.py)
- [reccmp/compare/asm/replacement.py](reccmp/compare/asm/replacement.py)
- [reccmp/compare/functions.py](reccmp/compare/functions.py)
- [reccmp/compare/variables.py](reccmp/compare/variables.py)
- [reccmp/formats/image.py](reccmp/formats/image.py)
- [reccmp/formats/ne.py](reccmp/formats/ne.py)
- [tests/test_demangler.py](tests/test_demangler.py)
- [tests/test_function_comparator.py](tests/test_function_comparator.py)
- [tests/test_instgen.py](tests/test_instgen.py)
- [tests/test_name_replacement.py](tests/test_name_replacement.py)
- [tests/test_sanitize32.py](tests/test_sanitize32.py)
- [tests/test_variable_comparator.py](tests/test_variable_comparator.py)

</details>



Instruction generation and sanitization is the process by which `reccmp` transforms raw binary opcodes into a normalized assembly representation. This subsystem is responsible for disassembling function bytes, identifying embedded data (such as jump tables), and "sanitizing" instructions to remove volatile memory addresses that would otherwise cause false negatives during comparison.

## Instruction Generation (`InstructGen`)

The `InstructGen` class performs a pre-parsing pass on x86 instructions. Unlike a linear disassembler, it identifies non-code sections within a function's body, such as address tables (jump tables) and data tables used by switch statements [reccmp/compare/asm/instgen.py:1-3]().

### Section Identification
`InstructGen` partitions a function into `FuncSection` objects, which can be of three types: `CODE`, `ADDR_TAB`, or `DATA_TAB` [reccmp/compare/asm/instgen.py:33-52](). It uses an iterative analysis to find branch destinations:
1.  **Code Discovery**: It starts disassembling at the function entry point [reccmp/compare/asm/instgen.py:115-118]().
2.  **Branch Analysis**: When it encounters a jump instruction (`JMP`, `JE`, etc.), it calculates the destination. If the destination is within the function bounds, it is marked as a confirmed `CODE` address [reccmp/compare/asm/instgen.py:175-182]().
3.  **Table Detection**: If a jump uses a displacement (e.g., `jmp dword ptr [eax*4 + 0x1234]`), the displacement is marked as the start of an address table [reccmp/compare/asm/instgen.py:28-30]() [reccmp/compare/asm/instgen.py:94-99]().
4.  **Padding**: The disassembler stops reading instructions if it encounters an `int3` (0xCC) instruction, which typically signifies the end of a function or alignment padding [reccmp/compare/asm/instgen.py:55-65]().

### Data Flow: Binary to Structured Sections

The following diagram illustrates how `InstructGen` processes a raw byte stream into structured sections, bridging natural language concepts with underlying code entities.

**Figure 1: InstructGen Section Partitioning**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Function Byte Stream"]
        B["Assembly Instructions"]
        C["Switch Jump Tables"]
    end

    subgraph "Code Entity Space"
        direction TB
        Input["blob: bytes"] --> IG["InstructGen(reccmp/compare/asm/instgen.py)"]
        IG --> Analysis["analysis() method"]
        Analysis --> DL["get_disassembler() (Capstone)"]
        DL --> Branch["_handle_jump()"]
        Branch --> Confirmed["confirmed_addrs: dict"]
        Confirmed --> Sections["sections: list[FuncSection]"]
        
        Sections --> S1["CodeSection(SectionType.CODE)"]
        Sections --> S2["TabSection(SectionType.ADDR_TAB)"]
        Sections --> S3["TabSection(SectionType.DATA_TAB)"]
    end
```
Sources: [reccmp/compare/asm/instgen.py:68-87](), [reccmp/compare/asm/instgen.py:111-150](), [reccmp/compare/asm/instgen.py:175-182]()

---

## Sanitization and Normalization

The `ParseAsm.sanitize` method is the core logic for normalizing instructions for comparison. It replaces absolute memory addresses and offsets with symbolic names or generic placeholders [reccmp/compare/asm/parse.py:5-7]() [reccmp/compare/asm/parse.py:144-145]().

### Sanitization Rules
| Instruction Type | Sanitization Logic |
| :--- | :--- |
| **Jumps/Calls** | Relative offsets are converted to absolute addresses, then looked up in the `EntityDb`. If found, the name is used; otherwise, a displacement relative to the instruction is shown [tests/test_sanitize32.py:174-188](). |
| **Pointers** | Absolute addresses in brackets (e.g., `[0x1234]`) are always replaced. If a name exists in the database, it becomes `[Name]`; otherwise, it becomes `[<OFFSET1>]` [tests/test_sanitize32.py:46-57](). |
| **Immediates** | Values like `push 0x1234` are only replaced if the value passes the `AddrTestProtocol` (confirming it is a valid address in the binary) [tests/test_sanitize32.py:136-145](). |
| **Displacements** | Registers with offsets (e.g., `[eax + 0x1234]`) are replaced only if the offset is verified as a valid address [tests/test_sanitize32.py:106-115](). |

Sources: [tests/test_sanitize32.py:24-188](), [reccmp/compare/asm/parse.py:144-175]()

---

## Protocols for Replacement and Name Lookups

The sanitization process relies on two key interfaces defined in `reccmp.compare.asm.replacement`:

1.  **`AddrTestProtocol`**: A callable that takes an integer address and returns `True` if it is a valid address within the binary image [reccmp/compare/asm/replacement.py:8-10]().
2.  **`NameReplacementProtocol`**: A callable that attempts to find a symbolic name for a given address [reccmp/compare/asm/replacement.py:12-16]().

### Name Lookup Hierarchy
When `create_name_lookup` is used to generate a `NameReplacementProtocol`, it follows a specific hierarchy to find the optimal name for an address [reccmp/compare/asm/replacement.py:18-24]():
*   **`computed_name`**: Preferred over the standard name (often used for demangled names or synthetic labels) [tests/test_name_replacement.py:60-74]().
*   **`name`**: The standard symbol name from the PDB or markers.
*   **Offset Names**: For `DATA` or `OFFSET` entities, if the address falls within the entity's size, it returns `Name+Offset` [reccmp/compare/asm/replacement.py:43-57]().
*   **Indirect Lookups**: For `call dword ptr [0x1234]`, the system can read the pointer at `0x1234` from the binary and return the name of the function it points to, prefixed with `->` [reccmp/compare/asm/replacement.py:58-91]().

**Figure 2: Sanitization Logic Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Raw["Raw Instruction: mov eax, [0x401000]"]
        Lookup["Lookup 0x401000 in DB"]
        Result["Sanitized: mov eax, [g_myVar]"]
    end

    subgraph "Code Entity Space"
        Inst["DisasmLiteTuple"] --> Parse["ParseAsm.sanitize()"]
        Parse --> Proto["NameReplacementProtocol"]
        Proto --> EDB["EntityDb.get()"]
        EDB --> Entity["ReccmpEntity"]
        Entity --> MatchName["entity.match_name()"]
        MatchName --> Final["Normalized String"]
    end
```
Sources: [reccmp/compare/asm/replacement.py:18-114](), [tests/test_name_replacement.py:37-74](), [tests/test_sanitize32.py:70-81]()

---

## Multi-Architecture Support

While primarily focused on x86, the system supports both 16-bit and 32-bit modes via Capstone [reccmp/compare/asm/instgen.py:10-12](). The `get_disassembler` function caches Capstone instances for `CS_MODE_16` or `CS_MODE_32` based on the binary's architecture flag (`is_32`) [reccmp/compare/asm/instgen.py:14-17](). This ensures that instructions like `ret` or `push` are parsed correctly according to the segment size and addressing mode of the target executable.

Sources: [reccmp/compare/asm/instgen.py:10-17]()

---

# Page: Effective Match Detection

# Effective Match Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [reccmp/compare/asm/fixes.py](reccmp/compare/asm/fixes.py)
- [reccmp/compare/asm/swap.py](reccmp/compare/asm/swap.py)
- [reccmp/compare/pinned_sequences.py](reccmp/compare/pinned_sequences.py)
- [reccmp/difflib.py](reccmp/difflib.py)
- [requirements.txt](requirements.txt)
- [tests/test_fixes.py](tests/test_fixes.py)
- [tests/test_parser_line_number.py](tests/test_parser_line_number.py)

</details>



The **Effective Match Detection** subsystem evaluates whether two sequences of assembly instructions are functionally equivalent despite not being byte-for-byte identical. This mechanism enables the comparison engine to assign a 100% match ratio to functions impacted by compiler jitter, register allocation differences, instruction reordering, or minor stylistic shifts introduced by legacy Microsoft Visual C++ compilers.

The primary entry point for this heuristic evaluation is `find_effective_match` located in `reccmp/compare/asm/fixes.py`.

## Purpose and Scope

When the comparison pipeline detects discrepancies between the original binary's assembly and the recompiled binary's assembly, treating them as outright failures reduces accuracy metrics for valid recompilations. The effective match detector applies a suite of specialized rules—such as register renaming, commutative operand swaps, instruction relocation checking, and conditional jump adjustments—to verify semantic equivalence.

Sources: `reccmp/compare/asm/fixes.py` [1-551](), `tests/test_fixes.py` [1-236]()

## High-Level Pipeline and Entry Point

The comparison engine invokes `find_effective_match` when standard sequence matching fails to yield a clean alignment. The function inspects `difflib` opcodes (`DiffOpcode`) and routes differing instruction blocks through various patch analyzers (`patch_mov_commutative`, `patch_compare_jmp`, `can_resolve_register_differences`).

**Figure 1: Effective Match Execution Flow**
```mermaid
graph TD
    subgraph "reccmp.compare.asm.fixes"
        A["find_effective_match"] --> B["patch_mov_commutative"]
        A --> C["patch_compare_jmp"]
        A --> D["patch_mov_compare_jmp"]
        A --> E["patch_mov_test_jmp"]
    end
    subgraph "reccmp.compare.asm.swap"
        F["can_resolve_register_differences"] --> G["get_registers"]
        F --> H["replace_register"]
    end
    A --> F
```
Sources: `reccmp/compare/asm/fixes.py` [1-197](), `reccmp/compare/asm/swap.py` [46-81]()

## Register Renaming and Naive Swaps

Legacy MSVC compiler versions frequently choose different general-purpose registers across compilation units or translation paths for identical variable references. `reccmp` addresses register allocation shifts via `can_resolve_register_differences` in `reccmp/compare/asm/swap.py`.

### Implementation Details
The register resolution process operates as follows:
1. Both `original_asm` and `new_asm` instruction sequences are tokenized into flat operand and mnemonic lists [reccmp/compare/asm/swap.py:46-50]().
2. The algorithm validates that both instruction lists have matching lengths [reccmp/compare/asm/swap.py:53-54]().
3. Upon encountering a mismatch, `get_registers` identifies valid register tokens (e.g., `eax`, `ebp`, `ecx`, `edx`, `esi`, `edi`) at specific string offsets [reccmp/compare/asm/swap.py:26-33]().
4. A three-way register swap is executed across subsequent instructions using `replace_register` to test if unifying the register allocation resolves all discrepancies [reccmp/compare/asm/swap.py:68-72]().

Sources: `reccmp/compare/asm/swap.py` [3-81]()

## Commutative Operand Swaps and Assert Fixups

Compilers frequently invert the argument order of commutative instructions (`add`, `and`, `or`, `xor`, `imul`) when loading values into registers via an initial `mov`. 

### Validation Logic
The `patch_mov_commutative` function verifies these transformations by enforcing strict structural checks:
1. Checks that the instruction mnemonic belongs to the allowed commutative set: `add`, `and`, `or`, `xor`, `imul` [reccmp/compare/asm/fixes.py:138-141]().
2. Confirms that both original and recompiled streams contain a preceding `mov` instruction [reccmp/compare/asm/swap.py:80]().
3. Verifies that the destination register of the `mov` matches across both binaries and belongs to the active `REGISTER_SET` [reccmp/compare/asm/fixes.py:167-170]().
4. Confirms that source and destination operands are cleanly inverted while preserving the exact set of variables or memory references [reccmp/compare/asm/fixes.py:172-184]().

Sources: `reccmp/compare/asm/fixes.py` [128-185]()

## Comparison and Jump Swaps

Another common compiler divergence occurs when a `cmp` or `test` instruction has its operands swapped (e.g., comparing a local stack variable against a global constant versus a global constant against a local stack variable). To maintain logical validity, the conditional jump immediately following the comparison must be flipped accordingly.

### Jump Compatibility Table
The system defines permitted jump mnemonic pairs via `ALLOWED_JUMP_SWAPS` [reccmp/compare/asm/fixes.py:9-20]():

| Original Mnemonic | Swapped Mnemonic |
| :--- | :--- |
| `ja` | `jb` |
| `jae` | `jbe` |
| `jb` | `ja` |
| `jbe` | `jae` |
| `jg` | `jl` |
| `jge` | `jle` |
| `jl` | `jg` |
| `jle` | `jge` |
| `je` | `je` |
| `jne` | `jne` |

Sources: `reccmp/compare/asm/fixes.py` [9-31]()

### Helper Functions
* `jump_swap_ok(a, b)`: Parses instruction mnemonics to verify compatibility against `ALLOWED_JUMP_SWAPS` [reccmp/compare/asm/fixes.py:23-30]().
* `get_patched_jump(a, b)`: Constructs a normalized jump instruction combining the original mnemonic with the recompiled operand to preserve displacement metrics [reccmp/compare/asm/fixes.py:59-68]().
* `patch_compare_jmp(orig, recomp, cmp_instruction)`: Orchestrates multi-line validation for `mov` + `cmp`/`test` + conditional jump blocks [reccmp/compare/asm/fixes.py:195-197]().

Sources: `reccmp/compare/asm/fixes.py` [9-197]()

## Code Entity Mapping

To bridge conceptual matching logic with concrete codebase implementations, the following diagram maps effective match subsystems to their implementing Python modules and functions.

**Figure 2: Subsystem to Code Entity Association**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["Register Renaming Engine"]
        NS2["Commutative Operand Fixup"]
        NS3["Jump Swap Validator"]
    end

    subgraph "CodeEntitySpace"
        CE1["reccmp.compare.asm.swap:can_resolve_register_differences"]
        CE2["reccmp.compare.asm.fixes:patch_mov_commutative"]
        CE3["reccmp.compare.asm.fixes:jump_swap_ok"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
```
Sources: `reccmp/compare/asm/fixes.py` [23-31](), `reccmp/compare/asm/fixes.py` [128-185](), `reccmp/compare/asm/swap.py` [46-81]()

---

# Page: Diff Output and Reporting

# Diff Output and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/diff.py](reccmp/compare/diff.py)
- [reccmp/compare/report.py](reccmp/compare/report.py)
- [reccmp/tools/aggregate.py](reccmp/tools/aggregate.py)
- [reccmp/tools/asmcmp.py](reccmp/tools/asmcmp.py)
- [reccmp/utils.py](reccmp/utils.py)
- [tests/test_asmcmp_utils.py](tests/test_asmcmp_utils.py)
- [tests/test_compare_output.py](tests/test_compare_output.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_report_version_1.py](tests/test_report_version_1.py)
- [tests/test_tools_aggregate.py](tests/test_tools_aggregate.py)

</details>



The **Diff Output and Reporting** system transforms raw comparison metrics and opcode differences into structured data models, interactive web views, static badges, JSON serialized reports, and colorized terminal output.

---

## Data Model and Serialization

The reporting subsystem centers around `ReccmpStatusReport` and `ReccmpComparedEntity`, which manage the persistence and state of module comparisons.

### ReccmpStatusReport and ReccmpComparedEntity
`ReccmpStatusReport` acts as a container for all compared entities within a single binary module, storing metadata such as the original filename, timestamp, and a dictionary of `ReccmpComparedEntity` items keyed by their original virtual addresses [reccmp/compare/report.py:63-74]().

`ReccmpComparedEntity` models individual functions, vtables, and data members [reccmp/compare/report.py:25-46]():
*   **Vital Metadata:** Stores `name`, `orig_addr`, `recomp_addr`, and `type` (`EntityType`) [reccmp/compare/report.py:28-33]().
*   **Metrics:** Tracks `accuracy` (0.0 to 1.0), `is_effective_match`, `is_stub`, and `is_library` flags [reccmp/compare/report.py:30-40]().
*   **Diff Artifacts:** Contains `RawDiffOutput` (`rdiff`) for version 2+ reports or legacy `CombinedDiffOutput` (`udiff`) for version 1 format compatibility [reccmp/compare/report.py:41-44]().

### Serialization and Deserialization
Serialization relies on Pydantic models and helper utilities (`serialize_reccmp_report`, `deserialize_reccmp_report`) to support backward compatibility with version 1 flat structures and efficient version 2+ schema representations [reccmp/compare/report.py:7-8](), [tests/test_report_version_1.py:8-14]().

**Diagram: Reporting Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CE[Compare]
        RCE[ReccmpComparedEntity]
        RSR[ReccmpStatusReport]
        SER[serialize_reccmp_report]
    end

    subgraph "Natural Language Space"
        CE -->|"extracts"| RCE
        RCE -->|"stored in"| RSR
        RSR -->|"passed to"| SER
        SER -->|"generates"| JSON[JSONOutput]
    end
```
Sources: [reccmp/compare/report.py:25-100](), [reccmp/tools/asmcmp.py:22-31]()

---

## Diff Generation

Raw instruction sequences and alignment diff opcodes are processed into `CombinedDiffOutput`, mirroring unified diff notation while preserving binary address contexts on both sides [reccmp/compare/diff.py:10-33]().

### Combined Diff Construction
The `combined_diff` function takes grouped opcode blocks and instruction mapping sequences to produce structured comparison lists [reccmp/compare/diff.py:35-125]():
1.  **Slug Generation:** Formats range boundaries (e.g., `@@ -0x401000,10 +0x402000,10 @@`) [reccmp/compare/diff.py:121]().
2.  **Subgroup Categorization:** Builds `MatchingOrMismatchingBlock` dicts separating lines into `both`, `orig`, and `recomp` collections [reccmp/compare/diff.py:23-28](), [reccmp/compare/diff.py:88-103]().

### Context Grouping
`raw_diff_to_udiff` wraps `get_grouped_opcodes` to manage diff display boundaries, applying context windows (default $n=10$) for functions while disabling grouping for structured types like vtables [reccmp/compare/diff.py:128-137]().

Sources: [reccmp/compare/diff.py:10-33](), [reccmp/compare/diff.py:35-125](), [reccmp/compare/diff.py:128-137]()

---

## Report Generation Systems

### HTML Report and Asset Packing (`write_html_report`)
Interactive HTML reports are compiled using `write_html_report` in `reccmp/utils.py` [reccmp/utils.py:101-145](). To bypass CORS restrictions under `file:///` protocols, individual JavaScript components are bundled via `reccmp_pack_generator`, which strips external ES6 modules outside `// reccmp-pack-begin` and `// reccmp-pack-end` annotations [reccmp/utils.py:24-39]().

### Terminal Output (`print_combined_diff`)
CLI tools like `asmcmp` utilize `colorama` and `print_combined_diff` to render colorized terminal diffs, highlighting additions in green and deletions in red [reccmp/tools/asmcmp.py:9-13](), [reccmp/utils.py:147-196]().

### SVG Badge Generation (`gen_svg`)
Progress badges for CI pipelines are generated by `gen_svg`, evaluating overall accuracy ratios and formatting them into SVG templates via `pystache` [reccmp/utils.py:70-96]().

Sources: [reccmp/utils.py:24-39](), [reccmp/utils.py:70-96](), [reccmp/utils.py:101-145](), [reccmp/utils.py:147-196]()

---

## Aggregate Reporting

The `reccmp-aggregate` tool combines separate module reports from multiple contributors or build iterations into a single unified status report [reccmp/tools/aggregate.py:170-188]().

### Combination Strategy (`combine_reports`)
`combine_reports` merges multiple `ReccmpStatusReport` instances under strict rules [reccmp/compare/report.py:101-108]():
1.  **Source Validation:** Confirms matching source filenames via `has_same_source` [reccmp/compare/report.py:101-104]().
2.  **Accuracy Ranking:** Prioritizes exact matches (1.0) over effective matches, retaining the highest scoring entity variant per address [tests/test_report.py:85-107]().
3.  **Address Stability:** If recompiled addresses drift across sample files, `recomp_addr` is set to `None` and `recomp_addr_varies` is flagged as `True` [tests/test_report.py:144-161]().

**Diagram: Aggregate Pipeline**
```mermaid
graph LR
    subgraph "Code Entity Space"
        AG[reccmp-aggregate]
        CR[combine_reports]
        RSR[ReccmpStatusReport]
        RCE[ReccmpComparedEntity]
    end

    subgraph "Natural Language Space"
        S1[JSONSampleA] --> AG
        S2[JSONSampleB] --> AG
        AG --> CR
        CR --> RSR
        RSR --> RCE
        RCE -->|"Master Report"| OUT[MergedOutput]
    end
```
Sources: [reccmp/compare/report.py:101-108](), [reccmp/tools/aggregate.py:170-188](), [tests/test_report.py:25-121]()

---

## Summary of Output Types

| Format | Tool | Purpose |
| :--- | :--- | :--- |
| **JSON** | `asmcmp --json` | Programmatic analysis and CI storage. |
| **HTML** | `asmcmp --html` | Interactive browser-based diff viewer. |
| **SVG** | `asmcmp --svg` | Progress indicator badges for READMEs. |
| **Terminal** | `asmcmp`, `datacmp` | Immediate command-line developer feedback. |
| **Unified Diff** | `stackcmp` | Detailed offset correlation outputs. |

Sources: [reccmp/tools/asmcmp.py:131-156](), [reccmp/tools/datacmp.py:93-140](), [reccmp/tools/stackcmp.py:183-193]()

---

# Page: Specialized Comparison Tools

# Specialized Comparison Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/tools/datacmp.py](reccmp/tools/datacmp.py)
- [reccmp/tools/roadmap.py](reccmp/tools/roadmap.py)
- [reccmp/tools/stackcmp.py](reccmp/tools/stackcmp.py)
- [reccmp/tools/vtable.py](reccmp/tools/vtable.py)

</details>



While the core of `reccmp` focuses on assembly-level function matching, the project includes several specialized diagnostic tools to verify non-code entities and environmental consistency. These tools allow developers to validate global data structures, stack frame layouts, vtable integrity, and the overall link order of the project.

### Tooling Ecosystem Overview

The specialized tools extend the `Compare` engine to handle specific binary artifacts that assembly comparison alone cannot fully validate.

| Tool | Purpose | Primary Code Entity |
| :--- | :--- | :--- |
| `reccmp-datacmp` | Validates global variables and data structures. | `VariableComparator` |
| `reccmp-stackcmp` | Correlates stack offsets and local variables. | `StackRegisterOffset` |
| `reccmp-vtable` | Compares virtual method tables and thunks. | `Compare.compare_vtables()` |
| `reccmp-roadmap` | Analyzes module placement and link order. | `ModuleMap` |

**Diagnostic Data Flow**
This diagram shows how specialized tools leverage the `Compare` engine and PDB information to produce targeted reports.

```mermaid
graph TD
    subgraph "Comparison Engine Space"
        COMP["Compare"]
        EDB["EntityDb"]
    end

    subgraph "Specialized Tools"
        DC["datacmp"]
        SC["stackcmp"]
        VT["vtable"]
        RM["roadmap"]
    end

    COMP --> EDB
    DC -->|"uses"| COMP
    SC -->|"uses"| COMP
    VT -->|"uses"| COMP
    RM -->|"uses"| COMP

    DC -->|"Data Diff Report"| Report1["DataReport"]
    SC -->|"Stack Alignment Map"| Report2["StackReport"]
    VT -->|"Vtable Slot Diff"| Report3["VtableReport"]
    RM -->|"Link Order Suggestions"| Report4["RoadmapReport"]
```
Sources: [reccmp/tools/datacmp.py:10-16](), [reccmp/tools/stackcmp.py:11-17](), [reccmp/tools/vtable.py:7-15](), [reccmp/tools/roadmap.py:16-20]()

---

### Data and Variable Comparison

The `reccmp-datacmp` tool provides a type-aware comparison of global variables. Unlike a raw byte diff, it uses the `VariableComparator` to unpack structures based on PDB type information. This allows it to identify specific fields that differ within a struct and handle pointer values that may legitimately differ in absolute address but point to equivalent entities.

For details, see [Data and Variable Comparison](#8.1).

**Code Entity Mapping: Data Comparison**
```mermaid
graph LR
    subgraph "Logic Space"
        VC["VariableComparator"]
        CI["ComparisonItem"]
        CO["ComparedOffset"]
    end

    subgraph "Code Entity Space"
        VC_C["reccmp.compare.variables.VariableComparator"]
        CI_C["reccmp.compare.variables.ComparisonItem"]
        CO_C["reccmp.compare.variables.ComparedOffset"]
    end

    VC --> VC_C
    CI --> CI_C
    CO --> CO_C
```
Sources: [reccmp/tools/datacmp.py:11-16](), [reccmp/tools/datacmp.py:74-97]()

---

### Stack, Vtable, and Roadmap Tools

These tools address structural and organizational differences between the original and recompiled binaries:

*   **Stack Comparison (`stackcmp`)**: Correlates `S_BPREL32` symbols from the PDB with assembly instructions to ensure local variables are allocated at the same offsets relative to the base pointer (`ebp`/`esp`).
*   **Vtable Validation (`vtable`)**: Performs field-by-field comparison of virtual tables. It also validates "adjuster thunks" (e.g., `vtordisp`), which are critical for correct behavior in complex inheritance hierarchies.
*   **Roadmap Analysis (`roadmap`)**: Maps binary addresses back to source modules (`.obj` files) and libraries. It uses `ModuleMap` to calculate the displacement of symbols and suggests the optimal link order for `CMakeLists.txt` to match the original binary's layout.

For details, see [Stack, Vtable, and Roadmap Tools](#8.2).

**Roadmap Logic Flow**
```mermaid
graph TD
    PDB["PDBFile"] --> MM["ModuleMap"]
    BIN["PEImage"] --> MM
    MM --> DC["DeltaCollector"]
    DC --> SO["suggest_order"]
    SO --> LinkOrder["CMakeLinkOrder"]
```
Sources: [reccmp/tools/stackcmp.py:186-203](), [reccmp/tools/vtable.py:66-105](), [reccmp/tools/roadmap.py:44-62](), [reccmp/tools/roadmap.py:173-193]()

---

### Related Child Pages
*   [Data and Variable Comparison](#8.1)
*   [Stack, Vtable, and Roadmap Tools](#8.2)

---

# Page: Data and Variable Comparison

# Data and Variable Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/compare/asm/replacement.py](reccmp/compare/asm/replacement.py)
- [reccmp/compare/functions.py](reccmp/compare/functions.py)
- [reccmp/compare/variables.py](reccmp/compare/variables.py)
- [reccmp/tools/datacmp.py](reccmp/tools/datacmp.py)
- [reccmp/tools/roadmap.py](reccmp/tools/roadmap.py)
- [reccmp/tools/stackcmp.py](reccmp/tools/stackcmp.py)
- [reccmp/tools/vtable.py](reccmp/tools/vtable.py)
- [tests/test_function_comparator.py](tests/test_function_comparator.py)
- [tests/test_name_replacement.py](tests/test_name_replacement.py)
- [tests/test_variable_comparator.py](tests/test_variable_comparator.py)

</details>



The `datacmp` tool and its underlying `VariableComparator` engine provide a specialized mechanism for comparing global variables and static data between original and recompiled binaries. Unlike function comparison which focuses on instruction equivalence, data comparison focuses on value equivalence, type-aware structure unpacking, and memory state detection.

## Variable Comparison Pipeline

The comparison process transitions from raw binary images to a structured representation of differences using type information extracted from PDBs via the comparison pipeline.

### System Architecture: Data Flow
The following diagram illustrates how `VariableComparator` bridges natural language space concepts with code entities in `reccmp.compare.variables`.

"Data Comparison Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["GlobalVariableName"]
        B["StructureMember"]
        C["PointerReference"]
    end

    subgraph "Code Entity Space"
        D["reccmp.compare.variables.VariableComparator"]
        E["reccmp.compare.variables.ComparisonItem"]
        F["reccmp.compare.variables.ComparedOffset"]
        G["reccmp.compare.db.ReccmpMatch"]
        H["reccmp.cvdump.types.CvdumpTypesParser"]
    end

    A --> G
    G -- "passed to" --> D
    H -- "provides types to" --> D
    D -- "generates" --> E
    E -- "contains list of" --> F
    B --> F
    C -- "resolved via" --> D
```
Sources: [reccmp/tools/datacmp.py:74-90](), [reccmp/compare/variables.py:140-174]()

## VariableComparator Implementation

The `VariableComparator` class coordinates data comparison, leveraging an `EntityDb` for symbol lookups, a `CvdumpTypesParser` for structure definitions, and `Image` abstractions for binaries [reccmp/tools/datacmp.py:84-90]().

### BSS and Uninitialized State Detection
`datacmp` distinguishes between zero-initialized data and uninitialized BSS data by categorizing memory state into three regions using the `BssState` enum [reccmp/compare/variables.py:73-87]():

1.  **NO (`BssState.NO`):** The variable contains non-zero bytes or is followed by non-zero bytes in the same section [reccmp/compare/variables.py:110-113]().
2.  **MAYBE (`BssState.MAYBE`):** The variable and all subsequent bytes in the section are zero, existing within the physical file size padding [reccmp/compare/variables.py:119-122]().
3.  **YES (`BssState.YES`):** The variable resides within the virtual size of a section exceeding its physical size (true BSS) [reccmp/compare/variables.py:114-118]().

The `DataBlock.read` method determines this state by seeking into the binary image and inspecting physical file bounds [reccmp/compare/variables.py:102-123]().

Sources: [reccmp/compare/variables.py:73-123]()

### Type-Aware Comparison Logic
The comparison strategy adapts depending on the available debug metadata:

| Comparison Mode | Condition | Behavior |
| :--- | :--- | :--- |
| **Scalar** | Type is a primitive (e.g., `T_CHAR`, `T_LONG`) | Unpacks a single value using `struct.unpack` and compares. |
| **Pointer** | Type is a pointer (e.g., `T_32PVOID`) | Translates the raw address to a symbol name using `EntityDb` and compares names. |
| **Complex** | Type is a `struct`, `class`, or `union` | Iterates through members defined in `LF_FIELDLIST`, recursively comparing offsets. |
| **Raw Fallback** | No type info available | Compares raw bytes and marks the result as `CompareResult.WARN`. |

Sources: [reccmp/compare/variables.py:140-174](), [tests/test_variable_comparator.py:53-181]()

## The Comparison Model

Comparison results are encapsulated in `ComparisonItem` and `ComparedOffset` structures [reccmp/compare/variables.py:132-173]().

### Data Structures for Results

"Comparison Data Model"
```mermaid
classDiagram
    class ComparisonItem {
        +int orig_addr
        +int recomp_addr
        +str name
        +list~ComparedOffset~ compared
        +str error
        +bool raw_only
        +result() CompareResult
    }
    class ComparedOffset {
        +int offset
        +str name
        +bool match
        +tuple values
    }
    class CompareResult {
        <<enumeration>>
        MATCH
        DIFF
        ERROR
        WARN
    }
    ComparisonItem *-- ComparedOffset
    ComparisonItem ..> CompareResult
```
Sources: [reccmp/compare/variables.py:89-94](), [reccmp/compare/variables.py:132-173]()

### Pointer Matching
When comparing pointers, numeric addresses are resolved to entity names using `EntityDb` rather than direct numeric comparison [tests/test_variable_comparator.py:81-119](). A match occurs if both pointers resolve to the same named entity or if both are null [tests/test_variable_comparator.py:121-134]().

Sources: [reccmp/compare/variables.py:196-200](), [tests/test_variable_comparator.py:81-134]()

## CLI Usage: datacmp

The `reccmp-datacmp` entry point provides a command-line interface for running variable checks [reccmp/tools/datacmp.py:38-71]().

*   **Standard Mode:** Displays only variables with `DIFF` or `ERROR` outcomes [reccmp/tools/datacmp.py:155-159]().
*   **Verbose Mode (`--verbose` / `-v`):** Prints values for all members, including matches [reccmp/tools/datacmp.py:176-180]().
*   **Address Display (`--print-rec-addr`):** Outputs original and recompiled virtual addresses [reccmp/tools/datacmp.py:161-165]().

### Output Formatting
`colorize_match_result` formats status indicators:
*   **Green:** `CompareResult.MATCH` [reccmp/tools/datacmp.py:103-104]()
*   **Red:** `CompareResult.DIFF` or `CompareResult.ERROR` [reccmp/tools/datacmp.py:105-106]()
*   **Yellow:** `CompareResult.WARN` or other states [reccmp/tools/datacmp.py:107-108]()

Sources: [reccmp/tools/datacmp.py:38-192]()

---

# Page: Stack, Vtable, and Roadmap Tools

# Stack, Vtable, and Roadmap Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/color.py](reccmp/color.py)
- [reccmp/project/logging.py](reccmp/project/logging.py)
- [reccmp/tools/datacmp.py](reccmp/tools/datacmp.py)
- [reccmp/tools/roadmap.py](reccmp/tools/roadmap.py)
- [reccmp/tools/stackcmp.py](reccmp/tools/stackcmp.py)
- [reccmp/tools/verexp.py](reccmp/tools/verexp.py)
- [reccmp/tools/vtable.py](reccmp/tools/vtable.py)
- [tests/test_tools_roadmap.py](tests/test_tools_roadmap.py)

</details>



Specialized diagnostic tools in `reccmp` extend the core assembly comparison engine to handle complex binary structures and project-level organization. These tools facilitate the verification of stack layout, virtual method tables, and source-to-binary mapping.

## Stack Analysis (`reccmp-stackcmp`)

`reccmp-stackcmp` correlates stack frame offsets between the original and recompiled binaries. It is primarily used to identify mismatches in local variable placement and compiler-generated stack adjustments.

### Offset Correlation Logic
The tool parses assembly instructions to find stack references (e.g., `ebp - 0x14` or `esp + 0x8`) using the `STACK_ENTRY_REGEX` [reccmp/tools/stackcmp.py:41-43](). It compares these offsets across the unified diff generated by the comparison engine.

1.  **Instruction Extraction**: `extract_stack_offset_from_instruction` identifies registers and hex offsets [reccmp/tools/stackcmp.py:95-103]().
2.  **Diff Analysis**: `analyze_diff` processes `MatchingOrMismatchingBlock` objects. If a block is a "both" match (identical instruction), it assumes the stack offset is correct. If it is a mismatch, it pairs the `orig` offset with the `recomp` offset at the same logical position in the code [reccmp/tools/stackcmp.py:105-162]().
3.  **Symbol Mapping**: It retrieves `S_BPREL32` symbols from the PDB via `fn_symbol.stack_symbols`. These are converted from hex strings to signed 32-bit integers to match the assembly offsets.

### Bijective Validation
The tool checks if the mapping between original and recompiled offsets is "bijective" (one-to-one and onto). A non-bijective match indicates that the compiler has reorganized the stack in a way that might conflate different variables or change the frame size [reccmp/tools/stackcmp.py:165-172]().

**Stack Correlation Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SymbolsEntry (PDB)"] --> B["S_BPREL32 Symbols"]
        C["Compare Engine"] --> D["CombinedDiffOutput"]
    end

    subgraph "stackcmp Logic"
        D --> E["analyze_diff()"]
        E --> F["extract_stack_offset_from_instruction()"]
        F --> G["StackPair (orig, recomp)"]
        B --> H["StackSymbol Mapping"]
        G --> I["Bijective Validation"]
        H --> I
    end

    subgraph "Natural Language Space"
        I --> J["'Structural mismatch'"]
        I --> K["'Swap Icon' (⇄)"]
        I --> L["'Check Icon' (✓)"]
    end
```
Sources: [reccmp/tools/stackcmp.py:41-180](), [reccmp/tools/stackcmp.py:186-210]()

## Vtable Comparison (`reccmp-vtable`)

The `vtable.py` tool performs field-by-field validation of virtual function tables and their associated "adjuster thunks."

### Implementation Details
The tool iterates through all vtables discovered by the `Compare` engine [reccmp/tools/vtable.py:68-69](). For each vtable:
*   It calculates a match ratio. If the ratio is less than 1.0, it generates a unified diff of the vtable entries [reccmp/tools/vtable.py:70-74]().
*   It displays the original and recompiled addresses [reccmp/tools/vtable.py:76-82]().

### Adjuster Thunk Validation
A critical feature is the validation of `vtordisp` (adjuster thunks). These are small functions used in multiple inheritance to adjust the `this` pointer before calling a virtual method.
*   The tool scans for functions containing the string `` `vtordisp `` [reccmp/tools/vtable.py:92-95]().
*   It forces a 100% assembly match for these thunks. Any mismatch in a thunk suggests a failure in the class hierarchy or a missing override [reccmp/tools/vtable.py:97-103]().

Sources: [reccmp/tools/vtable.py:55-105]()

## Roadmap and Module Mapping (`reccmp-roadmap`)

`roadmap.py` provides a high-level view of how recompiled modules are distributed within the binary relative to the original.

### Module Discovery (`ModuleMap`)
The `ModuleMap` class uses `cvdump.exe` to extract section contributions and module definitions from the PDB [reccmp/tools/roadmap.py:48-52]().
*   **Module Lookup**: Maps module IDs to `.lib` and `.obj` paths [reccmp/tools/roadmap.py:50-53]().
*   **Section Contributions**: Collates absolute addresses, sizes, and module IDs into `self.section_contrib` [reccmp/tools/roadmap.py:54-62]().
*   **Efficient Lookup**: Uses `bisect_left` on `self.contrib_starts` to quickly find which source module an address belongs to [reccmp/tools/roadmap.py:65-90]().

### Displacement Analysis
The tool calculates "displacement"—the distance between a symbol's expected location (based on original binary layout) and its actual location in the recompiled binary.
*   **DeltaCollector**: Aggregates displacement values for different entity types (functions, data, strings) [reccmp/tools/roadmap.py:173-193]().
*   **Outlier Removal**: Uses `avg_remove_outliers` (standard deviation-based) to calculate the "center of mass" for a module's symbols, preventing a single misaligned function from skewing the results [reccmp/tools/roadmap.py:148-159]().

### CMake Suggestion Engine
By analyzing the average address of symbols within modules, `roadmap.py` can suggest an optimal link order for `CMakeLists.txt` to minimize displacement and binary diffs.

**Roadmap Translation Diagram**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PDB["PDB File"] -- "cvdump" --> CM["Cvdump (sizerefs)"]
        PE["PEImage"] -- "get_abs_addr" --> ADDR["Absolute Addresses"]
    end

    subgraph "roadmap.py Entities"
        MM["ModuleMap"]
        MM --> SC["section_contrib"]
        MM --> ML["module_lookup"]
        DC["DeltaCollector"]
    end

    subgraph "Natural Language Space"
        DC --> SO["'Suggest Order'"]
        DC --> DISP["'Displacement' (distance)"]
        SC --> MOD["'Source Module' (e.g. LEGO1/define.cpp)"]
    end

    CM --> MM
    ADDR --> SC
    SC --> DC
```
Sources: [reccmp/tools/roadmap.py:44-101](), [reccmp/tools/roadmap.py:134-193]()

## Data Comparison (`reccmp-datacmp`)

`datacmp.py` utilizes the `VariableComparator` to perform type-aware comparisons of global variables [reccmp/tools/datacmp.py:11-16]().

*   **Type Unpacking**: It uses the CodeView type system (from `compare.types`) to determine how to unpack bytes (e.g., as floats, pointers, or structs) [reccmp/tools/datacmp.py:74-90]().
*   **BSS Detection**: It identifies variables in the BSS section which may not have initialized values in the file but require address validation.
*   **Output Model**: Results are returned as `ComparisonItem` objects containing `ComparedOffset` details, which track matches or diffs at specific byte offsets within a structure [reccmp/tools/datacmp.py:92-97]().

Sources: [reccmp/tools/datacmp.py:74-97](), [reccmp/tools/datacmp.py:141-190]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest-ghidra.yml](.github/workflows/unittest-ghidra.yml)
- [reccmp/ghidra/README.md](reccmp/ghidra/README.md)
- [reccmp/ghidra/ghidra_import.py](reccmp/ghidra/ghidra_import.py)
- [reccmp/ghidra/importer/globals_importer.py](reccmp/ghidra/importer/globals_importer.py)
- [reccmp/ghidra/importer/vtable_importer.py](reccmp/ghidra/importer/vtable_importer.py)
- [reccmp/ghidra/scripts/__init__.py](reccmp/ghidra/scripts/__init__.py)
- [reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py](reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py)
- [requirements-tests.txt](requirements-tests.txt)

</details>



The `reccmp` suite provides deep integration with Ghidra to synchronize decompilation progress. This allows developers to propagate metadata—including function signatures, variable names, vtables, and custom data types—from the C++ source annotations and PDB debug information directly into a Ghidra project.

The integration supports two primary workflows: a headless automated pipeline using `pyghidra` for CI/CD or batch processing, and a GUI-based workflow using Ghidra's Script Manager for interactive development.

## High-Level Architecture

The integration bridges the `reccmp` comparison engine with Ghidra's API. It uses comparison state and debug information to identify matches between the original binary loaded in Ghidra and the recompiled code.

Title: Ghidra Integration Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["C++ Source Code"]
        GhidraUI["Ghidra GUI"]
    end

    subgraph "Code Entity Space"
        PDB["PDB Debug Info"]
        Parser["CvdumpTypesParser"]
        CompareObj["reccmp.compare.core.Compare"]
        Target["reccmp.project.detect.RecCmpTarget"]
        ImportCLI["reccmp-ghidra-import"]
        TypeImp["PdbTypeImporter"]
        FuncImp["PdbFunctionImporter"]
        GhidraAPI["ghidra.program.flatapi.FlatProgramAPI"]
    end

    Source -- "Annotations" --> CompareObj
    PDB -- "cvdump" --> Parser
    Parser -- "Types" --> CompareObj
    Target -- "Configuration" --> ImportCLI
    CompareObj -- "Matched Entities" --> ImportCLI
    ImportCLI -- "Orchestrates" --> TypeImp
    ImportCLI -- "Orchestrates" --> FuncImp
    TypeImp -- "DataType" --> GhidraAPI
    FuncImp -- "Function Signature" --> GhidraAPI
    GhidraAPI -- "Update Database" --> GhidraUI
```
Sources: [reccmp/ghidra/ghidra_import.py:27-80](), [reccmp/ghidra/README.md:1-29]()

Title: Ghidra Integration Execution Modes
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLIUser["User CLI Command"]
        GUIUser["Ghidra GUI Script Manager"]
    end

    subgraph "Code Entity Space"
        HeadlessLauncher["pyghidra.HeadlessPyGhidraLauncher"]
        ScriptImport["import_functions_and_types_from_pdb.py"]
        SharedRepo["shared_repository_program"]
        LocalProj["local_program"]
        FlatAPI["ghidra.program.flatapi.FlatProgramAPI"]
    end

    CLIUser -- "reccmp-ghidra-import" --> HeadlessLauncher
    GUIUser -- "Script Execution" --> ScriptImport
    HeadlessLauncher -- "Remote URL" --> SharedRepo
    HeadlessLauncher -- "Local Name" --> LocalProj
    SharedRepo -- "Program" --> FlatAPI
    LocalProj -- "Program" --> FlatAPI
    ScriptImport -- "api" --> FlatAPI
```
Sources: [reccmp/ghidra/ghidra_import.py:27-184](), [reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py:109-164]()

## Sub-Topics and Child Pages

The Ghidra integration subsystem is documented in detail across the following child pages:

*   **[Ghidra Import Pipeline](#9.1)**: Covers headless launching via `pyghidra`, local versus shared repository access patterns, transaction boundaries, SHA-256 hash verification, and GUI script execution modes.
*   **[Ghidra Type and Function Importers](#9.2)**: Covers `PdbTypeImporter`, `PdbFunctionImporter`, global variable and vtable importers (`import_global_into_ghidra`, `import_vftables_into_ghidra`), helper utilities, and statistics error tracking.

Sources: [reccmp/ghidra/ghidra_import.py:1-184](), [reccmp/ghidra/README.md:1-66](), [reccmp/ghidra/importer/globals_importer.py:22-74](), [reccmp/ghidra/importer/vtable_importer.py:18-24]()

## Technical Requirements

*   **Ghidra Version**: Ghidra 12.0 or newer is supported and required for `pyghidra` compatibility [reccmp/ghidra/README.md:3]().
*   **Python Dependencies**: `pyghidra` and associated type stubs (`ghidra-stubs`) [requirements-tests.txt:6]().
*   **Environment Variables**: `GHIDRA_INSTALL_DIR` must point to the root directory of the Ghidra installation [.github/workflows/unittest-ghidra.yml:15](), [reccmp/ghidra/README.md:19]().

Sources: [requirements-tests.txt:1-8](), [.github/workflows/unittest-ghidra.yml:10-16](), [reccmp/ghidra/README.md:1-66]()

---

# Page: Ghidra Import Pipeline

# Ghidra Import Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest-ghidra.yml](.github/workflows/unittest-ghidra.yml)
- [reccmp/ghidra/README.md](reccmp/ghidra/README.md)
- [reccmp/ghidra/ghidra_import.py](reccmp/ghidra/ghidra_import.py)
- [reccmp/ghidra/importer/globals_importer.py](reccmp/ghidra/importer/globals_importer.py)
- [reccmp/ghidra/importer/vtable_importer.py](reccmp/ghidra/importer/vtable_importer.py)
- [reccmp/ghidra/scripts/__init__.py](reccmp/ghidra/scripts/__init__.py)
- [reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py](reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py)
- [requirements-tests.txt](requirements-tests.txt)
- [tests/test_ghidra.py](tests/test_ghidra.py)

</details>



The Ghidra Import Pipeline synchronizes decompilation progress from `reccmp` (derived from PDB debug symbols and source annotations) directly into a Ghidra project database [reccmp/ghidra/README.md:3](). This ensures that function signatures, data types, and labels remain consistent between the recompiled source code and the Ghidra database.

---

## Pipeline Overview

The pipeline supports two primary execution modes:
1. **Headless Mode (`pyghidra`)**: A command-line launcher using a Python-to-Java bridge to control Ghidra without a GUI [reccmp/ghidra/README.md:5-9](). It supports both local `.gpr` projects and remote shared Ghidra Server repositories [reccmp/ghidra/ghidra_import.py:42-46]().
2. **GUI Script Mode (`Ghidrathon` / Python Scripts)**: A script-based approach executed within an active Ghidra GUI session [reccmp/ghidra/README.md:10-12]().

### System Architecture Diagram
The following diagram bridges the high-level operational concepts to concrete code entities involved in the import process.

Title: "Ghidra Import Pipeline Architecture"
```mermaid
graph TD
    subgraph PythonSpace["Python Space"]
        CLI["reccmp-ghidra-import"] -->|parses args| Target["RecCmpTarget / RecCmpProject"]
        Launcher["HeadlessPyGhidraLauncher"] -->|starts JVM| PyGhidraBridge["pyghidra"]
        Script["import_functions_and_types_from_pdb.py"] -->|reloads modules| Reload["reload_reccmp_modules"]
    end

    subgraph JavaSpace["Java / Ghidra Space"]
        PyGhidraBridge --> FlatAPI["ghidra.program.flatapi.FlatProgramAPI"]
        FlatAPI --> Program["ghidra.program.model.listing.Program"]
        Program --> Trans["program.startTransaction"]
        Program --> Server["GhidraProject.getServerRepository"]
    end

    Target -->|importer invocation| FlatAPI
```
Sources: `[reccmp/ghidra/ghidra_import.py:27-80]()`, `[reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py:109-187]()`, `[reccmp/ghidra/README.md:1-13]()`

---

## Headless Execution with pyghidra

The entry point for headless import is `reccmp/ghidra/ghidra_import.py` [reccmp/ghidra/ghidra_import.py:27](). 

### Launcher and Initialization
1. **Argument Parsing**: `parse_reccmp_import_args()` processes CLI options including target identifiers, local project paths, and remote URLs [reccmp/ghidra/ghidra_import.py:28]().
2. **JVM Startup**: `HeadlessPyGhidraLauncher().start()` boots the Ghidra runtime environment [reccmp/ghidra/ghidra_import.py:38]().
3. **Context Resolution**: Based on the presence of `--remote-url`, the pipeline selects either `shared_repository_program` or `local_program` context managers [reccmp/ghidra/ghidra_import.py:42-46]().

### Hash Verification
Before applying modifications, the pipeline inspects the active program's hash using `program.getExecutableSHA256()` and compares it against `target.sha256` [reccmp/ghidra/ghidra_import.py:53-56](). If a mismatch occurs:
- If `target.ghidra_config.allow_hash_mismatch` is `True`, a warning is logged and execution continues [reccmp/ghidra/ghidra_import.py:57-67]().
- Otherwise, a critical error is logged and the import aborts with exit code `1` [reccmp/ghidra/ghidra_import.py:60-70]().

Sources: `[reccmp/ghidra/ghidra_import.py:1-80]()`

---

## Project Access Modes: Local vs Shared Repository

### Local Project Access
The `local_program` context manager opens local Ghidra projects [reccmp/ghidra/ghidra_import.py:84](). It retrieves project paths via `GenericRunInfo.getProjectsDirPath()` if unspecified, opens the project using `open_ghidra_project()`, and accesses the target file [reccmp/ghidra/ghidra_import.py:92-108](). Changes are persisted explicitly via `project.save(program)` upon exit [reccmp/ghidra/ghidra_import.py:113]().

### Shared Repository Access
The `shared_repository_program` context manager handles Ghidra Server interactions [reccmp/ghidra/ghidra_import.py:117]().
- **Authentication**: Configures `PasswordClientAuthenticator` with credentials retrieved from environment variables (`RECCMP_GHIDRA_USER`, `RECCMP_GHIDRA_PASSWORD`) or URL parameters [reccmp/ghidra/ghidra_import.py:147-150]() [reccmp/ghidra/README.md:26-28]().
- **Server Binding**: Connects via `GhidraProject.getServerRepository()` [reccmp/ghidra/ghidra_import.py:153-158]().
- **Temporary Checkout**: Creates a temporary local project directory (`TEMP_PROJECT_NAME`), converts it to a shared project via `convertProjectToShared()`, checks out the program, performs modifications, and checks it back in [reccmp/ghidra/ghidra_import.py:164-188]().

Sources: `[reccmp/ghidra/ghidra_import.py:84-238]()`

---

## Transactions and Hash Verification

To ensure database atomicity, all modifications to a Ghidra `Program` must be wrapped within a transaction.

### Transaction Lifecycle
1. **Start**: `program.startTransaction(TRANSACTION_NAME)` initializes the edit session [reccmp/ghidra/ghidra_import.py:72]().
2. **Execution**: `import_target_into_ghidra(target, api)` iterates through types, functions, globals, and vtables using `FlatProgramAPI` [reccmp/ghidra/ghidra_import.py:73-74]() [reccmp/ghidra/importer/globals_importer.py:22]() [reccmp/ghidra/importer/vtable_importer.py:18]().
3. **Commit**: `program.endTransaction(transaction, commit=True)` finalizes the transaction [reccmp/ghidra/ghidra_import.py:76-77]().

Sources: `[reccmp/ghidra/ghidra_import.py:53-78]()`, `[reccmp/ghidra/importer/globals_importer.py:22-74]()`

---

## GUI Script Mode (`Ghidrathon`)

When running inside an interactive Ghidra GUI session, scripts such as `import_functions_and_types_from_pdb.py` are executed directly through Ghidra's Script Manager [reccmp/ghidra/README.md:10-12]() [reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py:1]().

### Script Workflow and Module Reloading
1. **Target Discovery**: `find_target(api)` searches parent directories or `dev_config.json` for a valid `reccmp` project, resolving the active target by matching the current program's SHA-256 hash (`api.getCurrentProgram().getExecutableSHA256()`) [reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py:109-163]().
2. **Persistent Module Reloading**: Because Ghidra caches imported Python modules for the lifetime of the JVM process, `reload_reccmp_modules()` forces a reload of all `reccmp`-related modules from `sys.modules` to ensure code changes take effect immediately during development [reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py:166-186]() [reccmp/ghidra/README.md:63-65]().

### Code Entity Mapping
The following diagram illustrates how python modules and importers map to Ghidra internal structures during script or headless execution.

Title: "Importer Component Mapping"
```mermaid
classDiagram
    class HeadlessScriptLauncher {
        +main()
        +local_program()
        +shared_repository_program()
    }
    class GuiScript {
        +find_target()
        +reload_reccmp_modules()
    }
    class FlatProgramAPI {
        +getAddressFactory()
        +createData()
        +removeData()
    }
    class PdbTypeImporter {
        +import_pdb_type_into_ghidra()
    }

    HeadlessScriptLauncher --> FlatProgramAPI : uses
    GuiScript --> FlatProgramAPI : uses
    PdbTypeImporter --> FlatProgramAPI : uses
```
Sources: `[reccmp/ghidra/ghidra_import.py:27-80]()`, `[reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py:109-187]()`, `[reccmp/ghidra/importer/globals_importer.py:22-74]()`

---

## Testing Infrastructure

Ghidra integration tests run in a dedicated CI pipeline and test suite environment.
- **CI Container**: The GitHub Action `.github/workflows/unittest-ghidra.yml` executes tests inside the `blacktop/ghidra:12.1.2` container image with `GHIDRA_INSTALL_DIR` configured [.github/workflows/unittest-ghidra.yml:8-16]().
- **Binary Validation**: Tests verify target binaries such as `ISLE.EXE` using `sha256sum --check` [.github/workflows/unittest-ghidra.yml:34-36]().
- **Test Command**: Integration tests are invoked via `pytest . --binfiles=binfiles --require-ghidra` [.github/workflows/unittest-ghidr.yml:56]().

Sources: `[.github/workflows/unittest-ghidra.yml:1-56]()`, `[requirements-tests.txt:1-8]()`

---

# Page: Ghidra Type and Function Importers

# Ghidra Type and Function Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/cvdump/type_leaves.py](reccmp/cvdump/type_leaves.py)
- [reccmp/cvdump/types.py](reccmp/cvdump/types.py)
- [reccmp/ghidra/importer/function_importer.py](reccmp/ghidra/importer/function_importer.py)
- [reccmp/ghidra/importer/pdb_extraction.py](reccmp/ghidra/importer/pdb_extraction.py)
- [reccmp/ghidra/importer/type_importer.py](reccmp/ghidra/importer/type_importer.py)
- [tests/cvdump_sample/__init__.py](tests/cvdump_sample/__init__.py)
- [tests/cvdump_sample/ghidra-integration-type-imports.txt](tests/cvdump_sample/ghidra-integration-type-imports.txt)
- [tests/test_compare_mutate_match_array.py](tests/test_compare_mutate_match_array.py)
- [tests/test_cvdump_types.py](tests/test_cvdump_types.py)
- [tests/test_ghidra_integration_function_imports.py](tests/test_ghidra_integration_function_imports.py)
- [tests/test_ghidra_integration_inheritance.py](tests/test_ghidra_integration_inheritance.py)
- [tests/test_ghidra_integration_type_imports.py](tests/test_ghidra_integration_type_imports.py)

</details>



This section describes the technical implementation of the metadata synchronization layer between `reccmp` and Ghidra. It details how CodeView types and symbols extracted from PDB files are mapped to Ghidra's internal `DataType` and `Function` objects, enabling a seamless transition from a recompiled binary's debug information to a Ghidra analysis session.

## PdbTypeImporter and CodeView Mapping

The `PdbTypeImporter` class is responsible for the recursive conversion of CodeView type keys into Ghidra `DataType` objects [reccmp/ghidra/importer/type_importer.py:60-84](). It bridges the gap between the raw `CvdumpParsedType` dictionaries produced by the PDB parser and the Ghidra API.

### Type Mapping Workflow
The importer handles several categories of types defined in the CodeView spec:

1.  **Scalar Types**: Mapped via `_import_scalar_type` using a lookup table in `type_conversion.py` to find corresponding Ghidra types (e.g., `T_INT4` to `int`) [reccmp/ghidra/importer/type_importer.py:139-151]().
2.  **Pointers**: Wrapped using `get_or_add_pointer_type` [reccmp/ghidra/importer/type_importer.py:120-123]().
3.  **Complex Types**: `LF_CLASS`, `LF_STRUCTURE`, and `LF_UNION` are processed into Ghidra `StructureDataType` or `UnionDataType`. The importer tracks `handled_structs` to prevent infinite recursion during circular dependency resolution [reccmp/ghidra/importer/type_importer.py:72-114]().
4.  **Forward References**: Resolved by following the `udt` (User Defined Type) or `modifies` keys to the actual type definition [reccmp/ghidra/importer/type_importer.py:152-176]().

### Virtual Base Handling
A significant complexity arises from virtual inheritance. When a class is imported as a superclass where virtual inheritance is involved, a "slim" version of the structure is created [tests/test_ghidra_integration_inheritance.py:145-175](). This is because CodeView reports a size for the class that includes virtually inherited members, which should not be duplicated when that class is itself a member of a derived class.

### Data Flow: CodeView to Ghidra DataType
The following diagram illustrates how a type key is resolved into a Ghidra object using code entities.

**Type Import Resolution**
```mermaid
graph TD
    A["PdbTypeImporter.import_pdb_type_into_ghidra(type_index)"] --> B{is_scalar?}
    B -- "Yes" --> C["PdbTypeImporter._import_scalar_type()"]
    B -- "No" --> D["Lookup type_pdb in Extraction.compare.types"]
    D --> E{type_category}
    E -- "LF_POINTER" --> F["get_or_add_pointer_type()"]
    E -- "LF_CLASS / LF_STRUCTURE" --> G["PdbTypeImporter._import_class_or_struct()"]
    E -- "LF_ARRAY" --> H["PdbTypeImporter._import_array()"]
    E -- "LF_ENUM" --> I["PdbTypeImporter._import_enum()"]
    G --> J["handled_structs check (Recursion Guard)"]
    J --> K["Create Ghidra StructureDataType"]
```
Sources: [reccmp/ghidra/importer/type_importer.py:82-138](), [reccmp/cvdump/types.py:171-187]()

## PdbFunctionImporter

The `PdbFunctionImporter` hierarchy manages the application of function signatures to the Ghidra listing [reccmp/ghidra/importer/function_importer.py:46-96](). It uses a factory method via `PdbFunctionImporter.build` to instantiate either a `PdbFunctionImporterFull` (for standard functions) or a `PdbFunctionImporterNameOnly` (for thunks like `vtordisp` or functions without signatures) [reccmp/ghidra/importer/function_importer.py:78-115]().

### Signature Application Logic
For a full import, the following attributes are synchronized:
*   **Return Type**: Converted via `PdbTypeImporter` [reccmp/ghidra/importer/function_importer.py:138-140]().
*   **Calling Convention**: Mapped from PDB strings (e.g., "ThisCall") to Ghidra names (e.g., "__thiscall") [reccmp/ghidra/importer/pdb_extraction.py:59-64]().
*   **Arguments**: Each argument in the `arglist` is converted to a `ParameterImpl` [reccmp/ghidra/importer/function_importer.py:148-155]().
*   **This-Pointer Adjustment**: Handles `this_adjust` values found in `LF_MFUNCTION` leaves for complex class hierarchies [reccmp/ghidra/importer/pdb_extraction.py:33-41]().

### Name Substitutions
The importer supports regex-based name substitutions defined in the project configuration (`CompiledRegexReplacements`). This allows renaming mangled or internal names to cleaner representations during the import process [reccmp/ghidra/importer/function_importer.py:67-74]().

Sources: [reccmp/ghidra/importer/function_importer.py:46-155](), [reccmp/ghidra/importer/pdb_extraction.py:33-124]()

## Globals and Vtable Importers

### Globals Importer
The global variable import process iterates through variables identified in the comparison session, performing address resolution, clearing conflicting entries, applying the PDB-derived `DataType`, and setting user-defined labels using decorated or friendly names.

### Vtable Importer
The vtable importer applies vtable structures to the binary using `VTABLE` annotations and PDB symbol information to define the function pointer arrays that constitute C++ virtual function tables.

Sources: [reccmp/ghidra/importer/globals_importer.py:22-74](), [reccmp/ghidra/importer/importer.py:97-106]()

## Statistics and Error Tracking

The `Statistics` class provides a centralized error tracking system. It distinguishes between expected mismatches (e.g., types not yet in the Ghidra database) and unexpected runtime exceptions.

| Metric | Description |
| :--- | :--- |
| `functions_changed` | Total number of functions successfully updated in Ghidra. |
| `successes` | Total count of successful import operations (types, globals, etc.). |
| `known_missing_types` | A dictionary tracking types that failed to import because they were missing in Ghidra, with occurrence counts. |
| `known_missing_namespaces` | Tracks missing class namespaces that prevented function or type placement. |

The failure tracking mechanism ensures that redundant errors (like the same missing type being referenced repeatedly) only log a full stack trace once, keeping the import log readable.

**Import System Architecture**
```mermaid
graph LR
    subgraph "Ghidra Script Space"
        Script["import_functions_and_types_from_pdb.py"]
    end

    subgraph "Importer Logic (Code Entity Space)"
        Core["import_target_into_ghidra()"]
        Stats["Statistics"]
        TypeImp["PdbTypeImporter"]
        FuncImp["PdbFunctionImporter"]
        GlobImp["import_global_into_ghidra()"]
    end

    subgraph "Data Sources"
        Compare["Compare"]
        Extraction["PdbFunctionExtractor"]
    end

    Script --> Core
    Core --> Extraction
    Core --> TypeImp
    Core --> FuncImp
    Core --> GlobImp
    Core --> Stats
    Extraction --> Compare
```
Sources: [reccmp/ghidra/importer/importer.py:157-171](), [reccmp/ghidra/importer/statistics.py:12-41](), [reccmp/ghidra/scripts/import_functions_and_types_from_pdb.py:179-185]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/assets/components/listingTable.js](reccmp/assets/components/listingTable.js)
- [reccmp/assets/template.html](reccmp/assets/template.html)
- [webui/e2e/columnHeader.spec.js](webui/e2e/columnHeader.spec.js)
- [webui/e2e/diffRows.spec.js](webui/e2e/diffRows.spec.js)
- [webui/e2e/entityTable.spec.js](webui/e2e/entityTable.spec.js)
- [webui/e2e/searchBar.spec.js](webui/e2e/searchBar.spec.js)
- [webui/e2e/tableOption.spec.js](webui/e2e/tableOption.spec.js)
- [webui/package-lock.json](webui/package-lock.json)
- [webui/package.json](webui/package.json)
- [webui/testdata.json](webui/testdata.json)

</details>



The Web UI is an interactive, standalone HTML report viewer that allows users to explore decompilation progress, search for specific functions, and view assembly diffs. It is designed to be portable, functioning as a single HTML file that can be shared or hosted without a complex backend, utilizing an embedded JSON data payload and packed vanilla JavaScript assets [reccmp/assets/template.html:268-271]().

## System Architecture

The Web UI is built using a custom vanilla JavaScript component system and lightweight web components. Rather than relying on a heavy frontend framework, it uses standard DOM APIs and a centralized state management pattern.

### Report Generation Workflow
The process of generating the Web UI involves serializing comparison data into a JSON report and embedding it into an HTML template along with bundled JavaScript assets [reccmp/assets/template.html:268-271]().

1.  **Data Ingestion**: Comparison metrics and raw diff records are collated and serialized into a status report format.
2.  **Asset Bundling**: The `reccmp-pack` system processes JavaScript assets (such as `ListingTable` in `[reccmp/assets/components/listingTable.js:1-230]()`), stripping modules to ensure compatibility with standalone execution.
3.  **Template Rendering**: The final HTML report injects the serialized JSON data into `window.global_reccmp_report` [reccmp/assets/template.html:268-270]() and mounts the packed application scripts [reccmp/assets/template.html:271]().

### Component Assembly
The UI is composed of specialized custom elements and helper functions that react to state updates:

| Component / File | Responsibility |
| :--- | :--- |
| `ListingTable` (`[reccmp/assets/components/listingTable.js:152-202]()`) | Renders the main sortable table of compared functions and entities. |
| `template.html` (`[reccmp/assets/template.html:1-304]()`) | Provides the core HTML shell, CSS styling rules, and layout containers. |
| `testdata.json` (`[webui/testdata.json:1-209]()`) | Static fixture data used for testing UI rendering and interactions. |

**Web UI Data & Component Flow**
```mermaid
graph TD
    subgraph "Python / Build Space"
        R["ReccmpStatusReport"] --> S["Serialization Engine"]
        JS["JavaScript Assets\nreccmp/assets/components/listingTable.js"] --> P["reccmp-pack"]
        S --> H["write_html_report()\nreccmp/assets/template.html"]
        P --> H
    end

    subgraph "Browser Space (Code Entity Space)"
        H -->|"window.global_reccmp_report"| G["Global State Container"]
        G -->|"Entity Data"| LT["ListingTable\nclass ListingTable"]
        LT -->|"DOM Updates"| TR["HTMLTableRowElement\ncreateFuncRow()"]
        SB["Search & Filter Inputs"] -->|"Custom Events"| LT
    end
```
Sources: [reccmp/assets/template.html:1-304](), [reccmp/assets/components/listingTable.js:1-230]()

## JavaScript Component Architecture

The frontend follows a provider/state/events pattern where components communicate via custom DOM events. Code modularity is maintained during development using ES6 imports, which are subsequently bundled via `reccmp-pack` for standalone distribution.

For details, see [JavaScript Component Architecture](#10.1).

## End-to-End Testing with Playwright

The Web UI includes a comprehensive end-to-end (e2e) test suite located in the `webui/` directory [webui/package.json:1-17](). It uses **Playwright** to verify UI interactions, filtering options, search boxes, and diff expansions across multiple spec files:
*   `diffRows.spec.js`: Verifies expanding and collapsing function diff rows and stub messaging [webui/e2e/diffRows.spec.js:1-157]().
*   `searchBar.spec.js`: Tests filtering by name, address, and assembly content [webui/e2e/searchBar.spec.js:1-103]().
*   `tableOption.spec.js`: Tests table display options like hiding 100% matches or stubs [webui/e2e/tableOption.spec.js:1-91]().
*   `columnHeader.spec.js`: Validates column sorting inversion and indicators [webui/e2e/columnHeader.spec.js:1-71]().
*   `entityTable.spec.js`: Checks proper escaping of HTML characters in function names [webui/e2e/entityTable.spec.js:1-20]().

**Testing Pipeline**
```mermaid
graph LR
    TD["testdata.json\nwebui/testdata.json"] --> PW["Playwright Test Runner\nwebui/package.json"]
    PW --> S1["diffRows.spec.js"]
    PW --> S2["searchBar.spec.js"]
    PW --> S3["tableOption.spec.js"]
    PW --> S4["columnHeader.spec.js"]
    PW --> S5["entityTable.spec.js"]
```
Sources: [webui/package.json:1-17](), [webui/testdata.json:1-209](), [webui/e2e/diffRows.spec.js:1-157](), [webui/e2e/searchBar.spec.js:1-103](), [webui/e2e/tableOption.spec.js:1-91](), [webui/e2e/columnHeader.spec.js:1-71](), [webui/e2e/entityTable.spec.js:1-20]()

For details, see [End-to-End Testing with Playwright](#10.2).

---

# Page: JavaScript Component Architecture

# JavaScript Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/assets/__init__.py](reccmp/assets/__init__.py)
- [reccmp/assets/cmake/reccmp.cmake](reccmp/assets/cmake/reccmp.cmake)
- [reccmp/assets/components/clickToCopy.js](reccmp/assets/components/clickToCopy.js)
- [reccmp/assets/components/hidePerfect.js](reccmp/assets/components/hidePerfect.js)
- [reccmp/assets/components/hideStub.js](reccmp/assets/components/hideStub.js)
- [reccmp/assets/components/nextPageButton.js](reccmp/assets/components/nextPageButton.js)
- [reccmp/assets/components/pageNumberOf.js](reccmp/assets/components/pageNumberOf.js)
- [reccmp/assets/components/pageSelect.js](reccmp/assets/components/pageSelect.js)
- [reccmp/assets/components/prevPageButton.js](reccmp/assets/components/prevPageButton.js)
- [reccmp/assets/components/resultCount.js](reccmp/assets/components/resultCount.js)
- [reccmp/assets/components/searchOptions.js](reccmp/assets/components/searchOptions.js)
- [reccmp/assets/components/showRecomp.js](reccmp/assets/components/showRecomp.js)
- [reccmp/assets/globals.js](reccmp/assets/globals.js)
- [reccmp/assets/main.js](reccmp/assets/main.js)
- [reccmp/assets/template.svg](reccmp/assets/template.svg)
- [webui/e2e/metadata.spec.js](webui/e2e/metadata.spec.js)

</details>



The `reccmp` interactive HTML report is built using a custom vanilla JavaScript component architecture. It employs a unidirectional data flow pattern (Provider/State/Events) to manage the display of comparison results, search filtering, and pagination without external framework dependencies.

Sources: [reccmp/assets/main.js:1-36](), [reccmp/assets/globals.js:1-36]()

## The reccmp-pack Bundling System

To ensure the HTML report remains a standalone file that functions via the `file:///` protocol, `reccmp` uses a custom bundling system called `reccmp-pack`. This system strips ES6 `import` and `export` statements, which are not supported in local file contexts without a web server.

### Implementation Details
The bundling logic is located in `reccmp/utils.py`. It processes JavaScript assets by extracting code between specific markers:
- `// reccmp-pack-begin`
- `// reccmp-pack-end`

The `write_html_report` function concatenates these files in a specific dependency order to ensure that globals and base classes are defined before the components that use them.

### File Processing Workflow
1. **Read**: `read_js_file` opens a source `.js` file from the assets directory.
2. **Filter**: `reccmp_pack_generator` yields only the lines within the "pack" markers.
3. **Assemble**: The scripts are injected into the HTML template using the `pystache` renderer.

Sources: [reccmp/assets/globals.js:8-34](), [reccmp/assets/main.js:17-36]()

## Provider, State, and Events Pattern

The Web UI follows a "Source of Truth" pattern where a central provider manages the application state and broadcasts updates to registered components.

### Code Entity Association

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Central State** | `ReccmpState` | `reccmp/assets/state.js` |
| **Data Provider** | `ReccmpProvider` | `reccmp/assets/provider.js` |
| **Registration Event** | `ReccmpRegisterEvent` | `reccmp/assets/events.js` |
| **Global Data Access** | `getDataByAddr` | `reccmp/assets/globals.js` |

### Data Flow Diagram

The following diagram illustrates how a state change propagates through the system.

```mermaid
graph TD
    subgraph "Component Space"
        A["HidePerfect Component"] -- "dispatchEvent(CustomEvent)" --> B["ReccmpProvider"]
    end

    subgraph "State Management"
        B -- "update state" --> C["ReccmpState"]
        C -- "re-filter/re-paginate" --> B
    end

    subgraph "Broadcast"
        B -- "callback(state)" --> D["ListingTable"]
        B -- "callback(state)" --> E["ResultCount"]
        B -- "callback(state)" --> F["NextPageButton"]
    end
    
    B["ReccmpProvider"]
    C["ReccmpState"]
    D["ListingTable"]
    E["ResultCount"]
    F["NextPageButton"]
```
Sources: [reccmp/assets/components/nextPageButton.js:6-26](), [reccmp/assets/components/searchOptions.js:6-32]()

## Key Components

The UI is composed of several Web Components (Custom Elements) defined in `main.js` [reccmp/assets/main.js:21-35]().

### Listing and Navigation
- **`listing-table`**: The primary display for comparison rows [reccmp/assets/main.js:23]().
- **`search-bar`**: Provides text-based filtering for function names or addresses [reccmp/assets/main.js:26]().
- **`page-select`**: Dropdown component enabling direct jumps to specific pagination slices [reccmp/assets/components/pageSelect.js:58-97]().
- **`next-page-button` / `prev-page-button`**: Manage forward and backward pagination triggers [reccmp/assets/components/nextPageButton.js:6-26](), [reccmp/assets/components/prevPageButton.js:6-26]().
- **`page-number-of`**: Renders text indicating current page indices [reccmp/assets/components/pageNumberOf.js:6-15]().
- **`result-count`**: Displays total matching entity counts [reccmp/assets/components/resultCount.js:6-15]().

### Display Options
- **`search-options`**: Radio buttons for switching filter modes (Name/address, Asm output, Asm diffs only) [reccmp/assets/components/searchOptions.js:6-32]().
- **`hide-stub`**: Toggles visibility of functions marked as stubs [reccmp/assets/components/hideStub.js:6-25]().
- **`show-recomp`**: Toggles the display of the recompiled address column [reccmp/assets/components/showRecomp.js:6-25]().

### Interaction Helpers
- **`click-to-copy`**: A utility component that copies text content to the clipboard [reccmp/assets/main.js:22]().
- **`diff-display` / `diff-display-options`**: Responsible for rendering assembly diffs and configuration options [reccmp/assets/main.js:24-25]().

Sources: [reccmp/assets/main.js:21-35](), [reccmp/assets/components/pageSelect.js:58-97](), [reccmp/assets/components/searchOptions.js:6-32]()

## Global Data and Metadata

The HTML report includes a large JSON object containing the comparison results. This is handled by `globals.js`.

- **`global_reccmp_report`**: The raw JSON object injected into the HTML window properties [reccmp/assets/globals.js:4-13]().
- **`dataDict`**: A dictionary created at runtime mapping original addresses to their entity data for O(1) lookups [reccmp/assets/globals.js:16-24]().
- **`getDataByAddr(addr)`**: A helper function used by components to retrieve specific comparison details [reccmp/assets/globals.js:30-32]().

### Metadata Validation
The report's metadata includes the filename and timestamp. The Web UI uses this to set the document title [reccmp/assets/main.js:18-20]().

```mermaid
graph LR
    subgraph "HTML Template"
        JSON["window.global_reccmp_report"]
    end

    subgraph "globals.js"
        DICT["dataDict"]
        JSON -- "Object.fromEntries" --> DICT
    end

    subgraph "Components"
        LT["ListingTable"] -- "getDataByAddr" --> DICT
        DD["DiffDisplay"] -- "getDataByAddr" --> DICT
    end
```
Sources: [reccmp/assets/globals.js:1-36](), [reccmp/assets/main.js:18-20]()

---

# Page: End-to-End Testing with Playwright

# End-to-End Testing with Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/assets/components/listingTable.js](reccmp/assets/components/listingTable.js)
- [reccmp/assets/template.html](reccmp/assets/template.html)
- [webui/.gitignore](webui/.gitignore)
- [webui/README.md](webui/README.md)
- [webui/biome.json](webui/biome.json)
- [webui/e2e/clipboard.spec.js](webui/e2e/clipboard.spec.js)
- [webui/e2e/columnHeader.spec.js](webui/e2e/columnHeader.spec.js)
- [webui/e2e/diffDisplay.spec.js](webui/e2e/diffDisplay.spec.js)
- [webui/e2e/diffRows.spec.js](webui/e2e/diffRows.spec.js)
- [webui/e2e/entityTable.spec.js](webui/e2e/entityTable.spec.js)
- [webui/e2e/issue99.spec.js](webui/e2e/issue99.spec.js)
- [webui/e2e/pagination.spec.js](webui/e2e/pagination.spec.js)
- [webui/e2e/searchBar.spec.js](webui/e2e/searchBar.spec.js)
- [webui/e2e/tableOption.spec.js](webui/e2e/tableOption.spec.js)
- [webui/playwright.config.js](webui/playwright.config.js)
- [webui/testdata.json](webui/testdata.json)

</details>



The `reccmp` project utilizes **Playwright** to ensure the functional integrity of its interactive Web UI. These end-to-end (e2e) tests verify that the HTML reports generated by `reccmp-aggregate` correctly handle searching, filtering, pagination, and assembly diff visualization. The test suite operates against a pre-generated `index.html` created from a static `webui/testdata.json` file to ensure reproducibility.

Sources: [webui/testdata.json:1-10](), [reccmp/assets/template.html:268-272]()

## Test Environment Setup

The e2e testing infrastructure is located in the `webui/` directory. It uses `npm` for dependency management and Playwright for browser automation.

### Installation and Preparation

To run the tests, you must install the Node.js dependencies and the necessary browser binaries:

1.  **Install Dependencies**: Run `npm install` within the `webui/` directory to install `@playwright/test` and associated dependencies [webui/.gitignore:1-9]().
2.  **Install Browsers**: Run `npx playwright install` to download the required Chromium, Firefox, or WebKit browser binaries.
3.  **Generate Test Data**: The tests require an `index.html` file in the `webui/` root, which is produced by embedding `webui/testdata.json` into `reccmp/assets/template.html` [reccmp/assets/template.html:268-270]().

### Data Flow Diagram: Test Preparation
This diagram maps out how static test data transforms into a testable web page using Playwright.

```mermaid
graph TD
    subgraph "Data_Preparation_Space"
        A["testdata.json"] -- "Input" --> B["reccmp-aggregate"]
        C["template.html"] -- "Template" --> B
        D["listingTable.js"] -- "Components" --> B
    end

    subgraph "Execution_Space"
        B -- "Generates" --> E["index.html"]
        F["Playwright_Runner"] -- "Navigates_to" --> E
        G["diffRows.spec.js"] -- "Instructs" --> F
    end
```
Sources: [webui/testdata.json:1-10](), [reccmp/assets/template.html:268-270](), [webui/e2e/diffRows.spec.js:1-6]()

## Execution Commands

The suite can be executed via `npm` scripts defined in the package configuration:

| Command | Action |
| :--- | :--- |
| `npm run e2e` | Runs all Playwright tests in headless mode. |
| `npm run e2e-ui` | Opens the Playwright UI for interactive debugging. |
| `npm run lint` | Runs Biome to check formatting in `e2e/` and `reccmp/assets/`. |

Sources: [webui/.gitignore:1-9]()

## Test Suite Coverage

The test suite is organized into specialized spec files, each targeting a specific component of the Web UI rendering and event-handling state machine.

### Component to Code Entity Mapping
This diagram bridges the test specifications to the specific UI classes and functions implemented in the asset layer.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        LT["ListingTable"]
        CDR["createDiffRow"]
        CFR["createFuncRow"]
    end

    subgraph "Test_Spec_Space"
        T1["searchBar.spec.js"]
        T2["entityTable.spec.js"]
        T3["diffRows.spec.js"]
        T4["columnHeader.spec.js"]
    end

    T2 -.-> CFR
    T3 -.-> CDR
    T4 -.-> LT
```
Sources: [reccmp/assets/components/listingTable.js:40-105](), [reccmp/assets/components/listingTable.js:152-202](), [webui/e2e/searchBar.spec.js:7-10](), [webui/e2e/diffRows.spec.js:7-10]()

### Spec File Descriptions

*   **`searchBar.spec.js`**: Verifies filtering logic. It tests searching by function name [webui/e2e/searchBar.spec.js:8-34](), original address [webui/e2e/searchBar.spec.js:36-50](), and ensures that switching filter types (e.g., from "Name" to "Asm output") correctly triggers a re-filter and updates placeholder text [webui/e2e/searchBar.spec.js:52-103]().
*   **`diffRows.spec.js`**: Covers the interaction for expanding and collapsing function diffs. It checks that clicking a name toggles the `tr[data-diff]` element [webui/e2e/diffRows.spec.js:8-22](), validates "no diff" messages for 100% matches or stubs [webui/e2e/diffRows.spec.js:24-66](), and confirms persistence across entity filtering [webui/e2e/diffRows.spec.js:102-118]().
*   **`diffDisplay.spec.js`**: Tests assembly diff viewing options, checking starting values for diff categories (inserts, deletes, replacements) [webui/e2e/diffDisplay.spec.js:29-46]() and address display mode radio buttons (None, Original, Both) [webui/e2e/diffDisplay.spec.js:48-65]().
*   **`tableOption.spec.js`**: Validates global UI toggle switches, such as "Hide 100%" [webui/e2e/tableOption.spec.js:8-29](), "Hide stubs" [webui/e2e/tableOption.spec.js:31-52](), and "Show recomp" (which toggles the visibility of the recompiled address column) [webui/e2e/tableOption.spec.js:54-90]().
*   **`columnHeader.spec.js`**: Tests table sorting via `ListingTable` headers. It ensures clicking headers inverts sort order [webui/e2e/columnHeader.spec.js:8-28](), retains sort column state [webui/e2e/columnHeader.spec.js:30-54](), and updates sort indicator triangles (▲/▼) [webui/e2e/columnHeader.spec.js:56-70]().
*   **`pagination.spec.js`**: Verifies pagination behaviors, page counts [webui/e2e/pagination.spec.js:24-33](), disabling navigation buttons at page limits [webui/e2e/pagination.spec.js:35-53](), and dynamic resetting when filtering reduces the result count [webui/e2e/pagination.spec.js:74-110]().
*   **`entityTable.spec.js`**: Confirms proper handling of HTML-escaped characters in entity names (such as `<`, `>`, and `&`) [webui/e2e/entityTable.spec.js:7-14]() and effective match markers (`100.00%*`) [webui/e2e/entityTable.spec.js:16-20]().
*   **`issue99.spec.js`**: Regression testing ensuring that filter radio buttons and option checkboxes reset to defaults upon a page reload [webui/e2e/issue99.spec.js:7-46]().

Sources: [webui/e2e/searchBar.spec.js:1-103](), [webui/e2e/diffRows.spec.js:1-157](), [webui/e2e/diffDisplay.spec.js:1-112](), [webui/e2e/tableOption.spec.js:1-91](), [webui/e2e/columnHeader.spec.js:1-71](), [webui/e2e/pagination.spec.js:1-110](), [webui/e2e/entityTable.spec.js:1-20](), [webui/e2e/issue99.spec.js:1-46]()

## Data Integration

The Web UI report embeds comparison data directly into the HTML via `window.global_reccmp_report` [reccmp/assets/template.html:268-270](). The DOM elements rendered by components like `ListingTable` [reccmp/assets/components/listingTable.js:152-202]() are then queried directly by Playwright selectors in the test specs.

Sources: [reccmp/assets/template.html:268-272](), [reccmp/assets/components/listingTable.js:152-202]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/install.yml](.github/workflows/install.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [reccmp/ghidra/importer/ghidra_helper.py](reccmp/ghidra/importer/ghidra_helper.py)
- [reccmp/ghidra/importer/importer.py](reccmp/ghidra/importer/importer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/ghidra_integration_test_setup.py](tests/ghidra_integration_test_setup.py)
- [tests/helpers.py](tests/helpers.py)

</details>



The **Testing Infrastructure** for `reccmp` ensures the reliability of binary parsing, symbol ingestion, and assembly comparison across multiple platforms and Python versions. It combines standard unit testing, specialized integration tests involving Ghidra and real-world binaries, and an automated CI/CD pipeline.

### Testing Overview

The test suite is built on `pytest` [tests/conftest.py:4](), covering low-level instruction sanitization, PE/NE binary loading [tests/conftest.py:95](), and high-level Ghidra integration workflows [tests/ghidra_integration_test_setup.py:46]().

#### Core Test Components
*   **Unit Tests**: Focused on individual modules like `DecompParser`, `PEImage`, and instruction sanitization.
*   **Integration Tests**: Use real binaries (e.g., `LEGO1.DLL`, `SKI.EXE`) to verify end-to-end workflows via `bin_loader` [tests/conftest.py:54]().
*   **Ghidra Integration Tests**: Utilize `HeadlessPyGhidraLauncher` to launch headless Ghidra instances and verify symbol/type importation via `GhidraTypeTestHelper` and `GhidraFunctionTestHelper` [tests/ghidra_integration_test_setup.py:62,149,171]().
*   **Playwright E2E Tests**: Verify the interactive HTML reports rendered by `reccmp-aggregate` [.github/workflows/playwright.yml:26,45]().

#### Test Execution Flow
The following diagram illustrates how `pytest` interacts with custom fixtures and external binaries during a test run.

**Test System Interaction**
```mermaid
graph TD
    subgraph "PytestEnvironment"
        PY["pytest"]
        CFG["tests/conftest.py"]
        BIN_L["fixture_loader"]
        GH_L["fixture_ghidra_loader"]
    end

    subgraph "ExternalDependencies"
        GH["GhidraHeadless"]
        BF["binfiles"]
    end

    subgraph "TestHelpers"
        GTH["GhidraTypeTestHelper"]
        GFH["GhidraFunctionTestHelper"]
    end

    PY --> CFG
    CFG --> BIN_L
    CFG --> GH_L
    BIN_L -.-> BF
    GH_L -.-> GH
    GH_L --> GTH
    GH_L --> GFH
```
Sources: [tests/conftest.py:33-110](), [tests/ghidra_integration_test_setup.py:149-186]()

---

### Unit Tests and Test Helpers

The unit testing infrastructure relies on custom fixtures and mock objects to simulate binary data, PDB structures, and Ghidra environment states.

*   **Binary Loading and Hashing**: The `bin_loader` fixture in `tests/conftest.py` manages discovery and SHA-256 validation (`check_hash`) for sample binaries [tests/conftest.py:48-85]().
*   **Ghidra Program Fixtures**: The `ghidra_program` and `ghidra` fixtures handle headless initialization, database caching in pytest cache directories, and transaction rollbacks (`transaction.abort()`) to isolate tests [tests/conftest.py:112-151](), [tests/ghidra_integration_test_setup.py:46-147]().
*   **Test Helpers**: `GhidraTypeTestHelper` and `GhidraFunctionTestHelper` supply wrapped parser and compare instances for injecting types and altering function definitions [tests/ghidra_integration_test_setup.py:149-186]().

For details, see [Unit Tests and Test Helpers](#11.1).

Sources: [tests/conftest.py:33-164](), [tests/ghidra_integration_test_setup.py:46-186]()

---

### CI/CD Workflows

The project uses GitHub Actions workflows to enforce code formatting, run linters, and verify cross-platform test coverage.

| Workflow | Tools / Actions | Purpose |
| :--- | :--- | :--- |
| **Format** | `black`, `pylint`, `mypy`, `codespell`, `Biome` | Static analysis, linting, and type-checking for Python and JS [.github/workflows/format.yml:23-70]() |
| **Test** | `pytest`, `actions/cache` | Runs unit tests across Windows/Linux on Python 3.10–3.14 [.github/workflows/unittest.yml:10-47]() |
| **Binfiles** | `binfiles.yml` | Prepares and caches sample binaries for downstream test jobs [.github/workflows/unittest.yml:6-8]() |
| **Playwright** | `Playwright`, `reccmp-aggregate` | Executes end-to-end UI verification against generated HTML reports [.github/workflows/playwright.yml:26-45]() |

#### Workflow Relationship
```mermaid
graph LR
    subgraph "Validation"
        F[".github/workflows/format.yml"]
    end

    subgraph "TestingPipeline"
        B[".github/workflows/binfiles.yml"]
        U[".github/workflows/unittest.yml"]
        P[".github/workflows/playwright.yml"]
    end

    B --> U
    B --> P
    F -.-> U
```
Sources: [.github/workflows/format.yml:1-70](), [.github/workflows/unittest.yml:1-47](), [.github/workflows/playwright.yml:1-52]()

For details, see [CI/CD Workflows](#11.2).

---

### Dependencies

Testing and code quality checks rely on dedicated dependencies alongside the main package requirements.

*   **Format & Lint Tools**: `black`, `pylint`, `mypy`, `codespell` executed in `.github/workflows/format.yml` [.github/workflows/format.yml:23-48]().
*   **Python Range**: Python versions `3.10` through `3.14` are targeted in test matrices [.github/workflows/unittest.yml:18]().
*   **Node.js Tools**: `npm` dependencies, Biome, and Playwright browsers are used for Web UI and E2E validation [.github/workflows/format.yml:57-65](), [.github/workflows/playwright.yml:28-40]().

Sources: [.github/workflows/format.yml:13-65](), [.github/workflows/unittest.yml:15-22](), [.github/workflows/playwright.yml:15-40]()

---

# Page: Unit Tests and Test Helpers

# Unit Tests and Test Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/ghidra/importer/ghidra_helper.py](reccmp/ghidra/importer/ghidra_helper.py)
- [reccmp/ghidra/importer/importer.py](reccmp/ghidra/importer/importer.py)
- [tests/binfiles_test_setup.py](tests/binfiles_test_setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/constants.py](tests/constants.py)
- [tests/ghidra_helpers.py](tests/ghidra_helpers.py)
- [tests/ghidra_integration_test_setup.py](tests/ghidra_integration_test_setup.py)
- [tests/helpers.py](tests/helpers.py)
- [tests/mock_types_db.py](tests/mock_types_db.py)
- [tests/raw_image.py](tests/raw_image.py)
- [tests/test_image_raw.py](tests/test_image_raw.py)
- [tests/test_project_detect.py](tests/test_project_detect.py)

</details>



The `reccmp` testing infrastructure validates binary parsing, symbol ingestion, type systems, and comparison logic across multiple platforms and architectures. The suite includes standard unit tests for core logic and integration tests that utilize real-world binary samples and Ghidra environments.

Sources: [tests/conftest.py:1-164]()

## Test Suite Organization

The test suite is located in the `tests/` directory and is managed by `pytest`. It is configured to handle different levels of testing based on available dependencies, such as Ghidra or specific game binaries.

### Key Configuration and Options
The suite uses custom CLI flags defined in `tests/conftest.py` to control the execution of resource-heavy or environment-specific tests:
*   `--binfiles`: Specifies the path to a directory containing sample binaries [tests/conftest.py:35-35]().
*   `--require-binfiles`: Forces tests to fail if the sample binaries are missing [tests/conftest.py:37-40]().
*   `--require-ghidra`: Forces tests to fail if the Ghidra environment cannot be initialized [tests/conftest.py:42-45]().

Sources: [tests/conftest.py:29-47]()

## Test Helpers and Fixtures

The codebase provides several helper classes and fixtures to mock complex binary structures and facilitate testing of the comparison engine and type database.

### Binary Image Mocking (`RawImage`)
The `RawImage` class (defined in `tests/raw_image.py`) allows for the creation of minimal binary images in memory. This is used to test the `Image` abstraction's ability to read strings, widechars, and handle BSS (uninitialized) regions without needing a physical file on disk [tests/raw_image.py:1-49](), [tests/test_image_raw.py:1-10]().

| Feature | Description |
| :--- | :--- |
| `from_memory(data, bss)` | Creates an image from bytes with optional uninitialized trailing space [tests/raw_image.py:25-42](). |
| `seek(vaddr)` | Validates virtual addresses and returns a memoryview slice and remaining size [tests/raw_image.py:44-49](). |
| `read(addr, size)` | Simulates reading bytes from a virtual address [tests/test_image_raw.py:39-41](). |
| `read_string(addr)` | Tests null-terminator detection in simulated memory [tests/test_image_raw.py:44-45](). |
| `read_widechar(addr)` | Validates UTF-16 LE/BE string extraction [tests/test_image_raw.py:117-130](). |

Sources: [tests/raw_image.py:1-49](), [tests/test_image_raw.py:1-196]()

### Type Database Mocking (`MockTypesDb`)
The `MockTypesDb` class (defined in `tests/mock_types_db.py`) subclasses `CvdumpTypesParser` to provide substitute return values for type lookups (`get()`), bypassing the need to parse raw cvdump text or build dictionary structures manually [tests/mock_types_db.py:9-30]().

Sources: [tests/mock_types_db.py:1-30]()

### Ghidra Integration Setup
For tests involving Ghidra, `reccmp` uses `pyghidra` to launch a headless instance. The `ghidra_integration_test_program` fixture manages the creation of a temporary Ghidra project and the ingestion of `ISLE.EXE` for analysis [tests/ghidra_integration_test_setup.py:46-72]().

*   **`GhidraTypeTestHelper`**: Facilitates testing the `PdbTypeImporter` by loading `cvdump` type sections into a mock `Compare` object and then into Ghidra [tests/ghidra_integration_test_setup.py:149-169]().
*   **`GhidraFunctionTestHelper`**: Provides methods to overwrite specific functions in the Ghidra database with test data to verify signature and label application [tests/ghidra_integration_test_setup.py:171-188]().

Sources: [tests/ghidra_integration_test_setup.py:46-188]()

## Binfiles Integration Setup

Integration tests run against real binaries to ensure the parsers and comparison logic work on actual production data.

### Sample Binaries
The project defines specific binaries for testing in `tests/binfiles_test_setup.py`:
*   `LEGO1.DLL`: v1.1 English (September version) [tests/binfiles_test_setup.py:10-11]().
*   `SKI.EXE`: SkiFree 1.0 [tests/binfiles_test_setup.py:13-14]().
*   `ISLE.EXE`: v1.1 English (September version) [tests/binfiles_test_setup.py:16-17]().

### Verification and Loading
The `bin_loader` fixture verifies the integrity of these files using SHA-256 hashes defined in `tests/constants.py` [tests/conftest.py:66-75](), [tests/constants.py:1-3]().

### Data Flow: Binfile Loading
The following diagram illustrates how sample binaries are requested by tests and validated through the fixture system.

**Fixture Resolution for Binaries**
```mermaid
graph TD
    subgraph "Pytest Context"
        A["pytest --binfiles=path/"] --> B["fixture: bin_loader"]
        B --> C["TestBinfile (LEGO1/SKI/ISLE)"]
    end

    subgraph "Validation Logic"
        C --> D["check_hash()"]
        D -- "Match" --> E["detect_image()"]
        D -- "Mismatch" --> F["pytest.fail()"]
    end

    subgraph "Image Objects"
        E -- "PE Header" --> G["PEImage (fixture: binfile)"]
        E -- "NE Header" --> H["NEImage (fixture: skifree)"]
    end

    G --> I["Integration Tests"]
    H --> I
```

Sources: [tests/binfiles_test_setup.py:1-17](), [tests/conftest.py:48-110](), [tests/constants.py:1-3]()

## System-to-Code Entity Mapping

The testing infrastructure bridges high-level requirements to specific code entities across the codebase.

### Entity Mapping: Comparison and Ghidra
This diagram maps the conceptual testing of Ghidra imports and raw memory emulation to the classes and fixtures used.

**Ghidra Test Entity Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Test Type Import"
        "Test Function Labels"
        "Mock Binary"
        "Mock Types DB"
    end

    subgraph "Code Entity Space"
        "Test Type Import" --- TTH["GhidraTypeTestHelper"]
        "Test Function Labels" --- FTH["GhidraFunctionTestHelper"]
        "Mock Binary" --- RI["RawImage"]
        "Mock Types DB" --- MTD["MockTypesDb"]
        
        TTH --> PI["PdbTypeImporter"]
        FTH --> API["FlatProgramAPI"]
        RI --> IMG["Image (Abstraction)"]
        MTD --> CTP["CvdumpTypesParser"]
    end
```

Sources: [tests/ghidra_integration_test_setup.py:149-188](), [tests/raw_image.py:12-49](), [tests/mock_types_db.py:9-30]()

### Entity Mapping: Project Detection
The `reccmp-project` utility is tested via `detect_project`, which validates the configuration system.

**Project Detection Test Map**
```mermaid
graph LR
    subgraph "CLI Action"
        "reccmp-project detect"
    end

    subgraph "Test Entity"
        "reccmp-project detect" --- DT["test_project_detect.py"]
        DT --- DP["detect_project()"]
        DP --- BF["BuildFile (reccmp-build.yml)"]
        DP --- UF["UserFile (reccmp-user.yml)"]
        DP --- PF["ProjectFile (reccmp-project.yml)"]
    end
```

Sources: [tests/test_project_detect.py:1-178]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/binfile-lego.yml](.github/workflows/binfile-lego.yml)
- [.github/workflows/binfile-ski.yml](.github/workflows/binfile-ski.yml)
- [.github/workflows/binfiles.yml](.github/workflows/binfiles.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/install.yml](.github/workflows/install.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.pylintrc](.pylintrc)
- [tests/binfiles/.gitignore](tests/binfiles/.gitignore)
- [tests/test_image_ne.py](tests/test_image_ne.py)

</details>



This page details the CI/CD infrastructure for `reccmp`, implemented via GitHub Actions workflows, linting configurations (`.pylintrc`), and Dependabot policy definitions. These mechanisms ensure cross-platform compatibility, static type safety, style enforcement, automated testing against real-world binaries, and PyPI releases.

Sources: `[.github/workflows/format.yml:1-70](), [.github/workflows/unittest.yml:1-47](), [.github/workflows/publish.yml:1-74]()`

## Static Analysis and Formatting

The `format.yml` workflow enforces coding standards across Python backend and JavaScript/TypeScript frontend components on every push and pull request.

### Python Formatting and Linting
- **Black**: Invoked via `black --check .` to verify Python code formatting `[.github/workflows/format.yml:23-26]()`.
- **Pylint**: Runs static analysis via `pylint reccmp tests` `[.github/workflows/format.yml:28-31]()`. Configured in `.pylintrc`, where the `ghidra` module is ignored to prevent false positives from missing native/Java-based stubs `[.pylintrc:66-66]()`.
- **Mypy**: Performs static type checking using `mypy ./reccmp ./tests` `[.github/workflows/format.yml:33-36]()`.
- **Codespell**: Detects typos, ignoring multiline comments marked with `# codespell:ignore-begin` and `--ignore-regex` for remote check-in comments, with a specific exception for `SEH` `[.github/workflows/format.yml:38-48]()`.

### JavaScript and TypeScript Linting
For frontend code inside `./webui`, the workflow runs `npm ci`, Biome linting (`npm run lint`), and TypeScript compilation (`npx tsc`) `[.github/workflows/format.yml:57-70]()`.

**Diagram: Static Analysis Pipeline (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "Workflow Pipeline"
        FY[".github/workflows/format.yml"]
    end

    subgraph "Code Entity Space"
        PY_LINT["pylint reccmp tests"]
        PY_FMT["black --check ."]
        PY_TYPE["mypy ./reccmp ./tests"]
        JS_LINT["npm run lint"]
        TS_CHK["npx tsc"]
    end

    FY --> PY_FMT
    FY --> PY_LINT
    FY --> PY_TYPE
    FY --> JS_LINT
    FY --> TS_CHK
```
Sources: `[.github/workflows/format.yml:1-70](), [.pylintrc:1-100]()`

---

## Unit Testing and Sample Binaries Management

The `unittest.yml` workflow runs unit tests across a matrix of Python versions (`3.10` through `3.14`) on Windows and Linux runners `[.github/workflows/unittest.yml:15-22]()`.

### Binfiles Workflow Coordination
Before running tests, `unittest.yml` depends on the `fetch-deps` job defined in `binfiles.yml` `[.github/workflows/unittest.yml:6-8]()`. This composite workflow orchestrates downloading and caching sample binaries:
- `binfile-lego.yml`: Downloads `CONFIG.EXE`, `ISLE.EXE`, and `LEGO1.DLL` from `legoisland.org` and verifies their SHA-256 sums `[.github/workflows/binfile-lego.yml:18-29]()`.
- `binfile-ski.yml`: Downloads `SKIFREE.ZIP` from `archive.org`, extracts `SKI.EXE`, and verifies its SHA-256 sum `[.github/workflows/binfile-ski.yml:18-26]()`.
- `binfiles.yml`: Merges caches and stores them under a unified `binfiles` cache key `[.github/workflows/binfiles.yml:15-40]()`.

Once restored, `pytest` is invoked with `--binfiles=binfiles --require-binfiles` `[.github/workflows/unittest.yml:44-47]()`.

**Diagram: Binary Dependency Resolution (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "Workflow Specification"
        BF[".github/workflows/binfiles.yml"]
        BL[".github/workflows/binfile-lego.yml"]
        BS[".github/workflows/binfile-ski.yml"]
        UT[".github/workflows/unittest.yml"]
    end

    subgraph "Code Entity Space"
        WGET_LEGO["wget CONFIG.EXE / ISLE.EXE / LEGO1.DLL"]
        WGET_SKI["wget SKIFREE.ZIP"]
        SHA_LEGO["sha256sum --check"]
        SHA_SKI["sha256sum --check"]
        PYTEST["pytest . --binfiles=binfiles --require-binfiles"]
    end

    BL --> WGET_LEGO --> SHA_LEGO
    BS --> WGET_SKI --> SHA_SKI
    BL --> BF
    BS --> BF
    BF --> UT --> PYTEST
```
Sources: `[.github/workflows/unittest.yml:1-47](), [.github/workflows/binfiles.yml:1-40](), [.github/workflows/binfile-lego.yml:1-29](), [.github/workflows/binfile-ski.yml:1-26]()`

---

## Release and Publication Workflow

The `publish.yml` workflow automates package building and PyPI distribution when a version tag matching `v*.*.*` is pushed `[.github/workflows/publish.yml:1-7]()`.

Jobs:
1. `build`: Sets up Python 3.14, installs `build`, runs `python -m build`, and uploads the resulting `./dist` artifacts `[.github/workflows/publish.yml:9-25]()`.
2. `publish`: Downloads artifacts and publishes them to PyPI using `pypa/gh-action-pypi-publish`, followed by creating a GitHub Release via `softprops/action-gh-release` `[.github/workflows/publish.yml:26-53]()`.
3. `rollback`: Triggers conditionally if `build` succeeds but `publish` fails, cleaning up the created GitHub Release and deleting the remote Git tag `[.github/workflows/publish.yml:54-74]()`.

Sources: `[.github/workflows/publish.yml:1-74]()`

---

## Web UI and Playwright Testing

The `playwright.yml` workflow validates the interactive HTML report viewer.

1. Installs the current package via `pip install .` `[.github/workflows/playwright.yml:17-20]()`.
2. Generates an HTML report using `reccmp-aggregate --samples ./testdata.json ./testdata.json --html ./index.html` `[.github/workflows/playwright.yml:22-26]()`.
3. Installs Node.js dependencies (`npm ci`) and Playwright browsers (`npx playwright install --with-deps`) `[.github/workflows/playwright.yml:28-41]()`.
4. Executes `npm run e2e` and uploads test artifacts on completion `[.github/workflows/playwright.yml:42-52]()`.

Sources: `[.github/workflows/playwright.yml:1-52]()`

---

## Dependency Management

Dependabot (`.github/dependabot.yml`) manages weekly version updates for `pip` and `github-actions` package ecosystems with a default cooldown period of 5 days for supply chain security protection, grouping non-major (`minor` and `patch`) update types `[.github/dependabot.yml:1-29]()`.

Sources: `[.github/dependabot.yml:1-29]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/annotations.md](docs/annotations.md)
- [docs/recommendations.md](docs/recommendations.md)
- [reccmp/compare/analyze.py](reccmp/compare/analyze.py)
- [reccmp/compare/core.py](reccmp/compare/core.py)
- [reccmp/compare/lines.py](reccmp/compare/lines.py)
- [reccmp/compare/mutate.py](reccmp/compare/mutate.py)
- [reccmp/compare/pinned_sequences.py](reccmp/compare/pinned_sequences.py)
- [reccmp/cvdump/type_leaves.py](reccmp/cvdump/type_leaves.py)
- [reccmp/cvdump/types.py](reccmp/cvdump/types.py)
- [reccmp/difflib.py](reccmp/difflib.py)
- [reccmp/ghidra/importer/statistics.py](reccmp/ghidra/importer/statistics.py)
- [reccmp/ghidra/importer/type_importer.py](reccmp/ghidra/importer/type_importer.py)
- [requirements.txt](requirements.txt)
- [tests/test_compare_mutate_match_array.py](tests/test_compare_mutate_match_array.py)
- [tests/test_cvdump_types.py](tests/test_cvdump_types.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `reccmp` toolchain.

## Core Concepts

### Annotation / Marker
A specialized C++ comment used to link source code entities (functions, variables, vtables) to their original virtual addresses in a target binary. These are parsed to establish the baseline for comparison [README.md:8-16]().
*   **FUNCTION**: A standard function implementation.
*   **STUB**: A function that exists in the source but should be skipped for assembly comparison.
*   **GLOBAL**: A global or static variable.
*   **VTABLE**: A virtual function table.
*   **SYNTHETIC**: A function generated by the compiler (e.g., default constructors) where the name is provided via a comment rather than a C++ signature [docs/annotations.md:124-126]().

Sources: [README.md:8-16](), [docs/annotations.md:124-126]()

### Entity
The fundamental unit of data in the comparison engine. Every symbol (from PDB, markers, or analysis) is represented as a `ReccmpEntity` [reccmp/compare/mutate.py:16-17](). Entities are categorized by `EntityType` (e.g., `FUNCTION`, `DATA`, `STRING`, `VTABLE`, `FLOAT`, `THUNK`) [reccmp/compare/analyze.py:13-13]().

Sources: [reccmp/compare/core.py:17-17](), [reccmp/compare/analyze.py:13-13]()

### EntityDb
The central SQLite-backed database used during the `Compare` run to store, match, and query entities from both the original and recompiled binaries [reccmp/compare/core.py:36-36](). It abstracts address spaces using `ImageId.ORIG` and `ImageId.RECOMP` [reccmp/compare/analyze.py:13-13]().

Sources: [reccmp/compare/core.py:36-36](), [reccmp/compare/analyze.py:13-13]()

### Effective Match
A state where the assembly of a recompiled function differs from the original, but the differences are functionally irrelevant (e.g., commutative operand swaps, register renaming, or different jump opcodes that result in the same logic). This is evaluated during comparison passes.

Sources: [README.md:68-72](), [reccmp/compare/pinned_sequences.py:7-13]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Cvdump** | A wrapper around `cvdump.exe` used to extract CodeView debug information from PDB files. | [reccmp/compare/core.py:19-19]() |
| **Thunk** | A small piece of code that redirects a call to another location, often used for imports or virtual function adjustments. | [reccmp/compare/analyze.py:159-173]() |
| **Vtordisp** | A "virtual base offset" adjustment field used by MSVC in certain inheritance scenarios. | [reccmp/compare/analyze.py:17-17]() |
| **Sanitization** | The process of normalizing assembly (e.g., replacing absolute addresses with placeholders) before comparison. | [reccmp/compare/core.py:11-11]() |
| **Relocation** | An entry in the binary indicating an address that must be adjusted by the OS loader; used by `reccmp` to distinguish pointers from raw data. | [reccmp/compare/analyze.py:76-78]() |

Sources: [reccmp/compare/core.py:11-19](), [reccmp/compare/analyze.py:17-78](), [reccmp/compare/analyze.py:159-173]()

---

## Data Flow: From Source to Comparison

The following diagram illustrates how natural language annotations in C++ files are transformed into code entities within the `EntityDb` for comparison.

### Natural Language to Code Entity Space
```mermaid
graph TD
    subgraph "Natural Language Space (C++ Source)"
        A["// FUNCTION: LEGO1 0x100b12c0"] --> B["MxCore* MxObjectFactory::Create(...)"]
    end

    subgraph "Parsing Logic"
        C["load_markers()"] --> D["LinesDb"]
        D --> E["EntityDb"]
    end

    subgraph "Code Entity Space (EntityDb)"
        F["ReccmpEntity"]
        G["ImageId.ORIG"]
        H["EntityType.FUNCTION"]
    end

    B -.-> C
    E --> F
    F --> G
    F --> H
```
Sources: [README.md:8-16](), [reccmp/compare/core.py:58-60](), [reccmp/compare/db.py:36-36](), [reccmp/compare/core.py:20-20]()

---

## System Architecture: The Comparison Pipeline

The `Compare` class coordinates multiple sub-systems to populate the `EntityDb` and perform matching.

### Comparison Data Flow
```mermaid
graph LR
    subgraph "Ingestion"
        PDB["PDB File"] --> CV["CvdumpAnalysis"]
        SRC["Source Files"] --> MP["load_markers"]
        BIN["Binaries"] --> PE["PEImage"]
    end

    subgraph "Processing"
        CV --> LCV["load_cvdump"]
        LCV --> DB[("EntityDb")]
        MP --> DB
        PE --> ANA["create_analysis_floats/strings"]
        ANA --> DB
    end

    subgraph "Matching"
        DB --> MS["match_symbols"]
        DB --> MF["match_functions"]
        DB --> MV["match_vtables"]
    end

    subgraph "Output"
        MS --> RPT["ReccmpStatusReport"]
        MF --> RPT
        MV --> RPT
    end
```
Sources: [reccmp/compare/core.py:181-217](), [reccmp/compare/core.py:38-38]()

---

## Tooling Glossary

*   **reccmp-reccmp**: The primary assembly comparison tool [README.md:68-72]().
*   **reccmp-project**: Manages project configuration and binary detection [README.md:34-36]().
*   **reccmp-datacmp**: Compares global data and variables using type information [README.md:79-80]().
*   **reccmp-roadmap**: Analyzes symbol locations to suggest optimal link order for CMake [README.md:75-75]().
*   **reccmp-vtable**: Specifically validates virtual table structures and adjuster thunks [README.md:77-78]().
*   **reccmp-stackcmp**: Compares stack frame layouts (local variable offsets) for functions [README.md:73-74]().

Sources: [README.md:34-80]()