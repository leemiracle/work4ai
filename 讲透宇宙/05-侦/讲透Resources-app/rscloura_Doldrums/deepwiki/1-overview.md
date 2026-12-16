<!-- source: DeepWiki mcp.deepwiki.com · repo rscloura/Doldrums · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logo.png](logo.png)
- [src/main.py](src/main.py)

</details>



Doldrums is a specialized reverse-engineering tool designed to parse and extract Dart and Flutter class definitions, function signatures, and native code offsets from Android `libapp.so` Ahead-Of-Time (AOT) binaries [README.md:6](). This page provides a high-level architectural summary of the Doldrums tool, linking to child pages for deeper technical dives into its installation, command-line interface, and parsing pipeline.

Sources: `README.md:6-6`, `src/main.py:1-87`

---

## 1.1. Getting Started & CLI Usage

Doldrums relies on external ELF parsing primitives [README.md:12-14]() and provides a straightforward command-line interface to ingest target binaries [README.md:17-22](). The tool extracts isolate snapshots and formats them into human-readable Dart class structures complete with absolute instruction offsets [README.md:24-37](). Verbose execution flags are supported for newer snapshot versions [README.md:19](), [src/main.py:80-84]().

For installation prerequisites (`pyelftools`), command-line invocation syntax (`python3 src/main.py [-v] libapp.so output`), environment configurations, and expected output formats, see [Getting Started & CLI Usage](#1.1).

Sources: `README.md:10-38`, `src/main.py:77-87`

---

## 1.2. End-to-End Parsing Pipeline

The execution flow begins in `src/main.py` [src/main.py:1-86](), where the ELF file is parsed, AOT symbols are isolated via `BaseConstants.kAppAOTSymbols`, and snapshot headers are inspected to extract the 32-byte snapshot hash [src/main.py:12-36](). Based on this hash, Doldrums dynamically dispatches version-specific modules using `importlib` before constructing VM and isolate snapshot trees [src/main.py:33-60]() and writing the final structured class dump [src/main.py:61-75]().

For detailed information on ELF section scanning, snapshot hash verification, dynamic module routing, and class dumping routines, see [End-to-End Parsing Pipeline](#1.2).

Sources: `src/main.py:12-75`

---

## Architecture Overview

The following diagrams illustrate the core architectural components of Doldrums and how data flows from the raw ELF file through the version-dispatch layer and into the resolver and formatting engine.

### System Architecture & Entry Flow

```mermaid
graph TD
    CLI["CLIInput"] --> parseELF["parseELF [src/main.py:12-31]"]
    parseELF --> loadLibraries["loadLibraries [src/main.py:33-60]"]
    loadLibraries --> Snapshot["Snapshot [src/main.py:28-30]"]
    Snapshot --> DartClass["DartClass [src/main.py:72-72]"]
    DartClass --> dump["dump [src/main.py:61-75]"]
```
Sources: `src/main.py:12-75`

### Ingestion & Version Dispatch Pipeline

```mermaid
graph TD
    ELF["ELFFile [src/main.py:13-13]"] --> SymTable["SymbolTableSection [src/main.py:15-16]"]
    SymTable --> AOT["BaseConstants.kAppAOTSymbols [src/main.py:19-24]"]
    AOT --> Hash["snapshotHash [src/main.py:35-36]"]
    Hash --> Dispatch["SUPPORTED_SNAPSHOT [src/main.py:38-41]"]
    Dispatch --> ModLoad["importlib.import_module [src/main.py:48-50]"]
    ModLoad --> Isolate["Snapshot [src/main.py:28-30]"]
```
Sources: `src/main.py:12-59`

---

