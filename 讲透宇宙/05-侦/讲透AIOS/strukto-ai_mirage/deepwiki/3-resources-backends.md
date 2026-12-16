<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 3 Resources & Backends · fetched 2026-11-16 -->

# Resources & Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/home/resource-matrix.mdx](docs/home/resource-matrix.mdx)
- [docs/python/resource/databricks_volume.mdx](docs/python/resource/databricks_volume.mdx)
- [docs/python/resource/dropbox.mdx](docs/python/resource/dropbox.mdx)
- [docs/python/resource/gridfs.mdx](docs/python/resource/gridfs.mdx)
- [docs/python/resource/index.mdx](docs/python/resource/index.mdx)
- [docs/typescript/box.mdx](docs/typescript/box.mdx)
- [docs/typescript/dropbox.mdx](docs/typescript/dropbox.mdx)
- [docs/typescript/setup/databricks_volume.mdx](docs/typescript/setup/databricks_volume.mdx)
- [integ/bash/printf/basic.json](integ/bash/printf/basic.json)
- [integ/server/notion/mcp.ts](integ/server/notion/mcp.ts)
- [python/mirage/accessor/pool.py](python/mirage/accessor/pool.py)
- [python/mirage/accessor/s3.py](python/mirage/accessor/s3.py)
- [python/mirage/core/s3/client.py](python/mirage/core/s3/client.py)
- [python/mirage/core/s3/driver.py](python/mirage/core/s3/driver.py)
- [python/mirage/core/s3/read.py](python/mirage/core/s3/read.py)
- [python/mirage/core/s3/stream.py](python/mirage/core/s3/stream.py)
- [python/mirage/core/s3/watch.py](python/mirage/core/s3/watch.py)
- [python/mirage/resource/qdrant/qdrant.py](python/mirage/resource/qdrant/qdrant.py)
- [python/mirage/resource/registry.py](python/mirage/resource/registry.py)
- [python/tests/accessor/test_pool.py](python/tests/accessor/test_pool.py)
- [python/tests/core/redis/conftest.py](python/tests/core/redis/conftest.py)
- [python/tests/resource/test_registry.py](python/tests/resource/test_registry.py)
- [python/tests/resource/test_state_round_trip.py](python/tests/resource/test_state_round_trip.py)
- [typescript/packages/browser/src/resource/mongodb/mongodb.ts](typescript/packages/browser/src/resource/mongodb/mongodb.ts)
- [typescript/packages/browser/src/resource/postgres/postgres.ts](typescript/packages/browser/src/resource/postgres/postgres.ts)
- [typescript/packages/browser/src/resource/registry.ts](typescript/packages/browser/src/resource/registry.ts)
- [typescript/packages/core/src/resource/base.ts](typescript/packages/core/src/resource/base.ts)
- [typescript/packages/core/src/resource/chroma/chroma.ts](typescript/packages/core/src/resource/chroma/chroma.ts)
- [typescript/packages/core/src/resource/dify/dify.ts](typescript/packages/core/src/resource/dify/dify.ts)
- [typescript/packages/core/src/resource/lancedb/config.ts](typescript/packages/core/src/resource/lancedb/config.ts)
- [typescript/packages/core/src/resource/qdrant/config.ts](typescript/packages/core/src/resource/qdrant/config.ts)
- [typescript/packages/core/src/resource/qdrant/qdrant.ts](typescript/packages/core/src/resource/qdrant/qdrant.ts)
- [typescript/packages/core/src/resource/secrets.ts](typescript/packages/core/src/resource/secrets.ts)
- [typescript/packages/core/src/workspace/snapshot/config.ts](typescript/packages/core/src/workspace/snapshot/config.ts)
- [typescript/packages/core/src/workspace/snapshot/types.ts](typescript/packages/core/src/workspace/snapshot/types.ts)
- [typescript/packages/node/src/accessor/ssh.ts](typescript/packages/node/src/accessor/ssh.ts)
- [typescript/packages/node/src/resource/lancedb/lancedb.ts](typescript/packages/node/src/resource/lancedb/lancedb.ts)
- [typescript/packages/node/src/resource/mongodb/mongodb.ts](typescript/packages/node/src/resource/mongodb/mongodb.ts)
- [typescript/packages/node/src/resource/postgres/postgres.ts](typescript/packages/node/src/resource/postgres/postgres.ts)
- [typescript/packages/node/src/resource/registry.test.ts](typescript/packages/node/src/resource/registry.test.ts)
- [typescript/packages/node/src/resource/registry.ts](typescript/packages/node/src/resource/registry.ts)

