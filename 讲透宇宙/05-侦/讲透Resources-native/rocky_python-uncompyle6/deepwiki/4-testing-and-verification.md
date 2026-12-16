<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-uncompyle6 · page 4 Testing and Verification · fetched 2026-11-16 -->

# Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [test/Makefile](test/Makefile)
- [test/stdlib/2.5-exclude.sh](test/stdlib/2.5-exclude.sh)
- [test/stdlib/2.6-exclude.sh](test/stdlib/2.6-exclude.sh)
- [test/stdlib/2.7-exclude.sh](test/stdlib/2.7-exclude.sh)
- [test/stdlib/3.2-exclude.sh](test/stdlib/3.2-exclude.sh)
- [test/stdlib/3.3-exclude.sh](test/stdlib/3.3-exclude.sh)
- [test/stdlib/3.4-exclude.sh](test/stdlib/3.4-exclude.sh)
- [test/stdlib/3.5-exclude.sh](test/stdlib/3.5-exclude.sh)
- [test/stdlib/3.6-exclude.sh](test/stdlib/3.6-exclude.sh)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/stdlib/runtests.sh](test/stdlib/runtests.sh)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)

</details>



This document provides a comprehensive overview of the testing and verification system in `uncompyle6`, a cross-version Python bytecode decompiler. The testing framework ensures that decompiled code is syntactically correct, semantically equivalent to the original bytecode, and capable of executing with the same behavior as the original code.

## Overview of the Verification System

The `uncompyle6` testing framework employs several verification methods to ensure the correctness of the decompilation process:

1.  **Syntax Verification**: Checks if the decompiled code is valid Python syntax using `ast.parse` [uncompyle6/main.py:64-72]().
2.  **Runtime Verification**: Executes the decompiled code to verify it runs without errors [test/stdlib/runtests.sh:247-249]().
3.  **Code Comparison**: Compares original bytecode with decompiled code features using the `cmp_code_objects` engine [uncompyle6/verify.py:172-225]().

The system supports testing against multiple Python versions (1.0 through 3.8) and includes extensive test suites using Python's standard library, custom bytecode samples, and unit tests [test/test_pythonlib.py:86-113]().

Sources: [uncompyle6/verify.py:1-150](), [uncompyle6/main.py:64-72](), [test/test_pythonlib.py:1-30]()

## Testing Architecture

The testing architecture consists of several interconnected components that handle different aspects of verification. Test runners execute various test suites against multiple Python versions, with version-specific exclusion lists to handle known limitations.

### Test Runner Interaction

```mermaid
flowchart TD
    subgraph "Input Sources"
        A1["Standard Library Tests (test_*.py)"]
        A2["Bytecode Fixtures (bytecode_X.Y/)"]
        A3["Unit Tests (pytest/)"]
    end

    subgraph "Test Runners"
        B1["test_pythonlib.py"]
        B2["test_pyenvlib.py"]
        B3["runtests.sh"]
    end

    subgraph "Verification Engine"
        C1["main.syntax_check()"]
        C2["verify.cmp_code_objects()"]
        C3["timeout_cmd() / Runtime"]
    end

    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B1
    A3 --> B1

    B1 --> C1
    B1 --> C2
    B2 --> C1
    B3 --> C3
    
    C1 --> D["Result Report"]
    C2 --> D
    C3 --> D
```

Sources: [test/Makefile:1-50](), [test/test_pythonlib.py:66-125](), [test/stdlib/runtests.sh:1-50]()

## Verification Methods

