<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pytest-examples · page 2 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/__init__.py](pytest_examples/__init__.py)
- [pytest_examples/eval_example.py](pytest_examples/eval_example.py)

</details>



This page provides a comprehensive architectural overview of `pytest-examples`, describing how major system components interact to discover, validate, and update code examples in documentation. It covers high-level module structure, core abstractions, processing pipelines, and integration with pytest.

For deep technical details, see the child pages:
- [Discovery System](#2.1)
- [Evaluation Engine](#2.2)
- [Linting and Formatting](#2.3)
- [Code Execution and Print Capture](#2.4)
- [Configuration System](#2.5)
- [Pytest Plugin Integration](#2.6)

---

## System Overview & Architectural Layers

`pytest-examples` is organized as a layered architecture where each subsystem has distinct responsibilities. The system processes code examples through a pipeline from discovery and configuration to evaluation and optional persistence.

```mermaid
graph TB
    subgraph "1. Discovery Layer"
        find_examples["find_examples()"]
        CodeExample["CodeExample dataclass"]
    end
    
    subgraph "2. Configuration Layer"
        ExamplesConfig["ExamplesConfig"]
    end
    
    subgraph "3. Evaluation Layer"
        EvalExample["EvalExample"]
        run_code["run_code()"]
        InsertPrintStatements["InsertPrintStatements"]
        ruff_check["ruff_check()"]
        black_check["black_check()"]
    end
    
    subgraph "4. Persistence Layer"
        modify_files["_modify_files()"]
    end
    
    subgraph "5. Pytest Integration"
        pytest_addoption["pytest_addoption()"]
        eval_example_fixture["eval_example fixture"]
        examples_to_update["_examples_to_update fixture"]
        pytest_terminal_summary["pytest_terminal_summary()"]
    end
    
    find_examples --> CodeExample
    CodeExample --> EvalExample
    ExamplesConfig --> EvalExample
    
    EvalExample --> run_code
    EvalExample --> ruff_check
    EvalExample --> black_check
    run_code --> InsertPrintStatements
    
    EvalExample --> modify_files
    
    pytest_addoption -.registers.-> eval_example_fixture
    eval_example_fixture --> EvalExample
    eval_example_fixture --> examples_to_update
    examples_to_update --> modify_files
    pytest_terminal_summary -.displays.-> modify_files
```

**Sources:** [pytest_examples/__init__.py:1-64](), [pytest_examples/eval_example.py:1-178](), [pytest_examples/find_examples.py:1-107]()

---

## 2.1 Discovery System

The discovery subsystem scans Markdown and Python files to extract code snippets and parse them into structured `CodeExample` objects. It handles metadata extraction (such as line numbers, indentation, tags, and group IDs).

For a deep dive into regex patterns, metadata parsing, and prefix settings, see [Discovery System](#2.1).

**Sources:** [pytest_examples/find_examples.py:1-173]()

---

## 2.2 Evaluation Engine

The evaluation subsystem centers around the `EvalExample` class [pytest_examples/eval_example.py:23-274](), which manages the lifecycle of an example during a test. It orchestrates execution, linting, formatting, and tracking of examples that require updates.

For details on the lifecycle, fixture integration, and method orchestration, see [Evaluation Engine](#2.2).

**Sources:** [pytest_examples/eval_example.py:1-274]()

---

## 2.3 Linting and Formatting

The linting and formatting subsystem integrates with Ruff and Black to enforce code style rules. It operates in two distinct modes: **Check Mode** (validating style and raising format errors with diffs) and **Update Mode** (automatically formatting code).

For details on Ruff/black tool integration, configuration translation, and error reporting, see [Linting and Formatting](#2.3).

**Sources:** [pytest_examples/eval_example.py:182-258]()

---

## 2.4 Code Execution and Print Capture

Code execution involves running snippets in temporary environments, using `MockPrintFunction` to capture output, and applying `InsertPrintStatements` to validate or update print markers (`#>`) via AST traversal.

For details on AST node location finding, print capture mechanics, and execution, see [Code Execution and Print Capture](#2.4).

**Sources:** [pytest_examples/eval_example.py:146-180](), [pytest_examples/run_code.py:1-150]()

---

## 2.5 Configuration System

The configuration system relies on the `ExamplesConfig` dataclass to encapsulate formatting and linting parameters (such as `line_length`, `quotes`, and `target_version`), translating them into downstream Black and Ruff configurations.

For a comprehensive reference of configuration options and temporary file handling, see [Configuration System](#2.5).

**Sources:** [pytest_examples/config.py:1-93](), [pytest_examples/eval_example.py:35-71]()

---

## 2.6 Pytest Plugin Integration

The pytest plugin integration exposes custom command-line options (`--update-examples`, `--update-examples-disable-summary`) [pytest_examples/__init__.py:16-31](), hooks like `pytest_terminal_summary` [pytest_examples/__init__.py:61-64](), and session-scoped/function-scoped fixtures (`eval_example`, `_examples_to_update`) that manage file modification workflows [pytest_examples/__init__.py:37-58]().

For details on fixture architecture and atomic file modifications, see [Pytest Plugin Integration](#2.6).

**Sources:** [pytest_examples/__init__.py:1-64]()

---

