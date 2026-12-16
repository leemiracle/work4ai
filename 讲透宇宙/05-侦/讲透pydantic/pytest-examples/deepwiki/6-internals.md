<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pytest-examples · page 6 Internals · fetched 2026-11-25 -->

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

