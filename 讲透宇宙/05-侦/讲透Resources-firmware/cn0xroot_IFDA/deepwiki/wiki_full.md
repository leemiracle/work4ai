# Page: IFDA Overview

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

# Page: Getting Started & Environment Setup

# Getting Started & Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ENVIRONMENT.md](ENVIRONMENT.md)
- [ifda/inventory/secrets.py](ifda/inventory/secrets.py)
- [pyproject.toml](pyproject.toml)
- [service/go.mod](service/go.mod)
- [service/start.sh](service/start.sh)

</details>



This page provides a comprehensive technical guide for establishing a functional **IoT Firmware Deep Analysis (IFDA)** environment. It details the installation of the Python-based analysis core, the Go orchestration service, and optional enrichment engines like Ghidra. The system is designed with **NFR-USE-1 (Graceful Degradation)** in mind: while core dependencies are mandatory, heavy components like Ghidra or specific cross-compilers are optional and will be skipped if not detected [ENVIRONMENT.md:18-21]().

## 1. Environment Architecture & Data Flow

The IFDA environment consists of a Python 3.10+ analysis core and a Go 1.22+ service layer. The Go service orchestrates the lifecycle of analysis jobs, while the Python core performs the heavy lifting of binary reverse engineering and vulnerability discovery.

### System Component Interaction
The following diagram illustrates how the environment components interact during setup and execution.

**Figure 1: IFDA Component Interaction & Environment Bindings**
```mermaid
graph TD
    subgraph "Python Core Space"
        [ifda.cli:main] -- "invokes" --> [ifda.pipeline:analyze]
        [ifda.pipeline:analyze] -- "uses" --> [capstone]
        [ifda.pipeline:analyze] -- "uses" --> [pyelftools]
        [ifda.pipeline:analyze] -- "optional" --> [cve-bin-tool]
        [ifda.pipeline:analyze] -- "optional" --> [Ghidra_Headless]
    end

    subgraph "Go Service Space"
        [service/main.go] -- "spawns" --> [ifda-service]
        [ifda-service] -- "executes" --> [ifda.cli:main]
        [ifda-service] -- "manages" --> [service/reports.db]
        [ifda-service] -- "persists" --> [service/users.json]
    end

    [OS_Environment] -- "GHIDRA_HOME" --> [ifda/re/decompile.py]
    [OS_Environment] -- "PATH" --> [cve-bin-tool]
```
**Sources:** [pyproject.toml:5-15](), [ENVIRONMENT.md:9-16](), [service/go.mod:1-16]()

---

## 2. Python Core Setup

The analysis core requires Python ≥ 3.10. Dependencies are managed via `setuptools` and defined in `pyproject.toml`.

### 2.1. Installation Steps
1. **Install Core Dependencies**:
   ```bash
   pip install -e .
   ```
   This installs `capstone` (disassembly), `pyelftools` (ELF parsing), and `cryptography` (secret analysis) [pyproject.toml:10-15]().

2. **Vulnerability Database (cve-bin-tool)**:
   IFDA relies on `cve-bin-tool` for broad CVE correlation (FR-VUL-1).
   ```bash
   pip install cve-bin-tool
   # Seed the local NVD/OSV cache (approx. 1GB)
   cve-bin-tool -u now -n json --disable-version-check /bin/true
   ```
   *Note: If `cve-bin-tool` is missing, the system falls back to the internal `ifda/data/vuln_db.json` [ENVIRONMENT.md:12-13]().*

### 2.2. Secret Scanning Engine
The secret scanner (`ifda/inventory/secrets.py`) utilizes regex signatures, entropy analysis, and optionally YARA.
* **YARA Support**: Install `yara-python` to enable rule-based scanning for provider tokens [ENVIRONMENT.md:27]().
* **Entropy Fallback**: The scanner uses `_ENTROPY_B64_MIN` (4.0) and `_ENTROPY_HEX_MIN` (3.2) to detect prefix-less secrets [ifda/inventory/secrets.py:77-78]().

**Sources:** [pyproject.toml:9-15](), [ENVIRONMENT.md:24-38](), [ifda/inventory/secrets.py:116-137]()

---

## 3. Go Service Layer Setup

The Go service (`ifda-service`) provides the REST API and Web UI. It requires **Go ≥ 1.22** due to reliance on newer `net/http` routing features [ENVIRONMENT.md:50-51]().

### 3.1. Building the Service
```bash
cd service
go build -o ifda-service .
```
The binary will be generated at `service/ifda-service`. Build artifacts are excluded via `.gitignore` [service/go.mod:1-5](), [.gitignore:9-11]().

### 3.2. Authentication Seeding & Triage Persistence
The service implements a secure-by-default authentication mechanism.

| Flag | Description | Behavior |
| :--- | :--- | :--- |
| `-user` / `-pass` | Initial Credentials | Seeds the first user in `users.json` if it doesn't exist [ENVIRONMENT.md:73-75](). |
| `-auth` | Enable Auth | Defaults to `true`. Requires login for all API/UI access [ENVIRONMENT.md:73](). |
| `-reset-pass` | Force Reset | Overrides existing passwords in `users.json`. Use only for recovery [ENVIRONMENT.md:84-87](). |

**Table 1: Service Startup Parameters**

**Sources:** [ENVIRONMENT.md:53-69](), [ENVIRONMENT.md:71-91](), [service/go.mod:1-16]()

---

## 4. Ghidra Decompile Enrichment (Optional)

Ghidra provides pseudocode enrichment for identified vulnerabilities (FR-RE-2). IFDA interacts with Ghidra via its `analyzeHeadless` mode [ENVIRONMENT.md:102-114]().

### 4.1. Installation Requirements
* **JDK vs JRE**: Ghidra requires a full **JDK** (specifically `javac`) to operate. A JRE-only environment will cause silent failures [ENVIRONMENT.md:135-143]().
* **Version**: JDK ≥ 17 is required for Ghidra 11.1.2+ [ENVIRONMENT.md:146-147]().

### 4.2. Headless Mode Configuration (TTY-less)
In CI/CD or Docker environments, Ghidra cannot prompt for the JDK path. You must manually override it in the launch properties:
```bash
# Edit /opt/ghidra/support/launch.properties
JAVA_HOME_OVERRIDE=/usr/lib/jvm/java-21-openjdk-amd64
```
**Sources:** [ENVIRONMENT.md:122-133](), [ENVIRONMENT.md:149-158]()

---

## 5. Verification & Test Fixtures

IFDA uses cross-compiled ELF binaries to validate multi-architecture support (ARM, MIPS, x86_64).

### 5.1. Test Environment Setup
To run the full test suite, install cross-compilers:
```bash
apt-get install -y gcc-mips-linux-gnu gcc-arm-linux-gnueabi
```
These allow `tests/test_core.py` to compile architecture-specific fixtures on the fly [ENVIRONMENT.md:94-96]().

### 5.2. Environment Validation Logic
The system uses environment variables to toggle heavy or live tests.

**Figure 2: Test Execution Flow & Environment Gates**
```mermaid
graph TD
    [pytest] --> [tests/conftest.py]
    [tests/conftest.py] -- "IFDA_DISABLE_CVE_BIN_TOOL=1" --> [Mock_CVE_Engine]
    [pytest] -- "IFDA_GHIDRA_TEST=1" --> [Live_Ghidra_Tests]
    [pytest] -- "IFDA_CVE_BIN_TOOL_TEST=1" --> [Live_CVE_Tests]
    
    subgraph "Detection Logic"
        [ifda/re/decompile.py] -- "check" --> [ghidra_available]
        [ifda/inventory/secrets.py] -- "check" --> [yara_available]
    end
```

**Verification Command:**
```bash
# Run core tests (skips slow live tests)
python3 -m pytest tests/ -q

# Run live Ghidra enrichment tests
IFDA_GHIDRA_TEST=1 python3 -m pytest tests/ -q -k decompile
```
**Sources:** [ENVIRONMENT.md:180-188](), [ENVIRONMENT.md:40-46](), [ifda/inventory/secrets.py:137]()

---

# Page: CLI Usage & Output Formats

# CLI Usage & Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [ifda/cli.py](ifda/cli.py)
- [ifda/report/__init__.py](ifda/report/__init__.py)
- [ifda/report/json_report.py](ifda/report/json_report.py)
- [ifda/report/markdown_report.py](ifda/report/markdown_report.py)
- [ifda/report/sbom.py](ifda/report/sbom.py)

</details>



The `ifda` command-line interface serves as the primary entry point for both manual analysis and the automated orchestration layer. It implements the scriptable surface required for firmware reverse engineering and vulnerability discovery. The CLI is responsible for executing the analysis pipeline, managing triage states, and serializing results into multiple industry-standard formats.

## CLI Subcommands

The CLI is structured into three primary subcommands defined in `ifda/cli.py` [ifda/cli.py:88-109]().

### 1. `analyze`
The core command used to process a target (either a single ELF binary or an extracted root filesystem directory). It orchestrates the full pipeline from loading to report generation [ifda/cli.py:90-100]().

| Flag | Description | Implementation |
|---|---|---|
| `target` | Positional argument: path to ELF or directory. | Passed to `analyze()` in `pipeline.py` [ifda/cli.py:31-32]() |
| `--json <path>` | Saves the canonical machine-readable report. | `write_json()` [ifda/report/json_report.py:10-12]() |
| `--md <path>` | Saves a human-readable Markdown summary. | `render_markdown()` [ifda/report/markdown_report.py:16-97]() |
| `--sbom <path>` | Saves a CycloneDX 1.5 SBOM. | `render_cyclonedx()` [ifda/report/sbom.py:17-62]() |
| `--triage <path>`| Loads existing triage states to mute findings. | Passed to `TriageStore` [ifda/vuln/__init__.py]() |
| `--progress` | Enables `@@IFDA@@` event streaming on stderr. | `_cmd_analyze` [ifda/cli.py:24-30]() |
| `--decompile` | Enables Ghidra-based pseudocode enrichment. | Passed to `analyze()` [ifda/cli.py:31-32]() |

### 2. `triage`
Updates the persistent triage state for a specific finding ID [ifda/cli.py:102-106](). This command modifies a JSON-backed store that the `analyze` command can later ingest to filter results.

### 3. `vulndb`
Reports the current coverage of the vulnerability correlation engines [ifda/cli.py:108-109](). It aggregates statistics from the internal curated database and the external `cve-bin-tool` if available [ifda/cli.py:63-83]().

---

## Output Formats

IFDA supports three distinct output formats, each serving a different stage of the vulnerability management lifecycle.

### JSON Report (Canonical)
The JSON output is the ground-truth data model defined in `ifda/model.py`. It contains every detail recovered during analysis, including binary mitigations, full call graphs, and taint paths [ifda/report/json_report.py:1-17]().

### Markdown Summary
Designed for human consumption, the Markdown report includes an executive summary with severity counts and detailed finding blocks [ifda/report/markdown_report.py:26-36](). It supports collapsible Ghidra pseudocode blocks and assembly snippets for evidence [ifda/report/markdown_report.py:69-91]().

### CycloneDX 1.5 SBOM
The Software Bill of Materials (SBOM) format aggregates detected components across all analyzed binaries [ifda/report/sbom.py:19-31](). Correlated CVEs are mapped directly to the `vulnerabilities` array in the CycloneDX schema, associating them with specific component references [ifda/report/sbom.py:34-47]().

**Data Flow: CLI to Output**
The following diagram illustrates how the `_cmd_analyze` function transforms the `AnalysisReport` model into various formats.

Title: CLI Report Generation Flow
```mermaid
graph TD
    subgraph "CLI_Layer [ifda/cli.py]"
        CMD["_cmd_analyze"]
        PROG["Progress Callback"]
    end

    subgraph "Core_Pipeline [ifda/pipeline.py]"
        PIPE["analyze()"]
    end

    subgraph "Report_Generators [ifda/report/]"
        JSON["json_report.py"]
        MD["markdown_report.py"]
        SBOM["sbom.py"]
    end

    CMD --> PIPE
    PIPE -- "AnalysisReport Object" --> CMD
    PIPE -- "Events" --> PROG
    
    CMD -- "to_dict()" --> JSON
    CMD -- "render_markdown()" --> MD
    CMD -- "render_cyclonedx()" --> SBOM

    JSON --> OUT1["report.json"]
    MD --> OUT2["report.md"]
    SBOM --> OUT3["sbom.json"]
```
Sources: [ifda/cli.py:22-53](), [ifda/report/json_report.py:10-17](), [ifda/report/markdown_report.py:16-17](), [ifda/report/sbom.py:17-18]()

---

## Progress Event Protocol (`@@IFDA@@`)

When the `--progress` flag is used, the CLI implements a specific protocol to communicate with the Go service layer. Instead of traditional logging, it emits line-delimited JSON objects on `stderr` [ifda/cli.py:24-30]().

### Protocol Specification
1. **Prefix:** Every progress line starts with the literal string `@@IFDA@@`.
2. **Payload:** A JSON object containing:
   - `stage`: The name of the current pipeline stage (e.g., `RE`, `VULN`, `INV`).
   - `step`: A description of the current sub-task.
   - `current`: Integer index of the current item being processed.
   - `total`: Total number of items in the current stage.
3. **Stream:** Events are flushed immediately to ensure the Go service's Server-Sent Events (SSE) stream remains responsive [ifda/cli.py:29]().

**System Interaction: Python Core to Go Service**
This diagram shows the bridge between the Python CLI and the Go orchestration layer.

Title: Go Service and Python CLI Interaction
```mermaid
graph LR
    subgraph "Go_Service [service/]"
        WORKER["worker.go"]
        SSE["api.go (SSE)"]
    end

    subgraph "Python_CLI [ifda/cli.py]"
        PROC["subprocess.Popen"]
        PARSE["_cmd_analyze"]
    end

    WORKER -- "exec: python3 -m ifda analyze --progress" --> PROC
    PARSE -- "sys.stderr.write('@@IFDA@@' + json)" --> WORKER
    WORKER -- "Parse JSON" --> SSE
    SSE -- "text/event-stream" --> UI["Web UI (Alpine.js)"]
```
Sources: [ifda/cli.py:27-29](), [README.md:41-47](), [README.zh-CN.md:36-40]()

---

## Vulnerability Database Introspection

The `vulndb` subcommand provides transparency into what the analyzer can detect. It distinguishes between the "Curated" database and the "Broad" coverage provided by `cve-bin-tool`.

| Database | Source | Purpose |
|---|---|---|
| **Curated** | `ifda/data/vuln_db.json` | High-confidence, manually verified IoT vulnerabilities used as a fallback [ifda/cli.py:72](). |
| **cve-bin-tool** | NVD, OSV, RedHat, etc. | Broad coverage of 350+ components (~1GB+ local DB) [ifda/cli.py:73-80](), [README.md:97-102](). |

The output of `ifda vulndb` is consumed by the Go service's `GET /api/vulndb` endpoint to populate the "CVE Vulnerability Database" view in the Web UI [ifda/cli.py:63-68]().

Sources: [ifda/cli.py:63-83](), [README.md:97-103]()

---

# Page: Analysis Pipeline

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/model.py](ifda/model.py)
- [ifda/pipeline.py](ifda/pipeline.py)

</details>



The IFDA analysis pipeline is a multi-stage orchestration engine defined in `ifda/pipeline.py`. It is designed to transform raw firmware artifacts—ranging from a single ELF binary to a fully extracted filesystem—into a structured `AnalysisReport`. 

The pipeline handles the transition from low-level binary parsing and disassembly to high-level vulnerability correlation and inventory generation. It is built to be resilient; failure in one stage (e.g., a specific binary failing to disassemble) does not halt the overall analysis of the target [ifda/pipeline.py:61-63]().

## Pipeline Orchestration

The entry point for the analysis is the `analyze()` function [ifda/pipeline.py:110-120](). It coordinates the sequence of execution and reports progress back to the Go service layer via a progress callback [ifda/pipeline.py:122-127]().

### System Flow Overview

The following diagram illustrates how data flows from the target input through the internal Python modules to produce the final data model.

**Analysis Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        TARGET["Target (Dir/ELF)"]
    end

    subgraph "ifda/pipeline.py [Orchestrator]"
        ITER["iter_binaries()"]
        UNIT["_analyze_unit()"]
        REPORT["AnalysisReport"]
    end

    subgraph "Core Subsystems"
        LOADER["ifda/loader/elf.py"]
        RE["ifda/re/disasm.py"]
        VULN["ifda/vuln/"]
        INV["ifda/inventory/"]
    end

    TARGET --> ITER
    ITER --> UNIT
    UNIT --> LOADER
    UNIT --> RE
    UNIT --> VULN
    
    UNIT --> REPORT
    INV --> REPORT
    VULN --> REPORT
```
Sources: [ifda/pipeline.py:110-210](), [ifda/model.py:218-241]()

## Execution Stages

The pipeline executes in a specific sequence to ensure that later stages (like cross-binary taint analysis) have the necessary metadata from earlier stages (like individual binary disassembly).

| Sequence | Stage | Description | Code Entity |
| :--- | :--- | :--- | :--- |
| 1 | **Enumeration** | Identifies all ELF files and scripts in the target. | `iter_binaries` [ifda/pipeline.py:86-108]() |
| 2 | **Unit Analysis** | Per-binary loading, mitigation detection, and disassembly. | `_analyze_unit` [ifda/pipeline.py:51-83]() |
| 3 | **Local Vuln** | Detection of dangerous functions and intra-binary taint. | `detect_taint_paths` [ifda/pipeline.py:76]() |
| 4 | **Global Analysis** | Cross-binary taint tracking and CVE correlation. | `detect_cross_binary_taint` [ifda/pipeline.py:151]() |
| 5 | **Inventory** | Secret scanning, BusyBox auditing, and service ID. | `scan_secrets` [ifda/pipeline.py:177]() |
| 6 | **Enrichment** | (Optional) Ghidra-based pseudocode generation. | `enrich_with_decompilation` [ifda/pipeline.py:204]() |

### Stage Linkage and Entity Mapping

The pipeline bridges the gap between raw files on disk and the `AnalysisReport` object by populating specialized dataclasses from `ifda/model.py`.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class AnalysisReport {
        +List~BinaryInfo~ binaries
        +List~Finding~ findings
        +List~FileEntry~ files
    }
    class BinaryInfo {
        +Mitigations mitigations
        +List~Function~ functions
        +List~Symbol~ symbols
    }
    class Finding {
        +String id
        +Severity severity
        +List~Evidence~ evidence
        +String pseudocode
    }
    class Evidence {
        +String binary
        +Int address
        +String snippet
    }

    AnalysisReport *-- BinaryInfo
    AnalysisReport *-- Finding
    BinaryInfo *-- Function
    Finding *-- Evidence
```
Sources: [ifda/model.py:72-140](), [ifda/model.py:218-241]()

## Major Subsystems

Detailed documentation for each phase of the pipeline is available in the following child pages:

### [ELF Loading & Binary Reverse Engineering](#2.1)
Covers the `load_elf` [ifda/loader/elf.py]() and `disassemble` [ifda/re/disasm.py]() logic. It explains how IFDA handles multi-architecture disassembly (Capstone), function boundary recovery, and exploit mitigation detection (NX, Canary, PIE) via `detect_mitigations` [ifda/re/mitigations.py]().

