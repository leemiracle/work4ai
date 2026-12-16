<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 2 Architecture & Directory Structure · fetched 2026-11-13 -->

# Architecture & Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/adapters/README.md](docs/adapters/README.md)
- [docs/adrs/README.md](docs/adrs/README.md)
- [docs/adrs/developer-experience-system.md](docs/adrs/developer-experience-system.md)
- [docs/adrs/directory-structure.md](docs/adrs/directory-structure.md)
- [docs/community.md](docs/community.md)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/specs/2026-07-31-developer-experience-system.md](docs/specs/2026-07-31-developer-experience-system.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [scripts/coding-agent-practices/inventory.mjs](scripts/coding-agent-practices/inventory.mjs)
- [scripts/npm-package/verify-pack.mjs](scripts/npm-package/verify-pack.mjs)

</details>



This page provides a high-level overview of the Better Harness repository layout, the principles governing its evolution, and the AI-routing conventions used to maintain order across multiple agent hosts.

## Core Architecture Principles

The repository is designed around **minimum runnable atomic capabilities**. Every business capability resides in a dedicated directory under `scripts/` and is intended to be copyable, executable, testable, and distributable [docs/ARCHITECTURE.md:10-10](). 

Key architectural boundaries include:
*   **Thin Facades**: The root CLI `scripts/better-harness.mjs` is a thin facade that dispatches to capability-owned commands with argv arrays and does not own product logic or host adapters [docs/ARCHITECTURE.md:12-14]().
*   **Host Isolation**: Host-specific shells (e.g., `.claude-plugin/`, `.qoder-plugin/`, `.cursor-plugin/`, `qwen-extension.json`) are kept thin, containing only native install and discovery metadata [docs/adrs/directory-structure.md:38-53](). Product logic remains in canonical owners like `skills/`, `models/`, or `scripts/` [docs/ARCHITECTURE.md:16-17]().
*   **Business-Named Boundaries**: The system avoids generic umbrellas like `scripts/core/` in favor of specific capabilities representing distinct concerns [docs/ARCHITECTURE.md:17-17](), [docs/ARCHITECTURE.md:36-36]().

### Code Entity Relationship: Architecture Routing

The following diagram illustrates how intent is routed from natural language space into specific code entities within the repository.

**Diagram: AI Intent Routing to Code Entities**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    A["'How do I evaluate my agent's work?'"]
    B["'Run a report on this session'"]
    C["'Improve my coding practices'"]
  end

  subgraph "Code_Entity_Space"
    A --> D["models/agent-work-loop.md"]
    B --> E["scripts/harness-analysis/cli.mjs"]
    C --> F["skills/change-traceability-review/SKILL.md"]
  end

  subgraph "Support_Logic"
    E --> G["scripts/session-analysis/platforms/"]
    F --> H["scripts/agent-customize/index.mjs"]
  end
```
Sources: [docs/ARCHITECTURE.md:16-17](), [docs/adrs/directory-structure.md:60-63](), [docs/adrs/directory-structure.md:86-89](), [docs/adrs/directory-structure.md:95-96]()

## Directory Structure Overview

The repository uses an AI-optimized directory structure categorized by status: `[active]`, `[generated]`, `[target]`, or `[candidate]` [docs/adrs/directory-structure.md:26-33]().

| Directory | Status | Purpose |
| :--- | :--- | :--- |
| `skills/` | `[active]` | Canonical shared workflows and execution contracts [docs/adrs/directory-structure.md:60-63](). |
| `models/` | `[active]` | Maturity models and embedded detector contracts [docs/adrs/directory-structure.md:64-67](). |
| `scripts/` | `[active]` | Executable automation split by business capability [docs/adrs/directory-structure.md:77-109](). |
| `references/` | `[active]` | Human guidance for session evidence, project harness, and agent customization [docs/adrs/directory-structure.md:130-136](). |
| `templates/` | `[active]` | Reporting structures and visual style grammars [docs/adrs/directory-structure.md:144-150](). |
| `hooks/` | `[active]` | Git lifecycle scripts and blast-radius analysis [docs/adrs/directory-structure.md:113-117](). |

For a detailed reference on directory ownership rules and contribution routing, see [Directory Structure ADR](#2.3).

Sources: [docs/adrs/directory-structure.md:34-150]()

## Evaluation & Maturity Models

The harness operates on two primary evaluation frameworks:
1.  **Agent Work Loop**: Evaluates task episodes across five lifecycle dimensions: Task Understanding, Controlled Execution, Change Validation, Reliable Delivery, and Learning Capture [README.md:124-133]().
2.  **Software Fluency**: Measures AI readiness via the AI Readiness Ladder (L1–L5) and harness-engineering contracts (F0–F4).

These models provide the scoring rules used by the `harness-analysis` capability to generate reports. For details, see [Evaluation Models](#2.1).

## Host Adapter Matrix & Capability Registry

Better Harness supports ten capability-level host adapters, including Claude Code, Codex, Qoder, Cursor, Qwen Code, GitHub Copilot, Grok, Kimi Code, Pi, and WorkBuddy [docs/docs/hosts/adapter-matrix.md:16-17]().

Adapters are responsible for:
*   **Session Evidence**: Normalizing logs (e.g., `updates.jsonl` for Grok) via `scripts/session-analysis/platforms/` [docs/adapters/README.md:34-45]().
*   **Asset Provisioning**: Inventorying host-local configurations and agent skills [scripts/coding-agent-practices/inventory.mjs:17-26]().
*   **Host Capability Registry**: Centralizing host identity and capability claims (e.g., `SESSION_ANALYSIS`, `ASSET_PRACTICES`) in `scripts/host-support/` [scripts/coding-agent-practices/inventory.mjs:18-26](), [docs/ARCHITECTURE.md:24-26]().

For details, see [Host Adapter Matrix & Capability Registry](#2.2).

### Code Entity Relationship: Evidence Flow

This diagram shows how evidence flows from various host-specific files into the centralized analysis scripts.

**Diagram: Evidence Flow from Host to Analysis**
```mermaid
graph LR
  subgraph "Host_Artifacts"
    H1[".claude-plugin/plugin.json"]
    H2[".agents/skills/SKILL.md"]
    H3["updates.jsonl"]
  end

  subgraph "Capability_Owners"
    SA["scripts/session-analysis/platforms/"]
    AC["scripts/agent-customize/providers/"]
    HA["scripts/harness-analysis/"]
  end

  H1 --> SA
  H3 --> SA
  H2 --> AC
  SA --> HA
  AC --> HA
  HA --> R["templates/reporting/"]
```
Sources: [docs/adapters/README.md:34-45](), [docs/adrs/directory-structure.md:95-96](), [docs/adrs/directory-structure.md:86-89]()

## Sub-Pages
*   [Evaluation Models](#2.1) — Detailed breakdown of the Agent Work Loop, Software Fluency, and AI Readiness Ladder.
*   [Host Adapter Matrix & Capability Registry](#2.2) — Technical specifications for all 10 supported hosts and the capability registry.
*   [Directory Structure ADR](#2.3) — The canonical reference for directory ownership, AI-optimized status, and contribution routing.

---

