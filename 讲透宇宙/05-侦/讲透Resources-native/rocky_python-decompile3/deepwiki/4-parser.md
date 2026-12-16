<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 4 Parser · fetched 2026-11-16 -->

# Parser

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
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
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
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

This page documents the grammar-based parsing subsystem of `python-decompile3`: how an Earley parser turns a flat token stream from the scanner into a hierarchical `SyntaxTree`. It covers the role of `spark-parser`, the `PythonBaseParser` rule management API, the interaction between static grammar methods (`p_*`) and dynamic per-opcode rule generation (`customize_grammar_rules*`), the parser selection mechanism (`get_python_parser`), and the `SyntaxTree` data structure that is the output.

For version-specific detail on the Python 3.7 parser class hierarchy, see [Python 3.7 Parser](#4.1). For Python 3.8, see [Python 3.8 Parser](#4.2). For the reduce-check validation hooks that run during parsing, see [Reduce Checks](#4.3). For what happens after parsing — tree transformation and source emission — see the [Semantic Layer](#5).

---

## Position in the Pipeline

The parser is the second phase of the three-phase decompilation pipeline.

**Data flow through the parse phase:**

```mermaid
flowchart LR
    TOK["Token list\n(from Scanner)"]
    CUST["customize dict\n(from Scanner)"]
    SEL["get_python_parser()\nparsers/main.py"]
    P["Python37Parser /\nPython38Parser"]
    CG["customize_grammar_rules*\n(dynamic rule addition)"]
    PG["p_* methods\n(static grammar rules)"]
    PARSE["spark-parser\nEarley engine"]
    AST["SyntaxTree\ntreenode.py"]

    TOK --> SEL
    SEL --> P
    P --> PG
    P --> CG
    CUST --> CG
    TOK --> PARSE
    PG --> PARSE
    CG --> PARSE
    PARSE --> AST
```

Sources: [decompyle3/parsers/main.py](), [decompyle3/parsers/parse_heads.py](), [decompyle3/parsers/p37/full.py](), [decompyle3/parsers/p37/base.py]()

---

## spark-parser and the Earley Engine

The parser depends on the `spark-parser` library, which implements an Earley parsing algorithm. Earley parsers can handle any context-free grammar, including ambiguous ones — a property important here because bytecode patterns are often structurally ambiguous without additional semantic constraints.

`spark-parser` exposes two key classes that are used directly:

| `spark-parser` class | How it is used here |
|---|---|
| `GenericParser` | Inherited by `PythonBaseParser`; provides `parse()`, `addRule()` |
| `GenericASTTraversal` | Inherited by `SourceWalker` and `TreeTransform` in the semantic phase |

Grammar rules are registered as BNF-style strings of the form:

```
lhs_nonterminal ::= rhs_symbol1 rhs_symbol2 ...
```

Terminal symbols in these rules are the *kind* strings of `Token` objects produced by the scanner (e.g., `LOAD_FAST`, `CALL_FUNCTION_1`, `COME_FROM`).

Sources: [decompyle3/parsers/parse_heads.py](), [decompyle3/parsers/p37/base.py:1-55]()

---

## PythonBaseParser

`PythonBaseParser`, defined in [decompyle3/parsers/parse_heads.py](), is the root class for all version-specific parser classes. It wraps the spark-parser `GenericParser` and provides a rule management API used throughout the hierarchy.

### Key methods

| Method | Purpose |
|---|---|
| `addRule(rule_str, func)` | Add one or more grammar productions (inherited from spark) |
| `add_unique_rule(rule, opname, attr, customize)` | Add a rule only if it has not been added before; tracks additions in `self.added_rules` |
| `add_unique_doc_rules(rules_str, customize)` | Parse a docstring containing multiple rules, add each uniquely |
| `check_sets()` | Validate grammar: reports unused LHS symbols, duplicate RHS, and right-recursive rules |
| `customize_grammar_rules(tokens, customize)` | Abstract hook; overridden by each version-specific subclass |

The `nop_func` singleton (defined in `parse_heads.py`) is passed as the semantic action for most rules — the actual meaning of each rule is handled in the semantic phase, not during parsing.

`PythonParserLambda`, also in `parse_heads.py`, is a sibling base class with `start_symbol = "lambda_start"`. Lambda-mode parsers inherit from both this class and the version-specific lambda grammar class.

Sources: [decompyle3/parsers/parse_heads.py]()

---

## Grammar Rule Definition

Rules enter the parser through two distinct mechanisms that are composed at parse time.

### Static rules: `p_*` methods

Each `p_*` method on a parser class has a docstring containing one or more grammar productions. `spark-parser` scans all methods matching `p_` on the class and registers their docstring content as rules. This happens during `__init__` before any token stream is seen.

Example from `Python37Parser.p_stmt`:

```
pass         ::=
stmts        ::= stmt+
stmt         ::= ifstmt
stmt         ::= whilestmt
stmt         ::= for
stmt         ::= try_except
```

These define the structural skeleton of Python statements that applies regardless of which specific opcodes appear in any particular code object.

Static rule methods in `Python37Parser` include:

| Method | Content |
|---|---|
| `p_start37` | Top-level `stmts` rule |
| `p_stmt` | Statements, suites, returns |
| `p_stmt_loop` | Loop-specific `c_stmt` / `c_stmts` rules |
| `p_for_loop` | `for`, `forelsestmt`, `for_block` |
| `p_whilestmt` | `while1stmt`, `whilestmt`, `whileelsestmt` |
| `p_function_def` | `mkfunc`, `function_def`, decorators |
| `p_assign` | `assign`, `assign2`, `assign3` |
| `p_import37` | Import variants for 3.7 |
| `p_37_async` | `async_for_stmt*`, `async_forelse_stmt` |
| `p_grammar` | Miscellaneous terminal rules, break/continue, kwarg, classdef |

Sources: [decompyle3/parsers/p37/full.py:24-600](), [decompyle3/parsers/p37/lambda_expr.py:25-300]()

### Dynamic rules: `customize_grammar_rules*`

Static rules cannot know in advance which opcodes appear in a given code object. For example, `CALL_FUNCTION_3` and `CALL_FUNCTION_7` each need a distinct grammar production. The `customize_grammar_rules*` methods address this by iterating the token stream *before* parsing and adding rules based on which opcodes are present.

The main entry point is `Python37BaseParser.customize_grammar_rules37()` in [decompyle3/parsers/p37/base.py:130-]() . Its structure:

1. Builds `self.seen_ops` — a frozenset of all opname strings in the token stream.
2. Loops over tokens; skips any opname whose base prefix is not in `customize_instruction_basenames`.
3. For each relevant opname, calls `self.add_unique_rule(...)` or `self.addRule(...)` with a rule string that includes the specific opname as a terminal.

Example: when `MAKE_FUNCTION` is encountered, a rule like

```
mkfunc ::= kwargs LOAD_CODE LOAD_STR MAKE_FUNCTION_3
```

is generated — the `_3` suffix encodes the number of default arguments.

Similarly, `CALL_FUNCTION_n` tokens trigger rules of the form:

```
call ::= expr CALL_FUNCTION_4
```

The `customize` dictionary (produced by the scanner) passes information like PyPy-specific opcodes. When `"PyPy"` is a key in `customize`, PyPy-specific rules such as `assign2_pypy` and `assign3_pypy` are added.

Sources: [decompyle3/parsers/p37/base.py:130-550](), [decompyle3/parsers/p37/lambda_custom.py:28-200]()

### How the two mechanisms interact

```mermaid
sequenceDiagram
    participant Init as "Python37Parser.__init__"
    participant Spark as "GenericParser (spark)"
    participant Scan as "Scanner tokens + customize"
    participant Custom as "customize_grammar_rules37()"

    Init->>Spark: "register all p_* docstring rules"
    Scan-->>Custom: "tokens list + customize dict"
    Custom->>Spark: "add_unique_rule() per opcode seen"
    Spark->>Spark: "build Earley parse tables"
    Spark-->>Init: "parser ready"
```

Sources: [decompyle3/parsers/p37/base.py:49-130](), [decompyle3/parsers/p37/full.py:24-30]()

---

## Parser Selection: `get_python_parser`

`get_python_parser()` in [decompyle3/parsers/main.py]() is the factory that selects the correct parser class.

**Signature:**
```python
get_python_parser(version, debug_parser, compile_mode, python_implementation)
```

**Selection logic:**

| Condition | Returned parser class |
|---|---|
| `version == (3, 7)`, `compile_mode == "exec"` | `Python37Parser` |
| `version == (3, 7)`, `compile_mode == "lambda"` | `Python37LambdaParser` |
| `version == (3, 8)`, `compile_mode == "exec"` | `Python38Parser` |
| `version == (3, 8)`, `compile_mode == "lambda"` | `Python38LambdaParser` |
| PyPy 3.8 | `Python38PyPyParser` |

`SourceWalker` calls `get_python_parser` twice in [decompyle3/semantics/pysource.py:248-253](): once at startup for the main parser (`self.p`), and again lazily for lambda expressions (`self.p_lambda`) when first needed.

The `compile_mode` parameter controls the start symbol:
- `"exec"` → `start_symbol = "stmts"`
- `"lambda"` → `start_symbol = "lambda_start"`

Sources: [decompyle3/parsers/main.py](), [decompyle3/semantics/pysource.py:248-256]()

---

## Parser Class Hierarchy

**Parser class inheritance (annotated with file paths):**

```mermaid
classDiagram
    class PythonBaseParser {
        "parse_heads.py"
        +addRule()
        +add_unique_rule()
        +check_sets()
        +customize_grammar_rules()
    }
    class PythonParserLambda {
        "parse_heads.py"
        +start_symbol = lambda_start
    }
    class Python37BaseParser {
        "p37/base.py"
        +customize_grammar_rules37()
        +add_make_function_rule()
        +custom_build_class_rule()
        +check_reduce dict
    }
    class Python37LambdaCustom {
        "p37/lambda_custom.py"
        +customize_grammar_rules_lambda37()
    }
    class Python37LambdaParser {
        "p37/lambda_expr.py"
        +p_lambda()
        +p_and_or_not()
        +p_come_froms()
        +p_jump()
        +p_37chained()
    }
    class Python37Parser {
        "p37/full.py"
        +start_symbol = stmts
        +p_stmt()
        +p_for_loop()
        +p_whilestmt()
        +p_import37()
        +p_37_async()
    }
    class Python38BaseParser {
        "p38/base.py"
        +customize_grammar_rules38()
        +reduce_check_table
    }
    class Python38LambdaCustom {
        "p38/lambda_custom.py"
        +customize_grammar_rules_lambda38()
    }
    class Python38FullCustom {
        "p38/full_custom.py"
        +remove_rules_38()
    }
    class Python38Parser {
        "p38/full.py"
        +p_38_full_if_ifelse()
        +p_38_full_walrus()
    }

    PythonBaseParser <|-- Python37BaseParser
    PythonParserLambda <|-- Python37LambdaParser
    Python37BaseParser <|-- Python37LambdaCustom
    Python37LambdaCustom <|-- Python37LambdaParser
    Python37LambdaParser <|-- Python37Parser
    Python37BaseParser <|-- Python38BaseParser
    Python38BaseParser <|-- Python38LambdaCustom
    Python38LambdaCustom <|-- Python38FullCustom
    Python38FullCustom <|-- Python38Parser
    Python37Parser <|-- Python38Parser
```

Sources: [decompyle3/parsers/parse_heads.py](), [decompyle3/parsers/p37/base.py:49-55](), [decompyle3/parsers/p37/lambda_custom.py:23-27](), [decompyle3/parsers/p37/lambda_expr.py:25-38](), [decompyle3/parsers/p37/full.py:24-27](), [decompyle3/parsers/p38/lambda_custom.py:24-36](), [decompyle3/parsers/p38/full_custom.py:35-50]()

---

## The `SyntaxTree` Output

The parser returns a `SyntaxTree` instance (defined in [decompyle3/parsers/treenode.py]()). This is a tree node class that holds:

- `kind` — the nonterminal name (e.g., `"ifstmt"`, `"assign"`, `"expr"`)
- Children — either other `SyntaxTree` nodes or `Token` leaf nodes
- `transformed_by` — optionally set by `TreeTransform` to track which transformation method modified the node

The `SyntaxTree` class is passed as the `AST` class argument to `spark-parser`'s `GenericParser`, which instantiates it for each reduction.

### From tokens to tree: a simple example

For a simple assignment `x = 1`, the token stream would include roughly:

```
LOAD_CONST    (1)
STORE_FAST    (x)
```

After parsing, the resulting tree looks like:

```
assign
  expr
    LOAD_CONST  pattr=1
  store
    STORE_FAST  pattr='x'
```

The `assign` nonterminal is defined by the static rule:
```
assign ::= expr store
```

Sources: [decompyle3/parsers/treenode.py](), [decompyle3/parsers/p37/full.py:244-255]()

---

## The `check_reduce` Mechanism

During Earley parsing, before accepting a reduction, spark-parser calls a validation hook if one is registered. `PythonBaseParser` maintains a `check_reduce` dictionary mapping nonterminal names to validator functions. These functions return `True` to reject a candidate reduction (making it invalid) or `False` to accept it.

The validators are imported from the `decompyle3/parsers/reduce_check/` package and registered in `Python37BaseParser.__init__` and `customize_grammar_rules37`. For example:

```python
self.check_reduce["ifstmt"] = ifstmt
self.check_reduce["ifelsestmt"] = ifelsestmt
self.check_reduce["iflaststmt"] = iflaststmt
```

Each validator function receives `(self, lhs, n, rule, tree, tokens, first, last)` and uses bytecode offset information to determine whether the candidate reduction corresponds to a valid structural pattern.

This mechanism is documented in detail in [Reduce Checks](#4.3).

Sources: [decompyle3/parsers/p37/base.py:24-45](), [decompyle3/parsers/reduce_check/ifstmt.py](), [decompyle3/parsers/reduce_check/ifelsestmt.py](), [decompyle3/parsers/reduce_check/iflaststmt.py]()

---

## Grammar Testing

The `pytest/test_grammar.py` file contains two tests that directly exercise the parser grammar:

| Test | What it checks |
|---|---|
| `test_grammar()` | Calls `p.check_sets()` and asserts expected sets of unreachable LHS nonterminals, unused RHS symbols, and right-recursive rules |
| `test_dup_rule()` | Calls `python_parser()` on a live code frame with `dups: True` to detect duplicate grammar productions |

`get_python_parser` and `python_parser` are imported directly from `decompyle3.parsers.main` in the test.

Sources: [pytest/test_grammar.py:1-113]()

---

