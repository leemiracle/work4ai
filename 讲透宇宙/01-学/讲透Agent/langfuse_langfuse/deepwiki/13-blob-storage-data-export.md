<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 13 Blob Storage & Data Export · fetched 2026-11-13 -->

# Blob Storage & Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/apis/server/definition/blob-storage-integrations.yml](fern/apis/server/definition/blob-storage-integrations.yml)
- [web/src/__tests__/server/blob-storage-integration-api.servertest.ts](web/src/__tests__/server/blob-storage-integration-api.servertest.ts)
- [web/src/__tests__/server/blob-storage-integration-trpc.servertest.ts](web/src/__tests__/server/blob-storage-integration-trpc.servertest.ts)
- [web/src/features/blobstorage-integration/blobstorage-integration-router.ts](web/src/features/blobstorage-integration/blobstorage-integration-router.ts)
- [web/src/features/blobstorage-integration/service.ts](web/src/features/blobstorage-integration/service.ts)
- [web/src/features/blobstorage-integration/types.ts](web/src/features/blobstorage-integration/types.ts)
- [web/src/features/public-api/types/blob-storage-integrations.ts](web/src/features/public-api/types/blob-storage-integrations.ts)
- [web/src/pages/api/public/integrations/blob-storage/index.ts](web/src/pages/api/public/integrations/blob-storage/index.ts)
- [web/src/pages/project/[projectId]/settings/integrations/blobstorage.tsx](web/src/pages/project/[projectId]/settings/integrations/blobstorage.tsx)
- [worker/src/__tests__/blobStorageIntegrationProcessing.test.ts](worker/src/__tests__/blobStorageIntegrationProcessing.test.ts)
- [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts](worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts)

</details>



## Purpose & Scope

This page provides a high-level overview of Langfuse’s scheduled exports to external object storage (Amazon S3, S3-compatible endpoints, Azure Blob Storage, and Google Cloud Storage) and its separate batch-export system for on-demand downloads [web/src/pages/project/[projectId]/settings/integrations/blobstorage.tsx:1-1](), [fern/apis/server/definition/blob-storage-integrations.yml:39-45](). Blob storage integration settings are managed via project settings pages, tRPC routers, and public REST APIs [web/src/features/blobstorage-integration/blobstorage-integration-router.ts:103-105](), [web/src/pages/api/public/integrations/blob-storage/index.ts:69-72]().

