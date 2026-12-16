<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 6 Auto-Tracing · fetched 2026-11-25 -->

# Auto-Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/auto_trace_samples/__init__.py](tests/auto_trace_samples/__init__.py)
- [tests/auto_trace_samples/foo.py](tests/auto_trace_samples/foo.py)
- [tests/test_auto_trace.py](tests/test_auto_trace.py)

</details>



Auto-tracing provides automatic instrumentation of Python code without requiring manual decoration of functions. The system uses AST (Abstract Syntax Tree) rewriting at import time to inject tracing spans into function bodies, enabling zero-code-change observability for modules that match specified patterns.

For specific integration patterns with frameworks and libraries, see [Framework and Library Integrations](#5). For manual instrumentation using decorators, see [Function Instrumentation](#3.3).

## Overview

Auto-tracing intercepts Python's import system to transform source code before it executes. When a module matching the configured patterns is imported, the system parses its source into an AST, rewrites function definitions to wrap their bodies in span contexts, and then compiles and executes the modified AST. This enables comprehensive tracing of application code without modifying the source files themselves.

The system operates by:
1. Installing a custom finder in `sys.meta_path` to intercept module imports
2. Identifying modules that match user-specified patterns
3. Parsing matched module source code into AST nodes
4. Transforming the AST to inject `with logfire_span(...)` statements around function bodies
5. Compiling and loading the transformed code

**Sources:** [tests/test_auto_trace.py:25-69]()

## System Architecture

```mermaid
graph TB
    subgraph "Import System"
        APP["Application Import<br/>import my_module"]
        META_PATH["sys.meta_path[1]<br/>LogfireFinder"]
        PLAIN_FINDER["sys.meta_path[2+]<br/>Standard Finders"]
    end
    
    subgraph "Module Filtering"
        MODULES_FILTER["modules_filter()<br/>Pattern Matching"]
        AUTO_TRACE_MODULE["AutoTraceModule<br/>parts_start_with()"]
        CHECK_IMPORTED["check_imported_modules<br/>error/warn/ignore"]
    end
    
    subgraph "AST Transformation"
        LOADER["LogfireLoader"]
        READ_SOURCE["Read Source Code"]
        PARSE_AST["ast.parse()"]
        TRANSFORMER["BaseTransformer<br/>visit_FunctionDef<br/>visit_AsyncFunctionDef<br/>visit_ClassDef"]
        REWRITE["rewrite_function()<br/>Inject with statements"]
        COMPILE["compile(ast)"]
    end
    
    subgraph "Runtime Components"
        CONTEXT_FACTORIES["context_factories<br/>List of span callables"]
        FAST_SPAN["_fast_span<br/>Optimized context manager"]
        MIN_DURATION["min_duration Filter<br/>Skip fast functions"]
        NO_AUTO_TRACE["@no_auto_trace<br/>Explicit exclusion"]
    end
    
    subgraph "Span Creation"
        SPAN_CTX["Span Context Manager<br/>Automatic timing"]
        LOGFIRE_ARGS["LogfireArgs<br/>tags, sample_rate<br/>msg_template, span_name"]
    end
    
    APP --> META_PATH
    META_PATH --> MODULES_FILTER
    MODULES_FILTER --> AUTO_TRACE_MODULE
    AUTO_TRACE_MODULE --> CHECK_IMPORTED
    
    CHECK_IMPORTED -->|"Match"| LOADER
    CHECK_IMPORTED -->|"No Match"| PLAIN_FINDER
    
    LOADER --> READ_SOURCE
    READ_SOURCE --> PARSE_AST
    PARSE_AST --> TRANSFORMER
    TRANSFORMER --> REWRITE
    TRANSFORMER --> NO_AUTO_TRACE
    REWRITE --> CONTEXT_FACTORIES
    REWRITE --> COMPILE
    
    CONTEXT_FACTORIES --> FAST_SPAN
    FAST_SPAN --> MIN_DURATION
    MIN_DURATION --> SPAN_CTX
    
    LOGFIRE_ARGS --> FAST_SPAN
    LOGFIRE_ARGS --> SPAN_CTX
```

**Diagram: Auto-Tracing Import Hook Architecture**

This diagram shows the complete flow from module import through AST transformation to runtime span creation. The `LogfireFinder` intercepts imports, the `LogfireLoader` transforms matching modules, and `_fast_span` provides optimized runtime performance.

**Sources:** [tests/test_auto_trace.py:25-48](), [logfire/_internal/ast_utils.py:40-145]()

## Key Components

### LogfireFinder

The `LogfireFinder` class is inserted into `sys.meta_path` at position 1 (after any existing Logfire finders) to intercept module imports. It implements Python's import protocol by providing a `find_spec()` method that checks if a module matches the configured patterns.

The finder delegates actual module matching to a `modules_filter()` callable, which typically checks if the module name starts with any of the specified prefixes using `AutoTraceModule.parts_start_with()`.

**Sources:** [tests/test_auto_trace.py:32-41]()

### LogfireLoader

When a module matches, the `LogfireFinder` returns a `ModuleSpec` with a `LogfireLoader` instance. This loader:
- Wraps the original loader from the module's spec (typically a `SourceFileLoader`)
- Reads the source code
- Parses it into an AST
- Applies transformations via `rewrite_ast()`
- Compiles and executes the transformed AST

The loader preserves the module's original spec information to ensure compatibility with tools like `importlib.resources` that rely on loader metadata.

**Sources:** [tests/test_auto_trace.py:48-63]()

### BaseTransformer

The `BaseTransformer` class in [logfire/_internal/ast_utils.py:40-145]() is an `ast.NodeTransformer` that walks the AST and rewrites function definitions. It maintains a `qualname_stack` to track the qualified name of nested functions and classes (e.g., `func.<locals>.Class.method`).

Key methods:
- `visit_FunctionDef()` and `visit_AsyncFunctionDef()` - handle function definitions
- `visit_ClassDef()` - track class context for qualified names
- `rewrite_function()` - wraps function bodies in `with` statements
- `logfire_method_call_node()` - abstract method for creating the span call node
- `logfire_method_arg_values()` - generates span name and attributes

**Sources:** [logfire/_internal/ast_utils.py:40-145](), [tests/test_auto_trace.py:265-373]()

### AutoTraceModule

The `AutoTraceModule` class represents a module being considered for tracing and provides the `parts_start_with()` method for pattern matching. This method splits module names by dots and checks if any configured prefix matches the start of the module path.

For example, with pattern `['foo', 'bar']`:
- ✓ Matches: `foo`, `foo.spam`, `bar.spam`
- ✗ No match: `spam`, `spam.foo`, `spam.bar`

**Sources:** [tests/test_auto_trace.py:375-394]()

## Transformation Example

The transformation process can be illustrated with a simple example:

### Before Transformation
```python
def func():
    """A docstring"""
    x = 1
    return x
```

### After Transformation
```python
def func():
    """A docstring"""
    with logfire_span[0]():
        x = 1
        return x
```

The transformer:
1. Preserves docstrings as the first statement (not wrapped in span)
2. Wraps the remaining function body in a `with` statement
3. Generates a unique index for each context factory
4. Skips functions with trivial bodies (only `pass`, `...`, or docstring)

**Sources:** [tests/test_auto_trace.py:265-323](), [logfire/_internal/ast_utils.py:74-118]()

## Function Exclusion

### no_auto_trace Decorator

Functions and classes can be explicitly excluded from tracing using the `@no_auto_trace` decorator (or `@logfire.no_auto_trace`):

```python
from logfire import no_auto_trace

@no_auto_trace
def not_traced_func():
    return 1

class TracedClass:
    def traced_method(self):
        return 1
    
    @no_auto_trace
    def not_traced_method(self):
        return 1
```

When `@no_auto_trace` decorates a class, all methods within that class are excluded. Nested functions inside excluded functions are also excluded.

**Sources:** [tests/test_auto_trace.py:398-488]()

### Generator and Async Function Handling

The transformer intelligently handles generators and async functions:
- Regular functions containing `yield` or `yield from` are excluded (to avoid breaking generator semantics)
- Async functions and async generators are traced normally
- Lambda functions inside generators are excluded

This prevents issues where wrapping a generator in a context manager would change its behavior.

**Sources:** [tests/test_auto_trace.py:491-508]()

## Configuration and Control Flow

```mermaid
graph TB
    subgraph "Installation"
        INSTALL["install_auto_tracing()<br/>modules, min_duration<br/>check_imported_modules"]
        VALIDATE_MODULES["Validate modules<br/>list[str] or callable"]
        CHECK_ALREADY["Check Already Imported<br/>sys.modules inspection"]
    end
    
    subgraph "Import-Time Checks"
        ALREADY_ERROR["AutoTraceModuleAlreadyImportedException<br/>check_imported_modules='error'"]
        ALREADY_WARN["AutoTraceModuleAlreadyImportedWarning<br/>check_imported_modules='warn'"]
        ALREADY_IGNORE["Proceed<br/>check_imported_modules='ignore'"]
    end
    
    subgraph "Runtime Filtering"
        FIRST_CALL["First Function Call<br/>Measure duration only"]
        DURATION_CHECK["Duration >= min_duration?"]
        NO_SPAN["Skip span creation<br/>Return immediately"]
        CREATE_SPAN["Create span with<br/>_fast_span"]
    end
    
    subgraph "Span Configuration"
        LOGFIRE_INSTANCE["Logfire Instance<br/>tags, sample_rate"]
        LOGFIRE_ARGS_OBJ["LogfireArgs<br/>Merged configuration"]
        SPAN_ATTRIBUTES["Span Attributes<br/>code.filepath, code.lineno<br/>code.function, msg_template"]
    end
    
    INSTALL --> VALIDATE_MODULES
    VALIDATE_MODULES --> CHECK_ALREADY
    
    CHECK_ALREADY -->|"'error'"| ALREADY_ERROR
    CHECK_ALREADY -->|"'warn'"| ALREADY_WARN
    CHECK_ALREADY -->|"'ignore'"| ALREADY_IGNORE
    
    ALREADY_WARN --> INSTALL
    ALREADY_IGNORE --> INSTALL
    
    INSTALL --> FIRST_CALL
    FIRST_CALL --> DURATION_CHECK
    DURATION_CHECK -->|"No"| NO_SPAN
    DURATION_CHECK -->|"Yes"| CREATE_SPAN
    
    CREATE_SPAN --> LOGFIRE_INSTANCE
    LOGFIRE_INSTANCE --> LOGFIRE_ARGS_OBJ
    LOGFIRE_ARGS_OBJ --> SPAN_ATTRIBUTES
```

**Diagram: Configuration Flow and Runtime Decisions**

**Sources:** [tests/test_auto_trace.py:195-218](), [tests/test_auto_trace.py:510-560]()

## Performance Optimization

### min_duration Filtering

The `min_duration` parameter enables performance optimization by only creating spans for functions that take at least the specified duration (in seconds). This is implemented through a two-phase approach:

1. **First Invocation**: The function executes normally while measuring its duration. No span is created.
2. **Subsequent Invocations**: If the measured duration from the first call met the threshold, future calls create spans. Otherwise, the function continues to execute without tracing overhead.

This approach avoids the overhead of span creation for short-lived functions while still capturing meaningful traces.

**Sources:** [tests/test_auto_trace.py:510-560]()

### _fast_span Optimization

Auto-tracing uses `_fast_span` instead of the standard `logfire.span()` for optimized performance. The fast span implementation:
- Pre-computes span attributes at import time
- Minimizes runtime overhead
- Integrates with the duration filtering mechanism
- Records metrics conditionally based on configuration

**Sources:** High-level architecture diagram from context

## Module Import Validation

### Already Imported Modules

The `check_imported_modules` parameter controls behavior when attempting to trace modules that are already imported:

| Value | Behavior |
|-------|----------|
| `'error'` (default) | Raises `AutoTraceModuleAlreadyImportedException` |
| `'warn'` | Issues `AutoTraceModuleAlreadyImportedWarning` and proceeds |
| `'ignore'` | Proceeds silently with installation |

This validation prevents scenarios where modules imported before `install_auto_tracing()` would not be traced, leading to incomplete instrumentation.

**Sources:** [tests/test_auto_trace.py:195-218]()

## Span Attributes and Metadata

Auto-traced spans include standardized attributes:

| Attribute | Description | Example Value |
|-----------|-------------|---------------|
| `logfire.msg_template` | Span message template | `"Calling tests.auto_trace_samples.foo.bar"` |
| `logfire.msg` | Resolved message | Same as template for auto-trace |
| `code.filepath` | Source file name | `"foo.py"` |
| `code.lineno` | Function definition line | `123` |
| `code.function` | Qualified function name | `"foo.<locals>.Class.method"` |
| `logfire.tags` | Tags from Logfire instance | `('testing', 'auto-tracing')` |
| `logfire.span_type` | Span type | `"span"` or `"pending_span"` |

The instrumentation scope for all auto-traced spans is set to `'logfire.auto_tracing'`.

**Sources:** [tests/test_auto_trace.py:71-187](), [logfire/_internal/ast_utils.py:123-144]()

## Nested Function and Class Support

The transformer handles complex nesting scenarios:

```mermaid
graph TB
    MODULE["Module Level"]
    FUNC1["func()"]
    CLASS1["Class"]
    METHOD1["method()"]
    FUNC2["func().<locals>"]
    CLASS2["func().<locals>.Class"]
    METHOD2["func().<locals>.Class.method()"]
    
    MODULE --> FUNC1
    MODULE --> CLASS1
    FUNC1 --> FUNC2
    FUNC1 --> CLASS2
    CLASS1 --> METHOD1
    CLASS2 --> METHOD2
    
    FUNC1 -.qualname.-> FUNC1_Q["'func'"]
    CLASS1 -.qualname.-> CLASS1_Q["'Class'"]
    METHOD1 -.qualname.-> METHOD1_Q["'Class.method'"]
    FUNC2 -.qualname.-> FUNC2_Q["'func.<locals>.func'"]
    METHOD2 -.qualname.-> METHOD2_Q["'func.<locals>.Class.method'"]
```

**Diagram: Qualified Name Construction for Nested Definitions**

The `qualname_stack` in `BaseTransformer` tracks the current context, inserting `<locals>` between function names and nested definitions to match Python's qualified name conventions.

**Sources:** [logfire/_internal/ast_utils.py:48-72](), [tests/test_auto_trace.py:265-373]()

## Integration with Logfire Instance

Auto-tracing respects configuration from the Logfire instance:

- **Tags**: Tags set via `with_tags()` are applied to all auto-traced spans
- **Sample Rate**: Sample rate from the instance configuration affects span sampling decisions
- **Custom Message Templates**: Can be overridden through `LogfireArgs`
- **Custom Span Names**: Can be overridden through `LogfireArgs`

The `LogfireArgs` dataclass [logfire/_internal/ast_utils.py:26-37]() encapsulates these configuration values and passes them through the transformation pipeline.

**Sources:** [tests/test_auto_trace.py:28](), [logfire/_internal/ast_utils.py:26-37]()

## Limitations and Considerations

1. **Import Timing**: Modules must not be imported before calling `install_auto_tracing()` unless `check_imported_modules='ignore'` is used.

2. **Generator Functions**: Regular generators (functions containing `yield` or `yield from`) are automatically excluded to prevent breaking their semantics.

3. **Python Version Compatibility**: The system works best on Python 3.11+ where `executing` library can handle modified bytecode. On earlier versions, argument inspection may fail when combined with auto-tracing.

4. **Performance Overhead**: Even with `min_duration` filtering, there is a small overhead from the duration measurement on first invocation.

5. **Source Code Requirements**: Auto-tracing requires access to source code (`.py` files). It cannot trace modules loaded from `.pyc` files without corresponding source.

6. **AST Modification Detection**: Tools that rely on exact bytecode positions may have issues with auto-traced code, as the AST has been modified.

**Sources:** [tests/test_auto_trace.py:54-63](), [tests/test_auto_trace.py:491-508](), [logfire/_internal/ast_utils.py:170-189]()

---

