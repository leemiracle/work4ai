<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 8 Use Cases and Integrations · fetched 2026-11-13 -->

# Use Cases and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/BRANCH_PROTECTION.md](.github/BRANCH_PROTECTION.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/migration-to-1.0.0.md](docs/migration-to-1.0.0.md)
- [docs/use-cases.md](docs/use-cases.md)
- [scripts/check_deprecated_names.py](scripts/check_deprecated_names.py)
- [use-cases/README.md](use-cases/README.md)
- [use-cases/claude-code-plugin/README.md](use-cases/claude-code-plugin/README.md)

</details>



This page provides an overview of the EverOS use-case ecosystem. EverOS is designed as a foundational memory layer for diverse AI applications, providing a standardized way to store and recall experiences across sessions. The integrations range from developer productivity tools like the Claude Code CLI plugin to narrative-driven story engines and sophisticated persona management systems.

## Ecosystem Overview

The EverOS integration strategy focuses on providing persistent, structured memory to agents and users via a standardized HTTP API. These integrations leverage the local-first storage stack—Markdown, SQLite, and LanceDB—to ensure data sovereignty and retrieval performance.

| Integration | Primary Goal | Core Subsystem / Endpoint |
| :--- | :--- | :--- |
| **Claude Code Plugin** | IDE/CLI Persistent Memory | `/api/v2/memory/add`, `/api/v2/memory/search` |
| **Game of Thrones Story Demo** | Narrative Context & Q&A | `/api/v2/memory/search` (Episode/Profile) |
| **OpenHer Persona** | Behavioral & Relationship Memory | `EverMemosMixin`, Neural Pipeline |
| **Langfuse / OTel** | Traceability & Observability | OpenTelemetry Spans, `[observability]` config |
| **Netlify Relay Deployment** | Public Demo Exposure | `relay.mjs`, Netlify Functions |

---

## Claude Code Plugin

The **EverMem** plugin for the Claude Code CLI transforms a standard terminal-based LLM into a memory-augmented assistant. It allows the CLI to automatically save and recall context from past coding sessions [use-cases/claude-code-plugin/README.md:1-4]().

*   **Hook Architecture**: Implements a lifecycle system including `SessionStart` (to fetch recent context), `UserPromptSubmit` (to search relevant memories), and `SessionEnd` hooks to synchronize interactions [use-cases/claude-code-plugin/README.md:213-231]().
*   **Slash Commands**: Provides native CLI commands such as `/evermem:search` for manual retrieval, `/evermem:ask` for memory-augmented queries, and `/evermem:hub` to launch the dashboard [use-cases/claude-code-plugin/README.md:80-88]().
*   **Memory Hub**: A visual dashboard featuring a GitHub-style activity heatmap, project-based grouping, and memory statistics [use-cases/claude-code-plugin/README.md:115-124]().

