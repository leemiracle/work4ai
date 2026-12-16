<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 3 Scanner · fetched 2026-11-16 -->

# Scanner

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
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)

</details>



This page documents the scanner subsystem: its class hierarchy, the role of `xdis` in providing raw bytecode, how `Scanner37Base.ingest()` transforms instructions into typed tokens, the `customize` dictionary, and how each version-specific scanner extends the base. For the broader pipeline context (how scanner output feeds into parsing), see [Architecture](#2) and [Decompilation Pipeline](#2.1). For the parser that consumes the token list, see [Parser](#4).

---

## Role in the Pipeline

The scanner is the first active processing stage. It accepts a Python code object (`co`) and produces two things:

- A **token list** — a sequence of `Token` objects, each representing one logical bytecode instruction with a (possibly renamed) `kind` field used as the grammar terminal symbol.
- A **`customize` dict** — a mapping of token kind strings to integer values, used by the parser to dynamically generate grammar rules for variable-argument instructions.

These two outputs are passed directly to the parser. The scanner never writes source text; it only classifies and transforms instructions.

Sources: [decompyle3/scanner.py:64-81](), [decompyle3/scanners/scanner37base.py:268-291]()

---

## File Layout

| File | Contents |
|---|---|
| `decompyle3/scanner.py` | Abstract `Scanner` base class, `Code` wrapper, `get_scanner()` factory |
| `decompyle3/scanners/tok.py` | `Token` class and `NoneToken` sentinel, `off2int()` helper |
| `decompyle3/scanners/scanner37base.py` | `Scanner37Base` — core `ingest()` logic shared by 3.7+ |
| `decompyle3/scanners/scanner37.py` | `Scanner37` — 3.7-specific token post-processing |
| `decompyle3/scanners/scanner38.py` | `Scanner38` — 3.8-specific `BREAK_LOOP` detection |
| `decompyle3/scanners/scanner39.py` | `Scanner39` — thin 3.9 stub over `Scanner38` |

---

## Class Hierarchy

**Scanner inheritance chain (matching code entities to class names)**

```mermaid
classDiagram
    class Scanner {
        +version: tuple
        +show_asm
        +is_pypy: bool
        +opc: module
        +build_instructions(co)
        +build_lines_data(co)
        +build_prev_op()
        +ingest(co) "abstract"
        +get_inst(offset)
        +get_target(offset)
        +find_jump_targets() "abstract"
        +inst_matches()
        +op_range()
        +remove_extended_args()
    }
    class Scanner37Base {
        +statement_opcodes: frozenset
        +designator_ops: frozenset
        +varargs_ops: frozenset
        +pop_jump_tf: frozenset
        +setup_ops: frozenset
        +MAKE_FUNCTION_FLAGS: tuple
        +ingest(co)
        +find_jump_targets(debug)
        +build_statement_indices()
        +detect_control_flow(offset, inst_index)
        +bound_collection_from_tokens(...)
    }
    class Scanner37 {
        +ingest(co)
    }
    class Scanner38 {
        +ingest(co)
    }
    class Scanner39 {
    }

    Scanner <|-- Scanner37Base
    Scanner37Base <|-- Scanner37
    Scanner37 <|-- Scanner38
    Scanner38 <|-- Scanner39
```

Sources: [decompyle3/scanner.py:83-108](), [decompyle3/scanners/scanner37base.py:50-188](), [decompyle3/scanners/scanner37.py:36-42](), [decompyle3/scanners/scanner38.py:38-43](), [decompyle3/scanners/scanner39.py:33-38]()

---

## The `Token` Class

`Token` is defined in [decompyle3/scanners/tok.py:48-223](). It represents a single bytecode instruction after scanning. The parser treats the `kind` field as a grammar terminal symbol.

| Attribute | Type | Description |
|---|---|---|
| `kind` | `str` (interned) | The grammar terminal name; often a renamed opname (e.g. `LOAD_LAMBDA`, `COME_FROM`) |
| `attr` | any | Decoded argument value (`argval` from xdis) |
| `pattr` | `str` | Human-readable argument representation |
| `offset` | `int` or `str` | Bytecode offset; may be `"N_M"` string for extended-arg or COME_FROM tokens |
| `linestart` | `int` or `None` | Source line number if this instruction starts a line |
| `op` | `int` or `None` | Raw opcode integer |
| `opc` | module | Opcode module (e.g. `xdis.opcodes.opcode_37`) |
| `has_arg` | `bool` | Whether the instruction has an argument |
| `has_extended_arg` | `bool` | Whether preceded by `EXTENDED_ARG` |
| `tos_str` | `str` or `None` | xdis-computed top-of-stack string, used in display |

Two `Token` objects are equal if their `kind` matches and either their `pattr` or `attr` match — offsets and line numbers are ignored for equality. This matters during grammar rule matching.

`NoneToken` ([decompyle3/scanners/tok.py:225]()) is a sentinel `Token("LOAD_CONST", offset=-1, attr=None, pattr=None)` used in tree construction.

Sources: [decompyle3/scanners/tok.py:48-225]()

---

## The `Code` Wrapper Class

[decompyle3/scanner.py:64-81]() defines `Code`, a thin wrapper around a Python code object that immediately runs `scanner.ingest()` on construction, storing the results on the instance:

- `_tokens` — the token list
- `_customize` — the customize dict
- All `co_*` attributes from the original code object are copied to the wrapper

`Code` is used throughout the semantic layer (e.g., in `make_function36.py`) to recursively decompile nested code objects such as function bodies and comprehensions.

Sources: [decompyle3/scanner.py:64-81](), [decompyle3/semantics/make_function36.py:141-142]()

---

## The `get_scanner()` Factory

[decompyle3/scanner.py:533-585]() provides the `get_scanner(version, python_implementation, show_asm)` factory. It:

1. Normalizes string versions to tuples via `xdis.canonic_python_version`.
2. Checks the version against `PYTHON_VERSIONS` (currently `{(3, 7), (3, 8)}`).
3. Dynamically imports `decompyle3.scanners.scanner{vstr}` (or `pypy{vstr}` for PyPy).
4. Instantiates and returns the appropriate class (e.g. `Scanner37`, `Scanner38`, `ScannerPyPy37`).

The currently supported versions are declared at [decompyle3/scanner.py:50-55]():

```
PYTHON_VERSIONS = frozenset(((3, 7), (3, 8)))
```

Sources: [decompyle3/scanner.py:50-55](), [decompyle3/scanner.py:533-585]()

---

## `Scanner` Abstract Base Class

`Scanner` in [decompyle3/scanner.py:83-531]() provides shared infrastructure used by all version-specific subclasses:

| Method | Purpose |
|---|---|
| `build_instructions(co)` | Calls `xdis.Bytecode`, runs `remove_extended_args()`, builds `self.insts` list and `self.offset2inst_index` mapping |
| `build_lines_data(co)` | Builds `self.lines`, a per-offset list of `LineTuple(l_no, next)` for line-number tracking |
| `build_prev_op()` | Builds `self.prev_op`, a list mapping each byte offset to the offset of the preceding instruction |
| `remove_extended_args(instructions)` | Strips `EXTENDED_ARG` instructions, folding their values into the following instruction's offset/flags |
| `get_inst(offset)` | Looks up an `Instruction` by offset, handling offset shifts caused by `EXTENDED_ARG` removal |
| `get_target(offset)` | Returns the jump target of the instruction at `offset` |
| `inst_matches(start, end, instr, target)` | Scans `self.insts` for all occurrences of an opcode in a range |
| `op_range(start, end)` | Yields valid opcode offsets in a byte range, skipping argument bytes |
| `ingest(co)` | Abstract; must be implemented by subclasses |

The `opc` attribute holds the version-specific opcode module loaded from `xdis` (e.g. `xdis.opcodes.opcode_37`). All opcode comparisons go through `self.opc`.

Sources: [decompyle3/scanner.py:83-531]()

---

## `Scanner37Base`: Core Ingestion Logic

`Scanner37Base` in [decompyle3/scanners/scanner37base.py:50-]() is the central implementation. Its `__init__` classifies opcodes into frozen sets used during ingestion:

| Attribute | Type | Purpose |
|---|---|---|
| `statement_opcodes` | `frozenset` | Opcodes that begin a statement; used by `build_statement_indices()` |
| `designator_ops` | `frozenset` | Store/unpack ops; used to exclude FOR_ITER targets from statement set |
| `varargs_ops` | `frozenset` | Ops with variable argument counts (BUILD_LIST, CALL_METHOD, etc.) |
| `pop_jump_tf` | `frozenset` | `{PJIF, PJIT}` — conditional pop-and-jumps |
| `pop_jump_if_pop` | `frozenset` | Both directional jump-if-false/true ops |
| `setup_ops` | `frozenset` | SETUP_* ops that create block structures |
| `jump_if_pop` | `frozenset` | `JUMP_IF_FALSE_OR_POP`, `JUMP_IF_TRUE_OR_POP` |
| `MAKE_FUNCTION_FLAGS` | `tuple` | `("default", "keyword-only", "annotation", "closure")` |

For Python 3.8+, two synthetic opcodes are injected into `self.opc` at init time because they were removed from the real bytecode but are still used as token kinds to help parsing ([decompyle3/scanners/scanner37base.py:85-87]()):

```
self.opc.BREAK_LOOP = 80
self.opc.CONTINUE_LOOP = 119
```

### The `ingest()` Method

[decompyle3/scanners/scanner37base.py:268-691]() is the primary entry point. Its overall flow:

**Scanner37Base.ingest() data flow**

```mermaid
flowchart TD
    A["co (code object)"]
    B["build_instructions(co)\nproduces self.insts, self.lines"]
    C["scan for assert patterns\n(load_asserts set)"]
    D["resolve JUMP_FORWARD-to-extended-jump chains"]
    E["find_jump_targets()\nreturns jump_targets dict"]
    F["main loop over self.insts"]
    G["emit COME_FROM tokens\nfor each jump target"]
    H["classify instruction\n(rename opname, compute pattr)"]
    I["tokens_append(j, Token(...))"]
    J["return tokens, customize"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> F
    F --> J
```

Sources: [decompyle3/scanners/scanner37base.py:268-691]()

---

## Token Transformations Performed by `ingest()`

The following table documents the specific opname renamings and token modifications that happen inside the `ingest()` main loop:

| Original opname | Condition | Resulting `kind` |
|---|---|---|
| `LOAD_CONST` | `argval` is a code object, `co_name == "<lambda>"` | `LOAD_LAMBDA` |
| `LOAD_CONST` | `co_name == "<genexpr>"` | `LOAD_GENEXPR` |
| `LOAD_CONST` | `co_name == "<dictcomp>"` | `LOAD_DICTCOMP` |
| `LOAD_CONST` | `co_name == "<setcomp>"` | `LOAD_SETCOMP` |
| `LOAD_CONST` | `co_name == "<listcomp>"` | `LOAD_LISTCOMP` |
| `LOAD_CONST` | any other code object | `LOAD_CODE` |
| `LOAD_CONST` | `argval` is a `str` | `LOAD_STR` |
| `IMPORT_NAME` | `argval` contains `"."` | `IMPORT_NAME_ATTR` |
| `LOAD_FAST` | `argval == ".0"` | `LOAD_ARG` (comprehension parameter) |
| `MAKE_FUNCTION` / `MAKE_CLOSURE` | flags == 8 | `MAKE_FUNCTION_CLOSURE` |
| `MAKE_FUNCTION` / `MAKE_CLOSURE` | flags == 9 | `MAKE_FUNCTION_CLOSURE_POS` |
| `MAKE_FUNCTION` / `MAKE_CLOSURE` | other flags `f` | `MAKE_FUNCTION_{f}` |
| ops in `varargs_ops` | `pos_args == n` | `{OPNAME}_{n}` |
| `JUMP_ABSOLUTE` | backward, is a loop back | `JUMP_LOOP` |
| `JUMP_ABSOLUTE` | backward, is a continue | `CONTINUE` |
| `JUMP_ABSOLUTE` | backward, is a break | `BREAK_LOOP` |
| `JUMP_ABSOLUTE` | forward | `JUMP_FORWARD` |
| `POP_JUMP_IF_*` | not a forward jump | `{OPNAME}_LOOP` |
| `LOAD_GLOBAL` | offset in `load_asserts` set | `LOAD_ASSERT` |
| `EXTENDED_ARG` | followed by non-`MAKE_FUNCTION` | skipped entirely |
| `UNPACK_EX` | any | `UNPACK_EX_{before}+{after}` |

Additionally, `MAKE_FUNCTION`/`MAKE_CLOSURE` tokens get a structured `attr` — a 4-element list of flag bits for `[default, keyword-only, annotation, closure]`.

Sources: [decompyle3/scanners/scanner37base.py:454-680]()

---

## `COME_FROM` Token Injection

A central innovation of the scanner is synthetic `COME_FROM` tokens. Before emitting any token for an instruction, the scanner checks whether that instruction's offset is a jump *target*. If so, it emits one `COME_FROM` token for each source offset that jumps here.

The `COME_FROM` token's `kind` is specialized based on what kind of block created the jump:

| Jump source opname | `COME_FROM` kind |
|---|---|
| `SETUP_LOOP` | `COME_FROM_LOOP` |
| `SETUP_EXCEPT` | `COME_FROM_EXCEPT` |
| `SETUP_FINALLY` | `COME_FROM_FINALLY` |
| `SETUP_WITH` | `COME_FROM_WITH` |
| offset in `except_targets` | `COME_FROM_EXCEPT_CLAUSE` |
| all others | `COME_FROM` |

Multiple `COME_FROM` tokens may precede a single instruction. They are sorted in *descending* jump-source-offset order so that the outermost block's `COME_FROM` appears last — this ensures grammar rules for outer loops match before inner-loop rules.

The `offset` of a `COME_FROM` token is formatted as `"{target_offset}_{jump_index}"`, making it unique and ordered. The parser uses these tokens to infer the structure of `if/else`, `while`, `for`, and `try` blocks.

Sources: [decompyle3/scanners/scanner37base.py:411-448]()

---

## Constant Collection Optimization

`Scanner37Base.bound_collection_from_tokens()` ([decompyle3/scanners/scanner37base.py:190-266]()) handles `BUILD_LIST`, `BUILD_SET`, and `BUILD_CONST_KEY_MAP` when all preceding arguments are simple loads (`LOAD_CONST`, `LOAD_FAST`, `LOAD_GLOBAL`, etc.).

For collections of 5 or more such uniform elements, it replaces the original `LOAD_*` tokens with:

1. A `COLLECTION_START` token marking the beginning
2. `ADD_VALUE` tokens replacing each original `LOAD_*`
3. A `BUILD_CONST_LIST` / `BUILD_CONST_SET` / `BUILD_CONST_DICT` terminator

This allows the parser to match these patterns with simpler grammar rules.

Sources: [decompyle3/scanners/scanner37base.py:190-266]()

---

## The `customize` Dict

The `customize` dict returned by `ingest()` tells the parser which variable-count grammar rules to generate. Its keys are token kind strings; its values are integer counts (or 0 for boolean presence).

Populated by:
- `customize["PyPy"] = 0` when running on PyPy.
- `customize["JUMP_IF_NOT_DEBUG"] = 0` for PyPy's debug opcode.
- Other entries are added by the parser's `customize_grammar_rules` methods when it encounters tokens from `customize` during rule setup.

The scanner itself adds relatively few entries directly; the parser's `customize_grammar_rules` pass reads the token list and uses `customize` to know which `CALL_FUNCTION_n` or `MAKE_FUNCTION_n` rules to activate.

Sources: [decompyle3/scanners/scanner37base.py:314-317](), [decompyle3/scanners/scanner37base.py:533-537]()

---

## Version-Specific Subclasses

### `Scanner37`

[decompyle3/scanners/scanner37.py:36-123]() adds a post-processing pass over the token list produced by `Scanner37Base.ingest()`. It:

- Calls `bound_collection_from_tokens()` for `BUILD_LIST`, `BUILD_SET`, and `BUILD_CONST_KEY_MAP`.
- Renames `CALL_FUNCTION_EX` with a keyword-argument flag to `CALL_FUNCTION_EX_KW`.
- Renames `BUILD_STRING` to `BUILD_STRING_{n}`.
- Renames `CALL_FUNCTION_KW` to `CALL_FUNCTION_KW_{n}`.
- Renames `FORMAT_VALUE` with the attribute bit set to `FORMAT_VALUE_ATTR`.
- Renames `BUILD_MAP_UNPACK_WITH_CALL` and `BUILD_TUPLE_UNPACK_WITH_CALL` with their argument counts.

### `Scanner38`

[decompyle3/scanners/scanner38.py:38-178]() adds a second post-processing pass over the tokens produced by `Scanner37Base.ingest()` (via `Scanner37`). Python 3.8 removed `BREAK_LOOP` and `CONTINUE_LOOP` opcodes; this pass re-introduces them as token kinds by:

1. Building `jump_back_targets` — a dict mapping loop-start offsets to loop-end offsets by scanning `JUMP_LOOP` tokens.
2. Iterating over tokens and reclassifying `JUMP_FORWARD` and `JUMP_ABSOLUTE` tokens that escape a loop boundary as `BREAK_LOOP`.

The heuristics distinguish a break from a continue by examining adjacent instructions and whether the jump exits the tracked loop range.

### `Scanner39`

[decompyle3/scanners/scanner39.py:33-38]() is a stub that inherits `Scanner38` unchanged, initializing with `(3, 9)`. It exists to support version dispatch, but Python 3.9 is not formally supported by the project.

Sources: [decompyle3/scanners/scanner37.py:36-108](), [decompyle3/scanners/scanner38.py:38-178](), [decompyle3/scanners/scanner39.py:33-38]()

---

## Control Flow Analysis

`Scanner37Base.find_jump_targets()` ([decompyle3/scanners/scanner37base.py:693-754]()) and `detect_control_flow()` ([decompyle3/scanners/scanner37base.py:846-]()) analyze the raw instruction stream to:

- Identify all bytecode offsets that are jump targets.
- Detect loop structures (`SETUP_LOOP`, `FOR_ITER`, `WHILE`) and record them in `self.structs`.
- Record `self.fixed_jumps` — overrides for nominal jump targets.
- Populate `self.except_targets` — offsets that are except-clause entry points.
- Populate `self.ignore_if` — conditional jump offsets that are part of loop structures, not standalone `if` statements.

The output of `find_jump_targets()` — a dict of `{target_offset: [source_offsets]}` — drives the `COME_FROM` injection step in `ingest()`.

Sources: [decompyle3/scanners/scanner37base.py:693-754](), [decompyle3/scanners/scanner37base.py:756-844](), [decompyle3/scanners/scanner37base.py:846-]()

---

## Summary: Data Flow Through the Scanner

**Data flow showing code entities involved in scanner processing**

```mermaid
flowchart LR
    co["co\n(Python code object)"]

    subgraph "decompyle3/scanner.py"
        get_scanner["get_scanner(version,\npython_implementation)"]
        Code_class["Code.__init__(co, scanner)"]
    end

    subgraph "xdis"
        Bytecode_cls["xdis.Bytecode(co, opc)"]
        load_module_fn["xdis.load_module()"]
    end

    subgraph "decompyle3/scanners/scanner37base.py"
        build_instructions["Scanner.build_instructions(co)"]
        find_jump_targets["Scanner37Base.find_jump_targets()"]
        ingest_37base["Scanner37Base.ingest(co)"]
    end

    subgraph "decompyle3/scanners/scanner37.py"
        ingest_37["Scanner37.ingest(co)"]
    end

    subgraph "decompyle3/scanners/scanner38.py"
        ingest_38["Scanner38.ingest(co)"]
    end

    subgraph "decompyle3/scanners/tok.py"
        Token_cls["Token(opname, attr, pattr, offset, ...)"]
    end

    tokens["tokens: list[Token]"]
    customize["customize: dict[str, int]"]

    load_module_fn --> co
    co --> get_scanner
    get_scanner --> ingest_37base
    get_scanner --> ingest_37
    get_scanner --> ingest_38
    co --> build_instructions
    build_instructions --> Bytecode_cls
    build_instructions --> find_jump_targets
    find_jump_targets --> ingest_37base
    ingest_37base --> Token_cls
    ingest_37base --> ingest_37
    ingest_37 --> ingest_38
    Token_cls --> tokens
    ingest_38 --> tokens
    ingest_38 --> customize
    Code_class --> tokens
    Code_class --> customize
```

Sources: [decompyle3/scanner.py:64-81](), [decompyle3/scanner.py:533-585](), [decompyle3/scanners/scanner37base.py:268-691](), [decompyle3/scanners/scanner37.py:44-108](), [decompyle3/scanners/scanner38.py:46-178](), [decompyle3/scanners/tok.py:48-116]()

---

