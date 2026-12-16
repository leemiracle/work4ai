<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 8 Testing and Evaluation · fetched 2026-11-19 -->

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core/sqllogictest/test_files/tpch/q22.slt.part](core/wren-core/sqllogictest/test_files/tpch/q22.slt.part)
- [core/wren/src/wren/genbi/cli.py](core/wren/src/wren/genbi/cli.py)
- [core/wren/src/wren/genbi/index.py](core/wren/src/wren/genbi/index.py)
- [core/wren/src/wren/genbi/verify.py](core/wren/src/wren/genbi/verify.py)
- [core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py](core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py)
- [core/wren/tests/conftest.py](core/wren/tests/conftest.py)
- [core/wren/tests/unit/test_genbi_verify.py](core/wren/tests/unit/test_genbi_verify.py)

</details>



This page provides a high-level overview of the testing and evaluation strategies employed across the WrenAI monorepo. The project utilizes a multi-layered testing approach to ensure the correctness of the Rust-based semantic engine (`wren-core`), the Python CLI and connectors (`wrenai`), and the end-to-end performance of AI agents.

## Testing Strategy Overview

The testing framework is distributed across the following core areas:

*   **`wren-core` (Rust)**: Validated using `sqllogictest` for SQL transformation correctness and DataFusion compatibility [core/wren-core/sqllogictest/Cargo.toml:1-43]().
*   **`wren-core-py` (Python Bindings)**: Integration tests using `pytest` and `maturin develop` to ensure the PyO3 bridge correctly exposes Rust functionality to Python [core/wren-core-py/justfile:14-23]().
*   **`wrenai` (CLI & Connectors)**: Comprehensive `pytest` suites covering connector integration (Postgres, MySQL, etc.) and project lifecycle [CONTRIBUTING.md:15-21](), supported by root fixtures in `core/wren/tests/conftest.py` [core/wren/tests/conftest.py:1-41]().
*   **Evaluation Framework**: The Spodbtify A/B framework for measuring agent performance on complex analytical tasks.

### Monorepo Testing Architecture

The following diagram illustrates how different testing frameworks target specific layers of the system, bridging natural language descriptions to exact code entities.

**System Testing Layers**
```mermaid
graph TD
    subgraph "Rust Layer [wren-core]"
        A["wren_semantic_core"]
        B["wren_sqllogictest"]
    end

    subgraph "Bridge Layer [wren-core-py]"
        C["PySessionContext"]
        D["pytest_wren_core_py"]
    end

    subgraph "Python Layer [wrenai]"
        E["wren_cli_and_sdk"]
        F["ConnectorABC"]
    end

    subgraph "Evaluation"
        G["run_eval_py"]
    end

    B -- "validates SQL" --> A
    D -- "tests bindings" --> C
    C -- "wraps" --> A
    F -- "validates" --> E
    E -- "uses" --> C
    G -- "evaluates" --> E
```
Sources: [core/wren-core/sqllogictest/Cargo.toml:26-26](), [core/wren-core-py/src/context.rs:8-10](), [core/wren-core-py/justfile:20-23](), [CONTRIBUTING.md:15-21]()

## Rust Engine Tests (sqllogictest)

The core semantic engine is tested using the `sqllogictest` framework, which is standard for database engines. These tests verify that the semantic engine correctly transforms incoming SQL into governed, dialect-specific SQL.

*   **Runner**: The `wren-sqllogictest` crate executes `.slt` files via `bin/sqllogictests.rs` [core/wren-core/sqllogictest/Cargo.toml:40-43]().
*   **Test Context**: The setup involves a `test_context.rs` (referenced in the test runner) that initializes `wren-semantic-core` [core/wren-core/sqllogictest/Cargo.toml:26-26]().
*   **Coverage**: Tests cover MDL analysis, logical plan optimization, and SQL generation via Apache DataFusion [core/wren-core/.claude/CLAUDE.md:3-4]().
*   **Examples**: The `wren-example` crate provides runnable Rust examples like `row-level-access-control` and `datafusion-apply` to demonstrate engine capabilities [core/wren-core/.claude/CLAUDE.md:14-14]().

