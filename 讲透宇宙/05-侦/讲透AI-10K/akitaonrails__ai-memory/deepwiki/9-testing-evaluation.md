<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 9 Testing & Evaluation · fetched 2026-11-19 -->

# Testing & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/tests/suite/main.rs](crates/ai-memory-cli/tests/suite/main.rs)
- [evals/Cargo.toml](evals/Cargo.toml)
- [evals/README.md](evals/README.md)
- [evals/src/ab.rs](evals/src/ab.rs)
- [evals/src/main.rs](evals/src/main.rs)
- [evals/src/retrieval/dataset.rs](evals/src/retrieval/dataset.rs)
- [evals/src/retrieval/mod.rs](evals/src/retrieval/mod.rs)
- [evals/src/retrieval/qa.rs](evals/src/retrieval/qa.rs)
- [evals/src/retrieval/query.rs](evals/src/retrieval/query.rs)
- [evals/src/retrieval/report.rs](evals/src/retrieval/report.rs)
- [evals/src/retrieval/score.rs](evals/src/retrieval/score.rs)
- [evals/src/retrieval/server.rs](evals/src/retrieval/server.rs)
- [evals/tests/smoke.rs](evals/tests/smoke.rs)

</details>



The `ai-memory` codebase employs a multi-layered testing strategy to ensure reliability across its storage, ingestion, and retrieval pipelines. This includes standard unit tests, complex integration tests for the MCP/Admin surface, end-to-end shell scripts for agent handoffs, and a dedicated LLM evaluation harness (`ai-memory-eval`) for measuring consolidation quality and retrieval recall.

### Testing Architecture Overview

The testing infrastructure bridges raw code execution in Rust with the natural language space where LLMs and agents operate.

**Diagram: Testing Layer Coverage**
```mermaid
graph TD
    subgraph "External_Space"
        "handoff_smoke_sh"["handoff_smoke.sh (E2E)"]
        "ai_memory_eval_CLI"["ai_memory_eval CLI (evals/src/main.rs)"]
        "ai_memory_CLI"["ai-memory CLI (crates/ai-memory-cli)"]
    end

    subgraph "Admin_API_Layer"
        "admin_router"["admin_router (crates/ai-memory-mcp)"]
        "AdminState"["AdminState (crates/ai-memory-mcp)"]
    end

    subgraph "Core_Logic"
        "Wiki"["Wiki (crates/ai-memory-wiki)"]
        "Consolidator"["Consolidator (ai_memory_consolidate)"]
        "RetrievalTuning"["RetrievalTuning (ai-memory-store)"]
    end

    subgraph "Storage_Layer"
        "Store"["Store (crates/ai-memory-store)"]
        "WriterHandle"["WriterHandle (crates/ai-memory-store)"]
        "ReaderPool"["ReaderPool (crates/ai-memory-store)"]
    end

    "handoff_smoke_sh" -- "HTTP POST/GET" --> "admin_router"
    "ai_memory_eval_CLI" -- "Direct Call" --> "Consolidator"
    "ai_memory_eval_CLI" -- "Spawns" --> "ai_memory_serve"
    "ai_memory_serve" -- "HTTP/MCP" --> "admin_router"
    "ai_memory_CLI" -- "HTTP/MCP" --> "admin_router"
    "admin_router" -- "Uses" --> "AdminState"
    "AdminState" -- "Coordinates" --> "Wiki"
    "AdminState" -- "Coordinates" --> "Store"
    "Wiki" -- "Mutates" --> "WriterHandle"
    "Store" -- "Wraps" --> "WriterHandle"
    "ReaderPool" -- "Applies" --> "RetrievalTuning"
    "AdminState" -- "Queries" --> "ReaderPool"
```
Sources: [crates/ai-memory-store/tests/suite/mod.rs:1-35](), [evals/src/main.rs:1-14](), [evals/README.md:1-21]()

---

## 9.1 Integration & End-to-End Tests

