<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pytest-examples · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/README.md](example/README.md)
- [pytest_examples/__init__.py](pytest_examples/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to `pytest-examples`, a pytest plugin designed for testing and maintaining Python code examples embedded within docstrings and Markdown files. It outlines the plugin's core purpose, main features, architectural design, and operating modes. 

As a parent page, this section maintains a high-level perspective. For detailed technical specifications, see the child pages:
- [Core Concepts](#1.1) — Explores fundamental abstractions like `CodeExample` objects, `ExamplesConfig`, discovery mechanics, and check/update modes.
- [Example Project](#1.2) — Walks through the `example/` directory demonstrating minimal usage.

**Sources:** [README.md:1-16](), [pytest_examples/__init__.py:1-64]()

## What is pytest-examples?

`pytest-examples` addresses the common challenge of code examples in documentation drifting out of sync with the actual codebase. It provides automated verification that examples are correctly formatted, execute without errors, and produce accurate print outputs. 

The plugin operates in two distinct modes:
- **Check Mode**: Validates formatting and output against expected markers during standard `pytest` runs.
- **Update Mode**: Automatically formats code and updates print statement outputs in-place when invoked with `--update-examples` ([pytest_examples/__init__.py:19-26]()).

**Sources:** [README.md:8-16](), [pytest_examples/__init__.py:16-32]()

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Code Linting** | Validates formatting and style using `ruff` and `black` | [README.md:11](), [pytest_examples/__init__.py:52-58]() |
| **Code Execution** | Runs extracted code examples in isolated environments | [README.md:12](), [pytest_examples/eval_example.py]() |
| **Print Validation** | Checks `#>` print output assertions against real execution | [README.md:13](), [pytest_examples/eval_example.py]() |
| **Automatic Updates** | Reformats files and updates print markers in-place | [README.md:15](), [pytest_examples/__init__.py:44-50]() |
| **Multi-Source Support** | Discovers examples across Python docstrings and Markdown files | [README.md:8](), [pytest_examples/find_examples.py]() |

**Sources:** [README.md:8-16](), [pytest_examples/__init__.py:1-64]()

## Core Components and Architecture

The high-level architecture connects user-facing test definitions with code discovery (`find_examples`), evaluation orchestration (`EvalExample`), and pytest hook integration (`pytest_addoption`, `eval_example` fixture).

```mermaid
graph TB
    subgraph "Public API"
        find_examples["find_examples()"]
        CodeExample["CodeExample"]
        EvalExample["EvalExample"]
    end
    
    subgraph "Pytest Integration"
        pytest_addoption["pytest_addoption()"]
        eval_example_fixture["eval_example fixture"]
        _examples_to_update["_examples_to_update fixture"]
    end
    
    subgraph "Execution and Modification"
        _modify_files["_modify_files()"]
    end
    
    find_examples --> CodeExample
    CodeExample --> EvalExample
    pytest_addoption --> pytest_examples_init["pytest_examples/__init__.py"]
    eval_example_fixture --> EvalExample
    _examples_to_update --> _modify_files
    EvalExample --> _examples_to_update
```

**Sources:** [pytest_examples/__init__.py:1-64](), [README.md:29-106]()

## Pytest Plugin Integration

The plugin registers command-line flags and fixtures to hook directly into the pytest execution lifecycle:

```mermaid
sequenceDiagram
    participant pytest as "pytest"
    participant init as "pytest_addoption()"
    participant fixture as "eval_example fixture"
    participant eval as "EvalExample"
    
    pytest->>init: "Register options"
    init-->>pytest: "--update-examples"
    pytest->>fixture: "Initialize session"
    fixture->>eval: "Instantiate EvalExample()"
    eval-->>fixture: "Yield instance to test"
```

**Sources:** [pytest_examples/__init__.py:16-60]()

## Child Sections

- [Core Concepts](#1.1) — Deep-dive into `CodeExample`, `ExamplesConfig`, discovery, and modes.
- [Example Project](#1.2) — Walkthrough of the minimal working files in `example/`.

**Sources:** [README.md:1-106]()

---