For details, see [Rust Engine Tests (sqllogictest)](#8.1).

Sources: [core/wren-core/sqllogictest/Cargo.toml:1-43](), [core/wren-core/.claude/CLAUDE.md:3-14]()

## Python and Connector Tests

The `wrenai` Python package uses `pytest` for unit and integration testing. A major focus is placed on the `ConnectorABC` implementations, the `wren-core-py` bridge, and components like GenBI preflight validation (`core/wren/tests/unit/test_genbi_verify.py`) [core/wren/tests/unit/test_genbi_verify.py:1-25]().

*   **Integration Tests**: Developers use `just test-py` to run suites for connectors like PostgreSQL, MySQL, and Snowflake [core/wren-core-py/justfile:20-21]().
*   **PyO3 Bindings**: `wren-core-py` validates the `PySessionContext` [core/wren-core-py/src/context.rs:8-10]() and error mapping via `CoreError` [core/wren-core-py/src/errors.rs:1-13]().
*   **Bridge Validation**: Tests ensure that Python can successfully trigger Rust-based `transform_sql` and handle remote function registrations [core/wren-core-py/src/remote_functions.rs:1-10]().

For details, see [Python and Connector Tests](#8.2).

Sources: [core/wren/tests/conftest.py:1-41](), [core/wren-core-py/justfile:20-21](), [core/wren-core-py/src/context.rs:8-10](), [core/wren-core-py/src/errors.rs:1-13]()

## A/B Evaluation Framework

The Spodbtify A/B evaluation framework is used to measure the "semantic gain" provided by WrenAI. It compares different agent workflows (e.g., `schema_only` vs `dbt_integrated`) on analytical questions.

*   **Execution**: The framework uses `run_eval.py` to validate, prompt, run agents, and score results against an evaluation spec (`spodbtify_ab_eval.json`).
*   **Scoring**: Uses a defined contract (0/1/2 per question) to grade agent-generated SQL against ground truth.

For details, see [A/B Evaluation Framework](#8.3).

Sources: [CONTRIBUTING.md:15-21]()

## Testing Data Flow

The following diagram bridges the testing entities to the code entities they validate within the codebase.

**Test to Code Mapping**
```mermaid
graph LR
    subgraph "Test Suites"
        SLT["sqllogictests_rs"]
        PYT["pytest_wren_core_py"]
        BNC["benchmarks"]
    end

    subgraph "Code Entities"
        SC["WrenMDL"]
        PSC["PySessionContext"]
        AMDL["AnalyzedWrenMDL"]
        TS["transform_sql"]
    end

    SLT -- "Validates" --> SC
    SLT -- "Checks" --> AMDL
    PYT -- "Validates" --> PSC
    PYT -- "Tests" --> TS
    BNC -- "Benchmarks" --> TS
```
Sources: [core/wren-core/sqllogictest/Cargo.toml:40-43](), [core/wren-core-py/src/context.rs:8-10](), [core/wren-core/.claude/CLAUDE.md:11-20]()

## Summary of Testing Tools

| Layer | Framework | Key Components |
| :--- | :--- | :--- |
| **wren-core** | `sqllogictest` | `wren-semantic-core`, `.slt` files, `insta` snapshots [core/wren-core/.claude/CLAUDE.md:33-37]() |
| **wren-core-py** | `pytest` + `PyO3` | `PySessionContext`, `maturin`, `CoreError` [core/wren-core-py/.claude/CLAUDE.md:1-13]() |
| **wrenai (CLI)** | `pytest` | `ConnectorABC`, `uv`, `justfile` [CONTRIBUTING.md:15-21]() |
| **Evaluation** | Spodbtify | `run_eval.py`, `spodbtify_ab_eval.json` |
| **Examples** | `wren-example` | `row-level-access-control`, `datafusion-apply` [core/wren-core/.claude/CLAUDE.md:14-14]() |

Sources: [core/wren-core/.claude/CLAUDE.md:1-38](), [core/wren-core-py/.claude/CLAUDE.md:1-25](), [CONTRIBUTING.md:15-21]()

---

