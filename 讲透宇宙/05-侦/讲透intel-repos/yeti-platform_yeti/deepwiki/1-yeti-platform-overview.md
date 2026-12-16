<!-- source: DeepWiki mcp.deepwiki.com · repo yeti-platform/yeti · page 1 YETI Platform Overview · fetched 2026-11-19 -->

# YETI Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/events/__init__.py](core/events/__init__.py)
- [core/events/producer.py](core/events/producer.py)
- [core/logger.py](core/logger.py)
- [core/web/apiv2/bloom.py](core/web/apiv2/bloom.py)
- [core/web/webapp.py](core/web/webapp.py)
- [tests/apiv2/bloom.py](tests/apiv2/bloom.py)
- [tests/core_tests/events.py](tests/core_tests/events.py)
- [yeti.conf.sample](yeti.conf.sample)

</details>



## Introduction

YETI (Your Everyday Threat Intelligence) is a Forensics Intelligence platform designed to bridge the gap between Cyber Threat Intelligence (CTI) and Digital Forensics and Incident Response (DFIR) practitioners. This document provides a high-level overview of the YETI platform's architecture, core components, and key features.

For detailed installation instructions, refer to [Installation and Deployment](#1.1).

Sources: [README.md:1-15]()

## Purpose and Key Capabilities

YETI serves the following primary purposes:

- Bulk search observables to identify threat characteristics and detection methods
- Focus on specific threats to quickly enumerate TTPs, malware, and related forensic artifacts
- Enable CTI analysts to focus on intelligence rather than export formats
- Facilitate easy integration of custom data sources, analytics, and logic

This is accomplished through:

1. Storage of technical and tactical CTI (observables, TTPs, campaigns)
2. Backend support for DFIR-related queries (Yara signatures, Sigma rules, DFIQ)
3. Web API for automated queries and enrichment
4. Flexible data export to integrate with third-party applications (SIEM, DFIR platforms)

Sources: [README.md:16-37]()

## System Architecture

The YETI platform is built on a modular architecture that consists of several key components:

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Browser/API Client"]
    end

    subgraph "API Layer"
        API["Web API Layer"]
        Auth["Authentication System"]
    end

    subgraph "Data Layer"
        DB["ArangoDB Database"]
    end

    subgraph "Task Layer"
        TM["Task Manager"]
        Tasks["Tasks"]
        Feeds["Feed Tasks"]
        Analytics["Analytics Tasks"]
        Export["Export Tasks"]
        Events["Event Tasks"]
    end

    subgraph "External Systems"
        Sources["External Threat Intel Sources"]
        Queue["Event Queue (Redis)"]
    end

    Client -->|"HTTP Requests"| API
    API -->|"Authentication"| Auth
    API -->|"Query/Update"| DB
    API -->|"Task Management"| TM

    TM -->|"Schedule/Execute"| Tasks
    Tasks --> Feeds
    Tasks --> Analytics
    Tasks --> Export
    Tasks --> Events

    Feeds -->|"Fetch"| Sources
    Feeds -->|"Create/Update"| DB
    Analytics -->|"Enrich"| DB
    Export -->|"Generate Reports"| DB
    Events -->|"Process Events"| Queue
    Queue -->|"Publish Events"| DB
```

Sources: [core/web/webapp.py:1-40](), [core/events/producer.py:1-20](), [yeti.conf.sample:71-97]()

### Core Components

1. **Web API Layer**: FastAPI-based RESTful API that handles client requests and routes them to the appropriate handlers.
2. **Authentication System**: Supports local authentication, API keys, and OIDC for secure access.
3. **ArangoDB Database**: Graph database that stores all YETI objects and their relationships.
4. **Task Manager**: Schedules and executes various types of tasks for data processing.
5. **Redis**: Used for task queuing and event messaging.

Sources: [core/web/webapp.py:33-136](), [yeti.conf.sample:19-34](), [yeti.conf.sample:87-98]()

## API Structure

YETI exposes a comprehensive RESTful API through which clients interact with the system:

```mermaid
graph TD
    Client["Client"] -->|"Authenticates"| Auth["/api/v2/auth"]
    Auth -->|"Issues JWT Token"| Client
    
    Client -->|"Uses JWT Token"| API["/api/v2"]
    
    API --> Observables["/observables"]
    API --> Entities["/entities"]
    API --> Indicators["/indicators"]
    API --> DFIQ["/dfiq"]
    API --> Graph["/graph"]
    API --> Tasks["/tasks"]
    API --> Tags["/tags"]
    API --> Bloom["/bloom"]
    API --> Templates["/templates"]
    API --> Users["/users"]
    API --> System["/system"]
    API --> Import["/import_data"]
    API --> Audit["/audit"]
    API --> RBAC["/rbac"]
    API --> Groups["/groups"]
    
    Auth -->|"Local Auth"| UserDB["User Database"]
    Auth -->|"OIDC Auth"| OIDCProvider["OIDC Provider"]
    Auth -->|"API Key Auth"| UserDB
```

The API is structured around the core data models and functionalities of the platform. All endpoints (except authentication) require a valid JWT token.

Sources: [core/web/webapp.py:38-136]()

## Data Model

YETI's data model revolves around four primary object types, all inheriting from a common `YetiModel` base class:

```mermaid
classDiagram
    YetiModel <|-- Observable
    YetiModel <|-- Entity
    YetiModel <|-- Indicator
    YetiModel <|-- DFIQBase
    
    Observable <|-- Hostname
    Observable <|-- IPv4
    Observable <|-- URL
    Observable <|-- File
    Observable <|-- Hash
    Observable <|-- UserAccount
    
    Entity <|-- ThreatActor
    Entity <|-- Malware
    Entity <|-- Campaign
    
    Indicator <|-- Yara
    Indicator <|-- Regex
    Indicator <|-- Sigma
    Indicator <|-- ForensicArtifact
    
    DFIQBase <|-- DFIQScenario
    DFIQBase <|-- DFIQFacet
    DFIQBase <|-- DFIQQuestion
    
    class YetiModel {
        +id: str
        +created: datetime
        +modified: datetime
        +context: list[dict]
        +tags: list[str]
    }
    
    class Observable {
        +value: str
        +type: ObservableType
    }
    
    class Entity {
        +name: str
        +type: EntityType
        +description: str
    }
    
    class Indicator {
        +name: str
        +pattern: str
        +type: IndicatorType
        +match(value) Result
    }
    
    class DFIQBase {
        +name: str
        +dfiq_id: str
        +dfiq_version: str
        +dfiq_tags: list[str]
    }
```

1. **Observables**: Represent discrete pieces of data that can be observed in the wild (IP addresses, domains, URLs, file hashes, etc.)
2. **Entities**: Represent real-world actors, software, or collections (threat actors, malware families, campaigns)
3. **Indicators**: Detection patterns or rules (YARA rules, regular expressions, Sigma rules)
4. **DFIQ Objects**: Digital Forensics Intelligence Quotient objects that represent forensic knowledge

For more detailed information about each type, see:
- [Observables](#2.1)
- [Entities](#2.2)
- [Indicators](#2.3)
- [Graph Relationships](#2.4)
- [DFIQ](#2.5)

## Task System

The YETI task system handles automation and data processing through various task types:

```mermaid
flowchart TD
    TM["TaskManager"] -->|"Registers"| Tasks["Tasks"]
    
    Tasks --> FeedTasks["Feed Tasks"]
    Tasks --> AnalyticsTasks["Analytics Tasks"]
    Tasks --> ExportTasks["Export Tasks"]
    Tasks --> EventTasks["Event Tasks"]
    
    FeedTasks -->|"Fetch from"| ExternalSources["External Threat Intelligence Sources"]
    FeedTasks -->|"Process & Store"| DB["ArangoDB"]
    
    AnalyticsTasks -->|"Enrich"| DB
    ExportTasks -->|"Generate Reports"| Templates["Template System"]
    EventTasks -->|"Process"| Redis["Redis Event Queue"]
```

The task system is built on:

1. **Feed Tasks**: Ingest data from external threat intelligence sources, process and store it
2. **Analytics Tasks**: Enrich existing data with additional context or derived information
3. **Export Tasks**: Generate reports based on templates for export to other systems
4. **Event Tasks**: Process events from the event queue for asynchronous operations

For more detailed information about tasks, see [Task Management System](#4).

Sources: [core/events/producer.py:1-115](), [tests/core_tests/events.py:1-20]()

## Event System

YETI implements an event-driven architecture for tracking and reacting to changes in the system:

```mermaid
flowchart LR
    Models["YetiModel Objects"] -->|"Generate Events"| Producer["EventProducer"]
    Producer -->|"Publish"| Redis["Redis Queue"]
    Redis -->|"Consume"| Consumer["EventConsumer"]
    Consumer -->|"Process"| Handlers["Event Handlers"]
    
    subgraph "Event Types"
        New["New Object Events"]
        Update["Update Object Events"]
        Delete["Delete Object Events"]
        Link["Link Events"]
        Tag["Tag Events"]
    end
```

Events are generated when:
- Objects are created, updated, or deleted
- Objects are linked to each other
- Objects are tagged

The event system ensures that changes in the system can trigger appropriate responses, such as alerts or automated workflows.

Sources: [tests/core_tests/events.py:27-98](), [core/events/producer.py:94-112]()

## Bloom Filter Integration

YETI incorporates a bloom filter service for efficient searching of large datasets:

```mermaid
flowchart LR
    Client["API Client"] -->|"POST /api/v2/bloom/search"| API["YETI API"]
    API -->|"Forward Request"| Bloomcheck["Bloomcheck Service"]
    Bloomcheck -->|"Check Values"| Filters["Bloom Filters"]
    Filters -->|"Return Hits"| Bloomcheck
    Bloomcheck -->|"Return Results"| API
    API -->|"Return Formatted Results"| Client
```

The bloom filter service allows for quick membership checks against large sets of indicators, improving performance for bulk lookups.

Sources: [core/web/apiv2/bloom.py:1-88](), [tests/apiv2/bloom.py:1-77]()

## Logging and Audit

YETI implements comprehensive logging and audit capabilities:

1. **Console Logging**: Standard application logs
2. **File Logging**: JSON-formatted logs for persistence
3. **Audit Logging**: Structured logging of all API actions for security and compliance
4. **Event Logging**: Tracking of object lifecycle events

The logging system supports filtering of sensitive information and configurable log destinations.

Sources: [core/logger.py:1-176](), [yeti.conf.sample:8-12]()

## Configuration System

YETI uses a configuration file (`yeti.conf`) for system settings and integrations:

| Section | Purpose |
|---------|---------|
| system | Basic system settings (paths, logging) |
| auth | Authentication settings (method, keys) |
| rbac | Role-based access control settings |
| tag | Tag-related settings |
| arangodb | Database connection settings |
| redis | Redis connection settings |
| bloom | Bloom filter service settings |
| events | Event system settings |
| misp | MISP integration settings |
| proxy | Proxy settings for external connections |
| External Services | Various API keys and settings for 3rd-party integrations |

The configuration is highly customizable to adapt to different deployment scenarios and integration requirements.

Sources: [yeti.conf.sample:1-220]()

## External Integrations

YETI can integrate with numerous external threat intelligence and analysis services:

1. **Threat Intelligence Sources**:
   - MISP
   - VirusTotal
   - OTX
   - URLhaus
   - AbuseIPDB
   - Phishtank
   - Others

2. **Analysis Services**:
   - Passive DNS services
   - SSL certificate databases
   - MAC address lookups
   - Malware repositories

3. **Export Destinations**:
   - Timesketch
   - SIEM systems
   - Custom endpoints via templated exports

For more information on threat intelligence integration, see [Threat Intelligence Integration](#5).

Sources: [yeti.conf.sample:117-220]()

## Conclusion

YETI provides a comprehensive platform for threat intelligence management and digital forensics support. Its modular architecture, extensive API, and flexible integration capabilities make it adaptable to various threat intelligence and incident response workflows.

For more information on extending YETI with custom components, see [Extending YETI](#6).

---

