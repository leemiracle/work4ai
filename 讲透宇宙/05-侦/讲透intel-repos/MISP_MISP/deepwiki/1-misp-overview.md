<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 1 MISP Overview · fetched 2026-11-19 -->

# MISP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [INSTALL/build/technical_design/TD-Audit.txt](INSTALL/build/technical_design/TD-Audit.txt)
- [INSTALL/logos/misp-2-verti.png](INSTALL/logos/misp-2-verti.png)
- [README.md](README.md)
- [app/Controller/AppController.php](app/Controller/AppController.php)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/Model/TaxonomyEntry.php](app/Model/TaxonomyEntry.php)
- [app/Model/TaxonomyPredicate.php](app/Model/TaxonomyPredicate.php)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)

</details>



## Purpose and Scope

This document provides a high-level introduction to MISP (Malware Information Sharing Platform), a threat intelligence sharing platform designed for collecting, storing, distributing, and sharing cybersecurity indicators and threat intelligence. This overview covers the platform's core purpose, key capabilities, technology stack, and architectural foundations.

For detailed information about specific subsystems, see:
- System architecture details: [System Architecture](#1.1)
- Installation procedures: [Installation and Setup](#1.2)
- Core data structures: [Core Data Models](#2)
- User management: [User Management and Access Control](#3)
- Data sharing mechanisms: [Data Sharing and Integration](#4)

---

## What is MISP?

MISP is an open-source threat intelligence platform that enables organizations to:

- **Collect and Store** cybersecurity indicators (IOCs) and contextual threat information.
- **Share** threat intelligence with trusted partners through controlled distribution mechanisms [app/Model/Event.php:28-33]().
- **Correlate** indicators across events to identify relationships and campaigns.
- **Integrate** with external systems via REST API, feeds, and synchronization protocols [app/Model/Server.php:4-8]().
- **Automate** threat intelligence workflows and enrichment processes.
- **Export** data in standardized formats like STIX, OpenIOC, CSV, and JSON [app/Model/Event.php:107-132]().

The platform supports collaborative threat intelligence analysis within communities while maintaining granular access controls and distribution policies.

**Sources**: [app/Model/Event.php:28-132](), [app/Controller/EventsController.php:1-30]()

---

## Core Capabilities

### Threat Intelligence Collection

MISP provides multiple mechanisms for ingesting threat intelligence:

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **Manual Entry** | Web UI and API for creating events and attributes | `EventsController` [app/Controller/EventsController.php:10-17]() |
| **Bulk Import** | Batch import of IOCs from various formats | `IOCImportComponent` [app/Controller/EventsController.php:16]() |
| **Feed Ingestion** | Automated pull from external threat feeds | `Feed` model and `FeedsController` |
| **Server Synchronization** | Bidirectional sync with other MISP instances | `ServerSyncTool` [app/Model/Server.php:4]() |
| **STIX Import** | Import STIX 1.x and 2.x documents | `Stix1Export`, `Stix2Export` [app/Model/Event.php:124-126]() |
| **API Import** | RESTful API with JSON/XML support | `RestResponseComponent` [app/Controller/AppController.php:70-71]() |

**Sources**: [app/Controller/EventsController.php:10-17](), [app/Model/Event.php:107-132](), [app/Model/Server.php:4]()

### Event and Attribute Management

The platform organizes threat intelligence hierarchically:

```mermaid
graph TB
    [Event] --> [Attribute]
    [Event] --> [MispObject]
    [Event] --> [EventTag]
    [MispObject] --> [ObjectAttribute]
    [Attribute] --> [AttributeTag]
    
    subgraph "Logic Entities (app/Model/)"
        Event["Event.php"]
        Attribute["MispAttribute.php"]
        MispObject["MispObject.php"]
    end
```

**Event Model**: Central container defined in `Event.php` [app/Model/Event.php:26]().
- **Distribution levels**: Defined by constants such as `DISTRIBUTION_ORGANISATION` (0) through `DISTRIBUTION_SHARING_GROUP` (4) [app/Model/Event.php:29-33]().
- **Analysis levels**: Initial (0), Ongoing (1), Completed (2) [app/Model/Event.php:101-103]().

**Attribute Model**: Individual indicators managed by `MispAttribute` [app/Controller/AttributesController.php:9-13]().
- Supports IDS flags (`to_ids`) for detection applicability [app/View/Elements/eventattribute.ctp:122]().
- Categorized by type and category [app/Controller/AttributesController.php:103]().

**Sources**: [app/Model/Event.php:26-103](), [app/Controller/AttributesController.php:9-103](), [app/View/Elements/eventattribute.ctp:122]()

### Access Control and Distribution

MISP implements multi-layered access control:

```mermaid
graph TB
    User["User.php"]
    Role["Role Permissions<br/>(perm_sync, etc)"]
    Org["Organisation.php"]
    
    User --> Role
    User --> Org
    
    Event["Event.php"]
    Event --> Dist["Distribution Levels<br/>(0-4)"]
    
    subgraph "Auth & ACL (app/Controller/)"
        AppController["AppController.php<br/>beforeFilter()"]
        ACL["ACLComponent.php"]
    end
```

**Authentication**: Managed in `AppController` [app/Controller/AppController.php:83-93]().
- Supports Form-based login with `BlowfishConstant` hashing [app/Controller/AppController.php:86-87]().
- API key authentication via `Authorization` headers.

**Authorization**: Implemented via `ACLComponent` [app/Controller/AppController.php:97]().
- Permissions like `perm_sync` control functional access [app/Controller/EventsController.php:77]().

**Sources**: [app/Controller/AppController.php:81-97](), [app/Controller/EventsController.php:75-81]()

---

## Technology Stack

### Core Technologies

| Component | Technology | Version / Implementation |
|-----------|------------|-------------------------|
| **Framework** | CakePHP | 2.x [app/Controller/AppController.php:17]() |
| **Language** | PHP | ≥8.1 (rec. 8.2) [app/Controller/AppController.php:39-40]() |
| **Database** | MySQL/MariaDB | InnoDB (recommended) [app/Model/Server.php:136-140]() |
| **Frontend** | JS / CSS | misp.js [app/webroot/js/misp.js:1](), main.css [app/webroot/css/main.css:1]() |

**Sources**: [app/Controller/AppController.php:17-40](), [app/Model/Server.php:136-140](), [app/webroot/js/misp.js:1]()

### High-Level Architecture

MISP follows a classic MVC pattern provided by CakePHP:

```mermaid
graph TD
    subgraph "Presentation (app/View/)"
        View["eventattribute.ctp<br/>view.ctp"]
    end
    
    subgraph "Control (app/Controller/)"
        AppCtrl["AppController.php"]
        EvtCtrl["EventsController.php"]
        AttrCtrl["AttributesController.php"]
    end
    
    subgraph "Data (app/Model/)"
        EvtModel["Event.php"]
        AttrModel["MispAttribute.php"]
        SrvModel["Server.php"]
    end

    View <--> AppCtrl
    AppCtrl --> EvtCtrl
    EvtCtrl --> EvtModel
    AttrCtrl --> AttrModel
```

**Sources**: [app/Controller/AppController.php:2-27](), [app/Controller/EventsController.php:10-12](), [app/Model/Event.php:26-27]()

---

## Data Flow Examples

### Web Request Flow
1. **Request**: Browser hits a route (e.g., `/events/view/1`).
2. **Filtering**: `AppController::beforeFilter()` handles global settings and authentication [app/Controller/AppController.php:110-120]().
3. **Action**: `EventsController::view()` is invoked [app/Controller/EventsController.php:10]().
4. **Data Retrieval**: The `Event` model fetches data from the database using `Containable` behavior to pull related Attributes and Tags [app/Model/Event.php:38-45]().
5. **Response**: The view (e.g., `app/View/Events/view.ctp`) renders the data using helper elements [app/View/Events/view.ctp:1-12]().

**Sources**: [app/Controller/AppController.php:110-120](), [app/Model/Event.php:38-45](), [app/View/Events/view.ctp:1-12]()

### Synchronization (Pull)
1. The `Server` model initiates a pull using `ServerSyncTool` [app/Model/Server.php:4]().
2. Connection is validated via `testConnection` in `ServersController` [app/Controller/ServersController.php:49]().
3. Remote events are ingested and validated against local distribution rules [app/Model/Event.php:70-99]().

**Sources**: [app/Model/Server.php:4](), [app/Controller/ServersController.php:49](), [app/Model/Event.php:70-99]()

---

## Summary

MISP is a comprehensive threat intelligence platform built on the **CakePHP framework** [app/Controller/AppController.php:17](). It leverages a robust **MVC architecture** to separate presentation logic in views [app/View/Events/view.ctp](), business logic in models like `Event.php` [app/Model/Event.php](), and request handling in controllers like `EventsController.php` [app/Controller/EventsController.php](). 

For detailed technical information on specific subsystems, consult the child pages:
- [System Architecture](#1.1) — Detailed MVC and subsystem interaction.
- [Installation and Setup](#1.2) — Platform installation and CLI management.

**Sources**: [app/Controller/AppController.php:17](), [app/Model/Event.php:26](), [app/Controller/EventsController.php:10]()

---

