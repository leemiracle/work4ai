<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 7 Benchmarks and Sample Data · fetched 2026-11-13 -->

# Benchmarks and Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/.env.example](benchmarks/.env.example)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/README.zh.md](benchmarks/README.zh.md)
- [benchmarks/adapters/__init__.py](benchmarks/adapters/__init__.py)
- [benchmarks/adapters/_profile.py](benchmarks/adapters/_profile.py)
- [benchmarks/adapters/base.py](benchmarks/adapters/base.py)
- [benchmarks/adapters/evermembench.py](benchmarks/adapters/evermembench.py)
- [benchmarks/adapters/locomo.py](benchmarks/adapters/locomo.py)
- [benchmarks/adapters/longmemeval.py](benchmarks/adapters/longmemeval.py)
- [benchmarks/run.py](benchmarks/run.py)

</details>



This page provides a high-level overview of the data formats used within EverOS for ingestion, testing, and benchmarking. EverOS relies on structured JSON formats to bridge the gap between raw natural language conversations and the internal memory extraction pipelines.

## Overview of Data Formats

EverOS utilizes three primary categories of data formats to ensure consistency across the ingestion and retrieval lifecycle:

1.  **Chat Session Fixtures**: Standardized JSON structures representing historical conversations. These are used for batch ingestion and system testing.
2.  **E2E Script Fixtures**: Specialized formats for end-to-end testing of the `memorize` pipeline, covering both standard chat and complex agent tool-calling trajectories.
3.  **Benchmark Data**: A set of four benchmarks (LoCoMo, LongMemEval, EverMemBench, SubtleMemory) designed for evaluating long-context memory and retrieval performance.

### Data Space Mapping
The following diagram bridges the "Natural Language Space" (human-readable chat) to the "Code Entity Space" (internal system models).

**Title: Data Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Chat Message"]
        B["User Metadata"]
        C["Tool/Agent Action"]
    end

    subgraph "CodeEntitySpace_EverOS"
        A1["MessageItem (DTO)"]
        B1["UserDetail (Model)"]
        C1["ToolCall (Model)"]
        D1["ConversationMeta (Model)"]
    end

    A --> A1
    B --> B1
    B1 -- "Stored in user_details" --> D1
    C --> C1
    A1 -- "Contains" --> C1
```
Sources: [benchmarks/README.md:65-70]()

---

## Chat Session Fixtures

EverOS includes sample datasets to demonstrate how to structure input for the system. These files support both English and Chinese (CJK) content and are categorized by the conversational "scene."

### Solo and Team Chat
*   **Solo Chat**: Represents 1:1 interactions between a human and an AI assistant. These fixtures typically include a single `sender_id` with `role: "user"` interacting with the assistant.
*   **Team Chat**: Represents group discussions with multiple human participants. This format includes rich metadata to map specific roles and responsibilities to message senders, allowing the system to track distinct profiles within a single session.

### Common Schema
The ingestion format follows the `MessageItem` schema required by the `POST /api/v2/memory/add` endpoint.
*   **`session_id`**: A unique identifier for the conversation thread.
*   **`messages`**: A chronological array of objects containing `sender_id`, `role`, `timestamp` (in milliseconds), and `content`.

For details on these formats and how to use them for local testing, see [Chat Session Fixtures and E2E Memorize Script](#7.1).

Sources: [benchmarks/README.md:65-70]()

---

## E2E Memorize Script Fixtures

The end-to-end testing suite uses specialized fixtures to validate the `memorize` pipeline, ensuring that raw messages are correctly transformed into structured memory types like `Episodes` and `AtomicFacts`.

### Chat vs. Agent Sessions
*   **`chat_session.json`**: Focuses on multi-topic human conversations. It tests the system's ability to detect boundaries between unrelated topics, such as transitioning from a technical discussion to personal preferences.
*   **`agent_session.json`**: Specifically designed for "Agentic" memory. It includes interleaved tool call requests and results, representing an agent performing automated tasks using external tools.

### Execution Flow
The E2E script interacts with the FastAPI entrypoint to ingest data and then triggers a flush to finalize extraction.

**Title: E2E Fixture Processing Flow**
```mermaid
sequenceDiagram
    participant CLI as "e2e_memorize_script"
    participant API as "app.py (FastAPI)"
    participant MEM as "memorize.py (Service)"

    CLI->>CLI: Load chat_session.json
    loop Each Message
        CLI->>API: POST /api/v2/memory/add
        API->>MEM: execute_memorize()
    end
    CLI->>API: POST /api/v2/memory/flush
    Note over CLI, API: Validate Episode/AtomicFact creation
