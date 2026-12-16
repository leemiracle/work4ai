<!-- source: DeepWiki mcp.deepwiki.com · repo sibears/HRAST · page 4 Writing Patterns and Rewrites · fetched 2026-11-16 -->

# Writing Patterns and Rewrites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast_helper.py](ast_helper.py)
- [ready_patterns.py](ready_patterns.py)

</details>



This section covers the process of authoring new rules within HRAST, focusing on declarative `PATTERNS` tuples, Python replacer callbacks, and programmatically building new Hex-Rays ctree nodes.

## Overview of Pattern Authoring

Authoring rules in HRAST combines string-based pattern definitions with Python logic. A pattern rule consists of:
1. A declarative pattern specification (such as `strlen_global` or `global_struct_fields_sub`) that matches specific `cinsn_t` or `cexpr_t` structures.
2. A replacer callback function (such as `replacer_strlen_global` or `rename_struct_field_as_func_name`) that inspects matched variables or expressions via `MatchContext` and modifies or swaps out the instruction.
3. Helper functions from `ast_helper.py` that construct replacement `cexpr_t` and `cinsn_t` nodes.

```mermaid
graph TD
    sub:NaturalLanguageSpace["Natural Language Space"]
    code:CodeEntitySpace["Code Entity Space"]

    sub:NaturalLanguageSpace -->|"Declares String Pattern"| code:CodeEntitySpace
    sub:NaturalLanguageSpace -->|"Defines Replacer Logic"| code:CodeEntitySpace

    sub:NaturalLanguageSpace: "Rule Authoring Concept" --> code:CodeEntitySpace: "ready_patterns.py"
    code:CodeEntitySpace: "ready_patterns.py" -->|"Uses Patterns API"| code:CodeEntitySpace: "Patterns package"
    code:CodeEntitySpace: "ready_patterns.py" -->|"Invokes Callbacks"| code:CodeEntitySpace: "replacer_strlen_global"
    code:CodeEntitySpace: "replacer_strlen_global" -->|"Calls Factories"| code:CodeEntitySpace: "ast_helper.py"

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `ready_patterns.py:11-50`, `ast_helper.py:1-131`

---

## 4.1 Built-in Patterns (`ready_patterns.py`)

The `ready_patterns.py` module contains a catalog of shipped rewrite rules and test cases. These examples demonstrate how to match complicated idioms (like inlined string length loops, `GetProcAddress` resolutions, global structure field renaming, and nested union type switching) and replace them with cleaner representations or annotations.

For complete details on the rule catalog, see [Built-in Patterns (ready_patterns.py)](#4.1).

Sources: `ready_patterns.py:1-208`

---

## 4.2 ctree Construction Helpers (`ast_helper.py`)

When a pattern matches, the replacer callback frequently needs to build custom expressions and instructions to replace the original nodes. The `ast_helper.py` module provides factory functions such as `make_call_expr`, `make_helper_expr`, `make_number_expr`, `make_cexpr_insn`, and `make_cblock_insn` to simplify ctree generation. It also handles node ownership flags like `thisown` and user-comment attachments.

```mermaid
graph TD
    sub:NaturalLanguageSpace["Pattern Replacement Action"]
    code:CodeEntitySpace["Code Entity Space"]

    sub:NaturalLanguageSpace -->|"Builds New Expression"| code:CodeEntitySpace

    code:CodeEntitySpace: "replacer_strlen_global" -->|"Calls Factory"| code:CodeEntitySpace: "ast_helper.py:make_obj_expr"
    code:CodeEntitySpace: "replacer_strlen_global" -->|"Calls Factory"| code:CodeEntitySpace: "ast_helper.py:make_var_expr"
    code:CodeEntitySpace: "ast_helper.py:make_cexpr_insn" -->|"Produces cinsn_t"| code:CodeEntitySpace: "ida_hexrays.cinsn_t"

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `ast_helper.py:1-131`, `ready_patterns.py:34-50`

For complete details on construction helpers, see [ctree Construction Helpers (ast_helper.py)](#4.2).

Sources: `ast_helper.py:1-131`

---

## 4.3 Debugging and Dumping

Mutating the Hex-Rays ctree can be error-prone. Incorrect pointer handling, mismatched types, or invalid tree structures can trigger internal Hex-Rays errors such as `interr 50680` or assertions in `cverify.cpp`. HRAST provides debugging utilities in `dumper.py` and verbose tracing mechanisms to assist rule authors in diagnosing mismatch reasons and ctree structural issues.

For complete details on troubleshooting and dumping, see [Debugging and Dumping](#4.3).

Sources: `ready_patterns.py:1-208`, `ast_helper.py:1-131`

---