</details>



Resources are the fundamental drivers in Mirage that bridge the gap between the unified Virtual Filesystem (VFS) and external data providers. This page provides a high-level overview of the resource architecture, the mounting mechanism, registry patterns, configuration normalization, and the matrix of supported backends.

## The BaseResource Interface & Accessor Pattern

In Mirage, a **Resource** is an object that encapsulates the logic for interacting with a specific external system (e.g., S3, Slack, or a local disk). Every resource implements a base interface that allows the `Workspace` to dispatch filesystem-like operations to it.

*   **BaseResource / Resource Interface**: The abstract base defining the contract for all backends. It handles metadata, connection lifecycle, and the registration of supported operations. [python/mirage/resource/base.py:35-68](), [typescript/packages/core/src/resource/base.ts:71-152]()
*   **Capabilities**: Resources define their behavior via flags like `caches_reads`, `supports_snapshot`, and `sizes_always_known`. These decide if data can be cached locally or if a file's size can be determined without fetching its entire content. [python/mirage/resource/base.py:38-68](), [typescript/packages/core/src/resource/base.ts:75-109]()
*   **Accessor Pattern**: Resources use an `Accessor` to perform the actual I/O. This separation allows the same resource logic to be reused across different runtimes (Python, Node.js, Browser) by swapping the underlying transport or client library, supported by connection and loop client pooling. [python/mirage/accessor/base.py:19-25](), [python/mirage/accessor/s3.py:41-70](), [typescript/packages/core/src/resource/base.ts:111-135]()

**Diagram: Resource Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External System (AWS S3)"]
        B["Mount Point (/s3/)"]
        C["Access Policy"]
    end

    subgraph "Code Entity Space"
        A --- D["BaseResource [python/mirage/resource/base.py:35-68]()"]
        D --- E["S3Resource [spec/python/resources.json:253-260]()"]
        B --- F["build_resource [python/mirage/resource/registry.py:23]()"]
        C --- G["MountMode [python/mirage/types.py:102]()"]
    end

    E --> H["S3Accessor [python/mirage/accessor/s3.py:41-70]()"]
    F --> I["REGISTRY [python/mirage/resource/registry.py:35-163]()"]
