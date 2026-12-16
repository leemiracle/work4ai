<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 4 Investigation Workflows and Analytical Engines · fetched 2026-11-16 -->

# Investigation Workflows and Analytical Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trivyignore](.trivyignore)
- [docs/user-guide/cross-source-incident-reconstruction.md](docs/user-guide/cross-source-incident-reconstruction.md)
- [reversecore_mcp/core/incident_reconstruction.py](reversecore_mcp/core/incident_reconstruction.py)
- [reversecore_mcp/prompts/__init__.py](reversecore_mcp/prompts/__init__.py)
- [reversecore_mcp/prompts/incident_reconstruction.py](reversecore_mcp/prompts/incident_reconstruction.py)
- [reversecore_mcp/setup.py](reversecore_mcp/setup.py)
- [tests/fixtures/incident_reconstruction/multi_source_incident.json](tests/fixtures/incident_reconstruction/multi_source_incident.json)
- [tests/unit/core/test_incident_reconstruction.py](tests/unit/core/test_incident_reconstruction.py)
- [tests/unit/prompts/test_adversarial_prompts.py](tests/unit/prompts/test_adversarial_prompts.py)

</details>



The purpose of this page is to provide a high-level overview of the higher-level analytical workflows and orchestration engines built on top of the modular tool plugins in Reversecore MCP. These engines compose primitive static, dynamic, network, and forensic capabilities into cohesive automated procedures—such as cross-source incident response, evidence-driven escalation, malware similarity triage, and adversarial prompt safety management.

For deep technical details, refer to the child pages:
- [Prompt System — Analysis Modes and Adversarial Safety](#4.1)
- [Cross-Source Incident Reconstruction](#4.2)
- [Evidence Escalation, Similarity Triage, and Security Regression](#4.3)

---

## Analytical Workflow Architecture

The analytical engines operate as an orchestration layer sitting between raw tool plugins (`reversecore_mcp/tools/`) and the Model Context Protocol server interface (`reversecore_mcp/core/server.py`). They translate high-level security objectives into structured sequences of tool calls, normalized data models, and markdown reporting dossiers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt Request"] --> B["FastMCP Prompt Handler"]
    end

    subgraph "Code Entity Space"
        B --> C["reversecore_mcp/prompts/__init__.py"]
        C --> D["reversecore_mcp/core/incident_reconstruction.py"]
        C --> E["reversecore_mcp/prompts/common.py"]
        D --> F["EvidenceEntity / reconstruct_incident"]
    end

    Sources: reversecore_mcp/prompts/__init__.py:1-143, reversecore_mcp/core/incident_reconstruction.py:1-75
```

---

## 4.1. Prompt System — Analysis Modes and Adversarial Safety

Reversecore MCP registers over 34 specialized FastMCP prompts (`reversecore_mcp/prompts/__init__.py:49-84`) that guide AI agents through complex domain-specific workflows such as malware triage, CVE discovery, unpacking, and reverse engineering. The prompt registration architecture binds these modes to the FastMCP server instance via `register_prompts(mcp)` (`reversecore_mcp/prompts/__init__.py:87-143`).

To ensure enterprise-grade stability, the prompt system undergoes rigorous empirical adversarial testing (`tests/unit/prompts/test_adversarial_prompts.py:1-120`) against path traversal vectors, shell command injections, massive multi-kilobyte log payloads, and template injection strings.

For detailed analysis modes, prompt registration mechanics, and adversarial test coverage, see [Prompt System — Analysis Modes and Adversarial Safety](#4.1).

Sources: `reversecore_mcp/prompts/__init__.py:1-143`, `tests/unit/prompts/test_adversarial_prompts.py:1-120`

---

## 4.2. Cross-Source Incident Reconstruction

The Cross-Source Incident Reconstruction engine (`reversecore_mcp/core/incident_reconstruction.py:1-100`) unifies evidence extracted across disparate sources—binary files, active memory dumps, network PCAPs, and disk images. It defines normalized data models like `EvidenceEntity` and `CorrelatedEntity` (`reversecore_mcp/core/incident_reconstruction.py:53-140`) to maintain sacred source provenance without collapsing tool outputs.

The engine detects discrepancies (such as timestomping or path divergence) and constructs a chronologically ordered timeline separated into observed facts and inferred hypotheses [docs/user-guide/cross-source-incident-reconstruction.md:1-50].

```mermaid
graph TD
    subgraph "Evidence Inputs"
        I1["Binary Evidence"] --> N1["EvidenceEntity"]
        I2["Memory Dump"] --> N1
        I3["Network PCAP"] --> N1
        I4["Disk Image"] --> N1
    end

    subgraph "Core Entity Space"
        N1 --> E1["reconstruct_incident()"]
        E1 --> E2["CorrelatedEntity"]
        E1 --> E3["IncidentTimelineEvent"]
    end

    subgraph "Output"
        E2 --> O1["Markdown Dossier & IOCs"]
        E3 --> O1
    end

    Sources: reversecore_mcp/core/incident_reconstruction.py:53-150, docs/user-guide/cross-source-incident-reconstruction.md:1-50
```

For complete implementation details on multi-source correlation, confidence scoring, and discrepancy tracking, see [Cross-Source Incident Reconstruction](#4.2).

Sources: `reversecore_mcp/core/incident_reconstruction.py:1-174`, `docs/user-guide/cross-source-incident-reconstruction.md:1-50`

---

## 4.3. Evidence Escalation, Similarity Triage, and Security Regression

Higher-level analytical engines manage multi-stage investigation pipelines:
- **Evidence-Escalation Pipeline**: Progressively escalates analysis depth from static metadata scanning to structural inspection, taint propagation, symbolic execution, and dynamic sandbox verification.
- **Malware Family Similarity Triage**: Performs multi-signal fingerprinting and provenance-preserving code clustering across threat samples.
- **Security Regression Review Engine**: Compares release binaries or patches across versions to identify unintended security regressions or CVE re-introductions.

For detailed workflow specifications, state transitions, and scoring algorithms, see [Evidence Escalation, Similarity Triage, and Security Regression](#4.3).

Sources: `reversecore_mcp/prompts/__init__.py:1-48`, `reversecore_mcp/core/incident_reconstruction.py:1-50`

---

