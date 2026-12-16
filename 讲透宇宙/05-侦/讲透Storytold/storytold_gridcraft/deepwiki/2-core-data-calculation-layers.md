<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 2 Core Data & Calculation Layers · fetched 2026-11-16 -->

# Core Data & Calculation Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/calc/src/eval.rs](crates/calc/src/eval.rs)
- [crates/calc/src/recalc.rs](crates/calc/src/recalc.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/examples/perf.rs](crates/engine/examples/perf.rs)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/draw.rs](crates/engine/src/cmd/draw.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/sheet.rs](crates/model/src/sheet.rs)
- [crates/ui-egui/src/panes.rs](crates/ui-egui/src/panes.rs)

</details>



This page provides an architectural overview of tiers L0 through L2 in the GridCraft workspace. These foundational layers implement core data primitives, number formatting, formula parsing, built-in function evaluation, the pure data workbook model, and the incremental calculation engine. 

For deep technical specifications, implementation details, and API references, consult the respective child pages:
- [Core Primitives & Number Formatting](#2.1)
- [Formula Language & Function Library](#2.2)
- [Workbook Model](#2.3)
- [Calculation Engine](#2.4)

---

## 2.1 Core Primitives & Number Formatting

The L0 tier establishes the foundational types used across the entire workspace, including cell coordinates, typed scalar and array values, error representations, and date/time serial systems. Built directly on top of these primitives, `crates/numfmt` implements Excel-compatible format code parsing and rendering to translate numeric values into localized display strings.

For detailed information on cell addressing, value enums, and formatting engines, see [Core Primitives & Number Formatting](#2.1).

### Natural Language to Code Entity Mapping: Primitives & Formatting

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Cell["Cell Address (e.g. A1)"]
        NL_Value["Cell Value / Type"]
        NL_Error["Calculation Error (#REF!)"]
        NL_Format["Excel Format Code ($#,##0.00)"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CE_Cell["gridcraft_core::CellRef [crates/core/src/address.rs]()"]
        CE_Value["gridcraft_core::Value [crates/core/src/value.rs]()"]
        CE_Error["gridcraft_core::CellError [crates/core/src/error.rs]()"]
        CE_Numfmt["gridcraft_numfmt [crates/numfmt/src/lib.rs]()"]
    end

    NL_Cell --> CE_Cell
    NL_Value --> CE_Value
    NL_Error --> CE_Error
    NL_Format --> CE_Numfmt
```
*Sources: [crates/model/src/lib.rs:1-28](), [crates/calc/src/eval.rs:1-1423]()*

---

## 2.2 Formula Language & Function Library

The formula subsystem (`crates/formula` and `crates/functions`) provides tokenization, recursive-descent parsing, AST generation, and reference adjustment for spreadsheet formulas. The companion function library implements hundreds of standard Excel functions spanning math, statistics, text manipulation, lookups, financial modeling, dynamic arrays, and `LAMBDA` expressions.

For details on lexing, AST structures, reference translation, and function categories, see [Formula Language & Function Library](#2.2).

### Natural Language to Code Entity Mapping: Formulas & Functions

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Expr["Formula String (=SUM(A1:A10))"]
        NL_AST["Abstract Syntax Tree"]
        NL_Func["Built-in Functions (XLOOKUP, SUM)"]
        NL_Lambda["Lambda Expressions & Closures"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CE_Expr["gridcraft_formula::Expr [crates/formula/src/ast.rs]()"]
        CE_Parser["gridcraft_formula::parser [crates/formula/src/parser.rs]()"]
        CE_Registry["gridcraft_functions registry [crates/functions/src/lib.rs]()"]
        CE_Lambda["gridcraft_calc::Lambda [crates/calc/src/eval.rs]()"]
    end

    NL_Expr --> CE_Expr
    NL_AST --> CE_Parser
    NL_Func --> CE_Registry
    NL_Lambda --> CE_Lambda
```
*Sources: [crates/calc/src/eval.rs:1-1423](), [crates/calc/src/recalc.rs:1-604]()*

---

## 2.3 Workbook Model

The workbook model (`crates/model`) represents spreadsheets as pure data structures without execution or UI logic. A `Workbook` contains one or more `Sheet` structures, which maintain cell stores, row and column metadata, geometry information via `LineIndex` prefix sums, copy-on-write cell management (`CellStore`), interned styles, tables, conditional formats, shapes, and features flags.

For information on sheet layout, geometry indexing, serialization, and styling tables, see [Workbook Model](#2.3).

*Sources: [crates/model/src/lib.rs:1-28](), [crates/model/src/sheet.rs:1-193]*

---

## 2.4 Calculation Engine

The calculation engine (`crates/calc`) manages a directional dependency graph (`Graph`), tracks dirty cell sets across edits, performs incremental topological recalculation, handles dynamic array spilling, and executes formula expressions via the `Evaluator` and `Host` traits. It supports circular reference detection, iterative calculation modes, and performance benchmarking on large workbooks.

For details on graph topology, incremental evaluation passes, spill mechanics, and performance characteristics, see [Calculation Engine](#2.4).

*Sources: [crates/calc/src/eval.rs:1-1423](), [crates/calc/src/recalc.rs:1-604](), [crates/engine/examples/perf.rs:1-58]*

---