### [Vulnerability Detection](#2.2)
Focuses on the detection logic in `ifda/vuln/`. This includes intra-binary taint analysis, cross-binary call graph linking [ifda/vuln/crossbinary.py](), and CVE correlation using `cve-bin-tool` [ifda/vuln/cve_bin_tool.py]().

### [Inventory & Firmware Metadata](#2.3)
Describes the `FR-INV` phase. It details how IFDA extracts firmware metadata, including secret scanning [ifda/inventory/secrets.py](), BusyBox applet auditing [ifda/inventory/busybox_audit.py](), and network service identification.

### [Script & Filesystem Analysis](#2.4)
Explains the analysis of non-compiled files. This includes shell script command injection detection [ifda/scripts/shell.py]() and filesystem-level security checks (setuid bits, weak permissions) in `ifda/fs/hardening.py`.

### [Ghidra Decompile Enrichment](#2.5)
An optional post-processing stage. If enabled via the `--decompile` flag [ifda/pipeline.py:118](), the pipeline invokes Ghidra in headless mode to populate the `pseudocode` field of `Finding` objects [ifda/model.py:118]().

Sources: [ifda/pipeline.py:1-210](), [ifda/model.py:1-241]()

---

# Page: ELF Loading & Binary Reverse Engineering

# ELF Loading & Binary Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/loader/__init__.py](ifda/loader/__init__.py)
- [ifda/loader/elf.py](ifda/loader/elf.py)
- [ifda/re/__init__.py](ifda/re/__init__.py)
- [ifda/re/disasm.py](ifda/re/disasm.py)
- [ifda/re/mitigations.py](ifda/re/mitigations.py)

</details>



This page provides a deep dive into the Reverse Engineering (RE) phase of the IFDA pipeline. This phase is responsible for transforming raw ELF binaries into structured data models, including disassembly, call-graph reconstruction, and exploit mitigation auditing.

## ELF Parsing & Metadata Extraction

IFDA utilizes `pyelftools` within `ifda/loader/elf.py` to perform initial binary triage. This stage extracts critical architecture metadata and identifies the execution environment (e.g., specific `libc` flavor) required for subsequent analysis stages.

### Core Loading Logic
The primary entry point is `load_elf()` [[ifda/loader/elf.py:90-118]](), which populates a `BinaryInfo` object with:
*   **Architecture & Endianness**: Mapping `e_machine` and `EI_DATA` to canonical strings like `mips` or `arm` [[ifda/loader/elf.py:103-104]]().
*   **Library Identification**: Heuristics to distinguish between Shared Objects (`ET_DYN`) and Position Independent Executables (PIE) by checking for a defined `main` symbol [[ifda/loader/elf.py:105, 121-128]]().
*   **Libc Detection**: Scans imports and strings for signatures of `uclibc`, `musl`, or `glibc` [[ifda/loader/elf.py:60-68]]().
*   **Symbol Resolution**: Separates undefined symbols (imports) from globally-defined functions and objects (exports) [[ifda/loader/elf.py:144-172]]().

### Data Flow: Raw Binary to BinaryInfo
The following diagram illustrates how the `ifda/loader` subsystem transforms file-system artifacts into the `BinaryInfo` data model.

**ELF Metadata Extraction Flow**
```mermaid
graph TD
    subgraph "Filesystem Space"
        File["Binary File (e.g. /bin/busybox)"]
    end

    subgraph "Code Entity Space: ifda/loader/elf.py"
        LoadElf["load_elf()"]
        FileHashes["file_hashes()"]
        DetectLibc["_detect_libc()"]
        Symbols["_symbols()"]
        ExtractStrings["extract_strings()"]
    end

    subgraph "Data Model Space: ifda/model.py"
        BInfo["BinaryInfo Object"]
    end

    File --> LoadElf
    LoadElf --> FileHashes
    LoadElf --> Symbols
    LoadElf --> ExtractStrings
    ExtractStrings --> DetectLibc
    
    FileHashes -- "sha256/md5" --> BInfo
    Symbols -- "imports/exports" --> BInfo
    DetectLibc -- "libc type" --> BInfo
```
Sources: [ifda/loader/elf.py:90-118](), [ifda/loader/elf.py:41-49](), [ifda/loader/elf.py:60-68](), [ifda/loader/elf.py:144-172]()

---

## Multi-Architecture Disassembly

IFDA employs the Capstone engine via `ifda/re/disasm.py` to support cross-architecture disassembly. This is critical for IoT firmware, which frequently targets ARM, MIPS, and PowerPC.

### Architecture Configuration
The `_cs_for()` helper [[ifda/re/disasm.py:38-60]]() maps the `BinaryInfo` metadata to Capstone constants. It handles endianness by OR-ing the base mode with `CS_MODE_BIG_ENDIAN` or `CS_MODE_LITTLE_ENDIAN` [[ifda/re/disasm.py:56-59]]().

### Function Boundary Recovery
For stripped binaries where `.symtab` is missing, IFDA implements several recovery strategies:
1.  **Symbol-Defined Ranges**: Uses existing symbols from the symbol table if available [[ifda/re/disasm.py:124]]().
2.  **Discovery via Direct Calls**: The `_discover_entries()` function identifies potential function entry points by scanning for branch targets in executable regions [[ifda/re/disasm.py:127-130]]().
3.  **Linear Fallback**: If discovery fails, it falls back to treating entire executable sections as pseudo-functions [[ifda/re/disasm.py:139]]().

### ARM/Thumb-2 Interworking
ARM analysis requires specialized handling due to mode switching (interworking).
*   **Mapping Symbols**: The loader looks for `$a` (ARM) and `$t` (Thumb) symbols to switch modes mid-binary [[ifda/re/disasm.py:94]]().
*   **Heuristic Detection**: If mapping symbols are absent, `_detect_arm_default_thumb()` analyzes the code to determine the dominant mode [[ifda/re/disasm.py:99-101]]().
*   **Iterative Disassembly**: `_iter_arm_insns()` manages the switching between an ARM-mode decoder and a Thumb-mode decoder during the sweep [[ifda/re/disasm.py:150-153]]().

Sources: [ifda/re/disasm.py:38-60](), [ifda/re/disasm.py:63-101](), [ifda/re/disasm.py:123-140]()

---

## Import & Call-Site Resolution

A core goal of the RE phase is identifying calls to dangerous APIs (e.g., `system`, `strcpy`).

### Resolution Strategies
*   **PLT/GOT Mapping**: For x86/x86_64, `_plt_map()` correlates Procedure Linkage Table entries to imported symbol names [[ifda/re/disasm.py:106]]().
*   **MIPS Register Tracking**: MIPS binaries resolve calls through the Global Offset Table (GOT). The `_MipsResolver` class tracks register assignments (e.g., `lw t9, offset(gp)`) to identify the callee at a `jalr t9` instruction [[ifda/re/disasm.py:109, 165]]().
*   **ARM Veneers**: `_ArmResolver` handles tail-calls and interworking veneers to ensure the call graph remains connected [[ifda/re/disasm.py:105, 148, 166]]().

**Call Site Resolution Logic**
```mermaid
graph LR
    subgraph "Disassembly Engine"
        Insn["Capstone Instruction"]
    end

    subgraph "Resolution Logic: ifda/re/disasm.py"
        IsCall["_is_call()"]
        Target["_branch_target()"]
        MipsRes["_MipsResolver.feed()"]
        PltMap["plt_map lookup"]
    end

    subgraph "Output Model"
        CSite["CallSite Object"]
    end

    Insn --> IsCall
    IsCall -- "True" --> Target
    Target -- "vaddr" --> PltMap
    Insn -- "MIPS jalr" --> MipsRes
    
    PltMap --> CSite
    MipsRes --> CSite
```
Sources: [ifda/re/disasm.py:103-110](), [ifda/re/disasm.py:164-173]()

---

## Exploit Mitigation Detection

IFDA implements a `checksec`-style audit in `ifda/re/mitigations.py` to identify security features enabled during compilation.

| Mitigation | Detection Mechanism | Code Reference |
| :--- | :--- | :--- |
| **NX (No-Execute)** | Checks for `PT_GNU_STACK` segment and verifies the `PF_X` flag is absent. | [[ifda/re/mitigations.py:39-45]]() |
| **PIE** | Checks if the ELF type is `ET_DYN`. | [[ifda/re/mitigations.py:28]]() |
| **RELRO** | Checks for `PT_GNU_RELRO`. "Full" RELRO is identified via `DT_BIND_NOW` or `DF_BIND_NOW` flags. | [[ifda/re/mitigations.py:48-60]]() |
| **Stack Canary** | Scans symbols for `__stack_chk_fail` or `__stack_chk_guard`. | [[ifda/re/mitigations.py:19, 32]]() |
| **FORTIFY_SOURCE** | Scans for `_chk` suffixed variants of standard functions (e.g., `__memcpy_chk`). | [[ifda/re/mitigations.py:17-18, 33]]() |
| **Stripped** | Verifies the absence of the `.symtab` section. | [[ifda/re/mitigations.py:75-79]]() |

Sources: [ifda/re/mitigations.py:22-36](), [ifda/re/mitigations.py:39-60](), [ifda/re/mitigations.py:75-79]()

---

# Page: Vulnerability Detection

# Vulnerability Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/inventory/firmware_meta.py](ifda/inventory/firmware_meta.py)
- [ifda/vuln/__init__.py](ifda/vuln/__init__.py)
- [ifda/vuln/_nvd_patch.py](ifda/vuln/_nvd_patch.py)
- [ifda/vuln/backdoor.py](ifda/vuln/backdoor.py)
- [ifda/vuln/catalog.py](ifda/vuln/catalog.py)
- [ifda/vuln/config_audit.py](ifda/vuln/config_audit.py)
- [ifda/vuln/crossbinary.py](ifda/vuln/crossbinary.py)
- [ifda/vuln/cve.py](ifda/vuln/cve.py)
- [ifda/vuln/dangerous_funcs.py](ifda/vuln/dangerous_funcs.py)
- [ifda/vuln/findings.py](ifda/vuln/findings.py)
- [ifda/vuln/taint.py](ifda/vuln/taint.py)

</details>



The Vulnerability Detection subsystem (FR-VUL) implements a multi-layered approach to identifying security flaws in IoT firmware. It spans from simple signature-based checks to complex cross-binary call-graph analysis. The system is designed to operate entirely offline, satisfying requirement NFR-DEP-1, and utilizes a pluggable architecture for vulnerability databases and external tool adapters.

### Core Architecture and Data Flow

The detection pipeline is orchestrated by the `ifda/vuln` package, which aggregates results from specialized modules. These modules consume data from the RE phase (specifically `BinaryInfo` and `DisasmResult`) and produce standardized `Finding` objects.

#### Logic Flow: Detection Pipeline
The following diagram illustrates how the analysis flows from raw binary data to prioritized findings.

**Vulnerability Analysis Sequence**
```mermaid
graph TD
    subgraph "Input Space"
        A["BinaryInfo (ELF Metadata)"]
        B["DisasmResult (Call Sites)"]
        C["Filesystem Tree"]
    end

    subgraph "Detection Logic (ifda/vuln/)"
        D["dangerous_funcs.py"]
        E["taint.py"]
        F["crossbinary.py"]
        G["cve.py / cve_bin_tool.py"]
        H["config_audit.py"]
        I["backdoor.py"]
    end

    A --> D
    B --> D
    B --> E
    A & B --> F
    A --> G
    C --> H
    C --> I

    subgraph "Result Processing"
        J["prioritize() (findings.py)"]
        K["TriageStore.apply()"]
        L["AnalysisReport"]
    end

    D & E & F & G & H & I --> J
    J --> K
    K --> L
```
Sources: `ifda/vuln/__init__.py:1-21`(), `ifda/vuln/findings.py:11-17`()

---

### Unsafe API and Taint Analysis

The system identifies insecure coding patterns through three distinct levels of depth:

1.  **Dangerous Function Detection (`dangerous_funcs.py`)**: Locates calls to historically vulnerable C library functions (e.g., `strcpy`, `system`). It provides two signals: precise call-site evidence and coarse import-presence fallback for unsupported architectures [ifda/vuln/dangerous_funcs.py:1-9]().
2.  **Intra-Binary Taint Analysis (`taint.py`)**: Uses a lightweight BFS over the local call graph to find paths between untrusted **Sources** (e.g., `recv`, `getenv`) and dangerous **Sinks** (e.g., `popen`, `sprintf`) [ifda/vuln/taint.py:1-12]().
3.  **Cross-Binary Taint Tracking (`crossbinary.py`)**: Addresses the "CGI-to-Library" RCE pattern by building a global call graph. It links imported symbols in one binary to exported functions in another to track data flow across shared library boundaries [ifda/vuln/crossbinary.py:1-12]().

#### Taint Logic Mapping
This diagram bridges the conceptual "Taint Flow" to the specific code entities in the `catalog.py` and `taint.py` modules.

**Taint Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Untrusted Input"]
        P1["Call Path"]
        SK1["Vulnerable Execution"]
    end

    subgraph "Code Entity Space (ifda/vuln/)"
        S2["SOURCES (catalog.py)"]
        P2["_reachable_sinks() (taint.py)"]
        SK2["SINKS (catalog.py)"]
    end

    S1 --- S2
    P1 --- P2
    SK1 --- SK2

    S2 -->|"BFS (max_depth=6)"| P2
    P2 --> SK2
```
Sources: `ifda/vuln/catalog.py:47-73`(), `ifda/vuln/taint.py:72-91`(), `ifda/vuln/crossbinary.py:69-105`()

---

### CVE Correlation

IFDA provides two methods for identifying known vulnerabilities:

*   **Native Correlation (`cve.py`)**: Extracts a coarse SBOM by matching binary strings against `_BANNERS` (e.g., BusyBox, OpenSSL, Dropbear) [ifda/vuln/cve.py:21-27](). These are matched against an offline database `vuln_db.json` [ifda/vuln/cve.py:47-51]().
*   **cve-bin-tool Adapter (`cve_bin_tool.py`)**: An optional wrapper for the external `cve-bin-tool`. It includes a runtime patch (`_nvd_patch.py`) to fix upstream bugs in NVD API synchronization and CVSS parsing [ifda/vuln/_nvd_patch.py:1-29]().

| Component | Detection Pattern | Source File |
| :--- | :--- | :--- |
| BusyBox | `BusyBox v([0-9]+\.[0-9]+...)` | [ifda/vuln/cve.py:22]() |
| OpenSSL | `OpenSSL ([0-9]+\.[0-9]+\.[0-9]+[a-z]?)` | [ifda/vuln/cve.py:24]() |
| Dropbear | `[Dd]ropbear[ _]v?([0-9]{4}\.[0-9]+)` | [ifda/vuln/cve.py:23]() |

Sources: `ifda/vuln/cve.py:21-27`(), `ifda/vuln/cve_bin_tool.py:1-29`()

---

### Config Auditing and Backdoor Detection

Beyond binary analysis, IFDA scans the extracted filesystem for architectural and configuration weaknesses.

#### Config Hardening (`config_audit.py`)
This module scans files identified by `is_config_file` for insecure-by-default settings [ifda/vuln/config_audit.py:101-127](). It uses a curated set of regex patterns to find:
*   Enabled Telnet/Anonymous FTP services [ifda/vuln/config_audit.py:61-71]().
*   Default SNMP community strings ("public"/"private") [ifda/vuln/config_audit.py:79-82]().
*   Disabled TLS certificate verification (`InsecureSkipVerify`) [ifda/vuln/config_audit.py:83-89]().

#### Backdoor Detection (`backdoor.py`)
This module detects "shadowing" backdoors. In embedded Linux, utilities like `sh` or `login` are typically symlinks to `busybox`. A standalone ELF binary using one of these names when BusyBox is present is flagged as a potential backdoor [ifda/vuln/backdoor.py:1-15]().

**Backdoor Detection Logic**
```mermaid
graph TD
    START["scan_backdoors()"] --> BUSY["Check if 'busybox' exists"]
    BUSY -- "No" --> EXIT["Return Empty"]
    BUSY -- "Yes" --> WALK["Walk Filesystem"]
    WALK --> NAME{"Filename in _APPLETS?"}
    NAME -- "Yes" --> TYPE{"Is Symlink?"}
    TYPE -- "No" --> HIGH["Severity: HIGH (Standalone Binary)"]
    TYPE -- "Yes" --> TARGET{"Target is 'busybox'?"}
    TARGET -- "No" --> LOW["Severity: LOW (Symlink Bypass)"]
    TARGET -- "Yes" --> OK["Ignore"]
