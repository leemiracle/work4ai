<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 10 Migration and Compatibility · fetched 2026-11-19 -->

# Migration and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/newsfragments/5395.removal.rst](docs/source/newsfragments/5395.removal.rst)
- [docs/source/upgrade-2.0.rst](docs/source/upgrade-2.0.rst)
- [src/cocotb/_test_manager.py](src/cocotb/_test_manager.py)
- [src/cocotb/result.py](src/cocotb/result.py)
- [src/cocotb_tools/pytest/_compat.py](src/cocotb_tools/pytest/_compat.py)
- [src/cocotb_tools/pytest/_fixture.py](src/cocotb_tools/pytest/_fixture.py)
- [src/cocotb_tools/pytest/_regression.py](src/cocotb_tools/pytest/_regression.py)
- [src/cocotb_tools/pytest/_test.py](src/cocotb_tools/pytest/_test.py)

</details>



## Purpose and Scope

This section provides resources for upgrading cocotb testbenches between major versions and understanding API compatibility. It covers the migration strategy, breaking changes, deprecation policies, and compatibility guarantees.

For step-by-step instructions on migrating to cocotb 2.0, see [Upgrading to cocotb 2.0](#10.1). For a comprehensive list of deprecated APIs and their replacements, see [Deprecated APIs](#10.2).

---

## Migration Philosophy

cocotb follows a two-phase deprecation strategy to minimize disruption:

1. **Gradual Migration Phase**: New APIs are introduced alongside existing ones (often starting in 1.x releases), with deprecation warnings guiding users to update code incrementally while maintaining full functionality [docs/source/upgrade-2.0.rst:13-28]().
2. **Breaking Release Phase**: Deprecated APIs are removed in the next major version (e.g., 2.0), requiring testbenches to use the new APIs [docs/source/upgrade-2.0.rst:29-40]().

This approach allows users to migrate at their own pace during minor version updates, then perform a final "flag-day" migration when moving to a new major version.

---

## Migration Path Overview

The following diagram illustrates the typical migration path from cocotb 1.x to 2.0:

```mermaid
graph TB
    V1_OLD["cocotb 1.x<br/>(Using deprecated APIs)"]
    V1_LATEST["cocotb 1.9<br/>(Latest 1.x release)"]
    V1_CLEAN["cocotb 1.9<br/>(All warnings resolved)"]
    V2_0["cocotb 2.0<br/>(No deprecated APIs)"]
    V2_STABLE["cocotb 2.x<br/>(Stable on 2.0)"]
    
    V1_OLD -->|"Upgrade to latest 1.x"| V1_LATEST
    V1_LATEST -->|"Fix DeprecationWarnings<br/>incrementally"| V1_CLEAN
    V1_CLEAN -->|"Upgrade to 2.0<br/>Replace removed APIs"| V2_0
    V2_0 -->|"Address new<br/>DeprecationWarnings"| V2_STABLE
```

**Sources**: [docs/source/upgrade-2.0.rst:9-48]()

---

## Breaking Changes by Category

The transition from cocotb 1.x to 2.0 involves several categories of breaking changes:

```mermaid
graph LR
    subgraph "Deprecated (1.x)"
        FORK["cocotb.fork()"]
        CORO["@cocotb.coroutine"]
        BV["BinaryValue"]
        TF["TestFactory"]
        JOIN_TRIG["Join trigger"]
        PASS_TEST["cocotb.pass_test"]
    end
    
    subgraph "New (2.0)"
        START_SOON["cocotb.start_soon()"]
        ASYNC_AWAIT["async/await"]
        LOGIC_ARRAY["LogicArray/Logic"]
        PARAMETRIZE["@cocotb.parametrize"]
        AWAIT_TASK["await task"]
        END_TEST["cocotb.end_test"]
    end
    
    FORK -.->|"replaced by"| START_SOON
    CORO -.->|"replaced by"| ASYNC_AWAIT
    BV -.->|"replaced by"| LOGIC_ARRAY
    TF -.->|"replaced by"| PARAMETRIZE
    JOIN_TRIG -.->|"replaced by"| AWAIT_TASK
    PASS_TEST -.->|"replaced by"| END_TEST
```

**Sources**: [docs/source/upgrade-2.0.rst:52-88](), [docs/source/upgrade-2.0.rst:174-218](), [docs/source/newsfragments/5395.removal.rst:1-2]()

---

## Major API Changes

### Concurrency and Scheduling

The `TestManager` handles the lifecycle of the current test, including timeouts and task cleanup [src/cocotb/_test_manager.py:32-51]().

| Deprecated API | New API | Key Difference |
|----------------|---------|----------------|
| `cocotb.fork(coro)` | `cocotb.start_soon(coro)` | Does not run immediately; prevents scheduler re-entrancy [docs/source/upgrade-2.0.rst:78-88]() |
| `@cocotb.coroutine` decorator | `async def` function | Native Python coroutines [docs/source/upgrade-2.0.rst:174-183]() |
| `yield trigger` | `await trigger` | Standard Python async syntax |
| `Join(task)` | `await task` | Simpler syntax; aligns with `asyncio.Task` [docs/source/upgrade-2.0.rst:824-835]() |
| `task.kill()` | `task.cancel()` | Schedules cancellation; allows cleanup [docs/source/upgrade-2.0.rst:950-960]() |

**Sources**: [docs/source/upgrade-2.0.rst:52-106](), [src/cocotb/_test_manager.py:198-218]()

### Test Definition and Control

Cocotb now integrates more deeply with `pytest` through the `RegressionManager` [src/cocotb_tools/pytest/_regression.py:86-120]().

| Deprecated API | New API | Key Difference |
|----------------|---------|----------------|
| `TestFactory` | `@cocotb.parametrize` | Decorator-based; descriptive test names [docs/source/upgrade-2.0.rst:710-725]() |
| `cocotb.pass_test` | `cocotb.end_test` or `pytest.skip` | More precise test ending/skipping [docs/source/newsfragments/5395.removal.rst:1-2]() |
| `TestSuccess` | `cocotb.end_test` | `TestSuccess` is deprecated in `cocotb.result` [src/cocotb/result.py:10-18]() |
| `SimTimeoutError` | `cocotb.triggers.SimTimeoutError` | Moved from `cocotb.result` to `cocotb.triggers` [src/cocotb/result.py:30-38]() |

**Sources**: [src/cocotb/result.py:9-40](), [src/cocotb_tools/pytest/_compat.py:24-62]()

---

## Handle Value Type Changes

A significant compatibility change in cocotb 2.0 is the type returned when accessing handle values. The `LogicArray` and `Logic` types replace `BinaryValue` for more robust HDL value representation.

```mermaid
graph TB
    subgraph "Value Retrieval Logic"
        HANDLE["SimHandle.value"]
        
        TYPE_CHECK{"HDL Type?"}
        
        LOGIC_ARRAY_RET["LogicArray"]
        LOGIC_RET["Logic"]
        ARRAY_RET["Array"]
        
        TYPE_CHECK -->|"Vector"| LOGIC_ARRAY_RET
        TYPE_CHECK -->|"Single Bit"| LOGIC_RET
        TYPE_CHECK -->|"Generic Array"| ARRAY_RET
    end
    
    subgraph "Operations Space"
        LA_OPS["LogicArray.to_unsigned()<br/>LogicArray.to_signed()"]
        L_OPS["Logic.to_unsigned()"]
        A_OPS["Array indexing"]
    end
    
    LOGIC_ARRAY_RET -.-> LA_OPS
    LOGIC_RET -.-> L_OPS
    ARRAY_RET -.-> A_OPS
```

**Sources**: [docs/source/upgrade-2.0.rst:220-300](), [src/cocotb_tools/pytest/_fixture.py:55-58]()

---

## Deprecation Testing and Warnings

Cocotb uses a central `_deprecation.py` mechanism to track and warn about outdated code. Users can detect these warnings during test execution to identify parts of their testbench that require updates.

### Detecting Deprecation Warnings

Run tests with warnings visible to identify deprecated API usage:

```bash
# Python warnings as errors
python -W error::DeprecationWarning -m pytest tests/

# Show all warnings
pytest -W default tests/
```

The `RegressionManager` in the `pytest` runner handles the reporting and capture of these outcomes during the simulation [src/cocotb_tools/pytest/_regression.py:123-145]().

**Sources**: [src/cocotb/result.py:9-40](), [src/cocotb_tools/pytest/_regression.py:71-83]()

---

## Additional Resources

- **Upgrading to cocotb 2.0**: See [Upgrading to cocotb 2.0](#10.1) for detailed instructions on `start_soon`, `LogicArray`, and `parametrize`.
- **Deprecated APIs**: See [Deprecated APIs](#10.2) for a comprehensive list of deprecated APIs with their replacements.
- **Pytest Integration**: Detailed overview of how `cocotb` decorators are mapped to `pytest` markers for modern test execution [src/cocotb_tools/pytest/_compat.py:24-62]().

**Sources**: [docs/source/upgrade-2.0.rst:1-48](), [src/cocotb_tools/pytest/_compat.py:84-116]()

---

