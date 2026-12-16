<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 6 CLI and Public API · fetched 2026-11-16 -->

# CLI and Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.isort.cfg](.isort.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [NEWS.md](NEWS.md)
- [admin-tools/.gitignore](admin-tools/.gitignore)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/checkout_common.sh](admin-tools/checkout_common.sh)
- [admin-tools/install-all-3.7-3.10.sh](admin-tools/install-all-3.7-3.10.sh)
- [admin-tools/make-dist-3.7-3.10.sh](admin-tools/make-dist-3.7-3.10.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/merge-for-3.7.sh](admin-tools/merge-for-3.7.sh)
- [admin-tools/pyenv-3.7-3.10-versions](admin-tools/pyenv-3.7-3.10-versions)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-3.7.sh](admin-tools/setup-python-3.7.sh)
- [decompyle3/__init__.py](decompyle3/__init__.py)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [decompyle3/util.py](decompyle3/util.py)
- [decompyle3/version.py](decompyle3/version.py)
- [pyproject.toml](pyproject.toml)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_build_const_key_map.py](pytest/test_build_const_key_map.py)
- [pytest/test_code_deparse.py](pytest/test_code_deparse.py)
- [pytest/test_deparse.py](pytest/test_deparse.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/validate.py](pytest/validate.py)
- [tox.ini](tox.ini)

</details>



