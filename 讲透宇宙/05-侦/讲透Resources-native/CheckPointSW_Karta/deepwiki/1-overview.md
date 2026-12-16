<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/Installation.md](docs/Installation.md)
- [docs/Open Source Fingerprinting.md](docs/Open Source Fingerprinting.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/matching_basics.md](docs/matching_basics.md)
- [docs/scoring_tips.md](docs/scoring_tips.md)
- [setup.py](setup.py)

</details>



"Karta" (Russian for "Map") is an IDA Python plugin designed to identify and match open-source libraries in large binaries (`README.md:14-15`). Traditional matching tools suffer from severe performance degradation or memory blowups when scaling to binaries with more than 200,000 functions (`README.md:15`, `docs/matching_basics.md:5-6`). Karta solves this by employing a location-driven matching algorithm that focuses on identifying compiled source files and matching their functions based on original file-internal order (`README.md:17-18`).

By pivoting from binary size ($N$) to library function count ($K$), Karta achieves substantial performance gains where $N \gg K$ (`README.md:17-18`, `docs/matching_basics.md:7-8`). 

Sources: `README.md:14-19`, `docs/matching_basics.md:5-8`

## Repository Layout

The project repository is structured into source code, pre-compiled configurations, compilation guides, and documentation (`README.md:49-54`):

- `src/`: Core plugin code, seekers, disassembler abstractions, and analysis scripts (`README.md:50`).
- `configs/`: Pre-compiled JSON configuration files for supported library versions (`README.md:51`).
- `compilations/`: Documentation and build flag guides for generating configuration files (`README.md:52`).
- `docs/`: Sphinx documentation source files (`README.md:53`).

```mermaid
graph TD
    Root["Karta Repository"] --> Src["src/"]
    Root --> Configs["configs/"]
    Root --> Comp["compilations/"]
    Root --> Docs["docs/"]
    
    Src --> Core["core/ (Matching Engine & File Layer)"]
    Src --> Libs["libs/ (Open-Source Fingerprints)"]
    Src --> Disas["disas/ (IDA/Disassembler API)"]
    Src --> Analyzers["thumbs_up/ (ML & Analysis)"]
```
*Figure 1: Karta Repository Layout mapped to internal python modules.*

Sources: `README.md:49-54`

## Core Concepts & Child Pages

Karta is organized around modular components that handle library identification, file boundary mapping, and score-based function matching. 

### 1.1. Installation & Getting Started

Karta supports Python 3 and modern IDA Pro versions (IDA >= 7.4) [README.md:28-33]. Dependencies include packages like `elementals`, `sark`, `pydocstyle`, `flake8`, `click`, and `scikit-learn` [`setup.py:19`]. For detailed instructions on environment setup, python versions, prerequisite packages, and running the plugins via IDA's script interface, see [Installation & Getting Started](#1.1) (`docs/Installation.md:1-14`).

Sources: `README.md:28-34`, `setup.py:19`, `docs/Installation.md:1-14`

### 1.2. Matching Concepts & Scoring

Karta's matching engine relies on linker locality—the observation that compiled source files reside in contiguous memory regions within a binary (`docs/matching_basics.md:10-18`). By locating anchor functions (functions containing rare constants or strings), Karta maps file boundaries and propagates scores locally (`docs/matching_basics.md:18-33`). For detailed theory on anchors, island propagation, file layers, and adaptive scoring heuristics, see [Matching Concepts & Scoring](#1.2) (`docs/matching_basics.md:1-46`, `docs/scoring_tips.md:1-27`).

```mermaid
graph TD
    Binary["Binary Blob"] --> Anchor["Locate Anchor (Rare Strings/Consts)"]
    Anchor --> Boundaries["Define File Boundaries"]
    Boundaries --> Agents["Locate Agents (Minor Anchors)"]
    Agents --> Scoring["Score-Based Neighbour Propagation"]
```
*Figure 2: Location-driven matching workflow bridging core theory to execution steps.*

Sources: `docs/matching_basics.md:1-46`, `docs/scoring_tips.md:1-27`

---

