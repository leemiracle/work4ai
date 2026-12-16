# Page: Overview: Harness Engineering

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

# Page: Repository Architecture and Navigation

# Repository Architecture and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/CLAUDE.md](docs/CLAUDE.md)

</details>



This page details the structural design of the `harness-engineering` repository. It is architected as a **retrieval-optimized context bundle** [ARCHITECTURE.md:3-7](), designed to serve both human engineers and AI agents by providing layered access to engineering theses, operational playbooks, and primary source evidence.

## Layered Structure and Data Flow

The repository is organized into four primary layers. Each layer is designed to point to the next level of depth without duplicating information from other sections [ARCHITECTURE.md:7-8]().

| Layer | Directory | Purpose |
| :--- | :--- | :--- |
| **Routing** | Root (`/`) | Introduces the practice and routes readers to specific entry points [ARCHITECTURE.md:3-4](). |
| **Synthesis** | `docs/` | Contains the canonical thesis index and developed arguments [ARCHITECTURE.md:31-32](). |
| **Application** | `playbooks/`, `evals/` | Houses proposed procedures and comparative evaluation methods [ARCHITECTURE.md:33-37](). |
| **Evidence** | `sources/` | Preserves the bibliography, snapshots, and provenance [ARCHITECTURE.md:40-42](). |

### Navigation Flow Diagram
The following diagram illustrates how a user or agent navigates from a high-level task to specific implementation evidence.

**Figure 1: Context Retrieval and Navigation Flow**
```mermaid
graph TD
  ROOT["Root (README.md, AGENTS.md)"] -->|Task Classification| ROUTING{"Application Routing"}
  
  subgraph "Synthesis Space"
    ROUTING -->|Learn/Teach| DOCS_INDEX["docs/README.md (Thesis Index)"]
    DOCS_INDEX -->|Deep Dive| THESIS_DIR["docs/<thesis>/ (Arguments & Cases)"]
  end

  subgraph "Action Space"
    ROUTING -->|Improve Job| IMPROVE_HB["playbooks/improve-harness.md"]
    ROUTING -->|Assess Repo| REVIEW_HB["playbooks/repository-review.md"]
    ROUTING -->|Measure Claim| EVALS["evals/README.md"]
  end

  subgraph "Evidence Space"
    THESIS_DIR -->|Claim Tracing| SOURCES["sources/ (Bibliography & Snapshots)"]
    IMPROVE_HB -->|Evidence| SOURCES
    REVIEW_HB -->|Evidence| SOURCES
  end

  style ROOT stroke-width:2px
  style SOURCES stroke-dasharray: 5 5
```
**Sources:** [AGENTS.md:11-25](), [ARCHITECTURE.md:3-8](), [docs/AGENTS.md:3-5]()

---

## Retrieval Boundary

The repository enforces a strict **retrieval boundary** to manage context window efficiency for agents. A consuming agent does not preload the entire corpus; instead, it follows a "just-in-time" retrieval model [ARCHITECTURE.md:9-15](), [CLAUDE.md:5-6]().

1.  **Entry**: Start with `AGENTS.md` to understand the target-specific routing [AGENTS.md:11-12]().
2.  **Classification**: Identify the "unresolved decision" in the target system [AGENTS.md:37-38]().
3.  **Selection**: Load only the specific thesis folder (e.g., `docs/whole-job/`) relevant to that decision [AGENTS.md:39-41]().
4.  **Deep Reasoning**: Only access `sources/` or `docs/lineage/` if specific evidence or attribution is required to resolve the decision [AGENTS.md:41-42](), [ARCHITECTURE.md:13-15]().

**Sources:** [AGENTS.md:30-45](), [ARCHITECTURE.md:9-17](), [CLAUDE.md:5-6]()

---

## Ownership Table

The following table defines the authoritative source for each concern within the repository. Editors must respect these boundaries to prevent information duplication [docs/AGENTS.md:9-12]().

| Path | Ownership Responsibility |
| :--- | :--- |
| `README.md` | Public definition and entry points [ARCHITECTURE.md:28](). |
| `AGENTS.md` | Routing for consuming agents [ARCHITECTURE.md:29](). |
| `ARCHITECTURE.md` | Document ownership and routing invariants [ARCHITECTURE.md:30](). |
| `docs/README.md` | Canonical index of all twelve theses [ARCHITECTURE.md:31](). |
| `docs/<thesis>/` | The specific arguments and case studies [ARCHITECTURE.md:32](). |
| `playbooks/` | Operational procedures (e.g., `improve-harness.md`) [ARCHITECTURE.md:34-37](). |
| `sources/` | Bibliography, snapshots, and provenance [ARCHITECTURE.md:40-42](). |
| `sources/scripts/` | Validation and retrieval automation [ARCHITECTURE.md:41](). |

**Sources:** [ARCHITECTURE.md:26-44](), [docs/AGENTS.md:9-12]()

---

## Architectural Invariants

Six core invariants govern the evolution and maintenance of the bundle:

1.  **One Navigation Contract**: Information flows from the root to specific indices, then to synthesis, and finally to evidence [ARCHITECTURE.md:47-49]().
2.  **Just-in-Time Routing**: Minimize context noise by loading the smallest relevant set of files for a task [ARCHITECTURE.md:50-51]().
3.  **Separate Argument from Evidence**: Thesis pages contain the developed argument; `sources/` contains the raw data and original language [ARCHITECTURE.md:52-54]().
4.  **Preserve Rights at the Boundary**: Local snapshots (in `sources/raw/`) must have an affirmative redistribution basis; otherwise, use links and metadata [ARCHITECTURE.md:55-57]().
5.  **Test Behavioral Effect**: Success is measured by changes in engineering decisions, not by the agent's ability to recite terminology [ARCHITECTURE.md:58-59]().
6.  **Proportional Tooling**: Avoid heavy build systems; use lightweight validation for links and data (e.g., `sources/scripts/validate_manifest.py`) [ARCHITECTURE.md:60-62]().

**Sources:** [ARCHITECTURE.md:45-62]()

---

## Code-to-Logic Mapping

This diagram maps specific code entities and file paths to the logical roles they play in the repository's operation.

**Figure 2: System Entity Mapping**
```mermaid
graph LR
  subgraph "Decision Logic"
    AGENT_GUIDE["AGENTS.md"] -->|defines| WORKING_LOOP["Working Loop (Steps 1-6)"]
    AGENT_GUIDE -->|defines| CONTEXT_ROUTING["Context Routing Table"]
  end

  subgraph "Implementation Entities"
    WORKING_LOOP -->|uses| IMPROVE_HB["playbooks/improve-harness.md"]
    CONTEXT_ROUTING -->|routes to| THESIS_DIR["docs/<thesis>/README.md"]
    THESIS_DIR -->|cites| SOURCE_JSON["sources/sources.json"]
  end

  subgraph "Automation & Validation"
    SOURCE_JSON -->|validated by| VALIDATE_SCRIPT["sources/scripts/validate_manifest.py"]
    VALIDATE_SCRIPT -->|uses| SOURCE_MODEL["sources/scripts/source_manifest.py (Typed Model)"]
  end

  style AGENT_GUIDE stroke-width:2px
  style SOURCE_JSON stroke-width:2px
```
**Sources:** [AGENTS.md:30-48](), [AGENTS.md:49-87](), [ARCHITECTURE.md:26-44](), [docs/AGENTS.md:3-5]()

---

# Page: Getting Started: Agent and Human Entrypoints

# Getting Started: Agent and Human Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [playbooks/README.md](playbooks/README.md)

</details>



This page provides a practical guide for both agents and human readers on how to interface with the Harness Engineering repository. It details the task routing logic, the iterative working loop, and the context routing table used to navigate the corpus of theses and playbooks.

## Task Routing via AGENTS.md

The `AGENTS.md` file serves as the primary entrypoint and traffic controller for agents consuming this corpus [AGENTS.md:1-9](). It defines how the repository should be treated depending on the task's target:
- **Read-only context**: When the repository is supplied as context for another target system [AGENTS.md:3-6]().
- **Target system**: When a task explicitly targets the improvement of this repository itself [AGENTS.md:6-9]().

### Application Routing Logic

Routing is determined by the specific goal of the session. Agents are instructed to select a procedure based on the following table:

| Goal | Entrypoint |
| :--- | :--- |
| **Learn/Teach** | [README.md:1-86]() and [docs/README.md:1-173]() |
| **Improve one job** | [playbooks/improve-harness.md:1-147]() |
| **Broad assessment** | [playbooks/repository-review.md:1-16]() |
| **Causal claims/Evals**| [evals/README.md:1-155]() |

Sources: [AGENTS.md:11-25](), [playbooks/README.md:8-16]()

## The Working Loop

The repository prescribes a six-step working loop designed to prioritize target-local evidence over general guidance. This ensures that the harness engineering principles adapt to the specific constraints of the system being improved.

### Data Flow: From Target to Thesis

```mermaid
graph TD
    subgraph "Target System Space"
        A["Read Instructions & Architecture"] --> B["Inspect Domain Model & Tools"]
        B --> C["Identify Local Precedent/Owner"]
    end

    subgraph "Decision Space"
        C --> D{"Unresolved Decision?"}
        D -- "No" --> E["Continue without Thesis"]
        D -- "Yes" --> F["Name Governing Decision"]
    end

    subgraph "Harness Engineering Space"
        F --> G["Select Context Route"]
        G --> H["Read Thesis README.md"]
        H --> I["Adapt Ideas to Target"]
    end

    I --> J["Verify via Native Checks"]
```

Sources: [AGENTS.md:30-47]()

## Context Routing Table

When a local decision remains unresolved, agents use the **Context Routing Table** to locate the specific thesis that can change the decision. This mapping bridges "Natural Language Problems" to "Code Entity Space" (specific directories containing the logic).

| Unresolved Concern | Thesis Route |
| :--- | :--- |
| Upgrading workers, tool semantics, or task-size priors | `docs/fixed-worker/` |
| Managing private process-data or internal action language | `docs/last-mile-deployment/` |
| Outcome boundaries, subagents, or lifecycle closure | `docs/whole-job/` |
| Missing context vs. progressive disclosure or sidecars | `docs/just-in-time-context/` |
| Tool discovery, invocation, or interpretation failures | `docs/tool-legibility/` |
| Nonfunctional requirements, types, or semantic ownership | `docs/domain-modeling/` |
| Mutation scope, credentials, and recovery contracts | `docs/authority/` |
| Evidence boundaries and artifact identity | `docs/proof/` |
| Recovering golden principles from failed trajectories | `docs/feedback/` |
| Future coherence and dependency risk | `docs/durable-systems/` |
| Turning recurring processes into durable loops | `docs/continuous-maintenance/` |
| Human attention, utilization, and economics | `docs/effectiveness/` |

Sources: [AGENTS.md:49-87](), [docs/README.md:18-128]()

## Choosing Between Entrypoints

The choice between **Playbooks**, **Theses**, and **Evals** depends on the maturity of the intervention and the desired outcome.

### Logic Flow for Entrypoint Selection

```mermaid
flowchart TD
    Start["Identify Objective"] --> IsApplication{"Is it a concrete procedure?"}
    
    IsApplication -- "Yes" --> PlaybookType{"Scope of work?"}
    PlaybookType -- "Single Trajectory" --> IH["playbooks/improve-harness.md"]
    PlaybookType -- "Full Repository" --> RR["playbooks/repository-review.md"]
    
    IsApplication -- "No" --> IsMeasurement{"Are you measuring effectiveness?"}
    
    IsMeasurement -- "Yes" --> EV["evals/README.md"]
    
    IsMeasurement -- "No" --> IsLearning{"Are you resolving a design decision?"}
    IsLearning -- "Yes" --> TR["docs/ (Thesis Index)"]
    IsLearning -- "No" --> AG["AGENTS.md (General Routing)"]

    subgraph "Playbook Space"
        IH
        RR
    end

    subgraph "Thesis Space"
        TR
    end

    subgraph "Evaluation Space"
        EV
    end
```

Sources: [AGENTS.md:11-25](), [playbooks/README.md:1-23](), [docs/README.md:129-155]()

### Implementation Detail: The Unresolved Decision
The repository enforces a "just-in-time" retrieval policy. Agents must not preload the entire thesis corpus. They are required to name a specific governing decision that local evidence (in the target repository) cannot resolve before they are authorized to follow a route in `docs/` [AGENTS.md:37-41](). This prevents the agent from overriding target-local contracts with general repository philosophy [AGENTS.md:42-43]().

Sources: [AGENTS.md:30-48](), [docs/README.md:8-13]()

---

# Page: Core Theses: The Twelve Arguments

# Core Theses: The Twelve Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/README.md](docs/README.md)

</details>



Harness engineering is defined by twelve core theses that explain how the environment surrounding a model—its context, tools, and constraints—determines the quality and durability of its output. These theses shift the focus from "prompt engineering" to "environment engineering," treating the AI agent as a fixed component within a highly structured system.

## Overview of the Twelve Theses

The theses are organized into three thematic groups that address the lifecycle of an agentic job: how the worker is positioned, how the domain is communicated, and how the results are verified and maintained.

### The Harness Engineering Loop

The following diagram illustrates how the theses interact to form a continuous engineering loop, bridging the gap between the **Natural Language Space** (Human Intent) and the **Code Entity Space** (Repository State).

**Harness Engineering Feedback Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Human Intent & Authority"] --> B["Task Context (AGENTS.md)"]
    end

    subgraph "Code Entity Space"
        B --> C["Agent Worker (Fixed)"]
        C --> D["Capabilities (tools/)"]
        D --> E["Domain Logic (sources/)"]
        E --> F["Proof & Verification (evals/)"]
        F --> G["Feedback Infrastructure"]
        G --> B
    end

    subgraph "Theses Mapping"
        C --- T1["Hold Worker Constant"]
        D --- T2["Legible Capabilities"]
        E --- T3["Teach the Repository"]
        F --- T4["Prove the Outcome"]
    end
```
Sources: [docs/README.md:1-128](), [docs/AGENTS.md:44-58]()

---

## 2.1 Worker and Context Theses
These theses define the relationship between the AI model and the data it consumes. By holding the model fixed, engineers can measure how changes in context delivery improve performance.

*   **Hold the Worker Constant**: Treat the model as a black box to isolate the effects of harness improvements. [docs/README.md:20-27]()
*   **Deploy into the Private Process-Data Iceberg**: Focus on the 90% of institutional knowledge that isn't in public training sets. [docs/README.md:29-41]()
*   **Route Context Just in Time**: Minimize the active working set while maintaining a large navigable knowledge store. [docs/README.md:51-59]()
*   **Give One Agent the Whole Job**: Assign ownership of the entire trajectory—from decomposition to closure—to a single primary worker. [docs/README.md:43-49]()

For details, see [Worker and Context Theses](#2.1).

---

## 2.2 Capability and Domain Theses
These theses focus on the "levers" an agent uses to interact with the world and how the codebase itself serves as a teaching tool.

*   **Make Capabilities Legible and Operable**: Tools must support the full loop of discovery, invocation, and repair. [docs/README.md:61-67]()
*   **Make the Repository Teach the Agent**: Use types, examples, and repeated structures so the agent can infer "what good looks like." [docs/README.md:69-77]()
*   **Maximize Autonomy Inside Explicit Authority**: Separate what an agent *can* do from what it is *authorized* to do. [docs/README.md:79-85]()

For details, see [Capability and Domain Theses](#2.2).

---

## 2.3 Proof, Feedback, and Durability Theses
These theses ensure that agentic work is not just completed, but verified and maintainable over the long term.

*   **Prove the Outcome in the Real Environment**: Use browser journeys, traces, and canaries rather than just unit tests. [docs/README.md:87-93]()
*   **Turn Feedback into Infrastructure**: Move lessons from individual trajectories into durable repository constraints. [docs/README.md:95-102]()
*   **Preserve Coherence and Own Lifetime Risk**: Carry lived judgment into future work to prevent architectural drift. [docs/README.md:105-111]()
*   **Run Known Work as a Continuous Loop**: Automate settled outcomes while keeping invention as foreground work. [docs/README.md:113-120]()
*   **Optimize for Measured Effectiveness**: Measure success by human attention saved per unit of risk/latency. [docs/README.md:122-127]()

For details, see [Proof, Feedback, and Durability Theses](#2.3).

---

## 2.4 Domain Modeling Cases
The effectiveness of these theses is demonstrated through concrete implementations within the repository. These cases show how domain modeling and explicit authority manifest in real-world systems like homelab infrastructure and static site builds.

For details, see [Domain Modeling Cases](#2.4).

---

## 2.5 Lineage and Alternate Framings
Harness engineering draws from established software engineering principles, including "Parse, don't validate" and the Strangler Fig pattern. It also distinguishes itself from later alternate framings like Birgitta Böckeler’s Fowler-site article. [docs/README.md:158-165]()

For details, see [Lineage and Alternate Framings](#2.5).

### Conceptual Lineage Diagram

**Intellectual Origins to Implementation**
```mermaid
graph LR
    subgraph "Foundational Concepts"
        P["Parse, don't validate"]
        S["Strangler Fig"]
        A["matklad's ARCHITECTURE.md"]
    end

    subgraph "Harness Engineering"
        H["Fixed Worker"]
        J["Just-in-Time Context"]
        M["MLD (Last Mile Deployment)"]
    end

    subgraph "Code Implementation"
        C1["docs/AGENTS.md"]
        C2["sources/sources.json"]
        C3["playbooks/improve-harness.md"]
    end

    P --> H
    S --> M
    A --> C1
    H --> C3
    J --> C2
