<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 6 Engram Cloud · fetched 2026-11-19 -->

# Engram Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cloud/chunkcodec/chunkcodec.go](internal/cloud/chunkcodec/chunkcodec.go)
- [internal/cloud/chunkcodec/chunkcodec_test.go](internal/cloud/chunkcodec/chunkcodec_test.go)
- [internal/cloud/cloudserver/dashboard_session_test.go](internal/cloud/cloudserver/dashboard_session_test.go)
- [internal/cloud/cloudserver/mutations.go](internal/cloud/cloudserver/mutations.go)
- [internal/cloud/cloudserver/mutations_test.go](internal/cloud/cloudserver/mutations_test.go)
- [internal/cloud/cloudserver/principal_auth_test.go](internal/cloud/cloudserver/principal_auth_test.go)
- [internal/cloud/cloudstore/cloudstore.go](internal/cloud/cloudstore/cloudstore.go)
- [internal/cloud/cloudstore/cloudstore_test.go](internal/cloud/cloudstore/cloudstore_test.go)
- [internal/cloud/cloudstore/dashboard_principal_test.go](internal/cloud/cloudstore/dashboard_principal_test.go)
- [internal/cloud/cloudstore/dashboard_project_refresh.go](internal/cloud/cloudstore/dashboard_project_refresh.go)
- [internal/cloud/cloudstore/dashboard_project_refresh_test.go](internal/cloud/cloudstore/dashboard_project_refresh_test.go)
- [internal/cloud/cloudstore/dashboard_queries.go](internal/cloud/cloudstore/dashboard_queries.go)
- [internal/cloud/cloudstore/dashboard_queries_test.go](internal/cloud/cloudstore/dashboard_queries_test.go)
- [internal/cloud/cloudstore/prompt_delete_propagation_test.go](internal/cloud/cloudstore/prompt_delete_propagation_test.go)

</details>



## Purpose and scope

Engram Cloud is the self-hosted runtime for storing and viewing synchronized Engram memory. Its PostgreSQL-backed `CloudStore` stores project chunks and serves dashboard data; the `cloudserver` mutation handlers provide part of the HTTP synchronization interface. This parent page connects those pieces to the dashboard, security, deployment, and upgrade topics; the child pages cover their implementation details. [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudserver/mutations.go:79-85]()

Sources: [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudserver/mutations.go:79-85]()

## Overview

The cloud runtime brings together PostgreSQL persistence, HTTP synchronization, and a dashboard read model. The codebase has distinct storage paths for uploaded chunks and mutations, while dashboard query types expose project, contributor, session, observation, and prompt data. [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/dashboard_queries.go:35-114](), [internal/cloud/cloudserver/mutations.go:39-51]()

### Cloud Data Flow

The diagram connects the cloud-facing sync handler and dashboard data to the storage entities defined in the code. [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudstore/dashboard_queries.go:35-114]()

```mermaid
flowchart LR
    Client["Engram client"] -->|"sync request"| MutationHandler["handleMutationPush"]
    MutationHandler -->|"MutationStore"| CloudStore["CloudStore"]
    CloudStore -->|"PostgreSQL connection"| PostgreSQL["pgx database"]
    CloudStore -->|"dashboard queries"| ReadModel["dashboardReadModel"]
    ReadModel --> DashboardRows["DashboardProjectRow and entity rows"]
```

Sources: [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85](), [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudstore/dashboard_queries.go:35-114]()

## Core Components

### CloudStore (PostgreSQL)

`CloudStore` owns the PostgreSQL connection and dashboard read-model state. `New` requires a DSN, opens the `pgx` driver, checks the connection, and runs migrations. Its manifest reader returns project chunk metadata; dashboard query types represent the data used for browsing. [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudstore/dashboard_queries.go:35-114]()

Chunk history and mutation history serve different synchronization needs: the chunk manifest enumerates project chunks, while the mutation handler exposes a `MutationStore` interface for batched insert and incremental listing. Chunk pushes can also materialize sessions, observations, and prompts as mutations, as demonstrated by the handler tests. [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations_test.go:55-81]()

Sources: [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations_test.go:55-81]()

### CloudServer (HTTP API)

