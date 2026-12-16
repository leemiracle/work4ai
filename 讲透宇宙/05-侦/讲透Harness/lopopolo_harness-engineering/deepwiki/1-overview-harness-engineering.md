<!-- source: DeepWiki mcp.deepwiki.com · repo lopopolo/harness-engineering · page 1 Overview: Harness Engineering · fetched 2026-11-13 -->

# Overview: Harness Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)

</details>



Harness engineering is the practice of improving agent output by shaping the environment around it while holding the chosen model and coding agent constant as a "black box" [README.md:10-12](). Instead of focusing on prompt engineering or model fine-tuning, this discipline improves the two external levers available to an agent: **context** and **tools** [README.md:12-13]().

The goal of a harness is to enable a worker to recover intent, operate the real system, respect authority, prove the outcome, and leave the environment better equipped for the next run [README.md:13-15]().

### Core Philosophy: The Process-Data Iceberg

General model weights contain only the visible tip of an organization’s process-data iceberg [README.md:50-51](). Harness engineering focuses on the "last-mile" work of making the submerged data—operational state, local ontology, quality bars, and authority relationships—available to a capable worker [README.md:51-57]().

The following diagram maps the conceptual "Natural Language Space" of harness philosophy to the "Code Entity Space" of the repository.

**System Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Philosophy)"
        A["Nonfunctional Requirements"]
        B["Process-Data Iceberg"]
        C["The Whole Job"]
        D["Cumulative Coherence"]
    end

    subgraph "Code Entity Space (Implementation)"
        A --> E["docs/domain-modeling/"]
        B --> F["docs/last-mile-deployment/"]
        C --> G["docs/whole-job/"]
        D --> H["docs/durable-systems/"]
    end

    E -.-> I["'Make the Repository Teach the Agent'"]
    F -.-> J["'Deploy into the Private Iceberg'"]
    G -.-> K["'Give One Agent the Whole Job'"]
    H -.-> L["'Preserve Coherence'"]

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
Sources: [README.md:17-57](), [AGENTS.md:49-88](), [ARCHITECTURE.md:24-44]()

---

## Repository Navigation

This repository is a retrieval-optimized context bundle [ARCHITECTURE.md:3](). It is structured to provide just-in-time context for both human engineers and AI agents.

### For Agents
Agents should begin at `AGENTS.md` [AGENTS.md:3-9](). This file acts as the primary router, directing the agent to:
*   **Application Routing**: Choosing a procedure based on the task [AGENTS.md:11-25]().
*   **Working Loop**: A 6-step protocol for inspecting a target system and retrieving guidance [AGENTS.md:30-47]().
*   **Context Routing**: A table mapping unresolved decisions to specific thesis directories [AGENTS.md:49-88]().

### For Humans
Human readers should start with the [Thesis Index](docs/README.md) to understand the underlying arguments or the [Playbooks](playbooks/README.md) to see how to apply the practice to a codebase [README.md:59-66]().

**Repository Structure and Ownership**
| Path | Responsibility |
| :--- | :--- |
| `README.md` | Public definition and entry points [ARCHITECTURE.md:28]() |
| `AGENTS.md` | Decision-based routing for consuming agents [ARCHITECTURE.md:29]() |
| `docs/` | The "Twelve Arguments" and theoretical framework [ARCHITECTURE.md:31-32]() |
| `playbooks/` | Operational procedures for improving harnesses [ARCHITECTURE.md:34-37]() |
| `evals/` | Comparative evaluation methods and case studies [ARCHITECTURE.md:33]() |
| `sources/` | Bibliography, snapshots, and provenance data [ARCHITECTURE.md:40-42]() |

Sources: [ARCHITECTURE.md:24-44](), [AGENTS.md:1-29]()

---

## Child Sections

This guide is divided into the following detailed sections:

### [1.1. Repository Architecture and Navigation](#)
Explains the layered structure (root → docs → playbooks → sources) and the retrieval boundary [ARCHITECTURE.md:9-15](). It details the six architectural invariants that govern the repository, such as "Route just in time" and "Separate argument from evidence" [ARCHITECTURE.md:45-62]().

### [1.2. Getting Started: Agent and Human Entrypoints](#)
A practical guide to the operational loop. Details how `AGENTS.md` routes tasks based on "unresolved decisions" and how to use the context routing table to sharpen engineering choices without overriding target-local authority [AGENTS.md:30-91]().

**High-Level Retrieval Flow**
```mermaid
flowchart TD
    Start["Task: Improve Target Repository"] --> AgentGuide["AGENTS.md"]
    AgentGuide --> Inspect["Inspect Target Domain Model & Tools"]
    Inspect --> Decision{"Unresolved Decision?"}
    
    Decision -- "No" --> Implement["Implement with Local Evidence"]
    Decision -- "Yes" --> Route["Context Routing Table"]
    
    Route --> Thesis["docs/ (Theses)"]
    Thesis --> Playbook["playbooks/ (Procedures)"]
    Playbook --> Source["sources/ (Evidence)"]
    
    Implement --> Verify["Verify via Native Checks"]
```
Sources: [AGENTS.md:30-47](), [ARCHITECTURE.md:9-15](), [README.md:59-66]()

---

