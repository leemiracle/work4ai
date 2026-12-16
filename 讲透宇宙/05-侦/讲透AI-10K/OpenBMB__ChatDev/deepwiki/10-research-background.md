<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 10 Research Background · fetched 2026-11-19 -->

# Research Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This page provides context on the research innovations that informed ChatDev's development, particularly its evolution from ChatDev 1.0 to ChatDev 2.0 (DevAll). It highlights key research approaches and architectures that underpin the platform's capabilities, such as multi-agent orchestration, learning from past errors, and dynamic agent sequencing.

This is a PARENT page. For detailed information on each topic, please refer to the linked child pages.

---

## Experiential Co-Learning (ECL)

Experiential Co-Learning (ECL) is an innovative approach where instructor and assistant agents collaboratively accumulate "shortcut-oriented experiences" to efficiently solve new tasks. This method aims to reduce repetitive errors and enhance overall efficiency by learning from past interactions and applying refined strategies to novel problems. ECL was published in 2023 and has been integrated into ChatDev.

For details, see [Experiential Co-Learning (ECL)](#10.1).

**Sources:** [README.md:54-59](), [README-zh.md:53-58]()

---

## MacNet Multi-Agent Architecture

Multi-Agent Collaboration Networks (MacNet) introduce a robust architecture that utilizes Directed Acyclic Graphs (DAGs) to facilitate effective task-oriented collaboration among agents. This design supports linguistic interactions across various topologies and can scale to over a thousand agents without exceeding context limits. MacNet is considered a more advanced version of ChatDev's earlier chain-shaped topology, offering greater versatility and scalability for diverse solutions beyond software development, such as logical reasoning, data analysis, and story generation.

For details, see [MacNet Multi-Agent Architecture](#10.2).

### MacNet Architecture Overview

```mermaid
graph TD
    A[Task Request] --> B{Orchestrator / Workflow Engine}
    B --> C(Agent Pool)
    C --> D[Agent_1]
    C --> E[Agent_2]
    C --> F[Agent_N]
    D -- "Message Exchange" --> E
    E -- "Message Exchange" --> F
    F --> G[Task Completion / Output]

    subgraph "MacNet DAG Topology"
        NodeA["Node_A (e.g., 'Planner')"]
        NodeB["Node_B (e.g., 'Coder')"]
        NodeC["Node_C (e.g., 'Tester')"]
        NodeD["Node_D (e.g., 'Reviewer')"]

        NodeA --> NodeB
        NodeA --> NodeC
        NodeB --> NodeD
        NodeC --> NodeD
    end

    B --> NodeA
    NodeD --> G
```
**MacNet DAG Topology for Agent Collaboration**

**Sources:** [README.md:43-44](), [README-zh.md:42-43]()

---

## Iterative Experience Refinement (IER)

Iterative Experience Refinement (IER) is a novel method where instructor and assistant agents enhance shortcut-oriented experiences to efficiently adapt to new tasks. This approach encompasses a systematic process of experience acquisition, utilization, propagation, and elimination across a series of tasks, making the overall learning and adaptation process shorter and more efficient.

For details, see [Iterative Experience Refinement (IER)](#10.3).

**Sources:** [README.md:49](), [README-zh.md:48]()

---

## Puppeteer: RL-based Orchestration

The "Puppeteer-style" paradigm for multi-agent collaboration introduces a learnable central orchestrator optimized with reinforcement learning. This orchestrator dynamically activates and sequences agents to construct efficient, context-aware reasoning paths. This approach not only improves reasoning quality but also reduces computational costs, enabling scalable and adaptable multi-agent cooperation in complex tasks.

For details, see [Puppeteer: RL-based Orchestration](#10.4).

### Puppeteer Orchestration Flow

```mermaid
graph TD
    A[User Task Prompt] --> B(Central Orchestrator)
    B -- "RL-optimized Sequencing" --> C{Agent Pool}
    C --> D[Agent_1 (e.g., 'Data Analyst')]
    C --> E[Agent_2 (e.g., 'Code Generator')]
    C --> F[Agent_N (e.g., 'Report Writer')]
    B -- "Dynamic Activation" --> D
    B -- "Dynamic Activation" --> E
    B -- "Dynamic Activation" --> F
    D -- "Intermediate Result" --> B
    E -- "Intermediate Result" --> B
    F -- "Intermediate Result" --> B
    B --> G[Final Output]
```
**Puppeteer's RL-based Orchestration**

**Sources:** [README.md:31-34](), [README-zh.md:30-33]()

---

## Related Projects

ChatDev's development is informed by and contributes to a broader ecosystem of multi-agent and AI-driven development projects. These related projects explore various facets of agent collaboration, automated software engineering, and intelligent system design.

For details, see [Related Projects](#10.5).

**Sources:** [README.md:20-23](), [README-zh.md:22-23]()

---

