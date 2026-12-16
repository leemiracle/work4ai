<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 3 Matching Engine Core · fetched 2026-11-16 -->

# Matching Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/__init__.py](src/core/__init__.py)
- [src/core/matching_engine.py](src/core/matching_engine.py)

</details>



The Matching Engine Core (`src/core`) coordinates the core structural matching process between compiled binary functions and source-level function definitions [src/core/__init__.py:1-3](). It manages global book-keeping, file boundary representation, function context abstractions, and the sequence of anchor identification, candidate scoring, and propagation [src/core/matching_engine.py:6-52](). 

This page provides a high-level architectural overview of the core matching modules. For specific implementation details, consult the linked child pages.

---

## 3.1 Matching Engine

The matching engine acts as the primary orchestrator and state container during library identification and mapping. The `MatchEngine` class maintains state for source functions (`src_functions_ctx`), binary functions (`bin_functions_ctx`), established matches (`function_matches`), and floating file scopes (`_floating_files`) [src/core/matching_engine.py:13-27]().

It drives the workflow by loading and matching anchors, evaluating candidate scoring heuristics, and propagating file boundaries across the binary's address space [src/core/matching_engine.py:142-155]().

For deep technical details on the matching algorithm, anchor selection, candidate scoring, and propagation passes, see [Matching Engine](#3.1).

**Sources:**
- `src/core/matching_engine.py:6-52`, `src/core/matching_engine.py:142-155`
- `src/core/__init__.py:1-4`

---

## 3.2 File Layer

The File Layer abstracts source file boundaries and tracks how individual source files map to contiguous regions within the binary. Because compilation order and linking can fragment or reorder functions, the file layer maintains representations of active source files (`_match_files`), unused functions, and floating file windows.

For details on source file boundary representation and how files are pinned to locations in the binary, see [File Layer](#3.2).

**Sources:**
- `src/core/matching_engine.py:16-22`
- `src/core/file_layer.py:1-1` (imported via `src/core/__init__.py:1`)

---

## 3.3 Function Contexts

Function contexts normalize metadata between source files and compiled binaries. Karta defines distinct context types for source functions, binary functions, and "islands" (groups of correlated functions), exposing canonical attributes and comparison interfaces to evaluate structural similarity.

For details on canonical attributes, context structures, and comparison logic, see [Function Contexts](#3.3).

**Sources:**
- `src/core/function_context.py:1-1` (imported via `src/core/__init__.py:2`)

---

## 3.4 Configuration & Scoring Settings

Configuration and scoring settings govern the weights, thresholds, and anchor policies used by the matching engine. Located primarily under `src/config`, these modules handle score configuration, anchor configurations, library-specific heuristics (such as libc rules), and utility functions for setting up matching parameters.

For details on scoring weights, anchor config parsing, and utility settings, see [Configuration & Scoring Settings](#3.4).

**Sources:**
- `src/core/matching_engine.py:1-3`

---

## Core Architecture & State Management

The following diagrams illustrate the architectural relationships within the matching engine core, bridging natural language concepts to underlying code entities.

### Diagram: Core Engine Components and Code Entities

```mermaid
graph TD
    A["MatchEngine Class"] --> B["MatchEngine.__init__ src/core/matching_engine.py:29"]
    A --> C["FileLayer Module src/core/file_layer.py:1"]
    A --> D["FunctionContext Module src/core/function_context.py:1"]
    A --> E["Config Utils src/config/utils.py:1"]
    
    B --> F["MatchEngine.loadAndMatchAnchors src/core/matching_engine.py:142"]
    B --> G["MatchEngine.shrinkFloatingBinFunctions src/core/matching_engine.py:109"]
    B --> H["MatchEngine.markUnused src/core/matching_engine.py:99"]
```
*Sources: `src/core/matching_engine.py:6-52`, `src/core/__init__.py:1-4`*

### Diagram: Matching State Flow and Book-keeping

```mermaid
graph TD
    sub5["Load Anchors"]
    sub6["Search Binary"]
    sub7["Floating Files Scope"]
    sub8["File Pinning"]

    sub5 -->|"MatchEngine._src_anchor_list src/core/matching_engine.py:25"| sub6
    sub6 -->|"MatchEngine._bin_anchor_list src/core/matching_engine.py:26"| sub7
    sub7 -->|"MatchEngine._floating_files src/core/matching_engine.py:17"| sub8
    sub8 -->|"MatchEngine.locatedFile src/core/matching_engine.py:134"| sub8
```
*Sources: `src/core/matching_engine.py:16-52`, `src/core/matching_engine.py:134-155`*

---