These export mechanisms serve distinct workflows: scheduled blob-storage exports run via background workers using project-level configuration, whereas batch exports handle on-demand user requests. For detailed documentation on scheduled export pipelines, streaming, manifests, and error classifications, see [Blob Storage Integration](#13.1). For on-demand export jobs, formats, and analytics integrations (PostHog/Mixpanel), see [Batch Export & Analytics Integrations](#13.2).

Sources: [web/src/pages/project/[projectId]/settings/integrations/blobstorage.tsx:1-1](), [web/src/features/blobstorage-integration/blobstorage-integration-router.ts:103-105](), [web/src/pages/api/public/integrations/blob-storage/index.ts:69-72](), [fern/apis/server/definition/blob-storage-integrations.yml:39-45]()

---

## System Overview

The scheduled integration configuration is stored in PostgreSQL using the `BlobStorageIntegration` model, which tracks parameters such as bucket names, prefixes, export frequencies, and file types [packages/shared/prisma/schema.prisma:1900-1940](). Configuration changes are processed by `upsertBlobStorageIntegration` in the web service and executed asynchronously in worker background tasks via `handleBlobStorageIntegrationProjectJob` [web/src/features/blobstorage-integration/service.ts:169-188](), [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:10-28]().

### Data Flow Architecture

This diagram maps user-facing export configurations and API routes to their underlying codebase entities, illustrating the separation between scheduled blob exports and on-demand batch export job categories.

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        UI["Project blob storage settings UI"]
        PublicREST["Public REST API ingestion"]
        OnDemand["On-demand user export request"]
    end

    subgraph "CodeEntitySpace"
        UI --> Router["blobStorageIntegrationRouter"]
        PublicREST --> RESTHandler["handleUpsertBlobStorageIntegration"]
        Router --> Service["upsertBlobStorageIntegration"]
        RESTHandler --> Service
        Service --> Model["BlobStorageIntegration"]
        Model --> Job["handleBlobStorageIntegrationProjectJob"]
        Job --> Queue["BlobStorageIntegrationProcessingQueue"]
        Job --> Readers["getObservationsForBlobStorageExport"]
        Job --> Storage["StorageServiceFactory"]
        OnDemand --> BatchSymbols["BatchExportFileFormat"]
    end
```

Sources: [packages/shared/prisma/schema.prisma:1900-1940](), [web/src/features/blobstorage-integration/blobstorage-integration-router.ts:103-105](), [web/src/features/blobstorage-integration/service.ts:169-188](), [web/src/pages/api/public/integrations/blob-storage/index.ts:69-72](), [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:10-28]()

---

## Blob Storage Integration

Scheduled blob storage integrations allow projects to continuously export traces, observations, scores, and events to external buckets [fern/apis/server/definition/blob-storage-integrations.yml:87-98](). The integration validates credentials and endpoints upon configuration, handles authentication via access keys or IAM role ARNs, and formats data into JSON, CSV, JSONL, or Parquet [fern/apis/server/definition/blob-storage-integrations.yml:39-63](), [web/src/features/blobstorage-integration/service.ts:98-148]().

For deep technical details on export sources, field groups, streaming pipelines, manifest generation, the `StorageService` abstraction, and fault classification, refer to [Blob Storage Integration](#13.1).

Sources: [fern/apis/server/definition/blob-storage-integrations.yml:39-63](), [fern/apis/server/definition/blob-storage-integrations.yml:87-98](), [web/src/features/blobstorage-integration/service.ts:98-148]()

---

## Batch Export & Analytics Integrations

While scheduled exports run automatically via background queues, Langfuse also supports on-demand batch exports where users request specific data ranges or subsets exported into downloadable files. In addition, the platform integrates with analytics tools like PostHog and Mixpanel [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:65-77]().

For details on on-demand batch export jobs, database read streams, export file formats, PostHog/Mixpanel integration workers, and outbound URL security validations, refer to [Batch Export & Analytics Integrations](#13.2).

Sources: [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:65-77]()

---

## Technical Entity Mapping

The following diagram links functional domain concepts to exact classes, models, and helper functions in the codebase.

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        L1["Scheduled Storage Export"]
        L2["External Bucket Storage"]
        L3["On-Demand Export Job"]
    end

    subgraph "CodeEntitySpace"
        L1 --> C1["BlobStorageIntegration"]
        L1 --> C2["handleBlobStorageIntegrationProjectJob"]
        L2 --> C3["StorageService"]
        L2 --> C4["StorageServiceFactory"]
        L3 --> C5["BatchExportFileFormat"]
        L3 --> C6["QueueJobs"]
    end
```

Sources: [packages/shared/prisma/schema.prisma:1900-1940](), [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:10-28](), [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:65-77]()

### Key Data Types & Code Symbols

| Concept | Code symbol or type | Role |
|---|---|---|
| Integration provider | `BlobStorageIntegrationType` | Selects among S3, S3-compatible, Azure, and GCS storage providers. [fern/apis/server/definition/blob-storage-integrations.yml:39-45]() |
| Export source | `AnalyticsIntegrationExportSource` | Determines which underlying data lineage is exported. [web/src/features/public-api/types/blob-storage-integrations.ts:59-95]() |
| File format | `BlobStorageIntegrationFileType` | Defines scheduled file formats (JSON, CSV, JSONL, Parquet). [fern/apis/server/definition/blob-storage-integrations.yml:56-63]() |
| Field selection | `ExportFieldGroup` | Configures columns included in observation and score exports. [fern/apis/server/definition/blob-storage-integrations.yml:99-118]() |
| Configuration service | `upsertBlobStorageIntegration` | Validates and persists configuration updates. [web/src/features/blobstorage-integration/service.ts:169-188]() |
| Worker entry point | `handleBlobStorageIntegrationProjectJob` | Worker task responsible for running scheduled exports. [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:10-28]() |
| Storage abstraction | `StorageService` / `StorageServiceFactory` | Worker utilities managing cloud storage client connections. [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:10-12]() |

Sources: [fern/apis/server/definition/blob-storage-integrations.yml:39-63](), [fern/apis/server/definition/blob-storage-integrations.yml:87-118](), [web/src/features/public-api/types/blob-storage-integrations.ts:59-95](), [web/src/features/blobstorage-integration/service.ts:169-188](), [worker/src/features/blobstorage/handleBlobStorageIntegrationProjectJob.ts:10-28]()

---

