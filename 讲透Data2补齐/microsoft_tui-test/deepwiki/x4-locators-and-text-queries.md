<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · extra page Locators and Text Queries · fetched 2026-11-22 -->

# Locators and Text Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/locator_query.rs](crates/tui-test/src/locator_query.rs)
- [crates/tui-test/src/terminal/locator.rs](crates/tui-test/src/terminal/locator.rs)

</details>



## Purpose and Scope
This document details the locator engine implemented in `crates/tui-test`, which provides robust text, regex, style, and link queries over terminal grids (`EmuCell`). It covers the translation of typed expressions (`LocatorExpression`) into execution queries (`LocatorQuery`), selector variations, directional anchors, composition operators, match occurrences, and diagnostics tracing.

Sources: `crates/tui-test/src/terminal/locator.rs:1-24`, `crates/tui-test/src/locator_query.rs:1-9`

---

## 1. Locator Engine Architecture and `LocatorQuery`

The locator system translates high-level test assertions into terminal grid coordinates. Client bindings transport queries using a non-recursive, serializable representation called `LocatorExpression`, containing a flat array of `LocatorNode` elements [crates/tui-test/src/locator_query.rs:21-46](). 

The `LocatorExpression::into_query` function validates node constraints, structural limits (max 256 nodes, depth <= 64, size <= 4096), and acyclic parent references before materializing the structure into a recursive `LocatorQuery` [crates/tui-test/src/locator_query.rs:48-134]().

```mermaid
graph TD
    sub5["Client Binding Space"]
    sub5 -->|serialize| A["LocatorExpression"]
    
    sub4["Validation & Transport Space"]
    A -->|into_query| B["LocatorExpression::materialize_query"]
    B -->|checks limits & acyclic graph| C["LocatorQuery"]
    
    sub3["Engine Execution Space"]
    C -->|evaluate_query| D["QueryGrid"]
    D -->|evaluates nodes| E["Trace"]
    E -->|returns matches & diagnostics| F["LocatorEvaluation"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Locator translation pipeline bridging client expression structures to core execution.*

Sources: `crates/tui-test/src/locator_query.rs:43-167()`, `crates/tui-test/src/terminal/locator.rs:57-118()`

---

## 2. Selectors: Text, Style, and Link Selectors

Locators target three primary primitive types defined by `LocatorNodeKind`: `Text`, `Style`, and `Link` [crates/tui-test/src/locator_query.rs:10-19]().

- **Text Selectors**: Evaluated via `Pattern`, which supports literal substring matching (`Pattern::Text`) and regular expressions (`Pattern::Regex`). Text matching operates on flattened character grids (`FlatGrid`) handling whitespace normalization modes (`WhitespaceMode`) [crates/tui-test/src/terminal/locator.rs:120-146]().
- **Style Selectors**: Match cells against specific text style attributes (`TextStyle`) through `StyleSelector`, requiring at least one populated property [crates/tui-test/src/locator_query.rs:99-106]() and evaluating cell styles via `evaluate_query` callbacks [crates/tui-test/src/terminal/locator.rs:57-65]().
- **Link Selectors**: Match terminal hyperlink URIs (`LinkSelector`) embedded in cell metadata.

```mermaid
graph TD
    sub2["Selector Classification"]
    sub2 --> A["LocatorSelector::Text"]
    sub2 --> B["LocatorSelector::Style"]
    sub2 --> C["LocatorSelector::Link"]

    sub1["Execution Matcher"]
    A -->|Pattern::new| D["Pattern::Text / Pattern::Regex"]
    B -->|TextStyle check| E["Cell Style Evaluation"]
    C -->|URI match| F["Hyperlink Metadata Check"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Selector types mapped to internal matching logic.*

Sources: `crates/tui-test/src/locator_query.rs:95-167()`, `crates/tui-test/src/terminal/locator.rs:120-174()`

---

## 3. Directional Anchors and Composition

Locators support logical composition (`And`, `Or`, `Filter`) and directional relationship modifiers (`LocatorDirection` and `within`). 

During query materialization, nodes reference antecedent nodes by index (`node.within`, `node.left`, `node.right`, `node.has`, `node.has_not`) [crates/tui-test/src/locator_query.rs:58-76](). `QueryGrid` manages caching of flattened exact and normalized character grids (`FlatGrid`), ensuring efficient spatial lookups across the terminal viewport or full scrollback history [crates/tui-test/src/terminal/locator.rs:191-226]().

Sources: `crates/tui-test/src/locator_query.rs:58-134()`, `crates/tui-test/src/terminal/locator.rs:191-226()`

---

## 4. Match Selection, Occurrence, and Filtering

Once candidate regions are located on the grid, matches are wrapped into `LocatedMatch` objects containing structured text values (`TextMatch`) and an array of individual cell coordinates (`Vec<MatchedCell>`) [crates/tui-test/src/terminal/locator.rs:176-189]().

Selection filters allow narrowing matches by occurrence (`MatchOccurrence`), ensuring assertions target the exact expected index (e.g., first, last, or specific ordinal) or fail if multiple ambiguous candidates are encountered without explicit selection.

Sources: `crates/tui-test/src/terminal/locator.rs:176-189()`, `crates/tui-test/src/locator_query.rs:38-38()`

---

## 5. Locator Tracing and Diagnostics

When locator queries fail or require verification, the engine records execution steps in a `Trace` structure embedded within `LocatorEvaluation` [crates/tui-test/src/terminal/locator.rs:20-23](). 

The `evaluate_query` function catches evaluation failures (`EvaluationFailure`), computes final candidate counts, samples matched elements, and compiles comprehensive `LocatorDiagnostics` containing the search scope (`full_grid` vs `viewport`), stage-by-stage evaluation statistics, failure reasons (`LocatorFailureReason`), and error messages [crates/tui-test/src/terminal/locator.rs:57-118]().

Sources: `crates/tui-test/src/terminal/locator.rs:20-118()`

---

