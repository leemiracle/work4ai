<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 4 Data Sharing and Integration · fetched 2026-11-19 -->

# Data Sharing and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL/MYSQL.sql](INSTALL/MYSQL.sql)
- [INSTALL/POSTGRESQL-data-initial.sql](INSTALL/POSTGRESQL-data-initial.sql)
- [INSTALL/POSTGRESQL-structure.sql](INSTALL/POSTGRESQL-structure.sql)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Controller/TaxiiServersController.php](app/Controller/TaxiiServersController.php)
- [app/Model/AppModel.php](app/Model/AppModel.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/Model/TaxiiServer.php](app/Model/TaxiiServer.php)
- [app/Test/CollectionCaptureTest.php](app/Test/CollectionCaptureTest.php)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/TaxiiServers/add.ctp](app/View/TaxiiServers/add.ctp)
- [app/View/TaxiiServers/index.ctp](app/View/TaxiiServers/index.ctp)
- [app/View/TaxiiServers/view.ctp](app/View/TaxiiServers/view.ctp)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/files/scripts/taxii/taxii_push.py](app/files/scripts/taxii/taxii_push.py)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)
- [db_schema.json](db_schema.json)
- [docs/collection_sync_progress.md](docs/collection_sync_progress.md)

</details>



This document provides a comprehensive overview of the data sharing and integration capabilities in MISP (Malware Information Sharing Platform). It covers the key mechanisms available for sharing threat intelligence between MISP instances and with external systems, including feeds, server synchronization, STIX integration, sightings sharing, and the REST API.

