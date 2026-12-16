# Page: Overview: Awesome Harness Engineering

# Overview: Awesome Harness Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [assets/banner.jpg](assets/banner.jpg)

</details>



This wiki provides a technical deep-dive into the **Awesome Harness Engineering** repository, a curated collection of resources, patterns, and templates dedicated to the scaffolding that surrounds AI agents. While traditional AI research focuses on model weights and architectures, harness engineering focuses on the deterministic systems—context delivery, tool interfaces, and verification loops—that enable models to operate reliably in production environments.

The repository serves as both a library of high-quality external resources and a source of production-validated templates for building agentic systems.

## What Is Harness Engineering?

Harness engineering is defined as the discipline of designing the environment and supporting infrastructure that determines whether an AI agent succeeds or fails at a task [README.md:26-27](). It operates on the "harness, not the model" philosophy: every component in a harness exists because of a current model limitation [README.md:28-29]().

Key principles include:
*   **Co-evolution:** Harness components are designed with the expectation that they will become unnecessary as models improve [README.md:28-29]().
*   **Problem-First Taxonomy:** Resources are organized by the engineering challenge they solve (e.g., memory, planning, sandboxing) rather than by vendor or model [README.md:15-15](), [AGENTS.md:15-15]().
*   **Deterministic Scaffolding:** Using systems like linters, structural tests, and state machines to provide "guardrails" for non-deterministic model outputs [README.md:75-75]().

