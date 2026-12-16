<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 8 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [HACKING.md](HACKING.md)
- [others/tarjan_sort.py](others/tarjan_sort.py)
- [tester/tester.py](tester/tester.py)

</details>



This page provides a high-level overview for developers working on or extending Diaphora. It covers the testing infrastructure used to prevent regressions and the coding standards required for contributions.

## Testing Framework

Diaphora includes a robust testing suite designed to validate the "export-then-diff" pipeline. The framework automates the execution of IDA Pro to export binaries into SQLite databases and subsequently runs the diffing engine to verify heuristic accuracy.

### Core Testing Components

The testing system is built around several specialized classes in `tester/tester.py`:

*   **`CDiaphoraTester`**: The main orchestrator that reads `tester.cfg`, manages the thread pool, and launches IDA or Python processes for testing [tester/tester.py:166-173]().
*   **`CDiaphoraExportChecker`**: Validates the integrity of exported databases by running `EXPORT_QUERY` and comparing counts (e.g., total functions, basic blocks, constants) against expected values [tester/tester.py:156-159]().
*   **`CDiaphoraDiffChecker`**: Validates diffing results by running `DIFF_QUERY` and checking the distribution of "Best", "Partial", and "Unreliable" matches [tester/tester.py:161-164]().

### Testing Workflow

The following diagram illustrates how the testing framework bridges the gap between high-level test configurations and the underlying database entities.

**Testing Pipeline and Entity Validation**
```mermaid
flowchart TD
    subgraph "Test Configuration Space"
        CFG[".cfg file"]
        TC["[Testcase] section"]
        EXP_VALS["[Export] expected values"]
        DIFF_VALS["[Diff] expected values"]
    end

    subgraph "Code Entity Space"
        Tester["CDiaphoraTester"]
        ExportChecker["CDiaphoraExportChecker"]
        DiffChecker["CDiaphoraDiffChecker"]
        TM["thread_manager"]
        
        DB[("SQLite DB")]
        Table_F["functions"]
        Table_BB["basic_blocks"]
        Table_R["results"]
    end

    CFG --> Tester
    Tester --> TM
    TM --> |"launches"| ExportChecker
    TM --> |"launches"| DiffChecker

    ExportChecker --> |"SQL: EXPORT_QUERY"| DB
    DiffChecker --> |"SQL: DIFF_QUERY"| DB

    DB --> Table_F
    DB --> Table_BB
    DB --> Table_R

    Table_F -.-> |"count matches"| EXP_VALS
    Table_R -.-> |"match type distribution"| DIFF_VALS
```
Sources: [tester/tester.py:37-81](), [tester/tester.py:96-101](), [tester/tester.py:103-110]()

For a deep dive into adding new test cases and configuring the parallel execution environment, see **[Testing Framework](#8.1)**.

## Coding Conventions and Contributing

To maintain a consistent codebase over its long history, Diaphora follows strict style guidelines documented in `HACKING.md`. Contributors are expected to adhere to these patterns to ensure maintainability and prevent database locking issues.

### Key Conventions

*   **Indentation**: Exactly 2 spaces [HACKING.md:11-11]().
*   **Naming**: 
    *   Classes: PascalCase with `C` prefix (e.g., `CBinDiff`) [HACKING.md:43-44]().
    *   Functions/Variables: `snake_case` [HACKING.md:45-48]().
*   **SQL Safety**: Never use concatenated strings for queries; use triple-quoted strings with `?` placeholders [HACKING.md:125-137]().
*   **Resource Management**: Always use `try/finally` blocks when handling database cursors to prevent SQLite locking [HACKING.md:91-102]().

### Development Architecture

The following diagram maps the logical contribution areas to the specific code structures used for extending Diaphora.

**Contribution Extension Points**
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        H["Heuristic Logic"]
        C["Code Style"]
        E["Error Handling"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "diaphora_heuristics.py"
            HEUR["HEURISTICS list"]
            SQL["SQL SELECT_FIELDS"]
        end
        
        subgraph "Style Enforcement"
            FSTR["f-strings"]
            TRY["try/finally cur.close()"]
        end
    end

    H --> HEUR
    H --> SQL
    C --> FSTR
    E --> TRY
```
Sources: [HACKING.md:51-54](), [HACKING.md:96-102](), [HACKING.md:206-216]()

For more details on the module structure, preferred Python idioms, and the `HEURISTICS` registry, see **[Coding Conventions and Contributing](#8.2)**.

## Supporting Utilities

Developers also have access to specialized utilities for analyzing performance and accuracy:
*   **`check_indices.py`**: Analyzes heuristic SQL queries using `EXPLAIN QUERY PLAN` to ensure they are backed by proper B-Tree indices [tester/check_indices.py:1-62]().
*   **`false_positives_checker.py`**: Automates the identification of incorrect matches by comparing results against a "ground truth" (typically a database with full symbols) [tester/false_positives_checker.py:1-104]().
*   **`tarjan_sort.py`**: Provides robust topological sorting for handling cyclic dependencies in call graphs or control flow [others/tarjan_sort.py:87-109]().

Sources: [tester/tester.py:1-35](), [HACKING.md:1-10]()

---

