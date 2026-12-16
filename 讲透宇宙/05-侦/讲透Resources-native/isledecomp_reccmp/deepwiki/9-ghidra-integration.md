<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 9 Ghidra Integration · fetched 2026-11-16 -->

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