```
Sources: [python/mirage/resource/base.py:35-68](), [python/mirage/resource/registry.py:35-163](), [typescript/packages/core/src/resource/base.ts:71-152](), [python/mirage/accessor/s3.py:41-70]()

## Registry and `build_resource`

Resources are instantiated dynamically through a central registry (`REGISTRY`) and a factory builder (`build_resource`). This decouples workspace provisioning from concrete backend class implementations and allows lazy-loading of heavy optional peer dependencies (such as `@aws-sdk/client-s3` or `redis`).

*   **Python Registry**: Maps registry string keys to `ResourceEntry` tuples containing resource and config module paths. [python/mirage/resource/registry.py:30-35]()
*   **TypeScript Registry**: Lazy-imports backend modules upon request using async factories. [typescript/packages/node/src/resource/registry.ts:38-44]()

Sources: [python/mirage/resource/registry.py:30-163](), [typescript/packages/node/src/resource/registry.ts:38-60]()

## Configuration Normalization

To ensure cross-language parity, configuration payloads are normalized between Python-style `snake_case` (used in YAML configuration files and the Python SDK) and TypeScript-idiomatic `camelCase`. 

*   Config inputs are validated against schema definitions (`S3Config`, `RedisConfig`, etc.) before resource construction.
*   Invalid configuration schemas are rejected at the door with precise error fields and codes. [typescript/packages/node/src/resource/registry.test.ts:88-108]()

Sources: [typescript/packages/node/src/resource/registry.ts:35-38](), [typescript/packages/node/src/resource/registry.test.ts:88-108]()

## Prefix Routing & Mount Modes

Mirage uses **longest-prefix match** to resolve paths to their respective resources. A mount binds a resource instance to a path prefix within a `Workspace` under a specific `MountMode`:

| Mode | Description |
| :--- | :--- |
| `READ` | Read-only access. Write operations are blocked at the VFS layer. |
| `WRITE` | Full read/write access. |
| `EXEC` | Allows execution of binaries from this mount (typically used for `Disk` or `RAM`). |

Sources: [docs/home/resource-matrix.mdx:11](), [python/mirage/resource/base.py:38-43]()

**Diagram: VFS Dispatch Flow**
```mermaid
sequenceDiagram
    participant A as Agent (Bash)
    participant W as Workspace [typescript/packages/core/src/workspace/workspace.ts]()
    participant R as MountRegistry [python/mirage/resource/registry.py]()
    participant S as S3Resource [spec/python/resources.json]()

    A->>W: cat /s3/logs/app.log
    W->>R: build_resource("s3", config)
    R-->>W: <S3Resource Instance>
    W->>S: readFile("logs/app.log")
    S-->>W: <Uint8Array>
    W-->>A: file content
```
Sources: [python/mirage/resource/registry.py:30-55](), [typescript/packages/core/src/resource/base.ts:125-130](), [python/mirage/resource/base.py:170-178]()

## Resource Matrix

The following table summarizes primary resource categories and their capabilities across runtimes.

| Category | Resources | Key Support |
| :--- | :--- | :--- |
| **Infrastructure** | RAM, Disk, Redis, SSH | `read`, `write`, `exec` |
| **Object Storage** | S3, R2, GCS, OCI, Supabase, MinIO | `read`, `write`, `snapshot` |
| **Google Workspace** | GDrive, GDocs, GSheets, Gmail, GCal | `read`, `actions` |
| **Collaboration** | GitHub, Slack, Notion, Discord, Linear | `read`, `write` (varies) |
| **Database & Analytics** | Postgres, MongoDB, Qdrant, LanceDB | `read` (query-as-path) |

Sources: [docs/home/resource-matrix.mdx:15-75](), [spec/python/resources.json:2-300]()

## Sub-Pages and Categories

For detailed configuration, credential setup, and specific command support for each backend, refer to the following sub-pages:

*   [Infrastructure Resources (RAM, Disk, Redis, SSH)](#3.1) — Covers local and core infrastructure tiers like `RAMResource`, `DiskResource`, `RedisResource`, and `SSHResource`.
*   [Object Storage Resources (S3 & compatible, R2, GCS, OCI, Supabase)](#3.2) — Deep dive into cloud-native object stores, S3-compatible aliases, credentials, and filetype-aware operations.
*   [Google Workspace Resources (GDrive, GDocs, GSheets, GSlides, Gmail, GCal)](#3.3) — Details the Google ecosystem integration, OAuth2 flows, document-to-markdown conversion, and the `gws` CLI surface.
*   [Collaboration & Productivity Resources (GitHub, Linear, Notion, Trello, Slack, Discord, Email)](#3.4) — Explains hierarchical filesystem mappings for issues, pages, messages, and channels.
*   [Database, Vector & Analytics Resources (MongoDB, Postgres, Qdrant, LanceDB, Chroma, Langfuse, W&B)](#3.5) — Covers the "Query-as-Path" pattern and observability data bindings.
*   [Cloud Storage Extras (Box, Dropbox, OneDrive, SharePoint, Nextcloud, HuggingFace, Databricks)](#3.6) — Covers additional cloud file stores, Microsoft Graph integrations, HuggingFace hub repos, and `DatabricksVolumeResource`.
*   [Writing a Custom Resource](#3.7) — Guide to using `GenericResource`, resource registration APIs (`register_resource`), entry-point plugins, and config schemas.

---

