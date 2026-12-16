<!-- source: DeepWiki mcp.deepwiki.com · repo MISP/MISP · page 2 Core Data Models · fetched 2026-11-19 -->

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