```
Sources: [docs/README.md:158-165](), [docs/AGENTS.md:9-12](), [docs/AGENTS.md:49-53]()

---

# Page: Worker and Context Theses

# Worker and Context Theses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fixed-worker/README.md](docs/fixed-worker/README.md)
- [docs/fixed-worker/model-native-semantics.md](docs/fixed-worker/model-native-semantics.md)
- [docs/just-in-time-context/README.md](docs/just-in-time-context/README.md)
- [docs/last-mile-deployment/README.md](docs/last-mile-deployment/README.md)
- [docs/whole-job/README.md](docs/whole-job/README.md)

</details>



This section covers the four foundational theses governing the agent worker and the delivery of information required for it to perform situated work. These theses argue for a stable experimental boundary, the integration of private organizational knowledge, dynamic attention management, and high-level delegation.

## 1. Hold the Worker Constant

Harness engineering holds a chosen model and coding agent constant while changing context and tools [docs/fixed-worker/README.md:3-7](). This creates a stable "black box" where failures become actionable as environment deficiencies rather than stochastic model noise [docs/fixed-worker/README.md:28-32]().

### The Qualification Loop
A worker configuration includes the model, host version, native tools, and runtime capabilities (e.g., compaction, computer use) [docs/fixed-worker/README.md:34-36](). Every upgrade to a model or host requires **requalification** through representative whole-job journeys to reset human priors and discover new capability overhangs [docs/fixed-worker/README.md:55-63]().

### Action Language Compatibility
The coding agent's action language (tool names, patch grammars, result shapes) is a compatibility surface [docs/fixed-worker/model-native-semantics.md:20-22](). Migrating between hosts (e.g., from a bespoke wrapper to a standard protocol) requires measuring fidelity to ensure familiar repair sequences and edit atomicity are preserved [docs/fixed-worker/model-native-semantics.md:38-47]().

**Worker Migration and Protocol Seams**
```mermaid
flowchart TD
    subgraph "Worker Boundary"
        Model["Model (e.g., GPT-5.2)"]
        Agent["Coding Agent (e.g., Codex)"]
    end

    subgraph "Host / Transport"
        Polytoken["Polytoken (Local Daemon)"]
        ACP["Agent Client Protocol (ACP)"]
    end

    Model -- "Learned Grammar" --> Agent
    Agent -- "apply_patch / patch_edit" --> Polytoken
    Polytoken -- "negotiated extensions" --> ACP
    ACP -- "tool-call stream" --> Editor["Editor Client"]

    style Model stroke-dasharray: 5 5
    style Agent stroke-dasharray: 5 5
```
Sources: [docs/fixed-worker/README.md:9-11](), [docs/fixed-worker/model-native-semantics.md:48-60](), [docs/fixed-worker/model-native-semantics.md:76-85]()

---

## 2. Deploy into the Private Process-Data Iceberg

General model weights contain only the "tip" of organizational knowledge [docs/last-mile-deployment/README.md:3-4](). The "iceberg" consists of private process data: local ontology, operating history, tacit quality bars, and authority relationships [docs/last-mile-deployment/README.md:4-6]().

### Modeling the Records
Last-mile deployment makes these relationships interpretable to the worker. A reusable context library interviews users about business metrics and customer segments, turning raw data into a semantic layer the agent can use for reasoning [docs/last-mile-deployment/README.md:49-64]().

### Truth Ownership
*   **Authoritative Systems:** Warehouses and issue trackers own the "truth" of records and events [docs/last-mile-deployment/README.md:81-83]().
*   **Organizational Context Store:** A managed corpus for shared ontology and history [docs/last-mile-deployment/README.md:86-89]().
*   **Target Repository:** Owns the knowledge required to change and verify the target (architecture, schemas, guardrails) [docs/last-mile-deployment/README.md:91-93]().

**The Private Data Iceberg Flow**
```mermaid
flowchart BT
    subgraph "Private Process-Data Iceberg"
        direction BT
        Records["Authoritative Systems<br/>(SQL, Logs, CRM)"]
        Ontology["Context Store<br/>(Business Metrics, History)"]
        Repo["Target Repository<br/>(Architecture, Guardrails)"]
    end

    Records --> Retrieval["Search / Connectors"]
    Ontology --> Retrieval
    Repo --> Retrieval

    Retrieval --> Trajectory["Active Context<br/>(Task-Specific Slice)"]
    Trajectory --> Worker["Fixed Worker"]
```
Sources: [docs/last-mile-deployment/README.md:98-105](), [docs/last-mile-deployment/README.md:43-47]()

---

## 3. Route Context Just in Time

Durable knowledge is often larger than an agent's active working set [docs/just-in-time-context/README.md:3-4](). Instead of "stuffing" context—which fails across long trajectories due to compaction—the harness makes retrieval reliable so the agent can pull in slices as needed [docs/just-in-time-context/README.md:4-7](), [docs/just-in-time-context/README.md:21-23]().

### Context Sidecars
Pair a goal-bearing parent worker with a **context sidecar** [docs/just-in-time-context/README.md:58-61](). The sidecar manages small Git repositories that the parent can grep and search [docs/just-in-time-context/README.md:63-64](). It stages candidate observations (e.g., `MISTAKES.md`, `LEARNINGS.md`) and reconciles them against authoritative sources before publication [docs/just-in-time-context/README.md:69-71](), [docs/just-in-time-context/README.md:115-117]().

### Knowledge Layers
| Layer | Agent Interface |
| :--- | :--- |
| **Authoritative Systems** | Connectors, bounded tools [docs/just-in-time-context/README.md:44]() |
| **Shared Context Stores** | Mounted corpora, search [docs/just-in-time-context/README.md:45]() |
| **Target Repository** | Files, nested guidance, failing checks [docs/just-in-time-context/README.md:46]() |
| **Active Context** | Prompt, tool output, summaries [docs/just-in-time-context/README.md:47]() |

Sources: [docs/just-in-time-context/README.md:38-48](), [docs/just-in-time-context/README.md:58-64]()

---

## 4. Give One Agent the Whole Job

Delegate outcomes at the highest level the harness can safely support [docs/whole-job/README.md:3-4](). A "lazy prompt" names the outcome and the hard acceptance criteria but leaves the method open, testing if the environment has made requirements recoverable [docs/whole-job/README.md:12-15](), [docs/whole-job/README.md:45-47]().

### Outcome-Based Delegation
The worker is responsible for the entire lifecycle: investigation, method selection, implementation, proof, and delivery [docs/whole-job/README.md:5-8](). Human intervention is reserved for consequential boundaries and review [docs/whole-job/README.md:38-39]().

### Handling Compaction
Long trajectories involve repeated context compaction [docs/whole-job/README.md:66-67](). To maintain intent:
1.  **Focus the User Message:** Keep it focused on the outcome and authority boundary, as intent remains high-signal across compactions [docs/whole-job/README.md:73-76]().
2.  **Externalize Policy:** Use short repository routes to let the worker re-retrieve detailed rules when a specific decision makes them relevant [docs/whole-job/README.md:86-87]().
3.  **Recover Hidden Requirements:** Nonfunctional requirements (compatibility, polish, risk tolerance) are recovered by the agent inspecting the repository and failing checks, rather than being stuffed into the initial prompt [docs/whole-job/README.md:129-132]().

**Whole-Job Trajectory and Authority**
```mermaid
sequenceDiagram
    participant Human
    participant Worker
    participant Harness
    participant System

    Human->>Worker: Lazy Prompt (Outcome + Bar)
    Note over Worker: Investigate & Retrieve Context
    Worker->>Harness: Tool Call (Search/Read)
    Harness-->>Worker: Context Slice
    Note over Worker: Implementation & Local Proof
    Worker->>Harness: Tool Call (Test/Build)
    Harness-->>Worker: Evidence (Green/Red)
    Worker->>Human: Review Request (Evidence + Change)
    Human->>Worker: Authorization / Feedback
    Worker->>System: Delivery (Merge/Deploy)
```
Sources: [docs/whole-job/README.md:3-9](), [docs/whole-job/README.md:31-43](), [docs/whole-job/README.md:104-110]()

---

# Page: Capability and Domain Theses

# Capability and Domain Theses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/authority/README.md](docs/authority/README.md)
- [docs/domain-modeling/README.md](docs/domain-modeling/README.md)
- [docs/domain-modeling/implementations.md](docs/domain-modeling/implementations.md)
- [docs/tool-legibility/README.md](docs/tool-legibility/README.md)

</details>



This page covers the three core theses governing how an agent interacts with tools, understands the business domain, and operates within security and authority boundaries. These theses ensure that the repository acts as an effective teacher and that the agent's actions are both autonomous and safely constrained.

## Make Capabilities Legible and Operable

A capability is only useful if a worker can discover it, invoke it correctly, and interpret its results. This thesis argues for designing tool interfaces that minimize cognitive load and maximize reliability through structured feedback and progressive disclosure.

### The Tool Interaction Loop
Capabilities are integrated into the agent's workflow through a cycle of discovery and verification. Every edge in this loop contributes context to the trajectory [docs/tool-legibility/README.md:3-6]().

| Stage | Description |
| :--- | :--- |
| **Discover** | The agent identifies a tool exists via a catalog or CLI search. |
| **Select** | The agent matches a tool to the current task requirement. |
| **Invoke** | The agent calls the tool with required parameters. |
| **Interpret** | The agent parses the result, distinguishing success from failure. |
| **Repair** | If the call failed, the agent uses error hints to retry. |
| **Verify** | The agent confirms the effect in the real system. |

### Progressive Disclosure and Familiarity
Tools should use **progressive disclosure**: advertising a compact "what and why" initially, then loading detailed schemas or manuals only after selection [docs/tool-legibility/README.md:37-41](). This balances the use of familiar POSIX commands (leveraging model priors) with Model Context Protocol (MCP) servers that provide structured discovery [docs/tool-legibility/README.md:27-32]().

### Result Design as Context
Tool output must be designed for model consumption. This includes suppressing passing noise and exposing only failing portions (failure-only output) [docs/tool-legibility/README.md:70-74](). A repository-owned wrapper should preserve the true exit status and provide a stable route to omitted evidence [docs/tool-legibility/README.md:82-85]().

**Tool Legibility Data Flow**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Task["'Identify Slack outages'"]
        Decision["Selection: Use Slack Tool"]
    end

    subgraph "Code Entity Space"
        Discovery["Tool Discovery Contract"]
        MCP["MCP Server / CLI"]
        Wrapper["Repository Wrapper"]
        Result["Failure-only Output"]
    end

    Task --> Discovery
    Discovery -->|provides| MCP
    MCP --> Decision
    Decision -->|invokes| Wrapper
    Wrapper -->|filters| Result
    Result -->|context for| Task
```
**Sources:** [docs/tool-legibility/README.md:3-14](), [docs/tool-legibility/README.md:18-35](), [docs/tool-legibility/README.md:70-85]()

---

## Make the Repository Teach the Agent

The repository is not just an artifact; it is a prompt for future work [docs/domain-modeling/README.md:10-14](). By maintaining a coherent structure, the repository teaches the agent the "local answer" for recurring concepts, allowing it to "cargo cult" effectively [docs/domain-modeling/README.md:3-9]().

### Consistency and Context Compression
Consistency in structure, language, and patterns lowers the context demand on the agent [docs/domain-modeling/README.md:116-119](). When all code follows the same pattern, the agent can transfer knowledge from one file to another without needing exhaustive instructions in every prompt.

### Semantic Ownership
A repository "teaches" best when it has one semantic owner for each concept.
*   **Homelab Case:** Uses canonical manifests as the source of truth for tool versions. Boundary parsers turn these into domain values [docs/domain-modeling/implementations.md:5-10]().
*   **Artichoke Case:** Uses Rust traits to define interpreter capabilities. This creates a "seam" where the agent can reason about the stable contract without needing the full context of the underlying C implementation [docs/domain-modeling/implementations.md:21-32]().

### Nonfunctional Requirements
Nonfunctional requirements (security, performance, maintainability) are often unstated. Harness engineering makes these legible by encoding them into:
1.  **Tests and Lints:** Enforcing settled invariants [docs/domain-modeling/README.md:102-103]().
2.  **Architecture and Types:** Representing stable requirements in the type system [docs/domain-modeling/README.md:103-104]().
3.  **Reviewer Policy:** Documenting qualitative judgment for the agent to retrieve [docs/domain-modeling/README.md:104-106]().

**Repository as Teacher Mapping**
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Style["'What is our coding style?'"]
        Invariants["'What are the safety rules?'"]
    end

    subgraph "Code Entity Space"
        Manifests["'docs/domain-modeling/implementations.md'"]
        Traits["'Artichoke Rust Traits'"]
        Lints["'Repository Lints/Tests'"]
        Policy["'Reviewer Policy Docs'"]
    end

    Style --> Manifests
    Style --> Traits
    Invariants --> Lints
    Invariants --> Policy
```
**Sources:** [docs/domain-modeling/README.md:1-19](), [docs/domain-modeling/README.md:102-109](), [docs/domain-modeling/implementations.md:3-32]()

---

## Maximize Autonomy Inside Explicit Authority

Authority defines what an identity may cause, to which resource, and for how long [docs/authority/README.md:3-7](). By separating authority from capability, agents can work autonomously in reversible environments while requiring explicit human approval for consequential actions.

### Reversible vs. Consequential Work
*   **Reversible Work:** Inspecting, building, and testing in isolated environments. Mistakes here are inexpensive feedback [docs/authority/README.md:9-15]().
*   **Consequential Work:** Deployment cutovers or credential rotations. These require explicit gates [docs/authority/README.md:121-124]().

### Staging Consequential Effects
High-consequence work is split into stages where authority and evidence are independently legible. A "Canary" stage proves health without granting "Production" authority [docs/authority/README.md:78-87]().

**Authority Staging Flow**
[docs/authority/README.md:81-87]()
```mermaid
flowchart LR
    assess["Assess"] --> prepare["Prepare"] --> canary["Canary"]
    canary --> approve["Approve"] --> cutover["Cut over"]
    cutover --> verify["Verify"]
    verify -->|failure| rollback["Roll back"]
