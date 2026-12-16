<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pytest-examples · page 3 Usage Guide · fetched 2026-11-25 -->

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

