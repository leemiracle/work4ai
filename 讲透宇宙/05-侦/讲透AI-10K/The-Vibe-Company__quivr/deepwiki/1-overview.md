<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTEXT.md](CONTEXT.md)
- [README.md](README.md)
- [docs-site/concepts.mdx](docs-site/concepts.mdx)
- [docs-site/docs.json](docs-site/docs.json)
- [docs-site/glossary.mdx](docs-site/glossary.mdx)
- [docs-site/guides/add-content.mdx](docs-site/guides/add-content.mdx)
- [docs-site/guides/follow-changes.mdx](docs-site/guides/follow-changes.mdx)
- [docs-site/how-quivr-works.mdx](docs-site/how-quivr-works.mdx)
- [docs-site/run-quivr/deploy.mdx](docs-site/run-quivr/deploy.mdx)
- [docs-site/run-quivr/overview.mdx](docs-site/run-quivr/overview.mdx)
- [docs-site/run-quivr/receive-pushes.mdx](docs-site/run-quivr/receive-pushes.mdx)
- [docs/inventory.toml](docs/inventory.toml)
- [docs/start/contributor.md](docs/start/contributor.md)
- [docs/start/functional.md](docs/start/functional.md)

</details>



## Purpose and Scope

Quivr 2 is an open-source Go engine designed for continuous content streams, providing robust capabilities for document ingestion, hybrid search, change feeds, and automated alerting [README.md:5-11]. Applications interact with Quivr over a versioned HTTP API (`/v0`), while the engine handles background processing, version control, vector indexing, and webhook delivery asynchronously [README.md:16,37-47]. 

The engine architecture relies on three primary binary commands compiled from `cmd/quivr/` (`api`, `worker`, `migrate`) and operates across four core backing services: PostgreSQL, Weaviate, Temporal, and S3-compatible object storage [README.md:92, docs-site/run-quivr/deploy.mdx:8-22].

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_API["Public HTTP API"]
        NL_Worker["Background Processing Worker"]
        NL_Migrate["Database Schema Migration"]
    end
    subgraph "Code Entity Space"
        NL_API -->|Executes| BinAPI["cmd/quivr api"]
        NL_Worker -->|Executes| BinWorker["cmd/quivr worker"]
        NL_Migrate -->|Executes| BinMigrate["cmd/quivr migrate"]
    end
```
*Sources: [README.md:92](), [docs-site/run-quivr/deploy.mdx:8-18]()*

---

## Architecture and Backing Services

Quivr separates synchronous API requests from asynchronous background orchestration. The `quivr api` process serves the public HTTP contract (`/v0`), validating requests and committing initial states. The `quivr worker` process manages long-running pipelines via Temporal workflows, coordinating with pluggable HTTP services for normalization, embedding generation, retrieval ranking, and alert evaluation [README.md:39-47, docs-site/run-quivr/deploy.mdx:14-23].

```mermaid
flowchart LR
    App["Client Application"] -->|"/v0/*"| API["internal/transport/httpapi"]
    API --> Store[("PostgreSQL\nState & Journals")]
    API --> BlobStore[("S3 Storage\nBlobs & Artifacts")]
    Store --> Temporal["Temporal\ninternal/orchestration/temporal"]
    Temporal --> Worker["quivr worker"]
    Worker <--> Plugins["plugins/\nHTTP Plugin Services"]
    Worker --> Index[("Weaviate\nSearch Index")]
```
*Sources: [README.md:39-47](), [docs-site/run-quivr/deploy.mdx:14-24]*

---

## Child Pages

For detailed technical references, refer to the child pages:

- [Getting Started](#1.1) — Quickstart guide, local harness setup (`make dev`, `scripts/local.py`), single-machine Compose deployments, configuration via `QUIVR_CONFIG`, and initial ingestion/search cycles.
- [Core Concepts](#1.2) — Domain model definitions including Organizations, Corpora, Records, Versions, Blobs, Generations, Vector Spaces, Projections, Change Feeds, Pipeline Plans, Retrieval Profiles, and Alerts.
- [Repository Layout and Build](#1.3) — Complete directory map, Go module structures across `internal/`, `plugins/`, and `sdks/`, `cmd/` binaries, Makefile targets, and code generation protocols (`oapi-codegen`).

Sources: [README.md:1-118](), [docs-site/run-quivr/deploy.mdx:1-107]()

---