For information about the REST API implementation details, see [REST API](#4.4). For user management related to sharing, see [User Management and Access Control](#3).

## Overview of Data Sharing Mechanisms

MISP provides multiple methods for sharing threat intelligence:

1. **Server Synchronization**: Bi-directional sharing between MISP instances.
2. **Feed Management**: One-way data streams from external sources.
3. **STIX Integration**: Support for structured threat intelligence exchange format.
4. **Sightings Sharing**: Sharing observations about indicators.
5. **REST API**: Programmatic interface for integration with external tools.

### Architecture Diagram

The following diagram bridges the high-level sharing concepts to the core PHP models and controllers responsible for their execution.

```mermaid
graph TD
    subgraph "Data Sharing Mechanisms (Code Entities)"
        Server["Server.php (Model)"] 
        Feed["Feed.php (Model)"]
        STIX["StixExport.php (Lib)"]
        Sightings["Sighting.php (Model)"]
        RestAPI["RestResponseComponent.php"]
    end
    
    subgraph "External Systems"
        RemoteMISP["Remote MISP Instances"]
        ExternalFeeds["External Feed Sources"]
        STIXSources["STIX Documents"]
        ExternalTools["External Tools"]
    end
    
    Server <-->|"ServersController::push/pull"| RemoteMISP
    Feed -->|"FeedsController::fetchSelected"| ExternalFeeds
    STIX <-->|"misp2stix / stix2misp"| STIXSources
    RestAPI <-->|"restSearch / harvestParameters"| ExternalTools
    Sightings -->|"SightingsController::add"| RemoteMISP
```

Sources: [app/Model/Feed.php:1-30](), [app/Model/Server.php:1-30](), [app/Model/Sighting.php:1-30](), [app/Controller/Component/RestResponseComponent.php:1-50](), [app/Controller/ServersController.php:46-51]()

## Server Synchronization

Server synchronization enables bi-directional sharing of threat intelligence between MISP instances. It allows organizations to securely exchange events, attributes, and sightings.

### Synchronization Process

The synchronization logic is primarily handled by the `Server` model [app/Model/Server.php:16]() and the `ServerSyncTool`.

```mermaid
sequenceDiagram
    participant A as "Local MISP (Server.php)"
    participant B as "Remote MISP (EventsController.php)"
    
    A->>A: Apply Push Rules (filterRulesToConditions)
    A->>B: POST /events/add (Push)
    B->>B: Process Received Events
    
    B->>B: Apply Pull Rules
    B->>A: GET /events/index (Pull Request)
    A->>B: Return JSON/XML Event Stream
    B->>B: Server::pull (Process Received Events)
```

### Server Configuration
Servers are managed via the `ServersController` [app/Controller/ServersController.php:12](). Key settings include:
- **Authentication**: Managed via `authkey` [app/Model/Server.php:67-69]().
- **Sync Direction**: Controlled by `push` and `pull` boolean flags [app/Model/Server.php:82-101]().
- **Rule Filtering**: Uses `push_rules` and `pull_rules` to restrict data flow based on tags or organizations [app/Controller/EventsController.php:77-79]().

For details, see [Server Synchronization](#4.1).

Sources: [app/Model/Server.php:82-132](), [app/Controller/ServersController.php:46-51](), [app/Controller/EventsController.php:75-81]()

## Feed Management

Feeds provide a mechanism for importing threat intelligence from external sources. Unlike synchronization, feeds are typically one-way and can be cached without full ingestion.

### Feed Architecture

```mermaid
graph TD
    subgraph "Feed Ingestion Path"
        Controller["FeedsController.php"]
        Model["Feed.php"]
        Cache["Redis (via RedisTool.php)"]
    end
    
    Remote["External Source (URL/Local)"] --> Controller
    Controller --> Model
    Model -->|"Caching enabled"| Cache
    Model -->|"Ingest"| Event["Event.php"]
```

### Feed Caching and Correlation
MISP can cache feed data in Redis to enable correlations without creating actual Event records. This is handled by the `Feed` model and allows analysts to see hits against massive datasets (like OSINT feeds) with minimal performance impact.

For details, see [Feed Management](#4.2).

Sources: [app/Model/Feed.php:1-50](), [app/Controller/FeedsController.php:1-40]()

## STIX Integration

MISP integrates with STIX (Structured Threat Information Expression) versions 1.x and 2.x. This is achieved through a combination of PHP export libraries and Python conversion scripts.

### STIX Conversion Workflow
- **Export**: Handled by `Stix1Export` and `Stix2Export` [app/Model/Event.php:124-126](). These libraries often call external Python scripts like `misp2stix2.py`.
- **Import**: Users can upload STIX files via `EventsController::upload_stix`, which invokes conversion scripts to translate STIX objects into MISP Attributes and Objects.

For details, see [STIX Import and Export](#4.3).

Sources: [app/Model/Event.php:107-132](), [app/files/scripts/stix2/misp2stix2.py:1-50](), [app/files/scripts/stix2/stix2misp.py:1-50]()

## Sightings Sharing

Sightings represent observations of attributes. They are critical for aging out indicators (decaying) and confirming threat activity.

### Sighting Types and Distribution
- **Types**: Sighting (seen), False Positive, and Expiration [app/Model/Sighting.php:29-33]().
- **Sharing**: If `push_sightings` is enabled on a `Server` [app/Model/Server.php:102-111](), sightings are propagated to connected instances.

For details, see [Sightings](#2.4).

Sources: [app/Model/Sighting.php:1-40](), [app/Model/Server.php:102-111]()

## REST API Integration

The REST API is the primary interface for automation. It uses the `RestResponseComponent` to ensure consistent output formats (JSON/XML).

### Key Components
- **Parameter Harvesting**: `AppController::_harvestParameters` is used across controllers to extract API parameters from requests [app/Controller/AttributesController.php:112]().
- **restSearch**: A powerful endpoint used for complex queries on events and attributes [app/Controller/AttributesController.php:132-153]().

For details, see [REST API](#4.4).

Sources: [app/Controller/Component/RestResponseComponent.php:1-30](), [app/Controller/AttributesController.php:102-131]()

## Collections and Event Delegation

- **Collections**: Groupings of MISP objects that can be synchronized via "pointers-only" sync to reduce data overhead.
- **Event Delegation**: Allows an organization to transfer ownership of an event to another organization, facilitating collaborative analysis while maintaining data integrity.

For details, see [Collections and Event Delegation](#4.5).

Sources: [app/Test/CollectionCaptureTest.php:1-50](), [app/webroot/js/misp.js:136-138]()

---

