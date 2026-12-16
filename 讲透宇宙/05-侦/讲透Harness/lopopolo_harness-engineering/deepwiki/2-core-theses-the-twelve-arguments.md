<!-- source: DeepWiki mcp.deepwiki.com · repo lopopolo/harness-engineering · page 2 Core Theses: The Twelve Arguments · fetched 2026-11-13 -->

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

