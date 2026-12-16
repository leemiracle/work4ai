<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 5 Semantic Layer · fetched 2026-11-16 -->

# Semantic Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

The semantic layer is the third and final phase of decompilation. It receives a structurally simplified `SyntaxTree` — produced by parsing and then transforming bytecode tokens — and emits Python source text as a string.

This page describes how the four cooperating components of the semantic layer work together:

- **`TABLE_DIRECT`** / **`TABLE_R`**: static dictionaries mapping nonterminal names to format strings
- **`SourceWalker`**: the central class that drives traversal and text emission
- **`NonterminalActions`**: a mixin providing `n_*` handler methods for constructs too complex for a format string
- **`ComprehensionMixin`**: a mixin for comprehension and generator expression handling
- **`TreeTransform`**: a structural preprocessing pass run inside `SourceWalker.build_ast()` before traversal begins

For how the `SyntaxTree` is produced from bytecode tokens, see [Parser](#4). For the tree simplification pass in detail, see [Tree Transformation](#5.4). For how `n_*` handler methods are structured and what they cover, see [Nonterminal Actions](#5.2).

---

## Component Map

The diagram below maps semantic-layer concepts to the actual source files and classes that implement them.

**SourceWalker class composition and ownership**

```mermaid
classDiagram
    class SourceWalker["SourceWalker\n(semantics/pysource.py)"] {
        +version: tuple
        +prec: int
        +indent: str
        +compile_mode: str
        +in_format_string: Optional[str]
        +treeTransform: TreeTransform
        +p: Python37Parser|Python38Parser
        +p_lambda: Optional[parser]
        +build_ast()
        +gen_source()
        +traverse()
        +template_engine()
        +default()
        +customize()
        +_get_mapping()
        +write()
        +println()
    }
    class GenericASTTraversal["GenericASTTraversal\n(spark_parser)"] {
        +preorder(node)
        +prune()
    }
    class NonterminalActions["NonterminalActions\n(semantics/n_actions.py)"] {
        +n_assign()
        +n_classdef()
        +n_return()
        +n_LOAD_CONST()
        +n_bin_op()
        +n_function_def()
        +n_build_slice2()
        +n_const_list()
    }
    class ComprehensionMixin["ComprehensionMixin\n(semantics/gencomp.py)"] {
        +closure_walk()
        +comprehension_walk()
        +comprehension_walk_newer()
        +n_set_comp()
        +n_genexpr()
        +n_list_comp()
    }
    class TreeTransform["TreeTransform\n(semantics/transform.py)"] {
        +transform()
        +preorder()
        +n_ifstmt()
        +n_mkfunc()
        +n_stmts()
        +n_ifelsestmt()
        +n_negated_testtrue()
        +strip_pseudo_ops()
    }
    class TABLE_DIRECT["TABLE_DIRECT\n(semantics/consts.py)"]
    class TABLE_R["TABLE_R\n(semantics/consts.py)"]

    GenericASTTraversal <|-- SourceWalker
    NonterminalActions <|-- SourceWalker
    ComprehensionMixin <|-- SourceWalker
    SourceWalker *-- TreeTransform : "treeTransform"
    SourceWalker ..> TABLE_DIRECT : "default() lookup"
    SourceWalker ..> TABLE_R : "default() lookup"
```

Sources: [decompyle3/semantics/pysource.py:196-311](), [decompyle3/semantics/n_actions.py:38-47](), [decompyle3/semantics/gencomp.py:33-43](), [decompyle3/semantics/transform.py:93-104]()

---

## TABLE_DIRECT: The Format Mapping

`TABLE_DIRECT` is the primary dispatch table. It is a `dict` defined in `decompyle3/semantics/consts.py` and maps nonterminal names (strings) to *format entries*. A format entry is a tuple whose first element is a format string and whose remaining elements are positional arguments — usually integer child indices or index-tuples.

**Selected entries from `TABLE_DIRECT`:**

| Key | Format Entry |
|---|---|
| `"break"` | `("%\|break\n",)` |
| `"assign"` | `("%\|%c = %p\n", -1, (0, ..., prec))` |
| `"for"` | `("%\|for %c in %c:\n%+%c%-\n\n", (3,"store"), (1,"expr"), (4,"for_block"))` |
| `"LOAD_FAST"` | `("%{pattr}",)` |
| `"BINARY_ADD"` | `("+",)` |
| `"if_exp"` | `("%p if %c else %c", (1,27), 0, 3)` |

### Format Specifiers

| Specifier | Argument(s) | Effect |
|---|---|---|
| `%c` | `int` or `(int, str)` | Recursively traverse child at that index |
| `%p` | `(int, int)` or `(int, str, int)` | Traverse child at index, set operator precedence |
| `%C` | `(int, int, str)` | Traverse a slice of children, separated by the given string |
| `%P` | `(int, int, str, int)` | Like `%C` but also sets operator precedence |
| `%D` | `(int, int, str)` | Like `%C` but skips empty (epsilon) children; for left-recursive lists |
| `%\|` | none | Emit current indentation |
| `%+` | none | Increase indentation level |
| `%-` | none | Decrease indentation level |
| `%,` | none | Emit `,` if the last `%C` produced only one item (for single-element tuples) |
| `%{EXPR}` | none | `eval(EXPR)` in context of the node's `__dict__` |
| `%[N]{EXPR}` | varies | `eval(EXPR)` in context of `node[N].__dict__` |
| `%%` | none | Literal `%` |

Sources: [decompyle3/semantics/pysource.py:82-130](), [decompyle3/semantics/consts.py:182-560]()

### TABLE_R

`TABLE_R` uses a *reversed* lookup: the dispatch key is taken from a **child** node (typically the last opcode token) rather than the current nonterminal itself. This is used for constructs like `STORE_ATTR` and `DELETE_ATTR`. At runtime, `SourceWalker.customize()` extends `TABLE_R` with dynamically generated entries for variable-argument opcodes such as `CALL_FUNCTION_3` or `CALL_METHOD_2`.

Sources: [decompyle3/semantics/consts.py:182-186](), [decompyle3/semantics/pysource.py:806-889]()

---

## SourceWalker

`SourceWalker` is defined in `decompyle3/semantics/pysource.py` and is the class that drives the entire semantic phase.

### Construction

`__init__` [decompyle3/semantics/pysource.py:205-311]() accepts the target Python `version`, an output `out` (IO-like), a `scanner` instance, and a `compile_mode`. It:

1. Calls `GenericASTTraversal.__init__`
2. Creates the grammar `parser` via `get_python_parser(version, ...)`
3. Creates a `TreeTransform` instance stored as `self.treeTransform`
4. Calls `customize_for_version(self, python_implementation, version)` — the entry point for all version-specific rule injection

### Key Instance State

| Attribute | Role |
|---|---|
| `version` | Python version tuple, e.g. `(3, 7)` |
| `prec` | Current operator precedence; controls parenthesisation |
| `indent` | Current indentation string |
| `treeTransform` | `TreeTransform` instance for pre-traversal simplification |
| `p` | Grammar parser for `exec`/`single` mode |
| `p_lambda` | Lazily initialized lambda-mode grammar parser |
| `in_format_string` | Set to a string name when inside an f-string; affects lambda rendering |
| `compile_mode` | `"exec"`, `"single"`, or `"lambda"` |
| `linestarts` | Offset→line-number map for source-line mapping |
| `hide_internal` | If `True`, suppress `__module__ = __name__` and `__qualname__` assignments |

### Key Methods

**`build_ast(tokens, customize, code, ...)`** [decompyle3/semantics/pysource.py:998-1060]()

Runs the grammar parser on a token list to get a raw `SyntaxTree`, validates it with `checker()`, then passes it through `self.treeTransform.transform()`. Returns the transformed tree. For lambda mode, uses a separate `p_lambda` parser instance.

**`gen_source(tree, name, customize, ...)`** [decompyle3/semantics/pysource.py:963-996]()

Entry point for source generation. Calls `self.customize(customize)` to register dynamic table entries, then calls `self.traverse(tree)` and writes the resulting text.

**`traverse(node, indent, is_lambda)`** [decompyle3/semantics/pysource.py:421-439]()

Pushes a new parameter frame (fresh `StringIO` output, indent level, lambda mode flag), calls `preorder()`, then returns the generated string. This enables recursive sub-generation for nested constructs such as class bodies and inner functions.

**`default(node)`** [decompyle3/semantics/pysource.py:793-804]()

Called when no `n_*` method matches the current node. Uses `_get_mapping()` to select `TABLE_DIRECT` or `TABLE_R`, looks up the node's kind, then calls `template_engine()`.

**`template_engine(entry, startnode)`** [decompyle3/semantics/pysource.py:616-791]()

Interprets a format entry tuple. Scans the format string for `%`-escape sequences and handles each one — emitting literal text, adjusting indentation, or recursively calling `preorder()` on child nodes.

**`customize(customize_dict)`** [decompyle3/semantics/pysource.py:806-889]()

Registers runtime `TABLE_R` entries for the specific opcode variants seen in the current code object. For example, seeing `CALL_FUNCTION_3` causes it to add `TABLE_R["CALL_FUNCTION_3"]`.

---

## Dispatch Precedence

When `preorder()` visits a node with kind `K`, it searches for a handler in this fixed order:

**Node dispatch order in SourceWalker**

```mermaid
flowchart TD
    A["preorder(node)\nkind = K"] --> B{"Method self.n_K\nexists?"}
    B -- "yes\n(NonterminalActions\nor customize_for_version*)" --> C["Call self.n_K(node)"]
    B -- "no" --> D["SourceWalker.default(node)"]
    D --> E["_get_mapping(node)\nreturns TABLE_DIRECT or TABLE_R"]
    E --> F{"K in table?"}
    F -- "yes" --> G["template_engine(table[K], node)\n→ write() output"]
    F -- "no" --> H["Walk children\nwithout custom formatting"]
    C --> I["prune() stops\nautomatic child descent"]
    G --> I
```

Sources: [decompyle3/semantics/pysource.py:411-413](), [decompyle3/semantics/pysource.py:793-804](), [decompyle3/semantics/n_actions.py:38-47]()

`n_*` methods call `self.prune()` at the end to prevent `GenericASTTraversal` from also descending into children after the handler has already processed them.

---

## Version Customization

The last line of `SourceWalker.__init__` calls `customize_for_version(self, python_implementation, version)` [decompyle3/semantics/pysource.py:310](). This is the entry point to a chain of functions that inject version-specific behavior.

**Customization call chain mapping to files**

```mermaid
flowchart TD
    INIT["SourceWalker.__init__\nsemantics/pysource.py:310"]
    CFV["customize_for_version()\nsemantics/customize.py"]
    CFV3["customize_for_version3()\nsemantics/customize3.py"]
    CFV37["customize_for_version37()\nsemantics/customize37.py"]
    CFV38["customize_for_version38()\nsemantics/customize38.py"]
    TD["TABLE_DIRECT\nsemantics/consts.py"]
    TR["TABLE_R\nsemantics/consts.py"]
    SW["SourceWalker instance\n(self.n_call, self.n_classdef36, ...)"]

    INIT --> CFV
    CFV --> CFV3
    CFV3 --> CFV37
    CFV37 -->|"version >= (3,8)"| CFV38

    CFV3 -->|"TABLE_DIRECT.update(...)" | TD
    CFV37 -->|"TABLE_DIRECT.update(...)\nTABLE_R.update(...)"| TD
    CFV37 -->|"TABLE_R.update(...)"| TR
    CFV38 -->|"TABLE_DIRECT.update(...)"| TD

    CFV37 -->|"self.n_call = n_call\nself.n_classdef36 = n_classdef36\nself.n_await_expr = ..."| SW
    CFV38 -->|"self.n_named_expr = ...\nself.n_except_as = ...\nself.n_try_except38 = ..."| SW
```

Sources: [decompyle3/semantics/pysource.py:310](), [decompyle3/semantics/customize3.py:28-73](), [decompyle3/semantics/customize37.py:48-421]()

### What Each Customization Function Does

Each function in the chain may do any combination of the following:

1. **Extend `TABLE_DIRECT`** with entries for nonterminals that only exist in that Python version (e.g., `"walrus_stmt"`, `"async_for_stmt37"`, `"ann_assign"`)
2. **Extend `TABLE_R`** for version-specific opcodes (e.g., `CALL_FUNCTION_EX` added in 3.7)
3. **Attach `n_*` methods directly onto `self`** as instance attributes. This is a dynamic method-attachment pattern used instead of subclassing. For example, `customize_for_version37` defines `n_call`, `n_classdef36`, `n_and_parts`, `n_or_parts` as local closure functions and assigns them to `self.n_call`, etc.
4. **Adjust `PRECEDENCE`** entries for version-specific nonterminals (e.g., `PRECEDENCE["call_ex"]`, `PRECEDENCE["formatted_value1"]`)

`customize_for_version3` also patches `n_tryfinallystmt` and `listcomp_closure3` as closures on the instance to handle Python-3-specific idioms.

Sources: [decompyle3/semantics/customize37.py:53-70](), [decompyle3/semantics/customize37.py:71-421](), [decompyle3/semantics/customize3.py:29-73]()

---

## Full Semantic-Layer Data Flow

**Data flow from token list to Python source text**

```mermaid
flowchart TD
    TOKENS["Token list + customize dict\n(output of Scanner)"]
    BUILD["SourceWalker.build_ast()\nsemantics/pysource.py"]
    PARSER["Python37Parser / Python38Parser\nparsers/p37/full.py, parsers/p38/full.py"]
    RAWTREE["Raw SyntaxTree\nparsers/treenode.py"]
    CHECK["checker()\nsemantics/check_ast.py"]
    TRANSFORM["TreeTransform.transform()\nsemantics/transform.py"]
    AST["Transformed SyntaxTree"]
    GENSRC["SourceWalker.gen_source()\nsemantics/pysource.py"]
    CUSTOMIZE_RT["SourceWalker.customize()\n(runtime TABLE_R extension)"]
    TRAVERSE["SourceWalker.traverse()"]
    PREORDER["GenericASTTraversal.preorder()\n(spark_parser)"]
    N_STAR["self.n_K(node)\n(NonterminalActions mixin\nor customize_for_version* closures)"]
    DEFAULT["SourceWalker.default()"]
    TABLE["TABLE_DIRECT / TABLE_R\nsemantics/consts.py"]
    TEMPLATE["SourceWalker.template_engine()"]
    WRITE["SourceWalker.write()\n(buffered pending_newlines)"]
    OUT["StringIO output\n→ Python source text"]

    TOKENS --> BUILD
    BUILD --> PARSER
    PARSER --> RAWTREE
    RAWTREE --> CHECK
    CHECK --> TRANSFORM
    TRANSFORM --> AST
    AST --> GENSRC
    GENSRC --> CUSTOMIZE_RT
    CUSTOMIZE_RT --> TRAVERSE
    TRAVERSE --> PREORDER
    PREORDER -->|"n_K found on self"| N_STAR
    PREORDER -->|"no n_K method"| DEFAULT
    DEFAULT --> TABLE
    TABLE --> TEMPLATE
    N_STAR --> WRITE
    TEMPLATE --> WRITE
    WRITE --> OUT
```

Sources: [decompyle3/semantics/pysource.py:963-1060](), [decompyle3/semantics/transform.py:93-143](), [decompyle3/semantics/consts.py:182-560]()

---

## NonterminalActions Overview

`NonterminalActions` in `decompyle3/semantics/n_actions.py` is a mixin whose methods take priority over `TABLE_DIRECT` lookups. All methods follow the `n_<nonterminal>` naming convention.

| Method | Nonterminal | Purpose |
|---|---|---|
| `n_assign` | `assign` | Suppresses Python 3.0–3.2 `__locals__` internal assignment |
| `n_bin_op` | `bin_op` | Manages operator precedence manually for binary expressions |
| `n_classdef` | `classdef` | Calls `build_class()` to recurse into the class body code object |
| `n_LOAD_CONST` | `LOAD_CONST` | Handles `None`, `True`, `False`, strings, ellipsis representation |
| `n_return` | `return` | Suppresses implicit `return None` at module top level |
| `n_build_slice2` / `n_build_slice3` | slice nodes | Emits `:` syntax with optional start/stop/step expressions |
| `n_const_list` | `const_list` | Pretty-prints constant dicts, lists, sets, and tuples |
| `n_function_def` | `function_def` | Dispatches to `make_function36` for closure and annotation reconstruction |

Handler methods must call `self.prune()` to prevent the default child-descent from also firing.

Sources: [decompyle3/semantics/n_actions.py:38-300]()

For a full description of all handlers and how closures and annotations are reconstructed, see [Nonterminal Actions](#5.2).

---

## ComprehensionMixin Overview

`ComprehensionMixin` in `decompyle3/semantics/gencomp.py` handles list, set, and dict comprehensions, and generator expressions. CPython compiles these as nested code objects (implicit inner functions), so the mixin must:

1. Extract the nested code object from the `SyntaxTree` node
2. Call `SourceWalker.build_ast()` recursively on it using a lambda-mode parser
3. Walk the resulting inner tree to emit only the comprehension body, filter clause, and iteration variable — not the surrounding function call scaffolding

Key methods:

| Method | Used for |
|---|---|
| `closure_walk(node, collection_index)` | Dict/set comprehensions using closures (Python 3.x) |
| `comprehension_walk(node, ...)` | List comprehensions and generator expressions |
| `comprehension_walk_newer(node, ...)` | Same, adapted for newer Python bytecode patterns |

Sources: [decompyle3/semantics/gencomp.py:33-128]()

For full detail, see [Comprehensions and Generator Expressions](#5.3).

---

## TreeTransform Integration

`SourceWalker` owns a `TreeTransform` instance created at [decompyle3/semantics/pysource.py:258-262]() and stored as `self.treeTransform`. It is invoked inside `build_ast()` after parsing and validation:

```python
transform_tree = self.treeTransform.transform(parse_tree, code, self.println)
```

`TreeTransform` is a standalone `GenericASTTraversal` subclass that runs as a distinct pass before `SourceWalker` begins its own traversal. It rewrites `ifstmt` nodes that match assertion patterns, resolves `if/elif/else` chains, normalizes `mkfunc` nodes to include docstrings, strips pseudo-opcodes like `_come_froms`, and performs other structural simplifications that make the subsequent source-generation traversal straightforward.

Sources: [decompyle3/semantics/pysource.py:258-262](), [decompyle3/semantics/pysource.py:1034-1040](), [decompyle3/semantics/transform.py:93-143]()

For a full description, see [Tree Transformation](#5.4).

---

