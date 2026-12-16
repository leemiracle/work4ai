<!-- source: DeepWiki mcp.deepwiki.com · repo hylang/hy · page 4 Macro System · fetched 2026-11-17 -->

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/macros.rst](docs/macros.rst)
- [hy/core/macros.hy](hy/core/macros.hy)
- [hy/core/result_macros.py](hy/core/result_macros.py)
- [hy/core/util.hy](hy/core/util.hy)
- [hy/macros.py](hy/macros.py)
- [tests/macros/test_macro_processor.py](tests/macros/test_macro_processor.py)
- [tests/native_tests/hy_eval.hy](tests/native_tests/hy_eval.hy)
- [tests/native_tests/hy_misc.hy](tests/native_tests/hy_misc.hy)
- [tests/native_tests/macros_first_class.hy](tests/native_tests/macros_first_class.hy)
- [tests/native_tests/macros_local.hy](tests/native_tests/macros_local.hy)
- [tests/resources/local_req_example.hy](tests/resources/local_req_example.hy)

</details>



The Macro System is one of Hy's most powerful features, enabling compile-time metaprogramming. Unlike functions that execute at runtime, macros run during compilation, transforming code before it's compiled to Python bytecode. The Macro System allows for extending Hy's syntax, creating domain-specific languages, and eliminating boilerplate code. For details on writing macros rather than the internal implementation, see the documentation on [macros](docs/macros.rst).

## Types of Macros

Hy provides multiple types of macros, each serving different metaprogramming needs:

### Regular Macros

Regular macros are defined with `defmacro` and transform code at compile time. They receive parsed Hy models as arguments and return transformed code.

```hy
(defmacro when [test #* body]
  `(if ~test (do ~@body) None))
```

Sources: [hy/core/macros.hy:43-51]()

### Reader Macros

Reader macros work at a lower level and operate at parse time. They're defined with `defreader` and called with the `#` prefix. Instead of receiving arguments, they have access to the parser state via the `&reader` parameter.

```hy
(defreader my-reader
  (setv form (.parse-one-form &reader))
  `(do ~form ~form))
```

Sources: [hy/core/macros.hy:53-81]()

### Pattern Macros

Pattern macros simplify argument handling using pattern matching. They're created using the `pattern_macro` decorator in `hy/macros.py`.

```python
@pattern_macro(["+" "*" "|"], [many(FORM)])
def compile_maths_expression(compiler, expr, root, args):
    # Implementation
```

Sources: [hy/macros.py:38-81](), [hy/core/result_macros.py:422-455]()

### Result Macros

Result macros return compiler `Result` objects or Python AST objects instead of Hy model trees. They function as special forms in the language.

Sources: [hy/core/result_macros.py:1-6]()

## Macro System Architecture

The following diagram shows how the Macro System integrates with Hy's compilation pipeline:

```mermaid
flowchart TD
    Source["Hy Source Code"] --> Reader["HyReader System\n(.parse-one-form, .slurp-space)"]
    Reader --> Models["Hy Models\n(Symbol, Expression, List)"]
    Models --> MacroExpand["macroexpand\n(hy/macros.py)"]
    
    subgraph "Macro Expansion Process"
        MacroExpand --> IsMacroCall{"Is a macro call?"}
        IsMacroCall -->|"Yes"| LookupMacro["Lookup macro\nin namespaces"]
        LookupMacro --> CallMacro["Call macro function"]
        CallMacro --> ReplaceForm["Replace with\nexpanded code"]
        ReplaceForm --> MacroExpand
    end
    
    IsMacroCall -->|"No"| HyCompiler["HyASTCompiler\n(Converts to Python AST)"]
    HyCompiler --> PyAST["Python AST"]
    PyAST --> PyBytecode["Python Bytecode"]
    PyBytecode --> Execution["Python Runtime"]
```

Sources: [hy/macros.py:344-417](), [hy/core/util.hy:52-73]()

## Macro Implementation Details

### Macro Definition and Registration

Macros are defined using the `defmacro` syntax in Hy or programmatically with the `macro` decorator in Python:

```python
def macro(name):
    """Decorator to define a macro called `name`."""
    return lambda fn: install_macro(name, fn, fn)

def install_macro(name, fn, module_of):
    name = mangle(name)
    fn = rename_function(fn, name)
    module_of.__globals__.setdefault("_hy_macros", {})[name] = fn
    return fn
```

Sources: [hy/macros.py:28-38]()

Reader macros are registered similarly:

```python
def reader_macro(name, fn):
    fn = rename_function(fn, name)
    fn.__globals__.setdefault("_hy_reader_macros", {})[name] = fn