The verification system employs three main methods to ensure that decompiled code is correct. For more technical details, see [Verification Methods](#4.3).

### 1. Syntax Verification
This basic verification checks if the decompiled code is valid Python syntax using `ast.parse()`. It ensures the generated code can be parsed by the Python interpreter [uncompyle6/main.py:64-72]().

### 2. Runtime Verification
Known as `--verify-run`, this method executes the decompiled code using a subprocess to verify it runs without errors. This catches dynamic errors that syntax verification might miss [test/test_pythonlib.py:199-200]().

### 3. Code Object Comparison
The most thorough verification method compares the code objects of the original bytecode and the decompiled code. It checks attributes like `co_consts`, `co_varnames`, and `co_code` to ensure they are equivalent [uncompyle6/verify.py:172-225]().

Sources: [uncompyle6/verify.py:106-157](), [uncompyle6/verify.py:172-210](), [uncompyle6/main.py:64-72]()

## Test Suite Architecture

The test suite is organized into several categories, ranging from unit tests to massive standard library round-trips. For details, see [Test Suite Architecture](#4.1).

*   **Bytecode Fixtures**: Located in directories like `bytecode_3.7/`, these are pre-compiled `.pyc` files used to test decompilation across different versions without needing the specific Python interpreter installed [test/test_pythonlib.py:114-119]().
*   **Pytest Suite**: Modern unit tests for specific decompiler components and grammar coverage [test/Makefile:66-67]().
*   **Simple Source**: Test cases derived from small Python snippets to verify specific language constructs.

Sources: [test/test_pythonlib.py:80-132](), [test/Makefile:24-85]()

## Standard Library Tests

Standard library tests use Python's built-in libraries as test material via a round-trip process: `compile` → `decompile` → `re-run`. For details, see [Standard Library Tests](#4.2).

### Exclusion Framework
Each Python version has exclusion lists (e.g., `3.7-exclude.sh`) specifying tests known to fail due to decompiler limitations, such as complex control flow in `test_pickle.py` [test/stdlib/3.7-exclude.sh:13-15]() or introspection issues in `test_compile.py` [test/stdlib/3.7-exclude.sh:43]().

### Test Execution Flow
```mermaid
flowchart LR
    direction LR
    A["Source (.py)"] -->|"py_compile"| B["Bytecode (.pyc)"]
    B -->|"uncompyle6"| C["Decompiled (.py)"]
    C -->|"python interpreter"| D{"Execution Result"}
    D -->| "Match Original" | E["PASS"]
    D -->| "Crash/Mismatch" | F["FAIL"]
```

Sources: [test/stdlib/runtests.sh:241-253](), [test/stdlib/3.7-exclude.sh:1-30](), [test/test_pyenvlib.py:104-165]()

## Running Tests and Verification

### Command-Line Interface
The `uncompyle6` CLI tool provides direct access to verification modes via the `--verify` flag [uncompyle6/bin/uncompile.py:108-111]():
*   `--verify syntax`: Performs an AST parse check [uncompyle6/bin/uncompile.py:59]().
*   `--verify run`: Compiles and executes the result [uncompyle6/bin/uncompile.py:58]().

### Makefile Targets
The project includes numerous `Makefile` targets for testing different scenarios [test/Makefile:1-11]():
*   `make check`: Runs tests for the current native Python version [test/Makefile:29-30]().
*   `make check-bytecode`: Runs decompilation tests across all supported bytecode versions [test/Makefile:125-132]().

Sources: [test/Makefile:24-85](), [uncompyle6/bin/uncompile.py:83-155]()

## Summary of Verification Errors

When `cmp_code_objects` identifies a mismatch, it raises specific exceptions defined in `verify.py`:

| Exception Class | Description |
| :--- | :--- |
| `CmpErrorConsts` | Mismatch in `co_consts` values [uncompyle6/verify.py:64-75]() |
| `CmpErrorCode` | Mismatch in bytecode instructions at a specific offset [uncompyle6/verify.py:106-126]() |
| `CmpErrorMember` | Mismatch in other members like `co_varnames` or `co_flags` [uncompyle6/verify.py:143-158]() |
| `CmpErrorCodeLen` | The length of the instruction sequence differs [uncompyle6/verify.py:128-141]() |

Sources: [uncompyle6/verify.py:60-158]()

***

**Child Pages:**
*   [Test Suite Architecture](#4.1)
*   [Standard Library Tests](#4.2)
*   [Verification Methods](#4.3)

---

