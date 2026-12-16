<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 2 Karta Plugins (Entrypoints) · fetched 2026-11-16 -->

# Karta Plugins (Entrypoints)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/karta_identifier.py](src/karta_identifier.py)
- [src/karta_matcher.py](src/karta_matcher.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the user-facing IDA Pro scripts that serve as the primary entry points for interacting with Karta: the library identifier (`src/karta_identifier.py`), the matcher (`src/karta_matcher.py`), and the manual anchoring mechanism. 

As a parent page, this document outlines how these entry points initialize the disassembler abstraction layer, ingest knowledge configurations, and orchestrate underlying analysis engines. For granular implementation details, see the respective child pages:
- [Karta Identifier](#2.1)
- [Karta Matcher](#2.2)
- [Manual Anchors & Knowledge Files](#2.3)

```mermaid
graph TD
    User["User (IDA Pro GUI)"] -->|Runs Script| Identifier["pluginMain() src/karta_identifier.py"]
    User -->|Runs Script| Matcher["pluginMain() src/karta_matcher.py"]
    Identifier -->|Uses| Disas["createDisassemblerHandler() src/disassembler/factory.py"]
    Matcher -->|Uses| Disas
    Identifier -->|Iterates| Libs["getLibFactory() src/libs/lib_factory.py"]
    Matcher -->|Drives| Engine["KartaMatcher src/matching_engine.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/karta_identifier.py:156-182](), [src/karta_matcher.py:147-197](), [src/karta_identifier.py:55-155]()*

---

## 2.1 Karta Identifier

The Karta Identifier script (`src/karta_identifier.py`) scans a loaded binary to detect the presence of compiled open-source and closed-source libraries and estimates their specific versions [src/karta_identifier.py:55-155](). It initializes the disassembler environment via `createDisassemblerHandler()` [src/karta_identifier.py:163](), loads binary strings, and queries the library seeker factory (`lib_factory.getLibFactory()`) [src/karta_identifier.py:57]().

Each registered seeker inspects the binary for library-specific signatures. If a library is detected, `identifyVersions()` evaluates version heuristics [src/karta_identifier.py:111](), reconciling results with manual version configurations if present [src/karta_identifier.py:113-121](). Results are written to an output report file (`%s_libraries.txt`) and presented via an IDA message box [src/karta_identifier.py:61,154]().

For detailed workflows, signature matching logic, and report structure, see [Karta Identifier](#2.1).

*Sources: [src/karta_identifier.py:1-183]()*

---

## 2.2 Karta Matcher

The Karta Matcher script (`src/karta_matcher.py`) drives the core structural matching pipeline for a specified library and version [src/karta_matcher.py:16-97](). After obtaining user parameters via `disas.configForm()` [src/karta_matcher.py:160](), it loads pre-compiled library configurations in JSON format [src/karta_matcher.py:28-30]() and instantiates the matching engine (`KartaMatcher`) [src/karta_matcher.py:50]().

```mermaid
graph TD
    Start["startMatch() src/karta_matcher.py"] -->|Load Config| LoadJSON["json.load() config_file"]
    Start -->|Load Knowledge| LoadKnow["loadKnowledge() src/config/utils.py"]
    Start -->|Initialize Engine| InitEngine["KartaMatcher() src/matching_engine.py"]
    InitEngine -->|Step 1| PrepareSrc["loadAndPrepareSource()"]
    InitEngine -->|Step 2| MatchAnchors["loadAndMatchAnchors()"]
    InitEngine -->|Step 3| LocateBoundaries["locateFileBoundaries()"]
    InitEngine -->|Step 4| MatchFiles["matchFiles()"]
    InitEngine -->|Step 5| GUI["showResultsGUIWindow()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/karta_matcher.py:16-76]()*

For detailed breakdowns of the matching algorithms, candidate scoring heuristics, and GUI components, see [Karta Matcher](#2.2).

*Sources: [src/karta_matcher.py:1-197]()*

---

## 2.3 Manual Anchors & Knowledge Files

When automatic identification or anchor propagation fails due to heavy compiler optimizations or obfuscation, Karta supports manual overrides via knowledge configuration files [src/karta_identifier.py:68-74](), [src/karta_matcher.py:33-47](). These files allow analysts to explicitly declare manual library versions (`JSON_TAG_MANUAL_VERSIONS`) [src/karta_identifier.py:70]() and force specific anchor mappings (`JSON_TAG_MANUAL_ANCHORS`) between source symbols and binary effective addresses (`bin_ea`) [src/karta_matcher.py:36-44]().

The matcher script queries these knowledge structures during initialization to seed the `KartaMatcher` with reliable anchor points before executing boundary location and file matching passes [src/karta_matcher.py:33-47]().

For details on file formats, creation workflows, and helper utilities, see [Manual Anchors & Knowledge Files](#2.3).

*Sources: [src/karta_identifier.py:68-74](), [src/karta_matcher.py:33-47]() *

---

