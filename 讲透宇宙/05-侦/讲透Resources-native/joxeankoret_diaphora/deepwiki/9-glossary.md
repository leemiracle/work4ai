<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [codecut/cc_base.py](codecut/cc_base.py)
- [codecut/cc_main.py](codecut/cc_main.py)
- [diaphora.py](diaphora.py)
- [diaphora_heuristics.py](diaphora_heuristics.py)
- [diaphora_ida.py](diaphora_ida.py)
- [jkutils/factor.py](jkutils/factor.py)
- [jkutils/graph_hashes.py](jkutils/graph_hashes.py)
- [jkutils/kfuzzy.py](jkutils/kfuzzy.py)
- [ml/basic_engine.py](ml/basic_engine.py)
- [ml/diaphora-amalgamation-model.pkl](ml/diaphora-amalgamation-model.pkl)
- [scripts/patch_diff_vulns.py](scripts/patch_diff_vulns.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Diaphora project. It provides a bridge between the high-level binary diffing domain and the specific implementation details in the Python source code.

## Core Concepts

### Export-then-Diff Pipeline
The fundamental workflow of Diaphora. It involves two distinct stages:
1.  **Exporting**: Extracting features from a binary (using IDA Pro) into a SQLite database.
2.  **Diffing**: Comparing two exported SQLite databases to find matches and differences.
*   **Key Files**: `diaphora_ida.py` (Exporting logic), `diaphora.py` (Diffing engine).

### Heuristics System
Diaphora uses a tiered system of heuristics to match functions. These are categorized by their reliability and performance impact.
*   **Best**: Heuristics with 0% false positives, typically based on exact hashes.
*   **Partial**: Heuristics that find similarities but may require manual verification.
*   **Unreliable**: Heuristics with a higher probability of false positives, often using loose metrics.
*   **Sources**: [diaphora_heuristics.py:28-42](), [diaphora_heuristics.py:87-183]().

### Small Primes Product (SPP)
A technique used to generate unique identifiers for complex structures (like Control Flow Graphs or Pseudocode) by assigning prime numbers to specific features and multiplying them. The resulting large integer is resilient to reordering.
*   **Sources**: [jkutils/graph_hashes.py:4-11](), [jkutils/factor.py:115-147]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **KOKA Hash** | Koret-Karamitas hashing algorithm for CFGs using SPP. | [jkutils/graph_hashes.py:69-181]() |
| **MD-Index** | A metric representing the "Metadata Index" or structural complexity of a function. | [diaphora_heuristics.py:57-57]() |
| **LFA** | Local Function Affinity. An algorithm to group functions by their logical "closeness" to identify module boundaries. | [codecut/cc_main.py:35-35]() |
| **MaxCut** | A graph partitioning algorithm used in conjunction with LFA to detect object file boundaries. | [codecut/cc_main.py:36-36]() |
| **RVA** | Relative Virtual Address. Used in heuristics to match functions at the same relative location. | [diaphora_heuristics.py:97-98]() |
| **KGH** | Koret Graph Hash. Another term for the CFG hashing implementation. | [diaphora_heuristics.py:74-74]() |

---

## Data Flow & Entity Mapping

The following diagram illustrates how natural language concepts map to specific classes and database tables within the system.

### Concept to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Function Features"]
        B["CFG Structure"]
        C["Similarity Score"]
        D["Module Boundary"]
    end

    subgraph "Code Entity Space"
        A --> E["functions table"]
        B --> F["CKoretKaramitasHash"]
        C --> G["CBinDiff.check_ratio()"]
        D --> H["lfa.analyze()"]
    end

    subgraph "Implementation Detail"
        E --- [db_support/schema.py:1-50]
        F --- [jkutils/graph_hashes.py:69-71]
        G --- [diaphora.py:4410-4420]
        H --- [codecut/cc_main.py:35-35]
    end
```
**Sources**: [db_support/schema.py:1-50](), [jkutils/graph_hashes.py:69-71](), [diaphora.py:4410-4420](), [codecut/cc_main.py:35-35]().

---

## Domain Logic: Vulnerability Patch Analysis

Diaphora includes specialized logic for "Patch Diffing," which specifically looks for security-relevant changes between two versions of a binary.

### Vulnerability Detection Components
*   **`CVulnerabilityPatches`**: The primary class orchestrating the search for security fixes. [scripts/patch_diff_vulns.py:56-60]()
*   **`SIGNED_UNSIGNED_LIST`**: A mapping of assembly mnemonics (e.g., `jl` to `jb`) used to detect signedness bug fixes. [scripts/patch_diff_vulns.py:43-53]()
*   **`PATTERNS`**: A list of "unsafe" C/C++ function fragments (e.g., `strcpy`, `alloc`) used for string matching in pseudocode. [scripts/patch_diff_vulns.py:18-28]()

### Patch Analysis Logic Flow
```mermaid
flowchart TD
    subgraph "Analysis Engine"
        START["on_match()"] --> RATIO{"Ratio < 1.0?"}
        RATIO -- "Yes" --> ASM["find_vulns_using_assembly()"]
        RATIO -- "No" --> SKIP["Ignore (No Change)"]
        
        ASM --> SIGNED{"Check SIGNED_UNSIGNED_LIST"}
        SIGNED -- "Match" --> REPORT["Report Interesting Patch"]
        SIGNED -- "No Match" --> PSEUDO["find_vulns_using_pseudocode()"]
        
        PSEUDO --> PAT{"Search PATTERNS"}
        PSEUDO --> SIZE{"search_for_added_size_check()"}
        
        PAT -- "Found" --> REPORT
        SIZE -- "Found" --> REPORT
    end

    subgraph "Code Reference"
        START --- [scripts/patch_diff_vulns.py:204-206]
        ASM --- [scripts/patch_diff_vulns.py:125-130]
        PSEUDO --- [scripts/patch_diff_vulns.py:177-180]
        PAT --- [scripts/patch_diff_vulns.py:93-100]
    end
```
**Sources**: [scripts/patch_diff_vulns.py:18-28](), [scripts/patch_diff_vulns.py:43-53](), [scripts/patch_diff_vulns.py:125-224]().

---

## Mathematical & Hashing Utilities

Diaphora relies on a suite of mathematical utilities to handle large-scale comparisons.

*   **`factorization(n)`**: Breaks down an SPP product into its constituent prime factors to compare structural components. [jkutils/factor.py:150-160]()
*   **`difference_ratio(num1, num2)`**: Calculates a similarity ratio (0.0 to 1.0) based on the set of prime factors present in two SPP hashes. [jkutils/factor.py:245-250]()
*   **`CKoretFuzzyHashing`**: Implements a triple-hash approach (forward, reverse, and mixed) to generate "fuzzy" fingerprints of byte sequences. [jkutils/kfuzzy.py:57-66]()
*   **`robust_topological_sort`**: A utility used to order basic blocks in a way that is resilient to minor compiler-generated variations. [diaphora_ida.py:56-56]()

**Sources**: [jkutils/factor.py:150-250](), [jkutils/kfuzzy.py:57-66](), [diaphora_ida.py:56-56]().