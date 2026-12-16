<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trivyignore](.trivyignore)
- [README.md](README.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [docs/benchmarks/profile_footprint.md](docs/benchmarks/profile_footprint.md)
- [docs/user-guide/cross-source-incident-reconstruction.md](docs/user-guide/cross-source-incident-reconstruction.md)
- [mcp-tools.json](mcp-tools.json)
- [pyproject.toml](pyproject.toml)
- [requirements-core.txt](requirements-core.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-runtime.in](requirements-runtime.in)
- [requirements-runtime.txt](requirements-runtime.txt)
- [requirements.txt](requirements.txt)
- [reversecore_mcp/core/command_spec.py](reversecore_mcp/core/command_spec.py)
- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/core/incident_reconstruction.py](reversecore_mcp/core/incident_reconstruction.py)
- [reversecore_mcp/core/security.py](reversecore_mcp/core/security.py)
- [reversecore_mcp/prompts/__init__.py](reversecore_mcp/prompts/__init__.py)
- [reversecore_mcp/prompts/incident_reconstruction.py](reversecore_mcp/prompts/incident_reconstruction.py)
- [reversecore_mcp/setup.py](reversecore_mcp/setup.py)
- [reversecore_mcp/tools/common/__init__.py](reversecore_mcp/tools/common/__init__.py)
- [reversecore_mcp/tools/radare2/r2_session.py](reversecore_mcp/tools/radare2/r2_session.py)
- [reversecore_mcp/tools/report/__init__.py](reversecore_mcp/tools/report/__init__.py)
- [reversecore_mcp/tools/report/report_mcp_tools.py](reversecore_mcp/tools/report/report_mcp_tools.py)
- [reversecore_mcp/tools/report/report_tools.py](reversecore_mcp/tools/report/report_tools.py)
- [reversecore_mcp/tools/report/session.py](reversecore_mcp/tools/report/session.py)
- [reversecore_mcp/tools/report/vex_generator.py](reversecore_mcp/tools/report/vex_generator.py)
- [scripts/benchmark_profiles.py](scripts/benchmark_profiles.py)
- [scripts/check_api_schema.py](scripts/check_api_schema.py)
- [scripts/compile-requirements.sh](scripts/compile-requirements.sh)
- [tests/e2e/test_mcp_client_e2e.py](tests/e2e/test_mcp_client_e2e.py)
- [tests/fixtures/incident_reconstruction/multi_source_incident.json](tests/fixtures/incident_reconstruction/multi_source_incident.json)
- [tests/unit/ci/test_tool_catalog.py](tests/unit/ci/test_tool_catalog.py)
- [tests/unit/core/test_incident_reconstruction.py](tests/unit/core/test_incident_reconstruction.py)
- [tests/unit/core/test_protocol_posture.py](tests/unit/core/test_protocol_posture.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)
- [tests/unit/prompts/test_adversarial_prompts.py](tests/unit/prompts/test_adversarial_prompts.py)
- [tests/unit/tools/common/test_common_plugin.py](tests/unit/tools/common/test_common_plugin.py)
- [tests/unit/tools/radare2/test_r2_session.py](tests/unit/tools/radare2/test_r2_session.py)
- [tests/unit/tools/radare2/test_radare2_mcp_tools.py](tests/unit/tools/radare2/test_radare2_mcp_tools.py)
- [tests/unit/tools/report/test_report_mcp_tools.py](tests/unit/tools/report/test_report_mcp_tools.py)
- [tests/unit/tools/report/test_report_tools.py](tests/unit/tools/report/test_report_tools.py)
- [tests/unit/tools/report/test_session.py](tests/unit/tools/report/test_session.py)
- [tests/unit/tools/report/test_vex_generator.py](tests/unit/tools/report/test_vex_generator.py)
- [tool_manifest.json](tool_manifest.json)

</details>



## Purpose and Scope
This page provides definitions for codebase-specific terms, architectural jargon, abbreviations, and domain concepts utilized across Reversecore MCP. It serves as an authoritative reference for onboarding engineers, detailing how high-level security concepts map directly to underlying Python classes, modules, and execution pathways.

---

## 1. Protocol & Server Core

### MCP (Model Context Protocol) & FastMCP
* **Definition**: An open protocol created by Anthropic that standardizes how AI models connect to external data sources and execution tools. `FastMCP` is the high-level Python framework used to build and annotate MCP servers with automatic JSON schema generation from Python type hints.
* **Code Pointers**: `reversecore_mcp/server.py`, `tool_manifest.json` [tool_manifest.json:1-24]()

### ToolResult, ToolSuccess, & ToolError
* **Definition**: The standardized response contract returned by every Reversecore MCP tool. It encapsulates success status, structured payload data, pagination metadata, truncation metrics, and actionable recovery hints.
* **Code Pointers**: `mcp-tools.json` [mcp-tools.json:47-195](), `tool_manifest.json` [tool_manifest.json:25-173]()

