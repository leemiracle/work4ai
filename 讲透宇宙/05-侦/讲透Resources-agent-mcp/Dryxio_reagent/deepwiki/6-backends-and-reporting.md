<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 6 Backends and Reporting · fetched 2026-11-16 -->

# Backends and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/backend/__init__.py](src/re_agent/backend/__init__.py)
- [src/re_agent/reports/__init__.py](src/re_agent/reports/__init__.py)

</details>



## Purpose and Scope

The Backends and Reporting subsystem serves as the system boundary for ReAgent. It handles two critical directions of data flow:
1. **Inbound Binary Evidence**: Interfacing with reverse engineering tooling (such as Ghidra) to ingest binary metadata, decompiler output, assembly, control flow graphs, and P-code via `REBackend` [src/re_agent/backend/__init__.py:1-3]().
2. **Outbound Reporting & Artifacts**: Formatting and serializing analysis results, coverage tracking, status reports, and evidence packets into the `.re-agent/` layout for downstream consumption or human review.

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- [Backend Abstraction](#6.1)
- [Reports, Coverage and Evidence Export](#6.2)

---

## Architectural Overview

The backend and reporting boundary coordinates how raw binaries are translated into queryable domain models, and conversely, how internal verdicts and validation artifacts are materialized into structured files on disk.

```mermaid
graph TD
    sub-title ["Backends and Reporting Flow"]
    Binary[""Binary File""] -->|Inbound Evidence| Backend[""REBackend (src/re_agent/backend/__init__.py)""]
    Backend -->|P-Code/Decomp/ASM| ReAgentCore[""ReAgent Core Analysis Engine""]
    ReAgentCore -->|Results & Verdicts| Reports[""Reports Engine (src/re_agent/reports/__init__.py)""]
    Reports -->|Artifacts & TSV| ArtifactsDir[""".re-agent/ Artifact Layout""]
```
*Sources: [src/re_agent/backend/__init__.py:1-3](), [src/re_agent/reports/__init__.py:1-1]()*

---

## 6.1 Backend Abstraction

The inbound ingestion layer relies on the `REBackend` protocol and its associated capability flags (`BackendCapabilities`) [src/re_agent/backend/__init__.py:1-3](). This abstraction decouples the core reversal loop from specific disassembler implementations.

- **Protocols & Capabilities**: Defines what features a backend supports (e.g., decompiler access, P-code generation, symbol table extraction).
- **Registry & Factory**: Dynamically instantiates the appropriate backend based on configuration or environment.
- **Exports**: Supports `ghidra-bridge` and `ghidra-json` export formats for offline processing.
- **Stub Backends**: Provides mock implementations used in unit and regression tests.

For details, see [Backend Abstraction](#6.1).

*Sources: [src/re_agent/backend/__init__.py:1-3]()*

---

## 6.2 Reports, Coverage and Evidence Export

The reporting subsystem aggregates session outcomes, tracks progress across target manifests, and serializes evidence for auditing.

- **Artifact Layout**: Organizes output under the `reports/re-agent` directory structure.
- **Progress Tracking & Reconciliation**: Reconciles target coverage against known binary functions and knowledge graphs.
- **Status Formatting & Evidence Packets**: Generates structured reports and TSV evidence bundles for export.

For details, see [Reports, Coverage and Evidence Export](#6.2).

*Sources: [src/re_agent/reports/__init__.py:1-1]()*

---

