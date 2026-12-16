<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/security-audit-skill · page 5 Agent Roles & Output Artifacts · fetched 2026-11-19 -->

# Agent Roles & Output Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



This page provides a high-level overview of the multi-agent orchestration model and the durable output artifacts produced during a security audit run. The skill decomposes the audit workflow into distinct agent roles (`parent`, `research`, and `general`) operating within strict write-isolation boundaries, and generates structured machine-readable and human-readable artifacts that track progress and findings [skills/security-audit/SKILL.md:21-30]().

For deep technical specifications, refer to the child pages:
- [Agent Types and Independence Boundaries](#5.1)
- [Multi-Run Coverage Strategy](#5.2)
- [Output Artifacts Reference](#5.3)

## Agent Specialization & Independence Boundaries

The security audit framework relies on an agent-neutral multi-agent model orchestrated by a `parent` coordinator [skills/security-audit/SKILL.md:21-30](). Work is delegated to specialized sub-agents: `research` agents for focused source exploration and factual verification, and `general` agents (hunters) for broad investigation and bounded local execution [skills/security-audit/SKILL.md:23-28](). To prevent cross-contamination and ensure adversarial integrity, every agent operates within a dedicated scratch directory (`scratch/`), and validation roles are strictly segregated from discovery roles [skills/security-audit/SKILL.md:66-76]().

For details on agent types, scratch/artifacts roots, and why validators must never be hunters, see [Agent Types and Independence Boundaries](#5.1).

### Multi-Agent Orchestration Diagram
```mermaid
graph TD
    Parent["ParentOrchestrator"] -->|"Delegates Recon"| ResearchAgent["ResearchAgent"]
    Parent -->|"Delegates Hunting"| GeneralAgent["GeneralAgent"]
    GeneralAgent -->|"Spawns Sub-Agent"| SubResearch["SubResearchAgent"]
    GeneralAgent -->|"Produces Findings"| Validation["IndependentVerifier"]
```
**Sources:** [skills/security-audit/SKILL.md:21-30]()

## Multi-Run Coverage Strategy

Because a single audit run is bounded by context window limits and time constraints, the skill supports additive multi-run executions [README.md:22-23](). Subsequent runs consume prior ledgers (`coverage-ledger.json`) and findings (`findings.json`) to skip fully covered units, revalidate changed source files, and resolve stale leads or conflicting verdicts [README.md:22-23]().

For details on how prior runs steer subsequent execution, see [Multi-Run Coverage Strategy](#5.2).

## Output Artifacts Reference

Each audit run produces a standardized suite of markdown and JSON artifacts that record system architecture, code coverage, validated vulnerabilities, and final summaries [README.md:10-16](). These include `architecture.md`, `coverage-ledger.json`, `findings.json`, `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`, and `run-metadata.json` [README.md:10-16](), [skills/security-audit/SKILL.md:58-64](). Parent-side code handles promotion from sandbox scratch to durable artifacts under strict size and path constraints [skills/security-audit/SKILL.md:40-41](), [skills/security-audit/SKILL.md:68-76]().

For details on the exact schema requirements and relationships between these files, see [Output Artifacts Reference](#5.3).

### Agent Roles to Code Entities Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ParentConcept["Parent Coordination"]
        ResearchConcept["Factual Exploration"]
        HunterConcept["Vulnerability Hunting"]
    end

    subgraph "CodeEntitySpace"
        SkillFile["SKILL.md"]
        ReconFile["RECONNAISSANCE.md"]
        HuntingFile["HUNTING.md"]
        LedgerFile["coverage-ledger.json"]
    end

    ParentConcept -->|"Governed by"| SkillFile
    ResearchConcept -->|"Guided by"| ReconFile
    HunterConcept -->|"Orchestrated by"| HuntingFile
    HunterConcept -->|"Updates"| LedgerFile
```
**Sources:** [README.md:28-30](), [skills/security-audit/SKILL.md:21-30]()

---
**Child Pages:**
- [Agent Types and Independence Boundaries](#5.1)
- [Multi-Run Coverage Strategy](#5.2)
- [Output Artifacts Reference](#5.3)

---

