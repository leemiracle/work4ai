<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pytest-examples · page 7 Glossary · fetched 2026-11-25 -->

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