The shown `cloudserver` mutation handlers process `POST /sync/mutations/push`. They validate and canonicalize project names, authorize each distinct project in a batch, and check whether sync is enabled before accepting the batch. The server-side mutation interface also includes incremental listing. [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85](), [internal/cloud/cloudserver/mutations.go:100-161]()

This page does not enumerate the complete cloud HTTP API. For details about routes, storage modes, and deployment, see [Cloud Architecture and Deployment](#6.1).

Sources: [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85](), [internal/cloud/cloudserver/mutations.go:100-161]()

## Deployment

The self-hosted cloud runtime is organized around `CloudStore` connecting to PostgreSQL. Deployment packaging and operational configuration are covered in the architecture and deployment child page. [internal/cloud/cloudstore/cloudstore.go:41-61]()

For details, see [Cloud Architecture and Deployment](#6.1).

Sources: [internal/cloud/cloudstore/cloudstore.go:41-61]()

## Authentication and Security

The mutation push handler applies project authorization to every distinct project in a batch before accepting entries. Its request path also enforces a body-size limit and a maximum batch size; project authorization and sync-pause checks are part of the handler flow. [internal/cloud/cloudserver/mutations.go:81-103](), [internal/cloud/cloudserver/mutations.go:113-161]()

For details on authentication mechanisms, tokens, project grants, and related controls, see [Cloud Authentication and Security](#6.3).

Sources: [internal/cloud/cloudserver/mutations.go:81-103](), [internal/cloud/cloudserver/mutations.go:113-161]()

## Cloud Dashboard

The dashboard read model represents projects, contributors, sessions, observations, and prompts. `CloudStore` tracks dashboard read-model state and allowed project scopes; its project-scope setter invalidates the read model when the allowed projects change. [internal/cloud/cloudstore/dashboard_queries.go:35-114](), [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:71-91]()

For dashboard pages, browsing behavior, and the read-model details, see [Cloud Dashboard](#6.2).

Sources: [internal/cloud/cloudstore/dashboard_queries.go:35-114](), [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:71-91]()

## Cloud synchronization paths

Cloud storage supports both chunk-oriented and mutation-oriented synchronization. Chunk identifiers are derived from payloads by `chunkcodec.ChunkID`; project canonicalization normalizes project fields in chunk payloads. The mutation push handler accepts batches, canonicalizes project names, and sends entries through the `MutationStore` interface. [internal/cloud/chunkcodec/chunkcodec.go:13-18](), [internal/cloud/chunkcodec/chunkcodec.go:41-83](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:100-161]()

### Chunk and mutation paths in code

The diagram maps the two synchronization concepts to code entities, without prescribing client-side workflow. [internal/cloud/chunkcodec/chunkcodec.go:13-18](), [internal/cloud/chunkcodec/chunkcodec.go:41-83](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51]()

```mermaid
flowchart TB
    ChunkPayload["chunk payload"] -->|"hash"| ChunkID["chunkcodec.ChunkID"]
    ChunkPayload -->|"project normalization"| Canonicalize["CanonicalizeForProject"]
    Canonicalize --> ChunkStore["CloudStore chunk storage"]
    ChunkStore --> Manifest["ReadManifest"]

    MutationBatch["mutation batch"] --> MutationPush["handleMutationPush"]
    MutationPush -->|"MutationStore"| MutationStore["InsertMutationBatch and ListMutationsSince"]
    MutationStore --> CloudStore
```

Sources: [internal/cloud/chunkcodec/chunkcodec.go:13-18](), [internal/cloud/chunkcodec/chunkcodec.go:41-83](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85]()

## Upgrade Path

The chunk codec’s `CanonicalizeForProject` normalizes project attribution across chunk entities and validates payload structure before encoding the normalized document. It also handles mutation lists embedded in chunks. The broader staged upgrade workflow is covered in the child page. [internal/cloud/chunkcodec/chunkcodec.go:18-38](), [internal/cloud/chunkcodec/chunkcodec.go:41-113]()

For details, see [Cloud Upgrade Path](#6.4).

Sources: [internal/cloud/chunkcodec/chunkcodec.go:18-38](), [internal/cloud/chunkcodec/chunkcodec.go:41-113]()

---

