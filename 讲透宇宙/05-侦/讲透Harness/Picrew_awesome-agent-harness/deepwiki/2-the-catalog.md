<!-- source: DeepWiki mcp.deepwiki.com · repo Picrew/awesome-agent-harness · page 2 The Catalog · fetched 2026-11-13 -->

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

