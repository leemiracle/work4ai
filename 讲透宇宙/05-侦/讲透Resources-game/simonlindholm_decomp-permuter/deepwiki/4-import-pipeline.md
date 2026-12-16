<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/decomp-permuter · page 4 Import Pipeline · fetched 2026-11-16 -->

# Import Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [import.py](import.py)
- [prelude.inc](prelude.inc)

</details>



The `import.py` script serves as the primary entry point for bringing code from an existing decompression project into the permuter. It automates the extraction of target functions, discovery of build parameters, and the creation of a standalone workspace for permutation.

### Overview of the Import Process

The pipeline transforms a project's source file and assembly into a localized `nonmatchings/` directory containing everything needed for the `permuter.py` to run independently of the original build system.

1.  **Function Extraction**: Identifies the target function in the C file and the corresponding target assembly.
2.  **Build Discovery**: Determines how the original project compiles the file (e.g., by running `make` or `ninja` in dry-run mode).
3.  **Preprocessing**: Runs the C preprocessor to resolve includes and macros while preserving specific patterns needed for permutation.
4.  **AST Pruning**: Uses the C AST to strip away unrelated functions and types, minimizing the search space and compilation time.
5.  **Workspace Creation**: Generates a `base.c`, `target.s`, `settings.toml`, and a `compile.sh` script.

### Import Pipeline Architecture

The following diagram illustrates the flow of data from the target project into the permuter's internal structure.

**Data Flow: Project to Permuter Workspace**
```mermaid
graph TD
    ProjectC["Project C File"] -->|import_c_file| CPP["C Preprocessor (cpp)"]
    ProjectASM["Project ASM/GLOBAL_ASM"] -->|parse_asm| PrunedASM["Pruned Target ASM"]
    
    subgraph "import.py Logic"
        CPP -->|preprocess_c_with_macros| RawC["Preprocessed C"]
        RawC -->|prune_source| AST["C AST (ast_util)"]
        AST -->|extract_fn| FinalC["Minified C Source"]
        
        BuildSystem["Build System (Make/Ninja)"] -->|find_build_command_line| CmdLine["Compiler Flags"]
        CmdLine -->|fixup_build_command| CompileScript["compile.sh"]
    end

    FinalC --> Workspace["nonmatchings/func_name/"]
    PrunedASM --> Workspace
    CompileScript --> Workspace
    Weights["default_weights.toml"] --> Workspace
```
**Sources:** [import.py:223-263](), [import.py:343-398](), [import.py:469-541]()

### Key Components

| Component | Function/Logic | Description |
| :--- | :--- | :--- |
| **Build Discovery** | `find_build_command_line` | Interrogates the project build system to find the exact compiler flags used for the target file. |
| **ASM Parser** | `parse_asm` | Extracts the target function's assembly, supporting both standalone `.s` files and `GLOBAL_ASM` blocks. |
| **C Preprocessor** | `preprocess_c_with_macros` | Handles macro preservation (like `PERM` macros) and handles platform-specific `cpp` quirks. |
| **Source Pruner** | `prune_source` | Leverages `ast_util.prune_ast` to remove unused declarations and functions. |

### Build System Integration

The permuter must replicate the exact compiler environment of the original project to ensure matching scores are meaningful. The `import.py` script attempts to find the command line by executing the build system with "dry-run" flags (e.g., `make -n` or `ninja -t commands`).

Once found, the command is passed through `fixup_build_command` to remove flags that interfere with the permuter (such as those related to `asm-processor` or dependency tracking) and to ensure the output is directed to the correct temporary files.

For details, see [Build System Integration](#4.1).

**Sources:** [import.py:266-340](), [import.py:401-466]()

### C Preprocessing and Pruning

To make the permutation process efficient, the source code is heavily minified. This involves:
*   **Macro Handling**: Using `STUB_FN_MACROS` to ignore non-standard C attributes that might break the parser [import.py:66-71]().
*   **AST Manipulation**: Using `ast_util.extract_fn` to isolate the target function [import.py:527-529]().
*   **Type Deduplication**: Cleaning up the resulting header-like blob of types and declarations to ensure it is valid C.

The resulting `base.c` is a self-contained file containing only the necessary types, global variables, and the function to be permuted.

For details, see [C Preprocessing and Pruning](#4.2).

**Sources:** [import.py:469-541](), [src/ast_util.py:848-870]()

### Workspace Layout

The end result of the import pipeline is a directory within `nonmatchings/`.

| File | Source/Entity | Purpose |
| :--- | :--- | :--- |
| `base.c` | `FinalC` | The minified source code to be permuted. |
| `target.s` | `ret[1]` from `parse_asm` | The original assembly we are trying to match. |
| `compile.sh` | `Compiler` flags | Shell script that the permuter calls to build candidates. |
| `settings.toml` | `get_default_randomization_weights` | Configuration for the permuter, including compiler type and weights. |

**Sources:** [import.py:544-598](), [import.py:34-34]()

---

