<!-- source: DeepWiki mcp.deepwiki.com · repo lopopolo/harness-engineering · page 7 Glossary · fetched 2026-11-13 -->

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