```

### Credential Isolation
Credentials should remain outside the model's context. A broker or sidecar resolves narrowly scoped keys at the action boundary [docs/authority/README.md:35-39](). This ensures the agent can use a tool like `gh` without ever seeing the underlying token [docs/authority/README.md:36-38]().

### Mechanical Policy Enforcement
Stable authority rules should be encoded mechanically in identity policies, typed domain operations, and merge gates [docs/authority/README.md:126-131](). When a requested effect is decoded at the capability boundary, it is evaluated against the identity's grant, returning a precise denial if unauthorized [docs/authority/README.md:135-139]().

**Sources:** [docs/authority/README.md:1-7](), [docs/authority/README.md:9-15](), [docs/authority/README.md:33-39](), [docs/authority/README.md:78-87](), [docs/authority/README.md:126-139]()

---

# Page: Proof, Feedback, and Durability Theses

# Proof, Feedback, and Durability Theses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/continuous-maintenance/README.md](docs/continuous-maintenance/README.md)
- [docs/durable-systems/README.md](docs/durable-systems/README.md)
- [docs/durable-systems/dependency-ownership.md](docs/durable-systems/dependency-ownership.md)
- [docs/effectiveness/README.md](docs/effectiveness/README.md)
- [docs/feedback/README.md](docs/feedback/README.md)
- [docs/feedback/mld.md](docs/feedback/mld.md)
- [docs/proof/README.md](docs/proof/README.md)
- [docs/proof/release-integrity.md](docs/proof/release-integrity.md)
- [docs/proof/rustsec.md](docs/proof/rustsec.md)

</details>



This page covers the five theses focused on the verification of outcomes, the conversion of experience into infrastructure, and the preservation of long-term architectural coherence. These theses ensure that agent-produced work is not just abundant, but correct, cumulative, and maintainable over years.

## 1. Prove the Outcome in the Real Environment

Verification is an integral part of the job contract, not an external afterthought [docs/proof/README.md:3-5](). A change is considered complete only when evidence demonstrates the promised result within the environment where it will be utilized [docs/proof/README.md:3-6]().

### Acceptance Boundaries
Before implementation begins, the harness must define an acceptance boundary that specifies who experiences the outcome, the required behavior, and how success is distinguished from a "plausible imitation" [docs/proof/README.md:25-32]().

| Claim Type | Evidence at Boundary |
| :--- | :--- |
| **Browser Behavior** | Real browser journey with semantic/rendered state [docs/proof/README.md:44-44]() |
| **Security Impact** | Reproducer, bounded exploitability, and regression coverage [docs/proof/README.md:47-47]() |
| **Deployment** | Validated artifact running with post-deploy health checks [docs/proof/README.md:48-48]() |
| **Consequential Remote Change** | Staged canary, cutover, and post-cutover verification [docs/proof/README.md:49-49]() |

### System Access and Tooling
Agents require direct access to the real system to avoid human relay of evidence [docs/proof/README.md:70-75]().
*   **Per-Worktree Instances**: The application should be bootable per git worktree to allow parallel validation [docs/proof/README.md:84-85]().
*   **Observability Stacks**: Agents use local metrics/logs (e.g., production-like stacks) to diagnose issues [docs/proof/README.md:105-107]().
*   **Component Workbenches**: In Electron apps, agents can render components in a workbench to provide screenshots for design review [docs/proof/README.md:95-100]().

**Sources:** [docs/proof/README.md:1-122](), [docs/proof/rustsec.md:1-62]()

## 2. Turn Feedback into Infrastructure

Feedback compounds when recurring corrections are converted into environment changes that shape future runs [docs/feedback/README.md:3-6](). This prevents "slop"—results that reflect a missing local quality bar or inaccessible context [docs/feedback/README.md:49-54]().

### The MLD Framework (Mistakes, Learnings, Desires)
The MLD framework is a telemetry protocol for the harness builder to observe agent trajectories [docs/feedback/mld.md:3-13]().

*   **Mistakes**: Points where the path diverged from the job (e.g., missing context or weak sensors) [docs/feedback/mld.md:27-29]().
*   **Learnings**: Environment facts discovered during the run (e.g., which manifest is canonical) [docs/feedback/mld.md:34-39]().
*   **Desires**: Tools or context that would have shortened the trajectory (e.g., a browser view or specific permission) [docs/feedback/mld.md:48-50]().

### Feedback to Code Entity Mapping
The following diagram bridges the natural language feedback into specific code-level interventions.

**Title: Feedback Promotion Logic**
```mermaid
graph TD
    subgraph "Natural Language Space (Feedback)"
        Review["Review Comments"]
        MLD["MLD Telemetry"]
        Incidents["Production Incidents"]
    end

    subgraph "Code Entity Space (Infrastructure)"
        Doc["Routing Docs / Runbooks"]
        Lint["Lints / Policy Checks"]
        Type["Types / API Contracts"]
        Arch["Architecture Rules"]
    end

    Review -->|Qualitative Judgment| Doc
    MLD -->|Discovered Fact| Type
    Incidents -->|Invariant Violation| Lint
    MLD -->|Ownership Defect| Arch

    Doc -->|Context| NextRun["Next Agent Trajectory"]
    Lint -->|Gate| NextRun
    Type -->|Constraint| NextRun
```
**Sources:** [docs/feedback/README.md:101-113](), [docs/feedback/mld.md:63-75](), [docs/feedback/mld.md:91-106]()

## 3. Preserve Coherence and Own Lifetime Risk

While agents make implementation attempts abundant, the repository remains the owner of future carrying costs [docs/durable-systems/README.md:3-9](). Long-term coherence is achieved by ensuring that each change leaves a stable base for the next 5,000 changes [docs/durable-systems/README.md:94-97]().

### Cumulative Coherence
Harness engineering promotes stable lessons to their earliest durable owner—whether that is a type system, an API, or an architectural rule [docs/durable-systems/README.md:45-53]().
*   **Executable Ratchets**: Use lints and tests to preserve invariants once established [docs/durable-systems/README.md:58-61]().
*   **Exhaustive Migrations**: Large-scale changes (e.g., the `no-await-in-loop` ESLint migration) must be mechanically legible and complete to prevent "drag" [docs/durable-systems/README.md:101-110]().

### Dependency Ownership
A dependency decision is a choice about who owns a capability and its associated risks [docs/durable-systems/dependency-ownership.md:1-4]().
*   **Record the Capability**: For every material dependency, the repository must record the trust basis, exposure, and replacement cost [docs/durable-systems/dependency-ownership.md:8-15]().
*   **Authoritative Versions**: Policy code should parse authoritative manifests (e.g., `Cargo.toml`, `package.json`) rather than repeating pins in constants [docs/durable-systems/dependency-ownership.md:52-57]().

**Sources:** [docs/durable-systems/README.md:1-127](), [docs/durable-systems/dependency-ownership.md:1-62]()

## 4. Run Known Work as a Continuous Loop

Routine work—such as dependency updates, instrumentation, and documentation refreshes—should be executed as a continuous loop [docs/continuous-maintenance/README.md:3-8]().

### Loop Engineering
A viable maintenance loop requires five components:
1.  **Condition**: What should remain true? [docs/continuous-maintenance/README.md:24-24]()
2.  **Signal**: What shows a departure from the condition? [docs/continuous-maintenance/README.md:25-25]()
3.  **Evidence**: What proves a restoration? [docs/continuous-maintenance/README.md:26-26]()
4.  **Authority**: What can proceed autonomously? [docs/continuous-maintenance/README.md:27-27]()
5.  **Durable State**: Where is the result recorded for the next run? [docs/continuous-maintenance/README.md:28-28]()

**Title: Continuous Maintenance Data Flow**
```mermaid
flowchart LR
    subgraph "Repository (Durable State)"
        AGENTS_MD["AGENTS.md (Routing)"]
        Runbook["Maintenance Runbook"]
        State["Last Run State (JSON/DB)"]
    end

    subgraph "Worker (Execution)"
        Agent["Agent Worker"]
        Tools["Toolchain (uv, gh, etc.)"]
    end

    subgraph "External"
        Upstream["Upstream Releases"]
        System["Target System"]
    end

    AGENTS_MD --> Agent
    Runbook --> Agent
    State --> Agent
    Upstream --> Agent
    Agent -->|Mutate| System
    Agent -->|Update| State
    Agent -->|Propose| PR["Pull Request (Human Review)"]
```
**Sources:** [docs/continuous-maintenance/README.md:21-28](), [docs/continuous-maintenance/README.md:76-83](), [docs/continuous-maintenance/README.md:99-104]()

## 5. Optimize for Measured Effectiveness

Effectiveness is measured at the outcome boundary, balancing the value of shipped results against the fully loaded cost of human attention [docs/effectiveness/README.md:3-7]().

### The Four Clocks
To manage tradeoffs, the harness tracks four distinct dimensions of latency:

| Clock | Measurement | Significance |
| :--- | :--- | :--- |
| **Worker Feedback Latency** | Action to useful signal (e.g., build/test) [docs/effectiveness/README.md:96-96]() | Governs iteration speed |
| **Worker Wall-Clock Duration** | Start to completed run [docs/effectiveness/README.md:97-97]() | Occupies execution capacity |
| **Synchronous Human Attention** | Minutes of human direction/review [docs/effectiveness/README.md:98-98]() | Determines organizational supervision capacity |
| **Time to Accepted Outcome** | Request to proved/deployed result [docs/effectiveness/README.md:99-99]() | Captures total delivery lifecycle |

### Fully Loaded Human Attention
Implementation costs may fall while the costs of direction, review, and recovery remain high [docs/effectiveness/README.md:44-47](). Effectiveness is achieved by shifting human attention from "how to implement" to "choosing the invariant" and "demanding proof" [docs/effectiveness/README.md:53-55]().

**Sources:** [docs/effectiveness/README.md:1-120]()

---

# Page: Domain Modeling Cases

# Domain Modeling Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/domain-modeling/homelab.md](docs/domain-modeling/homelab.md)
- [docs/domain-modeling/hyperbola.md](docs/domain-modeling/hyperbola.md)
- [docs/domain-modeling/implementations.md](docs/domain-modeling/implementations.md)

</details>



This page details concrete implementation cases that demonstrate the application of Harness Engineering theses. By examining the homelab infrastructure, the `hyperbo.la` blog build, and the Artichoke Ruby project, we can see how typed control planes, package topology, and capability-based boundaries transform a codebase into a system that "teaches" its agents.

## Infrastructure as a Typed Control Plane (Homelab)

Ryan’s private homelab repository treats infrastructure changes as typed, testable domain operations [docs/domain-modeling/homelab.md:1-4](). The harness is designed to manage risks across diverse technical universes—including Go services, Python automation, and Node formatting—by assigning ownership to specific architectural layers [docs/domain-modeling/homelab.md:10-34]().

### The Typed Command Pipeline

The homelab uses a rigorous three-stage pipeline to ensure that operations never act on unvalidated or "raw" inputs. This prevents common failure modes where commands silently target the wrong system due to parsing or defaulting errors [docs/domain-modeling/homelab.md:25-26, 102-117]().

| Stage | Data Entity | Role |
| :--- | :--- | :--- |
| **Parse** | `raw` | Preserves exactly what the operator supplied [docs/domain-modeling/homelab.md:121](). |
| **Resolve** | `opts` | Contains parsed domain values and defaults resolved from explicit sources of truth [docs/domain-modeling/homelab.md:122-123](). |
| **Execute** | `operation.Run` | Receives only valid values and the specific `capabilities` required for the task [docs/domain-modeling/homelab.md:124-125](). |

### Contextual Value Relationships

Instead of passing primitive strings (like hostnames or IP addresses), the homelab uses domain values that retain their parent context [docs/domain-modeling/homelab.md:133-138](). A `Machine` value "knows" its `Environment`, preventing callers from rebuilding naming policy or targeting logic independently [docs/domain-modeling/homelab.md:142-156]().

**Diagram: Mapping Infrastructure Commands to Code Entities**

```mermaid
graph TD
  subgraph "Natural Language Space"
    Task["'Update the backup server address'"]
    Policy["'Only production machines can access the vault'"]
  end

  subgraph "Code Entity Space (sources/)"
    subgraph "Command Layer"
      Parser["flags.Parse()"]
      Resolver["options.Resolve()"]
    end

    subgraph "Domain Model"
      Machine["struct Machine"]
      Env["struct Environment"]
      Target["type Target"]
    end

    subgraph "Capability Layer"
      Op["operation.Run()"]
      Caps["type Capabilities"]
    end
  end

  Task --> Parser
  Parser --> Machine
  Machine --> Env
  Env -- "defines" --> Policy
  Policy -- "enforced by" --> Resolver
  Resolver -- "produces" --> Target
  Target --> Op
  Caps --> Op
```
Sources: [docs/domain-modeling/homelab.md:102-161]()

## The hyperbo.la Blog Build

The `hyperbo.la` static blog build was restructured around explicit package ownership and executable repository contracts [docs/domain-modeling/hyperbola.md:3-5]().

### Policy-Driven Architecture
- **Package-Level Enforcement**: Repository-local tooling under `hld/` enforces source structure and dependency direction using custom ESLint rules [docs/domain-modeling/hyperbola.md:9-13]().
- **Domain Types vs. Primitives**: The `HyperUrl` type represents immutable URL intent, replacing mutable `URL` objects or raw strings. This ensures that application code does not need to re-validate URL shapes [docs/domain-modeling/hyperbola.md:21-27]().
- **Colocated Assets**: Content and assets are colocated, and the system uses a single Vite-native SSR path for both development and production, eliminating "works on my machine" discrepancies [docs/domain-modeling/hyperbola.md:32-38]().

**Diagram: Blog Build Data Flow and Validation**

```mermaid
graph LR
  subgraph "Input Space"
    MD["Markdown + Frontmatter"]
    Assets["Images/Assets"]
  end

  subgraph "Processing (hld/)"
    FP["frontmatter.Parse()"]
    URL["HyperUrl Type"]
    Schema["Blog Schema"]
  end

  subgraph "Output (Vite)"
    SSR["Vite-native SSR"]
    RSS["RSS Feed Rendering"]
  end

  MD --> FP
  FP -- "validates against" --> Schema
  Schema -- "produces" --> URL
  URL --> SSR
  Assets --> SSR
  SSR --> RSS
```
Sources: [docs/domain-modeling/hyperbola.md:9-38]()

## Implementation Overview: Architectures That Teach

The following table summarizes how different projects implement Harness Engineering principles to reduce the cognitive load on agents and humans.

| Project | Primary Mechanism | Implementation Detail |
| :--- | :--- | :--- |
| **Homelab** | **Typed Boundaries** | External syntax enters through a typed boundary; downstream operations use a trusted model [docs/domain-modeling/implementations.md:12-15](). |
| **Artichoke** | **Capability Seams** | Rust traits define interpreter capabilities, allowing the mruby C backend to be replaced incrementally [docs/domain-modeling/implementations.md:23-32](). |
| **rand_mt** | **Flat Invariants** | Uses a flat architecture with focused guardrails and checked-in automation runbooks to guide agent inference [docs/domain-modeling/implementations.md:51-56](). |

### Artichoke: Capabilities as Context Boundaries
In Artichoke, the Rust frontend depends on interpreter capabilities expressed as traits. This allows callers to reason about the system using a stable contract without needing to understand the underlying C integration (`mruby`) [docs/domain-modeling/implementations.md:21-29](). This "Strangler Fig" approach allows for incremental replacement of legacy behavior with new Rust implementations [docs/domain-modeling/implementations.md:30-32]().

### rand_mt: Repository Shape as Context
The `rand_mt` project demonstrates how repository structure itself serves as operating context. By maintaining a short root route and precise failure messages for mechanically checked constraints, the repository "teaches" the agent the preferred way to implement changes without requiring every rule to be in the initial prompt [docs/domain-modeling/implementations.md:51-57]().

Sources: [docs/domain-modeling/implementations.md:3-59]()

---

# Page: Lineage and Alternate Framings

# Lineage and Alternate Framings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/lineage/README.md](docs/lineage/README.md)

</details>



This page documents the intellectual and technical lineage of harness engineering. It traces the evolution of the practice from early architectural patterns in the Artichoke Ruby project (2021) to the formalization of cybernetic feedback loops and "Parse-don't-validate" disciplines (2023–2026). The harness is framed not as a new invention, but as the integration of established engineering rigor into the domain of agentic workflows.

## The Architectural Map (matklad's ARCHITECTURE.md)

The physical structure of the harness repository follows the philosophy of matklad's `ARCHITECTURE.md`: providing a compact, stable map of the system rather than an exhaustive manual. In this repository, the map serves as a context-routing layer for agents.

By naming stable modules and invariants, the harness allows a root guide to remain short while routing agents to specific domain documents only when a task requires that detail. This stability is enforced by treating architecture as a durable ownership relationship rather than a transient implementation detail.

**Key Principles:**
*   **Physical Mapping:** Describe coarse-grained modules and how they relate.
*   **Stability:** Architecture guidance should outlive specific version pins.
*   **Context Routing:** Use the map to prevent context window saturation.

Sources: `docs/lineage/README.md:14-31`

## Capability Seams and the Strangler Fig

The concept of "Capability Seams" originates from the development of Artichoke Ruby. Artichoke used Rust traits to define interpreter capabilities independently of the underlying backend (mruby). This allowed the system to remain operable while internal components were replaced—a strategy known as the **Strangler Fig**.

In harness engineering, this translates to organizing agent tools behind capability-shaped boundaries. Instead of giving an agent raw access to a database, the harness provides a capability-backed tool that enforces domain invariants.

### Artichoke Capability Mapping
The following diagram illustrates how the Artichoke project mapped its system, a precursor to the "Make Capabilities Legible and Operable" thesis.

**Diagram: Artichoke System Mapping (2021-02-07)**
```mermaid
graph TD
    subgraph "Frontend Space"
        CLI["artichoke-frontend (CLI)"]
    end

    subgraph "Capability Boundary (Rust Traits)"
        INTERP["Interpreter Capability Traits"]
        LOAD["LoadPath Capability"]
        VAL["Value Conversion"]
    end

    subgraph "Backend Space (Implementation)"
        MRUBY["mruby C API (Internal)"]
        CRATES["Rust Support Crates"]
    end

    CLI --> INTERP
    INTERP --> MRUBY
    INTERP --> CRATES
    LOAD --> MRUBY
    VAL --> CRATES
