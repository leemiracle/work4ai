<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 7 Utility Systems · fetched 2026-11-16 -->

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [jkutils/factor.py](jkutils/factor.py)
- [jkutils/graph_hashes.py](jkutils/graph_hashes.py)
- [jkutils/kfuzzy.py](jkutils/kfuzzy.py)
- [jkutils/threads.py](jkutils/threads.py)
- [ml/__init__.py](ml/__init__.py)

</details>



The Utility Systems in Diaphora provide essential supporting functionality for the core binary diffing engine. These utilities implement specialized algorithms for graph analysis, hashing, threading, and mathematical operations that enable effective comparison of binary functions. This page documents the key utility components, their implementations, and how they integrate with the rest of the Diaphora system.

For information about the Core Binary Diffing Engine that uses these utilities, see [Core Binary Diffing Engine](#2).

## Overview of Utility Systems

Diaphora's utility systems consist of five main components:

1.  **Graph Hashing (KOKA)**: Implements the Koret-Karamitas algorithm for hashing control flow graphs.
2.  **Fuzzy Hashing**: Provides algorithms for binary similarity detection via triple-hash approaches.
3.  **Prime Number Utilities**: Offers functions for prime number operations and factorization used in feature weighting.
4.  **Strongly Connected Components**: Implements Tarjan's algorithm for graph analysis and loop detection.
5.  **Parallel Execution Utilities**: Manages multi-threaded execution of heuristics and testing probes.

The following diagram illustrates how these utility systems associate with specific code entities and integrate with the core architecture:

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        CBinDiff["class CBinDiff (diaphora.py)"]
        Heuristics["Heuristic Registry"]
        Parallel["threads_apply (jkutils/threads.py)"]
    end

    subgraph "Utility Systems"
        GraphHash["CKoretKaramitasHash (jkutils/graph_hashes.py)"]
        FuzzyHash["CKoretFuzzyHashing (jkutils/kfuzzy.py)"]
        PrimeUtils["factor.py utilities"]
        Tarjan["strongly_connected_components (others/tarjan_sort.py)"]
    end

    CBinDiff --> GraphHash
    CBinDiff --> FuzzyHash
    CBinDiff --> Parallel
    GraphHash --> Tarjan
    Heuristics --> PrimeUtils
    GraphHash --> PrimeUtils
```

Sources: [jkutils/graph_hashes.py:69-71](), [jkutils/kfuzzy.py:57-66](), [jkutils/factor.py:115-116](), [jkutils/threads.py:27-32]()

## Graph Hashing (KOKA)

The Graph Hashing system implements the Koret-Karamitas (KOKA) algorithm for creating unique hash signatures of control flow graphs (CFGs). This is a critical component for function matching in binary diffing, providing resilience against instruction reordering.

For details, see [Graph Hashing](#7.1).

### KOKA Algorithm Implementation

The KOKA algorithm assigns prime numbers to specific graph features and multiplies them together to create a unique product.

| Element Type | Prime Number | Constant Name |
| :--- | :--- | :--- |
| Entry Node | 2 | `NODE_ENTRY` |
| Exit Node | 3 | `NODE_EXIT` |
| Normal Node | 5 | `NODE_NORMAL` |
| Conditional Edge In | 7 | `EDGE_IN_CONDITIONAL` |
| Conditional Edge Out | 11 | `EDGE_OUT_CONDITIONAL` |
| Loop Feature | 19 | `FEATURE_LOOP` |
| Call Feature | 23 | `FEATURE_CALL` |
| Data References | 29 | `FEATURE_DATA_REFS` |
| Call References | 31 | `FEATURE_CALL_REF` |
| Strongly Connected | 37 | `FEATURE_STRONGLY_CONNECTED` |
| No Return Function | 41 | `FEATURE_FUNC_NO_RET` |
| Library Function | 43 | `FEATURE_FUNC_LIB` |
| Thunk Function | 47 | `FEATURE_FUNC_THUNK` |

Sources: [jkutils/graph_hashes.py:33-65]()

## Fuzzy Hashing

The Fuzzy Hashing system provides algorithms for comparing binary similarity even when minor changes are present. This is implemented in the `CKoretFuzzyHashing` class and follows a triple-hash approach (mixed, forward, and reverse bytes).

For details, see [Fuzzy Hashing](#7.2).

### Architecture and Algorithm Variants

The fuzzy hashing system offers multiple algorithm variants:

| Algorithm Class | Description |
| :--- | :--- |
| `kdha` | Koret Default Hashing Algorithm. |
| `kfha` | Koret Fast Hashing Algorithm. |
| `ksha` | Koret Simplified Hashing Algorithm. |

Sources: [jkutils/kfuzzy.py:314-361]()

## Prime Number Utilities

The `factor.py` module provides functions for working with prime numbers and factorization. These are used to calculate similarity ratios between functions based on the differences in their prime-product hashes.

### Key Functions
*   `isprime(n)`: Miller-Rabin primality test [jkutils/factor.py:37-73]().
*   `pollard_brent(n)`: Integer factorization algorithm [jkutils/factor.py:76-111]().
*   `difference_ratio(num1, num2)`: Calculates a similarity ratio (0.0 to 1.0) by comparing the prime factors of two numbers [jkutils/factor.py:245-249]().

Sources: [jkutils/factor.py:1-252]()

## Threading and Parallel Execution

Diaphora utilizes a custom threading utility to execute heuristics and tests in parallel, improving performance on multi-core systems.

```mermaid
flowchart LR
    subgraph "Natural Language: Thread Management"
        Manager["Parallel Manager"]
        Queue["Target Queue"]
        Worker["Worker Threads"]
    end

    subgraph "Code Entity: jkutils/threads.py"
        Apply["threads_apply()"]
        Targets["targets list"]
        ThreadObj["threading.Thread"]
    end

    Manager --- Apply
    Queue --- Targets
    Worker --- ThreadObj
```

The `threads_apply` function manages a pool of threads, starting new ones as slots become available and monitoring for timeouts [jkutils/threads.py:27-65]().

Sources: [jkutils/threads.py:21-72]()

## Strongly Connected Components

The `tarjan_sort.py` module (referenced in `graph_hashes.py`) implements Tarjan's algorithm for finding cycles in directed graphs. This is used by `CKoretKaramitasHash.calculate` to identify loops and strongly connected components within a function's CFG [jkutils/graph_hashes.py:156-168]().

Sources: [jkutils/graph_hashes.py:22-25](), [jkutils/graph_hashes.py:156-168]()

## Licensing

Utility components are released under various open-source licenses:
*   **Graph Hashing / Threads**: GNU Affero General Public License v3 [jkutils/graph_hashes.py:10](), [jkutils/threads.py:7-10]().
*   **Fuzzy Hashing**: GNU Lesser General Public License [jkutils/kfuzzy.py:5-10]().

Sources: [LICENSE:1-12]()

---

