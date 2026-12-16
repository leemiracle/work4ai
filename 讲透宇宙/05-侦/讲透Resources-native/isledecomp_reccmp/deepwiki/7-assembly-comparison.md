<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 7 Assembly Comparison · fetched 2026-11-16 -->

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