```
Sources: `ifda/vuln/backdoor.py:60-106`(), `ifda/vuln/backdoor.py:44-57`()

---

### Triage and Prioritization

Findings are prioritized using `prioritize()`, which sorts by `Severity` and then `Confidence` [ifda/vuln/findings.py:11-17]().

To ensure analyst efforts are not lost between scans, the `TriageStore` class persists decisions (e.g., marking a finding as `FALSE_POSITIVE`) based on the finding's unique `fingerprint()` [ifda/vuln/findings.py:20-41](). This fingerprint is generated from the finding's core attributes, ensuring that if the same vulnerability is found in a subsequent scan, the previous triage state is automatically applied [ifda/vuln/findings.py:33-38]().

Sources: `ifda/vuln/findings.py:1-51`()

---

# Page: Inventory & Firmware Metadata

# Inventory & Firmware Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/inventory/__init__.py](ifda/inventory/__init__.py)
- [ifda/inventory/busybox_audit.py](ifda/inventory/busybox_audit.py)
- [ifda/inventory/firmware_meta.py](ifda/inventory/firmware_meta.py)
- [ifda/inventory/secrets.py](ifda/inventory/secrets.py)
- [ifda/inventory/service_id.py](ifda/inventory/service_id.py)
- [ifda/vuln/__init__.py](ifda/vuln/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



The **Inventory & Firmware Metadata (FR-INV)** phase is responsible for extracting high-level context from the firmware image. This stage moves beyond individual binary analysis to identify global characteristics such as embedded secrets, kernel versions, network service configurations, and a comprehensive file system audit.

## Secret Scanning & Entropy Analysis

The secret scanning engine ([ifda/inventory/secrets.py]()) identifies sensitive material across the entire extracted tree, including configuration files, scripts, and ELF binaries. It employs a multi-tiered detection strategy to balance precision with coverage.

### Detection Mechanisms
1.  **Signature Rules**: Uses `secret_rules.json` to identify provider-specific tokens (AWS, GitHub, JWT, etc.) via `apply_rules` [[ifda/inventory/secrets.py:162-163]()] [[ifda/inventory/secrets.py:57-60]()].
2.  **Pattern Matching**: Hardcoded regex patterns for PEM private keys [[ifda/inventory/secrets.py:28-34]()], Unix password hashes [[ifda/inventory/secrets.py:38-41]()], and credential assignments in scripts [[ifda/inventory/secrets.py:45-49]()].
3.  **Entropy Fallback**: For prefix-less random strings, the engine calculates Shannon entropy [[ifda/inventory/secrets.py:66-79]()].
4.  **YARA Integration**: Optionally invokes YARA rules if the `yara-python` package and `.yar` files are present [[ifda/inventory/secrets.py:135-137]()].

### False Positive Mitigation
To reduce noise, the engine implements a custom discriminator for C++ Itanium-mangled symbols, which often have high entropy but are not secrets [[ifda/inventory/secrets.py:81-89]()]. The `_looks_mangled` function checks for the specific `<length><identifier>` grammar of mangled names [[ifda/inventory/secrets.py:92-113]()].

**Sources:** [ifda/inventory/secrets.py:28-113](), [ifda/inventory/secrets.py:162-163]()

---

## Firmware Metadata Extraction

The `firmware_meta` module aggregates global attributes that define the firmware's environment.

### Kernel Version Detection
The `detect_kernel_version` function attempts to identify the Linux kernel version using three prioritized methods:
1.  **Banner Search**: Scanning for the "Linux version X.Y.Z" string in the raw bytes of all files [[ifda/inventory/firmware_meta.py:86-91]()].
2.  **Vermagic Sniffing**: Extracting the `vermagic` string from loadable kernel modules (`.ko` files) [[ifda/inventory/firmware_meta.py:32-137]()].
3.  **Path Inference**: Using the directory name in `lib/modules/<version>/` as a last-resort fallback [[ifda/inventory/firmware_meta.py:98-102]()].

### File Classification
Files are classified as configuration files via `is_config_file` based on extensions (`.conf`, `.ini`), basenames (`passwd`, `shadow`), or UCI path markers (`/config/`) [[ifda/inventory/firmware_meta.py:46-59]()]. For extensionless files, a content sniff looks for `config ` or `[` headers [[ifda/inventory/firmware_meta.py:79-80]()].

**Sources:** [ifda/inventory/firmware_meta.py:26-121](), [ifda/inventory/firmware_meta.py:46-80]()

---

## BusyBox Auditing

Since most IoT devices rely on BusyBox, the `audit_busybox` module performs a specialized audit to identify the device's capabilities and hardening posture.

### Logic Flow
1.  **Applet Recovery**: Recovers the list of compiled-in applets by matching tokens from `extract_strings()` against a `REFERENCE_APPLETS` list [[ifda/inventory/busybox_audit.py:20-27]()].
2.  **Hardening Check**: Identifies "missing" applets (e.g., absence of `telnetd`) to signal deliberate hardening or stripping [[ifda/inventory/busybox_audit.py:8-12]()].
3.  **Extra Commands**: Identifies standalone binaries in `bin/` and `sbin/` that are not symlinks to BusyBox [[ifda/inventory/busybox_audit.py:13-17]()].
4.  **Init Script Dump**: Collects the source code of scripts in `/etc/init.d/` for manual review [[ifda/inventory/busybox_audit.py:29-32]()].

**Sources:** [ifda/inventory/busybox_audit.py:1-98]()

---

## Network Service Identification

The `service_id.py` module identifies network daemons through static analysis rather than active scanning. It maps binaries to services and attempts to determine their configured ports.

### Service Mapping Logic
The system uses a list of `_Sig` signatures containing binary names and version-banner regexes [[ifda/inventory/service_id.py:51-124]()].

| Priority | Source for Port Identification |
| :--- | :--- |
| 1 | UCI-style config blocks (`option Port '22'`) [[ifda/inventory/service_id.py:12-13]()] |
| 2 | `inetd.conf` lines or `echo` statements in init scripts [[ifda/inventory/service_id.py:14-18]()] |
| 3 | Command-line flags (`-p PORT`) in init.d scripts [[ifda/inventory/service_id.py:19-20]()] |
| 4 | Well-known default ports (fallback) [[ifda/inventory/service_id.py:21-22]()] |

**Sources:** [ifda/inventory/service_id.py:1-124]()

---

## Data Flow Diagrams

### FR-INV Phase Execution
This diagram shows how the `inventory` package processes the target directory to produce the `AnalysisReport` metadata.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Firmware Image"]
        B["Secrets & Keys"]
        C["BusyBox Applets"]
        D["Network Services"]
    end

    subgraph "Code Entity Space"
        direction TB
        E["scan_secrets()"]
        F["audit_busybox()"]
        G["detect_services()"]
        H["detect_kernel_version()"]
        I["list_all_files()"]
        
        J["FileEntry"]
        K["ServiceInfo"]
        L["BusyboxAudit"]
    end

    A --> I
    A --> H
    B --> E
    C --> F
    D --> G

    E --> J
    G --> K
    F --> L
```
**Sources:** [ifda/inventory/__init__.py:4-13](), [ifda/model.py]()

### Secret Detection Pipeline
The logic flow for identifying sensitive data within a single file's text.

```mermaid
graph TD
    subgraph "Logic Flow"
        Start["_scan_text(path, text)"]
        PEM{"_PEM_PRIVATE Match?"}
        Rules{"apply_rules()"}
        Shadow{"_SHADOW Match?"}
        Entropy{"Entropy > Threshold?"}
        Mangle{"_looks_mangled?"}
    end

    subgraph "Code Entities"
        M1["_PEM_PRIVATE"]
        M2["_RULES (from secret_rules.json)"]
        M3["_SHADOW"]
        M4["_ENTROPY_B64_MIN"]
        M5["_looks_mangled()"]
    end

    Start --> PEM
    PEM -- Yes --> Result["Finding"]
    PEM -- No --> Rules
    Rules --> Shadow
    Shadow -- Yes --> Result
    Shadow -- No --> Entropy
    Entropy -- Yes --> Mangle
    Mangle -- No --> Result
    Mangle -- Yes --> Skip["Ignore"]
```
**Sources:** [ifda/inventory/secrets.py:151-200](), [ifda/inventory/secrets.py:92-113]()

---

# Page: Script & Filesystem Analysis

# Script & Filesystem Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/fs/__init__.py](ifda/fs/__init__.py)
- [ifda/fs/hardening.py](ifda/fs/hardening.py)
- [ifda/scripts/__init__.py](ifda/scripts/__init__.py)
- [ifda/scripts/langs.py](ifda/scripts/langs.py)
- [ifda/scripts/shell.py](ifda/scripts/shell.py)

</details>



The Script & Filesystem Analysis phase extends IFDA's detection capabilities beyond compiled ELF binaries to the interpreted scripts and filesystem configurations common in IoT firmware. This stage identifies command injection vulnerabilities in Shell, PHP, Python, and Lua scripts, while also auditing the filesystem for privilege escalation vectors and identifying the boot-time attack surface.

## 1. Shell Script Taint Analysis

The `ifda/scripts/shell.py` module implements a lightweight, two-pass static taint analysis for shell and CGI scripts. It focuses on identifying how untrusted data (e.g., CGI environment variables, NVRAM values) propagates into dangerous command sinks [ifda/scripts/shell.py:1-10]().

### Implementation Details
*   **Line Continuation Handling**: The `_join_continuations` function merges physical lines ending in `\` into logical lines to ensure that multi-line commands are analyzed as a single unit [ifda/scripts/shell.py:103-130]().
*   **Taint Propagation (Pass 1)**: The analyzer tracks variables assigned from `_UNTRUSTED` sources (like `QUERY_STRING` or `REMOTE_ADDR`) or through the `read` command [ifda/scripts/shell.py:26-38, 138-149]().
*   **Sink Detection (Pass 2)**: The module flags usage of `eval`, `sh -c`, and pipes to shell (`| sh`) when they consume tainted variables [ifda/scripts/shell.py:42-47, 153-187]().

### Logic Flow: Shell Taint Tracking
The following diagram illustrates how the `_analyze` function processes a script file.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Read Shell Script"] --> B["Identify Sources"]
        B --> C["Track Variable Flow"]
        C --> D["Detect Command Sinks"]
    end

    subgraph "Code Entity Space"
        B1["_UNTRUSTED regex"] -.-> B
        C1["_ASSIGN / _READ regex"] -.-> C
        D1["_EVAL / _SH_C / _PIPE_SHELL regex"] -.-> D
        
        E["_analyze()"] --> F["_join_continuations()"]
        F --> G["Pass 1: Populate 'tainted' set"]
        G --> H["Pass 2: Match sinks against 'tainted'"]
        H --> I["_mk() -> Finding"]
    end
```
**Sources**: [ifda/scripts/shell.py:133-193](), [ifda/scripts/shell.py:25-47]()

## 2. Web & Interpreter Script Injection

The `ifda/scripts/langs.py` module provides coverage for PHP, Python, and Lua scripts. It uses a "taint-lite" design where findings are categorized as **HIGH** severity if a known untrusted source is used, or **MEDIUM** if the sink argument is merely "dynamic" (contains non-literal content) [ifda/scripts/langs.py:1-13]().

### Language Support Matrix
| Language | Exts | Sources (Taint) | Sinks (Injection) |
| :--- | :--- | :--- | :--- |
| **PHP** | `.php`, `.inc` | `$_GET`, `$_POST`, `getenv` | `system`, `eval`, `include` |
| **Python** | `.py` | `flask.request`, `os.environ` | `os.system`, `subprocess(shell=True)`, `pickle.load` |
| **Lua** | `.lua` | `luci.http`, `os.getenv` | `os.execute`, `loadstring`, `dofile` |

**Sources**: [ifda/scripts/langs.py:64-144]()

### Dynamic Argument Detection
To reduce false positives from static strings, `_is_dynamic` strips string literals and "noise words" (e.g., `True`, `self`, `nil`) using `_strip_strings`. If the remaining text contains identifiers or variables, it is flagged as dynamic [ifda/scripts/langs.py:55-62]().

## 3. Filesystem Hardening & Audit

The `ifda/fs/hardening.py` module audits the extracted filesystem tree for misconfigurations that facilitate privilege escalation or tampering. It operates on file mode bits, ensuring analysis remains effective even if the extraction process lost UID/GID ownership information [ifda/fs/hardening.py:1-7]().

### Hardening Check Categories
*   **Privilege Escalation**: Detects `setuid`/`setgid` bits. Severity is escalated to **CRITICAL** if the binary is also world-writable, or **HIGH** if the binary is a known "GTFOBin" (e.g., `busybox`, `python`, `find`) [ifda/fs/hardening.py:106-122, 19-24]().
*   **Tampering Surface**: Flags world-writable executables (Severity: **HIGH**) and world-writable directories lacking the sticky bit (Severity: **MEDIUM**) [ifda/fs/hardening.py:93-104, 65-71]().
*   **Information Leakage**: Checks for world-readable sensitive files like `/etc/shadow` or private keys (`.pem`, `id_rsa`) [ifda/fs/hardening.py:125-136, 26-27]().
*   **Attack Surface Inventory**: Enumerates init scripts and service definitions (e.g., `/etc/init.d/`, `systemd`) to provide an inventory of code that runs at boot [ifda/fs/hardening.py:139-144, 30-31]().

### Filesystem Audit Implementation
The following diagram maps the filesystem scanning logic to the code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FS["Scan Filesystem Tree"] --> P["Check Permissions"]
        P --> S["Detect SUID/SGID"]
        P --> W["Detect World Writable"]
        FS --> I["Identify Init Scripts"]
    end

    subgraph "Code Entity Space"
        SCAN["scan_filesystem()"] --> WALK["os.walk()"]
        WALK --> CD["_check_dir()"]
        WALK --> CF["_check_file()"]
        
        CF --> S1["_DANGEROUS_SUID list"]
        CF --> S2["_SECRET_FILES / _KEY_SUFFIXES"]
        CF --> S3["_INIT_MARKERS"]
        
        S1 -.-> S
        S2 -.-> P
        S3 -.-> I
        
        CF --> MK["_mk() -> Finding"]
    end
```
**Sources**: [ifda/fs/hardening.py:34-50](), [ifda/fs/hardening.py:75-146](), [ifda/fs/hardening.py:19-31]()

## 4. Integration & Execution

The analysis is orchestrated through the `scan_scripts`, `scan_lang_scripts`, and `scan_filesystem` entry points. These functions return a list of `Finding` objects that are unified into the final `AnalysisReport` [ifda/scripts/__init__.py:8-11](), [ifda/fs/__init__.py:3-5]().

*   **File Iteration**: Both script and filesystem modules use `os.walk` but include safety limits (e.g., `max_files=20000`) to prevent infinite loops or excessive memory consumption on corrupted firmware images [ifda/scripts/shell.py:49-55](), [ifda/fs/hardening.py:34-42]().
*   **Inventory vs. Vulnerability**: Functions like `list_scripts` and `list_lang_scripts` allow the pipeline to record the presence of scripts in the inventory even if no specific vulnerability is detected [ifda/scripts/shell.py:67-79](), [ifda/scripts/langs.py:168-180]().

**Sources**: [ifda/scripts/shell.py:49-79](), [ifda/scripts/langs.py:149-180](), [ifda/fs/hardening.py:34-50]()

---

# Page: Ghidra Decompile Enrichment

# Ghidra Decompile Enrichment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/re/decompile.py](ifda/re/decompile.py)
- [ifda/re/ghidra_scripts/ifda_decompile.py](ifda/re/ghidra_scripts/ifda_decompile.py)

</details>



The Ghidra Decompile Enrichment module provides the optional high-fidelity reverse engineering path (FR-RE-2) for the IFDA pipeline. While the core analysis uses Capstone for disassembly, the decompile module wraps Ghidra's headless mode to generate C-like pseudocode for functions associated with identified vulnerabilities. This enrichment is designed to be "opt-in" due to its heavy resource consumption and relies on a graceful degradation strategy to ensure the pipeline continues even if Ghidra is unavailable.

## Overview and Purpose

Decompilation is triggered via the `--decompile` flag in the CLI or by setting `decompile=True` in the `analyze()` function [ifda/re/decompile.py:3-4](). Rather than decompiling entire binaries, IFDA uses a targeted approach: it only requests pseudocode for specific functions where findings (vulnerabilities or suspicious patterns) have already been detected [ifda/re/decompile.py:4-6]().

### Key Components
*   **`ifda/re/decompile.py`**: The Python wrapper that manages Ghidra's lifecycle, temporary projects, and subprocess orchestration [ifda/re/decompile.py:1-22]().
*   **`ifda/re/ghidra_scripts/ifda_decompile.py`**: A Jython script executed inside the Ghidra environment to perform the actual decompilation and export results as JSON [ifda/re/ghidra_scripts/ifda_decompile.py:1-9]().
*   **Headless Analyzer**: The `analyzeHeadless` utility provided by Ghidra used for non-interactive processing [ifda/re/decompile.py:93-94]().

Sources: [ifda/re/decompile.py:1-22](), [ifda/re/ghidra_scripts/ifda_decompile.py:1-9]()

---

## Technical Implementation

### Ghidra Discovery and Availability
At startup, the system probes for a valid Ghidra installation using `ghidra_available()` [ifda/re/decompile.py:52-53](). The discovery logic searches in the following order:
1.  The `$GHIDRA_HOME` environment variable [ifda/re/decompile.py:40-41]().
2.  Common installation paths: `/opt/ghidra`, `/usr/share/ghidra`, and `/usr/local/ghidra` [ifda/re/decompile.py:35-45]().
3.  The system `PATH` for the `analyzeHeadless` binary [ifda/re/decompile.py:46-49]().

### Subprocess Orchestration
The `decompile()` function manages the execution of the Ghidra headless analyzer. It creates a temporary directory to act as a Ghidra project workspace [ifda/re/decompile.py:95-97]().

#### Execution Bounds
To prevent Ghidra from stalling the entire analysis pipeline, two distinct timeouts are applied:
1.  **`-analysisTimeoutPerFile`**: Caps Ghidra's internal auto-analysis phase (e.g., data-type recovery). Default is 120 seconds [ifda/re/decompile.py:78, 102]().
2.  **Subprocess Timeout**: An outer Python-level kill signal if the Ghidra process hangs entirely. Default is 300 seconds [ifda/re/decompile.py:79, 108-110]().

### Data Flow: Python to Jython
The interaction between the IFDA core and the Ghidra script follows a strict JSON-based protocol.

| Step | Entity | Action |
| :--- | :--- | :--- |
| 1 | `decompile()` | Spawns `analyzeHeadless` with `-postScript ifda_decompile.py` [ifda/re/decompile.py:99-106]() |
| 2 | `ifda_decompile.py` | Initializes `DecompInterface` and opens the current program [ifda/re/ghidra_scripts/ifda_decompile.py:28-29]() |
| 3 | `ifda_decompile.py` | Iterates through `FunctionManager` and filters by the provided function list [ifda/re/ghidra_scripts/ifda_decompile.py:32-39]() |
| 4 | `ifda_decompile.py` | Calls `decompileFunction()` and extracts C code via `getC()` [ifda/re/ghidra_scripts/ifda_decompile.py:42-44]() |
| 5 | `ifda_decompile.py` | Writes `results.json` containing function names, addresses, and pseudocode [ifda/re/ghidra_scripts/ifda_decompile.py:55-60]() |
| 6 | `_parse_output()` | Parses the JSON back into Python dictionaries for finding enrichment [ifda/re/decompile.py:56-72]() |

Sources: [ifda/re/decompile.py:35-53](), [ifda/re/decompile.py:75-110](), [ifda/re/ghidra_scripts/ifda_decompile.py:18-60]()

---

## Enrichment Strategy

The `enrich_findings()` function is the primary entry point for the pipeline. It maps existing `Finding` objects to their corresponding pseudocode [ifda/re/decompile.py:122-124]().

### Target Resolution
The system identifies target functions by scanning the `evidence` list of every finding. If a finding contains evidence located in the current `binary_path` and specifies a `function` name, that function is added to the decompile queue [ifda/re/decompile.py:127-133]().

### Parallelism and Performance
While `ifda/re/decompile.py` handles a single binary at a time, the high-level `pipeline.py` utilizes a `ThreadPoolExecutor` to run these decompile tasks across multiple binaries in parallel. This mitigates the performance impact of Ghidra's JVM startup time.

### Graceful Degradation
If Ghidra is missing, the module returns an empty dictionary and logs a warning. This ensures that IFDA remains functional for users who do not require or cannot support a Ghidra/JDK installation (NFR-USE-1) [ifda/re/decompile.py:20-21, 91-92]().

Sources: [ifda/re/decompile.py:122-146](), [ifda/re/decompile.py:20-22]()

---

## System Architecture Diagrams

### Decompile Subprocess Workflow
This diagram illustrates how the Python `decompile` module invokes the Ghidra `analyzeHeadless` environment.

```mermaid
graph TD
    subgraph "Python_Space"
        A["enrich_findings()"] --> B["decompile()"]
        B --> C["subprocess.run(analyzeHeadless)"]
        D["_parse_output()"] --> E["Update Finding.pseudocode"]
    end

    subgraph "Ghidra_Headless_Process"
        C --> F["Ghidra Auto-Analysis"]
        F --> G["ifda_decompile.py (Jython)"]
        G --> H["DecompInterface.decompileFunction()"]
        H --> I["Write out_file (JSON)"]
    end

    I -.-> D
```
Sources: [ifda/re/decompile.py:99-115](), [ifda/re/ghidra_scripts/ifda_decompile.py:18-60]()

### Data Entity Mapping
This diagram bridges the Natural Language concept of "Pseudocode Enrichment" to the specific code entities in the `ifda/model.py` and `ifda/re/decompile.py` files.

```mermaid
classDiagram
    class Finding {
        +str pseudocode
        +list evidence
    }
    class Evidence {
        +str binary
        +str function
    }
    class DecompileModule {
        +enrich_findings(binary_path, findings)
        +decompile(path, functions)
        +_parse_output(data)
    }
    class GhidraScript {
        +getFunctionManager()
        +decompileFunction()
    }

    Finding "1" *-- "many" Evidence : contains
    DecompileModule ..> Finding : updates "pseudocode" field
    DecompileModule ..> Evidence : reads "function" name
    GhidraScript --|> DecompileModule : provides JSON output
```
Sources: [ifda/re/decompile.py:122-146](), [ifda/re/ghidra_scripts/ifda_decompile.py:32-52]()

---

# Page: Data Model & Rules Engine

# Data Model & Rules Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/model.py](ifda/model.py)
- [ifda/rules/__init__.py](ifda/rules/__init__.py)

</details>



The IFDA system relies on a strictly defined shared data model and an externalized rules engine to ensure consistency across its hybrid Python/Go architecture. The data model acts as the formal contract between the Python analysis stages and the Go service layer, while the rules engine provides a decoupled mechanism for updating detection signatures without modifying the core logic.

### Shared Data Model

The core of the IFDA pipeline is defined by a set of Python dataclasses in [ifda/model.py:1-6](). These classes serve as the single source of truth for all firmware analysis results, including binary metadata, vulnerability findings, and filesystem inventory.

The model is designed to be fully JSON-serializable, allowing the Go service to ingest analysis results directly into its SQLite reporting database [service/reportdb.go:1-10](). Key components of the model include:

*   **`AnalysisReport`**: The root container for a completed scan, aggregating binaries, findings, and metadata [ifda/model.py:228-245]().
*   **`BinaryInfo`**: Detailed RE results for a single ELF, including architecture, mitigations (NX, Canary, PIE), and resolved functions [ifda/model.py:72-91]().
*   **`Finding`**: A prioritized vulnerability result (FR-VUL-7) containing severity, confidence, and supporting evidence [ifda/model.py:104-119]().
*   **`FileEntry`**: A comprehensive listing of every file in the firmware tree, answering the "did the scan cover this" question for analysts [ifda/model.py:155-173]().

For a complete field-level reference of the schema, see **[Core Data Model (ifda/model.py)](#3.1)**.

#### Code Entity Mapping: Model & Persistence

The following diagram illustrates how the Python `Finding` entity transitions from the analysis space into the Go service's persistent storage.

**Entity Lifecycle: Finding to ReportDB**
```mermaid
graph LR
    subgraph "Python: ifda/model.py"
        A["Finding (Class)"] -- "fingerprint()" --> B["Finding ID (hex)"]
        A -- "to_dict()" --> C["JSON Object"]
    end

    subgraph "Go: service/reportdb.go"
        C -- "json.Unmarshal" --> D["report_meta (Table)"]
        D --> E["findings (Table)"]
        B -- "Primary Key" --> E
    end

    subgraph "Go: service/triage.go"
        B -- "Key" --> F["TriageStore (JSON)"]
    end
```
**Sources:** [ifda/model.py:104-140](), [service/reportdb.go:1-30](), [service/triage.go:1-15]()

---

### Signature Rules Engine

IFDA employs an externalized signature system (NFR-USE-2) to detect secrets, configuration weaknesses, and known vulnerabilities. This allows security researchers to update the detection surface (e.g., adding a new API key regex) without redeploying the entire application.

The system is split into three primary components:
1.  **Secret Rules**: Regex-based patterns defined in `ifda/data/secret_rules.json` and processed by the `Rule` engine [ifda/rules/engine.py:1-25]().
2.  **YARA Integration**: An optional bridge that activates if `yara-python` is installed, allowing the use of standard `.yar` files for complex binary pattern matching [ifda/rules/__init__.py:1-16]().
3.  **Vulnerability DB**: A curated offline fallback (`vuln_db.json`) for CVE correlation when live NVD access is unavailable [ifda/data/vuln_db.json:1-10]().

For details on rule schemas and the application logic, see **[Signature Rules & Data Files](#3.2)**.

#### Code Entity Mapping: Rules Processing

This diagram shows how the `engine.py` logic interacts with data files to produce findings during the analysis phase.

**Rule Application Flow**
```mermaid
graph TD
    subgraph "Data Files"
        SRJ["secret_rules.json"]
        VDB["vuln_db.json"]
        YAR["*.yar (Optional)"]
    end

    subgraph "Engine: ifda/rules/engine.py"
        LR["load_rules()"]
        AR["apply_rules()"]
        RY["run_yara()"]
    end

    SRJ --> LR
    LR --> AR
    YAR --> RY
    
    subgraph "Pipeline: ifda/pipeline.py"
        PL["Pipeline.run()"]
    end

    AR --> PL
    RY --> PL
    VDB --> PL
```
**Sources:** [ifda/rules/__init__.py:1-26](), [ifda/rules/engine.py:1-50](), [ifda/pipeline.py:1-40]()

---

### Triage Persistence & Fingerprinting

A critical feature of the data model is the `fingerprint()` method in the `Finding` class [ifda/model.py:120-140](). This algorithm generates a stable identity for a finding based on its location (binary, function, address) and rule ID, rather than its description or severity. 

This ensures that if an analyst marks a finding as "False Positive" in the Go Web UI, that decision persists even if the firmware is re-scanned or if the detector's description text is updated (FR-VUL-8). The Go service maps these fingerprints to the `TriageStore` to maintain state across job lifecycles.

**Sources:** [ifda/model.py:120-140](), [service/triage.go:1-20]()

---

# Page: Core Data Model (ifda/model.py)

# Core Data Model (ifda/model.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/model.py](ifda/model.py)
- [ifda/pipeline.py](ifda/pipeline.py)

</details>



The `ifda/model.py` module defines the shared data structures that form the contract between the analysis stages (Loader, RE, Vulnerability, and Inventory) and the orchestration/presentation layers (the Go service and the JSON report). These dataclasses ensure a consistent schema for firmware artifacts, findings, and metadata.

### Data Flow Overview

The analysis pipeline in `ifda/pipeline.py` populates these models sequentially. The `AnalysisReport` acts as the root container, which is eventually serialized to JSON and ingested by the Go service's `ReportDB`.

#### Code Entity to System Role Mapping
The following diagram illustrates how the Python dataclasses in `ifda/model.py` correspond to the logical entities within the IFDA system.

**Model Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Firmware Analysis Report"]
        B["Vulnerability Finding"]
        C["Binary Executable (ELF)"]
        D["Exploit Mitigations"]
        E["Software Component (SBOM)"]
        F["System Service"]
    end

    subgraph "Code Entity Space (ifda/model.py)"
        A1["[AnalysisReport]"]
        B1["[Finding]"]
        C1["[BinaryInfo]"]
        D1["[Mitigations]"]
        E1["[ComponentInfo]"]
        F1["[ServiceInfo]"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1
```
Sources: `ifda/model.py` [1-220](), `ifda/pipeline.py` [129-133]()

---

### Core Dataclasses

#### AnalysisReport
The top-level container for a complete scan. It aggregates all discovered binaries, scripts, findings, and metadata.
*   **Key Fields**: `target`, `tool_version`, `generated_at`, and lists for `binaries`, `findings`, `scripts`, `components`, etc.
*   **Source**: `ifda/model.py` [225-245]()

#### BinaryInfo
Represents a single ELF executable or library. It stores architectural details and the results of reverse engineering.
*   **Attributes**: `path`, `sha256`, `arch` (e.g., arm, mips), `endian`, `mitigations` (of type `Mitigations`), `functions`, and `strings`.
*   **Source**: `ifda/model.py` [72-91]()

#### Finding
A prioritized security result. This class is central to the triage system.
*   **Attributes**: `id` (generated via fingerprint), `vuln_class`, `severity`, `confidence`, `evidence` (list of `Evidence` objects), and `pseudocode` (populated if Ghidra is used).
*   **Source**: `ifda/model.py` [104-119]()

#### Evidence
Backing data for a `Finding`, pinning it to a specific location.
*   **Attributes**: `binary`, `function`, `address`, `snippet` (disassembly or code excerpt), and `taint_path` (for data-flow vulnerabilities).
*   **Source**: `ifda/model.py` [94-101]()

---

### Enums and Prioritization

IFDA uses standard enums to categorize findings and track their lifecycle.

| Enum | Values | Purpose |
| :--- | :--- | :--- |
| `Severity` | `INFO`, `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` | Defines the impact of a finding. |
| `TriageState` | `NEW`, `CONFIRMED`, `FALSE_POSITIVE`, `ACCEPTED_RISK` | Tracks analyst review status. |

The `SEVERITY_RANK` dictionary maps `Severity` levels to integers (0-4) to allow for numerical sorting and prioritization in the UI.
Sources: `ifda/model.py` [15-38]()

---

### Finding Identity and Triage Persistence

The `fingerprint()` method is critical for **FR-VUL-8** (Triage Persistence). It generates a stable 16-character hex ID that identifies a finding across different scan runs.

#### Fingerprint Algorithm
The algorithm ensures that if a binary is re-scanned, the same finding receives the same ID even if the description or severity is tweaked by the engine. It combines:
1.  The detector `rule` ID.
2.  The `vuln_class`.
3.  All `evidence` locations (Binary path + Function + Address + Code Snippet).
4.  Associated `cve_ids`.

```python
# Simplified logic from ifda/model.py:120-139
loc = ";".join(f"{e.binary}:{e.function}:{e.address:#x}:{e.snippet}" for e in self.evidence)
h = hashlib.sha256(f"{self.rule}|{self.vuln_class}|{loc}|{cves}".encode())
return h.hexdigest()[:16]
```

This persistence allows the Go service's `TriageStore` to re-apply `CONFIRMED` or `FALSE_POSITIVE` statuses to findings in subsequent reports.
Sources: `ifda/model.py` [120-139]()

---

### Serialization

The `to_dict()` helper function is used to convert the complex nested dataclasses into a JSON-serializable format. This is the primary method for passing data from the Python core to the Go service.

**Serialization Flow**
```mermaid
sequenceDiagram
    participant P as pipeline.py
    participant M as model.py (to_dict)
    participant G as Go Service (Ingest)
    
    P->>P: analyze(target)
    P->>M: report.to_dict()
    M->>M: asdict(obj) recursively
    M-->>P: JSON-compatible Dict
    P->>G: STDOUT (JSON Stream)
    G->>G: reportdb.Ingest()
```

The implementation uses Python's `asdict` but includes custom logic to handle `Enum` types (converting them to their string values) and `datetime` objects.
Sources: `ifda/model.py` [248-262](), `ifda/pipeline.py` [110-120]()

---

### Inventory and Audit Models

IFDA includes specialized models for firmware-specific inventory tasks:

*   **`Mitigations`**: Tracks exploit protections like `nx`, `canary`, `relro` (none/partial/full), and `pie`. [ifda/model.py:61-69]()
*   **`BusyboxAudit`**: Compares the firmware's BusyBox applets against a reference list to identify missing or extra commands. [ifda/model.py:198-208]()
*   **`ServiceInfo`**: Stores identified network services, their associated binary, and the confidence of the identification. [ifda/model.py:211-218]()
*   **`FileEntry`**: A flat listing of every file in the target, including `kind` (binary/script/symlink/other) and extracted `strings` for non-ELF files. [ifda/model.py:155-172]()

Sources: `ifda/model.py` [61-218]()

---

# Page: Signature Rules & Data Files

# Signature Rules & Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/data/__init__.py](ifda/data/__init__.py)
- [ifda/data/secret_rules.json](ifda/data/secret_rules.json)
- [ifda/data/vuln_db.json](ifda/data/vuln_db.json)
- [ifda/rules/__init__.py](ifda/rules/__init__.py)
- [ifda/rules/engine.py](ifda/rules/engine.py)
- [scripts/bootstrap_nvd_cache.py](scripts/bootstrap_nvd_cache.py)

</details>



The IFDA signature system provides an externalized, independently-updatable mechanism for vulnerability correlation and secret detection. By separating the signature logic from the core analysis engine, the system allows analysts to update detection patterns (e.g., new AWS token formats or newly published CVEs) without modifying the Python source code [ifda/rules/engine.py:4-7]().

## Secret Rules Engine

The native signature engine is responsible for identifying sensitive information (credentials, API tokens, keys) within firmware artifacts using regular expressions.

### Data Schema: `secret_rules.json`
The engine consumes rules defined in `ifda/data/secret_rules.json` following the `ifda-secret-rules/1` schema [ifda/data/secret_rules.json:1-4](). Each rule object contains:
*   **id**: Unique identifier for the signature (e.g., `aws-access-key`) [ifda/data/secret_rules.json:7]().
*   **regex**: The pattern used to match the token. Supports capture groups for precise extraction [ifda/data/secret_rules.json:12]().
*   **severity**: The assigned `Severity` enum value [ifda/data/secret_rules.json:10]().
*   **confidence**: A float representing the likelihood of a true positive [ifda/data/secret_rules.json:11]().

### Implementation: `engine.py`
The engine is implemented in `ifda/rules/engine.py`. It provides two primary functions for handling these rules:

| Function | Role |
| :--- | :--- |
| `load_rules()` | Reads the JSON file and compiles the `regex` strings into `re.Pattern` objects. It gracefully skips malformed rules [ifda/rules/engine.py:43-68](). |
| `apply_rules()` | Iterates through compiled rules against a target text. It uses a `redact` callback to ensure raw secrets are not stored in the final report [ifda/rules/engine.py:75-104](). |

**Secret Detection Flow**
"The diagram below illustrates the flow from the JSON rule definition to the generation of a redacted `Finding`."

```mermaid
graph TD
    subgraph "Data Space"
        JSON["secret_rules.json"]
    end

    subgraph "Code Entity Space (ifda/rules/engine.py)"
        LR["load_rules()"]
        AR["apply_rules()"]
        RC["Rule Class"]
    end

    JSON -->|Parse| LR
    LR -->|Instantiate| RC
    RC -->|Compiled Patterns| AR
    
    TEXT["File Content"] --> AR
    AR -->|Regex Match| REDACT["redact() Callback"]
    REDACT -->|Redacted Snippet| FIND["Finding Object"]
```
Sources: [ifda/rules/engine.py:32-104](), [ifda/data/secret_rules.json:1-106]()

## YARA Bridge

IFDA includes an optional bridge for YARA rules, providing compatibility with industry-standard signatures (such as those used in the EMBA S110 stage) [ifda/rules/engine.py:9-12]().

*   **Activation**: The bridge is dormant unless the `yara-python` library is installed and `.yar` or `.yara` files exist in `ifda/data/yara/` [ifda/rules/engine.py:111-118]().
*   **Execution**: The `run_yara()` function compiles all available source files into a single ruleset and matches them against the target file path [ifda/rules/engine.py:121-142]().
*   **Metadata Mapping**: It attempts to map YARA metadata fields (severity, description, vuln_class) directly to IFDA `Finding` attributes [ifda/rules/engine.py:145-161]().

Sources: [ifda/rules/engine.py:108-163]()

## Vulnerability Database (`vuln_db.json`)

The `ifda/data/vuln_db.json` file serves as a curated, offline fallback for CVE correlation [ifda/data/vuln_db.json:1-5](). It is used to identify known vulnerabilities in common IoT components when a live NVD connection is unavailable or for components that require specific manual mapping.

### Structure
The database is structured by component name, containing lists of CVE entries with version constraints:
*   **version_lt**: Matches versions strictly less than the specified string [ifda/data/vuln_db.json:7]().
*   **versions**: An explicit whitelist of vulnerable version strings [ifda/data/vuln_db.json:15]().

Sources: [ifda/data/vuln_db.json:1-25]()

## NVD Cache Bootstrapping

While IFDA can perform live NVD lookups via `cve-bin-tool`, the initial synchronization can be slow due to NVD API throttling [scripts/bootstrap_nvd_cache.py:5-9]().

### Bootstrap Script: `scripts/bootstrap_nvd_cache.py`
This utility accelerates environment setup by:
1.  **Downloading**: Fetching a pre-processed NVD 2.0 JSON snapshot from the Fraunhofer FKIE mirror [scripts/bootstrap_nvd_cache.py:41-47]().
2.  **Formatting**: Converting the mirror's flat structure into the format expected by `cve_bin_tool`'s `NVD_Source.format_data_api2()` [scripts/bootstrap_nvd_cache.py:64-65]().
3.  **Ingestion**: Directly populating the local SQLite cache (`~/.cache/cve-bin-tool/cve.db`) using `CVEDB.populate_db()` [scripts/bootstrap_nvd_cache.py:71-74]().

**NVD Bootstrap Data Flow**
"This diagram shows how external NVD data is ingested into the local environment."

```mermaid
graph LR
    subgraph "External"
        FKIE["FKIE NVD Mirror (GitHub)"]
    end

    subgraph "scripts/bootstrap_nvd_cache.py"
        DL["urllib.request"]
        FMT["NVD_Source.format_data_api2()"]
    end

    subgraph "Local Cache"
        DB["cve.db (SQLite)"]
    end

    FKIE -->|XZ Compressed JSON| DL
    DL -->|JSON Object| FMT
    FMT -->|Structured Rows| DB
```
Sources: [scripts/bootstrap_nvd_cache.py:1-80]()

---

# Page: Go Service Layer

# Go Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROGRESS.md](PROGRESS.md)
- [service/README.md](service/README.md)
- [service/go.mod](service/go.mod)

</details>



The **Go Service Layer** (`ifda-service`) is the orchestration tier of the IFDA hybrid architecture. It acts as a robust wrapper around the Python analysis core, providing a multi-user web interface, a job management system, and persistent storage for analysis results and triage decisions. While the Python core handles the "heavy lifting" of binary reverse engineering and vulnerability detection, the Go service manages the lifecycle of these tasks, concurrency, and data presentation.

```mermaid
graph TD
    subgraph "Go Service (ifda-service)"
        A["Web UI (Alpine.js)"] -- "REST API" --> B["API Handler (api.go)"]
        B -- "Submit" --> C["Worker Pool (job.go)"]
        C -- "Exec Subprocess" --> D["Python Core (ifda.cli)"]
        D -- "@@IFDA@@ Events" --> C
        C -- "Store Report" --> E[("SQLite (reportdb.go)")]
        B -- "Triage Updates" --> F["Triage Store (triage.go)"]
        B -- "Auth/Session" --> G["Auth Store (auth.go)"]
    end
    
    subgraph "Persistence"
        E
        F
        H[("Job Registry (jobs.json)")]
    end
```
**Sources:** [service/README.md:1-19](), [service/api.go:1-50]()

## Core Orchestration Role
The service's primary responsibility is to bridge the gap between the stateless Python CLI and a stateful, multi-user environment. It eliminates the need for a persistent Python daemon by using a subprocess execution model where the Go worker captures real-time progress via a specialized protocol.

- **Subprocess Wrapper**: The service invokes the Python core using `python3 -m ifda.cli analyze --progress` [service/README.md:10-14]().
- **Progress Parsing**: It monitors `stderr` for `@@IFDA@@<json>` lines to update job state without waiting for completion [service/README.md:16-19]().
- **Concurrency Control**: A configurable worker pool manages how many Python instances run simultaneously to prevent CPU exhaustion [service/README.md:30-33]().

## System Architecture & Components

### Job Lifecycle & Worker Pool
The service implements a state machine for analysis tasks: `queued → running → completed | failed | cancelled`. It features a deduplication cache that prevents redundant scans of the same firmware by fingerprinting the target path, size, and modification time.
- For details, see [Job Lifecycle & Worker Pool (#4.2)](#).

### Report Database (SQLite)
Unlike the Python core which outputs flat JSON files, the Go service ingests these reports into a structured SQLite database. This enables high-performance features like server-side pagination, complex filtering (e.g., finding all "Critical" vulnerabilities across all binaries), and statistical aggregation for the dashboard.
- For details, see [Report Database (SQLite)](#4.3).

### Authentication & Security
Access to the service is protected by a built-in authentication system. It supports PBKDF2-based password hashing, session management, and brute-force protection. The service can be seeded with initial credentials via CLI flags.
- For details, see [Authentication & Security (#4.4)](#).

### Triage & Persistence
Triage decisions (e.g., marking a finding as a "False Positive") are decoupled from the raw analysis reports. They are stored in a dedicated `TriageStore` and overlaid onto reports at runtime, ensuring that a decision made on one scan persists even if the firmware is re-scanned later.
- For details, see [Triage Persistence (#4.5)](#).

## Web Interface
The service embeds a single-page application (SPA) built with Alpine.js. This UI provides:
- **Real-time Dashboard**: Visual summaries of vulnerabilities, components, and network services [PROGRESS.md:27-32]().
- **Interactive Findings**: Filtering by severity, confidence, and triage state [service/README.md:103-108]().
- **Binary/Script Analysis**: Deep dives into mitigations (NX, Canary, PIE) and file content previews with syntax highlighting [PROGRESS.md:112-117]().

## Code Entity Map

The following diagram maps high-level service concepts to their specific Go implementations and data structures.

```mermaid
classDiagram
    class JobStore {
        <<service/job.go>>
        +Jobs map[string]*Job
        +Submit(target)
        +Cancel(id)
    }
    class ReportDB {
        <<service/reportdb.go>>
        +Ingest(report)
        +ListFindings(query)
        +GetSummary()
    }
    class AuthStore {
        <<service/auth.go>>
        +CheckLogin(user, pass)
        +CreateSession(user)
    }
    class TriageStore {
        <<service/triage.go>>
        +SetTriage(finding_id, state)
        +GetStates()
    }
    
    JobStore --> ReportDB : "triggers Ingest() on completion"
    JobStore --> TriageStore : "overlays states on GetReport()"
    JobStore ..> AuthStore : "requires session for POST /api/jobs"
```
**Sources:** [service/api.go:1-100](), [service/job.go:1-50](), [service/reportdb.go:1-50](), [service/triage.go:1-30](), [service/auth.go:1-40]()

## Child Pages
- [4.1 REST API Reference](#) — Complete documentation of all endpoints.
- [4.2 Job Lifecycle & Worker Pool](#) — Deep dive into the task execution engine.
- [4.3 Report Database (SQLite)](#) — Schema details and ingestion pipeline.
- [4.4 Authentication & Security](#) — Implementation of the security layer.
- [4.5 Triage Persistence](#) — How triage decisions are tracked and re-applied.

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/api.go](service/api.go)
- [service/api_test.go](service/api_test.go)

</details>



The IFDA Go service exposes a comprehensive REST API that facilitates job orchestration, real-time analysis monitoring, and deep inspection of firmware analysis results. This API serves as the primary interface for the Alpine.js frontend and external integrations, bridging the Go-based management layer with the Python-based analysis engine.

The API is implemented within the `API` struct in `service/api.go` [service/api.go:19-29](). It utilizes a standard `http.ServeMux` for routing and implements a custom middleware for session-based authentication.

### API Architecture and Routing

The API surface is divided into several functional groups: Job Lifecycle Management, Data Retrieval (Paginated), Triage/Mutation, and System Introspection.

#### Data Flow: API to Engine
The following diagram illustrates how a REST request flows through the `API` struct to interact with the underlying `Store`, `Worker`, and `ReportDB`.

**API Interaction Model**
```mermaid
graph TD
    subgraph "Client Space"
        "Browser/CLI"["Browser / CLI Client"]
    end

    subgraph "service/api.go [API Struct]"
        "Mux"["http.ServeMux"]
        "Auth"["auth() Middleware"]
        "Handlers"["Endpoint Handlers"]
    end

    subgraph "Core Service Logic"
        "Store"["Store (Job Registry)"]
        "Worker"["Worker (Subprocess Mgr)"]
        "ReportDB"["ReportDB (SQLite)"]
        "Triage"["TriageStore (Persistence)"]
    end

    "Browser/CLI" -- "HTTP Request" --> "Mux"
    "Mux" -- "Route Match" --> "Auth"
    "Auth" -- "Valid Token" --> "Handlers"
    
    "Handlers" -- "CRUD Jobs" --> "Store"
    "Handlers" -- "Control Jobs" --> "Worker"
    "Handlers" -- "Query Data" --> "ReportDB"
    "Handlers" -- "Update State" --> "Triage"
```
Sources: [service/api.go:19-29](), [service/api.go:42-58](), [service/api.go:60-92]()

---

### Job Lifecycle Endpoints

Jobs represent an analysis execution for a specific firmware target.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/jobs` | Submit a new analysis job. Requires `target` (path) and `decompile` (bool). |
| `GET` | `/api/jobs` | List all jobs in the `Store`. |
| `GET` | `/api/jobs/{id}` | Get metadata for a specific job (status, timestamps, error). |
| `POST` | `/api/jobs/{id}/pause` | Pause a running job via `SIGSTOP`. |
| `POST` | `/api/jobs/{id}/resume` | Resume a paused job via `SIGCONT`. |
| `POST` | `/api/jobs/{id}/stop` | Cancel a job via `SIGKILL`. |
| `DELETE` | `/api/jobs/{id}` | Remove a job and its associated data from the store. |

**Job Creation Implementation**
When `createJob` is called, the API checks the `Store` for an existing completed job with the same version-aware deduplication key (path, size, mtime). If found, it uses `reportDB.CopyJob` to clone results instantly [service/api.go:186-218]().

Sources: [service/api.go:65-85](), [service/api.go:186-218]()

---

### Real-time Progress (SSE)

The service provides a Server-Sent Events (SSE) stream for monitoring analysis progress.

*   **Endpoint:** `GET /api/jobs/{id}/events`
*   **Implementation:** `API.events` [service/api.go:417-450]()
*   **Mechanism:** It subscribes to a channel provided by `store.Subscribe(id)`. The `Worker` parses `@@IFDA@@` prefixed JSON lines from the Python subprocess stdout and pushes them into this channel.

**Event Data Shape:**
```json
{
  "stage": "RE",
  "step": "Disassembling binaries",
  "current": 45,
  "total": 100,
  "percent": 45.0
}
```
Sources: [service/api.go:79](), [service/api.go:417-450]()

---

### Paginated Data Endpoints

To handle large firmware reports, the API provides paginated access to the `ReportDB` (SQLite). All these endpoints support common query parameters:
*   `offset`: Starting row (default: 0)
*   `limit`: Number of rows (default: 50)
*   `all=1`: Bypass pagination to return all records (used for exports).

| Endpoint | Data Model | Filters / Parameters |
| :--- | :--- | :--- |
| `/api/jobs/{id}/findings` | `Finding` | `severity`, `category`, `q` (search) |
| `/api/jobs/{id}/binaries` | `BinaryInfo` | `q` (search) |
| `/api/jobs/{id}/scripts` | `ScriptInfo` | `q` |
| `/api/jobs/{id}/files` | `FileEntry` | `kind` (elf, script, config, secret, other) |
| `/api/jobs/{id}/components` | `ComponentInfo` | SBOM components |

**Implementation Detail:** These handlers call `reportDB.ListFindings`, `reportDB.ListBinaries`, etc., which construct dynamic SQL queries with `LIMIT` and `OFFSET` clauses.

Sources: [service/api.go:69-78](), [service/api.go:273-308]()

---

### Specialized Inspection Endpoints

#### File Content Preview
*   **Endpoint:** `GET /api/jobs/{id}/file-content?path=...`
*   **Logic:** Uses `readFilePreview` to safely read the first 32KB of a file.
*   **Security:** It verifies the file is a "regular file" (not a socket/device) to prevent hanging the service [service/api_test.go:10-14]().

#### Triage Mutation
*   **Endpoint:** `POST /api/jobs/{id}/triage`
*   **Body:** `{ "finding_id": "...", "state": "false_positive", "comment": "..." }`
*   **Logic:** Updates the `TriageStore` and calls `reportDB.SetTriageEverywhere`. This ensures that if the same finding (identified by fingerprint) appears in other jobs, the triage state is synchronized [service/api.go:452-482]().

#### VulnDB Introspection
*   **Endpoint:** `GET /api/vulndb`
*   **Purpose:** Returns the contents of the offline `vuln_db.json` used for CVE correlation when `cve-bin-tool` is unavailable.

Sources: [service/api.go:76](), [service/api.go:80](), [service/api.go:87](), [service/api.go:452-482]()

---

### Report Export Formats

The `/api/jobs/{id}/report` endpoint supports different formats via the `format` query parameter:

1.  **JSON (`format=json`):** Returns the raw `AnalysisReport` object.
2.  **Markdown (`format=md`):** Triggers a subprocess call to `ifda --report-only --md` to generate a human-readable summary.
3.  **SBOM (`format=sbom`):** Generates a CycloneDX 1.5 JSON SBOM.

**Subprocess Export Flow**
```mermaid
sequenceDiagram
    participant Client
    participant API as service/api.go [API.getReport]
    participant DB as service/reportdb.go
    participant Python as ifda/pipeline.py [CLI]

    Client->>API: GET /api/jobs/{id}/report?format=md
    API->>DB: ExportFull(jobID)
    DB-->>API: full_report.json (Temp File)
    API->>Python: exec("python3 -m ifda --report-only --md ...")
    Python-->>API: markdown_string
    API-->>Client: HTTP 200 (text/markdown)
```
Sources: [service/api.go:235-271](), [service/api.go:68]()

---

### Authentication and Security

If the service is started with the `-auth` flag, the `authStore` is initialized, and the `API.auth` middleware is active [service/api.go:42-58]().

1.  **Login (`POST /api/login`):** Requires a `username`, `password`, and a valid `captcha_id`/`captcha_answer` [service/api.go:108-138]().
2.  **CAPTCHA (`GET /api/captcha`):** Returns a base64-encoded PNG and a unique ID. Challenges are one-time use [service/api.go:96-99]().
3.  **Token Handling:** The middleware accepts tokens via the `Authorization: Bearer` header or the `token` query parameter (for `EventSource` and file downloads) [service/api.go:48-51]().

Sources: [service/api.go:42-58](), [service/api.go:61-64](), [service/api.go:96-138]()

---

# Page: Job Lifecycle & Worker Pool

# Job Lifecycle & Worker Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/vuln/cve_bin_tool.py](ifda/vuln/cve_bin_tool.py)
- [service/job.go](service/job.go)
- [service/job_test.go](service/job_test.go)
- [service/main.go](service/main.go)
- [service/triage.go](service/triage.go)

</details>



The IFDA service orchestrates the analysis pipeline by managing a pool of background workers that execute the Python core as a subprocess. It maintains a state machine for every job, handles real-time progress parsing, and implements a version-aware deduplication cache to optimize performance.

## Job State Machine

Every analysis task is represented by a `Job` struct [service/job.go:42-84](). The lifecycle transitions through the following states:

| Status | Description |
| :--- | :--- |
| `queued` | Job is created and waiting for an available worker in the pool. |
| `running` | A worker has picked up the job and the Python subprocess is active. |
| `paused` | The subprocess has been suspended via `SIGSTOP`. |
| `completed` | The subprocess exited with code 0 and results were ingested into the `ReportDB`. |
| `failed` | The subprocess exited with a non-zero code or the service encountered an internal error. |
| `cancelled` | The job was stopped by a user before completion (via `SIGKILL` if running). |

### State Transitions and Signals
*   **Pause/Resume**: Uses `syscall.SIGSTOP` and `syscall.SIGCONT` to suspend and resume the analysis subprocess [service/job.go:23]().
*   **Cancellation**: Uses `context.CancelFunc` to terminate the process tree. If the process is already running, it is killed; if it hasn't started, `context.CommandContext` prevents it from spawning [service/job.go:78-84]().

**Sources:** [service/job.go:21-34](), [service/job.go:78-84]()

## Worker Pool & Subprocess Management

The `Worker` [service/main.go:69]() manages a goroutine pool that consumes jobs from a channel. The number of concurrent workers is configurable via the `-workers` flag [service/main.go:23]().

### Subprocess Execution
When a worker picks up a job, it executes the Python core using `os/exec`. The command is constructed to invoke the `ifda` package with specific output paths for JSON, Markdown, and SBOM reports [service/main.go:46-51]().

### Progress Parsing (@@IFDA@@ Protocol)
The service monitors the subprocess's `stdout` using a `bufio.Scanner`. It looks for lines prefixed with `@@IFDA@@`, which contain JSON-encoded progress events [service/job.go:98-103]().
*   **Parsing**: The `progressEvent` struct captures the current `Stage`, `Pct` (percentage), and `Detail` [service/job.go:99-103]().
*   **Logging**: Every event is appended to the job's `Log` (up to `maxJobLog` entries) to provide a historical timeline of the analysis [service/job.go:72-72](), [service/job.go:96-96]().

**Sources:** [service/main.go:23-24](), [service/job.go:96-103](), [service/main.go:69-70]()

### Code-to-System Mapping: Job Execution
The following diagram bridges the Go service entities to the underlying system execution.

```mermaid
graph TD
    subgraph "Go Service Space"
        A["NewWorker()"] --> B["worker channel"]
        B --> C["Worker Goroutine"]
        C --> D["Job struct"]
        D --> E["exec.Command('python3', '-m', 'ifda', ...)"]
    end

    subgraph "Operating System Space"
        E --> F["Python Subprocess"]
        F -- "@@IFDA@@{...}" --> G["Stdout Pipe"]
        G -- "bufio.Scanner" --> H["progressEvent"]
        H --> I["Job.Log / Job.Status"]
        
        J["SIGSTOP / SIGCONT"] -.-> F
        K["SIGKILL (via context)"] -.-> F
    end
```
**Sources:** [service/main.go:69](), [service/job.go:21-34](), [service/job.go:78-84](), [service/job.go:98-103]()

## The Store & Dedup Cache

The `Store` acts as a job registry and persistence layer, backed by JSON files [service/job.go:105-125]().

### Persistence
*   **Job Records**: Each job is saved as a `<id>.json` file. On service restart, the `NewStore` function replays these files to rebuild the in-memory state [service/job.go:112](), [service/job.go:175]().
*   **Triage Integration**: The `TriageStore` persists analyst decisions (e.g., "False Positive") in `triage.json`. These decisions are keyed by the finding's fingerprint, allowing them to survive re-scans of the same binary [service/triage.go:29-38]().

### Version-Aware Deduplication
To prevent serving stale results after an analyzer update, the `Store` uses a version-aware `dedupKey` [service/job.go:117-124]().
*   **Key Composition**: `target path` + `file size` + `mtime` + `analyzerVersion` [service/main.go:167-176]().
*   **Analyzer Versioning**: The service detects the version by running `python3 -c "import ifda; print(ifda.__version__)"` at startup [service/main.go:167-176]().
*   **Cache Invalidation**: If the `analyzerVersion` changes (e.g., from `v1.0` to `v1.1`), the `dedupKey` changes, forcing a fresh scan even if the target file is byte-identical [service/job_test.go:15-47]().

**Sources:** [service/job.go:105-125](), [service/main.go:167-176](), [service/job_test.go:78-91](), [service/triage.go:29-38]()

## Component Interaction

The following diagram illustrates the flow of a job from creation through the worker pool and into the persistent stores.

```mermaid
sequenceDiagram
    participant API as "service/api.go"
    participant S as "service/job.go (Store)"
    participant W as "service/main.go (Worker)"
    participant P as "Python Subprocess"
    participant RDB as "service/reportdb.go"
    participant TS as "service/triage.go (TriageStore)"

    API->>S: Create(target, decompile)
    S->>S: Generate dedupKey(target, version)
    alt Cache Hit
        S-->>API: Return existing Job ID
    else Cache Miss
        S-->>API: Return new Job (StatusQueued)
        API->>W: Enqueue Job
    end

    W->>P: exec.Command(python3 -m ifda ...)
    loop Progress Events
        P->>W: "@@IFDA@@ {pct: 50, stage: 'VULN'}"
        W->>S: Update(Job.Progress, Job.Log)
    end
    P->>W: Exit 0 (JSON Report Generated)
    
    W->>TS: Snapshot() (Get existing triage)
    W->>RDB: Ingest(report.json, triage_overlay)
    W->>S: Update(StatusCompleted)
```
**Sources:** [service/job.go:105-125](), [service/triage.go:91-99](), [service/main.go:69-70](), [service/job.go:98-103](), [service/job_test.go:15-76]()

## Summary of Key Entities

| Entity | File | Responsibility |
| :--- | :--- | :--- |
| `Job` | `service/job.go` | Data model for a single analysis task and its log [service/job.go:42](). |
| `Store` | `service/job.go` | Registry that handles job persistence and dedup logic [service/job.go:110](). |
| `Worker` | `service/main.go` | Orchestrates the goroutine pool and subprocess lifecycle [service/main.go:69](). |
| `TriageStore` | `service/triage.go` | Manages analyst decisions and audit logs [service/triage.go:32](). |
| `progressEvent` | `service/job.go` | Internal structure for unmarshaling `@@IFDA@@` lines [service/job.go:99](). |

**Sources:** [service/job.go:42](), [service/job.go:110](), [service/main.go:69](), [service/triage.go:32](), [service/job.go:99]()

---

# Page: Report Database (SQLite)

# Report Database (SQLite)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/reportdb.go](service/reportdb.go)
- [service/reportdb_test.go](service/reportdb_test.go)

</details>



The Report Database (`ReportDB`) provides a persistent, queryable storage layer for analysis results. Unlike the job metadata (which is stored in flat JSON files), the detailed scan findings, binary info, and file inventories are stored in SQLite to support pagination, filtering, and efficient memory management for large firmware scans [service/reportdb.go:13-22]().

### Architecture & Schema

The database is designed with a serialized-write model. A `sync.Mutex` in the `ReportDB` struct ensures only one goroutine writes at a time, complementing SQLite's single-writer nature [service/reportdb.go:23-26](). The database uses **Write-Ahead Logging (WAL)** mode to allow concurrent readers while a write transaction is in progress [service/reportdb.go:76-79]().

#### Data Flow: Natural Language to Code Entity Space

The following diagram maps high-level analysis concepts to the specific Go types and SQLite tables that implement them.

**Diagram: Analysis Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Analysis Findings"]
        B["Binary Mitigations"]
        C["Firmware Metadata"]
        D["Triage Decisions"]
        E["Inventory"]
    end

    subgraph "Code Entity Space (Go & SQLite)"
        A --> T1["findings table"]
        A --> S1["rawFinding struct"]
        
        B --> T2["binaries table"]
        B --> S2["rawReport.Binaries (RawMessage)"]
        
        C --> T3["report_meta table"]
        C --> S3["rawReport struct"]
        
        D --> F1["SetTriageEverywhere()"]
        D --> F2["triageOverlay map"]
        
        E --> T4["files table"]
        E --> T5["components table"]
    end

    S1 -- "unmarshals to" --> T1
    S3 -- "unmarshals to" --> T3
    S2 -- "unmarshals to" --> T2
```
Sources: [service/reportdb.go:23-66](), [service/reportdb.go:167-171]().

#### Table Schema
The schema is managed via the `migrate()` function, which handles table creation and incremental column updates for older database files [service/reportdb.go:87-159]().

| Table | Primary Key | Purpose |
| :--- | :--- | :--- |
| `report_meta` | `job_id` | Global job stats: tool version, kernel, arch, file counts, and service summaries [service/reportdb.go:89-97](). |
| `findings` | `(job_id, id)` | Vulnerability details, severity, confidence, and triage state [service/reportdb.go:98-103](). |
| `binaries` | `(job_id, path)` | ELF-specific data (mitigations, symbols, strings) stored as JSON blobs [service/reportdb.go:106-109](). |
| `scripts` | `(job_id, path)` | Script-specific analysis results (shell, PHP, etc.) [service/reportdb.go:111-114](). |
| `components` | `(job_id, seq)` | SBOM data and detected software packages [service/reportdb.go:116-119](). |
| `files` | `(job_id, path)` | Complete file listing of the target directory for inventory [service/reportdb.go:124-127](). |

Sources: [service/reportdb.go:87-134](), [service/reportdb.go:143-158]().

### The Ingest Pipeline

The `Ingest()` function is the primary entry point for moving data from the Python core's JSON output into the SQLite database.

**Diagram: Ingest() Pipeline Logic**
```mermaid
sequenceDiagram
    participant P as Python Pipeline
    participant R as ReportDB.Ingest()
    participant T as SQL Transaction
    participant DB as SQLite File

    P->>R: JSON Bytes + Triage Overlay
    R->>R: Unmarshal to rawReport struct
    R->>T: Begin Transaction
    T->>DB: deleteJobRows() (Cleanup old data)
    loop For each finding
        R->>R: Apply triageOverlay (fingerprint -> state)
        R->>T: INSERT OR REPLACE INTO findings
    end
    T->>DB: INSERT INTO report_meta
    T->>DB: INSERT INTO binaries/scripts/files
    R->>T: Commit Transaction
    R-->>P: Return (bins, finds, highCrit counts)
```
Sources: [service/reportdb.go:167-200](), [service/reportdb.go:220-250]().

#### Finding Deduplication
A key feature of `Ingest()` is the use of `INSERT OR REPLACE`. This prevents crashes when the vulnerability scanner (e.g., `cve-bin-tool`) reports the same finding through multiple detection paths with the same fingerprint ID [service/reportdb_test.go:12-19](). The database keeps the last written version of the finding [service/reportdb_test.go:65-70]().

### Querying & Pagination

To prevent browser crashes on large scans, the database implements paginated fetching via `ListFindings()` and `ListBinaries()`.

*   **`paginateRaw` vs `listAllRaw`**: Internal helpers that determine whether to apply `LIMIT` and `OFFSET` clauses based on the `All` flag in the query [service/reportdb.go:480-510]().
*   **`FindingQuery`**: A filtering structure supporting severity filters, vulnerability class filters, and sorting by confidence or severity [service/reportdb.go:375-400]().
*   **`GetSummary()`**: Aggregates data from `report_meta` and `findings` to provide dashboard statistics, including `High/Critical` counts and network service tallies [service/reportdb.go:340-370]().

### Specialized Operations

#### Triage Persistence
`SetTriageEverywhere(jobID, findingID, state)` allows a user to update the triage status of a finding across the database. This ensures that once a finding is marked as "False Positive," that state is persisted in the `findings` table for that job [service/reportdb.go:530-550]().

#### Cache Hits (`CopyJob`)
When the worker pool detects a cache hit (identical firmware previously scanned), it calls `CopyJob(srcID, dstID)`. This performs a server-side SQL operation to clone all rows from the source job ID to the new job ID, avoiding the need to re-run the analysis pipeline or re-ingest the data [service/reportdb.go:560-600]().

#### Full Export
`ExportFull(jobID)` reconstructs the original full JSON report by querying all tables and re-aggregating the results into a `rawReport` structure. This is used for the CLI's `--json` output and the web UI's "Download Full Report" feature [service/reportdb.go:610-650]().

Sources: [service/reportdb.go:340-650](), [service/reportdb_test.go:79-149]().

---

# Page: Authentication & Security

# Authentication & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/auth.go](service/auth.go)
- [service/captcha.go](service/captcha.go)

</details>



The IFDA service implements a self-contained security architecture designed to operate in air-gapped or restricted environments. It avoids external dependencies for cryptographic operations and provides built-in protections against brute-force attacks and automated credential stuffing.

## Authentication Store (AuthStore)

The `AuthStore` manages user credentials and active sessions. It is designed to be zero-dependency, reimplementing necessary cryptographic primitives using only the Go standard library to maintain compatibility with the project's Go 1.22+ requirement [service/auth.go:15-20]().

### Password Hashing (PBKDF2-HMAC-SHA256)
Passwords are never stored in plaintext. IFDA uses **PBKDF2-HMAC-SHA256** for key derivation [service/auth.go:21-45]().
- **Iterations**: 100,000 rounds, providing a balance between security and login latency (~50-150ms) [service/auth.go:47]().
- **Salt**: A unique 16-byte random salt is generated for every user/password change [service/auth.go:116-118]().
- **Verification**: Uses `subtle.ConstantTimeCompare` to prevent timing attacks during password validation [service/auth.go:149]().

### Session Management
Sessions are maintained in-memory only. This ensures that a service restart invalidates all active sessions, preventing long-lived session secrets from persisting on disk [service/auth.go:73-76]().
- **Token**: 32-byte cryptographically secure random hex string [service/auth.go:163-165]().
- **TTL**: Sessions expire after 24 hours [service/auth.go:59]().

### Brute-Force Protection
The service tracks failed login attempts per username to defend against brute-force attacks [service/auth.go:61-64]().
- **Threshold**: 5 failed attempts [service/auth.go:70]().
- **Lockout**: 5-minute cooldown period [service/auth.go:71]().
- **Scope**: Lockouts are per-username rather than per-IP, ensuring reliability behind NAT or reverse proxies [service/auth.go:62-64]().

**Sources:** [service/auth.go:1-221]()

---

## Startup & Configuration Flags

Authentication behavior is controlled via CLI flags at service startup. These flags interact with the `AuthStore` to seed or reset credentials.

| Flag | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `-auth` | Path to the JSON authentication file. | Loads `userRecord` map from disk [service/auth.go:85-92](). |
| `-user` | Sets the default username for initial setup. | Used with `-pass` to seed the `AuthStore`. |
| `-pass` | Sets the password for the specified user. | Triggers `SetPassword` and persists to disk [service/auth.go:113-121](). |
| `-reset-pass` | Forces a password update for an existing user. | Overwrites existing `userRecord` with new salt/hash [service/auth.go:119](). |

The Web UI allows users to change their passwords, which invokes the `verify` method to confirm the current password before updating the `AuthStore` [service/auth.go:141-150]().

**Sources:** [service/auth.go:77-135]()

---

## CAPTCHA Challenge System

The `CaptchaStore` provides a secondary defense against automated credential stuffing. It generates numeric image challenges using a hand-rolled 5x7 bitmap font, eliminating the need for external font files or heavy image processing libraries [service/captcha.go:19-33]().

### Implementation Details
- **Challenge**: 5 random digits [service/captcha.go:36]().
- **Lifecycle**: One-time use; the entry is deleted immediately upon verification regardless of success [service/captcha.go:85-89]().
- **TTL**: Challenges expire after 5 minutes [service/captcha.go:35]().
- **Obfuscation**: The `renderCaptchaPNG` function applies background noise dots and random distortion lines to hinder basic OCR [service/captcha.go:109-122]().

### Data Flow: Authentication & CAPTCHA
The following diagram illustrates the interaction between the `AuthStore`, `CaptchaStore`, and the login process.

**Authentication Flow Logic**
```mermaid
sequenceDiagram
    participant U as "Web Frontend"
    participant C as "service/captcha.go:CaptchaStore"
    participant A as "service/auth.go:AuthStore"

    U->>C: Request New()
    C-->>U: Return (id, base64_png)
    
    Note over U: User enters credentials + CAPTCHA
    
    U->>A: Locked(username)?
    A-->>U: (0, false)
    
    U->>C: Verify(id, answer)
    C-->>U: true (consumes challenge)
    
    U->>A: Login(username, password)
    alt valid credentials
        A->>A: RecordSuccess(username)
        A-->>U: sessionToken
    else invalid credentials
        A->>A: RecordFailure(username)
        A-->>U: Unauthorized
    end
```
**Sources:** [service/auth.go:157-203](), [service/captcha.go:43-94]()

---

## Security Architecture Mapping

This diagram maps the security concepts to specific Go structures and functions within the codebase.

**Security Entity Map**
```mermaid
graph TD
    subgraph "Authentication Entities"
        AS["AuthStore struct (service/auth.go:77)"]
        UR["userRecord struct (service/auth.go:49)"]
        SI["sessionInfo struct (service/auth.go:54)"]
        LA["loginAttempts struct (service/auth.go:65)"]
    end

    subgraph "Security Functions"
        PBKDF2["pbkdf2() (service/auth.go:21)"]
        VERIFY["verify() (service/auth.go:141)"]
        REC_FAIL["RecordFailure() (service/auth.go:183)"]
    end

    subgraph "CAPTCHA Entities"
        CS["CaptchaStore struct (service/captcha.go:48)"]
        CPNG["renderCaptchaPNG() (service/captcha.go:96)"]
        DFONT["digitFont map (service/captcha.go:22)"]
    end

    AS --> UR
    AS --> SI
    AS --> LA
    UR --> PBKDF2
    VERIFY --> PBKDF2
    LA --> REC_FAIL
    CS --> CPNG
    CPNG --> DFONT
```
**Sources:** [service/auth.go:21-77](), [service/captcha.go:22-96]()

---

# Page: Triage Persistence

# Triage Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifda/vuln/cve_bin_tool.py](ifda/vuln/cve_bin_tool.py)
- [service/job.go](service/job.go)
- [service/main.go](service/main.go)
- [service/triage.go](service/triage.go)

</details>



The Triage Persistence system provides a mechanism for security analysts to record decisions (e.g., "Confirmed", "False Positive") that survive subsequent re-scans of the same firmware. By leveraging fingerprint-based identity, the system ensures that once a finding is triaged, that state is automatically applied whenever the same vulnerability is re-discovered in future analysis jobs (FR-VUL-8).

## TriageStore Implementation

The `TriageStore` in `service/triage.go` is the central authority for persisting triage states and maintaining an audit trail. It operates using two distinct files:
1.  **State File (`triage.json`)**: A JSON map of `finding_id` to its current `state` [service/triage.go:36]().
2.  **Audit Log (`triage.json.log.jsonl`)**: An append-only JSONL file recording every change event, including the actor and timestamp [service/triage.go:46]().

### Data Structures

| Structure | Role | Key Fields |
| :--- | :--- | :--- |
| `TriageStore` | In-memory cache and file manager | `state` (map), `log` (slice), `mu` (RWMutex) |
| `TriageEvent` | Individual audit log entry | `Time`, `FindingID`, `State`, `Actor` |

The `TriageStore` uses a `sync.RWMutex` to ensure thread-safe access during concurrent API requests and background ingestion [service/triage.go:33]().

### Triage Identity and Persistence Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        Decision["Analyst Decision"]
        Identity["Finding Identity"]
        Audit["Audit Trail"]
    end

    subgraph "Code Entity Space (service/triage.go)"
        Set["Set(findingID, state, actor)"]
        StateMap["state map[string]string"]
        Event["TriageEvent struct"]
        Persist["persist() / appendLog()"]
    end

    Decision --> Set
    Identity --> StateMap
    Audit --> Event
    Set --> StateMap
    Set --> Event
    StateMap --> Persist
    Event --> Persist
```
**Sources:** [service/triage.go:22-38](), [service/triage.go:69-85]()

## Data Flow: Triage During Ingestion

When a new analysis job completes, the `ReportDB.Ingest` process incorporates existing triage decisions so the UI reflects the current state of knowledge immediately.

1.  **Snapshotting**: Before ingestion, `ReportDB` calls `TriageStore.Snapshot()` to get a point-in-time copy of all known triage states [service/triage.go:91-99]().
2.  **Overlay**: During the SQL transaction in `reportdb.go`, the ingested findings are compared against this snapshot. If a finding's fingerprint (ID) exists in the snapshot, its state is updated from "new" to the persisted state [service/triage.go:87-90]().
3.  **Fingerprint Stability**: Because finding IDs are generated via a stable fingerprinting algorithm in the Python core (`ifda/model.py`), the `TriageStore` can correlate findings across different firmware versions or analysis runs.

### Triage Application Sequence
```mermaid
sequenceDiagram
    participant W as Worker (service/job.go)
    participant TS as TriageStore (service/triage.go)
    participant RDB as ReportDB (service/reportdb.go)

    W->>TS: Snapshot()
    TS-->>W: map[findingID]state
    W->>RDB: Ingest(report, triageOverlay)
    Note over RDB: Start Transaction
    loop For each finding in report
        RDB->>RDB: Lookup ID in triageOverlay
        alt Found
            RDB->>RDB: Insert with Persisted State
        else Not Found
            RDB->>RDB: Insert as 'new'
        end
    end
    Note over RDB: Commit Transaction
```
**Sources:** [service/triage.go:87-99](), [service/job.go:105-109]()

## Audit Logging and History

Every call to `Set()` generates a `TriageEvent` [service/triage.go:81](). This event is appended to the in-memory log and immediately flushed to the `.log.jsonl` file [service/triage.go:83]().

*   **Actor Attribution**: The `Actor` field is a free-text string provided by the web UI (stored in the browser's `localStorage`) to provide best-effort attribution for changes [service/triage.go:18-21]().
*   **State Reset**: Setting a state to "new" deletes the entry from the primary `state` map but still records a "new" event in the audit log to ensure the history is complete [service/triage.go:66-68]().
*   **API Access**: The `History(findingID)` function allows the REST API to retrieve the audit trail for a specific finding, sorted newest first [service/triage.go:103-114]().

## File System Persistence

The `TriageStore` uses two persistence strategies:
1.  **Atomic Write (`persist`)**: For the current state map, the store writes to a `.tmp` file and then renames it to the target path. This prevents data corruption during crashes [service/triage.go:116-128]().
2.  **O_APPEND (`appendLog`)**: For the audit log, the store uses `os.O_APPEND` to efficiently add new JSON lines without rewriting the entire history [service/triage.go:132-147]().

**Sources:** [service/triage.go:1-147](), [service/main.go:68]()

---

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/web/index.html](service/web/index.html)
- [service/web/login-bg.jpg](service/web/login-bg.jpg)
- [service/web/vendor/alpine.min.js](service/web/vendor/alpine.min.js)

</details>



The IFDA web frontend is a modern, responsive Single-Page Application (SPA) embedded directly within the Go service. It provides a comprehensive interface for managing analysis jobs, triaging vulnerabilities, and visualizing firmware composition. Built with **Alpine.js**, it prioritizes a lightweight footprint while delivering reactive state management and real-time updates.

## UI Architecture & Layout

The frontend is served from `service/web/index.html` [service/web/index.html:1-115]() and utilizes a split-pane design. The interface is divided into a persistent sidebar for job management and a main content area for detailed analysis views.

### Design System & Theming
The UI implements a robust theming engine with seven built-in color palettes (e.g., `midnight`, `ocean`, `nord`, `light`) [service/web/index.html:19-47](). These themes are applied via the `data-theme` attribute on the `<html>` element and persist across sessions using `localStorage` [service/web/index.html:8-13]().

### Navigation Structure
The main content area transitions between several high-level views based on the user's selection:
*   **Dashboard**: High-level summary of the firmware security posture.
*   **Findings**: Paginated, filterable list of detected vulnerabilities and secrets.
*   **Binaries**: Inventory of ELF files with mitigation analysis (NX, Canary, etc.).
*   **Files**: Complete filesystem browser with content previews.
*   **Specialized Audits**: Dedicated views for BusyBox applets, network services, and SBOM components.

## Backend Communication

The frontend interacts with the Go backend through a structured REST API and Server-Sent Events (SSE).

### API Integration
All requests are routed through a central `apiFetch` wrapper. This utility handles:
1.  **Authentication**: Automatically attaches the `Bearer` token from `localStorage` [service/web/index.html:17621-17631]().
2.  **Error Handling**: Intercepts `401 Unauthorized` responses to redirect users to the login screen [service/web/index.html:17628-17630]().
3.  **Pagination**: Manages `offset` and `limit` parameters for large datasets like Findings and Files [service/web/index.html:17645-17655]().

### Real-time Progress Tracking
For active analysis jobs, the frontend establishes an `EventSource` connection to the `/api/jobs/{id}/events` endpoint. This allows the UI to display live progress percentages and current stage names (e.g., "RE", "VULN") without polling [service/web/index.html:17720-17735]().

## Component Relationships

The following diagram illustrates how the frontend components (Alpine.js data objects) map to the backend API endpoints and the underlying Python data models.

### Frontend-to-Backend Mapping
```mermaid
graph TD
    subgraph "Frontend (Alpine.js Space)"
        UI["index.html"]
        JS["appState (Alpine.data)"]
        Triage["triageJob()"]
    end

    subgraph "Backend (Go Service Space)"
        API["service/api.go"]
        SDB["service/reportdb.go (SQLite)"]
        SSE["service/job.go (Events)"]
    end

    subgraph "Data Model (Python Space)"
        REP["ifda/model.py: AnalysisReport"]
        FND["ifda/model.py: Finding"]
    end

    UI -- "user actions" --> JS
    JS -- "GET /api/jobs/{id}/findings" --> API
    JS -- "POST /api/jobs/{id}/triage" --> Triage
    Triage -- "Update TriageState" --> API
    API -- "Query findings table" --> SDB
    SSE -- "@@IFDA@@ events" --> JS
    SDB -- "Maps to" --> REP
    REP -- "Contains" --> FND

    Sources["Sources: service/web/index.html, service/api.go, ifda/model.py"]
```

## Key UX Subsystems

### Syntax Highlighting & Sensitive Keywords
The frontend includes a custom `tokenize` function for the File Previewer. It provides syntax highlighting for common configuration and script formats while simultaneously highlighting "sensitive" keywords (e.g., `password`, `key`, `admin`) defined in a local dictionary [service/web/index.html:17780-17810]().

### Triage Workflow
Triage is a core feature of the UI. Users can change the `TriageState` (e.g., `To Triage`, `False Positive`, `Fixed`) for individual findings. These changes are sent to the `TriageStore` in the backend, where they are persisted based on the finding's unique fingerprint, ensuring they survive subsequent re-scans of the same firmware [service/web/index.html:17680-17700]().

### System Component Interaction
```mermaid
sequenceDiagram
    participant User
    participant Alpine as Alpine.js State
    participant API as Go API (service/api.go)
    participant Worker as Job Worker

    User->>Alpine: Click "Analyze"
    Alpine->>API: POST /api/jobs (Target Path)
    API->>Worker: Subprocess: ifda analyze
    Worker-->>API: @@IFDA@@ Progress Event
    API-->>Alpine: SSE (EventSource)
    Alpine->>User: Update Progress Bar
    Worker-->>API: Analysis Finished (JSON)
    API->>Alpine: status: completed
    Alpine->>API: GET /api/jobs/{id}/summary
    API-->>Alpine: Summary Statistics
    Alpine->>User: Render Dashboard
```
**Sources:** `service/web/index.html:17600-17750`, `service/api.go:100-250`

## Detailed Sub-Pages

For in-depth technical details on specific frontend areas, refer to the following child pages:

*   **[Dashboard & Reporting Views](#5.1)**: Details the implementation of the summary cards, paginated finding lists, binary mitigation chips, and the Compare Mode for diffing firmware versions.
*   **[Analysis Workflow & Frontend Architecture](#5.2)**: Covers the Alpine.js reactive logic, the parallel fetch sequence in `loadReport()`, and the security implementation of the `apiFetch` wrapper.

---
**Sources:**
*   [service/web/index.html:1-115]() (UI Structure and CSS)
*   [service/web/index.html:17621-17655]() (API Fetch and Auth logic)
*   [service/web/index.html:17720-17735]() (SSE Integration)
*   [service/web/index.html:17780-17810]() (Tokenization and Highlighting)

---

# Page: Dashboard & Reporting Views

# Dashboard & Reporting Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/web/index.html](service/web/index.html)

</details>



The IFDA frontend is a single-page application (SPA) built with Alpine.js that provides a multi-faceted interface for exploring firmware analysis results. It consumes the `ifda-service` REST API to present summary metrics, deep-dive vulnerability reports, binary mitigation audits, and filesystem explorations.

## Dashboard Summary

The Dashboard serves as the entry point for a selected analysis job. It aggregates high-level metrics from the `AnalysisReport` to provide an immediate security posture assessment.

### Implementation Details
The dashboard view is triggered when `currentTab === 'dashboard'` [service/web/index.html:125-130](). It displays four primary metric cards:
1.  **Findings Count**: Total vulnerabilities detected, categorized by severity (Critical, High, Medium, Low, Info).
2.  **Binary Count**: Total number of ELF binaries identified during the RE phase.
3.  **CVEs**: Count of known vulnerabilities correlated via the `vuln_db.json` or `cve-bin-tool` [service/web/index.html:430-445]().
4.  **Firmware Size**: Total footprint of the analyzed filesystem.

The data is sourced from the `GetSummary` function in the Go backend, which performs SQL aggregations over the `findings`, `binaries`, and `files` tables [service/reportdb.go:415-450]().

### Data Flow: Summary Generation
```mermaid
graph TD
    subgraph "Frontend (Alpine.js)"
        UI["Dashboard View"]
        Fetch["loadReport()"]
    end

    subgraph "Go Service (service/reportdb.go)"
        API["GET /api/jobs/{id}/summary"]
        SQL["GetSummary()"]
        Agg["SELECT COUNT(*), severity FROM findings..."]
    end

    UI --> Fetch
    Fetch --> API
    API --> SQL
    SQL --> Agg
    Agg --> UI
```
**Sources:** [service/web/index.html:420-460](), [service/reportdb.go:415-455]()

---

## Findings Explorer

The Findings tab is the primary interface for vulnerability triage. It supports server-side pagination, multi-attribute filtering, and sorting.

### Filtering and Sorting
The view utilizes the `FindingQuery` struct to pass parameters to the backend [service/reportdb.go:210-220]().
*   **Severity**: Filter by `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, or `INFO`.
*   **Triage State**: Filter by `O` (Open), `U` (Under Review), `F` (False Positive), or `R` (Resolved).
*   **Vuln Class**: Filter by category (e.g., `taint`, `crypto`, `secret`).
*   **Confidence Sorting**: Findings can be sorted by the analysis engine's confidence score to prioritize high-fidelity hits.

### Triage Interaction
Users can update the state of a finding directly from the UI. This triggers a `POST /api/triage` request [service/web/index.html:610-625](), which invokes `SetTriageEverywhere` in the backend [service/reportdb.go:480-495](). This ensures that if the same vulnerability fingerprint is found in other jobs, the triage decision is propagated [service/triage.go:40-60]().

**Sources:** [service/web/index.html:580-650](), [service/reportdb.go:210-250](), [service/triage.go:15-80]()

---

## Binaries & Mitigations

The Binaries tab provides a specialized view for ELF files, focusing on exploit mitigations and embedded strings.

### Mitigation Chips
For every binary, the UI displays "Mitigation Chips" representing the status of security features detected by `ifda/re/mitigations.py`:
*   **NX (No-Execute)**: Stack/Heap non-executable bit.
*   **Canary**: Stack smashing protection.
*   **RELRO**: Re-location Read-Only (Partial or Full).
*   **PIE**: Position Independent Executable.
*   **Fortify**: Use of `_chk` fortified libc functions.

### Strings Drill-down
Clicking a binary opens a modal that fetches embedded strings categorized by the analysis engine (e.g., URLs, IPs, Shell commands). This data is stored in the `BinaryInfo` model [ifda/model.py:115-130]().

**Sources:** [service/web/index.html:700-750](), [ifda/re/mitigations.py:10-100](), [ifda/model.py:110-140]()

---

## Filesystem & Code Preview

The Files tab allows users to navigate the analyzed firmware's directory structure.

### Kind Filtering
Files are classified into "Kinds" during the analysis phase:
*   **Config**: Files identified as configuration (e.g., `.conf`, `.ini`, `.xml`).
*   **Script**: Shell, Python, or Lua scripts.
*   **Binary**: ELF or other executable formats.
*   **Cert**: Cryptographic certificates or keys.

### Syntax Highlighting
The `tokenize` function in the frontend provides client-side syntax highlighting for file previews [service/web/index.html:1200-1250](). It uses a regex-based approach to identify keywords, strings, and comments without requiring heavy external libraries.

**Sources:** [service/web/index.html:800-850](), [service/web/index.html:1200-1260](), [ifda/inventory/firmware_meta.py:50-80]()

---

## Specialized Views

### BusyBox Audit
A dedicated view for `BusyBox` binaries that lists all compiled-in applets. This is crucial for identifying "Living off the Land" (LotL) binaries like `nc`, `tftp`, or `telnetd` that may be leveraged by attackers [ifda/inventory/busybox_audit.py:15-45]().

### Services View
Displays identified network services and listening ports based on configuration file analysis and binary string extraction [ifda/inventory/service_id.py:20-60]().

### SBOM / Components
The Software Bill of Materials (SBOM) view lists third-party components and libraries. It maps detected versions to known CVEs using the `ComponentInfo` data model [ifda/model.py:180-200]().

**Sources:** [ifda/inventory/busybox_audit.py:1-50](), [ifda/inventory/service_id.py:1-70](), [ifda/model.py:170-210]()

---

## Compare Mode (Firmware Diffing)

Compare Mode allows a side-by-side comparison of two analysis jobs. This is primarily used for regression testing or analyzing firmware updates.

### Implementation
When `compareMode` is active, the frontend fetches two reports and highlights:
1.  **New Findings**: Vulnerabilities present in the "Target" but not the "Base".
2.  **Fixed Findings**: Vulnerabilities present in the "Base" but not the "Target".
3.  **Mitigation Changes**: Binaries that have gained or lost security features (e.g., a binary compiled without PIE in a newer version).

The diffing engine relies on the `fingerprint()` method of the `Finding` class to identify identical vulnerabilities across different versions [ifda/model.py:90-105]().

### Code-to-System Mapping: Comparison Logic
```mermaid
graph LR
    subgraph "Frontend Logic"
        Cmp["toggleCompare()"]
        Diff["computeDiff()"]
    end

    subgraph "Data Entities (ifda/model.py)"
        F1["Finding A (Hash X)"]
        F2["Finding B (Hash X)"]
        F3["Finding C (Hash Y)"]
    end

    Cmp --> Diff
    Diff -- "Match by Fingerprint" --> F1
    F1 -.-> F2
    Diff -- "Unique" --> F3
```
**Sources:** [service/web/index.html:1000-1100](), [ifda/model.py:85-110]()

---

# Page: Analysis Workflow & Frontend Architecture

# Analysis Workflow & Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/web/index.html](service/web/index.html)

</details>



This page details the internal architecture of the IFDA single-page application (SPA), its reactive state management via Alpine.js, and the asynchronous workflows used for job orchestration and report visualization.

## Frontend Architecture Overview

The IFDA frontend is a lightweight, high-performance SPA embedded within the Go service. It utilizes **Alpine.js** for reactive state management and **Tailwind-style** CSS variables for theming. The architecture prioritizes low latency by performing heavy data processing (like syntax highlighting and keyword matching) on the client side.

### Key Components

| Component | Role | Source |
| :--- | :--- | :--- |
| **Global State (`ifda`)** | Manages authentication, job lists, active report data, and UI tabs. | [service/web/index.html:150-530]() |
| **`apiFetch`** | A wrapper around `fetch` that handles Bearer token injection and 401 redirects. | [service/web/index.html:490-510]() |
| **SSE Handler** | Listens for real-time job updates via `EventSource`. | [service/web/index.html:260-295]() |
| **`loadReport`** | Orchestrates parallel fetching of report sub-resources (findings, binaries, etc.). | [service/web/index.html:360-420]() |

### Data Flow & Reactivity
The following diagram illustrates the relationship between the Alpine.js state and the backend APIs.

**Frontend State & API Interaction**
```mermaid
graph TD
    subgraph "Alpine.js Global Store (ifda)"
        A["jobs[]"]
        B["activeJob"]
        C["reportData{}"]
        D["auth_token"]
    end

    subgraph "Backend Service (Go)"
        E["/api/jobs"]
        F["/api/jobs/{id}/events (SSE)"]
        G["/api/jobs/{id}/findings"]
        H["/api/jobs/{id}/binaries"]
    end

    E -- "apiFetch()" --> A
    F -- "EventSource" --> A
    B -- "loadReport()" --> G
    B -- "loadReport()" --> H
    G -- "JSON" --> C
    H -- "JSON" --> C
```
Sources: [service/web/index.html:150-160](), [service/web/index.html:260-280](), [service/web/index.html:360-380]()

---

## Analysis Workflow: Job Submission & Tracking

The analysis workflow follows a three-stage lifecycle: Submission, Real-time Tracking (SSE), and Report Loading.

### 1. Job Submission
Users submit a directory path or upload a file via the `submitJob()` function. This sends a `POST` request to `/api/jobs`.
*   **Path Submission:** Sends a JSON body with the `target` directory [service/web/index.html:230-245]().
*   **File Upload:** Uses `FormData` to send a binary file to `/api/upload`, which returns a target path for subsequent analysis [service/web/index.html:215-225]().

### 2. SSE-Based Progress Tracking
Once a job is `running`, the frontend initializes an `EventSource` to `/api/jobs/{id}/events`.
*   The backend streams `@@IFDA@@` formatted events [service/web/index.html:270-285]().
*   The `onmessage` handler parses these events to update the `progress` and `status_text` of the job in the local `jobs` array [service/web/index.html:280-290]().

### 3. Report Loading (`loadReport`)
When a user selects a completed job, `loadReport(job)` is invoked. To minimize perceived latency, it uses `Promise.all` to fetch multiple report components in parallel:
*   Findings, Binaries, Scripts, Components, Files, Services, and BusyBox audits are all requested simultaneously [service/web/index.html:368-385]().
*   Upon completion, the `reportData` object is populated, triggering Alpine.js to re-render the dashboard and detail views [service/web/index.html:390-405]().

Sources: [service/web/index.html:210-300](), [service/web/index.html:360-420]()

---

## Security & Persistence

### Authentication Wrapper (`apiFetch`)
All communication with the backend passes through `apiFetch(url, options)`.
*   **Token Injection:** It automatically retrieves the `ifda_token` from `localStorage` and adds it as a `Authorization: Bearer <token>` header [service/web/index.html:495-500]().
*   **Auth Enforcement:** If the server returns a `401 Unauthorized`, the function clears the local token and redirects the UI to the login screen [service/web/index.html:502-508]().

### Theme & Language Persistence
UI preferences are persisted in `localStorage` to ensure a consistent experience across sessions.
*   **Theme:** Keys like `ifda-theme` store values such as `midnight`, `ocean`, or `nord`. The theme is applied to `document.documentElement` before the first paint to prevent flickering [service/web/index.html:8-13]().
*   **Language:** The `ifda-lang` key toggles between English (`en`) and Chinese (`zh-CN`) [service/web/index.html:11-12]().

Sources: [service/web/index.html:8-13](), [service/web/index.html:490-510]()

---

## UI Enrichment Systems

### Sensitive Dictionary Keyword Matching
The `Sensitive Dictionary` is a client-side system used to highlight potential secrets or sensitive strings within file previews and binary strings.
*   It maintains a list of high-risk keywords (e.g., `password`, `key`, `admin`, `token`).
*   The system uses `RegExp` to scan text and wrap matches in `<mark>` tags with specific CSS classes for visual emphasis [service/web/index.html:450-470]().

### `tokenize` Syntax Highlighter
For file previews (shell scripts, PHP, Python), the frontend implements a lightweight `tokenize(code, lang)` function.
*   **Implementation:** It uses a sequence of regular expressions to identify comments, strings, keywords, and numbers [service/web/index.html:430-445]().
*   **Performance:** By doing this in JavaScript, the system avoids the overhead of sending large HTML-formatted blocks from the server, instead transmitting raw text and highlighting it on-demand [service/web/index.html:425-430]().

**Tokenization Logic Flow**
```mermaid
graph LR
    subgraph "tokenize(code, lang)"
        Input["Raw Text"] --> R1["Match Comments"]
        R1 --> R2["Match Strings"]
        R2 --> R3["Match Keywords"]
        R3 --> R4["Match Numbers"]
        R4 --> Output["HTML with span tags"]
    end
```
Sources: [service/web/index.html:425-475]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The IFDA test suite provides validation for both the Python-based analysis engine and the Go-based orchestration service. The suite is designed to ensure accuracy in vulnerability detection across multiple CPU architectures and reliability in the service's data persistence and job management layers.

### Test Architecture Overview

The testing environment uses a fixture-driven approach to simulate various firmware scenarios. This includes compiling "seeded" vulnerable binaries on-the-fly to verify that the analysis pipeline can correctly identify security flaws like command injection and buffer overflows.

#### Testing Components
| Component | Primary Files | Focus |
| :--- | :--- | :--- |
| **Python Core** | `tests/test_core.py`, `tests/conftest.py` | RE accuracy, Taint analysis, CVE correlation, Multi-arch support. |
| **Go Service** | `service/reportdb_test.go`, `service/api_test.go` | Persistence, API integrity, Job lifecycle, Triage state. |

### Environment & Opt-in Flags

To maintain high execution speed during development, certain heavy external integrations are disabled by default. The suite uses environment variables to control these behaviors [tests/conftest.py:11-12]().

*   `IFDA_DISABLE_CVE_BIN_TOOL`: Set to `1` by default to avoid shelling out to the heavy `cve-bin-tool` database during every test run [tests/conftest.py:12-13]().
*   `IFDA_CVE_BIN_TOOL_TEST`: Opt-in flag to enable live CVE scanning tests [tests/conftest.py:11-11]().
*   `IFDA_GHIDRA_TEST`: Opt-in flag for tests requiring a functional Ghidra installation.

### Cross-Architecture Verification

IFDA supports multiple architectures (x86_64, MIPS, ARM, AArch64). The test suite verifies this by attempting to locate cross-compilers on the host system to build architecture-specific test fixtures [tests/test_core.py:154-158]().

#### Analysis Validation Flow
The following diagram illustrates how a seeded C source is transformed into a test binary and validated by the core `analyze` function.

**Test Binary Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Vulnerable Code"
        "Security Finding"
    end

    subgraph "Code Entity Space"
        SEED_C["SEED_C (C source)"]
        CC["gcc / cross-compiler"]
        BIN["seeded_binary (ELF)"]
        PIPE["analyze()"]
        REP["AnalysisReport"]
    end

    SEED_C -->|"subprocess.run"| CC
    CC --> BIN
    BIN -->|"ifda.pipeline.analyze"| PIPE
    PIPE --> REP
    REP -->|"assert"| FINDING["Finding (command_injection)"]
```
Sources: [tests/test_core.py:23-49](), [tests/test_core.py:52-66]()

---

### Python Core Tests
The Python tests focus on the `ifda.pipeline` and individual vulnerability modules. They verify that the engine can resolve function calls precisely on non-x86 architectures without falling back to simple import-presence checks [tests/test_core.py:168-171]().

**Key Validations:**
*   **Intra-binary Taint:** Tracking `getenv` sources to `system` sinks within a single ELF [tests/test_core.py:60-66]().
*   **Cross-binary Taint:** Tracking data flow from a CGI binary into a shared library (`.so`) [tests/test_core.py:139-150]().
*   **Mitigation Detection:** Correct identification of NX, Stack Canaries, and PIE [tests/test_core.py:69-76]().

For details, see [Python Core Tests](#6.1).

---

### Go Service Tests
The Go tests ensure that the `ifda-service` correctly manages the analysis lifecycle and persists results in the SQLite `ReportDB`.

**Key Validations:**
*   **ReportDB Ingestion:** Ensuring findings are correctly de-duplicated and aggregated during the `Ingest()` phase.
*   **Triage Persistence:** Verifying that triage decisions (e.g., marking a finding as "False Positive") survive across subsequent scans of the same firmware.
*   **Job Lifecycle:** Testing the transition of jobs through `queued`, `running`, and `completed` states.

**Service Entity Relationship**
```mermaid
graph LR
    subgraph "Code Entity Space"
        API["api_test.go"]
        J["job_test.go"]
        RDB["reportdb_test.go"]
        SQL["SQLite (report.db)"]
        PY["ifda (Python Subprocess)"]
    end

    API -->|"HTTP Request"| J
    J -->|"exec.Command"| PY
    PY -->|"JSON Output"| RDB
    RDB -->|"SQL INSERT"| SQL
```
Sources: [service/api_test.go](), [service/job_test.go](), [service/reportdb_test.go]()

For details, see [Go Service Tests](#6.2).

---

# Page: Python Core Tests

# Python Core Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The IFDA core test suite, primarily located in `tests/test_core.py`, provides a comprehensive validation framework for the analysis pipeline, vulnerability detection logic, and cross-architecture support. It utilizes a fixture-driven approach to compile and analyze seeded binaries, ensuring that the system's "Natural Language" requirements (e.g., "detect command injection") are correctly implemented in the "Code Entity Space" (e.g., `taint-reachability` rules).

## Test Environment & Execution Control

The test suite is designed to be fast and deterministic by default, with specific environment variables controlling the execution of heavy or external dependencies.

### Environment Flags
*   **`IFDA_DISABLE_CVE_BIN_TOOL`**: Set to `1` by default in `tests/conftest.py` [tests/conftest.py:11-12]() to prevent tests from shelling out to the real `cve-bin-tool` and its multi-GB database during unit testing.
*   **`IFDA_CVE_BIN_TOOL_TEST`**: An opt-in flag used to enable live smoke tests for the `cve-bin-tool` integration [tests/conftest.py:11-11]().
*   **`IFDA_GHIDRA_TEST`**: An opt-in flag for slow tests requiring a functional Ghidra installation [tests/conftest.py:8-10]().

### Test Fixtures
The suite uses `pytest` fixtures to dynamically generate test targets:
*   **`seeded_binary`**: Compiles a C source containing a classic command injection vulnerability using the host `gcc` [tests/test_core.py:38-49]().
*   **`cross_tree`**: Generates a directory structure with a shared library (`libcmd.so`) and an executable (`cgi`) to test cross-binary analysis [tests/test_core.py:120-136]().

**Sources:** [tests/test_core.py:38-50](), [tests/test_core.py:119-137](), [tests/conftest.py:1-13]()

---

## Core Analysis Validation

The primary goal of the core tests is to verify that the `ifda.pipeline.analyze` function correctly identifies vulnerabilities and mitigations across different binary types.

### End-to-End Pipeline Logic
The `test_endtoend_seeded_vuln` function validates that the pipeline can:
1.  Parse a binary and identify vulnerability classes such as `command_injection` and `buffer_overflow` [tests/test_core.py:55-58]().
2.  Trace a taint path from a source (e.g., `getenv`) to a sink (e.g., `system()`) [tests/test_core.py:61-66]().

### Mitigation Detection
The suite verifies that the `ifda.re.mitigations` module correctly identifies binary hardening features. For example, a binary compiled with `-fno-stack-protector` is checked to ensure `info.mitigations.canary` is `False` [tests/test_core.py:72-74]().

### Cross-Binary Taint Analysis
The `test_cross_binary_taint` function ensures that the `ifda.vuln.crossbinary` logic can track data flow across library boundaries. It asserts that a `getenv()` call in the main executable reaching a `system()` call in a shared library is flagged with the `cross-binary-taint` rule [tests/test_core.py:142-150]().

**Sources:** [tests/test_core.py:52-68](), [tests/test_core.py:69-77](), [tests/test_core.py:139-152]()

---

## Cross-Architecture Support

IFDA supports multiple architectures (x86_64, MIPS, ARM, AArch64). The tests use cross-compilers to verify that the analysis engine maintains high detection quality regardless of the target architecture.

### Call Resolution and Taint
The `test_cross_arch_call_resolution` test ensures that:
*   External function calls are resolved to precise call sites rather than relying on a simple import-presence fallback [tests/test_core.py:171-182]().
*   The `unsafe-api` and `taint-reachability` rules fire correctly on non-x86 architectures [tests/test_core.py:185-192]().

### Architecture Mapping
The test suite explicitly targets the following architectures using `pytest.mark.parametrize` [tests/test_core.py:154-158]():

| Architecture | Cross-Compiler |
| :--- | :--- |
| `mips` | `mips-linux-gnu-gcc` |
| `arm` | `arm-linux-gnueabi-gcc` |
| `aarch64` | `aarch64-linux-gnu-gcc` |

**Sources:** [tests/test_core.py:154-158](), [tests/test_core.py:169-193]()

---

## Vulnerability Correlation & SBOM

The test suite validates the logic for extracting software components and correlating them with known CVEs without requiring the full `cve-bin-tool` database.

### CVE Correlation Logic
*   **`test_cve_correlation`**: Verifies that version strings extracted from binary metadata (e.g., "OpenSSL 1.0.1f") correctly trigger specific CVE matches like Heartbleed (`CVE-2014-0160`) [tests/test_core.py:78-86]().
*   **`test_cve_not_flagged_when_patched`**: Ensures that patched versions (e.g., "OpenSSL 1.0.2h") do not trigger false positives for old vulnerabilities [tests/test_core.py:89-92]().
*   **`test_prioritize_orders_by_severity`**: Validates that findings are correctly sorted by their `Severity` enum value (Critical > High > Medium > Low > Info) [tests/test_core.py:95-100]().

**Sources:** [tests/test_core.py:78-87](), [tests/test_core.py:89-93](), [tests/test_core.py:95-101]()

---

## System Interaction Diagrams

### Analysis Flow: Source to Finding
The following diagram illustrates how the test suite validates the flow from C source code to a structured `Finding` object.

"Test Data Flow: Seeded Vulnerability"
```mermaid
graph TD
    subgraph "Natural Language Requirement"
        REQ["Detect Command Injection via getenv"]
    end

    subgraph "Code Entity Space (tests/test_core.py)"
        SRC["SEED_C (C Source)"]
        BIN["seeded_binary (ELF)"]
        REP["AnalysisReport"]
        FND["Finding (vuln_class='command_injection')"]
    end

    REQ --> SRC
    SRC -- "gcc -O0" --> BIN
    BIN -- "analyze()" --> REP
    REP -- "contains" --> FND
    FND -- "asserts" --> REQ
```
**Sources:** [tests/test_core.py:23-34](), [tests/test_core.py:52-59]()

### Cross-Binary Taint Validation
This diagram maps the interaction between the test fixtures and the cross-binary analysis logic.

"Cross-Binary Taint Logic Mapping"
```mermaid
graph LR
    subgraph "Fixture: cross_tree"
        CGI["cgi.c (Source)"]
        LIB["libcmd.c (Sink)"]
    end

    subgraph "ifda.pipeline & ifda.vuln"
        LDR["analyze()"]
        TAINT["cross-binary-taint rule"]
    end

    CGI -- "calls run_ping()" --> LIB
    LIB -- "calls system()" --> SINK["OS Sink"]
    
    LDR -- "scans tree" --> TAINT
    TAINT -- "identifies" --> EV["Evidence.taint_path"]
    EV -- "contains" --> MARK["(cross) marker"]
```
**Sources:** [tests/test_core.py:103-117](), [tests/test_core.py:139-150]()

---

# Page: Go Service Tests

# Go Service Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/api_test.go](service/api_test.go)
- [service/job_test.go](service/job_test.go)
- [service/reportdb_test.go](service/reportdb_test.go)

</details>



The Go service layer tests ensure the reliability of the orchestration, persistence, and API subsystems. These tests focus on the integrity of the SQLite report database, the job lifecycle state machine, and the security of the file-access endpoints.

## ReportDB Ingestion & Deduplication

The `ReportDB` tests in `service/reportdb_test.go` validate the robust ingestion of large JSON reports into SQLite. A critical focus is the handling of duplicate findings and binaries.

### Finding & Binary Deduplication
The system handles cases where the Python core (specifically `cve-bin-tool`) might report the same vulnerability through multiple detection paths. The `Ingest` function uses `INSERT OR REPLACE` logic to ensure that findings with the same fingerprint ID collapse into a single row rather than causing a unique constraint violation [service/reportdb_test.go:12-20]().

The ingestion process returns counts for binaries, findings, and high/critical severity items, which are verified to ensure that duplicates are correctly merged [service/reportdb_test.go:40-52]().

### Data Round-Tripping
Tests ensure that complex JSON objects, such as `busybox_audit` and `services`, are stored correctly in the `report_meta` table and can be retrieved verbatim via `GetBusyboxAudit` and `GetServices` [service/reportdb_test.go:79-100]().

| Test Case | Description | Code Reference |
| :--- | :--- | :--- |
| `TestIngestDuplicateFindingID` | Verifies that duplicate finding IDs in a single report collapse into one row. | [service/reportdb_test.go:20-71]() |
| `TestBusyboxAuditRoundTrip` | Confirms BusyBox audit data survives ingestion and degrades gracefully to `{}` for missing data. | [service/reportdb_test.go:79-149]() |
| `TestServicesRoundTrip` | Validates network service identification data and its impact on summary aggregates. | [service/reportdb_test.go:155-201]() |

**Sources:** [service/reportdb_test.go:12-201]()

## Job Lifecycle & Dedup Cache

Tests in `service/job_test.go` verify the `Store` logic, specifically focusing on the "Dedup Cache" which prevents redundant analysis of the same firmware.

### Version-Aware Deduplication
A key security and correctness feature is that the dedup cache is sensitive to the `AnalyzerVersion`. If the IFDA analyzer is upgraded (e.g., from `v1` to `v2`), a previously cached report for a byte-identical target must not be served, as it may lack new analysis fields (like `busybox_audit`) [service/job_test.go:9-15]().

The `dedupKey` is generated using the target path, file size, modification time, and the `analyzerVersion` [service/job_test.go:78-91]().

### Cache Identity Diagram
The following diagram illustrates how the `Store` determines if a job can be skipped via a cache hit.

**Job Dedup Cache Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Firmware File"
        "Software Version"
        "Cache Decision"
    end

    subgraph "Code Entity Space"
        "TargetFile" --> "Store.dedupKey()"
        "Store.analyzerVersion" --> "Store.dedupKey()"
        "Store.dedupKey()" --> "cacheLookup()"
        "cacheLookup()" -- "Match Found" --> "Submit.CopyJob()"
        "cacheLookup()" -- "No Match" --> "Store.Create()"
    end

    "Store.dedupKey()" [service/job_test.go:83-85]
    "Submit.CopyJob()" [service/job_test.go:61-64]
```
**Sources:** [service/job_test.go:9-91]()

## API & Security Gates

The `service/api_test.go` file tests specific API handlers and their underlying utility functions, particularly focusing on the security of file operations.

### FileKnown Security Gate
The `readFilePreview` function, which powers the "Files" tab in the UI, implements a security gate to prevent the service from hanging or leaking sensitive system information. It strictly refuses to open any file that is not a "regular file" (e.g., it rejects device nodes, FIFOs, and sockets) [service/api_test.go:10-15]().

### Content Truncation
To maintain performance and prevent browser crashes, the API caps file previews at a hardcoded limit (`filePreviewCap`). The tests verify that files exceeding this limit are correctly flagged as `truncated` [service/api_test.go:33-46]().

**File Preview Flow**
```mermaid
sequenceDiagram
    participant UI as "Frontend Files Tab"
    participant API as "service/api.go:readFilePreview"
    participant FS as "Host Filesystem"

    UI->>API: Request preview for path
    API->>FS: os.Lstat(path)
    alt Is Regular File
        API->>FS: Open and Read
        alt Size > filePreviewCap
            FS-->>API: Data (Truncated)
            API-->>UI: JSON {content, truncated: true}
        else Size <= filePreviewCap
            FS-->>API: Data
            API-->>UI: JSON {content, truncated: false}
        end
    else Is Directory or Device
        API-->>UI: Error (Refuse to open)
    end
```
**Sources:** [service/api_test.go:10-52]()

## Schema & Aggregation

The `ReportDB` also manages high-level statistics used for the dashboard.

### GetSummary Aggregation
The `GetSummary` function is tested to ensure it correctly aggregates counts from the `report_meta` and `findings` tables, including:
*   `ServiceCount`: Number of detected network services [service/reportdb_test.go:196-198]().
*   `OpenPortCount`: Number of unique open ports [service/reportdb_test.go:199-201]().
*   Severity counts: Number of High and Critical findings [service/reportdb_test.go:50-52]().

### Migration Idempotency
Though often implicit, the `NewReportDB` constructor is called across multiple tests to ensure that the schema migration logic is idempotent and does not corrupt data when re-opening an existing database file [service/reportdb_test.go:21-24]().

**Sources:** [service/reportdb_test.go:21-201]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROGRESS.md](PROGRESS.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [firmware-analysis-requirements.md](firmware-analysis-requirements.md)
- [firmware-analysis-requirements.zh-CN.md](firmware-analysis-requirements.zh-CN.md)
- [ifda/inventory/busybox_audit.py](ifda/inventory/busybox_audit.py)
- [ifda/inventory/secrets.py](ifda/inventory/secrets.py)
- [ifda/model.py](ifda/model.py)
- [ifda/pipeline.py](ifda/pipeline.py)
- [ifda/re/mitigations.py](ifda/re/mitigations.py)
- [ifda/vuln/crossbinary.py](ifda/vuln/crossbinary.py)
- [ifda/vuln/taint.py](ifda/vuln/taint.py)
- [pyproject.toml](pyproject.toml)
- [service/reportdb.go](service/reportdb.go)
- [service/web/index.html](service/web/index.html)

</details>



This page provides definitions for the domain-specific terminology, architectural concepts, and abbreviations used throughout the IFDA codebase. It serves as a technical reference for onboarding engineers to understand how high-level requirements (e.g., FR-VUL-1) map to specific code entities and data structures.

## Core Concepts & Abbreviations

### Artifact & Target
A **Target** refers to the input provided to the analysis pipeline. It can be a single ELF binary or a directory containing an extracted firmware root filesystem [ifda/pipeline.py:1-5](). An **Artifact** is any file identified within a target during the inventory phase [ifda/model.py:155-162]().

### Analysis Pipeline
The end-to-end sequence of stages orchestrated by `ifda/pipeline.py`. It transitions from local binary analysis to global firmware-wide scans (secrets, scripts, and CVE correlation) [ifda/pipeline.py:110-120]().

### Triage & Fingerprinting
**Triage** is the process of an analyst reviewing a finding and assigning a `TriageState` (e.g., `false_positive`, `confirmed`) [ifda/model.py:33-38](). To ensure these decisions persist across firmware re-scans, IFDA uses a **Fingerprint**: a stable SHA-256 hash of the finding's core attributes (rule, vuln_class, evidence location) that remains independent of mutable fields like description or severity [ifda/model.py:120-139]().

### Mitigations (Exploit Posture)
Refers to security features enabled during the compilation of a binary to hinder exploitation. IFDA detects:
*   **NX (No-Execute):** Stack/Heap non-executability.
*   **Canary:** Stack smashing protection.
*   **RELRO (Relocation Read-Only):** Protection against GOT/PLT overwrites.
*   **PIE (Position Independent Executable):** ASLR compatibility.
*   **Fortify:** Buffer overflow checks for glibc functions.
[ifda/model.py:61-69]()

---

## Data Model Entities

The following table defines the primary dataclasses in `ifda/model.py` which form the contract between the Python analysis core and the Go service layer.

| Entity | Description | Relevant Code |
| :--- | :--- | :--- |
| `AnalysisReport` | The root container for a completed scan, including all findings and metadata. | [ifda/model.py:206-210]() |
| `BinaryInfo` | RE metadata for a single ELF (arch, endian, libc, mitigations, symbols). | [ifda/model.py:72-91]() |
| `Finding` | A security issue with associated severity, confidence, and evidence. | [ifda/model.py:104-119]() |
| `Evidence` | Specific location (binary, address, function) and code snippets for a finding. | [ifda/model.py:94-101]() |
| `FileEntry` | A generic entry in the firmware tree used for the full-tree inventory. | [ifda/model.py:155-173]() |
| `ComponentInfo` | A third-party software component identified for CVE matching. | [ifda/model.py:228-235]() |

**Sources:** [ifda/model.py:1-240](), [ifda/pipeline.py:129-133]()

---

## System Architecture Diagrams

### From Requirement to Implementation
This diagram bridges the functional requirements defined in `firmware-analysis-requirements.md` to the specific Python modules and Go service components.

**Requirement Mapping Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        R_ING["FR-ING: Ingestion"]
        R_EXT["FR-EXT: Extraction"]
        R_INV["FR-INV: Inventory"]
        R_RE["FR-RE: Reverse Engineering"]
        R_VUL["FR-VUL: Vuln Discovery"]
    end

    subgraph "Code Entity Space (Implementation)"
        GO_API["service/api.go"]
        P_PIPE["ifda/pipeline.py"]
        P_LOAD["ifda/loader/elf.py"]
        P_RE["ifda/re/disasm.py"]
        P_SECRETS["ifda/inventory/secrets.py"]
        P_TAINT["ifda/vuln/taint.py"]
    end

    R_ING --> GO_API
    R_EXT --> GO_API
    R_INV --> P_PIPE
    P_PIPE --> P_SECRETS
    R_RE --> P_LOAD
    P_LOAD --> P_RE
    R_VUL --> P_TAINT
```
**Sources:** [README.md:24-39](), [firmware-analysis-requirements.md:34-74](), [ifda/pipeline.py:12-35]()

---

### Data Flow: Analysis to Persistence
This diagram illustrates how the `AnalysisReport` generated by the Python core is ingested into the Go `ReportDB` and presented in the Web UI.

**Report Ingestion & Persistence**
```mermaid
sequenceDiagram
    participant P as "ifda/pipeline.py"
    participant C as "ifda/cli.py"
    participant S as "service/job.go"
    participant DB as "service/reportdb.go (SQLite)"
    participant UI as "service/web/index.html (Alpine.js)"

    P->>C: returns AnalysisReport
    C->>S: streams @@IFDA@@ JSON
    S->>DB: Ingest(jobID, reportJSON, triageOverlay)
    Note over DB: PRAGMA journal_mode=WAL
    DB->>DB: INSERT INTO findings/binaries
    UI->>S: GET /api/jobs/{id}/findings
    S->>UI: Paginated JSON
```
**Sources:** [ifda/pipeline.py:110-120](), [service/reportdb.go:13-50](), [service/reportdb.go:167-172](), [service/web/index.html:100-115]()

---

## Domain Specific Terms

### Applet (BusyBox)
A multi-call binary like **BusyBox** embeds many standard Unix utilities (e.g., `ls`, `sh`, `httpd`) as internal functions called "applets". IFDA performs a `BusyboxAudit` by comparing the strings found in the target binary against a `REFERENCE_APPLETS` list to identify "crippled" builds or extra vendor-added commands [ifda/inventory/busybox_audit.py:1-33](), [ifda/inventory/busybox_audit.py:54-98]().

### Taint Analysis (Source to Sink)
A vulnerability detection method that tracks the flow of data from an untrusted **Source** (e.g., network input, NVRAM) to a dangerous **Sink** (e.g., `system()`, `strcpy()`). IFDA implements this in `ifda/vuln/taint.py` and extends it to `ifda/vuln/crossbinary.py` for flows crossing shared library boundaries [ifda/pipeline.py:16-28](), [ifda/model.py:100-100]().

### Entropy Analysis
A statistical measure used to distinguish between compressed data and encrypted data. High entropy in a non-compressed file often indicates an encrypted payload or an embedded cryptographic key [ifda/inventory/secrets.py:66-79](), [firmware-analysis-requirements.md:46-47]().

### Headless Decompilation
The process of running a decompiler (specifically **Ghidra**) without a GUI via a script (`ifda/re/ghidra_scripts/ifda_decompile.py`). This is used to "enrich" findings with pseudocode for easier manual verification [ifda/pipeline.py:118-120](), [service/reportdb.go:65-65]().

---

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **@@IFDA@@** | The prefix used for stdout/stderr progress events emitted by the Python CLI for the Go service to parse. | [README.md:45-46]() |
| **NVD Cache** | Local mirror of the National Vulnerability Database used by `cve-bin-tool`. | [README.md:97-102]() |
| **Stripped Binary** | An ELF binary where the symbol table (`.symtab`) has been removed. IFDA attempts function boundary recovery on these. | [PROGRESS.md:130-134](), [ifda/model.py:68-68]() |
| **Shadow Hash** | A Unix password hash (e.g., MD5-crypt, SHA-512) found in `/etc/shadow` or hardcoded in scripts. | [ifda/inventory/secrets.py:37-41]() |
| **WAL Mode** | Write-Ahead Logging; the SQLite journaling mode used by `ReportDB` to allow concurrent readers while a write is in progress. | [service/reportdb.go:77-79]() |

**Sources:** [ifda/inventory/secrets.py:37-41](), [service/reportdb.go:77-79](), [README.md:41-48](), [PROGRESS.md:130-140]()