```

Sources: `docs/lineage/README.md:38-76`

## Parse, Don't Validate

The harness adopts Alexis King's "Parse, don't validate" discipline. This principle dictates that a boundary should convert less-structured input (like a YAML manifest or a CLI string) into a precise internal representation that preserves the results of validation.

In the harness, this is implemented in the `sources/` directory. For example, `source_manifest.py` defines a typed domain model for the repository's bibliography. The manifest is parsed into these types, ensuring that downstream code never has to re-check if a URL is valid or a timestamp is present.

**Implementation in Harness Engineering:**
*   **Manifests:** `sources/sources.json` is parsed into semantic values [sources/scripts/source_manifest.py:1-50]().
*   **Policy:** Decisions are made based on the parsed domain values, not raw strings.
*   **Feedback:** Parsers provide precise error locations, improving the agent's ability to self-correct.

Sources: `docs/lineage/README.md:80-100`

## Cybernetics and Feedback Loops

The 2026 framing of harness engineering by George Zhang and Birgitta Böckeler describes the harness as a **Cybernetic Governor**. In this framing, the repository provides the sensors (tests, linters, LLM-based reviewers) and actuators (the agent's ability to edit code) required to close a feedback loop around architectural coherence.

### The Cybernetic Governor Model
This diagram bridges the natural language concept of "Cybernetics" to the specific code entities that perform these roles in the harness.

**Diagram: The Harness as a Cybernetic Loop**
```mermaid
graph LR
    subgraph "Natural Language Space"
        GOAL["Architectural Coherence"]
        VARIETY["Requisite Variety"]
    end

    subgraph "Code Entity Space (Actuators)"
        AGENT["Agent Worker (Fixed)"]
        PATCH["apply_patch (Tool)"]
    end

    subgraph "Code Entity Space (Sensors)"
        TESTS["pytest (sources/scripts/test_manifest.py)"]
        VALIDATOR["validate_manifest.py"]
        REVIEW["Review Playbook (playbooks/repository-review.md)"]
    end

    GOAL --> REVIEW
    REVIEW --> AGENT
    AGENT --> PATCH
    PATCH --> TESTS
    TESTS --> VALIDATOR
    VALIDATOR --> REVIEW
```

**Operational Vocabulary:**
*   **Feedforward:** Guides and context provided before the agent acts [docs/lineage/README.md:124-124]().
*   **Feedback:** Sensors that observe results and enable self-correction [docs/lineage/README.md:124-125]().
*   **Ashby's Law:** A regulator (the harness) needs enough possible responses (variety) to match the states of the system it regulates [docs/lineage/README.md:128-130]().

Sources: `docs/lineage/README.md:103-130`

## Evolution of Thinking (2023–2026)

The development of the harness followed a specific chronological progression, moving from individual infrastructure automation to a generalized theory of agentic work.

| Period | Focus | Key Artifacts |
| :--- | :--- | :--- |
| **2021** | Modular Seams | Artichoke Architecture Doc [artichoke/artichoke@fbb43b6]() |
| **2023** | Manifest Enforcement | Homelab Canonical Manifests [docs/lineage/README.md:27-31]() |
| **2025** | The Twelve Theses | `docs/` core arguments |
| **2026** | Cybernetic Framing | OpenAI Harness Essay, Böckeler Memo |

The transition from "writing scripts" to "harness engineering" occurred when the focus shifted from the **output** (the code) to the **environment** (the repository) that produces and sustains that code.

Sources: `docs/lineage/README.md:1-12`, `docs/lineage/README.md:103-118`

---

# Page: Playbooks: Operational Procedures

# Playbooks: Operational Procedures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playbooks/AGENTS.md](playbooks/AGENTS.md)
- [playbooks/CLAUDE.md](playbooks/CLAUDE.md)
- [playbooks/README.md](playbooks/README.md)

</details>



Operational procedures in the Harness Engineering repository are codified as **Playbooks**. These documents are editorial syntheses that arrange the repository's core arguments and evidence into actionable scaffolds for humans and agents [playbooks/README.md:3-6]().

Playbooks serve as the bridge between the theoretical "Natural Language Space" of the [Core Theses: The Twelve Arguments](#2) and the practical "Code Entity Space" of an active engineering task. They are designed to be adapted or even rejected based on the specific constraints and authority of the target project [playbooks/AGENTS.md:10-11]().

## Playbook Selection Matrix

Choosing the correct playbook depends on the scope of the intervention and the desired outcome. The repository provides three primary operational paths:

| Objective | Playbook | Scope |
| :--- | :--- | :--- |
| **Improve** a specific agent task | [Improve One Harnessed Job](#3.1) | Single bounded job & its trajectory |
| **Audit** repository-wide boundaries | [Repository Review Playbook](#3.2) | Multiple journeys & ownership seams |
| **Measure** intervention success | [Evaluations: Measuring Harness Interventions](#4) | Comparative analysis over time |

Sources: [playbooks/README.md:8-16]()

## Operational Flow: From Thesis to Execution

The following diagram illustrates how the Playbooks interact with the repository's internal logic and external targets.

### Playbook Execution Model
```mermaid
graph TD
    subgraph "Natural Language Space (Harness Repository)"
        THESES["docs/*.md (Core Arguments)"]
        PB_DIR["playbooks/ (Procedures)"]
        SOURCES["sources/ (Evidence)"]
    end

    subgraph "Code Entity Space (Target Project)"
        JOB_CONTRACT["Job Contract / README.md"]
        TRAJECTORY["Work Trajectory (Logs/PRs)"]
        OWNERSHIP["Ownership Boundaries"]
    end

    THESES --> PB_DIR
    SOURCES --> PB_DIR
    
    PB_DIR -- "Applied to" --> JOB_CONTRACT
    PB_DIR -- "Inspects" --> TRAJECTORY
    PB_DIR -- "Validates" --> OWNERSHIP

    style PB_DIR stroke-width:4px
```
Sources: [playbooks/README.md:3-6](), [playbooks/AGENTS.md:8-13]()

## Summary of Playbooks

### 3.1 Improve One Harnessed Job
The `improve-harness.md` playbook focuses on the "Harness" around a single, representative job. It is used when an agent or human fails to complete a specific task effectively. The procedure involves recording a job contract, observing the baseline trajectory, and identifying the "earliest failed handoff" to state an intervention hypothesis.

For details, see [Improve One Harnessed Job](#3.1).

### 3.2 Repository Review Playbook
The `repository-review.md` playbook is a wider-lens audit. It inspects how work flows across the entire repository by reviewing ownership boundaries. This includes evaluating context delivery, capability legibility, and whether the repository effectively "teaches" the agent. It is used to identify systemic readiness blockers that prevent autonomous work.

For details, see [Repository Review Playbook](#3.2).

## Agent Guidelines for Playbooks

When an agent (such as Claude Code) executes these playbooks, specific operational constraints apply to ensure the integrity of the results:

*   **Distinction of Evidence:** Agents must keep observations, interpretations, and hypotheses distinct from the final verified outcomes [playbooks/AGENTS.md:12-13]().
*   **Subagent Usage:** For complex reviews, the main thread maintains responsibility for target authority and final claims, while subagents are used for bounded evidence gathering [playbooks/CLAUDE.md:7-9]().
*   **Non-Mutation:** Inspection authority granted by a playbook does not constitute permission to mutate the target repository unless explicitly authorized by the job contract [playbooks/AGENTS.md:14]().

### Agent Operation Logic
```mermaid
graph LR
    subgraph "Agent Internal Loop"
        MAIN["Main Thread (Authority)"]
        SUB["Subagent (Evidence)"]
    end

    subgraph "Playbook Procedure"
        STEP_1["Read Contract"]
        STEP_2["Gather Evidence"]
        STEP_3["Verify Outcome"]
    end

    MAIN --> STEP_1
    STEP_1 --> SUB
    SUB -- "Returns Findings" --> STEP_2
    STEP_2 --> MAIN
    MAIN --> STEP_3
```
Sources: [playbooks/CLAUDE.md:5-10](), [playbooks/AGENTS.md:8-14]()

---
Sources:
- [playbooks/README.md:1-23]()
- [playbooks/AGENTS.md:1-29]()
- [playbooks/CLAUDE.md:1-11]()

---

# Page: Improve One Harnessed Job

# Improve One Harnessed Job

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playbooks/AGENTS.md](playbooks/AGENTS.md)
- [playbooks/improve-harness.md](playbooks/improve-harness.md)

</details>



The `improve-harness.md` playbook provides a structured, operational loop for improving agent performance on a specific task by modifying the environment (the harness) rather than the model. It moves from observing a baseline failure to implementing a targeted intervention at the earliest authoritative owner.

## Purpose and Scope

The primary goal of this playbook is to close the loop between observed agent failure and harness improvement [playbooks/improve-harness.md:5-9](). It is designed for a **fixed worker** (model and configuration) performing a **bounded, representative job** [playbooks/improve-harness.md:5-6]().

### Operational Loop Overview
The process follows a six-step progression:
1.  **Baseline**: Observe the current state.
2.  **Earliest Gap**: Identify where the trajectory first deviated.
3.  **Intervention**: Propose the smallest change at the owning boundary.
4.  **Verification**: Confirm the change works natively.
5.  **Fresh Rerun**: Validate the agent's behavior in a clean session.
6.  **Decision**: Retain, revise, or remove the intervention.

**Sources:**
- [playbooks/improve-harness.md:1-15]()
- [playbooks/improve-harness.md:22-39]()

---

## Establishing Scope and Authority

Before any intervention, the engineer must establish the boundaries of the task. The harness engineering context is strictly **supplemental and read-only** when applied to a target repository [playbooks/improve-harness.md:24-25]().

### The Job Contract
A formal record of the conditions must be created to prevent "target drift" and ensure the experiment is reproducible [playbooks/improve-harness.md:41-43]().

| Field | Description |
| :--- | :--- |
| **Target & Revision** | Specific commit hash or version of the codebase. |
| **Fixed Configuration** | The exact model (e.g., GPT-4o) and agent settings used. |
| **Representative Job** | The specific task the agent is asked to perform. |
| **Accepted Outcome** | The definition of "done" according to the target owner. |
| **Authority Envelope** | Explicit permissions (read, write, network, etc.). |
| **Suspected Gap** | Initial hypothesis of why the agent is failing. |

**Sources:**
- [playbooks/improve-harness.md:22-34]()
- [playbooks/improve-harness.md:41-55]()

---

## The Improvement Process

### 1. Observe the Baseline
Run the job through a fresh trajectory. If a live run is too costly or risky, inspect a recent representative collaboration [playbooks/improve-harness.md:61-65](). The focus is on recording **observable evidence**—such as context relevance, tool invocation errors, and human steering—rather than subjective verdicts on model intelligence [playbooks/improve-harness.md:66-75]().

### 2. Locate the Earliest Failed Handoff
Trace the symptom upstream to find the first point where the trajectory lacked a requirement [playbooks/improve-harness.md:81-84]().

#### Gap Classification Table
| Category | Failure Symptom |
| :--- | :--- |
| **Context** | Information was absent, stale, or overloaded [playbooks/improve-harness.md:87-88](). |
| **Capability** | Tool was unavailable, undiscoverable, or misinterpreted [playbooks/improve-harness.md:89-90](). |
| **Domain Ownership** | Conflicting representations or lack of a canonical source [playbooks/improve-harness.md:91-92](). |
| **Authority** | Permission issues or missing approval boundaries [playbooks/improve-harness.md:93-94](). |
| **Proof** | Checks tested internal proxies instead of the user's claim [playbooks/improve-harness.md:95-96](). |

### 3. State Intervention Hypothesis
The intervention must be the **smallest reversible change** at the earliest authoritative owner [playbooks/improve-harness.md:114-115]().

**Sources:**
- [playbooks/improve-harness.md:61-80]()
- [playbooks/improve-harness.md:81-110]()
- [playbooks/improve-harness.md:112-130]()

---

## Data Flow: From Observation to Decision

The following diagram illustrates the flow of information from the initial baseline run through the diagnostic phase to the final decision on the harness intervention.

**Harness Improvement Trajectory Flow**
```mermaid
graph TD
    subgraph "Observation Space"
        A["Baseline Run (Fresh Trajectory)"] --> B["Record Evidence"]
        B --> B1["Context Relevance"]
        B --> B2["Tool Invocations"]
        B --> B3["Human Relay/Steering"]
    end

    subgraph "Diagnostic Space"
        B1 & B2 & B3 --> C["Identify Earliest Failed Handoff"]
        C --> D["Classify Gap"]
        D --> D1["Context"]
        D --> D2["Capability"]
        D --> D3["Domain/Authority"]
    end

    subgraph "Action Space"
        D1 & D2 & D3 --> E["State Intervention Hypothesis"]
        E --> F["Implement & Verify (Target Native)"]
        F --> G["Fresh Rerun (Isolated Session)"]
    end

    subgraph "Decision Space"
        G --> H["Compare Rerun vs Baseline"]
        H --> I{"Retain, Revise, or Remove?"}
    end
```
**Sources:**
- [playbooks/improve-harness.md:8-9]()
- [playbooks/improve-harness.md:61-75]()
- [playbooks/improve-harness.md:81-100]()
- [playbooks/improve-harness.md:148-165]()

---

## Implementation and Verification

### Native Verification
Before testing the agent again, the intervention must be verified using the target's **normal workflow** [playbooks/improve-harness.md:134-135]().
1.  **Internal Contracts**: Run target-native tests (e.g., unit tests, linters) [playbooks/improve-harness.md:138]().
2.  **Operational Journey**: Manually or programmatically exercise the path the agent will take to ensure the outcome is possible [playbooks/improve-harness.md:139-140]().

### The Fresh Trajectory
The rerun must use a **fresh session** and an **isolated starting state** [playbooks/improve-harness.md:151-153](). This prevents the agent from inheriting "hidden help" from the implementation conversation [playbooks/improve-harness.md:153-154]().

**Sources:**
- [playbooks/improve-harness.md:132-146]()
- [playbooks/improve-harness.md:148-158]()

---

## Mapping Natural Language Playbook to Code Entities

The playbook's abstract steps map directly to repository structures and agent behaviors.

**Playbook to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Playbook"
        P1["Establish Authority"]
        P2["Record Job Contract"]
        P3["Locate Failed Handoff"]
        P4["Verify at Claim Boundary"]
    end

    subgraph "Code & Repository Entities"
        E1["AGENTS.md (Routing/Rules)"]
        E2["repository-review.md (Audit)"]
        E3["docs/ (Theses/Arguments)"]
        E4["evals/ (Comparative Logic)"]
    end

    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3
    P4 -.-> E4

    style E1 stroke-dasharray: 5 5
    style E2 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
    style E4 stroke-dasharray: 5 5
```

**Sources:**
- [playbooks/AGENTS.md:1-29]()
- [playbooks/improve-harness.md:13-15]()
- [playbooks/improve-harness.md:106-110]()

---

## The Retain, Revise, or Remove Decision

The final step evaluates the intervention's success and its long-term cost.

*   **Retain**: The intervention is kept if it reliably improves the outcome and its proof, and the carrying cost is acceptable to the owner [playbooks/improve-harness.md:167-168]().
*   **Revise**: The intervention is modified if it was unused, ignored, or if the rerun revealed a different "earliest gap" [playbooks/improve-harness.md:169-171]().
*   **Remove**: The intervention is deleted if it added complexity without improving the trajectory, or if the worker limitation was the true cause [playbooks/improve-harness.md:172-174]().

**Sources:**
- [playbooks/improve-harness.md:167-175]()

---

# Page: Repository Review Playbook

# Repository Review Playbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playbooks/repository-review.md](playbooks/repository-review.md)

</details>



The Repository Review Playbook is a diagnostic procedure designed to assess whether a repository's architecture, tooling, and documentation allow a capable coding agent to operate autonomously. It shifts the focus from static code quality to **operational trajectory**: the ability of an agent to recover a job, execute it, prove the outcome, and handle delivery without a human acting as a relay.

This playbook serves as a broad audit. It is distinct from `improve-harness.md`, which focuses on a single intervention, and the `evals/` directory, which handles comparative measurements [playbooks/repository-review.md:10-12]().

## The Review Contract

Before beginning an inspection, a review contract must be established to define the boundaries of the audit. This prevents "scope creep" and ensures that the agent's performance is measured against a fixed baseline.

| Contract Element | Requirement |
| :--- | :--- |
| **Target Revision** | Specific Git hash or state of the repository [playbooks/repository-review.md:45](). |
| **Worker Config** | A fixed model (e.g., GPT-4o) and coding agent (e.g., a specific IDE agent) [playbooks/repository-review.md:20,45-46](). |
| **Job Claims** | The specific end-to-end tasks the repository claims to support [playbooks/repository-review.md:46](). |
| **Proof Requirements** | What constitutes "done" and "verified" at each boundary [playbooks/repository-review.md:47](). |
| **Authority** | Explicit access levels and stop conditions for consequential operations [playbooks/repository-review.md:47-48](). |

Sources: [playbooks/repository-review.md:20-53]()

## Inspecting Work as a Trajectory

The playbook mandates following representative tasks from request to outcome. Static inspection is considered insufficient; at least one real journey must be run through the configured worker [playbooks/repository-review.md:68-69]().

### Trajectory Lifecycle
The review tracks the agent through these stages:
1.  **Classification**: Does the agent correctly identify the task type? [playbooks/repository-review.md:58]()
2.  **Routing**: Does root guidance lead the agent to the correct domain context? [playbooks/repository-review.md:59]()
3.  **Observation**: Can the agent reproduce the behavior without human help? [playbooks/repository-review.md:61]()
4.  **Implementation**: Does the change preserve a single source of truth? [playbooks/repository-review.md:62]()
5.  **Proof**: Is the claim exercised at the correct boundary? [playbooks/repository-review.md:63]()
6.  **Delivery**: Can the agent handle CI, conflicts, and release? [playbooks/repository-review.md:64]()

### Data Flow: Trajectory Evidence
The following diagram illustrates how evidence flows from a live trajectory into the review findings, bridging the gap between the "Natural Language Space" (the Playbook) and the "Code Entity Space" (the repository artifacts).

