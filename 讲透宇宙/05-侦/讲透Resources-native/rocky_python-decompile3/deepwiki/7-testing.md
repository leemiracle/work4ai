<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 7 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [decompyle3/__init__.py](decompyle3/__init__.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [decompyle3/util.py](decompyle3/util.py)
- [pytest/test_build_const_key_map.py](pytest/test_build_const_key_map.py)
- [pytest/test_code_deparse.py](pytest/test_code_deparse.py)
- [pytest/test_deparse.py](pytest/test_deparse.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [pytest/validate.py](pytest/validate.py)
- [test/Makefile](test/Makefile)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [tox.ini](tox.ini)

</details>



This page describes the testing infrastructure for `python-decompyle3`: how the test suites are organized, what each suite validates, and how to run them. For details on specific sub-systems tested, see:

- Grammar rule structure → [Parser](#4)
- `SourceWalker` and semantic output → [Semantic Layer](#5)
- CI/CD pipeline configuration → [CI/CD Workflows](#7.3)

---

## Overview

The test infrastructure consists of three distinct layers:

| Layer | Location | Runner | Purpose |
|---|---|---|---|
| Unit tests | `pytest/` | `pytest` / `tox` | Validate grammar rules, bytecode round-trips, and specific decompiler behaviors |
| Integration tests | `test/` | `make` + Python scripts | Compile, decompile, and optionally run stdlib `.pyc` files end-to-end |
| Stdlib round-trip tests | `test/stdlib/` | `runtests3.sh` + Makefile | Full Python stdlib decompilation and execution per supported version |

The two supported bytecode versions throughout the test suite are **Python 3.7** and **Python 3.8**.

---

## Test Suite Organization

**Top-level Makefile** (`Makefile`) delegates to sub-directories:

```
make check          → runs make check-<detected-python-version>
make pytest         → make -C pytest check
make check-short    → pytest + make -C test check-short
make check-3.7      → pytest + PYTHONLIB_OPTS="--run --verify-run" make -C test check
make check-3.8      → pytest + PYTHONLIB_OPTS="--run --verify-run" make -C test check
make check-3.9      → pytest + make -C test check-bytecode-3.7 (no 3.9 decompilation support)
```

Sources: [Makefile:1-120]()

---

## pytest Unit Tests

All unit tests live in `pytest/`. They are run with `pytest` and configured in `tox.ini` for environments `py37`, `py38`, and `pypy`.

### Test files

| File | Key functions | What it tests |
|---|---|---|
| `pytest/test_grammar.py` | `test_grammar()`, `test_dup_rule()` | Grammar rule consistency and duplicate detection |
| `pytest/test_code_deparse.py` | `test_single_mode()`, `test_eval_mode()`, `test_lambda_mode()` | Round-trip deparse of Python expressions via `code_deparse` |
| `pytest/test_build_const_key_map.py` | `test_build_const_key_map()` | Dict literal decompilation using `BUILD_CONST_KEY_MAP` |
| `pytest/validate.py` | `validate_decompile()`, `are_instructions_equal()` | Shared bytecode comparison utilities |
| `pytest/test_deparse.py` | `check_expect()`, `get_parsed_for_fn()` | Fragment-based deparse with offset tracking |

Sources: [pytest/test_grammar.py:1-113](), [pytest/test_code_deparse.py:1-130](), [pytest/test_build_const_key_map.py:1-31](), [pytest/validate.py:1-120](), [pytest/test_deparse.py:1-90]()

---

### `test_grammar.py` — Grammar Rule Validation

`test_grammar()` instantiates the current Python version's parser via `get_python_parser()` and calls `p.check_sets()`, which returns four sets:

- `lhs` — nonterminals that appear only on the left-hand side (unreachable)
- `rhs` — nonterminals that appear only on the right-hand side (unused)
- `right_recursive` — right-recursive productions
- `dup_rhs` — duplicate RHS definitions

The test asserts known-good values against each set. Any new grammar rule that creates an unresolvable nonterminal or an unintended duplicate will cause this test to fail.

`test_dup_rule()` parses the test function's own code object via `python_parser()` with `dups: True` in the debug flags, exercising the duplicate-rule detection path.

Both tests are skipped unless `(3, 6) <= PYTHON_VERSION_TRIPLE < (3, 9)`.

Sources: [pytest/test_grammar.py:1-113]()

---

### `test_code_deparse.py` — Round-Trip Expression Tests

The helper `run_deparse(expr, compile_mode)` does:
1. Compile `expr` with Python's built-in `compile()` in the given mode
2. Call `code_deparse()` from `decompyle3`
3. Return the `deparsed` object

Three test functions validate different compile modes:

- **`test_single_mode()`** — verifies `deparsed.text == expr + "\n"` for REPL-style statements
- **`test_eval_mode()`** — verifies `deparsed.text == expr` for expression-only inputs
- **`test_lambda_mode()`** — verifies round-trip of lambda expressions

All three are skipped outside `(3, 7) <= PYTHON_VERSION_TRIPLE < (3, 9)`.

Sources: [pytest/test_code_deparse.py:1-130]()

---

### `validate.py` — Shared Bytecode Comparison

`validate_decompile(text)` is the shared helper used by `test_build_const_key_map.py` and others. It:

1. Compiles `text` to a code object
2. Deparsed it via `code_deparse()`
3. Re-compiles the deparsed source
4. Compares the bytecode instruction-by-instruction using `are_instructions_equal()`

`are_instructions_equal(i1, i2)` compares two `xdis` instructions, ignoring line numbers and code-object addresses (since those legitimately differ).

Sources: [pytest/validate.py:1-120]()

---

### Diagram: pytest Unit Test Data Flow

**Figure 1: pytest Unit Test Execution Flow**

```mermaid
flowchart TD
    SRC["Python source string\n(expr)"]
    CO1["code object\n(compile())"]
    DEP["code_deparse()\nfrom decompyle3"]
    TEXT["deparsed.text"]
    CO2["re-compiled code object"]
    BYTECMP["are_instructions_equal()\ninstruction-by-instruction compare"]
    PASS["assert pass"]

    SRC --> CO1
    CO1 --> DEP
    DEP --> TEXT
    TEXT --> CO2
    CO2 --> BYTECMP
    CO1 --> BYTECMP
    BYTECMP --> PASS

    GRAMMAR["get_python_parser()"]
    CHECKSETS["p.check_sets()"]
    GRAMMAR --> CHECKSETS
    CHECKSETS --> LHS["assert lhs == expect_lhs"]
    CHECKSETS --> RHS["assert rhs == unused_rhs"]
    CHECKSETS --> RR["assert right_recursive == expect_right_recursive"]
```

Sources: [pytest/test_code_deparse.py:12-29](), [pytest/validate.py:65-120](), [pytest/test_grammar.py:13-54]()

---

## Integration Tests

Integration tests live in `test/` and are driven by `test/Makefile`. They operate on compiled `.pyc` files, calling `decompyle3.main.main()` directly.

### `test_pythonlib.py`

`do_tests(src_dir, obj_patterns, target_dir, opts)` is the core function. It:

1. Walks `src_dir` collecting `.pyc` files matching `obj_patterns`
2. Optionally re-compiles Python source files (via `py_compile.compile()`) when `--compile` is passed
3. Calls `main()` from `decompyle3.main` on the collected files
4. Reports `(tot_files, okay_files, failed_files, failed_verify)` counts
5. Optionally removes the output directory on success (`--no-rm` suppresses this)

The `test_options` dict maps CLI flag names to `(src_basedir, pattern, output_base_suffix, version)` tuples. Entries for versions `3.7`, `3.8`, and `3.8pypy` are generated programmatically.

```
test_options["bytecode-3.7"] → ("bytecode_3.7", PYC, "bytecode_3.7", "3.7")
test_options["bytecode-3.8"] → ("bytecode_3.8", PYC, "bytecode_3.8", "3.8")
```

Sources: [test/test_pythonlib.py:1-260]()

### `test_pyenvlib.py`

`do_tests()` in `test_pyenvlib.py` operates similarly but targets Python installations managed by `pyenv` under `~/.pyenv/versions/`. It discovers Python library paths for any version listed in `xdis.magics.python_versions` and truncates to the first `max_files` (default 200) after filtering out `site-packages` and `test` directories.

Sources: [test/test_pyenvlib.py:1-200]()

---

### `test/Makefile` Key Targets

| Target | What it does |
|---|---|
| `check-3.7` | `test_pythonlib.py --bytecode-3.7 --run --verify` then decompile 3.8 bytecode |
| `check-3.8` | `test_pythonlib.py --bytecode-3.8 --run --verify` then decompile 3.7 bytecode |
| `check-bytecode-37-run` | `test_pythonlib.py --bytecode-3.7 --run --verify-run` |
| `check-bytecode-38-run` | `test_pythonlib.py --bytecode-3.8 --run --verify-run` |
| `check-bytecode-3` | decompile both 3.7 and 3.8 bytecode (no run/verify) |
| `grammar-coverage-3.7` | run `test_pythonlib.py` with `SPARK_PARSER_COVERAGE` env set to collect grammar rule coverage |
| `clean-py-dis` | remove temporary `/tmp/py-dis-*` directories |

The `--verify` flag triggers syntax verification of the decompiled output. `--run` additionally executes the decompiled file and compares results. `--verify-run` combines both.

Sources: [test/Makefile:1-129]()

---

### Diagram: Integration Test Pipeline

**Figure 2: Integration Test Data Flow (`test_pythonlib.py`)**

```mermaid
flowchart TD
    MAKEFILE["test/Makefile\ncheck-3.7 / check-3.8"]
    SCRIPT["test_pythonlib.py\ndo_tests()"]
    PYCOMPILE["py_compile.compile()\n(optional --compile)"]
    PYC[".pyc files\nbytecode_3.7/ or bytecode_3.8/"]
    MAINPY["decompyle3.main.main()\nin_base, out_base, compiled_files"]
    DECOMPILED["Decompiled .py files\nin /tmp/py-dis-*/"]
    VERIFY{"do_verify mode"}
    SYNTAXCHK["syntax-verify\ncompile() decompiled source"]
    RUNVERIFY["verify-run\nexecute decompiled source\ncompare output"]
    RESULT["Report:\ntot / okay / failed / verify_failed"]

    MAKEFILE --> SCRIPT
    SCRIPT --> PYCOMPILE
    PYCOMPILE --> PYC
    PYC --> MAINPY
    MAINPY --> DECOMPILED
    DECOMPILED --> VERIFY
    VERIFY -- "weak" --> SYNTAXCHK
    VERIFY -- "verify-run" --> RUNVERIFY
    SYNTAXCHK --> RESULT
    RUNVERIFY --> RESULT
```

Sources: [test/test_pythonlib.py:102-200](), [test/Makefile:32-118]()

---

## Stdlib Exclusion Lists

For each supported version, a shell file lists test modules that are unconditionally skipped. These live in `test/stdlib/`:

- `test/stdlib/3.7-exclude.sh` — defines `SKIP_TESTS` associative array for Python 3.7
- `test/stdlib/3.8-exclude.sh` — defines `SKIP_TESTS` associative array for Python 3.8

Reasons for exclusion fall into several categories:

| Category | Examples |
|---|---|
| Parse errors (decompiler bug) | `test_compile.py`, `test_generators.py`, `test_inspect.py` |
| Test self-introspects on line numbers / bytecode | `test_dis.py`, `test_frame.py`, `test_traceback.py` |
| Test runs too long before decompilation | `test_io.py`, `test_datetime.py`, `test_tokenize.py` |
| Test fails on its own (not a decompiler issue) | `test___all__.py`, `test_argparse.py`, `test_ctypes.py` |
| Runtime test assertion failure after decompilation | `test_enum.py`, `test_set.py`, `test_decimal.py` |
| Platform/environment specific | `test_winconsoleio.py`, `test_curses.py`, `test_grp.py` |

The `BATCH` variable in each exclude script gates additional exclusions for headless/CI environments (e.g., POWER8 Debian).

Sources: [test/stdlib/3.7-exclude.sh:1-226](), [test/stdlib/3.8-exclude.sh:1-302]()

---

## Diagram: Test Suite Components and Their Code Entities

**Figure 3: Test Infrastructure Component Map**

```mermaid
graph TD
    subgraph pytest_dir["pytest/"]
        TG["test_grammar.py\ntest_grammar()\ntest_dup_rule()"]
        TCD["test_code_deparse.py\ntest_single_mode()\ntest_eval_mode()\ntest_lambda_mode()"]
        TBCK["test_build_const_key_map.py\ntest_build_const_key_map()"]
        VAL["validate.py\nvalidate_decompile()\nare_instructions_equal()"]
        TDEP["test_deparse.py\ncheck_expect()\nget_parsed_for_fn()"]
    end

    subgraph test_dir["test/"]
        TPL["test_pythonlib.py\ndo_tests()"]
        TPEL["test_pyenvlib.py\ndo_tests()"]
        MK["Makefile\ncheck-3.7, check-3.8\ncheck-bytecode-3.7\ngrammar-coverage-3.7"]
        EX37["stdlib/3.7-exclude.sh\nSKIP_TESTS[]"]
        EX38["stdlib/3.8-exclude.sh\nSKIP_TESTS[]"]
    end

    subgraph decompyle3_core["decompyle3/ (under test)"]
        MAINMOD["main.py\nmain()"]
        CDEP["semantics/pysource.py\ncode_deparse()"]
        GPP["parsers/main.py\nget_python_parser()"]
        CHECKSETS["PythonBaseParser\ncheck_sets()"]
    end

    TG --> GPP
    TG --> CHECKSETS
    TCD --> CDEP
    TBCK --> VAL
    VAL --> CDEP
    TDEP --> CDEP
    TPL --> MAINMOD
    TPEL --> MAINMOD
    MK --> TPL
    MK --> TPEL
    EX37 --> MK
    EX38 --> MK
```

Sources: [pytest/test_grammar.py:1-113](), [pytest/test_code_deparse.py:1-130](), [pytest/validate.py:1-120](), [test/test_pythonlib.py:1-260](), [test/Makefile:1-129]()

---

## `tox.ini` Configuration

`tox.ini` defines three environments: `py37`, `py38`, and `pypy`. Each installs `hypothesis`, `pytest`, and `flake8`, then runs:

```
python -W always make test
```

The `[flake8]` section excludes `.tox`, `./build`, `./tmp`, and `test/` from style checks.

Sources: [tox.ini:1-17]()

---

## Running the Tests

### Quick unit tests only

```bash
cd pytest
pytest
# or from repo root:
make pytest
```

### Integration test for a specific version

```bash
# From repo root, if running Python 3.7:
make check-3.7

# From test/ directory:
python test_pythonlib.py --bytecode-3.7 --run --verify

# Decompile without running:
python test_pythonlib.py --bytecode-3.7
python test_pythonlib.py --bytecode-3.8
```

### Grammar coverage collection

```bash
cd test
SPARK_PARSER_COVERAGE=/tmp/grammar-cover/spark-grammar-3.7.cover \
  python test_pythonlib.py --bytecode-3.7 --syntax-verify
```

### pyenv-based testing

```bash
cd test
python test_pyenvlib.py --3.7.8 --syntax-verify
python test_pyenvlib.py --3.7.8 --max 10
```

Sources: [test/Makefile:22-128](), [Makefile:22-60](), [test/test_pyenvlib.py:1-20]()

---

