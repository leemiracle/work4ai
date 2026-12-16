<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fwhunt_scan/__init__.py](fwhunt_scan/__init__.py)

</details>



`fwhunt-scan` is a specialized toolkit designed for UEFI firmware analysis and security vulnerability scanning using [FwHunt rules](https://github.com/binarly-io/fwhunt) [README.md:9-11](). The library provides programmatic interfaces and command-line utilities to parse complex firmware images, extract executable modules, disassemble UEFI binaries via `rizin`, and evaluate them against declarative security rules.

The core public exports of the package are structured around three primary abstractions exposed in `fwhunt_scan/__init__.py`: `UefiExtractor`, `UefiAnalyzer`, and `UefiScanner` [fwhunt_scan/__init__.py:12-21]().

---

## High-Level Architecture

The execution pipeline of `fwhunt-scan` follows a modular workflow: firmware images or individual PE/TE modules are ingested, parsed into discrete binary sections, analyzed for architectural features and services, and finally scanned against rule sets.

```mermaid
graph TD
    FirmwareInput[""Firmware Image or Module""] --> Extractor[""UefiExtractor fwhunt_scan/uefi_extractor.py""]
    Extractor --> Binaries[""UefiBinary fwhunt_scan/uefi_extractor.py""]
    Binaries --> Analyzer[""UefiAnalyzer fwhunt_scan/uefi_analyzer.py""]
    Analyzer --> Engine[""rizin / rzpipe Engine""]
    Analyzer --> Disassembly[""Disassembly & Metadata""]
    Disassembly --> Scanner[""UefiScanner fwhunt_scan/uefi_scanner.py""]
    RuleInput[""YAML Rule""] --> Rule[""UefiRule fwhunt_scan/uefi_scanner.py""]
    Rule --> Scanner
    Scanner --> MatchResult[""Match Results & Detections""]
```
Sources: [README.md:36-47](), [fwhunt_scan/__init__.py:7-20]()

The architecture relies heavily on the underlying `rizin` framework (version `0.6.2`) for binary analysis, symbol resolution, and ESIL-based emulation [README.md:15](). 

---

## Child Pages & Core Subsystems

This documentation is organized into parent and child pages covering specific layers of the codebase:

- **[Getting Started & Installation](#1.1)** — Covers package installation via `pip` or `setup.py`, the external `rizin v0.6.2` dependency, requirements, Docker container usage, and basic CLI execution examples [README.md:1-88]().
- **[Python API Usage](#1.2)** — Details programmatic consumption of `UefiAnalyzer` (supporting `image_path` and raw byte `blob` inputs), `UefiRule` parsing, and `UefiScanner` execution using context managers [README.md:89-135]().

Sources: [README.md:1-135](), [fwhunt_scan/__init__.py:1-21]()

---