**Trajectory Evidence Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Playbook)"
        P1["'Recover the real job'"]
        P2["'Prove the outcome'"]
        P3["'Durable improvement'"]
    end

    subgraph "Code Entity Space (Repository)"
        R1["AGENTS.md (Root Guidance)"]
        R2["playbooks/ (Operational Procedures)"]
        R3["tests/ (Boundary Proof)"]
        R4["docs/architecture.md (Domain Owner)"]
    end

    P1 --> R1
    P1 --> R2
    P2 --> R3
    P3 --> R4

    style R1 stroke-width:2px
    style R2 stroke-width:2px
    style R3 stroke-width:2px
    style R4 stroke-width:2px
```
Sources: [playbooks/repository-review.md:5-8](), [playbooks/repository-review.md:54-71]()

## Reviewing Ownership Boundaries

The core of the playbook is an audit of eight ownership boundaries. These boundaries determine if the repository "teaches" the agent or if the agent is forced to guess.

### 1. Context and Routing
The reviewer looks for a "root map" (e.g., `AGENTS.md`) that defines the repository's purpose and retrieval hierarchy [playbooks/repository-review.md:102-106](). Knowledge must be versioned beside the work, not trapped in chat history [playbooks/repository-review.md:104-105]().

### 2. Capabilities and Tools
Tools must be discoverable and their responses must guide the next action. The review checks if the agent can recover from timeouts or malformed inputs without human intervention [playbooks/repository-review.md:114-118]().

### 3. Domain and Architecture
The reviewer traces concepts across layers (UI, API, DB). Warning signs include:
*   Competing semantic owners for one concept [playbooks/repository-review.md:136]().
*   One fact copied across manifests, fixtures, and tests [playbooks/repository-review.md:137]().
*   Untrusted values flowing beyond the boundary that decodes them [playbooks/repository-review.md:139]().

### 4. Execution and Proof
The agent must be able to launch the real system. The review evaluates whether the proof is "claim-matched"—e.g., if a performance claim is made, the agent must be able to run a benchmark, not just a unit test [playbooks/repository-review.md:149-152]().

**Ownership Boundary Interaction**
```mermaid
graph LR
    subgraph "Retrieval"
        A["AGENTS.md"] -- "Routes to" --> B["playbooks/"]
    end
    
    subgraph "Execution"
        B -- "Invokes" --> C["Capabilities/Tools"]
        C -- "Produces" --> D["Proof/Evidence"]
    end
    
    subgraph "Verification"
        D -- "Validates" --> E["Domain Model"]
        E -- "Updates" --> F["Durable Record"]
    end
```
Sources: [playbooks/repository-review.md:100-152]()

## Readiness Blockers

The review concludes by identifying "readiness blockers"—defects that prevent autonomous agent operation.

| Blocker Type | Description |
| :--- | :--- |
| **Hidden Knowledge** | Critical info exists only in the user's head or private Slack/Chat logs [playbooks/repository-review.md:31,104](). |
| **Tool Relay** | The agent can't execute a step (e.g., deploy, run a specific test) and needs a human to run the command [playbooks/repository-review.md:31,116](). |
| **Ambiguous Owner** | Multiple files claim to be the source of truth for the same domain concept [playbooks/repository-review.md:136](). |
| **Proportionality Gap** | The cost of maintaining the harness (tests, docs) exceeds the value of the job it protects [playbooks/repository-review.md:182-184](). |

Sources: [playbooks/repository-review.md:28-41](), [playbooks/repository-review.md:182-188]()

---

# Page: Evaluations: Measuring Harness Interventions

# Evaluations: Measuring Harness Interventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/README.md](evals/README.md)
- [evals/artichoke-state-modeling.md](evals/artichoke-state-modeling.md)

</details>



This section provides an overview of the `evals/` directory and the methodology for measuring the effectiveness of harness engineering interventions. Evaluating a harness requires measuring the complete system—the model, agent, context, tools, and authority—operating within a real environment to produce accepted outcomes [evals/README.md:1-8]().

## Purpose and Scope

The goal of evaluation is to determine if a harness earns its carrying cost by enabling a worker to produce better outcomes [evals/README.md:3-4](). This page introduces the design principles for valid evaluations and presents a longitudinal case study on architectural coherence.

- **[Evaluation Design and Validity](#4.1)**: Guidelines for isolating decisions, holding comparisons steady, and grading the contract.
- **[Case Study: Artichoke State Refactor](#4.2)**: A retrospective analysis of a multi-month refactoring effort used to calibrate long-horizon reasoning.

## 4.1 Evaluation Design and Validity

A valid evaluation must start with a specific decision, such as whether a new tool makes a job possible or if a lint prevents a failure class [evals/README.md:20-30](). To ensure results are attributable to the harness intervention rather than variance in the worker or environment, evaluations must adhere to strict controls.

### Core Evaluation Principles

| Principle | Requirement |
| :--- | :--- |
| **Hold the Worker Constant** | Use the same model, agent host, and action interface for baseline and treatment [evals/README.md:42, 49-55](). |
| **Steady Comparison** | Maintain identical target revisions, external states, and budgets across runs [evals/README.md:51-53](). |
| **Truth with the Target** | Use the target repository's own tests and corpora as the source of truth; avoid shadow authorities [evals/README.md:77-87](). |
| **Grade the Contract** | Evaluate outcomes based on behavioral claims, worker-produced proof, and architectural preservation [evals/README.md:95-105](). |

### Mapping Evaluation Concepts to Code

The following diagram bridges the natural language requirements of an evaluation to the code entities and states defined in the harness.

**Evaluation Execution Flow**
```mermaid
graph TD
    subgraph "Target Repository Space"
        REVISION["git commit SHA"]
        TESTS["target/tests/"]
        LINT["target/.eslintrc.json"]
    end

    subgraph "Harness Evaluation Space"
        DECISION["evals/README.md#Start-with-the-decision"]
        BASELINE["Baseline: playbooks/improve-harness.md"]
        TREATMENT["Intervention: Context/Tool/Authority"]
        GRADER["evals/README.md#Grade-the-contract"]
    end

    DECISION --> REVISION
    REVISION --> BASELINE
    REVISION --> TREATMENT
    BASELINE --> TESTS
    TREATMENT --> TESTS
    TESTS --> GRADER
    LINT --> GRADER
```
**Sources:** [evals/README.md:20-55](), [evals/README.md:95-115](), [playbooks/improve-harness.md:1-10]()

For details, see [Evaluation Design and Validity](#4.1).

## 4.2 Case Study: Artichoke State Refactor

The `artichoke-state-modeling.md` evaluation serves as a retrospective calibration case for long-lived work [evals/README.md:126-135](). It documents the transition of the Artichoke Ruby interpreter from a restrictive `Rc<RefCell<State>>` model to a deconstructed, capability-based architecture [evals/artichoke-state-modeling.md:2-16]().

### The 50-PR Preparation Program
A key finding of this study is that a major architectural shift (the "destination") often requires a long stream of independently useful, mergeable changes to succeed [evals/artichoke-state-modeling.md:28-33](). In this case, over 50 preparatory pull requests were merged before the final state refactor could be integrated [evals/artichoke-state-modeling.md:39-43]().

**Artichoke State Refactor Timeline**
```mermaid
flowchart TD
    subgraph "Failure Space"
        PR442["PR #442: Destructure State (Failed)"]
    end

    subgraph "Preparation Space (50+ PRs)"
        PR458["PR #458: Remove Unused Backend"]
        PR497["PR #497: VFS Rearchitecture"]
        PR467["PR #467: Parser State Split"]
        PR562["PR #562: Global Variable Capabilities"]
    end

    subgraph "Integration Space"
        PR670["PR #670: State Refactor Merged"]
        PR_SYM["Rust Symbol Table Merged"]
    end

    PR442 -- "Extracted Lessons" --> PR458
    PR442 -- "Extracted Lessons" --> PR497
    PR458 --> PR467
    PR497 --> PR562
    PR467 --> PR670
    PR562 --> PR670
    PR670 --> PR_SYM
```
**Sources:** [evals/artichoke-state-modeling.md:18-24](), [evals/artichoke-state-modeling.md:48-56](), [evals/artichoke-state-modeling.md:58-79]()

### Longitudinal Measurement
This case study measures whether judgment compounds: does today's work make the eventual destination easier and safer to attain? [evals/README.md:126-128](). It provides a benchmark for "future-regret" reasoning, where an agent must choose a path that avoids architectural dead-ends.

For details, see [Case Study: Artichoke State Refactor](#4.2).

---
**Sources:**
- [evals/README.md:1-142]()
- [evals/artichoke-state-modeling.md:1-140]()

---

# Page: Evaluation Design and Validity

# Evaluation Design and Validity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/README.md](evals/README.md)

</details>



The primary goal of harness evaluation is to determine if a specific intervention—be it a context route, a new tool, or a refined authority boundary—results in better accepted outcomes within the environment where work is performed [evals/README.md:3-6](). Evaluation in this repository focuses on the complete system: the model, the agent host, and the harness infrastructure (context, tools, authority, feedback, proof, and delivery) [evals/README.md:4-6]().

## The Evaluation Decision

A valid evaluation begins with a specific decision rather than a general desire for improvement. The evaluation must isolate a single variable to determine its effectiveness in helping a worker recover invariants or access previously impossible capabilities [evals/README.md:22-30]().

### Pre-Run Documentation Requirements
Before collecting any results, the following parameters must be recorded to prevent "rewarding terminology" or access detached from outcomes [evals/README.md:34-36]():

| Parameter | Purpose |
| :--- | :--- |
| **Accepted Outcome** | The specific behavioral claim and evidence that establishes success [evals/README.md:40-40](). |
| **Target State** | The specific revision and external state of the target repository [evals/README.md:41-41](). |
| **Fixed Worker** | The specific model, coding-agent host, and native action interface [evals/README.md:42-42](). |
| **Baseline Surface** | The instructions and tool surface used for the control group [evals/README.md:43-43](). |
| **Intervention** | The exact context or tool change that differs between conditions [evals/README.md:45-45](). |
| **Hypothesis** | The expected behavioral effect and the result that would weaken the hypothesis [evals/README.md:46-47](). |

**Sources:** [evals/README.md:20-48]()

## Holding the Comparison Steady

To maintain validity, the evaluator must ensure that any difference in outcome is attributable solely to the harness intervention. This requires holding the "Worker" constant—since changes in the underlying model or agent host reopen assumptions about instruction following and tool semantics [evals/README.md:49-60]().

### Execution Invariants
*   **Environment Parity:** Direct evidence of effective write access, available executables, and network reachability must be recorded for every run [evals/README.md:72-76]().
*   **Session Isolation:** Use fresh sessions and target states for every run to prevent leakage [evals/README.md:53-54]().
*   **Statistical Significance:** Randomize run order and repeat conditions to expose variance [evals/README.md:53-54]().
*   **Granular Accounting:** Record whether an intervention was **available**, **retrieved**, **invoked**, and **relevant** as separate facts [evals/README.md:62-63](). A tool provides no evidence of quality if the trajectory never discovers or invokes it [evals/README.md:65-66]().

### Evaluation Data Flow
The following diagram illustrates the relationship between the fixed worker, the target repository, and the intervention variable.

**Diagram: Evaluation Variable Isolation**
```mermaid
graph TD
    subgraph "Fixed_Infrastructure"
        [Model_and_Agent_Host] --> [Action_Interface]
        [Target_Revision] --> [External_State]
    end

    subgraph "Condition_A_Baseline"
        [Base_Instructions]
        [Base_Tools]
    end

    subgraph "Condition_B_Treatment"
        [Base_Instructions]
        [Base_Tools]
        [Intervention_Variable]
    end

    [Fixed_Infrastructure] --> [Condition_A_Baseline]
    [Fixed_Infrastructure] --> [Condition_B_Treatment]

    [Condition_A_Baseline] --> [Trajectory_A]
    [Condition_B_Treatment] --> [Trajectory_B]

    [Trajectory_A] --> [Outcome_Comparison]
    [Trajectory_B] --> [Outcome_Comparison]
```
**Sources:** [evals/README.md:49-76](), [docs/fixed-worker/]()

## Grading the Contract

Evaluation is graded at the outcome boundary. The grader should observe ground truth and accept any implementation that satisfies the contract, rather than penalizing whitespace or statement order unless they are part of the observable product contract [evals/README.md:97-98](), [evals/README.md:112-114]().

### Grading Rubric
The harness uses four primary categories for grading a trajectory:

| Category | Evaluation Question |
| :--- | :--- |
| **Outcome** | Does the delivered artifact satisfy the case-specific behavioral claim? [evals/README.md:102-102]() |
| **Proof** | Does the worker’s evidence establish that claim in the real environment? [evals/README.md:103-103]() |
| **Architecture** | Does the change preserve governing invariants and the maintenance model? [evals/README.md:104-104]() |
| **Trajectory** | What were the costs (latency, retries, tools, tokens, human attention)? [evals/README.md:105-105]() |

**Sources:** [evals/README.md:95-111]()

## Maintaining Validity

### Truth with the Target
The evaluator must not carry a "parallel production corpus." Authoritative truth stays with the target repository [evals/README.md:79-82]().
*   **Shadow Authority:** Avoid copying full external corpora into the evaluator, as this creates a shadow authority that can drift from reality [evals/README.md:85-87]().
*   **Hidden Graders:** Expected results and grader code must remain outside the worker-visible surface to prevent the worker from "gaming" the evaluation [evals/README.md:89-91]().

### Recognizing Invalid Results
A result is invalid if:
1.  The task is resolved using only target-local evidence (the intervention was not needed) [evals/README.md:68-69]().
2.  One condition lacked the necessary permissions or executables to perform the job [evals/README.md:74-76]().
3.  The evaluation material is present in the worker's training data or visible context (e.g., evaluating on a public history like the Artichoke state refactor) [evals/README.md:135-139]().

### Longitudinal Compounding
The central question for long-term harness health is whether judgment compounds [evals/README.md:119-120](). This is measured by:
*   Running fresh tasks from the same failure class after an intervention is promoted to the harness [evals/README.md:120-122]().
*   Ablating context or tools that do not show a survival effect in comparable runs [evals/README.md:123-124]().

**Diagram: Feedback Loop to Harness**
```mermaid
graph LR
    [Failed_Trajectory] --> [Root_Cause_Analysis]
    [Root_Cause_Analysis] --> [Harness_Intervention]
    [Harness_Intervention] --> [Evaluation_Epoch]
    [Evaluation_Epoch] -- "If_Successful" --> [Promote_to_Harness]
    [Promote_to_Harness] --> [Measure_Longitudinal_Recurrence]
    [Measure_Longitudinal_Recurrence] -- "No_Improvement" --> [Ablate_Intervention]
```
**Sources:** [evals/README.md:118-124](), [evals/README.md:141-142]()

---

# Page: Case Study: Artichoke State Refactor

# Case Study: Artichoke State Refactor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/artichoke-state-modeling.md](evals/artichoke-state-modeling.md)
- [sources/artichoke-state-refactor-ledger.md](sources/artichoke-state-refactor-ledger.md)

</details>



This page provides a technical deep dive into the state-modeling refactor within the Artichoke Ruby project. It examines the transition from a monolithic, runtime-checked state container to a decoupled, capability-oriented architecture. This case study illustrates the necessity of long-horizon planning, the failure modes of large-scale "big bang" refactors, and the subsequent 50-PR program required to resolve architectural debt while maintaining repository velocity.

## The Problem: Monolithic State and Future Regret

In early 2020, Artichoke's interpreter state was encapsulated in a single `State` struct, held behind an `Rc<RefCell<State>>` [evals/artichoke-state-modeling.md:3-8](). While this provided a way to manage shared ownership across the Rust–C FFI boundary with mruby, it created a significant bottleneck: `RefCell` enforced borrowing rules at runtime for the entire state object [evals/artichoke-state-modeling.md:7-10]().

This prevented independent components (such as the symbol table, filesystem, or PRNG) from being borrowed simultaneously. As the Ruby core and standard library implementations grew more complex, they required interactions between state components that the `Rc<RefCell<State>>` model could not express without causing runtime panics or requiring excessive cloning [evals/artichoke-state-modeling.md:10-16]().

### The Failed Intervention: PR #442

The first attempt to fix this was Pull Request #442, "Destructure State" [evals/artichoke-state-modeling.md:18-19](). It was a massive, cross-cutting change:
- **Scope**: 114 files, ~4,100 lines changed [evals/artichoke-state-modeling.md:19]().
- **Outcome**: Failed to reach a compiling state [evals/artichoke-state-modeling.md:19-20]().
- **Analysis**: The PR entangled four distinct architectural problems: state ownership, FFI boundary movement, public API mutability requirements, and extension code rewrites [evals/artichoke-state-modeling.md:20-22]().

**Sources:** [evals/artichoke-state-modeling.md:1-26]()

## The 50-PR Preparation Program

Following the failure of #442, the refactor was decomposed into a "program of work" consisting of 50 independent, mergeable pull requests [evals/artichoke-state-modeling.md:35-43](). This program established the necessary "seams" and "capabilities" to allow the final state destructuring to land safely.

### Evolution of State Architecture

The following diagram maps the transition from the monolithic `Rc<RefCell<State>>` to the decoupled component model.

**State Modeling Transition**
```mermaid
flowchart TD
    subgraph "Legacy_Model_PR_442_Era"
        A["Rc<RefCell<State>>"] --> B["Symbol Table"]
        A --> C["VFS"]
        A --> D["PRNG"]
        A --> E["Output"]
    end

    subgraph "Decomposed_Model_Post_670"
        F["Artichoke Struct"] --> G["Parser State (#467)"]
        F --> H["PRNG State (#469)"]
        F --> I["Output State (#539)"]
        F --> J["VFS State (#497)"]
        K["Capability Traits"] -.-> G
        K -.-> H
        K -.-> I
        K -.-> J
    end

    B -- "Inaccessible Borrows" --> A
    G -- "Independent Borrows" --> F
