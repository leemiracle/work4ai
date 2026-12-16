<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 7 Thumbs Up Analyzer · fetched 2026-11-16 -->

# Thumbs Up Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Thumbs Up.md](docs/Thumbs Up.md)
- [src/thumbs_up/README.md](src/thumbs_up/README.md)
- [src/thumbs_up/__init__.py](src/thumbs_up/__init__.py)

</details>



## Purpose and Scope

**Thumbs Up** is a machine-learning and heuristic-assisted preprocessing suite designed to drastically improve the quality of disassembler function analysis (specifically within IDA Pro) prior to running Karta matching [docs/Thumbs Up.md:1-10](), [src/thumbs_up/README.md:15-18](). Because Karta's library detection accuracy depends heavily on accurate function identification, boundaries, and code-region separation (especially for architectures like ARM), Thumbs Up runs as an automated preprocessing phase [docs/Thumbs Up.md:5-7](), [src/thumbs_up/README.md:18]().

The suite is divided into several modular components corresponding to child pages:
- [Analysis Pipelines (ELF & Firmware)](#7.1) — Pipeline orchestration via `thumbs_up_ELF.py` and `thumbs_up_firmware.py` [docs/Thumbs Up.md:22-28]().
- [Analyzer Utilities & Heuristics](#7.2) — Region correction, function scans, chunk resolution, and code metrics.
- [Architecture Analyzers](#7.3) — Base analyzer classes, specific ARM/MIPS/Intel implementations, and the analyzer factory.
- [Feature Identifiers](#7.4) — Machine learning classifiers, string finders, function pointers, local constants, switch tables, and code region identification [src/thumbs_up/README.md:16]().

For details, see the respective child pages.

Sources: [docs/Thumbs Up.md:1-28](), [src/thumbs_up/README.md:1-21](), [src/thumbs_up/__init__.py:1-2]()

---

## 7.1. Analysis Pipelines (ELF & Firmware)

The Thumbs Up execution flow is split depending on whether the target is a standard `ELF` binary or raw `firmware` [docs/Thumbs Up.md:15-28](). 

The pipeline coordinates segment categorization (executable code versus non-executable data), invokes architecture-specific analyzers, trains or applies machine-learning models on extracted features, and corrects function chunk boundaries or ARM/THUMB transitions [docs/Thumbs Up.md:17-24]().

Title: Thumbs Up Execution Pipelines to Code Entities
```mermaid
graph TD
    User["User Invocation"] --> ELF["thumbs_up_ELF.py"]
    User --> FW["thumbs_up_firmware.py"]
    ELF --> InitELF["Segment Setup (ELF Headers)"]
    FW --> InitFW["Segment Setup (Firmware Manual Segments)"]
    InitELF --> ArchSelect["analyzer_factory.get_analyzer()"]
    InitFW --> ArchSelect
    ArchSelect --> RunAnalysis["Run Pipeline Phases"]
```
*Sources: [docs/Thumbs Up.md:15-28]*, [src/thumbs_up/__init__.py:1-3]*

For details, see [Analysis Pipelines (ELF & Firmware)](#7.1).

Sources: [docs/Thumbs Up.md:15-28](), [src/thumbs_up/__init__.py:1-2]()

---

## 7.2. Analyzer Utilities & Heuristics

The analysis suite relies on lower-level utility modules to handle raw binary adjustments. These utilities execute region corrections, perform preliminary function scans, resolve fragmented function chunks, and compute code metrics used by the machine learning models [src/thumbs_up/README.md:16]().

For details, see [Analyzer Utilities & Heuristics](#7.2).

Sources: [docs/Thumbs Up.md:17-21](), [src/thumbs_up/README.md:15-18]()

---

## 7.3. Architecture Analyzers

Different CPU architectures present distinct challenges for disassembler analysis. Thumbs Up abstracts these differences using a base analyzer class coupled with specific architecture implementations (such as ARM, MIPS, and Intel) managed via an analyzer factory pattern [docs/Thumbs Up.md:7]().

Title: Architecture Analyzer Class Hierarchy
```mermaid
graph TD
    Base["BaseAnalyzer"] --> ArmAnalyzer["ArmAnalyzer"]
    Base --> MipsAnalyzer["MipsAnalyzer"]
    Base --> IntelAnalyzer["IntelAnalyzer"]
    Factory["analyzer_factory"] --> Base
    ArmAnalyzer --> ThumbTransition["ARM/THUMB Transition Logic"]
```
*Sources: [docs/Thumbs Up.md:7]*

For details, see [Architecture Analyzers](#7.3).

Sources: [docs/Thumbs Up.md:7]()

---

## 7.4. Feature Identifiers

Before applying corrective heuristics, the suite extracts structural and contextual features from the binary. This component implements machine learning classifiers alongside deterministic heuristics to locate functions, string references, function pointers (`fptr`), local constants, switch tables, and valid code regions [src/thumbs_up/README.md:16]().

For details, see [Feature Identifiers](#7.4).

Sources: [src/thumbs_up/README.md:15-18]()

---

