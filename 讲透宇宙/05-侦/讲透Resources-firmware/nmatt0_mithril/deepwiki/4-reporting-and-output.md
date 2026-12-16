<!-- source: DeepWiki mcp.deepwiki.com · repo nmatt0/mithril · page 4 Reporting and Output · fetched 2026-11-16 -->

# Reporting and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/report.hpp](src/report.hpp)

</details>



## Purpose and Scope

This page provides a high-level overview of the report data model and output formatting architecture in `mithril`. The reporting layer is responsible for aggregating results from all enabled analysis passes (secrets, SBOM, CVEs, licenses, boot security, and cryptographic key weaknesses) into a unified, pass-agnostic data structure, and subsequently emitting them in human-readable or machine-parsable formats.

For deep technical details on specific output modalities, refer to the child pages:
- [Human-Readable Reports](#4.1) — covers `emit_report_human`, colorization, tabular layouts, high-signal gating, deduplication, and hardening state displays.
- [JSON and SBOM Output](#4.2) — covers JSON report emission and CycloneDX/SPDX file outputs enabled via `-C`.

Sources: `[src/report.hpp:1-93]()`

---

## The Report Data Model

The core reporting architecture centers around the `Report` struct defined in `[src/report.hpp:39-81]()`. When `scan_path` [src/report.hpp:89-91]() executes across a target file or directory tree, it populates this structure regardless of which analysis passes are active. 

```mermaid
graph TD
    sub5["Analysis Passes"]
    sub5 -->|"Populates"| n0["ft::Report [src/report.hpp:39]"]
    n0 -->|"Passes"| n1["ft::Passes [src/report.hpp:22]"]
    n0 -->|"Tracks Hits"| n2["ft::Hit [src/report.hpp:34]"]
    n2 -->|"Path & Finding"| n3["Finding [src/finding.hpp]"]
    n0 -->|"Result Vectors"| n4["Secrets / Notable / Licenses / Boot / Keys"]
    n0 -->|"Components & CVEs"| n5["Components & CveMatch"]

    classDef default font-family:monospace;
```
*Figure 1: Report Data Model Hierarchy and Pass Association.*

Sources: `[src/report.hpp:22-81]()`, `[src/report.hpp:89-91]()`

### Key Report Fields

The `Report` structure acts as a centralized sink for all scanner output data:
- **Scan Context**: `root`, `is_dir`, `file_count`, `bytes_scanned`, and environment context like `distro_id` and `distro_version` `[src/report.hpp:40-47]()`.
- **Kernel Context**: `kernel_version`, `has_kconfig`, `kcv`, and configuration metadata `[src/report.hpp:50-54]()`.
- **Finding Vectors**: Typed vectors containing `Hit` elements for content secrets, path-based notable files, licenses, boot findings, and weak keys `[src/report.hpp:56-65]()`.
- **Cryptographic Analysis**: `rsa_moduli` storing RSA public key details for cross-file batch-GCD shared-prime analysis `[src/report.hpp:67-77]()`.
- **Diagnostics**: `errors` tracking files that could not be read `[src/report.hpp:79-80]()`.

Sources: `[src/report.hpp:39-81]()`

---

## Execution Flow and Output Assembly

The execution pipeline transitions from raw file traversal and rule matching to structured aggregation, followed by rendering into the requested output destination.

```mermaid
graph TD
    sub6["CLI Entry & Main"]
    sub6 -->|"Invokes"| n6["ft::scan_path [src/report.hpp:89]"]
    n6 -->|"Walks Tree"| n7["Passes Evaluation"]
    n7 -->|"Aggregates"| n8["ft::Report [src/report.hpp:39]"]
    n8 -->|"Branch"| n9["emit_report_human [Child #4.1]"]
    n8 -->|"Branch"| n10["JSON & SBOM Output [Child #4.2]"]

    classDef default font-family:monospace;
```
*Figure 2: Execution and Report Emission Flow.*

Sources: `[src/report.hpp:22-93]()`

---

## Child Pages

For specific implementation details on how reports are formatted and surfaced to users or automated pipelines, consult the following child pages:

- **4.1 [Human-Readable Reports](#4.1)**: Details terminal emission (`emit_report_human`), color configurations, tabular presentations, high-signal filtering, deduplication mechanisms, and hardening state reporting.
- **4.2 [JSON and SBOM Output](#4.2)**: Details structured JSON serialization and CycloneDX/SPDX standard SBOM document generation triggered via CLI flags such as `-C`.

Sources: `[src/report.hpp:1-93]()`

---

