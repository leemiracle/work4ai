<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/mcp-reversing-dataset · page 2 Experiment: mcp-job-security · fetched 2026-11-16 -->

# Experiment: mcp-job-security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-job-security/README.md](mcp-job-security/README.md)

</details>



## Purpose and Scope

The `mcp-job-security` experiment provides a controlled environment for analyzing a modified ELF binary (`transformed.elf`) using Model Context Protocol (MCP) reverse-engineering tools [mcp-job-security/README.md:7-19](). The primary objective of this experiment is to evaluate automated and semi-automated reverse-engineering workflows—specifically using Claude 3.7 Sonnet via Roo Code—on an ELF binary containing intentional distractions, decoy strings, and a standard flag-verification routine [mcp-job-security/README.md:7-23]().

This is a parent page designed to offer a high-level summary of the `transformed.elf` analysis. Detailed technical breakdowns, symbol layouts, findings, and tool logs have been delegated to specialized child pages.

Sources: [mcp-job-security/README.md:7-23]()

---

## High-Level Architecture and Analysis Flow

The analysis workflow for `mcp-job-security` connects high-level reverse-engineering objectives (Natural Language Space) directly to concrete ELF symbols, functions, and configuration routines (Code Entity Space). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["EntryPointEnumeration"]
        B["ControlFlowAnalysis"]
        C["RedHerringFiltering"]
    end

    subgraph "Code Entity Space"
        D["transformed.elf"]
        E["main"]
        F["Decrypt_Config_Buffer"]
        G["Encrypt_User_Data"]
    end

    A --> D
    B --> E
    C --> F
    C --> G

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Bridging natural language analysis goals to specific functions and symbols within `transformed.elf` [mcp-job-security/README.md:7-19]().*

Sources: [mcp-job-security/README.md:7-19]()

---

## Child Pages and Sub-Topics

To explore the `transformed.elf` experiment in depth, refer to the following child pages:

- **[transformed.elf Binary Structure](#2.1)** — Covers the ELF layout, imported symbols, critical functions (`main`, `Decrypt_Config_Buffer`, `Encrypt_User_Data`), and an inventory of embedded decoy strings designed to mislead automated analysis.
- **[Analysis Findings (report.md)](#2.2)** — Documents the evaluated entry points, control flow graphs for `main` and flag-validation routines, the recovered hardcoded flag, and a comprehensive red-herring catalog.
- **[Task History and Tool Trace](#2.3)** — Details the chronological trace of MCP tool interactions, including variable renames, type adjustments, and decompiler comments applied during the session.

Sources: [mcp-job-security/README.md:7-23]()

---