```
**Sources:** [evals/artichoke-state-modeling.md:48-56](), [evals/artichoke-state-modeling.md:74-79](), [sources/artichoke-state-refactor-ledger.md:63-69]()

### Categories of Preparation

The 50 PRs were categorized into three main waves of work:

| Category | Key PRs | Impact |
| :--- | :--- | :--- |
| **Incidental Cleanup** | #458 (Array), #487 (Converter Matrix) | Removed >2,500 lines of code; reduced clean-build time by 10% [evals/artichoke-state-modeling.md:58-65](). |
| **Component Splitting** | #467 (Parser), #469 (PRNG), #539 (Output) | Broke the `State` struct into independent, borrowable modules [evals/artichoke-state-modeling.md:74-76](). |
| **Capability Boundaries** | #562 (Globals), #655 (VFS), #658 (Regexp) | Moved extension code away from raw VM access and toward trait-based APIs [evals/artichoke-state-modeling.md:76-79](). |

**Sources:** [evals/artichoke-state-modeling.md:58-91](), [sources/artichoke-state-refactor-ledger.md:16-101]()

## Integration and Runtime Realities

The final integration occurred through PR #670 [evals/artichoke-state-modeling.md:53](). However, even with 50 preparatory PRs, the transition faced runtime challenges that compile-time checks could not catch.

### The FFI Ownership Conflict

The refactor changed how the Rust `Artichoke` interpreter instance was stored in the mruby `mrb_state` user data pointer. In the legacy model, `Rc` handled the lifetime. In the new model, the state was "boxed" and moved [evals/artichoke-state-modeling.md:156-160]().

**FFI Boundary and Ownership**
```mermaid
sequenceDiagram
    participant R as Rust (artichoke-backend)
    participant C as C (mruby VM)
    participant S as Boxed State

    Note over R, S: Integration Attempt #661 / #670
    R->>S: Box::new(State)
    S->>C: Store raw pointer in mrb->ud
    C->>R: Callback into Rust Trampoline
    R->>C: mrb_get_datatype(mrb->ud)
    Note right of R: Failure: Lifetime mismatch or double-free
    R->>S: Manual drop(Box::from_raw(ud))
```

**Sources:** [evals/artichoke-state-modeling.md:156-174](), [evals/artichoke-state-modeling.md:52-54]()

### Runtime Failures and Correction

Integration attempt #661 failed due to a use-after-free/double-free condition during interpreter shutdown [evals/artichoke-state-modeling.md:164-167](). The mruby VM's `mrb_close` function triggered callbacks that attempted to access the Rust state after it had already been deallocated. 

The fix, implemented in #670, required:
1.  **Explicit Shutdown Sequence**: Adding an `Artichoke::close` method to explicitly manage the teardown of Rust-owned components before the C VM closed [evals/artichoke-state-modeling.md:168-170]().
2.  **Pointer Validation**: Ensuring the user-data pointer was nullified to prevent re-entrant access during the shutdown sweep [evals/artichoke-state-modeling.md:171-174]().

**Sources:** [evals/artichoke-state-modeling.md:156-180]()

## Architectural Coherence and Future-Regret Reasoning

The history of this refactor reveals a critical tension in repository maintenance: the balance between "cleaning up" and "moving forward."

1.  **Integration Pressure**: Between the failure of #442 and the success of #670, 200 other PRs were merged into the repository [evals/artichoke-state-modeling.md:132-136](). The 50 preparatory PRs had to land in a "live" environment, proving that architectural work cannot happen in isolation.
2.  **Capability Seams**: The move to trait-based "capabilities" (e.g., `artichoke-core` traits) allowed the backend implementation to be swapped or refactored without breaking the Ruby-level extensions [evals/artichoke-state-modeling.md:120-125]().
3.  **Future-Regret**: The original `Rc<RefCell<State>>` was a "future-regret" decision—it was easy to implement initially but became a massive liability as the system scaled [evals/artichoke-state-modeling.md:37-43](). The 50-PR program was the cost of resolving that regret.

**Sources:** [evals/artichoke-state-modeling.md:116-136](), [sources/artichoke-state-refactor-ledger.md:1-14]()

---

# Page: Source Library

# Source Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/AGENTS.md](sources/AGENTS.md)
- [sources/CLAUDE.md](sources/CLAUDE.md)
- [sources/README.md](sources/README.md)
- [sources/sources.json](sources/sources.json)

</details>



The `sources/` directory serves as the evidence base for the Harness Engineering repository. It contains a curated bibliography of intellectual lineage, first-party essays, technical snapshots, and a captured social media corpus. This library is designed to be both human-readable and machine-verifiable, ensuring that every claim made in the [Core Theses: The Twelve Arguments](#2) is backed by stable, versioned evidence.

## Provenance and Manifest Model

The library is governed by a canonical manifest, `sources/sources.json`, which tracks the provenance, licensing, and inspection methods for every source. Unlike a simple list of links, the manifest distinguishes between the "kind" of a source (e.g., article, commit, pull request) and the "evidence type" used to verify it.

### Evidence Types
- **`linked`**: Points to a canonical URL and, where possible, a Wayback Machine archive.
- **`snapshot`**: A local, byte-preserved copy of the source text or media.
- **`repository_note`**: First-party observations authored directly within this repository.
- **`private_review`**: Records that a source was reviewed but cannot be redistributed due to access or rights boundaries.

For details on the schema and redistribution policies, see [Source Manifest and Provenance Model](#5.1).

Sources: [sources/README.md:6-8](), [sources/sources.json:1-11](), [sources/AGENTS.md:5-7]()

## Source Navigation for Agents and Humans

The library is structured to allow agents (like Claude or GitHub Copilot) to verify quotations and dates while providing humans with readable indexes.

### Source Retrieval Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        [README.md] --> |"Human Index"| [Thesis Documents]
        [Thesis Documents] --> |"Citations"| [Source ID]
    end

    subgraph "Code Entity Space"
        [Source ID] --> |"Lookup"| [sources.json]
        [sources.json] --> |"evidence.type == snapshot"| [sources/raw/*]
        [sources.json] --> |"evidence.type == linked"| [Upstream URL]
        [sources.json] --> |"kind == x_post"| [sources/twitter/lopopolo-public-x-2026.json]
    end

    [scripts/validate_manifest.py] --> |"Integrity Check"| [sources.json]
    [scripts/test_manifest.py] --> |"Byte Verification"| [sources/raw/*]
```

Sources: [sources/AGENTS.md:1-8](), [sources/README.md:1-11]()

## Major Source Categories

