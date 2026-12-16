# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/config.py](pytest_examples/config.py)
- [pytest_examples/eval_example.py](pytest_examples/eval_example.py)
- [pytest_examples/find_examples.py](pytest_examples/find_examples.py)
- [tests/test_find_examples.py](tests/test_find_examples.py)

</details>



This page explains the fundamental abstractions and processes that form the foundation of `pytest-examples`. It covers the `CodeExample` data structure, the discovery mechanism that locates code examples in files, the configuration system, and the dual check/update processing modes.

For detailed information about how these concepts integrate with pytest, see Pytest Plugin Integration. For implementation details of specific subsystems, see Architecture.

---

## The CodeExample Object

The `CodeExample` dataclass is the central data structure that represents a single extracted code example. Every example discovered from markdown files or Python docstrings is converted into this standardized representation.

### Structure and Attributes

```mermaid
classDiagram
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
        +__str__() str
    }
    
    note for CodeExample "Defined in pytest_examples/find_examples.py\nLines 14-107"
```

**Sources:** [pytest_examples/find_examples.py:14-107]()

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `source` | `str` | Dedented source code of the example |
| `path` | `Path` | File path containing the example |
| `start_line` | `int` | First line number in the source file |
| `end_line` | `int` | Last line number in the source file |
| `start_index` | `int` | Character index where example starts |
| `end_index` | `int` | Character index where example ends |
| `prefix` | `str` | Code block prefix (e.g., `py`, `{.py}`, `py test="skip"`) |
| `indent` | `int` | Number of spaces of indentation |
| `group` | `UUID` | Unique identifier grouping examples from the same file |
| `test_id` | `str` | Optional test identifier |

**Sources:** [pytest_examples/find_examples.py:14-37]()

### Helper Methods

The `CodeExample` class provides several utility methods:

- **`module_name`** ([pytest_examples/find_examples.py:68-71]()): Generates a unique Python module name from file path and line numbers, used during code execution
- **`prefix_settings()`** ([pytest_examples/find_examples.py:73-81]()): Parses key-value pairs from the prefix (e.g., `py test="skip"` → `{'test': 'skip'}`)
- **`prefix_tags()`** ([pytest_examples/find_examples.py:83-95]()): Extracts tags from the prefix (e.g., `{.py .foobar}` → `{'foobar'}`)
- **`in_py_file()`** ([pytest_examples/find_examples.py:97-99]()): Returns `True` if the example is from a `.py` file (as opposed to markdown)
- **`__str__()`** ([pytest_examples/find_examples.py:101-106]()): Formats as `path:start_line-end_line` for display

**Sources:** [pytest_examples/find_examples.py:68-106]()

---

## Discovery Process

The discovery process scans files to locate Python code examples and convert them into `CodeExample` objects. This is performed by the `find_examples()` function.

### Discovery Flow

```mermaid
flowchart TD
    START["find_examples(*paths)"] --> CHECK_SKIP{"skip parameter?"}
    CHECK_SKIP -->|True| EARLY_EXIT["Return empty"]
    CHECK_SKIP -->|False| EXPAND["Expand paths"]
    
    EXPAND --> ITER["Iterate paths"]
    ITER --> TYPE_CHECK{"File type?"}
    
    TYPE_CHECK -->|".md"| MD_PROCESS["Read markdown file"]
    TYPE_CHECK -->|".py"| PY_PROCESS["Read Python file"]
    TYPE_CHECK -->|other| ITER
    
    MD_PROCESS --> MD_EXTRACT["_extract_code_chunks()"]
    PY_PROCESS --> PY_REGEX["Find docstrings\nregex: r'(^ *)(r?\"\"")(.+?)\"\"\"'"]
    
    PY_REGEX --> PY_EXTRACT["_extract_code_chunks()\nfor each docstring"]
    
    MD_EXTRACT --> CHUNK_REGEX["Find code blocks\nregex: r'(^ *```)(.*?)\n(.+?)\1'"]
    PY_EXTRACT --> CHUNK_REGEX
    
    CHUNK_REGEX --> PREFIX_CHECK{"Prefix starts with\n'py' or '{.py'?"}
    PREFIX_CHECK -->|Yes| CREATE_EXAMPLE["Create CodeExample"]
    PREFIX_CHECK -->|No| ITER
    
    CREATE_EXAMPLE --> DEDENT["remove_indent()"]
    DEDENT --> YIELD["Yield CodeExample"]
    YIELD --> ITER
```

**Sources:** [pytest_examples/find_examples.py:109-173]()

### Discovery Modes

The `find_examples()` function accepts paths as either strings or `Path` objects and handles three types of inputs:

1. **File paths**: Directly processes the single file ([pytest_examples/find_examples.py:121-122]())
2. **Directory paths**: Recursively globs all files using `**/*` pattern ([pytest_examples/find_examples.py:123-124]())
3. **Invalid paths**: Raises `ValueError` ([pytest_examples/find_examples.py:125-126]())

**Sources:** [pytest_examples/find_examples.py:109-126]()

### Example Grouping

Examples are grouped using a UUID generated per-file. All examples discovered from the same file share the same `group` identifier ([pytest_examples/find_examples.py:129]()]. This grouping is used by the update mechanism to detect conflicts when multiple examples would modify the same file region.

**Sources:** [pytest_examples/find_examples.py:129-164]()

### Code Block Extraction

The extraction process differs by file type:

```mermaid
graph TB
    subgraph "Markdown Files (.md)"
        MD_FILE["Read file content"] --> MD_REGEX["Regex: r'(^ *```)(.*?)\n(.+?)\1'"]
        MD_REGEX --> MD_CHECK["Check prefix starts with 'py'"]
    end
    
    subgraph "Python Files (.py)"
        PY_FILE["Read file content"] --> PY_DOCSTRING["Regex: r'(^ *)(r?\"\"")(.+?)\"\"\"'"]
        PY_DOCSTRING --> PY_NESTED["For each docstring"]
        PY_NESTED --> PY_REGEX["Regex: r'(^ *```)(.*?)\n(.+?)\1'"]
        PY_REGEX --> PY_CHECK["Check prefix starts with 'py'"]
    end
    
    MD_CHECK --> DEDENT["remove_indent()"]
    PY_CHECK --> DEDENT
    DEDENT --> INDEX_CALC["Calculate start_index, end_index"]
    INDEX_CALC --> LINE_CALC["Calculate start_line, end_line"]
    LINE_CALC --> CONSTRUCT["Construct CodeExample"]
```

**Sources:** [pytest_examples/find_examples.py:130-165]()

### Indentation Handling

The `remove_indent()` function ([pytest_examples/find_examples.py:168-173]()) uses Python's `textwrap.dedent()` to normalize indentation. It returns both the dedented text and the number of spaces removed, which is stored in `CodeExample.indent`. This is critical for accurately reconstructing the original file when applying updates.

**Sources:** [pytest_examples/find_examples.py:168-173]()

---

## Configuration System

The `ExamplesConfig` dataclass centralizes all configuration options that control linting, formatting, and execution behavior.

### Configuration Structure

```mermaid
classDiagram
    class ExamplesConfig {
        +int line_length
        +Literal quotes
        +bool magic_trailing_comma
        +Literal target_version
        +bool upgrade
        +bool isort
        +int ruff_line_length
        +list ruff_select
        +list ruff_ignore
        +bool white_space_dot
        
        +black_mode() BlackMode
        +hash() str
        +ruff_config() tuple
    }
    
    class BlackMode {
        +int line_length
        +set target_versions
        +bool string_normalization
        +bool magic_trailing_comma
    }
    
    ExamplesConfig --> BlackMode : "creates via black_mode()"
```

**Sources:** [pytest_examples/config.py:19-93]()

### Configuration Options

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `line_length` | `int` | `88` | Maximum line length for Black formatting |
| `quotes` | `'single'` \| `'double'` \| `'either'` | `'either'` | Quote style preference |
| `magic_trailing_comma` | `bool` | `True` | Black's magic trailing comma behavior |
| `target_version` | `'py37'` \| `'py38'` \| ... | `'py37'` | Python version for syntax features |
| `upgrade` | `bool` | `False` | Enable Ruff's UP rules for modernization |
| `isort` | `bool` | `False` | Enable import sorting with Ruff |
| `ruff_line_length` | `int \| None` | `None` | Line length for Ruff (disables E501 if None) |
| `ruff_select` | `list[str] \| None` | `None` | Additional Ruff rules to enable |
| `ruff_ignore` | `list[str] \| None` | `None` | Ruff rules to ignore |
| `white_space_dot` | `bool` | `False` | Replace spaces with `·` in diffs |

**Sources:** [pytest_examples/config.py:21-31]()

### Black Integration

The `black_mode()` method ([pytest_examples/config.py:33-39]()) converts the configuration into a `black.mode.Mode` object:

- Maps `target_version` to `BlackTargetVersion` enum
- Sets `string_normalization` to `True` for double quotes, `False` otherwise
- Passes through `line_length` and `magic_trailing_comma`

**Sources:** [pytest_examples/config.py:33-39]()

### Ruff Integration

The `ruff_config()` method ([pytest_examples/config.py:45-93]()) generates command-line arguments for the Ruff linter:

```mermaid
flowchart TD
    START["ruff_config()"] --> LINE_CHECK{"ruff_line_length\nset?"}
    LINE_CHECK -->|No| IGNORE_E501["Add --ignore=E501"]
    LINE_CHECK -->|Yes| SET_LENGTH["Add --line-length=N"]
    
    IGNORE_E501 --> QUOTES
    SET_LENGTH --> QUOTES
    
    QUOTES{"quotes == 'single'?"}
    QUOTES -->|Yes| ADD_Q["Add --extend-select=Q\nCreate ruff.toml with quote config"]
    QUOTES -->|No| TARGET
    
    ADD_Q --> TARGET
    TARGET["Add --target-version"] --> UPGRADE{"upgrade enabled?"}
    
    UPGRADE -->|Yes| ADD_UP["Add --extend-select=UP"]
    UPGRADE -->|No| ISORT
    ADD_UP --> ISORT
    
    ISORT{"isort enabled?"}
    ISORT -->|Yes| ADD_I["Add --extend-select=I"]
    ISORT -->|No| CUSTOM
    ADD_I --> CUSTOM
    
    CUSTOM["Add ruff_select rules"] --> IGNORE["Add ruff_ignore rules"]
    IGNORE --> TEMPFILE{"Config file needed?"}
    
    TEMPFILE -->|Yes| CREATE_FILE["Create temp ruff.toml\nin /tmp/pytest-examples-ruff-config/{hash}/"]
    TEMPFILE -->|No| RETURN
    CREATE_FILE --> RETURN["Return tuple of args"]
```

**Sources:** [pytest_examples/config.py:45-93]()

The method creates temporary configuration files when needed (e.g., for single-quote enforcement) and uses a hash-based directory structure to cache configurations ([pytest_examples/config.py:41-43, 86-91]()).

**Sources:** [pytest_examples/config.py:41-43, 86-91]()

---

## Dual Processing Modes

`pytest-examples` operates in two distinct modes depending on whether the `--update-examples` flag is provided via `EvalExample.update_examples` ([pytest_examples/eval_example.py:74-75]()). These modes determine whether the system validates existing code or modifies files in place.

### Mode Comparison

```mermaid
graph TB
    subgraph "Check Mode (Default)"
        CHECK_START["CodeExample"] --> CHECK_FORMAT["format_black()\nformat_ruff()"]
        CHECK_FORMAT --> CHECK_COMPARE{"Code matches\nformatted version?"}
        CHECK_COMPARE -->|No| CHECK_FAIL["Raise FormatError\nShow diff"]
        CHECK_COMPARE -->|Yes| CHECK_LINT["ruff_check()\nblack_check()"]
        
        CHECK_LINT --> LINT_RESULT{"Linting passes?"}
        LINT_RESULT -->|No| LINT_FAIL["Raise FormatError\nShow linting errors"]
        LINT_RESULT -->|Yes| CHECK_EXEC["run_code()"]
        
        CHECK_EXEC --> CHECK_PRINT["run_print_check()\nCompare actual output\nvs #> markers"]
        CHECK_PRINT --> PRINT_RESULT{"Output matches?"}
        PRINT_RESULT -->|No| PRINT_FAIL["Raise ValueError\nShow diff"]
        PRINT_RESULT -->|Yes| CHECK_SUCCESS["Test passes"]
    end
    
    subgraph "Update Mode (--update-examples)"
        UPDATE_START["CodeExample"] --> UPDATE_FORMAT["format_black()\nformat_ruff()"]
        UPDATE_FORMAT --> UPDATE_EXEC["run_code()"]
        UPDATE_EXEC --> UPDATE_CAPTURE["Capture print output"]
        UPDATE_CAPTURE --> UPDATE_INSERT["run_print_update()\nInsertPrintStatements"]
        UPDATE_INSERT --> UPDATE_QUEUE["Add to to_update list"]
        UPDATE_QUEUE --> UPDATE_SUCCESS["Test passes\n(always)"]
        
        UPDATE_SUCCESS -.session end.-> UPDATE_WRITE["Modify files in place"]
        UPDATE_WRITE --> UPDATE_REPORT["pytest_terminal_summary\nShow update summary"]
    end
    
    PYTEST_START["pytest invocation"] --> MODE_CHECK{"--update-examples\nflag?"}
    MODE_CHECK -->|No| CHECK_START
    MODE_CHECK -->|Yes| UPDATE_START
```

**Sources:** [pytest_examples/eval_example.py:73-145]()

### Check Mode Behavior

In check mode (default), the system validates examples without modifying files using methods like `run_print_check()` ([pytest_examples/eval_example.py:98-118]()):

1. **Formatting validation**: Code is formatted with Black and Ruff, then compared to the original. Any differences trigger a `FormatError` with a diff.
2. **Linting validation**: Ruff and Black check for style violations. Errors are reported with line numbers and descriptions.
3. **Print validation**: Code is executed via `run_code()` and print output is compared against `#>` markers. Mismatches trigger a `ValueError` with a diff.

This mode is suitable for CI/CD pipelines and regular test runs where examples should already be correct.

**Sources:** [pytest_examples/eval_example.py:98-118]()

### Update Mode Behavior

In update mode (`--update-examples` flag set), the system modifies files using methods like `run_print_update()` ([pytest_examples/eval_example.py:120-144]()):

1. **Format application**: Black and Ruff format the code, and changes are queued for writing.
2. **Print capture**: Code is executed and all print output is captured.
3. **Print insertion**: The `InsertPrintStatements` class updates or adds `#>` markers with actual output ([pytest_examples/eval_example.py:140-143]()).
4. **Deferred writing**: Changes are accumulated in the `to_update` list and written at the end ([pytest_examples/eval_example.py:30]()).
5. **Summary report**: The terminal summary displays which files were modified.

Tests in update mode always pass, as the goal is to update examples rather than validate them.

**Sources:** [pytest_examples/eval_example.py:30, 120-144]()

### Mode Selection in Tests

Test code typically uses conditional logic to switch between modes:

```python
if eval_example.update_examples:
    eval_example.format(example)
    eval_example.run_print_update(example)
else:
    eval_example.lint(example)
    eval_example.run_print_check(example)
```

The `eval_example.update_examples` attribute reflects the `--update-examples` flag state, allowing tests to adapt their behavior ([pytest_examples/eval_example.py:74-75]()).

**Sources:** [pytest_examples/eval_example.py:73-76]()

---

## Integration Points

### Discovery to Evaluation

The `find_examples()` function returns an iterable of `CodeExample` objects that are typically used with `pytest.mark.parametrize` ([pytest_examples/find_examples.py:109]()):

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_examples(example: CodeExample, eval_example: EvalExample):
    ...
```

The `ids=str` parameter uses `CodeExample.__str__()` to generate readable test IDs like `path/to/file.md:10-15` ([pytest_examples/find_examples.py:101-106]()).

**Sources:** [pytest_examples/find_examples.py:101-109]()

### Configuration to Execution

`ExamplesConfig` objects are passed to the evaluation engine and influence:

- **Black formatting**: via `black_mode()` method ([pytest_examples/config.py:33-39]())
- **Ruff linting**: via `ruff_config()` method returning CLI arguments ([pytest_examples/config.py:45-93]())
- **Diff display**: via `white_space_dot` flag ([pytest_examples/config.py:30-31]())

The configuration is typically set once per test session and applies to all examples.

**Sources:** [pytest_examples/config.py:33-93]()

### Example to File Modification

When updates are queued, the system tracks:

- Original file content via `CodeExample.path` ([pytest_examples/find_examples.py:20]())
- Exact region to replace via `CodeExample.start_index` and `CodeExample.end_index` ([pytest_examples/find_examples.py:26-29]())
- Group membership via `CodeExample.group` to detect conflicts ([pytest_examples/find_examples.py:34]())

This information enables safe, precise file modifications that preserve surrounding content.

**Sources:** [pytest_examples/find_examples.py:20-35]()

---

# Page: Example Project

# Example Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/error.md](example/error.md)
- [example/test_example.py](example/test_example.py)

</details>



## Purpose and Scope

The `example/` directory serves as a minimal working demonstration and a comprehensive integration test suite for `pytest-examples`. It illustrates how documentation files (`README.md`, `error.md`) and Python source files (`test_example.py`) can be automatically discovered, linted, formatted, executed, and validated for print outputs using pytest fixtures and helper functions.

Sources: [example/test_example.py:1-46](), [example/README.md:1-66](), [example/error.md:1-20]()

---

## The Example Directory Layout

The example project comprises three primary files, each targeting a distinct feature or testing scenario of the plugin:

1. `example/test_example.py`: Defines standard pytest test cases using `find_examples` and `EvalExample`, demonstrating configuration overrides, update modes, and Python docstring introspection.
2. `example/README.md`: Contains markdown code blocks with various print output verification patterns (single-line `#>` markers and multi-line triple-quote blocks).
3. `example/error.md`: Demonstrates runtime and linting failures inside code examples, handled via pytest's `xfail` marker.

```
+-----------------------------------------------------------------+
|                        "example/" Directory                     |
|                                                                 |
|  +--------------------+   +-------------------+   +----------+  |
|  | "test_example.py"  |   |    "README.md"    |   | "error.md"|  |
|  +--------------------+   +-------------------+   +----------+  |
|            |                        |                  |        |
|            v                        v                  v        |
|  "find_examples()"        "find_examples()"   "find_examples()" |
|            |                        |                  |        |
+------------+------------------------+------------------+--------+
             |                        |                  |
             v                        v                  v
+-----------------------------------------------------------------+
|                    "EvalExample" Processing                     |
|                                                                 |
|  - "eval_example.lint()"                                        |
|  - "eval_example.run()"                                         |
|  - "eval_example.run_print_check()"                             |
|  - "eval_example.run_print_update()"                            |
+-----------------------------------------------------------------+
```

Sources: [example/test_example.py:1-46](), [example/README.md:1-66](), [example/error.md:1-20]()

---

## Walkthrough of `example/test_example.py`

The test file `example/test_example.py` defines multiple test functions parameterized over discovered code examples. 

### 1. Error Handling (`test_will_error`)
The `test_will_error` function tests code blocks expected to fail execution [example/test_example.py:6-11](). It uses `@pytest.mark.xfail` with `strict=True` to ensure that errors inside `error.md` are properly caught.
- Calls `eval_example.lint(example)` [example/test_example.py:9-9]() to check code formatting and style.
- Calls `eval_example.run(example)` [example/test_example.py:10-10]() to execute the code and catch expected runtime errors.

### 2. Print Validation and Configuration (`test_insert_print`)
The `test_insert_print` function processes `example/README.md` [example/test_example.py:13-22]():
- Sets a custom configuration rule using `eval_example.set_config(line_length=50)` [example/test_example.py:15-15]().
- Branches based on whether the test runs in update mode (`eval_example.update_examples`) [example/test_example.py:16-16]() or check mode [example/test_example.py:19-21]():
  - In **update mode**, it formats the code and updates print outputs in-place [example/test_example.py:17-18]().
  - In **check mode**, it lints the code and checks print statement accuracy against recorded output [example/test_example.py:20-21]().

### 3. Self-Introspection (`test_python_self` and `test_python_self_change_docstyle`)
These tests extract code examples directly from python docstrings within `example/test_example.py` itself [example/test_example.py:24-46](), validating that the plugin can introspect and test Python source files alongside Markdown files.

```
+-----------------------------------------------------------------+
|                   "test_insert_print" Control Flow              |
|                                                                 |
|                      "eval_example.update_examples"             |
|                                 |                               |
|                  +--------------+--------------+                |
|                  |                             |                |
|               (True)                       (False)              |
|                  |                             |                |
+------------------+-----------------------------+----------------+
|                  v                             v                |
|        "eval_example.format(example)"   "eval_example.lint(example)" |
|        "eval_example.run_print_update()" "eval_example.run_print_check()"|
+-----------------------------------------------------------------+
```

Sources: [example/test_example.py:1-46]()

---

## Walkthrough of `example/README.md`

`example/README.md` provides Markdown code blocks (` ```py `) demonstrating print output capture [example/README.md:1-66](). It illustrates two main output verification syntaxes:

- **Single-line prefix assertion (`#>`)**: Used for simple, direct print outputs [example/README.md:37-40](), [example/README.md:44-47]():
  ```py
  print('this is another example')
  #> this is another example
  ```
- **Multi-line triple-quoted block**: Used for complex objects, dictionaries, or lists spanning multiple lines [example/README.md:3-14](), [example/README.md:16-33]() [example/README.md:49-65]():
  ```py
  print({i: f'this is {i}' for i in range(10)})
  """
  {
      0: 'this is 0',
      ...
  }
  """
  ```

Sources: [example/README.md:1-66]()

---

## Walkthrough of `example/error.md`

`example/error.md` contains a Markdown document with a python block designed to trigger exceptions [example/error.md:1-20](). It defines a function `foo()` that attempts division by zero [example/error.md:11-16]():

```py
def foo():
    """
    This will fail
    """
    x = 1
    return x / 0

foo()
```

When tested by `test_will_error` in `example/test_example.py`, `eval_example.run(example)` captures the `ZeroDivisionError`, allowing pytest to verify failure expectations correctly.

Sources: [example/error.md:1-20](), [example/test_example.py:6-11]()

---

# Page: Architecture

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

# Page: Discovery System

# Discovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/find_examples.py](pytest_examples/find_examples.py)
- [tests/test_find_examples.py](tests/test_find_examples.py)

</details>



## Purpose and Scope

The Discovery System is responsible for locating and extracting Python code examples from source files, converting them into structured `CodeExample` objects that can be processed by the evaluation engine. This system scans Markdown files and Python docstrings, identifying code blocks marked with triple-backtick fences and the `py` prefix.

For information about how discovered examples are executed and validated, see [Evaluation Engine](#2.2). For information about the configuration of code formatting during discovery, see [Configuration System](#2.5).

Sources: [pytest_examples/find_examples.py:109-173]()

## System Overview

The discovery system operates as the entry point of the pytest-examples pipeline. It transforms unstructured text files containing code examples into structured data objects that preserve essential metadata for testing and validation.

```mermaid
flowchart TB
    Input["Source Files<br/>.md and .py files"]
    FindExamples["find_examples()<br/>pytest_examples/find_examples.py"]
    FileCheck{"File Type?"}
    MDProcess["Process Markdown<br/>Direct text scan"]
    PyProcess["Process Python<br/>Extract docstrings first"]
    Extract["_extract_code_chunks()<br/>Regex-based extraction"]
    RemoveIndent["remove_indent()<br/>Dedent code blocks"]
    CreateExample["Create CodeExample<br/>with metadata"]
    Output["Iterable[CodeExample]<br/>Ready for evaluation"]
    
    Input --> FindExamples
    FindExamples --> FileCheck
    FileCheck -->|".md"| MDProcess
    FileCheck -->|".py"| PyProcess
    MDProcess --> Extract
    PyProcess --> Extract
    Extract --> RemoveIndent
    RemoveIndent --> CreateExample
    CreateExample --> Output
```

Sources: [pytest_examples/find_examples.py:109-173]()

## CodeExample Data Structure

The `CodeExample` dataclass serves as the fundamental unit of the discovery system. It encapsulates both the source code and all metadata required for evaluation, error reporting, and file updates.

### Field Reference

| Field | Type | Purpose |
|-------|------|---------|
| `source` | `str` | Dedented source code of the example |
| `path` | `Path` | File path containing the example |
| `start_line` | `int` | First line number of the example (1-indexed) |
| `end_line` | `int` | Last line number of the example (1-indexed) |
| `start_index` | `int` | Character index where example begins in file |
| `end_index` | `int` | Character index where example ends in file |
| `prefix` | `str` | Code block prefix (e.g., `"py"`, `"{.py .test='skip'}"`) |
| `indent` | `int` | Original indentation in spaces |
| `group` | `UUID \| None` | Unique identifier grouping examples from same file |
| `test_id` | `str \| None` | Optional test identifier for this example |

Sources: [pytest_examples/find_examples.py:14-37]()

### CodeExample Methods

The `CodeExample` class provides utility methods for metadata extraction and identification:

```mermaid
classDiagram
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
        +__str__() str
    }
```

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `create()` | `CodeExample` | Factory method for testing with default values |
| `module_name` | `str` | Generates unique module name: `{stem}_{start}_{end}` |
| `prefix_settings()` | `dict[str, str]` | Parses key-value pairs from prefix (e.g., `test="skip"`) |
| `prefix_tags()` | `set[str]` | Extracts dot-prefixed tags (e.g., `{.py .foobar}`) |
| `in_py_file()` | `bool` | Returns `True` if example is in a `.py` file |
| `__str__()` | `str` | Returns human-readable format: `path:start-end` |

Sources: [pytest_examples/find_examples.py:39-107]()

## Discovery Process

### Entry Point: find_examples()

The `find_examples()` function is the primary API for code example discovery. It accepts file paths or directory paths and returns an iterable of `CodeExample` objects.

```mermaid
flowchart LR
    Input["*paths: str | Path<br/>skip: bool = False"]
    ValidatePath{"Path Type?"}
    IsFile["Single File<br/>sub_paths = [path]"]
    IsDir["Directory<br/>path.glob('**/*')"]
    IterFiles["Iterate Files"]
    GroupID["Generate UUID<br/>group = uuid4()"]
    FileType{"File Extension?"}
    ProcessPy[".py<br/>Extract from docstrings"]
    ProcessMd[".md<br/>Extract from content"]
    YieldExamples["yield CodeExample"]
    
    Input --> ValidatePath
    ValidatePath -->|"is_file()"| IsFile
    ValidatePath -->|"is_dir()"| IsDir
    IsFile --> IterFiles
    IsDir --> IterFiles
    IterFiles --> GroupID
    GroupID --> FileType
    FileType -->|".py"| ProcessPy
    FileType -->|".md"| ProcessMd
    ProcessPy --> YieldExamples
    ProcessMd --> YieldExamples
```

Function Signature:
```python
def find_examples(*paths: str | Path, skip: bool = False) -> Iterable[CodeExample]
```

Sources: [pytest_examples/find_examples.py:109-142]()

### File Type Handling

The discovery system processes two file types with distinct strategies:

#### Markdown Files (.md)

For Markdown files, the entire file content is scanned for code blocks:

```mermaid
sequenceDiagram
    participant FE as find_examples
    participant Path as Path Object
    participant Extract as _extract_code_chunks
    
    FE->>Path: read_text('utf-8')
    Path-->>FE: Full file content
    FE->>Extract: (path, content, group_uuid)
    Extract-->>FE: Iterable[CodeExample]
```

The system directly passes the full file content to `_extract_code_chunks()` with `line_offset=0` and `index_offset=0`.

Sources: [pytest_examples/find_examples.py:139-141]()

#### Python Files (.py)

For Python files, docstrings are extracted first, then scanned for code blocks:

```mermaid
sequenceDiagram
    participant FE as find_examples
    participant Path as Path Object
    participant Regex as Docstring Regex
    participant Extract as _extract_code_chunks
    
    FE->>Path: read_text('utf-8')
    Path-->>FE: Full Python source
    FE->>Regex: re.finditer(docstring_pattern)
    loop For each docstring
        Regex-->>FE: Match with position
        FE->>FE: Calculate start_line
        FE->>FE: Calculate index_offset
        FE->>Extract: (path, docstring_content, group_uuid,<br/>line_offset, index_offset)
        Extract-->>FE: Iterable[CodeExample]
    end
```

Docstring Pattern: `r'(^ *)(r?""")(.+?)"""'` with flags `re.M | re.S`

Sources: [pytest_examples/find_examples.py:130-138]()

## Code Block Extraction

### Regex Pattern

The `_extract_code_chunks()` function uses a sophisticated regex pattern to identify code blocks:

Pattern: `r'(^ *```)( *)(.*?)\n(.+?)\1'` with flags `re.M | re.S`

```mermaid
graph LR
    Text["Text Content"] --> Regex["Regex Pattern<br/>Code Block Fence"]
    Regex --> Filter{"Prefix starts with<br/>'py' or '{.py'?"}
    Filter -->|Yes| Extract["Extract Groups"]
    Filter -->|No| Skip["Skip Block"]
    Extract --> Indent["Calculate Indentation<br/>remove_indent()"]
    Indent --> Position["Calculate Line Numbers<br/>and Indices"]
    Position --> Create["Yield CodeExample"]
```

Sources: [pytest_examples/find_examples.py:147-165]()

### Prefix Handling

The discovery system recognizes multiple prefix formats:

| Format | Example | Description |
|--------|---------|-------------|
| Simple | ` ```py` | Basic Python code block |
| Spaced | ` ``` py` | With space after backticks |
| Tagged | ` ```{.py}` | Pandoc-style tagged |
| Attributed | ` ```{.py .test="skip"}` | With attributes |
| Quoted | ` ```py test="skip"` | Key-value settings |

The prefix is converted to lowercase and checked via `prefix.startswith(('py', '{.py'))`.

Sources: [pytest_examples/find_examples.py:149-150]()

### Indentation Removal

The `remove_indent()` function dedents code blocks while preserving the original indentation value:

```mermaid
flowchart LR
    Input["Source Code<br/>with indentation"]
    FirstLineBefore["Extract first line<br/>before dedent"]
    Dedent["textwrap.dedent()<br/>Remove common indent"]
    FirstLineAfter["Extract first line<br/>after dedent"]
    Calculate["indent = len(before) - len(after)"]
    Output["Return (dedented_text, indent)"]
    
    Input --> FirstLineBefore
    FirstLineBefore --> Dedent
    Dedent --> FirstLineAfter
    FirstLineAfter --> Calculate
    Calculate --> Output
```

Sources: [pytest_examples/find_examples.py:168-173]()

## Metadata Extraction

### Line Number and Character Index Calculations

Line numbers are calculated relative to the file's beginning, accounting for any offsets from docstring extraction:

```python
start_line = line_offset + text[:match.start()].count('\n') + 1
end_line = start_line + source.count('\n') + 1
```

Character indices pinpoint the exact location in the file for in-place updates:

```python
start_index = index_offset + match.start() + len(group1) + len(group2) + len(prefix) + 1
end_index = start_index + len(source)
```

Sources: [pytest_examples/find_examples.py:151-161]()

## Example Grouping

### UUID-Based Groups

Each file processed by `find_examples()` generates a unique UUID assigned to all examples discovered within that file:

```mermaid
flowchart TB
    FileA["file_a.md"] --> UUID_A["group = UUID('abc...')<br/>3 examples"]
    FileB["file_b.py"] --> UUID_B["group = UUID('def...')<br/>2 examples"]
    
    UUID_A --> Ex1["CodeExample<br/>group='abc...'"]
    UUID_A --> Ex2["CodeExample<br/>group='abc...'"]
    
    UUID_B --> Ex3["CodeExample<br/>group='def...'"]
```

Sources: [pytest_examples/find_examples.py:129](), [pytest_examples/find_examples.py:164]()

## Prefix Parsing

### Settings and Tags Extraction

The `prefix_settings()` method parses key-value pairs from the prefix using regular expressions, while `prefix_tags()` extracts dot-prefixed tags using `shlex.split()`.

Sources: [pytest_examples/find_examples.py:73-95](), [tests/test_find_examples.py:291-315]()

---

# Page: Evaluation Engine

# Evaluation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/eval_example.py](pytest_examples/eval_example.py)

</details>



## Purpose and Scope

The Evaluation Engine is the orchestration layer that coordinates code execution, linting, formatting, and output validation for code examples. This page documents the `EvalExample` class defined in `[pytest_examples/eval_example.py:23-274]()`, which serves as the primary interface for test authors and manages the lifecycle of example evaluation.

Sources: `[pytest_examples/eval_example.py:23-274]()`

---

## EvalExample Class Overview

The `EvalExample` class is the central orchestrator responsible for running code examples, validating output, applying linters, and tracking updates. It is instantiated via the `eval_example` pytest fixture and maintains state across example evaluations within a single test.

### Class Structure

```mermaid
classDiagram
    class EvalExample {
        +Path tmp_path
        +Config _pytest_config
        +str _test_id
        +list~CodeExample~ to_update
        +ExamplesConfig config
        +Callable print_callback
        +IncludePrint include_print
        +set_config(**kwargs)
        +property update_examples() bool
        +run(example, **kwargs) dict
        +run_print_check(example, **kwargs) dict
        +run_print_update(example, **kwargs) dict
        +lint(example)
        +lint_black(example)
        +lint_ruff(example)
        +format(example)
        +format_black(example)
        +format_ruff(example)
        -_run(example, mode, **kwargs) tuple
        -_check_update(example)
        -_mark_for_update(example)
        -_write_file(example) Path
    }
    class ExamplesConfig {
        +int line_length
        +str quotes
        +bool magic_trailing_comma
        +str target_version
        +bool upgrade
        +bool isort
    }
    class CodeExample {
        +str source
        +Path path
        +int start_line
        +int end_line
        +str test_id
    }
    EvalExample --> ExamplesConfig : "configures with"
    EvalExample --> CodeExample : "evaluates"
    EvalExample --> CodeExample : "tracks for update"
```

Title: EvalExample Class Structure and Dependencies

Sources: `[pytest_examples/eval_example.py:23-274]`, `[pytest_examples/config.py:1-50]()`

---

## Lifecycle and Fixture Integration

The `EvalExample` lifecycle is managed by pytest fixtures that handle instantiation, update collection, and file modification across test sessions.

### Fixture Architecture

```mermaid
sequenceDiagram
    participant Test as "TestFunction"
    participant EvalFix as "eval_example"
    participant SessionFix as "_examples_to_update"
    participant EvalEx as "EvalExample"
    participant ModFiles as "_modify_files"
    
    SessionFix->>SessionFix: "examples_to_update = []"
    Test->>EvalFix: "Request fixture"
    EvalFix->>EvalEx: "EvalExample(tmp_path, request)"
    EvalFix->>Test: "yield eval_ex"
    Test->>EvalEx: "run_print_check(example)"
    Test->>EvalEx: "format(example)"
    EvalEx->>EvalEx: "to_update.append(example)"
    EvalFix->>SessionFix: "examples_to_update.extend(eval_ex.to_update)"
    alt "--update-examples enabled"
        SessionFix->>ModFiles: "_modify_files(examples_to_update)"
        ModFiles-->>SessionFix: "summary string"
    end
```

Title: Fixture Interaction Sequence and Update Collection

Sources: `[pytest_examples/__init__.py:37-58]`, `[pytest_examples/eval_example.py:26-33]()`

### Initialization

The `EvalExample` constructor `[pytest_examples/eval_example.py:26-33]()` accepts `tmp_path` and `pytest_request`, initializing `self.to_update`, `self.config`, `self._test_id`, and callback properties.

Sources: `[pytest_examples/eval_example.py:26-33]`, `[pytest_examples/__init__.py:52-58]()`

---

## Execution Modes

`EvalExample` provides three execution methods supporting basic execution, output verification, and output updates.

### Execution Mode Comparison

| Method | Print Mock | Output Check | Requires `--update-examples` | Returns |
|--------|-----------|--------------|------------------------------|---------|
| `run()` | No | No | No | `dict[str, Any]` `[pytest_examples/eval_example.py:77-96]()` |
| `run_print_check()` | Yes | Yes | No | `dict[str, Any]` `[pytest_examples/eval_example.py:98-118]()` |
| `run_print_update()` | Yes | Captures & updates | Yes | `dict[str, Any]` `[pytest_examples/eval_example.py:120-144]()` |

### Mode Selection Flow

```mermaid
flowchart TD
    Start["Test calls EvalExample method"] --> Decision{"Which method?"}
    Decision -->|"run()"| RunBasic["EvalExample.run()"]
    Decision -->|"run_print_check()"| RunCheck["EvalExample.run_print_check()"]
    Decision -->|"run_print_update()"| RunUpdate["EvalExample.run_print_update()"]
    
    RunBasic --> WriteFile["EvalExample._write_file()"]
    WriteFile --> RunCode1["run_code(enable_print_mock=False)"]
    RunCode1 --> Return1["Return module_dict"]
    
    RunCheck --> WriteFile2["EvalExample._write_file()"]
    WriteFile2 --> RunCode2["run_code(enable_print_mock=True)"]
    RunCode2 --> CheckPrint["InsertPrintStatements.check_print_statements()"]
    CheckPrint --> Return2["Return module_dict"]
    
    RunUpdate --> CheckFlag{"EvalExample.update_examples"}
    CheckFlag -->|"No"| Error["RuntimeError"]
    CheckFlag -->|"Yes"| WriteFile3["EvalExample._write_file()"]
    WriteFile3 --> RunCode3["run_code(enable_print_mock=True)"]
    RunCode3 --> UpdatePrint["InsertPrintStatements.updated_print_statements()"]
    UpdatePrint --> Modified{"Code modified?"}
    Modified -->|"Yes"| MarkUpdate["EvalExample._mark_for_update()"]
    Modified -->|"No"| Return3["Return module_dict"]
    MarkUpdate --> Return3
```

Title: Execution Mode Flow and Code Entity Mapping

Sources: `[pytest_examples/eval_example.py:77-144]`, `[pytest_examples/run_code.py:1-50]()`

---

## Linting Operations

The `EvalExample` class provides methods to validate formatting and style using Ruff and Black.

### Linting Method Flow

```mermaid
flowchart LR
    subgraph "EvalExample.lint()"
        L1["EvalExample.lint_black()"]
        L2["EvalExample.lint_ruff()"]
        L1 --> L2
    end
    
    subgraph "EvalExample.lint_black()"
        B1["black_check(example, config)"]
        B2{"FormatError?"}
        B1 --> B2
        B2 -->|"Yes"| B3["raise PytestFailed"]
        B2 -->|"No"| B4["Success"]
    end
    
    subgraph "EvalExample.lint_ruff()"
        R1["ruff_check(example, config)"]
        R2{"FormatError?"}
        R1 --> R2
        R2 -->|"Yes"| R3["raise PytestFailed"]
        R2 -->|"No"| R4["Success"]
    end
```

Title: Linting Execution Path across Black and Ruff checks

Sources: `[pytest_examples/eval_example.py:182-216]`, `[pytest_examples/lint.py:1-80]()`

---

## Formatting Operations

Formatting methods apply automatic code fixes and require `--update-examples`. They modify `example.source` in-place and mark examples for file updates via `_mark_for_update()` `[pytest_examples/eval_example.py:265-269]()`.

Sources: `[pytest_examples/eval_example.py:218-258]`, `[pytest_examples/eval_example.py:265-269]()`

---

## Configuration Management

Configuration is handled through `ExamplesConfig` via `set_config()` `[pytest_examples/eval_example.py:35-71]()`, allowing customization of line length, quote preference, target Python version, and ruff rules.

Sources: `[pytest_examples/eval_example.py:35-71]`, `[pytest_examples/config.py:1-60]()`

---

## Update Tracking Mechanism

When code or print outputs are updated, `_mark_for_update()` `[pytest_examples/eval_example.py:265-269]()` ensures unique tracking by checking string representations before appending to `self.to_update`.

Sources: `[pytest_examples/eval_example.py:265-269]`, `[pytest_examples/__init__.py:37-58]()`

---

## Internal Architecture

The `_run()` method `[pytest_examples/eval_example.py:146-180]()` sets up assertion rewriting hooks via `AssertionRewritingHook` `[pytest_examples/eval_example.py:157]()`, writes temporary files via `_write_file()` `[pytest_examples/eval_example.py:271-274]()`, and invokes `run_code()` `[pytest_examples/eval_example.py:170]()`. All public methods set `__tracebackhide__ = True` `[pytest_examples/eval_example.py:93,114,136,154]()` to maintain clean test tracebacks.

Sources: `[pytest_examples/eval_example.py:93-180]`, `[pytest_examples/eval_example.py:271-274]()`

---

# Page: Linting and Formatting

# Linting and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/lint.py](pytest_examples/lint.py)
- [tests/test_lint.py](tests/test_lint.py)

</details>



This document details the integration of external code quality tools (`Ruff` and `Black`) into `pytest-examples`. It covers how configuration is translated and passed to these tools, how the dual check/format modes operate, and how error reporting with accurate line numbers and diffs is implemented.

Sources: [pytest_examples/lint.py:1-17]()

## Purpose and Architecture

The linting and formatting system (`pytest_examples/lint.py`) provides two distinct operational modes:

1. **Check Mode**: Validates code examples against linting rules and formatting standards without modifying them via functions such as `black_check` [pytest_examples/lint.py:81-86]() and `ruff_check` [pytest_examples/lint.py:45-67]().
2. **Format Mode**: Automatically applies fixes and formatting to code examples via `black_format` [pytest_examples/lint.py:70-78]() and `ruff_format` [pytest_examples/lint.py:24-43]().

The system integrates with two external tools:
- **Black**: Python code formatter, invoked as a library via `black_format_str` [pytest_examples/lint.py:8]()
- **Ruff**: Fast Python linter, invoked as a subprocess via `find_ruff_bin` [pytest_examples/lint.py:10]()

Sources: [pytest_examples/lint.py:1-17]()

## Integration Architecture

The following diagram shows how the linting and formatting functions integrate with external tools and the configuration system:

```mermaid
graph TB
    subgraph "Configuration Layer"
        EC["ExamplesConfig"]
        BM["black_mode()"]
        RC["ruff_config()"]
    end
    
    subgraph "Lint Module (lint.py)"
        BF["black_format()"]
        BC["black_check()"]
        RF["ruff_format()"]
        RCF["ruff_check()"]
        CD["code_diff()"]
        FE["FormatError"]
    end
    
    subgraph "External Tools"
        BLACK["Black Library<br/>black_format_str()"]
        RUFF["Ruff Binary<br/>find_ruff_bin()"]
        BDIFF["black_diff()"]
    end
    
    subgraph "Input/Output"
        CE["CodeExample<br/>source code"]
        RESULT["Formatted Code<br/>or Error"]
    end
    
    EC --> BM
    EC --> RC
    
    CE --> BF
    CE --> BC
    CE --> RF
    CE --> RCF
    
    BM --> BF
    BM --> BC
    RC --> RF
    RC --> RCF
    
    BF --> BLACK
    BC --> BLACK
    BC --> BDIFF
    RF --> RUFF
    RCF --> RUFF
    
    BC --> CD
    CD --> BDIFF
    
    BC --> FE
    RCF --> FE
    
    BF --> RESULT
    RF --> RESULT
    FE --> RESULT
```

Sources: [pytest_examples/lint.py:8-11](), [pytest_examples/config.py:33-39](), [pytest_examples/config.py:45-93]()

### Black Integration

Black is integrated as a library import, providing direct function access:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `black_format()` [pytest_examples/lint.py:70-78]() | Format code | Uses `black_format_str()`, handles print comment markers |
| `black_check()` [pytest_examples/lint.py:81-86]() | Validate formatting | Compares original vs formatted, generates diffs |

The `black_format()` function includes special handling for print output markers (`#>`) to prevent Black from reformatting them:

1. Replace `#>` with `# >` before formatting [pytest_examples/lint.py:72]()
2. Apply Black formatting via `black_format_str()` [pytest_examples/lint.py:73]()
3. Revert `# >` back to `#>` after formatting [pytest_examples/lint.py:75]()
4. Optionally remove double blank lines in Python files [pytest_examples/lint.py:76-77]()

Sources: [pytest_examples/lint.py:70-86]()

### Ruff Integration

Ruff is integrated via subprocess execution, using `find_ruff_bin()` to locate the Ruff executable [pytest_examples/lint.py:51]():

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `ruff_check()` [pytest_examples/lint.py:45-67]() | Run linting checks | stdout if successful, raises `FormatError` on violations |
| `ruff_format()` [pytest_examples/lint.py:24-43]() | Apply automatic fixes | Fixed code, with fallback error handling |

The subprocess execution at `ruff_check()` pipes the code through `stdin` using `Popen` [pytest_examples/lint.py:54-55]().

Sources: [pytest_examples/lint.py:24-67]()

## Configuration Translation

The `ExamplesConfig` dataclass provides a unified configuration interface that translates to tool-specific configurations:

```mermaid
flowchart TD
    EC["ExamplesConfig<br/>line_length=88<br/>quotes='single'<br/>target_version='py310'"]
    
    EC --> BM["black_mode()"]
    EC --> RC["ruff_config()"]
    
    BM --> BMP["BlackMode<br/>line_length=88<br/>string_normalization=False<br/>target_versions={PY310}"]
    
    RC --> RCP["Ruff CLI Args"]
    
    RCP --> ARG1["--target-version=py310"]
    RCP --> ARG2["--extend-select=Q"]
    RCP --> ARG3["--ignore=E501"]
    RCP --> ARG4["--config=/tmp/.../ruff.toml"]
    
    subgraph "Temporary Config File"
        TOML["ruff.toml<br/>flake8-quotes =<br/>{{'inline-quotes': 'single'}}"]
    end
    
    ARG4 --> TOML
```

Sources: [pytest_examples/config.py:33-39](), [pytest_examples/config.py:45-93]()

### Black Configuration

The `black_mode()` method creates a `BlackMode` object with parameters such as `line_length`, `target_versions`, `string_normalization`, and `magic_trailing_comma`.

Sources: [pytest_examples/config.py:33-39]()

### Ruff Configuration

The `ruff_config()` method generates CLI arguments and temporary configuration files for Ruff [pytest_examples/config.py:45-93](). For complex configurations (like quote enforcement), a temporary TOML file is created within a hash-based path to ensure configuration isolation across test runs.

Sources: [pytest_examples/config.py:45-93]()

## Check Mode Operations

Check mode validates code without modification. Both `black_check()` and `ruff_check()` raise `FormatError` exceptions when violations are detected [pytest_examples/lint.py:20](), [pytest_examples/lint.py:63](), [pytest_examples/lint.py:85]().

```mermaid
sequenceDiagram
    participant EE as "EvalExample"
    participant BC as "black_check()"
    participant RC as "ruff_check()"
    participant BL as "Black Library"
    participant RB as "Ruff Binary"
    
    EE->>BC: "Check CodeExample"
    BC->>BL: "black_format_str()"
    BL-->>BC: "Formatted code"
    
    alt "Code unchanged"
        BC-->>EE: "Success"
    else "Code differs"
        BC->>BC: "code_diff()"
        BC->>EE: "FormatError with diff"
    end
    
    EE->>RC: "Check CodeExample"
    RC->>RB: "ruff check - <stdin>"
    RB-->>RC: "stdout + return code"
    
    alt "Return code 0"
        RC-->>EE: "Success (stdout)"
    else "Return code 1"
        RC->>RC: "replace_offset()"
        RC->>EE: "FormatError with violations"
    else "Other error"
        RC->>EE: "RuntimeError"
    end
```

Sources: [pytest_examples/lint.py:45-67](), [pytest_examples/lint.py:81-86]()

### Black Check Implementation

The `black_check()` function formats the code using `black_format()`, compares the original source to the formatted version, and if different, calls `code_diff()` and raises `FormatError` [pytest_examples/lint.py:81-86]().

Sources: [pytest_examples/lint.py:81-86]()

### Ruff Check Implementation

The `ruff_check()` function executes Ruff as a subprocess with a 10-second timeout [pytest_examples/lint.py:55](). Line numbers from Ruff output are adjusted relative to the source file using `replace_offset()` [pytest_examples/lint.py:58-63]().

Sources: [pytest_examples/lint.py:45-67](), [tests/test_lint.py:24-32]()

## Format Mode Operations

Format mode applies automatic fixes and formatting to code examples.

```mermaid
graph LR
    CE["CodeExample<br/>source"]
    
    subgraph "Format Pipeline"
        RF["ruff_format()"]
        BF["black_format()"]
    end
    
    subgraph "Ruff Processing"
        RC1["ruff_check(--fix)"]
        RC2["ruff_check()"]
    end
    
    CE --> RF
    RF --> RC1
    
    RC1 -->|"Success"| RUFFED["Ruff-fixed code"]
    RC1 -->|"FormatError"| RC2
    RC2 -->|"Success"| ERR["Raise Exception"]
    RC2 -->|"FormatError"| RERAISE["Re-raise original error"]
    
    RUFFED --> BF
    BF --> FORMATTED["Black-formatted code"]
```

Sources: [pytest_examples/lint.py:24-43](), [pytest_examples/lint.py:70-78]()

### Ruff Format Implementation

The `ruff_format()` function implements a two-pass strategy where it first runs `ruff_check()` with `--fix` and `--exit-zero` arguments, falling back to a standard check if needed [pytest_examples/lint.py:24-43]().

Sources: [pytest_examples/lint.py:24-43]()

### Black Format Implementation

The `black_format()` function handles print comment markers (`#>`) via regular expression substitution before and after passing the source to `black_format_str()` [pytest_examples/lint.py:70-78]().

Sources: [pytest_examples/lint.py:70-78]()

## Error Reporting

When validation fails, the system generates detailed error messages with accurate line numbers and visual diffs.

### FormatError Exception

The `FormatError` class inherits from `ValueError` [pytest_examples/lint.py:20-21]() and is raised by both `black_check()` and `ruff_check()` when validation fails.

Sources: [pytest_examples/lint.py:20-21]()

### Line Number Offsetting

All error messages adjust line numbers relative to `example.start_line` via `replace_offset()` for Ruff [pytest_examples/lint.py:58-63]() and `replace_at_line()` for diff output [pytest_examples/lint.py:91-95]().

Sources: [pytest_examples/lint.py:58-63](), [pytest_examples/lint.py:91-95](), [tests/test_lint.py:24-32]()

### Code Diff Generation

The `code_diff()` function uses `black_diff()` after applying `sub_space()` if `white_space_dot` is enabled [pytest_examples/lint.py:88-102]().

Sources: [pytest_examples/lint.py:88-102](), [pytest_examples/config.py:30-31]()

Sources: [pytest_examples/lint.py:1-102]()

---

# Page: Code Execution and Print Capture

# Code Execution and Print Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/run_code.py](pytest_examples/run_code.py)

</details>



## Purpose and Scope

This document explains the code execution and print output capture system in pytest-examples. The `run_code` module (`[pytest_examples/run_code.py:34-96]()`) provides the infrastructure for executing Python code examples, capturing their print output, and inserting that output back into source files with special markers (`#>` for single-line output, `"""` for multi-line output).

Sources: `[pytest_examples/run_code.py:34-96]()`

## Execution Flow Overview

The `run_code()` function (`[pytest_examples/run_code.py:34-96]`) is the entry point for executing code examples. It orchestrates module loading, print mocking, execution, and error handling.

### High-Level Execution Sequence

```mermaid
sequenceDiagram
    participant Caller as "EvalExample"
    participant RC as "run_code()"
    participant IPS as "InsertPrintStatements"
    participant MPF as "MockPrintFunction"
    participant Module as "Example Module"
    participant AST as "AST Parser"
    
    Caller->>RC: "run_code(example, config, ...)"
    RC->>IPS: "Create InsertPrintStatements"
    RC->>Module: "importlib.util.spec_from_file_location()"
    RC->>Module: "importlib.util.module_from_spec()"
    
    RC->>IPS: "__enter__() - start print mock"
    IPS->>MPF: "patch('builtins.print')"
    
    RC->>Module: "exec_module()"
    
    loop "For each print() call"
        Module->>MPF: "print(...)"
        MPF->>MPF: "inspect.stack()[4]"
        MPF->>MPF: "_find_line_number()"
        MPF->>MPF: "Store PrintStatement"
    end
    
    opt "If call parameter provided"
        RC->>Module: "getattr(module, call)"
        RC->>Module: "to_call() or asyncio.run(to_call())"
    end
    
    RC->>IPS: "__exit__() - stop print mock"
    IPS->>MPF: "unpatch print()"
    
    Caller->>IPS: "check_print_statements()"
    IPS->>AST: "find_print_location()"
    AST-->>IPS: "(line, column)"
    IPS->>IPS: "_insert_print_statements()"
    IPS-->>Caller: "Updated code or None"
```

Sources: `[pytest_examples/run_code.py:34-96]()`

### Module Loading and Execution

The `run_code()` function (`[pytest_examples/run_code.py:34-96]`) uses Python's `importlib` infrastructure to dynamically load and execute code:

| Step | Implementation | Purpose |
|------|----------------|---------|
| Create spec | `importlib.util.spec_from_file_location('__main__', str(python_file))` | Define module metadata |
| Create module | `importlib.util.module_from_spec(spec)` | Instantiate module object |
| Inject globals | `module.__dict__.update(module_globals)` | Share state between examples |
| Execute | `spec.loader.exec_module(module)` | Run the code |
| Call function | `asyncio.run(to_call())` or `to_call()` | Execute optional entry point |

Sources: `[pytest_examples/run_code.py:64-85]()`

### Error Handling with Custom Tracebacks

When exceptions occur during execution, pytest-examples creates custom tracebacks that map back to the original source file locations using `create_example_traceback` (`[pytest_examples/traceback.py]`).

```mermaid
graph LR
    EXC["ExceptionRaised"]
    CATCH["CatchException"]
    TB["create_example_traceback()"]
    MAP["MapToOriginalLines"]
    RAISE["RaiseWithCustomTB"]
    
    EXC --> CATCH
    CATCH --> TB
    TB --> MAP
    MAP --> RAISE
```

Sources: `[pytest_examples/run_code.py:86-93]`, `[pytest_examples/traceback.py]()`

## Print Capture Mechanism

The `MockPrintFunction` class (`[pytest_examples/run_code.py:147-179]`) intercepts `print()` calls and captures their output along with location information.

### MockPrintFunction Architecture

```mermaid
classDiagram
    class MockPrintFunction {
        +Path file
        +list~PrintStatement~ statements
        +IncludePrint include_print
        +__call__(*args, sep, **kwargs)
        -_include_file(frame, args) bool
        -_find_line_number(frame) int
    }
    
    class PrintStatement {
        +int line_no
        +str sep
        +list~Arg~ args
        +__str__() str
    }
    
    class Arg {
        +str data
        +bool is_str
        +__init__(v)
        +format(config) str
    }
    
    class IncludePrint {
        <<callable>>
        +__call__(Path, FrameInfo, Sequence) bool
    }
    
    MockPrintFunction "1" --> "*" PrintStatement: "captures"
    PrintStatement "1" --> "*" Arg: "contains"
    MockPrintFunction --> IncludePrint: "uses for filtering"
```

Sources: `[pytest_examples/run_code.py:147-179]`, `[pytest_examples/run_code.py:99-127]`, `[pytest_examples/run_code.py:129-139]()`

### Frame Inspection for Location Discovery

The `MockPrintFunction` (`[pytest_examples/run_code.py:147-179]`) uses frame inspection to determine where each `print()` call originated:

1. **Stack Traversal**: Calls `inspect.stack()[parent_frame_id]` where `parent_frame_id = 4` (`[pytest_examples/run_code.py:30]`) to skip pytest-examples internal frames.
2. **File Filtering**: Checks if the frame's filename matches the example file using `_include_file()` (`[pytest_examples/run_code.py:163-167]`).
3. **Line Number Resolution**: If the immediate frame is not in the target file (e.g., print is in an imported function), walks up the frame stack using `f_back` until finding the correct file (`[pytest_examples/run_code.py:169-178]`).

Sources: `[pytest_examples/run_code.py:30]`, `[pytest_examples/run_code.py:156-178]()`

### Custom Include Filter

The `include_print` parameter (`[pytest_examples/run_code.py:31]`) allows custom filtering logic via the `IncludePrint` callable type.

Sources: `[pytest_examples/run_code.py:31]`, `[pytest_examples/run_code.py:163-167]()`

## Print Statement Management

The `InsertPrintStatements` class (`[pytest_examples/run_code.py:181-205]`) manages the lifecycle of print mocking and statement insertion.

### InsertPrintStatements Workflow

```mermaid
stateDiagram-v2
    [*] --> Created: "__init__()"
    Created --> Mocking: "__enter__()"
    Mocking --> Capturing: "patch('builtins.print')"
    Capturing --> Captured: "__exit__()"
    Captured --> Validation: "check_print_statements()"
    Captured --> Update: "updated_print_statements()"
    
    Validation --> Diff: "code_diff()"
    Diff --> Fail: "pytest.fail()"
    
    Update --> Insert: "_insert_print_statements()"
    Insert --> Format: "_insert_print_args()"
    Format --> Result: "Return updated code"
    
    Fail --> [*]
    Result --> [*]
```

Sources: `[pytest_examples/run_code.py:181-205]()`

### Context Manager Protocol

The `InsertPrintStatements` class implements the context manager protocol (`[pytest_examples/run_code.py:196-203]`) to safely manage print mocking via `patch('builtins.print', side_effect=self.print_func)`.

Sources: `[pytest_examples/run_code.py:196-203]()`

### Check vs Update Modes

The class provides two primary operations:
1. **Check Mode** (`check_print_statements()`): Validates that existing print markers match captured output.
2. **Update Mode** (`updated_print_statements()`): Returns the code with updated print markers.

Sources: `[pytest_examples/run_code.py:205-216]()`

## AST-Based Print Location Finding

To insert print output markers at the correct location (after the closing parenthesis of multi-line print statements), pytest-examples uses AST parsing (`[pytest_examples/run_code.py]`).

### AST Traversal Flow

```mermaid
graph TD
    START["find_print_location(example, line_no)"]
    PARSE["ast.parse(example.source)"]
    FIND["find_print(module, line_no)"]
    
    WITH_BODY["NodeHasBody"]
    FIND_BODY["find_print_in_body(body, line)"]
    
    EXPR["NodeIsExpr"]
    FIND_VAL["find_print(node.value, line)"]
    
    CALL["NodeIsCall"]
    CHECK_PRINT["func.id=='print'_and_lineno==line"]
    LAST_LINE["expr_last_line(node)"]
    RETURN["ReturnLineCol"]
    
    START --> PARSE
    PARSE --> FIND
    FIND --> WITH_BODY
    WITH_BODY -->|Yes| FIND_BODY
    WITH_BODY -->|No| EXPR
    EXPR -->|Yes| FIND_VAL
    EXPR -->|No| CALL
    CALL -->|Yes| CHECK_PRINT
    CHECK_PRINT -->|Yes| LAST_LINE
    LAST_LINE --> RETURN
```

Sources: `[pytest_examples/run_code.py:292-382]()`

## Print Statement Formatting

### Output Marker Syntax

pytest-examples uses two types of output markers:
- Single-line: `#> output`
- Multi-line: `"""\noutput\n"""`

Sources: `[pytest_examples/run_code.py:241-264]()`

### Insertion Logic

The insertion logic formats arguments using `print_callback`, joins them, checks length and newline presence, and inserts either single-line comments or triple-quoted blocks (`[pytest_examples/run_code.py:241-261]`).

```mermaid
graph TD
    START["_insert_print_args"]
    FORMAT["FormatEachArg"]
    JOIN["JoinArgs"]
    CHECK_NL{"HasNewline"}
    SINGLE["InsertSingleLine"]
    MULTI["InsertMultiLine"]
    
    START --> FORMAT
    FORMAT --> JOIN
    JOIN --> CHECK_NL
    CHECK_NL -->|No| SINGLE
    CHECK_NL -->|Yes| MULTI
```

Sources: `[pytest_examples/run_code.py:241-261]()`

### Special Value Handling

The `Arg` class (`[pytest_examples/run_code.py:99-127]`) handles special cases when converting print arguments to strings (e.g., sorting sets, redacting memory addresses).

Sources: `[pytest_examples/run_code.py:99-127]()`

### Black Formatting Integration

Non-string arguments are formatted using Black via `black_format()` (`[pytest_examples/run_code.py:119-126]`).

Sources: `[pytest_examples/run_code.py:119-126]()`

## Old Print Statement Removal

Before inserting new print output, the system removes any existing markers at that location using regex matching (`[pytest_examples/run_code.py:265-289]`).

Sources: `[pytest_examples/run_code.py:265-289]()`

## Module Globals Sharing

The `run_code()` function supports sharing state between sequential code examples via the `module_globals` parameter (`[pytest_examples/run_code.py:43]`, `[pytest_examples/run_code.py:72-73]`).

Sources: `[pytest_examples/run_code.py:43]`, `[pytest_examples/run_code.py:72-73]()`

## Integration Points

```mermaid
graph TB
    subgraph "pytest_examples/run_code.py"
        RC["run_code()"]
        IPS["InsertPrintStatements"]
        MPF["MockPrintFunction"]
    end
    
    subgraph "External Modules"
        EVAL["EvalExample"]
        LINT["black_format()"]
        TRACE["create_example_traceback()"]
        CONFIG["ExamplesConfig"]
    end
    
    EVAL -->|"Calls"| RC
    RC -->|"Uses"| IPS
    IPS -->|"Uses"| MPF
    RC -->|"Formats with"| LINT
    RC -->|"Creates TB with"| TRACE
    RC -->|"Configured by"| CONFIG
```

Sources: `[pytest_examples/run_code.py:1-26]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/config.py](pytest_examples/config.py)

</details>



This page documents the `ExamplesConfig` dataclass, which serves as the central configuration mechanism for `pytest-examples`. It covers how configuration options translate to Black and Ruff tool settings, the temporary configuration file management system, and how users set configuration in their tests. For practical usage options, see [Configuration Options](#4.4). For how configuration integrates with the linting system, see [Update Mode](#3.3).

## Overview

The configuration system provides a unified interface for controlling code formatting and linting behavior across both Black and Ruff. The `ExamplesConfig` dataclass consolidates all settings in one place, then translates them into tool-specific formats when needed. This abstraction allows users to configure both formatters consistently without understanding the details of each tool's configuration format.

Sources: [pytest_examples/config.py:1-93]()

## ExamplesConfig Dataclass

The `ExamplesConfig` dataclass is defined in [pytest_examples/config.py:19-93]() and serves as the single source of truth for all formatting and linting configuration.

```mermaid
classDiagram
    class ExamplesConfig {
        +int line_length
        +Literal quotes
        +bool magic_trailing_comma
        +Literal target_version
        +bool upgrade
        +bool isort
        +int|None ruff_line_length
        +list~str~|None ruff_select
        +list~str~|None ruff_ignore
        +bool white_space_dot
        +black_mode() BlackMode
        +ruff_config() tuple~str~
        +hash() str
    }
    
    class BlackMode {
        <<external>>
        +int line_length
        +set target_versions
        +bool string_normalization
        +bool magic_trailing_comma
    }
    
    class RuffCLI {
        <<external>>
        +list args
        +Path config_file
    }
    
    ExamplesConfig --> BlackMode : "black_mode() creates"
    ExamplesConfig --> RuffCLI : "ruff_config() creates args"
    ExamplesConfig --> TempFile : "hash() identifies"
    
    class TempFile {
        <<filesystem>>
        +Path location
        +str content
    }
```

**Diagram: ExamplesConfig Structure and Translation Methods**

The dataclass provides three key methods for translating configuration:
- `black_mode()` [pytest_examples/config.py:33-39](): Creates a Black `Mode` object with appropriate settings
- `ruff_config()` [pytest_examples/config.py:45-93](): Generates Ruff command-line arguments
- `hash()` [pytest_examples/config.py:41-43](): Creates a unique identifier for caching temporary files

Sources: [pytest_examples/config.py:19-93]()

## Configuration Options

The following table documents all configuration fields in `ExamplesConfig`:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `line_length` | `int` | `88` | Maximum line length for code formatting (Black's default) |
| `quotes` | `'single' \| 'double' \| 'either'` | `'either'` | Quote style preference; 'either' allows both styles |
| `magic_trailing_comma` | `bool` | `True` | If True, respect trailing commas to expand multi-line expressions |
| `target_version` | `'py37' \| 'py38' \| 'py39' \| 'py310' \| 'py311'` | `'py37'` | Python version for syntax compatibility |
| `upgrade` | `bool` | `False` | If True, enable Ruff's upgrade rules (UP category) |
| `isort` | `bool` | `False` | If True, enable Ruff's isort rules (I category) |
| `ruff_line_length` | `int \| None` | `None` | Override line length specifically for Ruff; if None, disables E501 |
| `ruff_select` | `list[str] \| None` | `None` | Additional Ruff rule categories to enable |
| `ruff_ignore` | `list[str] \| None` | `None` | Ruff rule codes to ignore |
| `white_space_dot` | `bool` | `False` | If True, replace spaces with `·` in diff output for visibility |

Sources: [pytest_examples/config.py:21-31](), [pytest_examples/eval_example.py:35-71]()

## Black Integration

The `black_mode()` method [pytest_examples/config.py:33-39]() translates `ExamplesConfig` fields into Black's native `Mode` object. This translation is straightforward:

```mermaid
flowchart LR
    subgraph "ExamplesConfig Fields"
        LL["line_length"]
        TV["target_version"]
        Q["quotes"]
        MTC["magic_trailing_comma"]
    end
    
    subgraph "BlackMode Fields"
        BLL["line_length"]
        BTV["target_versions (set)"]
        BSN["string_normalization"]
        BMTC["magic_trailing_comma"]
    end
    
    LL --> BLL
    TV -->|"BlackTargetVersion[target_version.upper()]"| BTV
    Q -->|"quotes == 'double'"| BSN
    MTC --> BMTC
    
    subgraph "Usage Sites"
        BF["black_format()"]
        BC["black_check()"]
    end
    
    BlackMode --> BF
    BlackMode --> BC
```

**Diagram: Black Configuration Translation**

The translation logic [pytest_examples/config.py:33-39]():
- `line_length` maps directly to Black's `line_length`
- `target_version` converts from string to Black's enum (e.g., `'py37'` → `BlackTargetVersion.PY37`)
- `quotes` determines `string_normalization`: if `quotes == 'double'`, normalization is enabled to convert single quotes to double
- `magic_trailing_comma` passes through unchanged

The resulting `BlackMode` is used by:
- `black_format()` [pytest_examples/lint.py:70-78]() when formatting code
- `black_check()` [pytest_examples/lint.py:81-85]() when validating formatting

Sources: [pytest_examples/config.py:33-39](), [pytest_examples/lint.py:70-85]()

## Ruff Integration

The `ruff_config()` method [pytest_examples/config.py:45-93]() is more complex, generating command-line arguments and optionally creating a temporary TOML configuration file.

```mermaid
flowchart TD
    Start["ExamplesConfig.ruff_config()"] --> InitLists["Initialize:<br/>config_lines = []<br/>select = []<br/>ignore = []<br/>args = []"]
    
    InitLists --> CheckLineLength{ruff_line_length<br/>is None?}
    CheckLineLength -->|Yes| IgnoreE501["ignore.append('E501')"]
    CheckLineLength -->|No| SetLineLength["args.append(--line-length=X)"]
    
    IgnoreE501 --> CheckSelect
    SetLineLength --> CheckSelect
    
    CheckSelect{ruff_select<br/>exists?} -->|Yes| ExtendSelect["select.extend(ruff_select)"]
    CheckSelect -->|No| CheckQuotes
    ExtendSelect --> CheckQuotes
    
    CheckQuotes{quotes ==<br/>'single'?} -->|Yes| AddQuoteRules["select.append('Q')<br/>config_lines.append(flake8-quotes)"]
    CheckQuotes -->|No| CheckTarget
    AddQuoteRules --> CheckTarget
    
    CheckTarget{target_version<br/>set?} -->|Yes| SetTarget["args.append(--target-version=X)"]
    CheckTarget -->|No| CheckUpgrade
    SetTarget --> CheckUpgrade
    
    CheckUpgrade{upgrade?} -->|Yes| AddUP["select.append('UP')"]
    CheckUpgrade -->|No| CheckIsort
    AddUP --> CheckIsort
    
    CheckIsort{isort?} -->|Yes| AddI["select.append('I')"]
    CheckIsort -->|No| CheckIgnore
    AddI --> CheckIgnore
    
    CheckIgnore{ruff_ignore<br/>exists?} -->|Yes| ExtendIgnore["ignore.extend(ruff_ignore)"]
    CheckIgnore -->|No| BuildArgs
    ExtendIgnore --> BuildArgs
    
    BuildArgs["Build --extend-select and --ignore args"] --> CheckConfigLines{config_lines<br/>not empty?}
    
    CheckConfigLines -->|Yes| CreateTempFile["Create temp file:<br/>/tmp/pytest-examples-ruff-config/<br/>{hash()}/ruff.toml"]
    CheckConfigLines -->|No| ReturnArgs
    CreateTempFile --> AddConfigArg["args.append(--config=path)"]
    AddConfigArg --> ReturnArgs["return tuple(args)"]
```

**Diagram: Ruff Configuration Generation Logic**

The method builds configuration in stages [pytest_examples/config.py:45-93]():

1. **Line Length Handling** [pytest_examples/config.py:52-57](): By default (`ruff_line_length=None`), E501 (line-too-long) is ignored since Black handles line length. If a specific Ruff line length is set, it's passed via `--line-length`.

2. **Rule Selection** [pytest_examples/config.py:59-73](): Builds the `select` list from multiple sources:
   - User-specified `ruff_select` rules
   - Quote enforcement (`Q` rules) if `quotes == 'single'`
   - Upgrade rules (`UP`) if `upgrade=True`
   - Import sorting (`I`) if `isort=True`

3. **Rule Ignoring** [pytest_examples/config.py:75-82](): Combines default ignores (E501) with user-specified `ruff_ignore`.

4. **TOML Configuration** [pytest_examples/config.py:84-91](): If any settings require TOML format (currently only `flake8-quotes` for single quote enforcement), a temporary configuration file is created.

Sources: [pytest_examples/config.py:45-93]()

## Temporary Configuration File Management

When certain Ruff settings require TOML configuration (e.g., `flake8-quotes` inline-quotes setting), `pytest-examples` creates temporary configuration files to avoid polluting the project directory.

```mermaid
flowchart LR
    subgraph "Config Hash Generation"
        EC["ExamplesConfig instance"]
        STR["str(config)"]
        MD5["MD5 hash"]
        HASH["8-char hex string"]
        
        EC -->|"str()"| STR
        STR -->|"hashlib.md5()"| MD5
        MD5 -->|"hexdigest()"| HASH
    end
    
    subgraph "File Path Construction"
        TEMP["/tmp or %TEMP%"]
        BASE["pytest-examples-ruff-config/"]
        HASHDIR["{hash}/"]
        FILE["ruff.toml"]
        
        TEMP --> BASE
        BASE --> HASHDIR
        HASHDIR --> FILE
    end
    
    HASH --> HASHDIR
    
    subgraph "File Creation Logic"
        CHECK{"File exists<br/>AND<br/>content matches?"}
        CREATE["mkdir -p parent<br/>write_text(config_toml)"]
        USE["Use existing file"]
        
        FILE --> CHECK
        CHECK -->|No| CREATE
        CHECK -->|Yes| USE
    end
    
    CREATE --> ARG["--config=/tmp/.../ruff.toml"]
    USE --> ARG
```

**Diagram: Temporary Ruff Configuration File Creation**

The process [pytest_examples/config.py:41-43](), [pytest_examples/config.py:84-91]():

1. **Hash Generation** [pytest_examples/config.py:41-43](): The `hash()` method creates an MD5 hash of the string representation of the entire `ExamplesConfig` instance. This ensures identical configurations share the same cache.

2. **Path Construction** [pytest_examples/config.py:86](): The file path is:
   ```
   {tempfile.gettempdir()}/pytest-examples-ruff-config/{config.hash()}/ruff.toml
   ```

3. **Conditional Writing** [pytest_examples/config.py:87-89](): The file is only written if:
   - It doesn't exist yet, OR
   - The existing content differs from the new content

4. **Argument Passing** [pytest_examples/config.py:91](): The path is passed to Ruff via `--config={config_file}`

This caching strategy ensures:
- Multiple test runs with the same config reuse the same file
- Different configs get separate files
- No cleanup is needed (files live in temp directory)
- Concurrent pytest runs with the same config share the file safely

Sources: [pytest_examples/config.py:41-43](), [pytest_examples/config.py:84-91]()

## Setting Configuration in Tests

Users interact with the configuration system through the `set_config()` method on the `EvalExample` fixture [pytest_examples/eval_example.py:35-71]().

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Fixture as "eval_example Fixture"
    participant Config as "ExamplesConfig"
    participant Run as "run_code()"
    participant Lint as "Lint Functions"
    
    Note over Fixture: Default config created<br/>in __init__
    
    Test->>Fixture: set_config(line_length=100, quotes='single')
    Fixture->>Config: Create ExamplesConfig(...)
    Fixture->>Fixture: self.config = new_config
    
    Test->>Fixture: run_print_check(example)
    Fixture->>Run: run_code(config=self.config)
    Note over Run: Uses config for<br/>line wrapping
    
    Test->>Fixture: lint(example)
    Fixture->>Lint: black_check(example, self.config)
    Lint->>Config: config.black_mode()
    Lint->>Lint: Apply Black with mode
    
    Fixture->>Lint: ruff_check(example, self.config)
    Lint->>Config: config.ruff_config()
    Lint->>Lint: Apply Ruff with args
```

**Diagram: Configuration Usage Flow**

The typical usage pattern:

1. **Fixture Initialization** [pytest_examples/eval_example.py:26-31](): When `eval_example` is created, it initializes with a default `ExamplesConfig()` instance.

2. **Optional Configuration** [pytest_examples/eval_example.py:35-71](): Tests call `set_config()` to override defaults. This method:
   - Accepts all configuration parameters
   - Creates a new `ExamplesConfig` instance
   - Replaces `self.config`

3. **Configuration Propagation**: The config is passed to:
   - `run_code()` [pytest_examples/eval_example.py:174]() for print statement line wrapping
   - `black_check()` [pytest_examples/eval_example.py:199]() for format validation
   - `black_format()` [pytest_examples/eval_example.py:235]() for code formatting
   - `ruff_check()` [pytest_examples/eval_example.py:214]() for linting
   - `ruff_format()` [pytest_examples/eval_example.py:252]() for auto-fixing

The `set_config()` method must be called before any evaluation methods to affect their behavior.

Sources: [pytest_examples/eval_example.py:26-31](), [pytest_examples/eval_example.py:35-71](), [pytest_examples/eval_example.py:174](), [pytest_examples/eval_example.py:199](), [pytest_examples/eval_example.py:214](), [pytest_examples/eval_example.py:235](), [pytest_examples/eval_example.py:252]()

## Configuration Lifecycle

The configuration flows through the system in a clear path from user specification to tool execution:

```mermaid
flowchart TD
    Default["Default ExamplesConfig<br/>created in EvalExample.__init__"]
    
    SetConfig{User calls<br/>set_config()?}
    Default --> SetConfig
    
    SetConfig -->|Yes| NewConfig["Create new ExamplesConfig<br/>with specified values"]
    SetConfig -->|No| UseDefault["Use default config"]
    
    NewConfig --> Store["self.config = new_config"]
    UseDefault --> Store
    
    Store --> Methods["Evaluation methods called:<br/>run(), lint(), format()"]
    
    Methods --> PassToRun["Pass config to run_code()"]
    Methods --> PassToBlack["Pass config to black_check/format()"]
    Methods --> PassToRuff["Pass config to ruff_check/format()"]
    
    PassToRun --> RunUse["Used for line_length<br/>in print wrapping"]
    
    PassToBlack --> BlackMode["config.black_mode()"]
    BlackMode --> BlackApply["black_format_str(mode=...)"]
    
    PassToRuff --> RuffConfig["config.ruff_config()"]
    RuffConfig --> HashCheck{Config needs<br/>TOML file?}
    HashCheck -->|Yes| TempFile["Create/reuse temp file<br/>using hash()"]
    HashCheck -->|No| DirectArgs["Use only CLI args"]
    TempFile --> RuffApply["Popen(ruff, ..., args)"]
    DirectArgs --> RuffApply
```

**Diagram: Configuration Lifecycle from Creation to Tool Execution**

Key stages:

1. **Initialization** [pytest_examples/eval_example.py:31](): Default config is created when `EvalExample` fixture is instantiated.

2. **Optional Override** [pytest_examples/eval_example.py:35-71](): User may call `set_config()` to customize.

3. **Method Propagation** [pytest_examples/eval_example.py:174](), [pytest_examples/eval_example.py:199](), [pytest_examples/eval_example.py:214](), [pytest_examples/eval_example.py:235](), [pytest_examples/eval_example.py:252](): Config is passed to all evaluation, linting, and formatting operations.

4. **Tool Translation**:
   - Black: `black_mode()` creates Mode object [pytest_examples/config.py:33-39]()
   - Ruff: `ruff_config()` creates CLI args and optional temp file [pytest_examples/config.py:45-93]()

5. **Execution**: Tools are invoked with translated configuration.

The config object itself is immutable once created (dataclass with no mutating methods), ensuring consistent behavior throughout a test.

Sources: [pytest_examples/eval_example.py:26-71](), [pytest_examples/config.py:33-39](), [pytest_examples/config.py:45-93]()

---

# Page: Pytest Plugin Integration

# Pytest Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/__init__.py](pytest_examples/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This document explains how pytest-examples integrates with the pytest framework through its plugin architecture. It covers the pytest hooks that register command-line options and customize output, the fixture system that provides `eval_example` for test functions, and the update workflow that collects and modifies source files when `--update-examples` is enabled.

For details on how examples are discovered, see [Discovery System](#2.1). For information on how examples are executed and validated, see [Evaluation Engine](#2.2).

---

## Plugin Registration

The pytest-examples plugin is automatically discovered by pytest through entry points defined in `pyproject.toml`. The plugin exposes its functionality through two pytest hooks and two fixtures, all defined in [pytest_examples/__init__.py:1-64]().

### Hook: pytest_addoption

The `pytest_addoption` hook [pytest_examples/__init__.py:16-31]() registers two command-line options with pytest:

- `--update-examples`: Enables update mode, allowing in-place file modifications
- `--update-examples-disable-summary`: Suppresses the summary output at test completion

```mermaid
graph LR
    A["pytest startup"] --> B["pytest_addoption(parser)"]
    B --> C["parser.getgroup('examples')"]
    C --> D["addoption(--update-examples)"]
    C --> E["addoption(--update-examples-disable-summary)"]
    D --> F["pytestconfig available"]
    E --> F
```

The hook uses `parser.getgroup('examples')` to create a logical grouping for these options in pytest's `--help` output. Both options use `action='store_true'` to create boolean flags.

Sources: [pytest_examples/__init__.py:16-31]()

### Hook: pytest_terminal_summary

The `pytest_terminal_summary` hook [pytest_examples/__init__.py:61-64]() customizes pytest's terminal output to display a summary of updated examples after all tests complete. This hook checks the module-level `summary` variable [pytest_examples/__init__.py:34]() and prints it if present.

The summary is only populated when `--update-examples` is enabled and at least one example was updated [pytest_examples/__init__.py:44-49](). The summary can be suppressed with `--update-examples-disable-summary` [pytest_examples/__init__.py:48-49]().

Sources: [pytest_examples/__init__.py:34-64]()

---

## Fixture Architecture

The plugin provides two fixtures that work together to collect examples for update and provide the evaluation interface to tests. This architecture uses pytest's scope mechanism to coordinate updates across multiple test functions.

### Fixture Dependency Graph

```mermaid
graph TB
    subgraph "Pytest Built-in Fixtures"
        tmppath["tmp_path<br/>(Path)"]
        request["request<br/>(FixtureRequest)"]
        config["pytestconfig<br/>(Config)"]
    end
    
    subgraph "pytest-examples Fixtures"
        exupdate["_examples_to_update<br/>(session-scoped)<br/>list[CodeExample]"]
        evalex["eval_example<br/>(function-scoped)<br/>EvalExample"]
    end
    
    subgraph "Test Function"
        testfn["test_find_examples(example, eval_example)"]
    end
    
    config --> exupdate
    tmppath --> evalex
    request --> evalex
    exupdate --> evalex
    evalex --> testfn
    
    exupdate -.yields.-> listobj["examples_to_update: list"]
    evalex -.yields.-> evalobj["EvalExample instance"]
    
    evalobj -.appends.-> listobj
```

Sources: [pytest_examples/__init__.py:37-58]()

### Session-Scoped Fixture: _examples_to_update

The `_examples_to_update` fixture [pytest_examples/__init__.py:37-49]() is session-scoped, meaning a single instance is created for the entire pytest run. This fixture:

1. Yields an empty list `examples_to_update` at session start [pytest_examples/__init__.py:42-43]()
2. Collects examples from all test functions during execution
3. Performs file modifications at session teardown (after yield) [pytest_examples/__init__.py:44-49]()
4. Generates and stores the summary string [pytest_examples/__init__.py:47-49]()

The fixture uses the `pytestconfig` fixture to check if `--update-examples` was enabled [pytest_examples/__init__.py:44](). If updates are required, it imports and calls `_modify_files` from `modify_files.py` to perform the actual file modifications [pytest_examples/__init__.py:45-47]().

Sources: [pytest_examples/__init__.py:37-51]()

### Function-Scoped Fixture: eval_example

The `eval_example` fixture [pytest_examples/__init__.py:52-58]() is function-scoped, creating a new `EvalExample` instance for each test function. This fixture:

1. Creates an `EvalExample` instance with `tmp_path` and `request` [pytest_examples/__init__.py:55]()
2. Yields the instance to the test function [pytest_examples/__init__.py:56]()
3. Collects examples marked for update from `eval_ex.to_update` [pytest_examples/__init__.py:57-58]()
4. Appends them to the session-scoped `_examples_to_update` list [pytest_examples/__init__.py:58]()

Sources: [pytest_examples/__init__.py:52-60]()

---

## Update Workflow

The update workflow coordinates actions across multiple pytest lifecycle phases, from test execution through session teardown to terminal output.

### Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Pytest as "pytest"
    participant AddOption as "pytest_addoption"
    participant SessionFix as "_examples_to_update"
    participant FuncFix as "eval_example"
    participant TestFn as "test_function"
    participant EvalEx as "EvalExample"
    participant Modify as "_modify_files"
    participant Summary as "pytest_terminal_summary"
    
    User->>Pytest: pytest --update-examples
    Pytest->>AddOption: Register hooks
    AddOption-->>Pytest: Options registered
    
    Pytest->>SessionFix: Setup session
    SessionFix-->>SessionFix: Create list[]
    
    loop For each test
        Pytest->>FuncFix: Setup function
        FuncFix->>EvalEx: EvalExample(tmp_path, request)
        FuncFix-->>TestFn: Yield EvalEx
        
        TestFn->>EvalEx: run_print_update(example)
        EvalEx-->>EvalEx: to_update.append(example)
        
        TestFn-->>FuncFix: Teardown
        FuncFix->>SessionFix: _examples_to_update.extend(eval_ex.to_update)
    end
    
    Pytest->>SessionFix: Teardown session
    
    alt --update-examples enabled
        SessionFix->>Modify: _modify_files(examples_to_update)
        Modify-->>Modify: Validate & update in place
        Modify-->>SessionFix: Return summary string
        SessionFix->>SessionFix: global summary = summary_
    end
    
    Pytest->>Summary: pytest_terminal_summary()
    
    alt summary exists
        Summary->>User: Print summary
    end
```

Sources: [pytest_examples/__init__.py:16-64]()

### File Modification Safety

Before modifying files in place, safety checks ensure file integrity, uniqueness, and correct conflict handling via helper utilities in the codebase.

Sources: [pytest_examples/__init__.py:37-51]()

---

## Command-Line Options

The plugin exposes two command-line options that control update behavior.

### --update-examples

Enables update mode, allowing pytest-examples to modify source files in place. This flag:

- Sets `pytestconfig.getoption('update_examples')` to `True` [pytest_examples/__init__.py:44]()
- Changes behavior in `eval_example` fixture to collect updates [pytest_examples/__init__.py:57-58]()
- Triggers file modification in session teardown [pytest_examples/__init__.py:44-47]()
- Displays a warning in help text about file modifications [pytest_examples/__init__.py:22-25]()

Usage:
```bash
pytest --update-examples
```

Sources: [pytest_examples/__init__.py:16-32]()

### --update-examples-disable-summary

Suppresses the summary output that normally appears after test completion. This is useful in CI environments or when running large test suites where the summary is not needed.

The flag prevents setting the `summary` global variable [pytest_examples/__init__.py:48-49](), which causes `pytest_terminal_summary` to skip printing [pytest_examples/__init__.py:63-64]().

Usage:
```bash
pytest --update-examples --update-examples-disable-summary
```

Sources: [pytest_examples/__init__.py:27-31](), [pytest_examples/__init__.py:48-49]()

---

## Test Case Example

The following test pattern demonstrates typical usage of the pytest integration:

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_find_examples(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.run_print_update(example)
    else:
        eval_example.run_print_check(example)
```

This pattern:
1. Uses `find_examples('.')` to discover all code examples in the current directory
2. Parametrizes the test to run once per example
3. Requests the `eval_example` fixture
4. Conditionally calls update or check methods based on the `--update-examples` flag via `eval_example.update_examples`

Sources: [pytest_examples/__init__.py:37-60]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a practical guide for using `pytest-examples` in your projects. It covers the fundamental workflows, common patterns, and test structures needed to validate and maintain code examples in your documentation.

For detailed installation and setup instructions, see [Getting Started](#3.1). For comprehensive configuration options, see [Configuration Options](#3.4). For architectural details about how the system works internally, see [Architecture](#2).

**Scope**: This page focuses on the user-facing API and common usage patterns. It does not cover internal implementation details (see [Internals](#6)) or development workflows (see [Development](#4)).

---

## Basic Workflow

The `pytest-examples` plugin operates through a standard pytest test structure. The core workflow involves three steps: discovery, evaluation, and validation/update.

### Test Lifecycle

```mermaid
flowchart TB
    START["Test Function"] --> DISCOVER["find_examples()"]
    DISCOVER --> PARAMETRIZE["@pytest.mark.parametrize"]
    PARAMETRIZE --> FIXTURE["eval_example fixture"]
    
    FIXTURE --> MODE{"eval_example.update_examples?"}
    
    MODE -->|"False (Check Mode)"| CHECK_PATH
    MODE -->|"True (Update Mode)"| UPDATE_PATH
    
    subgraph CHECK_PATH["Check Mode"]
        LINT["eval_example.lint()"]
        RUN_CHECK["eval_example.run_print_check()"]
        LINT --> RUN_CHECK
    end
    
    subgraph UPDATE_PATH["Update Mode"]
        FORMAT["eval_example.format()"]
        RUN_UPDATE["eval_example.run_print_update()"]
        FORMAT --> RUN_UPDATE
    end
    
    CHECK_PATH --> END["Test Complete"]
    UPDATE_PATH --> END
    
    DISCOVER -.returns.-> EXAMPLES["List[CodeExample]"]
    FIXTURE -.provides.-> EVAL["EvalExample instance"]
```

**Sources**: [README.md:29-106]()

---

## Core Components

### find_examples Function

The `find_examples()` function discovers code blocks in source files and returns them as `CodeExample` objects for parametrization:

```python
find_examples(*paths, **kwargs) -> list[CodeExample]
```

**Parameters**:
- `*paths`: File paths or directory paths to search
- Returns: List of `CodeExample` objects suitable for `@pytest.mark.parametrize`

### CodeExample Object

Each discovered code block is represented as a `CodeExample` dataclass containing:
- Source code text
- File path and line numbers
- Indentation level
- Configuration tags

### EvalExample Fixture

The `eval_example` fixture provides the evaluation interface with these key methods:

| Method | Purpose | Mode |
|--------|---------|------|
| `lint()` | Validate formatting with ruff and black | Check |
| `run()` | Execute code without output validation | Both |
| `run_print_check()` | Execute and validate print output | Check |
| `format()` | Apply black and ruff formatting | Update |
| `run_print_update()` | Execute and update print markers | Update |
| `set_config()` | Configure linting/formatting options | Both |

**Sources**: [README.md:29-38](), [README.md:74-82](), [README.md:93-106]()

---

## Usage Patterns

### Pattern 1: Lint and Run

The simplest pattern validates code formatting and executability:

```python
@pytest.mark.parametrize('example', find_examples('docs/'), ids=str)
def test_documentation(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run(example)
```

This pattern:
- Checks code against ruff and black rules
- Executes code to ensure it runs without errors
- Does not validate print output

**Sources**: [README.md:29-38]()

---

### Pattern 2: Print Validation

For documentation with print output markers (`#>`), use print validation:

```python
@pytest.mark.parametrize('example', find_examples('README.md'), ids=str)
def test_readme(example: CodeExample, eval_example: EvalExample):
    eval_example.run_print_check(example)
```

This pattern:
- Executes code examples
- Captures actual print output
- Compares against `#>` markers in the source
- Fails if output doesn't match

**Example print marker format**:
```python
print(add_two_things(1, 2))
#> 3
```

**Sources**: [README.md:42-82]()

---

### Pattern 3: Conditional Update

The most common production pattern supports both check and update modes:

```python
@pytest.mark.parametrize('example', find_examples('README.md'), ids=str)
def test_readme(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.format(example)
        eval_example.run_print_update(example)
    else:
        eval_example.lint(example)
        eval_example.run_print_check(example)
```

This pattern:
- **Check mode** (default): Validates formatting and print output
- **Update mode** (`--update-examples`): Formats code and updates print markers
- Used in CI/CD for validation
- Used locally for maintenance

**Sources**: [README.md:84-106]()

---

### Pattern 4: Custom Configuration

Apply custom linting/formatting rules per test:

```python
@pytest.mark.parametrize('example', find_examples('example/'), ids=str)
def test_with_config(example: CodeExample, eval_example: EvalExample):
    eval_example.set_config(line_length=50)
    eval_example.lint(example)
    eval_example.run_print_check(example)
```

Common configuration options:
- `line_length`: Maximum line length (default: 88)
- `quotes`: Quote style ('single' or 'double')
- `target_version`: Python version (e.g., 'py310')

For complete configuration reference, see [Configuration Options](#3.4).

**Sources**: [README.md:29-38]()

---

## Test Structure Patterns

### Single Source File

Test examples from a single file:

```python
@pytest.mark.parametrize('example', find_examples('docs/tutorial.md'), ids=str)
def test_tutorial(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run_print_check(example)
```

### Multiple Sources

Test examples from multiple files or directories:

```python
@pytest.mark.parametrize(
    'example', 
    find_examples('docs/', 'README.md', 'src/mylib/__init__.py'),
    ids=str
)
def test_all_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run(example)
```

### Docstring Examples

Test code examples embedded in Python docstrings:

```python
@pytest.mark.parametrize('example', find_examples('src/'), ids=str)
def test_docstrings(example: CodeExample, eval_example: EvalExample):
    eval_example.run_print_check(example)
```

This discovers code blocks in:
- Function docstrings
- Class docstrings
- Module docstrings

**Sources**: [README.md:29-57]()

---

## Integration with pytest

### Parametrization

The `find_examples()` function returns a list of `CodeExample` objects designed for `@pytest.mark.parametrize`:

```python
@pytest.mark.parametrize('example', find_examples('docs/'), ids=str)
```

The `ids=str` parameter uses the string representation of each `CodeExample` as the test ID, which includes the file path and line numbers for easy identification.

### Fixture Usage

The `eval_example` fixture is session-scoped and provides:
- Access to temporary directories via `eval_example.tmp_path`
- The `update_examples` flag via `eval_example.update_examples`
- Configuration methods via `eval_example.set_config()`
- Evaluation methods (`lint`, `run`, `format`, etc.)

### Expected Failures

Use pytest's `@pytest.mark.xfail` for examples that intentionally demonstrate errors:

```python
@pytest.mark.xfail(reason='Demonstrates error handling', strict=True)
@pytest.mark.parametrize('example', find_examples('docs/errors.md'), ids=str)
def test_error_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run(example)
```

**Sources**: [README.md:29-38]()

---

## Decision Guide

Use this flowchart to determine which methods to use in your tests:

```mermaid
flowchart TD
    START["Writing a test"] --> Q1{"Need to update<br/>documentation?"}
    
    Q1 -->|"Yes"| UPDATE_BRANCH["Use conditional pattern"]
    Q1 -->|"No"| Q2{"Need to validate<br/>print output?"}
    
    UPDATE_BRANCH --> UPDATE_CODE["if eval_example.update_examples:<br/>    format() + run_print_update()<br/>else:<br/>    lint() + run_print_check()"]
    
    Q2 -->|"Yes"| PRINT_BRANCH["Use run_print_check()"]
    Q2 -->|"No"| Q3{"Need formatting<br/>validation?"}
    
    Q3 -->|"Yes"| LINT_BRANCH["Use lint() + run()"]
    Q3 -->|"No"| RUN_ONLY["Use run() only"]
    
    PRINT_BRANCH --> CUSTOM{"Custom config<br/>needed?"}
    LINT_BRANCH --> CUSTOM
    RUN_ONLY --> CUSTOM
    UPDATE_CODE --> CUSTOM
    
    CUSTOM -->|"Yes"| CONFIG["Call set_config() first"]
    CUSTOM -->|"No"| DONE["Test complete"]
    CONFIG --> DONE
```

**Sources**: [README.md:24-106]()

---

## Command-Line Usage

### Running Tests

Standard pytest execution:

```bash
pytest tests/test_examples.py
```

### Update Mode

Enable file updates with the `--update-examples` flag:

```bash
pytest tests/test_examples.py --update-examples
```

This flag:
- Activates `eval_example.update_examples` flag
- Allows `format()` and `run_print_update()` to modify files
- Prints a summary of updated files at the end
- Should be used locally for maintenance, not in CI

For detailed update mode behavior, see [Update Mode](#3.3).

**Sources**: [README.md:88-106]()

---

## Method Reference Table

| Method | Check Mode | Update Mode | Purpose |
|--------|------------|-------------|---------|
| `lint(example)` | ✓ | - | Validate formatting with ruff and black |
| `run(example)` | ✓ | ✓ | Execute code, ignore print output |
| `run_print_check(example)` | ✓ | - | Execute code, validate print markers |
| `format(example)` | - | ✓ | Apply black and ruff formatting |
| `run_print_update(example)` | - | ✓ | Execute code, update print markers |
| `set_config(**kwargs)` | ✓ | ✓ | Configure linting/formatting options |

**Legend**:
- ✓ = Typically used in this mode
- \- = Not typically used in this mode

**Sources**: [README.md:24-106]()

---

## Child Pages

For more details on specific usage topics, see the following child sections:
- **Getting Started**: See [Getting Started](#3.1) for installation instructions, basic setup, first test creation, and understanding test output.
- **Writing Tests**: See [Writing Tests](#3.2) for structuring tests with `find_examples`, utilizing the `eval_example` fixture, handling markdown vs python types, and working with print markers.
- **Update Mode**: See [Update Mode](#3.3) for using `--update-examples` to auto-format code and update print outputs safely.
- **Configuration Options**: See [Configuration Options](#3.4) for reference on `line_length`, quotes, target versions, ruff/black settings, and `set_config()`.

**Sources**: [README.md:1-106]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/test_example.py](example/test_example.py)

</details>



This page provides installation instructions, basic setup, and guidance for writing your first test with `pytest-examples`. For detailed information about writing more complex tests, see [CI/CD Pipeline](#4.2). For configuration options, see [Configuration Options](#4.4).

## Purpose and Scope

This guide covers:
- Installing `pytest-examples` and its dependencies
- Understanding the pytest plugin integration
- Creating your first test file
- Running tests and interpreting output
- Basic validation modes (`lint` and `run`)

For information about using `--update-examples` to modify files, see [Dependencies and Build](#4.3). For architectural details about how the plugin works internally, see [Usage Guide](#3).

Sources: [README.md:8-16]()

## Installation

`pytest-examples` is distributed as a standard Python package and can be installed via `pip`:

```bash
pip install -U pytest-examples
```

This installs `pytest-examples` along with code formatting and linting tools such as `black` and `ruff`.

Sources: [README.md:10-21]()

## Plugin Registration

When `pytest-examples` is installed, it automatically registers itself as a pytest plugin. This means you don't need to manually activate the plugin — pytest will discover and load it automatically when you run tests, making fixtures like `eval_example` available.

```mermaid
flowchart LR
    INSTALL["pip install\npytest-examples"]
    PYTEST["pytest discovers\nplugins"]
    PLUGIN["pytest_examples\nmodule loaded"]
    FIXTURE["Fixtures available\neval_example"]
    
    INSTALL --> PYTEST
    PYTEST --> PLUGIN
    PLUGIN --> FIXTURE
```

**Diagram: Plugin Auto-Discovery Flow** - Shows how `pytest-examples` integrates into pytest's plugin discovery mechanism.

Sources: [README.md:30-38]()

## Core Components

Understanding the three core classes and functions is essential for writing tests:

```mermaid
graph TB
    subgraph Discovery["Discovery Phase"]
        find_examples["find_examples()"]
        CE["CodeExample"]
    end
    
    subgraph Test["Test Execution"]
        fixture["eval_example"]
        EE["EvalExample"]
    end
    
    subgraph Methods["Validation Methods"]
        lint["EvalExample.lint()"]
        run["EvalExample.run()"]
        run_print_check["EvalExample.run_print_check()"]
    end
    
    find_examples -->|"returns List[CodeExample]"| CE
    CE -->|"parametrize test"| fixture
    fixture -->|"provides"| EE
    EE --> lint
    EE --> run
    EE --> run_print_check
```

**Diagram: Core Component Relationships** - The `find_examples` function discovers code blocks and creates `CodeExample` objects. The `eval_example` fixture provides an `EvalExample` instance for validating examples.

Sources: [README.md:29-38]()

### CodeExample

`CodeExample` is a dataclass that represents a single code block discovered in a markdown file or Python docstring, storing attributes like source code text, file path, and line numbers [README.md:30-38]().

### EvalExample

`EvalExample` is the main orchestration class that provides methods for validating code examples such as `lint()`, `run()`, and `run_print_check()` [README.md:35-37,80-82]().

### find_examples

`find_examples()` is the discovery function that scans files and directories to extract code blocks into `CodeExample` objects [README.md:34]().

Sources: [README.md:30-38]()

## Creating Your First Test

Create a test file (e.g., `test_examples.py`) with a basic test structure:

```python
import pytest
from pytest_examples import find_examples, CodeExample, EvalExample


@pytest.mark.parametrize('example', find_examples('foo_dir', 'bar_file.py'), ids=str)
def test_docstrings(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run(example)
```

This test:
1. Uses `find_examples('foo_dir', 'bar_file.py')` to discover all code blocks in the specified paths [README.md:34]()
2. Parametrizes the test so each code block runs as a separate test case [README.md:34]()
3. Uses the `eval_example` fixture to access validation methods [README.md:35]()
4. Calls `eval_example.lint()` to check code formatting and `eval_example.run()` to execute the code [README.md:36-37]()

Sources: [README.md:29-38]()

### Test Structure Breakdown

```mermaid
flowchart TD
    decorator["pytest.mark.parametrize"]
    find["find_examples"]
    examples["CodeExample"]
    
    test["test_docstrings"]
    param_example["example: CodeExample"]
    fixture_eval["eval_example: EvalExample"]
    
    lint_call["EvalExample.lint"]
    run_call["EvalExample.run"]
    
    decorator --> find
    find --> examples
    examples -->|"each becomes"| param_example
    
    test --> param_example
    test --> fixture_eval
    
    param_example --> lint_call
    fixture_eval --> lint_call
    
    param_example --> run_call
    fixture_eval --> run_call
```

**Diagram: Test Function Anatomy** - Shows how pytest's `parametrize` decorator, `find_examples`, and `eval_example` work together in a test function.

Sources: [README.md:34-37]()

## Running Tests

Execute your tests using pytest:

```bash
pytest test_examples.py
```

Or run all tests in your test directory:

```bash
pytest
```

Sources: [README.md:34-38]()

### Test Discovery and Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant pytest
    participant plugin["pytest_examples"]
    participant find["find_examples()"]
    participant test["test_docstrings"]
    participant fixture["eval_example"]
    
    User->>pytest: "pytest test_examples.py"
    pytest->>plugin: "Load plugin"
    plugin->>pytest: "Register fixtures"
    
    pytest->>test: "Collect test"
    test->>find: "find_examples()"
    find-->>test: "List[CodeExample]"
    
    loop "For each CodeExample"
        pytest->>fixture: "Create EvalExample instance"
        fixture-->>pytest: "eval_example"
        pytest->>test: "Run test(example, eval_example)"
        test->>fixture: "EvalExample.lint(example)"
        test->>fixture: "EvalExample.run(example)"
    end
```

**Diagram: Test Execution Sequence** - Complete flow from running pytest to executing validation methods on each discovered example.

Sources: [README.md:29-38]()

## Validation Modes

`pytest-examples` provides primary validation methods implemented on `EvalExample`:

### Lint Only

```python
eval_example.lint(example)
```

Validates that code formatting matches `Black` and `Ruff` standards without executing the code [README.md:11,36]().

### Run Only

```python
eval_example.run(example)
```

Executes the code example to ensure it runs without errors [README.md:12,37]().

### Run with Print Checking

```python
eval_example.run_print_check(example)
```

Executes the code and validates that print output matches expected markers (e.g., `#> output`) in the source [README.md:13,42-69,81]().

Sources: [README.md:10-15,35-37,80-82]()

## Example Test Files

As demonstrated in `example/test_example.py`, you can test markdown documentation, docstrings, and even Python source files themselves via introspection [example/test_example.py:1-46]().

```python
@pytest.mark.parametrize('example', find_examples('example/test_example.py'), ids=str)
def test_python_self(example: CodeExample, eval_example: EvalExample):
    """
    Test this code.
    ```py
    print('this is introspection!')
    #> this is introspection!
    ```
    """
    eval_example.lint(example)
    eval_example.run_print_check(example)
```

Sources: [example/test_example.py:24-35]()

---

# Page: Writing Tests

# Writing Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_insert_print.py](tests/test_insert_print.py)
- [tests/test_run_examples.py](tests/test_run_examples.py)

</details>



This document explains how to write tests for code examples using `pytest_examples`. It covers test structure, using the `find_examples` function and `eval_example` fixture, handling different code sources (Markdown and Python docstrings), and validating print output with markers.

---

## Basic Test Structure

Tests using `pytest_examples` follow a standard pattern: use `find_examples()` to discover code examples, parametrize them into test cases, and validate them using the `eval_example` fixture.

**Minimal Test Example:**

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_find_run_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.run(example)
```

This pattern:
1. Discovers all code examples in the current directory using `find_examples('.')`
2. Creates a parametrized test case for each example using `@pytest.mark.parametrize`
3. Uses `ids=str` to generate readable test names based on file paths and line numbers
4. Receives each discovered block as a `CodeExample` instance
5. Executes the example via the `eval_example` fixture (`EvalExample.run`)

Sources: [tests/test_run_examples.py:8-15](), [tests/test_run_examples.py:39-48]()

---

## Test Structure and Lifecycle

The following diagram illustrates how pytest-examples integrates with pytest to create and execute test cases, bridging test definitions to `find_examples` and `EvalExample`.

```mermaid
flowchart TD
    subgraph "Test Definition Space"
        TD["test_find_run_examples()"]
        FE["find_examples(path=\".\")"]
        TD -->|uses| FE
    end
    
    subgraph "Discovery Phase"
        FE --> CE1["CodeExample<br/>(file1.md:1-10)"]
        FE --> CE2["CodeExample<br/>(file2.py:20-30)"]
    end
    
    subgraph "Test Execution"
        CE1 --> T1["test_name[file1.md:1-10]"]
        CE2 --> T2["test_name[file2.py:20-30]"]
        
        T1 --> EE1["EvalExample<br/>(eval_example fixture)"]
        T2 --> EE2["EvalExample<br/>(eval_example fixture)"]
    end
    
    subgraph "Validation"
        EE1 --> V1["run() / lint() /<br/>run_print_check()"]
        EE2 --> V2["run() / lint() /<br/>run_print_check()"]
    end
    
    V1 --> R1["Pass/Fail"]
    V2 --> R2["Pass/Fail"]
```

Sources: [tests/test_run_examples.py:18-51](), [pytest_examples/parse.py:1-50]()

---

## Using find_examples

The `find_examples()` function discovers code examples from specified paths, returning a list of `CodeExample` instances that pytest parametrizes into individual test cases.

**Path Specifications:**

| Pattern | Description | Example |
|---------|-------------|---------|
| `'.'` | Current directory and subdirectories | All examples in project |
| `'example/README.md'` | Specific file | Examples from one file |
| `'example/'` | Specific directory | Examples in directory tree |
| `'example/test_example.py'` | Python file with docstrings | Docstring examples |

**Examples from test files:**

```python
# Test all examples in current directory
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_all_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run(example)

# Test examples from specific file
@pytest.mark.parametrize('example', find_examples('example/README.md'), ids=str)
def test_readme_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.run_print_check(example)

# Test examples from Python docstrings
@pytest.mark.parametrize('example', find_examples('example/test_example.py'), ids=str)
def test_python_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run_print_check(example)
```

The `ids=str` parameter generates test IDs like `test_name[file.md:10-20]` based on `CodeExample.__str__()`.

Sources: [tests/test_run_examples.py:12-14](), [pytest_examples/parse.py:1-80]()

---

## Using the eval_example Fixture

The `eval_example` fixture yields an instance of `EvalExample`, which provides core validation and execution methods.

```mermaid
graph TD
    EE["EvalExample<br/>(eval_example fixture)"]
    
    EE --> RUN["run(example)<br/>Execute code"]
    EE --> LINT["lint(example)<br/>Check with ruff + black"]
    EE --> LRUFF["lint_ruff(example)<br/>Check with ruff only"]
    EE --> LBLACK["lint_black(example)<br/>Check with black only"]
    EE --> FORMAT["format(example)<br/>Format with black + ruff"]
    EE --> RPC["run_print_check(example)<br/>Execute and validate prints"]
    EE --> RPU["run_print_update(example)<br/>Captures print output"]
    
    RUN --> DESC1["Executes code<br/>No formatting/validation"]
    LINT --> DESC2["Both linters<br/>Commonly used"]
    FORMAT --> DESC3["Auto-fix formatting<br/>Used with --update-examples"]
    RPC --> DESC4["Validates print markers<br/>Default mode"]
    RPU --> DESC5["Captures print output<br/>Update mode"]
```

Sources: [tests/test_run_examples.py:46](), [pytest_examples/eval_example.py:1-100]()

---

## Common Test Patterns

### Pattern 1: Execute and Lint
```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run(example)
```
Sources: [tests/test_run_examples.py:8-15]()

### Pattern 2: Check Print Output
```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint(example)
    eval_example.run_print_check(example)
```
Sources: [tests/test_run_examples.py:293-339]()

### Pattern 3: Update Mode Support
```python
@pytest.mark.parametrize('example', find_examples('example/README.md'), ids=str)
def test_insert_print(example: CodeExample, eval_example: EvalExample):
    eval_example.set_config(line_length=50)
    if eval_example.update_examples:
        eval_example.format(example)
        eval_example.run_print_update(example)
    else:
        eval_example.lint(example)
        eval_example.run_print_check(example)
```
Sources: [pytest_examples/eval_example.py:1-120]()

---

## Testing Different Code Sources

```mermaid
graph LR
    subgraph "Markdown Files"
        MD["file.md"]
        MD --> CB1["```py block"]
        CB1 --> CE1["CodeExample<br/>(file.md:3-6)"]
    end
    
    subgraph "Python Files"
        PY["file.py"]
        PY --> DOC["Docstring with<br/>```py block"]
        DOC --> CE2["CodeExample<br/>(file.py:10-13)"]
    end
    
    CE1 --> FE["find_examples()"]
    CE2 --> FE
    
    FE --> PARAM["pytest.mark.parametrize"]
    PARAM --> TEST["test_find_run_examples"]
```

Sources: [pytest_examples/parse.py:1-100]()

---

## Working with Print Output

Print statements are validated against embedded markers: single-line comments (`#>`) and multi-line strings (`"""`).

```mermaid
sequenceDiagram
    participant Test as "test_find_run_examples"
    participant EE as "EvalExample"
    participant RC as "run_code module"
    participant IPS as "InsertPrintStatements"
    
    Test->>EE: run_print_check(example)
    EE->>RC: Execute code with MockPrintFunction
    RC->>IPS: Parse AST for print locations via find_print_location()
    IPS->>IPS: Find print statements and markers
    
    loop For each print
        RC->>RC: Execute and capture output
        RC->>IPS: Compare actual vs marker
        alt Output matches
            IPS-->>RC: Continue
        else Output differs
            IPS-->>RC: Raise FormatError with diff
        end
    end
    
    RC-->>EE: Validation complete
    EE-->>Test: Pass or raise exception
```

Sources: [tests/test_insert_print.py:140-143](), [pytest_examples/run_code.py:1-100]()

---

## Advanced Configuration

### Setting Configuration Options
Use `eval_example.set_config()` or access `eval_example.config` directly to tune settings like `line_length` or `white_space_dot`.

Sources: [tests/test_run_examples.py:189]()

---

## Error Reporting and Tracebacks

When code examples fail, `pytest_examples` formats tracebacks to point directly to source files and line numbers.

Sources: [tests/test_run_examples.py:53-62]()

---

# Page: Update Mode

# Update Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cases_update/python_class.py](tests/cases_update/python_class.py)
- [tests/cases_update/simple.py](tests/cases_update/simple.py)
- [tests/cases_update/use_globals.md](tests/cases_update/use_globals.md)
- [tests/test_update.py](tests/test_update.py)
- [tests/test_update_examples_dir.py](tests/test_update_examples_dir.py)

</details>



## Purpose and Scope

Update Mode allows `pytest-examples` to automatically modify source files to reflect the actual output of executed code examples and format code properly. When enabled via command-line flags, the plugin executes code examples, captures their printed output, and updates the source files in-place with corrected print output markers (`#>`) and formatting applied by `EvalExample.format()` or `EvalExample.lint()`.

This mode is designed for maintaining documentation and docstring examples by automating the tedious process of manually updating code outputs when behavior changes. 

Sources: [tests/test_update.py:4-63](), [tests/cases_update/python_class.py:28-36]()

---

## Activating Update Mode

Update Mode is activated by passing the `--update-examples` flag when running pytest:

```bash
pytest --update-examples
```

Additionally, the summary output printed at the end of a test run can be suppressed using `--update-examples-disable-summary`:

```bash
pytest --update-examples --update-examples-disable-summary
```

**Warning:** Because Update Mode modifies files in-place on disk, always ensure your working directory is committed to version control before executing tests with `--update-examples`.

Sources: [tests/test_update.py:58-62]()

---

## Update Workflow

Update Mode collects code examples during test execution when update methods are invoked, and applies modifications during session teardown.

```mermaid
sequenceDiagram
    participant Test as "test_update_files"
    participant Example as "CodeExample"
    participant Eval as "EvalExample"
    participant Update as "run_print_update"
    
    Test->>Eval: "find_examples('.') yields example"
    Eval->>Update: "eval_example.run_print_update(example)"
    Update->>Example: "Execute code & capture output"
    Update->>Eval: "Queue example for update"
```
Sources: [tests/test_update.py:45-54]()

### Collection and Execution Phase

During test execution, test functions check `eval_example.update_examples` to branch between check mode and update mode. When `EvalExample.run_print_update()` is called, the plugin executes the example code, captures standard output, and queues the `CodeExample` for file modification.

Sources: [tests/test_update.py:45-54](), [tests/cases_update/simple.py:24-28]()

---

## Writing Tests for Update Mode

Tests should be structured to support both check mode (default) and update mode using conditional branching on `eval_example.update_examples`.

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_find_examples(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.lint(example)
        eval_example.run_print_update(example, call='main')
    else:
        eval_example.lint(example)
        eval_example.run(example)
```

Sources: [tests/test_update.py:45-54]()

### Passing State Between Examples

When examples in a document or module depend on shared state, `module_globals` can be passed to `run_print_update()` and accumulated across test iterations:

```python
examples_globals = {}

@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_find_examples(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        m_dict = eval_example.run_print_update(example, module_globals=examples_globals)
        examples_globals.update(m_dict)
```

Sources: [tests/cases_update/use_globals.md:18-30]()

---

## Safety Mechanisms

Update Mode enforces strict safety validations to prevent conflicting file modifications across multiple tests or groups.

### Duplicate Example Detection

If the same `CodeExample` is targeted for update across separate test functions, a `RuntimeError` is raised:

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_a(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.run_print_update(example)

@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_b(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.run_print_update(example)  # Raises RuntimeError
```

Sources: [tests/test_update.py:96-132]()

### Duplicate File in Different Groups

Similarly, updating the same underlying source file across separate test groups triggers a `RuntimeError` to prevent race conditions and conflicting writes.

Sources: [tests/test_update.py:134-171]()

---

## Update Mode Behavior

### Diagram: Natural Language Space to Code Entity Space (Update Architecture)

```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        DocUpdate["Automatic Documentation Update"]
        SafetyChecks["Conflict Prevention & Safety"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FindEx["find_examples()"]
        EvalEx["EvalExample"]
        RunUpdate["EvalExample.run_print_update()"]
        LintEx["EvalExample.lint()"]
        FormatEx["EvalExample.format()"]
    end

    DocUpdate --> FindEx
    FindEx --> EvalEx
    EvalEx --> RunUpdate
    EvalEx --> LintEx
    EvalEx --> FormatEx
    SafetyChecks --> RunUpdate
```
Sources: [tests/test_update.py:45-54](), [tests/cases_update/python_class.py:28-36]()

### Example Transformation

When `run_print_update()` executes, code is evaluated, and print output markers (`#>`) are inserted or updated in-place:

**Before Update:**
```python
print("this is the first example")
```

**After Update:**
```python
print("this is the first example")
#> this is the first example
```

Sources: [tests/test_update.py:64-78]()

---

## Best Practices

1. **Commit Code Before Updating:** Always stage or commit changes in version control (`git commit`) before running `pytest --update-examples`.
2. **Dual-Mode Test Design:** Use `if eval_example.update_examples:` conditionals to allow tests to run in both CI validation checks and local update workflows.
3. **Format Before Update:** Call `eval_example.lint(example)` or `eval_example.format(example)` prior to running `run_print_update()` to ensure clean code formatting.

Sources: [tests/test_update.py:45-54](), [tests/cases_update/python_class.py:34-36]()

---

## Integration with Test Infrastructure

The test suite validates update behavior using case files located under `tests/cases_update/`. These files define test inputs, expected output blocks, and test scripts executed via `tests/test_update_examples_dir.py`.

```mermaid
flowchart LR
    subgraph TestCases["tests/cases_update/"]
        CaseFile["python_class.py<br/>use_globals.md<br/>simple.py"]
    end

    subgraph Runner["tests/test_update_examples_dir.py"]
        ParseCases["find_cases()"]
        RunPytest["test_cases_update()"]
    end

    CaseFile --> ParseCases
    ParseCases --> RunPytest
```
Sources: [tests/test_update_examples_dir.py:7-47](), [tests/cases_update/simple.py:1-28]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/config.py](pytest_examples/config.py)

</details>



## Purpose and Scope

This page provides a comprehensive reference for configuring pytest-examples through the `ExamplesConfig` system defined in `pytest_examples/config.py`. It documents all available configuration options, their default values, and how they translate into settings for Black and Ruff during code linting and formatting.

Sources: [pytest_examples/config.py:1-93]()

## Overview

Configuration in pytest-examples is managed through the `ExamplesConfig` dataclass and exposed to users via the `EvalExample.set_config()` method. Configuration controls how code examples are linted and formatted:

- **Black**: Line length, quote style, trailing commas, target Python version via `black_mode()`
- **Ruff**: Rule selection/ignoring, line length, target version, upgrade rules, import sorting via `ruff_config()`

All configuration is test-scoped, meaning different tests can use distinct configurations by calling `set_config()` on their `eval_example` fixture.

Sources: [pytest_examples/config.py:19-93]()

## Configuration Architecture

```mermaid
graph TB
    subgraph "UserTestCode"
        TEST["test_example"]
        FIXTURE["eval_example fixture"]
    end
    
    subgraph "pytest_examples/config.py"
        SET_CONFIG["EvalExample.set_config"]
        EXAMPLES_CONFIG["ExamplesConfig"]
        BLACK_MODE["black_mode"]
        RUFF_CONFIG["ruff_config"]
    end
    
    subgraph "ExternalTools"
        BLACK["Black library"]
        RUFF["Ruff binary"]
    end
    
    TEST --> FIXTURE
    FIXTURE --> SET_CONFIG
    SET_CONFIG --> EXAMPLES_CONFIG
    
    EXAMPLES_CONFIG --> BLACK_MODE
    EXAMPLES_CONFIG --> RUFF_CONFIG
    
    BLACK_MODE --> BLACK
    RUFF_CONFIG --> RUFF
```

Sources: [pytest_examples/config.py:19-93]()

## Configuration Options Reference

### Core Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `line_length` | `int` | `DEFAULT_LINE_LENGTH` | Maximum line length for code formatting. Applied to both Black and print statement wrapping. |
| `quotes` | `Literal['single', 'double', 'either']` | `'either'` | Quote style enforcement. `'double'` uses Black's string normalization. `'single'` enables Ruff's Q rules. `'either'` disables quote normalization. |
| `magic_trailing_comma` | `bool` | `True` | Whether Black should respect trailing commas as a signal to format items one-per-line. |
| `target_version` | `Literal['py37', 'py38', 'py39', 'py310', 'py311']` | `'py37'` | Target Python version for syntax features. Affects both Black and Ruff. |

Sources: [pytest_examples/config.py:20-24]()

### Ruff-Specific Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `upgrade` | `bool` | `False` | Enable Ruff's UP (pyupgrade) rules to modernize code syntax. |
| `isort` | `bool` | `False` | Enable Ruff's I (isort) rules to sort imports. |
| `ruff_line_length` | `int \| None` | `None` | Override Ruff's line length. When `None`, E501 (line-too-long) is disabled, deferring to Black. |
| `ruff_select` | `list[str] \| None` | `None` | Additional Ruff rules to extend the default selection. |
| `ruff_ignore` | `list[str] \| None` | `None` | Ruff rules to ignore. |

Sources: [pytest_examples/config.py:25-29]()

### Display Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `white_space_dot` | `bool` | `False` | If `True`, replace spaces with `·` in example diffs. |

Sources: [pytest_examples/config.py:30-31]()

## Using `set_config()`

The `set_config()` method is called on the `eval_example` fixture within test functions to adjust parsing, linting, and execution parameters:

```python
def test_my_example(eval_example):
    eval_example.set_config(
        line_length=100,
        quotes='single',
        target_version='py310'
    )
```

Configuration must be set before executing evaluation methods (`run`, `lint`, `format`, etc.). The configuration instance is stored in `eval_example.config`.

Sources: [pytest_examples/config.py:19-31]()

## Black Configuration Translation

```mermaid
graph LR
    subgraph "ExamplesConfig Fields"
        LL["line_length"]
        TV["target_version"]
        Q["quotes"]
        MTC["magic_trailing_comma"]
    end
    
    subgraph "pytest_examples/config.py"
        BM["black_mode"]
    end
    
    subgraph "Black Mode"
        BM_LL["line_length"]
        BM_TV["target_versions"]
        BM_SN["string_normalization"]
        BM_MTC["magic_trailing_comma"]
    end
    
    LL --> BM
    BM --> BM_LL
    
    TV --> BM
    BM --> BM_TV
    
    Q --> BM
    BM --> BM_SN
    
    MTC --> BM
    BM --> BM_MTC
```

The `black_mode()` method translates `ExamplesConfig` attributes into a `BlackMode` instance:
- `line_length`: Mapped directly to `line_length`.
- `target_version`: Converted to a set containing `BlackTargetVersion`.
- `string_normalization`: Enabled (`True`) when `quotes == 'double'`.
- `magic_trailing_comma`: Mapped directly.

Sources: [pytest_examples/config.py:33-39]()

## Ruff Configuration Translation

The `ruff_config()` method generates command-line arguments and temporary configuration files for Ruff executions.

```mermaid
graph TB
    subgraph "ExamplesConfig Attributes"
        RLL["ruff_line_length"]
        RS["ruff_select"]
        RI["ruff_ignore"]
        Q["quotes"]
        TV["target_version"]
        UPG["upgrade"]
        ISO["isort"]
    end
    
    subgraph "pytest_examples/config.py"
        RC["ruff_config"]
    end
    
    subgraph "Generated Arguments"
        LL_ARG["--line-length=X"]
        TV_ARG["--target-version=pyXX"]
        SEL_ARG["--extend-select=..."]
        IGN_ARG["--ignore=..."]
        CFG_ARG["--config=temp.toml"]
    end
    
    RLL -->|if not None| RC
    TV --> RC
    RS --> RC
    RI --> RC
    Q -->|if 'single'| RC
    UPG -->|if True| RC
    ISO -->|if True| RC
    
    RC --> LL_ARG
    RC --> TV_ARG
    RC --> SEL_ARG
    RC --> IGN_ARG
    RC --> CFG_ARG
```

### Line Length and Rules Handling
- **`ruff_line_length`**: When `None`, `E501` is appended to `ignore` to prevent line-length conflicts with Black. When specified, `--line-length` is passed to Ruff.
- **`quotes`**: When set to `'single'`, `Q` is added to `select`, and a temporary `ruff.toml` file configures `flake8-quotes`.
- **`upgrade` & `isort`**: When `True`, `UP` and `I` are added to `select`, respectively.

Sources: [pytest_examples/config.py:45-93]()

## Configuration Persistence and Caching

Configuration hashing is implemented via the `hash()` method, which generates an MD5 hash of the stringified `ExamplesConfig` instance:

```python
    def hash(self) -> str:
        return hashlib.md5(str(self).encode()).hexdigest()
```

This hash is utilized to cache temporary Ruff configuration files under a unique directory in the system temporary folder:
```python
config_file = Path(tempfile.gettempdir()) / 'pytest-examples-ruff-config' / self.hash() / 'ruff.toml'
```

Sources: [pytest_examples/config.py:41-43](), [pytest_examples/config.py:85-90]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level overview of the development environment, project structure, and contribution workflows for `pytest-examples`. It introduces the foundational tools, project layout, and links to specialized child pages for deep dives into testing, continuous integration, and packaging.

For detailed information, see:
- Testing infrastructure and test suites: see [Testing](#4.1)
- Continuous integration, pre-commit hooks, and releases: see [CI/CD Pipeline](#4.2)
- Dependency management, pyproject.toml, and build system: see [Dependencies and Build](#4.3)

---

## Purpose and Scope

This document serves as an entry point for contributors working on `pytest-examples`. It covers the high-level project layout, development environment bootstrap using `uv`, common developer tasks (`format`, `lint`, `test`), and pointers to comprehensive subsystem documentation.

Sources: [pyproject.toml:1-102](), [Makefile:1-48]()

---

## Project Structure

The repository follows a standard Python project layout, separating source code under `pytest_examples/`, tests under `tests/`, and build/tool configurations at the root level.

**Repository Architecture**

```mermaid
graph TB
    ROOT["Repository Root"]
    
    ROOT --> SRC["pytest_examples/<br/>(Source Package)"]
    ROOT --> TESTS["tests/<br/>(Test Suite)"]
    ROOT --> EXAMPLE["example/<br/>(Example Usage)"]
    ROOT --> CONFIG["Configuration Files"]
    
    SRC --> FIND["find_examples.py"]
    SRC --> EVAL["eval_example.py"]
    SRC --> LINT["lint.py"]
    SRC --> RUN["run_code.py"]
    SRC --> MOD["modify_files.py"]
    SRC --> CONF["config.py"]
    
    TESTS --> UNIT["test_*.py<br/>(Unit Tests)"]
    TESTS --> CASES["cases_update/<br/>(Test Fixtures)"]
    
    CONFIG --> PYPROJ["pyproject.toml"]
    CONFIG --> MAKE["Makefile"]
    CONFIG --> PRE[".pre-commit-config.yaml"]
```

Sources: [pyproject.toml:1-102](), [Makefile:1-48]()

---

## Development Environment Setup

Development relies on `uv` for fast virtual environment management and dependency locking. The `Makefile` exposes standardized targets for setting up the environment, formatting, linting, and testing [Makefile:1-48]().

**Development Workflow**

```mermaid
flowchart LR
    CLONE["git clone"] --> INSTALL["make install"]
    INSTALL --> BRANCH["git checkout -b feature"]
    
    subgraph WORK["Development Cycle"]
        EDIT["Edit Code"] --> FORMAT["make format"]
        FORMAT --> LINT["make lint"]
        LINT --> TYPE["make typecheck"]
        TYPE --> TEST["make test"]
    end
    
    BRANCH --> WORK
    WORK --> PUSH["git push / PR"]
    
    INSTALL -.syncs dependencies via.-> UV["uv"]
    INSTALL -.installs.-> HOOKS["pre-commit"]
```

To initialize your workspace, run:
```bash
make install
```
This target verifies the `uv` toolchain, syncs project dependencies using the frozen lockfile configuration, and installs local git hooks [Makefile:8-11]().

Sources: [Makefile:1-48]()

---

## Testing

The project uses `pytest` alongside custom integration and meta-testing strategies to validate docstring and markdown examples across multiple Python versions (3.10 through 3.14) [pyproject.toml:21-25,36,48-51]().

For details on unit tests, integration tests, fixture organization in `tests/cases_update/`, and testing strategies, see [Testing](#4.1).

Sources: [pyproject.toml:48-51](), [Makefile:27-39]()

---

## CI/CD Pipeline

Continuous integration is managed via GitHub Actions workflows [ .github/workflows/ci.yml:1-122]() to enforce code quality, run test matrices across supported Python versions, measure code coverage thresholds, and automate PyPI releases. Pre-commit hooks are also integrated to catch issues locally before code is committed.

For details on the CI jobs, pre-commit configuration, coverage requirements, and release workflows, see [CI/CD Pipeline](#4.2).

Sources: [.github/workflows/ci.yml:1-121]()

---

## Dependencies and Build

The package specifies minimal core runtime dependencies (`pytest>=7`, `black>=23`, `ruff>=0.5.0`) in `pyproject.toml` [pyproject.toml:36]() and builds using the `hatchling` backend [pyproject.toml:2-3](). Dependency management is handled entirely via `uv` [Makefile:5-11]().

For details on package dependencies, `pyproject.toml` configuration, build system internals, and distribution packaging, see [Dependencies and Build](#4.3).

Sources: [pyproject.toml:1-46](), [Makefile:5-11]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cases_update/call_twice.md](tests/cases_update/call_twice.md)
- [tests/cases_update/dataclass_indent.md](tests/cases_update/dataclass_indent.md)
- [tests/cases_update/long_python_lines.py](tests/cases_update/long_python_lines.py)
- [tests/cases_update/simple.md](tests/cases_update/simple.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_run_examples.py](tests/test_run_examples.py)

</details>



This document describes the testing infrastructure for pytest-examples, including the multi-layered testing strategy, meta-testing approach using pytest's `Pytester` fixture, and the organization of unit and integration tests. The testing suite validates individual functions (print capture, example discovery, linting) as well as the complete plugin workflow.

For information about the CI/CD pipeline and automated testing in GitHub Actions, see [EvalExample](#5.2). For details on the project's build system and dependencies, see [ExamplesConfig](#5.3).

---

## Testing Strategy

pytest-examples employs a multi-layered testing strategy designed to validate functionality at different levels of granularity:

| Testing Level | Purpose | Key Files | Coverage Target |
|---|---|---|---|
| **Unit Tests** | Test individual functions and classes in isolation | `test_insert_print.py`, `test_find_examples.py`, `test_lint.py` | Core logic functions |
| **Integration Tests** | Test full plugin workflow using pytest's `Pytester` | `test_run_examples.py`, `test_update_examples_dir.py` | End-to-end scenarios |
| **Example Tests** | Real-world usage demonstrations | `example/test_example.py` | Documentation validation |

The testing infrastructure uses **meta-testing** as its primary integration testing pattern: pytest is used to test the pytest-examples plugin itself. This is achieved through pytest's `Pytester` fixture, which creates isolated temporary test environments where the plugin can be exercised in realistic scenarios.

**Sources:** [tests/test_run_examples.py:1-389]()

---

## Meta-Testing with Pytester

The integration tests leverage pytest's `Pytester` fixture to create temporary test projects, write source files, execute pytest with the plugin loaded, and verify outcomes. This pattern enables testing the complete lifecycle of the plugin without interfering with the actual test environment.

### Pytester Workflow

```mermaid
sequenceDiagram
    participant Test as "Integration Test"
    participant Pytester as "pytest.Pytester"
    participant TmpDir as "Temporary Directory"
    participant SubPytest as "Subprocess pytest"
    participant Plugin as "pytest_examples plugin"

    Test->>Pytester: "Create test case"
    Pytester->>TmpDir: "Create isolated directory"

    Test->>Pytester: "pytester.makefile('.md', content)"
    Pytester->>TmpDir: "Write test.md"

    Test->>Pytester: "pytester.makepyfile(test_code)"
    Pytester->>TmpDir: "Write test_*.py"

    Test->>Pytester: "pytester.runpytest('--update-examples')"
    Pytester->>SubPytest: "Execute pytest in subprocess"
    SubPytest->>Plugin: "Load plugin, run tests"
    Plugin-->>SubPytest: "Test results"
    SubPytest-->>Pytester: "Captured output, exit code"

    Pytester-->>Test: "RunResult object"
    Test->>Test: "Assert outcomes, check output"
```

**Sources:** [tests/test_run_examples.py:18-63]()

### Example: Testing Execution and Traceback

The test in [tests/test_run_examples.py:18-63]() demonstrates the meta-testing pattern:

1.  **Setup**: `pytester.makefile()` creates a markdown file with two code examples (one passes, one fails) [tests/test_run_examples.py:19-36]()
2.  **Test Code Generation**: `pytester.makepyfile()` writes a test file that uses `find_examples()` and `eval_example.run()` [tests/test_run_examples.py:39-47]()
3.  **Execution**: `pytester.runpytest()` runs pytest in the temporary directory [tests/test_run_examples.py:50]()
4.  **Verification**: `result.assert_outcomes(passed=1, failed=1)` validates expected test results [tests/test_run_examples.py:51]()
5.  **Output Inspection**: Checks that tracebacks reference the correct markdown file and line numbers [tests/test_run_examples.py:53-62]()

**Sources:** [tests/test_run_examples.py:18-63]()

---

## Unit Tests

Unit tests validate individual components in isolation, focusing on core functionality without the complexity of full plugin integration.

### Print Statement Processing Tests

The `test_insert_print.py` file (not provided, but referenced) contains comprehensive unit tests for the print capture and validation system.

#### Location Finding Tests

Tests for `find_print_location()` validate the AST-based algorithm that determines where print output markers should be inserted:

| Test Case | Python Pattern | Expected Result |
|---|---|---|
| `simple case` | Single-line print | Line 1, column 0 |
| `single-line-indent` | Print inside if block | Line 2, column 4 (indented) |
| `print-over-lines` | Multi-line print statement | Last line of statement |
| `multiline-comprehension` | Print with comprehension | After closing parenthesis |
| `try-except` | Print in exception handler | Line 4, column 4 |
| `async-function` | Print in async context | After closing parenthesis |

These tests are parametrized using `pytest.param()` for clarity.

**Sources:** No direct source provided for `test_insert_print.py` content.

#### Print Output Validation Tests

The `unchanged_code` test suite validates that correctly annotated examples pass validation without modification:

```mermaid
flowchart TD
    Start["Test: test_insert_print_check_unchanged"]
    Create["Create CodeExample with annotated code"]
    Setup["eval_example.set_config(line_length=30)"]
    Run["eval_example.run_print_check(example)"]
    Execute["Execute code with MockPrintFunction"]
    Compare["Compare actual output to markers"]
    Pass["Test passes if output matches"]

    Start --> Create
    Create --> Setup
    Setup --> Run
    Run --> Execute
    Execute --> Compare
    Compare --> Pass

    Execute -.captures.-> Output["Print statements<br/>#> markers<br/>Triple-quote blocks"]
```

The test cases cover:
- Simple single-line output (`#> marker`)
- Multi-line output (triple-quote blocks `"""`)
- Indented output preservation
- Ill-formed print statements
- Special characters and escaping
- Trailing spaces

**Sources:** No direct source provided for `test_insert_print.py` content.

### Advanced Print Capture Tests

#### Custom Print Filtering

Tests for `include_print` callback mechanism, which allows selective print capture:

```python
def custom_include_print(path, frame, args):
    return 'yes' in args
```

This enables tests to validate only specific print statements, useful for examples with debug output or auxiliary prints.

#### Cross-File Print Capture

Tests validate that print statements from imported modules are captured correctly when `include_print` is configured to accept all prints.

**Sources:** No direct source provided for `test_insert_print.py` content.

---

## Integration Tests

Integration tests validate the complete plugin workflow, from example discovery through execution, linting, and optional file updates.

### Linting Integration Tests

#### Ruff Integration

[tests/test_run_examples.py:65-119]() tests the Ruff linter integration:

**Success Case** [tests/test_run_examples.py:65-83](): Valid code with imports passes linting

**Failure Case** [tests/test_run_examples.py:86-119](): Code with undefined names fails with detailed error messages:
- Reports specific Ruff error codes (F401, F821)
- Shows line numbers relative to markdown file
- Includes fixable error counts

```mermaid
flowchart LR
    MD["Markdown file<br/>with code block"]
    Test["test_find_run_examples"]
    Lint["eval_example.lint_ruff(example)"]
    Ruff["Ruff subprocess"]
    Result["Pytest outcome"]

    MD -->|"find_examples('.')"| Test
    Test --> Lint
    Lint -->|"Create temp file<br/>Run ruff check"| Ruff
    Ruff -->|"Parse errors<br/>Adjust line numbers"| Lint
    Lint -->|"Raise FormatError<br/>or pass"| Result
```

**Sources:** [tests/test_run_examples.py:65-119]()

#### Black Integration

[tests/test_run_examples.py:121-256]() tests the Black formatter integration:

**Success Case** [tests/test_run_examples.py:121-139](): Properly formatted code passes

**Failure Cases** demonstrate diff output:
- Single-line changes [tests/test_run_examples.py:142-174]()
- Multi-line reformatting [tests/test_run_examples.py:211-256]()
- Whitespace visualization with `white_space_dot=True` [tests/test_run_examples.py:176-209]()

The diff format matches unified diff conventions:
```
--- before
+++ after
@@ -4 +4 @@
-x =[1,2, 3]
+x = [1, 2, 3]
```

**Sources:** [tests/test_run_examples.py:121-256]()

### Print Validation Integration Tests

#### Print Substitution Callback

[tests/test_run_examples.py:293-340]() tests the `print_callback` mechanism that allows transforming print output before comparison:

```python
def print_sub(print_statement):
    return re.sub(r'[0-9]+', 'X', print_statement)
```

This enables stable tests when output contains non-deterministic elements (timestamps, IDs, counts).

#### Trailing Space Handling

[tests/test_run_examples.py:342-370]() validates that trailing spaces in print output are preserved during comparison, preventing false negatives when intentional spacing is used.

**Sources:** [tests/test_run_examples.py:293-370]()

### Traceback Integration

[tests/test_run_examples.py:258-291]() validates custom traceback generation:

```mermaid
flowchart TD
    Code["Python code in markdown"]
    Run["eval_example.run(example)"]
    Error["ZeroDivisionError raised"]
    Traceback["Custom traceback created"]
    Frame1["Frame 1: test.md:7<br/>(inside div function)"]
    Frame2["Frame 2: test.md:12<br/>(div call site)"]

    Code --> Run
    Run --> Error
    Error --> Traceback
    Traceback --> Frame1
    Traceback --> Frame2

    Frame1 -.references.-> MD["Original markdown file"]
    Frame2 -.references.-> MD
```

The test verifies:
1.  `exc_info.traceback[-1].frame.code.path == md_file` - innermost frame references markdown
2.  `exc_info.traceback[-1].lineno == 7` - correct line number in markdown
3.  Multiple frames in the traceback chain reference the same markdown file

**Sources:** [tests/test_run_examples.py:258-291]()

---

## Update Mode Tests

The `test_update.py` file (not provided, but referenced) validates the `--update-examples` workflow, which automatically formats code and inserts print output markers.

### Successful Update Flow

Tests the complete update workflow:

```mermaid
flowchart LR
    Before["Files before update<br/>Missing print markers"]
    Pytest["pytest --update-examples"]
    Collect["Collect examples<br/>for update"]
    Process["Format + Execute<br/>+ Capture output"]
    Write["modify_files writes<br/>changes back"]
    After["Files after update<br/>Contains print markers"]

    Before --> Pytest
    Pytest --> Collect
    Collect --> Process
    Process --> Write
    Write --> After
```

The test:
1.  Creates markdown and Python files without print markers
2.  Runs `pytest --update-examples --update-examples-disable-summary`
3.  Verifies all files were updated correctly with `#>` markers
4.  Validates that a subsequent run without `--update-examples` passes (idempotency)

**Sources:** No direct source provided for `test_update.py` content.

### Update Conflict Detection

#### Same Example, Multiple Tests

Tests validate that attempting to update the same example in different tests raises an error:

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_a(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.run_print_update(example)

@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_b(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.run_print_update(example)  # Error: duplicate update
```

Expected error: `RuntimeError: Cannot update the same example in separate tests!`

**Sources:** No direct source provided for `test_update.py` content.

#### Same File, Multiple Groups

Tests validate that updating different examples in the same file across different test groups raises an error:

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_a(example: CodeExample, eval_example: EvalExample):
    if 'example 1' in example.source:
        eval_example.run_print_update(example)

@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_b(example: CodeExample, eval_example: EvalExample):
    if 'example 2' in example.source:
        eval_example.run_print_update(example)  # Error: same file, different group
```

Expected error: `RuntimeError: Cannot update the same file in separate groups!`

This safety mechanism prevents conflicting modifications to the same source file.

**Sources:** No direct source provided for `test_update.py` content.

---

## Test Fixtures and Configuration

### Core Fixtures

The testing infrastructure relies on several fixtures:

| Fixture | Scope | Purpose | Provider |
|---|---|---|---|
| `pytester` | function | Creates isolated test environments | pytest plugin |
| `tmp_path` | function | Provides temporary directory | pytest built-in |
| `eval_example` | function | Provides `EvalExample` instance | pytest-examples plugin |

**Sources:** [tests/conftest.py:1]()

### The eval_example Fixture

The `eval_example` fixture is defined in the plugin's `__init__.py` and provides a configured `EvalExample` instance for tests. Tests can customize its behavior:

```python
def test_example(eval_example):
    eval_example.set_config(line_length=30)
    eval_example.print_callback = lambda s: re.sub(r'\d+', 'X', s)
    eval_example.include_print = lambda p, f, a: 'important' in a
```

**Sources:** [tests/test_run_examples.py:13-14]()

### Test Cases Directory

The `cases_update/` directory contains structured test fixtures that define expected behaviors for various scenarios. These test cases serve as both unit test inputs and integration test validation data.

For example, `tests/cases_update/simple.md` [tests/cases_update/simple.md:1-42]() defines a markdown file with a Python code block and its expected formatted output and print markers. Similarly, `tests/cases_update/long_python_lines.py` [tests/cases_update/long_python_lines.py:1-38]() provides a Python file with a docstring containing a code example. These files also include the `TEST` section, which contains the actual pytest code that uses `find_examples` and `eval_example` to process the code blocks.

**Sources:** [tests/cases_update/long_python_lines.py:1-38](), [tests/cases_update/simple.md:1-42](), [tests/cases_update/dataclass_indent.md:1-43](), [tests/cases_update/call_twice.md:1-30]()

---

## Test Organization and Parametrization

### Parametrization Pattern

Tests extensively use `pytest.mark.parametrize` to run the same test logic against multiple scenarios:

```python
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_find_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.set_config(line_length=30)
    if eval_example.update_examples:
        eval_example.format(example)
        eval_example.run_print_update(example)
```

The `ids=str` argument ensures that each parameterized test case has a descriptive ID in the pytest output, often derived from the `CodeExample`'s path and line number.

**Sources:** [tests/cases_update/long_python_lines.py:33-38](), [tests/cases_update/simple.md:36-42]()

### Integration Test Pattern

Integration tests follow a consistent structure:

1.  **Setup**: Use `pytester.makefile()` to create source files [tests/test_run_examples.py:19-36]()
2.  **Test Definition**: Use `pytester.makepyfile()` to create test code that imports `pytest_examples` [tests/test_run_examples.py:39-47]()
3.  **Execution**: Call `pytester.runpytest()` with appropriate flags [tests/test_run_examples.py:50]()
4.  **Verification**: Assert outcomes with `result.assert_outcomes()` and inspect `result.outlines` [tests/test_run_examples.py:51-62]()

This pattern appears consistently across `tests/test_run_examples.py` and `tests/test_update.py` (not provided).

**Sources:** [tests/test_run_examples.py:18-63]()

---

## Coverage and Quality Requirements

The testing infrastructure enforces quality standards through:

1.  **Coverage Targets**: 85% code coverage requirement (enforced in CI/CD)
2.  **Multiple Python Versions**: Tests run against Python 3.10-3.14
3.  **Pre-commit Hooks**: Automated linting and formatting checks before commits
4.  **Comprehensive Scenarios**: Tests cover success paths, failure modes, edge cases, and error conditions

The Makefile provides convenient targets for local test execution:
- `make test`: Run full test suite
- `make testcov`: Run tests with coverage reporting

**Sources:** No direct source provided for Makefile or CI/CD configuration.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for `pytest-examples`. It covers the GitHub Actions workflow, pre-commit hooks, local development commands, Python version testing strategy, and the automated release process to PyPI. For information about the test suite organization and testing strategy, see [Testing](#4.1). For details on dependencies and package structure, see [Dependencies and Build](#4.3).

Sources: [.github/workflows/ci.yml:1-121](), [Makefile:1-48](), [.pre-commit-config.yaml:1-33]()

---

## CI/CD Architecture Overview

The CI/CD system consists of three layers: GitHub Actions for continuous integration and deployment, pre-commit hooks for local validation, and Makefile targets for development commands.

### CI/CD Component Flow

```mermaid
flowchart TD
    subgraph "DeveloperMachine"
        DEV["Developer"]
        PC["pre-commit hooks"]
        MAKE["Makefile targets"]
    end
    
    subgraph "GitHubActions"
        LINT["lint job"]
        TEST["test job<br/>(matrix: py3.10-3.14)"]
        COV["coverage job"]
        CHECK["check job"]
        RELEASE["release job"]
    end
    
    subgraph "ExternalServices"
        PYPI["PyPI"]
    end
    
    DEV -->|"git commit"| PC
    DEV -->|"make format"| MAKE
    DEV -->|"make test"| MAKE
    
    PC -->|"runs"| MAKE
    
    DEV -->|"git push"| LINT
    DEV -->|"git push"| TEST
    
    TEST -->|"artifacts"| COV
    
    LINT -->|"status"| CHECK
    TEST -->|"status"| CHECK
    COV -->|"status"| CHECK
    
    CHECK -->|"on success + tag"| RELEASE
    RELEASE -->|"publish"| PYPI
```

Sources: [.github/workflows/ci.yml:14-121](), [.pre-commit-config.yaml:11-33](), [Makefile:1-48]()

---

## GitHub Actions Workflow

The main workflow is defined in [.github/workflows/ci.yml]() and runs on push to `main`, on pull requests, and on tag creation [.github/workflows/ci.yml:3-9]().

### Workflow Jobs

| Job | Purpose | Runs On | Dependencies |
|-----|---------|---------|--------------|
| `lint` | Code quality checks via pre-commit | `ubuntu-latest` | None |
| `test` | Run pytest on Python 3.10-3.14 | `ubuntu-latest` (matrix) | None |
| `coverage` | Combine coverage data and enforce 85% threshold | `ubuntu-latest` | `test` |
| `check` | Aggregate status check for branch protection | `ubuntu-latest` | `lint`, `test`, `coverage` |
| `release` | Build and deploy to PyPI | `ubuntu-latest` | `check` |

Sources: [.github/workflows/ci.yml:14-121]()

### Lint Job

The `lint` job executes pre-commit hooks on all files using Python 3.12:

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant UV as "uv"
    participant PC as "pre-commit"
    
    GH->>GH: "checkout@v6"
    GH->>UV: "setup-uv@v7"
    GH->>UV: "uv sync --python 3.12 --frozen --no-dev --group lint"
    UV-->>GH: "Install lint dependencies"
    GH->>PC: "pre-commit run --all-files --verbose"
    PC->>PC: "Run format checks"
    PC->>PC: "Run lint checks"
    PC->>PC: "Run typecheck"
    PC-->>GH: "Success/Failure"
```

The job installs dependencies from the `lint` group [.github/workflows/ci.yml:24]() and skips the `no-commit-to-branch` hook [.github/workflows/ci.yml:30](). The `COLUMNS` environment variable is set to 150 to improve output formatting [.github/workflows/ci.yml:12]().

Sources: [.github/workflows/ci.yml:15-31]()

### Test Job

The `test` job runs pytest across a matrix of Python versions using parallel execution:

#### Test Matrix Configuration

```mermaid
graph LR
    subgraph "testMatrix"
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
        PY314["Python 3.14"]
    end
    
    subgraph "Outputs"
        COV310["coverage/.coverage.Linux-py3.10"]
        COV311["coverage/.coverage.Linux-py3.11"]
        COV312["coverage/.coverage.Linux-py3.12"]
        COV313["coverage/.coverage.Linux-py3.13"]
        COV314["coverage/.coverage.Linux-py3.14"]
    end
    
    PY310 -->|"uv run --frozen coverage run -m pytest"| COV310
    PY311 --> COV311
    PY312 --> COV312
    PY313 --> COV313
    PY314 --> COV314
    
    COV310 -->|"upload-artifact@v6"| ARTIFACTS["GitHub Artifacts"]
    COV311 --> ARTIFACTS
    COV312 --> ARTIFACTS
    COV313 --> ARTIFACTS
    COV314 --> ARTIFACTS
```

Each test job:
1. Sets `UV_PYTHON` to the matrix Python version [.github/workflows/ci.yml:42]()
2. Creates a `coverage` directory [.github/workflows/ci.yml:51]()
3. Runs pytest with coverage using `uv run --frozen` [.github/workflows/ci.yml:52]()
4. Stores coverage files with unique names per Python version [.github/workflows/ci.yml:54]()
5. Uploads coverage artifacts [.github/workflows/ci.yml:56-61]()

The `fail-fast: false` setting [.github/workflows/ci.yml:37]() ensures all Python versions are tested even if one fails.

Sources: [.github/workflows/ci.yml:32-61]()

### Coverage Job

The `coverage` job aggregates coverage data from all test matrix runs and enforces the 85% coverage threshold:

1. Downloads all coverage artifacts with `merge-multiple: true` [.github/workflows/ci.yml:73-77]()
2. Combines coverage files using `coverage combine coverage` [.github/workflows/ci.yml:79]()
3. Generates a report and fails if coverage is below 85% [.github/workflows/ci.yml:81]()

Sources: [.github/workflows/ci.yml:63-81]()

### Check Job

The `check` job uses the `re-actors/alls-green` action to create a single status check for branch protection. This job:
- Always runs using `if: always()` [.github/workflows/ci.yml:85]()
- Depends on `lint`, `test`, and `coverage` [.github/workflows/ci.yml:86]()
- Passes only if all dependent jobs succeed [.github/workflows/ci.yml:88-92]()

This pattern allows branch protection rules to require a single check instead of multiple checks.

Sources: [.github/workflows/ci.yml:83-92]()

### Release Job

The `release` job automatically publishes to PyPI when a tag is pushed:

```mermaid
flowchart TD
    TAG["Tag pushed<br/>(refs/tags/*)"]
    
    TAG --> COND{"check job passed?"}
    COND -->|"No"| SKIP["Skip release"]
    COND -->|"Yes"| CHECKOUT["checkout@v6"]
    
    CHECKOUT --> SETUP["setup-uv@v7"]
    SETUP --> VERSION["check-python-version@v4.1"]
    
    VERSION -->|"Compare"| MATCH{"GITHUB_REF matches<br/>pyproject.toml version?"}
    
    MATCH -->|"No"| FAIL["Fail build"]
    MATCH -->|"Yes"| BUILD["uv build"]
    
    BUILD --> DIST["Generate dist/<br/>wheel and sdist"]
    
    DIST --> PYPI["gh-action-pypi-publish@release/v1"]
    
    PYPI --> PUBLISHED["Published to PyPI"]
```

Key features:
- Conditional execution on tags with format `refs/tags/**` [.github/workflows/ci.yml:97]()
- Uses OpenID Connect (OIDC) for PyPI authentication via `id-token: write` [.github/workflows/ci.yml:101-102]()
- Validates tag matches package version in `pyproject.toml` [.github/workflows/ci.yml:111-114]()
- Builds using `uv build` [.github/workflows/ci.yml:116]()
- Publishes with `skip-existing: true` to avoid errors on re-runs [.github/workflows/ci.yml:121]()
- Runs in the `release` environment [.github/workflows/ci.yml:99]()

Sources: [.github/workflows/ci.yml:94-121]()

---

## Pre-commit Hooks

Pre-commit hooks provide immediate feedback during local development. The configuration is defined in [.pre-commit-config.yaml]().

### Hook Configuration

The pre-commit configuration includes two repositories:

#### Standard Hooks

From `pre-commit/pre-commit-hooks@v6.0.0` [.pre-commit-config.yaml:2-9]():

| Hook ID | Purpose |
|---------|---------|
| `no-commit-to-branch` | Prevents direct commits to `main` |
| `check-yaml` | Validates YAML syntax |
| `check-toml` | Validates TOML syntax |
| `end-of-file-fixer` | Ensures files end with newline |
| `trailing-whitespace` | Removes trailing whitespace |

#### Local Hooks

Custom hooks that delegate to Makefile targets [.pre-commit-config.yaml:11-33]():

```mermaid
graph LR
    COMMIT["git commit"]
    
    COMMIT --> FORMAT["format hook"]
    FORMAT --> MF["make format"]
    
    COMMIT --> LINT["lint hook"]
    LINT --> ML["make lint"]
    
    COMMIT --> TYPE["typecheck hook"]
    TYPE --> MT["make typecheck"]
    
    MF --> RF["uv run ruff format"]
    MF --> RC["uv run ruff check --fix"]
    
    ML --> RFCheck["uv run ruff format --check"]
    ML --> RCCheck["uv run ruff check"]
    
    MT --> PY["uv run pyright"]
```

Each local hook:
- Has `language: system` to use the local environment [.pre-commit-config.yaml:25]()
- Has `pass_filenames: false` because Makefile targets operate on all files [.pre-commit-config.yaml:19]()
- Runs only on Python files with `types: [python]` [.pre-commit-config.yaml:18]()

Sources: [.pre-commit-config.yaml:1-33](), [Makefile:14-25]()

---

## Local Development Workflow

The Makefile provides targets for local development that mirror CI operations.

### Makefile Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `install` | `make install` | Install package, dependencies, and pre-commit hooks [Makefile:8-11]() |
| `format` | `make format` | Format code with Ruff [Makefile:13-16]() |
| `lint` | `make lint` | Check formatting and linting [Makefile:18-21]() |
| `typecheck` | `make typecheck` | Run Pyright type checker [Makefile:23-25]() |
| `test` | `make test` | Run pytest [Makefile:27-29]() |
| `test-all-python` | `make test-all-python` | Test on Python 3.10-3.14 locally [Makefile:31-39]() |
| `testcov` | `make testcov` | Run tests with coverage report [Makefile:41-45]() |
| `all` | `make all` | Run format, lint, typecheck, and testcov [Makefile:47-48]() |

Sources: [Makefile:1-48]()

### Development Environment Setup

The `install` target sets up the complete development environment:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant MAKE as "Makefile"
    participant UV as "uv"
    participant PC as "pre-commit"
    
    DEV->>MAKE: "make install"
    MAKE->>UV: "uv --version"
    UV-->>MAKE: "Check uv installed"
    MAKE->>UV: "uv sync --frozen --group lint"
    UV-->>MAKE: "Install dependencies + lint group"
    MAKE->>PC: "uv run pre-commit install --install-hooks"
    PC-->>MAKE: "Install git hooks"
    MAKE-->>DEV: "Environment ready"
```

The `install` target:
1. Verifies `uv` is installed [Makefile:4-6]()
2. Syncs dependencies with `--frozen` to respect lock file [Makefile:10]()
3. Includes the `lint` group for development tools [Makefile:10]()
4. Installs pre-commit hooks [Makefile:11]()

Sources: [Makefile:4-11]()

### Local Multi-Version Testing

The `test-all-python` target enables testing across all supported Python versions locally:

```mermaid
graph TD
    MAKE["make test-all-python"]
    
    MAKE --> PY310["UV_PROJECT_ENVIRONMENT=.venv310<br/>uv run --python 3.10"]
    MAKE --> PY311["UV_PROJECT_ENVIRONMENT=.venv311<br/>uv run --python 3.11"]
    MAKE --> PY312["UV_PROJECT_ENVIRONMENT=.venv312<br/>uv run --python 3.12"]
    MAKE --> PY313["UV_PROJECT_ENVIRONMENT=.venv313<br/>uv run --python 3.13"]
    MAKE --> PY314["UV_PROJECT_ENVIRONMENT=.venv314<br/>uv run --python 3.14"]
    
    PY310 --> COV310["coverage run -p -m pytest"]
    PY311 --> COV311["coverage run -p -m pytest"]
    PY312 --> COV312["coverage run -p -m pytest"]
    PY313 --> COV313["coverage run -p -m pytest"]
    PY314 --> COV314["coverage run -p -m pytest"]
    
    COV310 --> COMBINE["coverage combine"]
    COV311 --> COMBINE
    COV312 --> COMBINE
    COV313 --> COMBINE
    COV314 --> COMBINE
    
    COMBINE --> REPORT["coverage report"]
```

The target:
- Uses separate virtual environments for each Python version via `UV_PROJECT_ENVIRONMENT` [Makefile:33-37]()
- Runs coverage with `-p` (parallel mode) to create unique `.coverage.*` files [Makefile:33-37]()
- Combines coverage data from all runs [Makefile:38]()
- Generates a final coverage report [Makefile:39]()

Sources: [Makefile:31-39]()

---

## Python Version Support

The project supports Python 3.10 through 3.14, with explicit testing on each version.

### Version Testing Strategy

| Python Version | Test Strategy | CI Coverage | Local Testing |
|----------------|---------------|-------------|---------------|
| 3.10 | Full test suite | ✓ via matrix [.github/workflows/ci.yml:39]() | ✓ via `test-all-python` [Makefile:33]() |
| 3.11 | Full test suite | ✓ via matrix [.github/workflows/ci.yml:39]() | ✓ via `test-all-python` [Makefile:34]() |
| 3.12 | Full test suite + lint | ✓ via matrix [.github/workflows/ci.yml:39]() + lint job [.github/workflows/ci.yml:24]() | ✓ via `test-all-python` [Makefile:35]() |
| 3.13 | Full test suite | ✓ via matrix [.github/workflows/ci.yml:39]() | ✓ via `test-all-python` [Makefile:36]() |
| 3.14 | Full test suite | ✓ via matrix [.github/workflows/ci.yml:39]() | ✓ via `test-all-python` [Makefile:37]() |

Sources: [.github/workflows/ci.yml:36-39](), [Makefile:31-37]()

---

## Coverage Requirements

The project enforces an 85% test coverage threshold [.github/workflows/ci.yml:81]().

### Coverage Workflow

```mermaid
flowchart LR
    subgraph "TestPhase"
        T1["test py3.10"]
        T2["test py3.11"]
        T3["test py3.12"]
        T4["test py3.13"]
        T5["test py3.14"]
    end
    
    subgraph "CoveragePhase"
        DOWNLOAD["download-artifact@v7<br/>merge-multiple: true"]
        COMBINE["coverage combine coverage"]
        REPORT["coverage report<br/>--fail-under 85"]
    end
    
    T1 -->|"coverage-3.10"| DOWNLOAD
    T2 -->|"coverage-3.11"| DOWNLOAD
    T3 -->|"coverage-3.12"| DOWNLOAD
    T4 -->|"coverage-3.13"| DOWNLOAD
    T5 -->|"coverage-3.14"| DOWNLOAD
    
    DOWNLOAD --> COMBINE
    COMBINE --> REPORT
    
    REPORT -->|"< 85%"| FAIL["Fail CI"]
    REPORT -->|">= 85%"| PASS["Pass CI"]
```

The coverage process:
1. Each test job creates a `.coverage.*` file named by OS and Python version [.github/workflows/ci.yml:54]()
2. Coverage artifacts are uploaded with unique names [.github/workflows/ci.yml:56-61]()
3. The coverage job downloads all artifacts with `merge-multiple: true` [.github/workflows/ci.yml:74-77]()
4. Coverage data is combined [.github/workflows/ci.yml:79]()
5. The report fails the build if coverage is below 85% [.github/workflows/ci.yml:81]()

Sources: [.github/workflows/ci.yml:51-81]()

---

## Release Process

Releases are automated when a tag matching the version in `pyproject.toml` is pushed.

### Release Pipeline

```mermaid
stateDiagram-v2
    [*] --> CheckTag: git push origin v1.2.3
    
    CheckTag --> RunCI: Tag detected (refs/tags/**)
    
    state RunCI {
        [*] --> Lint
        [*] --> Test
        Test --> Coverage
        Lint --> Check
        Coverage --> Check
    }
    
    RunCI --> CheckSuccess: All jobs passed?
    CheckSuccess --> VersionCheck: Yes
    CheckSuccess --> [*]: No
    
    VersionCheck --> CompareVersion: check-python-version@v4.1
    CompareVersion --> BuildPackage: Match
    CompareVersion --> [*]: Mismatch
    
    BuildPackage --> UVBuild: uv build
    UVBuild --> PublishPyPI: Generate wheel + sdist
    PublishPyPI --> [*]: gh-action-pypi-publish
```

### Release Requirements

The release job requires:
1. **All checks pass**: The `check` job must succeed [.github/workflows/ci.yml:96]()
2. **Tag format**: Must start with `refs/tags/` [.github/workflows/ci.yml:97]()
3. **Version match**: Tag must match version in `pyproject.toml` [.github/workflows/ci.yml:111-114]()
4. **OIDC permissions**: Uses `id-token: write` for trusted publishing [.github/workflows/ci.yml:101-102]()

### Publishing Configuration

The `gh-action-pypi-publish` action is configured with:
- `skip-existing: true` - Prevents errors if version already exists on PyPI [.github/workflows/ci.yml:121]()
- Uses trusted publishing (OIDC) instead of API tokens for enhanced security
- Runs in the `release` environment [.github/workflows/ci.yml:99]()

Sources: [.github/workflows/ci.yml:94-121]()

---

## Development Tools

### uv Integration

All CI and local development commands use `uv` for dependency management:

| Command Pattern | Purpose | Example |
|-----------------|---------|---------|
| `uv sync` | Install dependencies | `uv sync --frozen --group lint` [.github/workflows/ci.yml:24]() |
| `uv run` | Execute commands in project environment | `uv run pytest` [Makefile:29]() |
| `uv run --frozen` | Execute with locked dependencies | `uv run --frozen coverage run -m pytest` [.github/workflows/ci.yml:52]() |
| `uv run --python X.Y` | Execute with specific Python version | `uv run --python 3.10` [Makefile:33]() |
| `uv build` | Build distribution packages | `uv build` [.github/workflows/ci.yml:116]() |

The `--frozen` flag ensures builds use exact versions from the lock file [.github/workflows/ci.yml:24](), [.github/workflows/ci.yml:52]().

Sources: [.github/workflows/ci.yml:24](), [.github/workflows/ci.yml:52](), [.github/workflows/ci.yml:116](), [Makefile:10](), [Makefile:29](), [Makefile:33-37]()

---

## Environment Variables

| Variable | Set In | Purpose |
|----------|--------|---------|
| `COLUMNS` | [.github/workflows/ci.yml:12]() | Set terminal width to 150 for better output formatting |
| `UV_PYTHON` | [.github/workflows/ci.yml:42]() | Specify Python version for uv to use |
| `COVERAGE_FILE` | [.github/workflows/ci.yml:54]() | Name coverage files uniquely per Python version |
| `SKIP` | [.github/workflows/ci.yml:30]() | Skip specific pre-commit hooks (e.g., `no-commit-to-branch`) |
| `UV_PROJECT_ENVIRONMENT` | [Makefile:33-37]() | Use separate venv for each Python version in local multi-version testing |

Sources: [.github/workflows/ci.yml:12](), [.github/workflows/ci.yml:30](), [.github/workflows/ci.yml:42](), [.github/workflows/ci.yml:54](), [Makefile:33-37]()

---

# Page: Dependencies and Build

# Dependencies and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [pytest_examples/py.typed](pytest_examples/py.typed)
- [uv.lock](uv.lock)

</details>



This page documents the package dependencies, build system configuration, and development workflow for `pytest-examples`. It covers the runtime and development dependencies, the build toolchain using `hatchling`, and the dependency management approach using `uv`.

For information about testing infrastructure and CI/CD configuration, see [CI/CD Pipeline](#4.2). For testing strategy details, see [Testing](#4.1).

## Overview

The `pytest-examples` project uses a modern Python build stack with standardized configuration in `pyproject.toml` and dependency management via `uv`. The package is distributed as a pytest plugin through the `pytest11` entry point system.

Sources: [pyproject.toml:1-102]()

## Build System Architecture

```mermaid
graph TB
    subgraph "Source"
        PYPROJECT["pyproject.toml<br/>PEP 621 metadata"]
        SRC["pytest_examples/<br/>Source code"]
    end
    
    subgraph "Build Backend"
        HATCH["hatchling<br/>build-backend"]
        SDIST["sdist builder<br/>.tar.gz"]
        WHEEL["wheel builder<br/>.whl"]
    end
    
    subgraph "Distribution"
        TARBALL["pytest-examples-0.0.18.tar.gz<br/>includes: README, Makefile, src, tests"]
        WHLFILE["pytest-examples-0.0.18-py3-none-any.whl<br/>pure Python wheel"]
    end
    
    subgraph "Installation"
        PYTEST_PLUGIN["pytest entry point:<br/>examples = pytest_examples"]
    end
    
    PYPROJECT --> HATCH
    SRC --> HATCH
    HATCH --> SDIST
    HATCH --> WHEEL
    SDIST --> TARBALL
    WHEEL --> WHLFILE
    WHLFILE --> PYTEST_PLUGIN
    TARBALL --> PYTEST_PLUGIN
    
    style PYPROJECT fill:#f9f9f9
    style HATCH fill:#f9f9f9
    style PYTEST_PLUGIN fill:#f9f9f9
```

The build system uses `hatchling` as the PEP 517 build backend [pyproject.toml:2-3](). The sdist configuration explicitly limits included files to reduce package size and avoid distributing unnecessary files [pyproject.toml:5-8]().

**Key Configuration:**
- **Build backend:** `hatchling.build` [pyproject.toml:2-3]()
- **Sdist includes:** `README.md`, `Makefile`, `pytest_examples/`, `tests/` [pyproject.toml:5-8]()
- **Package name:** `pytest-examples` version `0.0.18` [pyproject.toml:11-12]()
- **Pytest plugin entry point:** `examples = pytest_examples` [pyproject.toml:38-39]()

Sources: [pyproject.toml:1-39]()

## Runtime Dependencies

The package has three core runtime dependencies that provide the essential tooling for code validation and formatting:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `pytest` | `>=7` | Test framework integration; provides plugin hooks and fixtures |
| `black` | `>=23` | Code formatting; validates and updates Python code style |
| `ruff` | `>=0.5.0` | Fast linting; checks code quality and applies fixes |

Sources: [pyproject.toml:36]()

### Dependency Resolution Details

```mermaid
graph TD
    subgraph "Direct Dependencies"
        PYTEST["pytest>=7"]
        BLACK["black>=23"]
        RUFF["ruff>=0.5.0"]
    end
    
    subgraph "Transitive Dependencies"
        PLUGGY["pluggy<br/>pytest plugin system"]
        INICONFIG["iniconfig<br/>pytest config"]
        PACKAGING["packaging<br/>version parsing"]
        CLICK["click<br/>black CLI"]
        MYPY_EXT["mypy-extensions<br/>black type hints"]
        PATHSPEC["pathspec<br/>black file matching"]
        PLATFORMDIRS["platformdirs<br/>config paths"]
    end
    
    subgraph "Python Version Conditional"
        TOMLI["tomli<br/>TOML parser<br/>Python <3.11"]
        TYPING_EXT["typing-extensions<br/>Python <3.11"]
        EXCEPTIONGROUP["exceptiongroup<br/>Python <3.11"]
    end
    
    PYTEST --> PLUGGY
    PYTEST --> INICONFIG
    PYTEST --> PACKAGING
    PYTEST --> TOMLI
    PYTEST --> TYPING_EXT
    PYTEST --> EXCEPTIONGROUP
    
    BLACK --> CLICK
    BLACK --> MYPY_EXT
    BLACK --> PACKAGING
    BLACK --> PATHSPEC
    BLACK --> PLATFORMDIRS
    BLACK --> TOMLI
    BLACK --> TYPING_EXT
    
    style PYTEST fill:#f9f9f9
    style BLACK fill:#f9f9f9
    style RUFF fill:#f9f9f9
```

The `uv.lock` file captures the complete dependency tree with pinned versions. Notably:
- **black 24.8.0** [uv.lock:6-33]() depends on 7 packages
- **pytest 8.3.5** [uv.lock:288-302]() depends on 5 packages (6 on Windows)
- **ruff 0.7.4** [uv.lock:415-437]() has no transitive dependencies (pure Rust binary)

Sources: [pyproject.toml:36](), [uv.lock:1-469]()

## Development Dependencies

Development dependencies are organized into two groups using PEP 735 dependency groups:

### Dev Group

| Package | Version | Purpose |
|---------|---------|---------|
| `coverage[toml]` | `>=7.6.1` | Code coverage measurement with TOML configuration support |
| `pytest-pretty` | `>=1.2.0` | Enhanced pytest output formatting using Rich |

Sources: [pyproject.toml:45]()

### Lint Group

| Package | Version | Purpose |
|---------|---------|---------|
| `pre-commit` | `>=3.5.0` | Git hook management for automated checks |
| `pyright` | `>=1.1.389` | Static type checker from Microsoft |
| `ruff` | `>=0.7.4` | Updated ruff version for linting (note: more recent than runtime) |

Sources: [pyproject.toml:46]()

## Dependency Management with uv

The project uses `uv` (modern Python package installer and resolver) for dependency management instead of pip or poetry.

```mermaid
graph LR
    subgraph "uv Workflow"
        PYPROJECT["pyproject.toml<br/>dependency specs"]
        LOCK["uv.lock<br/>pinned versions"]
        VENV[".venv/<br/>virtual environment"]
        
        PYPROJECT -->|"uv lock"| LOCK
        LOCK -->|"uv sync"| VENV
    end
    
    subgraph "Development Commands"
        INSTALL["make install<br/>uv sync --frozen --group lint"]
        FORMAT["make format<br/>uv run ruff format"]
        TEST["make test<br/>uv run pytest"]
        TESTCOV["make testcov<br/>uv run coverage run -m pytest"]
    end
    
    VENV --> INSTALL
    VENV --> FORMAT
    VENV --> TEST
    VENV --> TESTCOV
    
    style LOCK fill:#f9f9f9
    style VENV fill:#f9f9f9
```

### Key uv Features Used

**Lock File:** `uv.lock` contains version 1 revision 3 lockfile format with SHA256 hashes for reproducible installs:
```
version = 1
revision = 3
requires-python = ">=3.10"
```
[uv.lock:1-3]()

**Frozen Installs:** The `--frozen` flag ensures exact version matching without resolver runs [Makefile:10]().

**Multi-Python Testing:** Environment variable `UV_PROJECT_ENVIRONMENT` selects different Python versions:
```bash
UV_PROJECT_ENVIRONMENT=.venv310 uv run --python 3.10 coverage run -p -m pytest
UV_PROJECT_ENVIRONMENT=.venv311 uv run --python 3.11 coverage run -p -m pytest
# ... through 3.14
```
[Makefile:33-37]()

Sources: [Makefile:1-48](), [uv.lock:1-469]()

## Build Configuration Details

### Package Metadata

The package metadata follows PEP 621 standards:

```
[project]
name = "pytest-examples"
version = "0.0.18"
description = "Pytest plugin for testing examples in docstrings and markdown files."
requires-python = ">=3.10"
```

**Supported Python versions:** 3.10, 3.11, 3.12, 3.13, 3.14 [pyproject.toml:21-25]()

**Classifiers:** 13 trove classifiers including Framework::Pytest, Operating System::Unix, etc. [pyproject.toml:17-34]()

Sources: [pyproject.toml:10-42]()

### Tool Configuration

The `pyproject.toml` also configures the development tools:

#### Pytest Configuration

```
[tool.pytest.ini_options]
testpaths = ["tests", "example"]
filterwarnings = "error"
xfail_strict = true
```
[pyproject.toml:48-51]()

Tests are collected from both `tests/` and `example/` directories. All warnings are treated as errors for strict validation.

#### Ruff Configuration

```
[tool.ruff]
line-length = 120
target-version = "py39"
include = ["pytest_examples/**/*.py", "tests/**/*.py", "examples/**/*.py"]
exclude = ["tests/cases_update/*.py"]
```
[pyproject.toml:53-57]()

Ruff linting extends with additional rule sets:
- `Q`: flake8-quotes (single quotes preferred)
- `RUF100`: Remove unused noqa directives
- `C90`: McCabe complexity (max 15)
- `UP`: pyupgrade syntax modernization
- `I`: isort import sorting
- `D`: pydocstyle docstring conventions

[pyproject.toml:60]()

#### Coverage Configuration

```
[tool.coverage.run]
source = ["pytest_examples"]
branch = true

[tool.coverage.report]
precision = 2
exclude_lines = [
    "pragma: no cover",
    "raise NotImplementedError",
    "if TYPE_CHECKING:",
    "@overload",
]
```
[pyproject.toml:81-92]()

Branch coverage is enabled, and coverage reports exclude type-checking blocks and abstract methods.

Sources: [pyproject.toml:48-102]()

## Development Workflow

```mermaid
flowchart TD
    START["Clone Repository"] --> CHECK_UV{"uv installed?"}
    CHECK_UV -->|No| INSTALL_UV["Install uv:<br/>https://docs.astral.sh/uv"]
    CHECK_UV -->|Yes| MAKE_INSTALL
    INSTALL_UV --> MAKE_INSTALL
    
    MAKE_INSTALL["make install<br/>• uv sync --frozen --group lint<br/>• pre-commit install --install-hooks"]
    
    MAKE_INSTALL --> DEV_LOOP
    
    subgraph DEV_LOOP["Development Loop"]
        CODE["Write Code"] --> LOCAL_TEST
        LOCAL_TEST["make test<br/>uv run pytest"] -->|Pass| FORMAT
        LOCAL_TEST -->|Fail| CODE
        FORMAT["make format<br/>• ruff format<br/>• ruff check --fix"] --> LINT
        LINT["make lint<br/>• ruff format --check<br/>• ruff check"] -->|Pass| TYPECHECK
        LINT -->|Fail| CODE
        TYPECHECK["make typecheck<br/>uv run pyright"] -->|Pass| TESTCOV
        TYPECHECK -->|Fail| CODE
        TESTCOV["make testcov<br/>coverage run -m pytest"] -->|"≥85% coverage"| COMMIT
        TESTCOV -->|"<85% coverage"| CODE
    end
    
    COMMIT["git commit"] --> PRECOMMIT["pre-commit hooks<br/>auto-format & lint"]
    PRECOMMIT -->|Pass| PUSH["git push"]
    PRECOMMIT -->|Fail| CODE
    
    PUSH --> CI["CI runs:<br/>test-all-python"]
    
    style MAKE_INSTALL fill:#f9f9f9
    style TESTCOV fill:#f9f9f9
    style CI fill:#f9f9f9
```

### Makefile Targets

The `Makefile` provides standardized development commands:

| Target | Command | Purpose |
|--------|---------|---------|
| `install` | `uv sync --frozen --group lint && pre-commit install` | Initial setup |
| `format` | `uv run ruff format && ruff check --fix` | Auto-format code |
| `lint` | `uv run ruff format --check && ruff check` | Check formatting and linting |
| `typecheck` | `uv run pyright` | Static type analysis |
| `test` | `uv run pytest` | Run test suite |
| `testcov` | `uv run coverage run -m pytest` | Tests with coverage report |
| `test-all-python` | Multiple `uv run --python X.Y` invocations | Test on Python 3.10-3.14 |
| `all` | `format lint typecheck testcov` | Complete validation |

[Makefile:1-48]()

### Multi-Version Testing

The `test-all-python` target tests across all supported Python versions by creating separate virtual environments:

```bash
UV_PROJECT_ENVIRONMENT=.venv310 uv run --python 3.10 coverage run -p -m pytest
UV_PROJECT_ENVIRONMENT=.venv311 uv run --python 3.11 coverage run -p -m pytest
UV_PROJECT_ENVIRONMENT=.venv312 uv run --python 3.12 coverage run -p -m pytest
UV_PROJECT_ENVIRONMENT=.venv313 uv run --python 3.13 coverage run -p -m pytest
UV_PROJECT_ENVIRONMENT=.venv314 uv run --python 3.14 coverage run -p -m pytest
```

The `-p` flag enables parallel coverage data collection, which is later combined:
```bash
uv run coverage combine
uv run coverage report
```

[Makefile:33-39]()

Sources: [Makefile:1-48]()

## Python Version Support

The package explicitly supports Python 3.10 through 3.14:

```python
requires-python = ">=3.10"
classifiers = [
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
]
```
[pyproject.toml:35](), [pyproject.toml:21-25]()

### Version-Specific Dependencies

Some dependencies are conditionally installed based on Python version:

```mermaid
graph TD
    subgraph "Python <3.11"
        TOMLI["tomli<br/>TOML parser"]
        TYPING_EXT["typing-extensions<br/>backported type hints"]
        EXCGROUP["exceptiongroup<br/>backported exception groups"]
    end
    
    subgraph "Python ≥3.11"
        STDLIB_TOMLLIB["tomllib<br/>stdlib"]
        STDLIB_TYPING["typing<br/>stdlib"]
        STDLIB_EXC["builtins.ExceptionGroup<br/>stdlib"]
    end
    
    TOMLI -.replaces.-> STDLIB_TOMLLIB
    TYPING_EXT -.replaces.-> STDLIB_TYPING
    EXCGROUP -.replaces.-> STDLIB_EXC
    
    style STDLIB_TOMLLIB fill:#f9f9f9
    style STDLIB_TYPING fill:#f9f9f9
    style STDLIB_EXC fill:#f9f9f9
```

These packages are automatically installed by `uv` when running on Python <3.11 due to environment markers in the lock file [uv.lock:15-16]().

Sources: [pyproject.toml:21-25](), [uv.lock:15-16](), [uv.lock:293]()

## Distribution and Installation

The package is distributed as a pure Python wheel and source distribution:

**Entry Point Registration:**
```
[project.entry-points.pytest11]
examples = "pytest_examples"
```
[pyproject.toml:38-39]()

This registers the plugin with pytest's plugin system. When pytest is installed, it automatically discovers and loads the `pytest_examples` module through this entry point.

**Installation Methods:**

1.  **From PyPI (end users):**
    ```bash
    pip install pytest-examples
    ```

2.  **Development install (contributors):**
    ```bash
    uv sync --frozen --group lint
    ```
    Creates editable install defined in `uv.lock` [uv.lock:305-323]().

3.  **From source:**
    ```bash
    pip install .
    ```
    Uses `hatchling` to build and install.

Sources: [pyproject.toml:38-42](), [uv.lock:305-323]()

## Packaging Details

### Type Information

The `pytest_examples/py.typed` file [pytest_examples/py.typed:1]() indicates that the package is type-annotated and compatible with static type checkers like MyPy or Pyright. This allows downstream projects to perform type checking on code that uses `pytest-examples`.

Sources: [pytest_examples/py.typed:1]()

### Ignored Files

The `.gitignore` file specifies patterns for files and directories that should be ignored by Git. This includes common development artifacts, build outputs, and editor-specific files:

-   Virtual environments: `env/`, `venv/`, `.venv/`, `env3*/` [gitignore:2-5]()
-   Python bytecode and build artifacts: `*.py[cod]`, `*.egg-info/`, `/build/`, `dist/` [gitignore:7-11]()
-   Cache directories: `.cache/`, `.mypy_cache/`, `.pytest_cache/`, `/.ruff_cache/` [gitignore:12-13](), [gitignore:19](), [gitignore:26]()
-   Editor/IDE specific files: `.idea/`, `.vscode/` [gitignore:1](), [gitignore:20]()
-   Coverage reports: `.coverage`, `/htmlcov/` [gitignore:15-16]()
-   Temporary files: `.auto-format`, `/sandbox/` [gitignore:22-23]()

Sources: [gitignore:1-27]()

### License

The project is licensed under the MIT License [LICENSE:1](). This permissive license allows for broad use, modification, and distribution of the software, provided the original copyright notice and permission notice are included [LICENSE:12-13]().

Sources: [LICENSE:1-21]()

---

# Page: API Reference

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

# Page: find_examples and CodeExample

# find_examples and CodeExample

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/find_examples.py](pytest_examples/find_examples.py)
- [tests/test_find_examples.py](tests/test_find_examples.py)

</details>





This page documents the discovery layer of pytest-examples: the `find_examples()` function and the `CodeExample` dataclass. These components are responsible for locating Python code examples embedded in documentation files and extracting their metadata.

For information about how discovered examples are evaluated and executed, see [Linting Implementation](#6.2). For details on the configuration system that controls example processing, see [Traceback Manipulation](#6.3).

## Overview

The discovery system scans directories for code examples in two file types:
- **Markdown files** (`.md`): Extracts Python code from fenced code blocks marked with `py` or `{.py ...}`
- **Python files** (`.py`): Extracts code examples from triple-quoted docstrings

Each discovered code block is represented as a `CodeExample` object containing the source code, file location, line numbers, and metadata needed for execution and validation.

**Sources:** [pytest_examples/find_examples.py:1-173]()

---

## CodeExample Dataclass

The `CodeExample` dataclass encapsulates all information about a discovered code example. It is defined at [pytest_examples/find_examples.py:14-107]().

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `source` | `str` | The source code with indentation removed. |
| `path` | `Path` | Path to the file containing the example. |
| `start_line` | `int` | Line number where the example begins (1-indexed). |
| `end_line` | `int` | Line number where the example ends (inclusive). |
| `start_index` | `int` | Character index of the example start in the file. |
| `end_index` | `int` | Character index of the example end in the file. |
| `prefix` | `str` | Prefix of code block (e.g., `py`, `{.py .test="skip"}`). |
| `indent` | `int` | Original indentation level in spaces. |
| `group` | `UUID \| None` | Unique identifier grouping examples from the same file. |
| `test_id` | `str \| None` | ID of the test this example was generated for. |

The `start_index` and `end_index` fields point to the actual code within the file, excluding the code fence markers. For markdown files, they skip the ` ```py ` prefix. For Python files, they skip the docstring quotes and any prefix text. This allows precise location of code for in-place updates.

**Sources:** [pytest_examples/find_examples.py:14-37](), [tests/test_find_examples.py:245-262]()

### CodeExample.create()

```python
@classmethod
def create(
    cls,
    source: str,
    *,
    path: Path = Path('testing.md'),
    start_line: int = 0,
    end_line: int | None = None,
    start_index: int = 0,
    end_index: int | None = None,
    prefix: str = '',
    indent: int = 0,
):
    """Create a `CodeExample`, mostly for testing."""
```

Factory method for creating `CodeExample` instances, primarily used in testing. Automatically calculates `end_line` and `end_index` from the source if not provided.

**Sources:** [pytest_examples/find_examples.py:39-66]()

### CodeExample.module_name

```python
@property
def module_name(self) -> str:
    """A suitable Python module name for testing the example."""
```

Returns a valid Python module name derived from the file and line numbers, formatted as `{stem}_{start_line}_{end_line}`. Used when executing examples to provide meaningful module names in tracebacks.

**Example:** For an example at `my_file.md:3-7`, returns `"my_file_3_7"`.

**Sources:** [pytest_examples/find_examples.py:68-71]()

### CodeExample.prefix_settings()

```python
def prefix_settings(self) -> dict[str, str]:
    """Key/value pairs from the prefix line.

    This works on the format `py foo="bar" spam="with space"`.
    """
```

Extracts key-value pairs from the prefix using the format `py key="value"`. Supports both single and double quotes. Used to parse inline configuration or test directives.

**Example prefix:** `py test="skip" foo="bar with spaces"`  
**Returns:** `{'test': 'skip', 'foo': 'bar with spaces'}`

The regex pattern `([^{\s]+?)=([\'"])(.+?)\2` matches key-value pairs where:
- Keys cannot contain `{` or whitespace
- Values are quoted strings (single or double quotes)
- Whitespace within quoted values is preserved

**Sources:** [pytest_examples/find_examples.py:73-81]()

### CodeExample.prefix_tags()

```python
def prefix_tags(self) -> set[str]:
    """Extract tags from the prefix, alternative logic to `prefix_settings`.

    This works on the format `py .foo .bar` or `{.py .foo .bar}`.
    """
```

Extracts tags from the prefix using formats like `py .tag1 .tag2` or `{.py .tag1}`. Returns a set of tag strings with leading dots removed, excluding `'py'` itself.

**Example prefix:** `{.py .foobar .test}`  
**Returns:** `{'foobar', 'test'}`

This method uses `shlex.split()` to handle quoted tags containing spaces, then strips `{`, `}`, and leading dots from each token.

**Sources:** [pytest_examples/find_examples.py:83-95]()

### CodeExample.in_py_file()

```python
def in_py_file(self) -> bool:
    """Whether the example is in a Python file."""
```

Returns `True` if the example was extracted from a Python file (`.py` extension), `False` for markdown or other file types.

**Sources:** [pytest_examples/find_examples.py:97-99]()

### CodeExample.__str__()

```python
def __str__(self):
```

Returns a human-readable string representation in the format `path:start_line-end_line`. If the path is within the current working directory, it's shown as relative; otherwise, absolute. This format is used as the test ID when parametrizing tests.

**Example:** `"my_file.md:3-7"`

**Sources:** [pytest_examples/find_examples.py:101-106](), [tests/test_find_examples.py:54-61]()

---

## find_examples() Function

```python
def find_examples(*paths: str | Path, skip: bool = False) -> Iterable[CodeExample]:
    """Find Python code examples in markdown files and python file docstrings.

    :param paths: Directories or files to search for examples in.
    :param skip: Whether to exit early and not search for examples, useful when running on windows where search fails.
    :return: A generator of `CodeExample` objects.
    """
```

Discovers Python code examples in markdown files and Python docstrings within the specified paths.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `*paths` | `str \| Path` | One or more file or directory paths to search. |
| `skip` | `bool` | If `True`, returns immediately without searching (useful for Windows compatibility). |

### Return Value

Returns an `Iterable[CodeExample]` generator that yields `CodeExample` objects as they are discovered. Examples from the same file share the same `group` UUID.

**Sources:** [pytest_examples/find_examples.py:109-141]()

---

## Discovery Process

The following diagram illustrates how `find_examples()` processes files and extracts code examples:

```mermaid
flowchart TD
    Input["find_examples(*paths)"] --> CheckSkip{"skip=True?"}
    CheckSkip -->|Yes| Return["Return empty generator"]
    CheckSkip -->|No| ExpandPaths["Expand paths to files"]
    
    ExpandPaths --> IterFiles["For each file"]
    IterFiles --> GenGroup["group = uuid4()"]
    
    GenGroup --> CheckExt{"File extension?"}
    
    CheckExt -->|".md"| ReadMD["Read markdown file"]
    CheckExt -->|".py"| ReadPY["Read Python file"]
    CheckExt -->|"other"| IterFiles
    
    ReadMD --> ExtractMD["_extract_code_chunks(path, text, group)"]
    ReadPY --> FindDocstring["Regex: r'(^ *)(r?\"\"\")(.+?)\"\"\"'"]
    
    FindDocstring --> ExtractPY["_extract_code_chunks(path, docstring, group,<br/>line_offset, index_offset)"]
    
    ExtractMD --> YieldEx["Yield CodeExample objects"]
    ExtractPY --> YieldEx
    
    YieldEx --> IterFiles
```

**Sources:** [pytest_examples/find_examples.py:109-141]()

---

## Code Extraction Details

### Markdown Files

For `.md` files, the entire file content is passed to `_extract_code_chunks()` which searches for fenced code blocks using the regex:

```
r'(^ *```)( *)(.*?)\n(.+?)\1'
```

This pattern matches:
- Opening fence: `` ``` `` with optional leading spaces (captured as group 1)
- Optional spaces after fence (group 2)
- Prefix/language identifier (group 3, e.g., `py`, `{.py .test="skip"}`)
- Newline
- Code content (group 4)
- Closing fence matching the opening (backreference to group 1)

Only blocks with prefixes starting with `py` or `{.py` are extracted.

**Sources:** [pytest_examples/find_examples.py:139-141](), [pytest_examples/find_examples.py:147-165]()

### Python Files

For `.py` files, docstrings are first located using the regex:

```
r'(^ *)(r?""")(.+?)"""'
```

This pattern captures:
- Indentation (group 1)
- Opening quotes with optional `r` prefix (group 2)
- Docstring content (group 3)

Each docstring is then scanned for fenced code blocks using the same pattern as markdown files. The `line_offset` and `index_offset` parameters adjust line numbers and character indices to account for the position of the docstring within the file.

**Sources:** [pytest_examples/find_examples.py:130-138]()

### _extract_code_chunks() Helper

```python
def _extract_code_chunks(
    path: Path, 
    text: str, 
    group: UUID, 
    *, 
    line_offset: int = 0, 
    index_offset: int = 0
) -> Iterable[CodeExample]:
```

This internal function performs the actual regex-based extraction. It:

1. Finds all fenced code blocks with `py` or `{.py` prefixes
2. Calculates line numbers by counting newlines before each match
3. Removes indentation using `remove_indent()` helper
4. Calculates character indices accounting for fence markers
5. Yields `CodeExample` objects with all metadata populated

The `line_offset` adds to all line numbers (used for docstrings), and `index_offset` adjusts character positions within the file.

**Sources:** [pytest_examples/find_examples.py:144-165]()

### Indentation Handling

```python
def remove_indent(text: str) -> tuple[str, int]:
    """Remove the given indent from each line of text, return the dedented text and the indent."""
```

This helper removes common leading indentation from code blocks while preserving relative indentation. It:

1. Uses `textwrap.dedent()` to remove common indentation
2. Compares the first line before and after dedenting
3. Returns both the dedented text and the number of spaces removed

The indent value is stored in `CodeExample.indent` and used when writing updated code back to files.

**Sources:** [pytest_examples/find_examples.py:168-173]()

---

## Usage Examples

### Basic Discovery

```python
from pytest_examples import find_examples, CodeExample
import pytest

@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_examples(example: CodeExample, eval_example):
    eval_example.run(example)
```

This pattern is the most common usage: `find_examples('.')` discovers all examples in the current directory, and pytest parametrizes the test function to run once per example. The `ids=str` argument uses `CodeExample.__str__()` to generate readable test IDs.

**Sources:** [tests/test_find_examples.py:38-47]()

### Filtering by File

```python
examples = find_examples('my_file.md')
```

You can pass specific files or directories. Multiple paths are supported, and directories are recursively searched.

**Sources:** [tests/test_find_examples.py:213]()

### Accessing Example Metadata

```python
for example in find_examples('.'):
    print(f"Found example at {example.path}:{example.start_line}")
    print(f"Prefix: {example.prefix}")
    print(f"Settings: {example.prefix_settings()}")
    print(f"Tags: {example.prefix_tags()}")
    print(f"Indent: {example.indent} spaces")
```

All metadata fields are accessible, allowing custom filtering or processing logic.

**Sources:** [pytest_examples/find_examples.py:14-107]()

---

## Code Entity Mapping

The following diagram maps key functions and classes to their roles in the discovery process:

```mermaid
graph TB
    subgraph "Public API"
        FindFunc["find_examples()<br/>pytest_examples/find_examples.py:109"]
        CEClass["CodeExample<br/>pytest_examples/find_examples.py:14"]
    end
    
    subgraph "Internal Helpers"
        Extract["_extract_code_chunks()<br/>pytest_examples/find_examples.py:144"]
        RemoveIndent["remove_indent()<br/>pytest_examples/find_examples.py:168"]
    end
    
    subgraph "Regex Patterns"
        DocstringRE["Docstring Pattern<br/>r'(^ *)(r?\"\"\")(.+?)\"\"\"'"]
        CodeBlockRE["Code Block Pattern<br/>r'(^ *```)( *)(.*?)\\n(.+?)\\1'"]
    end
    
    subgraph "CodeExample Properties"
        ModuleName["module_name<br/>pytest_examples/find_examples.py:68"]
        PrefixSet["prefix_settings()<br/>pytest_examples/find_examples.py:73"]
        PrefixTag["prefix_tags()<br/>pytest_examples/find_examples.py:83"]
        InPy["in_py_file()<br/>pytest_examples/find_examples.py:97"]
        StrRepr["__str__()<br/>pytest_examples/find_examples.py:101"]
    end
    
    FindFunc --> Extract
    Extract --> RemoveIndent
    Extract --> CEClass
    
    FindFunc -.uses.-> DocstringRE
    Extract -.uses.-> CodeBlockRE
    
    CEClass --> ModuleName
    CEClass --> PrefixSet
    CEClass --> PrefixTag
    CEClass --> InPy
    CEClass --> StrRepr
```

**Sources:** [pytest_examples/find_examples.py:1-173]()

---

## Discovery Flow with File Types

```mermaid
stateDiagram-v2
    [*] --> ExpandPaths: find_examples('.')
    
    ExpandPaths --> CheckFile: For each file
    
    state CheckFile {
        [*] --> IsMarkdown
        IsMarkdown --> ProcessMD: .md file
        IsMarkdown --> IsPython: other
        
        IsPython --> ProcessPY: .py file
        IsPython --> Skip: other extension
        
        ProcessMD --> ExtractChunks: Read full file
        ProcessPY --> FindDocstrings: Read full file
        FindDocstrings --> ExtractChunks: For each docstring
    }
    
    CheckFile --> CreateExample: regex match
    
    state CreateExample {
        [*] --> ParsePrefix
        ParsePrefix --> RemoveIndent
        RemoveIndent --> CalculateLines
        CalculateLines --> CalculateIndices
        CalculateIndices --> BuildObject: CodeExample()
    }
    
    CreateExample --> YieldExample
    YieldExample --> CheckFile: more matches
    CheckFile --> [*]: all files processed
```

**Sources:** [pytest_examples/find_examples.py:109-165]()

---

## Integration with Test Suite

The discovery system integrates with pytest through parametrization. The following table shows common test patterns:

| Pattern | Purpose | Source |
|---------|---------|--------|
| `@pytest.mark.parametrize('example', find_examples('.'), ids=str)` | Test all examples in current directory | [tests/test_find_examples.py:38-47]() |
| `find_examples('file.md')` | Test examples from specific file | [tests/test_find_examples.py:213]() |
| `find_examples('.', skip=True)` | Conditionally skip discovery (e.g., Windows) | [pytest_examples/find_examples.py:116-117]() |
| `example.prefix_settings()` | Extract configuration from prefix | [pytest_examples/find_examples.py:73-81]() |
| `example.prefix_tags()` | Extract tags for test filtering | [pytest_examples/find_examples.py:83-95]() |

**Sources:** [tests/test_find_examples.py:1-284]()

---

# Page: EvalExample

# EvalExample

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/eval_example.py](pytest_examples/eval_example.py)

</details>



This page documents the `EvalExample` class, which is the primary interface for executing and validating code examples discovered by `find_examples()`. `EvalExample` orchestrates code execution, print output validation, linting with Ruff and Black, and source code formatting. It is typically used as a pytest fixture to test documentation examples.

For information about discovering code examples, see [find_examples and CodeExample](). For configuration options, see [ExamplesConfig](). For architectural context, see [Evaluation Engine]().

## Class Overview

The `EvalExample` class provides methods for running code examples in different modes (check vs. update), linting code with external tools, and formatting code for updates. It maintains state across test execution and aggregates examples that need updating when the `--update-examples` flag is enabled.

```mermaid
classDiagram
    class EvalExample {
        +Path tmp_path
        +list~CodeExample~ to_update
        +ExamplesConfig config
        +Callable print_callback
        +IncludePrint include_print
        +bool update_examples
        
        +__init__(tmp_path, pytest_request)
        +set_config(line_length, quotes, ...)
        +run(example, module_globals, rewrite_assertions, call) dict
        +run_print_check(example, module_globals, rewrite_assertions, call) dict
        +run_print_update(example, module_globals, rewrite_assertions, call) dict
        +lint(example)
        +lint_black(example)
        +lint_ruff(example)
        +format(example)
        +format_black(example)
        +format_ruff(example)
    }
    
    class ExamplesConfig {
        +int line_length
        +str quotes
        +bool magic_trailing_comma
    }
    
    class CodeExample {
        +str source
        +Path path
        +int start_line
    }
    
    EvalExample --> ExamplesConfig : config
    EvalExample --> CodeExample : processes
```
Sources: [pytest_examples/eval_example.py:23-274]()

**Key Components:**
- **State Management**: `tmp_path` for temporary files, `to_update` for tracking modified examples
- **Configuration**: `config` (ExamplesConfig), `print_callback`, `include_print`
- **Execution Methods**: `run()`, `run_print_check()`, `run_print_update()`
- **Quality Methods**: `lint()`, `lint_black()`, `lint_ruff()`
- **Update Methods**: `format()`, `format_black()`, `format_ruff()`

## Constructor

```python
EvalExample(*, tmp_path: Path, pytest_request: pytest.FixtureRequest)
```

Initializes an `EvalExample` instance. This constructor is typically called by the `eval_example` pytest fixture rather than directly by test code.

| Parameter | Type | Description |
|-----------|------|-------------|
| `tmp_path` | `Path` | Temporary directory for writing example files during execution |
| `pytest_request` | `pytest.FixtureRequest` | Pytest request object providing access to configuration and test context |

**Initialized State:**
- `to_update`: Empty list for tracking examples marked for update
- `config`: Default `ExamplesConfig` instance
- `print_callback`: `None` (optional print output transformation function)
- `include_print`: `None` (optional print filtering configuration)

```mermaid
graph LR
    PF["pytest fixture<br/>eval_example"] --> INIT["EvalExample.__init__()"]
    INIT --> TP["tmp_path<br/>(from pytest)"]
    INIT --> PR["pytest_request<br/>(config, node.nodeid)"]
    INIT --> STATE["Initial State:<br/>to_update=[]<br/>config=default<br/>callbacks=None"]
```
Sources: [pytest_examples/eval_example.py:26-33]()

## Configuration

### set_config()

```python
def set_config(
    *,
    line_length: int = 88,
    quotes: Literal['single', 'double', 'either'] = 'either',
    magic_trailing_comma: bool = True,
    target_version: Literal['py37', 'py38', 'py39', 'py310', 'py310'] = 'py37',
    upgrade: bool = False,
    isort: bool = False,
    ruff_line_length: int | None = None,
    ruff_select: list[str] | None = None,
    ruff_ignore: list[str] | None = None,
)
```

Configures linting and formatting behavior for all subsequent operations on code examples. This method creates a new `ExamplesConfig` instance and assigns it to `self.config`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_length` | `int` | `88` | Maximum line length for formatting and print statement wrapping |
| `quotes` | `Literal` | `'either'` | Quote style: `'single'`, `'double'`, or `'either'` |
| `magic_trailing_comma` | `bool` | `True` | Whether to preserve trailing commas in Black formatting |
| `target_version` | `Literal` | `'py37'` | Python version for syntax features |
| `upgrade` | `bool` | `False` | Enable Ruff's pyupgrade rules for modernizing code |
| `isort` | `bool` | `False` | Enable Ruff's isort extension for import sorting |
| `ruff_line_length` | `int \| None` | `None` | Line length for Ruff checks (defaults to disabling line-length rules) |
| `ruff_select` | `list[str] \| None` | `None` | Ruff rules to enable (e.g., `['E', 'F', 'I']`) |
| `ruff_ignore` | `list[str] \| None` | `None` | Ruff rules to disable (e.g., `['E501']`) |

**Usage Example:**

```python
def test_example(eval_example: EvalExample):
    eval_example.set_config(
        line_length=100,
        quotes='single',
        upgrade=True,
        isort=True,
    )
    # Subsequent operations use this configuration
```
Sources: [pytest_examples/eval_example.py:35-71]()

## Execution Methods

The execution methods run code examples in different modes, controlling whether print statements are validated or updated. All execution methods return a dictionary of the module's global namespace after execution.

```mermaid
flowchart TD
    START["Code Example"] --> DECISION{"Execution Mode"}
    
    DECISION -->|"run()"| RUN["Execute code<br/>No print validation"]
    DECISION -->|"run_print_check()"| CHECK["Execute + check prints<br/>Validate against markers"]
    DECISION -->|"run_print_update()"| UPDATE["Execute + update prints<br/>Capture output"]
    
    RUN --> WRITE["_write_file()<br/>Write to tmp_path"]
    CHECK --> WRITE
    UPDATE --> WRITE
    
    WRITE --> EXEC["run_code()<br/>Execute Python file"]
    
    EXEC --> RUN_RESULT["Return module_dict"]
    EXEC --> CHECK_RESULT["InsertPrintStatements<br/>.check_print_statements()"]
    EXEC --> UPDATE_RESULT["InsertPrintStatements<br/>.updated_print_statements()"]
    
    CHECK_RESULT --> RUN_RESULT
    UPDATE_RESULT --> MARK["_mark_for_update()<br/>Add to to_update list"]
    MARK --> RUN_RESULT
```
Sources: [pytest_examples/eval_example.py:77-180]()

### run()

```python
def run(
    example: CodeExample,
    *,
    module_globals: dict[str, Any] | None = None,
    rewrite_assertions: bool = True,
    call: str | None = None,
) -> dict[str, Any]
```

Executes the code example without mocking print statements or validating print output. This is the simplest execution mode, suitable for examples that don't have print output markers or when you only want to verify the code runs without errors.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `example` | `CodeExample` | (required) | The code example to execute |
| `module_globals` | `dict[str, Any] \| None` | `None` | Additional globals to inject into the execution namespace |
| `rewrite_assertions` | `bool` | `True` | Enable pytest's assertion rewriting for better error messages |
| `call` | `str \| None` | `None` | Name of a function/method to call after executing the example |

**Returns:** `dict[str, Any]` - The module's global namespace after execution

**Usage Example from Tests:**

```python
# From test_run_examples.py
def test_find_run_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.run(example)  # Just execute, no print checking
```
Sources: [pytest_examples/eval_example.py:77-96]()

### run_print_check()

```python
def run_print_check(
    example: CodeExample,
    *,
    module_globals: dict[str, Any] | None = None,
    rewrite_assertions: bool = True,
    call: str | None = None,
) -> dict[str, Any]
```

Executes the code example with print statement mocking and validates that actual print output matches the expected output markers (e.g., `#> expected output`). This is the primary validation mode for testing documentation examples.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `example` | `CodeExample` | (required) | The code example to execute and validate |
| `module_globals` | `dict[str, Any] \| None` | `None` | Additional globals to inject into the execution namespace |
| `rewrite_assertions` | `bool` | `True` | Enable pytest's assertion rewriting for better error messages |
| `call` | `str \| None` | `None` | Name of a function/method to call after executing the example |

**Returns:** `dict[str, Any]` - The module's global namespace after execution

**Validation Process:**
1. Executes code with `MockPrintFunction` capturing output
2. Locates print statements using AST traversal
3. Compares actual vs. expected output from markers
4. Raises assertion errors on mismatch

**Usage Example:**

```python
# From test_run_examples.py
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_find_run_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.run_print_check(example)  # Validate print output
```
Sources: [pytest_examples/eval_example.py:98-118]()

### run_print_update()

```python
def run_print_update(
    example: CodeExample,
    *,
    module_globals: dict[str, Any] | None = None,
    rewrite_assertions: bool = True,
    call: str | None = None,
) -> dict[str, Any]
```

Executes the code example with print statement mocking and updates the example source with actual print output. This method requires the `--update-examples` flag and is used to maintain documentation by capturing current program output.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `example` | `CodeExample` | (required) | The code example to execute and update |
| `module_globals` | `dict[str, Any] \| None` | `None` | Additional globals to inject into the execution namespace |
| `rewrite_assertions` | `bool` | `True` | Enable pytest's assertion rewriting for better error messages |
| `call` | `str \| None` | `None` | Name of a function/method to call after executing the example |

**Returns:** `dict[str, Any]` - The module's global namespace after execution

**Update Process:**
1. Validates `--update-examples` flag is set (raises `RuntimeError` otherwise) [pytest_examples/eval_example.py:137]()
2. Executes code with print mocking [pytest_examples/eval_example.py:138]()
3. Captures actual print output [pytest_examples/eval_example.py:140]()
4. Updates `example.source` with new output markers [pytest_examples/eval_example.py:141]()
5. Adds example to `self.to_update` list for later file writing [pytest_examples/eval_example.py:143]()

**Behavior:**
- Modifies `example.source` in-place with updated print markers
- Only adds to `to_update` if source changed
- Deduplicates updates (same example not added twice)

Sources: [pytest_examples/eval_example.py:120-144]()

## Linting Methods

Linting methods validate code quality using Ruff and Black. They raise `pytest.Failed` exceptions with formatted error messages when issues are detected.

```mermaid
graph TB
    LINT["lint(example)"] --> BLACK["lint_black(example)"]
    LINT --> RUFF["lint_ruff(example)"]
    
    BLACK --> BC["black_check()<br/>(from lint.py)"]
    RUFF --> RC["ruff_check()<br/>(from lint.py)"]
    
    BC --> BF{"Format Error?"}
    RC --> RF{"Linting Error?"}
    
    BF -->|Yes| FAIL1["FormatError<br/>with diff"]
    BF -->|No| PASS
    
    RF -->|Yes| FAIL2["FormatError<br/>with error list"]
    RF -->|No| PASS
    
    FAIL1 --> PF["pytest.Failed<br/>(pytrace=False)"]
    FAIL2 --> PF
```
Sources: [pytest_examples/eval_example.py:182-216]()

### lint()

```python
def lint(example: CodeExample) -> None
```

Lints the code example with both Black (formatting) and Ruff (linting rules). This is a convenience method that calls both `lint_black()` and `lint_ruff()`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `example` | `CodeExample` | The code example to lint |

**Raises:** `pytest.Failed` if either Black or Ruff checks fail

Sources: [pytest_examples/eval_example.py:182-189]()

### lint_black()

```python
def lint_black(example: CodeExample) -> None
```

Validates that the code example is formatted according to Black's rules using the current configuration (`self.config`).

| Parameter | Type | Description |
|-----------|------|-------------|
| `example` | `CodeExample` | The code example to check with Black |

**Behavior:**
- Runs Black in check mode (doesn't modify files) [pytest_examples/eval_example.py:195]()
- Raises `pytest.Failed` with a diff showing formatting issues [pytest_examples/eval_example.py:196-200]()
- Sets `pytrace=False` to hide pytest's internal traceback [pytest_examples/eval_example.py:197]()

**Error Format:**
```
black failed:
--- before
+++ after
@@ -4 +4 @@
-x =[1,2, 3]
+x = [1, 2, 3]
```

**Usage Example from Tests:**

```python
# From test_run_examples.py
def test_find_run_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint_black(example)
```
Sources: [pytest_examples/eval_example.py:191-201]()

### lint_ruff()

```python
def lint_ruff(example: CodeExample) -> None
```

Validates the code example against Ruff's linting rules using the current configuration.

| Parameter | Type | Description |
|-----------|------|-------------|
| `example` | `CodeExample` | The code example to check with Ruff |

**Behavior:**
- Runs Ruff in check mode [pytest_examples/eval_example.py:207]()
- Adjusts line numbers in error messages to match source file [pytest_examples/eval_example.py:208]()
- Raises `pytest.Failed` with formatted error list [pytest_examples/eval_example.py:209-215]()
- Sets `pytrace=False` to hide pytest's internal traceback [pytest_examples/eval_example.py:210]()

**Error Format:**
```
ruff failed:
  my_file.md:2:8: F401 [*] `sys` imported but unused
  my_file.md:3:7: F821 Undefined name `missing`
  Found 2 errors.
  [*] 1 fixable with the `--fix` option.
```

**Usage Example from Tests:**

```python
# From test_run_examples.py
def test_find_run_examples(example: CodeExample, eval_example: EvalExample):
    eval_example.lint_ruff(example)
```
Sources: [pytest_examples/eval_example.py:203-216]()

## Formatting Methods

Formatting methods automatically fix code style issues and require the `--update-examples` flag. They modify `example.source` and add the example to `self.to_update` for file persistence.

```mermaid
flowchart TD
    FORMAT["format(example)"] --> FR["format_ruff(example)"]
    FR --> FB["format_black(example)"]
    
    FR --> CHECK_UPDATE1{"--update-examples?"}
    FB --> CHECK_UPDATE2{"--update-examples?"}
    
    CHECK_UPDATE1 -->|No| ERROR1["RuntimeError"]
    CHECK_UPDATE2 -->|No| ERROR2["RuntimeError"]
    
    CHECK_UPDATE1 -->|Yes| RUFF_FMT["ruff_format()<br/>(from lint.py)"]
    CHECK_UPDATE2 -->|Yes| BLACK_FMT["black_format()<br/>(from lint.py)"]
    
    RUFF_FMT --> RUFF_CMP{"Source changed?"}
    BLACK_FMT --> BLACK_CMP{"Source changed?"}
    
    RUFF_CMP -->|Yes| UPDATE1["example.source = new_content<br/>_mark_for_update()"]
    BLACK_CMP -->|Yes| UPDATE2["example.source = new_content<br/>_mark_for_update()"]
    
    RUFF_CMP -->|No| DONE
    BLACK_CMP -->|No| DONE
    UPDATE1 --> DONE
    UPDATE2 --> DONE
```
Sources: [pytest_examples/eval_example.py:218-258]()

### format()

```python
def format(example: CodeExample) -> None
```

Formats the code example with both Ruff (fixes) and Black (formatting). This applies Ruff fixes first, then Black formatting. Requires `--update-examples`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `example` | `CodeExample` | The code example to format |

**Raises:** 
- `RuntimeError` if `--update-examples` not set [pytest_examples/eval_example.py:220]()
- `pytest.Failed` if Ruff formatting fails [pytest_examples/eval_example.py:222]()

**Order:** Ruff is applied first to fix linting issues, then Black for final formatting. [pytest_examples/eval_example.py:222-223]()

Sources: [pytest_examples/eval_example.py:218-225]()

### format_black()

```python
def format_black(example: CodeExample) -> None
```

Formats the code example using Black according to the current configuration. Requires `--update-examples`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `example` | `CodeExample` | The code example to format with Black |

**Behavior:**
- Calls `black_format()` to apply formatting [pytest_examples/eval_example.py:231]()
- For Python files (`.py`), removes double blank lines [pytest_examples/eval_example.py:232-233]()
- Updates `example.source` if content changed [pytest_examples/eval_example.py:234]()
- Adds to `self.to_update` if modified [pytest_examples/eval_example.py:235]()

**Raises:** `RuntimeError` if `--update-examples` not set [pytest_examples/eval_example.py:229]()

Sources: [pytest_examples/eval_example.py:227-238]()

### format_ruff()

```python
def format_ruff(example: CodeExample) -> None
```

Applies Ruff's auto-fixes to the code example (e.g., removing unused imports, sorting imports if isort enabled). Requires `--update-examples`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `example` | `CodeExample` | The code example to fix with Ruff |

**Behavior:**
- Calls `ruff_format()` to apply fixes [pytest_examples/eval_example.py:243]()
- Updates `example.source` if content changed [pytest_examples/eval_example.py:244]()
- Adds to `self.to_update` if modified [pytest_examples/eval_example.py:245]()

**Raises:** 
- `RuntimeError` if `--update-examples` not set [pytest_examples/eval_example.py:241]()
- `pytest.Failed` if Ruff encounters errors during formatting [pytest_examples/eval_example.py:246-257]()

Sources: [pytest_examples/eval_example.py:240-258]()

## Properties and Internal State

### update_examples Property

```python
@property
def update_examples(self) -> bool
```

Returns `True` if the `--update-examples` command-line flag was passed to pytest. This property is checked by formatting and update methods.

Sources: [pytest_examples/eval_example.py:73-75]()

### to_update List

The `to_update` attribute is a list of `CodeExample` objects that have been modified during test execution. These are aggregated across all tests in a session and written to files during pytest session teardown by the plugin's `_modify_files()` function.

**Deduplication:** The `_mark_for_update()` method ensures the same example isn't added multiple times by comparing string representations.

Sources: [pytest_examples/eval_example.py:30-30]()

### print_callback

An optional callable that transforms print output before comparison or capture. This allows testing examples where output varies (e.g., timestamps, random numbers) by normalizing output.

**Type:** `Callable[[str], str] | None`

**Example from Tests:**

```python
def print_sub(print_statement):
    return re.sub(r'[0-9]+', 'X', print_statement)

eval_example.print_callback = print_sub
eval_example.run_print_check(example)  # Numbers replaced with 'X'
```
Sources: [pytest_examples/eval_example.py:32-32]()

### include_print

Controls which print statements are captured or validated. See [Print Statement Processing]() for details.

**Type:** `IncludePrint | None`

Sources: [pytest_examples/eval_example.py:33-33]()

## Method Lifecycle and State Transitions

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()
    Initialized --> Configured: set_config()
    Initialized --> Ready: (use defaults)
    Configured --> Ready
    
    Ready --> CheckMode: run() / run_print_check()
    Ready --> UpdateMode: run_print_update() / format()
    
    CheckMode --> Validated: Success
    CheckMode --> Failed: Validation Error
    
    UpdateMode --> Modified: Source Changed
    UpdateMode --> Unmodified: No Changes
    
    Modified --> ToUpdate: _mark_for_update()
    ToUpdate --> Ready: Continue Testing
    
    Validated --> Ready: Continue Testing
    Unmodified --> Ready: Continue Testing
    Failed --> [*]: Test Fails
    
    Ready --> [*]: Session End
    ToUpdate --> [*]: Session End → _modify_files()
```
Sources: [pytest_examples/eval_example.py:23-274]()

**State Descriptions:**

| State | Description |
|-------|-------------|
| `Initialized` | Instance created, default config loaded |
| `Configured` | Custom configuration applied via `set_config()` |
| `Ready` | Ready to process examples |
| `CheckMode` | Validating examples (check-only, no modifications) |
| `UpdateMode` | Modifying examples (requires `--update-examples`) |
| `Modified` | Example source changed and added to `to_update` |
| `ToUpdate` | Examples queued for file writing at session end |

## Internal Methods

### _check_update()

```python
def _check_update(example: CodeExample) -> None
```

Validates that the `--update-examples` flag is set before allowing update operations. Raises `RuntimeError` if not set. Also sets `example.test_id` for error reporting.

Sources: [pytest_examples/eval_example.py:260-263]()

### _mark_for_update()

```python
def _mark_for_update(example: CodeExample) -> None
```

Adds an example to the `to_update` list if not already present. Deduplication is based on string representation of the example (path and line numbers).

Sources: [pytest_examples/eval_example.py:265-269]()

### _write_file()

```python
def _write_file(example: CodeExample) -> Path
```

Writes the example source to a temporary Python file in `tmp_path`. The filename is based on `example.module_name`. Returns the path to the created file, which is then used by `run_code()` for execution.

Sources: [pytest_examples/eval_example.py:169-170]()

### _run()

```python
def _run(
    example: CodeExample,
    insert_print_statements: Literal['check', 'update', None],
    module_globals: dict[str, Any] | None,
    rewrite_assertions: bool,
    call: str | None,
) -> tuple[InsertPrintStatements, dict[str, Any]]
```

Internal method that performs the actual code execution by coordinating:
1. Assertion rewriting setup (if enabled) [pytest_examples/eval_example.py:156-161]()
2. Print mocking setup (if needed) [pytest_examples/eval_example.py:163-167]()
3. Temporary file creation [pytest_examples/eval_example.py:169-170]()
4. Delegation to `run_code()` from `run_code.py` [pytest_examples/eval_example.py:170-178]()

Returns both the `InsertPrintStatements` object (for print validation/updates) and the module's global namespace.

Sources: [pytest_examples/eval_example.py:146-180]()

## Usage Patterns

### Basic Example Testing

```python
# Typical test structure
@pytest.mark.parametrize('example', find_examples('.'), ids=str)
def test_documentation(example: CodeExample, eval_example: EvalExample):
    if eval_example.update_examples:
        eval_example.format(example)
        eval_example.run_print_update(example)
    else:
        eval_example.lint(example)
        eval_example.run_print_check(example)
```
Sources: Pattern inferred from `tests/test_run_examples.py`

### Custom Configuration

```python
def test_with_config(eval_example: EvalExample):
    eval_example.set_config(
        line_length=100,
        quotes='single',
        upgrade=True,
        isort=True,
        ruff_select=['E', 'F', 'I'],
        ruff_ignore=['E501'],
    )
    # All subsequent operations use this configuration
```
Sources: [pytest_examples/eval_example.py:35-71]()

### Print Callback Transformation

```python
import re

def normalize_output(text: str) -> str:
    # Replace numbers with 'X' for stable testing
    text = re.sub(r'\d+', 'X', text)
    # Remove timestamps
    text = re.sub(r'\d{4}-\d{2}-\d{2}', 'YYYY-MM-DD', text)
    return text

def test_example(example: CodeExample, eval_example: EvalExample):
    eval_example.print_callback = normalize_output
    eval_example.run_print_check(example)
```
Sources: `tests/test_run_examples.py`

### Error Handling and Tracebacks

When code execution fails, `EvalExample` preserves the original file location in tracebacks:

```python
def test_with_traceback(tmp_path, eval_example):
    example = CodeExample.create("1/0", path=tmp_path/"test.md", start_line=10)
    
    with pytest.raises(ZeroDivisionError) as exc_info:
        eval_example.run(example)
    
    # Traceback points to original markdown file, not temp file
    assert exc_info.traceback[-1].frame.code.path == tmp_path / "test.md"
    assert exc_info.traceback[-1].lineno == 10
```
Sources: `tests/test_run_examples.py`

---

# Page: ExamplesConfig

# ExamplesConfig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/config.py](pytest_examples/config.py)

</details>



## Purpose and Scope

This document provides API reference documentation for the `ExamplesConfig` dataclass, which controls code formatting and linting behavior in pytest-examples. It covers all configuration parameters, the translation methods that convert configuration to Black and Ruff settings, and usage patterns.

For information about how configuration is used in the evaluation process, see [2.5. Configuration System]() and [2.2. Evaluation Engine](). For practical configuration examples in tests, see [3.4. Configuration Options]().

**Sources:** [pytest_examples/config.py:1-93]()

---

## Overview

`ExamplesConfig` is a dataclass defined in [pytest_examples/config.py:19-93]() that centralizes all formatting and linting configuration. It serves as the single source of truth for code style enforcement, translating high-level settings into tool-specific configurations for Black and Ruff.

The configuration supports:
- **Black formatting:** line length, quote style, target Python version, trailing commas
- **Ruff linting:** rule selection, line length, ignores, specific linter configurations
- **Visual aids:** whitespace visualization in diffs

```mermaid
graph LR
    subgraph "Configuration Layer"
        EC["ExamplesConfig<br/>dataclass"]
    end
    
    subgraph "Translation Methods"
        BM["black_mode()<br/>Returns BlackMode"]
        RC["ruff_config()<br/>Returns tuple[str, ...]"]
        H["hash()<br/>Returns config hash"]
    end
    
    subgraph "Consumer Modules"
        LINT["lint.py<br/>black_format()<br/>ruff_check()"]
        EVAL["eval_example.py<br/>EvalExample"]
    end
    
    EC --> BM
    EC --> RC
    EC --> H
    
    BM --> LINT
    RC --> LINT
    EVAL --> EC
    LINT --> EC
```
**Title: "ExamplesConfig Interaction Diagram"**

**Sources:** [pytest_examples/config.py:19-93]()

---

## Configuration Parameters

The following table documents all configuration parameters available in `ExamplesConfig`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_length` | `int` | `88` | Maximum line length for Black formatting |
| `quotes` | `Literal['single', 'double', 'either']` | `'either'` | Quote style enforcement: `'single'` enables Ruff Q rules, `'double'` enables Black normalization, `'either'` allows both |
| `magic_trailing_comma` | `bool` | `True` | Whether Black should use trailing commas to guide formatting |
| `target_version` | `Literal['py37', 'py38', 'py39', 'py310', 'py311']` | `'py37'` | Target Python version for both Black and Ruff |
| `upgrade` | `bool` | `False` | Enable Ruff's upgrade rules (UP) for modernizing Python syntax |
| `isort` | `bool` | `False` | Enable Ruff's isort rules (I) for import sorting |
| `ruff_line_length` | `int \| None` | `None` | Separate line length for Ruff; if `None`, disables E501 (line too long) |
| `ruff_select` | `list[str] \| None` | `None` | Additional Ruff rule categories to enable |
| `ruff_ignore` | `list[str] \| None` | `None` | Ruff rules to ignore |
| `white_space_dot` | `bool` | `False` | Replace spaces with `·` in diff output for visibility |

**Sources:** [pytest_examples/config.py:21-31]()

---

## Methods

### black_mode()

```python
def black_mode(self) -> BlackMode
```

Converts the configuration to a Black `Mode` object that controls Black's formatting behavior.

**Implementation details:**
- Maps `line_length` directly to Black's line length setting [pytest_examples/config.py:35]()
- Converts `target_version` string to `BlackTargetVersion` enum [pytest_examples/config.py:36]()
- Sets `string_normalization=True` only when `quotes='double'` [pytest_examples/config.py:37]()
- Passes through `magic_trailing_comma` unchanged [pytest_examples/config.py:38]()

**Returns:** A `BlackMode` instance configured according to the settings.

**Usage:** Called by `black_format()` function in `pytest_examples/lint.py` [pytest_examples/lint.py:73]().

**Sources:** [pytest_examples/config.py:33-39]()

---

### ruff_config()

```python
def ruff_config(self) -> tuple[str, ...]
```

Generates command-line arguments for the Ruff linter based on configuration settings.

**Configuration Translation Logic:**

```mermaid
flowchart TD
    Start["ruff_config() called"] --> InitLists["Initialize:<br/>config_lines=[]<br/>select=[]<br/>ignore=[]<br/>args=[]"]
    
    InitLists --> CheckRuffLen{"ruff_line_length<br/>is None?"}
    CheckRuffLen -->|Yes| IgnoreE501["Add 'E501' to ignore"]
    CheckRuffLen -->|No| AddLineLen["Add '--line-length=N' to args"]
    
    IgnoreE501 --> CheckSelect
    AddLineLen --> CheckSelect
    
    CheckSelect{"ruff_select<br/>provided?"} -->|Yes| ExtendSelect["Extend select list"]
    CheckSelect -->|No| CheckQuotes
    ExtendSelect --> CheckQuotes
    
    CheckQuotes{"quotes ==<br/>'single'?"} -->|Yes| AddQ["Add 'Q' to select<br/>Add flake8-quotes config"]
    CheckQuotes -->|No| CheckTarget
    AddQ --> CheckTarget
    
    CheckTarget{"target_version<br/>set?"} -->|Yes| AddTarget["Add '--target-version=X'"]
    CheckTarget -->|No| CheckUpgrade
    AddTarget --> CheckUpgrade
    
    CheckUpgrade{"upgrade ==<br/>True?"} -->|Yes| AddUP["Add 'UP' to select"]
    CheckUpgrade -->|No| CheckIsort
    AddUP --> CheckIsort
    
    CheckIsort{"isort ==<br/>True?"} -->|Yes| AddI["Add 'I' to select"]
    CheckIsort -->|No| CheckIgnore
    AddI --> CheckIgnore
    
    CheckIgnore{"ruff_ignore<br/>provided?"} -->|Yes| ExtendIgnore["Extend ignore list"]
    CheckIgnore -->|No| BuildArgs
    ExtendIgnore --> BuildArgs
    
    BuildArgs["Build args from<br/>select, ignore lists"] --> CheckConfig{"config_lines<br/>not empty?"}
    
    CheckConfig -->|Yes| WriteToml["Write config to<br/>temp file with hash()"]
    CheckConfig -->|No| Return["Return tuple of args"]
    WriteToml --> AddConfigArg["Add '--config=file' to args"]
    AddConfigArg --> Return
```
**Title: "Ruff Configuration Generation Flow"**

**Key behaviors:**
- **E501 handling:** By default, ignores E501 (line too long) unless `ruff_line_length` is explicitly set [pytest_examples/config.py:52-57]()
- **Quote enforcement:** When `quotes='single'`, adds Ruff's Q rules and writes flake8-quotes config to a temporary file [pytest_examples/config.py:62-65]()
- **Rule selection:** Uses `--extend-select` to add rules without disabling defaults [pytest_examples/config.py:80]()
- **Config file generation:** Creates temporary TOML config files in `/tmp/pytest-examples-ruff-config/{hash}/ruff.toml` when needed [pytest_examples/config.py:86-91]()

**Returns:** Tuple of command-line arguments for Ruff.

**Usage:** Called by `ruff_check()` function in `pytest_examples/lint.py` [pytest_examples/lint.py:52]().

**Sources:** [pytest_examples/config.py:45-93]()

---

### hash()

```python
def hash(self) -> str
```

Generates an MD5 hash of the configuration's string representation, used to uniquely identify configuration instances.

**Purpose:** Ensures that different configurations generate separate temporary Ruff config files, preventing conflicts when multiple configurations are used in the same test run.

**Returns:** Hexadecimal MD5 hash string.

**Usage:** Called by `ruff_config()` within `pytest_examples/config.py` [pytest_examples/config.py:86]() to create unique config file paths.

**Sources:** [pytest_examples/config.py:41-43]()

---

## Configuration Translation

The following diagram shows how `ExamplesConfig` translates into tool-specific configurations:

```mermaid
graph TD
    subgraph "ExamplesConfig Parameters"
        LL["line_length"]
        Q["quotes"]
        MTC["magic_trailing_comma"]
        TV["target_version"]
        UP["upgrade"]
        IS["isort"]
        RLL["ruff_line_length"]
        RS["ruff_select"]
        RI["ruff_ignore"]
        WSD["white_space_dot"]
    end
    
    subgraph "Black Configuration"
        BM["BlackMode object"]
        BM_LL["line_length"]
        BM_TV["target_versions"]
        BM_SN["string_normalization"]
        BM_MTC["magic_trailing_comma"]
    end
    
    subgraph "Ruff Configuration"
        RARGS["Command-line args"]
        R_LL["--line-length"]
        R_TV["--target-version"]
        R_SEL["--extend-select"]
        R_IGN["--ignore"]
        R_CFG["--config"]
        
        TOML["Temporary TOML file<br/>/tmp/.../{hash}/ruff.toml"]
    end
    
    subgraph "Diff Display"
        DIFF["code_diff() function"]
    end
    
    LL --> BM_LL
    TV --> BM_TV
    Q -->|"'double'"| BM_SN
    MTC --> BM_MTC
    
    BM_LL --> BM
    BM_TV --> BM
    BM_SN --> BM
    BM_MTC --> BM
    
    RLL --> R_LL
    TV --> R_TV
    UP -->|"True → 'UP'"| R_SEL
    IS -->|"True → 'I'"| R_SEL
    RS --> R_SEL
    RI --> R_IGN
    Q -->|"'single' → 'Q'"| R_SEL
    Q -->|"'single' → config"| TOML
    
    R_LL --> RARGS
    R_TV --> RARGS
    R_SEL --> RARGS
    R_IGN --> RARGS
    TOML --> R_CFG
    R_CFG --> RARGS
    
    WSD --> DIFF
```
**Title: "ExamplesConfig to Tool Configuration Mapping"**

**Sources:** [pytest_examples/config.py:33-93]()

---

## Usage in the System

`ExamplesConfig` is used throughout the codebase to ensure consistent formatting and linting:

### In Linting Operations

The `lint.py` module imports `ExamplesConfig` [pytest_examples/lint.py:12]() and uses it in multiple functions:

- **`black_format()`** [pytest_examples/lint.py:70-78](): Calls `config.black_mode()` to get Black settings
- **`black_check()`** [pytest_examples/lint.py:81-85](): Uses config for both formatting and diff generation
- **`ruff_check()`** [pytest_examples/lint.py:45-67](): Calls `config.ruff_config()` to build command arguments
- **`ruff_format()`** [pytest_examples/lint.py:24-42](): Passes config to `ruff_check()` with fix mode enabled
- **`code_diff()`** [pytest_examples/lint.py:88-95](): Uses `config.white_space_dot` for visual aid

### In Evaluation Engine

The `EvalExample` class (see [5.2. EvalExample]()) stores a config instance and passes it to all linting and formatting operations.

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant EE as "EvalExample"
    participant Lint as "lint module"
    participant Black as "Black library"
    participant Ruff as "Ruff binary"
    
    Test->>EE: "set_config(ExamplesConfig(...))"
    EE->>EE: "Store config"
    
    Test->>EE: "run_print_check(example)"
    EE->>Lint: "black_check(example, config)"
    Lint->>EE: "config.black_mode()"
    EE-->>Lint: "BlackMode object"
    Lint->>Black: "format_str(source, mode=...)"
    Black-->>Lint: "Formatted code"
    
    EE->>Lint: "ruff_check(example, config)"
    Lint->>EE: "config.ruff_config()"
    EE-->>Lint: "('--ignore=E501', ...)"
    Lint->>Ruff: "check - {args}"
    Ruff-->>Lint: "Check results"
```
**Title: "ExamplesConfig Usage in Evaluation Flow"**

**Sources:** [pytest_examples/lint.py:45-102]()

---

## Usage Examples

### Basic Configuration

```python
from pytest_examples import ExamplesConfig, DEFAULT_LINE_LENGTH

# Default configuration
config = ExamplesConfig()

# Custom line length
config = ExamplesConfig(line_length=100)

# Enforce single quotes
config = ExamplesConfig(quotes='single')

# Enable upgrade rules
config = ExamplesConfig(upgrade=True, target_version='py310')
```

### Advanced Configuration

```python
# Multiple Ruff rules with custom ignores
config = ExamplesConfig(
    ruff_select=['UP', 'I', 'N'],
    ruff_ignore=['N806'],
    ruff_line_length=100,
)

# Strict formatting with all checks
config = ExamplesConfig(
    line_length=88,
    quotes='double',
    magic_trailing_comma=True,
    upgrade=True,
    isort=True,
    ruff_select=['B', 'C4', 'SIM'],
)

# Debugging diffs with visible whitespace
config = ExamplesConfig(white_space_dot=True)
```

### Using with EvalExample

```python
def test_examples(eval_example):
    # Configure for this test
    eval_example.set_config(
        ExamplesConfig(
            line_length=100,
            quotes='single',
            target_version='py310',
        )
    )
    
    # Examples will now use this configuration
    eval_example.run_print_check(example)
```

**Sources:** [pytest_examples/config.py:19-93]()

---

## Constants

### DEFAULT_LINE_LENGTH

Imported from Black's constants [pytest_examples/config.py:9](), this equals `88` and is used as the default value for `line_length` parameter [pytest_examples/config.py:21]().

**Sources:** [pytest_examples/config.py:9](), [pytest_examples/config.py:16]()

---

# Page: Internals

# Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/modify_files.py](pytest_examples/modify_files.py)
- [pytest_examples/traceback.py](pytest_examples/traceback.py)

</details>



This document provides a technical deep-dive into the internal implementation of pytest-examples. It covers the low-level algorithms, data structures, and implementation patterns used by the core modules. This material is intended for advanced users who want to understand how the system works under the hood, and for contributors who need to modify or extend the codebase.

For high-level architecture and component interactions, see [Usage Guide](#3). For API documentation of public interfaces, see [Internals](#6). For specific implementation topics, refer to the sub-pages: [Print Statement Processing](#6.1), [Linting Implementation](#6.2), [Traceback Manipulation](#6.3), and [File Modification](#6.4).

## Internal Architecture Overview

The pytest-examples plugin implements several sophisticated low-level mechanisms to achieve its functionality. At the core are four key internal systems:

1.  **Print Statement Processing** - AST-based analysis and output capture using mock functions and frame inspection
2.  **Linting Integration** - Subprocess-based execution of external tools with output parsing and error reporting
3.  **Traceback Manipulation** - Custom frame and traceback creation using ctypes for accurate error locations
4.  **File Modification** - Index-based in-place updates with conflict detection and validation

### Internal Module Structure

```mermaid
graph TB
    subgraph "run_code.py"
        run_code["run_code()<br/>Main execution entry"]
        InsertPrintStatements["InsertPrintStatements<br/>Context manager"]
        MockPrintFunction["MockPrintFunction<br/>Print capture"]
        find_print_location["find_print_location()<br/>AST traversal"]
        PrintStatement["PrintStatement<br/>Data class"]
        Arg["Arg<br/>Data class"]
    end
    
    subgraph "lint.py"
        ruff_check["ruff_check()<br/>Subprocess execution"]
        ruff_format["ruff_format()<br/>Fix mode wrapper"]
        black_check["black_check()<br/>Format validation"]
        black_format["black_format()<br/>String formatting"]
        code_diff["code_diff()<br/>Diff generation"]
        FormatError["FormatError<br/>Exception class"]
    end
    
    subgraph "traceback.py"
        create_example_traceback["create_example_traceback()<br/>Traceback builder"]
        create_custom_frame["create_custom_frame()<br/>Frame factory"]
    end
    
    subgraph "modify_files.py"
        _modify_files["_modify_files()<br/>Batch updater"]
    end
    
    run_code --> InsertPrintStatements
    InsertPrintStatements --> MockPrintFunction
    InsertPrintStatements --> find_print_location
    MockPrintFunction --> PrintStatement
    PrintStatement --> Arg
    
    run_code --> create_example_traceback
    create_example_traceback --> create_custom_frame
    
    InsertPrintStatements --> code_diff
    black_check --> code_diff
    black_check --> black_format
    ruff_format --> ruff_check
    
    InsertPrintStatements -.updates.-> _modify_files
```

**Diagram: Internal Module Structure and Key Classes**

This diagram shows the primary internal classes and functions within each module. The `run_code.py` module contains the execution engine with `InsertPrintStatements` as the main orchestrator. The `lint.py` module provides formatting and validation functions. The `traceback.py` module handles error reporting, while `modify_files.py` handles persistence.

Sources: [pytest_examples/run_code.py:1-382](), [pytest_examples/lint.py:1-102](), [pytest_examples/traceback.py:1-123](), [pytest_examples/modify_files.py:1-50]()

## Core Internal Components

### Code Execution Engine

The `run_code` function [pytest_examples/run_code.py:34-96]() is the primary entry point for executing code examples. It constructs an execution environment by:

1.  Creating a module spec from the temporary Python file
2.  Instantiating `InsertPrintStatements` as a context manager
3.  Injecting `module_globals` if provided
4.  Executing the module via `spec.loader.exec_module`
5.  Optionally calling a coroutine function specified by the `call` parameter
6.  Catching exceptions and creating custom tracebacks

The function returns a tuple of `(InsertPrintStatements, module_globals)`, allowing the caller to access captured print statements and the module's final state.

### Print Capture Mechanism

The `MockPrintFunction` class [pytest_examples/run_code.py:147-179]() replaces the built-in `print` during code execution. Key implementation details:

| Aspect | Implementation |
| :----- | :------------- |
| Frame inspection | Uses `inspect.stack()[parent_frame_id]` to get caller context |
| Line number resolution | Traverses frame chain via `f_back` to find actual line number |
| Filtering | Compares `frame.filename` with `self.file` to include only relevant prints |
| Storage | Accumulates `PrintStatement` objects in `self.statements` list |
| Custom inclusion | Supports `IncludePrint` callback for advanced filtering |

The `parent_frame_id = 4` constant [pytest_examples/run_code.py:30]() is critical - it determines how many frames up the call stack to inspect. This accounts for the patching mechanism and intermediate function calls.

For details, see [Print Statement Processing](#6.1).
Sources: [pytest_examples/run_code.py:147-179](), [pytest_examples/run_code.py:30]()

### AST-Based Print Location

The `find_print_location` function [pytest_examples/run_code.py:292-302]() parses the source code into an AST and searches for print call nodes. The algorithm:

```mermaid
flowchart TD
    Start["find_print_location(example, line_no)"]
    Parse["ast.parse(example.source)"]
    Search["find_print(ast_node, line_no)"]
    Traverse["Traverse AST recursively"]
    Check{Node type?}
    Body["Search in .body list"]
    Expr["Search in .value"]
    Call["Check if .func.id == 'print'"]
    Match{Line matches?}
    Return["Return (line, col_offset)"]
    Fallback["Return (line_no, 0)"]
    
    Start --> Parse
    Parse --> Search
    Search --> Traverse
    Traverse --> Check
    Check -->|"with_body nodes"| Body
    Check -->|"ast.Expr"| Expr
    Check -->|"ast.Call"| Call
    Match -->|Yes| Return
    Match -->|No| Traverse
    Body --> Traverse
    Expr --> Traverse
    Search -->|Not found| Fallback
    Return --> End
    Fallback --> End
```

**Diagram: AST Print Location Algorithm**

The function handles complex AST nodes defined in the `with_body` tuple [pytest_examples/run_code.py:306-319](), which includes `ast.Module`, `ast.FunctionDef`, `ast.If`, `ast.Try`, and others. The `expr_last_line` function [pytest_examples/run_code.py:351-373]() determines the actual last line of multi-line print calls by analyzing argument positions.

For details, see [Print Statement Processing](#6.1).
Sources: [pytest_examples/run_code.py:292-382]()

### Linting Subprocess Execution

The `ruff_check` function [pytest_examples/lint.py:45-68]() executes Ruff as a subprocess:

1.  Locates the Ruff binary using `find_ruff_bin()` from the `ruff` package
2.  Constructs arguments: `ruff check - <config> <extra_args>`
3.  Uses `Popen` with `stdin=PIPE` to pass code via stdin (denoted by `-`)
4.  Parses stdout using regex to adjust line numbers
5.  Raises `FormatError` on validation failure (return code 1)
6.  Raises `RuntimeError` on execution error (other return codes)

The line number adjustment [pytest_examples/lint.py:58-62]() is critical:

```python
def replace_offset(m: re.Match[str]):
    line_number = int(m.group(1))
    return f'{example.path}:{line_number + example.start_line}'

output = re.sub(r'^-:(\d+)', replace_offset, stdout, flags=re.M)
```

This transforms Ruff's output from `-:5:10: E501 ...` to `path/to/file.md:25:10: E501 ...`, making error locations match the original source file.

For details, see [Linting Implementation](#6.2).
Sources: [pytest_examples/lint.py:45-68]()

### Black Integration

The `black_format` function [pytest_examples/lint.py:70-78]() applies formatting while preserving print output markers:

1.  Replaces `#> ` with `# > ` to prevent Black from treating it as a directive
2.  Calls `black_format_str` with the configured `mode`
3.  Reverts the marker back to `#> `
4.  Occasionally removes double blank lines for Python files

The `black_check` function [pytest_examples/lint.py:81-85]() validates formatting by comparing the original source with the Black-formatted version and generating a diff via `code_diff` if they differ.

For details, see [Linting Implementation](#6.2).
Sources: [pytest_examples/lint.py:70-85]()

### Diff Generation

The `code_diff` function [pytest_examples/lint.py:88-95]() generates unified diffs with adjusted line numbers:

```python
def replace_at_line(match: re.Match[str]) -> str:
    offset = re.sub(r'\d+', lambda m: str(int(m.group(0)) + example.start_line), match.group(2))
    return f'{match.group(1)}{offset}{match.group(3)}'

return re.sub(r'^(@@\s*)(.*)(\s*@@)$', replace_at_line, diff, flags=re.M)
```

This transforms diff headers like `@@ -5,3 +5,3 @@` to `@@ -25,3 +25,3 @@` based on the example's `start_line`, ensuring the diff shows the correct location in the original file.

For details, see [Linting Implementation](#6.2).
Sources: [pytest_examples/lint.py:88-95]()

## Data Transformation Pipeline

```mermaid
flowchart LR
    subgraph Input["Input Data"]
        CE["CodeExample<br/>{source, path,<br/>start_line, start_index}"]
    end
    
    subgraph Execution["Execution Phase"]
        TmpFile["Temporary .py file<br/>with source code"]
        ModuleSpec["importlib.util.spec"]
        Module["Python module<br/>in memory"]
        MockPrint["MockPrintFunction<br/>patched builtins.print"]
    end
    
    subgraph Capture["Capture Phase"]
        FrameStack["inspect.stack()"]
        PrintStmt["PrintStatement<br/>{line_no, sep, args}"]
        ArgData["Arg<br/>{data, is_str}"]
    end
    
    subgraph Validation["Validation Phase"]
        ASTParse["ast.parse(source)"]
        PrintLoc["find_print()<br/>(line, col)"]
        NewSource["Updated source<br/>with #> markers"]
        Diff["Unified diff<br/>with line adjustments"]
    end
    
    subgraph Linting["Linting Phase"]
        RuffProc["subprocess.Popen<br/>ruff check -"]
        BlackFormat["black_format_str()"]
        AdjOutput["Regex adjustments<br/>to line numbers"]
        FormatErr["FormatError<br/>with diff"]
    end
    
    CE --> TmpFile
    TmpFile --> ModuleSpec
    ModuleSpec --> Module
    Module --> MockPrint
    MockPrint --> FrameStack
    FrameStack --> PrintStmt
    PrintStmt --> ArgData
    
    PrintStmt --> ASTParse
    ASTParse --> PrintLoc
    PrintLoc --> NewSource
    NewSource --> Diff
    
    CE --> RuffProc
    CE --> BlackFormat
    RuffProc --> AdjOutput
    BlackFormat --> AdjOutput
    AdjOutput --> FormatErr
```

**Diagram: Data Transformation Through Internal Components**

This diagram shows how data structures flow through the internal processing pipeline. The `CodeExample` is transformed into a temporary file, executed as a module with mocked print, captured as `PrintStatement` objects, validated via AST parsing, and checked via subprocess execution of external tools. Each phase produces intermediate data structures that feed into the next phase.

Sources: [pytest_examples/run_code.py:34-96](), [pytest_examples/run_code.py:147-179](), [pytest_examples/run_code.py:292-302](), [pytest_examples/lint.py:45-68]()

## Custom Traceback Creation

The `create_example_traceback` function [pytest_examples/traceback.py:11-30]() rebuilds exception tracebacks with corrected file paths and line numbers. The algorithm:

1.  Walk the original traceback chain via `tb.tb_next`
2.  Filter frames to include only those from the example's module path
3.  Create custom frames using `create_custom_frame`
4.  Reconstruct the traceback chain using `TracebackType` constructor
5.  Return the new traceback for use with `exc.with_traceback()`

The `create_custom_frame` function [pytest_examples/traceback.py:33-123]() uses ctypes to create frame objects:

| Component | Purpose |
| :-------- | :------ |
| `ctypes.pythonapi.PyFrame_New` | C API function for frame creation |
| `ctypes.pythonapi.PyThreadState_Get` | Gets current thread state pointer |
| `CodeType(...)` | Creates code object with adjusted filename and line numbers |
| Version branching | Handles different `CodeType` signatures for Python 3.10, 3.11, 3.12+ |

The code object creation varies by Python version, accounting for new parameters like `co_qualname` in 3.11+ and `co_linetable`/`co_exceptiontable` in 3.12+.

For details, see [Traceback Manipulation](#6.3).
Sources: [pytest_examples/traceback.py:11-123]()

## File Modification Algorithm

The `_modify_files` function [pytest_examples/modify_files.py:12-50]() updates source files in place. The algorithm ensures safety through multiple validation steps:

### Uniqueness Validation

```python
unique_examples: set[str] = set()
for ex in examples:
    s = str(ex)
    if s in unique_examples:
        raise RuntimeError('Cannot update the same example in separate tests!')
    unique_examples.add(s)
```

This prevents the same example from being modified by multiple tests, which could cause conflicts.

### Group-Based Conflict Detection

```python
files: set[Path] = set()
for _, g in groupby(examples, key=lambda x: x.group):
    new_files = {ex.path for ex in g}
    if new_files & files:
        raise RuntimeError('Cannot update the same file in separate groups!')
    files |= new_files
```

Examples are grouped by their `group` attribute, and files cannot appear in multiple groups. This ensures that updates from different test collections don't interfere with each other.

### Index-Based Replacement

Examples are sorted by `(group, start_line)` in descending order [pytest_examples/modify_files.py:26](). This is critical because:

1.  Processing from bottom to top prevents earlier changes from invalidating later `start_index` values
2.  Each replacement uses `content[start_index:end_index]` slicing
3.  Indentation is reapplied if `example.indent` is set

The replacement operation:

```python
content = content[:example.start_index] + new_source + content[example.end_index:]
```

This uses the pre-computed `start_index` and `end_index` from the `CodeExample` object to replace the exact character range in the file.

For details, see [File Modification](#6.4).
Sources: [pytest_examples/modify_files.py:12-50]()

## Implementation Patterns

### Context Manager Pattern

The `InsertPrintStatements` class [pytest_examples/run_code.py:181-204]() uses the context manager protocol:

-   `__enter__`: Patches `builtins.print` with `MockPrintFunction`
-   `__exit__`: Stops the patch to restore original print

This ensures the print mock is active only during code execution and is always cleaned up, even if exceptions occur.

### Regex-Based Text Processing

Multiple modules use regex patterns for text manipulation:

| Pattern | Purpose | Location |
| :------ | :------ | :------- |
| `r'^-:(\d+)'` | Adjust Ruff line numbers | [pytest_examples/lint.py:62]() |
| `r'^(@@\s*)(.*)(\s*@@)$'` | Adjust diff line numbers | [pytest_examples/lint.py:95]() |
| `r'^( *#)> '` | Handle print markers in Black | [pytest_examples/lint.py:72]() |
| `r'[ \t]+\n'` | Strip trailing whitespace | [pytest_examples/run_code.py:215]() |

These patterns are compiled with flags like `re.M` (multiline) to handle line-based processing efficiently.

### Subprocess Integration

The linting functions use `subprocess.Popen` with specific configurations:

-   `stdin=PIPE` to pass code content
-   `stdout=PIPE, stderr=PIPE` to capture output
-   `universal_newlines=True` for text mode
-   `timeout=10` to prevent hanging
-   Return code checking to distinguish errors from validation failures

This pattern allows integration with external tools while maintaining control over input/output and error handling.

Sources: [pytest_examples/lint.py:54-66](), [pytest_examples/run_code.py:181-204]()

## Performance Considerations

### AST Parsing Overhead

The `find_print_location` function parses the entire source code using `ast.parse` for each print statement found. For code with many prints, this can be optimized by:

-   Caching the parsed AST per example
-   Using the AST visitor pattern instead of recursive traversal

Currently, the simplicity of the recursive approach is favored over optimization.

### Subprocess Execution

Each call to `ruff_check` or external tools spawns a new process. This is necessary because:

-   Ruff and Black don't provide stable Python APIs
-   Subprocess isolation prevents state pollution
-   Configuration can be passed via command-line arguments

The overhead is acceptable for the typical use case of testing documentation examples.

### File I/O

The `_modify_files` function reads and writes entire files [pytest_examples/modify_files.py:37-48]():

```python
content = path.read_text()
# ... modifications ...
path.write_text(content)
```

This keeps the implementation simple and safe, as it avoids complex in-place file modification. For typical documentation files (<100KB), this is not a performance concern.

Sources: [pytest_examples/run_code.py:292-302](), [pytest_examples/lint.py:45-68](), [pytest_examples/modify_files.py:37-48]()

## Error Handling Strategy

The internal modules use a consistent error handling approach:

1.  **FormatError** - Validation failures with detailed diffs [pytest_examples/lint.py:20-21]()
2.  **RuntimeError** - Unexpected execution errors with full context [pytest_examples/lint.py:65]()
3.  **Custom tracebacks** - Exception rewrapping with corrected locations [pytest_examples/traceback.py:11-30]()
4.  **pytest.fail** - Test failures with formatted output [pytest_examples/run_code.py:209]()

The `__tracebackhide__` attribute [pytest_examples/run_code.py:62]() is used to hide internal frames from pytest tracebacks, keeping error output focused on user code.

Sources: [pytest_examples/lint.py:20-21](), [pytest_examples/lint.py:65](), [pytest_examples/traceback.py:11-30](), [pytest_examples/run_code.py:62](), [pytest_examples/run_code.py:209]()

---

# Page: Print Statement Processing

# Print Statement Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/run_code.py](pytest_examples/run_code.py)
- [tests/test_insert_print.py](tests/test_insert_print.py)

</details>



## Purpose and Scope

This page provides technical documentation on how pytest-examples processes `print()` statements in code examples. The system intercepts print calls during code execution, captures their output, and either validates against existing output markers or inserts new markers into the source code. This mechanism enables the automatic verification and updating of print statement outputs in documentation.

For general information about code execution, see [Configuration Options](#3.4). For the broader evaluation workflow, see [Writing Tests](#3.2).

Sources: []

---

## System Overview

The print statement processing system operates in two modes:

| Mode | Purpose | Key Actions |
|------|---------|-------------|
| **Check Mode** | Validate existing print outputs | Execute code, capture prints, compare with markers (e.g., `#> output`) |
| **Update Mode** | Insert/update print outputs | Execute code, capture prints, format output, insert markers into source |

The system combines three key mechanisms:
1. **Runtime interception** - Mock the built-in `print()` function to capture calls
2. **AST analysis** - Parse code structure to locate print statements accurately
3. **Frame inspection** - Use call stack analysis to determine print locations at runtime

Sources: [pytest_examples/run_code.py:1-96]()

---

## Core Components

### Component Architecture

```mermaid
graph TB
    subgraph "Runtime Layer"
        MOCK["MockPrintFunction"]
        PATCH["unittest.mock.patch"]
    end
    
    subgraph "Data Structures"
        PS["PrintStatement"]
        ARG["Arg"]
    end
    
    subgraph "Orchestration"
        IPS["InsertPrintStatements"]
    end
    
    subgraph "Analysis Layer"
        FPL["find_print_location()"]
        FP["find_print()"]
        AST["ast.parse()"]
    end
    
    subgraph "Formatting"
        ROP["remove_old_print()"]
        FORMAT["black_format()"]
    end
    
    IPS -->|"__enter__"| PATCH
    PATCH -->|"side_effect"| MOCK
    MOCK -->|"appends"| PS
    PS -->|"contains"| ARG
    
    IPS -->|"check_print_statements()"| FPL
    IPS -->|"_insert_print_statements()"| ROP
    
    FPL --> FP
    FP --> AST
    
    ARG -->|"format()"| FORMAT
    
    style IPS fill:#ffe1e1
    style MOCK fill:#e1f5ff
    style FPL fill:#e1ffe1
```

Sources: [pytest_examples/run_code.py:98-290]()

---

### InsertPrintStatements Class

The `InsertPrintStatements` class orchestrates the entire print processing workflow. It acts as a context manager that patches the built-in `print()` function during code execution.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `file` | `Path` | Path to Python file being executed |
| `config` | `ExamplesConfig` | Configuration for formatting |
| `print_func` | `MockPrintFunction | None` | Mock function instance (if enabled) |
| `print_callback` | `Callable | None` | Optional callback to transform output |
| `patch` | `Mock | None` | Active unittest.mock.patch object |

**Key Methods:**

- `__enter__()` / `__exit__()` - Activate/deactivate print mocking [pytest_examples/run_code.py:196-203]()
- `check_print_statements()` - Validate print outputs against existing markers [pytest_examples/run_code.py:205-209]()
- `updated_print_statements()` - Generate updated source with new print markers [pytest_examples/run_code.py:211-216]()
- `_insert_print_statements()` - Insert print output markers into source lines [pytest_examples/run_code.py:221-239]()

Sources: [pytest_examples/run_code.py:181-262]()

---

### MockPrintFunction Class

This class replaces the built-in `print()` function during code execution to capture all print calls. It uses frame inspection to determine the exact line number where each print occurs.

```mermaid
sequenceDiagram
    participant Code as "Executing Code"
    participant Mock as "MockPrintFunction.__call__"
    participant Stack as "inspect.stack()"
    participant Find as "_find_line_number()"
    
    Code->>Mock: "print(1, 2, 3)"
    Mock->>Stack: "Get call stack"
    Stack-->>Mock: "FrameInfo list"
    Mock->>Mock: "_include_file(frame, args)"
    alt File matches
        Mock->>Find: "Find exact line"
        Find-->>Mock: "Line number"
        Mock->>Mock: "Create PrintStatement"
        Mock->>Mock: "Append to statements"
    else File doesn't match
        Mock-->>Code: "Skip (different file)"
    end
```

**Key Implementation Details:**

- Uses `parent_frame_id = 4` to skip mock infrastructure frames [pytest_examples/run_code.py:30]()
- Traverses frame chain backwards to find correct file/line [pytest_examples/run_code.py:169-178]()
- Supports custom `include_print` callback for filtering [pytest_examples/run_code.py:163-167]()

Sources: [pytest_examples/run_code.py:147-179]()

---

### PrintStatement and Arg Data Structures

These dataclasses represent captured print output:

**PrintStatement:**
```python
@dataclass
class PrintStatement:
    line_no: int          # Line number of print() call
    sep: str              # Separator used (default ' ')
    args: list[Arg]       # Arguments passed to print()
```

**Arg:**
- Wraps a single print argument
- Tracks whether argument is a string (`is_str` flag)
- Handles special cases: sets are sorted, memory addresses are normalized to `0x0123456789ab`
- Provides `format()` method to apply Black formatting [pytest_examples/run_code.py:119-126]()

Sources: [pytest_examples/run_code.py:98-138]()

---

## AST-Based Print Location Finding

The system uses Python's Abstract Syntax Tree (AST) to precisely locate print statements in source code. This is necessary because the runtime line number from `inspect.stack()` may not match the desired insertion point for multi-line prints.

### AST Traversal Algorithm

```mermaid
flowchart TD
    START["find_print_location(example, line_no)"]
    PARSE["ast.parse(example.source)"]
    FIND["find_print(ast_node, line_no)"]
    
    START --> PARSE
    PARSE --> FIND
    
    FIND --> CHECK_TYPE{"node type?"}
    
    CHECK_TYPE -->|"with_body nodes"| BODY["find_print_in_body(node.body, line)"]
    CHECK_TYPE -->|"ast.Expr"| EXPR["find_print(node.value, line)"]
    CHECK_TYPE -->|"ast.Call"| CALL{"Is print call?"}
    
    CALL -->|"Yes + line matches"| LAST["expr_last_line(node)"]
    CALL -->|"No"| RECURSE["find_print(node.func, line)"]
    
    BODY --> ITERATE["Iterate body statements"]
    ITERATE --> FIND
    
    LAST --> RESULT["Return (line, col_offset)"]
    
    CHECK_TYPE -->|"ast.If"| ORELSE["Check orelse branch"]
    CHECK_TYPE -->|"ast.Try"| HANDLERS["Check exception handlers"]
    
    style FIND fill:#e1f5ff
    style LAST fill:#ffe1e1
```

**Node Types Supporting Body Traversal:**

The `with_body` tuple defines AST nodes that contain a `body` attribute to traverse [pytest_examples/run_code.py:306-319]():

- `ast.Module`, `ast.FunctionDef`, `ast.AsyncFunctionDef`
- `ast.If`, `ast.While`, `ast.For`, `ast.AsyncFor`
- `ast.Try`, `ast.ExceptHandler`, `ast.With`, `ast.AsyncWith`
- `ast.ClassDef`

Sources: [pytest_examples/run_code.py:292-349]()

---

### Finding the Last Line of Print Expressions

For multi-line print statements, the system must determine the last line where the closing parenthesis appears. The `expr_last_line()` function handles this recursively:

| Expression Type | Strategy |
|----------------|----------|
| `ast.Call` | Check last keyword arg, then last positional arg, then use `lineno` |
| `ast.List/Tuple/Set` | Check last element, apply `maybe_plus_1()` logic |
| `ast.ListComp/SetComp/DictComp` | Check last `if` in last generator, then `iter` |
| `ast.Constant` | Return `lineno` directly |

**The `maybe_plus_1()` Logic:**

```python
def maybe_plus_1(c: ast.expr, last_arg_line: int) -> int:
    if c.lineno == last_arg_line:
        # All args on same line: print(x, y)
        return c.lineno
    else:
        # Multi-line: assume closing ) on separate line
        return last_arg_line + 1
```

This heuristic handles the common pattern where multi-line prints have the closing parenthesis on its own line [pytest_examples/run_code.py:376-382]().

Sources: [pytest_examples/run_code.py:351-382]()

---

## Frame Inspection and Print Capture

### Frame Traversal Process

When `MockPrintFunction.__call__()` is invoked, it must determine the exact location in the source file where the print was called. This requires traversing the call stack:

```mermaid
sequenceDiagram
    participant Builtin as "print() call in code"
    participant Patch as "unittest.mock.patch"
    participant Mock as "MockPrintFunction.__call__"
    participant Inspect as "inspect.stack()[4]"
    participant Find as "_find_line_number()"
    
    Builtin->>Patch: "Intercepted call"
    Patch->>Mock: "side_effect invocation"
    Mock->>Inspect: "Get caller frame"
    Note over Inspect: "Skip 4 frames:<br/>0: _find_line_number<br/>1: __call__<br/>2: MockPrintFunction<br/>3: unittest.mock<br/>4: Actual caller"
    Inspect-->>Mock: "FrameInfo"
    
    Mock->>Mock: "_include_file(frame, args)"
    alt Include this print
        Mock->>Find: "Traverse frames backward"
        loop While frame exists
            Find->>Find: "Check if frame.f_code.co_filename == self.file"
            alt Match found
                Find-->>Mock: "frame.f_lineno"
            else No match
                Find->>Find: "frame = frame.f_back"
            end
        end
        Mock->>Mock: "Create PrintStatement(lineno, sep, args)"
        Mock->>Mock: "Append to statements list"
    end
```

**Why `parent_frame_id = 4`?**

The call stack when print is invoked looks like:
1. Frame 0: `_find_line_number()` (if called)
2. Frame 1: `__call__()` method
3. Frame 2: `MockPrintFunction` internal
4. Frame 3: `unittest.mock` infrastructure
5. **Frame 4: Actual print call site** ← This is what we want

Sources: [pytest_examples/run_code.py:30](), [pytest_examples/run_code.py:155-178]()

---

### Custom Print Filtering

The `include_print` callback allows selective capture of print statements. This is useful when code imports other modules that also print:

```python
def include_print(
    path: Path,              # File being executed
    frame: inspect.FrameInfo, # Frame where print was called
    args: Sequence[Any]       # Arguments to print
) -> bool:
    # Return True to capture this print
    pass
```

**Default Behavior:**
If no callback is provided, only prints from the exact file being executed are captured [pytest_examples/run_code.py:163-167]().

**Example Use Case:**
Capture prints from imported modules:
```python
eval_example.include_print = lambda p, f, a: True  # Capture all prints
```

Sources: [pytest_examples/run_code.py:31](), [pytest_examples/run_code.py:163-167]()

---

## Print Output Formatting

### Output Marker Formats

The system uses two output marker formats depending on output length and complexity:

| Format | Syntax | When Used |
|--------|--------|-----------|
| **Single-line** | `#> output` | Output fits on one line within `line_length` limit |
| **Multi-line** | `"""` or `'''` | Output spans multiple lines or exceeds length limit |

**Comment Prefix:**
- Defined as `comment_prefix = '#> '` [pytest_examples/run_code.py:264]()
- Matches with regex `comment_prefix_re` for removal [pytest_examples/run_code.py:265]()

**Triple Quote Selection:**
- Uses `"""` for markdown files
- Uses `'''` for Python files (avoids conflict with docstrings) [pytest_examples/run_code.py:260]()

Sources: [pytest_examples/run_code.py:264-266]()

---

### Print Insertion Logic

```mermaid
flowchart TD
    START["_insert_print_statements(example)"]
    LINES["lines = example.source.splitlines()"]
    REVERSE["Reverse iterate statements"]
    
    START --> LINES
    LINES --> REVERSE
    
    REVERSE --> FIND["find_print_location(example, s.line_no)"]
    FIND --> REMOVE["remove_old_print(lines, line_index)"]
    
    REMOVE --> CHECK_LEN{"Output length check"}
    
    CHECK_LEN -->|"Fits in line_length"| SINGLE["Insert single-line comment"]
    CHECK_LEN -->|"Too long"| MULTI["Insert multi-line triple quotes"]
    
    SINGLE --> FORMAT_SIMPLE["Format: #> arg1 arg2 arg3"]
    MULTI --> FORMAT_EACH["Format each arg with Black"]
    FORMAT_EACH --> INDENT["Indent and wrap in triple quotes"]
    
    FORMAT_SIMPLE --> INSERT["lines.insert(line_index + 1, ...)"]
    INDENT --> INSERT
    
    INSERT --> NEXT{"More statements?"}
    NEXT -->|"Yes"| REVERSE
    NEXT -->|"No"| JOIN["Join lines with newline"]
    
    style CHECK_LEN fill:#e1f5ff
    style REMOVE fill:#ffe1e1
```

**Key Implementation Details:**

1. **Reverse Iteration:** Statements are processed in reverse order to maintain correct line indices as insertions occur [pytest_examples/run_code.py:228]()

2. **Old Output Removal:** Before inserting new output, `remove_old_print()` removes any existing markers [pytest_examples/run_code.py:235](), [pytest_examples/run_code.py:269-289]()

3. **Length Calculation:** Maximum single-line length is `line_length - indent` [pytest_examples/run_code.py:247]()

4. **Black Formatting:** Each argument in multi-line output is formatted with Black using adjusted `line_length` [pytest_examples/run_code.py:253-254]()

5. **Trailing Whitespace:** Removed via regex substitution [pytest_examples/run_code.py:258]()

Sources: [pytest_examples/run_code.py:221-262]()

---

### Removing Old Print Markers

The `remove_old_print()` function handles two cases:

```mermaid
flowchart TD
    START["remove_old_print(lines, line_index)"]
    NEXT["next_line = lines[line_index + 1]"]
    
    START --> NEXT
    NEXT --> CHECK{"Match pattern?"}
    
    CHECK -->|"triple_quotes_prefix_re"| TRIPLE["Multi-line case"]
    CHECK -->|"comment_prefix_re"| COMMENT["Single-line case"]
    CHECK -->|"No match"| END["Return (nothing to remove)"]
    
    TRIPLE --> SEARCH["Search for closing quotes"]
    SEARCH --> FOUND{"Found closing?"}
    FOUND -->|"Yes"| DEL_MULTI["del lines[start:end+1]"]
    FOUND -->|"No (>10000 lines)"| ERROR["Raise ValueError"]
    
    COMMENT --> LOOP["While next line matches prefix"]
    LOOP --> DEL_SINGLE["del lines[line_index + 1]"]
    DEL_SINGLE --> LOOP
    
    DEL_MULTI --> END
    ERROR --> END
    
    style TRIPLE fill:#ffe1e1
    style COMMENT fill:#e1f5ff
```

**Patterns:**
- `comment_prefix_re = re.compile(f'^ *{re.escape(comment_prefix)}', re.MULTILINE)` [pytest_examples/run_code.py:265]()
- `triple_quotes_prefix_re = re.compile('^ *(?:"{3}|\'\'\'3})', re.MULTILINE)` [pytest_examples/run_code.py:266]()

Sources: [pytest_examples/run_code.py:269-289]()

---

## Special Argument Handling

### Set Ordering

Sets are inherently unordered in Python, but print output should be deterministic. The `Arg` class sorts set elements before formatting:

```python
if isinstance(v, set):
    ordered = ', '.join(repr(x) for x in sorted(v))
    self.data = f'{{{ordered}}}'
```

**Example:**
```python
print({3, 1, 2})
#> {1, 2, 3}  # Always in sorted order
```

Sources: [pytest_examples/run_code.py:109-112](), [tests/test_insert_print.py:322-327]()

---

### Memory Address Normalization

Object memory addresses (hex IDs) are non-deterministic across runs. The system normalizes them to a fixed value:

```python
self.data = re.sub('0x[a-f0-9]{8,12}>', '0x0123456789ab>', str(v))
```

**Example:**
```python
class Foo:
    pass

print(Foo())
#> <__main__.Foo object at 0x0123456789ab>  # Normalized address
```

Sources: [pytest_examples/run_code.py:114](), [tests/test_insert_print.py:329-339]()

---

## Integration with Code Execution

The `run_code()` function orchestrates the entire print processing workflow:

```mermaid
flowchart TD
    START["run_code(example, ...)"]
    SPEC["Create module spec from python_file"]
    CREATE_IPS["InsertPrintStatements(...)"]
    MODULE["module = module_from_spec(spec)"]
    
    START --> SPEC
    SPEC --> CREATE_IPS
    CREATE_IPS --> MODULE
    MODULE --> GLOBALS{"module_globals provided?"}
    
    GLOBALS -->|"Yes"| UPDATE["module.__dict__.update(module_globals)"]
    GLOBALS -->|"No"| CONTEXT
    UPDATE --> CONTEXT["with insert_print:"]
    
    CONTEXT --> REGISTER["sys.modules[spec.name] = module"]
    REGISTER --> EXEC["spec.loader.exec_module(module)"]
    
    EXEC --> CALL_CHECK{"call parameter provided?"}
    CALL_CHECK -->|"Yes"| GET_FUNC["to_call = getattr(module, call)"]
    GET_FUNC --> IS_ASYNC{"iscoroutinefunction?"}
    IS_ASYNC -->|"Yes"| ASYNC_RUN["asyncio.run(to_call())"]
    IS_ASYNC -->|"No"| SYNC_RUN["to_call()"]
    CALL_CHECK -->|"No"| RETURN
    
    ASYNC_RUN --> RETURN
    SYNC_RUN --> RETURN
    
    RETURN["Return (insert_print, module_dict)"]
    
    EXEC -.exception.-> EXCEPT["create_example_traceback()"]
    EXCEPT --> RERAISE["raise exc.with_traceback()"]
    
    style CONTEXT fill:#e1f5ff
    style CREATE_IPS fill:#ffe1e1
```

**Context Manager Activation:**

When entering the `with insert_print:` context [pytest_examples/run_code.py:76]():
1. `InsertPrintStatements.__enter__()` is called
2. If `print_func` is not None, `unittest.mock.patch` is started
3. `builtins.print` is replaced with `MockPrintFunction.__call__`

**Module Execution:**

The module is executed via `spec.loader.exec_module(module)` [pytest_examples/run_code.py:78](). During execution, all print calls are intercepted by the mock.

**Optional Function Call:**

If the `call` parameter is provided, the named function is invoked after module execution. Supports both synchronous and asynchronous functions [pytest_examples/run_code.py:79-85]().

Sources: [pytest_examples/run_code.py:34-95]()

---

## Test Coverage

The print statement processing system has comprehensive test coverage in `tests/test_insert_print.py`:

**Key Test Categories:**

| Test Suite | Purpose | Example Tests |
|------------|---------|---------------|
| `test_find_end_of_print` | Verify AST location finding | Simple, indented, multi-line prints |
| `test_insert_print_check_unchanged` | Validate correct outputs pass | Various formatting scenarios |
| `test_insert_print_check_change` | Detect output mismatches | Missing or incorrect markers |
| `test_run_main*` | Function call integration | Sync/async function execution |
| `test_custom_include_print` | Custom filtering logic | Selective print capture |
| `test_print_different_file` | Cross-file print handling | Imported module prints |

**Edge Cases Tested:**

- Ill-formed prints (closing paren on separate line) [tests/test_insert_print.py:72-89]()
- Deep nesting [tests/test_insert_print.py:262-283]()
- Non-Python repr (exceptions) [tests/test_insert_print.py:295-310]()
- Set ordering [tests/test_insert_print.py:322-327]()
- Memory address normalization [tests/test_insert_print.py:329-339]()
- Trailing spaces preservation [tests/test_insert_print.py:350-353]()

Sources: [tests/test_insert_print.py:1-344]()

---

## Performance Considerations

### Frame Traversal Cost

The `_find_line_number()` method traverses frames backward until finding the target file. In worst case (deeply nested imports), this could traverse many frames. However:

- Most cases have shallow call stacks (< 5 frames)
- Frame traversal terminates on first match
- Cost is O(n) where n = call stack depth

Sources: [pytest_examples/run_code.py:169-178]()

---

### AST Parsing Cost

`find_print_location()` calls `ast.parse()` on every example [pytest_examples/run_code.py:301](). Since this happens once per print statement during insertion:

- Parsing is O(n) where n = source code size
- Parsing happens multiple times if example has multiple prints
- Could be optimized by caching parsed AST in `CodeExample`

**Current Design:** Simplicity prioritized over performance for small code examples typical in documentation.

---

## Error Handling

### Print Location Not Found

If AST traversal fails to locate a print statement, `find_print()` returns `None`, and `find_print_location()` falls back to `(line_no, 0)` [pytest_examples/run_code.py:302]().

This ensures graceful degradation: output will be inserted, just possibly at column 0 instead of the correct indentation.

---

### Frame Chain Exhaustion

If `_find_line_number()` traverses all frames without finding a match, it raises:

```python
raise RuntimeError(f'Could not find line number of print statement at {inspect_frame}')
```

This indicates a logic error in the `include_print` callback or file path handling [pytest_examples/run_code.py:178]().

---

### Triple Quote Parsing

If `remove_old_print()` cannot find the closing triple quotes within 10,000 lines:

```python
raise ValueError('Could not find end of triple quotes')
```

This prevents infinite loops on malformed input [pytest_examples/run_code.py:282]().

Sources: [pytest_examples/run_code.py:178](), [pytest_examples/run_code.py:282](), [pytest_examples/run_code.py:302]()

---

# Page: Linting Implementation

# Linting Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/lint.py](pytest_examples/lint.py)
- [tests/test_lint.py](tests/test_lint.py)

</details>



## Purpose and Scope

This document provides a technical deep-dive into how `pytest_examples/lint.py` integrates with the Ruff linter and Black formatter to validate and format code examples. It covers subprocess execution for Ruff, library calls for Black, output parsing, error message formatting with line number adjustment, and unified diff generation.

For the broader evaluation workflow that uses these linting functions, see [Evaluation Engine](). For configuration options that control linting behavior, see [Configuration System]().

Sources: [pytest_examples/lint.py:1-102]()

---

## Architecture Overview

The `lint.py` module serves as an adapter layer between pytest-examples and external code quality tools. It provides a consistent interface for both checking (validation) and formatting (modification) operations while handling the complexities of subprocess communication, error parsing, and line number translation.

### Module Organization

```mermaid
graph TB
    subgraph "Public API"
        RF["ruff_format()"]
        RC["ruff_check()"]
        BF["black_format()"]
        BC["black_check()"]
        CD["code_diff()"]
        FE["FormatError"]
    end
    
    subgraph "External Tools"
        RUFF["Ruff CLI<br/>(subprocess)"]
        BLACK["Black Library<br/>(direct import)"]
    end
    
    subgraph "Internal Helpers"
        SS["sub_space()"]
        FRB["find_ruff_bin()"]
    end
    
    subgraph "Inputs"
        CE["CodeExample"]
        CFG["ExamplesConfig"]
    end
    
    CE --> RF
    CE --> RC
    CE --> BC
    CE --> CD
    
    CFG --> RF
    CFG --> RC
    CFG --> BF
    CFG --> BC
    CFG --> CD
    
    RF --> RC
    RC --> RUFF
    RC --> FE
    
    BF --> BLACK
    BC --> BF
    BC --> FE
    BC --> CD
    
    CD --> SS
    CD --> BLACK
    
    RC --> FRB
    
    style FE fill:#ffe1e1
```

**Diagram: Linting Module Architecture** - Shows the public API functions, their relationships, and integration points with external tools.

Sources: [pytest_examples/lint.py:1-102]()

---

## Function Reference

| Function | Return Type | Purpose | External Tool |
|----------|-------------|---------|---------------|
| `ruff_format()` | `str` | Format code with Ruff's auto-fixes | Ruff CLI |
| `ruff_check()` | `str` | Validate code against Ruff rules | Ruff CLI |
| `black_format()` | `str` | Format code with Black | Black library |
| `black_check()` | `None` | Validate code against Black formatting | Black library |
| `code_diff()` | `str` | Generate unified diff with adjusted line numbers | Black library |

Sources: [pytest_examples/lint.py:17-102]()

---

## Ruff Integration

Ruff is integrated via subprocess execution using the `find_ruff_bin()` function from the `ruff` package to locate the Ruff binary.

### Subprocess Execution Flow

```mermaid
sequenceDiagram
    participant Caller
    participant ruff_check
    participant Subprocess
    participant RuffBin as "Ruff Binary"
    
    Caller->>ruff_check: example, config
    ruff_check->>ruff_check: find_ruff_bin()
    ruff_check->>ruff_check: Build args tuple
    Note over ruff_check: ('ruff', 'check', '-', *ruff_config())
    
    ruff_check->>Subprocess: Popen(args, stdin=PIPE, stdout=PIPE)
    Subprocess->>RuffBin: Launch process
    
    ruff_check->>Subprocess: communicate(example.source, timeout=10)
    Subprocess->>RuffBin: Write source to stdin
    RuffBin->>RuffBin: Parse and check code
    RuffBin->>Subprocess: Write errors to stdout
    Subprocess->>ruff_check: Return stdout, stderr
    
    alt returncode == 1 and stdout
        ruff_check->>ruff_check: Parse output with regex
        ruff_check->>ruff_check: Adjust line numbers
        ruff_check->>Caller: Raise FormatError
    else returncode != 0
        ruff_check->>Caller: Raise RuntimeError
    else returncode == 0
        ruff_check->>Caller: Return stdout
    end
```

**Diagram: Ruff Check Subprocess Flow** - Shows the complete lifecycle of a Ruff validation check.

Sources: [pytest_examples/lint.py:45-68]()

### Implementation Details

The `ruff_check()` function at [pytest_examples/lint.py:45-68]() constructs command-line arguments and executes Ruff as a subprocess:

1.  **Binary Location**: Uses `find_ruff_bin()` to locate the Ruff executable [pytest_examples/lint.py:51]()
2.  **Command Construction**: Builds args tuple: `(ruff, 'check', '-', *config.ruff_config(), *extra_ruff_args)` [pytest_examples/lint.py:52]()
3.  **Stdin Input**: Passes `example.source` via stdin (indicated by the `-` argument) [pytest_examples/lint.py:55]()
4.  **Configuration**: Injects Ruff config via `config.ruff_config()` which returns temporary config file arguments [pytest_examples/lint.py:52]()
5.  **Timeout**: Enforces 10-second timeout to prevent hanging [pytest_examples/lint.py:55]()

Sources: [pytest_examples/lint.py:45-68]()

### Return Code Handling

```python
# From pytest_examples/lint.py:56-67
if p.returncode == 1 and stdout:
    # Linting errors found - parse and adjust line numbers
elif p.returncode != 0:
    # Unexpected error - raise RuntimeError
else:
    # Success - return stdout
```

| Return Code | Stdout | Interpretation | Action |
|-------------|--------|----------------|--------|
| 0 | Any | No linting errors | Return stdout |
| 1 | Non-empty | Linting errors found | Parse, adjust line numbers, raise `FormatError` |
| 1 | Empty | Unexpected state | Raise `RuntimeError` |
| Other | Any | Process error | Raise `RuntimeError` with stderr |

Sources: [pytest_examples/lint.py:56-67]()

### Ruff Format Operation

The `ruff_format()` function at [pytest_examples/lint.py:24-42]() wraps `ruff_check()` with the `--fix` argument to apply auto-fixes:

```python
args = ('--fix',)
if ignore_errors:
    args += ('--exit-zero',)
return ruff_check(example, config, extra_ruff_args=args)
```

This function includes a workaround for a known Ruff issue where the tool may fail in fix mode but not in check mode. If `ruff_check()` with `--fix` raises `FormatError`, it re-runs without `--fix` to verify the error is genuine.

Sources: [pytest_examples/lint.py:24-42]()

---

## Black Integration

Black is integrated as a direct library import using `black.format_str()` rather than subprocess execution. This provides better performance and simpler error handling.

### Black Format Process

```mermaid
flowchart TD
    START["black_format(source, config)"] --> REPLACE1["Replace '#> ' with '# > '"]
    REPLACE1 --> FORMAT["black_format_str(source, mode)"]
    FORMAT --> REPLACE2["Replace '# > ' with '#> '"]
    REPLACE2 --> DECISION{remove_double_blank?}
    DECISION -->|Yes| REMOVE["Remove triple newlines"]
    DECISION -->|No| SKIP["Skip"]
    REMOVE --> RETURN["Return formatted source"]
    SKIP --> RETURN
```

**Diagram: Black Formatting Pipeline** - Shows the transformations applied during Black formatting.

Sources: [pytest_examples/lint.py:70-78]()

### Print Comment Handling

Black has special handling for comment spacing. The print output markers (`#> output`) used by pytest-examples would be reformatted by Black to `# > output`, which breaks the print statement matching logic.

The workaround at [pytest_examples/lint.py:72-75]():

1.  **Pre-process**: Convert `#>` to `# >` using regex: `r'^( *#)> '` → `r'\1 > '` [pytest_examples/lint.py:72]()
2.  **Format**: Call `black_format_str()` with the modified source [pytest_examples/lint.py:73]()
3.  **Post-process**: Revert `# >` back to `#>` using regex: `r'^( *#) > '` → `r'\1> '` [pytest_examples/lint.py:75]()

This ensures Black formats the code but preserves the print marker format.

Sources: [pytest_examples/lint.py:70-78]()

### Black Check Operation

The `black_check()` function at [pytest_examples/lint.py:81-85]() validates that code matches Black's expected formatting:

```python
after_black = black_format(example.source, config, remove_double_blank=example.in_py_file())
if example.source != after_black:
    diff = code_diff(example, after_black, config)
    raise FormatError(f'black failed:\n{indent(diff, "  ")}')
```

**Process**:
1.  Format the source with `black_format()` [pytest_examples/lint.py:82]()
2.  Compare original and formatted versions (string equality) [pytest_examples/lint.py:83]()
3.  If different, generate a diff with `code_diff()` and raise `FormatError` [pytest_examples/lint.py:84-85]()
4.  For Python files (`.py`), enable `remove_double_blank` to clean up excess newlines [pytest_examples/lint.py:82]()

Sources: [pytest_examples/lint.py:81-85]()

---

## Error Reporting and Line Number Adjustment

A critical feature of the linting implementation is adjusting line numbers in error messages to match the original source file locations rather than the isolated code example.

### Line Number Offset Calculation

```mermaid
flowchart LR
    subgraph "Source File"
        SF1["Line 1: # Introduction"]
        SF2["Line 2: "]
        SF3["Line 3: ```python"]
        SF4["Line 4: def foo():"]
        SF5["Line 5:     x = undefined"]
        SF6["Line 6: ```"]
    end
    
    subgraph "CodeExample"
        CE1["start_line = 3"]
        CE2["Line 1: def foo():<br/>(actual line 4)"]
        CE3["Line 2:     x = undefined<br/>(actual line 5)"]
    end
    
    subgraph "Ruff Output"
        RO1["-:2:5: F821<br/>Undefined name"]
    end
    
    subgraph "Adjusted Output"
        AO1["real/file.md:5:5: F821<br/>Undefined name"]
    end
    
    SF4 --> CE2
    SF5 --> CE3
    CE3 --> RO1
    CE1 --> AO1
    RO1 --> AO1
```

**Diagram: Line Number Offset Adjustment** - Shows how line numbers are translated from isolated code examples to source file positions.

Sources: [pytest_examples/lint.py:58-62]()

### Ruff Output Parsing

The `ruff_check()` function uses regex substitution to adjust line numbers in Ruff's output:

```python
def replace_offset(m: re.Match[str]):
    line_number = int(m.group(1))
    return f'{example.path}:{line_number + example.start_line}'

output = re.sub(r'^-:(\d+)', replace_offset, stdout, flags=re.M)
```

**Regex Pattern**: `r'^-:(\d+)'`
-   `^` - Start of line
-   `-: ` - Ruff's stdin indicator
-   `(\d+)` - Captured line number
-   `flags=re.M` - Multi-line mode to match each line

**Replacement**: Adds `example.start_line` offset to convert from example-relative to file-absolute line numbers.

Sources: [pytest_examples/lint.py:58-62]()

### Example Error Message Transformation

| Original Ruff Output | `CodeExample.start_line` | Adjusted Output |
|---------------------|-------------------------|-----------------|
| `-:1:7: F821 Undefined name` | 0 | `testing.md:1:7: F821 Undefined name` |
| `-:1:7: F821 Undefined name` | 10 | `testing.md:11:7: F821 Undefined name` |
| `-:4:12: UP007 Use X | Y` | 0 | `real/file.py:4:12: UP007 Use X | Y` |

Sources: [tests/test_lint.py:24-32]()

---

## Diff Generation

The `code_diff()` function generates unified diffs that show formatting differences with adjusted line numbers to match the original file.

### Diff Generation Pipeline

```mermaid
flowchart TD
    START["code_diff(example, after, config)"] --> SUB1["sub_space(before, config)"]
    START --> SUB2["sub_space(after, config)"]
    
    SUB1 --> DIFF["black.output.diff(before, after, 'before', 'after')"]
    SUB2 --> DIFF
    
    DIFF --> REGEX["Regex: r'^(@@\\s*)(.*)(\\s*@@)$'"]
    
    REGEX --> PROCESS["replace_at_line:<br/>Parse line numbers<br/>Add example.start_line offset"]
    
    PROCESS --> RETURN["Return adjusted diff"]
```

**Diagram: Diff Generation Pipeline** - Shows the steps to create line-number-adjusted diffs.

Sources: [pytest_examples/lint.py:88-95]()

### Implementation Details

The `code_diff()` function at [pytest_examples/lint.py:88-95]():

1.  **Whitespace Visualization**: Calls `sub_space()` to optionally replace spaces with `·` (middle dot) for better visibility [pytest_examples/lint.py:89]()
2.  **Black Diff**: Uses `black.output.diff()` to generate a unified diff [pytest_examples/lint.py:89]()
3.  **Line Number Adjustment**: Applies regex substitution to `@@` headers to add the offset [pytest_examples/lint.py:91-95]()

**Regex Substitution**:
```python
def replace_at_line(match: re.Match[str]) -> str:
    offset = re.sub(r'\d+', lambda m: str(int(m.group(0)) + example.start_line), match.group(2))
    return f'{match.group(1)}{offset}{match.group(3)}'

return re.sub(r'^(@@\s*)(.*)(\s*@@)$', replace_at_line, diff, flags=re.M)
```

This finds diff hunk headers like `@@ -1,3 +1,3 @@` and adds the offset to all line numbers.

Sources: [pytest_examples/lint.py:88-95]()

### Whitespace Visualization

The `sub_space()` helper at [pytest_examples/lint.py:98-102]() conditionally replaces spaces with middle dots:

```python
def sub_space(text: str, config: ExamplesConfig) -> str:
    if config.white_space_dot:
        return text.replace(' ', '·')
    else:
        return text
```

This is controlled by `ExamplesConfig.white_space_dot` and makes trailing whitespace visible in diffs.

Sources: [pytest_examples/lint.py:98-102]()

---

## Configuration Integration

Both Ruff and Black receive configuration from `ExamplesConfig` objects, which translate high-level settings into tool-specific formats.

### Configuration Flow

```mermaid
graph LR
    EC["ExamplesConfig<br/>line_length<br/>target_version<br/>quotes"] --> BM["black_mode()"]
    EC --> RUC["ruff_config()"]
    
    BM --> BF["black_format_str(mode=...)"]
    RUC --> RC["ruff check ... *ruff_config()"]
    
    BF --> OUTPUT1["Formatted Code"]
    RC --> OUTPUT2["Linting Results"]
```

**Diagram: Configuration to Tool Integration** - Shows how configuration flows from `ExamplesConfig` to external tools.

Sources: [pytest_examples/lint.py:12-102](), [pytest_examples/config.py]()

### Configuration Methods

**Black Mode**: `config.black_mode()` returns a `black.Mode` object with:
-   `line_length` - Maximum line length
-   `string_normalization` - Based on `quotes` setting
-   `target_versions` - Python version targets

**Ruff Config**: `config.ruff_config()` returns a tuple of CLI arguments:
-   Creates temporary `pyproject.toml` with configuration
-   Returns `('--config', '/tmp/path/to/config')`
-   Configuration includes `line-length`, `target-version`, and rule selections

For detailed configuration options, see [Configuration System]() and [ExamplesConfig]().

Sources: [pytest_examples/lint.py:12-102](), [pytest_examples/config.py]()

---

## Error Handling

The module defines a custom `FormatError` exception for linting and formatting failures.

### Exception Hierarchy

```mermaid
graph TD
    VE["ValueError"] --> FE["FormatError"]
    
    RC["ruff_check()"] -.raises.-> FE
    RF["ruff_format()"] -.raises.-> FE
    BC["black_check()"] -.raises.-> FE
    
    RC -.raises.-> RE["RuntimeError"]
    RF -.raises.-> RE
```

**Diagram: Exception Types** - Shows the exception hierarchy and which functions raise which errors.

Sources: [pytest_examples/lint.py:20-21]()

### FormatError Usage

`FormatError` is raised when:
-   **Ruff**: Code violates linting rules (return code 1 with output) [pytest_examples/lint.py:56-63]()
-   **Black**: Code formatting doesn't match Black's expected format [pytest_examples/lint.py:83-85]()
-   **Message Format**: Includes indented error details or diffs for easy reading

Example from [pytest_examples/lint.py:63]():
```python
raise FormatError(f'ruff failed:\n{indent(output, "  ")}')
```

Example from [pytest_examples/lint.py:85]():
```python
raise FormatError(f'black failed:\n{indent(diff, "  ")}')
```

The indentation (two spaces) ensures error messages are visually separated from pytest output.

Sources: [pytest_examples/lint.py:20-21](), [pytest_examples/lint.py:63](), [pytest_examples/lint.py:85]()

---

## Testing Strategy

The test suite at `tests/test_lint.py` validates core linting functionality through unit tests.

### Test Coverage

| Test Function | Purpose | Key Assertion |
|---------------|---------|---------------|
| `test_ruff()` | Validates basic Ruff integration | No exception raised for valid code |
| `test_ruff_config()` | Validates configuration passing | `UP007` rule triggers with `target_version='py311'` |
| `test_ruff_offset()` | Validates line number adjustment | Error messages contain correct line numbers |
| `test_black_line_length()` | Validates Black configuration | Exceeding line length raises `FormatError` |

Sources: [tests/test_lint.py:1-38]()

### Test Example: Line Offset Validation

From [tests/test_lint.py:24-32]():
```python
def test_ruff_offset():
    code = 'print(x)\n'
    example = CodeExample.create(code)
    with pytest.raises(FormatError, match='testing.md:1:7: F821 Undefined name'):
        ruff_check(example, ExamplesConfig())
    
    example = CodeExample.create(code, start_line=10)
    with pytest.raises(FormatError, match='testing.md:11:7: F821 Undefined name'):
        ruff_check(example, ExamplesConfig())
```

This test verifies that:
1.  With `start_line=0`, error reports line 1 [tests/test_lint.py:27-28]()
2.  With `start_line=10`, error reports line 11 (10 + 1) [tests/test_lint.py:30-31]()

The line number adjustment is essential for developers to locate errors in their source files.

Sources: [tests/test_lint.py:24-32]()

---

## Integration with Evaluation Engine

The linting functions are called by `EvalExample` during code example validation and formatting.

### Call Sites

```mermaid
graph TD
    EE["EvalExample"] --> RPC["run_print_check()"]
    EE --> RPU["run_print_update()"]
    EE --> LINT["lint()"]
    EE --> FORMAT["format()"]
    
    LINT --> RC["ruff_check()"]
    LINT --> BC["black_check()"]
    
    FORMAT --> BF["black_format()"]
    FORMAT --> RF["ruff_format()"]
    
    RPU --> FORMAT
    
    style EE fill:#ffe1e1
```

**Diagram: Linting Integration Points** - Shows where linting functions are called from the evaluation engine.

Sources: [pytest_examples/eval_example.py]()

### Typical Usage Pattern

1.  **Check Mode**: `eval_example.lint()` calls both `ruff_check()` and `black_check()` to validate code
2.  **Update Mode**: `eval_example.format()` calls `black_format()` and `ruff_format()` to modify code
3.  **Error Handling**: `FormatError` exceptions are caught by `EvalExample` and reported to pytest

For more details on the evaluation workflow, see [Evaluation Engine]().

Sources: [pytest_examples/eval_example.py](), [pytest_examples/lint.py]()

---

# Page: Traceback Manipulation

# Traceback Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/modify_files.py](pytest_examples/modify_files.py)
- [pytest_examples/traceback.py](pytest_examples/traceback.py)

</details>



## Purpose and Scope

This document describes the traceback manipulation system in pytest-examples, which modifies Python exception tracebacks to display accurate line numbers and file paths from original source files (Markdown, Python docstrings) rather than temporary execution files. This system enables pytest to show meaningful error messages that point directly to the documentation source.

For information about how code examples are executed, see [Code Execution and Print Capture](). For details on how these tracebacks integrate with pytest's error reporting, see [Pytest Plugin Integration]().

## Overview

When pytest-examples executes code from documentation, it writes the code to a temporary Python module and runs it. If an exception occurs, the default traceback would reference the temporary file with meaningless line numbers. The traceback manipulation system solves this by reconstructing exception tracebacks to reference the original source files with correct line numbers.

**Sources:** [pytest_examples/traceback.py:1-123]()

## The Problem

```mermaid
graph LR
    subgraph "Original Source"
        MD["README.md<br/>Line 42-45"]
    end
    
    subgraph "Execution"
        TEMP["tmp_module.py<br/>Line 1-4"]
        EXEC["Execute Code"]
        ERROR["Exception Raised"]
    end
    
    subgraph "Without Traceback Manipulation"
        TB1["Traceback points to<br/>tmp_module.py:2"]
        CONFUSING["User confused:<br/>What is tmp_module.py?"]
    end
    
    subgraph "With Traceback Manipulation"
        TB2["Traceback points to<br/>README.md:43"]
        CLEAR["User sees original<br/>documentation line"]
    end
    
    MD --> TEMP
    TEMP --> EXEC
    EXEC --> ERROR
    ERROR --> TB1
    ERROR --> TB2
    TB1 --> CONFUSING
    TB2 --> CLEAR
```

*Diagram: The traceback manipulation problem and solution*

**Sources:** [pytest_examples/traceback.py:11-17]()

## Architecture

The traceback manipulation system consists of two primary functions:

| Function | Purpose | Returns |
|----------|---------|---------|
| `create_example_traceback()` | Orchestrates traceback reconstruction by filtering frames and adjusting line numbers | `TracebackType \| None` |
| `create_custom_frame()` | Creates a frame with modified code object containing correct filename and line offset | `FrameType` |

**Sources:** [pytest_examples/traceback.py:11-31](), [pytest_examples/traceback.py:33-123]()

### System Flow

```mermaid
flowchart TD
    START["Exception with<br/>__traceback__"] --> ITER["Iterate through<br/>traceback chain"]
    
    ITER --> CHECK{"Frame matches<br/>module_path?"}
    CHECK -->|"Yes"| CREATE["create_custom_frame()<br/>Adjust filename<br/>Adjust line numbers"]
    CHECK -->|"No"| SKIP["Skip frame"]
    
    CREATE --> COLLECT["Collect<br/>(frame, lasti, lineno)"]
    SKIP --> NEXT["Next frame"]
    NEXT --> CHECK
    
    COLLECT --> REVERSE["Reverse frame list"]
    REVERSE --> BUILD["Build new traceback<br/>TracebackType chain"]
    BUILD --> RETURN["Return modified<br/>traceback"]
```

*Diagram: Traceback reconstruction process*

**Sources:** [pytest_examples/traceback.py:18-30]()

## Creating Custom Tracebacks

The `create_example_traceback()` function walks the original exception's traceback chain, identifies frames belonging to the temporary execution module, and reconstructs a new traceback with adjusted metadata.

### Frame Filtering

```mermaid
graph TD
    TB["exc.__traceback__"] --> F1["Frame 1:<br/>co_filename = '/usr/lib/pytest.py'"]
    TB --> F2["Frame 2:<br/>co_filename = '/tmp/tmp_module.py'"]
    TB --> F3["Frame 3:<br/>co_filename = '/tmp/tmp_module.py'"]
    
    F1 --> SKIP1["Skip: Not module_path"]
    F2 --> KEEP1["Keep: Matches module_path<br/>Store (frame, lasti, lineno)"]
    F3 --> KEEP2["Keep: Matches module_path<br/>Store (frame, lasti, lineno)"]
    
    KEEP1 --> NEW["New traceback chain<br/>with 2 frames"]
    KEEP2 --> NEW
```

*Diagram: Frame filtering logic in create_example_traceback*

The function at [pytest_examples/traceback.py:20-24]() iterates through the traceback chain:

- Line 22 checks if `frame.f_code.co_filename == module_path` to identify frames from the temporary execution module
- Line 23 calls `create_custom_frame()` to create an adjusted frame
- Line 23 also calculates the adjusted line number by adding `example.start_line` to `tb.tb_lineno`
- Line 24 advances to the next traceback entry

### Traceback Chain Reconstruction

After collecting frames, the function reconstructs the traceback chain in reverse order ([pytest_examples/traceback.py:26-30]()):

1. **Reverse the frame list** (line 26): Frames are collected in forward order but must be linked in reverse to maintain the chain structure
2. **Build chain** (lines 28-29): Create `TracebackType` objects with `tb_next` pointing to the previously created traceback entry
3. **Return result** (line 30): Returns the head of the new traceback chain

**Sources:** [pytest_examples/traceback.py:11-30]()

## Creating Custom Frames

The `create_custom_frame()` function creates a frame object with a modified code object that contains the correct filename and line number offset. This is accomplished through low-level Python C API access via ctypes.

### Code Object Construction

```mermaid
flowchart TD
    FRAME["Original FrameType"] --> CODE["Extract f_code<br/>(CodeType)"]
    
    CODE --> VERSION{"Python<br/>Version?"}
    
    VERSION -->|"3.12+"| CODE312["CodeType with 16 args<br/>co_linetable<br/>co_exceptiontable<br/>co_qualname"]
    VERSION -->|"3.11"| CODE311["CodeType with 15 args<br/>co_lnotab<br/>co_exceptiontable<br/>co_qualname"]
    VERSION -->|"<3.11"| CODE310["CodeType with 14 args<br/>co_lnotab<br/>No co_qualname"]
    
    CODE312 --> MODIFY["Modify:<br/>co_filename → example.path<br/>co_firstlineno → +example.start_line"]
    CODE311 --> MODIFY
    CODE310 --> MODIFY
    
    MODIFY --> NEWCODE["New CodeType"]
```

*Diagram: Code object construction across Python versions*

**Sources:** [pytest_examples/traceback.py:61-116]()

### Python Version Compatibility

The function handles three different Python version ranges with different `CodeType` constructor signatures:

| Python Version | Key Attributes | Lines |
|----------------|----------------|-------|
| 3.12+ | `co_linetable`, `co_exceptiontable`, `co_qualname` | [pytest_examples/traceback.py:63-80]() |
| 3.11 | `co_lnotab`, `co_exceptiontable`, `co_qualname` | [pytest_examples/traceback.py:82-99]() |
| <3.11 | `co_lnotab`, no `co_qualname` | [pytest_examples/traceback.py:101-116]() |

Key modifications made to all versions:
- Line 74/93/112: `co_filename` → `str(example.path)` (original source file path)
- Line 77/96/114: `co_firstlineno` → `f_code.co_firstlineno + example.start_line` (adjust line offset)

**Sources:** [pytest_examples/traceback.py:62-116]()

### ctypes Integration

```mermaid
graph TB
    subgraph "ctypes Setup"
        PTR["Pointer type<br/>P_MEM_TYPE"]
        API1["PyFrame_New<br/>argtypes, restype"]
        API2["PyThreadState_Get<br/>argtypes, restype"]
    end
    
    subgraph "Frame Construction"
        THREAD["Get current thread state<br/>PyThreadState_Get()"]
        CAST["Cast code object id<br/>to pointer"]
        GLOBALS["Original frame.f_globals"]
        LOCALS["Original frame.f_locals"]
    end
    
    subgraph "Result"
        NEWFRAME["New FrameType<br/>with modified code"]
    end
    
    PTR --> API1
    PTR --> API2
    
    API2 --> THREAD
    CAST --> NEWFRAME
    THREAD --> NEWFRAME
    GLOBALS --> NEWFRAME
    LOCALS --> NEWFRAME
```

*Diagram: ctypes-based frame construction*

The implementation at [pytest_examples/traceback.py:43-123]() uses ctypes to access Python C API:

1. **Pointer type determination** (lines 45-48): Calculates pointer size and creates appropriate ctypes type
2. **API function setup** (lines 50-59): Configures argument types and return types for `PyFrame_New` and `PyThreadState_Get`
3. **Frame creation** (lines 118-123): Calls `PyFrame_New` with:
   - Current thread state from `PyThreadState_Get()` ([pytest_examples/traceback.py:119]())
   - Modified code object cast to pointer ([pytest_examples/traceback.py:120]())
   - Original frame's global and local dictionaries ([pytest_examples/traceback.py:121-122]())

**Sources:** [pytest_examples/traceback.py:43-123]()

## Implementation Details

### Code Entity Map

```mermaid
graph TD
    subgraph "Public API"
        CREATE_TB["create_example_traceback()<br/>exc, module_path, example<br/>→ TracebackType | None"]
    end
    
    subgraph "Internal Functions"
        CREATE_FRAME["create_custom_frame()<br/>frame, example<br/>→ FrameType"]
    end
    
    subgraph "Python C API (via ctypes)"
        PY_FRAME["PyFrame_New()"]
        PY_THREAD["PyThreadState_Get()"]
    end
    
    subgraph "Python Types"
        CODETYPE["CodeType<br/>Version-specific constructor"]
        FRAMETYPE["FrameType"]
        TBTYPE["TracebackType"]
    end
    
    CREATE_TB --> CREATE_FRAME
    CREATE_FRAME --> CODETYPE
    CREATE_FRAME --> PY_FRAME
    CREATE_FRAME --> PY_THREAD
    
    PY_FRAME --> FRAMETYPE
    CREATE_TB --> TBTYPE
    
    style CREATE_TB fill:#f9f9f9
    style CREATE_FRAME fill:#f9f9f9
```

*Diagram: Code entity relationships in traceback.py*

**Sources:** [pytest_examples/traceback.py:1-123]()

### Key Data Transformations

The system performs these key transformations:

| Original | Transformed | Purpose |
|----------|-------------|---------|
| `tb.tb_frame.f_code.co_filename` = `"/tmp/tmp_xyz.py"` | `co_filename` = `example.path` (e.g., `"README.md"`) | Show original file in traceback |
| `tb.tb_lineno` = `2` | `tb.tb_lineno` = `2 + example.start_line` (e.g., `44`) | Adjust to original file's line numbers |
| `f_code.co_firstlineno` = `1` | `co_firstlineno` = `1 + example.start_line` | Adjust code object's first line |
| All frames in chain | Only frames matching `module_path` | Filter out pytest/system frames |

**Sources:** [pytest_examples/traceback.py:22-23](), [pytest_examples/traceback.py:74](), [pytest_examples/traceback.py:77]()

### Usage Context

This module is invoked when exceptions occur during example execution. The typical call chain:

1. `EvalExample.run()` or related methods execute code
2. Exception is raised in temporary module
3. Exception handler calls `create_example_traceback()` with the exception, module path, and `CodeExample` ([pytest_examples/traceback.py:11]())
4. Modified traceback is attached to the exception for pytest to display

**Sources:** [pytest_examples/traceback.py:11-17]()

### Safety and Limitations

The implementation includes several important notes:

- **Line 14**: Comments acknowledge this is "horrible hacking" but "miraculously seems to work" ([pytest_examples/traceback.py:14]())
- **Line 16**: Only frames within the example are included; external frames are filtered out ([pytest_examples/traceback.py:16]())
- **Line 40**: Credits external sources for the ctypes approach ([pytest_examples/traceback.py:40]())
- **Python version dependencies**: The code must be updated when Python changes `CodeType` constructor signature ([pytest_examples/traceback.py:61-116]())

The approach relies on undocumented behavior of the Python C API and internal frame/code object structure, making it potentially fragile across Python versions but necessary for good user experience.

**Sources:** [pytest_examples/traceback.py:11-42]()

---

# Page: File Modification

# File Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/modify_files.py](pytest_examples/modify_files.py)
- [pytest_examples/traceback.py](pytest_examples/traceback.py)
- [tests/test_update.py](tests/test_update.py)

</details>



## Purpose and Scope

This document describes the in-place file modification mechanism used by pytest-examples to update source files when the `--update-examples` flag is enabled. The system provides safe, atomic updates to multiple code examples across multiple files by validating uniqueness constraints, detecting group-based conflicts, and performing index-based content replacement while preserving indentation.

For information about how examples are discovered and parsed before modification, see [Discovery System](). For details on the update workflow from a user perspective, see [Update Mode]().

## Overview

The file modification system is implemented in `modify_files.py` and provides a single entry point function `_modify_files()` that processes a list of `CodeExample` objects and writes their updated content back to their source files. The system enforces three critical safety constraints:

1.  **Uniqueness**: No example can be updated more than once in a single run
2.  **Group isolation**: Files cannot be modified across different example groups
3.  **Index stability**: Examples within a file are processed in reverse order to maintain valid indices

Sources: [pytest_examples/modify_files.py:1-50]()

## Entry Point: `_modify_files` Function

The `_modify_files()` function signature:

```python
def _modify_files(examples: list[CodeExample]) -> str
```

| Parameter  | Type                  | Description                                   |
| :--------- | :-------------------- | :-------------------------------------------- |
| `examples` | `list[CodeExample]`   | List of code examples with updated source content |
| **Returns** | `str`                 | Summary message describing modifications made |

This function is called by the pytest plugin during session teardown when `--update-examples` is enabled. Each `CodeExample` in the input list must have:
- `source`: The new formatted/updated code
- `path`: Path to the source file
- `start_index`: Character offset where example begins
- `end_index`: Character offset where example ends
- `indent`: Number of spaces to preserve indentation
- `group`: Optional grouping identifier
- `test_id`: Identifier of the test that processed this example

Sources: [pytest_examples/modify_files.py:12-50]()

## Validation: Uniqueness Constraint

```mermaid
flowchart TD
    INPUT["Input: list[CodeExample]"]
    SET["unique_examples: set[str]"]
    
    INPUT --> LOOP["For each example"]
    LOOP --> STR["Convert to str(ex)"]
    STR --> CHECK{"str in set?"}
    
    CHECK -->|"Yes"| ERROR["Raise RuntimeError<br/>with all examples<br/>and test IDs"]
    CHECK -->|"No"| ADD["Add to unique_examples"]
    
    ADD --> NEXT{"More examples?"}
    NEXT -->|"Yes"| LOOP
    NEXT -->|"No"| VALID["Validation passed"]
    
    ERROR --> FAIL["Modification aborted"]
    VALID --> CONTINUE["Continue to<br/>group validation"]
```

**Diagram: Uniqueness validation process**

The uniqueness check prevents the same code example from being updated by multiple tests, which would cause undefined behavior. The validation uses `str(ex)` representation of each example, which includes the file path and line numbers:

```python
for ex in examples:
    s = str(ex)
    if s in unique_examples:
        examples_str = '\n'.join(f'  {ex} (test: {ex.test_id})' for ex in examples)
        raise RuntimeError(f'Cannot update the same example in separate tests!\nexamples:\n{examples_str}')
    unique_examples.add(s)
```

The error message includes all examples with their associated test IDs to help developers identify the conflict.

Sources: [pytest_examples/modify_files.py:14-21]()

## Validation: Group-Based Conflict Detection

```mermaid
flowchart TD
    START["Sorted examples by<br/>(group, start_line) desc"]
    INIT["files: set[Path] = set()"]
    
    START --> INIT
    INIT --> GROUPBY["Group by ex.group"]
    
    GROUPBY --> ITERATE["For each group"]
    ITERATE --> COLLECT["new_files = {ex.path for ex in group}"]
    
    COLLECT --> CHECK{"new_files ∩ files<br/>non-empty?"}
    
    CHECK -->|"Yes"| ERROR["RuntimeError:<br/>Cannot update same file<br/>in separate groups"]
    CHECK -->|"No"| UNION["files |= new_files"]
    
    UNION --> MORE{"More groups?"}
    MORE -->|"Yes"| ITERATE
    MORE -->|"No"| SUCCESS["Validation passed"]
    
    ERROR --> ABORT["Modification aborted"]
    SUCCESS --> PROCESS["Proceed to<br/>file modification"]
```

**Diagram: Group-based conflict detection algorithm**

The group validation ensures that when examples are organized into groups (typically sharing `module_globals` state), each file is only modified within a single group. This prevents race conditions where different groups might have conflicting updates to the same file:

```python
files: set[Path] = set()
examples.sort(key=lambda x: (x.group, x.start_line), reverse=True)

for _, g in groupby(examples, key=lambda x: x.group):
    new_files = {ex.path for ex in g}
    if new_files & files:
        raise RuntimeError('Cannot update the same file in separate groups!')
    files |= new_files
```

The sorting by `(group, start_line)` in reverse order serves two purposes:
1.  Groups examples for the `groupby` operation
2.  Orders examples within each file from bottom to top

Sources: [pytest_examples/modify_files.py:23-32]()

## Index-Based Content Replacement

```mermaid
flowchart TD
    START["For each path, group examples"]
    
    START --> READ["content = path.read_text()"]
    READ --> INIT["count = 0"]
    
    INIT --> LOOP["For each example<br/>(reverse line order)"]
    
    LOOP --> INDENT{"example.indent?"}
    INDENT -->|"Yes"| INDENT_SRC["new_source =<br/>indent(source, spaces)"]
    INDENT -->|"No"| USE_SRC["new_source = source"]
    
    INDENT_SRC --> REPLACE
    USE_SRC --> REPLACE["content = content[:start_index]<br/>+ new_source<br/>+ content[end_index:]"]
    
    REPLACE --> INC["count += 1"]
    INC --> MORE{"More examples?"}
    
    MORE -->|"Yes"| LOOP
    MORE -->|"No"| WRITE["path.write_text(content)"]
    
    WRITE --> SUMMARY["msg += 'path count examples updated'"]
```

**Diagram: Index-based replacement algorithm**

The content replacement uses character-based indices rather than line-based operations. This approach is more reliable because:

1.  **Precision**: Character indices are exact and unambiguous
2.  **Whitespace handling**: Preserves all formatting outside examples
3.  **Multi-line support**: Naturally handles code blocks spanning many lines

The key technique is processing examples in reverse order (highest line number first):

| Processing Order | Example A (lines 10-15) | Example B (lines 20-25) |
| :--------------- | :---------------------- | :---------------------- |
| **Forward**      | Modifying A shifts B's indices → ❌ Wrong | B's indices now invalid |
| **Reverse**      | B processed first → ✓ Correct | A's indices still valid |

The replacement logic:

```python
for ex in g:  # Already sorted reverse by line number
    example: CodeExample = ex
    new_source = example.source
    if example.indent:
        new_source = indent(new_source, ' ' * example.indent)
    content = content[: example.start_index] + new_source + content[example.end_index :]
```

By processing from the end of the file toward the beginning, earlier indices remain valid even as we modify the content string.

Sources: [pytest_examples/modify_files.py:36-48]()

## Indentation Handling

Code examples in documentation often have indentation (e.g., within list items or nested blocks). The `CodeExample.indent` attribute stores the number of leading spaces that should be preserved:

```python
if example.indent:
    new_source = indent(new_source, ' ' * example.indent)
```

This uses `textwrap.indent()` to add the specified number of spaces to the beginning of each line in the updated source code. The original file content before `start_index` and after `end_index` already contains the surrounding context with proper indentation.

**Example:**

```
Original markdown:
  - Example:
    ```python
    print("hello")
    ```

CodeExample attributes:
  - indent: 4
  - start_index: 30
  - end_index: 46
  - source: "print('hello')\n"

Result after indent():
    print('hello')
```

Sources: [pytest_examples/modify_files.py:41-43]()

## Complete Modification Flow

```mermaid
sequenceDiagram
    participant Plugin as "__init__.py<br/>pytest_terminal_summary"
    participant Modify as "modify_files.py<br/>_modify_files()"
    participant FS as "File System"
    
    Plugin->>Modify: "_modify_files(examples_to_update)"
    
    rect rgb(240, 240, 240)
        Note over Modify: Validation Phase
        Modify->>Modify: Check uniqueness<br/>(str(ex) not duplicated)
        Modify->>Modify: Sort by (group, line) desc
        Modify->>Modify: Check group conflicts<br/>(no file in multiple groups)
    end
    
    rect rgb(240, 240, 240)
        Note over Modify: Modification Phase
        loop For each file path
            Modify->>FS: Read file content
            FS-->>Modify: content string
            
            loop For each example (reverse order)
                Modify->>Modify: Apply indentation
                Modify->>Modify: Replace content[start:end]
            end
            
            Modify->>FS: Write updated content
        end
    end
    
    Modify-->>Plugin: "Summary string<br/>(N examples in M files)"
    Plugin->>Plugin: Print to terminal
```

**Diagram: Complete modification sequence from plugin to file system**

The modification process is atomic per file: the entire file content is read into memory, all examples are updated in the content string, then the complete result is written back. This prevents partial updates if an error occurs mid-processing.

Sources: [pytest_examples/modify_files.py:12-50]()

## Summary Generation

The function returns a multi-line summary string that is displayed to the user:

```python
msg = [f'pytest-examples: {len(examples)} examples to update in {len(files)} file(s)...']

for path, g in groupby(examples, key=lambda ex: ex.path):
    # ... modification logic ...
    msg.append(f'  {path} {count} examples updated')

return '\n'.join(msg)
```

Example output:
```
pytest-examples: 5 examples to update in 3 file(s)...
  docs/usage.md 2 examples updated
  docs/advanced.md 1 examples updated
  src/example.py 2 examples updated
```

This provides clear feedback about which files were modified and how many examples in each file.

Sources: [pytest_examples/modify_files.py:34-50]()

## Error Scenarios

The modification system can raise `RuntimeError` in two scenarios:

### Duplicate Example Error

**Condition**: The same example appears multiple times in the update list

**Error message format**:
```
Cannot update the same example in separate tests!
examples:
  example.py:10-15 (test: test_example_1)
  example.py:10-15 (test: test_example_2)
```

**Cause**: Multiple test functions attempted to update the same code block, typically due to incorrect test parameterization or `find_examples()` usage. This is demonstrated in `test_update_repeat_example` [tests/test_update.py:96-132]().

### Group Conflict Error

**Condition**: A file appears in multiple example groups

**Error message**:
```
Cannot update the same file in separate groups!
```

**Cause**: Examples from different groups (with separate `module_globals` contexts) target the same file. This indicates a test design issue where example groups should be reorganized. This is demonstrated in `test_update_repeat_file` [tests/test_update.py:135-171]().

Sources: [pytest_examples/modify_files.py:18-20](), [pytest_examples/modify_files.py:31]()

## Testing

The file modification system is tested via integration tests in `tests/test_update.py` and `tests/test_update_examples_dir.py`. `test_update.py` contains specific scenarios for file modification, including successful updates and error conditions.

```mermaid
flowchart LR
    subgraph "tests/test_update.py"
        A[test_update_files] --> B{pytester.runpytest<br/>--update-examples}
        B --> C[Assert file content matches expected]
        D[test_update_repeat_example] --> E{pytester.runpytest<br/>--update-examples}
        E --> F[Assert RuntimeError: "Cannot update the same example in separate tests!"]
        G[test_update_repeat_file] --> H{pytester.runpytest<br/>--update-examples}
        H --> I[Assert RuntimeError: "Cannot update the same file in separate groups!"]
    end
```

**Diagram: Test cases for file modification in `tests/test_update.py`**

The `test_update_files` function [tests/test_update.py:4-93]() sets up markdown and Python files with code examples, then runs pytest with `--update-examples`. It asserts that the file contents are correctly updated with print markers.

Sources: [tests/test_update.py:4-171]()

## Integration with Pytest Plugin

The `_modify_files()` function is called from the pytest plugin's session teardown:

1.  During test execution, tests using the `eval_example` fixture accumulate examples to update
2.  The fixture collects these in a session-scoped list
3.  After all tests complete, `pytest_terminal_summary` hook calls `_modify_files()`
4.  The summary is printed to the terminal unless `--update-examples-disable-summary` is used

For more details on the plugin integration, see [Pytest Plugin Integration]().

Sources: [pytest_examples/modify_files.py:1-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest_examples/config.py](pytest_examples/config.py)
- [pytest_examples/eval_example.py](pytest_examples/eval_example.py)
- [pytest_examples/find_examples.py](pytest_examples/find_examples.py)
- [pytest_examples/run_code.py](pytest_examples/run_code.py)
- [tests/test_find_examples.py](tests/test_find_examples.py)

</details>


This page defines terms and concepts specific to the `pytest-examples` codebase. It aims to clarify jargon and provide pointers to their implementation within the project.

## CodeExample
The `CodeExample` class [pytest_examples/find_examples.py:14-38]() is a dataclass that encapsulates all relevant information about a Python code block extracted from a source file (Markdown or Python docstring). It serves as the primary data structure for representing code examples throughout the `pytest-examples` plugin.

**Attributes:**
*   `source` [pytest_examples/find_examples.py:18-19](): The actual Python code as a string, with any leading indentation removed.
*   `path` [pytest_examples/find_examples.py:20-21](): The `Path` object to the file where the example was found.
*   `start_line` [pytest_examples/find_examples.py:22-23](): The 1-based line number in the original file where the example begins.
*   `end_line` [pytest_examples/find_examples.py:24-25](): The 1-based line number in the original file where the example ends.
*   `start_index` [pytest_examples/find_examples.py:26-27](): The character index in the original file where the example's source code begins.
*   `end_index` [pytest_examples/find_examples.py:28-29](): The character index in the original file where the example's source code ends.
*   `prefix` [pytest_examples/find_examples.py:30-31](): The language prefix of the code block (e.g., `py`, `{.py .test="skip"}`). This often contains metadata.
*   `indent` [pytest_examples/find_examples.py:32-33](): The number of spaces of indentation of the code block in the original file.
*   `group` [pytest_examples/find_examples.py:34-35](): A `UUID` that uniquely identifies a group of examples. This is particularly useful for examples found within the same docstring or markdown file, allowing them to be treated as a logical unit for certain operations (e.g., file modification).
*   `test_id` [pytest_examples/find_examples.py:36-37](): An identifier for the pytest test node that generated this example.

**Methods:**
*   `create()` [pytest_examples/find_examples.py:39-66](): A class method primarily used for testing to easily construct `CodeExample` instances.
*   `module_name` [pytest_examples/find_examples.py:68-71](): A property that generates a unique module name for the example, useful for pytest's assertion rewriting.
*   `prefix_settings()` [pytest_examples/find_examples.py:73-81](): Parses key-value pairs from the `prefix` string (e.g., `py foo="bar"`).
*   `prefix_tags()` [pytest_examples/find_examples.py:83-95](): Extracts tags (e.g., `.foo`, `.bar`) from the `prefix` string.
*   `in_py_file()` [pytest_examples/find_examples.py:97-99](): Checks if the example originated from a Python file.

```mermaid
classDiagram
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
        +create(...)
        +module_name() str
        +prefix_settings() dict
        +prefix_tags() set
        +in_py_file() bool
    }
```
Sources:
* `pytest_examples/find_examples.py:14-38`
* `pytest_examples/find_examples.py:39-66`
* `pytest_examples/find_examples.py:68-71`
* `pytest_examples/find_examples.py:73-81`
* `pytest_examples/find_examples.py:83-95`
* `pytest_examples/find_examples.py:97-99`

## prefix settings
`prefix settings` refers to key-value pairs embedded within the code block's language prefix in Markdown or docstrings. For example, in ````{.py .test="skip"}````, `test="skip"` is a prefix setting. These settings are parsed by the `CodeExample.prefix_settings()` method [pytest_examples/find_examples.py:73-81]() and allow for custom metadata or instructions to be associated with an example.

Sources:
* `pytest_examples/find_examples.py:73-81`
* `tests/test_find_examples.py:21-23`

## group UUID
A `group UUID` (Universally Unique Identifier) is a `UUID` assigned to a set of `CodeExample` objects that originate from the same logical block of content, such as a single Markdown file or a single Python docstring. This allows the plugin to track related examples, which is crucial for operations like updating multiple examples within the same source file. The `group` attribute [pytest_examples/find_examples.py:34-35]() of `CodeExample` stores this UUID. It is generated using `uuid4()` [pytest_examples/find_examples.py:129]() during the example discovery process.

Sources:
* `pytest_examples/find_examples.py:34-35`
* `pytest_examples/find_examples.py:129`

## print markers ` #>`
Print markers, specifically ` #>`, are special comments used in code examples to indicate the expected output of a `print()` statement. When `pytest-examples` runs an example with print checking enabled (`run_print_check` [pytest_examples/eval_example.py:98-118]()), it captures the actual output and compares it against the content following these markers. If the `--update-examples` flag is used, the plugin can automatically update these markers with the current output (`run_print_update` [pytest_examples/eval_example.py:120-144]()).

Example:
```python
print('hello')  #> hello
```

Sources:
* `pytest_examples/eval_example.py:98-118`
* `pytest_examples/eval_example.py:120-144`

## white_space_dot
The `white_space_dot` configuration option [pytest_examples/config.py:30-31]() is a boolean setting within `ExamplesConfig`. When set to `True`, it causes spaces in example diffs (e.g., during linting or print output comparison) to be replaced with the `·` (middle dot) character. This makes whitespace differences more visible in test output, aiding in debugging formatting issues.

Sources:
* `pytest_examples/config.py:30-31`

## update mode
`update mode` is an operational state of `pytest-examples` activated by passing the `--update-examples` flag to `pytest`. In this mode, instead of just checking for correctness (e.g., linting, print output validation), the plugin attempts to automatically modify the source files to correct formatting issues or update expected print outputs.

When `update mode` is active:
*   `EvalExample.run_print_update()` [pytest_examples/eval_example.py:120-144]() is called to execute examples and update ` #>` print markers.
*   `EvalExample.format()` [pytest_examples/eval_example.py:240-250]() is called to apply Black and Ruff formatting to the code example.
*   The `_mark_for_update()` method [pytest_examples/eval_example.py:260-262]() is used to queue `CodeExample` objects for file modification.
*   The `update_examples` property [pytest_examples/eval_example.py:74-75]() of `EvalExample` indicates if this mode is active.

```mermaid
graph TD
    A[pytest --update-examples] --> B{EvalExample.update_examples is True?};
    B -- Yes --> C{Run Example};
    C --> D[EvalExample.run_print_update()];
    C --> E[EvalExample.format()];
    D --> F[Update print markers in CodeExample.source];
    E --> G[Apply Black/Ruff formatting to CodeExample.source];
    F --> H[EvalExample._mark_for_update(example)];
    G --> H;
    H --> I[Queue CodeExample for file modification];
    I --> J[Write updated content back to original file];
    B -- No --> K[Run Example in check mode];
```
Sources:
* `pytest_examples/eval_example.py:74-75`
* `pytest_examples/eval_example.py:120-144`
* `pytest_examples/eval_example.py:240-250`
* `pytest_examples/eval_example.py:260-262`