<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 8 Data Exchange and Integration · fetched 2026-11-19 -->

# Data Exchange and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvCreation.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvEdition.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvLogsTab.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvLogsTab.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionJson/IngestionJsonLogsTab.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionJson/IngestionJsonLogsTab.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssPopover.jsx](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssPopover.jsx)
- [opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx](opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx)
- [opencti-platform/opencti-front/src/private/components/integrations/feeds/FeedDetail.tsx](opencti-platform/opencti-front/src/private/components/integrations/feeds/FeedDetail.tsx)
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts](opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts)
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js](opencti-platform/opencti-graphql/src/http/httpTaxii.js)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerPushToQueue.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerPushToQueue.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-common.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-common.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-execution-identity.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-execution-identity.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-collection-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-collection-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestion-execution-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestion-execution-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestionManager-json-executor-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestionManager-json-executor-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/platformCrypto-database-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/platformCrypto-database-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-json-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-json-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-rss-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-rss-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts](opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of OpenCTI's data import and export mechanisms, standard protocols, and external system integration architecture [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-51](). OpenCTI supports bidirectional exchange via external connectors, feed ingestion (`ingestionManager.ts`) [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-51](), TAXII 2.1 endpoints (`httpTaxii.js`) [opencti-platform/opencti-graphql/src/http/httpTaxii.js:105-123](), CSV rolling feeds (`httpRollingFeed.ts`) [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-26](), and stream collections.

As a parent page, this section provides a high-level summary. For deep technical details, refer to the child pages:
- [TAXII Collections](#8.1) — TAXII 2.1 API implementation, collection management, access control, STIX retrieval, and push ingestion [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]().
- [Feeds and Stream Collections](#8.2) — CSV rolling feeds, neighbor resolution, stream collections, and the ingestion manager [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-100]().
- [Data Import Pipeline](#8.3) — STIX bundle import, splitting, reference resolution, and CSV mapping.
- [Draft Workspaces](#8.4) — Draft creation, engine, isolated indexing, and merge back.
- [Export and Reporting](#8.5) — CSV/STIX/PDF exports, export connectors, and HTML-to-PDF generation.

---

## Integration Architecture Overview

OpenCTI unifies various data inputs into a message processing pipeline and provides multiple export interfaces for external consumers [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:44-47]().

### High-Level Data Exchange Workflow

```mermaid
graph TB
  subgraph Import_Sources ["Data Import Sources"]
    Connectors["External Connectors"]
    IngestionManager["IngestionManager ingestionManager.ts"]
    FileUploads["File Uploads / Workbench"]
    OpenCTIInstances["Remote OpenCTI Platforms (Sync)"]
  end

  subgraph Messaging ["Message Routing via RabbitMQ"]
    WORKER_EX["WORKER_EXCHANGE"]
    PushQueues["push_connectorId Queues"]
  end

  subgraph WorkerPipeline ["Worker Processing"]
    PushHandler["PushHandler push_handler.py"]
    BundleSplitter["OpenCTIStix2Splitter"]
    StixImporter["STIX Import Pipeline"]
  end

  subgraph Storage ["Data Storage"]
    Elasticsearch["Elasticsearch Engine"]
    MinIO["MinIO File Storage"]
  end

  subgraph ExportAPIs ["Export Interfaces"]
    TAXII["TAXII 2.1 Server httpTaxii.js"]
    CSVFeeds["CSV Rolling Feeds httpRollingFeed.ts"]
    StreamCollections["Stream Collections SSE"]
  end

  Connectors --> WORKER_EX
  IngestionManager --> WORKER_EX
  FileUploads --> WORKER_EX
  OpenCTIInstances --> WORKER_EX

  WORKER_EX --> PushQueues
  PushQueues --> PushHandler
  PushHandler --> BundleSplitter
  BundleSplitter --> StixImporter
  StixImporter --> Elasticsearch
  StixImporter --> MinIO

  Elasticsearch --> TAXII
  Elasticsearch --> CSVFeeds
  Elasticsearch --> StreamCollections
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-51]()  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:105-150]()  
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-26]()

---

## Automated Ingestion Manager

The `IngestionManager` runs as a background service across API instances, using distributed locks (`INGESTION_MANAGER_KEY`) to poll configured feeds (RSS, TAXII, CSV, JSON) and enqueue STIX bundles [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-88]().

For detailed feed configuration and ingestion mechanics, see [Feeds and Stream Collections](#8.2).

**Sources:**  
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-88]()  
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:111-117]()

---

## Data Export Protocols

OpenCTI supports standard exchange protocols like TAXII 2.1 (`httpTaxii.js`) [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]() and CSV rolling feeds with neighbor resolution (`httpRollingFeed.ts`) [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:67-181]().

For detailed information on collections, feeds, and reporting, see [TAXII Collections](#8.1), [Feeds and Stream Collections](#8.2), and [Export and Reporting](#8.5).

**Sources:**  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]()  
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:67-181]()

---

## Diagrams Bridging Natural Language to Code Entities

### Data Import Integration Map

```mermaid
graph TD
  ExternalConnectors["External Connectors"]
  IngestionManager["IngestionManager ingestionManager.ts"]
  RabbitMQ["RabbitMQ WORKER_EXCHANGE"]
  PushQueue["push_connector-ID queues"]
  PushHandler["PushHandler push_handler.py"]
  StixSplitter["OpenCTIStix2Splitter importer.py"]
  StixImporter["STIX Import Pipeline importer.py"]
  ElasticSearch["Elasticsearch Engine engine.ts"]
  MinIOStorage["MinIO File Storage file-storage"]
  
  ExternalConnectors -->|Push bundles| RabbitMQ
  IngestionManager -->|Fetch/parse feeds| RabbitMQ
  RabbitMQ --> PushQueue
  PushQueue --> PushHandler
  PushHandler --> StixSplitter
  StixSplitter --> StixImporter
  StixImporter --> ElasticSearch
  StixImporter --> MinIOStorage
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:1-145]()  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]()  
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:1-130]()

---

### Export Interfaces Code Mapping

```mermaid
graph LR
  ElasticSearch["Elasticsearch engine.ts"]
  TAXIIServer["TAXII 2.1 Server httpTaxii.js"]
  CSVFeedsHandler["CSV RollingFeeds httpRollingFeed.ts"]
  SSEStreams["Stream Collections streamManager.ts"]

  ElasticSearch --> TAXIIServer
  ElasticSearch --> CSVFeedsHandler
  ElasticSearch --> SSEStreams
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]()  
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-181]()

---