Integration tests are primarily located in `crates/ai-memory-mcp/tests/suite` and `crates/ai-memory-store/tests/suite`. These tests instantiate a real `AdminState` backed by a temporary directory (`TempDir`) and a live SQLite `Store` to exercise the `admin_router` via `tower::ServiceExt::oneshot`. The `crates/ai-memory-cli/tests/suite/main.rs` harness defines numerous sibling modules (`auth_default_e2e`, `backfill_e2e`, `doctor_e2e`, `packaging`, `plugins`, etc.) covering CLI operations [crates/ai-memory-cli/tests/suite/main.rs:1-54]().

Key coverage areas include admin bootstrapping, project purging/renaming, maintenance tasks (`reorg`, `lint`, `forget-sweep`, `embed`), MCP transport modes (`mcp_bridge_stdio.rs`), and agent messaging. End-to-end smoke scripts validate shell hook ingestion pipelines and secret sanitization under realistic environments.

For details, see [Integration & End-to-End Tests](#9.1).

Sources: [crates/ai-memory-cli/tests/suite/main.rs:1-54](), [crates/ai-memory-store/tests/suite/mod.rs:1-35]()

---

## 9.2 Evaluation Harness & Benchmarks

The `evals/` workspace member contains a specialized binary (`ai-memory-eval`) defined in `evals/src/main.rs` for executing LLM provider A/B comparisons (`ab`), observation projections (`projection`), evidence-sufficiency abstention sweeps (`abstention`), and pinned retrieval benchmarks (`retrieval`) [evals/src/main.rs:1-66](). It is excluded from production binaries but fully integrated into CI testing workflows [evals/README.md:19-24]().

**Diagram: Retrieval Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Dataset_Layer"
        "DatasetVariant"["DatasetVariant (evals/src/retrieval/dataset.rs)"]
    end

    subgraph "Evaluator_Harness"
        "RetrievalArgs"["RetrievalArgs (evals/src/retrieval/mod.rs)"]
        "EvalServer"["EvalServer (evals/src/retrieval/server.rs)"]
    end

    subgraph "Server_Stack"
        "HookIngest"["POST /hook/batch (evals/src/retrieval/ingest.rs)"]
        "MemoryQuery"["memory_query (evals/src/retrieval/query.rs)"]
        "Store"["Store (ai-memory-store)"]
    end

    subgraph "Scoring_And_Reporting"
        "score_question"["score_question (evals/src/retrieval/score.rs)"]
        "Report"["Report (evals/src/retrieval/report.rs)"]
    end

    "DatasetVariant" -- "Loads" --> "RetrievalArgs"
    "RetrievalArgs" -- "Configures" --> "EvalServer"
    "EvalServer" -- "Replays" --> "HookIngest"
    "HookIngest" -- "Writes" --> "Store"
    "EvalServer" -- "Queries" --> "MemoryQuery"
    "MemoryQuery" -- "Reads" --> "Store"
    "MemoryQuery" -- "Outputs" --> "score_question"
    "score_question" -- "Aggregates" --> "Report"
```
Sources: [evals/src/retrieval/mod.rs:1-166](), [evals/src/retrieval/dataset.rs:1-175](), [evals/src/retrieval/query.rs:1-185](), [evals/src/retrieval/score.rs:1-176](), [evals/src/retrieval/report.rs:1-186]()

The harness reports the accuracy/latency/context triple (`hit@k`, `recall@k`, `recall-all@k`, round-trip latency percentiles, and token cost estimations) alongside literal fidelity checks for consolidation prompts [evals/src/retrieval/mod.rs:9-17]().

For details, see [Evaluation Harness & Benchmarks](#9.2).

Sources: [evals/src/main.rs:1-66](), [evals/src/retrieval/mod.rs:1-166](), [evals/README.md:1-111]()

---

## 9.3 Companion Crates & Tools

The `companions/` directory houses peripheral tools, SDKs, services, and graphical interfaces that interface with `ai-memory`. These include TypeScript/Rust client SDKs, bidirectional sync daemons, Tauri/Swift desktop applications, and memory migration importers. Each companion project maintains its own test suites and verification flows within CI.

For details, see [Companion Crates & Tools](#9.3).

Sources: [evals/README.md:19-24]()

---