### PluginLoader
* **Definition**: The subsystem responsible for discovering, filtering, and registering tool plugins into the `FastMCP` server instance based on the active configuration profile.
* **Code Pointers**: `reversecore_mcp/core/loader.py`, `scripts/benchmark_profiles.py` [scripts/benchmark_profiles.py:48-60]()

### Tool Profiles & Tiered Router Mode
* **Definition**: Modular configurations (`full`, `static`, `malware`, `forensics`, `vuln-research`, `tiered`) managed via `REVERSECORE_PROFILE`. Tiered Router mode minimizes LLM token overhead by exposing only 15 core tools and 3 router tools (`call_expert_agent`, `search_tools`, `execute_domain_tool`), invoking full domain toolsets on demand.
* **Code Pointers**: `scripts/benchmark_profiles.py` [scripts/benchmark_profiles.py:28-38](), `docs/benchmarks/profile_footprint.md` [docs/benchmarks/profile_footprint.md:10-20]()

### Progressive Disclosure
* **Definition**: An architectural pattern where heavy outputs (such as decompilation syntax trees or large memory dumps) return compact summaries with content identifiers, allowing the AI agent to page through specific facets incrementally rather than exhausting its token context window.
* **Code Pointers**: `docs/TOOLS.md` [docs/TOOLS.md:10-24](), `mcp-tools.json` [mcp-tools.json:115-183]()

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["Tiered Router Mode"]
    B --> C["call_expert_agent"]
    B --> D["search_tools"]
    B --> E["execute_domain_tool"]
    C --> F["PluginLoader discover_plugins"]
    F --> G["Radare2ToolsPlugin"]
    G --> H["R2Session.run_command"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `scripts/benchmark_profiles.py`, `reversecore_mcp/core/loader.py`, `reversecore_mcp/tools/radare2/r2_session.py`*

---
## 2. Execution & Security Infrastructure

### R2Session & R2ConnectionPool
* **Definition**: `R2Session` manages an individual interactive `r2pipe` subprocess session tied to a specific binary target. `R2ConnectionPool` pools these sessions with LRU eviction and thread-safe locking to handle concurrent binary analysis requests safely.
* **Code Pointers**: `reversecore_mcp/tools/radare2/r2_session.py`

### SandboxExecutor & WorkspaceConfig
* **Definition**: `WorkspaceConfig` defines the root workspace directory for file operations (`REVERSECORE_WORKSPACE`). `SandboxExecutor` manages secure process isolation, distinguishing between local execution with privilege dropping and containerized execution (Docker host mode).
* **Code Pointers**: `reversecore_mcp/core/config.py` [reversecore_mcp/core/config.py:73-88]()

### CommandSpec, DANGEROUS_APIS, & ReDoS Protection
* **Definition**: `CommandSpec` validates shell and radare2 commands against strict regex patterns (`DANGEROUS_PATTERNS`) to prevent command injection. ReDoS protection ensures safe parsing of untrusted expressions.
* **Code Pointers**: `reversecore_mcp/core/command_spec.py`, `reversecore_mcp/core/config.py` [reversecore_mcp/core/config.py:121-160]()

### Sacred Provenance
* **Definition**: The design principle ensuring that every analysis artifact, IOC, and report cites its exact byte offset, file hash, and generating tool name, eliminating hallucinated findings.
* **Code Pointers**: `reversecore_mcp/tools/report/session.py`, `reversecore_mcp/core/incident_reconstruction.py`

```mermaid
graph TD
    A["Command Input"] --> B["CommandSpec Validation"]
    B --> C["DANGEROUS_PATTERNS Check"]
    C -->|Pass| D["SandboxExecutor Spawn"]
    C -->|Fail| E["Security Exception"]
    D --> F["WorkspaceConfig Path Validation"]
    F --> G["R2ConnectionPool / R2Session"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `reversecore_mcp/core/config.py`, `reversecore_mcp/core/command_spec.py`, `reversecore_mcp/tools/radare2/r2_session.py`*

---
## 3. Analysis Sessions, Workflow & Case Management

### AnalysisSession
* **Definition**: Tracks the complete lifecycle of a multi-tool investigation session (identified by `SES-XXXXXXXX`), storing associated metadata, findings, and timeline events.
* **Code Pointers**: `reversecore_mcp/tools/report/session.py`, `reversecore_mcp/tools/report/report_tools.py`

### EvidenceEntity, CorrelationStrength, & Incident Reconstruction
* **Definition**: `EvidenceEntity` normalizes disparate telemetry (binary sections, memory allocations, network streams, disk inodes) into unified data structures. `CorrelationStrength` scores relationships across entities to reconstruct cross-source security incidents.
* **Code Pointers**: `reversecore_mcp/core/incident_reconstruction.py`, `docs/user-guide/cross-source-incident-reconstruction.md`

### Evidence Escalation
* **Definition**: A multi-tiered verification pipeline progressing from static inspection and structural heuristics to taint analysis, symbolic execution, and dynamic verification.
* **Code Pointers**: `docs/TOOLS.md` [docs/TOOLS.md:10-44](), `reversecore_mcp/core/incident_reconstruction.py`

### Case State, Handoff Bundle, & Priority Queue
* **Definition**: Collaboration utilities that serialize active case state, package analyst findings into portable handoff bundles (`export_handoff_bundle`), and prioritize investigation targets using queue metadata.
* **Code Pointers**: `scripts/check_api_schema.py` [scripts/check_api_schema.py:22-30](), `reversecore_mcp/tools/common/__init__.py`

### Timestomping
* **Definition**: A forensic anomaly where file modification, access, or creation timestamps are artificially altered to conceal malicious activity, flagged during cross-source timeline correlation.
* **Code Pointers**: `reversecore_mcp/core/incident_reconstruction.py`

```mermaid
graph TD
    A["Multi-Source Telemetry"] --> B["EvidenceEntity Normalization"]
    B --> C["incident_reconstruction.py"]
    C --> D["CorrelationStrength Scoring"]
    D --> E["Discrepancy Detection Timestomping"]
    E --> F["AnalysisSession Report Generation"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `reversecore_mcp/core/incident_reconstruction.py`, `reversecore_mcp/tools/report/session.py`*

---
## 4. Threat Intelligence, Vulnerability & Hunting Subsystems

### CSAF VEX (Common Security Advisory Framework Vulnerability Exploitability Exchange)
* **Definition**: Standardized machine-readable documents generated to communicate whether software products are affected by specific vulnerabilities.
* **Code Pointers**: `reversecore_mcp/tools/report/vex_generator.py`

### TLP (Traffic Light Protocol) & IOC (Indicators of Compromise)
* **Definition**: TLP classifies sensitivity (RED, AMBER, GREEN, WHITE), while IOCs represent forensic artifacts (hashes, C2 domains, IP addresses) tracked across investigation sessions.
* **Code Pointers**: `reversecore_mcp/tools/report/session.py`, `reversecore_mcp/tools/report/report_tools.py`

### MITRE ATT&CK
* **Definition**: A globally accessible knowledge base of adversary tactics and techniques used to map discovered malware behaviors to standard enterprise attack matrices.
* **Code Pointers**: `reversecore_mcp/tools/report/report_tools.py`, `reversecore_mcp/core/sast/`

### Dormant Detector, Adaptive Vaccine, & CVE Hunter
* **Definition**: Specialized offensive security engines: `Dormant Detector` identifies hidden logic bombs, `Adaptive Vaccine` generates YARA signatures and binary patches, and `CVE Hunter` orchestrates hybrid fuzzing (AFL++ + angr) and crash triaging.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:88-102](), `docs/TOOLS.md` [docs/TOOLS.md:32-42]()

---
## 5. Third-Party & Ecosystem Engine Libraries

### YARA & LIEF
* **Definition**: `YARA` provides pattern matching for malware rule detection. `LIEF` (Library to Instrument Executable Formats) parses, modifies, and abstracts PE, ELF, and Mach-O binary formats.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:88-102](), `reversecore_mcp/tools/analysis/`

