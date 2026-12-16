<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/decomp-permuter · page 6 Testing and Development · fetched 2026-11-16 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mypy.ini](mypy.ini)
- [run-tests.sh](run-tests.sh)
- [src/compiler.py](src/compiler.py)
- [strip_other_fns.py](strip_other_fns.py)
- [test/test_deduplicate_typedefs.py](test/test_deduplicate_typedefs.py)
- [test/test_perm.py](test/test_perm.py)

</details>



This section provides an overview of the quality assurance and development infrastructure for the `decomp-permuter`. The project utilizes a combination of unit testing, static type analysis, and automated formatting to maintain the integrity of the permutation engine and its AST manipulation logic.

## Testing Overview

The test suite is primarily focused on validating the correctness of the permutation expansion and the robustness of AST transformations. It ensures that the various `PERM` macros expand to the expected C code and that the `Randomizer` can produce valid variations that result in a zero score when matched against a target.

### Core Test Components

| Component | Description | Primary Files |
| :--- | :--- | :--- |
| **Permutation Tests** | Validates macro expansions (e.g., `PERM_GENERAL`, `PERM_LINESWAP`) by compiling generated source and checking scores. | `test/test_perm.py` |
| **AST Deduplication** | Ensures that `deduplicate_typedefs` correctly handles anonymous structs and multi-name declarations. | `test/test_deduplicate_typedefs.py` |
| **Test Runner** | A shell script to discover and execute all tests using `unittest`. | `run-tests.sh` |
| **Mock Compiler** | A script used during testing to simulate the compilation environment. | `test/compile.sh` |

### Testing Workflow
The `TestPermMacros` class in `test/test_perm.py` [test/test_perm.py:14-24]() uses a helper method `go()` to automate the verification of permutation logic. It writes a base C file, compiles a target object, and runs the main permuter loop [test/test_perm.py:25-46]() to verify if the engine can find a matching candidate (score 0).

```mermaid
graph TD
    subgraph "Test Execution (test_perm.py)"
        A["test_perm.py"] --> B["Compiler.compile(target)"]
        B --> C["Temporary Directory Setup"]
        C --> D["main.run(Options)"]
        D --> E["Score Verification"]
    end

    subgraph "Code Entities"
        B -- "uses" --> F["src/compiler.py:Compiler"]
        D -- "invokes" --> G["src/main.py:run"]
    end
```
Sources: [test/test_perm.py:1-115](), [run-tests.sh:1-4](), [src/compiler.py:9-17]()

For more details on specific test cases and running the suite, see **[Test Suite](#6.1)**.

## Development Tooling

The project employs several tools to ensure code quality and assist in debugging the permutation process.

### Static Analysis and Type Checking
The codebase is fully annotated with Python type hints. Static verification is performed via `mypy`, configured in `mypy.ini` [mypy.ini:1-15](). It checks key entry points including `import.py`, `pah.py`, and `permuter.py`.
* **Stubs**: Custom type definitions for external libraries (like `nacl` or `docker`) are maintained in the `stubs/` directory [mypy.ini:13-24]().

### Source Manipulation Utilities
* **strip_other_fns.py**: A utility to isolate a specific function within a C file by converting all other function definitions into prototypes [strip_other_fns.py:24-46](). This is crucial for reducing the scope of the AST that the permuter must process.
* **sort_cands.sh**: A helper script for managing and inspecting generated candidates.

### Debugging Features
The `Compiler` class supports a `debug_mode` [src/compiler.py:11-15](). When enabled, it saves a full copy of the candidate source to `debug_source.c` [src/compiler.py:27-34]() and the compiled object to `debug_compiled_object.o` [src/compiler.py:60-65](), allowing developers to inspect the exact output being passed to the scorer.

### System Mapping: Tooling to Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        T1["Type Safety"]
        T2["Source Cleaning"]
        T3["Build Hooks"]
    end

    subgraph "Code Entity Space"
        T1 -- "configured by" --> E1["mypy.ini"]
        T2 -- "implemented in" --> E2["strip_other_fns.py:_find_bracket_end"]
        T3 -- "defined in" --> E3[".pre-commit-config.yaml"]
    end
```
Sources: [mypy.ini:1-15](), [strip_other_fns.py:7-21](), [src/compiler.py:27-65]()

For details on configuring these tools, see **[Development Tooling](#6.2)**.

---

