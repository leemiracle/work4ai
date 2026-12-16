<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 2 Test Definition · fetched 2026-11-19 -->

# Test Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/library_reference.rst](docs/source/library_reference.rst)
- [docs/source/newsfragments/5357.feature.rst](docs/source/newsfragments/5357.feature.rst)
- [docs/source/newsfragments/5392.feature.rst](docs/source/newsfragments/5392.feature.rst)
- [src/cocotb/__init__.py](src/cocotb/__init__.py)
- [src/cocotb/_decorators.py](src/cocotb/_decorators.py)
- [src/cocotb/regression.py](src/cocotb/regression.py)
- [tests/pytest_plugin/test_end_test.py](tests/pytest_plugin/test_end_test.py)
- [tests/pytest_plugin/test_fixture.py](tests/pytest_plugin/test_fixture.py)
- [tests/pytest_plugin/test_sample_module.py](tests/pytest_plugin/test_sample_module.py)
- [tests/test_cases/test_cocotb/test_tests.py](tests/test_cases/test_cocotb/test_tests.py)
- [tests/test_cases/test_failure/Makefile](tests/test_cases/test_failure/Makefile)
- [tests/test_cases/test_failure/test_failure.py](tests/test_cases/test_failure/test_failure.py)

</details>



**Purpose and Scope:** This page explains how to define cocotb tests using the `@cocotb.test` decorator and related mechanisms. It covers the basic structure of tests, test classes, parametrization, and the relationship between test functions and their execution. For detailed information on decorator parameters (timeout, expect_fail, skip, etc.), see [Test Decorators](#2.1). For how tests are discovered, filtered, and executed, see [Test Execution and Regression](#2.2). For information on the scheduler and task execution, see [Scheduler and Tasks](#3).

---

## Basic Test Structure

A cocotb test is an asynchronous coroutine function decorated with `@cocotb.test`. Tests receive the Device Under Test (DUT) as their first parameter and use `await` to synchronize with simulation events.

**Minimal Test Example:**
```python
import cocotb
from cocotb.triggers import Timer

@cocotb.test()
async def my_first_test(dut):
    """Simple test that waits and writes a signal"""
    await Timer(10, "ns")
    dut.signal.value = 1
```

**Test Function Requirements:**
- Must be an `async def` function (coroutine) [src/cocotb/_decorators.py:73]()
- Must accept `dut` as the first positional parameter [src/cocotb/_decorators.py:66]()
- Must be decorated with `@cocotb.test` or `@cocotb.test()` [src/cocotb/_decorators.py:248-249]()
- Should return `None` (implicitly or explicitly) [tests/test_cases/test_cocotb/test_tests.py:37-39]()
- Can accept additional keyword arguments if using parametrization [src/cocotb/_decorators.py:178-180]()

**Sources:** [src/cocotb/_decorators.py:24-106](), [src/cocotb/_decorators.py:248-251](), [tests/test_cases/test_cocotb/test_tests.py:37-39]()

---

## The Test Decorator

The `@cocotb.test` decorator can be used in two forms:

**Form 1: Without Parameters**
```python
@cocotb.test
async def simple_test(dut):
    pass
```

**Form 2: With Parameters**
```python
@cocotb.test(timeout_time=100, timeout_unit="ns", expect_fail=False)
async def configured_test(dut):
    pass
```

When applied, the decorator creates a `Test` object that wraps the test function and stores its configuration.

**Sources:** [src/cocotb/_decorators.py:24-104](), [tests/test_cases/test_cocotb/test_tests.py:192-195]()

---

## Test Class Structure

The `Test` class is the core container for test metadata.

### Entity Relationship Diagram

```mermaid
classDiagram
    class Test {
        +func: Callable
        +name: str
        +module: str
        +doc: Optional~str~
        +timeout: Optional~tuple~
        +expect_fail: bool
        +expect_error: tuple
        +skip: bool
        +stage: int
        +fullname: str
    }
    
    class TestGenerator {
        +func: TestFuncType
        +options: list
        +generate_tests() Iterable~Test~
    }
    
    class RegressionManager {
        +total_tests: int
        +count: int
        +passed: int
        +failures: int
        +register_test(test)
        +discover_tests(modules)
    }
    
    TestGenerator --> Test : "yields multiple"
    RegressionManager --> Test : "manages"
```

**Test Class:** The `Test` class ([src/cocotb/_decorators.py:24-104]()) stores the following metadata:

| Field | Purpose |
|-------|---------|
| `func` | The actual test coroutine function |
| `name` | Test identifier (defaults to `__qualname__`) |
| `module` | Module containing the test |
| `timeout` | Simulation time duration before forced failure |
| `expect_fail` | Whether test failure indicates success |
| `expect_error` | Tuple of expected exception types |
| `skip` | Whether to skip this test in regression |
| `stage` | Execution ordering stage |
| `fullname` | Fully qualified name (`module.name`) |

**Sources:** [src/cocotb/_decorators.py:24-104](), [src/cocotb/regression.py:180-226]()

---

## Test Discovery and Registration

Tests are discovered through the `COCOTB_TEST_MODULES` environment variable, which specifies comma-separated Python module names.

**Test Discovery Flow:**

```mermaid
sequenceDiagram
    participant ENV as "Environment Variables"
    participant RM as "RegressionManager"
    participant Modules as "Python Modules"
    participant TG as "TestGenerator / Test"
    
    ENV->>RM: "COCOTB_TEST_MODULES=mod1,mod2"
    RM->>Modules: "import_module(name)"
    Modules->>TG: "@cocotb.test creates entities"
    RM->>RM: "discover_tests()"
    RM->>RM: "Apply COCOTB_TEST_FILTER"
    RM->>RM: "Sort by stage and definition order"
```

**Discovery Process:**
1. **Read COCOTB_TEST_MODULES** - Environment variable containing comma-separated module names [docs/source/library_reference.rst:279-289]()
2. **Import Modules** - Modules are loaded into the Python environment [src/cocotb/regression.py:21]()
3. **Collect Test Objects** - `RegressionManager` finds all `Test` and `TestGenerator` instances [src/cocotb/regression.py:180-196]()
4. **Apply Filters** - `COCOTB_TEST_FILTER` regex pattern filters the test list [src/cocotb/regression.py:224]()
5. **Sort Tests** - Tests are ordered by their `stage` attribute, then by definition order [src/cocotb/_decorators.py:86]()

**Sources:** [src/cocotb/regression.py:180-226](), [docs/source/library_reference.rst:279-304]()

---

## Test Parametrization

The `@cocotb.parametrize` decorator generates multiple test instances from a single test function by varying parameter values.

**Basic Parametrization:**
```python
@cocotb.test()
@cocotb.parametrize(
    width=[8, 16, 32],
    signed=[True, False]
)
async def test_arithmetic(dut, width, signed):
    # Test runs 6 times (3 widths × 2 signed values)
    pass
```

**Test Generation Logic:**
The `TestGenerator` class ([src/cocotb/_decorators.py:109-190]()) handles the Cartesian product of all provided options. It yields individual `Test` objects with unique names, such as `test_arithmetic/width=8/signed=True`.

**Sources:** [src/cocotb/_decorators.py:109-190](), [docs/source/library_reference.rst:250]()

---

## Test Lifecycle and Results

Tests can pass, fail, or be skipped. Cocotb also supports expected failures and errors.

**Outcome Handling:**
- **Pass:** Function returns or `cocotb.pass_test()` is called [src/cocotb/__init__.py:12]().
- **Fail:** An `AssertionError` is raised [src/cocotb/regression.py:59]().
- **Error:** An unhandled exception occurs [src/cocotb/regression.py:58]().
- **Timeout:** The simulation time exceeds the `timeout` parameter [src/cocotb/_decorators.py:46-50]().
- **Immediate End:** `cocotb.end_test()` terminates the test immediately without forcing a pass or fail [src/cocotb/__init__.py:12]().

**Special Result Markers:**
- `expect_fail`: Inverts the pass/fail result for functional checks [src/cocotb/_decorators.py:51-54]().
- `expect_error`: Pass only if specific exception types are raised [src/cocotb/_decorators.py:56-57]().
- `xfail`: Mark a test as an expected failure [src/cocotb/__init__.py:36]().
- `skipif`: Skip the test if a condition is met [src/cocotb/__init__.py:31]().

**Sources:** [src/cocotb/regression.py:58-61](), [src/cocotb/_decorators.py:46-66](), [src/cocotb/__init__.py:12-36](), [tests/test_cases/test_failure/test_failure.py:16-59]()

---

## Task Management Within Tests

Tests can spawn concurrent tasks using `cocotb.start_soon()` or `cocotb.create_task()`.

| Function | Purpose |
|----------|---------|
| `start_soon(coro)` | Schedules a coroutine to run as a task concurrently with the test [src/cocotb/__init__.py:33](). |
| `create_task(coro)` | Creates a task object without immediate scheduling [src/cocotb/__init__.py:23](). |

For more details on task management, see [Tasks and Coroutines](#3.1).

**Sources:** [src/cocotb/__init__.py:12-34](), [src/cocotb/_test_manager.py:12]()

---

## Child Pages
- [Test Decorators](#2.1) — Detailed reference for `@cocotb.test`, `@cocotb.parametrize`, and conditional markers.
- [Test Execution and Regression](#2.2) — Deep dive into `RegressionManager`, test discovery, and result reporting.

**Sources:** [src/cocotb/regression.py:180-226](), [src/cocotb/_decorators.py:24-104]()

---

