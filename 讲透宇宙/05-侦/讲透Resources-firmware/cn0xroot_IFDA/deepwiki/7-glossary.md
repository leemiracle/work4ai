<!-- source: DeepWiki mcp.deepwiki.com · repo cn0xroot/IFDA · page 7 Glossary · fetched 2026-11-16 -->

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