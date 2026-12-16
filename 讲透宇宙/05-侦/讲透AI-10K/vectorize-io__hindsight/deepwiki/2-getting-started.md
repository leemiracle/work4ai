<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/standalone/start-all.sh](docker/standalone/start-all.sh)
- [docker/standalone/test-start-all.sh](docker/standalone/test-start-all.sh)
- [hindsight-api-slim/hindsight_api/http_probe.py](hindsight-api-slim/hindsight_api/http_probe.py)
- [hindsight-api-slim/tests/test_http_probe.py](hindsight-api-slim/tests/test_http_probe.py)
- [hindsight-control-plane/bin/cli.js](hindsight-control-plane/bin/cli.js)
- [hindsight-control-plane/tests/lib/cli-bind-host.test.ts](hindsight-control-plane/tests/lib/cli-bind-host.test.ts)
- [hindsight-docs/docs/developer/api/quickstart.mdx](hindsight-docs/docs/developer/api/quickstart.mdx)
- [hindsight-docs/docs/developer/installation.md](hindsight-docs/docs/developer/installation.md)
- [hindsight-docs/versioned_docs/version-1.2/developer/installation.md](hindsight-docs/versioned_docs/version-1.2/developer/installation.md)
- [skills/hindsight-docs/references/developer/api/quickstart.md](skills/hindsight-docs/references/developer/api/quickstart.md)
- [skills/hindsight-docs/references/developer/installation.md](skills/hindsight-docs/references/developer/installation.md)

</details>



The purpose of this page is to provide quick-start paths for different user types—API users, embedded SDK users, and framework integrators—while covering the three core memory operations (`retain`, `recall`, and `reflect`) [README.md:35-37](), [hindsight-docs/docs/developer/api/quickstart.mdx:116-120](). As a parent page, this section offers a high-level overview and links directly to detailed child pages for installation procedures, complete tutorials, and embedded daemon configurations.

Sources: [README.md:35-37](), [hindsight-docs/docs/developer/api/quickstart.mdx:116-120]()

---

## Quick-Start Paths

Hindsight offers tailored quick-start paths depending on your hosting preferences and language stack [README.md:68-120](). API users can quickly spin up a Docker container running both the FastAPI backend and Next.js control plane [hindsight-docs/docs/developer/installation.md:75-88](). Python developers can install the core API server via `pip` or use the zero-config embedded client mode [README.md:98-104](). Framework integrators leverage generated client SDKs across Python, TypeScript, Go, and Rust to connect their agents to Hindsight [hindsight-docs/docs/developer/api/quickstart.mdx:20-110]().

For detailed instructions covering Docker variants, pip packages, Helm charts, and platform requirements, see [Installation](#2.1).

### Diagram: API Deployment Architecture
```mermaid
graph LR
    User["ClientSDK"] -->|"POST /banks/{bank_id}/memories"| API["hindsight_api.http:app"]
    
    subgraph DockerContainer
        API --> Engine["hindsight_api.memory_engine:MemoryEngine"]
        Engine --> DB["pg0 (EmbeddedPostgreSQL)"]
    end
```
Sources: [README.md:68-88](), [hindsight-docs/docs/developer/installation.md:37-88](), [docker/standalone/start-all.sh:132-133]()

---

## The Three Core Operations

Hindsight revolves around three core primitives that transition raw agent interactions into structured, long-term semantic knowledge [hindsight-docs/docs/developer/api/quickstart.mdx:114-121]():

1. **Retain**: Processes unstructured text or file attachments, extracts atomic facts, resolves entities, and stores them in isolated memory bank tables [hindsight-docs/docs/developer/api/quickstart.mdx:118]().
2. **Recall**: Executes multi-strategy retrieval (combining semantic vector search, keyword BM25, graph traversal, and temporal indexing) with Reciprocal Rank Fusion [hindsight-docs/docs/developer/api/quickstart.mdx:119]().
3. **Reflect**: Synthesizes recalled memories using autonomous multi-step reasoning, markdown formatting, and configurable dispositions to generate agent responses [hindsight-docs/docs/developer/api/quickstart.mdx:120]().

For end-to-end code walkthroughs across Python, TypeScript, and the CLI, see [Quick Start Guide](#2.2).

### Diagram: Core Operations Pipeline
```mermaid
graph TB
    Input["RawTextOrDocument"] --> RetainOp["client.retain(bank_id, content)"]
    
    subgraph EnginePipeline
        RetainOp --> Extract["FactExtractionAndEntityResolution"]
        Extract --> Store["INSERT INTO memory_units"]
        Store -.-> RecallOp["client.recall(bank_id, query)"]
        RecallOp --> Tempr["TEMPR Multi-Strategy Search"]
        Tempr --> Rrf["ReciprocalRankFusionAndRerank"]
        Rrf -.-> ReflectOp["client.reflect(bank_id, query)"]
        ReflectOp --> Reason["DispositionAwareReflector"]
    end
```
Sources: [hindsight-docs/docs/developer/api/quickstart.mdx:114-121]()

---

## Embedded Mode and Client SDKs

For single-user applications or local environments where managing a standalone server is unnecessary, Hindsight provides embedded operating modes and rich client integrations [README.md:35-36](). The embedded SDK automatically manages local database lifecycle instances and background daemons without external container dependencies [README.md:128-136]().

For full architectural details on auto-daemon spawning, configuration profiles, the control center UI, and idle timeouts, see [Embedded Mode Setup](#2.3).

Sources: [README.md:35-36](), [README.md:128-136]()

---

## Child Pages

- **[Installation](#2.1)** — Comprehensive coverage of Docker images (full and slim), pip packages, Helm charts, and requirements.
- **[Quick Start Guide](#2.2)** — Step-by-step code walkthroughs for creating memory banks, retaining, recalling, and reflecting in Python, TypeScript, and CLI.
- **[Embedded Mode Setup](#2.3)** — Details on the `hindsight-embed` zero-config daemon, profiles, control center UI, and `HindsightEmbedded`.

Sources: [hindsight-docs/docs/developer/installation.md:1-118](), [hindsight-docs/docs/developer/api/quickstart.mdx:1-134]()

---

