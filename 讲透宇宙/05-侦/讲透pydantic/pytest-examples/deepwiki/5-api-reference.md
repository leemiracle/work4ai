<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pytest-examples · page 5 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/__init__.py](pytest_examples/__init__.py)

</details>



This document provides comprehensive API documentation for `pytest-examples`' public interfaces. It covers the functions, classes, and configuration objects that users interact with when writing tests for code examples.

For detailed architecture and internal implementation, see [Usage Guide](#3). For practical usage patterns and tutorials, see [Development](#4).

## Overview

The `pytest-examples` API consists of three main components:

| Component | Purpose | Subsection |
|-----------|---------|-----------|
| `find_examples()` and `CodeExample` | Discovery and representation of code examples | [find_examples and CodeExample](#5.1) |
| `EvalExample` | Execution, validation, and formatting orchestration | [EvalExample](#5.2) |
| `ExamplesConfig` | Configuration for linters and formatters | [ExamplesConfig](#5.3) |

These components work together to enable testing and maintenance of code examples embedded in documentation files and Python docstrings.

**Diagram 1: Public API Component Relationships**

```mermaid
graph TB
    subgraph "Discovery API"
        FE["find_examples()"]
        CE["CodeExample"]
    end
    
    subgraph "Execution API"
        EVAL["EvalExample"]
        RUN["run()"]
        RPC["run_print_check()"]
        RPU["run_print_update()"]
        LINT["lint()"]
        FMT["format()"]
    end
    
    subgraph "Configuration API"
        CONFIG["ExamplesConfig"]
        SC["set_config()"]
    end
    
    subgraph "Pytest Integration"
        FIXTURE["eval_example fixture"]
        FLAG["--update-examples flag"]
    end
    
    FE -->|"returns Iterator[CodeExample]"| CE
    CE -->|"passed to"| RUN
    CE -->|"passed to"| RPC
    CE -->|"passed to"| RPU
    CE -->|"passed to"| LINT
    CE -->|"passed to"| FMT
    
    FIXTURE -->|"provides"| EVAL
    EVAL -->|"contains"| CONFIG
    SC -->|"modifies"| CONFIG
    
    EVAL -->|"contains methods"| RUN
    EVAL -->|"contains methods"| RPC
    EVAL -->|"contains methods"| RPU
    EVAL -->|"contains methods"| LINT
    EVAL -->|"contains methods"| FMT
    
    FLAG -->|"enables"| RPU
    FLAG -->|"enables"| FMT
```

**Sources:** [pytest_examples/__init__.py:9-10](), [pytest_examples/__init__.py:52-58]()

## Typical Usage Pattern

The standard workflow involves discovering examples with `find_examples()`, then using the `eval_example` fixture to execute and validate them:

**Diagram 2: API Call Sequence**

```mermaid
sequenceDiagram
    participant Test as "test_*.py"
    participant FE as "find_examples()"
    participant CE as "CodeExample"
    participant Fixture as "eval_example fixture"
    participant EE as "EvalExample instance"
    participant Config as "ExamplesConfig"
    
    Test->>FE: "find_examples('.')"
    FE-->>CE: "yields CodeExample objects"
    CE-->>Test: "parametrize test function"
    
    Test->>Fixture: "request eval_example"
    Fixture-->>EE: "creates instance"
    EE-->>Config: "initializes with defaults"
    Fixture-->>Test: "returns EvalExample"
    
    Test->>EE: "set_config(line_length=100)"
    EE->>Config: "updates configuration"
    
    Test->>EE: "run_print_check(example)"
    EE-->>Test: "returns module_dict"
    
    alt Update Mode
        Test->>EE: "format(example)"
        Test->>EE: "run_print_update(example)"
        EE->>EE: "marks for file update"
    end
```

**Sources:** [pytest_examples/__init__.py:52-58]()

## Core Data Flow

**Diagram 3: Data Transformation Through API**

```mermaid
flowchart LR
    subgraph INPUT["Input"]
        FILES["Source Files<br/>.md or .py"]
    end
    
    subgraph DISC["find_examples()"]
        SCAN["Regex Scanning"]
        BUILD["Build CodeExample"]
    end
    
    subgraph REPR["CodeExample"]
        SOURCE["source: str"]
        PATH["path: Path"]
        LINES["start_line, end_line"]
        META["metadata fields"]
    end
    
    subgraph EXEC["EvalExample Methods"]
        RUN_M["run()"]
        CHECK["run_print_check()"]
        UPDATE["run_print_update()"]
        LINT_M["lint()"]
        FMT_M["format()"]
    end
    
    subgraph OUT["Outputs"]
        DICT["module_dict"]
        UPDATED["to_update list"]
        ERRORS["FormatError"]
    end
    
    FILES --> SCAN
    SCAN --> BUILD
    BUILD --> SOURCE
    BUILD --> PATH
    BUILD --> LINES
    BUILD --> META
    
    SOURCE --> RUN_M
    SOURCE --> CHECK
    SOURCE --> UPDATE
    SOURCE --> LINT_M
    SOURCE --> FMT_M
    
    RUN_M --> DICT
    CHECK --> DICT
    UPDATE --> DICT
    UPDATE --> UPDATED
    LINT_M --> ERRORS
    FMT_M --> UPDATED
```

## Public Exports

The main public exports from the `pytest_examples` package are:

### Module-Level Exports

```python
from pytest_examples import (
    find_examples,      # Function to discover code examples
    CodeExample,        # Dataclass representing a code example
    EvalExample,        # Class for executing and validating examples
)
```

The `ExamplesConfig` class is not directly exported at the top level but is accessible via `EvalExample.config`.

### Pytest Integration

The plugin automatically provides:

- **`eval_example` fixture**: Session-scoped fixture that provides an `EvalExample` instance [pytest_examples/__init__.py:52-58]()
- **`--update-examples` flag**: Command-line option to enable update mode [pytest_examples/__init__.py:19-26]()

**Sources:** [pytest_examples/__init__.py:13]()

## API Organization

**Diagram 4: Module and Class Structure**

```mermaid
classDiagram
    class find_examples {
        +find_examples(*paths, skip=False)
        <<function>>
    }
    
    class CodeExample {
        +str source
        +Path path
        +int start_line
        +int end_line
        +int start_index
        +int end_index
        +str prefix
        +int indent
        +UUID group
        +str test_id
        +create() CodeExample
        +module_name() str
        +prefix_settings() dict
        +prefix_tags() set
        +in_py_file() bool
    }
    
    class EvalExample {
        +Path tmp_path
        +list~CodeExample~ to_update
        +ExamplesConfig config
        +Callable print_callback
        +IncludePrint include_print
        +set_config(**kwargs)
        +run(example, **kwargs) dict
        +run_print_check(example, **kwargs) dict
        +run_print_update(example, **kwargs) dict
        +lint(example)
        +lint_black(example)
        +lint_ruff(example)
        +format(example)
        +format_black(example)
        +format_ruff(example)
        +update_examples() bool
    }
    
    class ExamplesConfig {
        +int line_length
        +Literal quotes
        +bool magic_trailing_comma
        +Literal target_version
        +bool upgrade
        +bool isort
        +int ruff_line_length
        +list~str~ ruff_select
        +list~str~ ruff_ignore
        +bool white_space_dot
        +black_mode() BlackMode
        +ruff_config() tuple
        +hash() str
    }
    
    find_examples --> CodeExample : yields
    EvalExample --> CodeExample : operates on
    EvalExample --> ExamplesConfig : contains
```

**Sources:** [pytest_examples/__init__.py:9-10]()

## Method Categories

The `EvalExample` class provides methods organized by function:

### Execution Methods

| Method | Mode | Purpose | Returns |
|--------|------|---------|---------|
| `run()` | Check | Execute without print validation | `dict[str, Any]` |
| `run_print_check()` | Check | Execute and validate print output | `dict[str, Any]` |
| `run_print_update()` | Update | Execute and capture print output | `dict[str, Any]` |

### Linting Methods

| Method | Mode | Purpose | Raises |
|--------|------|---------|--------|
| `lint()` | Check | Run both Black and Ruff checks | `FormatError` |
| `lint_black()` | Check | Run Black formatting check | `FormatError` |
| `lint_ruff()` | Check | Run Ruff linting check | `FormatError` |

### Formatting Methods

| Method | Mode | Purpose | Side Effect |
|--------|------|---------|-------------|
| `format()` | Update | Apply both Ruff and Black formatting | Marks for update |
| `format_black()` | Update | Apply Black formatting | Marks for update |
| `format_ruff()` | Update | Apply Ruff formatting and fixes | Marks for update |

## Configuration Pattern

**Diagram 5: Configuration Flow**

```mermaid
flowchart TD
    DEFAULT["ExamplesConfig()<br/>default values"]
    SET["eval_example.set_config()"]
    CONFIG["eval_example.config<br/>ExamplesConfig instance"]
    
    subgraph "Configuration Translation"
        BLACK_MODE["black_mode()<br/>returns BlackMode"]
        RUFF_CFG["ruff_config()<br/>returns CLI args tuple"]
    end
    
    subgraph "Usage"
        BLACK_CHECK["black_check(example, config)"]
        RUFF_CHECK["ruff_check(example, config)"]
        RUN_CODE["run_code(example, config=...)"]
    end
    
    DEFAULT --> CONFIG
    SET --> CONFIG
    CONFIG --> BLACK_MODE
    CONFIG --> RUFF_CFG
    
    BLACK_MODE --> BLACK_CHECK
    RUFF_CFG --> RUFF_CHECK
    CONFIG --> RUN_CODE
```

## Error Handling

The API uses two primary exception mechanisms:

1.  **`FormatError`**: Raised by linting methods when code doesn't meet formatting standards.
    *   Contains formatted diff output.
    *   Converted to `PytestFailed` for test reporting.

2.  **`RuntimeError`**: Raised when update methods are called without `--update-examples` flag.
    *   Prevents accidental file modifications.

## Detailed Subsections

For complete API documentation including parameters, return types, and examples:

-   **[find_examples and CodeExample](#5.1)**: Discovery function and example representation
-   **[EvalExample](#5.2)**: Execution and validation methods
-   **[ExamplesConfig](#5.3)**: Configuration parameters and options

---