### Capstone, Keystone, & angr
* **Definition**: `Capstone` is a lightweight multi-architecture disassembly engine. `Keystone` is a lightweight multi-architecture assembler. `angr` is a binary analysis platform for symbolic execution, control flow graph recovery, and concolic testing.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:21-33](), [pyproject.toml:88-102]()

### Volatility3 & Scapy
* **Definition**: `Volatility3` is a memory forensics framework for extracting digital artifacts from RAM dumps. `Scapy` is a packet manipulation library used for network PCAP analysis and stream reconstruction.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:135-138](), `reversecore_mcp/tools/forensics/`

---
## 6. Supply Chain, CI/CD & Packaging

### SLSA, Cosign, & SBOM
* **Definition**: Supply chain security components: `SBOM` (Software Bill of Materials in CycloneDX/SPDX) lists dependencies, `Cosign` provides keyless container image signing, and `SLSA` guarantees verifiable build provenance.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:144-167]()

### OCI Image & ClusterFuzzLite
* **Definition**: `OCI Image` refers to container images published to registries (`ghcr.io/sjkim1127/reversecore_mcp`), and `ClusterFuzzLite` provides continuous fuzzing integration within the CI/CD pipeline.
* **Code Pointers**: `.github/workflows/main.yml`, `pyproject.toml` [pyproject.toml:144-167]()