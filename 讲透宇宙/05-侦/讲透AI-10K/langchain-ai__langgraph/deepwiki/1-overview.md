<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [libs/langgraph/README.md](libs/langgraph/README.md)
- [libs/sdk-js/README.md](libs/sdk-js/README.md)
- [libs/sdk-py/MIGRATION.md](libs/sdk-py/MIGRATION.md)
- [libs/sdk-py/README.md](libs/sdk-py/README.md)

</details>



## Purpose and Scope

LangGraph is a low-level orchestration framework for building, managing, and deploying long-running, stateful multi-actor applications and agents with Large Language Models (LLMs) [README.md:12-24](), [libs/langgraph/README.md:20-22](). Unlike high-level abstractions, LangGraph provides foundational infrastructure without abstracting prompts or core agent architecture, giving developers complete control over deterministic and agentic workflows, execution logic, and latency [libs/langgraph/README.md:20-24](). It is specifically designed to handle the unique challenges of long-running workflows, such as durable execution, state persistence, cycle management, streaming, and human intervention [README.md:22-43](), [libs/langgraph/README.md:20-22]().

### Core Capabilities

LangGraph provides foundational infrastructure for production-grade agentic systems:

| Capability | Description | Implementation Reference |
|------------|-------------|--------------------------|
| **Durable Execution** | Agents persist through failures and resume from exact states | Automatically resumes from exactly where execution left off [README.md:39]() |
| **Human-in-the-Loop** | Inspect and modify agent state at any execution point | Incorporate human oversight during execution [README.md:40]() |
| **Comprehensive Memory** | Short-term working memory and long-term persistent storage | Short-term working memory for reasoning and long-term persistent memory across sessions [README.md:41]() |

The framework is inspired by Pregel and Apache Beam, utilizing a Bulk Synchronous Parallel (BSP) execution model [README.md:82](), [libs/langgraph/README.md:46]().

Sources: [README.md:22-43](), [libs/langgraph/README.md:20-28](), [README.md:80-82](), [libs/langgraph/README.md:44-46]()

## Architectural Components

The LangGraph ecosystem is organized as a monorepo containing multiple specialized Python and JavaScript/TypeScript libraries [AGENTS.md:3-73]().

### High-Level System Architecture

```mermaid
graph TB
    subgraph "CoreExecution[libs/langgraph]"
        "StateGraph[StateGraph]"
        "Pregel[Pregel Engine]"
    end
    
    subgraph "Persistence[checkpoint libraries]"
        "BaseCheckpointSaver[BaseCheckpointSaver]"
        "PostgresSaver[checkpoint-postgres]"
        "SqliteSaver[checkpoint-sqlite]"
    end
    
    subgraph "ClientSDKs[sdk-py]"
        "LangGraphClient[LangGraphClient]"
    end
    
    subgraph "Prebuilt[prebuilt]"
        "create_react_agent[create_react_agent()]"
        "ToolNode[ToolNode]"
    end
    
    "StateGraph" -->|"compiles to"| "Pregel"
    "Pregel" -->|"persists via"| "BaseCheckpointSaver"
    "LangGraphClient" -->|"HTTP / SSE"| "Pregel"
    "create_react_agent" -->|"builds on"| "StateGraph"
    "ToolNode" -->|"used in"| "StateGraph"
```

**Code Entity Mapping:**

1. **Core Execution Engine**:
   - `StateGraph`: The primary declarative builder for defining stateful workflow graphs [libs/langgraph/README.md:24-28]().
   - `Pregel`: The underlying execution engine implementing task scheduling, channel orchestration, and step-by-step execution [README.md:82](), [AGENTS.md:27-30]().

2. **Persistence Layer**:
   - `BaseCheckpointSaver`: The base interface for saving and loading execution checkpoints [AGENTS.md:65]().
   - `checkpoint-postgres` & `checkpoint-sqlite`: Production and local database implementations for state persistence [AGENTS.md:66-67]().

3. **Client SDKs**:
   - Python and JavaScript SDKs for interacting with deployed LangGraph servers and APIs [AGENTS.md:71-72](), [libs/sdk-py/README.md:17-21]().

4. **Prebuilt Components**:
   - `prebuilt`: High-level prepackaged agent architectures (such as ReAct agents) and tool execution nodes [AGENTS.md:70]().

