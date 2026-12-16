<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 7 Testing and CI · fetched 2026-11-16 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/v2/emitter_helpers.py](recompiler/v2/emitter_helpers.py)
- [recompiler/v2/widths.py](recompiler/v2/widths.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/test_emitter_mask_shape.py](tests/test_emitter_mask_shape.py)
- [tools/lint_codegen_widths.py](tools/lint_codegen_widths.py)

</details>



## Purpose and Scope

The `snesrecomp` testing and CI infrastructure validates the static recompilation pipeline, runtime emulation correctness, and integration behavior. The test suite spans multiple validation tiers, ranging from static analysis and Python regression tests to C runtime execution, L3 divergence probes, and automated CI workflows.

This parent page provides a high-level overview of the test pyramid. For detailed breakdowns of specific test harnesses, phase gates, and workflow definitions, refer to the child pages linked below.

```mermaid
graph TD
    subgraph "Test Pyramid & Code Entities"
        PyTests["tests/run_tests.py"]
        WidthLint["tools/lint_codegen_widths.py"]
        ShapeTests["tests/test_emitter_mask_shape.py"]
        EmitterHelpers["recompiler/v2/emitter_helpers.py"]
        WidthsModule["recompiler/v2/widths.py"]
        
        PyTests --> WidthLint
        PyTests --> ShapeTests
        ShapeTests --> EmitterHelpers
        WidthLint --> WidthsModule
    end
```
Sources: `tests/run_tests.py`, `tests/test_emitter_mask_shape.py`, `recompiler/v2/emitter_helpers.py`, `tools/lint_codegen_widths.py`, `recompiler/v2/widths.py`

---

## 7.1 Python and C Test Suites

The Python test suite acts as the primary regression gate for recompiler decoder outputs, IR structural transformations, and codegen emission properties. The test runner `tests/run_tests.py` executes a series of test modules, starting with width-mask linting gates to enforce canonical expression patterns [tests/run_tests.py:41-52](). 

Per-emitter mask shape tests (`tests/test_emitter_mask_shape.py`) assert that generated C code routes width-bound operands through canonical helper functions defined in `recompiler/v2/widths.py` and `recompiler/v2/emitter_helpers.py`.

For details, see [Python and C Test Suites](#7.1).

Sources: `tests/run_tests.py`, `tests/test_emitter_mask_shape.py`, `tools/lint_codegen_widths.py`, `recompiler/v2/widths.py`, `recompiler/v2/emitter_helpers.py`

---

## 7.2 L3 Divergence Probes and Golden Replays

L3 divergence probes provide fine-grained verification by comparing execution traces and state registers between recompiled functions and reference emulation benchmarks. These probes execute attract-demo golden replays and function-level comparisons to catch subtle deviation in processor state or memory access ordering.

For details, see [L3 Divergence Probes and Golden Replays](#7.2).

Sources: `tests/run_tests.py`

---

## 7.3 Accuracy Burndown, CPU Diff and Fuzzing

To track long-term parity against hardware behavior, the project maintains accuracy burndown metrics (`SNES_ACCURACY_BURNDOWN`), differential CPU test harnesses (`cpu_diff`), and automated fuzzers under `fuzz/` to target stale-shadow variables and edge cases in memory translation.

For details, see [Accuracy Burndown, CPU Diff and Fuzzing](#7.3).

Sources: `tests/run_tests.py`

---

## 7.4 CI Workflows and Release Packaging

Continuous integration is managed via GitHub Actions workflow definitions under `.github/workflows/` and generation scripts that assemble runtime libraries, execute test suites across platforms, and construct release packages.

```mermaid
graph TD
    subgraph "CI & Automation Pipeline"
        GenCI["generate_ci scripts"]
        Workflows[".github/workflows"]
        RunnerPy["tests/run_tests.py"]
        CShell["tests/run_c_tests.sh"]
        
        GenCI --> Workflows
        Workflows --> RunnerPy
        Workflows --> CShell
    end
```
Sources: `tests/run_tests.py`

For details, see [CI Workflows and Release Packaging](#7.4).

Sources: `tests/run_tests.py`

---

