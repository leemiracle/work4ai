<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · extra page Agent Frameworks · fetched 2026-11-19 -->

# Agent Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the six agent frameworks listed under the `🤖 Frameworks` sub-section of the `AI Engineering` section in [README.md:41-47](). The scope here is limited to agent orchestration and multi-agent frameworks. For data ingestion and retrieval pipelines, see [RAG Systems](#2.2.3). For model evaluation tooling, see [Evaluation](#2.2.4). For conceptual guides on agent design (Anthropic, OpenAI, Google), see [Guides and Playbooks](#2.2.1).

---

## What Is an Agent Framework?

In the context of this repository, an agent framework is a library or toolkit that manages the control flow between one or more LLM calls, tools, and external services. Frameworks in this category handle concerns such as:

- **Orchestration** — sequencing steps, routing between agents, managing retries
- **State management** — persisting context across multi-step workflows
- **Tool use** — binding external functions or APIs to model calls
- **Multi-agent coordination** — enabling multiple models to communicate and collaborate
- **Output typing** — enforcing structured, validated responses from LLM calls

The README editorial note accompanying this section is worth quoting directly ([README.md:31-32]()):

> _"You don't need tons of frameworks — start with simple LLM calls and work up."_

This reflects a deliberate philosophy: frameworks add abstraction overhead; choose one only when the problem warrants it.

---

## Framework Summary

| Framework | Organization | Primary Design Philosophy | Key Distinguishing Features |
|---|---|---|---|
| PocketFlow | The Pocket | Minimalist / educational | ~100 lines of core code; designed for learning |
| Google ADK | Google | Full-featured development kit | Python & Java SDKs; A2A protocol; MCP support |
| Pydantic-AI | Pydantic | Typed, structured outputs | Built on Pydantic models; predictable, safe LLM outputs |
| LangGraph | LangChain | Stateful graph execution | Multi-agent workflows as directed graphs; built on LangChain |
| CrewAI | CrewAI | Task-oriented orchestration | Structured tasks; human-in-the-loop (HITL) controls |
| AutoGen | Microsoft | Multi-agent conversation | Agent-to-agent messaging; collaborative reasoning |

Sources: [README.md:41-47]()

---

## Framework Detail

### PocketFlow

[README.md:42]()

- **Origin:** The Pocket
- **Design philosophy:** Radically minimalist. The entire framework core is approximately 100 lines of code.
- **Primary use case:** Learning how agent frameworks work internally, before introducing larger abstractions. The README explicitly recommends it as a _"fantastic way to learn."_
- **Distinguishing characteristic:** Size is the feature. By keeping the codebase tiny, PocketFlow makes the mechanics of agent orchestration transparent and auditable.

---

### Google ADK

[README.md:43]()

- **Origin:** Google
- **Design philosophy:** Production-grade development kit with first-class local development tooling.
- **Language support:** Python and Java.
- **Distinguishing characteristics:**
  - **A2A (Agent-to-Agent)** protocol support — a standardized communication layer for agents to interact with each other.
  - **MCP (Model Context Protocol)** support — a protocol for passing structured context to models.
  - Described as having a strong local development experience, making it practical for iteration before deployment.

---

### Pydantic-AI

[README.md:44]()

- **Origin:** Pydantic (the organization behind the widely-used Python data validation library)
- **Design philosophy:** Type-safe, structured LLM orchestration. Outputs are defined and validated as Pydantic models.
- **Distinguishing characteristic:** Prioritizes predictability. LLM outputs are constrained to typed schemas at the framework level, reducing the risk of malformed or unexpected responses propagating through a system.
- **Best suited for:** Applications where downstream code must consume LLM responses programmatically and where type safety is a hard requirement.

---

### LangGraph

[README.md:45]()

- **Origin:** LangChain
- **Design philosophy:** Represent multi-agent workflows as stateful directed graphs.
- **Distinguishing characteristics:**
  - Workflows are modeled as nodes (agents/steps) and edges (transitions), making complex branching logic explicit and inspectable.
  - Built on top of LangChain, so it inherits LangChain's integrations with models, tools, and memory backends.
  - State is a first-class concept — each node can read and write to a shared state object that persists across the graph execution.

---

### CrewAI

[README.md:46]()

- **Origin:** CrewAI
- **Design philosophy:** Structure multi-agent work as discrete tasks assigned to agents with defined roles.
- **Distinguishing characteristics:**
  - **HITL (Human-in-the-Loop)** controls — the framework has built-in mechanisms to pause execution and request human input or approval.
  - Tasks and roles are explicit constructs, making workflow intent readable and auditable without tracing low-level code.
