# Page: MISP Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL/MYSQL.sql](INSTALL/MYSQL.sql)
- [INSTALL/POSTGRESQL-data-initial.sql](INSTALL/POSTGRESQL-data-initial.sql)
- [INSTALL/POSTGRESQL-structure.sql](INSTALL/POSTGRESQL-structure.sql)
- [app/Config/routes.php](app/Config/routes.php)
- [app/Controller/AppController.php](app/Controller/AppController.php)
- [app/Controller/BenchmarksController.php](app/Controller/BenchmarksController.php)
- [app/Controller/TaxiiServersController.php](app/Controller/TaxiiServersController.php)
- [app/Lib/Dashboard/BenchmarkTopListWidget.php](app/Lib/Dashboard/BenchmarkTopListWidget.php)
- [app/Lib/Tools/BenchmarkTool.php](app/Lib/Tools/BenchmarkTool.php)
- [app/Model/AppModel.php](app/Model/AppModel.php)
- [app/Model/Benchmark.php](app/Model/Benchmark.php)
- [app/Model/Datasource/Database/MysqlExtended.php](app/Model/Datasource/Database/MysqlExtended.php)
- [app/Model/Datasource/Database/MysqlExtendedLogging.php](app/Model/Datasource/Database/MysqlExtendedLogging.php)
- [app/Model/Datasource/Database/MysqlObserver.php](app/Model/Datasource/Database/MysqlObserver.php)
- [app/Model/Datasource/Database/MysqlObserverExtended.php](app/Model/Datasource/Database/MysqlObserverExtended.php)
- [app/Model/TaxiiServer.php](app/Model/TaxiiServer.php)
- [app/Model/TaxonomyEntry.php](app/Model/TaxonomyEntry.php)
- [app/Model/TaxonomyPredicate.php](app/Model/TaxonomyPredicate.php)
- [app/Test/CollectionCaptureTest.php](app/Test/CollectionCaptureTest.php)
- [app/View/Benchmarks/index.ctp](app/View/Benchmarks/index.ctp)
- [app/View/TaxiiServers/add.ctp](app/View/TaxiiServers/add.ctp)
- [app/View/TaxiiServers/index.ctp](app/View/TaxiiServers/index.ctp)
- [app/View/TaxiiServers/view.ctp](app/View/TaxiiServers/view.ctp)
- [app/files/scripts/taxii/taxii_push.py](app/files/scripts/taxii/taxii_push.py)
- [build/database.php](build/database.php)
- [build/email.php](build/email.php)
- [build/gpg](build/gpg)
- [db_schema.json](db_schema.json)
- [docs/collection_sync_progress.md](docs/collection_sync_progress.md)

</details>



This document describes the high-level architecture of MISP (Malware Information Sharing Platform). It provides an overview of the main components of the system and how they interact with each other. For specific details about individual components, please refer to their respective dedicated pages in this documentation.

## Overview

MISP is built on a Model-View-Controller (MVC) architecture using the CakePHP 2.x framework. The system is designed to facilitate the collection, sharing, storage, and correlation of Indicators of Compromise (IoCs) and threat intelligence information across organizations and communities.

### Layered Architecture

```mermaid
flowchart TD
    subgraph "Presentation Layer"
        WebUI["Web Interface<br/>Views (*.ctp files)"]
        RestAPI["REST API<br/>RestResponseComponent"]
        CLI["CLI Tools<br/>AdminShell"]
    end
    
    subgraph "Application Core"
        AppController["AppController<br/>Auth, ACL, Session"]
        
        subgraph "Controllers"
            EventsController["EventsController"]
            AttributesController["AttributesController"]
            ServersController["ServersController"]
            UsersController["UsersController"]
            ObjectsController["ObjectsController"]
            WorkflowsController["WorkflowsController"]
            TaxiiServersController["TaxiiServersController"]
        end
    end
    
    subgraph "Model Layer"
        Event["Event Model"]
        MispAttribute["MispAttribute Model"]
        MispObject["MispObject Model"]
        Server["Server Model"]
        User["User Model"]
        SharingGroup["SharingGroup Model"]
        Galaxy["Galaxy/GalaxyCluster"]
        TaxiiServer["TaxiiServer Model"]
    end
    
    subgraph "Integration & Processing"
        Correlation["Correlation Engine<br/>(3 implementations)"]
        Workflow["Workflow Engine"]
        BackgroundJobs["BackgroundJobsTool<br/>Redis queue"]
        STIXConvert["STIX Conversion<br/>(Python scripts)"]
    end
    
    subgraph "Storage"
        MySQL["MySQL/MariaDB<br/>Primary storage"]
        Redis["Redis<br/>Cache & queue"]
        FileSystem["File System<br/>attachments/"]
    end
    
    WebUI --> AppController
    RestAPI --> AppController
    CLI --> AppController
    
    AppController --> EventsController & AttributesController & ServersController & UsersController & TaxiiServersController
    
    EventsController --> Event
    AttributesController --> MispAttribute
    ServersController --> Server
    UsersController --> User
    TaxiiServersController --> TaxiiServer
    
    Event --> MySQL
    MispAttribute --> MySQL
    Server --> MySQL
    TaxiiServer --> MySQL
    
    MispAttribute --> Correlation
    Event --> Workflow
    Correlation --> Redis
    BackgroundJobs --> Redis
    
    MispAttribute --> FileSystem
    Event --> STIXConvert
    TaxiiServer --> STIXConvert
```

Sources:
- [app/Controller/AppController.php:27-109]()
- [app/Model/AppModel.php:32-55]()
- [app/Model/TaxiiServer.php:10-20]()

## Core Components and Data Model

The MISP core data model revolves around `Event` entities, which are collections of `Attribute` objects (individual indicators) and `MispObject` instances (related attributes grouped by a template). Events can be tagged, contain reports, and have galaxies attached.

### Model Class Relationships

```mermaid
classDiagram
    Event "1" --o "many" MispAttribute: hasMany
    Event "1" --o "many" MispObject: hasMany
    MispObject "1" --o "many" MispAttribute: hasMany
    Event "1" --o "many" EventTag: hasMany
    EventTag "many" -- "1" Tag: belongsTo
    MispAttribute "many" --o "many" AttributeTag: hasMany
    AttributeTag "many" -- "1" Tag: belongsTo
    Event "1" --o "many" EventReport: hasMany
    Event "1" --o "many" Sighting: hasMany
    Event "many" -- "1" Organisation: belongsTo Org
    Event "many" -- "1" Organisation: belongsTo Orgc
    Event "many" -- "1" SharingGroup: belongsTo
    MispAttribute "many" -- "1" SharingGroup: belongsTo
    
    class Event {
        +id int
        +uuid string
        +info string
        +date date
        +distribution int [0-4]
        +analysis int [0-2]
        +threat_level_id int
        +org_id int
        +orgc_id int
        +published bool
        +sharing_group_id int
        +timestamp int
        +publish_timestamp int
        +extends_uuid string
        +locked bool
    }
    
    class MispAttribute {
        +id int
        +event_id int
        +object_id int
        +object_relation string
        +category string
        +type string
        +value1 text
        +value2 text
        +to_ids bool
        +uuid string
        +distribution int
        +sharing_group_id int
        +disable_correlation bool
        +first_seen bigint
        +last_seen bigint
    }
    
    class MispObject {
        +id int
        +event_id int
        +uuid string
        +template_uuid string
        +template_version int
        +name string
        +distribution int
        +sharing_group_id int
        +deleted bool
    }
    
    class Organisation {
        +id int
        +name string
        +uuid string
        +local bool
    }
    
    class SharingGroup {
        +id int
        +name string
        +uuid string
        +organisation_uuid string
        +active bool
        +roaming bool
    }
```

Sources:
- [INSTALL/MYSQL.sql:97-129]()
- [db_schema.json]()
- [docs/collection_sync_progress.md:98-100]()

### Distribution Levels

The MISP data model implements a sophisticated distribution system controlled by the `distribution` field (0-4) on events, attributes, and objects.

Sources:
- [INSTALL/MYSQL.sql:109-110]()
- [INSTALL/POSTGRESQL-data-initial.sql:103-103]()

## Data Sharing Architecture

The data sharing component enables instances to exchange threat intelligence data through server synchronization, feeds, and external integrations like TAXII.

### TAXII Push Architecture

MISP supports pushing events to TAXII 2.1 servers by converting MISP JSON to STIX format using an external Python bridge.

```mermaid
flowchart TD
    subgraph "MISP Core (PHP)"
        TSModel["TaxiiServer Model<br/>pushRouter()"]
        BGJ["BackgroundJobsTool<br/>enqueue()"]
        TSPush["TaxiiServer::push()"]
    end

    subgraph "External Bridge (Python)"
        PyScript["taxii_push.py"]
        Converter["misp-stix converter"]
        T2Client["taxii2-client"]
    end

    TSModel --> BGJ
    BGJ --> TSPush
    TSPush -- "executes" --> PyScript
    PyScript --> Converter
    Converter --> T2Client
    T2Client -- "HTTPS POST" --> RemoteTAXII["Remote TAXII Server"]
```

Sources:
- [app/Model/TaxiiServer.php:50-72]()
- [app/Model/TaxiiServer.php:141-169]()
- [app/files/scripts/taxii/taxii_push.py:102-178]()

## Authentication and Authorization Architecture

MISP implements a multi-layered authentication and authorization system centered around `AppController::beforeFilter()`.

### Authorization Components

The `AppController` initializes core security components and handles environment-based settings overrides.

Sources:
- [app/Controller/AppController.php:81-108]()
- [app/Controller/AppController.php:110-120]()

## Database Layer

MISP uses a customized database abstraction layer to support advanced SQL features like query hints and binary SHA1 hashing.

### Database Drivers and Schema Management

The system extends standard CakePHP drivers to provide `MysqlExtended` and `MysqlObserverExtended`, which add support for `STRAIGHT_JOIN` and query benchmarking.

```mermaid
classDiagram
    DboSource <|-- Mysql
    Mysql <|-- MysqlExtended
    MysqlExtended <|-- MysqlObserverExtended
    
    class MysqlExtended {
        +supports indexHints
        +supports straightJoin
        +buildJoinStatement()
        +renderJoinStatement()
    }
    
    class MysqlObserverExtended {
        +totalSqlTimeMs
        +execute()
        +logQuery()
    }
```

Sources:
- [app/Model/Datasource/Database/MysqlExtended.php:8-16]()
- [app/Model/Datasource/Database/MysqlObserverExtended.php:9-19]()
- [app/Model/AppModel.php:127-138]()

### Schema Versioning
Schema changes are tracked via a `db_version` in `admin_settings` and handled sequentially in `AppModel`.

Sources:
- [app/Model/AppModel.php:75-102]()
- [db_schema.json:1-25]()
- [INSTALL/POSTGRESQL-data-initial.sql:22-23]()

## Summary

MISP's architecture is a modular MVC system designed for high-performance threat intelligence sharing. It leverages CakePHP for the application framework, Redis for asynchronous task queuing, and a specialized database layer to handle complex relational queries. The architecture is extended by external tools (like Python-based STIX converters) to maintain compatibility with industry standards like TAXII and STIX.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL/INSTALL.debian12.sh](INSTALL/INSTALL.debian12.sh)
- [INSTALL/INSTALL.debian13.sh](INSTALL/INSTALL.debian13.sh)
- [INSTALL/INSTALL.ubuntu2404.sh](INSTALL/INSTALL.ubuntu2404.sh)
- [INSTALL/UPGRADE.ubuntu2404.sh](INSTALL/UPGRADE.ubuntu2404.sh)
- [INSTALL/apache.24.misp.ssl](INSTALL/apache.24.misp.ssl)
- [INSTALL/apache.misp.centos7](INSTALL/apache.misp.centos7)
- [INSTALL/apache.misp.centos7.ssl](INSTALL/apache.misp.centos7.ssl)
- [INSTALL/apache.misp.ubuntu](INSTALL/apache.misp.ubuntu)
- [INSTALL/xINSTALL.rhel94.sh](INSTALL/xINSTALL.rhel94.sh)
- [app/Config/bootstrap.default.php](app/Config/bootstrap.default.php)
- [app/Config/config.default.php](app/Config/config.default.php)
- [app/Controller/Component/ApacheSecureAuthComponent.php](app/Controller/Component/ApacheSecureAuthComponent.php)
- [app/Controller/Component/Auth/ApacheAuthenticate.php](app/Controller/Component/Auth/ApacheAuthenticate.php)
- [app/Plugin/CertAuth/Controller/Component/Auth/CertificateAuthenticate.php](app/Plugin/CertAuth/Controller/Component/Auth/CertificateAuthenticate.php)
- [app/Plugin/CertAuth/README.md](app/Plugin/CertAuth/README.md)
- [app/Plugin/LdapAuth/Controller/Component/Auth/LdapAuthenticate.php](app/Plugin/LdapAuth/Controller/Component/Auth/LdapAuthenticate.php)
- [app/Plugin/LdapAuth/Controller/Component/Auth/TestLdapAuth.php](app/Plugin/LdapAuth/Controller/Component/Auth/TestLdapAuth.php)
- [app/Plugin/LdapAuth/README.md](app/Plugin/LdapAuth/README.md)
- [app/Plugin/ShibbAuth/Controller/Component/Auth/ApacheShibbAuthenticate.php](app/Plugin/ShibbAuth/Controller/Component/Auth/ApacheShibbAuthenticate.php)
- [app/Plugin/ShibbAuth/README.md](app/Plugin/ShibbAuth/README.md)
- [app/View/Elements/EventReports/reportHelpModal.ctp](app/View/Elements/EventReports/reportHelpModal.ctp)
- [debian/misp.apache2.conf](debian/misp.apache2.conf)
- [docs/INSTALL.OpenBSD78.md](docs/INSTALL.OpenBSD78.md)
- [docs/INSTALL.kali.md](docs/INSTALL.kali.md)
- [docs/INSTALL.rhel7.md](docs/INSTALL.rhel7.md)
- [docs/INSTALL.rhel8.md](docs/INSTALL.rhel8.md)
- [docs/INSTALL.ubuntu1804.md](docs/INSTALL.ubuntu1804.md)
- [docs/INSTALL.ubuntu2004.md](docs/INSTALL.ubuntu2004.md)
- [docs/UPDATE.md](docs/UPDATE.md)
- [docs/generic/INSTALL.done.md](docs/generic/INSTALL.done.md)
- [docs/generic/MISP_CAKE_init.md](docs/generic/MISP_CAKE_init.md)
- [docs/generic/ethX.md](docs/generic/ethX.md)
- [docs/generic/globalVariables.md](docs/generic/globalVariables.md)
- [docs/generic/gnupg.md](docs/generic/gnupg.md)
- [docs/generic/mail_to_misp-debian.md](docs/generic/mail_to_misp-debian.md)
- [docs/generic/manual-install-notes.md](docs/generic/manual-install-notes.md)
- [docs/generic/misp-dashboard-cake.md](docs/generic/misp-dashboard-cake.md)
- [docs/generic/misp-dashboard-debian.md](docs/generic/misp-dashboard-debian.md)
- [docs/generic/misp-modules-cake.md](docs/generic/misp-modules-cake.md)
- [docs/generic/misp-modules-debian.md](docs/generic/misp-modules-debian.md)
- [docs/generic/ssdeep-debian.md](docs/generic/ssdeep-debian.md)
- [docs/generic/sudo_etckeeper.md](docs/generic/sudo_etckeeper.md)
- [docs/generic/supportFunctions.md](docs/generic/supportFunctions.md)
- [docs/generic/viper-debian.md](docs/generic/viper-debian.md)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)
- [docs/xINSTALL.OpenBSD.md](docs/xINSTALL.OpenBSD.md)
- [docs/xINSTALL.centos7.md](docs/xINSTALL.centos7.md)
- [docs/xINSTALL.debian10.md](docs/xINSTALL.debian10.md)
- [docs/xINSTALL.md](docs/xINSTALL.md)
- [docs/xINSTALL.tsurugi.md](docs/xINSTALL.tsurugi.md)
- [docs/xINSTALL.ubuntu2204.md](docs/xINSTALL.ubuntu2204.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page guides administrators through installing MISP, configuring initial system settings, and using administrative CLI commands for system maintenance. For information about MISP's overall architecture, see [System Architecture](#1.1).

## 1. Automated Installation Scripts

MISP provides platform-specific installation scripts located in the `INSTALL/` directory and documentation for manual installation.

### Supported Platforms and Scripts
The primary entry point for automated installation is `INSTALL/INSTALL.sh`, which utilizes helper functions to detect the OS and manage the installation flow [docs/generic/supportFunctions.md:70-95]().

| Platform | Script / Documentation | Notes |
| :--- | :--- | :--- |
| **Ubuntu 24.04** | `INSTALL/INSTALL.ubuntu2404.sh` | Recommended for new installs [INSTALL/INSTALL.ubuntu2404.sh:2-5]() |
| **Ubuntu 20.04** | `docs/INSTALL.ubuntu2004.md` | LTS support [docs/INSTALL.ubuntu2004.md:2-10]() |
| **RHEL 8 / Rocky** | `docs/INSTALL.rhel8.md` | SCL/AppStream based [docs/INSTALL.rhel8.md:1-32]() |
| **Debian 12** | `INSTALL/INSTALL.debian12.sh` | Native package support |

### Installer Functionality
The `INSTALL.sh` script supports various components via flags:
- `-c`: Install MISP Core [docs/generic/supportFunctions.md:26]()
- `-M`: Install MISP modules [docs/generic/supportFunctions.md:27]()
- `-u`: Unattended installation [docs/generic/supportFunctions.md:38]()

**Sources:** [docs/generic/supportFunctions.md:22-60](), [INSTALL/INSTALL.ubuntu2404.sh:1-60]()

## 2. Environment Configuration

### Global Variables
Installation scripts rely on environment variables to define paths and credentials. If not set, they default to sane values [INSTALL/INSTALL.ubuntu2404.sh:25-67]().

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `PATH_TO_MISP` | `/var/www/MISP` | Root directory for the MISP installation |
| `WWW_USER` | `www-data` or `apache` | The user the webserver runs as |
| `DBNAME` | `misp` | The name of the MySQL/MariaDB database |
| `MISP_BASEURL` | `https://misp.local` | The external FQDN of the instance |

**Sources:** [docs/generic/globalVariables.md:1-50](), [INSTALL/INSTALL.ubuntu2404.sh:33-43]()

### Web Server Configuration (Apache)
MISP typically runs on Apache 2.4. Key requirements include `mod_rewrite`, `mod_ssl`, and `mod_php` [docs/INSTALL.ubuntu1804.md:79-84]().

**Example VirtualHost Configuration:**
The installer provides templates such as `INSTALL/apache.misp.ubuntu`. Key settings include:
- `DocumentRoot`: Should point to `${PATH_TO_MISP}/app/webroot` [docs/xINSTALL.OpenBSD.md:146]()
- `AllowOverride All`: Required for `.htaccess` rewrite rules.
- `SSLEngine on`: MISP strongly recommends HTTPS.

**Sources:** [INSTALL/apache.misp.ubuntu:1-30](), [docs/xINSTALL.OpenBSD.md:141-173]()

## 3. Post-Install Initialization (CakePHP CLI)

After files are deployed and the database is created, the system must be initialized using the `cake` console.

### Core Initialization Sequence
The function `coreCAKE` in the support scripts automates the final setup steps [docs/generic/MISP_CAKE_init.md:8-10].

```mermaid
sequenceDiagram
    participant Admin as Admin CLI
    participant Cake as CakePHP Console
    participant DB as MariaDB
    participant Config as config.php

    Admin->>Cake: userInit
    Cake->>DB: Create default Org and Admin user
    Admin->>Cake: Admin runUpdates
    Cake->>DB: Apply schema migrations
    Admin->>Cake: Admin setSetting "MISP.baseurl"
    Cake->>Config: Write baseurl to file
    Admin->>Cake: Baseurl https://misp.example.com
    Cake->>Config: Sync internal baseurl settings
```

**Key Commands:**
1. **User Initialization**: `cake userInit -q` creates the initial site admin and organization [docs/generic/MISP_CAKE_init.md:12]().
2. **Schema Updates**: `cake Admin runUpdates` ensures the database schema matches the code version [docs/generic/MISP_CAKE_init.md:15]().
3. **Setting Python Path**: `cake Admin setSetting "MISP.python_bin" "${PATH_TO_MISP}/venv/bin/python"` [docs/generic/MISP_CAKE_init.md:18]().

**Sources:** [docs/generic/MISP_CAKE_init.md:1-65](), [INSTALL/INSTALL.ubuntu2404.sh:125-131]()

## 4. Authentication and External Setup

MISP supports multiple authentication backends which are configured in `app/Config/config.php` and enabled in `app/Config/bootstrap.php`.

### Authentication Plugins
- **Shibboleth**: Handled by `ApacheShibbAuthenticate`. It maps environment variables (like `EMAIL_TAG`) to MISP user fields [app/Plugin/ShibbAuth/Controller/Component/Auth/ApacheShibbAuthenticate.php:23-50]().
- **LDAP**: Enabled via `LdapAuth.Ldap` plugin [app/Config/config.default.php:25]().
- **Client Certificates**: Enabled via `CertAuth.Certificate` [app/Config/config.default.php:21]().

```mermaid
graph TD
    subgraph "Auth Request Flow"
        Request["Incoming HTTP Request"]
        Apache["Apache/Nginx Auth"]
        CakeAuth["CakePHP AuthComponent"]
        
        subgraph "Plugins"
            Shibb["ApacheShibbAuthenticate"]
            LDAP["LdapAuthenticate"]
            Cert["CertificateAuthenticate"]
        end
    end

    Request --> Apache
    Apache --> CakeAuth
    CakeAuth --> Shibb
    CakeAuth --> LDAP
    CakeAuth --> Cert
    
    Shibb -->|Reads| Env["$_SERVER['EMAIL_TAG']"]
    LDAP -->|Queries| AD["Active Directory / LDAP"]
```

**Sources:** [app/Plugin/ShibbAuth/Controller/Component/Auth/ApacheShibbAuthenticate.php:71-99](), [app/Config/config.default.php:1-26](), [app/Config/bootstrap.default.php:137-168]()

## 5. Administrative CLI Reference

The `AdminShell` and other console commands are the primary tools for headless administration.

### Common Admin Tasks
| Command | Purpose |
| :--- | :--- |
| `cake Admin setSetting <key> <value>` | Updates entries in `config.php` [INSTALL/INSTALL.ubuntu2404.sh:125-131]() |
| `cake Admin updateJSON` | Updates galaxies, taxonomies, and object templates from web sources [docs/generic/MISP_CAKE_init.md:150]() |
| `cake Admin getWorkers` | Returns the status of background job workers |
| `cake Admin runUpdates` | Runs pending database migrations [docs/generic/MISP_CAKE_init.md:15]() |

### Setting Configuration via CLI
Settings are stored in the `$config` array within `app/Config/config.php`. The `setSetting` command provides a safe way to modify these without manual file editing [app/Config/config.default.php:2-27]().

**Example:**
```bash
# Enable ZeroMQ
/var/www/MISP/app/Console/cake Admin setSetting "Plugin.ZeroMQ_enable" true
```

**Sources:** [app/Config/config.default.php:27-112](), [docs/generic/MISP_CAKE_init.md:18-65]()

## 6. Post-Installation Checklist

1. **GPG Configuration**: Ensure the webserver user has a valid GPG homedir and keys are generated/imported for signing notifications [docs/generic/MISP_CAKE_init.md:41-48]().
2. **Background Jobs**: Verify that `CakeResque` or `SimpleBackgroundJobs` are running to process synchronization and email tasks [app/Config/bootstrap.default.php:160-164]().
3. **Filesystem Permissions**: The `app/tmp` and `app/webroot/img/orgs` directories must be writable by the webserver user [docs/INSTALL.ubuntu1804.md:131-133]().
4. **Redis**: Ensure Redis is running and reachable on the port defined in `MISP.redis_port` (default 6379) [app/Config/config.default.php:62-63]().

**Sources:** [app/Config/config.default.php:113-121](), [docs/generic/MISP_CAKE_init.md:25-30](), [INSTALL/INSTALL.ubuntu2404.sh:192-198]()

---

# Page: Core Data Models

# Core Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Controller/SightingdbController.php](app/Controller/SightingdbController.php)
- [app/Lib/Export/OpeniocExport.php](app/Lib/Export/OpeniocExport.php)
- [app/Lib/Export/YaraExport.php](app/Lib/Export/YaraExport.php)
- [app/Lib/Tools/IOCExportTool.php](app/Lib/Tools/IOCExportTool.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/MispAttribute.php](app/Model/MispAttribute.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/Model/Sightingdb.php](app/Model/Sightingdb.php)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Sightingdb/add.ctp](app/View/Sightingdb/add.ctp)
- [app/View/Sightingdb/index.ctp](app/View/Sightingdb/index.ctp)
- [app/View/Themed/Overmind/Attributes/edit_attribute_galaxies.ctp](app/View/Themed/Overmind/Attributes/edit_attribute_galaxies.ctp)
- [app/View/Themed/Overmind/Attributes/edit_attribute_tags.ctp](app/View/Themed/Overmind/Attributes/edit_attribute_tags.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/tag_list.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/tag_list.ctp)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/files/scripts/yara/misp2yara.py](app/files/scripts/yara/misp2yara.py)
- [app/files/scripts/yara/permissive_plyara.py](app/files/scripts/yara/permissive_plyara.py)
- [app/tmp/yara/empty](app/tmp/yara/empty)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)
- [describeTypes.json](describeTypes.json)

</details>



This document provides an overview of MISP's primary data structures and their relationships. It explains the core entities (Events, Attributes, Objects, etc.), the distribution system that controls data visibility, and how these components work together to support threat intelligence sharing.

For detailed information about specific model types:
- Event and Attribute lifecycle, validation, and relationships: see [Events and Attributes](#2.1)
- Object structures and template definitions: see [Objects and Templates](#2.2)
- Threat intelligence taxonomies: see [Galaxies and Threat Intelligence](#2.3)
- Indicator observation tracking: see [Sightings](#2.4)
- Tagging and categorization: see [Tags and Taxonomies](#2.5)
- Narrative reports and analytical metadata: see [Event Reports and Analyst Data](#2.6)

---

## Data Model Architecture

MISP's data model is built around a hierarchical structure with `Event` as the central container. Events aggregate threat intelligence data through `Attribute` (individual indicators), `MispObject` (structured attribute collections), and `EventReport` (narrative descriptions). The system supports collaborative editing through `ShadowAttribute` (proposals) and contextual enrichment through `Galaxy` and `Tag`.

### Core Entity Hierarchy

```mermaid
graph TB
    Event["Event<br/>(app/Model/Event.php)<br/>Central container"]
    Attribute["MispAttribute<br/>(app/Model/MispAttribute.php)<br/>Individual IOCs"]
    MispObject["MispObject<br/>(app/Model/MispObject.php)<br/>Structured data"]
    ObjectTemplate["ObjectTemplate<br/>(app/Model/ObjectTemplate.php)<br/>Schema definition"]
    EventReport["EventReport<br/>(app/Model/EventReport.php)<br/>Narrative content"]
    ShadowAttribute["ShadowAttribute<br/>(app/Model/ShadowAttribute.php)<br/>Proposals"]
    
    Event -->|"contains many"| Attribute
    Event -->|"contains many"| MispObject
    Event -->|"contains many"| EventReport
    Event -->|"has proposals"| ShadowAttribute
    
    MispObject -->|"contains many"| Attribute
    MispObject -->|"follows schema"| ObjectTemplate
    
    Attribute -->|"proposes changes"| ShadowAttribute
```

**Sources:** [app/Model/Event.php:10-25](), [app/Model/MispAttribute.php:1-30](), [app/Model/MispObject.php:1-30]()

---

## Event Model

The `Event` class is the primary container for all threat intelligence data. Each event represents a single threat incident, campaign, or collection of related indicators.

### Event Core Fields

| Field | Type | Purpose |
|-------|------|---------|
| `id` | int | Primary key |
| `uuid` | varchar(40) | RFC 4122 UUID for global uniqueness |
| `org_id` | int | Local organization owner (foreign key to `organisations`) |
| `orgc_id` | int | Creator organization (foreign key to `organisations`) |
| `user_id` | int | User who created the event (foreign key to `users`) |
| `info` | text | Event description/title |
| `date` | date | Event occurrence date |
| `threat_level_id` | int | 1-4 (High, Medium, Low, Undefined) |
| `analysis` | int | 0-2 (Initial, Ongoing, Complete) |
| `distribution` | tinyint | 0-4 (see Distribution System below) |
| `sharing_group_id` | int | Required when distribution=4 |

**Sources:** [app/Model/Event.php:56-62](), [app/Model/Event.php:28-33](), [app/View/Events/view.ctp:17-47]()

### Event Distribution Constants

The `Event` model defines distribution level constants that control visibility:

```php
const DISTRIBUTION_ORGANISATION = 0; // Your organisation only
const DISTRIBUTION_COMMUNITY = 1;    // This community only
const DISTRIBUTION_CONNECTED = 2;    // Connected communities
const DISTRIBUTION_ALL = 3;          // All communities
const DISTRIBUTION_SHARING_GROUP = 4; // Sharing group
```

**Sources:** [app/Model/Event.php:29-33](), [app/Model/Event.php:93-99]()

---

## Attribute Model

The `MispAttribute` model represents individual indicators of compromise (IOCs). Attributes can exist directly under an Event or within a `MispObject`.

### Attribute Core Fields

| Field | Type | Purpose |
|-------|------|---------|
| `event_id` | int | Parent event |
| `object_id` | int | Parent object (0 if event-level) |
| `category` | varchar | e.g., "Network activity", "Payload delivery" |
| `type` | varchar | e.g., "ip-src", "md5", "url" |
| `value` | text | Concatenation of `value1` and `value2` |
| `to_ids` | boolean | Suitable for IDS signature generation |
| `first_seen` | bigint | First observation timestamp (microseconds) |
| `last_seen` | bigint | Last observation timestamp (microseconds) |

**Sources:** [app/Controller/AttributesController.php:102-104](), [app/View/Attributes/index.ctp:55-179]()

---

## Object Model

The `MispObject` class implements structured data containers that group related attributes according to a schema defined by an `ObjectTemplate`.

### Object-Template Association

```mermaid
graph LR
    MispObject["MispObject Instance<br/>(app/Model/MispObject.php)"]
    ObjectTemplate["ObjectTemplate<br/>(app/Model/ObjectTemplate.php)"]
    Attribute["MispAttribute<br/>(app/Model/MispAttribute.php)"]
    
    MispObject -->|"template_uuid"| ObjectTemplate
    MispObject -->|"contains"| Attribute
    Attribute -->|"object_relation"| MispObject
```

**Sources:** [app/Model/Event.php:12](), [app/View/Elements/eventattribute.ctp:147-155]()

---

## Distribution and Sharing

MISP implements a multi-level distribution system. When synchronizing data between instances via `Server` sync, distribution levels control which records are pushed or pulled.

### Sharing Group Integration

For fine-grained control, `SharingGroup` models define specific organizations and servers allowed to see the data.

```mermaid
erDiagram
    Event ||--o| SharingGroup : "distribution=4"
    SharingGroup ||--o{ SharingGroupOrg : "contains"
    SharingGroup ||--o{ SharingGroupServer : "contains"
    SharingGroupServer }o--|| Server : "links to"
```

**Sources:** [app/Model/Server.php:35-56](), [app/Model/Event.php:87-91]()

---

## Supporting Models

### Sightings
The `Sighting` model records observations of indicators. Sightings can be added as positive confirmations, false positives, or expirations.
- `SightingsController::quickAdd()` [app/webroot/js/misp.js:99-107]()
- `SightingsController::quickDelete()` [app/webroot/js/misp.js:94-97]()

### Galaxies and Clusters
Galaxies provide structured threat intelligence libraries (e.g., MITRE ATT&CK).
- `GalaxyColour` tool is used for UI rendering [app/Controller/EventsController.php:4]()
- Clusters are attached to attributes and events via tags.

### Analyst Data
The `AnalystDataParent` behavior [app/Model/Event.php:47]() allows attaching analytical metadata to entities:
- `Note`: Free-text analytical notes.
- `Opinion`: Analyst opinions on the data.
- `Relationship`: Explicit links between entities.

**Sources:** [app/Model/Event.php:22-25](), [app/View/Events/view.ctp:28-30]()

---

## Summary of Core Relationships

```mermaid
graph TD
    User["User<br/>(app/Model/User.php)"]
    Org["Organisation<br/>(app/Model/Organisation.php)"]
    Server["Server<br/>(app/Model/Server.php)"]
    Event["Event<br/>(app/Model/Event.php)"]
    Attr["MispAttribute<br/>(app/Model/MispAttribute.php)"]
    Obj["MispObject<br/>(app/Model/MispObject.php)"]
    
    User -->|"belongs to"| Org
    Event -->|"created by"| User
    Event -->|"owned by"| Org
    Event -->|"contains"| Attr
    Event -->|"contains"| Obj
    Server -->|"syncs"| Event
    Attr -->|"correlated with"| Attr
```

**Sources:** [app/Model/Server.php:10-15](), [app/Model/Event.php:10-25](), [app/Controller/EventsController.php:7-9]()

---

# Page: Events and Attributes

# Events and Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION.json](VERSION.json)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Controller/ShadowAttributesController.php](app/Controller/ShadowAttributesController.php)
- [app/Controller/SightingdbController.php](app/Controller/SightingdbController.php)
- [app/Lib/Export/OpeniocExport.php](app/Lib/Export/OpeniocExport.php)
- [app/Lib/Export/YaraExport.php](app/Lib/Export/YaraExport.php)
- [app/Lib/Tools/AttributeValidationTool.php](app/Lib/Tools/AttributeValidationTool.php)
- [app/Lib/Tools/IOCExportTool.php](app/Lib/Tools/IOCExportTool.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/MispAttribute.php](app/Model/MispAttribute.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/Model/ShadowAttribute.php](app/Model/ShadowAttribute.php)
- [app/Model/Sightingdb.php](app/Model/Sightingdb.php)
- [app/Test/AttributeValidationToolTest.php](app/Test/AttributeValidationToolTest.php)
- [app/View/Attributes/add.ctp](app/View/Attributes/add.ctp)
- [app/View/Attributes/add_attachment.ctp](app/View/Attributes/add_attachment.ctp)
- [app/View/Attributes/add_threatconnect.ctp](app/View/Attributes/add_threatconnect.ctp)
- [app/View/Attributes/ajax/attributeEditCategoryForm.ctp](app/View/Attributes/ajax/attributeEditCategoryForm.ctp)
- [app/View/Attributes/ajax/attributeEditCommentForm.ctp](app/View/Attributes/ajax/attributeEditCommentForm.ctp)
- [app/View/Attributes/ajax/attributeEditDistributionForm.ctp](app/View/Attributes/ajax/attributeEditDistributionForm.ctp)
- [app/View/Attributes/ajax/attributeEditTo_idsForm.ctp](app/View/Attributes/ajax/attributeEditTo_idsForm.ctp)
- [app/View/Attributes/ajax/attributeEditTypeForm.ctp](app/View/Attributes/ajax/attributeEditTypeForm.ctp)
- [app/View/Attributes/ajax/attributeEditValueForm.ctp](app/View/Attributes/ajax/attributeEditValueForm.ctp)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/add.ctp](app/View/Events/add.ctp)
- [app/View/Events/add_i_o_c.ctp](app/View/Events/add_i_o_c.ctp)
- [app/View/Events/contact.ctp](app/View/Events/contact.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Logs/event_index.ctp](app/View/Logs/event_index.ctp)
- [app/View/ShadowAttributes/add.ctp](app/View/ShadowAttributes/add.ctp)
- [app/View/ShadowAttributes/add_attachment.ctp](app/View/ShadowAttributes/add_attachment.ctp)
- [app/View/ShadowAttributes/edit.ctp](app/View/ShadowAttributes/edit.ctp)
- [app/View/Sightingdb/add.ctp](app/View/Sightingdb/add.ctp)
- [app/View/Sightingdb/index.ctp](app/View/Sightingdb/index.ctp)
- [app/View/Themed/Overmind/Attributes/edit_attribute_galaxies.ctp](app/View/Themed/Overmind/Attributes/edit_attribute_galaxies.ctp)
- [app/View/Themed/Overmind/Attributes/edit_attribute_tags.ctp](app/View/Themed/Overmind/Attributes/edit_attribute_tags.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/tag_list.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/tag_list.ctp)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/files/scripts/yara/misp2yara.py](app/files/scripts/yara/misp2yara.py)
- [app/files/scripts/yara/permissive_plyara.py](app/files/scripts/yara/permissive_plyara.py)
- [app/tmp/yara/empty](app/tmp/yara/empty)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)
- [describeTypes.json](describeTypes.json)

</details>



This document provides a detailed explanation of Events and Attributes, the two fundamental data structures in MISP. Events serve as containers for threat intelligence, while Attributes represent individual indicators of compromise (IOCs) within those events. This page covers the data models, validation rules, lifecycle management, distribution mechanisms, and relationships between these entities.

For information about structured threat intelligence using Objects and Templates, see [Objects and Templates](#2.2). For collaborative editing through proposals, see the Shadow Attributes section below. For tagging and categorization, see [Tags and Taxonomies](#2.5).

---

## Event Data Model

An Event is the primary container entity in MISP, representing a single threat intelligence item such as a malware campaign, phishing attack, or security incident. Events aggregate related Attributes, Objects, Tags, and metadata.

### Core Event Structure

```mermaid
erDiagram
    EVENT["Event Instance"] {
        int id PK
        varchar uuid UK "RFC 4122"
        int org_id FK "Local owner"
        int orgc_id FK "Creator org"
        int user_id FK "Creator user"
        varchar info "Event description"
        date date "Event date"
        int threat_level_id FK "1-4 severity"
        int analysis "0=Initial 1=Ongoing 2=Complete"
        int distribution "0-4 visibility"
        int sharing_group_id FK "For dist=4"
        boolean published "Public flag"
        boolean locked "Edit protection"
        int timestamp "Last modified"
        int publish_timestamp "Last published"
        int attribute_count "Cache"
        varchar extends_uuid "Event extension"
    }
    
    ORGANISATION["Organisation Model"] {
        int id PK
        varchar uuid
        varchar name
    }
    
    USER["User Model"] {
        int id PK
        varchar email
        int org_id FK
    }
    
    THREAT_LEVEL["ThreatLevel Model"] {
        int id PK
        varchar name "High/Medium/Low/Undefined"
    }
    
    SHARING_GROUP["SharingGroup Model"] {
        int id PK
        varchar name
        varchar uuid
    }
    
    EVENT ||--|| ORGANISATION : "org_id (local owner)"
    EVENT ||--|| ORGANISATION : "orgc_id (creator)"
    EVENT ||--|| USER : "user_id"
    EVENT ||--|| THREAT_LEVEL : "threat_level_id"
    EVENT ||--o| SHARING_GROUP : "sharing_group_id"
```

**Sources:** [app/Model/Event.php:26-99](), [app/Controller/EventsController.php:25-30]()

### Distribution Levels

Events use a five-level distribution system that controls data visibility across MISP instances. These are defined as constants in the `Event` model.

| Level | Constant | Name | Description |
|-------|----------|------|-------------|
| 0 | `DISTRIBUTION_ORGANISATION` | Your organisation only | Visible only to local org members |
| 1 | `DISTRIBUTION_COMMUNITY` | This community only | Visible to all orgs on this MISP instance |
| 2 | `DISTRIBUTION_CONNECTED` | Connected communities | Visible to directly connected MISP instances |
| 3 | `DISTRIBUTION_ALL` | All communities | Freely propagates across all MISP instances |
| 4 | `DISTRIBUTION_SHARING_GROUP` | Sharing group | Custom access control via sharing group |

**Sources:** [app/Model/Event.php:29-33](), [app/Model/Event.php:70-99]()

### Event Validation Rules

The Event model enforces validation through CakePHP's validation array, ensuring data integrity before saving to the database.

```mermaid
graph TB
    ValidateEvent["Event::validate"]
    ValidateEvent --> CheckOrgId["org_id: numeric, required"]
    ValidateEvent --> CheckOrgcId["orgc_id: numeric, required"]
    ValidateEvent --> CheckDate["date: YYYY-MM-DD format"]
    ValidateEvent --> CheckThreatLevel["threat_level_id: 1-4"]
    ValidateEvent --> CheckDistribution["distribution: 0-4"]
    ValidateEvent --> CheckAnalysis["analysis: 0-2"]
    ValidateEvent --> CheckInfo["info: not empty"]
    ValidateEvent --> CheckUuid["uuid: RFC 4122 + unique"]
    ValidateEvent --> CheckSharingGroup["sharing_group_id: required if dist=4"]
    
    CheckDistribution --> ValidateSG{dist == 4?}
    ValidateSG -->|Yes| RequireSG["Must have valid sharing_group_id"]
```

**Sources:** [app/Model/Event.php:181-270]()

### Analysis Levels

Events track investigation status through three static analysis levels defined in the model.

| Level | Name | Semantic meaning |
|-------|------|------------------|
| 0 | Initial | Event has just been created |
| 1 | Ongoing | Event population is in progress |
| 2 | Completed | Event creator considers analysis complete |

**Sources:** [app/Model/Event.php:64-68](), [app/Model/Event.php:101-103]()

---

## Attribute Data Model

Attributes represent individual indicators of compromise (IOCs) or pieces of evidence within an Event. Each Attribute has a type (e.g., `ip-src`, `md5`, `domain`) and a category (e.g., `Network activity`, `Payload delivery`).

### Core Attribute Structure

```mermaid
erDiagram
    ATTRIBUTE["MispAttribute Model"] {
        int id PK
        varchar uuid UK "RFC 4122"
        int event_id FK
        int object_id FK "0 if standalone"
        varchar object_relation "For object attrs"
        varchar category
        varchar type "100+ types"
        text value1 "Primary value"
        text value2 "Secondary for composite"
        boolean to_ids "IDS signature flag"
        int distribution "0-4 visibility"
        int sharing_group_id FK
        text comment
        boolean deleted "Soft delete"
        boolean disable_correlation
        bigint first_seen "Microsecond precision"
        bigint last_seen "Microsecond precision"
        int timestamp "Last modified"
    }
    
    EVENT["Event Model"] {
        int id PK
        varchar uuid
        int attribute_count
    }
    
    MISP_OBJECT["MispObject Model"] {
        int id PK
        varchar uuid
        int event_id FK
    }
    
    ATTRIBUTE ||--|| EVENT : "event_id"
    ATTRIBUTE ||--o| MISP_OBJECT : "object_id"
```

**Sources:** [app/Controller/AttributesController.php:23-32](), [app/Model/Event.php:11-12]()

### Composite Attribute Handling

Some attribute types store two values separated by a pipe (`|`). The system internally handles these by splitting the input into `value1` and `value2`. 

- **Splitting Logic**: [app/Model/ShadowAttribute.php:169-188]() (The `ShadowAttribute` model exhibits the same logic used by `MispAttribute` for handling composite types like `filename|md5`).
- **Quick Filtering**: When searching, MISP searches `value1` and `value2` independently [app/Controller/EventsController.php:169-177]().

---

## Event Lifecycle

Events are managed by `EventsController.php`. Access control is enforced via `beforeFilter` which creates conditions based on the user's organization and role [app/Controller/EventsController.php:68-81]().

### Event Filtering

The `EventsController` uses complex filtering logic to retrieve events, supporting parameters like `searchFor`, `taggedAttributes`, and `toIDS` [app/Controller/EventsController.php:33-59]().

```mermaid
graph LR
    Input["User Search Request"] --> Harvest["_harvestParameters()"]
    Harvest --> QuickFilter["__quickFilter()"]
    QuickFilter --> AttrSearch["Search Attribute.value1, value2, comment"]
    AttrSearch --> Result["Return matching Event IDs"]
```

**Sources:** [app/Controller/EventsController.php:159-189](), [app/Controller/EventsController.php:112-131]()

### Event Publication and UI

When an event is viewed via `EventsController::view`, the UI is rendered using `app/View/Events/view.ctp`. This view uses the `single_view` generic element to display metadata such as the Creator Org and UUID [app/View/Events/view.ctp:12-47]().

---

## Attribute Lifecycle

Attributes are primarily managed through `AttributesController.php` and the `MispAttribute` model.

### Attribute Search and Indexing

The attribute index supports extensive filtering. The `__massageSearchFilters` function handles multi-line inputs for fields like UUIDs and values [app/Controller/AttributesController.php:55-64]().

```mermaid
sequenceDiagram
    participant User
    participant AttrController as AttributesController
    participant AttrModel as MispAttribute
    
    User->>AttrController: GET /attributes/index
    AttrController->>AttrController: _harvestParameters()
    AttrController->>AttrModel: buildFilterConditions()
    AttrModel-->>AttrController: SQL conditions
    AttrController->>AttrController: paginate()
    AttrController-->>User: Render Attributes/index.ctp
```

**Sources:** [app/Controller/AttributesController.php:90-170]()

### Validation (AttributeValidationTool)

The logic for validating attribute types and values is encapsulated in the `AttributeValidationTool`. It checks for proper formatting of IPs, hashes, and URLs.

**Sources:** [app/Lib/Tools/AttributeValidationTool.php]()

---

## Shadow Attributes (Proposals)

Shadow Attributes allow organizations to suggest modifications to events they do not own. This is managed by `ShadowAttributesController.php`.

### Proposal Acceptance Flow

Accepting a proposal transforms a `ShadowAttribute` into a real `MispAttribute` (or updates an existing one if `old_id` is set).

```mermaid
sequenceDiagram
    participant Owner as Event Owner
    participant SAController as ShadowAttributesController
    participant SAModel as ShadowAttribute
    participant AttrModel as MispAttribute
    
    Owner->>SAController: POST /shadow_attributes/accept/{id}
    SAController->>SAModel: find() proposal
    SAController->>SAController: __canModifyEvent()
    SAController->>SAModel: acceptProposal()
    SAModel->>AttrModel: Create or Update attribute
    SAModel->>SAModel: deleted = 1
    SAController-->>Owner: JSON success response
```

**Sources:** [app/Controller/ShadowAttributesController.php:39-102](), [app/Controller/ShadowAttributesController.php:105-130]()

---

## Export Formats

MISP supports a wide variety of export formats for Events and Attributes, defined in the `Event` model.

| Format | Extension | Export Class |
|--------|-----------|--------------|
| JSON | .json | JsonExport |
| CSV | .csv | CsvExport |
| STIX 2 | .json | Stix2Export |
| Snort | .rules | NidsSnortExport |
| Suricata | .rules | NidsSuricataExport |
| Yara | .yara | YaraExport |

**Sources:** [app/Model/Event.php:107-132]()

---

## Code Entity Reference

### Primary Controllers and Models

| Entity | Code Identifier | Role |
|--------|-----------------|------|
| **Event** | `Event` | Central data model [app/Model/Event.php:26]() |
| **Attribute** | `MispAttribute` | IOC data model [app/Controller/AttributesController.php:13]() |
| **Proposal** | `ShadowAttribute` | Suggestion model [app/Model/ShadowAttribute.php]() |
| **Event Controller** | `EventsController` | Handles event routing/logic [app/Controller/EventsController.php:10]() |
| **Attribute Controller** | `AttributesController` | Handles attribute routing/logic [app/Controller/AttributesController.php:11]() |

### Key Utility Methods

- `Event::createEventConditions()`: Generates the ACL-aware SQL conditions for fetching events [app/Controller/EventsController.php:76]().
- `MispAttribute::buildFilterConditions()`: Translates search filters into database queries [app/Controller/AttributesController.php:153]().
- `ShadowAttribute::acceptProposal()`: Core logic for promoting a proposal to an attribute [app/Controller/ShadowAttributesController.php:96]().

**Sources:** [app/Controller/EventsController.php](), [app/Controller/AttributesController.php](), [app/Controller/ShadowAttributesController.php]()

---

# Page: Objects and Templates

# Objects and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/ObjectReferencesController.php](app/Controller/ObjectReferencesController.php)
- [app/Controller/ObjectTemplatesController.php](app/Controller/ObjectTemplatesController.php)
- [app/Controller/ObjectsController.php](app/Controller/ObjectsController.php)
- [app/Lib/Tools/GraphvizDOTTool.php](app/Lib/Tools/GraphvizDOTTool.php)
- [app/Model/MispObject.php](app/Model/MispObject.php)
- [app/Model/ObjectReference.php](app/Model/ObjectReference.php)
- [app/Model/ObjectTemplate.php](app/Model/ObjectTemplate.php)
- [app/Model/ObjectTemplateElement.php](app/Model/ObjectTemplateElement.php)
- [app/View/Elements/Objects/object_add_attributes.ctp](app/View/Elements/Objects/object_add_attributes.ctp)
- [app/View/Elements/Objects/object_similarities.ctp](app/View/Elements/Objects/object_similarities.ctp)
- [app/View/Elements/Objects/object_value_field.ctp](app/View/Elements/Objects/object_value_field.ctp)
- [app/View/Elements/Workflows/execute_module.ctp](app/View/Elements/Workflows/execute_module.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp](app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp)
- [app/View/Elements/genericPickerElements/info_contextual.ctp](app/View/Elements/genericPickerElements/info_contextual.ctp)
- [app/View/Elements/genericPickerElements/info_extra.ctp](app/View/Elements/genericPickerElements/info_extra.ctp)
- [app/View/Elements/genericPickerElements/name.ctp](app/View/Elements/genericPickerElements/name.ctp)
- [app/View/Elements/genericPickerElements/pre_icon.ctp](app/View/Elements/genericPickerElements/pre_icon.ctp)
- [app/View/Elements/generic_picker.ctp](app/View/Elements/generic_picker.ctp)
- [app/View/Events/get_event_info_by_id.ctp](app/View/Events/get_event_info_by_id.ctp)
- [app/View/Events/resolved_misp_format.ctp](app/View/Events/resolved_misp_format.ctp)
- [app/View/Galaxies/ajax/cluster_choice.ctp](app/View/Galaxies/ajax/cluster_choice.ctp)
- [app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp](app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp)
- [app/View/Helper/FontAwesomeHelper.php](app/View/Helper/FontAwesomeHelper.php)
- [app/View/Helper/GenericPickerHelper.php](app/View/Helper/GenericPickerHelper.php)
- [app/View/ObjectReferences/ajax/add.ctp](app/View/ObjectReferences/ajax/add.ctp)
- [app/View/ObjectReferences/ajax/bulkAdd.ctp](app/View/ObjectReferences/ajax/bulkAdd.ctp)
- [app/View/ObjectReferences/ajax/delete.ctp](app/View/ObjectReferences/ajax/delete.ctp)
- [app/View/ObjectTemplateElements/ajax/view_elements.ctp](app/View/ObjectTemplateElements/ajax/view_elements.ctp)
- [app/View/ObjectTemplates/index.ctp](app/View/ObjectTemplates/index.ctp)
- [app/View/ObjectTemplates/view.ctp](app/View/ObjectTemplates/view.ctp)
- [app/View/Objects/add.ctp](app/View/Objects/add.ctp)
- [app/View/Objects/create_from_freetext.ctp](app/View/Objects/create_from_freetext.ctp)
- [app/View/Objects/get_row.ctp](app/View/Objects/get_row.ctp)
- [app/View/Objects/group_attributes_into_object.ctp](app/View/Objects/group_attributes_into_object.ctp)
- [app/View/Objects/propose_objects_from_attributes.ctp](app/View/Objects/propose_objects_from_attributes.ctp)
- [app/View/Objects/revise_object.ctp](app/View/Objects/revise_object.ctp)

</details>



MISP Objects provide a way to group related Attributes into structured entities, enabling complex threat intelligence modeling. While individual Attributes represent atomic data points, Objects allow analysts to represent higher-level concepts like a "File" (grouping MD5, SHA256, and filename) or a "User Account" (grouping username, ID, and creation date). This structure is governed by Object Templates, which serve as schema definitions.

## Object Templates and Schema Definitions

Object Templates define the structure, validation rules, and requirements for Objects. They are stored as JSON definitions in the `app/files/misp-objects/objects` directory and imported into the database for active use.

### Template Architecture

The template system is composed of two primary models:
1.  **ObjectTemplate**: The container for the schema, including versioning and global requirements.
2.  **ObjectTemplateElement**: The individual field definitions within a template.

```mermaid
classDiagram
    class ObjectTemplate {
        +string uuid
        +string name
        +int version
        +string meta-category
        +json requirements
        +bool active
        +update(user, type, force)
        +checkTemplateConformity(template, attributes)
    }
    class ObjectTemplateElement {
        +string object_relation
        +string type
        +json categories
        +bool multiple
        +string values_list
    }
    ObjectTemplate "1" --* "*" ObjectTemplateElement : hasMany
    ObjectTemplate : app/Model/ObjectTemplate.php
    ObjectTemplateElement : app/Model/ObjectTemplateElement.php
```

Sources: [app/Model/ObjectTemplate.php:8-34](), [app/Model/ObjectTemplate.php:159-190]().

### Template Conformity Checks
Before an object is saved, the `checkTemplateConformity` function validates the input data against the template's requirements. This includes:
- **Required Fields**: Ensures specific `object_relation` fields are present [app/Model/ObjectTemplate.php:163-175]().
- **RequiredOneOf**: Ensures at least one field from a specific set is present [app/Model/ObjectTemplate.php:177-187]().

## The MISP Object Model

The `MispObject` model represents the instance of a template within an Event. It acts as a bridge between the Event and a collection of Attributes.

### Data Relationships

```mermaid
erDiagram
    EVENT ||--o{ OBJECT : contains
    OBJECT ||--o{ ATTRIBUTE : contains
    OBJECT ||--o{ OBJECT_REFERENCE : initiates
    OBJECT ||--|| OBJECT_TEMPLATE : follows
    
    OBJECT {
        uuid uuid
        string name
        int template_version
        datetime first_seen
        datetime last_seen
        int distribution
    }
    
    ATTRIBUTE {
        string object_relation
        string value
        string type
    }

    OBJECT_REFERENCE {
        uuid referenced_uuid
        string relationship_type
        int referenced_type
    }
```

Sources: [app/Model/MispObject.php:31-58](), [app/Model/ObjectReference.php:18-39]().

### Object Save Lifecycle
When an object is created via `ObjectsController::add`, the following flow occurs:
1.  **Validation**: The request data is cleaned and validated against the template [app/Controller/ObjectsController.php:35-74]().
2.  **Duplication Check**: The system searches for similar objects within the event to suggest merging instead of creating a duplicate [app/Controller/ObjectsController.php:92-114]().
3.  **Persistence**: The object and its associated attributes are saved to the `objects` and `attributes` tables respectively.

## Object References

Object References (`ObjectReference`) allow for graph-like relationships between entities. A reference can point to either another Object or a standalone Attribute.

- **referenced_type**: `0` for Attribute, `1` for Object [app/Model/ObjectReference.php:56-58]().
- **relationship_type**: A string describing the link (e.g., "derived-from", "communicates-with") [app/Controller/ObjectReferencesController.php:53-56]().

### Reference Data Flow

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserReq["User wants to link Malware Object to C2 IP Attribute"]
    end

    subgraph "Code Entity Space"
        ORC["ObjectReferencesController::add"]
        ORM["ObjectReference::smartSave"]
        Table["object_references table"]
    end

    UserReq -- "POST /objectReferences/add" --> ORC
    ORC -- "Calls" --> ORM
    ORM -- "INSERT" --> Table
```

Sources: [app/Controller/ObjectReferencesController.php:18-71](), [app/Model/ObjectReference.php:155-200]().

## UI and Interaction

The UI utilizes a generic picker for template and target selection.

| Component | Purpose | File |
| :--- | :--- | :--- |
| **Object Choice** | Filter and select templates by meta-category | [app/Controller/ObjectTemplatesController.php:61-100]() |
| **Revise Object** | Pre-save review and merge conflict resolution | [app/View/Objects/revise_object.ctp:1-104]() |
| **Generic Picker** | AJAX-driven selection for objects and attributes | [app/View/Elements/generic_picker.ctp:1-160]() |

### Similarity and Merging
During the `revise_object` phase, if similar objects are detected via `findSimilarObjects`, the UI presents a merge interface [app/View/Objects/revise_object.ctp:105-130](). This allows analysts to append new attributes to an existing object rather than creating a new one.

Sources: [app/Model/MispObject.php:134-150](), [app/View/Objects/revise_object.ctp:138-146]().

## Versioning and Updates

Templates are versioned. When a new version of a template is imported via `ObjectTemplate::update`, existing objects remain linked to their original `template_version`. Analysts are notified in the UI if a newer template version is available, providing an upgrade path that maps old attributes to the new schema [app/View/Objects/add.ctp:21-26]().

Sources: [app/Model/ObjectTemplate.php:54-96](), [app/Controller/ObjectTemplatesController.php:191-199]().

---

# Page: Galaxies and Threat Intelligence

# Galaxies and Threat Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/GalaxiesController.php](app/Controller/GalaxiesController.php)
- [app/Controller/GalaxyClusterRelationsController.php](app/Controller/GalaxyClusterRelationsController.php)
- [app/Controller/GalaxyClustersController.php](app/Controller/GalaxyClustersController.php)
- [app/Controller/GalaxyElementsController.php](app/Controller/GalaxyElementsController.php)
- [app/Lib/Tools/ClusterRelationsGraphTool.php](app/Lib/Tools/ClusterRelationsGraphTool.php)
- [app/Lib/Tools/ClusterRelationsTreeTool.php](app/Lib/Tools/ClusterRelationsTreeTool.php)
- [app/Model/Galaxy.php](app/Model/Galaxy.php)
- [app/Model/GalaxyCluster.php](app/Model/GalaxyCluster.php)
- [app/Model/GalaxyClusterRelation.php](app/Model/GalaxyClusterRelation.php)
- [app/Model/GalaxyClusterRelationTag.php](app/Model/GalaxyClusterRelationTag.php)
- [app/Model/GalaxyElement.php](app/Model/GalaxyElement.php)
- [app/View/Elements/GalaxyClusters/relations_graph.ctp](app/View/Elements/GalaxyClusters/relations_graph.ctp)
- [app/View/Elements/GalaxyClusters/view_relation_tree.ctp](app/View/Elements/GalaxyClusters/view_relation_tree.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp](app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/galaxy_element_value.ctp](app/View/Elements/genericElements/IndexTable/Fields/galaxy_element_value.ctp)
- [app/View/Galaxies/fork_tree.ctp](app/View/Galaxies/fork_tree.ctp)
- [app/View/Galaxies/index.ctp](app/View/Galaxies/index.ctp)
- [app/View/Galaxies/relations_graph.ctp](app/View/Galaxies/relations_graph.ctp)
- [app/View/Galaxies/view.ctp](app/View/Galaxies/view.ctp)
- [app/View/GalaxyClusterRelations/add.ctp](app/View/GalaxyClusterRelations/add.ctp)
- [app/View/GalaxyClusterRelations/index.ctp](app/View/GalaxyClusterRelations/index.ctp)
- [app/View/GalaxyClusters/ajax/index.ctp](app/View/GalaxyClusters/ajax/index.ctp)
- [app/View/GalaxyClusters/update_cluster.ctp](app/View/GalaxyClusters/update_cluster.ctp)
- [app/View/GalaxyClusters/view.ctp](app/View/GalaxyClusters/view.ctp)
- [app/View/GalaxyClusters/view_relations.ctp](app/View/GalaxyClusters/view_relations.ctp)
- [app/View/GalaxyElements/ajax/delete.ctp](app/View/GalaxyElements/ajax/delete.ctp)
- [app/View/GalaxyElements/ajax/flattenJson.ctp](app/View/GalaxyElements/ajax/flattenJson.ctp)
- [app/View/GalaxyElements/ajax/index.ctp](app/View/GalaxyElements/ajax/index.ctp)

</details>



## Overview

Galaxies provide a structured approach to threat intelligence classification in MISP. A **Galaxy** represents a knowledge domain or taxonomy (e.g., threat actors, malware families, attack techniques), while **GalaxyClusters** are the individual entities within that domain (e.g., APT28, WannaCry, Spear Phishing). Clusters are attached to MISP events and attributes through tags, enabling contextual enrichment and correlation.

This page documents the galaxy data model, cluster lifecycle, distribution controls, relationships, and synchronization mechanisms. For information about tagging mechanics, see [Tags and Taxonomies](2.5). For data sharing between instances, see [Server Synchronization](4.1).

---

## Data Model and Relationships

The galaxy system consists of five core entities that form a knowledge graph structure:

### Entity Relationship Diagram

```mermaid
erDiagram
    GALAXY ||--o{ GALAXY_CLUSTER : contains
    GALAXY }o--|| ORGANISATION : "owned by (org_id)"
    GALAXY }o--|| ORGANISATION : "created by (orgc_id)"
    
    GALAXY_CLUSTER ||--o{ GALAXY_ELEMENT : "has metadata"
    GALAXY_CLUSTER ||--o{ GALAXY_CLUSTER_RELATION : "source of"
    GALAXY_CLUSTER ||--o{ GALAXY_CLUSTER_RELATION : "target of"
    GALAXY_CLUSTER }o--|| TAG : "generates tag"
    GALAXY_CLUSTER }o--o| SHARING_GROUP : "distributed via"
    GALAXY_CLUSTER }o--|| ORGANISATION : "owned by (org_id)"
    GALAXY_CLUSTER }o--|| ORGANISATION : "created by (orgc_id)"
    GALAXY_CLUSTER }o--o| GALAXY_CLUSTER : "extends (forking)"
    
    GALAXY_CLUSTER_RELATION ||--o{ GALAXY_CLUSTER_RELATION_TAG : "annotated by"
    GALAXY_CLUSTER_RELATION }o--o| SHARING_GROUP : "distributed via"
    
    GALAXY_CLUSTER_RELATION_TAG }o--|| TAG : references
    
    GALAXY {
        int id PK
        string uuid UK
        string type
        string name
        string namespace
        int version
        string description
        boolean default
        boolean enabled
        boolean local_only
        int distribution
        int org_id FK
        int orgc_id FK
        json kill_chain_order
    }
    
    GALAXY_CLUSTER {
        int id PK
        string uuid UK
        int galaxy_id FK
        string type
        string value
        string tag_name
        string description
        string source
        json authors
        int version
        int distribution
        int sharing_group_id FK
        boolean published
        boolean default
        boolean locked
        boolean deleted
        int org_id FK
        int orgc_id FK
        string collection_uuid
        string extends_uuid
        int extends_version
    }
```

**Sources:** [app/Model/Galaxy.php:23-36](), [app/Model/GalaxyCluster.php:59-97](), [app/Model/GalaxyClusterRelation.php:49-66]()

### Galaxy Model

The `Galaxy` model represents a threat intelligence taxonomy or knowledge domain. Each galaxy has a `type` field that serves as its primary identifier (e.g., `mitre-attack-pattern`, `threat-actor`, `tool`). The `namespace` groups related galaxies (e.g., `mitre-attack`, `misp`). Galaxies can define a `kill_chain_order` (stored as JSON) for structured display in matrices.

Key fields:
- `default`: True for galaxies from the misp-galaxy repository. [app/Model/Galaxy.php:106-108]()
- `enabled`: Controls visibility in the UI. [app/Controller/GalaxiesController.php:112-117]()
- `local_only`: Prevents attachment in distributed contexts. [app/View/Galaxies/index.ctp:119-124]()
- `distribution`: Controls visibility (0-4). [app/Model/Galaxy.php:62]()

**Sources:** [app/Model/Galaxy.php:8-56](), [app/Model/Galaxy.php:120-140]()

### GalaxyCluster Model

The `GalaxyCluster` model represents individual entities within a galaxy. Each cluster automatically generates a `tag_name` in the format `misp-galaxy:{type}="{uuid}"` that is used to attach the cluster to events and attributes.

```mermaid
graph LR
    GC["GalaxyCluster<br/>APT28"]
    T["Tag<br/>misp-galaxy:threat-actor=\"abc-123\""]
    E["Event"]
    A["Attribute"]
    
    GC -->|"generates"| T
    T -->|"EventTag"| E
    T -->|"AttributeTag"| A
```

Key fields:
- `value`: Human-readable name (e.g., "APT28", "Fancy Bear"). [app/Model/GalaxyCluster.php:31-35]()
- `description`: Detailed information (supports Markdown). [app/Model/GalaxyCluster.php:113-115]()
- `authors`: JSON array of authors. [app/Model/GalaxyCluster.php:125-129]()
- `default`: True for clusters from misp-galaxy. [app/Model/GalaxyCluster.php:556]()
- `published`: Required for visibility to other users/instances. [app/Model/GalaxyCluster.php:52-56]()

**Sources:** [app/Model/GalaxyCluster.php:12-57](), [app/Model/GalaxyCluster.php:133-162]()

---

## Default vs Custom Clusters

### Default Clusters

Default clusters originate from the [misp-galaxy](https://github.com/MISP/misp-galaxy) repository. The update process is triggered via `GalaxiesController::update()`.

```mermaid
sequenceDiagram
    participant Admin
    participant GalaxiesController
    participant Galaxy
    participant FileSystem
    
    Admin->>GalaxiesController: POST /galaxies/update
    GalaxiesController->>Galaxy: update(force)
    Galaxy->>FileSystem: app/files/misp-galaxy/galaxies/*.json
    Galaxy->>Galaxy: __load_galaxies()
    Note over Galaxy: Create/update Galaxy records
    
    Galaxy->>FileSystem: app/files/misp-galaxy/clusters/*.json
    loop For each cluster package
        Galaxy->>Galaxy: __update_prepare_template()
    end
```

**Sources:** [app/Controller/GalaxiesController.php:44-62](), [app/Model/Galaxy.php:147-179](), [app/Model/Galaxy.php:181-189]()

### Custom Clusters

Users with `perm_galaxy_editor` can create custom clusters. Custom clusters are initialized with `default = false` and `published = false`.

**Sources:** [app/Controller/GalaxiesController.php:112-143](), [app/Model/GalaxyCluster.php:119-121]()

### Forking (Extending) Clusters

Users can fork existing clusters to create variants. The system tracks the lineage using `extended_from` and `extended_by` fields.

**Sources:** [app/View/GalaxyClusters/view.ctp:7-41](), [app/View/GalaxyClusters/view.ctp:108-113]()

---

## Cluster Relationships

`GalaxyClusterRelation` defines directed relationships between clusters, such as a Threat Actor "using" a specific Malware.

### Relationship Model

```mermaid
graph LR
    Source["Source Cluster"]
    Target["Target Cluster"]
    
    Source -->|"GalaxyClusterRelation"| Target
    Source -->|"referenced_galaxy_cluster_type"| RelationType["e.g. 'uses'"]
```

**Sources:** [app/Model/GalaxyClusterRelation.php:9-66](), [app/Model/GalaxyClusterRelation.php:163-177]()

### Relationship Access Control

Relationships have independent ACL logic from the clusters they link. The `buildConditions` function determines visibility based on the user's role and sharing group memberships.

```php
// app/Model/GalaxyClusterRelation.php:81-112
public function buildConditions($user, $clusterConditions = true)
{
    // ... ACL logic for relations ...
}
```

**Sources:** [app/Model/GalaxyClusterRelation.php:81-112]()

---

## UI and Visualization

### Galaxy Matrix View

For galaxies that define a `kill_chain_order`, MISP provides a matrix view (e.g., for MITRE ATT&CK).

**Sources:** [app/View/GalaxyClusters/view.ctp:127-129](), [app/Controller/GalaxyClustersController.php:15-36]()

### Relationship Graph

MISP uses D3.js to render a force-directed graph of cluster relationships.

```mermaid
graph TD
    Controller["GalaxiesController::relationsGraph"]
    View["View/Elements/GalaxyClusters/relations_graph.ctp"]
    JS["d3.layout.force()"]
    
    Controller --> View
    View --> JS
```

**Sources:** [app/View/Elements/GalaxyClusters/relations_graph.ctp:84-104](), [app/View/Elements/GalaxyClusters/relations_graph.ctp:171-207]()

### Cluster Activity (Sparklines)

The cluster index view includes sparklines showing the activity of the associated tag over time.

**Sources:** [app/Controller/GalaxyClustersController.php:149-160](), [app/View/GalaxyClusters/ajax/index.ctp:126-132]()

---

## Synchronization

### Cluster Capture

When a cluster is pushed from a remote instance, it is processed via `captureCluster`. The system preserves the original creator organization (`orgc_id`) and assigns a local `org_id` based on the synchronization server.

**Sources:** [app/Model/GalaxyCluster.php:142-151](), [app/Model/GalaxyCluster.php:164-175]()

### Distribution Logic

Distribution levels (0-4) control how clusters propagate during synchronization.

| Level | Name | Description |
|---|---|---|
| 0 | Your organisation only | No synchronization |
| 1 | This community only | Sync to local community |
| 2 | Connected communities | Sync to immediate neighbors |
| 3 | All communities | Sync to all instances |
| 4 | Sharing group | Sync only to group members |

**Sources:** [app/Model/GalaxyCluster.php:47-51](), [app/Model/GalaxyClusterRelation.php:42-46]()

---

# Page: Sightings

# Sightings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/Component/RestResponseComponent.php](app/Controller/Component/RestResponseComponent.php)
- [app/Controller/DecayingModelController.php](app/Controller/DecayingModelController.php)
- [app/Controller/DecayingModelMappingController.php](app/Controller/DecayingModelMappingController.php)
- [app/Controller/SightingsController.php](app/Controller/SightingsController.php)
- [app/Model/DecayingModel.php](app/Model/DecayingModel.php)
- [app/Model/DecayingModelMapping.php](app/Model/DecayingModelMapping.php)
- [app/Model/DecayingModelsFormulas/Base.php](app/Model/DecayingModelsFormulas/Base.php)
- [app/Model/DecayingModelsFormulas/Polynomial.php](app/Model/DecayingModelsFormulas/Polynomial.php)
- [app/Model/DecayingModelsFormulas/PolynomialExtended.php](app/Model/DecayingModelsFormulas/PolynomialExtended.php)
- [app/Model/Sighting.php](app/Model/Sighting.php)
- [app/View/DecayingModel/add.ctp](app/View/DecayingModel/add.ctp)
- [app/View/DecayingModel/decaying_tool.ctp](app/View/DecayingModel/decaying_tool.ctp)
- [app/View/DecayingModel/decaying_tool_basescore.ctp](app/View/DecayingModel/decaying_tool_basescore.ctp)
- [app/View/DecayingModel/decaying_tool_rest_search.ctp](app/View/DecayingModel/decaying_tool_rest_search.ctp)
- [app/View/DecayingModel/decaying_tool_simulation.ctp](app/View/DecayingModel/decaying_tool_simulation.ctp)
- [app/View/DecayingModel/index.ctp](app/View/DecayingModel/index.ctp)
- [app/View/DecayingModel/view.ctp](app/View/DecayingModel/view.ctp)
- [app/View/DecayingModelMapping/link_attribute_type_to_model.ctp](app/View/DecayingModelMapping/link_attribute_type_to_model.ctp)
- [app/View/Elements/DecayingModels/View/attribute_decay_score.ctp](app/View/Elements/DecayingModels/View/attribute_decay_score.ctp)
- [app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp](app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp)
- [app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp](app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp)
- [app/View/Elements/Events/View/eventSightingValue.ctp](app/View/Elements/Events/View/eventSightingValue.ctp)
- [app/View/Elements/Events/View/sighting_field.ctp](app/View/Elements/Events/View/sighting_field.ctp)
- [app/View/Elements/Events/View/value_field.ctp](app/View/Elements/Events/View/value_field.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/sightings.ctp](app/View/Elements/genericElements/IndexTable/Fields/sightings.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/sightingsActivity.ctp](app/View/Elements/genericElements/IndexTable/Fields/sightingsActivity.ctp)
- [app/View/Elements/sparkline_new.ctp](app/View/Elements/sparkline_new.ctp)
- [app/View/Sightings/ajax/view_sightings.ctp](app/View/Sightings/ajax/view_sightings.ctp)
- [app/webroot/css/decayingTool.css](app/webroot/css/decayingTool.css)
- [app/webroot/css/sightingstyle.css](app/webroot/css/sightingstyle.css)
- [app/webroot/doc/openapi.yaml](app/webroot/doc/openapi.yaml)
- [app/webroot/img/MISP.png](app/webroot/img/MISP.png)
- [app/webroot/js/d3.custom.js](app/webroot/js/d3.custom.js)
- [app/webroot/js/decayingModelSimulation.js](app/webroot/js/decayingModelSimulation.js)
- [app/webroot/js/decayingTool.js](app/webroot/js/decayingTool.js)
- [app/webroot/js/decayingToolBasescore.js](app/webroot/js/decayingToolBasescore.js)
- [docs/API_Doc.md](docs/API_Doc.md)

</details>



Sightings are observations of attributes (IOCs) that provide temporal context and credibility to threat intelligence data. When a user encounters an attribute value in their environment (e.g., detecting an IP address in network logs), they can record a sighting to indicate when and where the attribute was observed. This system enables the community to track the prevalence and lifetime of indicators.

For information about attributes themselves, see [Events and Attributes](#2.1). For tagging attributes, see [Tags and Taxonomies](#2.5).

---

## Overview

The Sighting model enables three types of observations:

1. **Sighting** (type 0): Positive confirmation that an attribute was observed.
2. **False-positive** (type 1): Indication that an attribute is incorrectly flagged.
3. **Expiration** (type 2): Mark an attribute as no longer relevant.

Sightings are immutable once created and can only be deleted by authorized users. Each sighting records the organization reporting it, the timestamp, an optional source identifier, and links to both the attribute and event.

**Sources:** [app/Model/Sighting.php:60-64](), [app/Model/Sighting.php:1-13]()

---

## Data Model

### Entity Relationships

```mermaid
erDiagram
    SIGHTING ||--|| ATTRIBUTE : observes
    SIGHTING ||--|| EVENT : "belongs to"
    SIGHTING }o--|| ORGANISATION : "reported by"
    
    SIGHTING {
        int id PK
        string uuid UK
        int attribute_id FK
        int event_id FK
        int org_id FK
        int type
        timestamp date_sighting
        string source
    }
    
    ATTRIBUTE {
        int id PK
        string uuid UK
        int event_id FK
        string value1
        string value2
        string type
    }
    
    EVENT {
        int id PK
        string uuid UK
        int org_id FK
        int orgc_id FK
    }
    
    ORGANISATION {
        int id PK
        string uuid UK
        string name
    }
```

**Data Model: Sighting entity relationships and key fields**

A sighting always references exactly one attribute and one event. The `org_id` indicates which organization reported the sighting. The `type` field determines whether this is a sighting (0), false-positive (1), or expiration (2). The `source` field is optional and can identify the specific system or sensor that observed the attribute.

**Sources:** [app/Model/Sighting.php:35-58](), [app/Model/Sighting.php:60-64]()

### Key Validation Rules

From [app/Model/Sighting.php:35-45]():
- `event_id`, `attribute_id`, `org_id` must be numeric.
- `uuid` must be valid UUID format.
- `type` must be 0, 1, or 2.
- `date_sighting` defaults to current timestamp if not provided [app/Model/Sighting.php:74-76]().
- UUIDs are automatically generated and converted to lowercase [app/Model/Sighting.php:77-81]().

**Sources:** [app/Model/Sighting.php:35-45](), [app/Model/Sighting.php:72-93]()

---

## Sighting Types

### Type Definitions

| Type | Name | Constant | Purpose |
|------|------|----------|---------|
| 0 | Sighting | `TYPE[0]` | Positive observation of the attribute |
| 1 | False-positive | `TYPE[1]` | Indication the attribute is incorrectly flagged |
| 2 | Expiration | `TYPE[2]` | Mark the attribute as expired/obsolete |

**Sources:** [app/Model/Sighting.php:60-64]()

### Special Behavior for Expiration Type

When adding a sighting of type 2 (expiration), the system automatically removes any existing expiration sightings from the same organization for that attribute. This ensures only one active expiration marker exists per organization.

```mermaid
sequenceDiagram
    participant User
    participant SightingsController
    participant Sighting as "Sighting Model"
    participant DB as "Database"
    
    User->>SightingsController: POST /sightings/add (type=2)
    SightingsController->>Sighting: saveSightings()
    
    alt Type is Expiration (2)
        Sighting->>DB: deleteAll(org_id, type=2, attribute_id)
        Note over Sighting,DB: Remove existing expirations<br/>from this org
    end
    
    Sighting->>DB: save(new sighting)
    DB-->>Sighting: sighting saved
    Sighting-->>SightingsController: sightingsAdded count
    SightingsController-->>User: JSON response
```

**Diagram: Expiration sighting special handling**

**Sources:** [app/Model/Sighting.php:855-862](), [app/Controller/SightingsController.php:19-120]()

---

## Access Control Policies

Sighting visibility is controlled by the `Plugin.Sightings_policy` configuration setting. Different policies determine which users can view sightings on attributes and events they can access.

### Policy Types

```mermaid
graph TB
    subgraph "Sighting Access Control Flow"
        Request["User Request for Sighting"]
        CheckRole["Check Role<br/>(perm_site_admin?)"]
        SiteAdmin["Site Admin"]
        GetPolicy["sightingsPolicy()"]
        
        Policy0["SIGHTING_POLICY_EVENT_OWNER<br/>(0)<br/>Only sightings from user's org"]
        Policy1["SIGHTING_POLICY_SIGHTING_REPORTER<br/>(1)<br/>Only if user's org reported sighting"]
        Policy2["SIGHTING_POLICY_EVERYONE<br/>(2)<br/>All sightings visible"]
        Policy3["SIGHTING_POLICY_HOST_ORG<br/>(3)<br/>User's org + host org sightings"]
        
        FilterSightings["filterSightingsByAttributeACL()"]
        ReturnData["Return Filtered Sightings"]
    end
    
    Request-->CheckRole
    CheckRole-->|Yes|SiteAdmin
    CheckRole-->|No|GetPolicy
    SiteAdmin-->ReturnData
    
    GetPolicy-->Policy0
    GetPolicy-->Policy1
    GetPolicy-->Policy2
    GetPolicy-->Policy3
    
    Policy0-->FilterSightings
    Policy1-->FilterSightings
    Policy2-->FilterSightings
    Policy3-->FilterSightings
    
    FilterSightings-->ReturnData
```

**Diagram: Sighting access control policy flow**

**Sources:** [app/Model/Sighting.php:18-21](), [app/Model/Sighting.php:396-433](), [app/Model/Sighting.php:998-1028]()

### Policy Implementations

| Policy | Value | Behavior | Use Case |
|--------|-------|----------|----------|
| `SIGHTING_POLICY_EVENT_OWNER` | 0 | Only sightings from user's organization visible | Restrictive sharing |
| `SIGHTING_POLICY_SIGHTING_REPORTER` | 1 | Only visible if user's org has reported sightings on the event | Collaborative verification |
| `SIGHTING_POLICY_EVERYONE` | 2 | All sightings visible | Open sharing |
| `SIGHTING_POLICY_HOST_ORG` | 3 | Sightings from user's org + host org visible | Moderate sharing |

The policy check is implemented in `createConditionsByAttributes()` and `filterSightingsByAttributeACL()` which build database query conditions based on the active policy.

**Sources:** [app/Model/Sighting.php:440-483](), [app/Model/Sighting.php:1001-1028]()

### Anonymization

The `Plugin.Sightings_anonymise` setting controls whether organization information is hidden from sightings. When enabled, `org_id` and `Organisation` data are removed from sightings unless they belong to the requesting user's organization. The `Plugin.Sightings_anonymise_as` setting can specify a substitute organization to show instead.

**Sources:** [app/Model/Sighting.php:668-697]()

---

## API Operations

### Adding Sightings

```mermaid
graph LR
    subgraph "Add Sighting API Flow"
        Client["API Client"]
        
        Endpoint1["POST /sightings/add<br/>(by value)"]
        Endpoint2["POST /sightings/add/{id}<br/>(by attribute ID/UUID)"]
        Endpoint3["POST /sightings/add/stix<br/>(STIX format)"]
        
        Controller["SightingsController::add()"]
        SaveMethod["Sighting::saveSightings()"]
        
        FetchAttrs["Attribute::fetchAttributesSimple()"]
        CreateSightings["Create sighting records"]
        Publish["publishSightingsRouter()<br/>(if enabled)"]
        ZMQ["ZMQ/Kafka publish"]
    end
    
    Client-->Endpoint1
    Client-->Endpoint2
    Client-->Endpoint3
    
    Endpoint1-->Controller
    Endpoint2-->Controller
    Endpoint3-->Controller
    
    Controller-->SaveMethod
    SaveMethod-->FetchAttrs
    FetchAttrs-->CreateSightings
    CreateSightings-->Publish
    CreateSightings-->ZMQ
```

**Diagram: Sighting addition API endpoints and flow**

**Sources:** [app/Controller/SightingsController.php:19-120](), [app/Model/Sighting.php:795-886]()

### Request Parameters

From the REST API specification [app/Controller/Component/RestResponseComponent.php:257-262]():

**Mandatory (one of):**
- `values`: Array of attribute values to sight.
- `id`: Attribute ID or UUID to sight.

**Optional:**
- `type`: Sighting type (0, 1, or 2).
- `source`: Source identifier (e.g., "honeypot_1").
- `timestamp`: Unix timestamp or ISO 8601 datetime.
- `date` + `time`: Separate date and time fields.
- `filters`: Additional search filters for attribute matching.

### Bulk Operations

The `bulkSaveSightings()` method handles synchronization scenarios where multiple sightings arrive from remote MISP instances:

```mermaid
sequenceDiagram
    participant Remote as "Remote MISP"
    participant API as "/sightings/bulkSaveSightings"
    participant Sighting as "Sighting Model"
    participant Cache as "Existing Sighting Cache"
    participant OrgCache as "Organisation Cache"
    
    Remote->>API: POST sightings array
    API->>Sighting: bulkSaveSightings()
    
    Sighting->>Cache: existing() - Check UUIDs
    Cache-->>Sighting: existing UUIDs
    
    Sighting->>OrgCache: existingOrganisations()
    OrgCache-->>Sighting: org UUID to ID map
    
    loop For each sighting
        alt UUID exists
            Sighting->>Sighting: Skip (immutable)
        else New sighting
            Sighting->>Sighting: Map org UUID to org_id
            Sighting->>Sighting: Add to batch
        end
    end
    
    Sighting->>Sighting: captureSightings()
    Sighting-->>API: Count of saved sightings
```

**Diagram: Bulk sighting save operation for synchronization**

**Sources:** [app/Model/Sighting.php:149-204](), [app/Controller/SightingsController.php:334-354]()

---

## Decaying Models and Indicator Scoring

MISP implements a **Decaying Model** system that works in conjunction with Sightings to score the relevance of an indicator over time.

### Interaction with Sightings
The current score of an indicator is calculated based on its last sighting. The `DecayingModelBase::computeCurrentScore` method uses the timestamp of the last sighting to determine the start point for the decay formula. If no sighting exists, it falls back to the attribute's `last_seen` or `timestamp`.

**Sources:** [app/Model/DecayingModelsFormulas/Base.php:133-156]()

### Base Score Configuration
Base scores can be adjusted based on taxonomies. The `DecayingModelController::decayingToolBasescore` provides a UI to map taxonomy weights to base score calculations.

**Sources:** [app/View/DecayingModel/decaying_tool_basescore.ctp:1-30](), [app/Model/DecayingModelsFormulas/Base.php:102-130]()

### Simulation Tool
Analysts can use the `decaying_tool_simulation.ctp` to visualize how specific attributes decay based on their sightings history within a given model profile.

```mermaid
graph TD
    subgraph "Decaying Simulation Engine"
        Model["DecayingModel::fetchModel()"]
        Attr["Attribute with Sightings"]
        Formula["DecayingModelBase::computeCurrentScore()"]
        UI["DecayingModelController::view() / Simulation UI"]
    end
    Model --> Formula
    Attr --> Formula
    Formula --> UI
```

**Sources:** [app/View/DecayingModel/decaying_tool_simulation.ctp:1-98](), [app/Controller/DecayingModelController.php:85-98]()

---

## Statistics and Visualization

### Statistics Generation

The sighting system generates statistical summaries and time-series data for visualization. Statistics are computed at both attribute and event levels.

```mermaid
graph TB
    subgraph "Statistics Generation Pipeline"
        Input["Attributes or Events"]
        
        CreateCond["createConditionsByAttributes()<br/>Build ACL conditions"]
        FetchGrouped["fetchGroupedSightings()<br/>GROUP BY org_id, attribute_id, type, date"]
        
        VirtualFields["Virtual Fields:<br/>date, sighting_count, last_timestamp"]
        
        GenStats["generateStatistics()"]
        
        SightingsData["Sightings Data:<br/>- Count by type<br/>- Count by org<br/>- Last seen timestamp"]
        
        SparklineData["Sparkline CSV:<br/>Date,Sighting,False-positive"]
        
        GenSparkline["generateSparkline()"]
    end
    
    Input-->CreateCond
    CreateCond-->FetchGrouped
    FetchGrouped-->VirtualFields
    VirtualFields-->GenStats
    
    GenStats-->SightingsData
    GenStats-->SparklineData
    SparklineData-->GenSparkline
```

**Diagram: Statistics and sparkline generation process**

**Sources:** [app/Model/Sighting.php:379-388](), [app/Model/Sighting.php:491-519](), [app/Model/Sighting.php:526-549](), [app/Model/Sighting.php:589-625]()

### Virtual Fields for Aggregation

When fetching grouped sightings, the model uses virtual fields for efficient database aggregation:
- `date`: SQL date extraction using `dateVirtualColumn()`.
- `sighting_count`: `COUNT(id)`.
- `last_timestamp`: `MAX(date_sighting)`.

**Sources:** [app/Model/Sighting.php:533-546]()

---

## Synchronization and Publishing

### Real-time Integration
After each sighting save or delete operation, the system publishes to ZMQ and Kafka for real-time integration with external systems. It also triggers the internal workflow engine.

From [app/Model/Sighting.php:95-140]():
- `afterSave()`: Publishes to ZMQ/Kafka with action "add" and executes the `sighting-after-save` trigger.
- `beforeDelete()`: Publishes deletion to ZMQ/Kafka with action "delete".

**Sources:** [app/Model/Sighting.php:95-140]()

### Push/Pull Operations
The `fetchUuidsForEventToPush()` method retrieves sighting UUIDs in batches of 250,000 for efficient push operations. 

**Sources:** [app/Model/Sighting.php:705-733]()

---

## Code Architecture Summary

### Key Classes and Methods

**Sighting Model** (`app/Model/Sighting.php`):
- `saveSightings()` - Main entry point for creating sightings [795-886]().
- `captureSightings()` - Bulk save with deduplication [149-204]().
- `getSightings()` - Fetch with ACL checks [216-293]().
- `listSightings()` - List for UI display [953-1041]().
- `attachToEvent()` - Retrieve sightings for event export [743-793]().

**DecayingModel** (`app/Model/DecayingModel.php`):
- `fetchModel()` - Load decay parameters and formula [app/Model/DecayingModel.php:170-200]().
- `update()` - Refresh default models from JSON files [app/Model/DecayingModel.php:164-180]().

**SightingsController** (`app/Controller/SightingsController.php`):
- `add()` - HTTP endpoint for adding sightings [19-120]().
- `view()` - HTTP endpoint for viewing single sighting [122-137]().
- `bulkSaveSightings()` - Synchronization endpoint [334-354]().

**Sources:** [app/Model/Sighting.php:1-1200](), [app/Controller/SightingsController.php:1-378](), [app/Model/DecayingModel.php:1-180]()

---

# Page: Tags and Taxonomies

# Tags and Taxonomies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/AppController.php](app/Controller/AppController.php)
- [app/Controller/TagCollectionsController.php](app/Controller/TagCollectionsController.php)
- [app/Controller/TagsController.php](app/Controller/TagsController.php)
- [app/Controller/TaxonomiesController.php](app/Controller/TaxonomiesController.php)
- [app/Model/AttributeTag.php](app/Model/AttributeTag.php)
- [app/Model/EventTag.php](app/Model/EventTag.php)
- [app/Model/Tag.php](app/Model/Tag.php)
- [app/Model/TagCollection.php](app/Model/TagCollection.php)
- [app/Model/Taxonomy.php](app/Model/Taxonomy.php)
- [app/Model/TaxonomyEntry.php](app/Model/TaxonomyEntry.php)
- [app/Model/TaxonomyPredicate.php](app/Model/TaxonomyPredicate.php)
- [app/View/Elements/Events/eventIndexTable.ctp](app/View/Elements/Events/eventIndexTable.ctp)
- [app/View/Elements/TagCollections/index_row.ctp](app/View/Elements/TagCollections/index_row.ctp)
- [app/View/Elements/ajaxTagCollectionTags.ctp](app/View/Elements/ajaxTagCollectionTags.ctp)
- [app/View/Elements/ajaxTags.ctp](app/View/Elements/ajaxTags.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/action_toggle.ctp](app/View/Elements/genericElements/IndexTable/Fields/action_toggle.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/toggle.ctp](app/View/Elements/genericElements/IndexTable/Fields/toggle.ctp)
- [app/View/Elements/generic_table.ctp](app/View/Elements/generic_table.ctp)
- [app/View/Elements/generic_table_row.ctp](app/View/Elements/generic_table_row.ctp)
- [app/View/TagCollections/add.ctp](app/View/TagCollections/add.ctp)
- [app/View/TagCollections/get_row.ctp](app/View/TagCollections/get_row.ctp)
- [app/View/TagCollections/index.ctp](app/View/TagCollections/index.ctp)
- [app/View/Tags/add.ctp](app/View/Tags/add.ctp)
- [app/View/Tags/index.ctp](app/View/Tags/index.ctp)
- [app/View/Taxonomies/index.ctp](app/View/Taxonomies/index.ctp)
- [app/View/Taxonomies/view.ctp](app/View/Taxonomies/view.ctp)

</details>



Tags and Taxonomies in MISP provide a flexible classification system for categorizing and organizing threat intelligence data. This page describes how tags work, how they relate to taxonomies, and how to use them effectively in your threat intelligence workflows.

## 1. Overview

Tags are labels that can be applied to events, attributes, event reports, and other entities in MISP. Taxonomies are organized, standardized vocabularies that generate consistent tags with predefined structures. Together, they create a powerful system for classification, filtering, and information sharing.

```mermaid
flowchart TD
    subgraph "Tags System"
        [Tag] --> [EventTag]
        [Tag] --> [AttributeTag]
        [Tag] --> [EventReportTag]
        [Tag] --> [FavouriteTag]
    end
    
    subgraph "Taxonomy System"
        [Taxonomy] --> [TaxonomyPredicate]
        [TaxonomyPredicate] --> [TaxonomyEntry]
    end
    
    [Taxonomy] -- "generates" --> [Tag]
    
    subgraph "Tagged Entities"
        [Event]
        [MispAttribute]
        [EventReport]
    end
    
    [EventTag] -- "belongsTo" --> [Event]
    [AttributeTag] -- "belongsTo" --> [MispAttribute]
```

Sources: [app/Model/Tag.php:55-87](), [app/Model/Taxonomy.php:30-34](), [app/Model/AttributeTag.php:27-35](), [app/Model/EventTag.php:23-26]()

## 2. Tags

### 2.1 Tag Properties

Tags in MISP have the following key properties defined in the `Tag` model:

| Property | Description |
|----------|-------------|
| `name` | The tag name (e.g., `tlp:red`). Length is capped at 255 chars. |
| `colour` | Hexadecimal RGB color code (e.g., `#FFFFFF`). |
| `exportable` | Boolean; whether the tag is included when exporting events. |
| `hide_tag` | Boolean; whether the tag is hidden from the UI. |
| `local_only` | Boolean; whether the tag is only kept locally (not synchronized). |
| `org_id` | Restricted to a specific organization (0 = unrestricted). |
| `user_id` | Restricted to a specific user (0 = unrestricted). |
| `is_galaxy` | Flag identifying if the tag belongs to a Galaxy Cluster. |

Sources: [app/Model/Tag.php:30-53](), [app/Model/Tag.php:96-120](), [app/Controller/TagsController.php:165-181]()

### 2.2 Global vs. Local Tags

MISP supports both global and local tags. This is enforced during synchronization and attachment:
- **Global tags**: Synchronized between instances.
- **Local tags**: Remain on the original instance. The `EventTag` and `AttributeTag` models store a `local` flag to distinguish these associations.

Sources: [app/Model/EventTag.php:127-128](), [app/Model/AttributeTag.php:186-187](), [app/View/Elements/ajaxTags.ctp:47-57]()

### 2.3 Tag Management

The `TagsController` handles CRUD operations for tags.
- **Adding Tags**: The `add()` action allows manual creation. For REST requests, it returns an existing tag if the name matches to avoid duplicates.
- **Statistics**: The `index()` action calculates usage counts via `AttributeTag::countForTags()` and `EventTag::countForTags()`.
- **Favorites**: Users can bookmark tags, managed via the `FavouriteTag` model.

Sources: [app/Controller/TagsController.php:135-160](), [app/Controller/TagsController.php:98-106](), [app/Model/Tag.php:61-63]()

## 3. Taxonomies

### 3.1 Taxonomy Structure

Taxonomies are hierarchical vocabularies stored across three models:
1.  **Taxonomy**: The top-level namespace (e.g., `tlp`).
2.  **TaxonomyPredicate**: The specific category within a namespace (e.g., `tlp:amber`).
3.  **TaxonomyEntry**: Specific values under a predicate, often used for machine-tagging (e.g., `namespace:predicate="value"`).

Sources: [app/Model/Taxonomy.php:30-34](), [app/Model/TaxonomyPredicate.php:1-10](), [app/Model/TaxonomyEntry.php:1-10]()

### 3.2 Managing Taxonomies

Taxonomies are typically imported from JSON files located in `app/files/taxonomies/`.
- **Update Logic**: The `Taxonomy::update()` function reads `machinetag.json` files and performs a deep save of predicates and entries.
- **Enabling**: Taxonomies must be enabled to be used for tagging. This is toggled via `TaxonomiesController::enable()` and `TaxonomiesController::disable()`.

Sources: [app/Model/Taxonomy.php:38-97](), [app/Model/Taxonomy.php:146-184](), [app/Controller/TaxonomiesController.php:18-23]()

## 4. Tag Creation and Usage

### 4.1 Attaching Tags to Entities

The attachment logic is encapsulated in the `EventTag` and `AttributeTag` models.

```mermaid
sequenceDiagram
    participant C as TagsController
    participant ET as EventTag Model
    participant T as Tag Model
    
    C->>T: lookupTagIdFromName(tagName)
    T-->>C: tag_id
    C->>ET: attachTagToEvent(event_id, tag_data)
    ET->>ET: find existingAssociation
    alt No Association
        ET->>ET: save(event_id, tag_id, local)
    else Association Exists
        ET->>ET: update relationship_type
    end
```

Sources: [app/Model/EventTag.php:110-141](), [app/Model/AttributeTag.php:172-200](), [app/Controller/TagsController.php:716-839]()

### 4.2 Tag Collections

Tag Collections allow users to group multiple tags together for bulk application.
- **Model**: `TagCollection` stores the collection metadata.
- **Association**: `TagCollectionTag` links the collection to individual tags.
- **Import**: `TagCollection::import()` allows importing collections from JSON.

Sources: [app/Model/TagCollection.php:1-20](), [app/Controller/TagCollectionsController.php:95-127](), [app/Controller/TagCollectionsController.php:58-93]()

## 5. Technical Implementation

### 5.1 Data Flow: Natural Language to Code Entities

This diagram maps system concepts to their implementation classes and database interactions.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Label["'Tag an Event'"]
        Lib["'Taxonomy Library'"]
        Fav["'My Favorite Tags'"]
    end

    subgraph "Code Entity Space"
        TC["TagsController"]
        TM["Tag Model"]
        ETM["EventTag Model"]
        TXC["TaxonomiesController"]
        TXM["Taxonomy Model"]
        FTM["FavouriteTag Model"]
    end

    Label --> TC
    TC --> TM
    TC --> ETM
    Lib --> TXC
    TXC --> TXM
    Fav --> FTM
```

Sources: [app/Controller/TagsController.php:7-8](), [app/Controller/TaxonomiesController.php:7-8](), [app/Model/Tag.php:11-12](), [app/Model/EventTag.php:8-9]()

### 5.2 Tag Attachment Logic Flow

```mermaid
flowchart TD
    Start["Request to attach tag"] --> CheckAuth["AppController::beforeFilter() check Auth"]
    CheckAuth --> Controller["TagsController::attachTagToObject()"]
    Controller --> ResolveTag["Tag::lookupTagIdFromName()"]
    ResolveTag --> TypeCheck{Target type?}
    TypeCheck -- "Event" --> EventAttach["EventTag::attachTagToEvent()"]
    TypeCheck -- "Attribute" --> AttrAttach["AttributeTag::attachTagToAttribute()"]
    EventAttach --> ZMQ["Tag::afterSave() -> PubSubTool::tag_save()"]
    AttrAttach --> ZMQ
```

Sources: [app/Controller/TagsController.php:716-750](), [app/Model/Tag.php:204-217](), [app/Model/EventTag.php:110-141](), [app/Model/AttributeTag.php:172-200](), [app/Model/Tag.php:122-141]()

## 6. Visualization and Conflict Handling

### 6.1 UI Rendering

The `ajaxTags.ctp` element is responsible for rendering the tag list for events and attributes. It handles:
- Rendering the "Add Tag" buttons based on ACLs (`isAclTagger`).
- Displaying highlighted taxonomies.
- Showing tag conflict notices.

Sources: [app/View/Elements/ajaxTags.ctp:1-57](), [app/View/Elements/ajaxTags.ctp:129-158]()

### 6.2 Conflict Detection

Taxonomies can be marked as `exclusive`. If multiple tags from an exclusive taxonomy (or predicate) are applied, MISP flags this as a conflict.
- **Global Conflicts**: Conflicts across the entire event.
- **Local Conflicts**: Conflicts specific to the local instance's tagging.

Sources: [app/Model/Taxonomy.php:150](), [app/View/Elements/ajaxTags.ctp:129-158]()

## 7. API Integration

The `TagsController` supports several REST-optimized actions:
- `search`: Searches for tags by name.
- `view`: Returns tag details and associated taxonomies.
- `index`: Returns a list of tags, optionally including usage statistics.

Sources: [app/Controller/TagsController.php:32-133](), [app/Controller/TagsController.php:350-388]()

---

# Page: Event Reports and Analyst Data

# Event Reports and Analyst Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/AnalystDataController.php](app/Controller/AnalystDataController.php)
- [app/Controller/EventReportsController.php](app/Controller/EventReportsController.php)
- [app/Lib/Tools/HttpSocketExtended.php](app/Lib/Tools/HttpSocketExtended.php)
- [app/Lib/Tools/LanguageRFC5646Tool.php](app/Lib/Tools/LanguageRFC5646Tool.php)
- [app/Lib/Tools/ServerSyncTool.php](app/Lib/Tools/ServerSyncTool.php)
- [app/Model/AnalystData.php](app/Model/AnalystData.php)
- [app/Model/Behavior/AnalystDataBehavior.php](app/Model/Behavior/AnalystDataBehavior.php)
- [app/Model/Behavior/AnalystDataParentBehavior.php](app/Model/Behavior/AnalystDataParentBehavior.php)
- [app/Model/EventReport.php](app/Model/EventReport.php)
- [app/Model/EventReportTag.php](app/Model/EventReportTag.php)
- [app/Model/Note.php](app/Model/Note.php)
- [app/Model/Opinion.php](app/Model/Opinion.php)
- [app/Model/Relationship.php](app/Model/Relationship.php)
- [app/View/AnalystData/add.ctp](app/View/AnalystData/add.ctp)
- [app/View/AnalystData/index.ctp](app/View/AnalystData/index.ctp)
- [app/View/AnalystData/view.ctp](app/View/AnalystData/view.ctp)
- [app/View/Elements/EventReports/reportEditor.ctp](app/View/Elements/EventReports/reportEditor.ctp)
- [app/View/Elements/genericElements/Analyst_data/generic.ctp](app/View/Elements/genericElements/Analyst_data/generic.ctp)
- [app/View/Elements/genericElements/Analyst_data/thread.ctp](app/View/Elements/genericElements/Analyst_data/thread.ctp)
- [app/View/Elements/genericElements/Form/Fields/opinionField.ctp](app/View/Elements/genericElements/Form/Fields/opinionField.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/uuidField.ctp](app/View/Elements/genericElements/SingleViews/Fields/uuidField.ctp)
- [app/View/Elements/genericElements/shortUuidWithNotes.ctp](app/View/Elements/genericElements/shortUuidWithNotes.ctp)
- [app/View/Elements/markdownEditor/markdownEditor.ctp](app/View/Elements/markdownEditor/markdownEditor.ctp)
- [app/View/Elements/markdownEditor/markdownEditorHelpModal.ctp](app/View/Elements/markdownEditor/markdownEditorHelpModal.ctp)
- [app/View/EventReports/add.ctp](app/View/EventReports/add.ctp)
- [app/View/EventReports/ajax/indexForEvent.ctp](app/View/EventReports/ajax/indexForEvent.ctp)
- [app/View/EventReports/index.ctp](app/View/EventReports/index.ctp)
- [app/View/EventReports/view.ctp](app/View/EventReports/view.ctp)
- [app/View/EventReports/view_summary.ctp](app/View/EventReports/view_summary.ctp)
- [app/webroot/css/markdownEditor/event-report.css](app/webroot/css/markdownEditor/event-report.css)
- [app/webroot/css/markdownEditor/markdownEditor.css](app/webroot/css/markdownEditor/markdownEditor.css)
- [app/webroot/js/markdownEditor/event-report.js](app/webroot/js/markdownEditor/event-report.js)
- [app/webroot/js/markdownEditor/markdownEditor.js](app/webroot/js/markdownEditor/markdownEditor.js)

</details>



The Event Report system allows users to create rich, Markdown-based documentation directly attached to a MISP Event. Unlike standard attributes, these reports provide a narrative context for threat intelligence. The Analyst Data system provides a metadata layer (Notes, Opinions, and Relationships) that can be attached to nearly any core MISP entity, facilitating collaborative analysis and structured reasoning.

## Event Reports

Event Reports are stored in the `event_reports` table and managed via the `EventReport` model. They support a specialized Markdown editor that allows embedding MISP elements (Attributes, Objects, Tags) directly into the text.

### Data Model and Lifecycle
The `EventReport` model [app/Model/EventReport.php:11-23]() uses several core behaviors:
*   `AnalystDataParent`: Allows attaching Notes, Opinions, and Relationships to the report itself.
*   `AuditLog` / `SysLogLogable`: Tracks changes for auditing purposes.
*   `Regexp`: Validates content against defined patterns.

**Key Validation Rules:**
*   `distribution`: Options include Organization only, Community, Connected Communities, All, Sharing Group, or Inherit Event [app/Model/EventReport.php:46-51]().
*   `uuid`: Automatically generated if not provided during creation [app/Model/EventReport.php:97-102]().

### The Markdown Editor
The editor is a sophisticated frontend component combining **CodeMirror** (for editing) and **MarkdownIt** (for rendering). It is implemented across `markdownEditor.js` and `event-report.js`.

| Feature | Implementation |
| :--- | :--- |
| **Custom Syntax** | Uses `@[]()` syntax to reference MISP elements, e.g., `@[attribute](uuid)` [app/webroot/js/markdownEditor/event-report.js:94-129](). |
| **Mermaid Integration** | Supports `mermaid` code blocks for diagrams within reports [app/webroot/js/markdownEditor/markdownEditor.js:156-175](). |
| **Image Handling** | Supports pasted images and file attachments stored in `webroot/files/img/eventreports` [app/Model/EventReport.php:80-84](). |
| **Live Rendering** | A split-screen mode synchronizes scrolling between the CodeMirror editor and the rendered HTML viewer [app/webroot/js/markdownEditor/markdownEditor.js:98-113](). |

### Synchronization
Event Reports are synchronized between MISP instances via the `ServerSyncTool`. The `captureReport` function handles incoming reports during a pull or push operation, ensuring UUID uniqueness and mapping sharing groups correctly [app/Model/EventReport.php:142-187]().

**Sources:**
*   [app/Model/EventReport.php:11-187]()
*   [app/Controller/EventReportsController.php:8-151]()
*   [app/webroot/js/markdownEditor/event-report.js:1-129]()
*   [app/webroot/js/markdownEditor/markdownEditor.js:1-175]()

---

## Analyst Data (Notes, Opinions, Relationships)

Analyst Data provides a standardized way to attach analytical metadata to MISP entities. The system is comprised of three main types defined in `AnalystData.php` [app/Model/AnalystData.php:29-37]():
1.  **Note (`0`)**: Free-text observations or comments.
2.  **Opinion (`1`)**: Structured agreement/disagreement levels (e.g., "Strongly Agree").
3.  **Relationship (`2`)**: Directed links between entities (e.g., "Attribute A *targets* Attribute B").

### AnalystDataParent Behavior
This behavior [app/Lib/Model/Behavior/AnalystDataParentBehavior.php:6-15]() allows other models (Event, Attribute, Object, EventReport) to "own" analyst data. It provides methods to fetch and attach this data during the `afterFind` lifecycle of the parent model.

#### Fetching Logic
The behavior supports two formats for returning data:
*   **Nested**: Used for the UI to display threaded conversations or related notes [app/Lib/Model/Behavior/AnalystDataParentBehavior.php:65-82]().
*   **Flat**: Used for REST API responses to provide a list of analytical metadata associated with the UUID [app/Lib/Model/Behavior/AnalystDataParentBehavior.php:41-63]().

### Technical Flow: Adding Analyst Data
The following diagram illustrates the flow when an analyst adds a `Note` to an `Attribute`.

**Analyst Data Submission Flow**
```mermaid
sequenceDiagram
    participant UI as "AnalystData/add.ctp"
    participant Ctrl as "AnalystDataController::add()"
    participant Model as "AnalystData Model"
    participant Parent as "Event::captureAnalystData()"

    UI->>Ctrl: POST /analyst_data/add/Note/{uuid}
    Note right of Ctrl: Validates target type via deduceType()
    Ctrl->>Model: save()
    Model->>Model: beforeValidate() (Set UUID/Org)
    Model-->>Ctrl: Success
    Ctrl->>Parent: captureAnalystData()
    Note over Parent: Updates Event timestamp & triggers correlations
```
**Sources:**
*   [app/Model/AnalystData.php:5-111]()
*   [app/Controller/AnalystDataController.php:43-92]()
*   [app/Model/Behavior/AnalystDataParentBehavior.php:15-158]()

---

## Data Structures and Relationships

The Analyst Data system maps metadata to entities using `object_uuid` and `object_type` instead of traditional foreign keys, allowing it to target various models without schema changes for every new target type.

### Entity Relationship Mapping
This diagram shows how the `AnalystData` models relate to the core MISP entities via the `AnalystDataParentBehavior`.

**Analyst Data Entity Mapping**
```mermaid
classDiagram
    class "EventReport" {
        +uuid
        +content
        +distribution
    }
    class "MispAttribute" {
        +uuid
        +value
    }
    class "AnalystData" {
        <<Abstract>>
        +uuid
        +object_uuid
        +object_type
        +distribution
    }
    class "Note" {
        +comment
    }
    class "Opinion" {
        +opinion
    }
    class "Relationship" {
        +relationship_type
        +target_uuid
    }

    AnalystData <|-- Note
    AnalystData <|-- Opinion
    AnalystData <|-- Relationship

    EventReport ..> AnalystData : "AnalystDataParentBehavior"
    MispAttribute ..> AnalystData : "AnalystDataParentBehavior"
    "MISPObject" ..> AnalystData : "AnalystDataParentBehavior"
```

### Supported Targets
The `AnalystData` model defines a list of valid target strings in the `valid_targets` constant [app/Model/AnalystData.php:15-27]():
*   `Attribute`, `Event`, `EventReport`, `Object`
*   `Galaxy`, `GalaxyCluster`
*   `Organisation`, `SharingGroup`
*   Recursive targets: `Note`, `Opinion`, `Relationship` (allowing notes on notes).

**Sources:**
*   [app/Model/AnalystData.php:15-37]()
*   [app/Model/Behavior/AnalystDataParentBehavior.php:15-39]()
*   [app/Model/EventReport.php:22]()

---

# Page: User Management and Access Control

# User Management and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/Component/ACLComponent.php](app/Controller/Component/ACLComponent.php)
- [app/Controller/RolesController.php](app/Controller/RolesController.php)
- [app/Controller/UsersController.php](app/Controller/UsersController.php)
- [app/Model/Role.php](app/Model/Role.php)
- [app/Model/User.php](app/Model/User.php)
- [app/View/Elements/genericElements/SideMenu/side_menu.ctp](app/View/Elements/genericElements/SideMenu/side_menu.ctp)
- [app/View/Elements/global_menu.ctp](app/View/Elements/global_menu.ctp)
- [app/View/Roles/admin_add.ctp](app/View/Roles/admin_add.ctp)
- [app/View/Roles/admin_edit.ctp](app/View/Roles/admin_edit.ctp)
- [app/View/Roles/index.ctp](app/View/Roles/index.ctp)
- [app/View/Roles/view.ctp](app/View/Roles/view.ctp)
- [app/View/Users/admin_add.ctp](app/View/Users/admin_add.ctp)
- [app/View/Users/admin_edit.ctp](app/View/Users/admin_edit.ctp)
- [app/View/Users/admin_email.ctp](app/View/Users/admin_email.ctp)
- [app/View/Users/admin_index.ctp](app/View/Users/admin_index.ctp)
- [app/View/Users/change_pw.ctp](app/View/Users/change_pw.ctp)
- [app/View/Users/edit.ctp](app/View/Users/edit.ctp)
- [app/View/Users/terms.ctp](app/View/Users/terms.ctp)
- [app/View/Users/view.ctp](app/View/Users/view.ctp)

</details>



MISP implements a comprehensive security model that controls user identity, authentication, and authorization. The system is built around three core concepts: **Users** (individual accounts), **Roles** (permission templates), and **Organisations** (ownership and access control). Access to data and functionality is determined by a combination of role-based permissions, organization membership, and data distribution levels.

## Related Pages

- **[User Authentication and Sessions](#3.1)** - Detailed coverage of authentication mechanisms including password-based login, API keys, external authentication, TOTP/OTP, and session management.
- **[Access Control Lists and Permissions](#3.2)** - In-depth explanation of the ACL system, permission checks, distribution levels, and data visibility.
- **[Organizations and Sharing Groups](#3.3)** - Organization management, sharing group mechanics, and inter-organizational data sharing.

## System Architecture Overview

### Core Data Models

MISP's security system is built around several interconnected models that define user identity and access rights. The `User` model [app/Model/User.php:20]() is the central entity, with each user belonging to exactly one `Organisation` and assigned one `Role`.

**User Management Code Entity Space**

```mermaid
erDiagram
    "User" ||--|| "Role" : "role_id"
    "User" ||--|| "Organisation" : "org_id"
    "User" ||--o{ "UserSetting" : "user_id"
    "User" ||--o{ "AuthKey" : "user_id"
    "User" ||--o{ "UserLoginProfile" : "user_id"
    "Role" ||--o{ "User" : "has many"
    "Organisation" ||--o{ "User" : "has many"
    
    "User" {
        int id
        string email
        string password
        string authkey
        string gpgkey
        text certif_public
        boolean disabled
        boolean change_pw
        timestamp date_modified
    }
    
    "Role" {
        int id
        string name
        boolean perm_site_admin
        boolean perm_admin
        boolean perm_sync
        boolean perm_auth
        int permission
    }
    
    "Organisation" {
        int id
        string name
        string uuid
        boolean local
    }
```

Sources:
- [app/Model/User.php:10-20]() - User model properties and associations.
- [app/Model/Role.php:7-39]() - Role model and hasMany User association.
- [app/Controller/UsersController.php:21-25]() - User pagination and containment logic.

## Authentication and Session Management

MISP implements authentication through the `AppController::beforeFilter()` method, which runs before every controller action. The system supports a variety of authentication methods from standard passwords to advanced OIDC and certificate-based flows.

### Authentication Methods

| Method | Implementation | Configuration |
|--------|---------------|-------------------|
| **Password** | `BlowfishConstantPasswordHasher` | `Auth.authenticate` |
| **API Key** | `AuthKey` system | `Security.advanced_authkeys` |
| **TOTP/MFA** | Google Authenticator / Paper tokens | `Security.otp_disabled` |
| **External** | CustomAuth / OIDC / LDAP | `Plugin.CustomAuth_enable` |

The `UsersController` handles the lifecycle of these sessions, including login [app/Controller/UsersController.php:30](), OTP verification [app/Controller/UsersController.php:30](), and password resets.

For details, see [User Authentication and Sessions](#3.1).

Sources:
- [app/Controller/UsersController.php:27-44]() - Publicly allowed actions and auth filtering.
- [app/Model/User.php:8]() - Blowfish password hashing usage.
- [app/View/Users/view.ctp:50-73]() - TOTP status and generation UI logic.

## Access Control Lists and Permissions

Authorization in MISP is governed by the `ACLComponent` [app/Controller/Component/ACLComponent.php:4](). This component defines the `ACL_LIST` constant, which maps every controller action to a specific set of required permissions.

### Role-Based Access Control (RBAC)

Permissions are defined at the `Role` level. A role consists of various boolean flags such as `perm_site_admin`, `perm_add`, `perm_publish`, and `perm_sync`. The `Role` model also uses a `permission` virtual field to categorize users into four levels: Read Only (0), Manage Own (1), Manage Org (2), and Manage & Publish (3) [app/Model/Role.php:51-62]().

**Permission Enforcement Space**

```mermaid
flowchart TD
    Request["Incoming Request"] --> "ACLComponent::checkAccess()"
    "ACLComponent::checkAccess()" --> Lookup{"Lookup ACL_LIST"}
    Lookup --> ActionRule["Action: events/add"]
    ActionRule --> Check{"Check User Role"}
    Check -->|"perm_add == 1"| Allow["Allow Action"]
    Check -->|"perm_add == 0"| Deny["403 Forbidden"]
    
    subgraph "ACL_LIST Entities"
        Rule1["'add' => ['perm_add']"]
        Rule2["'admin_edit' => ['perm_site_admin']"]
        Rule3["'restSearch' => ['*']"]
    end
```

For details, see [Access Control Lists and Permissions](#3.2).

Sources:
- [app/Controller/Component/ACLComponent.php:15-109]() - ACL_LIST permission mapping.
- [app/Model/Role.php:55-105]() - Permission constants and level conversion logic.
- [app/Controller/UsersController.php:51-53]() - Manual authorization checks for profile viewing.

## Organizations and Sharing Groups

Organizations are the primary unit of data ownership. Every piece of data in MISP is associated with an organization via `org_id` (the current owner) or `orgc_id` (the original creator).

### Data Visibility
- **Organizations**: Users can generally see all data belonging to their own organization.
- **Sharing Groups**: Provide a mechanism for fine-grained access control across different organizations, allowing data to be shared with specific sets of organizations or MISP instances.
- **Site Admins**: Users with `perm_site_admin` have global visibility across all organizations on the local instance.

The `UsersController` ensures that organization admins can only manage users within their own `org_id` [app/Controller/UsersController.php:170-173]().

For details, see [Organizations and Sharing Groups](#3.3).

Sources:
- [app/Model/User.php:68-76]() - Organisation ID validation for users.
- [app/View/Users/admin_index.ctp:121-125]() - Organization column in user administration.
- [app/Controller/UsersController.php:170-173]() - Org-admin restriction logic.

## User Profile Management

Users can manage their own profiles, including PGP keys [app/View/Users/edit.ctp:27](), S/MIME certificates [app/View/Users/edit.ctp:34](), and notification preferences [app/View/Users/edit.ctp:43-47](). Administrators have an extended view for managing account status, roles, and security settings like `change_pw` (force password change) or `disabled` (account suspension) [app/View/Users/admin_edit.ctp:105-112]().

Sources:
- [app/Controller/UsersController.php:46-82]() - User profile view logic.
- [app/View/Users/view.ctp:3-19]() - Notification type definitions and UI rendering.
- [app/View/Users/admin_edit.ctp:70-85]() - Administrative user editing fields.

---

# Page: User Authentication and Sessions

# User Authentication and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL/old/xINSTALL.debian8-postgresql.txt](INSTALL/old/xINSTALL.debian8-postgresql.txt)
- [app/Config/bootstrap.default.php](app/Config/bootstrap.default.php)
- [app/Config/config.default.php](app/Config/config.default.php)
- [app/Console/Command/OrganisationShell.php](app/Console/Command/OrganisationShell.php)
- [app/Console/Command/RoleShell.php](app/Console/Command/RoleShell.php)
- [app/Console/Command/UserShell.php](app/Console/Command/UserShell.php)
- [app/Controller/AuthKeysController.php](app/Controller/AuthKeysController.php)
- [app/Controller/Component/ACLComponent.php](app/Controller/Component/ACLComponent.php)
- [app/Controller/Component/ApacheSecureAuthComponent.php](app/Controller/Component/ApacheSecureAuthComponent.php)
- [app/Controller/Component/Auth/ApacheAuthenticate.php](app/Controller/Component/Auth/ApacheAuthenticate.php)
- [app/Controller/Component/CRUDComponent.php](app/Controller/Component/CRUDComponent.php)
- [app/Controller/UsersController.php](app/Controller/UsersController.php)
- [app/Lib/Tools/ApcuCacheTool.php](app/Lib/Tools/ApcuCacheTool.php)
- [app/Model/AuthKey.php](app/Model/AuthKey.php)
- [app/Model/User.php](app/Model/User.php)
- [app/Model/UserLoginProfile.php](app/Model/UserLoginProfile.php)
- [app/Plugin/CertAuth/Controller/Component/Auth/CertificateAuthenticate.php](app/Plugin/CertAuth/Controller/Component/Auth/CertificateAuthenticate.php)
- [app/Plugin/CertAuth/README.md](app/Plugin/CertAuth/README.md)
- [app/Plugin/LdapAuth/Controller/Component/Auth/LdapAuthenticate.php](app/Plugin/LdapAuth/Controller/Component/Auth/LdapAuthenticate.php)
- [app/Plugin/LdapAuth/Controller/Component/Auth/TestLdapAuth.php](app/Plugin/LdapAuth/Controller/Component/Auth/TestLdapAuth.php)
- [app/Plugin/LdapAuth/README.md](app/Plugin/LdapAuth/README.md)
- [app/Plugin/OidcAuth/Controller/Component/Auth/OidcAuthenticate.php](app/Plugin/OidcAuth/Controller/Component/Auth/OidcAuthenticate.php)
- [app/Plugin/OidcAuth/Lib/Oidc.php](app/Plugin/OidcAuth/Lib/Oidc.php)
- [app/Plugin/OidcAuth/README.md](app/Plugin/OidcAuth/README.md)
- [app/Plugin/ShibbAuth/Controller/Component/Auth/ApacheShibbAuthenticate.php](app/Plugin/ShibbAuth/Controller/Component/Auth/ApacheShibbAuthenticate.php)
- [app/Plugin/ShibbAuth/README.md](app/Plugin/ShibbAuth/README.md)
- [app/View/AuthKeys/add.ctp](app/View/AuthKeys/add.ctp)
- [app/View/AuthKeys/index.ctp](app/View/AuthKeys/index.ctp)
- [app/View/AuthKeys/view.ctp](app/View/AuthKeys/view.ctp)
- [app/View/Elements/EventReports/reportHelpModal.ctp](app/View/Elements/EventReports/reportHelpModal.ctp)
- [app/View/Elements/footer.ctp](app/View/Elements/footer.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/authkey_pin.ctp](app/View/Elements/genericElements/IndexTable/Fields/authkey_pin.ctp)
- [app/View/Elements/genericElements/SideMenu/side_menu.ctp](app/View/Elements/genericElements/SideMenu/side_menu.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/authkey_pinField.ctp](app/View/Elements/genericElements/SingleViews/Fields/authkey_pinField.ctp)
- [app/View/Elements/global_menu.ctp](app/View/Elements/global_menu.ctp)
- [app/View/Emails/text/userloginprofile_newlogin.ctp](app/View/Emails/text/userloginprofile_newlogin.ctp)
- [app/View/Users/admin_add.ctp](app/View/Users/admin_add.ctp)
- [app/View/Users/admin_edit.ctp](app/View/Users/admin_edit.ctp)
- [app/View/Users/admin_email.ctp](app/View/Users/admin_email.ctp)
- [app/View/Users/admin_index.ctp](app/View/Users/admin_index.ctp)
- [app/View/Users/change_pw.ctp](app/View/Users/change_pw.ctp)
- [app/View/Users/edit.ctp](app/View/Users/edit.ctp)
- [app/View/Users/login.ctp](app/View/Users/login.ctp)
- [app/View/Users/logout401.ctp](app/View/Users/logout401.ctp)
- [app/View/Users/terms.ctp](app/View/Users/terms.ctp)
- [app/View/Users/view.ctp](app/View/Users/view.ctp)
- [app/files/browscap/browscap.ini.gz](app/files/browscap/browscap.ini.gz)
- [app/tmp/cache/browscap/empty](app/tmp/cache/browscap/empty)
- [docs/CONFIG.ApacheSecureAuth.md](docs/CONFIG.ApacheSecureAuth.md)
- [docs/archive/xINSTALL.FreeBSD.md](docs/archive/xINSTALL.FreeBSD.md)
- [docs/archive/xINSTALL.debian9-postgresql.md](docs/archive/xINSTALL.debian9-postgresql.md)
- [docs/archive/xINSTALL.debian9.md](docs/archive/xINSTALL.debian9.md)
- [docs/archive/xINSTALL.ubuntu1804.with.webmin.md](docs/archive/xINSTALL.ubuntu1804.with.webmin.md)
- [docs/xINSTALL.NetBSD.md](docs/xINSTALL.NetBSD.md)
- [tests/testlive_security.py](tests/testlive_security.py)

</details>



This document covers the authentication methods supported by MISP and session management mechanisms. Authentication determines user identity, while session management maintains that identity across requests. For information about permissions and access control after authentication, see page 3.2.

## Authentication Methods Overview

MISP supports multiple authentication pathways that converge into a unified session management system:

**Authentication Flow and Code Entities**

```mermaid
flowchart TD
    Request["HTTP Request"]
    beforeFilter["UsersController::beforeFilter()"]
    
    subgraph "Authentication Pathways"
        direction TB
        FormAuth["Form Login<br/>UsersController::login()"]
        APIKeyAuth["API Key<br/>AuthKey Model"]
        CustomAuth["External Auth<br/>OidcAuth / LdapAuth / ShibbAuth"]
    end
    
    subgraph "Authentication Components"
        AuthComponent["AuthComponent"]
        UserModel["User Model<br/>validateEmail / complexPassword"]
        ACL["ACLComponent::ACL_LIST"]
    end
    
    subgraph "Verification & Session"
        verifyUser["User::validateGpgkey / validateCertificate"]
        SessionWrite["Session::flash('auth')"]
        UserLoginProfile["UserLoginProfile Model"]
    end
    
    Request --> beforeFilter
    beforeFilter --> FormAuth
    beforeFilter --> APIKeyAuth
    beforeFilter --> CustomAuth
    
    FormAuth --> AuthComponent
    APIKeyAuth --> UserModel
    CustomAuth --> UserModel
    
    UserModel --> ACL
    AuthComponent --> SessionWrite
    
    SessionWrite --> verifyUser
    verifyUser --> UserLoginProfile
```

Sources: [app/Controller/UsersController.php:27-44](), [app/Controller/Component/ACLComponent.php:15-21](), [app/Model/User.php:10-19]()

## Form Authentication

Form authentication uses email and password credentials submitted through the web interface.

### Implementation Details

**Form Authentication Process**

```mermaid
sequenceDiagram
    participant Browser
    participant UsersController
    participant AuthComponent
    participant User as User Model
    participant DB as users table
    
    Browser->>UsersController: POST /users/login
    UsersController->>AuthComponent: login()
    AuthComponent->>User: find('first', conditions)
    User->>DB: SELECT * WHERE email=? AND password=?
    DB-->>User: user record
    User-->>AuthComponent: user array
    AuthComponent->>AuthComponent: write to Session
    AuthComponent-->>Browser: Redirect to homepage
```

The authentication logic is primarily handled by CakePHP's `AuthComponent`, but the `User` model defines the validation rules for credentials.

- **Password Length**: Configurable via `Security.password_policy_length` [app/Config/config.default.php:12]().
- **Complexity**: Enforced by `complexPassword` rule in `User` model [app/Model/User.php:51-58]().
- **Hashing**: Uses `BlowfishConstantPasswordHasher` [app/Model/User.php:8]().

Sources: [app/Controller/UsersController.php:27-44](), [app/Model/User.php:42-67](), [app/Config/config.default.php:12-13]()

## API Key Authentication

API authentication uses a 40-character authentication key. MISP supports a legacy single-key system and a modern multi-key system.

### Advanced Auth Keys

When `Security.advanced_authkeys` is enabled [app/Config/config.default.php:11](), keys are managed via the `AuthKey` model and `AuthKeysController`.

**API Key Security Features**

| Feature | Implementation | Code Reference |
|---------|---------------|----------------|
| **Key Length** | Minimum 40 characters | [app/Model/User.php:110]() |
| **IP Restriction** | CIDR-based filtering | [app/Model/AuthKey.php:1]() |
| **Read-Only** | Prevents POST/PUT/DELETE | [app/Controller/Component/ACLComponent.php:102-106]() |
| **Expiration** | Timestamp-based expiry | [app/Model/AuthKey.php:1]() |

Sources: [app/Model/User.php:108-117](), [app/Controller/AuthKeysController.php:1](), [app/Config/config.default.php:11]()

## External Authentication

MISP supports various external authentication plugins, which are loaded conditionally during bootstrap [app/Config/bootstrap.default.php:140-169]().

### Supported Plugins
- **LdapAuth**: Integrates with LDAP/Active Directory [app/Plugin/LdapAuth/Controller/Component/Auth/LdapAuthenticate.php:1]().
- **OidcAuth**: OpenID Connect integration [app/Plugin/OidcAuth/Controller/Component/Auth/OidcAuthenticate.php:1]().
- **ShibbAuth**: Shibboleth/SAML integration [app/Plugin/ShibbAuth/Controller/Component/Auth/ApacheShibbAuthenticate.php:1]().
- **CertAuth**: Certificate-based (X.509) authentication [app/Plugin/CertAuth/Controller/Component/Auth/CertificateAuthenticate.php:1]().

The `UsersController::login` view provides buttons for these methods if they are enabled in the configuration [app/View/Users/login.ctp:78-91]().

Sources: [app/Config/bootstrap.default.php:140-169](), [app/View/Users/login.ctp:78-91]()

## Multi-Factor Authentication (MFA)

### TOTP (Time-based One-Time Password)
Users can enable TOTP for an additional security layer. The `User` model includes a virtual field `totp_is_set` to track status [app/Model/User.php:27-29]().
The UI displays TOTP status and provides generation/deletion options in the user view [app/View/Users/view.ctp:50-73]().

### LinOTP Integration
MISP supports LinOTP for external MFA. If enabled, an OTP input field is added to the login form [app/View/Users/login.ctp:44-53]().

Sources: [app/Model/User.php:27-29](), [app/View/Users/view.ctp:50-73](), [app/View/Users/login.ctp:44-53]()

## Session Management

### Session Lifetime and Security
- **Auto-Logout**: Can be disabled via `MISP.disable_auto_logout` [app/Config/config.default.php:99]().
- **Auth Key Session**: API keys can optionally maintain a session via `Security.authkey_keep_session` [app/Config/config.default.php:18]().
- **User Monitoring**: Enabled via `Security.user_monitoring_enabled` to track session activity [app/Config/config.default.php:17]().

### User Login Profiles
The `UserLoginProfile` model tracks user session metadata, such as login times and profiles [app/Model/User.php:15]().

Sources: [app/Config/config.default.php:17-18](), [app/Config/config.default.php:99](), [app/Model/User.php:15]()

## Authentication Lifecycle in Code

**Code Entity Relationship Diagram**

```mermaid
classDiagram
    class UsersController {
        +login()
        +logout()
        +totp_new()
        +resetauthkey()
    }
    class User {
        +authkey
        +totp
        +password
        +complexPassword()
        +validateEmail()
    }
    class AuthKey {
        +authkey
        +expiration
        +read_only
    }
    class UserLoginProfile {
        +user_id
        +login_time
    }
    class ACLComponent {
        +ACL_LIST
        +checkAccess()
    }

    UsersController --> User : manages
    User --> AuthKey : has many
    User --> UserLoginProfile : has many
    UsersController ..> ACLComponent : uses for session check
```

Sources: [app/Controller/UsersController.php:7-13](), [app/Model/User.php:20-23](), [app/Controller/Component/ACLComponent.php:15-21]()

## Logout and Session Termination

- **Logout Action**: The `UsersController::logout` action clears the session and redirects the user [app/Controller/UsersController.php:30]().
- **401 Logout**: A specialized `logout401` action handles session termination for API/External auth failures [app/Controller/UsersController.php:30]().
- **Password Reset**: Triggering a password reset or an auth key reset invalidates existing credentials [app/Controller/UsersController.php:33]().

Sources: [app/Controller/UsersController.php:27-34](), [app/View/Users/logout401.ctp:1]()

---

# Page: Access Control Lists and Permissions

# Access Control Lists and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/AuthKeysController.php](app/Controller/AuthKeysController.php)
- [app/Controller/Component/ACLComponent.php](app/Controller/Component/ACLComponent.php)
- [app/Controller/Component/CRUDComponent.php](app/Controller/Component/CRUDComponent.php)
- [app/Controller/RolesController.php](app/Controller/RolesController.php)
- [app/Controller/UsersController.php](app/Controller/UsersController.php)
- [app/Model/AuthKey.php](app/Model/AuthKey.php)
- [app/Model/Role.php](app/Model/Role.php)
- [app/Model/User.php](app/Model/User.php)
- [app/View/AuthKeys/add.ctp](app/View/AuthKeys/add.ctp)
- [app/View/AuthKeys/index.ctp](app/View/AuthKeys/index.ctp)
- [app/View/AuthKeys/view.ctp](app/View/AuthKeys/view.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/authkey_pin.ctp](app/View/Elements/genericElements/IndexTable/Fields/authkey_pin.ctp)
- [app/View/Elements/genericElements/SideMenu/side_menu.ctp](app/View/Elements/genericElements/SideMenu/side_menu.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/authkey_pinField.ctp](app/View/Elements/genericElements/SingleViews/Fields/authkey_pinField.ctp)
- [app/View/Elements/global_menu.ctp](app/View/Elements/global_menu.ctp)
- [app/View/Roles/admin_add.ctp](app/View/Roles/admin_add.ctp)
- [app/View/Roles/admin_edit.ctp](app/View/Roles/admin_edit.ctp)
- [app/View/Roles/index.ctp](app/View/Roles/index.ctp)
- [app/View/Roles/view.ctp](app/View/Roles/view.ctp)
- [app/View/Users/admin_add.ctp](app/View/Users/admin_add.ctp)
- [app/View/Users/admin_edit.ctp](app/View/Users/admin_edit.ctp)
- [app/View/Users/admin_email.ctp](app/View/Users/admin_email.ctp)
- [app/View/Users/admin_index.ctp](app/View/Users/admin_index.ctp)
- [app/View/Users/change_pw.ctp](app/View/Users/change_pw.ctp)
- [app/View/Users/edit.ctp](app/View/Users/edit.ctp)
- [app/View/Users/terms.ctp](app/View/Users/terms.ctp)
- [app/View/Users/view.ctp](app/View/Users/view.ctp)
- [tests/testlive_security.py](tests/testlive_security.py)

</details>



## Purpose and Scope

This document describes MISP's Access Control List (ACL) system and permission model, which governs who can perform what actions on which data. The ACL system operates at two levels: **action-level permissions** (whether a user can access a controller action) and **data-level permissions** (whether a user can view or modify specific data based on distribution settings and organizational boundaries).

For information about user authentication and session management, see [User Authentication and Sessions](#3.1). For information about organizations and sharing groups, see [Organizations and Sharing Groups](#3.3).

---

## System Architecture

The ACL system in MISP consists of several interconnected components that work together to enforce access control at both the action and data levels.

```mermaid
graph TB
    subgraph "Request Flow"
        Request["Incoming Request<br/>(Web/API)"]
        AppController["AppController::beforeFilter()"]
        ACLCheck["ACLComponent::checkAccess()"]
        ActionExecution["Controller Action"]
        DataQuery["Model Query with ACL Conditions"]
    end
    
    subgraph "ACL Configuration"
        ACL_LIST["ACLComponent::ACL_LIST<br/>Controller → Action → Permissions"]
        RolePermissions["Role Permissions<br/>(perm_add, perm_publish, etc.)"]
        UserRole["User Model + Role Model"]
    end
    
    subgraph "Data-Level Access Control"
        DistributionLevels["Distribution Levels<br/>(0-4)"]
        SharingGroups["SharingGroup Model"]
        OrgBoundaries["Organization Boundaries"]
        EventConditions["Event::createEventConditions()"]
    end
    
    Request --> AppController
    AppController --> ACLCheck
    ACLCheck --> ACL_LIST
    ACLCheck --> UserRole
    UserRole --> RolePermissions
    ACLCheck -->|Authorized| ActionExecution
    ACLCheck -->|Denied| Error403["403 Forbidden"]
    ActionExecution --> DataQuery
    DataQuery --> EventConditions
    EventConditions --> DistributionLevels
    EventConditions --> SharingGroups
    EventConditions --> OrgBoundaries
```

**Sources:** [app/Controller/Component/ACLComponent.php:1-15](), [app/Controller/UsersController.php:27-44](), [app/Model/User.php:20-22]()

---

## ACLComponent and Permission Checking

### ACL_LIST Structure

The ACL system is centralized in the `ACLComponent` class, which maintains a comprehensive mapping of all controller actions to their permission requirements via the `ACL_LIST` constant [app/Controller/Component/ACLComponent.php:15]().

```mermaid
graph LR
    subgraph "ACL_LIST Structure"
        ACL_LIST["ACLComponent::ACL_LIST"]
        Controller1["'events' Controller"]
        Controller2["'attributes' Controller"]
        ControllerWildcard["'*' (All Controllers)"]
        
        Action1["'add' Action"]
        Action2["'edit' Action"]
        Action3["'view' Action"]
        Action4["'blackhole' Action"]
        
        Perm1["['perm_add']"]
        Perm2["['perm_add']"]
        Perm3["['*']"]
        Perm4["[] (Site Admin Only)"]
    end
    
    ACL_LIST --> Controller1
    ACL_LIST --> Controller2
    ACL_LIST --> ControllerWildcard
    
    Controller1 --> Action1
    Controller1 --> Action2
    Controller1 --> Action3
    
    ControllerWildcard --> Action4
    
    Action1 --> Perm1
    Action2 --> Perm2
    Action3 --> Perm3
    Action4 --> Perm4
```

The `ACL_LIST` constant uses the following syntax [app/Controller/Component/ACLComponent.php:7-14]():

| Permission Definition | Meaning | Example |
|----------------------|---------|---------|
| `array()` | Site admin only | `'blackhole' => array()` |
| `array('*')` | Any authenticated user | `'restSearch' => array('*')` |
| `array('perm_name')` | Single permission required | `'add' => array('perm_add')` |
| `array('OR' => [...])` | Any of the listed permissions | `'edit' => array('OR' => ['perm_add', 'perm_modify'])` |
| `array('AND' => [...])` | All listed permissions required | `'add' => array('AND' => ['perm_add', 'perm_analyst_data'])` |

**Sources:** [app/Controller/Component/ACLComponent.php:7-35]()

---

## Role-Based Permissions

MISP uses a role-based access control system where each user is assigned a `role_id` [app/Model/User.php:32](), and each `Role` record defines specific permission flags.

### Core Permission Types

The `Role` model maps high-level permission levels (0-3) to specific boolean flags [app/Model/Role.php:51-105]().

| Permission | Field Name | Description |
|-----------|-----------|-------------|
| **Authentication** | `perm_auth` | Basic authentication and API access [app/Controller/Component/ACLComponent.php:45]() |
| **Add** | `perm_add` | Create new events, attributes, objects [app/Model/Role.php:86]() |
| **Modify** | `perm_modify` | Edit existing data owned by the user [app/Model/Role.php:87]() |
| **Modify Org** | `perm_modify_org` | Edit any data owned by the user's organization [app/Model/Role.php:94]() |
| **Publish** | `perm_publish` | Publish events and send alerts [app/Model/Role.php:101]() |
| **Synchronization** | `perm_sync` | Push/pull data to/from remote servers [app/Controller/Component/ACLComponent.php:27]() |
| **Admin** | `perm_admin` | Manage users and roles within own organization [app/Controller/UsersController.php:23]() |
| **Site Admin** | `perm_site_admin` | Full system administration [app/Controller/UsersController.php:23]() |
| **Tagger** | `perm_tagger` | Add/remove tags and galaxies [app/Controller/Component/ACLComponent.php:55]() |
| **Analyst Data** | `perm_analyst_data` | Add/edit analyst metadata (notes, opinions) [app/Controller/Component/ACLComponent.php:23]() |

### Role Permission Levels

The `Role` model simplifies permission management using a virtual `permission` field [app/Model/Role.php:51-62]():

| Level | Name | Description |
|-------|------|-------------|
| 0 | Read Only | No creation or modification rights [app/Model/Role.php:79-84]() |
| 1 | Manage Own | Can create data and modify their own records [app/Model/Role.php:85-90]() |
| 2 | Manage Org | Can modify any record belonging to their organization [app/Model/Role.php:91-96]() |
| 3 | Manage & Publish | Can modify org records and publish them [app/Model/Role.php:97-102]() |

**Sources:** [app/Model/Role.php:51-105](), [app/Model/User.php:32-41]()

---

## AuthKey System and Advanced Permissions

MISP supports two AuthKey systems: a legacy single key per user and an "Advanced AuthKeys" system allowing multiple keys with granular restrictions.

### AuthKey Model and Restrictions

Advanced AuthKeys can be restricted by IP or marked as read-only [app/Controller/AuthKeysController.php:108]().

```mermaid
graph TD
    subgraph "AuthKey Security"
        User["User"]
        AK["AuthKey Record"]
        IP["allowed_ips (CIDR)"]
        RO["read_only (Boolean)"]
        EXP["expiration (Timestamp)"]
    end
    
    User --> AK
    AK --> IP
    AK --> RO
    AK --> EXP
    
    AK -.-> ACLCheck["ACLComponent Check"]
    ACLCheck -->|if RO is true| DenyWrite["Deny Write Actions"]
```

The `not_read_only_authkey` condition in `ACL_LIST` prevents keys marked as read-only from performing state-changing actions [app/Controller/Component/ACLComponent.php:102-106]().

**Sources:** [app/Controller/AuthKeysController.php:102-108](), [app/Controller/Component/ACLComponent.php:101-109]()

---

## Data-Level Access Control

Beyond action-level permissions, MISP implements fine-grained data-level access control through distribution levels and organizational boundaries.

### Distribution Levels

The visibility of events and attributes is controlled by the `distribution` field:

| Value | Level | Visibility |
|-------|-------|------------|
| 0 | Organization Only | Same organization as the creator [app/View/Elements/genericElements/SideMenu/side_menu.ctp:117]() |
| 1 | This Community | All users on the local instance |
| 2 | Connected Communities | Local instance + immediate sync partners |
| 3 | All Communities | Publicly shared across the federation |
| 4 | Sharing Group | Specific list of organizations/servers |

### Menu and UI Logic

The UI dynamically hides actions based on ACL permissions using the `Acl` helper in views [app/View/Elements/genericElements/SideMenu/side_menu.ctp:12-13]().

```php
// Example: Side menu link visibility
$mayModify = $this->Acl->canModifyEvent($event);
$mayPublish = ($mayModify && $this->Acl->canPublishEvent($event));
```

The `global_menu.ctp` also uses `canAccess()` to render top-level navigation items [app/View/Elements/global_menu.ctp:28-33]().

**Sources:** [app/View/Elements/genericElements/SideMenu/side_menu.ctp:10-15](), [app/View/Elements/global_menu.ctp:28-142]()

---

## CRUD Component Integration

The `CRUDComponent` standardizes how controllers handle data while respecting ACLs. It provides `index`, `add`, `edit`, and `delete` methods that automatically handle REST vs. Web responses and apply pagination [app/Controller/Component/CRUDComponent.php:19-115]().

### Example: AuthKeysController Add Flow

1. User submits request to `AuthKeysController::add()`.
2. Controller defines parameters like `displayOnSuccess` [app/Controller/AuthKeysController.php:149]().
3. `CRUD->add()` is called [app/Controller/Component/CRUDComponent.php:86]().
4. Data is saved and hashed key is removed from the final response via `afterFind` callback [app/Controller/AuthKeysController.php:154-157]().

**Sources:** [app/Controller/Component/CRUDComponent.php:86-160](), [app/Controller/AuthKeysController.php:142-168]()

---

## Summary of Permission Logic

| Action | Controller | Requirement | File Pointer |
|--------|------------|-------------|--------------|
| View Self | Users | `id == me` or Site Admin | [app/Controller/UsersController.php:48-53]() |
| Request API | Users | `perm_auth` required | [app/Controller/UsersController.php:109-115]() |
| Add Attribute | Attributes | `perm_add` | [app/Controller/Component/ACLComponent.php:52]() |
| Manage Roles | Roles | Site Admin only | [app/Controller/Component/ACLComponent.php:586]() |
| Manage AuthKeys | AuthKeys | `perm_auth` + `not_read_only` | [app/Controller/Component/ACLComponent.php:101-105]() |

**Sources:** [app/Controller/UsersController.php:46-53](), [app/Controller/Component/ACLComponent.php:15-600]()

---

# Page: Organizations and Sharing Groups

# Organizations and Sharing Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/CommunitiesController.php](app/Controller/CommunitiesController.php)
- [app/Controller/OrganisationsController.php](app/Controller/OrganisationsController.php)
- [app/Controller/SharingGroupsController.php](app/Controller/SharingGroupsController.php)
- [app/Model/Community.php](app/Model/Community.php)
- [app/Model/Organisation.php](app/Model/Organisation.php)
- [app/Model/SharingGroup.php](app/Model/SharingGroup.php)
- [app/View/Communities/index.ctp](app/View/Communities/index.ctp)
- [app/View/Communities/request_access.ctp](app/View/Communities/request_access.ctp)
- [app/View/Communities/request_access_email.ctp](app/View/Communities/request_access_email.ctp)
- [app/View/Communities/view.ctp](app/View/Communities/view.ctp)
- [app/View/Elements/genericElements/key.ctp](app/View/Elements/genericElements/key.ctp)
- [app/View/Elements/genericElements/viewMetaTable.ctp](app/View/Elements/genericElements/viewMetaTable.ctp)
- [app/View/Organisations/admin_add.ctp](app/View/Organisations/admin_add.ctp)
- [app/View/Organisations/index.ctp](app/View/Organisations/index.ctp)
- [app/View/Organisations/view.ctp](app/View/Organisations/view.ctp)
- [app/View/SharingGroups/add.ctp](app/View/SharingGroups/add.ctp)
- [app/View/SharingGroups/edit.ctp](app/View/SharingGroups/edit.ctp)
- [app/View/SharingGroups/index.ctp](app/View/SharingGroups/index.ctp)
- [app/View/SharingGroups/view.ctp](app/View/SharingGroups/view.ctp)
- [app/files/community-metadata/defaults.json](app/files/community-metadata/defaults.json)
- [tools/gen_website_communities.py](tools/gen_website_communities.py)

</details>



This page explains how Organizations and Sharing Groups function within MISP to control data sharing and access permissions. These components are core to MISP's information sharing model, allowing granular control over who can see what information.

## 1. Organizations in MISP

Organizations (`Organisation` model) represent the entities participating in the MISP instance. Every user in MISP must belong to exactly one organization [app/Model/Organisation.php:55-58]().

### 1.1 Organization Model and Logic
The `Organisation` model manages both local and remote entities. A key distinction is the `local` flag:
- **Local (1)**: Organizations that can have active users and create events on the current instance [app/View/Organisations/admin_add.ctp:16-18]().
- **Remote (0)**: Known external organizations used for sharing groups or attribution [app/Controller/OrganisationsController.php:30]().

```mermaid
classDiagram
    class Organisation {
        +int id
        +string uuid
        +string name
        +bool local
        +string nationality
        +string sector
        +json restricted_to_domain
        +beforeValidate()
        +beforeDelete()
    }
    class User {
        +int org_id
    }
    class Event {
        +int org_id
        +int orgc_id
    }
    Organisation "1" -- "*" User : hasMany
    Organisation "1" -- "*" Event : creates (orgc_id)
    Organisation "1" -- "*" Event : owns (org_id)
```
Sources: [app/Model/Organisation.php:9-102](), [app/Model/Organisation.php:121-153]()

### 1.2 The Orgc vs. Org Distinction
MISP distinguishes between the creator and the current owner of an event:
- **Orgc (Creator Organization)**: The organization that originally created the event. This is immutable during synchronization to preserve attribution [app/Model/Organisation.php:70-71]().
- **Org (Owner Organization)**: The organization currently "hosting" the event on the local instance. If an event is created locally, `org_id` and `orgc_id` are the same [app/Model/Organisation.php:72-75]().

Sources: [app/Model/Organisation.php:78-102]()

## 2. Sharing Groups

Sharing groups (`SharingGroup` model) provide fine-grained access control, allowing users to define specific lists of organizations and servers that can access data [app/Model/SharingGroup.php:12-22]().

### 2.1 Sharing Group Structure
A sharing group is composed of:
1.  **Organizations**: Specific entities allowed to see the data [app/Model/SharingGroup.php:48-52]().
2.  **Servers**: Specific MISP instances to which the data should be synchronized [app/Model/SharingGroup.php:53-57]().

```mermaid
graph LR
    subgraph "Sharing Group Entity Space"
        SG["SharingGroup Model"]
        SGO["SharingGroupOrg Model"]
        SGS["SharingGroupServer Model"]
        Org["Organisation Model"]
        Srv["Server Model"]
    end

    SG -->|"hasMany"| SGO
    SG -->|"hasMany"| SGS
    SGO -->|"belongsTo"| Org
    SGS -->|"belongsTo"| Srv
```
Sources: [app/Model/SharingGroup.php:47-72](), [app/Controller/SharingGroupsController.php:26-40]()

### 2.2 Roaming Mode
Sharing groups can operate in **Roaming Mode**. When enabled (`roaming = 1`), the event can be passed to any connected instance where the synchronization user belongs to an organization explicitly listed in the sharing group's organization list [app/View/SharingGroups/add.ctp:86-88]().

### 2.3 Authorization Logic
The `fetchAllAuthorised` function is the primary entry point for retrieving sharing groups a user is permitted to see. It calculates access based on the user's organization and role permissions [app/Model/SharingGroup.php:137-161]().

```php
// Authorization check snippet
$authorizedIds = $this->authorizedIds($user);
if ($id) {
    if (!in_array($id, $authorizedIds)) {
        return []; // user is not authorized
    }
    $conditions['SharingGroup.id'] = $id;
}
```
Sources: [app/Model/SharingGroup.php:139-151]()

## 3. Communities Feature

The Communities feature allows MISP instances to discover and join larger sharing ecosystems. Metadata for these communities is often stored in JSON format [app/files/community-metadata/defaults.json:1-17]().

### 3.1 Community Metadata
A community entry defines the "Hub" organization and the scope of sharing:
- **org_uuid**: The UUID of the organization running the community hub [app/files/community-metadata/defaults.json:5]().
- **url**: The landing page or sync entry point [app/files/community-metadata/defaults.json:8]().

Sources: [app/files/community-metadata/defaults.json:1-30]()

## 4. Implementation Details

### 4.1 Data Flow: Creating a Sharing Group
When a user creates a sharing group via the UI, the `SharingGroupsController::add` method handles the request. It captures the JSON blob representing the group's structure and persists it using `captureSG` [app/Controller/SharingGroupsController.php:42-52]().

```mermaid
sequenceDiagram
    participant U as User (UI)
    participant C as SharingGroupsController
    participant M as SharingGroup Model
    participant O as SharingGroupOrg
    participant S as SharingGroupServer

    U->>C: post(add)
    C->>M: save(SharingGroup)
    loop for each Org
        C->>O: create() & save()
    end
    loop for each Server
        C->>S: create() & save()
    end
    C->>U: redirect(view)
```
Sources: [app/Controller/SharingGroupsController.php:97-117](), [app/View/SharingGroups/add.ctp:50-98]()

### 4.2 Deletion Constraints
To maintain data integrity, an organization or sharing group cannot be deleted if it is still linked to active data:
- **Organizations**: Cannot be deleted if they have associated Users or Events [app/Model/Organisation.php:155-164]().
- **Sharing Groups**: Cannot be deleted if they are currently used by an Event, Attribute, Object, or EventReport [app/Model/SharingGroup.php:102-120]().

Sources: [app/Model/Organisation.php:157-163](), [app/Model/SharingGroup.php:104-118]()

---

# Page: Data Sharing and Integration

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

# Page: Server Synchronization

# Server Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [app/Console/Command/SchedulerWorkerShell.php](app/Console/Command/SchedulerWorkerShell.php)
- [app/Console/Command/ServerShell.php](app/Console/Command/ServerShell.php)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Controller/TasksController.php](app/Controller/TasksController.php)
- [app/Lib/Export/OpendataExport.php](app/Lib/Export/OpendataExport.php)
- [app/Lib/Tools/CurlClient.php](app/Lib/Tools/CurlClient.php)
- [app/Lib/Tools/RandomTool.php](app/Lib/Tools/RandomTool.php)
- [app/Lib/Tools/SyncTool.php](app/Lib/Tools/SyncTool.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/Model/Task.php](app/Model/Task.php)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Elements/Feeds/View/row_attribute.ctp](app/View/Elements/Feeds/View/row_attribute.ctp)
- [app/View/Elements/Feeds/View/row_object.ctp](app/View/Elements/Feeds/View/row_object.ctp)
- [app/View/Elements/Feeds/View/row_object_reference.ctp](app/View/Elements/Feeds/View/row_object_reference.ctp)
- [app/View/Elements/Feeds/View/row_object_referenced_by.ctp](app/View/Elements/Feeds/View/row_object_referenced_by.ctp)
- [app/View/Elements/Feeds/eventattribute.ctp](app/View/Elements/Feeds/eventattribute.ctp)
- [app/View/Elements/Servers/View/row_attribute.ctp](app/View/Elements/Servers/View/row_attribute.ctp)
- [app/View/Elements/Servers/View/row_object.ctp](app/View/Elements/Servers/View/row_object.ctp)
- [app/View/Elements/Servers/View/row_object_reference.ctp](app/View/Elements/Servers/View/row_object_reference.ctp)
- [app/View/Elements/Servers/View/row_object_referenced_by.ctp](app/View/Elements/Servers/View/row_object_referenced_by.ctp)
- [app/View/Elements/Servers/eventattribute.ctp](app/View/Elements/Servers/eventattribute.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Elements/serverRuleElements/pull.ctp](app/View/Elements/serverRuleElements/pull.ctp)
- [app/View/Elements/serverRuleElements/push.ctp](app/View/Elements/serverRuleElements/push.ctp)
- [app/View/Elements/serverRuleElements/rules_filtering_type.ctp](app/View/Elements/serverRuleElements/rules_filtering_type.ctp)
- [app/View/Elements/serverRuleElements/rules_widget.ctp](app/View/Elements/serverRuleElements/rules_widget.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/show_i_o_c_results.ctp](app/View/Events/show_i_o_c_results.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Feeds/preview_event.ctp](app/View/Feeds/preview_event.ctp)
- [app/View/Feeds/preview_index.ctp](app/View/Feeds/preview_index.ctp)
- [app/View/Servers/edit.ctp](app/View/Servers/edit.ctp)
- [app/View/Servers/index.ctp](app/View/Servers/index.ctp)
- [app/View/Servers/preview_event.ctp](app/View/Servers/preview_event.ctp)
- [app/View/Servers/preview_index.ctp](app/View/Servers/preview_index.ctp)
- [app/View/Tasks/add.ctp](app/View/Tasks/add.ctp)
- [app/View/Tasks/ajax/view_logs.ctp](app/View/Tasks/ajax/view_logs.ctp)
- [app/View/Tasks/index.ctp](app/View/Tasks/index.ctp)
- [app/composer.json](app/composer.json)
- [app/composer.phar](app/composer.phar)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)

</details>



**Purpose**: Server Synchronization enables MISP instances to share threat intelligence data with each other through bidirectional push and pull operations. This document covers the synchronization architecture, configuration, filtering mechanisms, and the technical implementation of event distribution between MISP servers.

For information about feed ingestion from external sources, see [Feed Management](#4.2). For STIX-based data exchange, see [STIX Import and Export](#4.3).

---

## Overview

Server synchronization allows MISP instances to form a distributed threat intelligence network. Each MISP instance can be configured as a sync server that either pushes events to remote instances, pulls events from remote instances, or both. The synchronization system respects access control policies, applies configurable filtering rules, and handles distribution levels to ensure data is shared appropriately.

**Sources**: [app/Model/Server.php:1-266](), [app/Controller/ServersController.php:1-105]()

---

## Architecture

The synchronization architecture centers on the `Server` model and `ServerSyncTool` class. The `Server` model manages server configuration and orchestrates sync operations, while `ServerSyncTool` handles HTTP communication with remote instances. Background jobs execute sync operations asynchronously.

### Synchronization Components

```mermaid
graph TB
    subgraph "Local MISP Instance"
        SC["ServersController"]
        SM["Server (Model)"]
        EM["Event (Model)"]
        SST["ServerSyncTool (Lib/Tools)"]
        BG["BackgroundJobsTool"]
        
        subgraph "Configuration"
            ServerRec["Server Record (DB Table: servers)"]
            PushRules["push_rules (JSON Field)"]
            PullRules["pull_rules (JSON Field)"]
        end
        
        subgraph "Caching"
            RedisCache["Redis Cache"]
            EventIndex["misp:event_index:{id}"]
            SightingsCache["misp:fetched_sightings:{id}"]
            EmptyEvents["misp:empty_events:{id}"]
        end
    end
    
    subgraph "Remote MISP Instance"
        RemoteAPI["REST API (EventsController)"]
        RemoteEvents["Events Data"]
    end
    
    SC --> SM
    SM --> SST
    SST --> RemoteAPI
    
    SM --> ServerRec
    ServerRec --> PushRules
    ServerRec --> PullRules
    
    SM --> BG
    BG --> RedisCache
    
    SST --> EM
    RemoteAPI --> RemoteEvents
    
    RemoteEvents --> EM
```

**Sources**: [app/Model/Server.php:16-57](), [app/Controller/ServersController.php:11-51](), [app/Model/Server.php:252-265](), [app/Lib/Tools/ServerSyncTool.php:1-50]()

---

## Server Configuration

### Server Record Structure

Each sync server is represented by a record in the `servers` table with the following key fields:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | varchar(255) | Human-readable server identifier |
| `url` | varchar(255) | Base URL of remote MISP instance |
| `authkey` | varbinary(255) | Encrypted API key for authentication |
| `org_id` | int | Local organization that owns this sync connection |
| `remote_org_id` | int | Remote organization identifier |
| `push` | boolean | Enable push synchronization |
| `pull` | boolean | Enable pull synchronization |
| `push_sightings` | boolean | Enable sighting synchronization |
| `push_rules` | text | JSON filter rules for push operations |
| `pull_rules` | text | JSON filter rules for pull operations |
| `self_signed` | boolean | Accept self-signed SSL certificates |
| `priority` | int | Sync execution order |

**Sources**: [app/Model/Server.php:60-132](), [app/Model/Server.php:235-246]()

### Filter Rules Format

Both `push_rules` and `pull_rules` use a JSON structure to define filtering criteria. These rules are processed by `Server::filterRulesToConditions()` and applied during event retrieval or insertion.

```json
{
  "tags": {
    "OR": ["tlp:white", "tlp:green"],
    "NOT": ["internal-only"]
  },
  "orgs": {
    "OR": ["org-uuid-1", "org-uuid-2"],
    "NOT": ["blocked-org-uuid"]
  },
  "type_attributes": {
    "NOT": ["comment", "other"]
  },
  "type_objects": {
    "NOT": ["internal-reference"]
  }
}
```

**Sources**: [app/Model/Server.php:326-408](), [app/Model/Server.php:1052-1200]()

---

## Pull Operations

### Pull Workflow

The `Server::pull()` method handles the retrieval of events from a remote server. It can be executed synchronously or as a background task.

```mermaid
sequenceDiagram
    participant User
    participant SC as ServersController
    participant SM as Server (Model)
    participant SST as ServerSyncTool
    participant Remote as Remote MISP
    participant EM as Event (Model)
    
    User->>SC: Initiate Pull (POST /servers/pull/{id})
    SC->>SM: pull(user, technique, server)
    
    SM->>SST: getEventIdsFromServer()
    SST->>Remote: GET /events/index (JSON)
    Remote-->>SST: Event UUIDs/IDs
    
    loop For each event
        SM->>SM: __pullEvent(eventId)
        SM->>SST: fetchEvent(eventId)
        SST->>Remote: GET /events/view/{id}
        Remote-->>SST: Event JSON
        
        SM->>SM: __updatePulledEventBeforeInsert()
        Note over SM: Apply pull_rules filters<br/>Adjust distribution levels
        
        SM->>EM: _add() or _edit()
    end
    
    SM-->>SC: Return results
    SC-->>User: Display summary
```

**Sources**: [app/Model/Server.php:597-690](), [app/Model/Server.php:539-583](), [app/Controller/ServersController.php:47]()

### Pull Techniques

The `pull()` method supports three techniques:
1. **Full Pull** (`"full"`): Retrieves all events from the remote server.
2. **Update Pull** (`"update"`): Fetches only events that already exist locally (by UUID intersection).
3. **Single Event Pull**: Pulls one specific event by ID or UUID.

**Sources**: [app/Model/Server.php:275-295]()

### Event Processing Before Insert

The `__updatePulledEventBeforeInsert()` method processes each pulled event to ensure it complies with local policies.

```mermaid
graph TB
    Start["Pulled Event"] --> SetLocked["Set locked = true"]
    SetLocked --> CheckInternal{"Internal Server?"}
    
    CheckInternal -->|No| AdjustDist["Adjust Distribution"]
    CheckInternal -->|Yes| SkipAdj["Preserve Distribution"]
    
    AdjustDist --> Community1["Community → Org Only"]
    Community1 --> Connected2["Connected → Community"]
    Connected2 --> FilterTypes{"Type Filtering?"}
    
    SkipAdj --> FilterTypes
    
    FilterTypes -->|Yes| FilterAttrs["Filter Attributes by Type"]
    FilterTypes -->|No| SetUser["Set local user_id"]
```

**Sources**: [app/Model/Server.php:304-414](), [app/Model/Server.php:420-451]()

---

## Push Operations

Push operations send local events to remote MISP instances. The system applies `push_rules` filters to determine which events should be synchronized.

### Push Filter Application

The `Server` model's `filterRulesToConditions()` method converts JSON filter rules into database query conditions. This is used in `EventsController::beforeFilter()` to limit the scope of events visible to the sync user during a push request.

**Sources**: [app/Model/Server.php:1052-1200](), [app/Controller/EventsController.php:74-79]()

---

## Distribution and Access Control

### Distribution Levels

MISP defines distribution levels that control sync behavior:

| Level | Constant | Name | Sync Behavior |
|-------|----------|------|---------------|
| 0 | `DISTRIBUTION_ORGANISATION` | Your organisation only | Not synced |
| 1 | `DISTRIBUTION_COMMUNITY` | This community only | Downgraded to 0 on pull (non-internal) |
| 2 | `DISTRIBUTION_CONNECTED` | Connected communities | Downgraded to 1 on pull (non-internal) |
| 3 | `DISTRIBUTION_ALL` | All communities | Preserved during sync |
| 4 | `DISTRIBUTION_SHARING_GROUP` | Sharing group | Synced if remote server is in sharing group |

**Sources**: [app/Model/Event.php:29-99](), [app/Model/Server.php:314-408]()

### Internal vs External Servers

**Internal Servers** are defined by matching the server's `org_id` with the local `MISP.host_org_id`. They preserve original distribution levels during sync. **External Servers** undergo distribution downgrading to prevent data leakage.

**Sources**: [app/Model/Server.php:314-324]()

---

## Caching Mechanisms

To improve performance, MISP utilizes Redis caching for sync operations:

1.  **Event Index Cache**: Stores remote server's event index (`misp:event_index:{server_id}`).
2.  **Empty Events Tracking**: Tracks events that were emptied by filtering rules to avoid redundant processing (`misp:empty_events:{server_id}`).
3.  **Fetched Sightings Cache**: Prevents duplicate retrieval of sightings.

**Sources**: [app/Model/Server.php:252-265](), [app/Model/Server.php:346-348](), [app/Model/Server.php:564-569]()

---

## ServerShell CLI Commands

The `ServerShell` provides a command-line interface for managing synchronization tasks.

| Command | Purpose |
|---------|---------|
| `cake Server pull [user_id] [server_id] [technique]` | Initiate a pull operation |
| `cake Server push [user_id] [server_id]` | Initiate a push operation |
| `cake Server testConnection [server_id]` | Test connectivity and auth to a remote server |

**Sources**: [app/Console/Command/ServerShell.php:1-100](), [app/Model/Server.php:193-199]()

---

## Protected Events and Validation

MISP supports cryptographically protected events. During synchronization, the system validates the PGP signature of incoming events if they are marked as protected. If the signature validation fails, the event is rejected.

**Sources**: [app/Model/Server.php:479-484](), [app/Model/Server.php:506-511]()

---

# Page: Feed Management

# Feed Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/FeedsController.php](app/Controller/FeedsController.php)
- [app/Model/Feed.php](app/Model/Feed.php)
- [app/View/Elements/Feeds/View/row_attribute.ctp](app/View/Elements/Feeds/View/row_attribute.ctp)
- [app/View/Elements/Feeds/View/row_object.ctp](app/View/Elements/Feeds/View/row_object.ctp)
- [app/View/Elements/Feeds/View/row_object_reference.ctp](app/View/Elements/Feeds/View/row_object_reference.ctp)
- [app/View/Elements/Feeds/View/row_object_referenced_by.ctp](app/View/Elements/Feeds/View/row_object_referenced_by.ctp)
- [app/View/Elements/Feeds/eventattribute.ctp](app/View/Elements/Feeds/eventattribute.ctp)
- [app/View/Elements/Servers/View/row_attribute.ctp](app/View/Elements/Servers/View/row_attribute.ctp)
- [app/View/Elements/Servers/View/row_object.ctp](app/View/Elements/Servers/View/row_object.ctp)
- [app/View/Elements/Servers/View/row_object_reference.ctp](app/View/Elements/Servers/View/row_object_reference.ctp)
- [app/View/Elements/Servers/View/row_object_referenced_by.ctp](app/View/Elements/Servers/View/row_object_referenced_by.ctp)
- [app/View/Elements/Servers/eventattribute.ctp](app/View/Elements/Servers/eventattribute.ctp)
- [app/View/Elements/genericElements/Form/Fields/checkboxField.ctp](app/View/Elements/genericElements/Form/Fields/checkboxField.ctp)
- [app/View/Elements/genericElements/Form/Fields/divField.ctp](app/View/Elements/genericElements/Form/Fields/divField.ctp)
- [app/View/Elements/genericElements/Form/Fields/dropdownField.ctp](app/View/Elements/genericElements/Form/Fields/dropdownField.ctp)
- [app/View/Elements/genericElements/Form/Fields/genericField.ctp](app/View/Elements/genericElements/Form/Fields/genericField.ctp)
- [app/View/Elements/genericElements/Form/Fields/headersField.ctp](app/View/Elements/genericElements/Form/Fields/headersField.ctp)
- [app/View/Elements/genericElements/Form/Fields/pullRulesField.ctp](app/View/Elements/genericElements/Form/Fields/pullRulesField.ctp)
- [app/View/Elements/genericElements/Form/fieldScaffold.ctp](app/View/Elements/genericElements/Form/fieldScaffold.ctp)
- [app/View/Elements/genericElements/Form/genericForm.ctp](app/View/Elements/genericElements/Form/genericForm.ctp)
- [app/View/Elements/genericElements/Form/submitButton.ctp](app/View/Elements/genericElements/Form/submitButton.ctp)
- [app/View/Events/show_i_o_c_results.ctp](app/View/Events/show_i_o_c_results.ctp)
- [app/View/Feeds/add.ctp](app/View/Feeds/add.ctp)
- [app/View/Feeds/compare_feeds.ctp](app/View/Feeds/compare_feeds.ctp)
- [app/View/Feeds/index.ctp](app/View/Feeds/index.ctp)
- [app/View/Feeds/preview_event.ctp](app/View/Feeds/preview_event.ctp)
- [app/View/Feeds/preview_index.ctp](app/View/Feeds/preview_index.ctp)
- [app/View/Servers/preview_event.ctp](app/View/Servers/preview_event.ctp)
- [app/View/Servers/preview_index.ctp](app/View/Servers/preview_index.ctp)
- [app/View/Users/hotp.ctp](app/View/Users/hotp.ctp)
- [app/View/Users/otp.ctp](app/View/Users/otp.ctp)

</details>



Feed Management in MISP enables the ingestion of threat intelligence from external data sources. Feeds provide a mechanism to import indicators of compromise (IOCs) and structured threat data from third-party providers, open-source threat feeds, or custom data sources without establishing full bidirectional synchronization. This allows MISP instances to continuously enrich their threat intelligence databases with external data.

For synchronizing threat intelligence between MISP instances with full bidirectional capabilities, see [Server Synchronization](#4.1). For information on the REST API used to access feed data programmatically, see [REST API](#4.4).

## Feed Types and Data Formats

MISP supports three distinct feed formats, each designed for different data source types and use cases. The feed type is specified in the `source_format` field [app/Model/Feed.php:56-66]().

### MISP Format Feeds

MISP format feeds are structured feeds that follow the native MISP event format. These feeds consist of a manifest file (`manifest.json`) that indexes available events by UUID, and individual JSON files containing complete MISP events.

**Structure:**
- `manifest.json` - Maps event UUIDs to metadata (timestamp, organization, tags)
- `{event-uuid}.json` - Individual event files in MISP JSON format
- `hashes.csv` - Optional file containing attribute values for correlation caching

MISP feeds preserve the full semantic structure of events including:
- Attributes with categories, types, and IDS flags
- MISP Objects with their templates
- Tags and galaxy clusters
- Event metadata (threat level, analysis, distribution)

The manifest is retrieved and compared against local events to determine which events need to be added or updated [app/Model/Feed.php:218-250]().

### Freetext Feeds

Freetext feeds contain unstructured text data from which IOCs are automatically extracted using the `ComplexTypeTool`. This format is suitable for feeds that provide raw indicator lists without structured metadata.

The `ComplexTypeTool` parses the text to identify:
- IP addresses (IPv4/IPv6)
- Domain names
- URLs
- Email addresses
- File hashes (MD5, SHA1, SHA256)
- Other attribute types based on pattern matching

Extracted indicators are assigned default categories and IDS flags based on their type [app/Model/Feed.php:432-465]().

### CSV Format Feeds

CSV feeds provide structured tabular data where specific columns contain attribute values. The feed configuration specifies which columns to parse and what delimiter to use.

**Configuration Parameters:**
- `settings.csv.value` - Column positions to extract (e.g., "2,3,4") [app/View/Feeds/add.ctp:109-115]()
- `settings.csv.delimiter` - Field separator character (default: ",") [app/View/Feeds/add.ctp:117-124]()

Each extracted value becomes an attribute with type and category determined by the `ComplexTypeTool` [app/Model/Feed.php:110-124]().

**Feed Type Decision Flow:**

```mermaid
flowchart TD
    Start["Feed URL"] --> CheckFormat{"source_format?"}
    CheckFormat -->|"misp"| MISPFlow["Download manifest.json"]
    CheckFormat -->|"freetext"| FreetextFlow["Download raw text"]
    CheckFormat -->|"csv"| CSVFlow["Download CSV file"]
    
    MISPFlow --> ParseManifest["Parse manifest<br/>Map UUIDs to metadata"]
    ParseManifest --> CompareLocal["Compare with local events<br/>getNewEventUuids()"]
    CompareLocal --> FetchEvents["Fetch individual<br/>{uuid}.json files"]
    FetchEvents --> CreateEvent["Create/Update Events<br/>Full MISP structure"]
    
    FreetextFlow --> ComplexTool1["ComplexTypeTool<br/>Extract IOCs"]
    ComplexTool1 --> CreateAttrs1["Create Attributes<br/>Auto-categorize"]
    
    CSVFlow --> ParseCSV["Parse CSV<br/>Extract value columns"]
    ParseCSV --> ComplexTool2["ComplexTypeTool<br/>Type detection"]
    ComplexTool2 --> CreateAttrs2["Create Attributes<br/>Auto-categorize"]
    
    CreateEvent --> Done["Events in MISP"]
    CreateAttrs1 --> Done
    CreateAttrs2 --> Done
```

Sources: [app/Model/Feed.php:56-66](), [app/Model/Feed.php:218-250](), [app/Model/Feed.php:432-465](), [app/Controller/FeedsController.php:720-727]()

## Feed Configuration

Feeds are configured through the `Feed` model with extensive settings controlling behavior, access, and data handling [app/Model/Feed.php:10-54]().

### Core Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Display name for the feed [app/Model/Feed.php:41-44]() |
| `provider` | string | Name of the content provider [app/Model/Feed.php:40]() |
| `url` | string | Feed URL or local file path [app/Model/Feed.php:37-39]() |
| `source_format` | enum | Feed type: `misp`, `freetext`, or `csv` [app/Model/Feed.php:56-66]() |
| `input_source` | enum | `network` or `local` (file system) [app/Model/Feed.php:49-52]() |
| `enabled` | boolean | Enable automatic pulling [app/View/Feeds/add.ctp:9-13]() |
| `caching_enabled` | boolean | Enable Redis correlation cache [app/View/Feeds/add.ctp:14-18]() |
| `distribution` | integer | Distribution level for created events/attributes [app/Controller/FeedsController.php:143-145]() |
| `sharing_group_id` | integer | Sharing group if distribution = 4 [app/Model/Feed.php:21-25]() |
| `tag_id` | integer | Default tag to apply to all imported data [app/Model/Feed.php:26-29]() |
| `tag_collection_id` | integer | Tag collection to apply [app/Controller/FeedsController.php:117-127]() |
| `publish` | boolean | Auto-publish imported events [app/View/Feeds/add.ctp:133-138]() |
| `override_ids` | boolean | Force IDS flag to false on all attributes [app/View/Feeds/add.ctp:140-145]() |
| `delta_merge` | boolean | Merge updates (add new, remove revoked) [app/View/Feeds/add.ctp:147-152]() |
| `fixed_event` | boolean | Import to single event or create new events [app/View/Feeds/add.ctp:93-99]() |
| `event_id` | integer | Target event ID if `fixed_event` = true [app/Model/Feed.php:45-48]() |
| `rules` | JSON | Filter rules for selective ingestion [app/Model/Feed.php:68-84]() |
| `settings` | JSON | Format-specific settings [app/View/Feeds/add.ctp:109-131]() |
| `headers` | string | HTTP headers for authenticated feeds [app/View/Feeds/add.ctp:76-82]() |
| `orgc_id` | integer | Creator organization for freetext/CSV feeds [app/Model/Feed.php:30-33]() |
| `lock_events` | boolean | Lock events created from feed [app/View/Feeds/add.ctp:35-39]() |
| `lookup_visible` | boolean | Show feed correlations to non-admin users [app/View/Feeds/add.ctp:20-24]() |

Sources: [app/Model/Feed.php:10-54](), [app/View/Feeds/add.ctp:8-196](), [app/Controller/FeedsController.php:143-145]()

### Input Sources

MISP supports two input source types controlled by the `input_source` field [app/Model/Feed.php:113-132]():

**Network Sources:**
- Feeds fetched via HTTP/HTTPS
- Support for custom headers (authentication, API keys) [app/View/Feeds/add.ctp:76-82]()
- Support for ETags and caching to minimize bandwidth

**Local Sources:**
- Feeds read from local file system
- Path specified in `url` field [app/Model/Feed.php:134-153]()
- For MISP feeds: path must point to directory containing manifest
- For freetext/CSV feeds: path must point to file
- Can be disabled via `Security.disable_local_feed_access` configuration [app/Model/Feed.php:116-129]()

The validation logic ensures paths exist and are accessible [app/Model/Feed.php:134-153]():

```mermaid
flowchart LR
    ValidateURL["urlOrExistingFilepath()"] --> CheckSource{"input_source?"}
    CheckSource -->|"network"| ValidateHTTP["FILTER_VALIDATE_URL"]
    CheckSource -->|"local"| CheckFormat{"source_format?"}
    
    CheckFormat -->|"misp"| CheckDir["is_dir(path)?"]
    CheckFormat -->|"freetext/csv"| CheckFile["file_exists(path)?"]
    
    CheckDir -->|"false"| ErrorDir["Error: Not a directory"]
    CheckFile -->|"false"| ErrorFile["Error: File not found"]
    
    ValidateHTTP --> OK["Validation OK"]
    CheckDir -->|"true"| OK
    CheckFile -->|"true"| OK
```

Sources: [app/Model/Feed.php:113-153](), [app/View/Feeds/add.ctp:55-66]()

### Fixed Event vs. Dynamic Event Creation

The `fixed_event` setting determines whether feed data is imported into a single persistent event or creates new events on each pull [app/View/Feeds/add.ctp:93-99]():

**Fixed Event (fixed_event = 1):**
- All attributes/objects imported to a single event specified by `event_id` [app/Model/Feed.php:45-48]()
- Suitable for freetext and CSV feeds that represent continuous indicator streams
- Event grows over time as new indicators are added
- If `event_id` is 0, MISP creates a new event on first pull

**Dynamic Events (fixed_event = 0):**
- Only applicable to MISP format feeds
- Each feed event creates a separate local event
- Maintains event structure and metadata from source
- Updates existing events when source event timestamps change

Sources: [app/View/Feeds/add.ctp:93-107](), [app/Model/Feed.php:45-48]()

### Feed Settings JSON Structure

The `settings` field stores format-specific configuration as JSON [app/View/Feeds/add.ctp:109-131]():

```json
{
  "csv": {
    "value": "2,3,4",
    "delimiter": ","
  },
  "freetext": {},
  "common": {
    "excluderegex": "/^https:\\/\\/excludedomain\\.com/i"
  },
  "disable_correlation": false,
  "unpublish_event": false
}
```

**Common Settings:**
- `excluderegex` - PCRE regex pattern to exclude matching values [app/View/Feeds/add.ctp:126-131]()
- `disable_correlation` - Disable correlation for imported attributes [app/View/Feeds/add.ctp:25-28]()
- `unpublish_event` - Keep imported events unpublished [app/View/Feeds/add.ctp:30-33]()

Sources: [app/View/Feeds/add.ctp:25-131]()

## Feed Pull Rules and Filtering

Feed pull rules enable selective ingestion of events based on tags, organizations, and timestamps. Rules are stored as JSON in the `rules` field [app/Model/Feed.php:68-84]().

### Rule Structure

```json
{
  "tags": {
    "OR": ["tlp:white", "tlp:green"],
    "NOT": ["false-positive"]
  },
  "orgs": {
    "OR": ["org-uuid-1", "org-uuid-2"],
    "NOT": ["untrusted-org-uuid"]
  },
  "url_params": "{\"timestamp\": \"30d\", \"publish_timestamp\": \"7d\"}"
}
```

**Rule Logic:**
- **OR Rules:** Event must match at least one value (allowlist) [app/Model/Feed.php:172-176]()
- **NOT Rules:** Event must not match any value (blocklist) [app/Model/Feed.php:177-181]()
- Rules are evaluated with AND logic between categories
- Empty rule arrays are ignored (no filtering applied)

### Rule Evaluation Flow

```mermaid
flowchart TD
    Event["Event from Feed"] --> CheckTagOR{"tags.OR<br/>not empty?"}
    CheckTagOR -->|"yes"| EvalTagOR{"Event has<br/>matching tag?"}
    CheckTagOR -->|"no"| CheckTagNOT
    EvalTagOR -->|"no"| Blocked["Event Blocked"]
    EvalTagOR -->|"yes"| CheckTagNOT{"tags.NOT<br/>not empty?"}
    
    CheckTagNOT -->|"yes"| EvalTagNOT{"Event has<br/>blocked tag?"}
    CheckTagNOT -->|"no"| CheckOrgOR
    EvalTagNOT -->|"yes"| Blocked
    EvalTagNOT -->|"no"| CheckOrgOR{"orgs.OR<br/>not empty?"}
    
    CheckOrgOR -->|"yes"| EvalOrgOR{"Orgc UUID/name<br/>in allowlist?"}
    CheckOrgOR -->|"no"| CheckOrgNOT
    EvalOrgOR -->|"no"| Blocked
    EvalOrgOR -->|"yes"| CheckOrgNOT{"orgs.NOT<br/>not empty?"}
    
    CheckOrgNOT -->|"yes"| EvalOrgNOT{"Orgc UUID/name<br/>in blocklist?"}
    CheckOrgNOT -->|"no"| CheckURL
    EvalOrgNOT -->|"yes"| Blocked
    EvalOrgNOT -->|"no"| CheckURL{"url_params<br/>defined?"}
    
    CheckURL -->|"yes"| EvalTimestamp{"Event timestamp<br/>>= threshold?"}
    CheckURL -->|"no"| Allowed["Event Allowed"]
    EvalTimestamp -->|"no"| Blocked
    EvalTimestamp -->|"yes"| Allowed
```

Sources: [app/Model/Feed.php:164-207]()

### Tag-Based Rules

Tag rules filter events based on tags attached to the event [app/Model/Feed.php:172-181]():

- **OR Logic:** Event must have at least one tag from the OR list [app/Model/Feed.php:172-176]()
- **NOT Logic:** Event must not have any tag from the NOT list [app/Model/Feed.php:177-181]()
- Supports event-level tags extracted from manifest or JSON [app/Model/Feed.php:166-169]()

### Organization-Based Rules

Organization rules filter by the event creator organization (`Orgc`) [app/Model/Feed.php:184-194]():

- Matching against both `Orgc.uuid` and `Orgc.name` [app/Model/Feed.php:185]()
- OR list: Event's Orgc must be in the list [app/Model/Feed.php:184-189]()
- NOT list: Event's Orgc must not be in the list [app/Model/Feed.php:190-194]()

### URL Parameter Rules

URL parameter rules provide timestamp-based filtering [app/Model/Feed.php:197-206]():

**Supported Parameters:**
- `timestamp` - Filter by event modification timestamp [app/Model/Feed.php:81]()
- `publish_timestamp` - Filter by event publication timestamp [app/Model/Feed.php:82]()

**Timestamp Handling:**
- Threshold check: `if ($event['timestamp'] < $timestamp) return false;` [app/Model/Feed.php:201-203]()

Sources: [app/Model/Feed.php:68-84](), [app/Model/Feed.php:164-207](), [app/View/Elements/genericElements/Form/Fields/pullRulesField.ctp:1-82]()

## Feed Fetching Operations

### Manual and Background Fetching

Feed fetching can be triggered manually or scheduled as background jobs [app/Controller/FeedsController.php:524-597]():

**Manual Fetch:**
- Initiated through web UI or API call to `/feeds/fetchFromFeed/{feedId}`
- Executes synchronously if background jobs disabled

**Background Fetch:**
- Queued via `BackgroundJobsTool` when `MISP.background_jobs` enabled [app/Controller/FeedsController.php:545-568]()
- Progress tracking via `Job` model

```mermaid
sequenceDiagram
    participant User
    participant Controller as FeedsController
    participant Job as JobModel
    participant BGJobs as BackgroundJobsTool
    participant Model as FeedModel
    
    User->>Controller: fetchFromFeed(feedId)
    
    alt Background Jobs Enabled
        Controller->>Job: createJob('fetch_feeds')
        Controller->>BGJobs: enqueue(fetchFeed, userId, feedId, jobId)
        Controller-->>User: "Pull queued"
        
        BGJobs->>Model: downloadFromFeedInitiator()
    else No Background Jobs
        Controller->>Model: downloadFromFeedInitiator()
        Model-->>Controller: result
        Controller-->>User: "Fetch completed"
    end
```

Sources: [app/Controller/FeedsController.php:524-597]()

### MISP Feed Pull Process

For MISP format feeds, the pull process is manifest-driven [app/Model/Feed.php:218-250]():

**Step 1: Manifest Retrieval**
The manifest is downloaded and parsed to determine which events need updating [app/Model/Feed.php:218-225]().

**Step 2: Comparison**
The `getNewEventUuids()` method compares manifest entries with local events [app/Model/Feed.php:218-250]().

**Step 3: Event Download**
Individual event files are fetched and processed based on the comparison result.

Sources: [app/Model/Feed.php:218-250]()

## Feed Caching and Correlation

Feed caching enables correlation lookups without importing feed data into the MISP database [app/Model/Feed.php:258-273]().

### Redis Cache Architecture

Feed caches are stored in Redis. The process involves hashing values and updating combined sets [app/Model/Feed.php:1314-1518]().

### Correlation Lookup Implementation

When viewing an event, MISP checks attributes against cached feeds [app/Model/Feed.php:519-696]():

**Lookup Process:**
1. Batch check attribute values against Redis sets.
2. Identify hits and resolve specific feed sources.
3. Attach feed metadata to the attribute for UI display.

Sources: [app/Model/Feed.php:519-696](), [app/Model/Feed.php:1314-1518]()

## Feed Coverage and Overlap Analysis

MISP provides tools to analyze overlap between feeds, helping administrators understand redundancy [app/Controller/FeedsController.php:181-190]().

### Coverage Calculation

The `getFeedCoverage()` method calculates what percentage of one feed's indicators are present in other feeds [app/Model/Feed.php:1608-1657]():

**Algorithm:**
1. Get all cached values from source feed.
2. For each comparison feed, count matching values.
3. Calculate percentage overlap.

The coverage view displays a color-coded matrix [app/View/Feeds/compare_feeds.ctp:1-104]():
- Green: <= 5% overlap [app/View/Feeds/compare_feeds.ctp:66]()
- Orange: <= 50% overlap [app/View/Feeds/compare_feeds.ctp:67]()
- Red: > 50% overlap [app/View/Feeds/compare_feeds.ctp:68]()

Sources: [app/Model/Feed.php:1608-1657](), [app/View/Feeds/compare_feeds.ctp:1-104]()

## Feed Preview and Exploration

Users can preview feed content before importing it [app/Controller/FeedsController.php:702-727]().

### MISP Feed Preview
Displays the manifest with event listings, creator org, and tags [app/View/Feeds/preview_index.ctp:1-100]().

### Freetext/CSV Feed Preview
Shows extracted indicators, assigned types, and correlations with existing data [app/Controller/FeedsController.php:793-834]().

Sources: [app/Controller/FeedsController.php:702-834](), [app/View/Feeds/preview_index.ctp:1-100](), [app/View/Feeds/preview_event.ctp:1-95]()

## Default Feeds

MISP includes a curated list of default feeds that can be loaded with pre-configured metadata [app/Controller/FeedsController.php:45-57]().

- Endpoint: `/feeds/loadDefaultFeeds` (POST) [app/Controller/FeedsController.php:45]()
- Imports metadata from the MISP project repository.

Sources: [app/Controller/FeedsController.php:45-57]()

## Security Considerations

### Access Control
Feed credentials (headers) are masked in responses for non-site-admins [app/Controller/FeedsController.php:154-159]().

### Local File Access
Local feed access can be disabled via `Security.disable_local_feed_access` [app/Model/Feed.php:116-129]().

Sources: [app/Model/Feed.php:116-129](), [app/Controller/FeedsController.php:154-159]()

---

# Page: STIX Import and Export

# STIX Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [INSTALL/MYSQL.sql](INSTALL/MYSQL.sql)
- [INSTALL/POSTGRESQL-data-initial.sql](INSTALL/POSTGRESQL-data-initial.sql)
- [INSTALL/POSTGRESQL-structure.sql](INSTALL/POSTGRESQL-structure.sql)
- [app/Controller/TaxiiServersController.php](app/Controller/TaxiiServersController.php)
- [app/Lib/Export/OpendataExport.php](app/Lib/Export/OpendataExport.php)
- [app/Lib/Export/Stix1Export.php](app/Lib/Export/Stix1Export.php)
- [app/Lib/Export/Stix2Export.php](app/Lib/Export/Stix2Export.php)
- [app/Lib/Export/StixExport.php](app/Lib/Export/StixExport.php)
- [app/Lib/Tools/CurlClient.php](app/Lib/Tools/CurlClient.php)
- [app/Lib/Tools/RandomTool.php](app/Lib/Tools/RandomTool.php)
- [app/Lib/Tools/SyncTool.php](app/Lib/Tools/SyncTool.php)
- [app/Model/AppModel.php](app/Model/AppModel.php)
- [app/Model/TaxiiServer.php](app/Model/TaxiiServer.php)
- [app/Test/CollectionCaptureTest.php](app/Test/CollectionCaptureTest.php)
- [app/View/Events/ajax/importChoice.ctp](app/View/Events/ajax/importChoice.ctp)
- [app/View/Events/import_module.ctp](app/View/Events/import_module.ctp)
- [app/View/Events/upload_stix.ctp](app/View/Events/upload_stix.ctp)
- [app/View/TaxiiServers/add.ctp](app/View/TaxiiServers/add.ctp)
- [app/View/TaxiiServers/index.ctp](app/View/TaxiiServers/index.ctp)
- [app/View/TaxiiServers/view.ctp](app/View/TaxiiServers/view.ctp)
- [app/composer.json](app/composer.json)
- [app/composer.phar](app/composer.phar)
- [app/files/scripts/misp2stix.py](app/files/scripts/misp2stix.py)
- [app/files/scripts/misp_framing.py](app/files/scripts/misp_framing.py)
- [app/files/scripts/stix2/misp2stix2.py](app/files/scripts/stix2/misp2stix2.py)
- [app/files/scripts/stix2/stix2misp.py](app/files/scripts/stix2/stix2misp.py)
- [app/files/scripts/stix2misp.py](app/files/scripts/stix2misp.py)
- [app/files/scripts/stix2misp_mapping.py](app/files/scripts/stix2misp_mapping.py)
- [app/files/scripts/taxii/taxii_push.py](app/files/scripts/taxii/taxii_push.py)
- [db_schema.json](db_schema.json)
- [docs/collection_sync_progress.md](docs/collection_sync_progress.md)

</details>



This document provides a detailed explanation of MISP's STIX (Structured Threat Information eXpression) integration capabilities. STIX is a standardized language and serialization format used for exchanging cyber threat intelligence (CTI) between security systems. MISP supports bidirectional conversion between its native format and various versions of STIX, enabling interoperability with other threat intelligence platforms and tools.

For information about REST API integration, see [REST API](#4.4).

## Overview

MISP provides comprehensive integration with STIX, supporting both import and export operations for STIX 1.x (1.1.1, 1.2) and STIX 2.x (2.0, 2.1) formats. This allows organizations to exchange threat intelligence with platforms that utilize STIX as their primary format.

```mermaid
flowchart TD
    subgraph "MISP Platform"
        MISPEvent["MISP Event"]
        MISPAttribute["MISP Attribute"]
        MISPObject["MISP Object"]
        MISPGalaxy["MISP Galaxy"]
    end
    
    subgraph "STIX Format"
        STIX1["STIX 1.x (1.1.1, 1.2)"]
        STIX2["STIX 2.x (2.0, 2.1)"]
    end
    
    MISPEvent -- "Export to" --> STIX1 & STIX2
    STIX1 & STIX2 -- "Import to" --> MISPEvent
    
    MISPEvent <--> MISPAttribute
    MISPEvent <--> MISPObject
    MISPEvent <--> MISPGalaxy
```

Sources: [app/Lib/Export/StixExport.php:7-127](), [app/Lib/Export/Stix1Export.php:3-10](), [app/Lib/Export/Stix2Export.php:3-9]()

## Supported STIX Versions

MISP supports the following STIX versions:

| STIX Version | Format Support | Export Class | Default |
|--------------|----------------|--------------|---------|
| 1.1.1        | XML, JSON      | Stix1Export  | Yes (STIX 1.x) |
| 1.2          | XML, JSON      | Stix1Export  | No      |
| 2.0          | JSON           | Stix2Export  | No      |
| 2.1          | JSON           | Stix2Export  | Yes (STIX 2.x) |

Sources: [app/Lib/Export/Stix1Export.php:7-8](), [app/Lib/Export/Stix2Export.php:6-8]()

## Conversion Architecture

MISP's STIX integration uses a combination of PHP and Python components. The PHP classes manage the interface with MISP, while Python scripts perform the actual format conversion using the `misp-stix` library.

```mermaid
flowchart TD
    subgraph "PHP_Space"
        direction TB
        StixExport["StixExport (Base Class)"]
        Stix1Export["Stix1Export"]
        Stix2Export["Stix2Export"]
        
        StixExport --> Stix1Export
        StixExport --> Stix2Export
    end
    
    subgraph "Python_Space"
        misp2stix["misp2stix.py (STIX 1.x)"]
        stix2misp["stix2misp.py (STIX 1.x)"]
        misp2stix2["misp2stix2.py (STIX 2.x)"]
        stix2misp2["stix2/stix2misp.py (STIX 2.x)"]
        misp_framing["misp_framing.py"]
    end
    
    Stix1Export -- "Executes" --> misp2stix
    Stix1Export -- "Executes" --> misp_framing
    Stix2Export -- "Executes" --> misp2stix2
    Stix2Export -- "Executes" --> misp_framing
    
    Events[/"MISP Events"/] -- "Input" --> Stix1Export & Stix2Export
    misp2stix & misp2stix2 -- "Output" --> STIXFiles[/"STIX Files"/]
```

Sources: [app/Lib/Export/StixExport.php:7-10](), [app/Lib/Export/Stix1Export.php:3-10](), [app/Lib/Export/Stix2Export.php:3-9](), [app/files/scripts/misp2stix.py:58-173](), [app/files/scripts/stix2/misp2stix2.py:48-84](), [app/files/scripts/misp_framing.py:1-20]()

## MISP to STIX Conversion

### MISP to STIX 2.x

The conversion from MISP to STIX 2.x is handled by the `misp2stix2.py` script, which is invoked by the `Stix2Export` PHP class.

```mermaid
sequenceDiagram
    participant User
    participant MISP as MISP Web Interface
    participant Stix2Export as Stix2Export PHP Class
    participant misp2stix2 as misp2stix2.py
    participant misp_framing as misp_framing.py
    
    User->>MISP: Request STIX 2.x export
    MISP->>Stix2Export: Initialize export
    Stix2Export->>Stix2Export: Create temporary file with MISP data
    Stix2Export->>misp2stix2: Execute with MISP data file
    misp2stix2->>misp2stix2: Parse MISP JSON
    misp2stix2->>misp2stix2: Convert to STIX 2.x objects
    misp2stix2-->>Stix2Export: Return STIX 2.x content
    Stix2Export->>misp_framing: Get STIX bundle framing
    misp_framing-->>Stix2Export: Return header, separator, footer
    Stix2Export->>Stix2Export: Assemble final STIX bundle
    Stix2Export-->>MISP: Return STIX file
    MISP-->>User: Deliver STIX file
```

Sources: [app/Lib/Export/Stix2Export.php:20-42](), [app/files/scripts/stix2/misp2stix2.py:59-82]()

### MISP to STIX 1.x

The conversion from MISP to STIX 1.x is similar but uses the `misp2stix.py` script and the `Stix1Export` PHP class.

Sources: [app/Lib/Export/Stix1Export.php:24-41](), [app/files/scripts/misp2stix.py:78-99]()

## STIX to MISP Conversion

### STIX 2.x to MISP

The conversion from STIX 2.x to MISP is handled by the `stix2misp.py` script in the `stix2` directory.

```mermaid
sequenceDiagram
    participant User
    participant UI as MISP Upload Interface
    participant Controller as EventsController
    participant stix2misp as stix2/stix2misp.py (STIX 2.x)
    
    User->>UI: Upload STIX 2.x file with options
    UI->>Controller: Submit file and options
    Controller->>Controller: Save uploaded file
    Controller->>stix2misp: Execute with file path and options
    stix2misp->>stix2misp: Parse STIX 2.x bundle
    stix2misp->>stix2misp: Detect if from MISP
    alt STIX from MISP
        stix2misp->>stix2misp: Use InternalSTIX2toMISPParser
    else External STIX
        stix2misp->>stix2misp: Use ExternalSTIX2toMISPParser
    end
    stix2misp->>stix2misp: Convert to MISP Event
    stix2misp-->>Controller: Return MISP Event JSON
    Controller->>Controller: Create MISP Event
    Controller-->>User: Display new Event
```

Sources: [app/files/scripts/stix2/stix2misp.py:79-113](), [app/View/Events/upload_stix.ctp:7-134]()

### STIX 1.x to MISP

The conversion from STIX 1.x to MISP is handled by the `stix2misp.py` script in the root scripts directory.

Sources: [app/files/scripts/stix2misp.py:66-170](), [app/View/Events/upload_stix.ctp:7-134]()

## Type Mappings

The conversion between MISP and STIX relies on mappings between MISP attribute types and STIX object types. These mappings are defined in the `stix2misp_mapping.py` file.

### MISP Attribute Types to STIX

| MISP Attribute Type | STIX Object Type |
|---------------------|------------------|
| ip-src, ip-dst | AddressObjectType |
| email, email-src, email-dst | EmailMessageObjectType |
| domain, hostname | DomainNameObjectType |
| url | URIObjectType |
| filename | FileObjectType |
| md5, sha1, sha256 | FileObjectType (with hash) |
| mutex | MutexObjectType |
| regkey | WindowsRegistryKeyObjectType |
| x509-fingerprint-sha1 | X509CertificateObjectType |
| user-agent | HTTPSessionObjectType |

Sources: [app/files/scripts/stix2misp_mapping.py:6-37]()

### STIX Objects to MISP Objects

| STIX Object Type | MISP Object Type |
|------------------|------------------|
| Account | credential |
| AutonomousSystem | asn |
| EmailMessage | email |
| NetworkConnection | network-connection |
| NetworkSocket | network-socket |
| Process | process |
| UserAccount | user-account |
| x509Certificate | x509 |
| Whois | whois |

Sources: [app/files/scripts/stix2misp_mapping.py:109-122]()

## Import Interface

MISP provides a user interface for importing STIX files, accessible through the Events menu. This interface allows users to upload STIX files and configure various import options.

```mermaid
flowchart TD
    subgraph "STIX_Import_Interface"
        UploadForm["upload_stix.ctp"]
        DistributionSetting["distribution"]
        SharingGroup["sharing_group_id"]
        PublishOption["publish"]
        ContextualDataOption["force-contextual-data"]
        GalaxiesOption["galaxies-as-tags"]
        ClusterDistribution["cluster-distribution"]
    end
    
    User -- "Uploads STIX file" --> UploadForm
    User -- "Configures" --> DistributionSetting
    DistributionSetting -- "If set to 4" --> SharingGroup
    User -- "Configures" --> PublishOption
    User -- "Configures" --> ContextualDataOption
    User -- "Configures" --> GalaxiesOption
    GalaxiesOption -- "If set to create" --> ClusterDistribution
    
    UploadForm -- "Submit" --> ImportProcess["EventsController::upload_stix()"]
    ImportProcess -- "Creates" --> MISPEvent["MISP Event"]
```

Sources: [app/View/Events/upload_stix.ctp:7-134]()

## Command-line Tools

### MISP to STIX 2.x (misp2stix2.py)

Sources: [app/files/scripts/stix2/misp2stix2.py:85-113]()

### STIX 2.x to MISP (stix2misp.py)

Sources: [app/files/scripts/stix2/stix2misp.py:120-157]()

### MISP to STIX 1.x (misp2stix.py)

Sources: [app/files/scripts/misp2stix.py:174-193]()

## TAXII Push Subsystem

MISP includes a subsystem for pushing STIX data to TAXII servers. This is handled by the `TaxiiServersController` and the `taxii_push.py` script.

```mermaid
flowchart LR
    subgraph "MISP_Instance"
        TaxiiServerModel["TaxiiServer.php"]
        TaxiiServersController["TaxiiServersController.php"]
        PushScript["taxii_push.py"]
    end
    
    subgraph "External_TAXII"
        TAXII_Inbox["TAXII Inbox Service"]
    end
    
    TaxiiServersController -- "Executes" --> PushScript
    PushScript -- "STIX Payload" --> TAXII_Inbox
    TaxiiServerModel -- "Configuration" --> TaxiiServersController
```

Sources: [app/Model/TaxiiServer.php:2-10](), [app/Controller/TaxiiServersController.php:12-15](), [app/files/scripts/taxii/taxii_push.py:1-10]()

## Dependencies and External Libraries

MISP's STIX integration relies on several external Python libraries, often managed as git submodules:

| Library | Purpose | Directory |
|---------|---------|-----------|
| stix2 | STIX 2.x support | `app/files/scripts/cti-python-stix2` |
| stix | STIX 1.x support | `app/files/scripts/python-stix` |
| cybox | CybOX support | `app/files/scripts/python-cybox` |
| misp-stix | Core MISP/STIX conversion library | `app/files/scripts/misp-stix` |

Sources: [app/files/scripts/stix2/misp2stix2.py:27-44](), [app/files/scripts/stix2/stix2misp.py:26-44](), [.gitmodules:25-60]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/ApiController.php](app/Controller/ApiController.php)
- [app/Controller/AppController.php](app/Controller/AppController.php)
- [app/Controller/Component/DeprecationComponent.php](app/Controller/Component/DeprecationComponent.php)
- [app/Controller/Component/RateLimitComponent.php](app/Controller/Component/RateLimitComponent.php)
- [app/Controller/Component/RestResponseComponent.php](app/Controller/Component/RestResponseComponent.php)
- [app/Controller/Component/RestSearchComponent.php](app/Controller/Component/RestSearchComponent.php)
- [app/Controller/SightingsController.php](app/Controller/SightingsController.php)
- [app/Lib/Export/JsonExport.php](app/Lib/Export/JsonExport.php)
- [app/Lib/Export/TextExport.php](app/Lib/Export/TextExport.php)
- [app/Lib/Export/XmlExport.php](app/Lib/Export/XmlExport.php)
- [app/Lib/Tools/GitTool.php](app/Lib/Tools/GitTool.php)
- [app/Lib/Tools/JSONConverterTool.php](app/Lib/Tools/JSONConverterTool.php)
- [app/Lib/Tools/ProcessTool.php](app/Lib/Tools/ProcessTool.php)
- [app/Lib/Tools/XMLConverterTool.php](app/Lib/Tools/XMLConverterTool.php)
- [app/Model/Sighting.php](app/Model/Sighting.php)
- [app/Model/TaxonomyEntry.php](app/Model/TaxonomyEntry.php)
- [app/Model/TaxonomyPredicate.php](app/Model/TaxonomyPredicate.php)
- [app/Test/JSONConverterToolTest.php](app/Test/JSONConverterToolTest.php)
- [app/View/Api/ajax/get_api_info.ctp](app/View/Api/ajax/get_api_info.ctp)
- [app/View/Api/openapi.ctp](app/View/Api/openapi.ctp)
- [app/View/Api/rest.ctp](app/View/Api/rest.ctp)
- [app/View/Api/view_deprecated_function_use.ctp](app/View/Api/view_deprecated_function_use.ctp)
- [app/View/Events/add_misp_export.ctp](app/View/Events/add_misp_export.ctp)
- [app/View/Events/add_misp_export_result.ctp](app/View/Events/add_misp_export_result.ctp)
- [app/View/Events/json/view.ctp](app/View/Events/json/view.ctp)
- [app/View/Helper/UserNameHelper.php](app/View/Helper/UserNameHelper.php)
- [app/View/Servers/ajax/submoduleStatus.ctp](app/View/Servers/ajax/submoduleStatus.ctp)
- [app/View/Servers/ajax/submodule_quick_update_form.ctp](app/View/Servers/ajax/submodule_quick_update_form.ctp)
- [app/View/Themed/Overmind/Api/ajax/get_api_info.ctp](app/View/Themed/Overmind/Api/ajax/get_api_info.ctp)
- [app/View/Themed/Overmind/Api/openapi.ctp](app/View/Themed/Overmind/Api/openapi.ctp)
- [app/View/Themed/Overmind/Api/rest.ctp](app/View/Themed/Overmind/Api/rest.ctp)
- [app/View/Themed/Overmind/Elements/Api/View/bookmarks.ctp](app/View/Themed/Overmind/Elements/Api/View/bookmarks.ctp)
- [app/View/Themed/Overmind/Elements/Api/View/configuration.ctp](app/View/Themed/Overmind/Elements/Api/View/configuration.ctp)
- [app/View/Themed/Overmind/Elements/Api/View/history.ctp](app/View/Themed/Overmind/Elements/Api/View/history.ctp)
- [app/View/Themed/Overmind/Elements/Api/View/response.ctp](app/View/Themed/Overmind/Elements/Api/View/response.ctp)
- [app/View/Themed/Overmind/Elements/Api/View/templates.ctp](app/View/Themed/Overmind/Elements/Api/View/templates.ctp)
- [app/View/Themed/Overmind/Elements/Api/View/tools.ctp](app/View/Themed/Overmind/Elements/Api/View/tools.ctp)
- [app/webroot/doc/openapi.yaml](app/webroot/doc/openapi.yaml)
- [app/webroot/js/restClient.js](app/webroot/js/restClient.js)
- [app/webroot/js/restOvermind.js](app/webroot/js/restOvermind.js)
- [docs/API_Doc.md](docs/API_Doc.md)

</details>



The MISP REST API provides programmatic access to MISP's threat intelligence platform, allowing automated interaction with events, attributes, and other core components. This document outlines the architecture, authentication methods, available endpoints, and usage patterns for effectively working with the API.

## Authentication

Authentication to the REST API is primarily handled through API keys. Each API key is associated with a user account and inherits the permissions of that user.

### API Key Management
API keys can be managed via the UI in **My Profile -> Auth Keys** or programmatically by admins using the `/auth_keys/add/{{user_id}}` endpoint [app/webroot/doc/openapi.yaml:17-23]().

### Request Authentication
API keys must be included in the request headers:
- **Authorization header**: `Authorization: YOUR_API_KEY` [app/webroot/doc/openapi.yaml:42]()
- **Accept header**: `Accept: application/json` (or `application/xml`) [app/webroot/doc/openapi.yaml:31-32]()
- **Content-Type header**: `Content-Type: application/json` for `POST`, `PUT`, or `DELETE` operations [app/webroot/doc/openapi.yaml:37-38]()

## API Architecture

The REST API is built on the CakePHP framework and relies on the `RestResponseComponent` to manage data flow and response formatting.

### Component Architecture
The `AppController` initializes several components that drive the REST interface:
- `RestResponse`: Handles formatting and API metadata [app/Controller/AppController.php:99]().
- `RestSearch`: Manages parameter harvesting and complex query building [app/Controller/AppController.php:105]().
- `RateLimit`: Enforces request limits to prevent abuse [app/Controller/AppController.php:102]().

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Router
    participant Controller as "Controller (e.g., EventsController)"
    participant RestSearch as "RestSearchComponent"
    participant Model as "Model (e.g., Event)"
    participant RestResponse as "RestResponseComponent"

    Client->>Router: "HTTP POST /events/restSearch"
    Router->>Controller: "Invoke restSearch()"
    Controller->>RestSearch: "harvestParameters($request)"
    RestSearch-->>Controller: "$filters"
    Controller->>Model: "fetchEvent($user, $filters)"
    Model-->>Controller: "$data"
    Controller->>RestResponse: "viewData($data, 'json')"
    RestResponse->>RestResponse: "Apply fieldsConstraint"
    RestResponse-->>Client: "HTTP 200 { 'response': [...] }"
```
Sources: [app/Controller/AppController.php:81-108](), [app/Controller/Component/RestResponseComponent.php:1-120]()

### Response Formatting
The `RestResponseComponent` acts as a bridge between internal CakePHP arrays and external formats. It uses specific tools for conversion:
- **JSON**: `JSONConverterTool::convert()` [app/Lib/Tools/JSONConverterTool.php:41-150]().
- **XML**: `XMLConverterTool::convertArray()` [app/Lib/Tools/XMLConverterTool.php:101-158]().

## Core API Endpoints

Endpoints are defined within their respective controllers. The `RestResponseComponent` maintains a registry of these endpoints, including mandatory and optional parameters.

### Endpoint Registry Example
The following shows how `RestResponseComponent` describes the `Attribute` and `Event` endpoints:

| Controller | Action | Method | Description |
| :--- | :--- | :--- | :--- |
| `Attribute` | `add` | POST | Create an Attribute [app/Controller/Component/RestResponseComponent.php:30-37]() |
| `Attribute` | `restSearch` | POST | Advanced search for Attributes [app/Controller/Component/RestResponseComponent.php:54-61]() |
| `Event` | `add` | POST | Create an Event with contained objects [app/Controller/Component/RestResponseComponent.php:85-92]() |
| `Event` | `restSearch` | POST | Advanced search for Events [app/Controller/Component/RestResponseComponent.php:107-113]() |
| `Sighting` | `add` | POST | Record an observation of an indicator [app/Controller/SightingsController.php:19-71]() |

### Parameter Harvesting
The `RestSearchComponent` contains an extensive list of valid parameters for each scope (`Event`, `Attribute`, `Object`, `Sighting`, `GalaxyCluster`) to ensure only allowed filters are processed [app/Controller/Component/RestSearchComponent.php:8-241]().

## Advanced Search (restSearch)

The `restSearch` functionality is the primary method for automated data retrieval. It supports complex filtering and multiple output formats.

### Sighting API Implementation
The `SightingsController` demonstrates the REST pattern by checking `_isRest()` to determine if it should return a description of the API or process the data [app/Controller/SightingsController.php:103-105]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User provides search filters (tags, date, type)"]
    end

    subgraph "Code Entity Space"
        ParamArray["RestSearchComponent::$paramArray"]
        Harvest["RestSearchComponent::getFilename()"]
        ExportHandler["JsonExport::handler()"]
        Stream["JSONConverterTool::streamConvert()"]
    end

    Input --> ParamArray
    ParamArray --> Harvest
    Harvest --> ExportHandler
    ExportHandler --> Stream
```
Sources: [app/Controller/Component/RestSearchComponent.php:8-160](), [app/Lib/Export/JsonExport.php:12-25](), [app/Lib/Tools/JSONConverterTool.php:157-163]()

## REST Client UI

MISP includes a built-in REST client (found at `/api/rest`) to help developers test queries.

### Key Features
- **Template Selection**: Automatically populates the request body and URL based on the selected API endpoint [app/webroot/js/restClient.js:163-191]().
- **History and Bookmarks**: Saves previous queries in `rest_client_history` [app/webroot/js/restClient.js:35-51]().
- **CURL/Python Generation**: The `ApiController` can generate equivalent `curl` or `PyMISP` code for a given request [app/Controller/ApiController.php:79-81]().

## OpenAPI and Documentation

MISP provides an OpenAPI 3.0 specification located at `app/webroot/doc/openapi.yaml`. This file serves as the definitive source for endpoint definitions, parameter schemas, and authentication requirements [app/webroot/doc/openapi.yaml:1-126]().

The `ApiController::openapi()` action renders this specification in the UI using Swagger UI or a similar tool [app/Controller/ApiController.php:16-25]().

## Rate Limiting

To ensure platform stability, MISP implements a `RateLimitComponent`. This component tracks requests per user/API key and can throttle clients that exceed configured thresholds [app/Controller/AppController.php:21]().

Sources:
- `app/Controller/AppController.php`
- `app/Controller/Component/RestResponseComponent.php`
- `app/Controller/Component/RestSearchComponent.php`
- `app/Controller/ApiController.php`
- `app/Controller/SightingsController.php`
- `app/Lib/Tools/JSONConverterTool.php`
- `app/Lib/Export/JsonExport.php`
- `app/webroot/doc/openapi.yaml`
- `app/webroot/js/restClient.js`

---

# Page: Collections and Event Delegation

# Collections and Event Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL/MYSQL.sql](INSTALL/MYSQL.sql)
- [INSTALL/POSTGRESQL-data-initial.sql](INSTALL/POSTGRESQL-data-initial.sql)
- [INSTALL/POSTGRESQL-structure.sql](INSTALL/POSTGRESQL-structure.sql)
- [app/Controller/CollectionsController.php](app/Controller/CollectionsController.php)
- [app/Controller/EventDelegationsController.php](app/Controller/EventDelegationsController.php)
- [app/Controller/FavouriteTagsController.php](app/Controller/FavouriteTagsController.php)
- [app/Controller/TaxiiServersController.php](app/Controller/TaxiiServersController.php)
- [app/Model/AppModel.php](app/Model/AppModel.php)
- [app/Model/Collection.php](app/Model/Collection.php)
- [app/Model/CollectionElement.php](app/Model/CollectionElement.php)
- [app/Model/TaxiiServer.php](app/Model/TaxiiServer.php)
- [app/Test/CollectionCaptureTest.php](app/Test/CollectionCaptureTest.php)
- [app/View/CollectionElements/add.ctp](app/View/CollectionElements/add.ctp)
- [app/View/CollectionElements/add_element_to_collection.ctp](app/View/CollectionElements/add_element_to_collection.ctp)
- [app/View/CollectionElements/index.ctp](app/View/CollectionElements/index.ctp)
- [app/View/Collections/add.ctp](app/View/Collections/add.ctp)
- [app/View/Collections/index.ctp](app/View/Collections/index.ctp)
- [app/View/Collections/view.ctp](app/View/Collections/view.ctp)
- [app/View/Elements/Events/View/row_object_reference.ctp](app/View/Elements/Events/View/row_object_reference.ctp)
- [app/View/EventDelegations/ajax/accept_delegation.ctp](app/View/EventDelegations/ajax/accept_delegation.ctp)
- [app/View/EventDelegations/ajax/delegate_event.ctp](app/View/EventDelegations/ajax/delegate_event.ctp)
- [app/View/EventDelegations/ajax/delete_delegation.ctp](app/View/EventDelegations/ajax/delete_delegation.ctp)
- [app/View/EventDelegations/ajax/view.ctp](app/View/EventDelegations/ajax/view.ctp)
- [app/View/TaxiiServers/add.ctp](app/View/TaxiiServers/add.ctp)
- [app/View/TaxiiServers/index.ctp](app/View/TaxiiServers/index.ctp)
- [app/View/TaxiiServers/view.ctp](app/View/TaxiiServers/view.ctp)
- [app/View/Themed/Overmind/Elements/Events/View/event_collections.ctp](app/View/Themed/Overmind/Elements/Events/View/event_collections.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/collection_element.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/collection_element.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/timestamp.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/timestamp.ctp)
- [app/files/scripts/taxii/taxii_push.py](app/files/scripts/taxii/taxii_push.py)
- [db_schema.json](db_schema.json)
- [docs/collection_sync_progress.md](docs/collection_sync_progress.md)

</details>



This section documents the **Collections** system for grouping heterogeneous MISP entities and the **Event Delegation** system for transferring ownership of events between organizations.

## 1. Collections System

The Collections system allows users to group various MISP entities (Events, Attributes, Objects, Galaxy Clusters, etc.) into a single named container. Unlike Sharing Groups, which define access, Collections serve as analytical groupings for investigations, research, or named threat actors.

### 1.1 Data Model and Schema
The system is centered around the `Collection` model and its child `CollectionElement`.

*   **Collection**: The parent container defining the group's name, description, type (e.g., `campaign`, `intrusion_set`), and distribution settings `[app/Model/Collection.php:17-23]()`.
*   **CollectionElement**: A pointer to a specific MISP entity using its UUID and type `[app/Model/CollectionElement.php:53-56]()`.

| Table | Column | Type | Description |
| :--- | :--- | :--- | :--- |
| `collections` | `id` | `int(11)` | Primary Key |
| `collections` | `uuid` | `varchar(40)` | Unique identifier for synchronization |
| `collections` | `orgc_id` | `int(11)` | Organization that created the collection |
| `collections` | `distribution` | `tinyint(4)` | Sharing level (0-4) |
| `collections` | `locked` | `tinyint(1)` | Prevents local modification of synced collections `[docs/collection_sync_progress.md:98-101]()` |
| `collection_elements` | `collection_id` | `int(11)` | Foreign key to `collections` |
| `collection_elements` | `element_type` | `varchar(191)` | Model name (e.g., 'Event', 'Attribute') |
| `collection_elements` | `element_uuid` | `varchar(40)` | UUID of the targeted entity |

**Sources:** `[app/Model/Collection.php:5-70]()`, `[INSTALL/MYSQL.sql:12-130]()`, `[db_schema.json:1-200]()`.

### 1.2 Collection Synchronization (Pointers-only Sync)
Collections implement a "pointers-only" synchronization strategy. When a Collection is synced between MISP instances, only the Collection metadata and the list of UUID pointers (`CollectionElement`) are transferred. The actual target entities (the Events or Attributes being pointed to) are **not** automatically synced with the collection `[docs/collection_sync_progress.md:15-16]()`.

#### Implementation Flow
1.  **Negotiation**: Instances advertise support via `GET /servers/getVersion` using the `collection_sync` flag `[docs/collection_sync_progress.md:77-82]()`.
2.  **Filtering**: The `indexMinimal` function returns a map of `[uuid => modified]` for all collections visible to the sync user `[app/Model/Collection.php:200-205]()`.
3.  **Capture**: The receiving instance uses `captureCollection` to save the incoming metadata. If the collection is new, the `locked` bit is set to `1` to indicate it is a remote-authoritative copy `[app/Model/Collection.php:96-102]()`.

**Sources:** `[app/Lib/Tools/ServerSyncTool.php:502]()`, `[app/Model/Collection.php:188-210]()`, `[docs/collection_sync_progress.md:14-23]()`.

### 1.3 Logical Entity Mapping
The following diagram bridges the UI concepts to the underlying Model and Controller entities.

**Collection Logic Entity Map**
```mermaid
graph TD
    subgraph "UI / Request Space"
        UI_ADD["Collections/add.ctp"]
        UI_VIEW["Collections/view.ctp"]
        REQ_ATTACH["_attach_element_type"]
    end

    subgraph "Controller Space"
        CC["CollectionsController"]
        CEC["CollectionElementsController"]
    end

    subgraph "Model Space"
        M_COLL["Collection Model"]
        M_ELEM["CollectionElement Model"]
        M_EV["Event Model"]
    end

    UI_ADD --> CC
    CC -- "calls" --> M_COLL
    CC -- "uses" --> CEC
    REQ_ATTACH -- "parsed by" --> CC_GET["__getAttachTargetFromRequest"]
    CC_GET --> CC
    CEC -- "manages" --> M_ELEM
    M_COLL -- "hasMany" --> M_ELEM
    M_ELEM -- "points to" --> M_EV
    
    class CC,CEC,M_COLL,M_ELEM,M_EV internalCode
```
**Sources:** `[app/Controller/CollectionsController.php:25-62]()`, `[app/Model/Collection.php:52-56]()`, `[app/Model/CollectionElement.php:1-60]()`.

---

## 2. Event Delegation

Event Delegation allows an organization (`RequesterOrg`) to transfer the ownership of an event to another organization (`Org`). This is typically used when a constituent organization reports an event to a national CERT, or when a victim organization delegates the management of an incident to a service provider.

### 2.1 Delegation Lifecycle
The delegation process is handled by the `EventDelegationsController`.

1.  **Request**: An organization creates a delegation request via `delegateEvent($id)` `[app/Controller/EventDelegationsController.php:31-38]()`.
2.  **Validation**:
    *   The event must currently belong to the requester `[app/Controller/EventDelegationsController.php:42-44]()`.
    *   By default, only events with distribution "Your Organisation Only" (0) can be delegated `[app/Controller/EventDelegationsController.php:45-47]()`.
3.  **Acceptance**: The target organization accepts the request.
4.  **Ownership Transfer**: The `orgc_id` of the Event is updated to the target organization's ID.

### 2.2 Database Structure
The `event_delegations` table stores pending requests.

| Column | Description |
| :--- | :--- |
| `org_id` | The target organization (to become the new owner) |
| `requester_org_id` | The current owner organization |
| `event_id` | The event being transferred |
| `distribution` | The suggested distribution level after transfer |

**Sources:** `[app/Controller/EventDelegationsController.php:1-130]()`, `[INSTALL/MYSQL.sql:155-200]()`.

### 2.3 Data Flow Diagram
This diagram illustrates the transfer of an Event between two organizations via the delegation system.

**Event Delegation Data Flow**
```mermaid
sequenceDiagram
    participant U as User (Org A)
    participant EDC as EventDelegationsController
    participant M_ED as EventDelegation Model
    participant M_EV as Event Model
    participant T as Target (Org B)

    U->>EDC: delegateEvent(event_uuid)
    EDC->>M_EV: check ownership (orgc_id == Org A)
    EDC->>M_ED: create() & save()
    Note over M_ED: Status: Pending
    T->>EDC: acceptDelegation(delegation_id)
    EDC->>M_EV: updateField('orgc_id', Org B)
    EDC->>M_ED: delete()
    Note over M_EV: Event now owned by Org B
```
**Sources:** `[app/Controller/EventDelegationsController.php:31-72]()`, `[app/Model/Event.php:1-100]()`.

---

## 3. Integration: TAXII Sync
While Collections and Delegation handle internal MISP grouping and ownership, the `TaxiiServer` model facilitates external distribution of these entities via STIX/TAXII 2.1.

*   **Push Mechanism**: The `push($id, $user)` function in `TaxiiServer` fetches events (optionally filtered by tags or collections) and executes the `taxii_push.py` script `[app/Model/TaxiiServer.php:74-88]()`.
*   **Conversion**: The Python script uses the `misp-stix` library to convert MISP JSON into STIX 2.1 bundles before uploading to the remote TAXII collection `[app/files/scripts/taxii/taxii_push.py:21-32]()`.

**Sources:** `[app/Model/TaxiiServer.php:50-100]()`, `[app/files/scripts/taxii/taxii_push.py:102-176]()`.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [app/Console/Command/DashboardShell.php](app/Console/Command/DashboardShell.php)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/DashboardsController.php](app/Controller/DashboardsController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Lib/Dashboard/AttributeGeoMapWidget.php](app/Lib/Dashboard/AttributeGeoMapWidget.php)
- [app/Lib/Dashboard/ThreatActorCountryMapWidget.php](app/Lib/Dashboard/ThreatActorCountryMapWidget.php)
- [app/Model/Dashboard.php](app/Model/Dashboard.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Dashboards/index.ctp](app/View/Dashboards/index.ctp)
- [app/View/Elements/dashboard/Widgets/FeedList.ctp](app/View/Elements/dashboard/Widgets/FeedList.ctp)
- [app/View/Elements/dashboard/Widgets/HealthList.ctp](app/View/Elements/dashboard/Widgets/HealthList.ctp)
- [app/View/Elements/dashboard/widget/wrapper.ctp](app/View/Elements/dashboard/widget/wrapper.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Themed/Overmind/Elements/dashboard/widget/wrapper.ctp](app/View/Themed/Overmind/Elements/dashboard/widget/wrapper.ctp)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/webroot/css/dashboard/dashboard.default.css](app/webroot/css/dashboard/dashboard.default.css)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/js/dashboard/board.module.mjs](app/webroot/js/dashboard/board.module.mjs)
- [app/webroot/js/dashboard/canonical/analysis_filter.mjs](app/webroot/js/dashboard/canonical/analysis_filter.mjs)
- [app/webroot/js/dashboard/canonical/galaxy_cluster_filter.mjs](app/webroot/js/dashboard/canonical/galaxy_cluster_filter.mjs)
- [app/webroot/js/dashboard/charts/charts.module.mjs](app/webroot/js/dashboard/charts/charts.module.mjs)
- [app/webroot/js/dashboard/config-io.module.mjs](app/webroot/js/dashboard/config-io.module.mjs)
- [app/webroot/js/dashboard/configure.module.mjs](app/webroot/js/dashboard/configure.module.mjs)
- [app/webroot/js/dashboard/gallery.module.mjs](app/webroot/js/dashboard/gallery.module.mjs)
- [app/webroot/js/dashboard/gallery/render-thumbs.mjs](app/webroot/js/dashboard/gallery/render-thumbs.mjs)
- [app/webroot/js/dashboard/refresh-indicator.module.mjs](app/webroot/js/dashboard/refresh-indicator.module.mjs)
- [app/webroot/js/dashboard/scheduler.module.mjs](app/webroot/js/dashboard/scheduler.module.mjs)
- [app/webroot/js/dashboard/toolbar.module.mjs](app/webroot/js/dashboard/toolbar.module.mjs)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)
- [docs/dev/dashboard-design-decisions.md](docs/dev/dashboard-design-decisions.md)
- [docs/dev/dashboard-handoff.md](docs/dev/dashboard-handoff.md)
- [docs/dev/dashboard-prd.md](docs/dev/dashboard-prd.md)
- [docs/dev/dashboard-progress.md](docs/dev/dashboard-progress.md)

</details>



This page provides a high-level overview of MISP's web interface architecture, frontend frameworks, and UI patterns. MISP employs a traditional Model-View-Controller (MVC) approach using CakePHP, enhanced by a modular JavaScript layer for interactivity and real-time data visualization.

## UI Architecture

MISP uses server-side rendering for its primary views, supplemented by an extensive library of JavaScript components for dynamic interactions, inline editing, and complex data visualization.

### Frontend-to-Backend Mapping

The following diagram bridges the visual components to the underlying code entities responsible for rendering and logic.

```mermaid
flowchart TD
    subgraph "Client-Side (Browser)"
        MispJS["misp.js"]
        DashboardJS["board.module.mjs"]
        WorkflowJS["workflows-editor.js"]
        CSS["main.css / Overmind theme"]
    end
    
    subgraph "Server-Side (CakePHP)"
        EventsCtrl["EventsController.php"]
        AttrCtrl["AttributesCtrl.php"]
        DashCtrl["DashboardsController.php"]
        GenericView["single_view.ctp"]
        AssetLoader["assetLoader.php"]
    end

    MispJS -->|"AJAX Requests"| EventsCtrl
    MispJS -->|"AJAX Requests"| AttrCtrl
    DashboardJS -->|"Widget Data"| DashCtrl
    WorkflowJS -->|"Graph State"| EventsCtrl
    
    EventsCtrl -->|"Renders"| GenericView
    AssetLoader -->|"Injects JS/CSS"| GenericView
    CSS -->|"Styles"| GenericView
```

Sources:
- [app/webroot/js/misp.js:1-87]()
- [app/Controller/EventsController.php:10-30]()
- [app/View/Events/view.ctp:1-15]()
- [app/View/Elements/genericElements/assetLoader.ctp:1-5]()

## Core Interface Systems

The MISP interface is divided into several specialized subsystems, each handling a specific domain of threat intelligence analysis.

### 1. Event and Attribute Management
The primary workspace for analysts. It features a dense, table-based layout for managing Indicators of Compromise (IoCs), supporting inline editing and bulk operations.
*   **Key Files:** `app/View/Events/view.ctp`, `app/View/Elements/eventattribute.ctp`.
*   **For details, see [Event and Attribute Management UI](#5.1).**

### 2. Workflow Editor
A visual node-based interface for automating MISP logic. It uses the Drawflow library to allow users to construct execution graphs for triggers, logic, and actions.
*   **Key Files:** `app/webroot/js/workflow/workflows-editor.js`, `app/Model/Workflow.php`.
*   **For details, see [Workflow Editor UI](#5.2).**

### 3. Dashboard System (v2)
A highly customizable visualization engine using CSS Grid and ECharts. It allows users to build personal or organizational dashboards with auto-refreshing widgets.
*   **Key Files:** `app/webroot/js/dashboard/board.module.mjs`, `app/Controller/DashboardsController.php`.
*   **For details, see [Dashboard System](#5.3).**

### 4. Overmind Theme and Reusable Components
MISP utilizes a modern Bootstrap 5-based theme named "Overmind". It provides generic scaffolding for tables, forms, and single-view layouts to ensure UI consistency.
*   **Key Files:** `app/webroot/css/main.css`, `app/View/Themed/Overmind/`.
*   **For details, see [Overmind Theme and Generic UI Components](#5.4).**

## UI Interaction Patterns

### AJAX and Dynamic Loading
MISP minimizes full-page reloads by using the `xhr()` wrapper in `misp.js`. This function handles CSRF tokens, loading indicators, and standardized error reporting.

```mermaid
sequenceDiagram
    participant UI as Browser UI
    participant JS as misp.js (xhr function)
    participant Srv as PHP Controller
    
    UI->>JS: Trigger Action (e.g., deleteObject)
    JS->>UI: Show .loading spinner
    JS->>Srv: AJAX GET/POST (baseurl + path)
    Srv-->>JS: JSON/HTML Response
    JS->>UI: Hide .loading spinner
    JS->>UI: Update DOM / showMessage()
```

Sources:
- [app/webroot/js/misp.js:72-87]()
- [app/webroot/js/misp.js:89-92]()
- [app/webroot/js/misp.js:906-931]()

### Generic View Scaffolding
To maintain consistency, MISP uses a "SingleView" pattern where complex entities (Events, Organizations) are rendered using a standard field-mapping array passed to a generic element.

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| **Asset Loader** | `app/View/Elements/genericElements/assetLoader.ctp` | Dynamically loads CSS/JS dependencies for a specific view. |
| **Single View** | `app/View/Elements/genericElements/SingleViews/single_view.ctp` | Renders a standard layout for individual record viewing. |
| **Index Table** | `app/View/Elements/genericElements/IndexTable/scaffold.ctp` | Provides the base for all searchable, paginated list views. |

Sources:
- [app/View/Events/view.ctp:2-5]()
- [app/View/Events/view.ctp:12-17]()
- [app/View/Events/index.ctp:64-86]()

## UI State and Persistence
User preferences, such as hidden columns in the event index or dashboard layouts, are persisted either in the session or the `user_settings` table.
*   `EventsController::ACCEPTED_FILTERING_NAMED_PARAMS` defines the allowed parameters for index views [app/Controller/EventsController.php:33-38]().
*   `DashboardsController` manages the persistence of widget positions and configurations [app/Controller/DashboardsController.php:12-45]().

Sources:
- [app/Controller/EventsController.php:33-38]()
- [app/Controller/DashboardsController.php:10-50]()

---

# Page: Event and Attribute Management UI

# Event and Attribute Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/View/Attributes/ajax/ajaxAttributeTags.ctp](app/View/Attributes/ajax/ajaxAttributeTags.ctp)
- [app/View/Attributes/ajax/attributeConfirmationForm.ctp](app/View/Attributes/ajax/attributeConfirmationForm.ctp)
- [app/View/Attributes/ajax/attributeEditMassForm.ctp](app/View/Attributes/ajax/attributeEditMassForm.ctp)
- [app/View/Attributes/ajax/attributeRestorationForm.ctp](app/View/Attributes/ajax/attributeRestorationForm.ctp)
- [app/View/Attributes/ajax/tagRemoveConfirmation.ctp](app/View/Attributes/ajax/tagRemoveConfirmation.ctp)
- [app/View/Attributes/ajax/toggle_correlation.ctp](app/View/Attributes/ajax/toggle_correlation.ctp)
- [app/View/Attributes/alternate_search_result.ctp](app/View/Attributes/alternate_search_result.ctp)
- [app/View/Attributes/attribute_replace.ctp](app/View/Attributes/attribute_replace.ctp)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/Elements/Events/View/eventFilteringQueryBuilder.ctp](app/View/Elements/Events/View/eventFilteringQueryBuilder.ctp)
- [app/View/Elements/Events/View/event_contents.ctp](app/View/Elements/Events/View/event_contents.ctp)
- [app/View/Elements/Events/View/row_attribute.ctp](app/View/Elements/Events/View/row_attribute.ctp)
- [app/View/Elements/Events/View/row_object.ctp](app/View/Elements/Events/View/row_object.ctp)
- [app/View/Elements/Events/View/row_proposal.ctp](app/View/Elements/Events/View/row_proposal.ctp)
- [app/View/Elements/Events/View/row_proposal_delete.ctp](app/View/Elements/Events/View/row_proposal_delete.ctp)
- [app/View/Elements/ajaxAttributeTags.ctp](app/View/Elements/ajaxAttributeTags.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/eventattributetoolbar.ctp](app/View/Elements/eventattributetoolbar.ctp)
- [app/View/Elements/galaxyQuickViewNew.ctp](app/View/Elements/galaxyQuickViewNew.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/attributeGalaxies.ctp](app/View/Elements/genericElements/IndexTable/Fields/attributeGalaxies.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/attributeTags.ctp](app/View/Elements/genericElements/IndexTable/Fields/attributeTags.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/correlate.ctp](app/View/Elements/genericElements/IndexTable/Fields/correlate.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/feedHits.ctp](app/View/Elements/genericElements/IndexTable/Fields/feedHits.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/toIds.ctp](app/View/Elements/genericElements/IndexTable/Fields/toIds.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/extendedByField.ctp](app/View/Elements/genericElements/SingleViews/Fields/extendedByField.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/extendsField.ctp](app/View/Elements/genericElements/SingleViews/Fields/extendsField.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Elements/pivot.ctp](app/View/Elements/pivot.ctp)
- [app/View/Elements/view_galaxy_matrix.ctp](app/View/Elements/view_galaxy_matrix.ctp)
- [app/View/Events/add_tag.ctp](app/View/Events/add_tag.ctp)
- [app/View/Events/ajax/ajaxGalaxies.ctp](app/View/Events/ajax/ajaxGalaxies.ctp)
- [app/View/Events/ajax/ajaxTags.ctp](app/View/Events/ajax/ajaxTags.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Galaxies/ajax/attach_multiple_clusters.ctp](app/View/Galaxies/ajax/attach_multiple_clusters.ctp)
- [app/View/Helper/PivotHelper.php](app/View/Helper/PivotHelper.php)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/webroot/css/attack_matrix.css](app/webroot/css/attack_matrix.css)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/css/tree.css](app/webroot/css/tree.css)
- [app/webroot/js/attack_matrix.js](app/webroot/js/attack_matrix.js)
- [app/webroot/js/keyboard-shortcuts-definition.js](app/webroot/js/keyboard-shortcuts-definition.js)
- [app/webroot/js/keyboard-shortcuts.js](app/webroot/js/keyboard-shortcuts.js)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)
- [app/webroot/js/tag-selection-keyboard-navigation.js](app/webroot/js/tag-selection-keyboard-navigation.js)
- [docs/dev/event-index-mass-actions-progress.md](docs/dev/event-index-mass-actions-progress.md)
- [tests/testlive_event_addtag.py](tests/testlive_event_addtag.py)
- [tests/testlive_event_mass_actions.py](tests/testlive_event_mass_actions.py)
- [tests/ui_event_mass_actions_check.py](tests/ui_event_mass_actions_check.py)

</details>



The Event and Attribute Management UI provides the core interface components for viewing, creating, editing, and managing threat intelligence data in MISP. This page documents the primary user interface elements for working with events and attributes, their layout, and interactions.

## Overview of Event and Attribute UI Architecture

The Event and Attribute Management UI uses a hybrid server-side rendering + AJAX enhancement pattern. Initial page loads use CakePHP templates (`.ctp` files) to render HTML, while JavaScript functions in `misp.js` provide progressive enhancement for inline editing, bulk operations, and asynchronous updates.

**View Template Hierarchy**

```mermaid
flowchart TD
    EventViewCtp["app/View/Events/view.ctp\n(Event metadata + wrapper)"]
    EventContentsCtp["app/View/Elements/Events/View/event_contents.ctp\n(Tabs, attribute section)"]
    EventAttributeCtp["app/View/Elements/eventattribute.ctp\n(Attribute list + pagination)"]
    RowAttribute["app/View/Elements/Events/View/row_attribute.ctp\n(Single attribute row)"]
    RowObject["app/View/Elements/Events/View/row_object.ctp\n(Object header row)"]
    RowProposal["app/View/Elements/Events/View/row_proposal.ctp\n(Proposal row)"]
    
    EventViewCtp --> EventContentsCtp
    EventContentsCtp --> EventAttributeCtp
    EventAttributeCtp --> RowAttribute
    EventAttributeCtp --> RowObject
    EventAttributeCtp --> RowProposal
    RowObject --> RowAttribute
```

**Key JavaScript Functions in misp.js**

```mermaid
flowchart LR
    subgraph "Core AJAX Wrapper"
        xhr["xhr(options)\n[app/webroot/js/misp.js:72-87]"]
    end
    
    subgraph "Inline Editing"
        quickEditHover["quickEditHover(td, type, id, field)\n[app/webroot/js/misp.js:559-577]"]
        activateField["activateField($td, type, id, field)\n[app/webroot/js/misp.js:505-523]"]
        submitForm["submitForm($td, type, id, field)\n[app/webroot/js/misp.js:633-655]"]
        updateFieldOnSuccess["updateFieldOnSuccess($td, type, id, field)\n[app/webroot/js/misp.js:480-503]"]
    end
    
    subgraph "Bulk Operations"
        toggleAllAttributeCheckboxes["toggleAllAttributeCheckboxes()\n[app/webroot/js/misp.js:933-939]"]
        attributeListAnyAttributeCheckBoxesChecked["attributeListAnyAttributeCheckBoxesChecked()\n[app/webroot/js/misp.js:965-981]"]
    end
    
    subgraph "Data Operations"
        addSighting["addSighting(type, attribute_id)\n[app/webroot/js/misp.js:579-604]"]
        deleteObject["deleteObject(type, action, id)\n[app/webroot/js/misp.js:89-92]"]
        toggleCorrelation["toggleCorrelation(id, skip_reload)\n[app/webroot/js/misp.js:397-415]"]
        toggleToIDS["toggleToIDS(id, skip_reload)\n[app/webroot/js/misp.js:417-435]"]
    end
    
    subgraph "UI Update"
        updateIndex["updateIndex(id, context, callback)\n[app/webroot/js/misp.js:444-478]"]
        handleGenericAjaxResponse["handleGenericAjaxResponse(data, skip_reload)\n[app/webroot/js/misp.js:906-931]"]
    end
    
    quickEditHover --> activateField
    activateField --> submitForm
    submitForm --> updateFieldOnSuccess
    submitForm --> xhr
    addSighting --> xhr
    deleteObject --> xhr
    toggleCorrelation --> xhr
    toggleToIDS --> xhr
    xhr --> handleGenericAjaxResponse
    handleGenericAjaxResponse --> updateIndex
```

Sources: 
- [app/View/Events/view.ctp:1-329]()
- [app/View/Elements/eventattribute.ctp:1-200]()
- [app/View/Elements/Events/View/row_attribute.ctp:1-450]()
- [app/webroot/js/misp.js:72-931]()

## Event Interface Components

### Event Index Page

The Event Index page (`app/View/Events/index.ctp`) renders a paginated list of events with configurable columns and filters. The controller handles complex filtering logic through `__quickFilter` and `__filterOnAttributeValue` [app/Controller/EventsController.php:96-190]().

**Event Index JavaScript Bindings**

```mermaid
flowchart TD
    SearchFilterButton["Modify Filters\n[app/View/Events/index.ctp:73]"]
    ColumnToggle["eventIndexColumnsToggle(possibleColumn)\n[app/View/Events/index.ctp:59]"]
    MultiSelectDelete["multiSelectDeleteEvents()\n[app/webroot/js/misp.js:1016]"]
    
    SearchFilterButton --> getPopup["getPopup(urlparams, 'events', 'filterEventIndex')"]
    ColumnToggle --> ColumnUpdate["Updates column visibility state"]
    MultiSelectDelete --> deleteEventPopup["deleteEventPopup(eventIds)"]
```

**Configurable Columns**

The Event Index supports showing/hiding columns through a dynamic menu [app/View/Events/index.ctp:36-51]():

| Column Key | Description |
|------------|-------------|
| `owner_org` | Owner organization |
| `attribute_count` | Number of attributes |
| `creator_user` | User who created the event |
| `tags` | Event tags |
| `correlations` | Correlation count |
| `sightings` | Sighting statistics |
| `timestamp` | Last modified at [app/View/Events/index.ctp:48]() |
| `publish_timestamp` | Published at |

Sources:
- [app/View/Events/index.ctp:1-197]()
- [app/Controller/EventsController.php:19-30,61-66]()
- [app/webroot/js/misp.js:1016-1042]()

### Event View Page

The Event View page (`app/View/Events/view.ctp`) renders event metadata using a list of field definitions [app/View/Events/view.ctp:17-150]().

**Event View Structure**

- **Asset Loading**: Uses `assetLoader` for CSS/JS dependencies like `query-builder`, `leaflet`, and `attack_matrix` [app/View/Events/view.ctp:2-5]().
- **Single View**: Renders metadata fields including UUID, Organizations (Source vs Member), and Tags.
- **AJAX Refresh**: The attributes section is contained within an AJAX-reloadable div `attributes_div` [app/View/Elements/eventattribute.ctp:19]().

Sources:
- [app/View/Events/view.ctp:1-329]()
- [app/View/Elements/eventattribute.ctp:1-25]()

## Attribute Interface Components

### Attribute Display in Events

Attributes are rendered in `app/View/Elements/eventattribute.ctp`, which acts as a container for the attribute list table. Pagination is managed via the CakePHP Paginator helper, with a "view all" option [app/View/Elements/eventattribute.ctp:7-36]().

**Attribute Table Features**

- **Toolbar**: Contains filtering tools and mass action buttons [app/View/Elements/eventattribute.ctp:77-82]().
- **Sorting**: Columns like `id`, `timestamp`, `category`, and `type` are sortable [app/View/Elements/eventattribute.ctp:94-123]().
- **Visibility**: Supports optional columns for `SightingDB` hits and `Decay Score` [app/View/Elements/eventattribute.ctp:127-142]().

**Attribute Row Template**

Each row in the table is rendered by `app/View/Elements/Events/View/row_attribute.ctp`.
- **Inline Selection**: Checkboxes for mass actions [app/View/Elements/Events/View/row_attribute.ctp:64-68]().
- **Context/UUID**: Displays a short UUID with a popover for analyst data (notes, opinions, relationships) [app/View/Elements/Events/View/row_attribute.ctp:78-93]().
- **Value Enrichment**: If enabled, attributes support hover-based enrichment modules [app/View/Elements/Events/View/row_attribute.ctp:135-144]().

Sources:
- [app/View/Elements/eventattribute.ctp:76-145]()
- [app/View/Elements/Events/View/row_attribute.ctp:1-150]()

### Inline Editing Workflow

MISP supports "Quick Edit" for attributes and objects. Fields designated for editing are assigned a `data-edit-field` attribute [app/View/Elements/Events/View/row_attribute.ctp:48-59]().

**Interaction Logic**

1.  **Hover**: `quickEditHover` detects entry into a cell and appends a pencil icon [app/webroot/js/misp.js:559-577]().
2.  **Activation**: `activateField` fetches the specific edit form from the server (e.g., `/attributes/fetchEditForm/...`) [app/webroot/js/misp.js:505-523]().
3.  **Submission**: Data is POSTed via `submitForm` to `/attributes/editField/[id]` [app/webroot/js/misp.js:633-655]().
4.  **Update**: On success, `updateFieldOnSuccess` refreshes the single table cell rather than the whole page [app/webroot/js/misp.js:480-503]().

Sources:
- [app/webroot/js/misp.js:480-655]()
- [app/View/Elements/Events/View/row_attribute.ctp:118-131]()

### Bulk Selection and Mass Operations

The UI provides mechanisms to select multiple attributes across pages for bulk deletion, tagging, or exporting.

- **Select All**: `toggleAllAttributeCheckboxes()` selects all items on the current page [app/webroot/js/misp.js:933-939]().
- **Hidden Forms**: Selection state is synchronized with hidden HTML forms (`ids_delete`, `ids_accept`, `ids_discard`) in the `edit_object_div` [app/View/Elements/eventattribute.ctp:37-71]().
- **Controller Handling**: `AttributesController` provides methods like `deleteSelected` to process these IDs [app/Controller/AttributesController.php:43]().

Sources:
- [app/View/Elements/eventattribute.ctp:37-71]()
- [app/webroot/js/misp.js:933-981]()
- [app/Controller/AttributesController.php:40-47]()

### Sighting Management UI

Sightings are observation markers for indicators. The UI allows for quick addition or deletion.

- **Quick Add**: `addSighting(type, attribute_id)` sends a POST request to the sightings controller [app/webroot/js/misp.js:579-604]().
- **Flexible Add**: `flexibleAddSighting` provides a popover to choose between a sighting for the specific attribute instance or for the global value [app/webroot/js/misp.js:109-125]().
- **Quick Delete**: `quickDeleteSighting` handles observation removal with a confirmation popup [app/webroot/js/misp.js:94-97]().

Sources:
- [app/webroot/js/misp.js:94-125, 579-604]()

## UI Patterns and Utilities

### Generic Popups and Modals
MISP uses a custom modal system for many interactions:
- `genericPopup(url, popupTarget, callback)`: Loads external HTML into a target div and fades in the background [app/webroot/js/misp.js:140-152]().
- `screenshotPopup(url, title)`: Special handler for viewing image attachments [app/webroot/js/misp.js:154-190]().
- `openConfirmation(data)`: Displays the server's response in a standard confirmation box [app/webroot/js/misp.js:206-215]().

### AJAX Response Handling
`handleGenericAjaxResponse(data, skip_reload)` [app/webroot/js/misp.js:906-931]() is the standard success handler. It:
1.  Parses the JSON response for status (success/fail).
2.  Shows a notification toast via `showMessage()`.
3.  Optionally reloads the event index via `updateIndex()`.
4.  Executes embedded redirect commands if provided by the server.

### Global XHR Configuration
The `xhr(options)` function centralizes all jQuery AJAX calls [app/webroot/js/misp.js:72-87](). It automatically handles:
- Base URL prefixing.
- UI loading spinner toggling (`.loading`).
- Standard error reporting for 401 (Unauthorized), 403 (Forbidden), and 404 (Not Found) statuses via `xhrFailCallback` [app/webroot/js/misp.js:58-70]().

Sources:
- [app/webroot/js/misp.js:58-87, 140-190, 906-931]()

## Filtering and Query Builder

For advanced event viewing, MISP implements a query builder interface. This is enabled via the `eventFilteringQueryBuilder` element [app/View/Events/view.ctp:3]().

- **Named Params**: The controller accepts a strict list of named parameters for filtering, including `attributeFilter`, `taggedAttributes`, `galaxyAttachedAttributes`, and `toIDS` [app/Controller/EventsController.php:33-38]().
- **Attribute Value Filters**: Supports the `!` prefix for exclusion (e.g., `!malware`) and `|` for OR logic [app/Controller/EventsController.php:111-115]().

Sources:
- [app/Controller/EventsController.php:33-59, 96-153]()
- [app/View/Events/view.ctp:1-5]()

---

# Page: Workflow Editor UI

# Workflow Editor UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Command/WorkflowShell.php](app/Console/Command/WorkflowShell.php)
- [app/Controller/ModulesController.php](app/Controller/ModulesController.php)
- [app/Controller/WorkflowsController.php](app/Controller/WorkflowsController.php)
- [app/Lib/Tools/WorkflowGraphTool.php](app/Lib/Tools/WorkflowGraphTool.php)
- [app/Lib/WorkflowModules/action/Module_blueprint_action_module.php](app/Lib/WorkflowModules/action/Module_blueprint_action_module.php)
- [app/Model/AttachmentScan.php](app/Model/AttachmentScan.php)
- [app/Model/Module.php](app/Model/Module.php)
- [app/Model/Workflow.php](app/Model/Workflow.php)
- [app/Model/WorkflowModules/Module_misp_module.php](app/Model/WorkflowModules/Module_misp_module.php)
- [app/Model/WorkflowModules/WorkflowBaseModule.php](app/Model/WorkflowModules/WorkflowBaseModule.php)
- [app/Model/WorkflowModules/action/Module_assign_country_from_enrichment.php](app/Model/WorkflowModules/action/Module_assign_country_from_enrichment.php)
- [app/Model/WorkflowModules/action/Module_enrich_event.php](app/Model/WorkflowModules/action/Module_enrich_event.php)
- [app/Model/WorkflowModules/action/Module_ms_teams_webhook.php](app/Model/WorkflowModules/action/Module_ms_teams_webhook.php)
- [app/Model/WorkflowModules/action/Module_notify_user_toast.php](app/Model/WorkflowModules/action/Module_notify_user_toast.php)
- [app/Model/WorkflowModules/action/Module_push_zmq.php](app/Model/WorkflowModules/action/Module_push_zmq.php)
- [app/Model/WorkflowModules/action/Module_send_log_mail.php](app/Model/WorkflowModules/action/Module_send_log_mail.php)
- [app/Model/WorkflowModules/action/Module_send_mail.php](app/Model/WorkflowModules/action/Module_send_mail.php)
- [app/Model/WorkflowModules/action/Module_splunk_hec_export.php](app/Model/WorkflowModules/action/Module_splunk_hec_export.php)
- [app/Model/WorkflowModules/action/Module_stop_execution.php](app/Model/WorkflowModules/action/Module_stop_execution.php)
- [app/Model/WorkflowModules/action/Module_webhook.php](app/Model/WorkflowModules/action/Module_webhook.php)
- [app/Model/WorkflowModules/logic/Module_concurrent_task.php](app/Model/WorkflowModules/logic/Module_concurrent_task.php)
- [app/Model/WorkflowModules/logic/Module_filter_tag.php](app/Model/WorkflowModules/logic/Module_filter_tag.php)
- [app/Model/WorkflowModules/logic/Module_generic_filter_data.php](app/Model/WorkflowModules/logic/Module_generic_filter_data.php)
- [app/Model/WorkflowModules/logic/Module_generic_filter_reset.php](app/Model/WorkflowModules/logic/Module_generic_filter_reset.php)
- [app/Model/WorkflowModules/logic/Module_generic_if.php](app/Model/WorkflowModules/logic/Module_generic_if.php)
- [app/View/Elements/Workflows/sidebar-block.ctp](app/View/Elements/Workflows/sidebar-block.ctp)
- [app/View/Workflows/add.ctp](app/View/Workflows/add.ctp)
- [app/View/Workflows/editor.ctp](app/View/Workflows/editor.ctp)
- [app/View/Workflows/index.ctp](app/View/Workflows/index.ctp)
- [app/View/Workflows/module_view.ctp](app/View/Workflows/module_view.ctp)
- [app/View/Workflows/view.ctp](app/View/Workflows/view.ctp)
- [app/webroot/css/workflows-editor.css](app/webroot/css/workflows-editor.css)
- [app/webroot/img/MS_Teams.png](app/webroot/img/MS_Teams.png)
- [app/webroot/img/Splunk.png](app/webroot/img/Splunk.png)
- [app/webroot/js/drawflow.js](app/webroot/js/drawflow.js)
- [app/webroot/js/workflows-editor/workflows-editor.js](app/webroot/js/workflows-editor/workflows-editor.js)

</details>



The Workflow Editor UI is a visual graph-based interface for creating and configuring MISP workflows. It provides a drag-and-drop canvas where users can compose automation logic by connecting trigger, logic, and action modules into executable workflows. The editor is built on the Drawflow library and includes features for node management, parameter configuration, graph validation, and debugging.

For information about the workflow execution engine and module system, see [6.1 Workflows](). For the backend workflow model and API endpoints, see the `WorkflowsController` and `Workflow` model documentation.

---

## Architecture Overview

The Workflow Editor is a client-side application that runs in the browser, communicating with the server via AJAX for saving, loading, and validating workflows. The editor manages a graph of interconnected nodes representing workflow modules.

```mermaid
graph TB
    subgraph "Browser Client"
        EditorUI["Workflow Editor UI<br/>editor.ctp"]
        DrawflowLib["Drawflow Library<br/>drawflow.js"]
        EditorJS["workflows-editor.js<br/>Core Logic"]
        Templates["doT Templates<br/>Node Rendering"]
        SelectionLib["SelectionArea Library<br/>Multi-select"]
        
        EditorUI --> DrawflowLib
        EditorUI --> EditorJS
        EditorJS --> DrawflowLib
        EditorJS --> Templates
        EditorJS --> SelectionLib
    end
    
    subgraph "Server Backend"
        Controller["WorkflowsController::editor()"]
        Model["Workflow Model"]
        ModuleLoader["Module Model"]
        GraphValidator["WorkflowGraphTool"]
        
        Controller --> Model
        Controller --> ModuleLoader
        Model --> GraphValidator
    end
    
    subgraph "Persistent Storage"
        DB[(Workflow Database)]
        Redis[(Redis Cache<br/>Trigger Mappings)]
    end
    
    EditorJS -->|AJAX Save/Load| Controller
    EditorJS -->|AJAX Validation| Controller
    Model --> DB
    Model --> Redis
```

**Sources:** [app/View/Workflows/editor.ctp:13-78](), [app/webroot/js/workflows-editor/workflows-editor.js:182-541](), [app/Controller/WorkflowsController.php:140-180](), [app/Model/Workflow.php:77-84]()

---

## Component Structure

The editor consists of three main UI panels and a graph canvas managed via `workflows-editor.js`.

```mermaid
graph LR
    subgraph "Editor Layout"
        Topbar["Top Bar<br/>Save, Debug, Run"]
        Sidebar["Left Sidebar<br/>Module Palette"]
        Canvas["Canvas<br/>Drawflow Graph"]
        Rightbar["Right Bar<br/>Controls"]
    end
    
    Sidebar -->|Drag Module| Canvas
    Canvas -->|Select Node| Rightbar
    Topbar -->|Save| Backend["WorkflowsController::edit"]
    Canvas -->|Validate| Backend
    
    subgraph "Sidebar Tabs"
        ActionTab["Actions Tab<br/>modules_action"]
        LogicTab["Logic Tab<br/>modules_logic"]
        BlueprintTab["Blueprints Tab<br/>WorkflowBlueprint"]
    end
    
    Sidebar --> ActionTab
    Sidebar --> LogicTab
    Sidebar --> BlueprintTab
```

**Sources:** [app/View/Workflows/editor.ctp:80-108](), [app/webroot/css/workflows-editor.css:5-50](), [app/Controller/WorkflowsController.php:149-152]()

### Top Bar Elements

The top bar provides workflow-level controls and status indicators defined in `editor.ctp`.

| Element | DOM Selector | Function |
|---------|-------------|----------|
| Save Button | `#saveWorkflow` | Triggers `saveWorkflow()` in JS |
| Debug Toggle | `#workflow-debug-button` | Toggles `debug_enabled` state |
| Run Button | `#workflow-run-button` | Executes `WorkflowShell::executeAdHocWorkflow` |
| Status Icon | `#workflow-saved-container` | Visual feedback for unsaved changes |
| Execution Logs | `a[href*="/admin/logs"]` | Links to `Log` entries for the workflow |

**Sources:** [app/View/Workflows/editor.ctp:50-73](), [app/webroot/js/workflows-editor/workflows-editor.js:392-410](), [app/Console/Command/WorkflowShell.php:42-48]()

---

## Node Rendering System

The editor uses **doT.js templates** defined at the top of `workflows-editor.js` to dynamically generate HTML for workflow nodes.

### Node Template Mapping

| Template Name | Condition / Module Type | Purpose |
|---------------|-------------------------|---------|
| `dotBlock_trigger` | `module_data.html_template == 'trigger'` | Entry points for the graph |
| `dotBlock_if` | `module_data.id == 'if'` | Logic nodes with two outputs |
| `dotBlock_concurrent` | `module_data.id == 'concurrent-task'` | Parallel execution nodes |
| `dotBlock_default` | All other modules | Standard Action/Logic nodes |
| `dotBlock_error` | Failed module load | Displays data and error message |

**Sources:** [app/webroot/js/workflows-editor/workflows-editor.js:1-137](), [app/Model/Workflow.php:161-186]()

### Node Component Implementation

Each template renders a `.canvas-workflow-block` with specific data attributes and dynamic sections:
- **Icons**: Supports Font Awesome (`it.module_data.icon`) or image paths (`it.module_data.icon_path`).
- **Blocking Status**: Renders a `fa-stop-circle` icon if `it.module_data.blocking` is true.
- **Parameters**: Injected via `it._node_param_html`, which is generated based on the `params` array in the module class (e.g., `Module_webhook::$params`).

**Sources:** [app/webroot/js/workflows-editor/workflows-editor.js:2-35](), [app/Model/WorkflowModules/WorkflowBaseModule.php:24-25](), [app/Model/WorkflowModules/action/Module_webhook.php:25-80]()

---

## Graph Validation and Integrity

Validation is handled by `WorkflowGraphTool.php` on the server and triggered periodically by the frontend.

### Validation Rules in `Workflow.php`

The `Workflow` model defines a `$validate` array for the `data` field (the JSON graph):

| Rule Name | Class/Method | Description |
|-----------|--------------|-------------|
| `hasAcyclicGraph` | `GraphUtil::isCyclic` | Ensures no infinite loops exist in the graph. |
| `hasOneTrigger` | `Workflow::hasOneTrigger` | Workflows must have exactly one entry point. |
| `satisfiesMultipleConnectionCondition` | `GraphUtil::hasMultipleOutputConnection` | Restricts outputs unless the module supports it. |

**Sources:** [app/Model/Workflow.php:46-59](), [app/Lib/Tools/WorkflowGraphTool.php:64-98]()

### Path Logic in `WorkflowGraphTool`

The `GraphWalker` class navigates the graph during validation and execution. It evaluates logic nodes (like `if`) to determine the next path.

```mermaid
graph TD
    Walker["GraphWalker::walk"]
    LogicExec["GraphWalker::_executeModuleLogic"]
    EvalIF["GraphWalker::_evaluateIFCondition"]
    EvalFilter["GraphWalker::_evaluateFilterAddLogic"]
    
    Walker --> LogicExec
    LogicExec -->|"node.id == 'if'"| EvalIF
    LogicExec -->|"node.isFiltering == true"| EvalFilter
    EvalIF -->|"Workflow::executeNode"| Result[Boolean Result]
```

**Sources:** [app/Lib/Tools/WorkflowGraphTool.php:114-178](), [app/Lib/Tools/WorkflowGraphTool.php:180-191]()

---

## UI State Handling

The editor manages complex state transitions between the visual canvas and the serialized JSON data.

### Save Lifecycle

1. **Serialization**: `getEditorData(true)` iterates through all nodes in `editor.drawflow`.
2. **Cleaning**: `deleteInvalidParams()` removes temporary UI keys (prefixed with `_`) and ensures `indexed_params` matches the module's expected schema.
3. **Transmission**: `saveWorkflow()` performs an AJAX POST to `WorkflowsController::edit`.
4. **Backend Processing**: `Workflow::beforeSave` encodes the array back into a JSON string for the database.
5. **Post-Save**: `Workflow::afterSave` triggers `updateListeningTriggers()` to refresh Redis mappings.

**Sources:** [app/webroot/js/workflows-editor/workflows-editor.js:759-796](), [app/Controller/WorkflowsController.php:79-96](), [app/Model/Workflow.php:130-141]()

### Debug and Execution

The UI allows manual execution for testing:
- **Debug Mode**: Enabling debug mode sends requests to a debug endpoint for each node execution.
- **Jinja2 Support**: Parameters with `jinja_supported: true` are rendered on the server using `WorkflowBaseModule::render_jinja_template` via the `Module` model bridge.

**Sources:** [app/webroot/js/workflows-editor/workflows-editor.js:1705-1730](), [app/Model/WorkflowModules/WorkflowBaseModule.php:129-145](), [app/Model/WorkflowModules/action/Module_webhook.php:31-78]()

---

## Node Configuration Modal

When a user edits a node, `buildModalForBlock()` generates a form based on the module's `params` definition.

| Param Type | HTML Element | Implementation |
|------------|--------------|----------------|
| `input` | `<input type="text">` | Standard string configuration. |
| `select` | `<select>` | Uses `options` key from module class. |
| `textarea` | `<textarea>` | For large payloads or headers. |
| `hash_path` | `<input>` | Specialized for MISP data paths (mapped in `Module_misp_module`). |

**Sources:** [app/webroot/js/workflows-editor/workflows-editor.js:1010-1100](), [app/Model/WorkflowModules/Module_misp_module.php:108-127](), [app/Model/WorkflowModules/action/Module_webhook.php:33-80]()

---

# Page: Dashboard System

# Dashboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [app/Console/Command/DashboardShell.php](app/Console/Command/DashboardShell.php)
- [app/Controller/DashboardsController.php](app/Controller/DashboardsController.php)
- [app/Lib/Dashboard/APIActivityWidget.php](app/Lib/Dashboard/APIActivityWidget.php)
- [app/Lib/Dashboard/AchievementsWidget.php](app/Lib/Dashboard/AchievementsWidget.php)
- [app/Lib/Dashboard/AttackWidget.php](app/Lib/Dashboard/AttackWidget.php)
- [app/Lib/Dashboard/AttributeGeoMapWidget.php](app/Lib/Dashboard/AttributeGeoMapWidget.php)
- [app/Lib/Dashboard/AuthenticationFailureWidget.php](app/Lib/Dashboard/AuthenticationFailureWidget.php)
- [app/Lib/Dashboard/ButtonWidget.php](app/Lib/Dashboard/ButtonWidget.php)
- [app/Lib/Dashboard/CsseCovidMapWidget.php](app/Lib/Dashboard/CsseCovidMapWidget.php)
- [app/Lib/Dashboard/CsseCovidTrendsWidget.php](app/Lib/Dashboard/CsseCovidTrendsWidget.php)
- [app/Lib/Dashboard/CsseCovidWidget.php](app/Lib/Dashboard/CsseCovidWidget.php)
- [app/Lib/Dashboard/EventEvolutionLineWidget.php](app/Lib/Dashboard/EventEvolutionLineWidget.php)
- [app/Lib/Dashboard/LoginsWidget.php](app/Lib/Dashboard/LoginsWidget.php)
- [app/Lib/Dashboard/NewDataStatsWidget.php](app/Lib/Dashboard/NewDataStatsWidget.php)
- [app/Lib/Dashboard/NewOrgsWidget.php](app/Lib/Dashboard/NewOrgsWidget.php)
- [app/Lib/Dashboard/NewUsersWidget.php](app/Lib/Dashboard/NewUsersWidget.php)
- [app/Lib/Dashboard/OrgContributionToplistWidget.php](app/Lib/Dashboard/OrgContributionToplistWidget.php)
- [app/Lib/Dashboard/OrgEvolutionLineWidget.php](app/Lib/Dashboard/OrgEvolutionLineWidget.php)
- [app/Lib/Dashboard/OrganisationListWidget.php](app/Lib/Dashboard/OrganisationListWidget.php)
- [app/Lib/Dashboard/OrganisationMapWidget.php](app/Lib/Dashboard/OrganisationMapWidget.php)
- [app/Lib/Dashboard/OrgsContributorLastMonthWidget.php](app/Lib/Dashboard/OrgsContributorLastMonthWidget.php)
- [app/Lib/Dashboard/OrgsContributorsGeneric.php](app/Lib/Dashboard/OrgsContributorsGeneric.php)
- [app/Lib/Dashboard/OrgsUsingMitreWidget.php](app/Lib/Dashboard/OrgsUsingMitreWidget.php)
- [app/Lib/Dashboard/OrgsUsingObjectsWidget.php](app/Lib/Dashboard/OrgsUsingObjectsWidget.php)
- [app/Lib/Dashboard/PewPewMapWidget.php](app/Lib/Dashboard/PewPewMapWidget.php)
- [app/Lib/Dashboard/RecentAnalystDataWidget.php](app/Lib/Dashboard/RecentAnalystDataWidget.php)
- [app/Lib/Dashboard/RecentEventReportsWidget.php](app/Lib/Dashboard/RecentEventReportsWidget.php)
- [app/Lib/Dashboard/RecentGalaxyClustersWidget.php](app/Lib/Dashboard/RecentGalaxyClustersWidget.php)
- [app/Lib/Dashboard/SharingGraphWidget.php](app/Lib/Dashboard/SharingGraphWidget.php)
- [app/Lib/Dashboard/ThreatActorCountryMapWidget.php](app/Lib/Dashboard/ThreatActorCountryMapWidget.php)
- [app/Lib/Dashboard/TrendingAttributesWidget.php](app/Lib/Dashboard/TrendingAttributesWidget.php)
- [app/Lib/Dashboard/TrendingTagsWidget.php](app/Lib/Dashboard/TrendingTagsWidget.php)
- [app/Lib/Dashboard/UsageDataWidget.php](app/Lib/Dashboard/UsageDataWidget.php)
- [app/Lib/Dashboard/UserContributionToplistWidget.php](app/Lib/Dashboard/UserContributionToplistWidget.php)
- [app/Model/Dashboard.php](app/Model/Dashboard.php)
- [app/Test/PewPewMapWidgetTest.php](app/Test/PewPewMapWidgetTest.php)
- [app/View/Dashboards/index.ctp](app/View/Dashboards/index.ctp)
- [app/View/Dashboards/render_widget.ctp](app/View/Dashboards/render_widget.ctp)
- [app/View/Elements/dashboard/Widgets/Achievements.ctp](app/View/Elements/dashboard/Widgets/Achievements.ctp)
- [app/View/Elements/dashboard/Widgets/Attack.ctp](app/View/Elements/dashboard/Widgets/Attack.ctp)
- [app/View/Elements/dashboard/Widgets/BarChart.ctp](app/View/Elements/dashboard/Widgets/BarChart.ctp)
- [app/View/Elements/dashboard/Widgets/Button.ctp](app/View/Elements/dashboard/Widgets/Button.ctp)
- [app/View/Elements/dashboard/Widgets/FeedList.ctp](app/View/Elements/dashboard/Widgets/FeedList.ctp)
- [app/View/Elements/dashboard/Widgets/HealthList.ctp](app/View/Elements/dashboard/Widgets/HealthList.ctp)
- [app/View/Elements/dashboard/Widgets/Index.ctp](app/View/Elements/dashboard/Widgets/Index.ctp)
- [app/View/Elements/dashboard/Widgets/MultiLineChart.ctp](app/View/Elements/dashboard/Widgets/MultiLineChart.ctp)
- [app/View/Elements/dashboard/Widgets/NetworkGraph.ctp](app/View/Elements/dashboard/Widgets/NetworkGraph.ctp)
- [app/View/Elements/dashboard/Widgets/OrgsPictures.ctp](app/View/Elements/dashboard/Widgets/OrgsPictures.ctp)
- [app/View/Elements/dashboard/Widgets/PewPewMap.ctp](app/View/Elements/dashboard/Widgets/PewPewMap.ctp)
- [app/View/Elements/dashboard/Widgets/SimpleList.ctp](app/View/Elements/dashboard/Widgets/SimpleList.ctp)
- [app/View/Elements/dashboard/Widgets/StatGrid.ctp](app/View/Elements/dashboard/Widgets/StatGrid.ctp)
- [app/View/Elements/dashboard/Widgets/WorldMap.ctp](app/View/Elements/dashboard/Widgets/WorldMap.ctp)
- [app/View/Elements/dashboard/widget/wrapper.ctp](app/View/Elements/dashboard/widget/wrapper.ctp)
- [app/View/Events/legacy_automation.ctp](app/View/Events/legacy_automation.ctp)
- [app/View/Helper/ScopedCSSHelper.php](app/View/Helper/ScopedCSSHelper.php)
- [app/View/Layouts/dashboard.ctp](app/View/Layouts/dashboard.ctp)
- [app/View/Layouts/default.ctp](app/View/Layouts/default.ctp)
- [app/View/Taxonomies/ajax/taxonomy_tags.ctp](app/View/Taxonomies/ajax/taxonomy_tags.ctp)
- [app/View/Themed/Overmind/Elements/dashboard/widget/wrapper.ctp](app/View/Themed/Overmind/Elements/dashboard/widget/wrapper.ctp)
- [app/View/Themed/Overmind/Layouts/dashboard.ctp](app/View/Themed/Overmind/Layouts/dashboard.ctp)
- [app/View/Themed/Overmind/webroot/css/dashboard/overmind.css](app/View/Themed/Overmind/webroot/css/dashboard/overmind.css)
- [app/webroot/css/dashboard/dashboard.default.css](app/webroot/css/dashboard/dashboard.default.css)
- [app/webroot/css/dashboard/dashboard.midnight.css](app/webroot/css/dashboard/dashboard.midnight.css)
- [app/webroot/img/favicon.png](app/webroot/img/favicon.png)
- [app/webroot/js/dashboard/board.module.mjs](app/webroot/js/dashboard/board.module.mjs)
- [app/webroot/js/dashboard/canonical/analysis_filter.mjs](app/webroot/js/dashboard/canonical/analysis_filter.mjs)
- [app/webroot/js/dashboard/canonical/attribute_type_filter.mjs](app/webroot/js/dashboard/canonical/attribute_type_filter.mjs)
- [app/webroot/js/dashboard/canonical/galaxy_cluster_filter.mjs](app/webroot/js/dashboard/canonical/galaxy_cluster_filter.mjs)
- [app/webroot/js/dashboard/charts/charts.module.mjs](app/webroot/js/dashboard/charts/charts.module.mjs)
- [app/webroot/js/dashboard/charts/vendor/LICENSE.d3-geo](app/webroot/js/dashboard/charts/vendor/LICENSE.d3-geo)
- [app/webroot/js/dashboard/charts/vendor/LICENSE.d3-geo-projection](app/webroot/js/dashboard/charts/vendor/LICENSE.d3-geo-projection)
- [app/webroot/js/dashboard/charts/vendor/VENDORING.md](app/webroot/js/dashboard/charts/vendor/VENDORING.md)
- [app/webroot/js/dashboard/charts/vendor/char.png](app/webroot/js/dashboard/charts/vendor/char.png)
- [app/webroot/js/dashboard/charts/vendor/d3-geo.bundle.mjs](app/webroot/js/dashboard/charts/vendor/d3-geo.bundle.mjs)
- [app/webroot/js/dashboard/charts/vendor/earth-dark-2k.jpg](app/webroot/js/dashboard/charts/vendor/earth-dark-2k.jpg)
- [app/webroot/js/dashboard/charts/vendor/earth-day-2k.jpg](app/webroot/js/dashboard/charts/vendor/earth-day-2k.jpg)
- [app/webroot/js/dashboard/charts/vendor/earth-night-2k.jpg](app/webroot/js/dashboard/charts/vendor/earth-night-2k.jpg)
- [app/webroot/js/dashboard/charts/vendor/echarts.bundle.mjs](app/webroot/js/dashboard/charts/vendor/echarts.bundle.mjs)
- [app/webroot/js/dashboard/charts/vendor/planet_nacre.png](app/webroot/js/dashboard/charts/vendor/planet_nacre.png)
- [app/webroot/js/dashboard/config-io.module.mjs](app/webroot/js/dashboard/config-io.module.mjs)
- [app/webroot/js/dashboard/configure.module.mjs](app/webroot/js/dashboard/configure.module.mjs)
- [app/webroot/js/dashboard/gallery.module.mjs](app/webroot/js/dashboard/gallery.module.mjs)
- [app/webroot/js/dashboard/gallery/render-thumbs.mjs](app/webroot/js/dashboard/gallery/render-thumbs.mjs)
- [app/webroot/js/dashboard/refresh-indicator.module.mjs](app/webroot/js/dashboard/refresh-indicator.module.mjs)
- [app/webroot/js/dashboard/scheduler.module.mjs](app/webroot/js/dashboard/scheduler.module.mjs)
- [app/webroot/js/dashboard/toolbar.module.mjs](app/webroot/js/dashboard/toolbar.module.mjs)
- [docs/dev/analyst-dashboard-handoff.md](docs/dev/analyst-dashboard-handoff.md)
- [docs/dev/analyst-dashboard-prd.md](docs/dev/analyst-dashboard-prd.md)
- [docs/dev/analyst-dashboard-progress.md](docs/dev/analyst-dashboard-progress.md)
- [docs/dev/dashboard-design-decisions.md](docs/dev/dashboard-design-decisions.md)
- [docs/dev/dashboard-handoff.md](docs/dev/dashboard-handoff.md)
- [docs/dev/dashboard-prd.md](docs/dev/dashboard-prd.md)
- [docs/dev/dashboard-progress.md](docs/dev/dashboard-progress.md)

</details>



The MISP Dashboard v2 system provides a theme-native, highly interactive workspace for threat intelligence analysts. It replaces the legacy Gridstack-based implementation with a custom CSS Grid layout engine, a schema-driven widget configuration system, and a consolidated charting layer based on Apache ECharts.

## Architecture Overview

The dashboard system is split into a PHP-based data layer and an ESM-based JavaScript frontend. The system follows an atomic-transaction model for layout changes while allowing immediate persistence for filter-based "bulk edits" via the global toolbar.

### Data Flow and Component Interaction

The following diagram illustrates the lifecycle of a dashboard request, from the `DashboardsController` to the frontend `BoardModule`.

```mermaid
graph TD
    subgraph "Server Space (CakePHP)"
        C["DashboardsController::index()"] --> M["Dashboard::getDashboardTemplate()"]
        C --> LF["LayoutFixup::applyReadFixups()"]
        C --> WS["WidgetSchema::getSchema()"]
        C --> V["View/Dashboards/index.ctp"]
    end

    subgraph "Frontend Space (ESM Modules)"
        V -- "Initializes" --> BM["board.module.mjs (BoardModule)"]
        BM -- "Spawns" --> GM["grid.module.mjs (GridModule)"]
        BM -- "Spawns" --> TM["toolbar.module.mjs (ToolbarModule)"]
        BM -- "Spawns" --> CM["charts.module.mjs (ChartsModule)"]
        
        BM -- "fetch(/dashboards/renderWidget)" --> RC["DashboardsController::renderWidget()"]
        RC -- "instantiates" --> W["*Widget PHP Class"]
        W -- "returns data" --> RC
        RC -- "renders" --> CT["Widget .ctp Template"]
        CT -- "HTML + JSON Payload" --> BM
        BM -- "injects" --> DOM["DOM Container"]
        DOM -- "ResizeObserver" --> CM
    end
```
**Sources:** [app/Controller/DashboardsController.php:30-65](), [app/webroot/js/dashboard/board.module.mjs:1-50](), [docs/dev/dashboard-prd.md:103-128]()

---

## Layout Engine (Grid & Drag-and-Drop)

The dashboard utilizes **CSS Grid** for layout and **Pragmatic Drag and Drop** for interaction. This replaces the legacy Gridstack library to reduce bundle size and provide smoother integration with MISP's design tokens.

### Grid Logic
- **12-Column System:** The grid is defined by `--misp-dash-grid-cols` (default 12) and `--misp-dash-grid-row-h` (default 80px) [app/webroot/css/dashboard/dashboard.default.css:88-92]().
- **Collision Detection:** The `GridModule` handles live position tracking, snap-to-cell, and downward-cascade when a tile overlaps others [docs/dev/dashboard-progress.md:125-130]().
- **Persistence:** Layouts are saved as a bare array of widget objects in the `UserSetting` table under the `dashboard` key [docs/dev/dashboard-design-decisions.md:67-68]().

**Sources:** [docs/dev/dashboard-design-decisions.md:19-35](), [app/webroot/js/dashboard/board.module.mjs:100-150]()

---

## Widget System

Widgets are PHP classes residing in `app/Lib/Dashboard/`. Each widget implements a `handler()` method that returns structured data for the frontend.

### Widget Lifecycle
1.  **Registration:** Widgets declare a `$schema` and `$category` to appear in the Dashboard Gallery [app/Controller/DashboardsController.php:74-84]().
2.  **Configuration:** The `ConfigureModule` generates a UI form based on the widget's `$schema` (PRD §G3).
3.  **Rendering:** The `DashboardsController::renderWidget()` method calls the widget handler and passes the result to a specific `.ctp` element in `app/View/Elements/dashboard/Widgets/` [app/Controller/DashboardsController.php:155-170]().
4.  **Auto-Refresh:** A client-side scheduler (`BoardModule`) manages per-widget refresh timers based on `autoRefreshDelay` [app/Controller/DashboardsController.php:88-90]().

### The Analyst Roster
The system includes a specialized set of widgets for analysts (PRD §3):
- **Trending Engine:** Parametrized engine for momentum-based trends (CVEs, Threat Actors) [docs/dev/analyst-dashboard-prd.md:54-57]().
- **New-Data Stats:** A `StatGrid` view showing volume deltas and targeting metrics [docs/dev/analyst-dashboard-prd.md:60]().
- **Overlap Widget:** Correlation-anchored view showing intel overlapping the user's organization [docs/dev/analyst-dashboard-prd.md:61]().

**Sources:** [app/Controller/DashboardsController.php:93-133](), [docs/dev/analyst-dashboard-prd.md:47-73]()

---

## Charting and Visualization

MISP Dashboard v2 consolidates all visualizations on **Apache ECharts**.

### Implementation Details
- **Static Scans:** The `ChartsModule` scans the DOM for `data-misp-chart` attributes and `data-misp-chart-payload` JSON blobs [app/webroot/js/dashboard/charts/charts.module.mjs:9-12]().
- **Theming:** ECharts themes are registered at runtime by reading CSS custom properties (tokens) from the DOM, ensuring charts match the active MISP theme [app/webroot/js/dashboard/charts/charts.module.mjs:98-105]().
- **Geo Maps:** Uses `d3-geo` projections (Natural Earth 1, Robinson) for area-faithful world maps [app/webroot/js/dashboard/charts/charts.module.mjs:147-153]().

### Chart Data Flow
```mermaid
sequenceDiagram
    participant B as board.module.mjs
    participant C as charts.module.mjs
    participant E as ECharts Library

    B->>B: injectWidgetHTML(html)
    B->>C: scan(container)
    C->>C: find("[data-misp-chart]")
    C->>C: JSON.parse(payload)
    C->>E: init(element, 'misp-theme')
    C->>E: setOption(optionBuilder(payload))
    Note over C,E: ResizeObserver triggers E.resize() on grid change
```
**Sources:** [app/webroot/js/dashboard/charts/charts.module.mjs:19-70](), [docs/dev/dashboard-design-decisions.md:75-92]()

---

## Theming and Appearance

The dashboard implements a four-level theming system to support the legacy Bootstrap 2.3.2 UI, the Overmind theme, and the UiBeta theme.

### CSS Token System
Base styling is driven by CSS custom properties defined in `dashboard.default.css`:
- `--misp-dash-surface`: Main background.
- `--misp-dash-accent`: Primary interaction color.
- `--misp-dash-border`: UI boundaries.

### Dark Mode (Midnight)
A stopgap local toggle (`DD-51`) allows users to switch between light and dark modes.
- **Persistence:** Saved in `UserSetting:dashboard_theme` (`auto`|`light`|`dark`) [docs/dev/dashboard-handoff.md:37-43]().
- **No-FOUC:** A `theme_boot.ctp` inline script sets `data-theme="midnight"` on the `<html>` element before the first paint [docs/dev/dashboard-handoff.md:56-63]().

**Sources:** [app/webroot/css/dashboard/dashboard.default.css:26-92](), [docs/dev/dashboard-handoff.md:25-34]()

---

## Key Functions and Classes

| Entity | Role | Location |
| :--- | :--- | :--- |
| `DashboardsController` | Main entry point for rendering and persistence. | `app/Controller/DashboardsController.php` |
| `Dashboard` | Model handling template resolution and widget loading. | `app/Model/Dashboard.php` |
| `LayoutFixup` | Utility for normalizing legacy dashboard JSON blobs. | `app/Lib/Dashboard/Tools/LayoutFixup.php` |
| `BoardModule` | Orchestrates the frontend lifecycle and auto-refresh. | `app/webroot/js/dashboard/board.module.mjs` |
| `GridModule` | Manages CSS Grid math, collisions, and drag-and-drop. | `app/webroot/js/dashboard/grid.module.mjs` |
| `ChartsModule` | ECharts integration and option builders. | `app/webroot/js/dashboard/charts/charts.module.mjs` |

**Sources:** [app/Controller/DashboardsController.php:11-15](), [app/webroot/js/dashboard/board.module.mjs:1-20](), [docs/dev/dashboard-progress.md:125-130]()

---

# Page: Overmind Theme and Generic UI Components

# Overmind Theme and Generic UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Model/Behavior/LightPaginatorBehavior.php](app/Model/Behavior/LightPaginatorBehavior.php)
- [app/View/Elements/genericElements/IndexTable/Fields/actions.ctp](app/View/Elements/genericElements/IndexTable/Fields/actions.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/boolean.ctp](app/View/Elements/genericElements/IndexTable/Fields/boolean.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/datetime.ctp](app/View/Elements/genericElements/IndexTable/Fields/datetime.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/generic_field.ctp](app/View/Elements/genericElements/IndexTable/Fields/generic_field.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/org.ctp](app/View/Elements/genericElements/IndexTable/Fields/org.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/selector.ctp](app/View/Elements/genericElements/IndexTable/Fields/selector.ctp)
- [app/View/Elements/genericElements/IndexTable/headers.ctp](app/View/Elements/genericElements/IndexTable/headers.ctp)
- [app/View/Elements/genericElements/IndexTable/index_table.ctp](app/View/Elements/genericElements/IndexTable/index_table.ctp)
- [app/View/Elements/genericElements/IndexTable/pagination_counter.ctp](app/View/Elements/genericElements/IndexTable/pagination_counter.ctp)
- [app/View/Elements/genericElements/IndexTable/pagination_links.ctp](app/View/Elements/genericElements/IndexTable/pagination_links.ctp)
- [app/View/Elements/genericElements/IndexTable/row.ctp](app/View/Elements/genericElements/IndexTable/row.ctp)
- [app/View/Themed/Overmind/Elements/Attributes/index.ctp](app/View/Themed/Overmind/Elements/Attributes/index.ctp)
- [app/View/Themed/Overmind/Elements/Objects/index.ctp](app/View/Themed/Overmind/Elements/Objects/index.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/attribute_value.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/attribute_value.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/checkbox.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/checkbox.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/distribution.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/distribution.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/event_info.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/event_info.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/galaxy.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/galaxy.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/info.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/info.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/organisation.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/organisation.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/published.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/published.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/selector.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/selector.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/filter_bar.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/filter_bar.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/index_card.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/index_card.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/index_table.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/index_table.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/multi_select_toolbar.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/multi_select_toolbar.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/row.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/row.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/Modals/galaxy_picker.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/Modals/galaxy_picker.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/Modals/tag_picker.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/Modals/tag_picker.ctp)
- [app/View/Themed/Overmind/Elements/headerSection.ctp](app/View/Themed/Overmind/Elements/headerSection.ctp)
- [app/View/Themed/Overmind/Events/index.ctp](app/View/Themed/Overmind/Events/index.ctp)
- [app/View/Themed/Overmind/Events/view_attributes.ctp](app/View/Themed/Overmind/Events/view_attributes.ctp)
- [app/View/Themed/Overmind/Layouts/default.ctp](app/View/Themed/Overmind/Layouts/default.ctp)
- [app/View/Themed/Overmind/Pages/doc/categories_and_types.ctp](app/View/Themed/Overmind/Pages/doc/categories_and_types.ctp)
- [app/View/Themed/Overmind/ShadowAttributes/ajax/proposalDiscardConfirmationForm.ctp](app/View/Themed/Overmind/ShadowAttributes/ajax/proposalDiscardConfirmationForm.ctp)
- [app/View/Themed/Overmind/Sightings/ajax/quickAddConfirmationForm.ctp](app/View/Themed/Overmind/Sightings/ajax/quickAddConfirmationForm.ctp)
- [app/View/Users/admin_mass_toggle_field.ctp](app/View/Users/admin_mass_toggle_field.ctp)
- [app/webroot/css/bootstrap5-custom.min.css](app/webroot/css/bootstrap5-custom.min.css)
- [app/webroot/css/bootstrap5-custom.min.css.map](app/webroot/css/bootstrap5-custom.min.css.map)
- [app/webroot/css/bootstrap5-custom.scss](app/webroot/css/bootstrap5-custom.scss)
- [app/webroot/css/mainOvermind.css](app/webroot/css/mainOvermind.css)
- [app/webroot/css/tom-select.bootstrap5.min.css.map](app/webroot/css/tom-select.bootstrap5.min.css.map)
- [app/webroot/js/bootstrap.bundle.min.js](app/webroot/js/bootstrap.bundle.min.js)
- [app/webroot/js/mispOvermind.js](app/webroot/js/mispOvermind.js)

</details>



The **Overmind** theme is a modern UI overhaul for MISP built on **Bootstrap 5**. It introduces a streamlined visual identity, native dark mode support, and a highly modular scaffolding system for building data-rich views. The core of this system consists of generic components for tables, cards, and forms that allow for consistent data representation across different models (Events, Attributes, Galaxies, etc.).

## 1. Overmind Theme Architecture

Overmind is implemented as a CakePHP theme, located in `app/View/Themed/Overmind/`. It transitions the application away from legacy Bootstrap 2/3 patterns to a utility-first approach.

### Key Visual Constants
The theme defines a set of CSS variables for core MISP entities to ensure visual consistency:
[app/webroot/css/mainOvermind.css:1-17]()

| Entity | CSS Variable | Color (Hex) |
| :--- | :--- | :--- |
| Event | `--event` | `#1892B1` |
| Object | `--object` | `#524948` |
| Attribute | `--attribute` | `#97CC04` |
| Tag | `--tag` | `#DB6A47` |
| Galaxy | `--galaxy` | `#8B5CF6` |
| Sighting | `--sighting` | `#890096` |

### Layout and Dark Mode
The main layout is defined in `default.ctp`. It manages the loading of Bootstrap 5 resources and defines which controllers/actions are opted into the BS5 rendering engine via the `$bootstrap5Pages` array [app/View/Themed/Overmind/Layouts/default.ctp:10-140]().

Dark mode is handled client-side via `mispOvermind.js`. It toggles the `data-bs-theme` attribute on the `html` element and persists the preference in `localStorage` [app/webroot/js/mispOvermind.js:7-27]().

Sources: [app/View/Themed/Overmind/Layouts/default.ctp](), [app/webroot/css/mainOvermind.css](), [app/webroot/js/mispOvermind.js]()

---

## 2. Generic UI Scaffolding: IndexTable

The `IndexTable` is a recursive element system used to render searchable, paginated lists of data. It abstracts the complexities of CakePHP pagination and provides a standardized way to define table columns and actions.

### Component Data Flow
The `IndexTable` receives a configuration array containing the data, field definitions, and top bar actions.

```mermaid
graph TD
    Controller["Controller Action"] -->|Config Array| IndexTable["IndexTable/index_table.ctp"]
    IndexTable -->|Loop| Row["IndexTable/row.ctp"]
    Row -->|Field Mapping| Field["IndexTable/Fields/*.ctp"]
    IndexTable -->|Scaffold| TopBar["ListTopBar/scaffold.ctp"]
    TopBar -->|Render| FilterBar["IndexTable/filter_bar.ctp"]
```

### Key Functions and Elements
*   **`index_table.ctp`**: The entry point. It handles the table wrapper, pagination links, and iterates through rows [app/View/Elements/genericElements/IndexTable/index_table.ctp:72-97]().
*   **`filter_bar.ctp`**: Renders the search input and dropdown filters. It re-populates values from the URL to ensure filters survive page reloads [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/filter_bar.ctp:38-70]().
*   **Field Elements**: Specialized renderers for different data types:
    *   `checkbox.ctp`: Handles mass-selection logic and ACL-gated deletion permissions [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/checkbox.ctp:35-105]().
    *   `actions.ctp`: Generates icon-based buttons for row actions (Edit, Delete, etc.) with support for complex requirements via closures [app/View/Elements/genericElements/IndexTable/Fields/actions.ctp:21-40]().
    *   `galaxy.ctp`: Renders complex galaxy clusters with color palettes and "expand" logic for large sets [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/galaxy.ctp:108-177]().

Sources: [app/View/Elements/genericElements/IndexTable/index_table.ctp](), [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/filter_bar.ctp](), [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/checkbox.ctp](), [app/View/Elements/genericElements/IndexTable/Fields/actions.ctp]()

---

## 3. Header Section and Navigation

The `headerSection.ctp` provides a unified page header including breadcrumbs, titles, record counts, and primary action buttons.

### Header Configuration
Controllers set variables that the header consumes:
*   `$headerTitle`: The main display title.
*   `$headerCount`: Displayed as a pill badge next to the title. It supports abbreviated formatting (e.g., "1.4K") [app/View/Themed/Overmind/Elements/headerSection.ctp:48-61]().
*   `$headerActions`: An array of buttons (types: `navigate`, `action`, `modal`) [app/View/Themed/Overmind/Elements/headerSection.ctp:107-156]().

### Example Implementation (Events Index)
In `Events/index.ctp`, the header is configured to include an "Add Event" button and a "From Template" picker:
[app/View/Themed/Overmind/Events/index.ctp:17-35]()

Sources: [app/View/Themed/Overmind/Elements/headerSection.ctp](), [app/View/Themed/Overmind/Events/index.ctp]()

---

## 4. Reusable JavaScript Components

The `mispOvermind.js` file contains the logic for Bootstrap 5 interactions, AJAX modals, and notifications.

### Modal System
The platform uses a single shared modal container (`#mainModal`).
*   **`openModal(url, size)`**: Fetches content via AJAX and injects it into the modal body. It automatically executes scripts found in the returned HTML within an IIFE to prevent global scope pollution [app/webroot/js/mispOvermind.js:113-147]().
*   **`openModalChained(url, size)`**: Closes the current modal before opening a new one to prevent backdrop stacking issues [app/webroot/js/mispOvermind.js:151-163]().

### UI Interaction Entities

```mermaid
sequenceDiagram
    participant User
    participant DOM as Browser DOM
    participant JS as mispOvermind.js
    participant API as MISP Controller

    User->>DOM: Click "Add Event"
    DOM->>JS: openModal(url)
    JS->>API: GET /events/add (X-Requested-With: XMLHttpRequest)
    API-->>JS: Return HTML Form
    JS->>DOM: Inject HTML into #mainModalBody
    JS->>JS: initTomSelect()
    JS->>DOM: bootstrap.Modal.show()
```

### Toast Notifications
Standardized notifications are triggered via `showToast(message, variant)`. It dynamically creates a Bootstrap Toast element in the `mainToastContainer` and destroys it after the delay [app/webroot/js/mispOvermind.js:32-49]().

Sources: [app/webroot/js/mispOvermind.js]()

---

## 5. Generic Form Scaffolding

MISP uses a system of `init...Form` functions in JavaScript to bootstrap complex UI components within modals or dynamic views.

| Function | File Reference | Purpose |
| :--- | :--- | :--- |
| `initTomSelect` | [app/webroot/js/mispOvermind.js:138]() | Initializes searchable dropdowns using TomSelect. |
| `initCollectionForm` | [app/webroot/js/mispOvermind.js:139]() | Sets up event listeners for Collection creation/editing. |
| `initServerForm` | [app/webroot/js/mispOvermind.js:141]() | Handles Server sync and connection test UI logic. |
| `showConfirmModal` | [app/webroot/js/mispOvermind.js:63]() | Displays a non-AJAX confirmation dialog with custom callbacks. |

Sources: [app/webroot/js/mispOvermind.js]()

---

# Page: Automation and Background Processing

# Automation and Background Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [INSTALL/setup/config.php](INSTALL/setup/config.php)
- [app/Console/Command/AdminShell.php](app/Console/Command/AdminShell.php)
- [app/Console/Command/StartWorkerShell.php](app/Console/Command/StartWorkerShell.php)
- [app/Console/Command/WorkerShell.php](app/Console/Command/WorkerShell.php)
- [app/Lib/Tools/BackgroundJobs/BackgroundJob.php](app/Lib/Tools/BackgroundJobs/BackgroundJob.php)
- [app/Lib/Tools/BackgroundJobs/Worker.php](app/Lib/Tools/BackgroundJobs/Worker.php)
- [app/Lib/Tools/BackgroundJobsTool.php](app/Lib/Tools/BackgroundJobsTool.php)
- [app/files/feed-metadata/defaults.json](app/files/feed-metadata/defaults.json)
- [app/files/feed-metadata/schema.json](app/files/feed-metadata/schema.json)
- [build/github-action-ci-apache](build/github-action-ci-apache)
- [debian/patches/Add-CakeResque-Config.patch](debian/patches/Add-CakeResque-Config.patch)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [tests/build-test.sh](tests/build-test.sh)
- [tests/check_requirements.py](tests/check_requirements.py)
- [tests/curl_tests_GH.sh](tests/curl_tests_GH.sh)
- [tests/modify_config.php](tests/modify_config.php)
- [tests/testlive_comprehensive_local.py](tests/testlive_comprehensive_local.py)

</details>



MISP provides robust automation capabilities and background processing to handle resource-intensive tasks, execute scheduled operations, and automate threat intelligence workflows. This page covers the core components that enable automation in MISP: the background jobs system, workflow engine, and scheduled tasks.

For information about REST API automation, see [Data Sharing and Integration](#4).

## Background Jobs System

MISP uses a background jobs system to offload time-consuming operations from web requests, improving responsiveness and user experience. The system has evolved from legacy `CakeResque` implementations to a more integrated `SimpleBackgroundJobs` approach managed by the `BackgroundJobsTool`.

### Job Architecture

```mermaid
flowchart TD
    subgraph "Job Entry Points"
        UserAction["User Action (Controller)"]
        APICall["REST API (RestResponseComponent)"]
        CLI["Shell Command (AdminShell/ServerShell)"]
    end

    subgraph "Job Orchestration"
        BJT["BackgroundJobsTool"]
        Redis["Redis (Key-Value Store)"]
    end

    subgraph "Worker Layer"
        SW["StartWorkerShell"]
        WorkerObj["Worker Class"]
        JobObj["BackgroundJob Class"]
    end

    UserAction --> BJT
    APICall --> BJT
    CLI --> BJT

    BJT -->|"enqueue()"| Redis
    SW -->|"dequeue()"| Redis
    SW --> WorkerObj
    WorkerObj -->|"run()"| JobObj
    JobObj -->|"proc_open()"| CLI
```
Sources: [app/Lib/Tools/BackgroundJobsTool.php:39-162](), [app/Console/Command/StartWorkerShell.php:45-67](), [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:71-90]()

The background jobs system consists of three main components:
1.  **Job Creation**: Managed via `BackgroundJobsTool::enqueue()`, which serializes command arguments and pushes them to Redis [app/Lib/Tools/BackgroundJobsTool.php:206-220]().
2.  **Job Queue**: Jobs are stored in Redis using a namespace (default: `background_jobs`) with unique UUIDs [app/Lib/Tools/BackgroundJobsTool.php:111-112]().
3.  **Worker Processes**: `StartWorkerShell` instances run as long-lived CLI processes, often managed by `Supervisor` [app/Lib/Tools/BackgroundJobsTool.php:13-38]().

### Job Types and Queues

MISP defines several specialized queues to ensure that critical tasks (like emails) are not delayed by heavy tasks (like cache generation).

| Queue Name | Constant | Purpose |
| :--- | :--- | :--- |
| `default` | `DEFAULT_QUEUE` | General-purpose tasks |
| `email` | `EMAIL_QUEUE` | Outbound notifications |
| `cache` | `CACHE_QUEUE` | Export and correlation caching |
| `prio` | `PRIO_QUEUE` | High-priority interactive tasks |
| `update` | `UPDATE_QUEUE` | Metadata and system updates |
| `scheduler` | `SCHEDULER_QUEUE` | Tasks triggered by the internal scheduler |

Sources: [app/Lib/Tools/BackgroundJobsTool.php:57-71]()

Jobs progress through the following lifecycle statuses:
-   **Waiting (1)**: Queued in Redis, awaiting a free worker [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:8-8]().
-   **Running (2)**: Picked up by `StartWorkerShell` and executed via `proc_open` [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:9-9]().
-   **Failed (3)**: The underlying shell command returned a non-zero exit code or threw an exception [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:10-10]().
-   **Completed (4)**: Task finished successfully [app/Lib/Tools/BackgroundJobs/BackgroundJob.php:11-11]().

For more details on worker management and queue configuration, see [Background Jobs and CLI Tools](#6.3).

## Workflow Engine

The Workflow engine allows users to define logic-based automation triggered by system events (e.g., event creation, attribute saving).

### Workflow Execution Flow

```mermaid
flowchart LR
    subgraph "Trigger Event"
        T["Event/Attribute Trigger"]
    end

    subgraph "Execution"
        WM["Workflow Model"]
        WGT["WorkflowGraphTool"]
        WBM["WorkflowBaseModule"]
    end

    T -->|"executeWorkflowForTrigger()"| WM
    WM -->|"walkGraph()"| WGT
    WGT -->|"exec()"| WBM
```
Sources: [app/Lib/Tools/BackgroundJobsTool.php:77-84](), [app/Console/Command/AdminShell.php:20-43]()

Workflows are composed of:
-   **Triggers**: Hooks into the MISP lifecycle.
-   **Logic**: Conditionals (if/else) that evaluate data in the "Roaming Data" payload.
-   **Actions**: Operations such as tagging, sending to ZMQ, or calling external modules.

For details on building and executing these graphs, see [Workflows](#6.1).

## Correlation Engine

The correlation engine automatically links attributes across events based on shared values. It supports different modes to balance performance and security:
-   **Default**: Standard ACL-aware correlation.
-   **NoAcl**: Faster correlation for large datasets where strict ACL checks are deferred.
-   **OnDemand**: Correlations calculated only when requested in the UI.

The engine handles value normalization (e.g., domain defanging) and manages "over-correlation" for common values (like `8.8.8.8`) using `OverCorrelatingValue` and `CorrelationExclusion` rules.

For detailed implementation of the engine, see [Correlation Engine](#6.2).

## Command Line Interface (CLI)

MISP's CLI is the primary interface for system-level automation and background task execution.

### Core Admin Shells

| Shell | File Path | Primary Purpose |
| :--- | :--- | :--- |
| `AdminShell` | `app/Console/Command/AdminShell.php` | System maintenance, updates, and schema management. |
| `ServerShell` | `app/Console/Command/ServerShell.php` | Managing sync, push/pull operations, and server metadata. |
| `EventShell` | `app/Console/Command/EventShell.php` | Bulk event operations and caching. |
| `StartWorkerShell` | `app/Console/Command/StartWorkerShell.php` | The entry point for background job workers. |

Sources: [app/Console/Command/AdminShell.php:19-43](), [app/Console/Command/StartWorkerShell.php:7-16]()

### Common CLI Tasks
-   **Updates**: `cake Admin updateJSON` [app/Console/Command/AdminShell.php:48-50]().
-   **Database**: `cake Admin runDBScript [script]` [app/Console/Command/AdminShell.php:158-165]().
-   **Cleanup**: `cake Admin removeOrphanedCorrelations` [app/Console/Command/AdminShell.php:123-125]().

For a full list of commands and syntax, see [Command Line Interface](#6.4).

## Integration and External Processing

MISP facilitates integration with external automation tools via:
-   **ZeroMQ (ZMQ)**: Real-time publishing of MISP events to a message bus.
-   **PyMISP**: The official Python library used extensively in testing and external scripts [tests/testlive_comprehensive_local.py:16-18]().
-   **STIX/TAXII**: Automation of standardized threat intel exchange [tests/build-test.sh:14-32]().

Sources: [app/Console/Command/AdminShell.php:144-146](), [requirements.txt:6-10]()

---

# Page: Workflows

# Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Command/WorkflowShell.php](app/Console/Command/WorkflowShell.php)
- [app/Controller/ModulesController.php](app/Controller/ModulesController.php)
- [app/Controller/WorkflowsController.php](app/Controller/WorkflowsController.php)
- [app/Lib/Tools/WorkflowFormatConverterTool.php](app/Lib/Tools/WorkflowFormatConverterTool.php)
- [app/Lib/Tools/WorkflowGraphTool.php](app/Lib/Tools/WorkflowGraphTool.php)
- [app/Lib/WorkflowModules/action/Module_blueprint_action_module.php](app/Lib/WorkflowModules/action/Module_blueprint_action_module.php)
- [app/Model/AttachmentScan.php](app/Model/AttachmentScan.php)
- [app/Model/Module.php](app/Model/Module.php)
- [app/Model/Workflow.php](app/Model/Workflow.php)
- [app/Model/WorkflowModules/Module_misp_module.php](app/Model/WorkflowModules/Module_misp_module.php)
- [app/Model/WorkflowModules/WorkflowBaseModule.php](app/Model/WorkflowModules/WorkflowBaseModule.php)
- [app/Model/WorkflowModules/action/Module_assign_country_from_enrichment.php](app/Model/WorkflowModules/action/Module_assign_country_from_enrichment.php)
- [app/Model/WorkflowModules/action/Module_attach_enrichment.php](app/Model/WorkflowModules/action/Module_attach_enrichment.php)
- [app/Model/WorkflowModules/action/Module_attach_warninglist.php](app/Model/WorkflowModules/action/Module_attach_warninglist.php)
- [app/Model/WorkflowModules/action/Module_attribute_edition_operation.php](app/Model/WorkflowModules/action/Module_attribute_edition_operation.php)
- [app/Model/WorkflowModules/action/Module_attribute_ids_flag_operation.php](app/Model/WorkflowModules/action/Module_attribute_ids_flag_operation.php)
- [app/Model/WorkflowModules/action/Module_enrich_event.php](app/Model/WorkflowModules/action/Module_enrich_event.php)
- [app/Model/WorkflowModules/action/Module_ms_teams_webhook.php](app/Model/WorkflowModules/action/Module_ms_teams_webhook.php)
- [app/Model/WorkflowModules/action/Module_notify_user_toast.php](app/Model/WorkflowModules/action/Module_notify_user_toast.php)
- [app/Model/WorkflowModules/action/Module_push_zmq.php](app/Model/WorkflowModules/action/Module_push_zmq.php)
- [app/Model/WorkflowModules/action/Module_send_log_mail.php](app/Model/WorkflowModules/action/Module_send_log_mail.php)
- [app/Model/WorkflowModules/action/Module_send_mail.php](app/Model/WorkflowModules/action/Module_send_mail.php)
- [app/Model/WorkflowModules/action/Module_splunk_hec_export.php](app/Model/WorkflowModules/action/Module_splunk_hec_export.php)
- [app/Model/WorkflowModules/action/Module_stop_execution.php](app/Model/WorkflowModules/action/Module_stop_execution.php)
- [app/Model/WorkflowModules/action/Module_tag_operation.php](app/Model/WorkflowModules/action/Module_tag_operation.php)
- [app/Model/WorkflowModules/action/Module_webhook.php](app/Model/WorkflowModules/action/Module_webhook.php)
- [app/Model/WorkflowModules/logic/Module_aggregate_comparator_if.php](app/Model/WorkflowModules/logic/Module_aggregate_comparator_if.php)
- [app/Model/WorkflowModules/logic/Module_concurrent_task.php](app/Model/WorkflowModules/logic/Module_concurrent_task.php)
- [app/Model/WorkflowModules/logic/Module_count_if.php](app/Model/WorkflowModules/logic/Module_count_if.php)
- [app/Model/WorkflowModules/logic/Module_distribution_if.php](app/Model/WorkflowModules/logic/Module_distribution_if.php)
- [app/Model/WorkflowModules/logic/Module_filter_tag.php](app/Model/WorkflowModules/logic/Module_filter_tag.php)
- [app/Model/WorkflowModules/logic/Module_generic_filter_data.php](app/Model/WorkflowModules/logic/Module_generic_filter_data.php)
- [app/Model/WorkflowModules/logic/Module_generic_filter_reset.php](app/Model/WorkflowModules/logic/Module_generic_filter_reset.php)
- [app/Model/WorkflowModules/logic/Module_generic_if.php](app/Model/WorkflowModules/logic/Module_generic_if.php)
- [app/Model/WorkflowModules/logic/Module_organisation_if.php](app/Model/WorkflowModules/logic/Module_organisation_if.php)
- [app/Model/WorkflowModules/logic/Module_published_if.php](app/Model/WorkflowModules/logic/Module_published_if.php)
- [app/Model/WorkflowModules/logic/Module_tag_if.php](app/Model/WorkflowModules/logic/Module_tag_if.php)
- [app/Model/WorkflowModules/trigger/Module_attribute_after_save.php](app/Model/WorkflowModules/trigger/Module_attribute_after_save.php)
- [app/Model/WorkflowModules/trigger/Module_enrichment_before_query.php](app/Model/WorkflowModules/trigger/Module_enrichment_before_query.php)
- [app/Model/WorkflowModules/trigger/Module_event_publish.php](app/Model/WorkflowModules/trigger/Module_event_publish.php)
- [app/Model/WorkflowModules/trigger/Module_object_after_save.php](app/Model/WorkflowModules/trigger/Module_object_after_save.php)
- [app/Model/WorkflowModules/trigger/Module_user_after_save.php](app/Model/WorkflowModules/trigger/Module_user_after_save.php)
- [app/Model/WorkflowModules/trigger/Module_user_before_save.php](app/Model/WorkflowModules/trigger/Module_user_before_save.php)
- [app/View/Elements/Workflows/infoModal.ctp](app/View/Elements/Workflows/infoModal.ctp)
- [app/View/Elements/Workflows/sidebar-block.ctp](app/View/Elements/Workflows/sidebar-block.ctp)
- [app/View/Workflows/add.ctp](app/View/Workflows/add.ctp)
- [app/View/Workflows/editor.ctp](app/View/Workflows/editor.ctp)
- [app/View/Workflows/index.ctp](app/View/Workflows/index.ctp)
- [app/View/Workflows/module_index.ctp](app/View/Workflows/module_index.ctp)
- [app/View/Workflows/module_view.ctp](app/View/Workflows/module_view.ctp)
- [app/View/Workflows/triggers.ctp](app/View/Workflows/triggers.ctp)
- [app/View/Workflows/view.ctp](app/View/Workflows/view.ctp)
- [app/webroot/css/workflows-editor.css](app/webroot/css/workflows-editor.css)
- [app/webroot/img/MS_Teams.png](app/webroot/img/MS_Teams.png)
- [app/webroot/img/Splunk.png](app/webroot/img/Splunk.png)
- [app/webroot/js/drawflow.js](app/webroot/js/drawflow.js)
- [app/webroot/js/workflows-editor/workflows-editor.js](app/webroot/js/workflows-editor/workflows-editor.js)

</details>



Workflows provide an automation system for MISP that allows administrators to create directed acyclic graphs (DAGs) of modules that execute in response to trigger events. Workflows enable custom processing logic for events, attributes, and other MISP entities without modifying core code. Each workflow consists of a trigger module that listens to specific MISP operations, logic modules for conditional branching, and action modules that perform operations like enrichment, webhook calls, or ZMQ publishing.

For information about the workflow editor user interface, see [Workflow Editor UI](#5.2). For REST API endpoints to manage workflows, see [REST API](#4.4).

## Architecture Overview

The workflow system is built on a modular graph execution engine. Workflows are stored in the database as JSON graph definitions and executed by a graph walker that traverses nodes based on their connections.

```mermaid
graph TB
    subgraph "Workflow Execution Flow"
        Trigger["Trigger Event<br/>(e.g., event-after-save)"]
        WController["WorkflowsController<br/>[app/Controller/WorkflowsController.php]"]
        WModel["Workflow Model<br/>[app/Model/Workflow.php]"]
        Redis["Redis<br/>(trigger-to-workflow mapping)"]
        GraphWalker["GraphWalker<br/>[app/Lib/Tools/WorkflowGraphTool.php]"]
        ModuleExec["Module Execution<br/>(trigger/logic/action)"]
    end
    
    subgraph "Module Types"
        TriggerMod["Trigger Modules<br/>app/Model/WorkflowModules/trigger/"]
        LogicMod["Logic Modules<br/>app/Model/WorkflowModules/logic/"]
        ActionMod["Action Modules<br/>app/Model/WorkflowModules/action/"]
    end
    
    subgraph "Storage"
        DB["MySQL<br/>(workflows table)"]
        RedisData["Redis<br/>(workflow:*)"]
    end
    
    Trigger --> WModel
    WModel --> Redis
    Redis --> WModel
    WModel --> GraphWalker
    GraphWalker --> ModuleExec
    ModuleExec --> TriggerMod
    ModuleExec --> LogicMod
    ModuleExec --> ActionMod
    
    WModel --> DB
    WModel --> RedisData
    WController --> WModel
```

**Sources:** [app/Model/Workflow.php:12-24](), [app/Controller/WorkflowsController.php:1-33](), [app/Lib/Tools/WorkflowGraphTool.php:101-125]()

## Workflow Data Model

Workflows are stored in the `workflows` table. The model handles serialization of graph data and manages the lifecycle of trigger listeners in Redis.

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Primary key |
| `uuid` | varchar(40) | Unique identifier (RFC 4122) |
| `name` | varchar(255) | Human-readable name |
| `description` | text | Description of the workflow's purpose |
| `timestamp` | int | Unix timestamp of last modification |
| `data` | text | JSON-encoded graph definition |
| `trigger_id` | varchar(255) | ID of the trigger module |
| `debug_enabled` | boolean | Whether debug mode is active |
| `counter` | int | Number of times workflow has executed |

The `data` field contains a JSON structure representing the workflow graph. This structure is decoded into an array during `afterFind` [app/Model/Workflow.php:111-128]() and encoded during `beforeSave` [app/Model/Workflow.php:130-136]().

**Sources:** [app/Model/Workflow.php:29-60](), [app/Model/Workflow.php:74-76](), [app/Model/Workflow.php:111-128]()

## Module System

Workflow modules are PHP classes that extend `WorkflowBaseModule` or its specialized subclasses. Modules are dynamically loaded from `app/Model/WorkflowModules/` and `app/Lib/WorkflowModules/` [app/Model/Workflow.php:77-78]().

```mermaid
graph TB
    BaseModule["WorkflowBaseModule<br/>[app/Model/WorkflowModules/WorkflowBaseModule.php]"]
    
    subgraph "Module Types"
        TriggerBase["WorkflowBaseTriggerModule<br/>$blocking, $misp_core_format"]
        LogicBase["WorkflowBaseLogicModule<br/>$inputs=1, $outputs=2"]
        ActionBase["WorkflowBaseActionModule<br/>$inputs=1, $outputs=1"]
    end
    
    subgraph "Concrete Trigger Modules"
        EventAfterSave["Module_event_after_save<br/>event-after-save"]
        AttributeAfterSave["Module_attribute_after_save<br/>[app/Model/WorkflowModules/trigger/Module_attribute_after_save.php]"]
        AdHoc["AdHocTrigger<br/>adhoc-trigger"]
    end
    
    subgraph "Concrete Logic Modules"
        IfModule["Module_generic_if<br/>[app/Model/WorkflowModules/logic/Module_generic_if.php]"]
        ConcurrentTask["Module_concurrent_task<br/>[app/Model/WorkflowModules/logic/Module_concurrent_task.php]"]
    end
    
    subgraph "Concrete Action Modules"
        Webhook["Module_webhook<br/>[app/Model/WorkflowModules/action/Module_webhook.php]"]
        PushZMQ["Module_push_zmq<br/>[app/Model/WorkflowModules/action/Module_push_zmq.php]"]
        StopExecution["Module_stop_execution<br/>[app/Model/WorkflowModules/action/Module_stop_execution.php]"]
    end
    
    BaseModule --> TriggerBase
    BaseModule --> LogicBase
    BaseModule --> ActionBase
    
    TriggerBase --> EventAfterSave
    TriggerBase --> AttributeAfterSave
    TriggerBase --> AdHoc
    
    LogicBase --> IfModule
    LogicBase --> ConcurrentTask
    
    ActionBase --> Webhook
    ActionBase --> PushZMQ
    ActionBase --> StopExecution
```

**Sources:** [app/Model/WorkflowModules/WorkflowBaseModule.php:1-33](), [app/Model/Workflow.php:161-186](), [app/Model/WorkflowModules/action/Module_webhook.php:7-17]()

### Trigger Modules

Trigger modules define when a workflow executes. They are associated with MISP operations via the `trigger_id`.

Key properties defined in `WorkflowBaseModule` [app/Model/WorkflowModules/WorkflowBaseModule.php:2-24]():
- `$blocking`: Whether the trigger can prevent the default MISP behavior.
- `$misp_core_format`: Whether data is normalized to MISP core format.
- `$trigger_overhead`: Performance impact classification (LOW/MEDIUM/HIGH) [app/View/Workflows/triggers.ctp:3-16]().

```mermaid
graph LR
    subgraph "Trigger Execution Path"
        Event["MISP Operation<br/>(e.g., Event::afterSave)"]
        WModel["Workflow::executeWorkflowForTriggerRouter()<br/>[app/Model/Workflow.php:550]"]
        Redis["Redis Lookup<br/>workflow:workflow_list:{trigger_id}"]
        Direct["Direct Execution<br/>(if blocking)"]
        Queue["Background Job Queue<br/>(if non-blocking)"]
    end
    
    Event --> WModel
    WModel --> Redis
    Redis -->|get workflow IDs| WModel
    WModel -->|non-blocking| Queue
    WModel -->|blocking| Direct
```

**Sources:** [app/Model/Workflow.php:550-592](), [app/Model/WorkflowModules/WorkflowBaseModule.php:4-16](), [app/View/Workflows/triggers.ctp:85-92]()

### Logic Modules

Logic modules control workflow execution flow. They typically have 1 input and multiple outputs for conditional branching.

Common logic modules:
- `generic-if`: Evaluates conditions using Hash path expressions [app/View/Elements/Workflows/infoModal.ctp:76-81]().
- `concurrent-task`: Executes multiple paths in parallel by spawning background tasks [app/View/Elements/Workflows/infoModal.ctp:64-66]().

Logic evaluation is handled by the `GraphWalker` [app/Lib/Tools/WorkflowGraphTool.php:158-178]().

**Sources:** [app/Lib/Tools/WorkflowGraphTool.php:158-178](), [app/View/Elements/Workflows/infoModal.ctp:21-27]()

### Action Modules

Action modules perform operations on data. They extend `WorkflowBaseActionModule` and typically have 1 input and 1 output.

| Module ID | Purpose | File |
|-----------|---------|------|
| `webhook` | Send HTTP requests (POST, GET, PUT, DELETE) | [app/Model/WorkflowModules/action/Module_webhook.php]() |
| `push-zmq` | Publish workflow messages to ZMQ | [app/Model/WorkflowModules/action/Module_push_zmq.php]() |
| `stop-execution` | Halt execution in blocking workflows | [app/Model/WorkflowModules/action/Module_stop_execution.php]() |

Action modules can use Jinja2 syntax for parameter templating [app/Model/WorkflowModules/WorkflowBaseModule.php:129-145]().

**Sources:** [app/Model/WorkflowModules/action/Module_webhook.php:9-54](), [app/Model/WorkflowModules/WorkflowBaseModule.php:129-145]()

## Graph Execution Engine

The `GraphWalker` class traverses the workflow graph and executes nodes based on their type and connections.

```mermaid
graph TB
    subgraph "Graph Walker Execution"
        Start["walkGraph()<br/>[app/Model/Workflow.php:715]"]
        Walker["GraphWalker::_walk()<br/>[app/Lib/Tools/WorkflowGraphTool.php]"]
        EvalLogic["_executeModuleLogic()<br/>[app/Lib/Tools/WorkflowGraphTool.php:158]"]
        ExecNode["executeNode()<br/>[app/Model/Workflow.php:818]"]
        ModuleExec["Module::exec()<br/>[app/Model/WorkflowModules/WorkflowBaseModule.php:112]"]
    end
    
    Start --> Walker
    Walker --> EvalLogic
    EvalLogic --> ExecNode
    ExecNode --> ModuleExec
    ModuleExec --> Walker
```

The walker supports different path types: `blocking`, `non-blocking`, and `include-logic` [app/Lib/Tools/WorkflowGraphTool.php:109-112]().

### WorkflowRoamingData

The `WorkflowRoamingData` class encapsulates data that flows through the workflow graph. It tracks the current node, the trigger node, and the user context [app/Lib/Tools/WorkflowGraphTool.php:271-295]().

**Sources:** [app/Lib/Tools/WorkflowGraphTool.php:101-141](), [app/Lib/Tools/WorkflowGraphTool.php:271-310](), [app/Model/Workflow.php:818-840]()

## Workflow Editor

The workflow editor is a visual interface using `drawflow.js` to manage nodes and connections.

```mermaid
graph TB
    subgraph "Editor UI Space"
        EditorView["editor.ctp<br/>[app/View/Workflows/editor.ctp]"]
        Sidebar["Sidebar Blocks<br/>[app/View/Elements/Workflows/sidebar-block.ctp]"]
        DrawflowJS["workflows-editor.js<br/>[app/webroot/js/workflows-editor/workflows-editor.js]"]
    end
    
    subgraph "Backend Entity Space"
        WController["WorkflowsController::editor()<br/>[app/Controller/WorkflowsController.php:140]"]
        WModel["Workflow Model<br/>[app/Model/Workflow.php]"]
        WGraphTool["WorkflowGraphTool<br/>[app/Lib/Tools/WorkflowGraphTool.php]"]
    end
    
    EditorView --> DrawflowJS
    DrawflowJS -->|AJAX Save| WController
    WController --> WModel
    WModel --> WGraphTool
```

The editor uses `doT.js` templates for rendering different block types: `dotBlock_trigger`, `dotBlock_if`, and `dotBlock_default` [app/webroot/js/workflows-editor/workflows-editor.js:1-101]().

**Sources:** [app/View/Workflows/editor.ctp:13-108](), [app/webroot/js/workflows-editor/workflows-editor.js:1-101](), [app/Controller/WorkflowsController.php:140-170]()

## Integration with MISP Modules

Workflows can wrap standard MISP modules (Expansion, Action, etc.) as workflow nodes using `Module_misp_module.php`.

```mermaid
graph LR
    subgraph "MISP Workflow"
        Exec["Workflow Engine"]
        Wrapper["Module_misp_module<br/>[app/Model/WorkflowModules/Module_misp_module.php]"]
    end
    
    subgraph "MISP Modules System"
        ModModel["Module Model<br/>[app/Model/Module.php]"]
        Service["misp-modules service"]
    end
    
    Exec --> Wrapper
    Wrapper --> ModModel
    ModModel --> Service
```

The `Module` model manages communication with the module server via HTTP requests [app/Model/Module.php:98-109]().

**Sources:** [app/Model/Module.php:98-109](), [app/Model/Module.php:188-201]()

## Workflow Validation

Workflows undergo validation to ensure they are functional and safe:

1. **Acyclic**: The graph must not contain cycles [app/Lib/Tools/WorkflowGraphTool.php:64-81]().
2. **One Trigger**: A workflow must have exactly one trigger node [app/Model/Workflow.php:51-54]().
3. **Connection Constraints**: Ensures nodes satisfy multiple connection conditions [app/Lib/Tools/WorkflowGraphTool.php:83-98]().

**Sources:** [app/Model/Workflow.php:29-60](), [app/Lib/Tools/WorkflowGraphTool.php:64-98]()

## Debugging and Logs

Administrators can enable "Debug Mode" for a workflow [app/View/Workflows/editor.ctp:62-66](). When enabled, each node execution can send data to a debug endpoint [app/Model/WorkflowModules/WorkflowBaseModule.php:35-43](). Execution logs are available through the system audit logs [app/View/Workflows/editor.ctp:71-73]().

**Sources:** [app/View/Workflows/editor.ctp:62-73](), [app/Model/WorkflowModules/WorkflowBaseModule.php:35-43]()

---

# Page: Correlation Engine

# Correlation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/CorrelationExclusionsController.php](app/Controller/CorrelationExclusionsController.php)
- [app/Controller/CorrelationsController.php](app/Controller/CorrelationsController.php)
- [app/Controller/NoticelistsController.php](app/Controller/NoticelistsController.php)
- [app/Controller/WarninglistsController.php](app/Controller/WarninglistsController.php)
- [app/Lib/Tools/RedisTool.php](app/Lib/Tools/RedisTool.php)
- [app/Model/Behavior/DefaultCorrelationBehavior.php](app/Model/Behavior/DefaultCorrelationBehavior.php)
- [app/Model/Behavior/NoAclCorrelationBehavior.php](app/Model/Behavior/NoAclCorrelationBehavior.php)
- [app/Model/Behavior/OnDemandCorrelationBehavior.php](app/Model/Behavior/OnDemandCorrelationBehavior.php)
- [app/Model/Correlation.php](app/Model/Correlation.php)
- [app/Model/CorrelationExclusion.php](app/Model/CorrelationExclusion.php)
- [app/Model/CorrelationRule.php](app/Model/CorrelationRule.php)
- [app/Model/CorrelationValue.php](app/Model/CorrelationValue.php)
- [app/Model/EventLock.php](app/Model/EventLock.php)
- [app/Model/OverCorrelatingValue.php](app/Model/OverCorrelatingValue.php)
- [app/Model/Warninglist.php](app/Model/Warninglist.php)
- [app/Model/WarninglistEntry.php](app/Model/WarninglistEntry.php)
- [app/Model/WarninglistType.php](app/Model/WarninglistType.php)
- [app/View/CorrelationExclusions/index.ctp](app/View/CorrelationExclusions/index.ctp)
- [app/View/CorrelationRules/index.ctp](app/View/CorrelationRules/index.ctp)
- [app/View/Correlations/over_correlations.ctp](app/View/Correlations/over_correlations.ctp)
- [app/View/Correlations/top.ctp](app/View/Correlations/top.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/postlink.ctp](app/View/Elements/genericElements/IndexTable/Fields/postlink.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/linksField.ctp](app/View/Elements/genericElements/SingleViews/Fields/linksField.ctp)
- [app/View/Layouts/Emails/html/default.ctp](app/View/Layouts/Emails/html/default.ctp)
- [app/View/Layouts/error.ctp](app/View/Layouts/error.ctp)
- [app/View/Noticelists/index.ctp](app/View/Noticelists/index.ctp)
- [app/View/Noticelists/preview_entries.ctp](app/View/Noticelists/preview_entries.ctp)
- [app/View/Noticelists/toggle_enable.ctp](app/View/Noticelists/toggle_enable.ctp)
- [app/View/Noticelists/view.ctp](app/View/Noticelists/view.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/add.ctp](app/View/Themed/Overmind/CorrelationExclusions/add.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/ajax/correlation_exclusionsDeleteConfirmationForm.ctp](app/View/Themed/Overmind/CorrelationExclusions/ajax/correlation_exclusionsDeleteConfirmationForm.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/index.ctp](app/View/Themed/Overmind/CorrelationExclusions/index.ctp)
- [app/View/Warninglists/ajax/getToggleField.ctp](app/View/Warninglists/ajax/getToggleField.ctp)
- [app/View/Warninglists/check_value.ctp](app/View/Warninglists/check_value.ctp)
- [app/View/Warninglists/index.ctp](app/View/Warninglists/index.ctp)
- [app/View/Warninglists/view.ctp](app/View/Warninglists/view.ctp)

</details>



The Correlation Engine is MISP's system for automatically identifying relationships between threat intelligence indicators across different events. When attributes with matching values exist in multiple events, the engine creates bidirectional correlation entries that enable analysts to discover patterns, track adversary infrastructure, and identify related incidents.

For information about the workflow automation system, see [Workflows](#6.1). For background job processing infrastructure, see [Background Jobs and CLI Tools](#6.3).

## Overview

The Correlation Engine operates by comparing attribute values across the entire MISP database and creating correlation entries when matches are found. MISP provides three distinct correlation engine implementations optimized for different deployment scenarios:

- **Default**: Full ACL-aware correlations with complete access control metadata.
- **NoAcl**: Simplified correlations for endpoint instances without sharing groups.
- **OnDemand**: Real-time correlation computation with no persistent storage.

The active engine is configured via `MISP.correlation_engine` and can be switched at any time. The `Correlation` model automatically loads the appropriate behavior and sets the table name accordingly [app/Model/Correlation.php:70-96]().

**Sources:** [app/Model/Correlation.php:1-96]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Correlation Model Layer"
        Correlation["Correlation Model<br/>app/Model/Correlation.php"]
        CorrelationValue["CorrelationValue Model<br/>app/Model/CorrelationValue.php"]
        OverCorrelating["OverCorrelatingValue Model<br/>app/Model/OverCorrelatingValue.php"]
        CorrelationRule["CorrelationRule Model<br/>app/Model/CorrelationRule.php"]
    end
    
    subgraph "Behavior Implementations"
        DefaultBehavior["DefaultCorrelationBehavior<br/>TABLE: default_correlations"]
        NoAclBehavior["NoAclCorrelationBehavior<br/>TABLE: no_acl_correlations"]
        OnDemandBehavior["OnDemandCorrelationBehavior<br/>TABLE: none"]
    end
    
    subgraph "Data Sources"
        Attribute["MispAttribute<br/>app/Model/MispAttribute.php"]
        Event["Event<br/>app/Model/Event.php"]
        Object["Object<br/>app/Model/Object.php"]
    end
    
    subgraph "Storage Layer"
        DB_Default["default_correlations table"]
        DB_NoAcl["no_acl_correlations table"]
        DB_Values["correlation_values table"]
        DB_OverCorr["over_correlating_values table"]
        DB_Exclusions["correlation_exclusions table"]
        DB_Rules["correlation_rules table"]
    end
    
    Correlation -->|"Loads via config"| DefaultBehavior
    Correlation -->|"Loads via config"| NoAclBehavior
    Correlation -->|"Loads via config"| OnDemandBehavior
    
    Correlation --> CorrelationValue
    Correlation --> OverCorrelating
    Correlation --> CorrelationRule
    
    DefaultBehavior -->|"Reads/Writes"| DB_Default
    NoAclBehavior -->|"Reads/Writes"| DB_NoAcl
    OnDemandBehavior -->|"Queries directly"| Attribute
    
    DefaultBehavior --> DB_Values
    NoAclBehavior --> DB_Values
    
    OverCorrelating --> DB_OverCorr
    CorrelationRule --> DB_Rules
    
    Attribute -->|"Source attributes"| Correlation
    Event -->|"Context for ACL"| Correlation
    Object -->|"Attribute container"| Correlation
```

**Sources:** [app/Model/Correlation.php:70-96](), [app/Model/Behavior/DefaultCorrelationBehavior.php:1-45](), [app/Model/Behavior/NoAclCorrelationBehavior.php:1-56](), [app/Model/Behavior/OnDemandCorrelationBehavior.php:1-103]()

## Correlation Engine Selection

The `Correlation` model dynamically loads one of three behavior implementations based on the `MISP.correlation_engine` configuration setting [app/Model/Correlation.php:73-88]().

| Engine | Table Name | Storage Overhead | ACL Support | Use Case |
|--------|-----------|------------------|-------------|----------|
| **Default** | `default_correlations` | High (21 fields) | Full | Sharing organizations with complex distribution |
| **NoAcl** | `no_acl_correlations` | Low (5 fields) | None | Endpoint instances, single organization |
| **OnDemand** | None (queries directly) | None | Full | Resource-constrained or high-churn environments |

The engine selection happens in the `Correlation` model constructor, which loads the appropriate behavior and sets `$this->useTable` to point to the correct database table [app/Model/Correlation.php:88-90]().

**Sources:** [app/Model/Correlation.php:38-43](), [app/Model/Correlation.php:70-96]()

## Correlation Generation Process

```mermaid
sequenceDiagram
    participant CLI as AdminShell/API
    participant Job as Job Queue
    participant Corr as Correlation Model
    participant Engine as Active Engine Behavior
    participant Attr as MispAttribute
    participant Val as CorrelationValue
    participant Over as OverCorrelatingValue
    participant Rules as CorrelationRule
    participant DB as Database
    
    CLI->>Job: jobGenerateCorrelation(eventId)
    Job->>Corr: generateCorrelation(jobId, eventId)
    
    Corr->>Corr: purgeCorrelations(eventId)
    Corr->>Over: truncateTable() if full
    Corr->>Rules: generateVirtualTable()
    
    loop For each event
        Corr->>Attr: fetchAttributesInChunksSingle(conditions)
        Attr-->>Corr: Attributes chunk
        
        loop For each attribute
            Corr->>Engine: runBeforeSaveCorrelation(attribute)
            Engine->>Over: isBlocked(value)?
            
            alt Value not blocked
                Engine->>Attr: find matching attributes
                Engine->>Rules: attachCustomCorrelationRules()
                Attr-->>Engine: Correlated attributes
                
                Engine->>Over: Check count vs limit
                
                alt Count > limit
                    Over->>DB: INSERT over_correlating_value
                else Count <= limit
                    Engine->>Engine: createCorrelationEntry() for each pair
                    Engine->>Val: replaceValueWithId(correlations)
                    Val->>DB: INSERT/SELECT correlation_values
                    Engine->>DB: INSERT correlations
                end
            end
        end
        
        Corr->>Over: cleanCache()
    end
    
    Corr->>Job: saveStatus(jobId, complete)
```

**Sources:** [app/Model/Correlation.php:166-228](), [app/Model/Correlation.php:467-618]()

### Key Generation Methods

The correlation generation process is initiated through several entry points:

| Method | Purpose | Location |
|--------|---------|----------|
| `generateCorrelation($jobId, $eventId, $attributeId)` | Main generation logic | [app/Model/Correlation.php:175-228]() |
| `generateCorrelationRouter($eventId)` | Background job wrapper | [app/Model/Correlation.php:134-164]() |
| `correlateValueRouter($value)` | Recorrelate a specific value | [app/Model/Correlation.php:98-128]() |

**Sources:** [app/Model/Correlation.php:98-228]()

## Default Correlation Engine

The Default engine stores comprehensive correlation data including all ACL-related fields necessary for filtering correlations based on user permissions [app/Model/Behavior/DefaultCorrelationBehavior.php:129-151]().

### Default Engine Field Rules

The Default engine requires extensive attribute and event data to populate ACL fields:

```php
const CONFIG = [
    'AttributeFetcher' => [
        'fields' =>  [
            'Attribute.event_id', 'Attribute.object_id', 'Attribute.id',
            'Attribute.type', 'Attribute.distribution', 'Attribute.sharing_group_id',
            'Attribute.value1', 'Attribute.value2',
        ],
        'contain' => [
            'Event' => ['fields' => ['Event.id', 'Event.orgc_id', 'Event.org_id', 'Event.distribution', 'Event.sharing_group_id', 'Event.disable_correlation', 'Event.info']],
            'Object' => ['fields' => ['Object.id', 'Object.distribution', 'Object.sharing_group_id']]
        ],
    ]
];
```

**Sources:** [app/Model/Behavior/DefaultCorrelationBehavior.php:11-44]()

### Correlation Entry Creation

The `createCorrelationEntry()` method constructs correlation records with full ACL metadata. If `deadlock_avoidance` is enabled, it returns an associative array for `saveMany`; otherwise, it returns a numeric array for `insertMulti` [app/Model/Behavior/DefaultCorrelationBehavior.php:74-125]().

**Sources:** [app/Model/Behavior/DefaultCorrelationBehavior.php:74-125]()

## NoAcl Correlation Engine

The NoAcl engine is optimized for endpoint instances where all users can see all data, eliminating the need for ACL metadata storage [app/Model/Behavior/NoAclCorrelationBehavior.php:5-7]().

### Storage Comparison

| Field Category | Default Engine | NoAcl Engine |
|----------------|----------------|--------------|
| Value reference | `value_id` | `value_id` |
| Attribute IDs | `1_attribute_id`, `attribute_id` | `1_attribute_id`, `attribute_id` |
| Event IDs | `1_event_id`, `event_id` | `1_event_id`, `event_id` |
| Object IDs | `1_object_id`, `object_id` | ❌ |
| Organization IDs | `1_org_id`, `org_id` | ❌ |
| Distributions | 6 fields | ❌ |
| Sharing Groups | 6 fields | ❌ |

**Sources:** [app/Model/Behavior/DefaultCorrelationBehavior.php:129-151](), [app/Model/Behavior/NoAclCorrelationBehavior.php:93-99]()

## Value Normalization

The `CorrelationValue` model normalizes attribute values into a shared reference table, reducing storage and improving query performance. Values are truncated to 191 characters to comply with database index limits [app/Model/CorrelationValue.php:19-20]().

### Normalization Process

The `replaceValueWithId()` method extracts unique values from a correlation batch, looks up existing IDs in the `correlation_values` table, inserts missing values, and replaces strings with their corresponding IDs [app/Model/CorrelationValue.php:13-62]().

**Sources:** [app/Model/CorrelationValue.php:13-62](), [app/Model/CorrelationValue.php:68-97]()

## Over-Correlation Handling

The `OverCorrelatingValue` model prevents performance degradation from extremely common values (e.g., "127.0.0.1") by blocking them from correlation when they exceed the `MISP.correlation_limit` (default 20) [app/Model/OverCorrelatingValue.php:82-85]().

### Over-Correlation Methods

| Method | Purpose |
|--------|---------|
| `isBlocked($value)` | Check if a value is already blocked in `over_correlating_values` [app/Model/OverCorrelatingValue.php:30-39](). |
| `block($value)` | Manually or automatically block a value [app/Model/OverCorrelatingValue.php:46-61](). |
| `generateOccurrences()` | Recalculates occurrence counts for all blocked values by querying the `attributes` table [app/Model/OverCorrelatingValue.php:140-168](). |
| `truncateTable()` | Clears all blocked values [app/Model/OverCorrelatingValue.php:170-174](). |

**Sources:** [app/Model/OverCorrelatingValue.php:1-176]()

## Correlation Rules and Exclusions

### Correlation Exclusions
Specific values or patterns can be globally excluded from correlation using the `CorrelationExclusion` model. The engine checks `misp:correlation_exclusions` in Redis for high-performance filtering during the generation process.

### Correlation Rules
The `CorrelationRule` model allows for rule-based filtering (e.g., excluding correlations by `org_id`, `event_id`, or `event_info` patterns). During full recorrelation, a virtual table is generated to optimize rule evaluation [app/Model/Correlation.php:195]().

**Sources:** [app/Model/Correlation.php:195-196](), [app/Model/Correlation.php:624-663]()

## Warninglists and Noticelists

While not strictly part of the correlation engine's matching logic, these systems provide additional context during attribute processing.

- **Warninglists**: Used to flag potential false positives or known indicators. The `attachWarninglistToAttributes()` method uses Redis to cache matches for performance [app/Model/Warninglist.php:111-163]().
- **Noticelists**: Provide analyst-focused notifications based on attribute patterns [app/Controller/NoticelistsController.php:4-32]().

**Sources:** [app/Model/Warninglist.php:111-163](), [app/Controller/WarninglistsController.php:23-79]()

## CLI and Management

Administrators can manage the engine via the `CorrelationsController`:
- `top()`: View values with the most correlation entries [app/Controller/CorrelationsController.php:11-59]().
- `generateTopCorrelations()`: Regenerates the top correlations cache [app/Controller/CorrelationsController.php:61-77]().
- `switchEngine(string $engine)`: Switches the active implementation [app/Controller/CorrelationsController.php:123-153]().
- `truncate(string $engine)`: Clears correlation tables [app/Controller/CorrelationsController.php:155-168]().

**Sources:** [app/Controller/CorrelationsController.php:1-168]()

---

# Page: Background Jobs and CLI Tools

# Background Jobs and CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [INSTALL/setup/config.php](INSTALL/setup/config.php)
- [app/Console/Command/AdminShell.php](app/Console/Command/AdminShell.php)
- [app/Console/Command/EventShell.php](app/Console/Command/EventShell.php)
- [app/Console/Command/SchedulerWorkerShell.php](app/Console/Command/SchedulerWorkerShell.php)
- [app/Console/Command/ServerShell.php](app/Console/Command/ServerShell.php)
- [app/Console/Command/StartWorkerShell.php](app/Console/Command/StartWorkerShell.php)
- [app/Console/Command/WorkerShell.php](app/Console/Command/WorkerShell.php)
- [app/Controller/JobsController.php](app/Controller/JobsController.php)
- [app/Controller/TasksController.php](app/Controller/TasksController.php)
- [app/Lib/Tools/BackgroundJobs/BackgroundJob.php](app/Lib/Tools/BackgroundJobs/BackgroundJob.php)
- [app/Lib/Tools/BackgroundJobs/Worker.php](app/Lib/Tools/BackgroundJobs/Worker.php)
- [app/Lib/Tools/BackgroundJobsTool.php](app/Lib/Tools/BackgroundJobsTool.php)
- [app/Lib/Tools/PubSubTool.php](app/Lib/Tools/PubSubTool.php)
- [app/Model/Job.php](app/Model/Job.php)
- [app/Model/Task.php](app/Model/Task.php)
- [app/View/Elements/SharingGroups/tabs.ctp](app/View/Elements/SharingGroups/tabs.ctp)
- [app/View/Elements/healthElements/files.ctp](app/View/Elements/healthElements/files.ctp)
- [app/View/Elements/healthElements/overview.ctp](app/View/Elements/healthElements/overview.ctp)
- [app/View/Elements/healthElements/settings_row.ctp](app/View/Elements/healthElements/settings_row.ctp)
- [app/View/Elements/healthElements/settings_tab.ctp](app/View/Elements/healthElements/settings_tab.ctp)
- [app/View/Elements/healthElements/tabs.ctp](app/View/Elements/healthElements/tabs.ctp)
- [app/View/Elements/healthElements/workers.ctp](app/View/Elements/healthElements/workers.ctp)
- [app/View/Events/automation.ctp](app/View/Events/automation.ctp)
- [app/View/Events/export.ctp](app/View/Events/export.ctp)
- [app/View/Jobs/ajax/error.ctp](app/View/Jobs/ajax/error.ctp)
- [app/View/Jobs/index.ctp](app/View/Jobs/index.ctp)
- [app/View/Servers/ajax/server_settings_edit.ctp](app/View/Servers/ajax/server_settings_edit.ctp)
- [app/View/Servers/server_settings.ctp](app/View/Servers/server_settings.ctp)
- [app/View/Tasks/add.ctp](app/View/Tasks/add.ctp)
- [app/View/Tasks/ajax/view_logs.ctp](app/View/Tasks/ajax/view_logs.ctp)
- [app/View/Tasks/index.ctp](app/View/Tasks/index.ctp)
- [app/files/feed-metadata/defaults.json](app/files/feed-metadata/defaults.json)
- [app/files/feed-metadata/schema.json](app/files/feed-metadata/schema.json)
- [app/files/scripts/generate_file_objects.py](app/files/scripts/generate_file_objects.py)
- [app/files/scripts/mispzmq/mispzmq.py](app/files/scripts/mispzmq/mispzmq.py)
- [app/files/scripts/mispzmq/mispzmqtest.py](app/files/scripts/mispzmq/mispzmqtest.py)
- [app/files/scripts/stixtest.py](app/files/scripts/stixtest.py)
- [build/github-action-ci-apache](build/github-action-ci-apache)
- [debian/patches/Add-CakeResque-Config.patch](debian/patches/Add-CakeResque-Config.patch)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [tests/build-test.sh](tests/build-test.sh)
- [tests/check_requirements.py](tests/check_requirements.py)
- [tests/curl_tests_GH.sh](tests/curl_tests_GH.sh)
- [tests/modify_config.php](tests/modify_config.php)
- [tests/testlive_comprehensive_local.py](tests/testlive_comprehensive_local.py)

</details>



This page documents MISP's background job processing system and command-line interface tools. Background jobs enable asynchronous execution of long-running tasks such as correlation generation, server synchronization, and feed ingestion. CLI tools provide administrative commands for system maintenance, configuration, and batch operations.

## System Overview

MISP's background processing architecture decouples time-consuming operations from web requests. The system has transitioned from relying solely on `CakeResque` to a more integrated `SimpleBackgroundJobs` implementation managed via the `BackgroundJobsTool`.

### Key Components

- **Job Queue**: Redis-based message queue managed by `BackgroundJobsTool` [app/Lib/Tools/BackgroundJobsTool.php:39-40]().
- **Job Model**: Database-backed persistence layer (`jobs` table) tracking job status, progress, and results [app/Model/Job.php:12-13]().
- **Worker Processes**: PHP processes that consume jobs. Managed either by `Supervisor` or manually via `StartWorkerShell` [app/Lib/Tools/BackgroundJobsTool.php:13-38]().
- **AdminShell**: The primary CLI tool for administrative tasks [app/Console/Command/AdminShell.php:19-20]().
- **Task/Scheduler**: A system for periodic execution of jobs (e.g., daily feed pulls) [app/Model/Task.php:11-12]().

### Data Flow Diagram

The following diagram maps the relationship between triggers, the job management layer, and the worker execution space.

```mermaid
graph TD
    subgraph "Triggers (Natural Language Space)"
        UserUI["User clicks 'Fetch Feed'"]
        CLIExec["Admin runs 'cake Admin updateJSON'"]
        Sched["Scheduled Task (Cron/Timer)"]
    end

    subgraph "Code Entity Space (MISP Internals)"
        BGT["BackgroundJobsTool.php"]
        JobM["Job.php (Model)"]
        Redis[("Redis (Job Queue)")]
        Worker["Worker.php / StartWorkerShell.php"]
        Shell["AdminShell.php / ServerShell.php"]
    end

    UserUI -->|calls| BGT
    CLIExec -->|calls| Shell
    Sched -->|triggers| JobM

    BGT -->|enqueue| Redis
    Shell -->|enqueue| BGT
    JobM -->|status updates| DB[("MySQL: jobs table")]

    Redis -->|poll| Worker
    Worker -->|execute| Shell
    Shell -->|updateProgress| JobM
```

**Sources:** [app/Lib/Tools/BackgroundJobsTool.php:9-91](), [app/Model/Job.php:1-50](), [app/Console/Command/AdminShell.php:19-43]()

---

## Background Job System

MISP supports two background job backends: the legacy `CakeResque` and the modern `SimpleBackgroundJobs`. The choice is governed by the `SimpleBackgroundJobs.enabled` configuration [app/Lib/Tools/BackgroundJobsTool.php:105-117]().

### BackgroundJobsTool

The `BackgroundJobsTool` is the central utility for queueing and monitoring jobs. It supports several predefined queues:
- `default`: General tasks.
- `email`: Outgoing mail.
- `cache`: Export caching.
- `prio`: High priority tasks.
- `update`: Metadata updates.
- `scheduler`: Internal task scheduling [app/Lib/Tools/BackgroundJobsTool.php:56-71]().

#### Key Functions
- `enqueue()`: Adds a command to a specific Redis queue [app/Lib/Tools/BackgroundJobsTool.php:206-215]().
- `enqueueDataFile()`: Stores large job parameters in Redis (with a 24-hour TTL) instead of passing them as CLI arguments to avoid shell limits [app/Lib/Tools/BackgroundJobsTool.php:170-181]().
- `getWorkers()`: Returns a list of active worker processes monitored via Supervisor [app/Lib/Tools/BackgroundJobsTool.php:346-355]().

### Worker Management

Workers are typically managed by `Supervisor`. A standard configuration involves grouping workers under the `misp-workers` group [app/Lib/Tools/BackgroundJobsTool.php:22-38]().

| Queue | CLI Command | Purpose |
| :--- | :--- | :--- |
| `default` | `cake start_worker default` | Standard background tasks |
| `scheduler` | `cake scheduler_worker` | Processes scheduled `Task` entries |

**Sources:** [app/Lib/Tools/BackgroundJobsTool.php:47-91](), [app/Console/Command/StartWorkerShell.php:1-20]()

---

## CLI Tools (Shells)

MISP provides several "Shells" (CakePHP console commands) for automation and maintenance.

### AdminShell

`AdminShell` handles core system maintenance [app/Console/Command/AdminShell.php:19-20]().

| Subcommand | Description |
| :--- | :--- |
| `updateJSON` | Updates galaxy, taxonomy, and object definitions from web sources [app/Console/Command/AdminShell.php:48-50](). |
| `setSetting` | Programmatically updates entries in `config.php` [app/Console/Command/AdminShell.php:69-75](). |
| `securityAudit` | Runs a diagnostic check on system hardening [app/Console/Command/AdminShell.php:135-137](). |
| `jobGenerateCorrelation` | Enqueues a job to rebuild the correlation table [app/Console/Command/AdminShell.php:184-186](). |

### ServerShell and EventShell

- **ServerShell**: Manages remote synchronization. Functions like `pull` and `push` can be executed directly or enqueued as background jobs [app/Console/Command/ServerShell.php:131-175]().
- **EventShell**: Handles event-level operations such as `import` from JSON files and `mergeTags` [app/Console/Command/EventShell.php:22-61]().

### Code Mapping: CLI to Implementation

```mermaid
classDiagram
    class AppShell {
        +getBackgroundJobsTool()
    }
    class AdminShell {
        +updateJSON()
        +setSetting()
        +jobGenerateCorrelation()
    }
    class ServerShell {
        +pull()
        +push()
        +pullAll()
    }
    class EventShell {
        +import()
        +doPublish()
    }

    AppShell <|-- AdminShell
    AppShell <|-- ServerShell
    AppShell <|-- EventShell

    AdminShell ..> Job : creates
    ServerShell ..> BackgroundJobsTool : enqueues
```

**Sources:** [app/Console/Command/AdminShell.php:1-43](), [app/Console/Command/ServerShell.php:12-15](), [app/Console/Command/EventShell.php:15-17]()

---

## Scheduled Tasks (The Scheduler)

The Task system allows administrators to schedule recurring jobs via the UI, which are then executed by the `SchedulerWorkerShell`.

### Task Lifecycle
1. **Definition**: A task is created in the `TasksController` specifying a type (e.g., `Feed`), an action (`fetch`), and a frequency (`timer`) [app/Controller/TasksController.php:138-150]().
2. **Scheduling**: The `Task` model calculates the `next_execution_time` [app/Model/Task.php:11-12]().
3. **Execution**: The `SchedulerWorkerShell` polls for tasks where `next_execution_time` <= `now`.
4. **Dispatch**: The task is converted into a background job in the appropriate queue (e.g., `fetch_feed` command enqueued via `BackgroundJobsTool`) [app/Console/Command/ServerShell.php:109-123]().

### PubSub and ZeroMQ

MISP uses a Python-based ZeroMQ handler (`mispzmq.py`) for real-time data distribution. The `PubSubTool` interfaces with this service by pushing data to Redis, which the Python script then broadcasts [app/Lib/Tools/PubSubTool.php:6-23]().

**Sources:** [app/Lib/Tools/PubSubTool.php:82-154](), [app/Controller/TasksController.php:28-52]()

---

## Job Monitoring

Administrators can monitor jobs via the `JobsController`.

- **Progress**: Jobs update a `progress` field (0-100) in the database [app/Controller/JobsController.php:114-144]().
- **Failure Logs**: If a job fails, the exception details are retrieved via `getError` [app/Controller/JobsController.php:62-72]().
- **Worker Health**: The `workerDiagnostics` function in the `Server` model checks if the required background processes are alive [app/Controller/JobsController.php:33-35]().

**Sources:** [app/Controller/JobsController.php:1-112](), [app/Model/Job.php:1-30]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [INSTALL/misp-workers.service](INSTALL/misp-workers.service)
- [INSTALL/setup/config.php](INSTALL/setup/config.php)
- [app/Console/Command/AdminShell.php](app/Console/Command/AdminShell.php)
- [app/Console/Command/AppShell.php](app/Console/Command/AppShell.php)
- [app/Console/Command/AuthkeyShell.php](app/Console/Command/AuthkeyShell.php)
- [app/Console/Command/BaseurlShell.php](app/Console/Command/BaseurlShell.php)
- [app/Console/Command/EventShell.php](app/Console/Command/EventShell.php)
- [app/Console/Command/LiveShell.php](app/Console/Command/LiveShell.php)
- [app/Console/Command/PasswordShell.php](app/Console/Command/PasswordShell.php)
- [app/Console/Command/Task/ConfigLoadTask.php](app/Console/Command/Task/ConfigLoadTask.php)
- [app/Console/worker/start.sh](app/Console/worker/start.sh)
- [app/Console/worker/start_dynamic.sh](app/Console/worker/start_dynamic.sh)
- [app/Controller/JobsController.php](app/Controller/JobsController.php)
- [app/Lib/Dashboard/EventStreamWidget.php](app/Lib/Dashboard/EventStreamWidget.php)
- [app/Lib/Dashboard/MispStatusWidget.php](app/Lib/Dashboard/MispStatusWidget.php)
- [app/Lib/Dashboard/MispSystemResourceWidget.php](app/Lib/Dashboard/MispSystemResourceWidget.php)
- [app/Lib/Dashboard/RecentSightingsWidget.php](app/Lib/Dashboard/RecentSightingsWidget.php)
- [app/Lib/Dashboard/ThresholdSightingsWidget.php](app/Lib/Dashboard/ThresholdSightingsWidget.php)
- [app/Lib/Tools/EnvSetting.php](app/Lib/Tools/EnvSetting.php)
- [app/Model/Job.php](app/Model/Job.php)
- [app/View/Events/automation.ctp](app/View/Events/automation.ctp)
- [app/View/Events/export.ctp](app/View/Events/export.ctp)
- [app/View/Jobs/ajax/error.ctp](app/View/Jobs/ajax/error.ctp)
- [app/View/Jobs/index.ctp](app/View/Jobs/index.ctp)
- [app/files/feed-metadata/defaults.json](app/files/feed-metadata/defaults.json)
- [app/files/feed-metadata/schema.json](app/files/feed-metadata/schema.json)
- [build/github-action-ci-apache](build/github-action-ci-apache)
- [debian/patches/Add-CakeResque-Config.patch](debian/patches/Add-CakeResque-Config.patch)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [tests/build-test.sh](tests/build-test.sh)
- [tests/check_requirements.py](tests/check_requirements.py)
- [tests/curl_tests_GH.sh](tests/curl_tests_GH.sh)
- [tests/modify_config.php](tests/modify_config.php)
- [tests/testlive_comprehensive_local.py](tests/testlive_comprehensive_local.py)
- [tools/misp-backup/LICENSE](tools/misp-backup/LICENSE)
- [tools/misp-backup/README.md](tools/misp-backup/README.md)
- [tools/misp-backup/misp-backup.conf.sample](tools/misp-backup/misp-backup.conf.sample)
- [tools/misp-backup/misp-backup.sh](tools/misp-backup/misp-backup.sh)
- [tools/misp-backup/misp-restore.sh](tools/misp-backup/misp-restore.sh)
- [tools/misp-wipe/misp-wipe.conf.sample](tools/misp-wipe/misp-wipe.conf.sample)
- [tools/misp-wipe/misp-wipe.sh](tools/misp-wipe/misp-wipe.sh)
- [tools/misp-wipe/misp-wipe.sql](tools/misp-wipe/misp-wipe.sql)

</details>



This page documents the Command Line Interface (CLI) functionality in MISP, which provides administrators and automation scripts with powerful tools to manage MISP instances from the terminal. The CLI offers capabilities for event management, server synchronization, feed management, system administration, and more. For information about the REST API, see [REST API](#4.4).

## Overview of the CLI System

MISP's command line interface is built on top of CakePHP's console framework and is organized into multiple shell scripts, each handling a specific domain of functionality. This modular design allows for organized access to different parts of the MISP system through dedicated command shells.

### CLI Components and Structure

```mermaid
graph TD
    subgraph "Command Line Interface"
        AdminShell["AdminShell\n(app/Console/Command/AdminShell.php)"]
        EventShell["EventShell\n(app/Console/Command/EventShell.php)"]
        ServerShell["ServerShell\n(app/Console/Command/ServerShell.php)"]
    end
    
    subgraph "MISP Core Logic"
        Models["CakePHP Models\n(Event.php, Job.php, etc.)"]
        BGJobs["BackgroundJobsTool.php"]
        Config["Config/config.php"]
    end
    
    subgraph "Infrastructure"
        Redis["Redis (Queue/Cache)"]
        Workers["Background Workers\n(misp-workers.service)"]
    end
    
    AdminShell -->|"manages"| Config
    AdminShell & EventShell & ServerShell -->|"interact with"| Models
    AdminShell & EventShell & ServerShell -->|"create"| BGJobs
    BGJobs -->|"queues in"| Redis
    Redis -->|"processed by"| Workers
    Workers -->|"update"| Models
```

Sources: [app/Console/Command/AdminShell.php:19-43](), [app/Console/Command/EventShell.php:15-17](), [app/Model/Job.php:49-60](), [INSTALL/misp-workers.service:1-15]()

## Using the CLI

The CLI is invoked using the CakePHP console application located in the MISP installation directory:

```bash
/var/www/MISP/app/Console/cake [ShellName] [command] [arguments]
```

For example, to update JSON structures in MISP:
`app/Console/cake Admin updateJSON` [app/Console/Command/AdminShell.php:48-50]()

### Authentication for CLI Commands
Many commands require a `user_id` or `email` to be provided. This ID determines the permissions available for the operation. Commands running under an admin user ID will have more capabilities than those running under a regular user ID [app/Console/Command/EventShell.php:26-27]().

### Background Jobs
Many CLI commands create background jobs that run asynchronously using the `Job` model [app/Model/Job.php:4-9](). These jobs can be monitored through the MISP web interface or the `JobsController` [app/Controller/JobsController.php:28-60]().

```mermaid
sequenceDiagram
    participant User
    participant CLI as "MISP Shell (e.g. EventShell)"
    participant JobModel as "Job.php Model"
    participant Tool as "BackgroundJobsTool"
    participant Redis as "Redis Queue"
    
    User->>CLI: Execute command (e.g. cache)
    CLI->>JobModel: createJob()
    JobModel->>Tool: enqueue()
    Tool->>Redis: RPUSH to queue
    Note over Redis: Job waits for worker
```

Sources: [app/Model/Job.php:91-107](), [app/Model/Job.php:49-60](), [app/Controller/JobsController.php:189-202]()

## Available Shells and Commands

### AdminShell
The `AdminShell` provides commands for system administration and maintenance [app/Console/Command/AdminShell.php:19]().

| Command | Purpose | Source |
| :--- | :--- | :--- |
| `updateJSON` | Update all JSON definitions (taxonomies, warninglists, etc.) | [app/Console/Command/AdminShell.php:48]() |
| `setSetting` | Change a system setting in `config.php` | [app/Console/Command/AdminShell.php:69]() |
| `live` | Set or get MISP instance live state | [app/Console/Command/AdminShell.php:92]() |
| `reencrypt` | Reencrypt sensitive data (authkeys, settings) | [app/Console/Command/AdminShell.php:100]() |
| `redisReady` | Check if Redis connection is possible | [app/Console/Command/AdminShell.php:132]() |
| `optimiseTables` | Run SQL OPTIMIZE on database tables | [app/Console/Command/AdminShell.php:126]() |
| `securityAudit` | Run security audit checks | [app/Console/Command/AdminShell.php:135]() |
| `runDBScript` | Execute a specific DB migration/maintenance script | [app/Console/Command/AdminShell.php:158]() |

### EventShell
The `EventShell` provides commands for managing events and their associated data [app/Console/Command/EventShell.php:15]().

| Command | Purpose | Source |
| :--- | :--- | :--- |
| `import` | Import event from file (JSON, XML, GZ, BZ2) | [app/Console/Command/EventShell.php:22]() |
| `doPublish` | Trigger the publishing workflow for an event | [app/Console/Command/EventShell.php:134]() |
| `mergeTags` | Merge a source tag into a destination tag | [app/Console/Command/EventShell.php:53]() |
| `correlateValue` | Manually trigger correlation for a specific value | [app/Console/Command/EventShell.php:169]() |
| `normalizeIpAddress`| Standardize IP address formats in older events | [app/Console/Command/EventShell.php:65]() |

### WorkflowShell
The `WorkflowShell` handles the execution and maintenance of MISP workflows.

| Command | Purpose | Source |
| :--- | :--- | :--- |
| `execute` | Manually trigger a workflow for a specific event/attribute | [app/Console/Command/WorkflowShell.php]() |

## Background Jobs and Task Management

MISP uses a tiered job system to handle long-running tasks asynchronously.

### Job Statuses
The `Job` model defines the following lifecycle states:
- `STATUS_WAITING` (1) [app/Model/Job.php:6]()
- `STATUS_RUNNING` (2) [app/Model/Job.php:7]()
- `STATUS_FAILED` (3) [app/Model/Job.php:8]()
- `STATUS_COMPLETED` (4) [app/Model/Job.php:9]()

### Worker Queues
Workers are partitioned into specific queues to prevent bottlenecks:
- `email`: Notification delivery [app/Model/Job.php:11]()
- `prio`: High priority tasks [app/Model/Job.php:12]()
- `default`: General event processing [app/Model/Job.php:13]()
- `cache`: Export generation [app/Model/Job.php:14]()
- `update`: System updates [app/Model/Job.php:15]()

```mermaid
graph LR
    subgraph "Queue System"
        DefaultQ["default"]
        PrioQ["prio"]
        EmailQ["email"]
        CacheQ["cache"]
    end
    
    Shell["Shell Command"] -->|"createJob()"| JobEntry["DB: jobs table"]
    JobEntry -->|"enqueue()"| DefaultQ
    
    Worker["Worker Process"] -->|"pop"| DefaultQ
    Worker -->|"saveProgress()"| JobEntry
```

Sources: [app/Model/Job.php:11-15](), [app/Model/Job.php:115-142](), [app/View/Jobs/index.ctp:90-111]()

## CLI for Automation and CI/CD

The CLI is heavily used in MISP's own automated testing and deployment pipelines. The GitHub Actions workflow demonstrates how the environment is initialized via CLI:

1. **Database Initialization**: `mysql ... < INSTALL/MYSQL.sql` [.github/workflows/main.yml:152]()
2. **Configuration Scaffolding**: Copying default configuration files [.github/workflows/main.yml:166-170]()
3. **Dependency Management**: Using `composer install` for PHP dependencies [.github/workflows/main.yml:133]() and `pip` for Python requirements [requirements.txt:1-11]()

## Troubleshooting CLI Operations

### Logs
CLI errors are typically logged to `app/tmp/logs/error.log`. For background jobs, failures can be inspected via the `JobsController::getError` method, which retrieves the stack trace and exception details [app/Controller/JobsController.php:62-72]().

### Common Maintenance Tasks
Administrators can use the `AdminShell` to verify system health:
- `redisReady`: Ensures the communication layer for background tasks is up [app/Console/Command/AdminShell.php:132]().
- `schemaDiagnostics`: Identifies discrepancies between the current DB state and the expected schema [app/Console/Command/AdminShell.php:169]().

Sources: [app/Console/Command/AdminShell.php](), [app/Controller/JobsController.php](), [app/View/Jobs/ajax/error.ctp:1-10]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Command/LogShell.php](app/Console/Command/LogShell.php)
- [app/Controller/AccessLogsController.php](app/Controller/AccessLogsController.php)
- [app/Controller/AuditLogsController.php](app/Controller/AuditLogsController.php)
- [app/Controller/LogsController.php](app/Controller/LogsController.php)
- [app/Controller/TemplatesController.php](app/Controller/TemplatesController.php)
- [app/Lib/Tools/ComplexTypeTool.php](app/Lib/Tools/ComplexTypeTool.php)
- [app/Lib/Tools/JsonTool.php](app/Lib/Tools/JsonTool.php)
- [app/Model/AccessLog.php](app/Model/AccessLog.php)
- [app/Model/AuditLog.php](app/Model/AuditLog.php)
- [app/Model/Behavior/AuditLogBehavior.php](app/Model/Behavior/AuditLogBehavior.php)
- [app/Model/Log.php](app/Model/Log.php)
- [app/Model/SystemSetting.php](app/Model/SystemSetting.php)
- [app/Model/Template.php](app/Model/Template.php)
- [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php](app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php)
- [app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php](app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php)
- [app/Test/ComplexTypeToolTest.php](app/Test/ComplexTypeToolTest.php)
- [app/Test/FinancialToolTest.php](app/Test/FinancialToolTest.php)
- [app/View/AccessLogs/admin_index.ctp](app/View/AccessLogs/admin_index.ctp)
- [app/View/AccessLogs/admin_request.ctp](app/View/AccessLogs/admin_request.ctp)
- [app/View/AuditLogs/admin_index.ctp](app/View/AuditLogs/admin_index.ctp)
- [app/View/AuditLogs/event_index.ctp](app/View/AuditLogs/event_index.ctp)
- [app/View/AuditLogs/full_change.ctp](app/View/AuditLogs/full_change.ctp)
- [app/View/Elements/AuditLog/change.ctp](app/View/Elements/AuditLog/change.ctp)
- [app/View/Events/ajax/enrichmentChoice.ctp](app/View/Events/ajax/enrichmentChoice.ctp)
- [app/View/Events/ajax/exportChoice.ctp](app/View/Events/ajax/exportChoice.ctp)
- [app/View/Events/free_text_import.ctp](app/View/Events/free_text_import.ctp)
- [app/View/Events/resolved_attributes.ctp](app/View/Events/resolved_attributes.ctp)
- [app/View/Helper/AclHelper.php](app/View/Helper/AclHelper.php)
- [app/View/Templates/populate_event_from_template.ctp](app/View/Templates/populate_event_from_template.ctp)
- [app/View/Templates/populate_event_from_template_attributes.ctp](app/View/Templates/populate_event_from_template_attributes.ctp)
- [app/View/Users/view_login_history.ctp](app/View/Users/view_login_history.ctp)

</details>



This document covers advanced MISP capabilities including audit logging, IOC detection and parsing, custom templates and galaxies, workflow development, and external system integration.

For information about the MISP REST API, see [REST API](#4.4). For basic user management and access control, see [User Management and Access Control](#3).

## Overview

MISP provides several advanced features for monitoring, automation, and extensibility:

| Feature Category | Capabilities | Primary Components |
|-----------------|--------------|-------------------|
| Audit & Monitoring | Activity tracking, access logging, change history | `Log`, `AuditLog`, `AccessLog` |
| IOC Parsing | Automatic indicator extraction from text and CSV | `ComplexTypeTool` |
| Custom Data Structures | Define object templates and galaxy clusters | Object Templates, Galaxies |
| Workflow Automation | Build custom processing pipelines | Workflow System, Custom Modules |
| External Integration | Connect to SIEMs, notification systems, APIs | ZMQ, Webhooks, MISP Modules |
| Indicator Scoring | Aging and scoring of indicators over time | `DecayingModel`, `Sighting` |

## Audit Logging and Monitoring

MISP provides three complementary logging systems for tracking activities, changes, and access patterns. For details, see [Audit Logging and Monitoring](#7.1).

### Logging System Architecture

```mermaid
flowchart TB
    subgraph "UserSpace [Natural Language]"
        WebUI["Web Interface"]
        RestAPI["REST API"]
        CLI["CLI Commands"]
    end
    
    subgraph "CodeSpace [Code Entities]"
        LogModel["class Log (Legacy)"]
        AuditLogModel["class AuditLog (New)"]
        AccessLogModel["class AccessLog (Paranoid)"]
        AuditBehavior["AuditLogBehavior"]
    end
    
    subgraph "StorageSpace"
        DB[(MySQL/MariaDB)]
        Syslog["SyslogEngine"]
        ZMQ["PubSubTool (ZMQ)"]
        ECS["EcsLog (JSONL)"]
    end
    
    WebUI --> AuditLogModel
    RestAPI --> AccessLogModel
    CLI --> LogModel
    
    AuditBehavior -- "tracks" --> AuditLogModel
    
    LogModel --> DB
    AuditLogModel --> ZMQ
    AccessLogModel --> DB
    LogModel --> ECS
```

**Diagram: MISP Logging Architecture (Natural Language to Code Entity Space)**

Sources: [app/Model/Log.php:4-160](), [app/Model/AuditLog.php:9-79](), [app/Model/AccessLog.php:1-50](), [app/Model/Behavior/AuditLogBehavior.php:4-56](), [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php:8-33]()

### Logging Components
- **AuditLog**: The modern audit trail system. It uses `AuditLogBehavior` to automatically track model changes [app/Model/Behavior/AuditLogBehavior.php:131-155](). It supports Brotli compression for change data [app/Model/AuditLog.php:153-162]().
- **Log**: The legacy application logging system used for system-level actions like database updates and authentication failures [app/Model/Log.php:18-28]().
- **AccessLog**: Enabled via `MISP.log_paranoid`, it captures full HTTP request details, including memory usage and SQL query counts [app/Model/AccessLog.php:112-147]().
- **EcsLog**: An engine for sending logs in Elastic Common Schema (ECS) format to UNIX sockets [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php:40-61]().

Sources: [app/Model/AuditLog.php](), [app/Model/Log.php](), [app/Model/AccessLog.php](), [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php]()

## IOC Detection and Parsing

MISP provides automatic indicator of compromise (IOC) detection and parsing through the `ComplexTypeTool`. For details, see [IOC Detection and Parsing](#7.2).

### Parsing Flow

```mermaid
flowchart TD
    subgraph "InputSpace"
        Text["Unstructured Text"]
        CSV["CSV File"]
    end

    subgraph "LogicSpace [ComplexTypeTool]"
        Router["checkComplexRouter()"]
        Refang["refangValue()"]
        Resolve["__resolveType()"]
    end

    subgraph "EntitySpace [Attributes]"
        IP["ip-dst"]
        Hash["md5/sha256"]
        Domain["domain"]
    end

    Text --> Router
    CSV --> Router
    Router --> Refang
    Refang --> Resolve
    Resolve --> IP
    Resolve --> Hash
    Resolve --> Domain
```

**Diagram: IOC Parsing Logic (Natural Language to Code Entity Space)**

Sources: [app/Lib/Tools/ComplexTypeTool.php:77-92](), [app/Lib/Tools/ComplexTypeTool.php:51-59](), [app/Lib/Tools/ComplexTypeTool.php:325-373]()

### Key Features
- **Refanging**: Automatically converts obfuscated indicators (e.g., `hxxp[:]//evil[.]com`) back to valid formats [app/Lib/Tools/ComplexTypeTool.php:6-32]().
- **Type Resolution**: Uses regex and logic to distinguish between IPs, domains, hashes, and filenames [app/Lib/Tools/ComplexTypeTool.php:325-373]().
- **Freetext Import**: Integrated into the UI via `resolved_attributes.ctp` to allow analysts to review and confirm detected IOCs [app/View/Events/resolved_attributes.ctp:34-46]().

Sources: [app/Lib/Tools/ComplexTypeTool.php](), [app/View/Events/resolved_attributes.ctp]()

## Creating Custom Templates and Galaxies

MISP's data model is extensible through JSON-based definitions. For details, see [Creating Custom Templates and Galaxies](#7.3).

- **Object Templates**: Define structured groupings of attributes (e.g., a `file` object containing a filename and multiple hashes) [app/Model/Template.php:1-50]().
- **Galaxies**: Large taxonomies for threat actors, tools, and techniques. They consist of `Galaxy` definitions and `GalaxyCluster` elements [app/Model/Log.php:132-134]().
- **Event Templates**: Allow users to populate events quickly using pre-defined forms [app/Controller/TemplatesController.php:159-175]().

Sources: [app/Controller/TemplatesController.php](), [app/Model/Template.php]()

## Developing Custom Workflows and Modules

The workflow system allows for automated processing of intelligence. For details, see [Developing Custom Workflows and Modules](#7.4).

- **WorkflowBaseModule**: The interface for creating custom logic, trigger, and action blocks [app/Model/WorkflowModules/WorkflowBaseModule.php:1-50]().
- **Execution**: Workflows are executed by traversing a graph of nodes, passing data via `WorkflowRoamingData`.
- **Integration**: External Python modules can be wrapped and called within a workflow using the `Module_misp_module` bridge.

Sources: [app/Model/Log.php:135](), [app/Controller/LogsController.php:7-14]()

## Integration with External Tools

MISP integrates with SIEMs, SOARs, and other security tools. For details, see [Integration with External Tools](#7.5).

- **PubSub**: Real-time notification via ZeroMQ or Kafka using `PubSubTool`.
- **Cerebrate**: Integration for orchestration and fleet management of MISP instances [app/Controller/AuditLogsController.php:24]().
- **Enrichment**: External services can be queried to enrich MISP attributes with additional context.

Sources: [app/Model/AuditLog.php:86](), [app/Controller/AuditLogsController.php:24]()

## Decaying Models and Indicator Scoring

The decaying model system allows for the scoring and aging of indicators. For details, see [Decaying Models and Indicator Scoring](#7.6).

- **Scoring**: Indicators are assigned a score that decreases over time based on mathematical formulas (e.g., Polynomial).
- **Sightings**: New sightings of an indicator can reset or boost its score, keeping it relevant in detection systems.
- **Models**: The `DecayingModel` and `DecayingModelMapping` define how different types of attributes decay [app/Model/Log.php:115]().

Sources: [app/Model/Log.php:115](), [app/Controller/AuditLogsController.php:32]()

---

# Page: Audit Logging and Monitoring

# Audit Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitchangelog.rc](.gitchangelog.rc)
- [app/Console/Command/LogShell.php](app/Console/Command/LogShell.php)
- [app/Console/cake](app/Console/cake)
- [app/Console/cake.php](app/Console/cake.php)
- [app/Controller/AccessLogsController.php](app/Controller/AccessLogsController.php)
- [app/Controller/AuditLogsController.php](app/Controller/AuditLogsController.php)
- [app/Controller/LogsController.php](app/Controller/LogsController.php)
- [app/Lib/Tools/JsonTool.php](app/Lib/Tools/JsonTool.php)
- [app/Lib/Tools/SecurityAudit.php](app/Lib/Tools/SecurityAudit.php)
- [app/Lib/polyfill.php](app/Lib/polyfill.php)
- [app/Model/AccessLog.php](app/Model/AccessLog.php)
- [app/Model/AuditLog.php](app/Model/AuditLog.php)
- [app/Model/Behavior/AuditLogBehavior.php](app/Model/Behavior/AuditLogBehavior.php)
- [app/Model/Log.php](app/Model/Log.php)
- [app/Model/SystemSetting.php](app/Model/SystemSetting.php)
- [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php](app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php)
- [app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php](app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php)
- [app/View/AccessLogs/admin_index.ctp](app/View/AccessLogs/admin_index.ctp)
- [app/View/AccessLogs/admin_request.ctp](app/View/AccessLogs/admin_request.ctp)
- [app/View/AuditLogs/admin_index.ctp](app/View/AuditLogs/admin_index.ctp)
- [app/View/AuditLogs/event_index.ctp](app/View/AuditLogs/event_index.ctp)
- [app/View/AuditLogs/full_change.ctp](app/View/AuditLogs/full_change.ctp)
- [app/View/Elements/AuditLog/change.ctp](app/View/Elements/AuditLog/change.ctp)
- [app/View/Elements/genericElements/Form/hardSoftDeleteForm.ctp](app/View/Elements/genericElements/Form/hardSoftDeleteForm.ctp)
- [app/View/EventReports/ajax/delete.ctp](app/View/EventReports/ajax/delete.ctp)
- [app/View/GalaxyClusters/ajax/galaxy_cluster_delete_confirmation.ctp](app/View/GalaxyClusters/ajax/galaxy_cluster_delete_confirmation.ctp)
- [app/View/Helper/AclHelper.php](app/View/Helper/AclHelper.php)
- [app/View/Users/view_login_history.ctp](app/View/Users/view_login_history.ctp)
- [app/webroot/index.php](app/webroot/index.php)
- [docs/Changelog.md](docs/Changelog.md)
- [tools/gen_misp_changelog.py](tools/gen_misp_changelog.py)
- [tools/gen_misp_install_docs.sh](tools/gen_misp_install_docs.sh)

</details>



MISP implements comprehensive audit logging and monitoring capabilities to track user actions, system changes, and access patterns. The system records three distinct types of logs: **audit logs** (data model changes), **access logs** (HTTP request details), and **application logs** (system events). These logs support forensic analysis, compliance reporting, security monitoring, and troubleshooting.

## System Architecture

MISP's logging infrastructure consists of parallel systems that capture different aspects of system activity:

### Core Logging Components

```mermaid
graph TB
    subgraph "Data Change Sources"
        ModelSave["Model->save()"]
        ModelDelete["Model->delete()"]
        ManualLog["AuditLog->createLogEntry()"]
    end
    
    subgraph "HTTP Request Sources"
        AppController["AppController->beforeFilter()"]
        AppControllerAfter["AppController->afterFilter()"]
    end
    
    subgraph "Automatic Tracking"
        AuditLogBehavior["AuditLogBehavior<br/>->afterSave()<br/>->afterDelete()"]
    end
    
    subgraph "Core Models"
        AuditLog["AuditLog Model<br/>audit_logs table"]
        AccessLog["AccessLog Model<br/>access_logs table"]
        Log["Log Model<br/>logs table (Legacy)"]
    end
    
    subgraph "Storage & Output"
        MySQL["MySQL/MariaDB"]
        Syslog["Syslog Daemon"]
        ZMQ["ZMQ Publisher"]
        ECS["EcsLog Engine"]
    end
    
    ModelSave --> AuditLogBehavior
    ModelDelete --> AuditLogBehavior
    AuditLogBehavior --> AuditLog
    ManualLog --> AuditLog
    
    AppController --> AccessLog
    AppControllerAfter --> AccessLog
    
    AuditLog --> MySQL
    AuditLog --> Syslog
    AuditLog --> ZMQ
    AuditLog --> ECS
    
    AccessLog --> MySQL
    AccessLog --> ZMQ
```

**Sources:** [app/Model/AuditLog.php:9-79](), [app/Model/AccessLog.php:8-38](), [app/Model/Log.php:4-168](), [app/Model/Behavior/AuditLogBehavior.php:1-61]()

### Dual Logging Systems

MISP maintains two audit logging systems for backward compatibility. The newer `AuditLog` system is the current standard, while the `Log` model serves legacy purposes.

| System | Model | Status | Enabled By | Primary Use |
|--------|-------|--------|------------|-------------|
| **New Audit Log** | `AuditLog` | Current | `MISP.log_new_audit = true` | Structured change tracking with Brotli compression |
| **Legacy Log** | `Log` | Deprecated | `MISP.log_new_audit = false` | Backward compatibility |
| **Access Log** | `AccessLog` | Current | `MISP.log_paranoid = true` | HTTP request/response tracking |

**Sources:** [app/Model/AuditLog.php:83-87](), [app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php:10-11]()

## Audit Log Data Model

### AuditLog Table Schema
The `AuditLog` model [app/Model/AuditLog.php:9]() tracks modifications to core entities. It includes the `change` field, which stores a JSON-encoded representation of modified fields.

| Constant | Value | Description |
|----------|-------|-------------|
| `ACTION_ADD` | `'add'` | New record created |
| `ACTION_EDIT` | `'edit'` | Existing record modified |
| `ACTION_SOFT_DELETE` | `'soft_delete'` | Record marked as deleted |
| `ACTION_PUBLISH` | `'publish'` | Event published |
| `ACTION_TAG` | `'tag'` | Global tag attached |

**Sources:** [app/Model/AuditLog.php:15-30]()

### Change Field Compression
Large changes are compressed using Brotli to save database space. The system uses a magic header to identify compressed payloads.

```mermaid
graph TD
    Data["Change Data (Array)"] --> Json["JsonTool::encode()"]
    Json --> SizeCheck{Length >= 256?}
    SizeCheck -- "Yes" --> BrotliCheck{Brotli Enabled?}
    BrotliCheck -- "Yes" --> Compress["brotli_compress()"]
    Compress --> Header["Prepend BROTLI_HEADER<br/>0xCEB2CF81"]
    Header --> Save["Store in DB"]
    SizeCheck -- "No" --> Save
    BrotliCheck -- "No" --> Save
```

**Sources:** [app/Model/AuditLog.php:11-13](), [app/Model/AuditLog.php:153-162](), [app/Lib/Tools/JsonTool.php:12-39]()

## Automatic Tracking with AuditLogBehavior

The `AuditLogBehavior` [app/Model/Behavior/AuditLogBehavior.php:4]() is attached to models to automatically record changes.

### Key Logic:
1. **beforeSave**: Fetches the current state of the record from the database to enable diffing [app/Model/Behavior/AuditLogBehavior.php:83-128]().
2. **afterSave**: Compares old and new data, identifies changed fields, and writes to `AuditLog` [app/Model/Behavior/AuditLogBehavior.php:131-221]().
3. **Sensitive Data Redaction**: Automatically redacts fields like `password`, `api_key`, and `authkey` by replacing values with `*****` [app/Model/Behavior/AuditLogBehavior.php:387-393]().

**Sources:** [app/Model/Behavior/AuditLogBehavior.php:19-35](), [app/Model/Behavior/AuditLogBehavior.php:387-393]()

## Access Log System

The `AccessLog` model [app/Model/AccessLog.php:8]() captures HTTP request details when `MISP.log_paranoid` is enabled.

- **Request ID**: A unique UUID is assigned to each request to correlate access logs with audit logs [app/Model/AccessLog.php:12]().
- **Metrics**: Captures `duration`, `memory_usage`, `query_count`, and `response_code` [app/Model/AccessLog.php:31-35]().
- **Paranoid Mode**: If `MISP.log_paranoid_include_post_body` is enabled, the system logs the full raw request body [app/Model/AccessLog.php:132-135]().

**Sources:** [app/Model/AccessLog.php:8-38](), [app/Model/AccessLog.php:112-147]()

## Monitoring and External Logging

### SysLog and ECS Integration
MISP supports externalizing logs via standard system protocols.

- **SysLogLogable**: A behavior that bridges MISP logs to the system syslog daemon [app/Plugin/SysLogLogable/Model/Behavior/SysLogLogableBehavior.php:5]().
- **EcsLog**: A logging engine that formats logs according to the Elastic Common Schema (ECS) and sends them to a UNIX socket (default: `/run/vector`) [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php:8-13]().

### Security Audit Tool
The `SecurityAudit` library [app/Lib/Tools/SecurityAudit.php:5]() provides a suite of checks for system hardening, including:
- **File Permissions**: Checks if config files are world-readable [app/Lib/Tools/SecurityAudit.php:18-27]().
- **Password Policies**: Validates minimum length and complexity settings [app/Lib/Tools/SecurityAudit.php:51-56]().
- **Encryption**: Checks if `Security.encryption_key` is set for sensitive data [app/Lib/Tools/SecurityAudit.php:47-49]().

**Sources:** [app/Lib/Tools/SecurityAudit.php:5-135](), [app/Plugin/EcsLog/Lib/Log/Engine/EcsLog.php:72-101]()

## Log Management Controllers

| Controller | Role | Key Functions |
|------------|------|---------------|
| `AuditLogsController` | View data changes | `admin_index`, `event_index` [app/Controller/AuditLogsController.php:110-172]() |
| `AccessLogsController` | View HTTP traffic | `admin_index`, `admin_request` |
| `LogsController` | Legacy log viewer | `index` [app/Controller/LogsController.php:34]() |

### ACL Enforcement
Access to logs is strictly controlled. Site administrators can view all logs, while organization administrators are restricted to logs belonging to their own organization [app/Controller/LogsController.php:95-104]().

**Sources:** [app/Controller/LogsController.php:95-104](), [app/Controller/AuditLogsController.php:138-142]()

## Configuration Summary

The behavior of the logging system is governed by `SystemSetting` [app/Model/SystemSetting.php:6]().

| Setting | Impact |
|---------|--------|
| `MISP.log_new_audit` | Toggles between `AuditLog` and legacy `Log` [app/Model/AuditLog.php:119]() |
| `MISP.log_client_ip` | Enables recording of remote IP addresses [app/Model/Log.php:197]() |
| `Security.do_not_log_authkeys` | Forces redaction of API keys in logs [app/Model/Log.php:177]() |
| `MISP.log_new_audit_compress` | Enables Brotli compression for audit changes [app/Model/AuditLog.php:84]() |

**Sources:** [app/Model/SystemSetting.php:15-29](), [app/Model/AuditLog.php:84-88](), [app/Model/Log.php:194-200]()

---

# Page: IOC Detection and Parsing

# IOC Detection and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/Component/IOCImportComponent.php](app/Controller/Component/IOCImportComponent.php)
- [app/Controller/SightingdbController.php](app/Controller/SightingdbController.php)
- [app/Controller/TemplatesController.php](app/Controller/TemplatesController.php)
- [app/Lib/Export/HidsExport.php](app/Lib/Export/HidsExport.php)
- [app/Lib/Export/NidsExport.php](app/Lib/Export/NidsExport.php)
- [app/Lib/Export/NidsSnortExport.php](app/Lib/Export/NidsSnortExport.php)
- [app/Lib/Export/NidsSuricataExport.php](app/Lib/Export/NidsSuricataExport.php)
- [app/Lib/Export/OpeniocExport.php](app/Lib/Export/OpeniocExport.php)
- [app/Lib/Export/YaraExport.php](app/Lib/Export/YaraExport.php)
- [app/Lib/Tools/ComplexTypeTool.php](app/Lib/Tools/ComplexTypeTool.php)
- [app/Lib/Tools/FinancialTool.php](app/Lib/Tools/FinancialTool.php)
- [app/Lib/Tools/IOCExportTool.php](app/Lib/Tools/IOCExportTool.php)
- [app/Model/MispAttribute.php](app/Model/MispAttribute.php)
- [app/Model/Sightingdb.php](app/Model/Sightingdb.php)
- [app/Model/Template.php](app/Model/Template.php)
- [app/Plugin/magic_tools/models/behaviors/orphans_protectable.php](app/Plugin/magic_tools/models/behaviors/orphans_protectable.php)
- [app/Test/ComplexTypeToolTest.php](app/Test/ComplexTypeToolTest.php)
- [app/Test/FinancialToolTest.php](app/Test/FinancialToolTest.php)
- [app/View/Events/ajax/enrichmentChoice.ctp](app/View/Events/ajax/enrichmentChoice.ctp)
- [app/View/Events/ajax/exportChoice.ctp](app/View/Events/ajax/exportChoice.ctp)
- [app/View/Events/free_text_import.ctp](app/View/Events/free_text_import.ctp)
- [app/View/Events/resolved_attributes.ctp](app/View/Events/resolved_attributes.ctp)
- [app/View/Sightingdb/add.ctp](app/View/Sightingdb/add.ctp)
- [app/View/Sightingdb/index.ctp](app/View/Sightingdb/index.ctp)
- [app/View/Templates/populate_event_from_template.ctp](app/View/Templates/populate_event_from_template.ctp)
- [app/View/Templates/populate_event_from_template_attributes.ctp](app/View/Templates/populate_event_from_template_attributes.ctp)
- [app/View/Themed/Overmind/Attributes/edit_attribute_galaxies.ctp](app/View/Themed/Overmind/Attributes/edit_attribute_galaxies.ctp)
- [app/View/Themed/Overmind/Attributes/edit_attribute_tags.ctp](app/View/Themed/Overmind/Attributes/edit_attribute_tags.ctp)
- [app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/tag_list.ctp](app/View/Themed/Overmind/Elements/genericElementsBS5/IndexTable/Fields/tag_list.ctp)
- [app/files/scripts/yara/misp2yara.py](app/files/scripts/yara/misp2yara.py)
- [app/files/scripts/yara/permissive_plyara.py](app/files/scripts/yara/permissive_plyara.py)
- [app/tmp/yara/empty](app/tmp/yara/empty)
- [describeTypes.json](describeTypes.json)

</details>



This document describes MISP's automatic indicator of compromise (IOC) detection and parsing capabilities, which enable users to extract structured threat intelligence from unstructured text, CSV files, and other formats. The system automatically identifies indicator types, refangs obfuscated values, and prepares them for import as attributes.

For information about manual attribute creation and management, see [Event and Attribute Management UI](#5.1). For details on workflows that process parsed IOCs, see [Workflows](#6.1).

## Purpose and Scope

The IOC detection and parsing system provides:

- **Automatic type detection**: Identifies IP addresses, domains, hashes, URLs, emails, and other indicator types from raw text.
- **Refanging**: Converts defanged/obfuscated indicators (e.g., `hxxp://example[.]com`) back to usable format.
- **Multi-format support**: Parses freetext, CSV, JSON, and file description formats.
- **Correlation checking**: Identifies existing similar attributes during import.
- **Export Support**: Provides logic for converting attributes into NIDS (Snort/Suricata), YARA, and OpenIOC formats.

The core implementation is in `ComplexTypeTool`, which is invoked during freetext import, feed ingestion, and template population workflows.

## ComplexTypeTool Architecture

The `ComplexTypeTool` class [app/Lib/Tools/ComplexTypeTool.php:4]() is the central engine for parsing and type identification.

```mermaid
graph TB
    subgraph "Input Sources"
        FreeTextUI["Freetext Import UI<br/>free_text_import.ctp"]
        CSVImport["CSV Import<br/>checkCSV()"]
        FileImport["File Hash Import<br/>checkComplexFile()"]
    end
    
    subgraph "ComplexTypeTool Core"
        Router["checkComplexRouter()<br/>app/Lib/Tools/ComplexTypeTool.php:77"]
        
        Router --> FreeTextParser["checkFreeText()<br/>app/Lib/Tools/ComplexTypeTool.php:221"]
        Router --> CSVParser["checkCSV()<br/>app/Lib/Tools/ComplexTypeTool.php:164"]
        Router --> FileParser["checkComplexFile()<br/>app/Lib/Tools/ComplexTypeTool.php:95"]
        Router --> CnCParser["checkComplexCnC()<br/>app/Lib/Tools/ComplexTypeTool.php:128"]
        
        FreeTextParser --> JSONDetect["parseJson()<br/>app/Lib/Tools/ComplexTypeTool.php:263"]
        FreeTextParser --> TextSplit["parseFreetext()<br/>app/Lib/Tools/ComplexTypeTool.php:309"]
        
        JSONDetect --> TypeResolver["__resolveType()<br/>app/Lib/Tools/ComplexTypeTool.php:325"]
        TextSplit --> TypeResolver
        CSVParser --> TypeResolver
    end
    
    subgraph "Type Detection Pipeline"
        TypeResolver --> RefangInput["__refangInput()<br/>app/Lib/Tools/ComplexTypeTool.php:472"]
        RefangInput --> ExtractPort["__extractPort()<br/>app/Lib/Tools/ComplexTypeTool.php:457"]
        
        ExtractPort --> CheckIP["__checkForIP()"]
        ExtractPort --> CheckEmail["__checkForEmail()"]
        ExtractPort --> CheckDomain["__checkForDomainOrFilename()"]
        ExtractPort --> CheckHash["__checkForHashes()"]
        ExtractPort --> CheckBTC["__checkForBTC()"]
        ExtractPort --> CheckRegex["__checkForSimpleRegex()"]
    end
    
    subgraph "Output"
        ResultArray["Array of detected IOCs"]
        ResolvedView["resolved_attributes.ctp<br/>app/View/Events/resolved_attributes.ctp"]
    end
    
    FreeTextUI --> Router
    CSVImport --> Router
    FileImport --> Router
    
    CheckIP --> ResultArray
    CheckEmail --> ResultArray
    CheckDomain --> ResultArray
    CheckHash --> ResultArray
    
    ResultArray --> ResolvedView
```

**Sources:** [app/Lib/Tools/ComplexTypeTool.php:1-681](), [app/View/Events/resolved_attributes.ctp:1-315]()

## Input Format Routing

The `checkComplexRouter()` method [app/Lib/Tools/ComplexTypeTool.php:77-92]() dispatches to specialized parsers:

| Type | Method | Purpose |
|------|--------|---------|
| `FreeText` | `checkFreeText()` | Parses unstructured text with automatic IOC extraction [app/Lib/Tools/ComplexTypeTool.php:221](). |
| `csv` | `checkCSV()` | Parses comma/tab-separated values with column selection [app/Lib/Tools/ComplexTypeTool.php:164](). |
| `File` | `checkComplexFile()` | Parses filename and hash combinations (e.g. `file.exe|md5`) [app/Lib/Tools/ComplexTypeTool.php:95](). |
| `CnC` | `checkComplexCnC()` | Parses Command and Control indicators like IPs and domains [app/Lib/Tools/ComplexTypeTool.php:128](). |

**Sources:** [app/Lib/Tools/ComplexTypeTool.php:77-150]()

## Refanging Logic

Threat intelligence is often "defanged" to prevent accidental execution. The refanging system converts these back to usable format.

### Refang Regex Table

The `REFANG_REGEX_TABLE` [app/Lib/Tools/ComplexTypeTool.php:6-32]() defines transformation rules:

| Pattern | Replacement | Applicable Types | Example |
|---------|-------------|------------------|---------|
| `hxxp`, `hxtp`, `htxp`, `meow`, `h[tt]p` | `http` | `link`, `url` | `hxxp://evil.com` → `http://evil.com` |
| `[.]`, `[dot]`, `(dot)` | `.` | IPs, domains, emails | `example[.]com` → `example.com` |
| `[hxxp://]` | `http://` | `link`, `url` | `[hxxp://]evil.com` → `http://evil.com` |
| `[@]`, `[at]` | `@` | Email addresses | `user[at]evil.com` → `user@evil.com` |
| `[:]` | `:` | URLs, links | `http[:]//evil.com` → `http://evil.com` |

The `refangValue()` static method [app/Lib/Tools/ComplexTypeTool.php:51-59]() applies these transformations selectively based on attribute type.

**Sources:** [app/Lib/Tools/ComplexTypeTool.php:6-32](), [app/Lib/Tools/ComplexTypeTool.php:51-59](), [app/Lib/Tools/ComplexTypeTool.php:472-487]()

## Type Detection and Resolution Pipeline

The `__resolveType()` method [app/Lib/Tools/ComplexTypeTool.php:325-373]() implements a cascading detection strategy.

### Hash Detection

The hash detection system [app/Lib/Tools/ComplexTypeTool.php:423-455]() supports multiple hash algorithms based on character length. The `HEX_HASH_TYPES` constant [app/Lib/Tools/ComplexTypeTool.php:34-41]() defines these mappings:

| Length | Single Types | Composite Types |
|--------|--------------|-----------------|
| 32 | `md5`, `imphash`, `x509-fingerprint-md5`, `ja3-fingerprint-md5` | `filename\|md5`, `filename\|imphash` |
| 40 | `sha1`, `pehash`, `x509-fingerprint-sha1`, `cdhash` | `filename\|sha1`, `filename\|pehash` |
| 64 | `sha256`, `authentihash`, `sha512/256`, `x509-fingerprint-sha256` | `filename\|sha256`, `filename\|authentihash` |

**Sources:** [app/Lib/Tools/ComplexTypeTool.php:34-41](), [app/Lib/Tools/ComplexTypeTool.php:423-455]()

### Financial Indicator Validation

The `FinancialTool` [app/Lib/Tools/FinancialTool.php:2]() provides validation for financial indicators. The `validateRouter()` [app/Lib/Tools/FinancialTool.php:108-122]() dispatches to specific validators:

- **IBAN**: Validated using the algorithm described in ISO 13616 [app/Lib/Tools/FinancialTool.php:149-169]().
- **BIC**: Validated via regex [app/Lib/Tools/FinancialTool.php:171-177]().
- **Credit Card (CC)**: Validated using the Luhn algorithm [app/Lib/Tools/FinancialTool.php:188-213]().
- **Bitcoin (BTC)**: Validated using Base58 decoding and checksum verification [app/Lib/Tools/FinancialTool.php:221-237]().

**Sources:** [app/Lib/Tools/FinancialTool.php:108-237]()

## Import Components

### IOCImportComponent (OpenIOC)

The `IOCImportComponent` [app/Controller/Component/IOCImportComponent.php:3]() handles the ingestion of OpenIOC XML files.

- **Composite Handling**: It maps combinations of indicators in an `AND` branch to MISP composite types [app/Controller/Component/IOCImportComponent.php:18-61](). For example, a `filename` and `md5` pair becomes `filename|md5`.
- **XML Parsing**: Uses `simplexml_load_string` and converts the structure into a traversable tree [app/Controller/Component/IOCImportComponent.php:150-163]().
- **IDS Flagging**: Automatically sets the `to_ids` flag based on the indicator type using the `typeToIdsSettings` map [app/Controller/Component/IOCImportComponent.php:75-100]().

**Sources:** [app/Controller/Component/IOCImportComponent.php:18-163]()

## Export Formats

MISP supports several export formats for parsed IOCs, implemented in the `app/Lib/Export/` directory.

### NIDS (Snort/Suricata)

The `NidsExport` abstract class [app/Lib/Export/NidsExport.php:3]() and its implementations (e.g., `NidsSuricataExport` [app/Lib/Export/NidsSuricataExport.php:4]()) convert attributes into network intrusion detection rules.

- **Rule Generation**: Attributes like `ip-dst`, `domain`, and `url` are transformed into `alert` rules [app/Lib/Export/NidsSuricataExport.php:48-129]().
- **Metadata**: Suricata exports include metadata such as `misp_event_uuid` and `misp_ioc` [app/Lib/Export/NidsSuricataExport.php:33-43]().
- **SIDs**: Rule SIDs are calculated based on a `startSid` and the attribute ID [app/Lib/Export/NidsExport.php:153-154]().

**Sources:** [app/Lib/Export/NidsExport.php:126-154](), [app/Lib/Export/NidsSuricataExport.php:33-129]()

### YARA

The `YaraExport` class [app/Lib/Export/YaraExport.php:6]() handles YARA rule generation.

- **Python Bridge**: It uses an external Python script `yaraexport.py` to perform the actual conversion [app/Lib/Export/YaraExport.php:8, 137-148]().
- **Batch Processing**: Attributes are collected and processed in chunks defined by `__MAX_n_attributes` (default 15,000) [app/Lib/Export/YaraExport.php:10, 84-87]().

**Sources:** [app/Lib/Export/YaraExport.php:8-151]()

### OpenIOC

The `OpeniocExport` class [app/Lib/Export/OpeniocExport.php:3]() generates OpenIOC XML files.

- **Mapping**: It uses a static `MAPPING` array to associate MISP types with OpenIOC document search strings [app/Lib/Export/OpeniocExport.php:5-36]().
- **Structure**: It wraps attributes in `<IndicatorItem>` elements within an `<Indicator operator="OR">` block [app/Lib/Export/OpeniocExport.php:122-131]().

**Sources:** [app/Lib/Export/OpeniocExport.php:5-131]()

## User Interface Integration

The parsing results are typically presented in the `resolved_attributes.ctp` view [app/View/Events/resolved_attributes.ctp:1]().

- **Review Table**: Users can review detected values, categories, and types before final submission [app/View/Events/resolved_attributes.ctp:34-46]().
- **Correlation**: The UI displays "Similar Attributes" by showing popovers with existing attributes that match the parsed value [app/View/Events/resolved_attributes.ctp:80-102]().
- **Validation Warnings**: If TLD warninglists are missing, a red warning is displayed to the user [app/View/Events/resolved_attributes.ctp:6-11]().

**Sources:** [app/View/Events/resolved_attributes.ctp:6-102]()

## Code Entity Mapping

The following diagram bridges the high-level detection concepts to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Logic Space"
        Parsing["IOC Parsing"]
        Validation["Data Validation"]
        Export["Rule Export"]
    end

    subgraph "Code Space"
        CTool["ComplexTypeTool<br/>app/Lib/Tools/ComplexTypeTool.php"]
        FVal["FinancialTool<br/>app/Lib/Tools/FinancialTool.php"]
        AttrVal["AttributeValidationTool<br/>app/Lib/Tools/AttributeValidationTool.php"]
        NidsEx["NidsExport<br/>app/Lib/Export/NidsExport.php"]
        YaraEx["YaraExport<br/>app/Lib/Export/YaraExport.php"]
    end

    Parsing --> CTool
    Validation --> FVal
    Validation --> AttrVal
    Export --> NidsEx
    Export --> YaraEx
```

**Sources:** [app/Lib/Tools/ComplexTypeTool.php:4](), [app/Lib/Tools/FinancialTool.php:2](), [app/Lib/Export/NidsExport.php:3](), [app/Lib/Export/YaraExport.php:6]()

---

# Page: Creating Custom Templates and Galaxies

# Creating Custom Templates and Galaxies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/EventTemplatesController.php](app/Controller/EventTemplatesController.php)
- [app/Controller/GalaxiesController.php](app/Controller/GalaxiesController.php)
- [app/Controller/GalaxyClusterRelationsController.php](app/Controller/GalaxyClusterRelationsController.php)
- [app/Controller/GalaxyClustersController.php](app/Controller/GalaxyClustersController.php)
- [app/Controller/ObjectTemplatesController.php](app/Controller/ObjectTemplatesController.php)
- [app/Controller/ObjectsController.php](app/Controller/ObjectsController.php)
- [app/Lib/Tools/EventTemplateExporter.php](app/Lib/Tools/EventTemplateExporter.php)
- [app/Lib/Tools/EventTemplateImportException.php](app/Lib/Tools/EventTemplateImportException.php)
- [app/Lib/Tools/EventTemplateImporter.php](app/Lib/Tools/EventTemplateImporter.php)
- [app/Lib/Tools/EventTemplateInfoRenderer.php](app/Lib/Tools/EventTemplateInfoRenderer.php)
- [app/Lib/Tools/EventTemplateInstantiationException.php](app/Lib/Tools/EventTemplateInstantiationException.php)
- [app/Lib/Tools/EventTemplateInstantiator.php](app/Lib/Tools/EventTemplateInstantiator.php)
- [app/Lib/Tools/EventTemplateValidator.php](app/Lib/Tools/EventTemplateValidator.php)
- [app/Model/EventTemplate.php](app/Model/EventTemplate.php)
- [app/Model/EventTemplateObjectDependency.php](app/Model/EventTemplateObjectDependency.php)
- [app/Model/Galaxy.php](app/Model/Galaxy.php)
- [app/Model/GalaxyCluster.php](app/Model/GalaxyCluster.php)
- [app/Model/GalaxyClusterRelation.php](app/Model/GalaxyClusterRelation.php)
- [app/Model/GalaxyClusterRelationTag.php](app/Model/GalaxyClusterRelationTag.php)
- [app/Model/MispObject.php](app/Model/MispObject.php)
- [app/Model/ObjectTemplate.php](app/Model/ObjectTemplate.php)
- [app/Model/ObjectTemplateElement.php](app/Model/ObjectTemplateElement.php)
- [app/View/Elements/GalaxyClusters/view_relation_tree.ctp](app/View/Elements/GalaxyClusters/view_relation_tree.ctp)
- [app/View/Elements/Objects/object_add_attributes.ctp](app/View/Elements/Objects/object_add_attributes.ctp)
- [app/View/Elements/Objects/object_similarities.ctp](app/View/Elements/Objects/object_similarities.ctp)
- [app/View/Elements/Objects/object_value_field.ctp](app/View/Elements/Objects/object_value_field.ctp)
- [app/View/Elements/Workflows/execute_module.ctp](app/View/Elements/Workflows/execute_module.ctp)
- [app/View/Elements/eventTemplates/builder/properties_object_field.ctp](app/View/Elements/eventTemplates/builder/properties_object_field.ctp)
- [app/View/Elements/eventTemplates/builder/shell.ctp](app/View/Elements/eventTemplates/builder/shell.ctp)
- [app/View/Elements/eventTemplates/userForm/attribute_field.ctp](app/View/Elements/eventTemplates/userForm/attribute_field.ctp)
- [app/View/Elements/eventTemplates/userForm/galaxy_field.ctp](app/View/Elements/eventTemplates/userForm/galaxy_field.ctp)
- [app/View/Elements/eventTemplates/userForm/object_field.ctp](app/View/Elements/eventTemplates/userForm/object_field.ctp)
- [app/View/Elements/eventTemplates/userForm/section.ctp](app/View/Elements/eventTemplates/userForm/section.ctp)
- [app/View/Elements/eventTemplates/userForm/shell.ctp](app/View/Elements/eventTemplates/userForm/shell.ctp)
- [app/View/Elements/eventTemplates/userForm/tag_field.ctp](app/View/Elements/eventTemplates/userForm/tag_field.ctp)
- [app/View/Elements/eventTemplates/userForm/text_block.ctp](app/View/Elements/eventTemplates/userForm/text_block.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp](app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp](app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp)
- [app/View/EventTemplates/preview.ctp](app/View/EventTemplates/preview.ctp)
- [app/View/EventTemplates/user_form.ctp](app/View/EventTemplates/user_form.ctp)
- [app/View/Events/get_event_info_by_id.ctp](app/View/Events/get_event_info_by_id.ctp)
- [app/View/Events/resolved_misp_format.ctp](app/View/Events/resolved_misp_format.ctp)
- [app/View/Galaxies/index.ctp](app/View/Galaxies/index.ctp)
- [app/View/Galaxies/view.ctp](app/View/Galaxies/view.ctp)
- [app/View/GalaxyClusterRelations/add.ctp](app/View/GalaxyClusterRelations/add.ctp)
- [app/View/GalaxyClusterRelations/index.ctp](app/View/GalaxyClusterRelations/index.ctp)
- [app/View/GalaxyClusters/ajax/index.ctp](app/View/GalaxyClusters/ajax/index.ctp)
- [app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp](app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp)
- [app/View/GalaxyClusters/view.ctp](app/View/GalaxyClusters/view.ctp)
- [app/View/GalaxyClusters/view_relations.ctp](app/View/GalaxyClusters/view_relations.ctp)
- [app/View/ObjectTemplateElements/ajax/view_elements.ctp](app/View/ObjectTemplateElements/ajax/view_elements.ctp)
- [app/View/ObjectTemplates/index.ctp](app/View/ObjectTemplates/index.ctp)
- [app/View/ObjectTemplates/view.ctp](app/View/ObjectTemplates/view.ctp)
- [app/View/Objects/add.ctp](app/View/Objects/add.ctp)
- [app/View/Objects/create_from_freetext.ctp](app/View/Objects/create_from_freetext.ctp)
- [app/View/Objects/get_row.ctp](app/View/Objects/get_row.ctp)
- [app/View/Objects/group_attributes_into_object.ctp](app/View/Objects/group_attributes_into_object.ctp)
- [app/View/Objects/propose_objects_from_attributes.ctp](app/View/Objects/propose_objects_from_attributes.ctp)
- [app/View/Objects/revise_object.ctp](app/View/Objects/revise_object.ctp)
- [app/View/Themed/Overmind/Elements/eventTemplates/builder/shell.ctp](app/View/Themed/Overmind/Elements/eventTemplates/builder/shell.ctp)
- [app/View/Themed/Overmind/Elements/eventTemplates/userForm/shell.ctp](app/View/Themed/Overmind/Elements/eventTemplates/userForm/shell.ctp)
- [app/View/Themed/Overmind/EventTemplates/preview.ctp](app/View/Themed/Overmind/EventTemplates/preview.ctp)
- [app/View/Themed/Overmind/EventTemplates/user_form.ctp](app/View/Themed/Overmind/EventTemplates/user_form.ctp)
- [app/files/schemas/event-template-v1.schema.json](app/files/schemas/event-template-v1.schema.json)
- [app/webroot/js/event-templates/builder-overmind.js](app/webroot/js/event-templates/builder-overmind.js)
- [app/webroot/js/event-templates/builder.js](app/webroot/js/event-templates/builder.js)
- [app/webroot/js/event-templates/user_form.js](app/webroot/js/event-templates/user_form.js)
- [docs/dev/event-template-library-prd.md](docs/dev/event-template-library-prd.md)
- [docs/dev/event-template-library-progress.md](docs/dev/event-template-library-progress.md)
- [docs/dev/event-templating-prd.md](docs/dev/event-templating-prd.md)
- [docs/dev/event-templating-progress.md](docs/dev/event-templating-progress.md)
- [docs/event-template-library-admin.md](docs/event-template-library-admin.md)
- [docs/event-templates-creator-guide.md](docs/event-templates-creator-guide.md)
- [docs/event-templates-quickstart.md](docs/event-templates-quickstart.md)
- [tests/testlive_event_templates.py](tests/testlive_event_templates.py)

</details>



This page provides technical guidance for developers and administrators on creating custom Object Templates, Galaxy definitions, and Event Templates in MISP. Object Templates define structured data schemas for attributes, Galaxies provide taxonomies for threat intelligence classification, and Event Templates (v2) provide a blueprint system for rapid event creation.

## Overview of Extensibility Systems

MISP provides three primary mechanisms for extending its data model and user experience:

- **Object Templates**: Define reusable schemas for grouping related attributes (e.g., file objects, network connection objects) [app/Model/ObjectTemplate.php:8-34]().
- **Galaxies**: Provide hierarchical threat intelligence taxonomies with clusters representing specific entities (e.g., threat actors, malware families) [app/Model/Galaxy.php:8-36]().
- **Event Templates (v2)**: A JSON-based library system for creating blueprints that analysts use to populate events via a structured form [app/Model/EventTemplate.php:1-30]().

```mermaid
graph TB
    subgraph "Object Template System"
        OT[ObjectTemplate]
        OTE[ObjectTemplateElement]
        MO[MispObject]
        MA[MispAttribute]
        
        OT -->|"defines schema for"| MO
        OT -->|"contains"| OTE
        MO -->|"contains"| MA
        OTE -->|"specifies requirements for"| MA
    end
    
    subgraph "Galaxy System"
        G[Galaxy]
        GC[GalaxyCluster]
        GE[GalaxyElement]
        GCR[GalaxyClusterRelation]
        
        G -->|"contains"| GC
        GC -->|"has metadata"| GE
        GC -->|"relates to"| GCR
    end

    subgraph "Event Template System (v2)"
        ET[EventTemplate]
        ETD[EventTemplateInstantiator]
        E[Event]
        
        ET -->|"blueprint for"| ETD
        ETD -->|"populates"| E
    end
```
**Sources:** [app/Model/ObjectTemplate.php:8-34](), [app/Model/Galaxy.php:8-36](), [app/Model/EventTemplate.php:1-30](), [app/Lib/Tools/EventTemplateInstantiator.php:1-20]()

## Object Template Structure

Object Templates are defined as JSON files stored in the `app/files/misp-objects/objects/<template-name>/` directory. The core of the definition is the `definition.json` file.

### Template Definition Schema

| Field | Type | Description |
|-------|------|-------------|
| `uuid` | string | RFC 4122 UUID [app/Model/ObjectTemplate.php:231-234]() |
| `name` | string | Lowercase, hyphen-separated name [app/Model/ObjectTemplate.php:228-230]() |
| `meta-category` | string | High-level category (e.g., "file", "network") [app/Model/ObjectTemplate.php:235-237]() |
| `version` | integer | Incremental version number [app/Model/ObjectTemplate.php:241-243]() |
| `attributes` | object | Map of attribute names to their definitions [app/Model/ObjectTemplate.php:247-249]() |

**Sources:** [app/Model/ObjectTemplate.php:223-334]()

### Attribute Definition (Elements)

Each entry in the `attributes` object defines an `ObjectTemplateElement`.

- `misp-attribute`: The underlying MISP attribute type (e.g., `md5`, `ip-dst`) [app/Model/ObjectTemplateElement.php:10-20]().
- `multiple`: Boolean indicating if the object can contain multiple instances of this attribute [app/Controller/ObjectsController.php:106-112]().
- `ui-priority`: Integer used to order fields in the UI [app/View/Objects/revise_object.ctp:70-80]().

**Sources:** [app/Model/ObjectTemplateElement.php:1-41](), [app/Controller/ObjectsController.php:106-112]()

## Galaxy and Cluster Structure

Galaxies are divided into two parts: the **Galaxy definition** (the taxonomy header) and **Galaxy Clusters** (the actual values).

### Galaxy Definition
Stored in `app/files/misp-galaxy/galaxies/<name>.json`. It defines the `namespace`, `type`, and `kill_chain_order` [app/Model/Galaxy.php:50-56]().

### Galaxy Cluster
Stored in `app/files/misp-galaxy/clusters/<type>.json`. Clusters contain a `values` array of objects.

```mermaid
graph LR
    GC[GalaxyCluster] --> GE[GalaxyElement]
    GC --> GCR[GalaxyClusterRelation]
    
    GE -->|"key/value metadata"| Meta["meta-category/synonyms/refs"]
    GCR -->|"referenced_galaxy_cluster_uuid"| Target[Target Cluster]
```

**Cluster Metadata (`GalaxyElement`):**
Clusters store metadata in the `GalaxyElement` model. These are key-value pairs like `synonyms`, `refs`, or `country` [app/Model/GalaxyElement.php:1-20]().

**Relationships (`GalaxyClusterRelation`):**
Clusters can link to each other. The relationship includes a `distribution` level and can be scoped to a `sharing_group_id` [app/Model/GalaxyClusterRelation.php:42-62]().

**Sources:** [app/Model/Galaxy.php:147-179](), [app/Model/GalaxyCluster.php:12-97](), [app/Model/GalaxyElement.php:1-20](), [app/Model/GalaxyClusterRelation.php:42-62]()

## Event Templates (v2)

The Event Template system allows administrators to define complex blueprints for events. Unlike legacy templates, v2 templates are stored in the database and validated against a JSON schema [app/files/schemas/event-template-v1.schema.json:1-50]().

### Data Model and Instantiation

The `EventTemplate` model stores the JSON `definition`. When a user populates a template, the `EventTemplateInstantiator` class processes the input and creates the `Event`, `MispObject`, and `MispAttribute` records [app/Lib/Tools/EventTemplateInstantiator.php:1-50]().

```mermaid
sequenceDiagram
    participant User
    participant UI as user_form.js
    participant Controller as EventTemplatesController
    participant Tool as EventTemplateInstantiator
    participant DB as Database

    User->>UI: Fill out Template Form
    UI->>Controller: POST template data
    Controller->>Tool: instantiate(template_id, data)
    Tool->>Tool: Validate JSON against Schema
    Tool->>DB: Create Event
    Tool->>DB: Create Objects & Attributes
    Tool-->>Controller: Event UUID
    Controller-->>User: Redirect to Event
```

**Sources:** [app/Model/EventTemplate.php:1-40](), [app/Lib/Tools/EventTemplateInstantiator.php:1-100](), [app/webroot/js/event-templates/user_form.js:1-50]()

## Implementation Details: Saving and Updating

### Object Template Update Lifecycle
The `ObjectTemplate::update()` function iterates through the `app/files/misp-objects` directory, reads `definition.json` files, and syncs them to the database [app/Model/ObjectTemplate.php:54-179]().

### Galaxy Update Lifecycle
The `Galaxy::update()` function performs a similar task for galaxies and clusters, updating the `galaxies` and `galaxy_clusters` tables [app/Model/Galaxy.php:333-364]().

### Galaxy Cluster Forking
MISP allows forking clusters via the `extended_from` mechanism. A forked cluster tracks the `extends_uuid` and `extends_version` of its parent [app/View/GalaxyClusters/view.ctp:7-24]().

**Sources:** [app/Model/ObjectTemplate.php:54-179](), [app/Model/Galaxy.php:333-364](), [app/View/GalaxyClusters/view.ctp:7-24]()

## Access Control and Distribution

Both Objects and Galaxy Clusters follow MISP's standard distribution model:

| Level | Value | Description |
|-------|-------|-------------|
| Your Organisation | 0 | Local only [app/Model/GalaxyCluster.php:49]() |
| This Community | 1 | Shared with local community [app/Model/GalaxyCluster.php:49]() |
| Connected Communities | 2 | Shared with direct peers [app/Model/GalaxyCluster.php:49]() |
| All Communities | 3 | Public sharing [app/Model/GalaxyCluster.php:49]() |
| Sharing Group | 4 | Fine-grained ACL [app/Model/GalaxyCluster.php:49]() |

For Galaxy Clusters, the `GalaxyCluster::buildConditions()` function ensures that users only see clusters they are authorized to access based on their `org_id` and the cluster's `distribution` [app/Model/GalaxyCluster.php:1348-1422]().

**Sources:** [app/Model/GalaxyCluster.php:47-51](), [app/Model/GalaxyCluster.php:1348-1422](), [app/Model/MispObject.php:65]()

---

# Page: Developing Custom Workflows and Modules

# Developing Custom Workflows and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Command/WorkflowShell.php](app/Console/Command/WorkflowShell.php)
- [app/Controller/ModulesController.php](app/Controller/ModulesController.php)
- [app/Controller/WorkflowsController.php](app/Controller/WorkflowsController.php)
- [app/Lib/Tools/WorkflowFormatConverterTool.php](app/Lib/Tools/WorkflowFormatConverterTool.php)
- [app/Lib/Tools/WorkflowGraphTool.php](app/Lib/Tools/WorkflowGraphTool.php)
- [app/Lib/WorkflowModules/action/Module_blueprint_action_module.php](app/Lib/WorkflowModules/action/Module_blueprint_action_module.php)
- [app/Model/AttachmentScan.php](app/Model/AttachmentScan.php)
- [app/Model/Module.php](app/Model/Module.php)
- [app/Model/Workflow.php](app/Model/Workflow.php)
- [app/Model/WorkflowModules/Module_misp_module.php](app/Model/WorkflowModules/Module_misp_module.php)
- [app/Model/WorkflowModules/WorkflowBaseModule.php](app/Model/WorkflowModules/WorkflowBaseModule.php)
- [app/Model/WorkflowModules/action/Module_assign_country_from_enrichment.php](app/Model/WorkflowModules/action/Module_assign_country_from_enrichment.php)
- [app/Model/WorkflowModules/action/Module_attach_enrichment.php](app/Model/WorkflowModules/action/Module_attach_enrichment.php)
- [app/Model/WorkflowModules/action/Module_attach_warninglist.php](app/Model/WorkflowModules/action/Module_attach_warninglist.php)
- [app/Model/WorkflowModules/action/Module_attribute_edition_operation.php](app/Model/WorkflowModules/action/Module_attribute_edition_operation.php)
- [app/Model/WorkflowModules/action/Module_attribute_ids_flag_operation.php](app/Model/WorkflowModules/action/Module_attribute_ids_flag_operation.php)
- [app/Model/WorkflowModules/action/Module_enrich_event.php](app/Model/WorkflowModules/action/Module_enrich_event.php)
- [app/Model/WorkflowModules/action/Module_ms_teams_webhook.php](app/Model/WorkflowModules/action/Module_ms_teams_webhook.php)
- [app/Model/WorkflowModules/action/Module_notify_user_toast.php](app/Model/WorkflowModules/action/Module_notify_user_toast.php)
- [app/Model/WorkflowModules/action/Module_push_zmq.php](app/Model/WorkflowModules/action/Module_push_zmq.php)
- [app/Model/WorkflowModules/action/Module_send_log_mail.php](app/Model/WorkflowModules/action/Module_send_log_mail.php)
- [app/Model/WorkflowModules/action/Module_send_mail.php](app/Model/WorkflowModules/action/Module_send_mail.php)
- [app/Model/WorkflowModules/action/Module_splunk_hec_export.php](app/Model/WorkflowModules/action/Module_splunk_hec_export.php)
- [app/Model/WorkflowModules/action/Module_stop_execution.php](app/Model/WorkflowModules/action/Module_stop_execution.php)
- [app/Model/WorkflowModules/action/Module_tag_operation.php](app/Model/WorkflowModules/action/Module_tag_operation.php)
- [app/Model/WorkflowModules/action/Module_webhook.php](app/Model/WorkflowModules/action/Module_webhook.php)
- [app/Model/WorkflowModules/logic/Module_concurrent_task.php](app/Model/WorkflowModules/logic/Module_concurrent_task.php)
- [app/Model/WorkflowModules/logic/Module_distribution_if.php](app/Model/WorkflowModules/logic/Module_distribution_if.php)
- [app/Model/WorkflowModules/logic/Module_filter_tag.php](app/Model/WorkflowModules/logic/Module_filter_tag.php)
- [app/Model/WorkflowModules/logic/Module_generic_filter_data.php](app/Model/WorkflowModules/logic/Module_generic_filter_data.php)
- [app/Model/WorkflowModules/logic/Module_generic_filter_reset.php](app/Model/WorkflowModules/logic/Module_generic_filter_reset.php)
- [app/Model/WorkflowModules/logic/Module_generic_if.php](app/Model/WorkflowModules/logic/Module_generic_if.php)
- [app/Model/WorkflowModules/logic/Module_organisation_if.php](app/Model/WorkflowModules/logic/Module_organisation_if.php)
- [app/Model/WorkflowModules/logic/Module_published_if.php](app/Model/WorkflowModules/logic/Module_published_if.php)
- [app/Model/WorkflowModules/logic/Module_tag_if.php](app/Model/WorkflowModules/logic/Module_tag_if.php)
- [app/Model/WorkflowModules/trigger/Module_attribute_after_save.php](app/Model/WorkflowModules/trigger/Module_attribute_after_save.php)
- [app/Model/WorkflowModules/trigger/Module_enrichment_before_query.php](app/Model/WorkflowModules/trigger/Module_enrichment_before_query.php)
- [app/Model/WorkflowModules/trigger/Module_event_publish.php](app/Model/WorkflowModules/trigger/Module_event_publish.php)
- [app/Model/WorkflowModules/trigger/Module_object_after_save.php](app/Model/WorkflowModules/trigger/Module_object_after_save.php)
- [app/Model/WorkflowModules/trigger/Module_user_after_save.php](app/Model/WorkflowModules/trigger/Module_user_after_save.php)
- [app/Model/WorkflowModules/trigger/Module_user_before_save.php](app/Model/WorkflowModules/trigger/Module_user_before_save.php)
- [app/View/Elements/Workflows/sidebar-block.ctp](app/View/Elements/Workflows/sidebar-block.ctp)
- [app/View/Workflows/add.ctp](app/View/Workflows/add.ctp)
- [app/View/Workflows/editor.ctp](app/View/Workflows/editor.ctp)
- [app/View/Workflows/index.ctp](app/View/Workflows/index.ctp)
- [app/View/Workflows/module_index.ctp](app/View/Workflows/module_index.ctp)
- [app/View/Workflows/module_view.ctp](app/View/Workflows/module_view.ctp)
- [app/View/Workflows/triggers.ctp](app/View/Workflows/triggers.ctp)
- [app/View/Workflows/view.ctp](app/View/Workflows/view.ctp)
- [app/webroot/css/workflows-editor.css](app/webroot/css/workflows-editor.css)
- [app/webroot/img/MS_Teams.png](app/webroot/img/MS_Teams.png)
- [app/webroot/img/Splunk.png](app/webroot/img/Splunk.png)
- [app/webroot/js/drawflow.js](app/webroot/js/drawflow.js)
- [app/webroot/js/workflows-editor/workflows-editor.js](app/webroot/js/workflows-editor/workflows-editor.js)

</details>



This document explains how to create custom workflow modules for extending the MISP Workflow system. It covers the architecture of workflows, the types of modules available, and the process of creating and configuring custom workflow modules.

## 1. Workflow System Architecture

The MISP workflow system is a graph-based automation system that uses nodes (modules) connected together to create automated workflows. Each workflow starts with a trigger and executes a sequence of actions based on the defined connections and logic.

### 1.1 Code to System Entity Mapping

The following diagram bridges the natural language concepts of the workflow system with the specific classes and file structures used in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        TriggerEntity["Workflow Trigger"]
        LogicEntity["Decision Logic"]
        ActionEntity["Task Execution"]
        GraphEntity["Workflow Graph"]
    end

    subgraph "Code Entity Space"
        WorkflowClass["Workflow.php (Model)"]
        BaseModule["WorkflowBaseModule.php"]
        RoamingData["WorkflowRoamingData (Lib)"]
        GraphTool["WorkflowGraphTool.php (Lib)"]
        
        subgraph "Module Types"
            TriggerMod["Module_attribute_after_save.php"]
            LogicMod["Module_generic_if.php"]
            ActionMod["Module_webhook.php"]
        end
    end

    TriggerEntity --- TriggerMod
    LogicEntity --- LogicMod
    ActionEntity --- ActionMod
    GraphEntity --- WorkflowClass
    
    WorkflowClass --> GraphTool
    TriggerMod -- "Inherits" --> BaseModule
    LogicMod -- "Inherits" --> BaseModule
    ActionMod -- "Inherits" --> BaseModule
    BaseModule -- "Processes" --> RoamingData
```
Sources: [app/Model/Workflow.php:12-13](), [app/Model/WorkflowModules/WorkflowBaseModule.php:2-3](), [app/Lib/Tools/WorkflowGraphTool.php:114-118]()

### 1.2 Workflow Components

A workflow consists of the following components:

1.  **Trigger Modules**: Entry points that initiate workflows when specific events occur (e.g., event publishing, attribute creation).
2.  **Action Modules**: Perform specific operations like sending notifications, enriching events, or interacting with external systems.
3.  **Logic Modules**: Control the flow of execution based on conditions (e.g., IF statements, filters).
4.  **Connections**: Define the execution path between modules.

```mermaid
classDiagram
    class Workflow {
        +id: int
        +uuid: string
        +data: array
        +trigger_id: string
        +debug_enabled: boolean
        +beforeValidate()
        +afterFind()
        +addWorkflow()
    }
    
    class WorkflowBaseModule {
        +id: string
        +name: string
        +blocking: boolean
        +inputs: int
        +outputs: int
        +params: array
        +exec(node, roamingData, errors)
        +getParamsWithValues()
    }
    
    class WorkflowGraphTool {
        +isCyclic()
        +hasMultipleOutputConnection()
    }
    
    Workflow "1" --> "1" WorkflowGraphTool : uses
    Workflow "1" --> "*" WorkflowBaseModule : executes
```
Sources: [app/Model/Workflow.php:12-88](), [app/Model/WorkflowModules/WorkflowBaseModule.php:2-24](), [app/Lib/Tools/WorkflowGraphTool.php:64-99]()

## 2. Types of Workflow Modules

MISP provides three types of base modules that you can extend. These are located in `app/Model/WorkflowModules/` and `app/Lib/WorkflowModules/`.

| Type | Base Class / Directory | Role |
| :--- | :--- | :--- |
| **Trigger** | `app/Model/WorkflowModules/trigger/` | Initiates the workflow. Passes initial data context. |
| **Logic** | `app/Model/WorkflowModules/logic/` | Branches execution (e.g., `if`, `concurrent-task`). |
| **Action** | `app/Model/WorkflowModules/action/` | Performs side effects (e.g., `webhook`, `push-zmq`). |

### 2.1 Core Module Properties

All modules inherit properties from `WorkflowBaseModule`:

| Property | Description |
| :--- | :--- |
| `is_misp_module` | Boolean indicating if it's a bridge to a `misp-modules` service. |
| `blocking` | If true, failures can halt the entire MISP operation calling the trigger. |
| `expect_misp_core_format` | Defines if the input data must strictly follow MISP JSON schema. |
| `support_filters` | Enables the built-in filter UI for the module in the editor. |

Sources: [app/Model/WorkflowModules/WorkflowBaseModule.php:4-24](), [app/webroot/js/workflows-editor/workflows-editor.js:14-21]()

## 3. Creating Custom Workflow Modules

### 3.1 Directory Structure

MISP looks for modules in two primary locations:
1.  **Core Modules**: `app/Model/WorkflowModules/` [app/Model/Workflow.php:77]()
2.  **Custom Modules**: `app/Lib/WorkflowModules/` [app/Model/Workflow.php:78]()

Developers should place custom logic in `app/Lib/WorkflowModules/[type]/` to ensure they are not overwritten during core updates.

### 3.2 Implementation: Module_webhook Example

The `Module_webhook` class illustrates how to define parameters and handle execution.

```mermaid
sequenceDiagram
    participant W as WorkflowModel
    participant M as Module_webhook
    participant S as SyncTool
    
    W->>M: exec(node, roamingData, errors)
    M->>M: getParamsWithValues()
    Note over M: Renders Jinja templates in URL/Headers
    M->>S: setupHttpSocket(serverConfig)
    S-->>M: HttpSocket
    M->>M: doRequest(url, payload)
    M-->>W: return bool (Success/Fail)
```
Sources: [app/Model/WorkflowModules/action/Module_webhook.php:102-162](), [app/Model/WorkflowModules/action/Module_webhook.php:179-180]()

## 4. Module Registration and the Module Bridge

### 4.1 The Module_misp_module Bridge
MISP can wrap external `misp-modules` (Python-based) as workflow actions using `Module_misp_module.php`. This allows developers to write complex logic in Python and expose it to the workflow editor.

### 4.2 Parameter Types
Modules define their UI in the editor via the `$params` array in the constructor. Supported types include:
*   `input`: Standard text.
*   `select`: Dropdown menu.
*   `textarea`: Large text block.
*   `boolean`: Checkbox.

Sources: [app/Model/WorkflowModules/action/Module_webhook.php:25-80](), [app/Model/Module.php:28-51]()

## 5. Data Flow and Transformation

### 5.1 WorkflowRoamingData
The `roamingData` object carries the state through the graph. Modules can extract specific fields using `Hash` paths.

### 5.2 Jinja2 Support
Parameters can be dynamic. If `jinja_supported` is set to `true`, the `render_jinja_template` function is called, which proxies the request to the `misp-modules` Jinja service.

```php
// Example from WorkflowBaseModule.php
protected function render_jinja_template($template, array $data): string
{
    $mispModule = ClassRegistry::init('Module');
    $postData = [
        'module' => 'jinja_template_rendering',
        'text' => JsonTool::encode(['template' => $template, 'data' => $data])
    ];
    $result = $mispModule->queryModuleServer($postData, false, 'Enrichment', false, [], true);
    return $result['results'][0]['values'][0];
}
```
Sources: [app/Model/WorkflowModules/WorkflowBaseModule.php:129-145](), [app/Model/WorkflowModules/WorkflowBaseModule.php:60-70]()

## 6. Graph Validation and Conversion

Before a custom workflow can be saved, it is validated by the `Workflow` model and `WorkflowGraphTool`.

*   **Acyclic Check**: `hasAcyclicGraph` ensures no infinite loops. [app/Model/Workflow.php:47-50]()
*   **Trigger Check**: `hasOneTrigger` ensures exactly one entry point. [app/Model/Workflow.php:51-54]()
*   **Format Conversion**: The `WorkflowFormatConverterTool` handles transformations between the internal graph representation and export formats like Mermaid or DOT. [app/Controller/WorkflowsController.php:120-127]()

### 6.1 Logic Execution Flow
Logic modules like `concurrent-task` or `if` use the `GraphWalker` to determine which branch to follow.

```mermaid
flowchart LR
    StartNode["GraphWalker::cursor"] --> Eval["_evaluateOutputs"]
    Eval --> LogicExec["_executeModuleLogic"]
    LogicExec --> BranchA["output_1"]
    LogicExec --> BranchB["output_2"]
```
Sources: [app/Lib/Tools/WorkflowGraphTool.php:124-150](), [app/Lib/Tools/WorkflowGraphTool.php:158-178]()

## 7. UI Integration

Custom modules are rendered in the editor using `doT.js` templates defined in `workflows-editor.js`.

*   **Action Nodes**: Use `dotBlock_default`. [app/webroot/js/workflows-editor/workflows-editor.js:1-35]()
*   **Logic Nodes**: Use `dotBlock_if` or `dotBlock_concurrent`. [app/webroot/js/workflows-editor/workflows-editor.js:77-128]()
*   **CSS Styling**: Node visuals are controlled via `.canvas-workflow-block` in `workflows-editor.css`. [app/webroot/css/workflows-editor.css:274-281]()

Sources: [app/webroot/js/workflows-editor/workflows-editor.js:1-137](), [app/webroot/css/workflows-editor.css:274-330]()

---

# Page: Integration with External Tools

# Integration with External Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [INSTALL/misp-workers.service](INSTALL/misp-workers.service)
- [app/Console/worker/start.sh](app/Console/worker/start.sh)
- [app/Console/worker/start_dynamic.sh](app/Console/worker/start_dynamic.sh)
- [app/Lib/Dashboard/EventStreamWidget.php](app/Lib/Dashboard/EventStreamWidget.php)
- [app/Lib/Dashboard/MispStatusWidget.php](app/Lib/Dashboard/MispStatusWidget.php)
- [app/Lib/Dashboard/MispSystemResourceWidget.php](app/Lib/Dashboard/MispSystemResourceWidget.php)
- [app/Lib/Dashboard/RecentSightingsWidget.php](app/Lib/Dashboard/RecentSightingsWidget.php)
- [app/Lib/Dashboard/ThresholdSightingsWidget.php](app/Lib/Dashboard/ThresholdSightingsWidget.php)
- [app/Lib/Export/OpendataExport.php](app/Lib/Export/OpendataExport.php)
- [app/Lib/Tools/CurlClient.php](app/Lib/Tools/CurlClient.php)
- [app/Lib/Tools/PubSubTool.php](app/Lib/Tools/PubSubTool.php)
- [app/Lib/Tools/RandomTool.php](app/Lib/Tools/RandomTool.php)
- [app/Lib/Tools/SyncTool.php](app/Lib/Tools/SyncTool.php)
- [app/View/Elements/SharingGroups/tabs.ctp](app/View/Elements/SharingGroups/tabs.ctp)
- [app/View/Elements/healthElements/files.ctp](app/View/Elements/healthElements/files.ctp)
- [app/View/Elements/healthElements/overview.ctp](app/View/Elements/healthElements/overview.ctp)
- [app/View/Elements/healthElements/settings_row.ctp](app/View/Elements/healthElements/settings_row.ctp)
- [app/View/Elements/healthElements/settings_tab.ctp](app/View/Elements/healthElements/settings_tab.ctp)
- [app/View/Elements/healthElements/tabs.ctp](app/View/Elements/healthElements/tabs.ctp)
- [app/View/Elements/healthElements/workers.ctp](app/View/Elements/healthElements/workers.ctp)
- [app/View/Servers/ajax/server_settings_edit.ctp](app/View/Servers/ajax/server_settings_edit.ctp)
- [app/View/Servers/server_settings.ctp](app/View/Servers/server_settings.ctp)
- [app/composer.json](app/composer.json)
- [app/composer.phar](app/composer.phar)
- [app/files/scripts/generate_file_objects.py](app/files/scripts/generate_file_objects.py)
- [app/files/scripts/mispzmq/mispzmq.py](app/files/scripts/mispzmq/mispzmq.py)
- [app/files/scripts/mispzmq/mispzmqtest.py](app/files/scripts/mispzmq/mispzmqtest.py)
- [app/files/scripts/stixtest.py](app/files/scripts/stixtest.py)
- [tools/misp-backup/LICENSE](tools/misp-backup/LICENSE)
- [tools/misp-backup/README.md](tools/misp-backup/README.md)
- [tools/misp-backup/misp-backup.conf.sample](tools/misp-backup/misp-backup.conf.sample)
- [tools/misp-backup/misp-backup.sh](tools/misp-backup/misp-backup.sh)
- [tools/misp-backup/misp-restore.sh](tools/misp-backup/misp-restore.sh)
- [tools/misp-wipe/misp-wipe.conf.sample](tools/misp-wipe/misp-wipe.conf.sample)
- [tools/misp-wipe/misp-wipe.sh](tools/misp-wipe/misp-wipe.sh)
- [tools/misp-wipe/misp-wipe.sql](tools/misp-wipe/misp-wipe.sql)

</details>



This document describes MISP's capabilities for integrating with external systems and tools. It covers real-time event publishing via ZeroMQ and Kafka, the MISP Modules framework for enrichment and actions, and utility tools for system maintenance. These mechanisms enable MISP to function as a central intelligence hub within a security operations ecosystem.

---

## Overview of Integration Mechanisms

MISP provides several layers for external tool integration, ranging from low-level message queues to high-level microservices.

```mermaid
graph TB
    subgraph "MISP Core (CakePHP)"
        PubSubTool["PubSubTool<br/>app/Lib/Tools/PubSubTool.php"]
        SyncTool["SyncTool<br/>app/Lib/Tools/SyncTool.php"]
        EventModel["Event Model"]
    end
    
    subgraph "PubSub Subsystem"
        mispzmq["mispzmq.py<br/>Python Service"]
        ZMQSocket["ZMQ PUB Socket<br/>tcp://host:port"]
        RedisQueue["Redis 'command' & 'data' queues"]
    end
    
    subgraph "External Systems"
        SIEM["SIEM / SOC Platforms"]
        Cerebrate["Cerebrate<br/>Orchestration"]
        MISPModules["MISP Modules<br/>Enrichment/Export"]
    end
    
    EventModel -->|"publishEvent()"| PubSubTool
    PubSubTool -->|"rPush('data:misp_json', ...)"| RedisQueue
    RedisQueue -->|"blPop()"| mispzmq
    mispzmq -->|"socket.send()"| ZMQSocket
    ZMQSocket --> SIEM
    
    SyncTool -->|"setupHttpSocket()"| Cerebrate
    SyncTool -->|"createHttpSocket()"| MISPModules
```

**Integration Architecture Overview**

Sources: [app/Lib/Tools/PubSubTool.php:82-87](), [app/files/scripts/mispzmq/mispzmq.py:187-210](), [app/Lib/Tools/SyncTool.php:14-40]()

---

## ZeroMQ and Kafka Publishing

MISP uses a multi-stage architecture to publish data to message queues, ensuring that heavy publishing tasks do not block the main web application.

### The PubSubTool and mispzmq.py

The `PubSubTool` class acts as the PHP interface to the publishing subsystem. Instead of sending data directly to ZMQ, it pushes JSON-encoded payloads into Redis lists [app/Lib/Tools/PubSubTool.php:82-87]().

A standalone Python service, `mispzmq.py`, monitors these Redis lists and broadcasts the data over a ZMQ `PUB` socket [app/files/scripts/mispzmq/mispzmq.py:175-210]().

| Topic | Redis Key | Purpose |
| :--- | :--- | :--- |
| `misp_json` | `data:misp_json` | Full event publication |
| `misp_json_attribute` | `data:misp_json_attribute` | Individual attribute updates |
| `misp_json_sighting` | `data:misp_json_sighting` | New sightings [app/Lib/Tools/PubSubTool.php:134-140]() |
| `misp_json_workflow` | `data:misp_json_workflow` | Workflow execution data [app/Lib/Tools/PubSubTool.php:150-154]() |

### Service Management

The `PubSubTool` provides methods to manage the `mispzmq.py` service lifecycle:
- **Status Check**: Sends a `status` command via Redis and waits for a response [app/Lib/Tools/PubSubTool.php:56-66]().
- **Reload**: Triggers the Python service to reload its configuration file (`mispzmq_settings.json`) [app/Lib/Tools/PubSubTool.php:204-216]().
- **Kill**: Sends a `kill` command to shut down the service cleanly [app/Lib/Tools/PubSubTool.php:179-195]().

### Data Flow for ZMQ Publishing

```mermaid
graph LR
    subgraph "PHP Environment"
        App["MISP Application"]
        PSTool["PubSubTool.php"]
    end

    subgraph "Storage"
        Redis[("Redis Server")]
    end

    subgraph "Python Service"
        ZMQScript["mispzmq.py"]
        ZMQAuth["ThreadAuthenticator"]
    end

    App -->|"publishEvent()"| PSTool
    PSTool -->|"rPush('data:misp_json', json)"| Redis
    Redis -.->|"blPop('data:*')"| ZMQScript
    ZMQScript -->|"socket.send(topic + data)"| ZMQAuth
    ZMQAuth -->|"ZMQ_PUB"| Subscriber["External Subscriber"]
```

**ZMQ Publishing Data Flow**

Sources: [app/Lib/Tools/PubSubTool.php:16-23](), [app/files/scripts/mispzmq/mispzmq.py:102-122](), [app/files/scripts/mispzmq/mispzmq.py:158-163]()

---

## MISP Modules and Enrichment

MISP integrates with the `misp-modules` project to provide enrichment, import, and export capabilities. These are handled as external microservices.

### Dependency Verification

The `stixtest.py` script is used by the MISP diagnostic interface to verify the presence and versions of libraries required for advanced integrations, such as STIX 2.x and CybOX [app/files/scripts/stixtest.py:7-16]().

### Connection Management

The `SyncTool` is responsible for creating secure HTTP connections to external services, including MISP modules and remote MISP/Cerebrate instances. It handles:
- **TLS Configuration**: Setting minimum TLS versions and verifying peer certificates [app/Lib/Tools/SyncTool.php:63-83]().
- **Client Certificates**: Loading `.pem` files from `app/files/certs/` for mutual TLS authentication [app/Lib/Tools/SyncTool.php:108-125]().
- **Proxy Support**: Configuring HTTP proxies for outbound requests [app/Lib/Tools/SyncTool.php:96-100]().

Sources: [app/files/scripts/stixtest.py:18-25](), [app/Lib/Tools/SyncTool.php:52-62](), [app/Lib/Tools/SyncTool.php:132-154]()

---

## External Integration Utilities

MISP includes several scripts and tools to facilitate integration with system-level services and external management platforms.

### Cerebrate Integration
MISP supports integration with **Cerebrate**, an open-source orchestration tool. This integration typically involves using `SyncTool` to establish secure communication channels for synchronizing organization and user metadata.

### Background Workers and Monitoring
Integrations often rely on background processing. MISP monitors the health of these workers via the `BackgroundJobsTool`.

- **Supervisord**: If `SimpleBackgroundJobs` is enabled, MISP connects to the Supervisord API to monitor worker status [app/View/Elements/healthElements/workers.ctp:9-13]().
- **Diagnostic UI**: The health interface (`/servers/serverSettings/workers`) displays the status of queues like `default`, `email`, `cache`, and `scheduler` [app/View/Elements/healthElements/workers.ctp:20-42]().

### Backup and Restore
The `misp-backup.sh` tool provides a standard way to export MISP configuration and data for external storage or migration [tools/misp-backup/misp-backup.sh:16-22]().
- **Scope**: Backs up GnuPG keys, custom images, the `app/files` directory, and the MySQL database [tools/misp-backup/misp-backup.sh:191-209]().
- **Restoration**: The companion `misp-restore.sh` script automates the recovery process from these archives.

### Instance Wiping
For testing and development integrations, `misp-wipe.sh` allows resetting an instance to a clean state while preserving essential configuration [tools/misp-wipe/misp-wipe.sh:11-15]().
- **Database Cleansing**: Removes all events, attributes, and non-default users/orgs [tools/misp-wipe/misp-wipe.sh:73-79]().
- **Cache Invalidation**: Deletes CakePHP model cache files [tools/misp-wipe/misp-wipe.sh:69-72]().
- **Module Refresh**: Triggers updates for taxonomies, warninglists, and object templates via the API [tools/misp-wipe/misp-wipe.sh:94-112]().

Sources: [app/View/Elements/healthElements/workers.ctp:61-68](), [tools/misp-backup/misp-backup.sh:146-148](), [tools/misp-wipe/misp-wipe.sh:88-92]()

---

# Page: Decaying Models and Indicator Scoring

# Decaying Models and Indicator Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/DecayingModelController.php](app/Controller/DecayingModelController.php)
- [app/Controller/DecayingModelMappingController.php](app/Controller/DecayingModelMappingController.php)
- [app/Model/DecayingModel.php](app/Model/DecayingModel.php)
- [app/Model/DecayingModelMapping.php](app/Model/DecayingModelMapping.php)
- [app/Model/DecayingModelsFormulas/Base.php](app/Model/DecayingModelsFormulas/Base.php)
- [app/Model/DecayingModelsFormulas/Polynomial.php](app/Model/DecayingModelsFormulas/Polynomial.php)
- [app/Model/DecayingModelsFormulas/PolynomialExtended.php](app/Model/DecayingModelsFormulas/PolynomialExtended.php)
- [app/View/DecayingModel/add.ctp](app/View/DecayingModel/add.ctp)
- [app/View/DecayingModel/decaying_tool.ctp](app/View/DecayingModel/decaying_tool.ctp)
- [app/View/DecayingModel/decaying_tool_basescore.ctp](app/View/DecayingModel/decaying_tool_basescore.ctp)
- [app/View/DecayingModel/decaying_tool_rest_search.ctp](app/View/DecayingModel/decaying_tool_rest_search.ctp)
- [app/View/DecayingModel/decaying_tool_simulation.ctp](app/View/DecayingModel/decaying_tool_simulation.ctp)
- [app/View/DecayingModel/index.ctp](app/View/DecayingModel/index.ctp)
- [app/View/DecayingModel/view.ctp](app/View/DecayingModel/view.ctp)
- [app/View/DecayingModelMapping/link_attribute_type_to_model.ctp](app/View/DecayingModelMapping/link_attribute_type_to_model.ctp)
- [app/View/Elements/DecayingModels/View/attribute_decay_score.ctp](app/View/Elements/DecayingModels/View/attribute_decay_score.ctp)
- [app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp](app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp)
- [app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp](app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp)
- [app/webroot/css/decayingTool.css](app/webroot/css/decayingTool.css)
- [app/webroot/img/MISP.png](app/webroot/img/MISP.png)
- [app/webroot/js/decayingModelSimulation.js](app/webroot/js/decayingModelSimulation.js)
- [app/webroot/js/decayingTool.js](app/webroot/js/decayingTool.js)
- [app/webroot/js/decayingToolBasescore.js](app/webroot/js/decayingToolBasescore.js)

</details>



The Decaying Model system in MISP provides a quantitative framework for scoring indicators of compromise (IoCs) and aging them over time. Instead of binary "active" or "expired" states, indicators receive a numerical score that decreases based on mathematical formulas, allowing analysts to prioritize threats and filter out stale intelligence.

## System Architecture

The system is built around three core components: the model definitions (parameters and formulas), the mapping of these models to specific attribute types, and the scoring engine that calculates current values based on time and sightings.

### Core Data Models

| Model | Description |
| :--- | :--- |
| `DecayingModel` | Stores the model definition, including parameters (lifetime, decay speed, threshold), formula type, and organization ownership. [app/Model/DecayingModel.php:7-8]() |
| `DecayingModelMapping` | Manages the association between `DecayingModel` instances and MISP attribute types (e.g., `ip-dst`, `domain`). [app/Model/DecayingModelMapping.php:4-5]() |
| `DecayingModelBase` | The abstract base class for all scoring formulas. [app/Model/DecayingModelsFormulas/Base.php:2-3]() |

### Natural Language to Code Entity Space

The following diagram bridges high-level scoring concepts to their implementation in the PHP and JavaScript codebase.

```mermaid
graph TD
    subgraph "Scoring Logic (PHP)"
        A["DecayingModelBase"] --> B["Polynomial Formula"]
        A --> C["PolynomialExtended Formula"]
        B --- D["computeCurrentScore()"]
        D --- E["computeBasescore()"]
    end

    subgraph "Data Storage (MySQL)"
        F[("decaying_models")] --- G["DecayingModel.php"]
        H[("decaying_model_mappings")] --- I["DecayingModelMapping.php"]
    end

    subgraph "Visualization (JS)"
        J["decayingTool.js"] --- K["D3.js Graph"]
        L["decayingModelSimulation.js"] --- M["Simulation Tool"]
    end

    G --> I
    G -.-> A
    M --> D
```
Sources: [app/Model/DecayingModel.php:7-17](), [app/Model/DecayingModelsFormulas/Base.php:2-3](), [app/webroot/js/decayingTool.js:13-30](), [app/webroot/js/decayingModelSimulation.js:13-33]()

## Scoring and Formulas

The system supports multiple mathematical formulas to define how an indicator's score behaves.

### Base Score Computation
The "Base Score" is the starting point of decay (usually 100). It is calculated in `computeBasescore` based on taxonomies and numerical values attached to the attribute. [app/Model/DecayingModelsFormulas/Base.php:102-130]()

1.  **Taxonomy Priority**: Attribute-level tags override Event-level tags for the same taxonomy base. [app/Model/DecayingModelsFormulas/Base.php:67-100]()
2.  **Numerical Weighting**: If a model has a `base_score_config`, it calculates a weighted average of the `numerical_value` of attached tags. [app/Model/DecayingModelsFormulas/Base.php:43-64]()
3.  **Default Value**: If no matching taxonomies are found, it reverts to `default_base_score`. [app/Model/DecayingModelsFormulas/Base.php:120-122]()

### Decay Calculation
The core decay logic is implemented in `computeCurrentScore`. [app/Model/DecayingModelsFormulas/Base.php:133-156]()

*   **Time Reference**: The system uses the timestamp of the last sighting. If no sighting exists, it falls back to `last_seen` or the attribute's `timestamp`. [app/Model/DecayingModelsFormulas/Base.php:139-147]()
*   **Formula Execution**: The chosen formula class (e.g., `Polynomial`) takes the time delta and parameters to return the current score.

### Polynomial Formula (Default)
The standard polynomial decay is implemented in both PHP and JavaScript for UI consistency.
The JavaScript implementation in `decayingTool.js` follows:
`score = base_score * (1 - (x / lifetime)^(1 / decay_speed))` [app/webroot/js/decayingTool.js:46-53]()

Sources: [app/Model/DecayingModelsFormulas/Base.php:41-156](), [app/webroot/js/decayingTool.js:46-53]()

## Integration with Sightings

Sightings act as "refresh" points for indicators. When a new sighting is recorded, the decay clock effectively resets or adjusts based on the model configuration.

*   **Sighting Dependency**: If a model has `REQUIRES_SIGHTINGS` set to true, the scoring engine fetches all sightings for that attribute before computation. [app/Model/DecayingModelsFormulas/Base.php:4-6]()
*   **Reset Logic**: In `computeCurrentScore`, the system checks if the attribute was modified after the last sighting; if so, the modification timestamp becomes the new reference point. [app/Model/DecayingModelsFormulas/Base.php:149-155]()

Sources: [app/Model/DecayingModelsFormulas/Base.php:4-158]()

## Fine-Tuning and Simulation

MISP provides a visual interface for administrators to design and test models.

### Decaying Tool
The `decayingTool.js` library uses **D3.js** to render interactive graphs. Analysts can drag points on the graph to automatically calculate the required `decay_speed` or `lifetime` parameters. [app/webroot/js/decayingTool.js:143-160]()

### Simulation Engine
The simulation tool (`decaying_tool_simulation.ctp`) allows testing a model against real data using `RestSearch`. [app/View/DecayingModel/decaying_tool_simulation.ctp:31-46]()

```mermaid
sequenceDiagram
    participant U as User (UI)
    participant C as DecayingModelController
    participant M as DecayingModel (PHP)
    participant F as Formula Class
    participant D as D3.js (Browser)

    U->>C: Request Simulation (Attribute ID)
    C->>M: fetchModel()
    M->>F: computeCurrentScore()
    F-->>M: Calculated Score & CSV Data
    M-->>C: Data Payload
    C-->>U: JSON Response
    U->>D: update(data)
    D-->>U: Render Decay Curve
```
Sources: [app/Controller/DecayingModelController.php:85-98](), [app/webroot/js/decayingModelSimulation.js:153-162](), [app/View/DecayingModel/decaying_tool_simulation.ctp:48-58]()

## Implementation Details

### Model Persistence
Models are stored in the `decaying_models` table. The `parameters`, `attribute_types`, and `ref` fields are stored as JSON strings and automatically decoded by `afterFind`. [app/Model/DecayingModel.php:28-55]()

### Default Models
MISP includes a set of pre-defined models located in `app/files/misp-decaying-models/models/`. These can be imported or updated via the `DecayingModelController::update` action. [app/Model/DecayingModel.php:151-162](), [app/Controller/DecayingModelController.php:16-30]()

### Mapping Logic
`DecayingModelMapping` handles the many-to-many relationship between models and attribute types. The `getAssociatedModels` function is critical for performance, utilizing an internal `modelCache` to avoid redundant database queries during bulk attribute scoring. [app/Model/DecayingModelMapping.php:80-122]()

Sources: [app/Model/DecayingModel.php:28-55](), [app/Model/DecayingModelMapping.php:80-122](), [app/Controller/DecayingModelController.php:16-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Controller/AnalystDataController.php](app/Controller/AnalystDataController.php)
- [app/Controller/AppController.php](app/Controller/AppController.php)
- [app/Controller/AttributesController.php](app/Controller/AttributesController.php)
- [app/Controller/Component/ACLComponent.php](app/Controller/Component/ACLComponent.php)
- [app/Controller/CorrelationExclusionsController.php](app/Controller/CorrelationExclusionsController.php)
- [app/Controller/CorrelationsController.php](app/Controller/CorrelationsController.php)
- [app/Controller/DecayingModelController.php](app/Controller/DecayingModelController.php)
- [app/Controller/DecayingModelMappingController.php](app/Controller/DecayingModelMappingController.php)
- [app/Controller/EventsController.php](app/Controller/EventsController.php)
- [app/Controller/GalaxiesController.php](app/Controller/GalaxiesController.php)
- [app/Controller/GalaxyClusterRelationsController.php](app/Controller/GalaxyClusterRelationsController.php)
- [app/Controller/GalaxyClustersController.php](app/Controller/GalaxyClustersController.php)
- [app/Controller/ObjectTemplatesController.php](app/Controller/ObjectTemplatesController.php)
- [app/Controller/ObjectsController.php](app/Controller/ObjectsController.php)
- [app/Controller/ServersController.php](app/Controller/ServersController.php)
- [app/Controller/UsersController.php](app/Controller/UsersController.php)
- [app/Lib/Export/Stix1Export.php](app/Lib/Export/Stix1Export.php)
- [app/Lib/Export/Stix2Export.php](app/Lib/Export/Stix2Export.php)
- [app/Lib/Export/StixExport.php](app/Lib/Export/StixExport.php)
- [app/Lib/Tools/HttpSocketExtended.php](app/Lib/Tools/HttpSocketExtended.php)
- [app/Lib/Tools/LanguageRFC5646Tool.php](app/Lib/Tools/LanguageRFC5646Tool.php)
- [app/Lib/Tools/ServerSyncTool.php](app/Lib/Tools/ServerSyncTool.php)
- [app/Model/AnalystData.php](app/Model/AnalystData.php)
- [app/Model/Behavior/AnalystDataBehavior.php](app/Model/Behavior/AnalystDataBehavior.php)
- [app/Model/Behavior/AnalystDataParentBehavior.php](app/Model/Behavior/AnalystDataParentBehavior.php)
- [app/Model/Behavior/DefaultCorrelationBehavior.php](app/Model/Behavior/DefaultCorrelationBehavior.php)
- [app/Model/Behavior/NoAclCorrelationBehavior.php](app/Model/Behavior/NoAclCorrelationBehavior.php)
- [app/Model/Behavior/OnDemandCorrelationBehavior.php](app/Model/Behavior/OnDemandCorrelationBehavior.php)
- [app/Model/Correlation.php](app/Model/Correlation.php)
- [app/Model/CorrelationExclusion.php](app/Model/CorrelationExclusion.php)
- [app/Model/CorrelationRule.php](app/Model/CorrelationRule.php)
- [app/Model/CorrelationValue.php](app/Model/CorrelationValue.php)
- [app/Model/DecayingModel.php](app/Model/DecayingModel.php)
- [app/Model/DecayingModelMapping.php](app/Model/DecayingModelMapping.php)
- [app/Model/DecayingModelsFormulas/Base.php](app/Model/DecayingModelsFormulas/Base.php)
- [app/Model/DecayingModelsFormulas/Polynomial.php](app/Model/DecayingModelsFormulas/Polynomial.php)
- [app/Model/DecayingModelsFormulas/PolynomialExtended.php](app/Model/DecayingModelsFormulas/PolynomialExtended.php)
- [app/Model/Event.php](app/Model/Event.php)
- [app/Model/Galaxy.php](app/Model/Galaxy.php)
- [app/Model/GalaxyCluster.php](app/Model/GalaxyCluster.php)
- [app/Model/GalaxyClusterRelation.php](app/Model/GalaxyClusterRelation.php)
- [app/Model/GalaxyClusterRelationTag.php](app/Model/GalaxyClusterRelationTag.php)
- [app/Model/MispObject.php](app/Model/MispObject.php)
- [app/Model/Note.php](app/Model/Note.php)
- [app/Model/ObjectTemplate.php](app/Model/ObjectTemplate.php)
- [app/Model/ObjectTemplateElement.php](app/Model/ObjectTemplateElement.php)
- [app/Model/Opinion.php](app/Model/Opinion.php)
- [app/Model/OverCorrelatingValue.php](app/Model/OverCorrelatingValue.php)
- [app/Model/Relationship.php](app/Model/Relationship.php)
- [app/Model/Server.php](app/Model/Server.php)
- [app/Model/TaxonomyEntry.php](app/Model/TaxonomyEntry.php)
- [app/Model/TaxonomyPredicate.php](app/Model/TaxonomyPredicate.php)
- [app/Model/User.php](app/Model/User.php)
- [app/View/AnalystData/add.ctp](app/View/AnalystData/add.ctp)
- [app/View/AnalystData/index.ctp](app/View/AnalystData/index.ctp)
- [app/View/AnalystData/view.ctp](app/View/AnalystData/view.ctp)
- [app/View/Attributes/index.ctp](app/View/Attributes/index.ctp)
- [app/View/Attributes/search.ctp](app/View/Attributes/search.ctp)
- [app/View/CorrelationExclusions/index.ctp](app/View/CorrelationExclusions/index.ctp)
- [app/View/CorrelationRules/index.ctp](app/View/CorrelationRules/index.ctp)
- [app/View/Correlations/over_correlations.ctp](app/View/Correlations/over_correlations.ctp)
- [app/View/Correlations/top.ctp](app/View/Correlations/top.ctp)
- [app/View/DecayingModel/add.ctp](app/View/DecayingModel/add.ctp)
- [app/View/DecayingModel/decaying_tool.ctp](app/View/DecayingModel/decaying_tool.ctp)
- [app/View/DecayingModel/decaying_tool_basescore.ctp](app/View/DecayingModel/decaying_tool_basescore.ctp)
- [app/View/DecayingModel/decaying_tool_rest_search.ctp](app/View/DecayingModel/decaying_tool_rest_search.ctp)
- [app/View/DecayingModel/decaying_tool_simulation.ctp](app/View/DecayingModel/decaying_tool_simulation.ctp)
- [app/View/DecayingModel/index.ctp](app/View/DecayingModel/index.ctp)
- [app/View/DecayingModel/view.ctp](app/View/DecayingModel/view.ctp)
- [app/View/DecayingModelMapping/link_attribute_type_to_model.ctp](app/View/DecayingModelMapping/link_attribute_type_to_model.ctp)
- [app/View/Elements/DecayingModels/View/attribute_decay_score.ctp](app/View/Elements/DecayingModels/View/attribute_decay_score.ctp)
- [app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp](app/View/Elements/DecayingModels/View/basescore_computation_steps.ctp)
- [app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp](app/View/Elements/DecayingModels/View/row_attribute_simulation.ctp)
- [app/View/Elements/GalaxyClusters/view_relation_tree.ctp](app/View/Elements/GalaxyClusters/view_relation_tree.ctp)
- [app/View/Elements/Objects/object_add_attributes.ctp](app/View/Elements/Objects/object_add_attributes.ctp)
- [app/View/Elements/Objects/object_similarities.ctp](app/View/Elements/Objects/object_similarities.ctp)
- [app/View/Elements/Objects/object_value_field.ctp](app/View/Elements/Objects/object_value_field.ctp)
- [app/View/Elements/Workflows/execute_module.ctp](app/View/Elements/Workflows/execute_module.ctp)
- [app/View/Elements/eventattribute.ctp](app/View/Elements/eventattribute.ctp)
- [app/View/Elements/genericElements/Analyst_data/generic.ctp](app/View/Elements/genericElements/Analyst_data/generic.ctp)
- [app/View/Elements/genericElements/Analyst_data/thread.ctp](app/View/Elements/genericElements/Analyst_data/thread.ctp)
- [app/View/Elements/genericElements/Form/Fields/opinionField.ctp](app/View/Elements/genericElements/Form/Fields/opinionField.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp](app/View/Elements/genericElements/IndexTable/Fields/galaxy_cluster_link.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp](app/View/Elements/genericElements/IndexTable/Fields/object_template_element_values_list.ctp)
- [app/View/Elements/genericElements/IndexTable/Fields/postlink.ctp](app/View/Elements/genericElements/IndexTable/Fields/postlink.ctp)
- [app/View/Elements/genericElements/SideMenu/side_menu.ctp](app/View/Elements/genericElements/SideMenu/side_menu.ctp)
- [app/View/Elements/genericElements/SingleViews/Fields/uuidField.ctp](app/View/Elements/genericElements/SingleViews/Fields/uuidField.ctp)
- [app/View/Elements/genericElements/shortUuidWithNotes.ctp](app/View/Elements/genericElements/shortUuidWithNotes.ctp)
- [app/View/Elements/global_menu.ctp](app/View/Elements/global_menu.ctp)
- [app/View/Elements/healthElements/diagnostics.ctp](app/View/Elements/healthElements/diagnostics.ctp)
- [app/View/Events/ajax/importChoice.ctp](app/View/Events/ajax/importChoice.ctp)
- [app/View/Events/get_event_info_by_id.ctp](app/View/Events/get_event_info_by_id.ctp)
- [app/View/Events/import_module.ctp](app/View/Events/import_module.ctp)
- [app/View/Events/index.ctp](app/View/Events/index.ctp)
- [app/View/Events/resolved_misp_format.ctp](app/View/Events/resolved_misp_format.ctp)
- [app/View/Events/upload_stix.ctp](app/View/Events/upload_stix.ctp)
- [app/View/Events/view.ctp](app/View/Events/view.ctp)
- [app/View/Galaxies/index.ctp](app/View/Galaxies/index.ctp)
- [app/View/Galaxies/view.ctp](app/View/Galaxies/view.ctp)
- [app/View/GalaxyClusterRelations/add.ctp](app/View/GalaxyClusterRelations/add.ctp)
- [app/View/GalaxyClusterRelations/index.ctp](app/View/GalaxyClusterRelations/index.ctp)
- [app/View/GalaxyClusters/ajax/index.ctp](app/View/GalaxyClusters/ajax/index.ctp)
- [app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp](app/View/GalaxyClusters/cluster_export_misp_galaxy.ctp)
- [app/View/GalaxyClusters/view.ctp](app/View/GalaxyClusters/view.ctp)
- [app/View/GalaxyClusters/view_relations.ctp](app/View/GalaxyClusters/view_relations.ctp)
- [app/View/Layouts/Emails/html/default.ctp](app/View/Layouts/Emails/html/default.ctp)
- [app/View/Layouts/error.ctp](app/View/Layouts/error.ctp)
- [app/View/ObjectTemplateElements/ajax/view_elements.ctp](app/View/ObjectTemplateElements/ajax/view_elements.ctp)
- [app/View/ObjectTemplates/index.ctp](app/View/ObjectTemplates/index.ctp)
- [app/View/ObjectTemplates/view.ctp](app/View/ObjectTemplates/view.ctp)
- [app/View/Objects/add.ctp](app/View/Objects/add.ctp)
- [app/View/Objects/create_from_freetext.ctp](app/View/Objects/create_from_freetext.ctp)
- [app/View/Objects/get_row.ctp](app/View/Objects/get_row.ctp)
- [app/View/Objects/group_attributes_into_object.ctp](app/View/Objects/group_attributes_into_object.ctp)
- [app/View/Objects/propose_objects_from_attributes.ctp](app/View/Objects/propose_objects_from_attributes.ctp)
- [app/View/Objects/revise_object.ctp](app/View/Objects/revise_object.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/add.ctp](app/View/Themed/Overmind/CorrelationExclusions/add.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/ajax/correlation_exclusionsDeleteConfirmationForm.ctp](app/View/Themed/Overmind/CorrelationExclusions/ajax/correlation_exclusionsDeleteConfirmationForm.ctp)
- [app/View/Themed/Overmind/CorrelationExclusions/index.ctp](app/View/Themed/Overmind/CorrelationExclusions/index.ctp)
- [app/View/Users/admin_add.ctp](app/View/Users/admin_add.ctp)
- [app/View/Users/admin_edit.ctp](app/View/Users/admin_edit.ctp)
- [app/View/Users/admin_email.ctp](app/View/Users/admin_email.ctp)
- [app/View/Users/admin_index.ctp](app/View/Users/admin_index.ctp)
- [app/View/Users/change_pw.ctp](app/View/Users/change_pw.ctp)
- [app/View/Users/edit.ctp](app/View/Users/edit.ctp)
- [app/View/Users/terms.ctp](app/View/Users/terms.ctp)
- [app/View/Users/view.ctp](app/View/Users/view.ctp)
- [app/files/scripts/misp2stix.py](app/files/scripts/misp2stix.py)
- [app/files/scripts/misp_framing.py](app/files/scripts/misp_framing.py)
- [app/files/scripts/selftest.php](app/files/scripts/selftest.php)
- [app/files/scripts/stix2/misp2stix2.py](app/files/scripts/stix2/misp2stix2.py)
- [app/files/scripts/stix2/stix2misp.py](app/files/scripts/stix2/stix2misp.py)
- [app/files/scripts/stix2misp.py](app/files/scripts/stix2misp.py)
- [app/files/scripts/stix2misp_mapping.py](app/files/scripts/stix2misp_mapping.py)
- [app/webroot/css/decayingTool.css](app/webroot/css/decayingTool.css)
- [app/webroot/css/main.css](app/webroot/css/main.css)
- [app/webroot/img/MISP.png](app/webroot/img/MISP.png)
- [app/webroot/js/decayingModelSimulation.js](app/webroot/js/decayingModelSimulation.js)
- [app/webroot/js/decayingTool.js](app/webroot/js/decayingTool.js)
- [app/webroot/js/decayingToolBasescore.js](app/webroot/js/decayingToolBasescore.js)
- [app/webroot/js/misp.js](app/webroot/js/misp.js)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the MISP platform. It serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities and data structures.

## Core Domain Concepts

### Event
The central container for threat intelligence in MISP. An Event groups together attributes, objects, and metadata related to a specific incident or threat actor.
*   **Model:** `Event` [app/Model/Event.php:26-27]()
*   **Controller:** `EventsController` [app/Controller/EventsController.php:10-11]()
*   **Key Logic:** Handles distribution levels [app/Model/Event.php:29-33]() and export format mapping [app/Model/Event.php:107-132]().

### Attribute
A single piece of information within an event, such as an IP address, domain name, or file hash. Often referred to as an Indicator of Compromise (IOC).
*   **Model:** `MispAttribute` [app/Controller/AttributesController.php:13]()
*   **Controller:** `AttributesController` [app/Controller/AttributesController.php:11-12]()
*   **Key Logic:** Validation of types and categories [app/Controller/AttributesController.php:69-71]().

### Object
A structured grouping of attributes that follow a specific template (e.g., a `file` object containing a filename and a MD5 hash).
*   **Model:** `MispObject` [app/Model/Event.php:12]()
*   **Controller:** `ObjectsController`
*   **Template Logic:** Defined in `ObjectTemplatesController`.

### Sighting
A record of an observation of an attribute or object in the wild. Sightings can be positive observations, false positives, or expirations.
*   **Model:** `Sighting` [app/Model/Event.php:18]()
*   **Frontend Logic:** `fetchAddSightingForm` [app/webroot/js/misp.js:99]() and `flexibleAddSighting` [app/webroot/js/misp.js:109]().

### Galaxy and Cluster
A system for attaching large-scale taxonomies and threat actor information to events and attributes. A **Galaxy** is the high-level category (e.g., "Threat Actor"), while a **Cluster** is a specific entry within that galaxy (e.g., "APT28").
*   **Models:** `Galaxy` and `GalaxyCluster`.
*   **Controllers:** `GalaxiesController` and `GalaxyClustersController`.

---

## Technical & Architectural Terms

### Distribution
The mechanism controlling how data is shared between organizations and instances.
*   **Levels:**
    *   `0`: Your organization only [app/Model/Event.php:71-74]()
    *   `1`: This community only [app/Model/Event.php:75-78]()
    *   `2`: Connected communities [app/Model/Event.php:79-82]()
    *   `3`: All communities [app/Model/Event.php:83-86]()
    *   `4`: Sharing group [app/Model/Event.php:87-90]()

### Sync (Synchronization)
The process of pushing or pulling data between two MISP instances.
*   **Tooling:** `ServerSyncTool` [app/Model/Server.php:4]()
*   **Entity:** `Server` model represents a remote MISP instance [app/Model/Server.php:16]().

### ACL (Access Control List)
The internal permission system that maps User Roles to specific Controller actions.
*   **Definition:** `ACLComponent::ACL_LIST` [app/Controller/Component/ACLComponent.php:15]()
*   **Key Permissions:** `perm_site_admin`, `perm_sync`, `perm_auth`, `perm_tagger` [app/Controller/Component/ACLComponent.php:23-55]().

### Decaying Model
A mathematical framework used to calculate the relevance of an indicator over time based on sightings.
*   **Model:** `DecayingModel` [app/Model/DecayingModel.php]()
*   **Controller:** `DecayingModelController` [app/Controller/DecayingModelController.php]()

---

## Data Flow Diagrams

### Event Request Lifecycle
The following diagram illustrates how a request for an Event view is processed from the Controller through the ACL and finally to the View layer.

**Title: Event View Data Flow**
```mermaid
graph TD
    User["User/Client"] -- "GET /events/view/ID" --> EC["EventsController::view()"]
    EC -- "check access" --> ACL["ACLComponent::canAccess()"]
    ACL -- "lookup" --> ACL_LIST["ACL_LIST['events']['view']"]
    EC -- "fetch data" --> EM["Event Model"]
    EM -- "query" --> DB[("Database")]
    EC -- "set data" --> View["app/View/Events/view.ctp"]
    View -- "render" --> SingleView["genericElements/SingleViews/single_view.ctp"]
    SingleView -- "Response" --> User
```
**Sources:** [app/Controller/EventsController.php:10-11](), [app/Controller/Component/ACLComponent.php:15](), [app/View/Events/view.ctp:12-14]()

### STIX Integration Architecture
MISP handles STIX 1.x and 2.x via a combination of PHP export classes and external Python scripts.

**Title: MISP to STIX Conversion Flow**
```mermaid
graph LR
    subgraph "PHP Space"
        EventModel["Event Model"] -- "validFormats" --> StixExp["StixExport.php"]
    end

    subgraph "Python Bridge"
        StixExp -- "executes" --> M2S_Script["misp2stix2.py"]
        M2S_Script -- "uses" --> MSC["misp_stix_converter"]
    end

    subgraph "External Libraries"
        MSC -- "depends" --> CTI["cti-python-stix2"]
    end

    CTI -- "JSON Output" --> User["End User / TAXII"]
```
**Sources:** [app/Model/Event.php:124-126](), [app/files/scripts/stix2/misp2stix2.py:45-46](), [app/files/scripts/stix2/misp2stix2.py:28-35]()

---

## Code Entity Reference Table

| Term | Code Identifier | File Path |
| :--- | :--- | :--- |
| **Site Admin Check** | `_isSiteAdmin()` | [app/Controller/AppController.php:162]() |
| **REST Check** | `_isRest()` | [app/Controller/AppController.php:162]() |
| **Distribution Mapping** | `$distributionLevels` | [app/Model/Event.php:93]() |
| **Audit Logging** | `AuditLog` behavior | [app/Model/Event.php:39]() |
| **Auth Key Validation** | `validateAuthkey` | [app/Model/Server.php:68]() |
| **Sync Rules** | `push_rules` / `pull_rules` | [app/Model/Server.php:77-101]() |
| **XHR Failure** | `xhrFailCallback` | [app/webroot/js/misp.js:58]() |
| **UI Popups** | `genericPopup` | [app/webroot/js/misp.js:140]() |

**Sources:** [app/Controller/AppController.php](), [app/Model/Event.php](), [app/Model/Server.php](), [app/webroot/js/misp.js]()