Sources: [README.md:80-82](), [AGENTS.md:27-73](), [libs/langgraph/README.md:20-28](), [libs/sdk-py/README.md:17-21]()

## Package Ecosystem

The repository is structured as a monorepo under `libs/` with clear dependency boundaries [AGENTS.md:3-96]().

```mermaid
graph LR
    "checkpoint[checkpoint]"
    "checkpoint_postgres[checkpoint-postgres]"
    "checkpoint_sqlite[checkpoint-sqlite]"
    "prebuilt[prebuilt]"
    "langgraph[langgraph]"
    "sdk_py[sdk-py]"
    "cli[cli]"

    "checkpoint" --> "checkpoint_postgres"
    "checkpoint" --> "checkpoint_sqlite"
    "checkpoint" --> "prebuilt"
    "checkpoint" --> "langgraph"
    "prebuilt" --> "langgraph"
    "sdk_py" --> "langgraph"
    "sdk_py" --> "cli"
```

**Library Overview & Dependency Map:**

| Library | Role / Description | Downstream Dependents |
|---|---|---|
| `checkpoint` | Base interfaces for checkpointers [AGENTS.md:65]() | `checkpoint-postgres`, `checkpoint-sqlite`, `prebuilt`, `langgraph` [AGENTS.md:80-84]() |
| `checkpoint-postgres` | PostgreSQL checkpointer implementation [AGENTS.md:66]() | — |
| `checkpoint-sqlite` | SQLite checkpointer implementation [AGENTS.md:67]() | — |
| `prebuilt` | High-level APIs for creating agents and tools [AGENTS.md:70]() | `langgraph` [AGENTS.md:86-87]() |
| `langgraph` | Core framework for stateful, multi-actor agents [AGENTS.md:69]() | — |
| `sdk-py` | Python SDK for the LangGraph Server API [AGENTS.md:72]() | `langgraph`, `cli` [AGENTS.md:89-91]() |
| `cli` | Official command-line interface for LangGraph [AGENTS.md:68]() | — |
| `sdk-js` | JavaScript/TypeScript SDK for LangGraph REST API [AGENTS.md:71]() | Standalone [AGENTS.md:93]() |

Sources: [AGENTS.md:60-96]()

## Child Pages Overview

For further details on specific areas of the repository and ecosystem, consult the following child pages:

- [Example Notebooks and Tutorials](#1.1) — Guide to the `examples/` directory: RAG variants, multi-agent patterns, LATS/reflexion/rewoo planning agents, human-in-the-loop, subgraphs, code assistant, and utility tools.
- [Documentation Site and Redirects](#1.2) — Document the `docs/` directory, `llms.txt`, redirect generation script, and GitHub Pages redirect deployment workflow.

Sources: [README.md:61-75]()

## Integration with Ecosystem

LangGraph integrates tightly with the broader LangChain ecosystem while remaining fully functional as an independent runtime engine [README.md:50-58](), [README.md:82](), [AGENTS.md:27-35]():
- **LangChain**: Provides composable components (models, prompt templates, tools) used inside graph nodes [README.md:55]().
- **LangSmith**: Provides tracing, observability, evaluation, and production monitoring for agent runs [README.md:42](), [README.md:56]().
- **LangSmith Deployment**: Purpose-built hosting platform for long-running, stateful LangGraph workloads [README.md:57]().

Sources: [README.md:42-58](), [README.md:82](), [AGENTS.md:27-35]()

---

## 1.1. Example Notebooks and Tutorials

For detailed walkthroughs, code samples, and architectural patterns, see [Example Notebooks and Tutorials](#1.1). This child page covers the contents of the `examples/` directory, including RAG implementations, multi-agent patterns, advanced planning architectures (LATS, Reflexion, ReWoo), human-in-the-loop interactions, nested subgraphs, code assistants, and delta-channel utility tools.

Sources: [README.md:71-74]()

## 1.2. Documentation Site and Redirects

For details on documentation infrastructure, see [Documentation Site and Redirects](#1.2). This child page documents the `docs/` directory, `llms.txt`, custom redirect generation scripts, and GitHub Pages workflows used for documentation publishing and routing.

Sources: [README.md:61-63]()

---