For a detailed exploration of these principles and the "harness-first" mindset, see **[What Is Harness Engineering?](#1.1)**.

### Harness Conceptual Architecture
The following diagram illustrates how the harness mediates between the "Natural Language Space" of the LLM and the "Code Entity Space" of the target environment.

**Agent-Harness Boundary Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLM/Model"]
    end

    subgraph "HarnessEngineeringSpace"
        B["AgentLoop_ReAct_Plan_Execute"]
        C["ContextDelivery_Compaction_RAG"]
        D["ToolInterface_MCP_JSONSchema"]
        E["PlanningArtifacts_PLAN.md_IMPLEMENT.md"]
        F["VerificationLoop_Evals_CI"]
    end

    subgraph "ExecutionSpace"
        G["Runtime_E2B_Firecracker"]
        H["Filesystem/State"]
    end

    A <--> B
    B --> C
    B --> D
    B --> E
    B --> F
    D --> G
    E --> H
```
Sources: [README.md:26-29](), [README.md:75-76](), [README.md:104-106]()

## Repository Structure & Navigation

The repository is organized to support both discovery of new research and the immediate application of patterns via templates.

*   **Primary Artifact:** `README.md` contains the curated list of resources, categorized by design primitives [README.md:32-57]().
*   **Templates:** The `templates/` directory provides reusable files like `AGENTS.md`, `PLAN.md`, and `IMPLEMENT.md` to bootstrap agent projects [README.md:55-55](), [AGENTS.md:35-37]().
*   **Governance:** `AGENTS.md`, `CLAUDE.md`, and `CONTRIBUTING.md` define the rules for contributors and AI agents, ensuring consistency in entry formats and opinionated notes [AGENTS.md:1-46]().
*   **Tooling:** `verify_urls.py` is a specialized Python utility used to maintain the integrity of the list by checking for dead links using an async `URLValidator` class [verify_urls.py:32-32]().

For a full breakdown of the file structure and how to use the automated tooling, see **[Repository Structure & Navigation](#1.2)**.

### System Interaction Diagram
This diagram shows how the repository's internal files and scripts interact to maintain the "Awesome" list.

**Repository Maintenance Workflow**
```mermaid
flowchart LR
    subgraph "InputSpace"
        CONTRIB["Contributor/Agent"]
        RULES["AGENTS.md/CLAUDE.md"]
    end

    subgraph "ProcessingSpace"
        V_URL["verify_urls.py"]
        VALIDATOR["URLValidator_Class"]
        CACHE["url_verification_cache.json"]
    end

    subgraph "ArtifactSpace"
        README["README.md_Curated_List"]
        TEMPLATES["templates/PLAN.md_etc"]
    end

    CONTRIB -- "Follows" --> RULES
    CONTRIB -- "Updates" --> README
    V_URL -- "Uses" --> VALIDATOR
    VALIDATOR -- "Checks" --> README
    VALIDATOR -- "Reads/Writes" --> CACHE
```
Sources: [AGENTS.md:1-46](), [verify_urls.py:32-45](), [README.md:32-57]()

## Navigation of the Wiki

This wiki is structured to mirror the repository's logic, moving from high-level foundations to specific implementation details:

1.  **Harness Design Primitives**: Deep dives into the core domains such as the Agent Loop, Planning, Context Delivery, Tool Design (MCP), Memory, and Security. See **[Harness Design Primitives](#2)**.
2.  **Templates & Reusable Artifacts**: Technical documentation for the production-ready files in the `templates/` folder. See **[Templates & Reusable Artifacts](#3)**.
3.  **Reference Implementations**: Analysis of production case studies (e.g., Microsoft Azure SRE Agent, Meta REA) and meta-harness patterns. See **[Reference Implementations & Meta-Harnesses](#4)**.
4.  **Contributing**: Guidelines for adding new resources and using the `verify_urls.py` script. See **[Contributing to the Repository](#5)**.
5.  **Glossary**: A comprehensive list of terms like "Context Rot," "LATS," and "MCP." See **[Glossary](#6)**.

---
**Sources:**
* [README.md:26-57]()
* [AGENTS.md:1-46]()
* [verify_urls.py:1-45]()

---

# Page: What Is Harness Engineering?

# What Is Harness Engineering?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



Harness engineering is the discipline of designing the scaffolding—context delivery, tool interfaces, planning artifacts, verification loops, memory systems, and sandboxes—that surrounds an AI agent and determines whether it succeeds or fails on real tasks [README.md:26-26](). It represents a shift in focus from optimizing the model itself to optimizing the environment in which the model operates.

## The "Harness, Not the Model" Philosophy

The core philosophy of this discipline is that the model is a stochastic engine that requires a deterministic structure to be reliable in production. Every component in a harness exists because the model cannot perform a specific requirement autonomously [README.md:28-28]().

### The Co-evolution Principle
A fundamental tenet of harness engineering is the **Co-evolution Principle**. Harness components are designed with the understanding that they are temporary bridges. As model capabilities improve (e.g., larger context windows, better reasoning, native tool calling), specific harness components should become unnecessary and be retired [README.md:28-29](). This creates a lifecycle where the harness is constantly being "hollowed out" as the model absorbs more functionality [README.md:69-69]().

### Problem-First Taxonomy
Rather than organizing by vendor or specific model versions, harness engineering uses a **problem-first taxonomy** [CLAUDE.md:15-15](). This ensures that the architecture remains resilient to model swaps. The primary problem domains include:
*   **Context Engineering:** Curating what the agent knows [README.md:75-75]().
*   **Architectural Constraints:** Deterministic linters and structural tests [README.md:75-75]().
*   **Entropy Management:** Periodic agents that repair documentation and state drift [README.md:75-75]().

**Sources:** [README.md:26-29](), [README.md:69-69](), [README.md:75-75](), [CLAUDE.md:15-15]()

---

## Harness Architecture & Data Flow

The harness acts as the "Operating System" for the AI agent. It manages the flow of information between the user, the model, and the external environment (tools and filesystems).

### System Data Flow Diagram
The following diagram illustrates how the harness components (defined in the `README.md` and `templates/` directory) wrap the core model.

**Harness Component Interaction**
```mermaid
graph TD
    subgraph "External_Environment"
        [FS]:::code --> [Sandbox]
        [Tools]:::code --> [MCP_Servers]
    end

    subgraph "Harness_Scaffolding"
        [AGENTS.md]:::code --> [Context_Manager]
        [PLAN.md]:::code <--> [Task_Loop]
        [IMPLEMENT.md]:::code <--> [Task_Loop]
        [Context_Manager] -- "Prompt_Assembly" --> [Model_Interface]
        [Verification_Loop] -- "Validates" --> [Task_Loop]
    end

    [User_Request] --> [Task_Loop]
    [Task_Loop] -- "Inference" --> [Model_Interface]
    [Model_Interface] -- "Tool_Call" --> [MCP_Servers]
    [MCP_Servers] -- "Observation" --> [Task_Loop]

    classDef code font-family:monospace;
```
**Sources:** [README.md:26-29](), [README.md:75-76](), [CLAUDE.md:1-46]()

---

## Core Primitives of a Harness

A production-grade harness consists of five primary primitives that transform a raw LLM into a functional agent [README.md:76-76]().

| Primitive | Description | Code/Artifact Reference |
| :--- | :--- | :--- |
| **Filesystem** | Durable state and the primary collaboration surface. | `templates/PLAN.md`, `templates/IMPLEMENT.md` |
| **Code Execution** | Autonomous problem-solving via a runtime. | `README.md` Section: "Tool Design" |
| **Sandbox** | Isolation for security and verification. | `README.md` Section: "Security, Sandbox & Permissions" |
| **Memory** | Cross-session persistence and state retrieval. | `README.md` Section: "Memory & State" |
| **Context Management** | Compaction against "context rot" and noise. | `README.md` Section: "Context Delivery & Compaction" |

### The Agent Loop Implementation
The `Task_Loop` (often referred to as the ReAct cycle) is the engine of the harness. It coordinates the transition between thought, action, and observation [README.md:65-66]().

**Logic Flow: Natural Language to Code Execution**
```mermaid
sequenceDiagram
    participant U as User
    participant H as Harness (Task_Loop)
    participant M as Model (LLM)
    participant T as Tool_Interface (MCP)

    U->>H: Submit Goal
    H->>H: Initialize PLAN.md
    loop Task Execution
        H->>M: Context (AGENTS.md + PLAN.md + History)
        M->>H: Thought + Action (JSON/Tool Call)
        H->>T: Execute Tool (e.g., verify_urls.py)
        T->>H: Observation (Result/Error)
        H->>H: Update IMPLEMENT.md
        H->>H: Verification_Loop (Linter/Tests)
    end
    H->>U: Final Result
```
**Sources:** [README.md:65-66](), [README.md:76-76](), [CLAUDE.md:39-46]()

---

## Engineering vs. Prompting

Harness engineering is distinguished from "prompt engineering" by its reliance on deterministic systems and structured artifacts.

1.  **Instructional Anchors:** Instead of long system prompts, the harness uses files like `AGENTS.md` to define project-specific conventions, permissions, and escalation protocols [CLAUDE.md:1-46]().
2.  **Stateful Artifacts:** The harness maintains a `PLAN.md` for long-horizon task decomposition and an `IMPLEMENT.md` for append-only execution logs, preventing the agent from losing track during multi-session tasks [README.md:67-67]().
3.  **Verification Gates:** Unlike raw prompting, a harness includes a `Verification_Loop` that runs deterministic checks (like `verify_urls.py`) to validate agent outputs before they are finalized [CLAUDE.md:41-46]().

**Sources:** [README.md:26-28](), [README.md:67-67](), [README.md:75-75](), [CLAUDE.md:1-46]()

---

# Page: Repository Structure & Navigation

# Repository Structure & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [assets/banner.jpg](assets/banner.jpg)

</details>



This page details the architectural layout of the `awesome-harness-engineering` repository. The repository is designed as a technical knowledge base and artifact library, prioritizing problem-domain organization over vendor-specific categorizations. It balances human-readable documentation with automated verification tooling and reusable templates.

## Core Repository Layout

The repository is structured to serve as both a curated list of resources and a provider of production-ready scaffolding for AI agents.

| Component | Path | Description |
| :--- | :--- | :--- |
| **Primary Artifact** | `README.md` | The main entry point containing the curated list, taxonomy, and core definitions [AGENTS.md:7-7](). |
| **Templates** | `templates/` | Reusable markdown artifacts (`AGENTS.md`, `PLAN.md`, `IMPLEMENT.md`) for agent orchestration [AGENTS.md:37-37](). |
| **Agent Governance** | `AGENTS.md` / `CLAUDE.md` | Mandatory instructions for AI agents contributing to the repository [AGENTS.md:1-3](). |
| **Contributor Governance**| `CONTRIBUTING.md` | Rules for resource inclusion and repository maintenance [CONTRIBUTING.md:1-1](). |
| **Tooling** | `verify_urls.py` | Python-based async utility for maintaining link integrity [AGENTS.md:42-42](). |
| **Assets** | `assets/` | Static media, including the repository banner [assets/banner.jpg:1-1](). |

Sources: [AGENTS.md:1-46](), [CONTRIBUTING.md:1-32](), [assets/banner.jpg:1-1]()

## README.md: Problem-Domain Organization

Unlike traditional "awesome lists" that may group by vendor (e.g., OpenAI, Anthropic, Google), this repository organizes resources by **Harness Design Primitives**. This structure reflects the "harness, not the model" philosophy, focusing on the engineering challenges that remain constant across different LLM providers.

### Section Taxonomy
Content is organized by the specific *problem being solved* [AGENTS.md:15-15](). Key sections include:
*   **Context Delivery & Compaction**: Finite resource management and token reduction [AGENTS.md:20-20]().
*   **Tool Design & MCP**: Model Context Protocol and interface design [AGENTS.md:21-21]().
*   **Planning & Task Decomposition**: Artifacts for long-horizon tasks [AGENTS.md:22-22]().
*   **Permissions & Sandboxing**: Security and execution isolation [AGENTS.md:23-23]().
*   **Memory & State Management**: Persistence and knowledge retrieval [AGENTS.md:24-24]().
*   **Verification & Evals**: Deterministic and inferential controls [AGENTS.md:25-25]().
*   **Agent Loop & Orchestration**: Topologies and execution cycles [AGENTS.md:26-26]().

### Visualizing Navigation Flow
The following diagram maps the logical flow from the repository entry point to specific code entities and templates.

**Diagram: Navigation and Artifact Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R["README.md (Primary Artifact)"]
        CP["Contribution Criteria"]
        PT["Problem Taxonomy"]
    end

    subgraph "CodeEntitySpace"
        AG["templates/AGENTS.md"]
        PL["templates/PLAN.md"]
        IM["templates/IMPLEMENT.md"]
        V["verify_urls.py"]
        C["CONTRIBUTING.md"]
        CL["CLAUDE.md"]
    end

    R --> PT
    PT -->|Categorizes| AG
    PT -->|Categorizes| PL
    PT -->|Categorizes| IM
    R -->|Governed By| C
    R -->|Agent Instructions| CL
    R -->|Agent Instructions| AG
    C -->|Defines| CP
    CP -->|Enforced By| V
```
Sources: [AGENTS.md:5-15](), [CONTRIBUTING.md:1-32](), [CLAUDE.md:1-46]()

## Governance & Contributor Files

The repository utilizes specific files to maintain high signal-to-noise ratios and consistent formatting.

*   **CONTRIBUTING.md**: Defines the criteria for inclusion. Resources must address a specific harness problem, be "worth someone's time" (opinionated notes), and remain vendor-agnostic by principle [CONTRIBUTING.md:5-9]().
*   **AGENTS.md / CLAUDE.md**: These files contain identical instructions specifically for AI agents. They define the "What belongs" and "What doesn't belong" logic, such as excluding general AI/ML papers or product marketing without technical substance [AGENTS.md:17-34]().
*   **Format Convention**: Each resource entry must follow the format: `- [Title](URL) — 1–2 sentence note explaining why it's worth including` [AGENTS.md:12-12]().

Sources: [CONTRIBUTING.md:1-32](), [AGENTS.md:1-46](), [CLAUDE.md:1-46]()

## Automated Tooling: verify_urls.py

To prevent "link rot" common in curated lists, the repository includes `verify_urls.py`. This script implements an asynchronous pipeline to validate the external references within the `README.md`.

### Implementation Details
*   **URL Verification**: All URLs must be reachable before any PR is merged [AGENTS.md:42-42]().
*   **Concurrency & Performance**: The script is designed to handle multiple URLs concurrently using `aiohttp` and includes an exponential backoff mechanism for retries.
*   **Caching**: It utilizes a JSON cache (`url_verification_cache.json`) to store status results and avoid redundant network requests.

**Diagram: Tooling Data Flow**
```mermaid
graph LR
    subgraph "InputFiles"
        RM["README.md"]
    end

    subgraph "verify_urls_py_Logic"
        UV["URLValidator"]
        SEM["Semaphore_Concurrency"]
        RE["Retry_Logic"]
    end

    subgraph "StateStorage"
        CACHE["url_verification_cache.json"]
    end

    RM --> UV
    UV --> SEM
    SEM -->|AsyncRequest| WEB((World Wide Web))
    WEB -->|Status| RE
    RE -->|Backoff| UV
    UV <--> CACHE
```
Sources: [AGENTS.md:41-46](), [CONTRIBUTING.md:25-28]()

## Template Directory (`templates/`)

The `templates/` directory contains production-validated harness artifacts. These are reusable starting points where the embedded comments provide the primary value [AGENTS.md:37-37]().

*   **AGENTS.md**: A template for project-specific agent instructions, covering tool permissions and escalation protocols.
*   **PLAN.md & IMPLEMENT.md**: Templates for a dual-artifact planning system. `PLAN.md` focuses on milestones and verification gates, while `IMPLEMENT.md` serves as an append-only execution log for tracking decisions and deviations.

Sources: [AGENTS.md:35-38](), [CONTRIBUTING.md:29-32]()

---

# Page: Harness Design Primitives

# Harness Design Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Harness engineering is the discipline of designing the scaffolding—context delivery, tool interfaces, planning artifacts, verification loops, memory systems, and sandboxes—that surrounds an AI agent [README.md:26-26](). This page provides a high-level overview of the core problem domains that constitute a robust agent harness.

The "harness not the model" philosophy assumes that every component exists because the model cannot yet perform a specific task autonomously [README.md:28-28](). As models improve, these primitives co-evolve, with some components becoming unnecessary while others shift toward higher-level orchestration [README.md:69-69]().

### The Harness Ecosystem

The following diagram illustrates how these primitives bridge the gap between Natural Language instructions and concrete Code Entity execution.

**Harness Architecture: From Intent to Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserIntent["User Intent / Task"]
        SystemPrompt["System Prompt"]
    end

    subgraph "HarnessPrimitives"["Harness Primitives (The Scaffolding)"]
        Loop["Agent Loop (ReAct)"]
        Planner["Planning (PLAN.md)"]
        Context["Context Compactor"]
        Memory["Memory (Session Logs)"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        MCP["Model Context Protocol (MCP)"]
        Tools["Tool Definitions (JSON Schema)"]
        Sandbox["E2B / Firecracker Sandbox"]
        Verifier["Linter / Test Runner"]
    end

    UserIntent --> Planner
    Planner --> Loop
    SystemPrompt --> Context
    Context --> Loop
    Loop --> Tools
    Tools --> MCP
    MCP --> Sandbox
    Sandbox --> Verifier
    Verifier --> Loop
    Loop --> Memory
```
Sources: [README.md:32-57](), [README.md:75-76]()

---

### 2.1 Agent Loop & Orchestration
The **Agent Loop** is the core execution engine, typically following the ReAct (Thought/Action/Observation) cycle [README.md:66-66](). Orchestration involves managing the topology of agents—whether they act as a single loop, a router with specialized skills, or a supervisor managing subagents [README.md:74-74](). Advanced loops use middleware to intercept and modify agent behavior at specific execution points.

For details, see [Agent Loop & Orchestration](#2.1).

### 2.2 Planning & Task Decomposition
**Planning** transforms high-level goals into manageable milestones. This primitive relies on structured artifacts like `PLAN.md` and `IMPLEMENT.md` to maintain state across long-horizon tasks [README.md:67-67](). It often involves specialized "Planner" agents that decompose tasks before an "Executor" begins work, using patterns like LATS (Language Agent Tree Search) for complex reasoning [templates/PLAN.md:1-10]().

For details, see [Planning & Task Decomposition](#2.2).

### 2.3 Context Delivery & Compaction
**Context Engineering** manages the finite window of the LLM. This includes system prompt construction, tool definitions, and compaction strategies to prevent "context rot" [README.md:76-76](). Techniques range from BM25 fragment retrieval to autonomous compression using specialized libraries like `LLMLingua` or `Token Savior` [README.md:38-38]().

For details, see [Context Delivery & Compaction](#2.3).

### 2.4 Tool Design & Skills
**Tool Design** is considered "Agent UX" [README.md:70-70](). This primitive focuses on creating minimal, self-documenting schemas and utilizing the **Model Context Protocol (MCP)** for standardized connectivity [README.md:40-40](). It covers how agents interact with the external world and each other via protocols like A2A (Agent-to-Agent) [README.md:39-40]().

For details, see [Tool Design & Skills](#2.4).

### 2.5 Memory & State Management
**Memory** provides cross-session persistence, moving beyond simple message history. It utilizes a three-tier model (core, archival, and recall) and represents knowledge as hash-addressed fact tuples to ensure the agent remembers project-specific context over time [README.md:42-42](), [README.md:76-76]().

For details, see [Memory & State Management](#2.5).

### 2.6 Permissions, Sandboxing & Security
**Security** in harness engineering centers on the principle of least privilege. It involves isolating agent execution in environments like **E2B** or **Firecracker** and implementing structured permission tiers (allowed/restricted/not-allowed) rather than relying on natural language prompts [README.md:53-53](), [README.md:71-71]().

For details, see [Permissions, Sandboxing & Security](#2.6).

### 2.7 Verification, Evals & Observability
**Verification** loops provide the "ground truth" for agent actions, using deterministic tools like linters or inferential "LLM-as-judge" patterns [README.md:44-44](). **Observability** ensures that every decision made by the agent is traceable, while **Human-in-the-Loop (HITL)** patterns allow for escalation when confidence is low [README.md:45-47]().

For details, see [Verification, Evals & Observability](#2.7).

---

### Primitive Interaction Map
The following diagram demonstrates how specific code-level artifacts and classes from the harness ecosystem interact during a standard task lifecycle.

**Code Entity Interaction Flow**
```mermaid
sequenceDiagram
    participant A as AgentLoop
    participant P as PLAN.md
    participant C as ContextManager
    participant T as ToolRegistry (MCP)
    participant S as Sandbox (E2B)

    A->>P: Read/Update Milestones
    A->>C: Fetch Compacted Context
    C-->>A: Token-Optimized Prompt
    A->>T: Call tool_name(args)
    T->>S: Execute in Isolated VM
    S-->>T: Return Stdout/Stderr
    T-->>A: Observation
    A->>P: Mark Milestone Complete
```
Sources: [README.md:65-67](), [README.md:76-76](), [templates/PLAN.md:1-20]()

---

# Page: Agent Loop & Orchestration

# Agent Loop & Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Agent Loop is the core execution engine of a harness, transforming static model capabilities into autonomous action. It governs the transition between reasoning (Thought), interaction (Action), and feedback (Observation). Orchestration extends this logic to multi-agent topologies, managing handoffs, routing, and task distribution across specialized subagents.

## The Agent Loop Architecture

The fundamental pattern for agentic execution is the **ReAct** (Reason + Act) cycle. In a harness, this is implemented as a stateful loop that persists until a termination condition is met or a human intervenes [README.md:36-36]().

### ReAct Thought/Action/Observation Cycle
1.  **Thought**: The model generates a rationale for its next step based on the current `PLAN.md` and message history [README.md:67-67]().
2.  **Action**: The model selects a tool and provides arguments via structured schemas [README.md:70-70]().
3.  **Observation**: The harness executes the tool in a sandbox and returns the result (output or error) to the model's context [README.md:76-76]().

### Loop Patterns
Modern harnesses utilize three primary architectural patterns for the execution loop:

| Pattern | Description | Use Case |
| :--- | :--- | :--- |
| **Event-Driven** | The loop reacts to asynchronous events (e.g., file changes, webhooks). | Real-time monitoring, SRE agents [README.md:45-45](). |
| **State-Machine** | Explicit states (e.g., `PLANNING`, `EXECUTING`, `VERIFYING`) with defined transitions. | Complex workflows requiring high reliability [README.md:68-68](). |
| **Graph/Flow** | Directed Acyclic Graphs (DAGs) or cyclic graphs where nodes are specific skills or agents. | Multi-step pipelines with conditional branching [README.md:74-74](). |

**Sources:**
- `README.md:36-36` (Agent Loop definition)
- `README.md:65-66` (OpenAI's breakdown of the Codex agent loop)
- `README.md:68-68` (Anthropic's workflows vs. agents framing)
- `README.md:74-74` (Google ADK design rationale)

---

## Middleware & Interception Points

To maintain control over the autonomous loop, the harness utilizes an `AgentMiddleware` pattern. This allows the system to intercept and modify the data flow at six critical points, moving beyond simple natural-language prompts to structured architectural constraints [README.md:71-71]().

### The Six Interception Points
1.  **Pre-Processor**: Modifies the incoming user request or injects system prompts before the model sees them.
2.  **Pre-Inference**: Final context compaction (e.g., via `LLMLingua`) or token-limit checks before calling the LLM API [README.md:38-38]().
3.  **Post-Inference**: Validates the model's output (e.g., checking for valid JSON or tool call syntax using `outlines` or `instructor`) [README.md:126-127]().
4.  **Pre-Action**: Permission checks and human-in-the-loop (HITL) gates before a tool is executed [README.md:47-47]().
5.  **Post-Action**: Sanitizing tool outputs or handling "lethal trifecta" security risks [README.md:53-53]().
6.  **Post-Processor**: Formatting the final response or updating long-term memory via knowledge objects [README.md:42-42]().

**Sources:**
- `README.md:41-41` (Permissions & Authorization)
- `README.md:47-47` (Human-in-the-Loop patterns)
- `README.md:71-71` (Structured permission systems)
- `README.md:126-127` (Structured output libraries)

---

## Multi-Agent Orchestration

Orchestration manages how multiple agents or specialized skills collaborate on a single task, often utilizing the Model Context Protocol (MCP) as a standard for connectivity [README.md:40-40]().

### Orchestration Topologies
*   **Router**: A central agent analyzes the task and routes it to the most capable subagent or skill [README.md:43-43]().
*   **Subagents**: Specialized workers (e.g., a "Coder" and a "Reviewer") that report back to a lead agent.
*   **Skills**: Modular capabilities (defined in `SKILL.md` manifests) that agents can dynamically load [README.md:40-40]().
*   **Handoffs**: A pattern where Agent A transfers the entire conversation state and "ownership" of the task to Agent B using protocols like A2A [README.md:129-129]().

### Data Flow: Multi-Agent Handoff
The following diagram illustrates the transition of state during an agent handoff, bridging the Natural Language request to the Code Entity management.

**Title: Agent Handoff Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Fix the bug in the auth module'"]
    end

    subgraph "Code Entity Space (Orchestrator)"
        Router["RouterAgent.route()"]
        TaskState["SessionEventLog"]
        AuthAgent["AuthSpecialistAgent.run()"]
        Handoff["HandoffAction(target='auth_specialist')"]
        A2A["A2A_Protocol_Message"]
    end

    UserRequest --> Router
    Router --> TaskState
    TaskState --> Handoff
    Handoff --> A2A
    A2A --> AuthAgent
    AuthAgent --> TaskState
```
**Sources:**
- `README.md:43-43` (Task Runners & Orchestration)
- `README.md:74-74` (Google ADK multi-agent topology)
- `README.md:129-129` (A2A protocol for agent-to-agent communication)

---

## Task Runners & Execution

Task runners are the deterministic engines that handle the "Action" phase of the loop. They manage the lifecycle of a task from submission to verification [README.md:44-44]().

### Key Components
*   **Execution Sandbox**: Isolated environments (e.g., E2B microVMs, Daytona, or Docker) where code is run to prevent "Excessive Agency" risks [README.md:53-53]().
*   **Verification Gates**: Deterministic checks (linters, tests) or "LLM-as-judge" evaluations that must pass before a task is marked complete [README.md:54-54]().
*   **Hibernate-and-Wake**: A pattern for long-running tasks where the agent state is serialized to a `SessionEventLog` and resumed later to handle multi-day pipelines [README.md:42-42]().

### Implementation: The Loop Execution Flow
This diagram maps the conceptual ReAct loop to the specific entities that handle execution within a harness.

**Title: Harness Execution Loop**
```mermaid
sequenceDiagram
    participant LLM as "Model (Inference)"
    participant Loop as "AgentLoop.run()"
    participant Middleware as "AgentMiddleware.pre_action()"
    participant Tool as "MCP_Tool_Registry.execute()"
    participant Sandbox as "E2B_Sandbox_MicroVM"

    Loop->>LLM: generate_action(context)
    LLM-->>Loop: ToolCall(name="bash", args="ls")
    Loop->>Middleware: check_permissions("bash")
    Middleware-->>Loop: PermissionGranted
    Loop->>Tool: dispatch("bash", "ls")
    Tool->>Sandbox: run_command("ls")
    Sandbox-->>Tool: stdout: "file1.txt"
    Tool-->>Loop: Observation("file1.txt")
    Loop->>LLM: update_context(Observation)
```

**Sources:**
- `README.md:44-44` (Verification & CI Integration)
- `README.md:53-53` (Security, Sandbox & Permissions)
- `README.md:76-76` (LangChain's five primitives of a harness)
- `README.md:104-105` (Task Runners & Orchestration section)
- `README.md:154-156` (Sandbox isolation tools like E2B and Daytona)

---

# Page: Planning & Task Decomposition

# Planning & Task Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [templates/IMPLEMENT.md](templates/IMPLEMENT.md)
- [templates/PLAN.md](templates/PLAN.md)

</details>



Planning and task decomposition represent the cognitive scaffolding that enables AI agents to handle long-horizon tasks that exceed the context window or reasoning capacity of a single model call. In harness engineering, planning is treated as a first-class artifact—a durable, version-controlled state that survives across agent restarts and session handoffs.

## Plan-and-Execute Patterns

The Plan-and-Execute pattern decouples high-level reasoning (the "what" and "how") from low-level execution (the "doing"). This separation reduces cognitive load on the model and allows for deterministic verification gates between milestones.

### Data Flow: Planning to Execution
The following diagram illustrates how planning artifacts mediate between the user's intent and the agent's actions, bridging the gap between natural language requirements and code-level execution.

**Planning State Machine**
```mermaid
graph TD
    User["User Intent"] --> Planner["Planner (LLM)"]
    Planner --> PlanFile["PLAN.md (Durable State)"]
    PlanFile --> Executor["Executor (LLM + Tools)"]
    Executor --> Verification["Verification Gate (Linter/Test)"]
    Verification -- "Pass" --> NextMilestone["Next Milestone"]
    Verification -- "Fail" --> LogDev["IMPLEMENT.md (Deviation Log)"]
    LogDev --> Planner
    NextMilestone --> Executor
    NextMilestone -- "Task Complete" --> Done["Success"]
```
Sources: [README.md:37-37](), [README.md:67-67](), [templates/PLAN.md:1-5]()

## Milestone-Based Planning Artifacts

Harness engineering utilizes structured markdown files to maintain state. These are not merely documentation; they are the "filesystem memory" that allows an agent to resume work after a crash or a handoff.

### PLAN.md: The Living Strategy
`PLAN.md` serves as the source of truth for the task's current status. It includes:
*   **Approach**: High-level strategy and trade-offs [templates/PLAN.md:14-16]().
*   **Milestones**: Discrete steps with explicit **verification gates** (e.g., shell commands or test suites) [templates/PLAN.md:18-25]().
*   **Scope Boundaries**: Explicitly defining what is "in scope" and "out of scope" to prevent agent drift [templates/PLAN.md:27-33]().
*   **Notes Log**: A running log of significant decisions made during execution to maintain context across sessions [templates/PLAN.md:44-47]().

### IMPLEMENT.md: The Execution Log
`IMPLEMENT.md` is an append-only log that captures the "ground truth" of what actually happened during execution.
*   **Decision Rationale**: Captures why specific choices were made and what was rejected [templates/IMPLEMENT.md:19-21]().
*   **Deviation Tracking**: If the agent must deviate from `PLAN.md`, it logs the reason in a dedicated "Deviations summary" table [templates/IMPLEMENT.md:32-39]().
*   **Question Resolution**: A workflow for tracking "Open questions" from unresolved to resolved status [templates/IMPLEMENT.md:41-52]().
*   **Cross-Session Handoff**: By reading the `IMPLEMENT.md` log, a new agent instance can reconstruct the mental state of the previous session [templates/IMPLEMENT.md:1-4]().

Sources: [templates/PLAN.md:1-51](), [templates/IMPLEMENT.md:1-53]()

## Multi-Agent Planning Topologies

In complex environments, planning is often split across specialized agent roles to ensure high-fidelity decomposition and reduced "context rot."

### Supervisor / Planner / Executor Split
This topology isolates the responsibility of "judging" from the responsibility of "doing."

| Role | Responsibility | Code Artifacts |
| :--- | :--- | :--- |
| **Supervisor** | Orchestrates high-level goals and resource allocation. | `AGENTS.md` (Permissions) |
| **Planner** | Decomposes goals into verifiable milestones. | `PLAN.md` |
| **Executor** | Performs tool calls and code changes. | `IMPLEMENT.md`, Tool Calls |

**Agent Role Interaction**
```mermaid
sequenceDiagram
    participant S as "Supervisor (AGENTS.md)"
    participant P as "Planner (PLAN.md)"
    participant E as "Executor (IMPLEMENT.md)"
    participant V as "VerificationGate (Shell/Tests)"
    
    S->>P: Assign Goal
    P->>P: Decompose into Milestones
    P-->>S: Update PLAN.md
    loop For each Milestone
        S->>E: Execute Milestone
        E->>E: Perform Actions
        E-->>S: Update IMPLEMENT.md
        S->>V: Run verify: <command>
        V-->>S: Pass/Fail
    end
```
Sources: [README.md:74-74](), [README.md:112-112](), [templates/PLAN.md:22-25]()

## Advanced Planning Techniques

### LATS (Language Agent Tree Search)
LATS treats planning as a search problem where the agent can sample multiple potential next steps (branches), simulate outcomes, and backpropagate rewards based on verification results. This is particularly effective for "long-horizon" tasks where the initial step's success isn't apparent until several steps later [README.md:44-44]().

### Long-Horizon Task Management
Managing tasks that span thousands of tokens or multiple days requires specific harness primitives:
*   **Hibernate-and-Wake**: The ability to serialize the current `PLAN.md` and `IMPLEMENT.md` state to disk, allowing the harness to shut down and resume later without losing progress [README.md:69-69]().
*   **Cross-Session State Handoff**: Using the `Notes` section in `PLAN.md` and the timestamped `Log` entries in `IMPLEMENT.md` to store significant decisions that aren't captured in the code itself [templates/PLAN.md:44-47](), [templates/IMPLEMENT.md:12-14]().

### Verification Gates
A plan is only as good as its verification. In the `awesome-harness-engineering` pattern, every milestone in `PLAN.md` must have a corresponding `verify` field. This field contains a deterministic check—such as a `pytest` command, a `grep` check, or a linter execution—that the agent must run before marking the milestone as complete [templates/PLAN.md:22-25]().

Sources: [README.md:44-44](), [README.md:67-67](), [templates/PLAN.md:20-25](), [templates/IMPLEMENT.md:12-30]()

---

# Page: Context Delivery & Compaction

# Context Delivery & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Context engineering is a finite resource management problem. Because LLM context windows, while expanding, remain subject to "context rot" [README.md:76-78](), performance degradation over long sequences, and increasing latency/cost, the harness must actively curate the information delivered to the model. This involves a progressive transition from raw data to structured fragments, and eventually to compressed or distilled representations [README.md:115-125]().

## The Context Delivery Pipeline

The harness acts as a filter and aggregator between the "Code Entity Space" (files, databases, tools) and the "Natural Language Space" (the prompt). This delivery is not a single injection but a managed flow of system instructions, tool definitions, and curated history.

### System Prompts & Tool Definitions
The foundation of the context is the system prompt and the tool schemas. In high-performance harnesses, these are not static.
*   **System Prompts**: Define the agent's identity, constraints, and the "rules of the road," such as the escalating verification protocol and the three-tier permission model (allowed/restricted/not-allowed) defined in `templates/AGENTS.md` [templates/AGENTS.md:1-50]().
*   **Tool Definitions**: Structured JSON schemas that describe available actions [README.md:70-71](). These are often dynamically injected based on the current task phase to save tokens.

### Message History Curation
Rather than sending the entire conversation log, effective harnesses implement curation strategies to prevent the "lost in the middle" phenomenon and stay within token budgets.

1.  **Sliding Window**: Keeping only the last $N$ messages.
2.  **Summary Buffer**: Replacing older messages with a concise LLM-generated summary.
3.  **Importance Scoring**: Retaining messages that contain key decisions or tool outputs while discarding conversational filler.

## Context Compaction Strategies

When the volume of relevant information exceeds the optimal processing threshold of the model, the harness employs **Progressive Compaction**.

### Five-Stage Progressive Compaction
A standard pattern for managing large codebases or long-running tasks involves five escalating stages of information density:

| Stage | Method | Target |
| :--- | :--- | :--- |
| 1. Discovery | Directory Tree / `ls -R` | High-level structure |
| 2. Skeleton | Class/Function Signatures | Interface definitions without implementation |
| 3. Fragment | BM25 / RAG Retrieval | Relevant code blocks or documentation snippets |
| 4. Full Context | Direct File Read | Implementation details for specific target files |
| 5. Distillation | LLMLingua / Summary | Highly compressed semantic representation |

### Autonomous Compression & Token Reduction
Advanced harnesses use specialized techniques to reduce token count without losing semantic meaning:
*   **LLMLingua**: Uses a smaller model to identify and remove redundant tokens in the prompt [README.md:120-121]().
*   **Token Savior**: An algorithm designed to prune tokens that do not contribute to the model's predictive accuracy [README.md:123-124]().
*   **codebase-memory-mcp**: A Model Context Protocol (MCP) implementation that provides a graph-based memory of the codebase, allowing the agent to query relationships rather than reading files [README.md:141-142]().

## RAG as a Tool-Design Problem

In harness engineering, Retrieval-Augmented Generation (RAG) is treated as a tool the agent calls, rather than a pre-processing step. This shifts the responsibility of "finding context" to the agent itself.

### BM25 Fragment Retrieval
For codebase navigation, BM25 (Best Matching 25) is often preferred over vector embeddings for finding exact matches of function names or error strings. The harness provides tools like `search_codebase` that return ranked fragments.

### Implementation Flow: Context Retrieval
The following diagram illustrates how a request for context moves from the Agent Loop through the retrieval tools to the underlying data sources.

**Context Retrieval Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentLoop"] -- "tool_call: search_codebase('auth_logic')" --> B["ContextManager"]
        B -- "Ranked Fragments" --> A
    end

    subgraph "HarnessLogic"
        B -- "Query" --> C["BM25Engine"]
        B -- "Semantic Search" --> D["VectorDB"]
    end

    subgraph "CodeEntitySpace"
        C -- "Index Lookup" --> E["FileSystem"]
        D -- "Embedding Match" --> F["DocumentationStore"]
    end

    style A stroke-width:2px
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [README.md:75-76](), [README.md:115-120]()

## Token Management & Prompt Caching

To optimize for latency and cost, harnesses utilize **Prompt Caching**. This allows the model provider to reuse the KV-cache for the static portions of the prompt (system instructions, tool definitions, and early conversation history).

### Cache-Aware Compaction
The `ContextManager` must be "cache-aware," ensuring that the most stable information is placed at the beginning of the prompt. When compaction occurs, the harness should ideally preserve the prefix of the prompt to maintain cache hits.

**Data Flow for Context Compaction**
```mermaid
sequenceDiagram
    participant AL as "AgentLoop"
    participant CM as "ContextManager"
    participant CP as "Compactor (LLMLingua)"
    participant API as "LLM Provider (Cache Enabled)"

    AL->>CM: Request Context (Current State)
    CM->>CM: Check Token Count
    alt "Tokens > Threshold"
        CM->>CP: Compress(History)
        CP-->>CM: Compressed Tokens
    end
    CM->>CM: Construct Prompt (System + Tools + History)
    CM->>API: Send Request (with Cache Headers)
    API-->>AL: Model Response
```
Sources: [README.md:115-130](), [README.md:150-155]()

## Summary of Key Tools & Techniques

| Technique | Description | Reference |
| :--- | :--- | :--- |
| **LLMLingua** | Prompt compression via token importance. | [README.md:120-121]() |
| **Token Savior** | Algorithm to prune non-predictive tokens. | [README.md:123-124]() |
| **Context Rot** | The degradation of model performance as context grows. | [README.md:76-78]() |
| **Codebase Memory** | Using MCP to serve structured codebase context. | [README.md:141-142]() |
| **Progressive Compaction** | Moving from broad skeletons to narrow implementation. | [README.md:115-118]() |

Sources:
* [README.md:38-38]()
* [README.md:75-80]()
* [README.md:115-130]()
* [README.md:140-145]()
* [templates/AGENTS.md:1-50]()

---

# Page: Tool Design & Skills

# Tool Design & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Tool design is the "Agent UX" of harness engineering. It focuses on creating interfaces that allow models to interact reliably with external systems, bridging the gap between Natural Language Space and Code Entity Space. This section covers the principles of tool interface design, the Model Context Protocol (MCP) for connectivity, the A2A protocol for inter-agent communication, and the structure of skill bundles.

## Tool Interface Design Principles

Effective tool design assumes that the model is the primary user. Tools should be designed with minimal schemas and clear error surfaces to reduce cognitive load and prevent hallucinations.

*   **Naming & Discovery**: Tool names should be descriptive and follow a consistent `namespace_action` pattern [README.md:70-70]().
*   **Minimal Schemas**: Avoid deeply nested objects. Flattened parameters are easier for models to populate correctly [README.md:144-150]().
*   **Error Messages as Instructions**: When a tool fails, the error message should not just report the crash; it should provide actionable feedback (e.g., "File not found. Use `list_files` to see available paths") [README.md:144-155]().
*   **Consistent Return Shapes**: Tools should return structured data (JSON) that the model can parse, or clear text summaries for long outputs [README.md:144-165]().
*   **Annotation Hints**: Tools should be decorated with metadata like `readOnlyHint`, `destructiveHint`, `idempotentHint`, and `openWorldHint` to inform the harness and agent about the nature of the action [README.md:520-530]().

### Parallel Tool Calling
Modern models support parallel tool calling, allowing an agent to execute multiple independent actions (e.g., fetching three different files) in a single turn. The harness must handle the asynchronous execution and aggregation of these results [README.md:144-165]().

**Sources:** [README.md:70-71](), [README.md:144-165](), [README.md:520-530]()

## Model Context Protocol (MCP)

The Model Context Protocol (MCP) is the industry standard for connecting AI agents to data sources and tools. It replaces bespoke integrations with a universal interface, allowing a single "MCP Server" to serve tools to any "MCP Client" (like Claude Desktop or a custom harness).

### MCP Architecture
The protocol defines a clear separation between the host application and the external resources [README.md:175-188]().

| Component | Role |
| :--- | :--- |
| **MCP Host** | The agent environment (e.g., a CLI or IDE) that initiates the connection. |
| **MCP Client** | The component within the host that communicates with servers. |
| **MCP Server** | A standalone process that exposes `Tools`, `Resources`, and `Prompts`. |
| **Transport** | The communication layer (usually `Stdio` or `HTTP/SSE`). |

**Sources:** [README.md:175-188]()

## Inter-Agent & Frontend Protocols

As harnesses evolve from single-agent loops to multi-agent systems and interactive UIs, standardized communication protocols become critical.

### A2A (Agent-to-Agent) Protocol
The A2A protocol governs how agents request assistance from one another. It treats "Sub-agents" as specialized tools. A typical A2A request includes a task definition, a context bundle (relevant files or state), and constraints like timeouts or token limits [README.md:167-173]().

### AG-UI (Agent-to-Frontend)
AG-UI is a protocol for streaming agent thoughts and tool outputs directly to a frontend. It allows users to see the "Thought/Action/Observation" cycle in real-time, improving transparency and trust [README.md:200-210]().

### Structured Output Libraries
To ensure models adhere to tool schemas, harnesses use structured output libraries:
*   **Instructor**: Uses Pydantic to map LLM outputs to Python objects [README.md:200-205]().
*   **Outlines**: Uses finite-state machine (FSM) based regex/JSON schema prompting to guarantee valid syntax at the token-generation level [README.md:200-205]().

**Sources:** [README.md:167-173](), [README.md:200-210]()

## Skill Bundles & SKILL.md

A "Skill" is a high-level capability composed of multiple atomic tools. Skills are documented in `SKILL.md` manifests, which serve as the discovery mechanism for agents [README.md:67-67]().

### Skill Manifest Structure
A `SKILL.md` file typically includes:
1.  **Capability Name**: What the skill does.
2.  **Tool Dependencies**: The underlying atomic tools required.
3.  **Usage Examples**: "Few-shot" prompts showing how to combine tools.
4.  **Verification Logic**: How the agent can verify the skill was successful.

### Data Flow: Natural Language to Code Execution

The following diagram illustrates how a natural language request is transformed into a code execution via the tool harness, using standard MCP and Structured Output components.

**Tool Execution Pipeline**
```mermaid
graph TD
    User["User Request"] -- "Natural Language" --> Agent["Agent Loop"]
    Agent -- "Thought" --> Planner["Planner (PLAN.md)"]
    Planner -- "Tool Call Request" --> SchemaValidator["Schema Validator (Instructor/Outlines)"]
    
    subgraph "Harness Space"
        SchemaValidator -- "Validated JSON" --> ToolRegistry["ToolRegistry"]
        ToolRegistry -- "Invoke" --> MCPServer["MCP Server"]
        MCPServer -- "Execute" --> LocalCode["Local Code/API"]
    end
    
    LocalCode -- "Raw Result" --> MCPFormatter["MCP Formatter"]
    MCPFormatter -- "Observation" --> Agent
    Agent -- "Response" --> User
```
**Sources:** [README.md:26-29](), [README.md:175-180](), [README.md:200-205]()

## Implementation Mapping

This diagram bridges the conceptual "Skills" with the technical implementation found in harness architectures.

**Skill Implementation Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Manifest["SKILL.md Manifest"]
        SystemPrompt["System Prompt"]
    end

    subgraph "Code Entity Space"
        Manifest -.-> |"Defines"| ToolClass["BaseTool / ToolDefinition"]
        SystemPrompt -.-> |"References"| Registry["ToolRegistry.list_tools()"]
        
        ToolClass --> |"Uses"| PydanticModel["Pydantic / Instructor Model"]
        PydanticModel --> |"Enforces"| JSONSchema["JSON Schema"]
        
        Registry --> |"Dispatches to"| MCPTransport["StdioMCPTransport / HttpMCPTransport"]
    end
```
**Sources:** [README.md:144-150](), [README.md:175-185](), [README.md:465-475]()

## Tool Design Summary Table

| Feature | Best Practice | Rationale |
| :--- | :--- | :--- |
| **Parameters** | Use specific types (Enum, Int) over generic Strings. | Reduces ambiguity and validation errors. |
| **Descriptions** | Describe the *side effects*, not just the return value. | Helps the agent understand the "Cost" of an action. |
| **Sandboxing** | Tag tools with `destructiveHint` or `readOnlyHint`. | Enables the harness to apply security policies automatically. |
| **Idempotency** | Prefer idempotent tools (e.g., `write_file` vs `append_line`). | Makes the agent loop more resilient to retries. |

**Sources:** [README.md:70-71](), [README.md:144-155](), [README.md:520-530]()

---

# Page: Memory & State Management

# Memory & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Memory and state management in harness engineering is the discipline of maintaining continuity across long-horizon tasks and multi-session interactions. Unlike simple chat history, a robust harness treats memory as a structured, multi-tier system that balances immediate accessibility with long-term archival persistence. This system ensures that an agent can "hibernate" between tasks and "wake" with full situational awareness of its progress, past decisions, and established facts.

### Three-Tier Memory Model

The harness implements a tiered architecture to manage the trade-off between token costs and information density. This model mirrors human cognitive functions and is a core primitive of harness design [README.md:42-42]().

1.  **Core Memory (Hot):** The immediate context window containing the current `PLAN.md`, `IMPLEMENT.md`, and the most recent message exchange. This is high-frequency, high-cost storage used for active reasoning [README.md:67-67]().
2.  **Recall Memory (Warm):** Short-to-medium term storage managed via session event logs or local caches. It contains recent tool outputs and transient state that hasn't yet been summarized into permanent artifacts [README.md:75-76]().
3.  **Archival Memory (Cold):** Long-term, high-latency storage for historical session logs, completed project documentation, and global knowledge bases. This is typically accessed via RAG or specific memory MCP servers [README.md:1042-1042]().

**Table: Memory Tier Characteristics**

| Tier | Persistence | Primary Artifacts | Access Mechanism |
| :--- | :--- | :--- | :--- |
| **Core** | Volatile/Session | `PLAN.md`, `IMPLEMENT.md` | Direct Context Injection |
| **Recall** | Session-Durable | Session Event Logs, Tool Traces | Buffer Compaction / Windowing |
| **Archival** | Permanent | Hash-addressed Fact Tuples | MCP / Vector Retrieval |

Sources: [README.md:42-42](), [README.md:67-67](), [README.md:75-76](), [README.md:1042-1042]()

### Knowledge Objects & Fact Tuples

To prevent "context rot" and hallucination, state is increasingly managed as **Knowledge Objects**. These are hash-addressed fact tuples that represent atomic units of verified information. Instead of storing raw chat logs, the harness extracts these tuples to build a structured graph of the agent's environment [README.md:75-76]().

*   **Implementation:** Facts are stored as structured JSON or YAML objects to ensure machine readability.
*   **Verification:** Each tuple is often associated with a "source of truth," such as a specific tool output hash or git commit.
*   **Deduplication:** Hash-addressing ensures that redundant information does not consume additional context space during retrieval [README.md:1042-1042]().

Sources: [README.md:75-76](), [README.md:1042-1042]()

### Cross-Session Persistence

A critical requirement for long-running application development is the ability to maintain state across restarts, allowing for "sustained, multi-session development tasks" [README.md:69-69]().

#### 1. Session Event Logs
Every action, observation, and internal thought is recorded in a durable log. This log serves as the "black box" recorder for the agent loop. When a session resumes, the harness uses a compaction pipeline to summarize the log into a "state of the union" prompt rather than re-injecting the entire log [README.md:1038-1038]().

#### 2. Hibernate-and-Wake Checkpointing
The harness supports a checkpoint system where the entire state of the agent is serialized. 
*   **Hibernate:** The agent updates `PLAN.md` with its current milestone status and saves a snapshot of its working directory [README.md:67-67]().
*   **Wake:** The harness reads the `AGENTS.md` (instructions) and `PLAN.md` (state) to reconstruct the agent's mental model [README.md:1048-1048]().

**Diagram: State Transition and Persistence Flow**

```mermaid
graph TD
    subgraph "Session_N_Active"
        [AgentLoop] -->|Write| [EventLog]
        [AgentLoop] -->|Update| [PLAN_md]
        [AgentLoop] -->|Update| [IMPLEMENT_md]
    end

    [EventLog] -->|Archive| [ArchivalMemory]
    [PLAN_md] -->|Checkpoint| [FileSystem]
    [IMPLEMENT_md] -->|Checkpoint| [FileSystem]

    subgraph "Session_N_plus_1_Wake"
        [FileSystem] -->|Read| [Harness_Loader]
        [ArchivalMemory] -->|Query| [Harness_Loader]
        [Harness_Loader] -->|Reconstruct| [CoreMemory]
        [CoreMemory] -->|Initialize| [New_AgentLoop]
    end
```

Sources: [README.md:67-67](), [README.md:69-69](), [README.md:1038-1038](), [README.md:1048-1048]()

### Memory MCP Servers

The Model Context Protocol (MCP) provides a standardized interface for agents to interact with external memory systems [README.md:40-42](). This allows for "hot vs. cold memory" management where the agent explicitly chooses what to store or retrieve.

*   **Standardization:** MCP allows an agent to move between different harness implementations while maintaining access to its archival memory [README.md:1042-1042]().
*   **Searchability:** Memory servers often implement advanced search (BM25 or Vector) that the agent can invoke as a tool call.

**Diagram: Memory Tooling Interface**

```mermaid
sequenceDiagram
    participant Agent as "Agent (LLM)"
    participant Loop as "AgentLoop"
    participant MCP as "Memory_MCP_Server"
    participant DB as "SQLite_Knowledge_Base"

    Agent->>Loop: call_tool("remember_fact", {fact: "API key is in .env"})
    Loop->>MCP: POST /tools/remember_fact
    MCP->>DB: INSERT INTO "facts" ("content", "hash")
    DB-->>MCP: OK (hash: "0x8a2f")
    MCP-->>Loop: Success: "Fact stored"
    Loop-->>Agent: Observation: "Fact remembered."
```

Sources: [README.md:40-42](), [README.md:1042-1042]()

### Implementation in the Harness

The harness manages state by coordinating between the filesystem and the model's context window using specific file-based artifacts.

*   `AGENTS.md`: Defines the **Static State** (permissions, goals, and identity) [templates/AGENTS.md:1-50]().
*   `PLAN.md`: Defines the **Dynamic State** (milestones, current task, and progress) [templates/PLAN.md:1-30]().
*   `IMPLEMENT.md`: Defines the **Historical State** (append-only log of decisions and rationale) [templates/IMPLEMENT.md:1-25]().

**State Management Logic Flow**

```mermaid
graph LR
    node_A["Context_Manager"]
    node_B["FileSystem_Watcher"]
    node_C["PLAN_md"]
    node_D["IMPLEMENT_md"]
    node_E["Token_Compactor"]
    node_F["LLM_Prompt"]

    node_B -->|Sync| node_C
    node_B -->|Sync| node_D
    node_C --> node_A
    node_D --> node_A
    node_A --> node_E
    node_E -->|Trimmed_State| node_F
```

Sources: [README.md:37-38](), [README.md:42-43](), [README.md:67-67](), [templates/AGENTS.md:1-50](), [templates/PLAN.md:1-30](), [templates/IMPLEMENT.md:1-25]()

---

# Page: Permissions, Sandboxing & Security

# Permissions, Sandboxing & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [templates/AGENTS.md](templates/AGENTS.md)

</details>



This page details the security architecture of an AI agent harness. It focuses on the **principle of least privilege**, the technical implementation of **isolated execution environments** (sandboxes), and the **authorization frameworks** required to mitigate risks like OWASP LLM06 (Excessive Agency). In harness engineering, security is not just a wrapper but a core primitive that determines which tools an agent can access and how those tools are constrained during execution.

## 1. Permission Tiers & Authorization

A robust harness moves "beyond permission prompts" by implementing structured authorization systems rather than relying on natural language instructions in a system prompt [README.md:71-71](). Permissions are categorized into three distinct tiers to manage the "lethal trifecta" of tool combinations (e.g., combining `read_file`, `write_file`, and `execute_command` without oversight).

### The Three-Tier Model
The standard harness configuration, as defined in `templates/AGENTS.md`, utilizes a strict classification for all registered tools [templates/AGENTS.md:45-63]():

| Tier | Description | Requirement |
| :--- | :--- | :--- |
| **Allowed** | Read-only or idempotent operations with no side effects (e.g., `src/` reads, test runs). | No human intervention required. |
| **Restricted** | Operations that modify critical config, delete data, or push code. | Requires explicit Human-in-the-Loop (HITL) approval. |
| **Not-Allowed** | High-risk operations (e.g., CI/CD modification, new dependencies). | Blocked at the harness level. |

### Tool Annotation Hints
To assist the orchestrator in enforcing these tiers, tools should be decorated with metadata hints. These hints allow the harness to dynamically adjust the UI or security posture based on the tool being called:
*   `readOnlyHint`: Indicates the tool does not modify any state.
*   `destructiveHint`: Triggers a mandatory confirmation dialog in the `AG-UI` or terminal.
*   `idempotentHint`: Signals that the harness can safely retry the tool on network failure.
*   `openWorldHint`: Warns the harness that the tool may access external, untrusted data (increasing injection risk).

**Sources:** [README.md:41-41](), [README.md:53-53](), [templates/AGENTS.md:45-63]()

---

## 2. Sandbox Isolation & Runtimes

The sandbox is the physical or virtual boundary where an agent's actions are executed. It provides the "isolation + verification" layer of the harness [README.md:76-76]().

### MicroVMs and Container Runtimes
Harnesses typically leverage one of the following technologies for isolation:
*   **MicroVMs (E2B / Firecracker):** Provides hardware-level isolation with sub-second boot times. Ideal for executing untrusted code generated by the LLM.
*   **Container Runtimes (Daytona / Kubernetes):** Used for persistent development environments where agents need a full OS stack but must be restricted from the host network.

### Data Flow: Secure Tool Execution
The following diagram illustrates how a harness intercepts a tool call and validates it against the permission system before execution in a sandbox.

**Title: Tool Execution & Permission Validation Flow**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Agent Loop)"
    participant H as "Harness (AgentMiddleware)"
    participant P as "Permission Manager"
    participant S as "Sandbox (MicroVM/E2B)"

    LLM->>H: "call_tool(name='rm_rf', args={'path': '/'})"
    H->>P: "check_permission('rm_rf')"
    Note over P: "Consults AGENTS.md tiers"
    P-->>H: "Status: Restricted (destructiveHint)"
    H->>H: "Trigger HITL Approval"
    Note over H: "Wait for Human"
    H->>S: "execute_in_sandbox('rm -rf /')"
    S-->>H: "Error: Permission Denied (Scoped FS)"
    H-->>LLM: "Observation: Command failed (Sandbox Constraint)"
```
**Sources:** [README.md:36-43](), [README.md:76-76](), [templates/AGENTS.md:55-58]()

---

## 3. Mitigating Excessive Agency (OWASP LLM06)

Excessive Agency occurs when an agent has more permissions than necessary or can chain tools in ways the designer did not intend. This is often exacerbated by **Prompt Injection**, where untrusted input manipulates the agent into using its tools maliciously.

### Defense-in-Depth Strategies
1.  **Scoped Filesystem Access:** Agents should be restricted to specific project directories like `src/` and `tests/` [templates/AGENTS.md:50-51]().
2.  **Network Egress Filtering:** Restrict the agent's ability to call external APIs unless explicitly required for the task.
3.  **The Lethal Trifecta Check:** The harness should flag or block the simultaneous registration of tools that allow for full system takeover (e.g., `bash_execute` + `internet_request` + `file_write`).
4.  **Deterministic Constraints:** Use linters and structural tests as "architectural constraints" that run automatically after an agent modifies code, preventing the agent from introducing security vulnerabilities [README.md:75-75]().

### Mapping Security Controls to Code Entities
This diagram maps the conceptual security requirements to the specific artifacts and mechanisms used in the `awesome-harness-engineering` repository.

**Title: Security Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Security Policy"]
        B["Risk Mitigation"]
    end

    subgraph "Code Entity Space"
        A --> C["templates/AGENTS.md"]
        C --> D["Tool permissions section"]
        
        B --> E["Verification gates section"]
        E --> F["linter_command"]
        E --> G["test_command"]
        
        D --> H["AgentMiddleware"]
        F --> H
        G --> H
        
        H --> I["Sandbox Runtime (E2B/Firecracker)"]
        H --> J["HITL Approval Loop"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [README.md:75-75](), [templates/AGENTS.md:45-78]()

---

## 4. Verification & Hardened Tool Design

Security in the harness is reinforced by how tools are designed and verified.

*   **Minimal Schemas:** Tools should have minimal schemas to reduce the attack surface for injection [README.md:70-70]().
*   **Error Surface Management:** Error messages must be designed to guide the agent safely. Instead of leaking system internals, they should provide instructions on how to correct the tool call [README.md:70-70]().
*   **Verification Gates:** Before marking a task complete, the agent must verify its work through deterministic commands (tests, linters) to ensure no security regressions were introduced [templates/AGENTS.md:69-78]().

### Security Checklist for Harnesses
Before deploying a harness, the following items derived from repository conventions must be validated:
*   [ ] Agent runs with minimum permissions (Least Privilege) [templates/AGENTS.md:45-49]().
*   [ ] Destructive operations require explicit confirmation [templates/AGENTS.md:55-58]().
*   [ ] Agent is restricted to specific file paths [templates/AGENTS.md:50-51]().
*   [ ] Verification gates are defined and mandatory [templates/AGENTS.md:69-78]().

**Sources:** [README.md:70-70](), [templates/AGENTS.md:45-81]()

---

# Page: Verification, Evals & Observability

# Verification, Evals & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [templates/HARNESS_CHECKLIST.md](templates/HARNESS_CHECKLIST.md)

</details>



Verification, Evals, and Observability form the "control loop" of harness engineering. While traditional software relies on deterministic testing, AI agents require a hybrid approach that combines deterministic controls (linters, unit tests) with inferential controls (LLM-as-judge, behavioral evals). This page covers the design of verification loops, evaluation harnesses, CI integration, and the observability infrastructure required to trace agent reasoning and human-in-the-loop (HITL) interactions.

## Verification Loops & CI Integration

Verification loops are the mechanisms that allow an agent to self-correct and validate its work against objective criteria. In a robust harness, verification is not just a final step but a continuous process integrated into the agent's task lifecycle [README.md:44-44]().

### Deterministic vs. Inferential Controls

A high-performance harness distinguishes between two types of verification:
1.  **Deterministic Controls:** Traditional software gates like linters, compilers, and unit tests. These provide binary (pass/fail) feedback that agents can easily interpret [README.md:75-75]().
2.  **Inferential Controls:** Using models to evaluate outputs where "correctness" is subjective or structural (e.g., "does this documentation match the code?"). This often involves "LLM-as-judge" patterns or behavioral evals [README.md:54-54](), [README.md:1200-1205]().

### CI Integration Gates

Verification must be enforced through automated gates. The `templates/HARNESS_CHECKLIST.md` specifies that verification commands must be defined and executable by the agent itself [templates/HARNESS_CHECKLIST.md:11-11](), [templates/HARNESS_CHECKLIST.md:46-47]().

| Gate Type | Implementation | Agent Action |
| :--- | :--- | :--- |
| **Pre-Task** | `PLAN.md` Review | Agent validates plan against `AGENTS.md` constraints [templates/HARNESS_CHECKLIST.md:31-33](). |
| **In-Loop** | Milestone Verification | Agent runs specific commands after each milestone [templates/HARNESS_CHECKLIST.md:32-32](). |
| **Post-Task** | Automated Test Suite | Agent runs `npm test`, `pytest`, etc., before marking task complete [templates/HARNESS_CHECKLIST.md:45-48](). |

**Sources:** [README.md:44-44](), [README.md:75-75](), [templates/HARNESS_CHECKLIST.md:11-48]()

## Eval Harness Design

Evaluation for agents differs from standard LLM benchmarks because it measures **trajectory** (the sequence of tool calls and decisions) rather than just the final completion [README.md:72-73]().

### The Eval Pipeline
The codebase references several frameworks for building these pipelines, such as **AgentBench**, **GAIA**, and **SWE-bench** [README.md:1190-1200](). A production eval harness typically follows this flow:

1.  **Scenario Injection:** Seeding the environment with specific state (files, DB records).
2.  **Trajectory Recording:** Capturing every `Thought`, `Action`, and `Observation` in the agent loop.
3.  **Grading:** Applying a mix of unit tests (did the file change?) and model-based grading (was the tone appropriate?).

### Verification & CI Data Flow
The following diagram illustrates how verification gates bridge the gap between natural language requirements and code execution.

**Verification Flow: Requirement to Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AGENTS.md (Verification Gates)"] -- "Defines" --> B["PLAN.md (Milestones)"]
    end

    subgraph "Code Entity Space"
        B -- "Executes" --> C["Agent Loop (Action)"]
        C -- "Calls" --> D["Verification Command (e.g., 'pytest')"]
        D -- "Returns" --> E["Observation (Stdout/Stderr)"]
        E -- "Feeds back to" --> C
    end

    subgraph "Gate Logic"
        C -- "Success" --> F["Update IMPLEMENT.md"]
        C -- "Failure" --> G["Retry/Refine Thought"]
    end
```
**Sources:** [README.md:72-73](), [README.md:1190-1205](), [templates/HARNESS_CHECKLIST.md:31-35]()

## Observability & Tracing

Observability in agent harnesses moves beyond simple logging to **trace-based debugging**. Because agents are non-deterministic, developers need to see the "why" behind a decision [README.md:45-45]().

### Key Observability Components
*   **Traces:** Full execution paths using OpenTelemetry or specialized agent tracers (e.g., **LangSmith**, **Arize Phoenix**) [README.md:1210-1220]().
*   **Decision Logs:** Capturing the internal "Thought" process of the agent. This is often stored in `IMPLEMENT.md` for long-running tasks [templates/IMPLEMENT.md:1-10]().
*   **Cost & Latency Tracking:** Monitoring token usage per tool call to identify "looping" behavior where an agent gets stuck.

### Human-in-the-Loop (HITL) Patterns

HITL is a critical observability and control primitive. Instead of full autonomy, the harness provides "hooks" for human intervention [README.md:47-47]().

*   **Hook System:** Intercepting specific tool calls (e.g., `destructiveHint` tools) for manual approval [README.md:1350-1360]().
*   **Step Functions:** Pausing execution after each step in a plan to allow a human to inspect the state.
*   **MCP Elicitation:** Using the Model Context Protocol to prompt the user for missing information or credentials during execution [README.md:1370-1380]().

**Sources:** [README.md:45-47](), [README.md:1210-1220](), [README.md:1350-1380](), [templates/IMPLEMENT.md:1-10]()

## Debugging & Developer Experience (DX)

The developer experience for harness engineering focuses on reducing the "inner loop" time for testing agent behavior [README.md:46-46]().

### Tooling & Patterns
*   **Time-Travel Debugging:** The ability to "rewind" an agent's state to a specific message in the history and re-run with a different prompt or tool definition [README.md:1250-1260]().
*   **Shadow Mode:** Running a new version of a harness in parallel with a production version to compare trajectories without affecting the environment.
*   **Harness Review Checklist:** A manual gate (`templates/HARNESS_CHECKLIST.md`) used to ensure tool schemas are minimal and error messages are instructive before deployment [templates/HARNESS_CHECKLIST.md:14-20]().

### Agent Trajectory Tracing
This diagram maps the conceptual "Reasoning Trace" to the specific files and logs where that data is persisted.

**Tracing: Reasoning to Persistence**
```mermaid
graph LR
    subgraph "Agent Reasoning"
        T["Thought Process"] 
        A["Tool Action"]
        O["Observation"]
    end

    subgraph "Persistence Entities"
        T --> I["IMPLEMENT.md (Decision Rationale)"]
        A --> L["Agent Trace Log (JSON/OTLP)"]
        O --> L
        I --> S["Session Event Log"]
    end

    subgraph "DX Tooling"
        L --> D["Trace Viewer (e.g. Phoenix)"]
        S --> R["Time-Travel Debugger"]
    end
```

**Sources:** [README.md:46-46](), [README.md:1250-1260](), [templates/HARNESS_CHECKLIST.md:14-20](), [templates/IMPLEMENT.md:1-10]()

---

# Page: Templates & Reusable Artifacts

# Templates & Reusable Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/AGENTS.md](templates/AGENTS.md)
- [templates/HARNESS_CHECKLIST.md](templates/HARNESS_CHECKLIST.md)
- [templates/IMPLEMENT.md](templates/IMPLEMENT.md)
- [templates/PLAN.md](templates/PLAN.md)

</details>



This page provides an overview of the `templates/` directory, which contains production-validated harness artifacts designed to be copied and adapted for any AI-assisted project. These templates serve as the "scaffolding" that governs agent behavior, planning, and verification, ensuring that AI agents operate within safe, predictable, and verifiable boundaries.

The templates provided here represent a standardized way to implement the "harness not the model" philosophy. By using these structured artifacts, developers can reduce the variance in agent performance and create a clear audit trail of AI-driven changes.

### Template Ecosystem Overview

The following diagram illustrates how these artifacts interact within an active development session to bridge the gap between human requirements and agent execution.

**Harness Artifact Interaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Human Intent)"
        A["Project Requirements"]
        B["HARNESS_CHECKLIST.md"]
    end

    subgraph "Code Entity Space (Agent Execution)"
        C["templates/AGENTS.md"]
        D["templates/PLAN.md"]
        E["templates/IMPLEMENT.md"]
        F["Verification Gates"]
    end

    A -->|"Governed by"| C
    B -->|"Validates"| C
    C -->|"Initializes"| D
    D -->|"Tracks progress in"| E
    E -->|"Triggers"| F
    F -->|"Updates status in"| D
    
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [templates/AGENTS.md:1-5](), [templates/PLAN.md:1-5](), [templates/IMPLEMENT.md:1-5](), [templates/HARNESS_CHECKLIST.md:1-5]()

---

## AGENTS.md Template

The `templates/AGENTS.md` file is the mandatory entry point for any AI agent interacting with a repository. It serves as the "System Prompt" for the local environment, providing the agent with the necessary context to understand the codebase structure, coding conventions, and operational boundaries [templates/AGENTS.md:1-4]().

Key features include:
- **Project Context:** Explicitly defines the tech stack, repository layout, and naming conventions [templates/AGENTS.md:6-28]().
- **Operational Boundaries:** Uses a three-tier permission model (`Allowed`, `Restricted`, `Not allowed`) to prevent unauthorized actions like modifying CI/CD pipelines or running destructive commands [templates/AGENTS.md:45-63]().
- **Verification Gates:** Defines specific commands (e.g., tests and linters) the agent must run before marking a task as complete [templates/AGENTS.md:69-77]().
- **Escalation Protocol:** Instructs the agent to stop and describe blockers clearly rather than making assumptions when encountering scope limits [templates/AGENTS.md:78-81]().

For details, see [AGENTS.md Template](#3.1).

---

## PLAN.md & IMPLEMENT.md Templates

For non-trivial tasks, the harness uses a dual-file system to manage long-horizon planning and execution logging. This separation of concerns ensures that the high-level strategy remains visible while the granular execution details are recorded for debugging and audit purposes.

- **PLAN.md:** A living artifact that defines the high-level approach, milestones, and verification gates. It includes scope boundaries and risk assessments [templates/PLAN.md:1-43]().
- **IMPLEMENT.md:** An append-only execution log that captures the "why" behind specific implementation decisions, deviations from the original plan, and a log of resolved/unresolved questions [templates/IMPLEMENT.md:1-53]().

The relationship between these files allows agents to maintain state across multiple sessions or handoffs between different model instances by referencing the `Notes` log in the plan and the timestamped entries in the implementation log [templates/PLAN.md:44-48](), [templates/IMPLEMENT.md:12-31]().

For details, see [PLAN.md & IMPLEMENT.md Templates](#3.2).

---

## Harness Review Checklist

The `templates/HARNESS_CHECKLIST.md` is a quality assurance tool used before deploying a harness to production. It ensures that the scaffolding surrounding the agent is robust and follows the principles of least privilege and clear communication [templates/HARNESS_CHECKLIST.md:1-5]().

The checklist covers six critical domains:
1. **Agent Instructions:** Ensuring `AGENTS.md` has explicit permissions and correct commands [templates/HARNESS_CHECKLIST.md:6-13]().
2. **Tool Design:** Validating that tools have minimal schemas and tell the agent what to do next via error messages [templates/HARNESS_CHECKLIST.md:14-21]().
3. **Context Delivery:** Confirming that context is scoped to the task and uses compaction strategies for multi-session work [templates/HARNESS_CHECKLIST.md:22-28]().
4. **Planning Artifacts:** Verifying that `PLAN.md` milestones have explicit verification commands [templates/HARNESS_CHECKLIST.md:29-35]().
5. **Permissions & Sandbox:** Checking for minimum permissions and scoped file system access [templates/HARNESS_CHECKLIST.md:36-42]().
6. **Verification Loop:** Ensuring verification runs automatically on task completion [templates/HARNESS_CHECKLIST.md:43-49]().

**Lifecycle Management**
A unique feature of this checklist is the "When to remove" table, which forces developers to document the specific model capability improvements that would make a particular harness component unnecessary [templates/HARNESS_CHECKLIST.md:50-58]().

For details, see [Harness Review Checklist](#3.3).

---

## Template Lifecycle Mapping

The following diagram maps the lifecycle of these templates from project initialization through task completion, highlighting the transition from setup to verification.

**Artifact Lifecycle Diagram**
```mermaid
stateDiagram-v2
    [*] --> "Setup Phase"
    "Setup Phase" --> "templates/AGENTS.md" : "Define Boundaries"
    
    state "Execution Phase" as EP {
        direction LR
        "templates/PLAN.md" --> "templates/IMPLEMENT.md" : "Execute Step"
        "templates/IMPLEMENT.md" --> "Verification Gates" : "Verify Output"
        "Verification Gates" --> "templates/PLAN.md" : "Mark Milestone"
    }
    
    "Setup Phase" --> EP : "Task Start"
    EP --> "templates/HARNESS_CHECKLIST.md" : "Pre-Ship Review"
    "templates/HARNESS_CHECKLIST.md" --> [*] : "Task Complete"
```
Sources: [templates/AGENTS.md:69-77](), [templates/PLAN.md:18-26](), [templates/IMPLEMENT.md:12-31](), [templates/HARNESS_CHECKLIST.md:3-5]()

---

# Page: AGENTS.md Template

# AGENTS.md Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [templates/AGENTS.md](templates/AGENTS.md)

</details>



The `templates/AGENTS.md` file serves as the mandatory entrypoint and "contract" for AI agents contributing to a repository. In the context of harness engineering, this file acts as a static context provider that defines the operational boundaries, technical conventions, and verification requirements for an autonomous or semi-autonomous agent. It is designed to be placed at the root of a project to ensure that agents read it immediately upon initialization.

## Role and Implementation

In this repository, the `AGENTS.md` template is a reference implementation of a project-level instruction set [templates/AGENTS.md:1-5](). It bridges the gap between natural language requirements and the technical execution environment by providing explicit tool permissions and verification gates.

### Agent Task Lifecycle

The `AGENTS.md` template governs the lifecycle of a task through three distinct phases:

1.  **Initialization**: The agent reads the project overview and repository structure to build a mental map of the codebase [templates/AGENTS.md:6-17]().
2.  **Execution**: The agent operates within defined conventions (naming, style, testing) and respects the three-tier permission model [templates/AGENTS.md:19-64]().
3.  **Verification**: Before completion, the agent must clear specific "gates" (linting, testing, scope checks) [templates/AGENTS.md:69-77]().

### Data Flow: Agent Context Initialization

The following diagram illustrates how an agent consumes the `AGENTS.md` file to configure its internal state and tool-calling logic.

**Figure 1: Agent Context Injection Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AGENTS.md File"]
        B["Project Overview"]
        C["Conventions"]
        D["Escalation Protocol"]
    end

    subgraph "Code Entity Space (Agent Runtime)"
        E["AgentSystemPrompt"]
        F["ToolCallValidator"]
        G["VerificationGateRunner"]
    end

    A -->|"Parsed into"| E
    B -->|"Hydrates"| E
    C -->|"Informs"| G
    D -->|"Defines"| F

    subgraph "Permissions Model"
        H["Allowed"]
        I["Restricted"]
        J["Not Allowed"]
    end

    A --> H
    A --> I
    A --> J
    H --> F
    I --> F
    J --> F
```
Sources: [templates/AGENTS.md:1-81]()

## Template Sections

The template is organized into several key functional blocks:

### 1. Project Overview & Structure
This section provides the "High-Level Context." It includes a concise description of the tech stack and a directory map [templates/AGENTS.md:6-17](). This prevents the agent from wasting tokens exploring directories that are irrelevant to its task.

### 2. Conventions
Defined as the "Operational Rules," this section covers:
*   **Code Style**: Linters and formatters [templates/AGENTS.md:21-23]().
*   **Naming**: Patterns for files and functions [templates/AGENTS.md:25-27]().
*   **Testing**: Specific CLI commands for running test suites [templates/AGENTS.md:29-39]().
*   **Commits**: Branching and PR strategies [templates/AGENTS.md:41-43]().

### 3. Three-Tier Permission Model
This is the core security and safety component of the harness. It categorizes actions into three levels of agency:

| Tier | Definition | Example from Template |
| :--- | :--- | :--- |
| **Allowed** | Full autonomy within these bounds. | Edit files under `src/` [templates/AGENTS.md:50-54]() |
| **Restricted** | Requires Human-in-the-loop (HITL) approval. | Modifying critical config [templates/AGENTS.md:55-59]() |
| **Not Allowed** | Hard boundary; agent must not attempt. | Installing new dependencies [templates/AGENTS.md:60-63]() |

### 4. Verification Gates
These are deterministic checks that must be satisfied before an agent can signal task completion [templates/AGENTS.md:69-77](). This ensures that the agent's output is not just syntactically correct, but functionally valid within the project's existing CI standards.

### 5. Escalation Protocol
The protocol defines the "Stop Condition." If an agent encounters a blocker or a decision that falls outside its `Allowed` scope, it must halt and describe the issue rather than hallucinating a solution or making unauthorized changes [templates/AGENTS.md:78-81]().

## Customization for New Projects

To adapt `templates/AGENTS.md` for a specific project:
1.  **Define the Tech Stack**: Update the "Project overview" with specific languages and frameworks [templates/AGENTS.md:8]().
2.  **Map the Directory**: Ensure the "Repository structure" matches the actual tree layout [templates/AGENTS.md:12-17]().
3.  **Specify Commands**: Replace `<command>` placeholders with actual shell commands (e.g., `npm test`, `pytest`, `ruff check`) [templates/AGENTS.md:33-39, 73-74]().
4.  **Set Boundaries**: Explicitly list critical files (e.g., `package-lock.json`, `.env.example`) in the `Restricted` or `Not allowed` sections [templates/AGENTS.md:55-63]().

**Figure 2: Mapping Natural Language Permissions to Code Operations**
```mermaid
graph LR
    subgraph "AGENTS.md Definition"
        P1["'Read and edit files under src/'"]
        P2["'Run test command'"]
        P3["'Modifying critical config'"]
    end

    subgraph "Agent Execution (Tool Calls)"
        T1["edit_file(path='src/app.py')"]
        T2["run_shell(cmd='pytest')"]
        T3["edit_file(path='config/prod.yaml')"]
    end

    subgraph "Action Result"
        R1["Success: Within 'Allowed'"]
        R2["Success: Within 'Allowed'"]
        R3["Halt: Matches 'Restricted' Pattern"]
    end

    P1 -.-> T1
    P2 -.-> T2
    P3 -.-> T3
    T1 --> R1
    T2 --> R2
    T3 --> R3
```
Sources: [templates/AGENTS.md:45-63]()

## Technical Implementation in this Repo

In this repository specifically, the root `AGENTS.md` enforces the "Opinionated Note" convention [AGENTS.md:9-15](). It instructs agents to ensure every resource added to `README.md` includes a 1–2 sentence explanation of its value in harness engineering [AGENTS.md:12-13]().

### Verification Checklist for this Repo
Agents working on this repository are subject to the following gates before a PR is considered valid:
*   URL reachability (verified via `verify_urls.py`) [AGENTS.md:42]().
*   Resource note presence and format [AGENTS.md:12, 43]().
*   Section density limits (~10 entries per section) [AGENTS.md:44]().
*   Markdown rendering verification [AGENTS.md:45]().

Sources:
*   [AGENTS.md:1-46]()
*   [templates/AGENTS.md:1-81]()

---

# Page: PLAN.md & IMPLEMENT.md Templates

# PLAN.md & IMPLEMENT.md Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/IMPLEMENT.md](templates/IMPLEMENT.md)
- [templates/PLAN.md](templates/PLAN.md)

</details>



The `PLAN.md` and `IMPLEMENT.md` files are production-validated harness artifacts designed to facilitate long-horizon task management and multi-session execution for AI agents [README.md:67-67](). These templates serve as the agent's external memory and state tracking system, ensuring that complex tasks can be decomposed, verified, and resumed across session boundaries [README.md:76-76]().

## The Dual-Artifact Strategy

Harness engineering utilizes two distinct files to separate the **intent** of a task from its **execution history**. This separation prevents "context rot" and helps the agent maintain focus on the current objective while preserving a record of past decisions [README.md:76-76]().

| Artifact | Role | Nature | Key Components |
| :--- | :--- | :--- | :--- |
| `PLAN.md` | **Living Blueprint** | Mutable/Stateful | Task, Context, Milestones, Scope, Risks |
| `IMPLEMENT.md` | **Execution Log** | Append-only/Historical | Timestamps, Decision Rationale, Deviations, Q&A |

### Data Flow and Lifecycle

The following diagram illustrates how an agent interacts with these templates during a standard task lifecycle.

**Agent-Artifact Interaction Loop**
```mermaid
graph TD
    subgraph "Planning Phase"
        A["Agent Starts Task"] --> B["Initialize PLAN.md"]
        B --> C["Define Milestones & Verification Gates"]
    end

    subgraph "Execution Phase (Multi-Session)"
        C --> D["Perform Work"]
        D --> E["Update IMPLEMENT.md (Log Entry)"]
        E --> F{"Milestone Reached?"}
        F -- "No" --> D
        F -- "Yes" --> G["Run Verification Gate"]
        G --> H{"Pass?"}
        H -- "No" --> D
        H -- "Yes" --> I["Update PLAN.md (Checkmark)"]
        I --> J{"Task Complete?"}
        J -- "No" --> D
        J -- "Yes" --> K["Final Verification"]
    end

    subgraph "State Recovery"
        L["New Session Start"] --> M["Read PLAN.md (Current State)"]
        M --> N["Read IMPLEMENT.md (Context/History)"]
        N --> D
    end
```
Sources: [templates/PLAN.md:3-4](), [templates/IMPLEMENT.md:3-4](), [README.md:67-67]()

---

## PLAN.md: The Living Task Artifact

`PLAN.md` is the primary control document. It is created at the start of a task and updated continuously as milestones are reached [templates/PLAN.md:3-4]().

### Key Sections

*   **Task & Context**: A concise definition of the goal and the "why" behind it [templates/PLAN.md:6-12]().
*   **Approach**: The high-level technical strategy and trade-offs considered [templates/PLAN.md:14-16]().
*   **Milestones with Verification Gates**: The most critical section. Each milestone must include a specific command or check (e.g., `npm test`, `grep -q ...`) that proves the milestone is complete [templates/PLAN.md:18-25]().
*   **Scope Boundaries**: Explicitly defines what is "In scope" and "Out of scope" to prevent agent hallucinations or scope creep [templates/PLAN.md:27-33]().
*   **Risks & Open Questions**: Identifies assumptions and dependencies that could derail the plan [templates/PLAN.md:35-42]().
*   **Notes**: A running log of significant decisions made during execution to capture "why" something changed in the plan [templates/PLAN.md:44-47]().

Sources: [templates/PLAN.md:1-51]()

---

## IMPLEMENT.md: The Append-Only Execution Log

`IMPLEMENT.md` serves as the agent's journal. Unlike `PLAN.md`, past entries in this file should never be edited; new information is always appended to the top [templates/IMPLEMENT.md:3-4, 30-30]().

### Log Entry Structure

Each entry is timestamped and follows a structured format:
1.  **What happened**: Summary of actions taken [templates/IMPLEMENT.md:16-17]().
2.  **Decision**: Rationale for technical choices, including what was rejected [templates/IMPLEMENT.md:19-20]().
3.  **Deviation from plan**: Documentation of where the execution diverged from the original `PLAN.md` [templates/IMPLEMENT.md:22-23]().
4.  **Next**: The immediate next step to ensure continuity [templates/IMPLEMENT.md:25-26]().

### Deviation and Question Tracking

The file includes summary tables to track ongoing changes:
*   **Deviations Summary**: A table mapping deviations to their reasons and confirming if `PLAN.md` was updated [templates/IMPLEMENT.md:32-39]().
*   **Question Workflow**: Separate tables for "Unresolved" and "Resolved" questions to manage blockers [templates/IMPLEMENT.md:41-53]().

Sources: [templates/IMPLEMENT.md:1-53]()

---

## Integration in the Agent Loop

The harness ensures these files are utilized by making them the "filesystem memory" of the agent [README.md:76-76](). 

**Mapping Concepts to Code Entities**
```mermaid
classDiagram
    class "AgentHarness" {
        +String task_id
        +File AGENTS_md
        +File PLAN_md
        +File IMPLEMENT_md
    }
    class "PlanArtifact" {
        +List milestones
        +List verification_gates
        +update_milestone(id)
    }
    class "ImplementLog" {
        +List log_entries
        +List open_questions
        +append_entry(entry)
    }
    "AgentHarness" --> "PlanArtifact" : "tracks state via templates/PLAN.md"
    "AgentHarness" --> "ImplementLog" : "records history via templates/IMPLEMENT.md"
    "PlanArtifact" ..> "ImplementLog" : "deviations reported to"
```
Sources: [README.md:75-76](), [templates/PLAN.md:1-5](), [templates/IMPLEMENT.md:1-5]()

### Cross-Session Persistence
Because agents often have finite context windows or session timeouts, the `PLAN.md` and `IMPLEMENT.md` files allow a "hibernate-and-wake" pattern [README.md:2.5](). When a new session begins, the agent's first action is to read these files to reconstruct its mental model of the project's current state and historical context [README.md:69-69]().

Sources: [README.md:2.5](), [README.md:67-69](), [templates/PLAN.md:3-4]()

---

# Page: Harness Review Checklist

# Harness Review Checklist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/HARNESS_CHECKLIST.md](templates/HARNESS_CHECKLIST.md)

</details>



The `templates/HARNESS_CHECKLIST.md` file serves as the final quality gate for harness engineering artifacts before they are deployed to production or handed off to an autonomous agent [templates/HARNESS_CHECKLIST.md:1-4](). It ensures that the scaffolding surrounding the model—instructions, tools, context, planning, security, and verification—is robust, secure, and efficient.

## Governance Policy

The checklist enforces a strict "Safety-First" policy for harness deployment:
*   **Failing Items are Blockers:** Any item that cannot be checked off must be remediated before the harness is considered production-ready [templates/HARNESS_CHECKLIST.md:4-4]().
*   **Justification for Skips:** If a specific check is deemed irrelevant for a particular use case, the engineer must provide a written justification for skipping it [templates/HARNESS_CHECKLIST.md:4-4]().
*   **Mandatory Metadata:** Every review must be timestamped and signed by a reviewer to maintain an audit trail [templates/HARNESS_CHECKLIST.md:61-62]().

## Review Sections

The checklist is organized into six technical domains that cover the entire lifecycle of an agentic interaction.

### 1. Agent Instructions (AGENTS.md)
This section validates the `AGENTS.md` file, which serves as the "System Prompt" extension and operational manual for the agent.
*   **Accuracy:** Ensures the project overview and repository structure match the current state of the codebase [templates/HARNESS_CHECKLIST.md:8-9]().
*   **Permissions:** Validates that the three-tier permission model (allowed, restricted, not-allowed) is explicitly defined [templates/HARNESS_CHECKLIST.md:10-10]().
*   **Clarity:** Eliminates ambiguous instructions that could lead to non-deterministic agent behavior [templates/HARNESS_CHECKLIST.md:12-12]().

### 2. Tool Design
Focuses on the interface between the model and the external environment.
*   **Minimalism:** Tool schemas must be minimal, removing optional fields that do not contribute to task completion to save tokens and reduce hallucination surface [templates/HARNESS_CHECKLIST.md:17-17]().
*   **Instructional Errors:** Error messages are treated as instructions, guiding the agent on how to recover rather than just reporting a failure [templates/HARNESS_CHECKLIST.md:18-18]().
*   **Atomicity:** Each tool must perform exactly one conceptual action [templates/HARNESS_CHECKLIST.md:20-20]().

### 3. Context Delivery
Manages the finite context window of the model.
*   **Scoping:** Context must be scoped to the specific task rather than dumping the entire codebase into the prompt [templates/HARNESS_CHECKLIST.md:24-24]().
*   **Externalization:** Long-lived state (plans, decisions, progress) must be stored in files (like `PLAN.md`) rather than remaining in the conversation history [templates/HARNESS_CHECKLIST.md:25-25]().
*   **Security:** Checks for the absence of secrets or credentials in the agent's accessible context [templates/HARNESS_CHECKLIST.md:27-27]().

### 4. Planning Artifacts
Ensures the agent has a roadmap for long-horizon tasks.
*   **Milestones:** Every milestone must have an associated verification command [templates/HARNESS_CHECKLIST.md:32-32]().
*   **Execution Logs:** `IMPLEMENT.md` must be used to capture real-time deviations from the plan [templates/HARNESS_CHECKLIST.md:34-34]().

### 5. Permissions & Sandbox
The security layer of the harness.
*   **Least Privilege:** The agent must run with the minimum permissions required for the task [templates/HARNESS_CHECKLIST.md:38-38]().
*   **Human-in-the-Loop (HITL):** Destructive operations (e.g., deleting files, terminating processes) require explicit confirmation [templates/HARNESS_CHECKLIST.md:39-39]().

### 6. Verification Loop
The "Definition of Done" for the agent.
*   **Self-Correction:** The agent must be able to run the verification commands itself, reducing reliance on human review [templates/HARNESS_CHECKLIST.md:46-46]().
*   **Pre-defined Evals:** Evaluation criteria must be established before the task begins to prevent "moving the goalposts" [templates/HARNESS_CHECKLIST.md:48-48]().

## Harness Component Lifecycle

A unique aspect of the checklist is the "Harness Component Lifecycle" table. This acknowledges the **Co-evolution Principle**: harness components are temporary workarounds for current model limitations [templates/HARNESS_CHECKLIST.md:52-53]().

| Component | Exists because | Can be removed when |
| :--- | :--- | :--- |
| `PLAN.md` | Model loses track of long-term state. | Model context/reasoning handles 100k+ token plans natively. |
| `Tool Schemas` | Model hallucinates parameter types. | Model achieves 100% reliability in structured output. |
| `Verification Loop` | Model cannot guarantee code correctness. | Model achieves near-perfect zero-shot correctness. |

### Logic Flow: Harness Review Process

The following diagram illustrates the workflow of applying the checklist to a harness implementation.

**Harness Review Workflow**
```mermaid
graph TD
    "StartReview"["Start Harness Review"] --> "CheckInstructions"["Review AGENTS.md Instructions"]
    "CheckInstructions" --> "CheckTools"["Review Tool Schemas & Returns"]
    "CheckTools" --> "CheckContext"["Verify Context Scoping & Security"]
    "CheckContext" --> "CheckPlanning"["Validate PLAN.md & IMPLEMENT.md"]
    "CheckPlanning" --> "CheckSecurity"["Verify Sandbox & Permissions"]
    "CheckSecurity" --> "CheckVerification"["Test Verification Loops"]
    
    "CheckVerification" --> "DecisionPoint"{"All Items Passed?"}
    
    "DecisionPoint" -- "No" --> "Blocker"["BLOCKER: Remediate or Justify Skip"]
    "Blocker" --> "CheckInstructions"
    
    "DecisionPoint" -- "Yes" --> "Lifecycle"["Document Lifecycle Table"]
    "Lifecycle" --> "SignOff"["Reviewer Sign-off (YYYY-MM-DD)"]
    "SignOff" --> "Ship"["Harness Ready for Production"]
```
Sources: [templates/HARNESS_CHECKLIST.md:1-63]()

## Data Flow: Checklist to Execution

This diagram shows how the requirements defined in the checklist translate into the runtime behavior of the agent and its environment.

**Checklist to Runtime Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (Checklist)"
        "CL_Permissions"["Tool Permissions: Allowed/Restricted"]
        "CL_Verification"["Verification Gates/Commands"]
        "CL_Context"["Context Scoping Strategy"]
    end

    subgraph "Code Entity Space (Implementation)"
        "AGENTS_MD"["templates/AGENTS.md"]
        "PLAN_MD"["templates/PLAN.md"]
        "SANDBOX"["Sandbox Environment (E2B/Docker)"]
        "AGENT_LOOP"["Agent Execution Loop"]
    end

    "CL_Permissions" -->|"Defines"| "AGENTS_MD"
    "CL_Verification" -->|"Populates"| "PLAN_MD"
    "AGENTS_MD" -->|"Configures"| "SANDBOX"
    "PLAN_MD" -->|"Guides"| "AGENT_LOOP"
    "CL_Context" -->|"Filters"| "AGENT_LOOP"
```
Sources: [templates/HARNESS_CHECKLIST.md:6-12](), [templates/HARNESS_CHECKLIST.md:29-34](), [templates/HARNESS_CHECKLIST.md:36-41]()

## Implementation Details

When implementing the checklist, engineers should focus on the following key mappings:

1.  **Instruction Consistency:** Check [templates/HARNESS_CHECKLIST.md:12-12]() against the `Custom Instructions` or `System Prompt`. If the agent is told to "be concise" but the `AGENTS.md` file asks for "detailed logs," this is a checklist failure.
2.  **Tool Return Shape:** Check [templates/HARNESS_CHECKLIST.md:19-19](). Ensure that if a tool returns `{"status": "success", "data": [...]}` on success, it does not return a raw string like `"Error: File not found"` on failure. It should return `{"status": "error", "message": "File not found"}`.
3.  **Verification Commands:** Check [templates/HARNESS_CHECKLIST.md:11-11]() and [templates/HARNESS_CHECKLIST.md:32-32](). The commands listed in `PLAN.md` must be executable within the `SANDBOX` environment defined in the `AGENTS.md` permissions.

Sources: [templates/HARNESS_CHECKLIST.md:1-63]()

---

# Page: Reference Implementations & Meta-Harnesses

# Reference Implementations & Meta-Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of practical applications, case studies, and advanced optimization techniques in harness engineering. While the **Design Primitives** focus on individual components, this section examines how these components are synthesized into functional systems. It covers the **Reference Implementations** curated in the repository, ranging from educational tutorials to complex production deployments and self-optimizing "Meta-Harnesses."

## Production Case Studies

The repository tracks high-impact deployments where specific harness engineering decisions led to measurable improvements in agent reliability and performance. These case studies serve as the "gold standard" for how scaffolding should be structured to handle real-world complexity.

Key examples include:
*   **Microsoft Azure SRE Agent**: Demonstrates a massive reduction in Mean Time to Mitigate (MTTM) from 40.5 hours to 3 minutes by wrapping the agent in a harness capable of handling over 35,000 incidents. [README.md:141-141]()
*   **Meta REA**: Utilizes a "hibernate-and-wake" pattern to manage multi-day ML pipelines, proving that harness-level state management is critical for long-horizon tasks. [README.md:143-143]()
*   **Confucius Code Agent**: Achieves 59% on SWE-Bench-Pro by utilizing advanced planning and verification harnesses. [README.md:145-145]()
*   **LangChain Terminal Bench**: Showcases how an agent's rank can jump from 30th to the top 5 purely through harness-level optimizations (context delivery and tool refinement) without changing the underlying model. [README.md:144-144]()

For a detailed analysis of the architectural decisions behind these results, see **[Production Case Studies](#4.1)**.

### System-to-Code Mapping: Case Study Artifacts
The following diagram illustrates how high-level case study concepts map to the physical artifacts provided in the `templates/` directory of this repository.

**Case Study Artifact Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["Long-Horizon Planning"] 
        ["Execution Logging"]
        ["Agent Governance"]
        ["Verification Gates"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        E["templates/PLAN.md"]
        F["templates/IMPLEMENT.md"]
        G["templates/AGENTS.md"]
        H["templates/HARNESS_CHECKLIST.md"]
    end

    ["Long-Horizon Planning"] --> E
    ["Execution Logging"] --> F
    ["Agent Governance"] --> G
    ["Verification Gates"] --> H
```
Sources: [README.md:48-55](), [templates/PLAN.md:1-5](), [templates/IMPLEMENT.md:1-3](), [templates/AGENTS.md:1-15]()

---

## Meta-Harnesses & Harness Generators

A **Meta-Harness** represents the next evolution of agent scaffolding: an "outer-loop" optimization system where an agent or a specialized generator autonomously modifies the harness itself based on execution traces. [README.md:131-131]()

Instead of static prompts and tools, Meta-Harnessing involves:
*   **Auto-Synthesis**: Tools like `AutoHarness` that generate runtime constraint harnesses directly from tool schemas. [README.md:134-134]()
*   **Joint Optimization**: The simultaneous tuning of system prompts and tool definitions to find the optimal "interface surface" for the model.
*   **Artifact Generation**: Automated systems that produce the necessary `AGENTS.md` and `PLAN.md` files required for an agent to begin a task. [README.md:135-135]()

For more on autonomous scaffolding and optimization patterns, see **[Meta-Harnesses & Harness Generators](#4.2)**.

### Optimization Loop Logic
This diagram bridges the conceptual "Optimization Loop" to the specific files that govern these behaviors in a meta-harnessing environment.

**Meta-Harness Optimization Loop**
```mermaid
graph LR
    subgraph "ExecutionPhase"
        T["ToolSchema"] --> AH["AutoHarness Logic"]
        AH --> R["RuntimeConstraints"]
    end

    subgraph "OptimizationPhase"
        ET["ExecutionTraces"] --> GA["GeneratorAgent"]
        GA --> P["templates/PLAN.md"]
        GA --> AG["templates/AGENTS.md"]
    end

    R -.-> ET
```
Sources: [README.md:50-50](), [README.md:131-137](), [templates/AGENTS.md:38-50](), [templates/PLAN.md:10-25]()

---

## Reference Implementation Categories

The repository organizes reference implementations into four distinct tiers to assist developers at different stages of the engineering lifecycle:

| Category | Description | Key Resource Examples |
| :--- | :--- | :--- |
| **Tutorials** | Educational content focused on the "Why" and "How" of harness design. | OpenAI's "Unrolling the Codex Agent Loop" [README.md:66-66]() |
| **Demo Harnesses** | Minimal, functional examples showing a specific primitive in action. | Multi-agent topology demos [README.md:140-150]() |
| **Generators** | Tools that automate the creation of harness boilerplate. | `AGENTS.md` generators [README.md:135-135]() |
| **Adjacent Collections** | Curated lists of tools and libraries that complement harness engineering. | MCP server directories [README.md:154-160]() |

Sources: [README.md:48-52](), [README.md:65-76](), [README.md:128-160]()

---

## Related Pages
*   **[Production Case Studies](#4.1)**: Deep dive into the Microsoft, Meta, and LangChain implementations.
*   **[Meta-Harnesses & Harness Generators](#4.2)**: Technical patterns for self-optimizing and auto-generated scaffolding.
*   **[Templates & Reusable Artifacts](#3)**: Access the core files used to build these reference implementations.

---

# Page: Production Case Studies

# Production Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details high-impact production deployments of AI agent harnesses. It analyzes how specific engineering decisions—such as state checkpointing, verification loops, and custom planning artifacts—directly contributed to performance gains in complex, real-world environments.

## Case Study 1: Microsoft Azure SRE Agent
**Impact:** Automated 35,000+ incidents; reduced Mean Time to Mitigate (MTTM) from 40.5 hours to 3 minutes.

The Azure SRE Agent operates within a high-stakes environment where deterministic reliability is paramount. The harness design focuses on a strict separation between diagnostic reasoning and mitigation actions.

### Harness Architecture: Diagnostic Graph
The system uses a "Diagnostic Graph" harness that constrains the agent's navigation through telemetry data. Instead of allowing the agent to query any API, the harness provides a state-machine-like interface where each "Action" must correspond to a verified diagnostic procedure.

| Harness Component | Decision & Implementation |
| :--- | :--- |
| **Verification Loop** | Every mitigation action is preceded by a "Pre-check" tool and followed by a "Post-check" tool to verify state change. |
| **Context Delivery** | The harness injects "Incident Context" (logs, metrics, recent changes) using a template-driven compaction strategy to avoid token overflow. |
| **Permission Model** | Implements a "Safe-by-Default" sandbox where destructive actions require an explicit human-in-the-loop (HITL) token. |

### Azure SRE Data Flow
The following diagram illustrates the transition from an incident trigger (Natural Language/Alert) to the Code Entity space of the harness.

"Azure SRE Incident Mitigation Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Incident_Alert"] --> B["SRE_Agent_Analysis"]
    end

    subgraph "Code_Entity_Space"
        B --> C["IncidentContextManager"]
        C --> D["DiagnosticToolRegistry"]
        D --> E["ActionVerificationLoop"]
        E --> F["SafeMitigationExecutor"]
    end

    C -- "Retrieves" --> G["TelemetryStore"]
    E -- "Calls" --> H["PreCheck()"]
    E -- "Calls" --> I["PostCheck()"]
    F -- "Requires" --> J["HumanApprovalToken"]
```
Sources: [README.md:65-75](), [README.md:105-115]()

---

## Case Study 2: Meta REA (Reasoning & Execution Agent)
**Impact:** Managed multi-day ML training pipelines using "hibernate-and-wake" cycles.

Meta's REA demonstrates the necessity of a durable memory harness for long-horizon tasks that exceed the stability of a single process or context window.

### Key Harness Decision: Hibernate-and-Wake
Meta implemented a persistent state layer that allows the agent to "sleep" while long-running ML jobs execute.

1.  **State Checkpointing:** The harness captures the entire `AgentState` (including `PLAN.md` progress and tool outputs) into a durable database.
2.  **Event-Driven Wake:** The harness monitors external job completion and re-instantiates the agent with the exact context it had before hibernating.
3.  **Memory Tiers:** Uses a three-tier memory model: Core (active context), Archival (previous job logs), and Recall (learned optimization strategies).

Sources: [README.md:42-43](), [README.md:150-160]()

---

## Case Study 3: Confucius Code Agent
**Impact:** Achieved 59% on SWE-Bench-Pro by optimizing the verification harness.

The Confucius agent focuses on the "Verification Loop" primitive. Its success stems from the realization that an agent is only as good as its ability to prove its own work is correct.

### Implementation: The Self-Correction Loop
The harness does not consider a task "Done" based on the agent's internal thought. Instead, it enforces a mandatory `TestRunner` execution.

*   **Harness-Enforced Loop:** The agent is trapped in a loop: `Write Code` -> `Run Linter` -> `Run Tests` -> `Analyze Errors`.
*   **Artifact-Driven Planning:** Uses a version of `PLAN.md` [templates/PLAN.md:1-20]() where milestones are explicitly linked to `verification_gates`.
*   **Deterministic Constraints:** The harness rejects any code submission that fails basic AST parsing or linting before the LLM even sees the result.

Sources: [README.md:44-46](), [templates/PLAN.md:1-40]()

---

## Case Study 4: LangChain Terminal Bench
**Impact:** Jumped from Rank 30 to Top 5 on the leaderboard using *harness-only* changes (no model fine-tuning).

This case study is the primary evidence for the "Harness, Not the Model" philosophy. By improving the scaffolding around the same model, performance scaled dramatically.

### Optimization Strategy
The improvements focused on **Context Compaction** and **Tool Interface Design**:

| Feature | Change | Result |
| :--- | :--- | :--- |
| **Tool Naming** | Renamed `run_cmd` to `execute_bash_command`. | Reduced model confusion between shell and python execution. |
| **Error Surfaces** | Modified tool returns to include "Instructional Errors" (e.g., "File not found. Did you mean X?"). | Reduced loop iterations by 25%. |
| **Context Compaction** | Implemented a "Rolling Terminal Buffer" that summarizes old command output. | Prevented context rot in long sessions. |

"Terminal Bench Harness Optimization"
```mermaid
graph LR
    subgraph "Context_Management"
        A["RawTerminalOutput"] --> B["TerminalBufferCompactor"]
        B --> C["SummarizedContext"]
    end

    subgraph "Tool_Execution"
        C --> D["execute_bash_command()"]
        D --> E["InstructionalErrorMiddleware"]
        E --> F["AgentCorrectionStep"]
    end
```
Sources: [README.md:38-40](), [README.md:76-85]()

---

## Case Study 5: GitHub Copilot Coding Agent
**Impact:** High-fidelity code generation via "Agentic Workflow" constraints.

GitHub Copilot utilizes a multi-stage harness that transitions from a simple "Chat" to a structured "Plan-and-Execute" flow for complex refactoring.

### Harness Components
*   **Reference Implementation:** The harness uses a `ProjectMap` (similar to `AGENTS.md` [templates/AGENTS.md:1-15]()) to provide the agent with a high-level skeleton of the codebase without loading every file into context.
*   **Structured Output:** The harness uses libraries like `instructor` to force the agent to output a `Plan` object before writing any code.
*   **Sandbox Isolation:** All code execution for tests occurs in a transient container, preventing the agent from accessing sensitive environment variables.

### Copilot Harness Entities
This diagram maps the conceptual workflow to the specific harness artifacts used to constrain the agent.

"GitHub Copilot Harness Mapping"
```mermaid
graph TD
    subgraph "Planning_Phase"
        A["User_Request"] --> B["PlanGenerator"]
        B --> C["PLAN.md_Artifact"]
    end

    subgraph "Execution_Phase"
        C --> D["ProjectMap_Provider"]
        D --> E["CodeChangeExecutor"]
        E --> F["TransientSandbox"]
    end

    subgraph "Verification_Phase"
        F --> G["TestResultParser"]
        G -- "Failure" --> B
        G -- "Success" --> H["Final_PR"]
    end
```
Sources: [README.md:53-55](), [templates/AGENTS.md:1-50](), [templates/PLAN.md:1-10]()

---

# Page: Meta-Harnesses & Harness Generators

# Meta-Harnesses & Harness Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Meta-Harnesses represent the "outer-loop" of agent architecture, where the harness itself is treated as a mutable artifact that can be optimized autonomously or semi-autonomously. While a standard harness provides the scaffolding for an agent to execute a task, a Meta-Harness provides the machinery to observe execution traces and modify the agent's instructions, tool definitions, or planning constraints to improve future performance.

This section covers the transition from static, manually authored harnesses to dynamic, generated, and self-optimizing environments.

## The Meta-Harness Concept

A Meta-Harness is an architectural pattern where an optimization agent (the "Meta-Agent") monitors a task-performing agent. By analyzing execution logs, error rates, and verification failures, the Meta-Harness autonomously adjusts the scaffolding. This aligns with the "harness engineering" discipline where the scaffolding determines success or failure on real tasks [README.md:26-26]().

### Core Optimization Loop

The Meta-Harness operates on a feedback loop that treats the harness components as hyperparameters. This follows the "humans on the loop" framing where engineers design and maintain agent environments rather than individual outputs [README.md:75-75]().

| Component | Optimization Target | Data Source |
| :--- | :--- | :--- |
| **System Prompt** | Clarity, instruction adherence | LLM-as-Judge feedback on traces [README.md:72-72]() |
| **Tool Schemas** | Reduced hallucination, better parameter mapping | Tool execution error logs [README.md:70-70]() |
| **Constraint Sets** | Safety vs. Utility balance | Permission escalation requests [README.md:71-71]() |
| **Context Compaction** | Token efficiency vs. Information density | RAG hit rates & "context rot" metrics [README.md:76-76]() |

**Sources:** [README.md:26-29](), [README.md:65-76]()

## AutoHarness & Tool Synthesis

**AutoHarness** refers to the automated synthesis of runtime constraint harnesses directly from tool schemas or API definitions. Instead of manually writing `AGENTS.md` or tool-specific instructions, generators parse the technical capabilities of the environment and produce the necessary guardrails.

### Joint Optimization of System Prompt and Tool Definitions

A key pattern in Meta-Harness engineering is the **Joint Optimization** of prompts and tools. Rather than treating the tool interface and the system prompt as separate entities, they are generated as a unified "interface contract" [README.md:70-70]().

1.  **Schema Analysis**: The generator inspects the available tools (e.g., via MCP servers).
2.  **Instruction Injection**: Tool-specific quirks (e.g., "Always use absolute paths for this tool") are injected into the system prompt automatically.
3.  **Error-Correcting Schemas**: If an agent consistently fails to use a tool correctly, the Meta-Harness rewrites the tool's JSON schema to be more restrictive or descriptive.

**Sources:** [README.md:70-71](), [README.md:395-397]()

## Artifact Generators

Generators automate the creation of standardized project artifacts like `AGENTS.md`, `PLAN.md`, and `IMPLEMENT.md`. These files serve as the "shared memory" between the human developer and the AI agent, providing a durable state for agent collaboration [README.md:76-76]().

### Data Flow: From Repository to Harness

The following diagram illustrates how a Generator (such as a CLI tool or a Meta-Agent) transforms raw repository state into a structured harness.

**Harness Generation Workflow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        REPO["Repository Root"]
        SRC["Source Code / APIs"]
        SCHEMAS["JSON/OpenAPI Schemas"]
    end

    subgraph "Generator Logic"
        GEN_TOOL["Harness Generator (CLI/Agent)"]
        PARSE["Schema Parser"]
        PROMPT_GEN["System Prompt Synthesizer"]
    end

    subgraph "Harness Artifacts"
        AGENTS_MD["AGENTS.md (Governance)"]
        PLAN_MD["PLAN.md (State)"]
        TOOLS_JSON["Tools & Constraints"]
    end

    REPO --> GEN_TOOL
    SRC --> PARSE
    SCHEMAS --> PARSE
    PARSE --> PROMPT_GEN
    PROMPT_GEN --> AGENTS_MD
    PROMPT_GEN --> TOOLS_JSON
    GEN_TOOL --> PLAN_MD
```

**Sources:** [README.md:67-67](), [README.md:76-76](), [README.md:377-380](), [README.md:445-447]()

## Implementation: The "Harness-as-Code" Pattern

In advanced implementations, the harness is not just a set of Markdown files but a living configuration that the agent can interact with. This often involves "entropy management" where periodic agents repair documentation drift [README.md:75-75]().

### Meta-Optimization Sequence

This diagram shows the relationship between the execution of a task and the optimization of the harness by a Meta-Agent.

**Meta-Harness Optimization Loop**

```mermaid
sequenceDiagram
    participant Agent as "Task Agent"
    participant Env as "Harness Environment"
    participant Trace as "Execution Trace (Log)"
    participant Meta as "Meta-Optimizer Agent"

    Agent->>Env: Execute Tool Call
    Env-->>Agent: Error: Path not found
    Agent->>Trace: Log failure & rationale
    
    Note over Meta: Periodic Review Triggered
    
    Meta->>Trace: Analyze failure patterns
    Meta->>Env: Update AGENTS.md (Add path convention)
    Meta->>Env: Update Tool Schema (Add description hint)
    
    Note over Env: Harness Updated
    
    Agent->>Env: Retry Task with new Harness
    Env-->>Agent: Success
```

### Key Functions and Patterns
*   **Trace Analysis**: Functions that ingest `IMPLEMENT.md` logs and identify recurring "Agent-Tool Mismatch" patterns [README.md:67-67]().
*   **Schema Evolution**: The practice of versioning tool definitions so the Meta-Harness can roll back if an optimization reduces performance [README.md:70-70]().
*   **Verification Gate Generation**: Automatically creating `PLAN.md` milestones based on the `README.md` requirements or deterministic linters [README.md:75-75]().

**Sources:** [README.md:67-67](), [README.md:70-70](), [README.md:75-76](), [README.md:377-380](), [README.md:395-397]()

## Notable Reference Implementations

Several projects in the repository demonstrate these concepts:

*   **AutoHarness Generators**: Tools that scan a codebase and generate a tailored `AGENTS.md` specifying repository conventions and restricted directories [README.md:445-447]().
*   **Self-Correction Loops**: Harnesses that use "LLM-as-Judge" to identify when an agent is stuck in a loop and autonomously inject a "Reset" or "New Strategy" hint into the context [README.md:72-72](), [README.md:410-412]().
*   **Joint Optimization Frameworks**: Research implementations where the system prompt and the tool names/descriptions are evolved using genetic algorithms or reinforcement learning to maximize success on benchmarks like SWE-bench [README.md:436-438]().

**Sources:** [README.md:72-72](), [README.md:410-412](), [README.md:436-447]()

---

# Page: Contributing to the Repository

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a high-level overview of how to contribute to the **Awesome Harness Engineering** repository. As a curated collection of patterns, templates, and resources, the project relies on community contributions to maintain its quality and relevance. 

Contributions are governed by specific criteria to ensure that the repository remains focused on the "harness" (the scaffolding around the model) rather than general AI research.

### Contribution Ecosystem Overview

The following diagram illustrates the relationship between the contribution guidelines, the repository artifacts, and the automated verification tooling.

**Contribution Workflow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Guidelines)"
        A["CONTRIBUTING.md"] -- "defines" --> B["Criteria & Format"]
        C["AGENTS.md / CLAUDE.md"] -- "defines" --> D["Agent Conventions"]
    end

    subgraph "Code Entity Space (Implementation)"
        E["README.md"] -- "contains" --> F["Resource Entries"]
        G["templates/"] -- "contains" --> H["Harness Artifacts"]
        I["verify_urls.py"] -- "validates" --> F
    end

    B -- "applies to" --> F
    D -- "enforces" --> F
    H -- "extends" --> G
    I -- "reports via" --> J["URLStatus Enum"]
```
Sources: [CONTRIBUTING.md:1-32](), [AGENTS.md:1-46](), [CLAUDE.md:1-46]()

---

### Contribution Guidelines & Governance

The repository maintains a strict taxonomy for what belongs in the curated list. A resource is considered a valid contribution if it addresses specific harness problems such as context delivery, tool design, planning artifacts, or sandboxing [CONTRIBUTING.md:5-9](). 

Key requirements for new entries include:
*   **Format**: Every entry must follow the `- [Title](URL) — 1–2 sentence note` structure [AGENTS.md:11-12]().
*   **Opinionated Notes**: Notes must explain *why* a resource matters, providing technical substance rather than just a summary [AGENTS.md:13-14]().
*   **Section Density**: To maintain readability, sections should ideally contain no more than ~10 entries [AGENTS.md:44-44]().
*   **Exclusions**: Product marketing, general AI papers without harness specificity, and basic model tutorials are explicitly excluded [CONTRIBUTING.md:11-17]().

For a deep dive into the submission process, PR workflow, and template governance, see [Contribution Guidelines & Governance](#5.1).

Sources: [CONTRIBUTING.md:5-17](), [AGENTS.md:9-34](), [CLAUDE.md:9-34]()

---

### URL Verification Tooling

To ensure the long-term health of the repository, we utilize an automated verification script, `verify_urls.py`. This tool is used as a pre-PR check to confirm that all links in the `README.md` are reachable and active [AGENTS.md:41-42]().

The tooling infrastructure is designed for efficiency and reliability:
*   **Concurrency**: Uses an `aiohttp` pipeline with semaphore control to handle multiple requests simultaneously.
*   **Resilience**: Implements an exponential backoff retry mechanism to handle transient network issues.
*   **Caching**: Maintains a `url_verification_cache.json` to speed up subsequent runs by only revalidating expired or split URLs.

**URL Verification Logic Flow**
```mermaid
graph LR
    subgraph "verify_urls.py"
        K["URLValidator"] -- "calls" --> L["async aiohttp session"]
        L -- "returns" --> M["URLStatus"]
        M -- "updates" --> N["url_verification_cache.json"]
    end
    
    O["README.md"] -- "parsed for" --> K
```

For detailed technical documentation on the script's CLI flags, revalidation logic, and how to run it locally, see [URL Verification Tooling](#5.2).

Sources: [AGENTS.md:39-46](), [CLAUDE.md:39-46](), [CONTRIBUTING.md:25-28]()

---

# Page: Contribution Guidelines & Governance

# Contribution Guidelines & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page defines the standards and processes for contributing to the `awesome-harness-engineering` repository. It covers the criteria for resource inclusion, the required entry formatting, repository governance for both human and AI contributors, and the technical workflow for pull requests.

## Contribution Criteria

The repository is a curated collection, not an exhaustive list. Every contribution must meet three primary criteria to maintain the high signal-to-noise ratio required for harness engineering.

| Criterion | Description |
| :--- | :--- |
| **Harness Problem Alignment** | The resource must address specific scaffolding problems: context delivery, tool design, planning, permissions, memory, verification, or agent loop structure [CONTRIBUTING.md:7-7](). |
| **High Utility** | The resource must be "worth someone's time." Submissions must include a note justifying the inclusion [CONTRIBUTING.md:8-8](). |
| **Generalizability** | While resources can be tied to specific models or platforms, the underlying *pattern* must be vendor-agnostic and generalizable [CONTRIBUTING.md:9-9](). |

### Out-of-Scope Content
To maintain focus on the "harness, not the model" philosophy, the following are explicitly excluded:
*   General AI/ML papers without specific harness applications [AGENTS.md:30-30](), [CLAUDE.md:30-30]().
*   Model benchmarks unrelated to harness design [AGENTS.md:31-31](), [CLAUDE.md:31-31]().
*   Product marketing or announcements lacking technical substance [CONTRIBUTING.md:15-15]().
*   Tutorials on model usage rather than scaffolding construction [CONTRIBUTING.md:16-16]().

**Sources:** [CONTRIBUTING.md:5-17](), [AGENTS.md:17-34](), [CLAUDE.md:17-34]().

---

## Entry Format & Content Standards

All resource entries in `README.md` must adhere to a strict structural and stylistic format to ensure consistency and readability.

### Formatting Requirements
Entries must follow this exact Markdown syntax:
`- [Title](URL) — 1–2 sentence note explaining why it's worth including.` [AGENTS.md:12-12](), [CLAUDE.md:12-12]().

### Opinionated-Note Requirement
Notes must be **opinionated**. Contributors should not simply summarize the content; they must explain the technical significance and why the resource matters for harness engineering [AGENTS.md:13-13](), [CLAUDE.md:13-13](). Resources submitted without a note will not be accepted [AGENTS.md:14-14](), [CLAUDE.md:14-14]().

### Section Density Limits
To prevent information overload, sections are generally limited to approximately **10 entries** [AGENTS.md:44-44](), [CLAUDE.md:44-44](). If a section exceeds this limit, it should be reviewed for potential sub-categorization or the removal of less relevant entries.

**Sources:** [AGENTS.md:9-15](), [CLAUDE.md:9-15](), [AGENTS.md:39-46](), [CLAUDE.md:39-46]().

---

## PR Workflow & Governance

The repository utilizes a standard fork-and-pull model, governed by specific verification steps for both human contributors and AI agents.

### The Contribution Pipeline
The following diagram illustrates the lifecycle of a contribution from local development to merge, mapping natural language requirements to repository entities.

**Contribution Logic Flow**
```mermaid
graph TD
    "Fork"["Fork Repository"] --> "Branch"["Create Feature Branch"]
    "Branch" --> "AddResource"["Add Resource to README.md"]
    "AddResource" --> "CheckFormat"{"Validate Entry Format"}
    "CheckFormat" -- "Invalid" --> "FixFormat"["Fix Format & Note"]
    "FixFormat" --> "CheckFormat"
    "CheckFormat" -- "Valid" --> "VerifyURLs"["Run verify_urls.py"]
    "VerifyURLs" --> "OpenPR"["Open Pull Request"]
    "OpenPR" --> "Review"["Maintainer Review"]
    "Review" -- "Approved" --> "Merge"["Merge to Main"]

    subgraph "Verification Constraints"
        "CheckFormat" -.-> "AGENTS_MD_12"["AGENTS.md:12 (Format)"]
        "CheckFormat" -.-> "AGENTS_MD_13"["AGENTS.md:13 (Opinionated)"]
        "VerifyURLs" -.-> "AGENTS_MD_42"["AGENTS.md:42 (Reachable)"]
    end
```

### Pull Request Steps
1.  **Fork and Branch**: Create a dedicated branch for your changes [CONTRIBUTING.md:20-20]().
2.  **Implementation**: Add the resource to the appropriate problem-based section in `README.md` [CONTRIBUTING.md:21-21](). Sections are organized by problem domain rather than vendor [AGENTS.md:15-15]().
3.  **URL Verification**: Ensure all links are reachable [AGENTS.md:42-42](), [CLAUDE.md:42-42]().
4.  **Description**: Provide a brief PR description explaining the addition and its relevance [CONTRIBUTING.md:23-23]().

### Governance for AI Agents
The repository includes `AGENTS.md` and `CLAUDE.md` to provide explicit instructions for AI-driven contributions. These files define the repository's identity as a curated list of "reliable AI agent harnesses" [AGENTS.md:7-7]() and mandate English as the primary language [AGENTS.md:11-11]().

**Sources:** [CONTRIBUTING.md:18-24](), [AGENTS.md:1-15](), [CLAUDE.md:1-15]().

---

## Maintenance & Template Contributions

### Updating Dead Links
If a resource link becomes dead or a superior successor is identified, contributors are encouraged to open an issue or a PR for replacement [CONTRIBUTING.md:27-27]().

### Template Contributions
Templates in the `templates/` directory (such as `AGENTS.md` or `PLAN.md`) are production-validated artifacts. 

**Template Lifecycle Management**
```mermaid
graph LR
    "ProdVal"["Production Validation"] --> "AddTemplate"["Add to templates/"]
    "AddTemplate" --> "HeaderComment"["Include Header Comment"]
    "HeaderComment" --> "Maintain"["Preserve Comments during Edit"]
    
    subgraph "Code Entity Mapping"
        "AddTemplate" --- "TEMPLATES_DIR"["/templates/"]
        "HeaderComment" --- "CONTRIB_31"["CONTRIBUTING.md:31"]
        "Maintain" --- "AGENTS_37"["AGENTS.md:37"]
    end
```

*   **Submission**: New templates must have been used in production and found valuable [CONTRIBUTING.md:31-31]().
*   **Documentation**: New templates must include a header comment explaining their intended use [CONTRIBUTING.md:31-31]().
*   **Maintenance**: When editing existing templates, the internal comment structure must be preserved, as the comments contain the core value [AGENTS.md:37-37](), [CLAUDE.md:37-37]().

**Sources:** [CONTRIBUTING.md:25-32](), [AGENTS.md:35-38](), [CLAUDE.md:35-38]().

---

# Page: URL Verification Tooling

# URL Verification Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [verify_urls.py](verify_urls.py)

</details>



The `verify_urls.py` script is a specialized utility designed to maintain the integrity of the "Awesome Harness Engineering" list by validating all external hyperlinks. It provides an asynchronous pipeline for checking URL availability, handling redirects, and caching results to optimize performance during local development and CI/CD workflows.

### 1. Core Architecture and Data Models

The script is structured around a central validator class and a set of data structures that track the lifecycle of a URL verification request.

#### URLStatus Enum and URLResult Dataclass
The status of every URL is categorized using the `URLStatus` enumeration [verify_urls.py:30-35](). Results are encapsulated in the `URLResult` dataclass [verify_urls.py:38-46](), which stores metadata such as status codes, response times, and final destination URLs (in the case of redirects).

| Status | Code Symbol | Description |
| :--- | :--- | :--- |
| Success | `URLStatus.SUCCESS` | URL returned a 200 OK status. |
| Redirected | `URLStatus.REDIRECTED` | URL returned a 200 OK but the final URL differed from the source. |
| Not Found | `URLStatus.NOT_FOUND` | URL returned a 404 status. |
| Timeout | `URLStatus.TIMEOUT` | The request exceeded the configured timeout limit. |
| Error | `URLStatus.ERROR` | Other HTTP errors or connection failures. |

#### URLValidator Class
The `URLValidator` class [verify_urls.py:48-53]() manages the verification lifecycle. It handles:
*   **Extraction**: Parsing Markdown files to find `http(s)` links using regex [verify_urls.py:60-70]().
*   **Concurrency**: Utilizing an `asyncio.Semaphore` to limit the number of simultaneous outbound requests [verify_urls.py:58]().
*   **Persistence**: Loading and saving results to `url_verification_cache.json` [verify_urls.py:72-92]().

**Entity Relationship Diagram: Verification Logic**

Title: "URL Verification Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        MarkdownFile["README.md"]
        CacheFile["url_verification_cache.json"]
        CLI["CLI Commands"]
    end

    subgraph "Code Entity Space (verify_urls.py)"
        URLValidator["class URLValidator"]
        URLStatus["enum URLStatus"]
        URLResult["dataclass URLResult"]
        extract_urls["extract_urls()"]
        check_one["check_one()"]
        check_all["check_all()"]
        load_cache["load_cache()"]
        
        URLValidator --> extract_urls
        URLValidator --> check_all
        URLValidator --> load_cache
        check_all --> check_one
        check_one --> URLResult
        URLResult --> URLStatus
    end

    MarkdownFile -.-> extract_urls
    CacheFile -.-> load_cache
    CLI -.-> URLValidator
```
Sources: [verify_urls.py:30-110](), [.gitignore:2-2]()

---

### 2. Async Execution Pipeline

The tool utilizes `aiohttp` to perform non-blocking HTTP requests. This is critical for scanning hundreds of URLs in seconds rather than minutes.

#### Concurrency and Semaphore Control
To prevent rate-limiting from host servers (like GitHub or ResearchGate), the script uses two layers of control:
1.  **Global Semaphore**: `self.semaphore` limits the total concurrent requests across all domains [verify_urls.py:58]().
2.  **TCP Connector**: `aiohttp.TCPConnector` limits connections per host to 5 [verify_urls.py:148]().

#### Retry Mechanism and Backoff
The `check_one` function implements an exponential backoff strategy [verify_urls.py:112-145](). If a request fails or times out, the script waits for a duration calculated as `delay * (attempt + 1)` before retrying [verify_urls.py:141]().

**Data Flow: Async Request Pipeline**

Title: "Async URL Check Pipeline"
```mermaid
sequenceDiagram
    participant V as "URLValidator"
    participant S as "asyncio.Semaphore"
    participant H as "aiohttp.ClientSession"
    participant R as "Remote Server"

    V->>S: "acquire()"
    S-->>V: "proceed"
    V->>H: "session.get(url)"
    loop "Retry Loop (max_retries)"
        H->>R: "GET Request"
        alt "Success (200)"
            R-->>H: "Response"
            H-->>V: "URLResult(SUCCESS)"
        else "Timeout/Error"
            R-->>H: "Error"
            V->>V: "asyncio.sleep(delay * attempt)"
        end
    end
    V->>S: "release()"
```
Sources: [verify_urls.py:112-150]()

---

### 3. Caching and Revalidation Logic

The script maintains a local cache in `url_verification_cache.json` to avoid redundant network calls. This file is explicitly ignored by git via `.gitignore` [ .gitignore:2-2]().

#### Split Logic
When a check begins, the `split_urls` function [verify_urls.py:94-110]() categorizes URLs into two groups:
1.  **Cached**: URLs already present in the JSON cache with a successful or redirected status.
2.  **To Check**: New URLs or URLs that previously resulted in `URLStatus.ERROR` or `URLStatus.TIMEOUT` [verify_urls.py:100-101]().

This ensures that transient network failures are re-tested while stable links are skipped.

---

### 4. CLI Interface and Usage

The script provides a flexible CLI for different environments (local vs. CI) [verify_urls.py:192-218]().

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--file` | Path to the Markdown file to scan. | `README.md` |
| `--output` | Path to save JSON results. | `None` |
| `--concurrent` | Max simultaneous requests (sets `max_concurrent`). | `10` |
| `--timeout` | Seconds to wait per request (sets `timeout`). | `10` |
| `--retries` | Number of retry attempts (sets `max_retries`). | `2` |
| `--delay` | Base delay for backoff (seconds). | `0.1` |
| `--limit` | Limit number of URLs to check (for testing). | `None` |
| `--no-cache` | Ignore existing cache and re-validate all. | `False` |

#### Pre-PR Check Workflow
Contributors are encouraged to run the validator before submitting a Pull Request to ensure no dead links are introduced. The tool provides a summary of results by status and domain [verify_urls.py:164-188]().

```bash
# Standard check using local cache
python verify_urls.py

# Strict check for CI (ignores cache, outputs JSON)
python verify_urls.py --no-cache --output report.json
```

Sources: [verify_urls.py:192-250]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [templates/AGENTS.md](templates/AGENTS.md)
- [templates/HARNESS_CHECKLIST.md](templates/HARNESS_CHECKLIST.md)
- [templates/IMPLEMENT.md](templates/IMPLEMENT.md)
- [templates/PLAN.md](templates/PLAN.md)
- [verify_urls.py](verify_urls.py)

</details>



This glossary defines the technical terms, jargon, and domain-specific concepts used within the `awesome-harness-engineering` repository. These terms represent the building blocks of **Harness Engineering**: the discipline of designing the scaffolding—context, tools, planning, and verification—that surrounds an AI model to ensure reliable task execution [README.md:26-28]().

---

## Core Concepts

### Harness Engineering
The discipline of designing the scaffolding — context delivery, tool interfaces, planning artifacts, verification loops, memory systems, and sandboxes — that surrounds an AI agent [README.md:26-28](). The "harness not the model" philosophy posits that the environment determines success or failure on real tasks [README.md:28-29]().

### Agent Loop
The fundamental execution cycle of an agent, typically following the ReAct (Thought/Action/Observation) pattern [README.md:36-36](). The harness provides the infrastructure for each step of this loop, including tool execution and observation parsing [README.md:66-66]().

### Context Compaction
Strategies for managing the finite context window of a model by reducing token usage without losing critical information [README.md:38-38](). This includes autonomous compression and progressive compaction stages [README.md:20-21]().

### Model Context Protocol (MCP)
An open standard for connecting AI models to data sources and tools [README.md:40-40](). It allows for standardized tool registration and interoperability across different agent frameworks [README.md:21-21]().

### Verification Loop
A system of deterministic controls (linters, tests) and inferential controls (LLM-as-judge) used to validate agent outputs [README.md:44-44](). In a robust harness, agents are expected to run their own verification commands before marking a task as complete [templates/AGENTS.md:69-77]().

---

## Harness Artifacts (Templates)

The repository provides standardized templates for managing agent state and behavior.

| Artifact | File Path | Purpose |
| :--- | :--- | :--- |
| **AGENTS.md** | [templates/AGENTS.md:1-81]() | Project-level instructions and permission boundaries for agents. |
| **PLAN.md** | [templates/PLAN.md:1-51]() | A living document for task decomposition, milestones, and verification gates. |
| **IMPLEMENT.md** | [templates/IMPLEMENT.md:1-53]() | An append-only log capturing decisions, deviations, and resolved questions. |
| **Checklist** | [templates/HARNESS_CHECKLIST.md:1-63]() | A pre-production review tool for validating harness design. |

**Sources:** [templates/AGENTS.md:1-5](), [templates/PLAN.md:1-5](), [templates/IMPLEMENT.md:1-4](), [templates/HARNESS_CHECKLIST.md:1-4]().

---

## Technical Tooling

### URL Verification Pipeline
The repository includes a Python-based utility `verify_urls.py` to ensure the integrity of curated resources using an asynchronous pipeline [verify_urls.py:1-16]().

**Diagram: URL Verification Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["README.md"] -- "Contains Markdown Links" --> B["URLValidator.extract_urls()"]
    end

    subgraph "Code Entity Space"
        B -- "List[str]" --> C["URLValidator.split_urls()"]
        D["url_verification_cache.json"] -- "Dict[str, URLResult]" --> C
        C -- "to_check: List[str]" --> E["URLValidator.check_all()"]
        E -- "async aiohttp" --> F["URLValidator.check_one()"]
        F -- "Semaphore Control" --> G["Network Request"]
        G -- "URLStatus Enum" --> H["URLResult Dataclass"]
        H -- "JSON Serialization" --> I["print_summary()"]
    end
```
**Sources:** [verify_urls.py:30-46](), [verify_urls.py:48-59](), [verify_urls.py:60-70](), [verify_urls.py:94-110](), [verify_urls.py:112-145]().

---

## Domain Jargon

### Entropy Management
The practice of using periodic agents to repair documentation drift and maintain the "health" of the harness environment [README.md:75-75]().

### Progressive Compaction
A multi-stage strategy for reducing context as a session grows, moving from simple message pruning to autonomous summarization [README.md:38-38]().

### Verification Gate
A specific command or check (e.g., `npm test`, `flake8`) defined in a `PLAN.md` that must pass before a milestone is considered complete [templates/PLAN.md:20-25]().

### Permission Tiers
A three-tier model for tool safety defined in `AGENTS.md` [templates/AGENTS.md:45-48]():
1.  **Allowed**: Tasks the agent can perform autonomously [templates/AGENTS.md:50-54]().
2.  **Restricted**: Tasks requiring human-in-the-loop (HITL) confirmation or escalation [templates/AGENTS.md:55-59]().
3.  **Not Allowed**: Explicitly forbidden actions like modifying CI/CD pipelines [templates/AGENTS.md:60-63]().

---

## Harness-to-Code Mapping

This diagram bridges the conceptual harness primitives to their implementation within the repository's templates and scripts.

**Diagram: Harness Primitive Mapping**
```mermaid
graph LR
    subgraph "Harness Primitives"
        P1["Permissions & Safety"]
        P2["Task Decomposition"]
        P3["State Persistence"]
        P4["Resource Integrity"]
    end

    subgraph "Code Entities"
        C1["templates/AGENTS.md"]
        C2["templates/PLAN.md"]
        C3["templates/IMPLEMENT.md"]
        C4["verify_urls.py"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4

    C1 -- "Defines" --> D1["## Tool permissions"]
    C2 -- "Defines" --> D2["## Milestones"]
    C3 -- "Defines" --> D3["## Log (Append-only)"]
    C4 -- "Uses" --> D4["class URLValidator"]
```
**Sources:** [templates/AGENTS.md:45-48](), [templates/PLAN.md:18-25](), [templates/IMPLEMENT.md:12-30](), [verify_urls.py:48-48]().