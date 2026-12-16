<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 12 Language Limitations · fetched 2026-11-25 -->

# Language Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/limitations/index.md](docs/limitations/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides a high-level overview of documented deviations from CPython in Monty, serving as a parent guide to specific language and standard library limitations [docs/limitations/index.md:3-12](). Monty is a security-oriented sandbox designed for AI-generated code rather than a complete Python implementation, supporting a deliberate subset of language features and standard library modules [docs/limitations/index.md:3-6]().

Sources: [docs/limitations/index.md:3-12]()

## Syntax and Language Subset

Monty implements a subset of Python 3.14 features, supporting closures, lambdas, decorators on functions and classes, simple classes, dataclasses with limited options (`eq=` and `frozen=`), comprehensions, and `match` statements [docs/limitations/index.md:21-43](). However, features like class inheritance, method decorators (`@classmethod`, `@staticmethod`, `@property`), `yield`/`yield from`, and `del` are rejected at parse time [docs/limitations/index.md:45-57]().

For exhaustive details on unsupported syntax, semantics, and object-model restrictions, see [Syntax and Language Subset](#12.1) and `docs/limitations/index.md` [docs/limitations/index.md:8-17]().

**Figure 1: Compiler Syntax Gate**
```mermaid
graph TD
    subgraph "Natural Language Space (Python Source)"
        A["PythonScript"]
    end
    subgraph "Code Entity Space (Monty Compiler)"
        B["ruff_python_parser"]
        C["MontyRun::run()"]
        D["NotImplementedError"]
        E["BytecodeCompilation"]
    end
    A --> C
    C --> B
    B -- "RejectedConstructs" --> D
    B -- "SupportedSubset" --> E
```
Sources: [docs/limitations/index.md:21-57](), [crates/monty/tests/parse_errors.rs:8-11]()

Sources: [docs/limitations/index.md:21-57](), [crates/monty/tests/parse_errors.rs:8-11]()

## Module and Builtin Limitations

Monty includes a clean-room implementation of select standard library modules—such as `json`, `math`, `re`, `datetime`, and `itertools`—while omitting packages that violate the security boundary or are not yet implemented, like `subprocess`, `socket`, `threading`, and `ctypes` [docs/limitations/index.md:70-114](). Missing module members cause runtime `AttributeError` or type-checking failures rather than stubbed behaviors [docs/limitations/index.md:108-110]().

For exhaustive lists of available modules, restricted builtins, and behavioral divergences, see [Module and Builtin Limitations](#12.2) and `docs/limitations/index.md` [docs/limitations/index.md:8-12]().

**Figure 2: Host-Guest Module Dispatch**
Data flows from guest execution to host-level module resolution.
```mermaid
graph LR
    subgraph "Natural Language Space (Python Module Import)"
        A["import_statement"]
    end
    subgraph "Code Entity Space (Monty Runtime)"
        B["ModuleFinder"]
        C["HostModuleResolver"]
        D["BuiltinModuleRegistry"]
        E["ImportError"]
    end
    A --> B
    B --> D
    B --> C
    C -- "MissingModule" --> E
```
Sources: [docs/limitations/index.md:39-41](), [docs/limitations/index.md:111-114]()

Sources: [docs/limitations/index.md:39-41](), [docs/limitations/index.md:111-114]()

---