This page documents the user-facing surface of `decompyle3`: the three command-line tools installed by the package, the orchestration functions in `decompyle3/main.py` that those tools call, and the public Python API exported from `decompyle3/__init__.py`. For the internal decompilation pipeline that these entry points invoke, see the [Decompilation Pipeline](#2.1) page. For scanner and parser internals, see [Scanner](#3) and [Parser](#4).

---

## Entry Points

The package registers three CLI commands via `pyproject.toml`:

[pyproject.toml:48-51]()

| Command | Module | Function |
|---|---|---|
| `decompyle3` | `decompyle3.bin.decompile` | `main_bin` |
| `decompyle3-code` | `decompyle3.bin.decompile_code_type` | `main` |
| `decompyle3-tokenize` | `decompyle3.bin.decompile_tokens` | `main` |

All three commands require Python 3.7 or higher at runtime and reject earlier versions with an explicit error message.

Sources: [pyproject.toml:48-51](), [decompyle3/bin/decompile.py:104-110](), [decompyle3/bin/decompile_code_type.py:93-99]()

---

## `decompyle3` — Main Decompiler Command

**File:** `decompyle3/bin/decompile.py`  
**Entry function:** `main_bin` (decorated with `@click.command`)

This is the primary tool. It accepts one or more `.pyc` files (or directories with `--recurse`) and writes decompiled Python source to stdout or a file.

### Options

[decompyle3/bin/decompile.py:27-86]()

| Option | Short | Type | Effect |
|---|---|---|---|
| `--asm` | `-a` | flag | Print scanner tokenization after |
| `--asm++` | `-A` | flag | Print xdis disassembly and tokenization |
| `--tree` | `-t` | flag | Print parse tree before source emission |
| `--tree++` | `-T` | flag | Print parse tree and transformed AST |
| `--grammar` | `-g` | flag | Show grammar reduce steps |
| `--linemaps` | | flag | Emit bytecode-to-source line mapping |
| `--verify` | | `run`\|`syntax` | After decompiling, syntax-check or execute the output |
| `--recurse` | `-r` | flag | Walk directories recursively for `.pyc`/`.pyo` files |
| `--output` | `-o` | path | Directory or file to write output to |
| `--start-offset` | | int | Begin decompilation at this bytecode offset (default 0) |
| `--stop-offset` | | int | Stop decompilation at this bytecode offset (default -1, meaning no limit) |

### Invocation flow

**Diagram: `decompyle3` CLI invocation chain**

```mermaid
flowchart TD
    CLI["decompyle3 (CLI)"]
    main_bin["main_bin()\ndecompyle3/bin/decompile.py"]
    main["main()\ndecompyle3/main.py"]
    compile_file["compile_file()\ndecompyle3/main.py"]
    decompile_file["decompile_file()\ndecompyle3/main.py"]
    decompile["decompile()\ndecompyle3/main.py"]
    syntax_check["syntax_check()\ndecompyle3/main.py"]
    code_deparse["code_deparse()\ndecompyle3/semantics/pysource.py"]

    CLI --> main_bin
    main_bin --> main
    main --> compile_file
    main --> decompile_file
    decompile_file --> decompile
    decompile --> code_deparse
    main --> syntax_check
```

Sources: [decompyle3/bin/decompile.py:87-198](), [decompyle3/main.py:275-486]()

### `--verify` flag behavior

When `--verify syntax` is passed, `main()` calls `syntax_check()` on each decompiled output file. `syntax_check()` calls `ast.parse()` on the decompiled source and returns `True` if it is valid Python. When `--verify run` is passed, the decompiled file is executed via `subprocess.run([sys.executable, filename])`.

[decompyle3/main.py:57-65](), [decompyle3/main.py:378-411]()

---

## `decompyle3-code` — Code-Type Decompiler

**File:** `decompyle3/bin/decompile_code_type.py`  
**Entry function:** `main`

This command decompiles only code objects of a specific type within a `.pyc` file. It is useful for targeting lambdas, comprehensions, or generators without decompiling the entire module.

### `--format` option values

[decompyle3/bin/decompile_code_type.py:33-50]()

| `--format` value | Dispatched function |
|---|---|
| `exec` | `decompile_file` |
| `lambda` | `decompile_lambda_fns` |
| `generator` | `decompile_generators` |
| `list-comprehension` | `decompile_list_comprehensions` |
| `dict-comprehension` | `decompile_dict_comprehensions` |
| `set-comprehension` | `decompile_set_comprehensions` |
| `code-fragments` | `decompile_all_fragments` |

All non-`exec` functions are defined in `decompyle3/code_fns.py`. They use `decompile_code_type()` internally, which scans the code object tree and matches inner code objects by their `co_name` field (e.g., `<lambda>`, `<genexpr>`).

[decompyle3/code_fns.py:130-181]()

---

## `decompyle3-tokenize` — Tokenizer Tool

**File:** `decompyle3/bin/decompile_tokens.py`

This tool runs the scanner phase only and prints the resulting token stream. It is primarily a debugging aid for inspecting how bytecode is classified into tokens before parsing. It does not perform full decompilation.

---

## Orchestration Functions (`decompyle3/main.py`)

These functions are called by the CLI tools and are also usable directly.

**Diagram: `main.py` function relationships and signatures**

```mermaid
flowchart TD
    main["main(in_base, out_base, compiled_files,\nsource_files, outfile, showasm,\nshowast, do_verify, showgrammar,\nsource_encoding, do_linemaps,\ndo_fragments, start_offset, stop_offset)\n→ Tuple[int,int,int,int]"]

    decompile_file["decompile_file(filename, outstream,\nshowasm, showast, showgrammar,\nsource_encoding, mapstream,\ndo_fragments, start_offset, stop_offset)\n→ list[deparsed]"]

    decompile["decompile(co, bytecode_version, out,\nshowasm, showast, timestamp,\nshowgrammar, source_encoding,\ncode_objects, source_size,\npython_implementation, magic_int,\nmapstream, do_fragments,\ncompile_mode, start_offset, stop_offset)\n→ deparsed"]

    compile_file["compile_file(source_path) → str\n(produces a .pyc file)"]

    xdis_load["load_module()\nfrom xdis"]

    code_deparse["code_deparse()\ndecompyle3/semantics/pysource.py"]
    code_deparse_fragments["code_deparse_fragments()\ndecompyle3/semantics/fragments.py"]
    deparse_code_with_map["deparse_code_with_map()\ndecompyle3/semantics/linemap.py"]

    main --> compile_file
    main --> decompile_file
    decompile_file --> xdis_load
    decompile_file --> decompile
    decompile --> code_deparse
    decompile --> code_deparse_fragments
    decompile --> deparse_code_with_map
```

Sources: [decompyle3/main.py:68-180](), [decompyle3/main.py:198-271](), [decompyle3/main.py:275-486]()

### `decompile(co, bytecode_version, out, ...)`

[decompyle3/main.py:68-180]()

The primary decompilation function. Accepts a Python code object `co` directly. Key behavior:

- Writes a header comment block to `out` with the decompyle3 version, bytecode version, source filename, and compile timestamp.
- If `mapstream` is set, delegates to `deparse_code_with_map()` and writes a line-number map to the stream.
- If `do_fragments` is set, delegates to `code_deparse_fragments()` from `decompyle3.semantics.fragments`.
- Otherwise, delegates to `code_deparse()` from `decompyle3.semantics.pysource`.
- Returns the deparsed object (a `SourceWalker` instance after traversal).

### `decompile_file(filename, outstream, ...)`

[decompyle3/main.py:198-271]()

Loads a `.pyc` file using `xdis.load_module()` and calls `decompile()` for each code object found. Returns a list of deparsed objects. `compile_mode` is always `"exec"` here since whole-module bytecode is being processed.

### `main(in_base, out_base, compiled_files, source_files, ...)`

[decompyle3/main.py:275-486]()

Batch orchestrator. Iterates over `source_files` (compiling each with `compile_file()`) and `compiled_files`, calls `decompile_file()` for each, handles output stream management, and optionally runs verification. Returns a 4-tuple `(tot_files, okay_files, failed_files, verify_failed_files)`.

---

## Public Python API

`decompyle3/__init__.py` exports a small set of convenience symbols intended for programmatic use:

[decompyle3/__init__.py:40-52]()

| Symbol | Source module | Purpose |
|---|---|---|
| `code_deparse` | `decompyle3.semantics.pysource` | Decompile a code object, return a walker |
| `deparse_code2str` | `decompyle3.semantics.pysource` | Decompile a code object, return source as a string |
| `decompile_file` | `decompyle3.main` | Decompile a `.pyc` file |
| `__version__` | `decompyle3.version` | Package version string |
| `fragments` | `decompyle3.semantics.fragments` | Fragment-aware deparser module |
| `pysource` | `decompyle3.semantics.pysource` | Main source-walker module |

**Diagram: Public API entry points and their code locations**

```mermaid
flowchart LR
    init["decompyle3/__init__.py\n(public re-exports)"]

    code_deparse["code_deparse(co, out, version, ...)\ndecompyle3/semantics/pysource.py"]
    deparse_code2str["deparse_code2str(co, out, ...)\ndecompyle3/semantics/pysource.py"]
    decompile_file["decompile_file(filename, outstream, ...)\ndecompyle3/main.py"]
    SourceWalker["SourceWalker\ndecompyle3/semantics/pysource.py\n(returned by code_deparse)"]
    FragmentsWalker["FragmentsWalker\ndecompyle3/semantics/fragments.py\n(returned by fragments.code_deparse)"]

    init --> code_deparse
    init --> deparse_code2str
    init --> decompile_file
    code_deparse --> SourceWalker
    FragmentsWalker -.->|"alternate entry point\nfragments.code_deparse"| init
```

Sources: [decompyle3/__init__.py:40-52](), [decompyle3/semantics/pysource.py](), [decompyle3/semantics/fragments.py:1-104]()

### `code_deparse`

```python
from decompyle3 import code_deparse
from io import StringIO

out = StringIO()
deparsed = code_deparse(co, out=out, version=(3, 8))
print(out.getvalue())   # decompiled source text
print(deparsed.text)    # same text, stored on the walker
```

`code_deparse` runs the full pipeline: scanner → parser → `TreeTransform` → `SourceWalker`. It returns the `SourceWalker` instance. The `compile_mode` parameter (see below) controls which grammar start symbol is used.

Usage in tests: [pytest/test_code_deparse.py:26-28]()

### `deparse_code2str`

A thin wrapper around `code_deparse` that returns the decompiled source text as a string directly, without requiring the caller to manage a `StringIO`.

Usage in tests: [pytest/test_deparse_offset.py:36-37]()

### `decompile_file`

```python
from decompyle3 import decompile_file
import sys

decompile_file("example.pyc", outstream=sys.stdout)
```

Loads and decompiles a `.pyc` file. Appropriate when starting from a file rather than an in-memory code object.

---

## The `compile_mode` Parameter

`compile_mode` controls how the parser interprets the code object's start symbol. It is accepted by `decompile()`, `code_deparse()`, and `deparse_code2str()`.

| Value | Grammar start symbol | Typical use |
|---|---|---|
| `"exec"` | `stmts` | Module-level bytecode (default) |
| `"single"` | `stmts` | Interactive-mode single statement |
| `"eval"` | Expression grammar | Expression-only bytecode from `compile(..., "eval")` |
| `"lambda"` | Lambda grammar | Lambda code objects |

`"lambda"` uses `"eval"` internally when calling `compile()` but dispatches to a separate parser class (`Python37LambdaParser` / `Python38LambdaParser`) that understands the lambda start symbol. See [Python 3.7 Parser](#4.1) and [Python 3.8 Parser](#4.2) for the parser class details.

Sources: [decompyle3/main.py:83](), [pytest/test_code_deparse.py:18-28]()

---

## Debug Options

Both `main()` and `code_deparse()` accept a `debug_opts` dict (or equivalent `showasm`, `showast`, `showgrammar` parameters) that enable intermediate output at each pipeline phase:

| Key | Values | Effect |
|---|---|---|
| `"asm"` | `None`, `"after"`, `"before"`, `"both"` | Print scanner token stream |
| `"tree"` | `{"before": bool, "after": bool}` | Print parse tree before/after `TreeTransform` |
| `"grammar"` | dict with `"reduce"`, `"rules"`, etc. | Print parser reduce steps |

[decompyle3/main.py:131-135](), [decompyle3/bin/decompile.py:162-173]()

---

## Error Handling

`main()` catches and reports several exception types during batch decompilation:

[decompyle3/main.py:416-439]()

| Exception | Behavior |
|---|---|
| `ValueError`, `SyntaxError` | Log to stderr, increment `failed_files`, continue |
| `ParserError` | Log to stderr, increment `failed_files`, continue |
| `pysource.SourceWalkerError` | Log to stderr, increment `failed_files`, continue |
| `KeyboardInterrupt` | Remove partial output file if applicable, re-raise |
| `RuntimeError` (Unsupported Python) | Log to stderr, continue |

This means a batch run over many `.pyc` files will not abort on individual failures; it collects counts and reports them at the end via `status_msg()`.

[decompyle3/main.py:492-513]()

---

