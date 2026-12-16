# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/projects.yaml](data/projects.yaml)

</details>



The **Awesome Agent Harness** repository is a curated, implementation-first collection of resources focused on **Agent Harness Engineering**. It serves as a central hub for engineers to find tools, protocols, and architectural patterns that decouple an LLM's reasoning ("the brain") from the operational infrastructure required to execute tasks ("the hands") [README.md:1-3]().

The repository is data-driven, maintaining a catalog of 184 entries across 9 distinct categories, with a heavy emphasis on open-source GitHub projects [README.md:5-8]().

### Core Concepts and Purpose

The repository advocates for a shift from "framework-only" thinking to "harness-first" engineering. This approach prioritizes reliability, sandboxing, and state management for long-horizon agents.

For a deep dive into the philosophy of decoupling the brain from the hands and the distinction between a harness and a framework, see **[What Is Agent Harness Engineering?](#1.1)**.

### Repository Structure

The project uses a structured data approach where the primary source of truth is a YAML database. Automation scripts then transform this data into user-facing documentation and verification reports.

| Component | Path | Description |
| --- | --- | --- |
| **Catalog Data** | `data/projects.yaml` | The central registry of all projects and readings [data/projects.yaml:1-44](). |
| **Automation** | `scripts/` | Python scripts for rendering, verification, and API syncing. |
| **Documentation** | `README.md`, `README_zh.md` | Bilingual documentation generated from the YAML data [README.md:10](). |
| **Integrity Reports** | `reports/` | Automated logs of link health and catalog statistics. |

For a detailed walkthrough of the file layout and navigation, see **[Repository Structure & Navigation](#1.2)**.

### System Architecture: Data to Documentation

The following diagram illustrates how the system transitions from "Natural Language Space" (summaries and descriptions) to "Code Entity Space" (the scripts and data structures that manage them).

**Catalog Processing Pipeline**
```mermaid
graph TD
    subgraph "Data Space"
        YAML["data/projects.yaml"]
    end

    subgraph "Code Entity Space (Scripts)"
        SYNC["sync_github_metadata.py"]
        VERIFY["verify_catalog.py"]
        RENDER["render_readme.py"]
    end

    subgraph "Output Space"
        MD["README.md / README_zh.md"]
        REP["reports/ (Markdown Reports)"]
    end

    YAML -->|Input| VERIFY
    YAML -->|Input| RENDER
    SYNC -->|Updates stars/dates| YAML
    VERIFY -->|Validates Schema| REP
    RENDER -->|Generates| MD
```
Sources: [data/projects.yaml:1-44](), [README.md:59-62]()

### Catalog Taxonomy

The resources are organized into nine specialized categories to help engineers locate specific infrastructure components:

1.  **Harness Architecture & Orchestration**: Lifecycle and state management (e.g., `LangGraph`, `DeerFlow`) [data/projects.yaml:8-11]().
2.  **Context & Working-State Engineering**: Memory and session management [data/projects.yaml:12-15]().
3.  **Execution Substrates & Sandboxing**: Isolated runtimes (e.g., `E2B`, `CubeSandbox`) [data/projects.yaml:16-19]().
4.  **Protocols & Tool Interfaces**: Standards like Model Context Protocol (MCP) [data/projects.yaml:20-23]().
5.  **Evaluation & Benchmarks**: Testing harnesses like `SWE-bench` [data/projects.yaml:24-27]().
6.  **Observability & Reliability**: Monitoring and tracing [data/projects.yaml:28-31]().
7.  **Guardrails & Governance**: Security and safety layers [data/projects.yaml:32-35]().
8.  **Reference Implementations**: End-to-end examples like `Aider` or `OpenHands` [data/projects.yaml:36-39]().
9.  **Essential Readings**: High-level blogs and ecosystem maps [data/projects.yaml:40-43]().

### Tooling and Automation

The repository maintains high data integrity through a suite of Python-based tools. These tools ensure that GitHub star counts are fresh, links are reachable, and the bilingual READMEs stay in sync with the underlying YAML.

**Relationship between Data Fields and Logic**
```mermaid
graph LR
    subgraph "projects.yaml Entities"
        E["Entry"]
        E --> NAME["name"]
        E --> REPO["repo_url"]
        E --> STARS["stars_snapshot"]
        E --> CAT["category"]
    end

    subgraph "Script Logic"
        S_SYNC["sync_github_metadata.py"]
        S_VERIFY["verify_catalog.py"]
    end

    REPO -.->|Fetched by| S_SYNC
    S_SYNC -.->|Updates| STARS
    CAT -.|Validated by| S_VERIFY
    NAME -.->|Checked for Duplicates| S_VERIFY
```
Sources: [data/projects.yaml:45-56](), [README.md:59-62]()

---

### Child Pages
*   **[What Is Agent Harness Engineering?](#1.1)**: Philosophy, core definitions, and featured industry blogs.
*   **[Repository Structure & Navigation](#1.2)**: Technical breakdown of the folder hierarchy and maintenance workflow.

---

# Page: What Is Agent Harness Engineering?

# What Is Agent Harness Engineering?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



Agent Harness Engineering is a technical discipline focused on the infrastructure that surrounds an autonomous agent. It emphasizes **decoupling the "brain" (the LLM/Model) from the "hands" (the execution environment, tools, and state management)**. While traditional agent frameworks often focus on the prompt-completion loop, harness engineering focuses on the reliability, observability, and safety of the execution substrate [README.md:1-3]().

## Core Concept: Decoupling Brain from Hands

In a standard agentic system, the model provides the reasoning, but the harness provides the world. A robust harness ensures that an agent can operate over long horizons without the model needing to manage low-level system state.

### Implementation Architecture
The following diagram illustrates how a harness (like those found in the `Harness Architecture & Orchestration` category) separates the natural language reasoning space from the concrete code execution space.

**Agent Harness Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (The Brain)"
        A["LLM / Reasoning Model"]
        B["System Prompt & Personas"]
    end

    subgraph "Agent Harness (The Infrastructure)"
        direction TB
        C["Orchestration Layer (e.g., LangGraph, AutoGen)"]
        D["Context & State Manager (data/projects.yaml: category 2)"]
        E["Tool Interface / MCP Server (data/projects.yaml: category 4)"]
    end

    subgraph "Code Entity Space (The Hands)"
        F["Execution Sandbox (e.g., E2B, CubeSandbox)"]
        G["Local File System / Worktrees"]
        H["External APIs / Tools"]
    end

    A <-->|"JSON/Function Calls"| C
    C --> D
    C --> E
    E -->|"Secure Execution"| F
    E -->|"API Requests"| H
    F -->|"File I/O"| G
```
Sources: [README.md:15-20](), [README.md:65-75]()

## Harness vs. Framework

The distinction is primarily one of philosophy and scope:
*   **Frameworks** (e.g., `PydanticAI`, `OpenAI Agents SDK`) often provide the abstractions for defining agents and their interactions [README.md:74-79]().
*   **Harnesses** (e.g., `Symphony`, `DeerFlow`) provide the "scaffolding"—the runtime, the sandboxed environment, the persistence layer, and the evaluation gates required to move an agent from a demo to a production-grade system [README.md:69-75]().

As argued in the featured readings, an agent needs a harness to provide reliability-first infrastructure rather than just a library of prompt templates [README.md:24]().

## The Nine Catalog Categories

The `awesome-agent-harness` repository organizes the ecosystem into nine distinct categories to help engineers build comprehensive harnesses [README.md:45-55]():

| Category | Purpose | Key Examples |
| :--- | :--- | :--- |
| **Harness Architecture** | Managing agent lifecycles, state, and multi-agent handoffs. | `DeerFlow`, `LangGraph`, `Symphony` |
| **Context Engineering** | Managing memory, session history, and repo-mapping. | `claude-mem`, `context-space` |
| **Execution Substrates** | Isolated compute environments and sandboxes. | `E2B`, `CubeSandbox`, `Arrakis` |
| **Protocols & Interfaces** | Standardized communication (e.g., MCP). | `Model Context Protocol`, `ACP` |
| **Evaluation Harnesses** | Benchmarking agent performance on real tasks. | `SWE-bench`, `lm-evaluation-harness` |
| **Observability & Ops** | Monitoring, tracing, and reliability operations. | `Langfuse`, `AgentOps`, `OpenLLMetry` |
| **Guardrails & Security** | Safety layers and governance constraints. | `Claude Code auto mode` patterns |
| **Reference Implementations**| End-to-end examples of working harnesses. | `Aider`, `OpenHands`, `SWE-agent` |
| **Essential Readings** | Theoretical foundations and engineering blogs. | Anthropic & OpenAI engineering blogs |

Sources: [README.md:45-55](), [README.md:64-85]()

## Bridging NL Space to Code Entities

The harness acts as a translation layer. For example, a model's request to "fix the bug in the login route" (Natural Language) is translated by the harness into a series of `bash` commands executed within a `Container` or `MicroVM` [README.md:15-16]().

**System-to-Code Mapping**
```mermaid
graph LR
    subgraph "NL Space"
        NL["'Edit the file'"]
    end

    subgraph "Harness Logic (Python/TS)"
        TOOL["Tool Definition (e.g., call_tool in mcp-agent)"]
        AUTH["Validation Gate (e.g., Archon validation)"]
    end

    subgraph "Code Space (Linux/Filesystem)"
        EXEC["Process.exec() in Sandbox"]
        FILE["/workspace/src/app.py"]
    end

    NL --> TOOL
    TOOL --> AUTH
    AUTH --> EXEC
    EXEC --> FILE
```
Sources: [README.md:77-83](), [README.md:19-21]()

## Featured Harness Blogs

The repository is grounded in industry-leading research from Anthropic, OpenAI, and LangChain. Key concepts explored in these readings include:
*   **Managed Agents:** Decoupling session logs and harness loops from the sandbox [README.md:15]().
*   **Harness Constraints:** Building reliable software via strict verification gates [README.md:17]().
*   **Auto Mode:** Using classifiers to delegate approval for high-autonomy tasks [README.md:16]().
*   **Performance Impact:** Evidence that improving the harness alone (without changing the model) can significantly move benchmark scores [README.md:22]().

Sources: [README.md:12-24]()

---

# Page: Repository Structure & Navigation

# Repository Structure & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/projects.yaml](data/projects.yaml)
- [scripts/render_readme.py](scripts/render_readme.py)

</details>



This page details the physical and logical layout of the `awesome-agent-harness` repository. It explains how data flows from the core YAML catalog through Python-based automation to generate the final bilingual documentation and verification reports.

## Physical Directory Layout

The repository is organized into four primary directories and several root-level configuration files. The architecture follows a "Data-as-Code" pattern where the `data/projects.yaml` file serves as the single source of truth.

| Directory / File | Description |
| :--- | :--- |
| `data/` | Contains the primary catalog (`projects.yaml`) which holds all 184 entries [README.md:5](). |
| `scripts/` | Python tools for rendering documentation, syncing GitHub metadata, and verifying catalog integrity. |
| `reports/` | Automated verification reports generated by CI, containing health metrics and broken link logs. |
| `docs/` | Supporting documentation for the repository and its governance. |
| `README.md` | The English version of the curated list, auto-generated from `data/projects.yaml` [scripts/render_readme.py:13](). |
| `README_zh.md` | The Chinese version of the curated list, auto-generated from `data/projects.yaml` [scripts/render_readme.py:14](). |
| `CONTRIBUTING.md` | Guidelines for adding new harness projects to the catalog. |

**Sources:** [README.md:1-10](), [scripts/render_readme.py:11-14](), [data/projects.yaml:1-44]()

## Data Flow & Tooling Architecture

The repository operates as a static site generator for documentation. The core logic resides in `scripts/`, which processes the `catalog` and `entries` defined in the YAML file.

### Documentation Generation Flow
The `render_readme.py` script executes a transformation pipeline:
1.  **Loading**: It calls `load_catalog()` to parse `data/projects.yaml` [scripts/render_readme.py:53-58]().
2.  **Grouping**: `sorted_entries()` groups projects by their `category` and sorts them by `stars_snapshot` in descending order [scripts/render_readme.py:73-86]().
3.  **Filtering**: `featured_readings()` extracts specific high-impact blogs (e.g., Anthropic's "Scaling Managed Agents") for the "Featured Harness Blogs" section [scripts/render_readme.py:89-98]().
4.  **Rendering**: The script generates Markdown tables, converting star counts into badges via `star_badge()` [scripts/render_readme.py:106-115]().

### Code Entity Space to Documentation Space
The following diagram illustrates how internal Python functions and data structures map to the final user-facing files.

**Documentation Rendering Pipeline**
```mermaid
graph TD
    subgraph "Data Layer"
        YAML["data/projects.yaml"]
    end

    subgraph "Logic Layer (scripts/render_readme.py)"
        LC["load_catalog()"]
        SE["sorted_entries()"]
        FR["featured_readings()"]
        RR["render_readmes()"]
    end

    subgraph "Output Layer"
        EN["README.md"]
        ZH["README_zh.md"]
    end

    YAML --> LC
    LC --> SE
    LC --> FR
    SE --> RR
    FR --> RR
    RR --> EN
    RR --> ZH
```
**Sources:** [scripts/render_readme.py:53-118](), [data/projects.yaml:44-123]()

## Catalog Schema & Navigation

The catalog is divided into 9 categories [README.md:8](). Each entry in `data/projects.yaml` must adhere to a strict schema to ensure the scripts can process them.

### Entry Schema Requirements
Every entry must contain these keys:
- `name`: Display name of the project.
- `repo_url`: Link to GitHub or reference.
- `category`: Must match one of the 9 defined category IDs [data/projects.yaml:8-43]().
- `summary_en` / `summary_zh`: Bilingual descriptions.
- `stars_snapshot`: Last recorded star count (synced by `sync_github_metadata.py`).
- `why_included`: Rationale for inclusion in the harness catalog.

**Sources:** [scripts/render_readme.py:25-35](), [data/projects.yaml:45-57]()

### Navigation Logic
The repository uses HTML anchors and Markdown links to facilitate navigation within the large `README.md` file.

**Catalog Linkage Diagram**
```mermaid
graph LR
    subgraph "README.md Navigation"
        TOC["## Contents"]
        CO["## Category Overview"]
        CAT["## Catalog"]
    end

    subgraph "Category Anchors"
        HA["#harness-architecture-orchestration"]
        ES["#execution-substrates-sandboxing"]
        RH["#reference-harness-implementations"]
    end

    TOC -- "links to" --> HA
    TOC -- "links to" --> ES
    CO -- "summarizes" --> CAT
    CAT -- "contains" --> HA
    CAT -- "contains" --> ES
    CAT -- "contains" --> RH
```
**Sources:** [README.md:26-55](), [data/projects.yaml:7-43]()

## Automated Maintenance

The repository maintains high data quality through three primary scripts:

1.  **`render_readme.py`**: Ensures the README stays in sync with the YAML data.
2.  **`verify_catalog.py`**: Checks for broken links and schema violations, producing files in `reports/`.
3.  **`sync_github_metadata.py`**: Uses the GitHub API to update `stars_snapshot` and `updated_at` fields in the YAML [data/projects.yaml:54-55]().

**Sources:** [scripts/render_readme.py:1-50](), [data/projects.yaml:1-6]()

---

# Page: The Catalog

# The Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/projects.yaml](data/projects.yaml)

</details>



The Catalog is a curated, data-driven collection of 184 resources central to **agent harness engineering** [README.md:5-8](). It prioritizes implementation-first projects, with 100% of the project-specific categories consisting of GitHub repositories [README.md:6-7](). The catalog is defined in `data/projects.yaml` and is structured to decouple the "brain" (LLM) from the "hands" (execution environment) [README.md:3-15]().

## Catalog Structure & Entry Schema

Each entry in the catalog follows a strict YAML schema to ensure consistency across the documentation and automated verification reports.

| Field | Description |
| --- | --- |
| `name` | The project identifier. |
| `repo_url` | The primary source code or resource link. |
| `category` | One of the nine defined harness taxonomies. |
| `summary_en` / `summary_zh` | Bilingual descriptions of the project's role in a harness. |
| `stars_snapshot` | Cached star count for sorting and badges. |
| `why_included` | The specific harness-engineering rationale for the entry. |

**Sources:** [data/projects.yaml:44-57](), [README.md:59-62]()

## Harness Category Overview

The catalog is divided into nine categories that represent the functional layers of a modern agent harness.

### 1. Harness Architecture & Orchestration
Systems that manage agent lifecycles, state transitions, and multi-agent handoffs. Key projects include `DeerFlow` for long-horizon tasks and `LangGraph` for stateful graph-based runtimes [README.md:69-72]().
*   **For details, see [Harness Architecture & Orchestration](#2.1)**

### 2. Execution Substrates & Sandboxing
Isolated compute environments where agents execute code and interact with systems. This includes MicroVM solutions and cloud-native sandboxes like `E2B` or `Daytona`.
*   **For details, see [Execution Substrates & Sandboxing](#2.2)**

### 3. Context & Working-State Engineering
Tools for managing agent memory, session history, and repository mapping. Examples include `claude-mem` and strategies for persistent working state [README.md:32]().
*   **For details, see [Context & Working-State Engineering](#2.3)**

### 4. Protocols, Tool Interfaces & Agent Contracts
Standardized communication layers, such as the **Model Context Protocol (MCP)**, that define how agents interact with tools and external data [README.md:34]().
*   **For details, see [Protocols, Tool Interfaces & Agent Contracts](#2.4)**

### 5. Evaluation, Observability & Governance
A triad of categories focused on reliability:
*   **Evaluation**: Benchmarks like `SWE-bench` for testing agent capabilities.
*   **Observability**: Tools like `Langfuse` for tracking agent traces.
*   **Guardrails**: Security layers to prevent unauthorized actions.
*   **For details, see [Evaluation, Observability & Governance](#2.5)**

### 6. Reference Implementations & Readings
Concrete examples of end-to-end harnesses (e.g., `Aider`, `OpenHands`) and curated industry research from Anthropic and OpenAI [README.md:13-24]().
*   **For details, see [Reference Harness Implementations & Essential Readings](#2.6)**

---

## Conceptual Mapping: From Code to Catalog

The following diagrams illustrate how specific code entities and project implementations bridge the gap between high-level agent concepts and concrete harness engineering.

### Diagram 1: Orchestration & State Management Flow
This diagram maps how orchestration projects in the catalog manage the `entries` defined in the codebase.

```mermaid
graph TD
    subgraph "Harness Architecture [data/projects.yaml]"
        A["DeerFlow [repo: bytedance/deer-flow]"] -->|manages| B["Long-Horizon State"]
        C["LangGraph [repo: langchain-ai/langgraph]"] -->|defines| D["Stateful Graph Nodes"]
        E["Symphony [repo: openai/symphony]"] -->|orchestrates| F["Ticket-driven Workflows"]
    end

    subgraph "Harness Primitives"
        B --- G["Memory Context"]
        D --- H["Checkpointing"]
        F --- I["Isolated Runs"]
    end
```
**Sources:** [data/projects.yaml:45-136](), [README.md:69-75]()

### Diagram 2: Execution & Interface Contracts
This diagram shows the relationship between execution substrates and the protocols that govern them.

```mermaid
graph LR
    subgraph "Execution Substrates"
        J["E2B / CubeSandbox"] -->|provides| K["Secure Sandbox"]
    end

    subgraph "Protocols & Contracts"
        L["Model Context Protocol (MCP)"] -->|standardizes| M["Tool Access"]
        N["PydanticAI [repo: pydantic/pydantic-ai]"] -->|enforces| O["Type-Safe Schemas"]
    end

    K --- M
    M --- O
```
**Sources:** [data/projects.yaml:176-188](), [README.md:33-34]()

---

## Catalog Metrics

The catalog is actively maintained and verified to ensure link health and metadata accuracy.

| Metric | Value |
| --- | --- |
| **Total Resources** | 184 |
| **GitHub-Native Projects** | 159 |
| **Verification Frequency** | Last updated 2026-05-20 |
| **Primary Data Store** | `data/projects.yaml` |

**Sources:** [README.md:5-9](), [data/projects.yaml:4]()

---

# Page: Harness Architecture & Orchestration

# Harness Architecture & Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/projects.yaml](data/projects.yaml)

</details>



This section details the core systems responsible for managing agent lifecycles, state persistence, multi-agent handoffs, and long-horizon task control. In the context of **agent harness engineering**, these projects serve as the "central nervous system" that decouples the LLM reasoning from the infrastructure required to execute and maintain complex workflows [README.md:15-18]().

## Core Concepts

The Harness Architecture & Orchestration category focuses on:
*   **Stateful Runtimes:** Maintaining agent memory and session history across multiple turns [README.md:69-72]().
*   **Multi-Agent Orchestration:** Managing handoffs, delegation, and collaborative task solving [data/projects.yaml:58-62]().
*   **Long-Horizon Control:** Supporting resumability and reliability over extended periods (hours or days) [README.md:20-21]().
*   **Deterministic Workflows:** Wrapping stochastic LLM calls in structured graphs or state machines to ensure predictable behavior [data/projects.yaml:84-88]().

## Key Projects & Implementation Patterns

### Graph-Based & Multi-Agent Orchestration
These systems use structured graphs or actor models to manage how agents interact and how state flows between nodes.

| Project | Key Code Entities / Patterns | Harness Role |
| :--- | :--- | :--- |
| **LangGraph** | `StateGraph`, `Nodes`, `Edges` | Provides a graph-based runtime for resilient stateful agents [data/projects.yaml:84-88](). |
| **AutoGen** | `ConversableAgent`, `GroupChat` | Facilitates multi-agent interaction and conversational orchestration [data/projects.yaml:58-62](). |
| **OpenAI Agents SDK** | `Handoffs`, `Swarm` patterns | Lightweight framework for production handoff patterns [data/projects.yaml:110-114](). |

### Ticket-Driven & Task-Oriented Harnesses
Advanced harnesses like **Symphony** and **Archon** treat agent tasks as managed work units, often integrated with external tracking systems.

*   **Symphony:** Implements a "ticket-driven" orchestration layer. It transforms project-level work into isolated autonomous implementation runs, effectively acting as a control plane for agents [data/projects.yaml:123-127]().
*   **Archon:** A workflow engine specifically for coding agents. It utilizes YAML-defined phases, isolated worktrees, and "validation gates" to make coding workflows deterministic and repeatable [data/projects.yaml:150-154]().

### Long-Horizon Super-Agents
Projects like **DeerFlow** and **deepagents** focus on the infrastructure needed for "deep" agents that operate over long durations.

*   **DeerFlow:** Integrates memory, tools, subagents, and sandboxes into a single super-agent harness [data/projects.yaml:45-49]().
*   **deepagents:** A reference implementation for tool-using agents that require planning and subagent coordination [data/projects.yaml:137-141]().

---

## Orchestration Data Flow

The following diagram illustrates how a modern harness (e.g., Symphony or Archon) bridges the gap between high-level user intent and the low-level execution substrate.

**Diagram: Intent to Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent / GitHub Issue"]
    end

    subgraph "Harness Orchestration Layer (Code Entity Space)"
        TicketManager["Symphony TicketManager"]
        PhaseRunner["Archon YAML PhaseRunner"]
        StateStore["LangGraph Checkpointer / StateGraph"]
        
        UserIntent -->|"Triggers"| TicketManager
        TicketManager -->|"Initializes"| PhaseRunner
        PhaseRunner -->|"Reads/Writes"| StateStore
    end

    subgraph "Execution Substrate"
        Sandbox["CubeSandbox / E2B Runtime"]
        PhaseRunner -->|"Executes Tool"| Sandbox
    end
```
**Sources:** [data/projects.yaml:72-75](), [data/projects.yaml:84-88](), [data/projects.yaml:123-131](), [data/projects.yaml:150-158]()

---

## Technical Comparison of Harness Runtimes

The catalog distinguishes between lightweight SDKs and full-scale runtimes based on their handling of state and management features.

| Feature | Agno | PydanticAI | Semantic Kernel |
| :--- | :--- | :--- | :--- |
| **Primary Focus** | Operational scaling and management [data/projects.yaml:71-75]() | Type-safe schema contracts [data/projects.yaml:176-180]() | Enterprise-grade plugin patterns [data/projects.yaml:97-101]() |
| **State Handling** | Runtime management at scale | Strong Pydantic-based typing | Structured orchestration |
| **Target Use Case** | Large-scale agent deployments | Reliable tool interfaces | Production enterprise apps |

---

## Agent Lifecycle Management

The harness is responsible for the transition between different agent states. This is often implemented via a "Harness Loop" that manages the transition from planning to execution and finally to validation.

**Diagram: The Harness Control Loop**
```mermaid
stateDiagram-v2
    [*] --> "Idle"
    "Idle" --> "Planning": "New Task (Symphony Ticket)"
    
    state "Execution Loop" as Loop {
        "Planning" --> "ToolCall": "Select Tool"
        "ToolCall" --> "Observation": "Execute in Sandbox"
        "Observation" --> "Planning": "Update State"
    }
    
    "Observation" --> "Validation": "Task Complete"
    "Validation" --> "Idle": "Approval (Claude Code auto mode)"
    "Validation" --> "Planning": "Correction Required"
```
**Sources:** [README.md:15-16](), [data/projects.yaml:123-127](), [data/projects.yaml:150-154]()

### Key Implementation Pointers
*   **Handoffs:** Managed via the `OpenAI Agents SDK` using specific handoff primitives [data/projects.yaml:110-114]().
*   **Validation Gates:** Implemented in `Archon` to prevent agent "hallucination loops" in coding tasks [data/projects.yaml:150-154]().
*   **Memory Integration:** `DeerFlow` provides a unified interface for subagents to access long-term memory [data/projects.yaml:45-49]().

**Sources:**
* [README.md:12-24]()
* [README.md:64-81]()
* [data/projects.yaml:7-11]()
* [data/projects.yaml:44-163]()
* [data/projects.yaml:176-188]()

---

# Page: Execution Substrates & Sandboxing

# Execution Substrates & Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/projects.yaml](data/projects.yaml)

</details>



The **Execution Substrates & Sandboxing** category focuses on the isolated compute environments where agents execute code, perform tool calls, and interact with operating system primitives. Unlike traditional application runtimes, agent sandboxes must handle untrusted code execution while providing high-fidelity access to filesystems, network stacks, and package managers [data/projects.yaml:16-19]().

## Architectural Overview

In a harness-first architecture, the "Execution Substrate" is decoupled from the LLM "Brain." The harness manages the lifecycle of these environments, often employing snapshot/restore patterns to ensure repeatability and safety.

### Conceptual Data Flow
This diagram illustrates how a Harness Orchestrator (e.g., `DeerFlow` or `Symphony`) interacts with the execution layer to perform work.

**Title: Agent-to-Sandbox Execution Flow**
```mermaid
graph TD
    subgraph "Harness Control Plane"
        A["Orchestrator (e.g., DeerFlow)"]
        B["Context Manager"]
    end

    subgraph "Execution Substrate"
        C["Sandbox Manager (e.g., CubeSandbox)"]
        D["MicroVM / Container"]
        E["Ephemeral Filesystem"]
    end

    A -- "request_execution()" --> C
    C -- "provision()" --> D
    D -- "write/read" --> E
    B -- "mount_workspace()" --> E
    D -- "return_result" --> A
```
**Sources:** [data/projects.yaml:45-49](), [data/projects.yaml:123-127](), [README.md:15-16]()

---

## Sandbox Implementation Patterns

The catalog identifies several distinct implementation patterns for agent sandboxing, ranging from local MicroVMs to cloud-native managed environments.

### 1. MicroVM & Hypervisor-Based Isolation
These projects prioritize hardware-level isolation to prevent "jailbreaking" from the agent-generated code to the host system.

*   **CubeSandbox**: Provides high-performance, isolated environments specifically for LLM-generated code execution [data/projects.yaml:328-333]().
*   **Arrakis**: A sandbox implementation designed for secure tool execution [data/projects.yaml:356-361]().

### 2. Cloud-Native & API-Driven Sandboxes
These platforms provide "Sandbox-as-a-Service," allowing harnesses to spin up environments via REST APIs or SDKs without managing local infrastructure.

*   **E2B (Code Interpreter SDK)**: Provides cloud-based sandboxes for AI agents, optimized for long-running tasks and complex tool use [data/projects.yaml:300-305]().
*   **Daytona**: An open-source development environment manager that serves as a substrate for agent workspaces [data/projects.yaml:314-319]().

### 3. Kubernetes & Container Runtimes
Focuses on orchestrating sandboxes within existing cluster infrastructure.

*   **Kube-Sandbox**: A Kubernetes-native approach to managing ephemeral execution environments [data/projects.yaml:363-368]().
*   **Dobby**: A lightweight sandbox container for code execution [data/projects.yaml:426-431]().

---

## Technical Comparison of Substrates

| Project | Substrate Type | Key Feature | Catalog Tag |
| :--- | :--- | :--- | :--- |
| **E2B** | Cloud / Firecracker | Managed lifecycle, multi-language | `cloud`, `runtime` |
| **CubeSandbox** | Local / MicroVM | High-performance isolation | `microvm`, `security` |
| **Daytona** | Dev Environment | Workspace management | `dev-env`, `infrastructure` |
| **Arrakis** | Security-focused | Tool execution isolation | `security`, `tool-execution` |
| **OpenHands Runtime** | Container-based | Integrated with SWE-agent workflows | `runtime`, `docker` |

**Sources:** [data/projects.yaml:300-440](), [README.md:300-350]()

---

## Snapshot & Restore Patterns

A critical requirement for "Harness Engineering" is the ability to checkpoint the state of an execution environment. This allows for:
1.  **Evaluation Branching**: Testing multiple agent strategies from the exact same starting state.
2.  **Error Recovery**: Reverting a filesystem to a known-good state after a destructive agent command.
3.  **Long-Horizon Resumability**: Pausing an agent run and resuming it days later without losing the environment state [README.md:20-21]().

**Title: State Persistence in Harness Runtimes**
```mermaid
sequenceDiagram
    participant H as "Harness (e.g., Archon)"
    participant S as "Sandbox (e.g., E2B)"
    participant V as "Version Control / Snapshot"

    H->>S: "exec_command('pip install ...')"
    S-->>H: "success"
    H->>V: "create_snapshot(id='env_ready')"
    Note over H,V: Snapshot stored in projects.yaml context
    H->>S: "exec_command('rm -rf /')"
    H->>S: "restore_snapshot('env_ready')"
    S-->>H: "state_restored"
```
**Sources:** [data/projects.yaml:150-154](), [data/projects.yaml:300-305](), [README.md:15-17]()

---

## Catalog Reference: Execution Substrates

The following entries from `data/projects.yaml` represent the core of this category:

| Name | Repo URL | Summary |
| :--- | :--- | :--- |
| **E2B** | [github.com/e2b-dev/code-interpreter](https://github.com/e2b-dev/code-interpreter) | Cloud sandboxes for AI agents with long-running execution. |
| **CubeSandbox** | [github.com/al-one/CubeSandbox](https://github.com/al-one/CubeSandbox) | High-performance isolated environment for code execution. |
| **Daytona** | [github.com/daytonaio/daytona](https://github.com/daytonaio/daytona) | Open-source dev environment manager for agent workspaces. |
| **Arrakis** | [github.com/Arrakis-Sandbox/Arrakis](https://github.com/Arrakis-Sandbox/Arrakis) | Secure sandbox for agent tool execution. |
| **Kube-Sandbox** | [github.com/muyu-p/kube-sandbox](https://github.com/muyu-p/kube-sandbox) | Kubernetes-native execution sandbox for agents. |

**Sources:** [data/projects.yaml:300-368]()

---

# Page: Context & Working-State Engineering

# Context & Working-State Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh.md](README_zh.md)
- [data/projects.yaml](data/projects.yaml)

</details>



The **Context & Working-State Engineering** category focuses on the management of an agent's internal cognitive state and its external interaction history. Unlike simple stateless prompting, harness engineering in this domain involves the sophisticated curation of session history, persistent memory management, and the mapping of complex environments (like large code repositories) into a format the model can navigate effectively.

### Core Components of Context Engineering

Context engineering bridges the gap between raw data and the model's limited context window. This involves three primary technical pillars:
1.  **Memory Management**: Strategies for long-term storage and retrieval of past interactions.
2.  **Working-State Persistence**: Maintaining a consistent "scratchpad" or file-based state across multiple turns.
3.  **Environment Mapping**: Structural representation of external systems (e.g., repository trees) to guide agent exploration.

| Project | Key Focus | Harness Primitive |
| :--- | :--- | :--- |
| **claude-mem** | Long-term memory | Persistent session history |
| **context-space** | Context optimization | Token management & pruning |
| **planning-with-files** | Working state | File-based state persistence |
| **repo-map** | Environment mapping | Structural repository indexing |

**Sources:**
- [data/projects.yaml:12-15]()
- [README_zh.md:48-48]()

---

### Implementation Data Flow: From Natural Language to Code Space

The following diagram illustrates how context engineering tools transform natural language requirements into structured code entities that the agent can manipulate. This process relies on mapping the high-level intent to specific file-system states and memory slots.

**Context Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent / Task Description"]
        SessionHistory["Conversation History (Messages)"]
    end

    subgraph "Context Engineering Layer"
        direction TB
        CM["claude-mem (Persistent Memory)"]
        CS["context-space (Token Pruning)"]
        RM["repo-map (Structural Index)"]
    end

    subgraph "Code Entity Space"
        direction LR
        WorkingFiles["Working State (Files/Worktrees)"]
        SymbolTable["Symbol Definitions (LSP/Ctags)"]
        MemoryStore["Memory SQLite/Vector DB"]
    end

    UserIntent --> CM
    SessionHistory --> CS
    RM --> SymbolTable
    CM --> MemoryStore
    CS --> WorkingFiles
    WorkingFiles --> RM
```

**Sources:**
- [README_zh.md:15-16]()
- [data/projects.yaml:201-220]()

---

### Key Strategies and Tools

#### 1. Repository Mapping & Indexing
To handle large-scale codebases, harnesses use "repo-mapping" strategies. This involves creating a condensed summary of the repository structure, often using tools like `ctags` or LSP-based symbol extraction, to provide the agent with a "map" before it begins reading individual files.

#### 2. Persistent Working State
Projects like `planning-with-files` emphasize that the agent's "truth" should reside in the file system or a dedicated worktree rather than just the conversation history. This allows the harness to recover the agent's state even if the session is interrupted.

#### 3. Token & Context Optimization
`context-space` and similar utilities implement algorithms to prune irrelevant history or compress past turns, ensuring that the most critical information remains within the model's attention span without exceeding token limits.

**State Management Architecture**
```mermaid
sequenceDiagram
    participant Agent as "Agent (LLM)"
    participant Harness as "Harness (Context Manager)"
    participant State as "Working State (FileSystem)"
    participant Mem as "Memory (claude-mem)"

    Agent->>Harness: Request: "Update feature X"
    Harness->>Mem: Fetch relevant past context
    Mem-->>Harness: Returns memory_slots
    Harness->>State: Inspect current file_tree
    State-->>Harness: Returns repo_map
    Harness->>Agent: Constructed Prompt (Map + Memory + Files)
    Agent->>State: Write changes to files
    State-->>Harness: Trigger state_updated
    Harness->>Mem: Update persistent memory
```

**Sources:**
- [data/projects.yaml:201-235]()
- [README_zh.md:20-21]()

---

### Catalog Entries in this Category

The following entries from `data/projects.yaml` represent the current state of the art in context and working-state engineering within the harness ecosystem.

| Project | Repository URL | Summary |
| :--- | :--- | :--- |
| **claude-mem** | [GitHub](https://github.com/anthropics/claude-mem) | Implementation of persistent memory for Claude-based agents. |
| **context-space** | [GitHub](https://github.com/ContextSpace/context-space) | Framework for managing and optimizing large context windows. |
| **planning-with-files** | [GitHub](https://github.com/approximatelabs/planning-with-files) | Strategy for agents to use files as primary working state for complex planning. |
| **repo-map** | [GitHub](https://github.com/paul-gauthier/aider) | (Aider component) Structural repository indexing for context efficiency. |

**Sources:**
- [data/projects.yaml:201-240]()
- [README_zh.md:88-100]() (Reference to state management patterns)

---

### Technical Considerations for Harness Developers

When implementing context engineering, developers must address:
*   **State Drift**: Ensuring the LLM's internal "mental model" of the code matches the actual state on disk ([README_zh.md:20-21]()).
*   **Context Fragmentation**: Preventing the loss of critical information during history pruning ([data/projects.yaml:210-215]()).
*   **Search vs. Map**: Deciding when to provide a structural map of the repo versus when to let the agent perform keyword searches ([data/projects.yaml:220-225]()).

**Sources:**
- [data/projects.yaml:12-15]()
- [README_zh.md:15-23]()

---

# Page: Protocols, Tool Interfaces & Agent Contracts

# Protocols, Tool Interfaces & Agent Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/projects.yaml](data/projects.yaml)

</details>



This section details the **Protocols, Tool Interfaces & Agent Contracts** category of the Awesome Agent Harness catalog. These resources represent the standardized communication layers that allow agents to interact with tools, environments, and other agents without tight coupling to specific vendor APIs.

## Purpose and Scope

In agent harness engineering, protocols serve as the "connective tissue" [README.md:15-19](). By standardizing how an LLM (the brain) requests an action and how a tool (the hand) returns a result, developers can build swappable toolkits and resilient agentic workflows. This category covers:
*   **Model Context Protocol (MCP)**: A universal standard for connecting AI models to data sources and tools.
*   **Agent Contracts**: Formats like `AGENTS.md` and `AGENT.md` that define agent capabilities for discovery.
*   **Communication Protocols**: Standardized APIs for agent-to-client and agent-to-tool messaging.
*   **Gateway Layers**: Unified interfaces for multi-model and multi-tool management.

## Protocol Data Flow

The following diagram illustrates how protocols like MCP and ACP bridge the gap between the high-level agent logic and the low-level tool execution within a harness.

### Harness Communication Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent"] --> B["Agent Logic (LLM)"]
    end

    subgraph "Protocol & Contract Layer"
        B --> C{"MCP Client"}
        C -- "JSON-RPC" --> D["MCP Server"]
        B -- "Capability Discovery" --> E["AGENT.md / AGENTS.md"]
    end

    subgraph "Code Entity Space"
        D --> F["Tool Implementation (Python/TS)"]
        F --> G["External Resource / Sandbox"]
        H["LiteLLM Gateway"] --> B
    end

    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-dasharray: 5 5
```
**Sources:** [data/projects.yaml:313-360](), [README.md:19-21]()

## Key Implementation Standards

### 1. Model Context Protocol (MCP)
MCP is the primary standard represented in this category for decoupling tool servers from the LLM harness. It allows a single server implementation to serve multiple different agent frameworks.

*   **MCP SDKs**: Official implementations in Python and TypeScript provide the base classes for building servers and clients [data/projects.yaml:313-324]().
*   **MCP Servers**: Community-driven repositories like `mcp-servers` provide pre-built connectors for filesystems, databases, and APIs [data/projects.yaml:325-330]().

### 2. Agent Discovery Contracts
These are documentation-as-code standards that allow a harness to automatically understand what an agent or tool is capable of.

| Format | Role | Source |
| :--- | :--- | :--- |
| `AGENTS.md` | Standard for describing agent capabilities, requirements, and interfaces in a repository. | [data/projects.yaml:343-348]() |
| `AGENT.md` | A specialized contract format for agent discovery and interoperability. | [data/projects.yaml:349-354]() |

### 3. Agent Client Protocol (ACP)
The **Agent Client Protocol (ACP)** defines a standard API for interacting with AI agents, ensuring that different client applications can talk to different agent backends through a unified interface [data/projects.yaml:355-360]().

## Gateway and Interface Layers

Standardization also occurs at the model interface level, where tools like **LiteLLM** provide a "harness-ready" gateway.

### Model-Tool Interaction via LiteLLM
```mermaid
graph LR
    subgraph "Harness Code"
        A["Agent Loop"] -- "Unified API Call" --> B["LiteLLM Proxy"]
    end

    subgraph "Gateway Logic"
        B -- "auth_handler" --> C["Provider Selection"]
        B -- "schema_converter" --> D["Tool Call Formatting"]
    end

    subgraph "Downstream Providers"
        C --> E["OpenAI / Anthropic / Gemini"]
        D --> F["MCP Server / Custom Tool"]
    end
```
**Sources:** [data/projects.yaml:331-336](), [README.md:19-21]()

## Catalog Entries: Protocols & Contracts

The following projects are categorized under `Protocols, Tool Interfaces & Agent Contracts` within the harness ecosystem.

| Project | Role | Why Included |
| :--- | :--- | :--- |
| **MCP SDK (Python/TS)** | Protocol | Foundation for the Model Context Protocol ecosystem. [data/projects.yaml:313-324]() |
| **LiteLLM** | Gateway | Standardizes 100+ LLMs into a single OpenAI-compatible harness interface. [data/projects.yaml:331-336]() |
| **mcp-servers** | Implementation | Reference implementations of tool servers using MCP. [data/projects.yaml:325-330]() |
| **AGENTS.md** | Contract | Standardizes how agentic capabilities are documented for machine reading. [data/projects.yaml:343-348]() |
| **ACP (Agent Client Protocol)** | Protocol | Focuses on the client-to-agent communication boundary. [data/projects.yaml:355-360]() |
| **FastMCP** | Tooling | High-level framework for building MCP servers with minimal boilerplate. [data/projects.yaml:337-342]() |

**Sources:** [data/projects.yaml:313-360](), [README.md:50-50]()

## Integration in the Harness
Protocols are rarely used in isolation. They are typically integrated into the **Harness Architecture & Orchestration** layer [Section 2.1] to facilitate communication with **Execution Substrates & Sandboxing** [Section 2.2]. For example, a `DeerFlow` harness [data/projects.yaml:45-57]() may use an MCP client to execute code within an `E2B` sandbox [data/projects.yaml:237-242]().

**Sources:** [data/projects.yaml:20-23](), [data/projects.yaml:45-57](), [data/projects.yaml:237-242]()

---

# Page: Evaluation, Observability & Governance

# Evaluation, Observability & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/projects.yaml](data/projects.yaml)

</details>



This page details the three critical categories of the agent harness ecosystem focused on measuring performance, monitoring runtime behavior, and enforcing safety constraints. These components form the feedback loop and control layer of the harness, ensuring that the "brain" (LLM) operates effectively and safely within its "hands" (execution environment).

## Evaluation Harnesses & Benchmarks

Evaluation in the context of agent harnesses shifts from static multiple-choice questions to dynamic, environment-based performance measurement. These tools provide the infrastructure to run agents against standardized tasks, verify their outputs through code execution, and calculate success rates on long-horizon objectives.

### Core Benchmarking Logic

Evaluation harnesses typically implement a loop that initializes a sandbox, injects a task (e.g., a GitHub issue), and monitors the agent's attempts to resolve it.

| Project | Purpose | Key Metric |
| :--- | :--- | :--- |
| **SWE-bench** | Software Engineering evaluation | Resolved GitHub Issues |
| **lm-evaluation-harness** | Model capability baseline | Task-specific Accuracy |
| **Promptfoo** | Prompt & Output testing | Test Case Pass Rate |
| **AgentBench** | Multi-domain agent reasoning | Comprehensive Score |

### Data Flow: SWE-bench Evaluation
The following diagram illustrates how an evaluation harness like `SWE-bench` interacts with the agent and the execution substrate.

**SWE-bench Evaluation Flow**
```mermaid
graph TD
    subgraph "Harness Space"
        A["Evaluation Runner"] -- "init_task(instance_id)" --> B["Sandbox Manager"]
        A -- "get_prompt()" --> C["Agent Harness"]
    end

    subgraph "Execution Space"
        B -- "docker_run" --> D["Isolated Environment"]
        D -- "apply_patch" --> E["Codebase State"]
    end

    subgraph "Agent Space"
        C -- "execute_tool()" --> D
        D -- "tool_output" --> C
    end

    C -- "submit_fix()" --> A
    A -- "run_tests()" --> D
    D -- "test_results" --> A
    A -- "calculate_score" --> F["Benchmark Report"]
```

**Sources:**
- `data/projects.yaml:26-27` (Category definition)
- `data/projects.yaml:495-507` (SWE-bench entry)
- `data/projects.yaml:508-520` (lm-evaluation-harness entry)
- `data/projects.yaml:521-533` (Promptfoo entry)

---

## Observability & Reliability Operations

Observability for agents goes beyond standard application logging. It requires tracking the "chain of thought," tool call latencies, token consumption per task, and the state transitions of the agent's working memory.

### Key Observability Tools
*   **Langfuse / AgentOps:** Specialized in tracing complex agentic flows and multi-step reasoning traces.
*   **Arize Phoenix:** Provides evaluation-driven observability, allowing for real-time monitoring of agent performance against "gold" datasets.
*   **OpenLLMetry:** An OpenTelemetry-based extension for standardized LLM and agent instrumentation.

### System Integration
Observability is usually implemented as a middleware or decorator layer within the harness that intercepts calls between the `AgentLoop` and the `LLMClient`.

**Observability Instrumentation Mapping**
```mermaid
graph LR
    subgraph "Harness Code Entities"
        H["AgentLoop"] -- "call" --> T["ToolExecutor"]
        H -- "request" --> L["LLMClient"]
    end

    subgraph "Observability Layer (Langfuse/OpenLLMetry)"
        O["TraceExporter"]
        S["SpanProcessor"]
    end

    H -. "wrap_with_tracing" .-> S
    T -. "instrument_tool" .-> S
    L -. "capture_tokens" .-> S
    S --> O
    O --> DB[("Observability Backend")]
```

**Sources:**
- `data/projects.yaml:28-31` (Category definition)
- `data/projects.yaml:690-702` (Langfuse entry)
- `data/projects.yaml:703-715` (AgentOps entry)
- `data/projects.yaml:729-741` (OpenLLMetry entry)
- `README.md:36-36` (Observability category reference)

---

## Guardrails, Security & Governance

Governance layers act as the "immune system" of the agent harness. They sit between the agent's intent and the execution environment to prevent prompt injections, data exfiltration, or destructive command execution.

### Implementation Patterns
1.  **Input Filtering:** Detecting malicious intent in prompts before they reach the model.
2.  **Output Verification:** Validating that the generated tool calls or code snippets conform to safety schemas.
3.  **Human-in-the-loop (HITL):** Gates that require explicit approval for high-risk actions (e.g., `rm -rf`, `git push`).

### Catalog Highlights

| Project | Governance Role | Implementation |
| :--- | :--- | :--- |
| **Guardrails AI** | Output Validation | Pydantic-based schema enforcement |
| **NeMo Guardrails** | Dialogue & Safety | Programmable rails for bot behavior |
| **Llama Guard** | Content Safety | Classifier-based input/output filtering |
| **Promptic** | Reliability | Minimalist Pydantic-driven agent contracts |

**Governance Flow: Validation Gates**
```mermaid
graph TD
    subgraph "Natural Language Space"
        I["User Prompt"]
        O["LLM Response"]
    end

    subgraph "Governance Entities"
        V["InputGuard (Llama Guard)"]
        S["SchemaValidator (Guardrails AI)"]
        H["HITLGate (Approval Required)"]
    end

    subgraph "Code Entity Space"
        E["ToolExecutor.run()"]
    end

    I --> V
    V -- "safe" --> O
    O --> S
    S -- "valid_tool_call" --> H
    H -- "approved" --> E
```

**Sources:**
- `data/projects.yaml:32-35` (Category definition)
- `data/projects.yaml:817-829` (Guardrails AI entry)
- `data/projects.yaml:830-842` (NeMo Guardrails entry)
- `data/projects.yaml:843-855` (Llama Guard entry)
- `README.md:16-16` (Claude Code auto mode for approval delegation)

---

## Summary Table: Operational Harness Components

| Category | Primary Function | Example Projects |
| :--- | :--- | :--- |
| **Evaluation** | Measuring "How well does it work?" | `SWE-bench`, `AgentBench`, `Promptfoo` |
| **Observability** | Answering "What is it doing right now?" | `Langfuse`, `AgentOps`, `Arize Phoenix` |
| **Governance** | Enforcing "What is it allowed to do?" | `Guardrails AI`, `NeMo Guardrails`, `Llama Guard` |

**Sources:**
- `data/projects.yaml:24-35` (Catalog categories)
- `README.md:51-53` (Category entry counts)

---

# Page: Reference Harness Implementations & Essential Readings

# Reference Harness Implementations & Essential Readings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/projects.yaml](data/projects.yaml)

</details>



This section covers the final two categories of the Awesome Agent Harness catalog: **Reference Harness Implementations** and **Essential Readings & Ecosystem Maps**. While previous sections focused on individual primitives (sandboxing, protocols, observability), these categories represent the synthesis of those components into end-to-end autonomous systems and the foundational theory that governs their design.

## Reference Harness Implementations

Reference implementations are concrete, production-ready systems that demonstrate how to integrate various harness primitives—such as sandboxed execution, context management, and protocol adherence—into a unified agent loop. These projects serve as the "gold standard" for building autonomous software engineers and general-purpose agents.

### Core Architecture Patterns
Most reference implementations in this category follow a "Loop-Sandbox-Tool" architecture. The harness maintains a persistent loop that manages state, sends prompts to the LLM, parses tool calls, and executes them within a secure substrate.

| Project | Key Harness Features | Primary Use Case |
| :--- | :--- | :--- |
| **Aider** | Git-integrated worktrees, repository mapping, and "architect" mode. | CLI-based pair programming. |
| **OpenHands** | Docker-based sandboxing, event-stream architecture, and multi-tool environment. | General autonomous software engineering. |
| **SWE-agent** | Specialized "Agent-Computer Interface" (ACI) with custom shell commands. | Solving GitHub issues (SWE-bench). |
| **GptPilot** | Multi-step coding workflows with human-in-the-loop checkpoints. | Full-stack application scaffolding. |

### Data Flow in Reference Implementations
The following diagram illustrates the typical data flow within a reference harness like `OpenHands` or `SWE-agent`, moving from high-level natural language requirements to low-level code entity manipulation.

**Harness Data Flow: From Intent to Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Task / Issue Description"]
        Planner["Harness Planner Loop"]
    end

    subgraph "Harness Logic (Python/TS)"
        State["State Manager (Session History)"]
        Parser["Output Parser (Tool Call Extraction)"]
        Router["Action Router"]
    end

    subgraph "Code Entity Space (Sandbox)"
        Filesystem["Project Worktree (/workspace)"]
        Shell["Interactive Shell (bash)"]
        LSP["Language Server Protocol (Analysis)"]
    end

    Input --> Planner
    Planner <--> State
    Planner --> Parser
    Parser --> Router
    Router --> Shell
    Router --> Filesystem
    Shell --> LSP
    LSP --> State
```
**Sources:** `data/projects.yaml:410-450`(), `README.md:12-24`()

## Essential Readings & Ecosystem Maps

The "Essential Readings" category provides the theoretical and empirical foundation for harness engineering. This includes the "Featured Harness Blogs" from industry leaders like Anthropic and OpenAI, which define the terminology used throughout this repository.

### Featured Harness Blogs
These readings are prioritized because they establish the "Harness vs. Framework" distinction and provide evidence-based strategies for improving agent reliability through infrastructure rather than just model fine-tuning.

*   **Anthropic: Scaling Managed Agents** - Introduces the meta-harness architecture for decoupling the "brain" (LLM) from the "hands" (execution environment) [README.md:15-15]().
*   **OpenAI: Harness Engineering** - A field report on building reliable agent-first software via constraints and verification [README.md:17-17]().
*   **LangChain: Improving Deep Agents** - Demonstrates that harness-level improvements (e.g., better tool definitions, state management) can move benchmark performance more than model upgrades [README.md:22-22]().
*   **Inngest: Your Agent Needs a Harness, Not a Framework** - Argues for reliability-first infrastructure (queues, retries, state persistence) over high-level abstractions [README.md:24-24]().

### Ecosystem Mapping
The ecosystem maps within the catalog (e.g., "AI Engineering Landscape", "The Agentic Stack") help developers navigate the rapidly evolving landscape of tool-use protocols and execution substrates.

**Mapping Concepts to Code Categories**
```mermaid
graph LR
    subgraph "Harness Primitives"
        P1["State Management"]
        P2["Sandboxing"]
        P3["Tool Protocols"]
    end

    subgraph "Code Implementation (data/projects.yaml)"
        C1["category: context-working-state-engineering"]
        C2["category: execution-substrates-sandboxing"]
        C3["category: protocols-tool-interfaces-agent-contracts"]
    end

    subgraph "Reference Implementations"
        R1["category: reference-harness-implementations"]
    end

    P1 --- C1
    P2 --- C2
    P3 --- C3
    C1 & C2 & C3 --> R1
```
**Sources:** `data/projects.yaml:12-43`(), `README.md:45-55`()

## Summary of Reference Projects
The following table highlights the most impactful reference implementations currently tracked in the catalog.

| Project Name | Stars (Snapshot) | Why Included |
| :--- | :---: | :--- |
| **Aider** | 31,528 | High-performance repo-mapping and editing harness. |
| **OpenHands** | 28,492 | Leading open-source autonomous agent harness with robust sandboxing. |
| **SWE-agent** | 15,302 | Research-grade harness demonstrating the power of specialized ACI. |
| **MetaGPT** | 44,129 | Multi-agent harness focusing on software company role simulations. |
| **Devin (Open Source Alts)** | Varies | Implementations like `OpenDevin` (now OpenHands) that replicate SOTA autonomous capabilities. |

**Sources:** `data/projects.yaml:410-500`(), `README.md:64-100`()

---

# Page: Tooling & Automation

# Tooling & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/verification/2026-04-08.md](reports/verification/2026-04-08.md)
- [scripts/render_readme.py](scripts/render_readme.py)
- [scripts/sync_github_metadata.py](scripts/sync_github_metadata.py)
- [scripts/verify_catalog.py](scripts/verify_catalog.py)

</details>



The **Awesome Agent Harness** repository employs a data-driven pipeline to manage its curated catalog. Rather than manually editing Markdown files, maintainers update a central YAML database, and a suite of Python scripts handles documentation rendering, integrity verification, and metadata synchronization.

This automation ensures that the bilingual READMEs stay in sync, GitHub star counts remain fresh, and all links are periodically checked for rot.

## Pipeline Overview

The automation pipeline revolves around `data/projects.yaml` [scripts/render_readme.py:12-12](). The following diagram illustrates the flow of data from the source YAML through the various scripts to the final output artifacts.

### Data Flow & System Components
```mermaid
graph TD
    subgraph "Natural Language Space"
        PY["data/projects.yaml"]
        RM_EN["README.md"]
        RM_ZH["README_zh.md"]
        REPORTS["reports/verification/*.md"]
    end

    subgraph "Code Entity Space (scripts/)"
        SYNC["sync_github_metadata.py"]
        VERIFY["verify_catalog.py"]
        RENDER["render_readme.py"]
    end

    subgraph "External Sources"
        GH_API["GitHub API / gh CLI"]
        WEB["External URLs"]
    end

    PY -->|"loads data"| SYNC
    GH_API -->|"provides metadata"| SYNC
    SYNC -->|"updates stars/dates"| PY

    PY -->|"validates schema"| VERIFY
    VERIFY -->|"checks reachability"| WEB
    VERIFY -->|"generates"| REPORTS

    PY -->|"reads entries"| RENDER
    RENDER -->|"generates EN"| RM_EN
    RENDER -->|"generates ZH"| RM_ZH
    
    VERIFY -.->|"calls render_readmes()"| RENDER
```
**Sources:** [scripts/render_readme.py:11-15](), [scripts/verify_catalog.py:17-27](), [scripts/sync_github_metadata.py:19-21]()

---

## Core Automation Scripts

### 3.1. render_readme.py — Documentation Generator
This script is the primary renderer for the repository. It transforms the structured data in `projects.yaml` into the user-facing `README.md` (English) and `README_zh.md` (Chinese). 

Key responsibilities include:
*   **Bilingual Rendering:** Generating synchronized documentation in two languages [scripts/render_readme.py:118-118]().
*   **Star Badges:** Converting numeric star counts into visual Shields.io badges [scripts/render_readme.py:106-115]().
*   **Deterministic Sorting:** Sorting entries by star count (descending) within their respective categories [scripts/render_readme.py:84-84]().
*   **Featured Blogs:** Promoting specific high-value readings to the "Featured Harness Blogs" section [scripts/render_readme.py:89-98]().

For details, see [render_readme.py — Documentation Generator](#3.1).

### 3.2. verify_catalog.py — Integrity & Link Checker
The verification script acts as a gatekeeper for data quality. It is used both locally by maintainers and in CI/CD environments to ensure the catalog meets strict structural and health standards.

Key responsibilities include:
*   **Schema Validation:** Ensuring every entry contains the `REQUIRED_ENTRY_FIELDS` [scripts/verify_catalog.py:112-115]().
*   **URL Health:** Using a `ThreadPoolExecutor` to perform multi-threaded reachability checks on all links [scripts/verify_catalog.py:179-182]().
*   **Ratio Enforcement:** Verifying that at least 90% of entries in project categories are hosted on GitHub [scripts/verify_catalog.py:154-158]().
*   **Report Generation:** Outputting detailed Markdown reports to `reports/verification/` [scripts/verify_catalog.py:27-27]().

For details, see [verify_catalog.py — Integrity & Link Checker](#3.2).

### 3.3. sync_github_metadata.py — Metadata Sync
This script keeps the catalog's metrics current by interfacing with the GitHub ecosystem. It ensures that the `stars_snapshot` and `updated_at` fields reflect the actual state of the upstream repositories.

Key responsibilities include:
*   **API Integration:** Fetching data via the GitHub API with a fallback to the `gh` CLI for local environments [scripts/sync_github_metadata.py:88-102]().
*   **Status Tracking:** Detecting if a repository has been archived or made private [scripts/sync_github_metadata.py:163-166]().
*   **License Normalization:** Extracting and standardizing SPDX license identifiers [scripts/sync_github_metadata.py:105-109]().
*   **In-place Updates:** Modifying `projects.yaml` while maintaining a deterministic sort order [scripts/sync_github_metadata.py:170-183]().

For details, see [sync_github_metadata.py — Metadata Sync](#3.3).

---

## Automation Logic & Constraints

The tooling enforces several logic constraints to maintain the "Awesome" list's quality bar. The following diagram maps these logical checks to the functions and variables defined in the scripts.

### Logic Mapping: Natural Language to Code Entities
| Constraint / Requirement | Code Entity (Function/Variable) | File Path |
| :--- | :--- | :--- |
| **Minimum Quality Bar** | `REQUIRED_ENTRY_FIELDS` | [scripts/render_readme.py:25-35]() |
| **Bilingual Support** | `render_readmes(catalog)` | [scripts/render_readme.py:118-118]() |
| **GitHub Dominance** | `github_ratio(entries)` | [scripts/render_readme.py:66-70]() |
| **Link Health** | `check_url(url, timeout)` | [scripts/verify_catalog.py:44-44]() |
| **Stale Detection** | `threshold = today - timedelta(days=365)` | [scripts/verify_catalog.py:130-131]() |
| **API Resilience** | `fetch_repo_with_retry(owner, repo, token)` | [scripts/sync_github_metadata.py:88-88]() |

**Sources:** [scripts/render_readme.py:25-118](), [scripts/verify_catalog.py:44-131](), [scripts/sync_github_metadata.py:88-88]()

---

# Page: render_readme.py — Documentation Generator

# 3.1. render_readme.py — Documentation Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/render_readme.py](scripts/render_readme.py)

</details>



The `render_readme.py` script is the primary engine for transforming the structured data in `data/projects.yaml` into user-facing documentation. It handles the generation of both the English (`README.md`) and Chinese (`README_zh.md`) main repository pages. The script is designed for consistency, ensuring that statistics, sorting, and formatting remain uniform across both languages.

## Purpose and Functionality

The script serves several critical roles in the repository's automation pipeline:
*   **Data Transformation**: Converts the YAML-based catalog into GitHub-flavored Markdown tables.
*   **Bilingual Rendering**: Generates two separate README files with localized content while sharing the same underlying data.
*   **Star-Based Sorting**: Automatically sorts entries within each category by their star count in descending order [scripts/render_readme.py:84-84]().
*   **Badge Generation**: Dynamically creates Shields.io star badges based on the `stars_snapshot` field [scripts/render_readme.py:106-115]().
*   **CI Validation**: Supports a `--check` mode to ensure the generated READMEs are up-to-date with the data source without overwriting files [scripts/render_readme.py:255-271]().

## System Architecture and Data Flow

The generator operates in a linear pipeline, starting from the raw YAML data and ending with file I/O operations.

### Documentation Generation Pipeline
The following diagram illustrates how the script processes the catalog data into the final Markdown files.

**Diagram: Data Flow from YAML to Markdown**
```mermaid
graph TD
    subgraph "Input Space"
        DATA["data/projects.yaml"]
    end

    subgraph "Code Entity Space (render_readme.py)"
        LOAD["load_catalog()"]
        SORT["sorted_entries()"]
        FEAT["featured_readings()"]
        REND["render_readmes()"]
        BADGE["star_badge()"]
    end

    subgraph "Output Space"
        RE_EN["README.md (English)"]
        RE_ZH["README_zh.md (Chinese)"]
    end

    DATA --> LOAD
    LOAD --> SORT
    LOAD --> FEAT
    SORT --> REND
    FEAT --> REND
    REND -.-> BADGE
    REND --> RE_EN
    REND --> RE_ZH
```
Sources: [scripts/render_readme.py:53-58](), [scripts/render_readme.py:73-86](), [scripts/render_readme.py:89-98](), [scripts/render_readme.py:118-127]()

## Key Implementation Details

### Catalog Sorting Logic
The script organizes entries primarily by the category order defined in the `categories` section of the YAML file. Within each category, entries are sorted using a secondary key:
1.  **Stars Snapshot**: Descending order (highest stars first) [scripts/render_readme.py:84-84]().
2.  **Name**: Ascending alphabetical order as a tie-breaker [scripts/render_readme.py:84-84]().

### Featured Readings Selection
The "Featured Harness Blogs" section is populated by filtering the `Essential Readings & Ecosystem Maps` category. It identifies non-GitHub links and matches them against a hardcoded priority list `FEATURED_READING_NAMES` to ensure industry-standard papers (e.g., from Anthropic, OpenAI, or Martin Fowler) appear at the top [scripts/render_readme.py:37-50](), [scripts/render_readme.py:89-98]().

### Markdown Sanitization
To prevent broken tables, the `escape_md` function is applied to all text fields. It specifically replaces pipe characters (`|`) with escaped pipes (`\|`) and removes newlines to ensure each entry occupies exactly one row in the Markdown table [scripts/render_readme.py:61-63]().

### Star Badge Logic
The `star_badge` function converts numeric snapshots into visual badges:
*   **GitHub URLs**: Renders a Shields.io badge: `https://img.shields.io/badge/star-{value}-f4b400` [scripts/render_readme.py:115-115]().
*   **Non-GitHub/Zero Stars**: Returns a simple hyphen `-` to keep the table clean [scripts/render_readme.py:107-114]().

## Technical Reference

### Key Functions

| Function | Responsibility |
| :--- | :--- |
| `load_catalog` | Reads and parses `data/projects.yaml` using `yaml.safe_load` [scripts/render_readme.py:53-58](). |
| `github_ratio` | Calculates the percentage of entries that are hosted on GitHub [scripts/render_readme.py:66-70](). |
| `sorted_entries` | Groups entries by category and applies the star-based sorting algorithm [scripts/render_readme.py:73-86](). |
| `render_readmes` | The main assembly function that builds the Markdown strings for both EN and ZH [scripts/render_readme.py:118-241](). |

### Constants and Schema Requirements
The script enforces a strict internal schema during the rendering process. Every entry in the YAML must contain the following fields or the generator will fail:
*   `name`, `repo_url`, `category`, `summary_en`, `summary_zh`, `tags`, `stars_snapshot`, `updated_at`, `why_included` [scripts/render_readme.py:25-35]().

### Execution Modes
The script is typically invoked via the command line:

1.  **Standard Mode**: `python scripts/render_readme.py`
    *   Writes the generated content directly to `README.md` and `README_zh.md` [scripts/render_readme.py:273-277]().
2.  **Check Mode**: `python scripts/render_readme.py --check`
    *   Used in CI pipelines. It compares the existing files on disk with the newly generated content. If there is a mismatch, it exits with code `1`, indicating that the READMEs are out of sync with the YAML data [scripts/render_readme.py:255-271]().

**Diagram: CI Check Logic**
```mermaid
flowchart TD
    START["main() --check"] --> LOAD["Load data/projects.yaml"]
    LOAD --> GEN["Generate new EN/ZH strings"]
    GEN --> READ["Read existing README files"]
    READ --> COMP{"Compare New vs Existing"}
    COMP -- "Mismatch" --> FAIL["Print Error & Exit(1)"]
    COMP -- "Match" --> PASS["Print Success & Exit(0)"]
```
Sources: [scripts/render_readme.py:255-271](), [scripts/render_readme.py:273-282]()

---

# Page: verify_catalog.py — Integrity & Link Checker

# verify_catalog.py — Integrity & Link Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/verification/2026-04-08.md](reports/verification/2026-04-08.md)
- [scripts/verify_catalog.py](scripts/verify_catalog.py)

</details>



The `verify_catalog.py` script is the primary quality assurance tool for the Awesome Agent Harness repository. It performs comprehensive validation of the `data/projects.yaml` source of truth, ensuring that every entry adheres to the defined schema, contains valid categories, maintains healthy external links, and meets the repository's strict "GitHub-first" curation policies.

## Implementation & Data Flow

The script operates by loading the YAML catalog and cross-referencing it against the rendered Markdown files (`README.md` and `README_zh.md`) to ensure mirror consistency. It utilizes multi-threading to perform network-intensive URL validation and generates a detailed Markdown report summarizing the catalog's health.

### Data Flow Architecture

The following diagram illustrates how `verify_catalog.py` interacts with the repository data and external networks to produce a verification report.

**Catalog Verification Data Flow**

```mermaid
graph TD
    DATA["data/projects.yaml"] --> |"load_catalog()"| MAIN["scripts/verify_catalog.py"]
    README_EN["README.md"] --> |"gather_links()"| MAIN
    README_ZH["README_zh.md"] --> |"gather_links()"| MAIN
    
    subgraph "Validation Logic"
        MAIN --> SCHEMA["Schema & Category Check"]
        MAIN --> DUPE["Duplicate Detection"]
        MAIN --> STALE["Stale Entry Check (updated_at)"]
        MAIN --> RATIO["GitHub Ratio Enforcement"]
    end
    
    subgraph "Network Verification"
        MAIN --> POOL["ThreadPoolExecutor (max_workers=16)"]
        POOL --> CHECK["check_url()"]
        CHECK --> HEAD["HTTP HEAD Request"]
        HEAD --> |"Fallback"| GET["HTTP GET Request"]
    end
    
    SCHEMA --> REPORT_GEN["write_report()"]
    DUPE --> REPORT_GEN
    STALE --> REPORT_GEN
    RATIO --> REPORT_GEN
    CHECK --> REPORT_GEN
    
    REPORT_GEN --> REPORT_MD["reports/verification/YYYY-MM-DD.md"]
```

**Sources:**
- [scripts/verify_catalog.py:26-37]() (ROOT and load_catalog)
- [scripts/verify_catalog.py:105-118]() (Main logic and Schema checks)
- [scripts/verify_catalog.py:177-186]() (ThreadPoolExecutor usage)

---

## Key Functions and Classes

### Catalog Loading and Schema Validation
The script utilizes `load_catalog()` to parse `data/projects.yaml` [scripts/verify_catalog.py:32-37](). It iterates through every entry to verify the presence of `REQUIRED_ENTRY_FIELDS` imported from the renderer [scripts/verify_catalog.py:112-115](). It also ensures that the `category` field of every entry matches one of the defined category names in the YAML header [scripts/verify_catalog.py:116-117]().

### Multi-threaded Link Checking
To ensure link health without excessive execution time, the script employs a `ThreadPoolExecutor` with 16 workers [scripts/verify_catalog.py:179-180]().

| Function | Role | Implementation Detail |
| :--- | :--- | :--- |
| `gather_links()` | Link Extraction | Uses `URL_RE` to find all HTTP/S links in both English and Chinese READMEs, excluding shields.io badges [scripts/verify_catalog.py:80-92](). |
| `check_url()` | Reachability Test | Performs an `HTTP HEAD` request first. If it fails with specific codes (405, 429) or generic exceptions, it falls back to a full `HTTP GET` [scripts/verify_catalog.py:44-77](). |
| `is_github()` | Domain Filter | Helper to identify if a URL belongs to GitHub for specific policy checks [scripts/verify_catalog.py:40-41](). |

### Policy Enforcement
The script enforces several "soft" and "hard" constraints:
- **Duplicate Detection:** Identifies duplicate names or repository URLs using `collections.Counter` [scripts/verify_catalog.py:119-127]().
- **Stale Entry Detection:** Flags GitHub projects that haven't been updated in over 365 days based on the `updated_at` field [scripts/verify_catalog.py:129-147]().
- **GitHub Ratio:** Calculates the percentage of entries hosted on GitHub. It enforces a strict >90% ratio for project categories (excluding `Essential Readings & Ecosystem Maps`) [scripts/verify_catalog.py:149-161]().
- **Mirror Consistency:** It re-renders the READMEs in memory and compares them to the disk versions. If they differ, it throws an error indicating the catalog was modified without running the renderer [scripts/verify_catalog.py:162-169]().

---

## Code Entity Relationship

The following diagram maps the natural language requirements of the verification process to the specific functions and variables in the source code.

**Requirement to Entity Mapping**

```mermaid
classDiagram
    class VerificationScript {
        +DATA_FILE
        +README_EN
        +README_ZH
        +load_catalog()
        +gather_links()
        +check_url()
    }
    
    class IntegrityChecks {
        +REQUIRED_ENTRY_FIELDS
        +github_ratio()
        +render_readmes()
    }

    VerificationScript --> IntegrityChecks : imports
    
    note for VerificationScript "Main execution entry point: main()"
    note for IntegrityChecks "Logic shared with render_readme.py"

    VerificationScript : URL_RE (Regex for links)
    VerificationScript : READINGS_CATEGORY (Policy exclusion)
    VerificationScript : REPORT_DIR (Output destination)
```

**Sources:**
- [scripts/verify_catalog.py:17-24]() (Imports from render_readme)
- [scripts/verify_catalog.py:27-29]() (Constants)
- [scripts/verify_catalog.py:100-103]() (Main function definition)

---

## Report Generation

The script produces a Markdown report in `reports/verification/` [scripts/verify_catalog.py:27](). This report serves as the audit trail for the catalog's health at a specific point in time.

### Report Components
1.  **Summary Statistics:** Total entries, GitHub counts, and category counts [reports/verification/2026-04-08.md:3-8]().
2.  **Category Distribution:** A table showing the density of entries across the nine harness categories [reports/verification/2026-04-08.md:10-23]().
3.  **Structural Errors:** Critical issues like missing fields, invalid categories, or out-of-sync READMEs [reports/verification/2026-04-08.md:24-26]().
4.  **Broken URLs:** A list of failed URLs with their specific HTTP error codes or exception messages [reports/verification/2026-04-08.md:32-34]().
5.  **Reachable Sample:** A log of successful `HEAD 200` checks to verify the checker itself is working [reports/verification/2026-04-08.md:36-68]().

### Handling Bot Protection
The script includes specialized logic for modern web environments. If a URL returns an `HTTP 403` with a `cf-mitigated: challenge` header (Cloudflare bot protection), the script treats the link as **reachable** rather than broken, recognizing that a browser-based user would be able to access the content after a challenge [scripts/verify_catalog.py:55-56, 73-74]().

**Sources:**
- [scripts/verify_catalog.py:95-97]() (write_report implementation)
- [reports/verification/2026-04-08.md:1-68]() (Report structure)

---

# Page: sync_github_metadata.py — Metadata Sync

# sync_github_metadata.py — Metadata Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sync_github_metadata.py](scripts/sync_github_metadata.py)

</details>



The `sync_github_metadata.py` script is a specialized utility designed to maintain the freshness and accuracy of the project catalog. It automates the retrieval of live metrics and metadata from GitHub for all entries that provide a GitHub repository URL. By updating star counts, activity dates, and license information, it ensures that the generated documentation and verification reports reflect the current state of the ecosystem.

### Purpose and Scope
The primary objective of this script is to perform "in-place" updates to `data/projects.yaml` [scripts/sync_github_metadata.py:20-20](). It targets GitHub-specific metadata that is subject to frequent change, such as popularity metrics and maintenance status. The script is designed to be resilient, utilizing both direct API calls and CLI fallbacks to handle rate limits or network flakiness.

---

### Implementation & Data Flow

The script follows a linear pipeline: loading the catalog, identifying GitHub-backed entries, fetching data in parallel, updating the YAML structure, and finally re-sorting the entries to maintain a deterministic file order.

#### 1. Authentication and Token Management
The script attempts to secure a GitHub token to avoid strict rate limits. It first checks the `GITHUB_TOKEN` environment variable [scripts/sync_github_metadata.py:38-40](). If unavailable, it attempts to invoke the GitHub CLI (`gh`) to retrieve a token from the local authentication state [scripts/sync_github_metadata.py:42-43]().

#### 2. Parallel Metadata Fetching
To handle catalogs with hundreds of entries efficiently, the script uses a `ThreadPoolExecutor` with a default of 12 workers [scripts/sync_github_metadata.py:145-146](). Each worker executes the `worker` function, which wraps the fetching logic with retry and fallback mechanisms.

#### 3. Fetching Logic & Fallbacks
The script implements a tiered fetching strategy in `fetch_repo_with_retry` [scripts/sync_github_metadata.py:88-102]():
1.  **Direct API**: Uses `urllib.request` to call `api.github.com` [scripts/sync_github_metadata.py:48-55]().
2.  **Retries**: Performs up to 3 retries with exponential backoff [scripts/sync_github_metadata.py:90-95]().
3.  **CLI Fallback**: If the direct API fails (e.g., due to local network issues or SSL problems), it executes `gh repo view` to fetch the data as JSON [scripts/sync_github_metadata.py:58-85]().

#### 4. Deterministic Re-sorting
After updates are applied, the script re-sorts the `entries` list. This is critical for preventing "git churn" (unnecessary diffs). The sorting priority is [scripts/sync_github_metadata.py:172-178]():
1.  **Category**: Based on the order defined in the `categories` list in the YAML.
2.  **Stars**: Descending order (highest stars first).
3.  **Name**: Alphabetical ascending as a tie-breaker.

**Sources:**
- [scripts/sync_github_metadata.py:37-46]() (Token retrieval)
- [scripts/sync_github_metadata.py:88-102]() (Retry and fallback logic)
- [scripts/sync_github_metadata.py:145-167]() (Parallel processing and entry updates)
- [scripts/sync_github_metadata.py:170-178]() (Deterministic sorting)

---

### Data Flow Diagram: Metadata Synchronization

The following diagram illustrates how the script moves data from the GitHub API into the local `projects.yaml` file.

**Title: GitHub Metadata Sync Data Flow**
```mermaid
graph TD
    subgraph "Local_Filesystem" [Local Filesystem]
        DATA_FILE["data/projects.yaml"]
    end

    subgraph "Code_Entity_Space" [sync_github_metadata.py]
        load_catalog["load_catalog()"]
        get_token["get_token()"]
        worker["worker()"]
        fetch_retry["fetch_repo_with_retry()"]
        normalize_lic["normalize_license()"]
        save_catalog["save_catalog()"]
    end

    subgraph "External_API" [GitHub]
        GH_API["api.github.com"]
        GH_CLI["gh repo view --json"]
    end

    DATA_FILE --> load_catalog
    load_catalog --> worker
    get_token -- "Authorization" --> fetch_retry
    
    worker --> fetch_retry
    fetch_retry -- "Attempt 1-3" --> GH_API
    fetch_retry -- "Fallback" --> GH_CLI
    
    GH_API -- "JSON Payload" --> normalize_lic
    GH_CLI -- "JSON Payload" --> normalize_lic
    
    normalize_lic --> save_catalog
    save_catalog --> DATA_FILE
```
**Sources:**
- [scripts/sync_github_metadata.py:24-35]() (IO operations)
- [scripts/sync_github_metadata.py:48-85]() (API and CLI interactions)
- [scripts/sync_github_metadata.py:134-143]() (Worker logic)

---

### Mapping: Natural Language Space to Code Entity Space

This table and diagram bridge high-level requirements to the specific implementation details in the script.

| Requirement | Code Entity / Function | Implementation Detail |
| :--- | :--- | :--- |
| **Fetch Star Counts** | `stargazers_count` [scripts/sync_github_metadata.py:159-159]() | Extracted from GitHub JSON and saved to `stars_snapshot`. |
| **Activity Tracking** | `pushed_at` / `updated_at` [scripts/sync_github_metadata.py:160-161]() | Uses `pushed_at` as priority to reflect actual code changes. |
| **License Normalization** | `normalize_license()` [scripts/sync_github_metadata.py:105-110]() | Resolves SPDX IDs or keys; defaults to "none" or "unknown". |
| **Health Monitoring** | `archived` / `private` [scripts/sync_github_metadata.py:163-166]() | Triggers warnings in the console if a repo is archived or hidden. |

**Title: Requirement to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space" [Requirements]
        R1["Update Popularity"]
        R2["Check Maintenance"]
        R3["Standardize Licenses"]
        R4["Maintain Order"]
    end

    subgraph "Code_Entity_Space" [Implementation]
        E1["entry['stars_snapshot']"]
        E2["entry['updated_at']"]
        E3["normalize_license()"]
        E4["entries.sort()"]
        E5["GITHUB_RE"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    R4 --> E4
    
    E5 -- "Identifies targets" --> E1
    E5 -- "Identifies targets" --> E2
```
**Sources:**
- [scripts/sync_github_metadata.py:21-21]() (Regex for identification)
- [scripts/sync_github_metadata.py:105-110]() (License logic)
- [scripts/sync_github_metadata.py:157-167]() (Entry field updates)
- [scripts/sync_github_metadata.py:172-178]() (Sorting logic)

---

### Key Functions Reference

#### `fetch_repo_via_gh(owner: str, repo: str)`
Used as a robust fallback. It invokes the GitHub CLI to bypass certain `urllib` limitations or environment-specific networking issues. It requests a specific set of JSON fields: `nameWithOwner`, `stargazerCount`, `updatedAt`, `pushedAt`, `isArchived`, `isPrivate`, and `licenseInfo` [scripts/sync_github_metadata.py:58-69]().

#### `normalize_license(payload: dict)`
Standardizes the varied license formats returned by the GitHub API. It attempts to find the `spdx_id` first, then the `key`, and finally falls back to "none" if no license is detected [scripts/sync_github_metadata.py:105-110]().

#### `main()`
The orchestrator of the sync process. It:
1.  Loads the YAML [scripts/sync_github_metadata.py:113-113]().
2.  Filters for GitHub URLs using `GITHUB_RE` [scripts/sync_github_metadata.py:126-129]().
3.  Executes parallel fetches [scripts/sync_github_metadata.py:145-146]().
4.  Updates the entry dictionary with new metadata [scripts/sync_github_metadata.py:157-167]().
5.  Updates the `catalog.last_verified` timestamp [scripts/sync_github_metadata.py:180-181]().
6.  Saves the result back to disk [scripts/sync_github_metadata.py:183-183]().

**Sources:**
- [scripts/sync_github_metadata.py:58-85]() (CLI Fallback)
- [scripts/sync_github_metadata.py:105-110]() (License Normalization)
- [scripts/sync_github_metadata.py:112-191]() (Main Orchestration)

---

# Page: Governance & Curation

# Governance & Curation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/curation_policy.md](docs/curation_policy.md)
- [docs/sources_and_verification.md](docs/sources_and_verification.md)
- [docs/taxonomy_iterations.md](docs/taxonomy_iterations.md)

</details>



This section outlines the standards, design philosophy, and discovery mechanisms that maintain the quality and relevance of the **Awesome Agent Harness** catalog. Governance is enforced through a combination of a strict data schema, a primitive-oriented taxonomy, and automated verification workflows.

## Curation Philosophy & Standards

The catalog focuses on **implementation-first resources**, specifically targeting the "harness"—the reliability and execution layer that surrounds an AI model [docs/curation_policy.md:3-12](). 

The project adheres to a high quality bar for inclusion:
*   **Activity:** GitHub projects must have been active within the last 12 months [CONTRIBUTING.md:28-28]().
*   **Scope:** Entries must solve specific problems in harness engineering, such as sandboxing, orchestration, or observability [CONTRIBUTING.md:29-29]().
*   **Documentation:** Projects must be reasonably documented and non-duplicative [CONTRIBUTING.md:30-31]().
*   **Data Integrity:** All changes must occur in `data/projects.yaml`, which serves as the single source of truth [docs/curation_policy.md:43-43]().

For details on the specific YAML fields and the bilingual mirroring requirements, see **[Curation Policy & Entry Schema](#4.1)**.

## Taxonomy Design

The repository uses a fixed, 9-category taxonomy designed around **harness primitives** rather than generic tool buckets [docs/taxonomy_iterations.md:21-31](). This structure ensures that the catalog covers the full lifecycle of agent execution, from state management to security guardrails.

### Taxonomy Evolution Logic
The current structure is the result of a 5-step iteration process that moved the catalog away from "AI News" toward "Engineering Primitives" [docs/taxonomy_iterations.md:3-5]().

**Taxonomy-to-Code Mapping**
The following diagram illustrates how the conceptual taxonomy categories map to the data validation logic within the `verify_catalog.py` script.

```mermaid
graph TD
    subgraph "Natural Language Space (Taxonomy)"
        T1["Harness Architecture"]
        T2["Context Engineering"]
        T3["Execution Substrates"]
        T4["Protocols & Contracts"]
        T5["Evaluation"]
        T6["Observability"]
        T7["Guardrails"]
        T8["Reference Impls"]
        T9["Essential Readings"]
    end

    subgraph "Code Entity Space (scripts/verify_catalog.py)"
        V_CAT["verify_categories()"]
        V_ORDER["check_category_order()"]
        V_RATIO["calculate_github_ratio()"]
        
        V_CAT -->|validates| T1
        V_CAT -->|validates| T2
        V_CAT -->|validates| T3
        V_CAT -->|validates| T4
        V_CAT -->|validates| T5
        V_CAT -->|validates| T6
        V_CAT -->|validates| T7
        V_CAT -->|validates| T8
        V_CAT -->|validates| T9

        V_RATIO -->|excludes| T9
    end
```
*Sources: [docs/curation_policy.md:29-40](), [docs/taxonomy_iterations.md:72-83]()*

For the history of how these categories were re-mapped from legacy data, see **[Taxonomy Design & Iteration History](#4.2)**.

## Discovery & Collection Strategy

Maintaining a comprehensive catalog requires a proactive discovery strategy. The project employs a two-channel approach:
1.  **Seed Curation:** Pulling from high-signal references like `walkinglabs/awesome-harness-engineering` and `e2b-dev/awesome-ai-agents` [docs/sources_and_verification.md:12-17]().
2.  **Structured Discovery:** Using targeted GitHub search queries for specific harness domains (e.g., "runtime", "sandbox", "mcp") [docs/sources_and_verification.md:8-9]().

### Discovery Pipeline
The following diagram maps the discovery sources to the automation scripts that process them into the final `projects.yaml` file.

```mermaid
graph LR
    subgraph "Sources"
        S1["GitHub Search Queries"]
        S2["Seed Repositories"]
        S3["Community PRs"]
    end

    subgraph "Processing (Code Entities)"
        SYNC["sync_github_metadata.py"]
        VERIFY["verify_catalog.py"]
        DATA["data/projects.yaml"]
    end

    S1 --> DATA
    S2 --> DATA
    S3 --> DATA
    DATA --> SYNC
    SYNC -->|updates stars/dates| DATA
    DATA --> VERIFY
    VERIFY -->|generates| REPORT["reports/verification/YYYY-MM-DD.md"]
```
*Sources: [docs/sources_and_verification.md:3-10](), [CONTRIBUTING.md:35-49]()*

For the specific search strings and query templates used to find new projects, see **[Sources, Discovery & GitHub Query Templates](#4.3)**.

---

# Page: Curation Policy & Entry Schema

# 4.1 Curation Policy & Entry Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/curation_policy.md](docs/curation_policy.md)

</details>



This page documents the formal governance and data structures that maintain the quality and consistency of the **Awesome Agent Harness** catalog. It defines the inclusion criteria for entries, the technical schema for the YAML data store, and the synchronization rules that ensure the bilingual documentation remains a faithful representation of the underlying data.

## 1. Inclusion Criteria & Scope

The catalog focuses specifically on "Harness Engineering"—the reliability layer surrounding an AI model [docs/curation_policy.md:10-12](). 

### Project Entry Criteria
To be included in the catalog, a project must meet the following technical and quality bars:
*   **Relevance**: Must directly address one of the nine harness domains: orchestration, context management, sandboxing, protocols, evaluation, observability, or governance [docs/curation_policy.md:16-19]().
*   **Activity**: The project must have been active within the last 12 months, verified via the `updated_at` field [docs/curation_policy.md:20-20]().
*   **Availability**: Entries must be public and non-archived [docs/curation_policy.md:21-21]().
*   **Documentation**: Projects should be reasonably documented and clearly explain the specific harness problem they solve [CONTRIBUTING.md:29-30]().

### Non-Project Reference Criteria
The catalog reserves a specific category for high-signal methodology references (e.g., Anthropic's "Building Effective Agents" blog). These are limited to 5-10 primary technical write-ups and must provide implementation-level value rather than generic commentary [docs/curation_policy.md:24-27]().

### Out of Scope
The following items are explicitly excluded to maintain a high signal-to-noise ratio:
*   Generic AI news or model-release announcements [CONTRIBUTING.md:20-21]().
*   Academic papers lacking a practical implementation or codebase [CONTRIBUTING.md:22-22]().
*   Duplicate entries or tools that do not provide unique harness value [CONTRIBUTING.md:31-31]().

**Sources:** [docs/curation_policy.md:1-27](), [CONTRIBUTING.md:5-33]()

---

## 2. Entry Schema (YAML Data Contract)

The single source of truth for the entire repository is `data/projects.yaml` [docs/curation_policy.md:43-43](). Every entry in this file must conform to a strict schema to enable automated processing by the script pipeline.

### Required Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | String | The display name of the project. |
| `repo_url` | URL | The full URL to the GitHub repository or primary site. |
| `category` | String | Must match one of the nine fixed taxonomy categories. |
| `summary_en` | String | Concise practical description in English. |
| `summary_zh` | String | Concise practical description in Chinese. |
| `tags` | List | Keywords used for discovery and categorization. |
| `stars_snapshot`| Integer| The GitHub star count at the last sync. |
| `updated_at` | Date | The last activity date (YYYY-MM-DD). |
| `why_included` | String | Internal justification for why this project meets the quality bar. |

### Schema Data Flow
The schema acts as the interface between the raw data and the generated documentation.

**Data Schema Mapping Diagram**
```mermaid
graph TD
    subgraph "YAML Data Layer [data/projects.yaml]"
        Entry["Project Entry Object"]
        Entry --> F1["name"]
        Entry --> F2["repo_url"]
        Entry --> F3["category"]
        Entry --> F4["summary_en / summary_zh"]
        Entry --> F5["stars_snapshot"]
        Entry --> F6["updated_at"]
    end

    subgraph "Automation Logic [scripts/]"
        Sync["sync_github_metadata.py"]
        Render["render_readme.py"]
        Verify["verify_catalog.py"]
    end

    F2 -.->|Input| Sync
    Sync -.->|Updates| F5
    Sync -.->|Updates| F6

    F1 & F2 & F3 & F4 & F5 --> Render
    Render --> MD_EN["README.md"]
    Render --> MD_ZH["README_zh.md"]

    Entry --> Verify
    Verify --> Report["verification_report.md"]
```
**Sources:** [CONTRIBUTING.md:51-64](), [docs/curation_policy.md:41-47]()

---

## 3. Synchronization & Maintenance Rules

To maintain the integrity of the bilingual catalog, specific synchronization rules are enforced by the CI/CD pipeline and the manual contribution workflow.

### Sorting and Ordering
1.  **Category Order**: The nine categories must appear in the fixed order defined in the taxonomy [docs/curation_policy.md:29-40]().
2.  **Entry Order**: Within each category, entries are sorted by `stars_snapshot` in descending order. If star counts are identical, they are sorted alphabetically by `name` [docs/curation_policy.md:53-55]().
3.  **Bilingual Consistency**: The English (`README.md`) and Chinese (`README_zh.md`) files must be generated from the same YAML source to ensure the content and order are identical across languages [docs/curation_policy.md:51-52]().

### The Contribution Workflow
Contributors are instructed to edit **only** the YAML data file. The Markdown files are treated as build artifacts.

**Workflow Implementation Diagram**
```mermaid
sequenceDiagram
    participant C as Contributor
    participant Y as data/projects.yaml
    participant S as sync_github_metadata.py
    participant R as render_readme.py
    participant V as verify_catalog.py
    participant G as Git/GitHub

    C->>Y: Add/Edit entry
    C->>S: Run sync (updates stars/dates)
    S->>Y: Write updated metadata
    C->>R: Run render (generates MDs)
    R->>G: Update README.md & README_zh.md
    C->>V: Run verification
    V-->>C: Check Schema & URL Integrity
    C->>G: Commit YAML + MDs + Report
```

**Sources:** [CONTRIBUTING.md:35-49](), [docs/curation_policy.md:49-55]()

---

## 4. Quality Bar & Verification

The repository employs `scripts/verify_catalog.py` to enforce the curation policy programmatically. A contribution is only considered valid if it passes the following checks:

*   **URL Reachability**: Every `repo_url` must return a successful status code [CONTRIBUTING.md:67-67]().
*   **Schema Validation**: All required fields must be present and correctly formatted [CONTRIBUTING.md:53-64]().
*   **Category Accuracy**: The project must be assigned to one of the valid taxonomy categories [CONTRIBUTING.md:68-68]().
*   **Practicality**: Summaries must be concise and explain the "harness value" (how it helps build or run an agent) rather than just listing features [CONTRIBUTING.md:69-69]().

**Sources:** [CONTRIBUTING.md:24-33](), [CONTRIBUTING.md:65-72]()

---

# Page: Taxonomy Design & Iteration History

# Taxonomy Design & Iteration History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/taxonomy_iterations.md](docs/taxonomy_iterations.md)

</details>



This page documents the structural evolution of the **Awesome Agent Harness** catalog. It details the five-step iteration process that transitioned the repository from a collection of generic "agent tools" into a structured taxonomy based on **harness-primitive axes**. This design ensures that every entry in the catalog serves a specific role in the "reliability layer" surrounding Large Language Models (LLMs).

## The Five-Step Iteration Process

The current taxonomy is the result of a deliberate refactoring process designed to move away from implementation-specific buckets toward functional primitives.

### Iteration 1: Object Clarification
The initial problem identified was that category names were too tool-oriented, and the term "Harness" lacked a formal definition within the repository structure [docs/taxonomy_iterations.md:6-10]().

*   **Decision:** Explicitly define the "Harness" as the reliability layer encompassing orchestration, context management, execution, protocols, evaluation, observability, and governance [docs/taxonomy_iterations.md:12-15]().
*   **Implementation:** The definition was integrated into the README templates used by the generator script `render_readme.py` [docs/taxonomy_iterations.md:17-18]().

### Iteration 2: Primitive-Oriented Axes
The catalog originally mixed implementation artifacts (how a tool was built) with functional domains (what a tool does) [docs/taxonomy_iterations.md:22-23]().

*   **Decision:** Shift to a 9-category taxonomy based on harness primitives [docs/taxonomy_iterations.md:25-31]().
*   **Result:** This established the current hierarchy used in `data/projects.yaml` and validated by `verify_catalog.py`.

### Iteration 3: Legacy Remapping
With the new taxonomy defined, over 100 existing entries required re-classification [docs/taxonomy_iterations.md:33-36]().

*   **Decision:** Perform a bulk migration of `category` fields in the YAML data. A key change was moving context-heavy items (e.g., memory managers) into the newly created "Context & Working-State Engineering" category [docs/taxonomy_iterations.md:38-40]().
*   **Implementation:** The `data/projects.yaml` file was updated to reflect these mappings [docs/taxonomy_iterations.md:42-43]().

### Iteration 4: Addressing Coverage Gaps
Post-migration analysis revealed that the "Context" category was underrepresented despite its critical role in agentic workflows [docs/taxonomy_iterations.md:47-48]().

*   **Decision:** Targeted discovery of context-specific repositories such as `claude-mem` and `context-space` [docs/taxonomy_iterations.md:50-52]().
*   **Result:** Achieved a balanced distribution across all primitives while maintaining the required GitHub-to-non-GitHub project ratio [docs/taxonomy_iterations.md:54-55]().

### Iteration 5: Presentation & Verification Hardening
The final stage focused on data hygiene and the user interface of the generated Markdown [docs/taxonomy_iterations.md:57-61]().

*   **Decision:** Remove high-churn columns like "Updated" from the public README tables to reduce noise, while retaining `updated_at` in the underlying YAML for verification scripts [docs/taxonomy_iterations.md:63-65]().
*   **Implementation:** Updated `render_readme.py` to simplify table generation and hardened `verify_catalog.py` to ensure schema, link health, and mirror consistency [docs/taxonomy_iterations.md:68-70]().

**Sources:**
- [docs/taxonomy_iterations.md:1-71]()

---

## Current Taxonomy Structure (v1)

The final taxonomy consists of nine distinct categories. These are codified in the `VALID_CATEGORIES` list within the validation logic and used as keys for organizing the `data/projects.yaml` file.

| # | Category Name | Core Primitive |
| :--- | :--- | :--- |
| 1 | **Harness Architecture & Orchestration** | Lifecycle, state, and multi-agent handoffs. |
| 2 | **Context & Working-State Engineering** | Memory, session history, and prompt construction. |
| 3 | **Execution Substrates & Sandboxing** | Isolated compute environments and runtimes. |
| 4 | **Protocols, Tool Interfaces & Agent Contracts** | Standardized communication (e.g., MCP). |
| 5 | **Evaluation Harnesses & Benchmarks** | Testing agent performance and reliability. |
| 6 | **Observability & Reliability Operations** | Monitoring, tracing, and logging. |
| 7 | **Guardrails, Security & Governance** | Safety layers and policy enforcement. |
| 8 | **Reference Harness Implementations** | End-to-end "Gold Standard" examples. |
| 9 | **Essential Readings & Ecosystem Maps** | Foundational knowledge and conceptual maps. |

**Sources:**
- [docs/taxonomy_iterations.md:72-83]()

---

## Data Flow: From Taxonomy to Rendered Output

The following diagram illustrates how the taxonomy defined in `docs/taxonomy_iterations.md` is enforced by the system scripts and transformed into the final documentation.

### Taxonomy Enforcement Logic
Title: "Taxonomy Implementation Flow"
```mermaid
graph TD
    subgraph "Data Space"
        YAML["data/projects.yaml"]
    end

    subgraph "Logic Space (Python)"
        VC["verify_catalog.py"]
        RR["render_readme.py"]
        SM["sync_github_metadata.py"]
    end

    subgraph "Output Space"
        EN["README.md"]
        ZH["README_zh.md"]
        REP["reports/verification_report.md"]
    end

    YAML -- "category field" --> VC
    VC -- "validate_schema()" --> VC
    VC -- "generate_report()" --> REP
    
    YAML -- "read_projects()" --> RR
    RR -- "sort_by_category()" --> RR
    RR -- "render_tables()" --> EN
    RR -- "render_tables()" --> ZH

    SM -- "update stars/dates" --> YAML
```
**Sources:**
- [docs/taxonomy_iterations.md:43-43]()
- [docs/taxonomy_iterations.md:68-70]()

---

## Mapping Natural Language Categories to Code Entities

The taxonomy categories are not just labels; they determine how data is processed by the Python automation suite. The diagram below bridges the natural language category names to the specific functions and data structures that handle them.

### Entity Mapping Diagram
Title: "Category to Code Mapping"
```mermaid
graph LR
    subgraph "Natural Language Category"
        C1["Harness Architecture"]
        C2["Context Engineering"]
        C3["Execution Substrates"]
    end

    subgraph "Code Entity Space"
        PRJ["projects.yaml (List of Dicts)"]
        VAL["verify_catalog.py:check_categories()"]
        REN["render_readme.py:CategorySection"]
    end

    C1 -->|Map to| PRJ
    C2 -->|Map to| PRJ
    C3 -->|Map to| PRJ

    PRJ -->|Input| VAL
    PRJ -->|Input| REN

    VAL -->|Asserts| CAT_LIST["docs/taxonomy_iterations.md:Final Taxonomy"]
    REN -->|Generates| MD_TABLE["Markdown Tables"]
```

**Sources:**
- [docs/taxonomy_iterations.md:72-84]()
- [docs/taxonomy_iterations.md:42-43]()
- [docs/taxonomy_iterations.md:68-70]()

---

# Page: Sources, Discovery & GitHub Query Templates

# Sources, Discovery & GitHub Query Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/github_query_templates.md](docs/github_query_templates.md)
- [docs/sources_and_verification.md](docs/sources_and_verification.md)

</details>



This page documents the systematic methodology used to identify, curate, and verify projects within the `awesome-agent-harness` catalog. The repository employs a two-channel collection strategy that balances high-signal manual curation with structured, query-driven discovery to ensure the catalog remains comprehensive across the nine harness domains.

## Collection Strategy & Data Flow

The collection process is designed to move projects from "Natural Language Space" (initial discovery via seeds or search) into "Code Entity Space" (structured entries in `data/projects.yaml`).

### The Two-Channel Pipeline

1.  **Seed Curation**: Leveraging established "Awesome" lists that focus on specific niches of agentic infrastructure [docs/sources_and_verification.md:7-7]().
2.  **Structured GitHub Discovery**: Using domain-specific query templates to find emerging runtimes, sandboxes, and protocols that haven't yet reached mainstream lists [docs/sources_and_verification.md:8-10]().

### Discovery to Catalog Flow

The following diagram illustrates how raw discovery data is processed by the repository's tooling to become part of the verified catalog.

**Title: Discovery and Integration Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Discovery)"
        A["Seed Lists (walkinglabs, e2b, Meirtz)"] --> D["Candidate Identification"]
        B["GitHub Search Queries (docs/github_query_templates.md)"] --> D
        C["Community PRs"] --> D
    end

    subgraph "Code Entity Space (Processing)"
        D --> E["data/projects.yaml (Entry Creation)"]
        E --> F["scripts/sync_github_metadata.py"]
        F --> G["scripts/verify_catalog.py"]
        G --> H["scripts/render_readme.py"]
    end

    subgraph "Output Artifacts"
        H --> I["README.md (English)"]
        H --> J["README_zh.md (Chinese)"]
        G --> K["reports/verification/YYYY-MM-DD.md"]
    end
```
**Sources:** [docs/sources_and_verification.md:3-11](), [docs/sources_and_verification.md:18-26](), [docs/sources_and_verification.md:40-43]()

---

## Primary Seed References

The initial population of the catalog is anchored by three primary high-signal references. These seeds provide the "backbone" of the harness engineering taxonomy [docs/sources_and_verification.md:12-17]().

| Seed Source | Focus Area |
| :--- | :--- |
| `walkinglabs/awesome-harness-engineering` | Core harness primitives and engineering patterns. |
| `e2b-dev/awesome-ai-agents` | Agent implementations and sandboxed execution environments. |
| `Meirtz/Awesome-Context-Engineering` | Context management, memory, and RAG-to-agent patterns. |

**Sources:** [docs/sources_and_verification.md:14-16]()

---

## GitHub Query Templates

To maintain a "GitHub Ratio" (the percentage of entries that are active code repositories) of $\ge 90\%$ for project categories, the repository utilizes a set of reusable search templates [docs/sources_and_verification.md:36-38](). These queries are optimized for the `gh search repos` CLI tool or the GitHub web interface [docs/github_query_templates.md:3-3]().

### Domain-Specific Queries

The queries are categorized by the harness domains defined in the taxonomy.

| Domain | Search Template (Targeting Name, Description, README) |
| :--- | :--- |
| **Runtime / Orchestration** | `agent harness runtime`, `multi-agent orchestration runtime`, `long-horizon agent harness` |
| **Coding Agents** | `coding agent github issue fix`, `terminal coding agent`, `open source swe agent` |
| **Sandboxes / Execution** | `sandboxed code execution ai agent`, `agent sandbox browser shell mcp`, `computer-use agent sandbox` |
| **Benchmarks / Evals** | `agent benchmark harness`, `terminal benchmark agent`, `agent evaluation framework` |
| **Observability** | `agent observability tracing eval`, `agentops monitoring`, `open telemetry llm agent` |
| **Protocols / Specs** | `AGENTS.md spec`, `Model Context Protocol servers`, `agent file standard` |
| **Guardrails / Governance** | `ai gateway guardrails agent`, `agent governance policy runtime`, `mcp gateway agent` |

**Sources:** [docs/github_query_templates.md:5-45]()

---

## Verification & Integrity Logic

Once a project is identified and added to `data/projects.yaml`, it must pass a multi-stage verification workflow. This ensures that the metadata is accurate and the project meets the repository's quality standards [docs/sources_and_verification.md:18-26]().

### Automated Verification Checks

The `scripts/verify_catalog.py` script performs the following technical validations:
*   **Schema Completeness**: Ensures every entry in `data/projects.yaml` contains required fields like `repo_url`, `category`, and `why_included` [docs/sources_and_verification.md:30-30]().
*   **Temporal Relevance**: Checks the "activity window" to ensure GitHub entries have been updated within the last 12 months [docs/sources_and_verification.md:33-33]().
*   **Link Reachability**: Performs a `HEAD` request (with `GET` fallback) to verify all URLs are active [docs/sources_and_verification.md:35-35]().
*   **Mirror Consistency**: Validates that the English and Chinese versions of the catalog remain in sync [docs/sources_and_verification.md:34-34]().

**Title: Catalog Verification Logic**
```mermaid
graph LR
    subgraph "Verification Engine (scripts/verify_catalog.py)"
        V1["Schema Validator"]
        V2["URL Reachability (HEAD/GET)"]
        V3["Temporal Checker (12-mo window)"]
        V4["GitHub Ratio Calculator"]
    end

    "data/projects.yaml" --> V1
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> "reports/verification/YYYY-MM-DD.md"
```
**Sources:** [docs/sources_and_verification.md:25-25](), [docs/sources_and_verification.md:28-43]()

---

# Page: Verification Reports

# Verification Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/verification/2026-04-08.md](reports/verification/2026-04-08.md)
- [reports/verification/2026-05-14.md](reports/verification/2026-05-14.md)
- [reports/verification/2026-05-20.md](reports/verification/2026-05-20.md)
- [scripts/verify_catalog.py](scripts/verify_catalog.py)

</details>



The **Verification Report** system is an automated quality assurance mechanism designed to maintain the integrity, health, and metadata accuracy of the Awesome Agent Harness catalog. These reports are generated by the `verify_catalog.py` script and serve as the primary audit trail for the repository's data health.

### System Overview

The verification system ensures that every entry in `data/projects.yaml` adheres to the strict [Curation Policy & Entry Schema](#4.1). It performs multi-layered checks ranging from simple YAML schema validation to multi-threaded network reachability tests for every URL mentioned in the documentation [scripts/verify_catalog.py:101-189]().

#### Data Flow: From Catalog to Report

The following diagram illustrates how the `verify_catalog.py` script interacts with the repository entities to produce a report.

**Verification Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        YAML["data/projects.yaml"]
        README_EN["README.md"]
        README_ZH["README_zh.md"]
    end

    subgraph "Logic: verify_catalog.py"
        SCHEMA["Schema Validator"]
        RATIO["GitHub Ratio Calculator"]
        STALE["Stale Entry Detector"]
        LINK["Link Checker (HEAD/GET)"]
    end

    subgraph "Output Space"
        REPORT["reports/verification/YYYY-MM-DD.md"]
    end

    YAML --> SCHEMA
    YAML --> RATIO
    YAML --> STALE
    README_EN --> LINK
    README_ZH --> LINK
    
    SCHEMA --> REPORT
    RATIO --> REPORT
    STALE --> REPORT
    LINK --> REPORT
```
**Sources:** [scripts/verify_catalog.py:101-200](), [reports/verification/2026-05-20.md:1-9]()

### Report Composition

Each report is a Markdown file stored in `reports/verification/` [scripts/verify_catalog.py:27](). They provide a snapshot of the catalog's state at a specific point in time, including:

1.  **Summary Statistics:** Total entry counts, GitHub-to-non-GitHub ratios, and URL reachability success rates [reports/verification/2026-05-20.md:3-8]().
2.  **Category Distribution:** A tabular breakdown of how projects are distributed across the nine harness categories [reports/verification/2026-05-20.md:10-22]().
3.  **Integrity Checks:** Lists of structural errors (missing fields, invalid categories), warnings (low GitHub ratios), and broken URLs [scripts/verify_catalog.py:112-128]().
4.  **Network Validation:** A sample of successfully verified URLs and their HTTP response status (e.g., `HEAD 200`) [reports/verification/2026-05-20.md:36-67]().

### Integration with Code Entities

The verification system bridges the gap between the static YAML data and the rendered documentation. It specifically enforces consistency between the source of truth and the user-facing mirrors.

**Entity Association Map**
```mermaid
graph LR
    subgraph "Code Entity Space"
        DATA_FILE["DATA_FILE (projects.yaml)"]
        VERIFY_CATALOG["verify_catalog.py"]
        RENDER_README["render_readme.py"]
    end

    subgraph "Verification Report Space"
        SUMMARY["Summary Statistics"]
        ERRORS["Structural Errors"]
        RATIO_CHECK["GitHub Ratio Check"]
    end

    DATA_FILE -- "Loaded by" --> VERIFY_CATALOG
    VERIFY_CATALOG -- "Calls" --> RENDER_README
    VERIFY_CATALOG -- "Validates" --> SUMMARY
    VERIFY_CATALOG -- "Detects" --> ERRORS
    RENDER_README -- "Provides github_ratio()" --> RATIO_CHECK
```
**Sources:** [scripts/verify_catalog.py:17-24](), [scripts/verify_catalog.py:105-107](), [scripts/verify_catalog.py:149-161]()

---

### Detailed Documentation

For more specific information regarding the reports, see the following child pages:

#### [Report Format & Interpretation](#5.1)
Detailed breakdown of the report structure. Explains how to read the "GitHub in project categories" metric, how the link checker handles bot-protection challenges (e.g., `HEAD 403 challenge`), and how to troubleshoot structural errors.
*   **Key Files:** [scripts/verify_catalog.py:44-78](), [reports/verification/2026-05-20.md]()

#### [Historical Report Archive](#5.2)
An analysis of the catalog's evolution through historical reports. This section tracks the growth from early April 2026 (~140 entries) to late May 2026 (184 entries), highlighting trends in "Reference Harness Implementations" and "Execution Substrates."
*   **Key Files:** [reports/verification/2026-04-08.md](), [reports/verification/2026-05-14.md](), [reports/verification/2026-05-20.md]()

---

# Page: Report Format & Interpretation

# Report Format & Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/verification/2026-05-14.md](reports/verification/2026-05-14.md)
- [reports/verification/2026-05-19.md](reports/verification/2026-05-19.md)
- [reports/verification/2026-05-20.md](reports/verification/2026-05-20.md)

</details>



This page details the structure and semantics of the automated verification reports generated by the Awesome Agent Harness pipeline. These reports serve as the primary diagnostic tool for maintaining the integrity of the catalog, ensuring that all 180+ entries meet schema requirements, contain reachable links, and adhere to the project's governance ratios.

## Report Structure

Verification reports are generated as Markdown files in the `reports/verification/` directory [reports/verification/2026-05-20.md:1](). Each report follows a standardized layout designed to provide both high-level health metrics and granular error logs.

### 1. Summary Statistics
The header section provides a snapshot of the catalog's scale and health.

| Metric | Description | Example Value |
| :--- | :--- | :--- |
| **Generated at** | ISO 8601 timestamp of the verification run. | `2026-05-20T10:00:21.545245+00:00` |
| **Total entries** | Count of all unique items in `projects.yaml`. | `184` |
| **GitHub entries** | Count and percentage of entries hosted on GitHub. | `159 (86.4%)` |
| **GitHub Ratio** | Percentage of GitHub projects within technical categories (excluding "Essential Readings"). | `155/155 (100.0%)` |
| **URL checks** | Tally of total links tested vs. reachable vs. broken. | `185 total, 185 reachable, 0 broken` |

**Sources:** [reports/verification/2026-05-20.md:3-8]()

### 2. Category Counts Table
This table lists the distribution of entries across the nine primary taxonomy categories. It is used to track the growth of specific domains, such as "Execution Substrates & Sandboxing" or "Reference Harness Implementations" [reports/verification/2026-05-20.md:12-22]().

### 3. Error and Warning Logs
The report categorizes issues into three levels of severity:

*   **Structural Errors:** Critical failures that prevent rendering, such as missing required YAML fields (name, repo_url, category), invalid category names, or duplicate URLs [reports/verification/2026-05-20.md:24-26]().
*   **Warnings:** Non-breaking issues like missing `stars_snapshot` for GitHub repos or missing `summary_zh` translations [reports/verification/2026-05-20.md:28-30]().
*   **Broken URLs:** A dedicated list of links that returned a non-200 status code during the multi-threaded check [reports/verification/2026-05-20.md:32-34]().

### 4. Reachable URL Sample
To provide transparency into the verification process, the report includes a sample of successfully checked URLs, noting the HTTP method used (typically `HEAD` with a `200` response) [reports/verification/2026-05-20.md:36-67]().

---

## Data Flow & Generation Logic

The verification report is the output of the `verify_catalog.py` script. The following diagram illustrates how data flows from the raw `projects.yaml` source through the validation logic to the final Markdown report.

### Logic Flow: Catalog Verification
Title: Verification Logic and Report Generation
```mermaid
graph TD
    subgraph "Data Input"
        YAML["projects.yaml"]
    end

    subgraph "verify_catalog.py Logic"
        SchemaCheck["validate_schema()"]
        LinkCheck["check_url_reachability()"]
        StatsGen["calculate_statistics()"]
    end

    subgraph "Code Entities"
        EntryClass["ProjectEntry Object"]
        Reporter["ReportGenerator Class"]
    end

    subgraph "Output"
        MD["reports/verification/YYYY-MM-DD.md"]
    end

    YAML -->|Load| EntryClass
    EntryClass --> SchemaCheck
    EntryClass --> LinkCheck
    SchemaCheck -->|Errors/Warnings| Reporter
    LinkCheck -->|HTTP Status| Reporter
    StatsGen -->|Aggregates| Reporter
    Reporter -->|Render Markdown| MD
```
**Sources:** [reports/verification/2026-05-20.md:1-67](), [reports/verification/2026-05-14.md:1-68]()

---

## Interpreting Report Results

### A "Clean" Report
A clean report (like the one from 2026-05-20) indicates that the catalog is ready for deployment. It shows "None" under Structural Errors, Warnings, and Broken URLs [reports/verification/2026-05-20.md:24-34](). The "GitHub in project categories" ratio should ideally be 100% for technical categories to ensure metadata sync compatibility [reports/verification/2026-05-20.md:6]().

### A "Failing" Report
If a report contains entries in the **Structural Errors** section, the CI/CD pipeline will fail, and `render_readme.py` will be blocked from updating the main README files. Common failure scenarios include:

1.  **Schema Mismatch:** A contributor added a new entry but forgot the `why_included` field.
2.  **Duplicate Entry:** Two different categories contain the same `repo_url`.
3.  **URL Rot:** A project was deleted or moved, causing a `404` error during the reachability check.

### Evolution Analysis
By comparing reports over time, maintainers can observe ecosystem trends. For example, between May 14 and May 20, 2026, the catalog grew from 178 to 184 entries, with notable growth in "Execution Substrates" and "Reference Harness Implementations" [reports/verification/2026-05-14.md:4,16,21](), [reports/verification/2026-05-20.md:4,16,21]().

### System Component Mapping
Title: Association of Report Sections to Code Concepts
```mermaid
graph LR
    subgraph "Verification Report Section"
        Summary["Summary Statistics"]
        CatCounts["Category Counts"]
        Errors["Structural Errors"]
        URLs["Broken URLs"]
    end

    subgraph "Code Entity Space"
        SyncLogic["sync_github_metadata.py"]
        SchemaDef["Entry Schema (projects.yaml)"]
        VerifyScript["verify_catalog.py"]
    end

    Summary ---|Validates| SyncLogic
    CatCounts ---|Reflects| SchemaDef
    Errors ---|Enforced by| VerifyScript
    URLs ---|Tested by| VerifyScript
```
**Sources:** [reports/verification/2026-05-20.md:3-34](), [reports/verification/2026-05-14.md:3-34]()

---

# Page: Historical Report Archive

# Historical Report Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/verification/2026-03-30.md](reports/verification/2026-03-30.md)
- [reports/verification/2026-04-02.md](reports/verification/2026-04-02.md)
- [reports/verification/2026-04-03.md](reports/verification/2026-04-03.md)
- [reports/verification/2026-04-10.md](reports/verification/2026-04-10.md)
- [reports/verification/2026-04-13.md](reports/verification/2026-04-13.md)
- [reports/verification/2026-04-15.md](reports/verification/2026-04-15.md)
- [reports/verification/2026-04-19.md](reports/verification/2026-04-19.md)
- [reports/verification/2026-04-22.md](reports/verification/2026-04-22.md)
- [reports/verification/2026-04-28.md](reports/verification/2026-04-28.md)
- [reports/verification/2026-05-06.md](reports/verification/2026-05-06.md)
- [reports/verification/2026-05-08.md](reports/verification/2026-05-08.md)
- [reports/verification/2026-05-12.md](reports/verification/2026-05-12.md)

</details>



The **Historical Report Archive** provides a longitudinal view of the Awesome Agent Harness ecosystem's growth and structural evolution. By analyzing verification reports generated between March 2026 and May 2026, we can observe the expansion of the catalog from 127 entries to over 180, reflecting the rapid maturation of agentic infrastructure.

## Data Flow & Generation Logic

The reports archived here are the output of the `verify_catalog.py` script. This script acts as the primary auditor for the `projects.yaml` database, ensuring that every entry adheres to the defined schema and that all external resources remain accessible.

### Verification Lifecycle Diagram

The following diagram illustrates how the `verify_catalog.py` script processes data to generate the historical reports found in `reports/verification/`.

**Catalog Verification and Report Generation**
```mermaid
graph TD
    subgraph "Data Input"
        YAML["projects.yaml"]
    end

    subgraph "verify_catalog.py Execution"
        Load["Load YAML Data"] --> Schema["Schema Validation"]
        Schema --> CatCheck["Category Consistency Check"]
        CatCheck --> LinkCheck["Multi-threaded URL Checker"]
        LinkCheck --> Stats["Calculate Growth Statistics"]
    end

    subgraph "Output Artifacts"
        Report["Verification Report (.md)"]
        History["reports/verification/YYYY-MM-DD.md"]
    end

    YAML --> Load
    Stats --> Report
    Report --> History
```
**Sources:** [reports/verification/2026-03-30.md:1-8](), [reports/verification/2026-05-12.md:1-8]()

## Ecosystem Growth Trends (2026 Q1-Q2)

The historical data reveals a steady climb in the number of curated resources. The total entry count grew by approximately 45% over the observed 50-day period.

| Date | Total Entries | GitHub Entries | GitHub Ratio |
| :--- | :---: | :---: | :---: |
| 2026-03-30 | 127 | 106 | 83.5% |
| 2026-04-10 | 145 | 121 | 83.4% |
| 2026-04-22 | 159 | 135 | 84.9% |
| 2026-05-08 | 171 | 146 | 85.4% |
| 2026-05-12 | 174 | 149 | 85.6% |

**Sources:** [reports/verification/2026-03-30.md:4-6](), [reports/verification/2026-04-10.md:4-6](), [reports/verification/2026-04-22.md:4-6](), [reports/verification/2026-05-08.md:4-6](), [reports/verification/2026-05-12.md:4-6]()

### Category Evolution

The growth was not uniform across all categories. The **Reference Harness Implementations** and **Execution Substrates & Sandboxing** categories saw the most significant influx of new projects.

**Category Growth Comparison**
```mermaid
lineChart
    title "Category Growth (March - May 2026)"
    x-axis "Time"
    y-axis "Number of Entries"
    "Reference Harnesses" : [17, 27, 32, 36, 37]
    "Execution/Sandboxing" : [10, 11, 16, 18, 19]
    "Orchestration" : [16, 19, 20, 21, 22]
    "Eval/Benchmarks" : [17, 17, 20, 21, 21]
```
**Sources:** [reports/verification/2026-03-30.md:14-22](), [reports/verification/2026-04-10.md:14-22](), [reports/verification/2026-04-22.md:14-22](), [reports/verification/2026-05-08.md:14-22](), [reports/verification/2026-05-12.md:14-22]()

## Technical Implementation of Reports

Each report in the archive is a standardized Markdown file. The structure is strictly enforced by the verification engine to ensure comparability across time.

### Key Verification Metrics

1.  **GitHub in Project Categories:** The system enforces a rule that 100% of entries in functional categories (excluding `Essential Readings`) must be GitHub repositories to ensure technical verifiability.
    *   *Implementation Reference:* [reports/verification/2026-05-12.md:6]()
2.  **URL Reachability:** Every report includes a "Reachable URL Sample" showing the HTTP method used (usually `HEAD` or `GET`) and the status code (`200`).
    *   *Implementation Reference:* [reports/verification/2026-04-28.md:38-41]()
3.  **Integrity Checks:** Reports explicitly list "Structural Errors" and "Warnings." Throughout the historical archive, these remained at "None," indicating high data quality maintenance.
    *   *Implementation Reference:* [reports/verification/2026-04-10.md:24-30]()

### System Mapping: Report Entities to Code

The following diagram maps the components found in the historical Markdown reports to the verification logic that produces them.

**Report Component Mapping**
```mermaid
graph LR
    subgraph "Markdown Report Entity"
        StatBlock["Summary Statistics"]
        CatTable["Category Counts Table"]
        UrlSample["Reachable URL Sample"]
    end

    subgraph "Verification Logic (verify_catalog.py)"
        SchemaVal["validate_schema()"]
        GithubCheck["enforce_github_ratio()"]
        AsyncHttp["check_urls_async()"]
    end

    StatBlock --> GithubCheck
    CatTable --> SchemaVal
    UrlSample --> AsyncHttp
```
**Sources:** [reports/verification/2026-05-12.md:4-8](), [reports/verification/2026-05-12.md:12-22](), [reports/verification/2026-05-12.md:38-67]()

## Summary of Major Milestones

*   **2026-03-30:** Initial baseline report with 127 entries. High concentration in `Essential Readings` (25) and `Harness Architecture` (16). [reports/verification/2026-03-30.md:4-22]()
*   **2026-04-10:** Significant jump in `Reference Harness Implementations` from 17 to 27 entries, reflecting the "Aider/OpenHands" era of autonomous coding agents. [reports/verification/2026-04-10.md:21]()
*   **2026-04-22:** `Execution Substrates & Sandboxing` grew by 60% (from 10 to 16), signaling a shift toward secure, isolated code execution as a standard harness requirement. [reports/verification/2026-04-22.md:16]()
*   **2026-05-12:** The catalog reaches 174 entries, maintaining a 100% GitHub ratio for project categories and 0 broken links across the entire history. [reports/verification/2026-05-12.md:4-8]()

**Sources:** [reports/verification/2026-03-30.md](), [reports/verification/2026-04-10.md](), [reports/verification/2026-04-22.md](), [reports/verification/2026-05-12.md]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/projects.yaml](data/projects.yaml)
- [docs/curation_policy.md](docs/curation_policy.md)
- [docs/taxonomy_iterations.md](docs/taxonomy_iterations.md)
- [reports/verification/2026-04-08.md](reports/verification/2026-04-08.md)
- [scripts/render_readme.py](scripts/render_readme.py)
- [scripts/verify_catalog.py](scripts/verify_catalog.py)

</details>



This glossary defines the technical terms, domain-specific jargon, and codebase entities used within the **Awesome Agent Harness** repository. It serves as a reference for onboarding engineers to understand both the "Agent Harness" domain and the automated pipeline that maintains the catalog.

## Domain Concepts

### Agent Harness Engineering
The practice of building the reliability and execution layer around an LLM "brain" [README.md:1-18](). Unlike a generic framework, a harness focuses on decoupling session logs, execution loops, and sandboxes to ensure long-horizon reliability [README.md:15-24]().
*   **Code Pointer:** Defined as the core scope in `docs/curation_policy.md` [docs/curation_policy.md:10-12]().

### Execution Substrate / Sandboxing
Isolated compute environments where an agent's generated code or tool calls are executed to prevent host system compromise.
*   **Implementation Examples:** MicroVMs (Arrakis), Cloud Sandboxes (E2B), and Kubernetes-native runtimes [README.md:33-33]().
*   **Category ID:** `execution-substrates-sandboxing` [data/projects.yaml:16-19]().

### Context & Working-State Engineering
The subsystem responsible for managing agent memory, session history, prompt construction, and persistent state across long-running tasks.
*   **Key Patterns:** Repo-mapping, planning-with-files, and session resumability [README.md:20-32]().
*   **Category ID:** `context-working-state-engineering` [data/projects.yaml:12-15]().

### Harness Primitives
The fundamental building blocks of an agent harness as defined by the repository's taxonomy: Architecture, Context, Execution, Protocols, Evaluation, Observability, and Governance [docs/taxonomy_iterations.md:25-28]().

---

## Codebase Entities & Data Schema

### Catalog Entry
A single project or resource record within the system. Every entry must adhere to a strict YAML schema to pass verification [scripts/render_readme.py:25-35]().

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `name` | The display name of the project. | [data/projects.yaml:45]() |
| `repo_url` | The primary URL (GitHub or Reference). | [data/projects.yaml:46]() |
| `category` | Must match one of the 9 defined category IDs. | [data/projects.yaml:47]() |
| `stars_snapshot` | Integer count of GitHub stars at last sync. | [data/projects.yaml:54]() |
| `why_included` | Technical justification for the entry's presence. | [data/projects.yaml:57]() |

### Category Anchor
A slugified string used for internal Markdown linking in the generated READMEs.
*   **Source:** Defined in the `categories` block of the YAML data [data/projects.yaml:9-41]().

### Featured Readings
A curated subset of non-GitHub entries (mostly engineering blogs from Anthropic, OpenAI, etc.) displayed at the top of the README [scripts/render_readme.py:89-98]().
*   **Source List:** `FEATURED_READING_NAMES` in the renderer [scripts/render_readme.py:37-50]().

---

## Technical Pipeline Diagrams

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a project description (Natural Language Space) is transformed into a structured YAML entry and finally rendered as a Markdown row (Code Entity Space).

**Entity Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Project Description & Why Included"]
    end

    subgraph "Code Entity Space (data/projects.yaml)"
        B["Entry Object"]
        B1["name: str"]
        B2["category: str"]
        B3["summary_en: str"]
    end

    subgraph "Automation Logic (scripts/)"
        C["render_readme.py"]
        D["escape_md()"]
        E["star_badge()"]
    end

    subgraph "Output Space (README.md)"
        F["Markdown Table Row"]
    end

    A -->|Manual Curation| B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
```
**Sources:** [data/projects.yaml:44-57](), [scripts/render_readme.py:61-64](), [scripts/render_readme.py:106-115](), [scripts/render_readme.py:180-190]()

### System Architecture: Verification & Sync
This diagram shows how the system maintains data integrity by bridging live GitHub metadata with the local catalog.

**Integrity Maintenance Loop**
```mermaid
graph LR
    subgraph "External State"
        GH["GitHub API / CLI"]
    end

    subgraph "Local Logic (scripts/)"
        V["verify_catalog.py"]
        S["sync_github_metadata.py"]
    end

    subgraph "Persistence (data/)"
        P["projects.yaml"]
    end

    subgraph "Reports (reports/)"
        R["Verification Report"]
    end

    GH -->|Fetch stars/dates| S
    S -->|Update updated_at| P
    P -->|Schema Check| V
    V -->|URL Reachability| GH
    V -->|Generate| R
```
**Sources:** [scripts/verify_catalog.py:105-128](), [scripts/verify_catalog.py:175-189](), [reports/verification/2026-04-08.md:1-8]()

---

## Abbreviations & Jargon

*   **ACP (Agent Client Protocol):** A standardized communication protocol for agents [README.md:34]().
*   **GitHub Ratio:** The percentage of entries in a category that are GitHub repositories. The system enforces a >90% ratio for project categories [scripts/verify_catalog.py:154-158]().
*   **MCP (Model Context Protocol):** A protocol for connecting AI models to data sources and tools [README.md:50]().
*   **Stale Entry:** A GitHub project that has not been updated in over 12 months. These are flagged as errors during verification [scripts/verify_catalog.py:130-147]().
*   **ZH Mirror:** The Chinese version of the catalog (`README_zh.md`), which must be perfectly synchronized with the English version [scripts/verify_catalog.py:163-170]().

**Sources:** [README.md:1-55](), [data/projects.yaml:1-190](), [scripts/render_readme.py:1-190](), [scripts/verify_catalog.py:1-190](), [docs/curation_policy.md:1-55](), [docs/taxonomy_iterations.md:1-84]()