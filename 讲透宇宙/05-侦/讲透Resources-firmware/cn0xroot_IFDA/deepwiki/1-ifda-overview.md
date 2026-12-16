<!-- source: DeepWiki mcp.deepwiki.com · repo cn0xroot/IFDA · page 1 IFDA Overview · fetched 2026-11-16 -->

# IFDA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROGRESS.md](PROGRESS.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [ifda/__init__.py](ifda/__init__.py)

</details>



The **IoT Firmware Deep Analysis (IFDA)** system is an automated platform for reverse engineering and vulnerability discovery in IoT firmware. It is designed to bridge the gap between raw firmware artifacts and actionable security intelligence by combining deep static analysis of binaries with filesystem-level audits.

IFDA follows a **hybrid architecture**: a high-performance **Python 3.10+ analysis core** handles the heavy lifting of disassembly and vulnerability scanning, while a **Go 1.22+ service layer** provides orchestration, a REST API, and a real-time web interface [README.md:41-47]().

### Key Capabilities

*   **Binary Reverse Engineering (FR-RE):** Multi-architecture disassembly (x86, ARM, MIPS) using Capstone, ELF parsing via `pyelftools`, and function boundary recovery for stripped binaries [README.md:51-53](), [PROGRESS.md:130-134]().
*   **Vulnerability Discovery (FR-VUL):** Detection of dangerous functions, intra-binary and cross-binary taint analysis, and broad CVE correlation via `cve-bin-tool` [README.md:27-34](), [README.md:54-54]().
*   **Inventory & Secrets (FR-INV):** Identification of hardcoded credentials, private keys, certificates, and sensitive configuration patterns [PROGRESS.md:47-52](), [README.md:27-34]().
*   **System Auditing:** Analysis of shell scripts for command injection, BusyBox applet auditing, and identification of network services (Web, SSH, FTP, etc.) [PROGRESS.md:8-15](), [PROGRESS.md:57-59]().
*   **Enrichment & Compliance:** Optional Ghidra integration for pseudocode generation and CycloneDX 1.5 SBOM export [README.md:67-68](), [README.md:115-116]().

---

### System Architecture

The following diagram illustrates how the Python analysis core and the Go service layer interact to process firmware.

**Figure 1: IFDA Hybrid Architecture & Data Flow**
```mermaid
graph TD
    subgraph "Go Service Layer (service/)"
        UI["Web UI (Alpine.js)"]
        API["REST API (api.go)"]
        Worker["Worker Pool (job.go)"]
        Store["ReportDB (reportdb.go)"]
        Triage["TriageStore (triage.go)"]
    end

    subgraph "Python Analysis Core (ifda/)"
        CLI["CLI (cli.py)"]
        Pipe["Pipeline (pipeline.py)"]
        RE["RE Engine (re/disasm.py)"]
        Vuln["Vuln Engine (vuln/taint.py)"]
        Inv["Inventory (inventory/secrets.py)"]
    end

    UI <--> API
    API <--> Worker
    Worker -- "exec subprocess" --> CLI
    CLI --> Pipe
    Pipe --> RE
    Pipe --> Vuln
    Pipe --> Inv
    
    CLI -- "@@IFDA@@ Events" --> Worker
    Pipe -- "AnalysisReport (model.py)" --> CLI
    CLI -- "JSON Result" --> Worker
    Worker --> Store
    Store <--> Triage
```
**Sources:** [README.md:21-39](), [ifda/__init__.py:8-10](), [PROGRESS.md:36-42]()

---

### Core Subsystems

#### 1. Python Analysis Core
The core is a library and CLI tool that executes the analysis pipeline. It assumes firmware extraction (FR-EXT) has already occurred and operates on a directory or a single ELF file [README.md:14-17](). It uses `ifda/model.py` as the primary data contract to ensure consistency across different analysis stages [README.md:44-46]().

#### 2. Go Orchestration Service
The service layer (found in `service/`) manages a job queue and a worker pool. It executes the Python CLI as a subprocess and monitors its `stderr` for `@@IFDA@@` progress events to provide real-time updates to the Web UI via Server-Sent Events (SSE) [README.md:41-47](), [README.md:58-60]().

#### 3. Web Interface
A single-page application built with Alpine.js that provides a dashboard for finding distributions, detailed binary mitigation views, and an interactive file explorer with syntax highlighting for scripts and configuration files [PROGRESS.md:30-32](), [PROGRESS.md:112-115]().

---

### Logical to Code Mapping

This diagram bridges the conceptual analysis stages to the specific Python modules and Go handlers that implement them.

**Figure 2: Logical Stage to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Analysis Stages"
        direction TB
        S1["ELF Loading"]
        S2["Disassembly"]
        S3["Taint Analysis"]
        S4["Secret Scanning"]
        S5["Service ID"]
    end

    subgraph "Code Entities (Python)"
        direction TB
        E1["ifda.loader.elf"]
        E2["ifda.re.disasm"]
        E3["ifda.vuln.taint"]
        E4["ifda.inventory.secrets"]
        E5["ifda.inventory.service_id"]
    end

    subgraph "API Endpoints (Go)"
        direction TB
        A1["GET /api/jobs/{id}/binaries"]
        A2["GET /api/jobs/{id}/findings"]
        A3["GET /api/jobs/{id}/services"]
    end

    S1 --> E1
    S2 --> E2
    S3 --> E3
    S4 --> E4
    S5 --> E5

    E1 -.-> A1
    E3 -.-> A2
    E5 -.-> A3
```
**Sources:** [README.md:27-34](), [PROGRESS.md:11-15](), [PROGRESS.md:28-29]()

---

### Detailed Documentation Sections

For deeper technical details, please refer to the following child pages:

*   **[Getting Started & Environment Setup](#1.1)**: Instructions for installing Python dependencies (`capstone`, `pyelftools`, `cve-bin-tool`), building the Go service, and configuring optional tools like Ghidra.
*   **[CLI Usage & Output Formats](#1.2)**: Comprehensive guide to the `ifda` command-line interface, including the `analyze` and `triage` subcommands and support for JSON, Markdown, and CycloneDX SBOM outputs.

---
**Sources:** [README.md:1-140](), [PROGRESS.md:1-140](), [ifda/__init__.py:1-14]()

---

