<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/parsers/main.py](decompyle3/parsers/main.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize.py](decompyle3/semantics/customize.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/simple_source/bug_pypy37/01_callback.py](test/simple_source/bug_pypy37/01_callback.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/stdlib/runtests3.sh](test/stdlib/runtests3.sh)

</details>



This page describes the top-level structure of `python-decompyle3`: the three phases of decompilation, the key classes that implement each phase, and the external dependencies that define each phase boundary. Coordination between phases is handled by `decompyle3/main.py`.

For a step-by-step trace of how data flows through the full pipeline from `.pyc` to source text, see the [Decompilation Pipeline](#2.1). For scanner internals, see [Scanner](#3). For parser internals, see [Parser](#4). For semantic layer internals, see [Semantic Layer](#5).

---

## Phases at a Glance

Decompilation proceeds in three sequential phases:

| Phase | Input | Output | Key Class | External Dependency |
|---|---|---|---|---|
| **Scan** | Python code object (`co`) | Token list + `customize` dict | `Scanner37Base` / `Scanner38` | `xdis` |
| **Parse** | Token list + `customize` dict | `SyntaxTree` (raw) | `Python37Parser` / `Python38Parser` | `spark-parser` |
| **Generate** | `SyntaxTree` (transformed) | Python source text (`StringIO`) | `SourceWalker` | — |

Between the parse and generate phases, two internal sub-steps run:

- **Validation** — `checker()` in `decompyle3/semantics/check_ast.py` rejects trees with structural errors (e.g., `break` outside a loop).
- **Transformation** — `TreeTransform` in `decompyle3/semantics/transform.py` simplifies the raw parse tree before `SourceWalker` traverses it.

---

## Subsystem Map

The following diagram maps each subsystem to its primary source files and external library boundary.

**Diagram: Subsystems and file locations**

```mermaid
graph TD
    subgraph "CLI (decompyle3/bin/)"
        bin1["decompile.py"]
        bin2["decompile_code_type.py"]
        bin3["decompile_tokens.py"]
    end

    subgraph "Orchestration"
        main["decompyle3/main.py\ndecompile()\ndecompile_file()"]
    end

    subgraph "Phase 1: Scan"
        scanner_mod["decompyle3/scanner.py\nScanner (ABC)\nCode\nget_scanner()"]
        scanner37b["decompyle3/scanners/scanner37base.py\nScanner37Base.ingest()"]
        scanner38["decompyle3/scanners/scanner38.py\nScanner38"]
        tok["decompyle3/scanners/tok.py\nToken\nNoneToken"]
    end

    subgraph "Phase 2: Parse"
        parsers_main["decompyle3/parsers/main.py\nget_python_parser()\npython_parser()"]
        parse_heads["decompyle3/parsers/parse_heads.py\nPythonBaseParser\nPythonParserLambda"]
        p37["decompyle3/parsers/p37/\nPython37BaseParser\nPython37Parser"]
        p38["decompyle3/parsers/p38/\nPython38BaseParser\nPython38Parser"]
        treenode["decompyle3/parsers/treenode.py\nSyntaxTree"]
    end

    subgraph "Phase 3: Generate"
        pysource["decompyle3/semantics/pysource.py\nSourceWalker\ncode_deparse()"]
        transform["decompyle3/semantics/transform.py\nTreeTransform"]
        n_actions["decompyle3/semantics/n_actions.py\nNonterminalActions"]
        gencomp["decompyle3/semantics/gencomp.py\nComprehensionMixin"]
        consts["decompyle3/semantics/consts.py\nTABLE_DIRECT\nTABLE_R\nPRECEDENCE"]
        custom["decompyle3/semantics/customize37.py\ncustomize_for_version37()"]
        custom38["decompyle3/semantics/customize38.py\ncustomize_for_version38()"]
        check["decompyle3/semantics/check_ast.py\nchecker()"]
    end

    subgraph "External Dependencies"
        xdis["xdis\nBytecode reading\nInstruction objects"]
        spark["spark-parser\nGenericASTTraversal\nEarley engine"]
    end

    bin1 --> main
    bin2 --> pysource
    bin3 --> scanner_mod
    main --> scanner_mod
    main --> pysource
    scanner_mod --> scanner37b
    scanner_mod --> scanner38
    scanner37b --> tok
    scanner38 --> tok
    scanner_mod --> xdis
    parsers_main --> p37
    parsers_main --> p38
    p37 --> parse_heads
    p38 --> p37
    parse_heads --> spark
    pysource --> parsers_main
    pysource --> transform
    pysource --> n_actions
    pysource --> gencomp
    pysource --> consts
    pysource --> check
    pysource --> custom
    pysource --> custom38
```

Sources: [decompyle3/main.py:1-200](), [decompyle3/scanner.py:1-120](), [decompyle3/scanners/scanner37base.py:1-90](), [decompyle3/scanners/scanner38.py:1-50](), [decompyle3/parsers/main.py:1-50](), [decompyle3/semantics/pysource.py:132-312](), [decompyle3/semantics/transform.py:93-145](), [decompyle3/semantics/consts.py:182-240]()

---

## External Dependencies

Two libraries define the boundaries between phases.

### xdis

`xdis` provides the raw bytecode-reading layer. The `Scanner` base class in `decompyle3/scanner.py` imports `xdis.Bytecode` and calls `build_instructions()` to turn a Python code object into a list of `xdis.Instruction` objects. The scanner then processes those into `decompyle3` `Token` objects.

The `Scanner` class at [decompyle3/scanner.py:83-107]() loads the appropriate `xdis.opcodes.opcode_NN` module for the target Python version and stores it as `self.opc`, which is used throughout the scan phase for opcode classification.

### spark-parser

`spark-parser` provides the Earley parsing engine and the base traversal class. Two imports from `spark_parser` appear everywhere:

- `GenericASTTraversal` — base class for both `SourceWalker` ([decompyle3/semantics/pysource.py:196]()) and `TreeTransform` ([decompyle3/semantics/transform.py:93]()).
- The Earley parser engine — inherited by `PythonBaseParser` through `parse_heads.py`, which all version-specific parsers extend.

---

## Orchestration: `main.py`

`decompyle3/main.py` contains the two primary entry points:

| Function | Purpose |
|---|---|
| `decompile(co, ...)` | Accepts a code object; calls `code_deparse()` or `deparse_code_with_map()` |
| `decompile_file(filename, ...)` | Loads a `.pyc` via `xdis.load_module`, then calls `decompile()` |

The `decompile()` function at [decompyle3/main.py:68-179]() writes a header comment block and then delegates to `code_deparse()` from `decompyle3/semantics/pysource.py`. It does not directly call the scanner or parser — those are invoked inside `SourceWalker.__init__` and `SourceWalker.build_ast()`.

**Diagram: Call sequence from `decompile_file` to source output**

```mermaid
sequenceDiagram
    participant "CLI (decompile.py)" as cli
    participant "main.decompile_file()" as dmf
    participant "main.decompile()" as dm
    participant "pysource.code_deparse()" as cd
    participant "SourceWalker.__init__()" as sw_init
    participant "get_python_parser()" as gpp
    participant "Scanner37Base.ingest()" as ingest
    participant "SourceWalker.build_ast()" as build
    participant "python_parser.parse()" as parse
    participant "TreeTransform.transform()" as transform
    participant "SourceWalker.gen_source()" as gen

    cli ->> dmf: decompile_file(filename)
    dmf ->> dm: decompile(co, ...)
    dm ->> cd: code_deparse(co, out, version, ...)
    cd ->> sw_init: SourceWalker(version, out, scanner, ...)
    sw_init ->> gpp: get_python_parser(version, compile_mode)
    cd ->> ingest: scanner.ingest(co)
    ingest -->> cd: tokens, customize
    cd ->> build: build_ast(tokens, customize, code)
    build ->> parse: python_parser.parse(p, tokens, customize)
    parse -->> build: raw SyntaxTree
    build ->> transform: treeTransform.transform(parse_tree, code)
    transform -->> build: transformed SyntaxTree
    build -->> cd: transformed SyntaxTree
    cd ->> gen: gen_source(tree, name, customize)
    gen -->> cd: source text written to out
```

Sources: [decompyle3/main.py:68-179](), [decompyle3/semantics/pysource.py:998-1100](), [decompyle3/semantics/pysource.py:205-311]()

---

## Phase 1: Scan

The scanner converts a Python code object into a flat list of `Token` objects and a `customize` dictionary.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `Scanner` | `decompyle3/scanner.py` | Abstract base; loads `xdis.opcodes`, provides `build_instructions()` |
| `Scanner37Base` | `decompyle3/scanners/scanner37base.py` | Implements `ingest()`; adds `COME_FROM` tokens; classifies `LOAD_CONST` variants |
| `Scanner37` | `decompyle3/scanners/scanner37.py` | Concrete class for Python 3.7 |
| `Scanner38` | `decompyle3/scanners/scanner38.py` | Extends `Scanner37` for Python 3.8 opcode differences |
| `Token` | `decompyle3/scanners/tok.py` | Represents one instruction; has `kind`, `attr`, `pattr`, `offset` fields |
| `Code` | `decompyle3/scanner.py` | Wraps a code object; stores `_tokens` and `_customize` after calling `ingest()` |

The `customize` dict maps opcode-variant names (e.g., `CALL_FUNCTION_3`) to argument counts. It is passed through the pipeline and used by both parsers and semantic handlers to add rules and table entries dynamically.

`Scanner37Base.ingest()` at [decompyle3/scanners/scanner37base.py:268-550]() performs several transformations:
- Renames `LOAD_CONST` to `LOAD_LAMBDA`, `LOAD_GENEXPR`, `LOAD_DICTCOMP`, etc. based on the type of constant loaded.
- Inserts synthetic `COME_FROM` and `COME_FROM_LOOP` tokens at jump targets to assist grammar matching.
- Appends argument counts to variable-argument opcodes (e.g., `BUILD_LIST_3`).
- Removes `EXTENDED_ARG` instructions (with one exception noted in the code).

---

## Phase 2: Parse

The parser converts the token list into a `SyntaxTree` using an Earley algorithm provided by `spark-parser`.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `PythonBaseParser` | `decompyle3/parsers/parse_heads.py` | Manages grammar rules; `addRule()`, `add_unique_rule()`, `check_sets()` |
| `Python37BaseParser` | `decompyle3/parsers/p37/base.py` | Defines static grammar rules; implements `customize_grammar_rules37()` |
| `Python37LambdaParser` | `decompyle3/parsers/p37/lambda_expr.py` | Adds lambda-mode grammar rules |
| `Python37Parser` | `decompyle3/parsers/p37/full.py` | Full statement grammar; `start_symbol = "stmts"` |
| `Python38Parser` | `decompyle3/parsers/p38/full.py` | Extends `Python37Parser` for 3.8 differences |
| `SyntaxTree` | `decompyle3/parsers/treenode.py` | Node type used throughout parse and semantic phases |

Grammar rules are defined in two ways:

1. **Static** — `p_*` methods on parser classes containing docstring BNF rules (e.g., `p_stmt`, `p_for_loop` in [decompyle3/parsers/p37/full.py:115-188]()).
2. **Dynamic** — `customize_grammar_rules37()` in [decompyle3/parsers/p37/base.py:130-450]() iterates over the token list and adds rules for opcodes whose argument counts vary (e.g., one rule per distinct `CALL_FUNCTION_n`).

`get_python_parser()` in `decompyle3/parsers/main.py` selects and instantiates the correct parser class for the given version and `compile_mode` (`exec`, `lambda`, or `single`).

---

## Phase 3: Generate Source

The semantic layer converts the transformed `SyntaxTree` into Python source text.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `SourceWalker` | `decompyle3/semantics/pysource.py` | Main traversal class; coordinates all sub-components |
| `NonterminalActions` | `decompyle3/semantics/n_actions.py` | Mixin providing `n_*` handler methods for complex nodes |
| `ComprehensionMixin` | `decompyle3/semantics/gencomp.py` | Mixin for list/set/dict comprehensions and generator expressions |
| `TreeTransform` | `decompyle3/semantics/transform.py` | Pre-traversal pass that simplifies the raw parse tree |
| `checker` | `decompyle3/semantics/check_ast.py` | Validates tree before transformation (break/continue placement, etc.) |

`SourceWalker` inherits from all three of `GenericASTTraversal`, `NonterminalActions`, and `ComprehensionMixin` ([decompyle3/semantics/pysource.py:196]()). It holds a `TreeTransform` instance as `self.treeTransform` ([decompyle3/semantics/pysource.py:258-262]()).

**Output dispatch** follows two paths:

- **`TABLE_DIRECT`** — A dict in `decompyle3/semantics/consts.py` mapping nonterminal names to printf-style format strings. `SourceWalker.default()` looks up a node's kind in this table and calls `template_engine()` to expand it ([decompyle3/semantics/pysource.py:793-804]()).
- **`n_*` methods** — When a nonterminal requires logic that cannot be expressed as a format string, a method named `n_<nonterminal>` on `NonterminalActions` or `SourceWalker` is called instead.

Version-specific additions to `TABLE_DIRECT` and custom `n_*` handlers are injected at construction time by `customize_for_version()` ([decompyle3/semantics/pysource.py:310]()) which chains calls to `customize_for_version3()`, `customize_for_version37()`, and `customize_for_version38()`.

**Diagram: `SourceWalker` class composition and data routing**

```mermaid
classDiagram
    class "GenericASTTraversal" {
        +preorder(node)
        +prune()
    }
    class "NonterminalActions" {
        +n_assign()
        +n_classdef()
        +n_return()
        +n_LOAD_CONST()
        +n_mkfunc()
    }
    class "ComprehensionMixin" {
        +closure_walk()
        +comprehension_walk()
        +n_set_comp()
        +n_genexpr()
    }
    class "SourceWalker" {
        +version: tuple
        +prec: int
        +indent: str
        +compile_mode: str
        +treeTransform: TreeTransform
        +p: Python37Parser or Python38Parser
        +scanner: Scanner37Base or Scanner38
        +build_ast(tokens, customize, code)
        +gen_source(tree, name, customize)
        +traverse(node)
        +template_engine(entry, startnode)
        +default(node)
        +customize(customize)
        +_get_mapping(node)
    }
    class "TreeTransform" {
        +transform(parse_tree, code, println)
        +n_ifstmt()
        +n_mkfunc()
        +n_ifelsestmt()
        +strip_pseudo_ops()
        +preorder(node)
    }
    class "TABLE_DIRECT" {
        Dict nonterminal_name to format_string
    }
    class "TABLE_R" {
        Dict nonterminal_name to format_string
    }

    "GenericASTTraversal" <|-- "SourceWalker"
    "NonterminalActions" <|-- "SourceWalker"
    "ComprehensionMixin" <|-- "SourceWalker"
    "SourceWalker" --> "TreeTransform" : treeTransform
    "SourceWalker" --> "TABLE_DIRECT" : default() lookups
    "SourceWalker" --> "TABLE_R" : customize() lookups
```

Sources: [decompyle3/semantics/pysource.py:196-312](), [decompyle3/semantics/transform.py:93-145](), [decompyle3/semantics/consts.py:182-240](), [decompyle3/semantics/customize37.py:48-430]()

---

## Version Support Matrix

The scanner and parser are both organized in version-specific inheritance chains.

| Version | Scanner Class | Parser Class | Notes |
|---|---|---|---|
| 3.7 | `Scanner37` (via `Scanner37Base`) | `Python37Parser` | Baseline for this codebase |
| 3.8 | `Scanner38` | `Python38Parser` | Adds walrus operator, changes to exception handling |
| PyPy 3.8 | `Scanner38` with `is_pypy=True` | `Python38Parser` | Adds `CALL_METHOD_KW` handling in semantic layer |

The `PYTHON_VERSIONS` frozenset in [decompyle3/scanner.py:50]() limits accepted versions to `{(3, 7), (3, 8)}`.

---