For details, see [Claude Code Plugin](#8.1).

**Sources:** [use-cases/claude-code-plugin/README.md:1-231]()

---

## Game of Thrones Story Memory Demo

The **EverMem Story Memory Demo** showcases how EverOS handles complex narrative data by providing an interactive Q&A experience with "A Game of Thrones" (Book 1).

*   **Side-by-Side Comparison**: Streams two AI responses simultaneously—one with memory context retrieved from EverOS and one using only the LLM's base training data.
*   **Data Pipeline**: Narrative boundaries are detected automatically, and content is uploaded as structured memories with metadata.
*   **Tech Stack**: Built with React 18, Node.js/Express, and the EverOS HTTP API.

For details, see [Game of Thrones Story Memory Demo](#8.2).

---

## OpenHer Persona Memory Integration

**OpenHer** is an open-source persona engine where personality emerges from neural drives and memory rather than static prompts [use-cases/README.md:119-127]().

*   **Memory Layers**: Distinguishes between Style Memory (habits), Local Facts (preferences), and Long-Term Memory (episodic history powered by EverOS).
*   **Relationship Evolution**: Maps memory into key dimensions (Relationship Depth, Emotional Valence, Trust Level) to differentiate between strangers and old friends.
*   **Async Retrieval Pattern**: Retrieval is async and two-stage so the agent never freezes while waiting for context.

For details, see [OpenHer Persona Memory Integration](#8.3).

**Sources:** [use-cases/README.md:119-127]()

---

## Langfuse / OpenTelemetry Observability

EverOS v1.2.0+ provides native support for observability through OpenTelemetry (OTel), allowing developers to trace the entire memory lifecycle without extra instrumentation code.

*   **Native Spans**: Emits spans for operations like `everos.memory.add`, `everos.extract`, and `everos.memory.search`.
*   **Langfuse Integration**: The `[observability]` config block enables automatic export to Langfuse via OTLP by providing `langfuse_public_key`, `langfuse_secret_key`, and `langfuse_host`.
*   **Recall Scoring**: Pushes `recall_top_score` (calibrated for HYBRID/AGENTIC) and `recall_top_score_raw` (for KEYWORD/VECTOR) as Langfuse scores.
*   **Demo Utilities**: Includes `demo.py` to drive a server through a memory lifecycle and `replay.py` to push recorded traces into a Langfuse project.

For details, see [Langfuse / OpenTelemetry Observability](#8.4).

**Sources:** [examples/langfuse/README.md:1-115](), [examples/langfuse/demo.py:1-20](), [examples/langfuse/recorded_trace.json:12-20](), [examples/langfuse/replay.py:1-25]()

---

## Netlify Relay Deployment

The `deploy/netlify_relay` package provides a lightweight Node.js-based Netlify Function (`relay.mjs`) that acts as a proxy for an EverOS instance. This enables public exposure of EverOS demos and applications hosted on Netlify.

*   **Proxy Function**: The `relay.mjs` script forwards requests to a running EverOS backend, handling necessary headers and routing.
*   **Netlify Configuration**: The `netlify.toml` file configures the Netlify Functions and redirects to enable the relay.
*   **Public Demos**: Used to expose EverOS-powered demos and applications to the public internet securely.

For details, see [Netlify Relay Deployment](#8.5).

---

## Integration Architecture: Bridge to Code Entities

The following diagram maps high-level use cases to the specific code entities and API routes they consume within the EverOS codebase.

**Use Case to Code Mapping**
```mermaid
graph TD
    subgraph "Use_Case_Layer"
        CC["Claude_Code_Plugin"]
        GOT["Game_of_Thrones_Demo"]
        OH["OpenHer_Persona"]
        LF["Langfuse_Observability"]
        NR["Netlify_Relay"]
    end

    subgraph "EverOS_Entrypoints"
        ADD["/api/v2/memory/add"]
        SRCH["/api/v2/memory/search"]
        FLSH["/api/v2/memory/flush"]
        OME_TRIG["/api/v2/ome/trigger"]
    end

    subgraph "EverOS_Core_Observability"
        TLP["TracingLifespanProvider"]
        MS["memory_span"]
        SGU["set_generation_usage"]
        PS["push_score"]
    end

    CC -- "Save Session" --> ADD
    CC -- "Retrieve Context" --> SRCH
    GOT -- "Q&A Query" --> SRCH
    OH -- "Remember Behavioral Signal" --> ADD
    OH -- "Retrieve Persona Context" --> SRCH
    LF -- "Traces Memory Operations" --> TLP
    LF -- "Records Token Usage" --> SGU
    LF -- "Records Recall Score" --> PS
    NR -- "Forwards Requests" --> ADD
    NR -- "Forwards Requests" --> SRCH
    NR -- "Forwards Requests" --> FLSH
    NR -- "Forwards Requests" --> OME_TRIG
    
    ADD -- "Traced via" --> MS
    SRCH -- "Traced via" --> MS
    FLSH -- "Traced via" --> MS
    OME_TRIG -- "Triggers OME Reflection" --> MS
```
**Sources:** [examples/langfuse/README.md:99-106](), [docs/migration-to-1.0.0.md:9-16]()

---

## Data Flow: Ingestion to Retrieval

This sequence diagram illustrates the lifecycle of a memory from a user interaction in a client tool to its eventual retrieval as context.

**End-to-End Integration Flow**
```mermaid
sequenceDiagram
    participant U as "User / Agent"
    participant P as "Client_Application (e.g. Claude Code Plugin)"
    participant NR as "Netlify_Relay (Optional)"
    participant API as "EverOS_FastAPI"
    participant CASC as "Cascade_Daemon"
    participant INF as "Markdown_&_LanceDB"

    U->>P: "Interacts (Chat/Task)"
    P->>NR: "POST /api/v2/memory/add (if public)"
    NR->>API: "POST /api/v2/memory/add"
    API->>INF: "Write to .md files"
    Note over CASC, INF: "Cascade_Worker syncs Markdown to Vector Index"
    
    U->>P: "New Session / Turn"
    P->>NR: "POST /api/v2/memory/search (if public)"
    NR->>API: "POST /api/v2/memory/search"
    API->>INF: "LanceDB_Manager search"
    INF-->>API: "MemoryHit list"
    API-->>NR: "Structured JSON Context"
    NR-->>P: "Structured JSON Context"
    P-->>U: "Memory-Augmented Response"
```
**Sources:** [examples/langfuse/README.md:99-105](), [use-cases/claude-code-plugin/README.md:207-234]()

---