```
Sources: [benchmarks/run.py:140-174]()

---

## Benchmark Harness

The `benchmarks/` directory contains a comprehensive harness for evaluating EverOS's memory and retrieval capabilities. It includes four distinct benchmarks: LoCoMo, LongMemEval, EverMemBench, and SubtleMemory. The harness operates through a four-stage pipeline: ADD, SEARCH, ANSWER, and JUDGE.

**Title: Benchmark Harness Stages**
```mermaid
graph TD
    A[Start] --> B{ADD Stage};
    B --> C{SEARCH Stage};
    C --> D{ANSWER Stage};
    D --> E{JUDGE Stage};
    E --> F[End];

    subgraph "ADD Stage"
        B1["Ingest conversations into EverOS"]
        B2["Extract memories"]
    end

    subgraph "SEARCH Stage"
        C1["Perform retrieval for each question"]
        C2["Record injected episodes"]
    end

    subgraph "ANSWER Stage"
        D1["Generate answers based on retrieved episodes"]
    end

    subgraph "JUDGE Stage"
        E1["Grade answers against reference"]
    end

    B --> B1;
    B --> B2;
    C --> C1;
    C --> C2;
    D --> D1;
    E --> E1;
```
Sources: [benchmarks/README.md:3-4](), [benchmarks/README.md:65-70]()

### Benchmarks
Each benchmark has its own adapter in `benchmarks/adapters/` that defines how to load data, identify owners, determine gold standard evidence, and specify the judging criteria [benchmarks/adapters/base.py:1-23]().

*   **LoCoMo**: Evaluates long-context memory with a focus on multi-hop, temporal, and open-domain questions [benchmarks/adapters/locomo.py:1-14]().
*   **LongMemEval**: Focuses on multi-session and temporal reasoning, with a specific hybrid judge that applies category-based leniency clauses [benchmarks/adapters/longmemeval.py:1-17]().
*   **EverMemBench**: A dynamic benchmark where session names are recovered from raw data, and gold evidence is mapped from `dia` IDs to store session names [benchmarks/adapters/evermembench.py:1-16]().
*   **SubtleMemory**: Involves persona-based memory, often requiring routing questions between different answer contracts based on conflict detection [benchmarks/README.md:120-122]().

### Configuration and Execution
The harness uses `benchmarks/run.py` as its main driver and `benchmarks/reproduce.sh` for simplified execution. Configuration for models, `top_k` values, retrieval settings, and concurrency is managed via `benchmarks/configs/*.toml` files and environment variables in `benchmarks/.env` [benchmarks/README.md:43-44](), [benchmarks/.env.example:1-72]().

For detailed instructions on setting up and running the benchmarks, see [Benchmark Harness: Runner, Adapters, and Configs](#7.2).

### Metrics and Reporting
The `benchmarks/metrics` package handles the calculation of core accuracy and information retrieval (IR) metrics. Results are stored in a structured directory `benchmarks/results/<Dataset>/<run>/` including `report.txt`, `report.json`, and `run_spec.json` [benchmarks/README.md:77-88]().

For more information on metrics, result reporting, and operational gates, see [Benchmark Metrics and Result Reporting](#7.3).

Sources: [benchmarks/README.md:1-4](), [benchmarks/README.md:18-28](), [benchmarks/README.md:31-44](), [benchmarks/README.md:48-74](), [benchmarks/README.md:77-91](), [benchmarks/README.md:94-122](), [benchmarks/README.md:129-139](), [benchmarks/README.zh.md:1-4](), [benchmarks/README.zh.md:18-28](), [benchmarks/README.zh.md:31-41](), [benchmarks/README.zh.md:45-71](), [benchmarks/README.zh.md:75-86](), [benchmarks/README.zh.md:90-107](), [benchmarks/README.zh.md:110-123](), [benchmarks/adapters/__init__.py:1-19](), [benchmarks/adapters/base.py:1-23](), [benchmarks/adapters/evermembench.py:1-16](), [benchmarks/adapters/locomo.py:1-14](), [benchmarks/adapters/longmemeval.py:1-17](), [benchmarks/run.py:1-11](), [benchmarks/.env.example:1-72]()

---

## Child Pages

- [Chat Session Fixtures and E2E Memorize Script](#7.1) — The `scripts/e2e_memorize` tool: `run.py` CLI for end-to-end memorize testing, `chat_session.json` and `agent_session.json` fixture formats, the `solo_chat` and `team_chat` data files, and how to use them for local testing.
- [Benchmark Harness: Runner, Adapters, and Configs](#7.2) — The `benchmarks/` directory: `reproduce.sh` and `run.py`, the ADD/SEARCH/ANSWER/JUDGE stage pipeline with resumable JSONL output, per-dataset adapters (`locomo`, `longmemeval`, `evermembench`, `subtlememory`, `base`), `benchmarks/configs/*.toml`, `.env` roles (extraction/decider/answer/judge models), data preparation, and the harness guard unit tests.
- [Benchmark Metrics and Result Reporting](#7.3) — The `benchmarks/metrics` package: core accuracy/judge metrics and IR metrics (recall@k, nDCG), the headline metric definition, run identity and result directory structure, operational gates (add-failure gate, quiesce between passes, fleet shard guard, no-exemptions rule), and how numbers are published.

---

