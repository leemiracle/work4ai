<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 1 Overview · fetched 2026-11-16 -->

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