- **Best suited for:** Workflows that require human oversight at defined checkpoints.

---

### AutoGen

[README.md:47]()

- **Origin:** Microsoft
- **Design philosophy:** Enable multiple agents to collaborate through structured conversation.
- **Distinguishing characteristics:**
  - Agents communicate via a message-passing model; each agent can be backed by an LLM, a human, or a tool-executor.
  - Designed for problems that benefit from agents critiquing, extending, or correcting each other's outputs.
- **Best suited for:** Reasoning tasks, code generation with review, and research workflows where iterative agent dialogue improves quality.

Sources: [README.md:41-47]()

---

## Framework Positioning Diagram

The following diagram maps each framework to its primary architectural characteristics as named in the README source.

**Diagram: Framework Characteristics by Architecture**

```mermaid
graph TD
    FRAMEWORKS["Agent Frameworks\n(README.md lines 41-47)"]

    FRAMEWORKS --> PF["PocketFlow"]
    FRAMEWORKS --> ADK["Google ADK"]
    FRAMEWORKS --> PAI["Pydantic-AI"]
    FRAMEWORKS --> LG["LangGraph"]
    FRAMEWORKS --> CA["CrewAI"]
    FRAMEWORKS --> AG["AutoGen"]

    PF --> PF1["~100 lines of code"]
    PF --> PF2["Educational / Minimalist"]

    ADK --> ADK1["A2A Protocol"]
    ADK --> ADK2["MCP Support"]
    ADK --> ADK3["Python + Java SDKs"]

    PAI --> PAI1["Pydantic Model Outputs"]
    PAI --> PAI2["Typed / Structured LLM Calls"]

    LG --> LG1["Stateful Graph Execution"]
    LG --> LG2["Built on LangChain"]
    LG --> LG3["Multi-Agent Workflows"]

    CA --> CA1["Structured Tasks"]
    CA --> CA2["HITL Controls"]

    AG --> AG1["Multi-Agent Conversation"]
    AG --> AG2["Microsoft"]
    AG --> AG3["Agent-to-Agent Messaging"]
```

Sources: [README.md:41-47]()

---

## Framework Layer in the AI Engineering Stack

Agent frameworks sit at Layer 3 of the production AI stack described by this repository. They consume outputs from foundation models (Layer 1) and optionally operate on context augmented by RAG pipelines (Layer 2). Their outputs feed into evaluation tooling (Layer 4).

**Diagram: Agent Frameworks in the Production Stack**

```mermaid
flowchart BT
    subgraph L1["Layer 1: Foundation Models"]
        GPT["ChatGPT"]
        Claude["Claude"]
        Gemini["Gemini"]
        Mistral["Mistral"]
        DeepSeek["DeepSeek"]
    end

    subgraph L2["Layer 2: RAG Systems"]
        LlamaIndex["LlamaIndex"]
        Haystack["Haystack"]
        Docling["Docling"]
    end

    subgraph L3["Layer 3: Agent Frameworks"]
        PocketFlow["PocketFlow\n(minimalist)"]
        GoogleADK["Google ADK\n(A2A + MCP)"]
        PydanticAI["Pydantic-AI\n(typed outputs)"]
        LangGraph["LangGraph\n(stateful graphs)"]
        CrewAI["CrewAI\n(HITL + tasks)"]
        AutoGen["AutoGen\n(multi-agent conversation)"]
    end

    subgraph L4["Layer 4: Evaluation"]
        OpenAIEvals["OpenAI Evals"]
    end

    L1 -->|"model calls"| L3
    L2 -->|"augmented context"| L3
    L3 -->|"outputs assessed by"| L4
```

Sources: [README.md:41-57]()

---

## Decision Guide

Use the following criteria to narrow framework selection:

| Situation | Recommended Framework |
|---|---|
| Learning how agents work internally | PocketFlow |
| Need typed, validated LLM outputs in Python | Pydantic-AI |
| Complex branching workflows with persistent state | LangGraph |
| Workflows requiring human approval at checkpoints | CrewAI |
| Multiple agents reasoning collaboratively | AutoGen |
| Google Cloud deployment with A2A / MCP integration | Google ADK |

> **Note:** The README explicitly cautions against over-adopting frameworks. For simple use cases, direct LLM API calls may be sufficient before introducing any of the above. See the guidance in [Guides and Playbooks](#2.2.1) for patterns that work without dedicated frameworks.

Sources: [README.md:31-32](), [README.md:41-47]()

---

