<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/re-list · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `re-list` project is a curated catalog of open-source reverse engineering and binary analysis tools [README.md:1-3](). Maintained as a single-file repository, it serves as a central directory for researchers, reverse engineers, and developers looking for specialized tooling ranging from static analysis frameworks to dynamic instrumentation and emulation systems [README.md:1-62](). 

This wiki structures the catalog into thematic domains to help users understand, navigate, and select appropriate tools for specific binary analysis workflows. As a parent page, this section introduces the core philosophy and organization of the repository, while detailed breakdowns and navigation guides are delegated to its child pages:
- For details on the repository layout, markdown conventions, and contribution workflows, see [Repository Structure and Entry Format](#1.1).
- For practical guidance on selecting specific analysis engines based on target tasks (such as lifting, symbolic execution, or emulation), see [How to Choose a Tool](#1.2).

## Catalog Architecture and Navigation

The repository organizes tools alphabetically within a flat Markdown document [README.md:5-62](). To bridge the gap between natural language descriptions of reverse engineering tasks and concrete tool implementations, the catalog maps abstract categories to specific codebases and platforms referenced in the repository.

```mermaid
graph TD
    Root["README.md"] --> Static["Static Analysis & Frameworks"]
    Root --> Symbolic["Symbolic & Concolic Execution"]
    Root --> Lifting["Lifting & IR"]
    Root --> Dynamic["Dynamic Analysis & Emulation"]
    Root --> Parsers["File Formats & Parsers"]

    Static --> BinCAT["BinCAT (airbus-sec/bincat)"]
    Static --> Bindead["Bindead (mihaila/bindead)"]
    
    Symbolic --> Angr["Angr (angr.io)"]
    Symbolic --> Manticore["Manticore (trailofbits)"]
    
    Lifting --> ANVILL["ANVILL (lifting-bits/anvill)"]
    Lifting --> BAP["BAP (BinaryAnalysisPlatform/bap)"]

    Dynamic --> DynamoRIO["DynamoRIO (dynamorio.org)"]
    Dynamic --> PANDA["PANDA (sycurelab/DECAF)"]

    Parsers --> LIEF["LIEF (lief-project)"]
    Parsers --> Kaitai["Kaitai Struct (kaitai.io)"]

    style Root fill:none
    style Static fill:none
    style Symbolic fill:none
    style Lifting fill:none
    style Dynamic fill:none
    style Parsers fill:none
```
*Sources: [README.md:1-62]()*

## Task-to-Tool Mapping Space

Different binary analysis tasks require distinct underlying representations—ranging from raw machine code to abstract interpretation lattices, LLVM bitcode, or whole-system virtual machine introspection. The following diagram illustrates how user-facing analysis goals map onto foundational architectural entities provided by the cataloged projects.

```mermaid
graph LR
    Task1[""Value/Taint Analysis""] --> Entity1[""BinCAT / Bindead""]
    Task2[""Symbolic Execution""] --> Entity2[""Angr / haybale""]
    Task3[""Machine Code Lifting""] --> Entity3[""ANVILL / Remill""]
    Task4[""Binary Rewriting""] --> Entity4[""GTIRB""]
    Task5[""Dynamic Tracing""] --> Entity5[""Cannoli / DynamoRIO""]

    Entity1 --> Code1[""Abstract Interpretation Lattice""]
    Entity2 --> Code2[""SMT Solver Integration""]
    Entity3 --> Code3[""LLVM Bitcode Generator""]
    Entity4 --> Code4[""GrammaTech IR""]
    Entity5 --> Code5[""QEMU JIT Patch""]

    style Task1 fill:none
    style Task2 fill:none
    style Task3 fill:none
    style Task4 fill:none
    style Task5 fill:none
    style Entity1 fill:none
    style Entity2 fill:none
    style Entity3 fill:none
    style Entity4 fill:none
    style Entity5 fill:none
    style Code1 fill:none
    style Code2 fill:none
    style Code3 fill:none
    style Code4 fill:none
    style Code5 fill:none
```
*Sources: [README.md:5-62]()*

---