```

Sources: [hy/macros.py:33-36]()

### Macro Expansion Process

The core function for macro expansion is `macroexpand`. It:

1. Checks if a form is an `Expression` that might be a macro call
2. Looks up the macro in the appropriate namespace hierarchy
3. Calls the macro with arguments
4. Replaces the original form with the expanded result
5. Repeats until no more expansions are possible (unless `once=True`)

```python
def macroexpand(tree, module, compiler=None, once=False, result_ok=True):
    # Implementation details
```

Sources: [hy/macros.py:344-417](), [hy/core/util.hy:62-73]()

## Macro Namespaces and Scope

In Hy, macros have their own namespaces separate from ordinary Python objects:

```mermaid
flowchart TD
    MacroCall["Macro Call Expression"] --> MacroLookup["Macro Resolution"]
    
    subgraph "Namespace Hierarchy"
        direction LR
        MacroLookup --> LocalMacros["1. Local Macros\n(local_state_stack)"]
        MacroLookup --> ModuleMacros["2. Module Macros\n(module._hy_macros)"]
        MacroLookup --> CoreMacros["3. Core Macros\n(builtins._hy_macros)"]
    end
    
    LocalMacros --> MacroFound{"Macro Found?"}
    ModuleMacros --> MacroFound
    CoreMacros --> MacroFound
    
    MacroFound -->|"Yes"| Expansion["Macro Expansion"]
    MacroFound -->|"No"| NoExpansion["Return Original Form"]
```

There are three kinds of macro scopes:

1. **Core Macros**: Built-in macros available in every Hy module, found in `builtins._hy_macros`
2. **Global Macros**: Module-level macros in `module._hy_macros`
3. **Local Macros**: Function-scoped macros in the compiler's local state

Sources: [hy/macros.py:371-394](), [docs/macros.rst:230-267]()

## Core Macro Utilities

The Macro System provides several utilities for working with macros:

### get-macro

Retrieves the function object implementing a macro:

```hy
(get-macro my-macro)          ; Get a regular macro
(get-macro :reader my-reader)  ; Get a reader macro
```

Sources: [hy/core/macros.hy:84-111]()

### local-macros

Returns a dictionary mapping mangled names of local macros to their implementation functions:

```hy
(defn f []
  (defmacro m [] "Doc string" 1)
  (help (get (local-macros) "m")))
```

Sources: [hy/core/macros.hy:114-136]()

### export

A convenience macro for defining `__all__` and `_hy_export_macros`, which control which Python objects and macros are collected by `*` imports:

```hy
(export
  :objects [my-fun MyClass]
  :macros [my-macro])
```

Sources: [hy/core/macros.hy:139-168]()

## Importing and Requiring Macros

The `require` function imports macros from other modules:

```python
def require(source_module, target, assignments, prefix="", target_module_name=None, compiler=None):
    """Load macros from a module."""
    # Implementation
```

It supports different assignment forms, including:
- "ALL": Import all macros
- "EXPORTS": Import macros designated for export
- List of specific macros to import

Sources: [hy/macros.py:187-269]()

## Common Pitfalls and Best Practices

### Pitfalls

1. **Name Capture**: Accidentally shadowing variables
   ```hy
   (defmacro upper-twice [arg]
     `(do
        (setv x (.upper ~arg))  ; Can shadow existing 'x'
        (+ x x)))
   ```

2. **Multiple Evaluation**: Evaluating arguments multiple times
   ```hy
   (defmacro upper-twice [arg]
     `(+ (.upper ~arg) (.upper ~arg)))  ; Evaluates arg twice
   ```

3. **Namespace Confusion**: Not understanding where macros are accessible

### Best Practices

1. Use `gensym` for unique symbols:
   ```hy
   (defmacro upper-twice [arg]
     (setv g (hy.gensym))
     `(do
        (setv ~g (.upper ~arg))
        (+ ~g ~g)))
   ```

2. Make macros hygienic to avoid name capture
3. Use `eval-and-compile` or `eval-when-compile` for macro helper functions
4. Use one-shot imports with `hy.I` or `hy.R`

Sources: [docs/macros.rst:85-163](), [hy/core/util.hy:9-42]()

## Usage Examples

### Basic Regular Macro

```hy
(defmacro unless [test body]
  `(if (not ~test) ~body None))

(unless (empty? collection)
  (process collection))
```

### Reader Macro

```hy
(defreader json
  (import json)
  (json.loads (.read-next-token &reader)))

#json {"name": "Hy", "type": "language"}
```

### Pattern Macro

```hy
; From the core implementation
@pattern_macro(["and", "or"], [many(FORM)], shadow=True)
def compile_logical_or_and_and_operator(compiler, expr, operator, args):
    # Implementation
```

Sources: [hy/core/macros.hy](), [hy/core/result_macros.py:286-357]()

The Macro System is one of Hy's most powerful features, enabling complex metaprogramming while maintaining full compatibility with Python's execution model.

---