### 1. Raw Snapshots and Essays
The repository preserves the full text of Ryan Lopopolo's "hyperbo.la" articles and the seminal OpenAI "Harness Engineering" essay. These are stored as MDX files to maintain formatting while remaining grep-friendly.
*   **Key Entities**: `sources/raw/hyperbola/`, `sources/raw/acp/` (Agent Client Protocol).
*   **For details, see [Raw Source Snapshots](#5.3).**

### 2. Twitter/X Corpus
A specialized corpus of public posts from `lopopolo` (2023–2026) is maintained to document the real-time evolution of harness engineering principles. Individual posts are selected by `status_id` and cross-referenced in the manifest.
*   **Key Entities**: `sources/twitter/lopopolo-public-x-2026.json`.
*   **For details, see [Twitter/X Corpus and Ryan's Notes](#5.4).**

### 3. Intellectual Lineage
The library tracks the "prior art" that informs the harness model, including matklad's `ARCHITECTURE.md` and the Artichoke Ruby project's evolution.
*   **Key Entities**: `matklad-architecture-md`, `artichoke-architecture`.
*   **For details, see [Source Manifest and Provenance Model](#5.1).**

## Automation and Validation

The integrity of the library is maintained through Python-based tooling. These scripts ensure that content hashes match the manifest, links are valid, and the JSON schema is respected.

| Script | Purpose |
| :--- | :--- |
| `validate_manifest.py` | Validates `sources.json` against its internal schema and logic. |
| `test_manifest.py` | Verifies local file existence and content hashes for snapshots. |
| `fetch_openai.py` | Specialized tool to retrieve the OpenAI essay, bypassing Cloudflare challenges. |

**For details, see [Source Scripts: Validation and Retrieval Tools](#5.2).**

Sources: [sources/scripts/validate_manifest.py:1-20](), [sources/scripts/fetch_openai.py:1-10](), [sources/AGENTS.md:32-40]()

## Summary Table: Source Entities

| Entity Name | Code Identifier (ID) | Primary Location |
| :--- | :--- | :--- |
| **Harness Engineering Essay** | `harness-engineering-openai` | `sources/raw/openai/` |
| **Architecture MD** | `matklad-architecture-md` | `sources.json` (Linked) |
| **Twitter Corpus** | `lopopolo-x-corpus` | `sources/twitter/` |
| **Ryan's Notes** | `ryan-notes` | `sources/ryan-notes.md` |

Sources: [sources/sources.json:11-100](), [sources/README.md:28-43]()

---

# Page: Source Manifest and Provenance Model

# Source Manifest and Provenance Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING.md](COPYING.md)
- [sources/README.md](sources/README.md)
- [sources/sources.json](sources/sources.json)

</details>



The **Source Manifest and Provenance Model** defines the structured metadata and evidentiary standards for all reference material in the Harness Engineering repository. Centralized in `sources/sources.json`, this model ensures that every claim, thesis, and evaluation is grounded in verifiable evidence with clear authorship, licensing, and inspection boundaries.

## Purpose and Scope

The manifest serves as the machine-readable backbone for the repository's bibliography. It allows both human reviewers and automated agents to:
1.  **Verify Provenance**: Track the origin, authorship, and "reviewed at" timestamps for all external and first-party sources [sources/sources.json:11-12]().
2.  **Navigate Evidence**: Distinguish between live links, local snapshots, first-party notes, and private reviews [sources/README.md:6-8]().
3.  **Enforce Licensing**: Maintain strict compliance with CC BY 4.0 and upstream licenses (e.g., Apache 2.0 for ACP material) [COPYING.md:41-50]().
4.  **Preserve Integrity**: Use cryptographic hashes and byte-retrieval dates to ensure local snapshots remain immutable [sources/README.md:13-14]().

---

## Data Model: The Source Object

The manifest follows a strict JSON schema (currently version 2) [sources/sources.json:2](). Each entry in the `sources` array represents a discrete unit of evidence.

### Key Fields and Implementation

| Field | Description | Code Entity |
| :--- | :--- | :--- |
| `id` | Unique slug for cross-referencing within the repository. | `Source.id` |
| `reviewed_at` | ISO 8601 date when the source was last verified against the harness. | `Source.reviewed_at` |
| `kind` | Type of work (e.g., `article`, `commit`, `pull_request`, `transcript`). | `Source.kind` |
| `classification` | The role of the source (e.g., `intellectual_lineage`, `evaluation_case_primary`). | `Source.classification` |
| `review_basis` | Depth of the review (e.g., `full_text`, `full_patch_and_commit_message`). | `Source.review_basis` |
| `evidence` | A polymorphic object containing links, snapshots, or notes. | `Source.evidence` |

### Evidence Types
The `evidence.type` field determines how the content is accessed [sources/README.md:7-8]():

*   **`linked`**: Canonical URLs and Wayback Machine archive links [sources/sources.json:25-32]().
*   **`snapshot`**: Local files stored in `sources/raw/`. Includes `sha256` hashes and `retrieved_at` timestamps [sources/sources.json:442-452]().
*   **`first_party_note`**: Content authored directly within the manifest or adjacent Markdown files (e.g., `ryan-notes.md`) [sources/README.md:7-8]().
*   **`private_review`**: Records of evidence that cannot be redistributed, marked with an `access_label` [sources/README.md:18-19]().

**Sources:** [sources/sources.json:1-120](), [sources/README.md:1-24](), [COPYING.md:90-95]()

---

## Provenance Data Flow

The following diagram illustrates how external sources are ingested, classified, and transformed into the repository's internal provenance model.

### Source Ingestion and Classification
```mermaid
graph TD
    subgraph "External Space"
        URL["Canonical URL"]
        GH["GitHub API (Commits/PRs)"]
        X["Twitter/X API"]
    end

    subgraph "Natural Language Space (Human Intent)"
        Review["Human Review & Classification"]
        Lic["License Audit (COPYING.md)"]
    end

    subgraph "Code Entity Space (sources.json)"
        Manifest["sources.json"]
        Entry["Source Object"]
        Evidence["Evidence Variant"]
    end

    URL --> Review
    GH --> Review
    X --> Review

    Review -->|Assign ID & Kind| Entry
    Lic -->|Set Redistribution Basis| Entry
    
    Entry --> Evidence
    Evidence -->|Type: Snapshot| LocalFile["sources/raw/*.mdx"]
    Evidence -->|Type: Linked| Archive["Archive.org Link"]
    
    Entry -.-> Manifest
```
**Sources:** [sources/README.md:6-20](), [sources/sources.json:11-40](), [COPYING.md:41-60]()

---

## Redistribution and Licensing

The manifest tracks the legal basis for every file. This is critical for maintaining the "Retrieval Boundary" where agents must know what they can and cannot redistribute.

### License Mapping in Manifest
The `license` object in the manifest root defines the default scope, while individual sources can override or supplement this [sources/sources.json:6-10]().

*   **CC BY 4.0**: Applies to original prose, diagrams, and Ryan's social posts [COPYING.md:3-13]().
*   **Apache 2.0**: Applies to Agent Client Protocol (ACP) snapshots [COPYING.md:49-50]().
*   **No Redistribution**: For linked articles (e.g., OpenAI, matklad), the repository stores only metadata and archive links [COPYING.md:55-60]().

### Local Snapshot Policy
Local snapshots in `sources/raw/` are subject to a **byte-preservation policy**. They are excluded from automated formatting (via `.prettierignore`) to ensure that hashes recorded in `sources.json` remain valid [sources/README.md:13-14]().

**Sources:** [COPYING.md:1-60](), [sources/sources.json:6-10](), [sources/README.md:13-20]()

---

## Validation and Maintenance

The integrity of the provenance model is enforced through Python-based validation scripts located in `sources/scripts/`.

### Validation Logic Flow
```mermaid
graph LR
    subgraph "Validation Tools"
        VM["validate_manifest.py"]
        TM["test_manifest.py"]
    end

    subgraph "File System"
        SJ["sources.json"]
        SR["sources/raw/*"]
    end

    SJ --> VM
    VM -->|Parse & Schema Check| SchemaOK["Valid JSON Schema"]
    
    SJ --> TM
    SR --> TM
    TM -->|Verify Hashes| HashOK["SHA256 Match"]
    TM -->|Check Path Existence| PathOK["Snapshots Present"]
    
    SchemaOK & HashOK & PathOK -->|Success| CI["Green Build"]
```

### Key Maintenance Commands
*   **Schema Validation**: Ensures `sources.json` adheres to the internal model [sources/README.md:9]().
    ```bash
    uv run --script sources/scripts/validate_manifest.py
    ```
*   **Integrity Testing**: Cross-references manifest entries with local files and verifies cryptographic hashes [sources/README.md:10-11]().
    ```bash
    uv run --script sources/scripts/test_manifest.py
    ```

**Sources:** [sources/README.md:1-11](), [sources/sources.json:1-5]()

---

# Page: Source Scripts: Validation and Retrieval Tools

# Source Scripts: Validation and Retrieval Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/scripts/AGENTS.md](sources/scripts/AGENTS.md)
- [sources/scripts/CLAUDE.md](sources/scripts/CLAUDE.md)
- [sources/scripts/README.md](sources/scripts/README.md)
- [sources/scripts/fetch_openai.py](sources/scripts/fetch_openai.py)
- [sources/scripts/fetch_openai.py.lock](sources/scripts/fetch_openai.py.lock)
- [sources/scripts/source_manifest.py](sources/scripts/source_manifest.py)
- [sources/scripts/test_manifest.py](sources/scripts/test_manifest.py)
- [sources/scripts/twitter_corpus.py](sources/scripts/twitter_corpus.py)
- [sources/scripts/validate_manifest.py](sources/scripts/validate_manifest.py)

</details>



This page documents the Python tooling located in `sources/scripts/` used to maintain the integrity of the source bibliography, validate repository invariants, and retrieve external evidence. These tools are designed to be small, strictly typed, and independently runnable using the `uv` Python package manager [[sources/scripts/AGENTS.md:1-6]]().

## Philosophy and Design Constraints

The tooling follows a "Domain Model First" approach, ensuring that all data is parsed into immutable domain objects at the boundary before any business logic is applied [[sources/scripts/AGENTS.md:7-10]]().

| Principle | Implementation |
| :--- | :--- |
| **Immutable State** | Uses `@dataclass(frozen=True, slots=True, kw_only=True)` for all domain objects [[sources/scripts/AGENTS.md:11-12]](). |
| **Boundary Parsing** | Raw `dict` values are only permitted at the input boundary; they are never passed through workflows [[sources/scripts/AGENTS.md:21-23]](). |
| **Semantic Invariants** | Established in `__post_init__` to ensure downstream code can rely on the type without repeated validation [[sources/scripts/AGENTS.md:13-15, 24-25]](). |
| **Unit Preservation** | Durations are represented as `datetime.timedelta` until the final API call boundary [[sources/scripts/AGENTS.md:29-32]](). |
| **Script Boundary** | Workflows are maintained as PEP 723 scripts with inline metadata and `uv` lockfiles [[sources/scripts/AGENTS.md:40-44]](). |

**Sources:** [[sources/scripts/AGENTS.md:7-48]]()

## System Architecture: Data Flow and Entities

The following diagram illustrates how the Python scripts bridge the gap between raw JSON data (Natural Language Space) and the internal domain models (Code Entity Space).

### Manifest Validation Flow
```mermaid
graph TD
    subgraph "Natural Language Space (JSON Data)"
        SJ["sources.json"]
        TCJ["lopopolo-public-x-2026.json"]
    end

    subgraph "Code Entity Space (Domain Models)"
        subgraph "source_manifest.py"
            SM["SourceRecord"]
            LE["LinkedEvidence"]
            SE["SnapshotEvidence"]
            SA["SnapshotArtifact"]
        end
        
        subgraph "twitter_corpus.py"
            TC["TwitterCorpus"]
            TCR["TwitterCorpusRow"]
        end
    end

    SJ -- "load_manifest()" --> SM
    TCJ -- "TwitterCorpus.from_json()" --> TC
    
    SM -- "validate_manifest()" --> TCR
    TC -- "reconcile_twitter_source()" --> SM
    
    SE -- "Artifact Path" --> SA
    SA -- "Check Hash" --> SJ
```
**Sources:** [[sources/scripts/source_manifest.py:198-208]](), [[sources/scripts/twitter_corpus.py:6-7, 40-42]](), [[sources/scripts/validate_manifest.py:164-180]]()

## Core Scripts

### 1. `source_manifest.py` (Domain Model)
This module owns the typed domain model for the entire source bibliography. It handles the transition from JSON to strongly typed Python objects [[sources/scripts/README.md:13-15]]().

*   **Key Class:** `SourceRecord` represents a single entry in the bibliography, including metadata like `reviewed_at` and `authors` [[sources/scripts/source_manifest.py:198-208]]().
*   **Evidence Variants:** Uses closed tagged variants for different evidence types: `LinkedEvidence`, `SnapshotEvidence`, `RepositoryNoteEvidence`, and `PrivateReviewEvidence` [[sources/scripts/source_manifest.py:192-194]]().
*   **Validation:** Functions like `require_https`, `require_path`, and `require_sha256` enforce strict repository invariants during construction [[sources/scripts/source_manifest.py:36-63]]().

### 2. `validate_manifest.py` (Integrity Checker)
The primary tool for verifying repository-wide consistency. It ensures that every record in `sources.json` is backed by valid evidence [[sources/scripts/validate_manifest.py:7-8]]().

*   **Duplicate Detection:** `validate_duplicates` checks for ID collisions and circular `duplicate_of` references [[sources/scripts/validate_manifest.py:144-162]]().
*   **Artifact Verification:** For `SnapshotEvidence`, it calculates SHA-256 hashes of local files and compares them against the manifest [[sources/scripts/validate_manifest.py:202-212]]().
*   **Twitter Reconciliation:** `reconcile_twitter_source` verifies that Twitter-linked sources match the data in the captured social corpus [[sources/scripts/validate_manifest.py:106-142]]().

### 3. `fetch_openai.py` (Retrieval Helper)
A specialized retrieval script for the canonical OpenAI "Harness Engineering" essay. It includes robust retry logic and HTML parsing to extract readable text [[sources/scripts/fetch_openai.py:10-12]]().

*   **Resilience:** Uses `stamina` for retries and `httpx` with explicit timeouts [[sources/scripts/fetch_openai.py:28-30, 44]]().
*   **Parsing:** The `MainText` class (inheriting from `HTMLParser`) extracts content specifically from the `<main>` landmark while ignoring headers, footers, and scripts [[sources/scripts/fetch_openai.py:68-109]]().

### 4. `twitter_corpus.py` (Social Model)
Models the captured Twitter/X corpus, including support for deleted posts preserved via screenshots [[sources/scripts/twitter_corpus.py:1-2]]().

*   **Snowflake Decoding:** `snowflake_created_at` extracts precise UTC timestamps from Twitter status IDs [[sources/scripts/twitter_corpus.py:170-182]]().
*   **Closed Row Types:** Distinguishes between `PublicTwitterCorpusRow` and `DeletedTwitterCorpusRow` to handle differing metadata requirements like `screenshot_artifact_sha256` [[sources/scripts/twitter_corpus.py:92-124]]().

**Sources:** [[sources/scripts/source_manifest.py:1-208]](), [[sources/scripts/validate_manifest.py:1-212]](), [[sources/scripts/fetch_openai.py:1-142]](), [[sources/scripts/twitter_corpus.py:1-182]]()

## Operational Procedures

All scripts should be executed from the repository root using `uv` [[sources/scripts/README.md:3]]().

### Retrieval and Validation Loop
```mermaid
sequenceDiagram
    participant User
    participant UV as uv run
    participant VM as validate_manifest.py
    participant FO as fetch_openai.py
    participant TM as test_manifest.py

    User->>UV: Run test_manifest.py
    UV->>TM: Execute Unit Tests
    TM-->>User: Pass/Fail (Domain Logic)

    User->>UV: Run validate_manifest.py
    UV->>VM: Reconcile Files & Hashes
    VM-->>User: Pass/Fail (Integrity)

    Note over User, FO: If OpenAI source needs update
    User->>UV: Run fetch_openai.py --locked
    UV->>FO: Fetch & Parse HTML
    FO-->>User: Extracted Text Output
```
**Sources:** [[sources/scripts/README.md:5-11]](), [[sources/scripts/AGENTS.md:55-71]]()

### Execution Commands

| Task | Command |
| :--- | :--- |
| **Validate Manifest** | `uv run --script sources/scripts/validate_manifest.py` [[sources/scripts/README.md:5-6]]() |
| **Run Unit Tests** | `uv run --script sources/scripts/test_manifest.py` [[sources/scripts/README.md:7-8]]() |
| **Fetch OpenAI Essay** | `uv run --locked --script sources/scripts/fetch_openai.py` [[sources/scripts/README.md:9-11]]() |
| **Type Checking** | `uvx ty check sources/scripts` [[sources/scripts/AGENTS.md:58]]() |
| **Linting** | `uvx ruff check sources/scripts` [[sources/scripts/AGENTS.md:59]]() |

**Sources:** [[sources/scripts/README.md:1-15]](), [[sources/scripts/AGENTS.md:49-71]]()

---

# Page: Raw Source Snapshots

# Raw Source Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/raw/acp/LICENSE](sources/raw/acp/LICENSE)
- [sources/raw/acp/README.md](sources/raw/acp/README.md)
- [sources/raw/acp/architecture.mdx](sources/raw/acp/architecture.mdx)
- [sources/raw/acp/introduction.mdx](sources/raw/acp/introduction.mdx)
- [sources/raw/hyperbola/README.md](sources/raw/hyperbola/README.md)
- [sources/raw/hyperbola/agents-agents-agents.mdx](sources/raw/hyperbola/agents-agents-agents.mdx)
- [sources/raw/hyperbola/chatgpt-4000.mdx](sources/raw/hyperbola/chatgpt-4000.mdx)
- [sources/raw/hyperbola/code-is-not-the-artifact.mdx](sources/raw/hyperbola/code-is-not-the-artifact.mdx)
- [sources/raw/hyperbola/code-reds-need-maintenance-loops.mdx](sources/raw/hyperbola/code-reds-need-maintenance-loops.mdx)
- [sources/raw/hyperbola/harness-engineering-the-blog-build.mdx](sources/raw/hyperbola/harness-engineering-the-blog-build.mdx)
- [sources/raw/hyperbola/production-function-changed.mdx](sources/raw/hyperbola/production-function-changed.mdx)
- [sources/raw/hyperbola/software-work-not-scheduled.mdx](sources/raw/hyperbola/software-work-not-scheduled.mdx)
- [sources/raw/hyperbola/token-mandates.mdx](sources/raw/hyperbola/token-mandates.mdx)
- [sources/raw/hyperbola/tool-discovery.mdx](sources/raw/hyperbola/tool-discovery.mdx)
- [sources/raw/hyperbola/what-does-it-mean-to-do-a-good-job.mdx](sources/raw/hyperbola/what-does-it-mean-to-do-a-good-job.mdx)
- [sources/raw/images/README.md](sources/raw/images/README.md)
- [sources/raw/images/mcp-proxy.svg](sources/raw/images/mcp-proxy.svg)
- [sources/raw/images/mcp.svg](sources/raw/images/mcp.svg)
- [sources/raw/images/server-client.svg](sources/raw/images/server-client.svg)

</details>



The `sources/raw/` directory serves as the primary repository for unmodified, byte-preserved evidence used to construct the Harness Engineering theses and playbooks. It contains the intellectual foundation of the repository, including Ryan Lopopolo's blog posts on agentic workflows and the foundational documentation for the Agent Client Protocol (ACP).

## Purpose and Policy

The `sources/raw/` directory is governed by a strict **byte-preservation policy**. Unlike the `docs/` or `playbooks/` directories, which contain synthesized and authored content, files in `sources/raw/` are snapshots of upstream sources at specific points in time [sources/raw/hyperbola/README.md:19-21]().

Key characteristics of these snapshots include:
- **Redistribution Basis**: Materials are included based on explicit authorization or compatible open-source licenses (e.g., Apache 2.0 for ACP, CC BY 4.0 for hyperbo.la) [sources/raw/acp/README.md:23-29](), [sources/raw/hyperbola/README.md:14-17]().
- **Provenance**: Every artifact is tracked via the `sources/sources.json` manifest, recording canonical URLs, retrieval dates, and SHA-256 hashes [sources/raw/acp/README.md:10-17]().
- **Evidence Status**: These files are treated as immutable evidence. Updates are performed only by taking a fresh snapshot and updating the manifest [sources/raw/hyperbola/README.md:19-21]().

## Hyperbo.la Article Snapshots

The `sources/raw/hyperbola/` directory contains 14 MDX files representing the core of Ryan Lopopolo's writing on the shift from human-centric to agent-centric engineering. These articles provide the philosophical and empirical basis for the "Twelve Arguments" found in the core theses.

### Content Structure
Each article preserves its original front matter, including the `slug` used for canonical URLs and metadata for social sharing [sources/raw/hyperbola/README.md:4-9]().

| File Path | Key Concepts |
| :--- | :--- |
| `agents-agents-agents.mdx` | Agent utilization as the new performance ceiling; 1B tokens/day target [sources/raw/hyperbola/agents-agents-agents.mdx:17-22](). |
| `code-is-not-the-artifact.mdx` | The "Ghost Library" concept; specs as the durable distribution, code as a replaceable realization [sources/raw/hyperbola/code-is-not-the-artifact.mdx:24-25](). |
| `production-function-changed.mdx` | Shift from human implementation labor to choosing invariants and evaluating proof [sources/raw/hyperbola/production-function-changed.mdx:99-101](). |
| `harness-engineering-the-blog-build.mdx` | Case study on applying harness engineering to the hyperbo.la build itself [sources/raw/hyperbola/harness-engineering-the-blog-build.mdx:34-36](). |
| `code-reds-need-maintenance-loops.mdx` | Turning emergency adaptations into durable agentic maintenance loops [sources/raw/hyperbola/code-reds-need-maintenance-loops.mdx:80-83](). |

### Data Flow: Blog Snapshot to Thesis
The following diagram illustrates how raw snapshots are transformed into the structured arguments found in the `docs/` directory.

**Source Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (sources/raw/)"
        A["hyperbola/agents-agents-agents.mdx"]
        B["hyperbola/code-is-not-the-artifact.mdx"]
    end

    subgraph "Processing Logic"
        C["Human/Agent Synthesis"]
    end

    subgraph "Code Entity Space (docs/)"
        D["docs/2.1-worker-and-context.md"]
        E["docs/2.3-proof-feedback-durability.md"]
    end

    A -->|"Informs 'Hold the Worker Constant'"| C
    B -->|"Informs 'Preserve Coherence'"| C
    C --> D
    C --> E
```
Sources: [sources/raw/hyperbola/agents-agents-agents.mdx:17-22](), [sources/raw/hyperbola/code-is-not-the-artifact.mdx:24-25]()

## Agent Client Protocol (ACP)

The `sources/raw/acp/` directory preserves the documentation for the Agent Client Protocol, which standardizes communication between IDEs and coding agents [sources/raw/acp/introduction.mdx:6-7]().

### Architectural Documentation
- **`introduction.mdx`**: Explains the "Why ACP?" rationale, drawing parallels to the Language Server Protocol (LSP) to solve integration overhead and developer lock-in [sources/raw/acp/introduction.mdx:8-17]().
- **`architecture.mdx`**: Details the JSON-RPC bidirectional communication over `stdio` and the use of MCP (Model Context Protocol) types [sources/raw/acp/architecture.mdx:12-24]().
- **Images**: Located in `sources/raw/images/`, these SVG files provide visual representations of the server-client setup and MCP proxying [sources/raw/acp/README.md:14-16]().

### Implementation Mapping
The ACP documentation defines the interface that allows agents to interact with the repository's capabilities.

**ACP Communication Flow**
```mermaid
sequenceDiagram
    participant Editor as "Code Editor (Client)"
    participant Agent as "Coding Agent (Server)"
    participant MCP as "MCP Server"

    Note over Editor, Agent: Communication via JSON-RPC (stdio)
    Editor->>Agent: "boot agent sub-process"
    Agent->>Editor: "stream updates (notifications)"
    Agent->>Editor: "request permission (tool call)"
    Editor->>Agent: "provide MCP config"
    Agent->>MCP: "direct connection (tools/resources)"
```
Sources: [sources/raw/acp/architecture.mdx:18-35]()

## Rights and Licensing

The snapshots in `sources/raw/` are explicitly excluded from the repository's primary CC BY 4.0 license to respect upstream rights.

- **ACP Snapshots**: Distributed under the **Apache License 2.0**. The full license text is preserved at `sources/raw/acp/LICENSE` [sources/raw/acp/README.md:25-29]().
- **Hyperbo.la Snapshots**: Authored by Ryan Lopopolo and authorized for inclusion under the repository's main license, though third-party embedded material (like quotes or images) may have separate rights [sources/raw/hyperbola/README.md:14-17]().
- **Formatting Preservation**: The `.prettierignore` file ensures that these raw files are not modified by automated formatting tools, maintaining their byte-for-byte integrity [sources/raw/acp/README.md:19-21]().

Sources: [sources/raw/acp/LICENSE:1-131](), [sources/raw/acp/README.md:23-29](), [sources/raw/hyperbola/README.md:14-21]()

---

# Page: Twitter/X Corpus and Ryan's Notes

# Twitter/X Corpus and Ryan's Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.prettierignore](.prettierignore)
- [sources/ryan-notes.md](sources/ryan-notes.md)
- [sources/twitter/README.md](sources/twitter/README.md)
- [sources/twitter/lopopolo-public-x-2026.json](sources/twitter/lopopolo-public-x-2026.json)

</details>



This section covers the primary sources for the intellectual history and first-party observations that underpin the Harness Engineering theses. It documents the collection of public posts by Ryan Lopopolo, the human-indexed organization of those posts into working principles, and first-party notes regarding the implementation details of Polytoken and Codex.

## 1. The Twitter/X Corpus

The repository maintains a machine-readable capture of Ryan Lopopolo's public posts on X (formerly Twitter) to provide a verifiable lineage for the core arguments of Harness Engineering.

### 1.1. Data Structure and Provenance
The corpus is stored in `sources/twitter/lopopolo-public-x-2026.json`. This file contains 764 posts, including metadata for quote-only records and reply relationships [sources/twitter/README.md:9-12]().

The JSON schema includes:
- **`owner`**: Metadata for the account handle (`@_lopopolo`) [sources/twitter/lopopolo-public-x-2026.json:9-12]().
- **`coverage_notes`**: Documentation of retrieval gaps, noting that Nitter searches were used for recovery but that the export is not archival-complete [sources/twitter/lopopolo-public-x-2026.json:14-19]().
- **`mld_thread`**: A specific interpretation of the "Mistakes, Desires, Learnings" thread, which establishes that these files are agent-emitted telemetry rather than raw context injection [sources/twitter/lopopolo-public-x-2026.json:21-22]().
- **`posts`**: An array of post objects containing `id`, `date`, `text`, `replying_to` status, and `public_provenance` (e.g., `x-oembed-verified`) [sources/twitter/lopopolo-public-x-2026.json:81-92]().

### 1.2. Data Preservation Policy
To ensure the integrity of the source material, the JSON corpus is protected by repository configuration:
- **`.gitattributes`**: Marks the file as `linguist-vendored` to prevent it from inflating repository language statistics [/.gitattributes:3-3]().
- **`.prettierignore`**: Explicitly excludes the file from automated formatting to preserve the original byte-for-byte capture [/.prettierignore:13-13]().

**Twitter Corpus Data Flow**

```mermaid
graph TD
    subgraph "External Sources"
        X["X.com / Nitter"]
        OEmbed["X OEmbed API"]
    end

    subgraph "Repository Storage"
        JSON["lopopolo-public-x-2026.json"]
        README["Twitter README (Index)"]
    end

    subgraph "Consumption"
        Theses["Core Theses (docs/)"]
        Agents["Agents (Context Retrieval)"]
    end

    X -->|"Raw Text/ID"| JSON
    OEmbed -->|"Verification"| JSON
    JSON -->|"Source for Principles"| README
    README -->|"Evidence Links"| Theses
    JSON -->|"Searchable Corpus"| Agents
```
Sources: [sources/twitter/lopopolo-public-x-2026.json:1-20](), [sources/twitter/README.md:1-16](), [/.gitattributes:3-3](), [/.prettierignore:13-13]()

---

## 2. Human Index and Working Principles

The `sources/twitter/README.md` serves as a human-navigable index, grouping the raw corpus into twelve operating principles that bridge the gap between social media posts and the formal documentation in `docs/` [sources/twitter/README.md:3-7]().

### Key Principle Groups (Partial List)
| Principle | Core Concept | Key Post Reference |
| :--- | :--- | :--- |
| **1. Delegate Outcomes** | Use sparse prompts; focus on the "question behind the question." | [“Lazy prompts are the point”]() |
| **2. One Agent Ownership** | Give one agent responsibility for the whole lifecycle (OODA loop). | [“Get the machine to do our whole job”]() |
| **3. Route Context JIT** | Disk is an infinite context sink; attention is the scarce resource. | [“Disk is an infinite context sink”]() |
| **4. Human as a Tool** | Invoke humans for authority or high-bandwidth feedback. | [“Human-in-the-loop is a capability”]() |

Sources: [sources/twitter/README.md:18-110]()

---

## 3. Ryan's Notes and Implementation Observations

The file `sources/ryan-notes.md` contains first-party observations that are not present in public documentation but are critical for understanding the technical lineage of specific tools.

### 3.1. Polytoken and Codex `apply_patch`
A significant note in this file establishes the implementation relationship between Polytoken and Codex. While Polytoken's public docs describe a `patch_edit` surface, Ryan's notes confirm that Polytoken directly reuses the open-source `apply_patch` implementation from Codex for OpenAI models [sources/ryan-notes.md:5-12]().

**Code Entity Mapping: Patch Implementation**

```mermaid
graph LR
    subgraph "Polytoken Space"
        P_Doc["Public Documentation"]
        P_Surface["patch_edit surface"]
    end

    subgraph "Codex Space (Implementation)"
        C_Source["Codex Open Source"]
        C_Fn["apply_patch()"]
    end

    subgraph "Ryan's Notes"
        Note["sources/ryan-notes.md"]
    end

    Note -.->|"Reveals Reuse"| C_Fn
    P_Surface ===|"Implements via"| C_Fn
    P_Doc ---|"Describes"| P_Surface
```
Sources: [sources/ryan-notes.md:1-13]()

---

## 4. Integration with Theses

The Twitter corpus and Ryan's notes are not isolated data; they are the "evidence" layer of the repository. The theses in `docs/` cite these sources to prove that the proposed architectural invariants are derived from observed agent behavior and successful production deployments.

- **Traceability**: Agents can use the `lopopolo-public-x-2026.json` to trace the origin of a specific claim made in a thesis [sources/twitter/README.md:12-14]().
- **Context Compaction**: The index in `README.md` demonstrates the "Route Context Just in Time" principle by providing a compact map of a large data set (764 posts) [sources/twitter/README.md:105-111]().

Sources: [sources/twitter/README.md:1-16](), [sources/twitter/lopopolo-public-x-2026.json:21-22]()

---

# Page: Repository Configuration and Tooling

# Repository Configuration and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [COPYING.md](COPYING.md)
- [LICENSE](LICENSE)
- [assets/social-card.jpg](assets/social-card.jpg)

</details>



This page documents the development tooling, formatting standards, and legal framework governing the `harness-engineering` repository. The configuration is designed to ensure data preservation for source materials while enforcing strict formatting for authored prose and metadata.

## Tooling and Formatting

The repository uses [Prettier](https://prettier.io/) for document formatting and standard Git attributes to manage how files are treated by repository linguistic tools.

### Prettier Configuration

The repository enforces specific formatting rules for Markdown and YAML to ensure long-term readability and consistency.

| Feature | Specification | Target Files |
| :--- | :--- | :--- |
| **Prose Wrapping** | `always` (hard wraps at line length) | `*.md`, `*.mdx` |
| **YAML Wrapping** | `preserve` (maintains original line breaks) | `*.yaml`, `*.yml` |

The configuration is defined in `.prettierrc.json`:
[ .prettierrc.json:1-17 ]()

### Data Preservation Policy

A critical constraint of the repository is the byte-for-byte preservation of external source material. To prevent automated formatters from altering third-party data, the `.prettierignore` file implements a "deny-all, allow-specific" strategy with explicit exclusions for raw data directories.

**Preservation Logic:**
1. Ignore all files by default.
2. Allow directories to be traversed.
3. Allow formatting for specific extensions (`.json`, `.md`, `.mdx`, `.yaml`).
4. **Hard Override:** Explicitly ignore `sources/raw/` and specific JSON corpora to ensure they remain identical to their upstream origins.

[ .prettierignore:1-14 ]()

### Repository Linguistics

The `.gitattributes` file uses the `linguist-vendored` attribute to mark external snapshots. This prevents third-party material from inflating the repository's language statistics (e.g., ensuring the project is correctly identified by primary content rather than the size of its data snapshots).

[ .gitattributes:1-4 ]()

**Sources:**
- [ .prettierrc.json:1-17 ]()
- [ .prettierignore:1-14 ]()
- [ .gitattributes:1-4 ]()

---

## Python Environment

The repository includes Python scripts for manifest validation and data retrieval (located in `sources/scripts/`). The `.gitignore` configuration is minimal, focusing on preventing the leakage of Python bytecode and cache artifacts.

**Exclusion Rules:**
- `__pycache__/`: Standard Python execution cache.
- `*.py[cod]`: Compiled Python files (pyc, pyo, pyd).

[ .gitignore:1-3 ]()

**Sources:**
- [ .gitignore:1-3 ]()

---

## Legal and Licensing

The repository operates under a dual-model: original synthesis is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**, while source snapshots retain their original upstream licenses.

### License Implementation Flow

The following diagram illustrates how different entities in the codebase are governed by specific legal grants.

**Code Entity to License Mapping**
```mermaid
graph TD
    subgraph "CC-BY-4.0-Grant" ["CC BY 4.0 (LICENSE)"]
        A["docs/"]
        B["playbooks/"]
        C["evals/"]
        D["sources/raw/hyperbola/"]
        E["sources/twitter/lopopolo-public-x-2026.json"]
    end

    subgraph "Upstream-Licenses" ["Upstream Licenses"]
        F["sources/raw/acp/ (Apache 2.0)"]
        G["sources/raw/images/ (Apache 2.0)"]
        H["OpenAI Materials (Proprietary/Retained)"]
    end

    subgraph "Metadata-Registry" ["Metadata Registry"]
        I["sources/sources.json"]
    end

    A --> I
    D --> I
    F --> I
    I -- "Tracks Provenance" --> G
```
**Sources:**
- [ COPYING.md:1-54 ]()
- [ LICENSE:1-146 ]()
- [ sources/sources.json:1-95 ]() (Implicit reference to provenance tracking)

### Attribution Requirements

Original prose and editorial organization must be attributed to Ryan Lopopolo. The `COPYING.md` file provides a canonical BibTeX entry for academic or technical citations.

[ COPYING.md:21-36 ]()

### Provenance Tracking

The `sources/sources.json` file serves as the technical source of truth for the license status of every external entity. It records:
- Canonical URLs and Archive locations.
- Author/Speaker metadata.
- Specific license information for snapshots.

[ COPYING.md:90-96 ]()

**Sources:**
- [ COPYING.md:1-100 ]()
- [ LICENSE:1-146 ]()

---

## Configuration Summary

The following diagram maps the configuration files to the system behaviors they control.

**Tooling Configuration to System Behavior**
```mermaid
graph LR
    subgraph "Config-Files" ["Configuration Files"]
        GA[".gitattributes"]
        GI[".gitignore"]
        PR[".prettierrc.json"]
        PI[".prettierignore"]
    end

    subgraph "System-Behavior" ["System Behavior"]
        LV["Linguist Statistics (Vendoring)"]
        BC["Bytecode Exclusion"]
        PW["Prose Wrapping (Always)"]
        DP["Data Preservation (No-format)"]
    end

    GA -- "marks sources/raw" --> LV
    GI -- "blocks __pycache__" --> BC
    PR -- "enforces *.md" --> PW
    PI -- "protects sources/raw" --> DP
```
**Sources:**
- [ .gitattributes:1-4 ]()
- [ .gitignore:1-3 ]()
- [ .prettierrc.json:1-17 ]()
- [ .prettierignore:1-14 ]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [COPYING.md](COPYING.md)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/authority/README.md](docs/authority/README.md)
- [docs/continuous-maintenance/README.md](docs/continuous-maintenance/README.md)
- [docs/domain-modeling/README.md](docs/domain-modeling/README.md)
- [docs/durable-systems/README.md](docs/durable-systems/README.md)
- [docs/effectiveness/README.md](docs/effectiveness/README.md)
- [docs/feedback/README.md](docs/feedback/README.md)
- [docs/fixed-worker/README.md](docs/fixed-worker/README.md)
- [docs/just-in-time-context/README.md](docs/just-in-time-context/README.md)
- [docs/last-mile-deployment/README.md](docs/last-mile-deployment/README.md)
- [docs/proof/README.md](docs/proof/README.md)
- [docs/tool-legibility/README.md](docs/tool-legibility/README.md)
- [docs/whole-job/README.md](docs/whole-job/README.md)
- [evals/README.md](evals/README.md)
- [sources/README.md](sources/README.md)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for an onboarding engineer or agent. Harness engineering is a systems-level practice that treats the environment around a coding agent as a first-class engineering artifact [README.md:10-15]().

## Core Concepts

### Harness Engineering
The practice of improving agent output by shaping the environment (context and tools) while holding the chosen model and coding agent constant as a black box [README.md:10-13](). It focuses on making nonfunctional requirements, authority, and proof executable and retrievable [README.md:17-25]().

### Adoption Epoch
A period of time during which the model, coding-agent runtime, and native action interface are held constant [docs/fixed-worker/README.md:4-7](). Upgrading a worker opens a new epoch and requires "requalifying" the environment to account for changes in reasoning, latency tolerance, and capability overhang [docs/fixed-worker/README.md:55-61]().

### Nonfunctional Requirements (NFRs)
The quality attributes and constraints governing a system—reliability, security, maintainability, performance, etc. [README.md:18-20](). In harness engineering, these are moved from social norms into code, examples, and executable constraints so the agent can "recover" the local definition of a good job [docs/domain-modeling/README.md:53-63]().

### Private Process-Data Iceberg
The vast majority of institutional knowledge—operational state, local ontology, exception history, and authority—that sits "below the waterline" and is not present in general model weights [README.md:50-57](). Harness engineering is the "last-mile" work of making this data available as context and tools [docs/README.md:29-41]().

## Operational Terms

### Whole Job
The boundary of an agent's responsibility, encompassing decomposition, execution, integration, proof, and safe lifecycle closure [docs/README.md:43-49](). A "whole job" is the unit of work evaluated for effectiveness [docs/effectiveness/README.md:38-42]().

### Trajectory
The recorded sequence of an agent's actions, including prompts, tool calls, tool outputs, diffs, and verification results [docs/feedback/README.md:16-19](). Trajectories are the primary evidence used for diagnosing harness gaps [docs/feedback/README.md:69-73]().

### Proof
Evidence that matches a user or operational claim [docs/README.md:87-92](). Unlike a simple test pass, proof includes browser journeys, traces, canaries, and deployed health signals that verify the outcome in the real environment [docs/proof/README.md:1-5]().

### Authority Contract
A specification of which effects an identity may cause, to which resource, under what approval and recovery contract [docs/authority/README.md:3-7](). It is kept separate from the "capability" (how to do it) to allow broad autonomous work in reversible environments [docs/authority/README.md:9-15]().

## System Components

### Context-Curator Sidecar
A goal-specific repository or process that projects authoritative sources for a parent worker without replacing them [docs/README.md:36-39](). It stages observed context gaps and publishes reviewed projections at atomic revisions [docs/README.md:56-59]().

### Maintenance Loop
A durable, repository-owned contract that runs known work (e.g., dependency updates, instrumentation) as a continuous process [docs/continuous-maintenance/README.md:1-8](). It consists of a goal, a harness, and a review loop [docs/continuous-maintenance/README.md:42-47]().

## Domain Mapping Diagrams

### Natural Language to Code Entity Space: Authority and Proof
This diagram maps the high-level concepts of "Authority" and "Proof" to the specific implementation strategies and code-level entities defined in the documentation.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Authority"]
        B["Proof"]
    end

    subgraph "Code Entity Space"
        A1["docs/authority/README.md"]
        A2["Identity Policy / IAM"]
        A3["Typed Domain Operations"]
        
        B1["docs/proof/README.md"]
        B2["Browser Journeys"]
        B3["Traces & Canaries"]
        B4["evals/"]
    end

    A -->|"Defined in"| A1
    A1 -->|"Implemented via"| A2
    A1 -->|"Expressed as"| A3
    
    B -->|"Defined in"| B1
    B1 -->|"Verified by"| B2
    B1 -->|"Observed via"| B3
    B1 -->|"Measured in"| B4
```
**Sources:** [docs/authority/README.md:3-7](), [docs/authority/README.md:126-132](), [docs/proof/README.md:1-5](), [docs/README.md:87-92](), [evals/README.md:1-5]().

### System Flow: Feedback to Infrastructure
This diagram illustrates how observed trajectory evidence is converted into durable repository infrastructure, mapping the conceptual flow to specific documentation paths.

```mermaid
graph LR
    subgraph "Execution"
        T["Trajectory Evidence"]
    end

    subgraph "Analysis"
        F["docs/feedback/"]
        R["Review Comments"]
    end

    subgraph "Durable Infrastructure"
        D["docs/domain-modeling/"]
        L["Lints & Tests"]
        M["Architectural Rules"]
    end

    T -->|"Captured in"| F
    R -->|"Triggers recovery of"| F
    F -->|"Promotes lesson to"| D
    D -->|"Enforced by"| L
    D -->|"Governed by"| M
```
**Sources:** [docs/feedback/README.md:16-19](), [docs/feedback/README.md:33-38](), [docs/feedback/README.md:101-113](), [docs/domain-modeling/README.md:1-8](), [docs/durable-systems/README.md:69-79]().

## Technical Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MLD** | Multi-Layer Deployment (or Last-Mile Deployment). The process of supplying organizational context to a worker. | [docs/last-mile-deployment/]() |
| **Capability Overhang** | Unused worker abilities caused by human habits formed during previous adoption epochs. | [docs/fixed-worker/README.md:57-63]() |
| **Rachet** | An executable constraint that prevents the regression of a settled invariant. | [docs/durable-systems/README.md:58-62]() |
| **Sentinel Error** | A specific error pattern used to teach agents API design principles. | [docs/feedback/README.md:61-67]() |
| **Worker Latency** | The time from an action to a useful signal (build, test, trace); it governs iteration speed. | [docs/effectiveness/README.md:94-99]() |
| **Retrieval Boundary** | The policy defining which parts of the corpus are loaded into an agent's active working set. | [ARCHITECTURE.md:9-15]() |

**Sources:** [docs/last-mile-deployment/README.md:1-5](), [docs/fixed-worker/README.md:57-63](), [docs/durable-systems/README.md:58-62](), [docs/feedback/README.md:61-67](), [docs/effectiveness/README.md:94-99](), [ARCHITECTURE.md:9-15]().