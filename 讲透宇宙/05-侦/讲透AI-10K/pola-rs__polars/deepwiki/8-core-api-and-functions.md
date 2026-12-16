<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 8 Core API and Functions · fetched 2026-11-19 -->

# Core API and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-polars/docs/source/reference/dataframe/descriptive.rst](py-polars/docs/source/reference/dataframe/descriptive.rst)
- [py-polars/docs/source/reference/dataframe/modify_select.rst](py-polars/docs/source/reference/dataframe/modify_select.rst)
- [py-polars/docs/source/reference/expressions/modify_select.rst](py-polars/docs/source/reference/expressions/modify_select.rst)
- [py-polars/docs/source/reference/lazyframe/modify_select.rst](py-polars/docs/source/reference/lazyframe/modify_select.rst)
- [py-polars/docs/source/reference/series/modify_select.rst](py-polars/docs/source/reference/series/modify_select.rst)

</details>



This page provides an overview of common DataFrame and Series operations in Polars, forming the backbone of user-facing data manipulation tasks. As a parent page, it introduces the primary operation categories and links to detailed child pages for in-depth coverage.

For underlying data structures, see [Core Data Structures](#2). For expression evaluation internals, see [Expression Evaluation System](#4).

## Overview of Operation Categories

Polars organizes its core API into three primary functional domains: individual DataFrame/Series transformations, multi-dataset combinations, and aggregations/groupings.

```mermaid
graph TB
    CoreAPI["Core API and Functions"]
    
    DFOps["DataFrame Operations<br/>(8.1)"]
    CombFunc["Data Combination Functions<br/>(8.2)"]
    AggGroupBy["Aggregation and GroupBy<br/>(8.3)"]
    
    CoreAPI --> DFOps
    CoreAPI --> CombFunc
    CoreAPI --> AggGroupBy
```
Sources: [py-polars/docs/source/reference/dataframe/modify_select.rst:1-80](), [py-polars/docs/source/reference/series/modify_select.rst:1-70]()

---

## 8.1 DataFrame Operations

DataFrame and Series operations cover single-table transformations such as column selection, filtering, sorting, reshaping (pivot, unpivot, transpose), sampling, top-k selection, gathering, and conditional value assignments. These are exposed through Python APIs on `DataFrame`, `LazyFrame`, `Series`, and via the Expression DSL (`Expr`).

For detailed coverage of selection, filtering, transformation, reshaping, and conditional methods, see [DataFrame Operations](#8.1).

Sources: [py-polars/docs/source/reference/dataframe/modify_select.rst:1-80](), [py-polars/docs/source/reference/lazyframe/modify_select.rst:1-56]()

---

## 8.2 Data Combination Functions

Data combination operations merge, concatenate, or join multiple data structures together. This includes vertical, horizontal, and diagonal concatenation, as well as complex join variants (equi, asof, cross, semi, anti, and inequality joins), set unions, and horizontal row-wise functions.

For detailed coverage of joining algorithms, concatenation strategies, and horizontal functions, see [Data Combination Functions](#8.2).

Sources: [py-polars/docs/source/reference/dataframe/modify_select.rst:39-41](), [py-polars/docs/source/reference/lazyframe/modify_select.rst:29-31]()

---

## 8.3 Aggregation and GroupBy

Aggregation and grouping mechanisms allow reducing data across partitions or rolling time windows. This encompasses standard `group_by`, statistical summaries, unique counting, rolling/dynamic group-by operations, window functions (`over`), and distinct element extractions.

For detailed coverage of group-by execution, window functions, descriptive statistics, and rolling calculations, see [Aggregation and GroupBy](#8.3).

Sources: [py-polars/docs/source/reference/dataframe/descriptive.rst:1-19](), [py-polars/docs/source/reference/dataframe/modify_select.rst:29-30]()

---

