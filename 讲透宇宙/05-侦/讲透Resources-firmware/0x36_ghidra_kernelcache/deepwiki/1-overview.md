<!-- source: DeepWiki mcp.deepwiki.com · repo 0x36/ghidra_kernelcache · page 1 Overview · fetched 2026-11-16 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KC.py](KC.py)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [screenshots/image1.png](screenshots/image1.png)

</details>



`ghidra_kernelcache` is a comprehensive Ghidra Python framework designed to accelerate the reverse engineering of iOS kernelcaches and macOS kernel/KEXT binaries [README.md:1-7](). By automating C++ class hierarchy reconstruction, virtual table recovery, namespace assignment, PAC exploration, and cross-reference propagation, the framework reduces the manual effort required to produce readable decompiler output in Ghidra [README.md:3-23]().

```mermaid
---
title: "ghidra_kernelcache High-Level Architecture"
---
graph TD
    User["User / Ghidra GUI"] -->|Invokes Keybinding Meta-Shift-K| Script["KC.py"]
    Script -->|Parses iometa Output| Parser["utils.iometa:ParseIOMeta"]
    Parser -->|Builds Object Graph| Core["utils.ios_kc:kernelCache"]
    Core -->|Reconstructs Hierarchies| Structs["Class Structures & Namespaces"]
    Core -->|Fixes Virtual Tables| Vtables["_defineVtable & fixMethodTable"]
    Core -->|Resolves PAC Pointers| Pac["utils.ios_kc:explore_pac"]
```

Sources: `README.md:1-24`, `KC.py:1-41`

## Repository Structure and Core Components

The framework is organized around a set of top-level user invocation scripts and modular backend utilities located in the `utils/` directory [README.md:7](). 

```mermaid
---
title: "Repository Component Layout"
---
graph LR
    Root["ghidra_kernelcache/"] --> Script["KC.py"]
    Root --> Utils["utils/"]
    Utils --> Helpers["utils.helpers"]
    Utils --> IOSKC["utils.ios_kc"]
    Utils --> IOMeta["utils.iometa"]
    Root --> Signatures["signatures/"]
    Root --> Logos["logos/"]
```

Sources: `README.md:7`, `KC.py:1-41`

## Child Pages

This parent page provides a high-level summary of the framework architecture and capabilities. For detailed, step-by-step procedures and advanced recipes, refer to the following child pages:

- **1.1 Getting Started & Installation** — Covers script directory configuration in Ghidra 10.1+, iometa symbol file generation, keybindings (`Meta-Shift-K`), toolbar icon integration, and walkthrough galleries [README.md:25-123]().
- **1.2 Analysis Workflows** — Covers end-to-end usage recipes including full iOS kernelcache symbolication, per-bundle processing, macOS KEXT analysis with shared project archives, and custom class reconstruction [README.md:39-96]().

Sources: `README.md:25-123`, `KC.py:1-41`

---

