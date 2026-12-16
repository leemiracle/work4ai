<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [setup.py](setup.py)
- [src/core/matching_engine.py](src/core/matching_engine.py)
- [src/libs/__init__.py](src/libs/__init__.py)
- [src/libs/icu.py](src/libs/icu.py)
- [src/libs/libjpeg.py](src/libs/libjpeg.py)
- [src/libs/libvpx.py](src/libs/libvpx.py)
- [src/thumbs_up/analyzer_utils.py](src/thumbs_up/analyzer_utils.py)

</details>



## Purpose and Scope

This page defines the core terminology used across the Karta codebase and documentation. It maps high-level reverse engineering and matching concepts to their specific implementations, classes, functions, and modules within the repository.

Sources: `README.md:14-24](), [docs/index.rst:54-66]()

---

## Core Matching & Architecture Terms

### Anchor
An **anchor** is a highly reliable function matched early in the binary analysis process to serve as a fixed coordinate. Anchors establish rigid boundaries and alignment points, reducing the search space from $N$ (total binary functions) to $K$ (source functions within an isolated file or region).
* **Implementation:** Defined in configuration handlers (`config/anchor.py`) and processed by `MatchEngine.loadAndMatchAnchors()` in `[src/core/matching_engine.py:142-155]()`.

### Island
An **island** represents a contiguous sequence of unresolved functions located between established anchors or file boundaries. The matching engine processes islands iteratively to propagate matches outward from anchors.
* **Implementation:** Managed inside matching iteration routines within `[src/core/matching_engine.py:6-27]()`.

### File Layer
The **file layer** abstracts source file boundaries and maps how individual source files translate into compiled segments within a binary. It tracks file limits, offsets, and function arrays.
* **Implementation:** Represented via `FileMatch` structures and file mappings in `[src/core/matching_engine.py:16-47]()`.

### Canonical Representation
A **canonical representation** is the standardized signature or feature set of a function context used to score and compare functions across source and binary domains (e.g., call graphs, local constants, instruction mnemonics).
* **Implementation:** Built and compared through function context modules in `[src/core/matching_engine.py:6-52]()`.

### Effective Address (EA)
An **effective address** (`ea`) refers to a concrete memory address in the target binary being analyzed by the disassembler backend.
* **Implementation:** Tracked via `_bin_matched_ea` and `bin_functions_ctx` in `[src/core/matching_engine.py:14-48]()`.

### Diagram: Natural Language Space to Code Entity Space (Matching Engine)

```mermaid
graph TD
    Anchor["Anchor Function"] -->|MappedBy| MatchEngine["MatchEngine.loadAndMatchAnchors()"]
    Island["Island (Unresolved Region)"] -->|ProcessedBy| MatchEngine
    FileLayer["File Layer / FileMatch"] -->|TracksBoundaries| MatchEngine
    CanonicalRep["Canonical Representation"] -->|ScoresFunctions| MatchEngine
    EA["Effective Address (ea)"] -->|IndexedIn| BinMatched["MatchEngine._bin_matched_ea"]

    MatchEngine -->|Reference| SrcCtx["MatchEngine.src_functions_ctx"]
    MatchEngine -->|Reference| BinCtx["MatchEngine.bin_functions_ctx"]
```
Sources: `[src/core/matching_engine.py:6-52]()`, `[src/core/matching_engine.py:142-155]()`

---

## Library Fingerprinting & Identification Terms

### Seeker
A **seeker** is a modular component responsible for detecting the presence of a specific open-source or closed-source library within a binary and extracting its version strings.
* **Implementation:** Inherits from the base `Seeker` class in `[src/libs/lib_template.py:1-62]()`, with concrete implementations such as `icuSeeker` in `[src/libs/icu.py:3-61]()` and `LibJPEGSeeker` in `[src/libs/lib_factory.py:1-24]()`.

### Seeker Factory
The **seeker factory** is a centralized registry and lookup mechanism that instantiates and manages all available library seekers.
* **Implementation:** Defined in `[src/libs/lib_factory.py:1-24]()` and imported via `[src/libs/__init__.py:1-19]()`.

### Diagram: Natural Language Space to Code Entity Space (Seekers)

```mermaid
graph TD
    LibrarySeeker["Open-Source Seeker"] -->|InheritsFrom| SeekerBase["lib_template.Seeker"]
    SeekerRegistry["Seeker Factory"] -->|Registers| SeekerBase
    VersionFingerprint["Version Fingerprinting"] -->|ImplementedIn| SeekerIdentify["Seeker.identifyVersions()"]
    LibraryPresence["Library Detection"] -->|ImplementedIn| SeekerSearch["Seeker.searchLib()"]

    SeekerBase -->|FactoryLookup| LibFactory["lib_factory.py"]
```
Sources: `[src/libs/lib_template.py:1-62](), [src/libs/lib_factory.py:1-24](), [src/libs/icu.py:3-61]()`

---

## Analysis & Machine Learning Terms

### Thumbs Up
**Thumbs Up** is a machine learning-assisted analysis and improvement suite designed to correct disassembler shortcomings, identify code regions, classify functions, and resolve indirect control flows in complex firmware or stripped ELF binaries.
* **Implementation:** Located in `[src/thumbs_up/analyzer_utils.py:1-28]()`.

### Code Type
**Code type** defines the architectural state or compilation mode of a memory region (e.g., ARM vs. Thumb mode, or distinguishing code from data regions).
* **Implementation:** Managed via utilities like `convertRegion()` and `resizeRegion()` in `[src/thumbs_up/analyzer_utils.py:57-113]()`.

---

## Summary of Code Pointers

| Term | Primary Class / Function | File Reference |
| :--- | :--- | :--- |
| **MatchEngine** | `MatchEngine` | `[src/core/matching_engine.py:6-52]()` |
| **Anchor Loading** | `loadAndMatchAnchors()` | `[src/core/matching_engine.py:142-155]()` |
| **Seeker Base** | `Seeker` | `[src/libs/lib_template.py:1-62]()` |
| **Seeker Factory** | `lib_factory` | `[src/libs/lib_factory.py:1-24]()` |
| **Region Conversion** | `convertRegion()` | `[src/thumbs_up/analyzer_utils.py:57-73]()` |
| **Function Scan** | `functionScan()` | `[src/thumbs_up/analyzer_utils.py:114-154]()` |

Sources: `[src/core/matching_engine.py:6-52](), [src/libs/lib_template.py:1-62](), [src/thumbs_up/analyzer_utils.py:57-154]()`