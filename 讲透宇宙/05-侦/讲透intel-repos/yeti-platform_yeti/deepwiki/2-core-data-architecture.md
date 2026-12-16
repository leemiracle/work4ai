<!-- source: DeepWiki mcp.deepwiki.com · repo yeti-platform/yeti · page 2 Core Data Architecture · fetched 2026-11-19 -->

# Core Data Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/database_arango.py](core/database_arango.py)
- [core/helpers.py](core/helpers.py)
- [core/interfaces.py](core/interfaces.py)
- [core/schemas/entity.py](core/schemas/entity.py)
- [core/schemas/graph.py](core/schemas/graph.py)
- [core/schemas/model.py](core/schemas/model.py)
- [core/schemas/observable.py](core/schemas/observable.py)
- [core/web/apiv2/graph.py](core/web/apiv2/graph.py)
- [tests/schemas/entity.py](tests/schemas/entity.py)
- [tests/schemas/fixture.py](tests/schemas/fixture.py)
- [tests/schemas/graph.py](tests/schemas/graph.py)
- [tests/schemas/observable.py](tests/schemas/observable.py)

</details>



This document describes the core data architecture of the YETI (Your Everyday Threat Intelligence) platform. It covers the database backend, data models, and how relationships between objects are stored and traversed in the system. For information about using the API to interact with this data model, see [API Reference](#3).

## Database Overview

YETI uses ArangoDB as its primary database, which provides both document and graph database capabilities. This architecture enables efficient storage and querying of complex threat intelligence data and relationships.

```mermaid
graph TD
    subgraph "ArangoDB"
        DB[(ArangoDB)]
        
        subgraph "Document Collections"
            Observables[("observables\n(IPs, domains, hashes, etc.)")]
            Entities[("entities\n(actors, malware, campaigns)")]
            Indicators[("indicators\n(YARA, regex)")]
            DFIQ[("dfiq\n(forensic objects)")]
            Tags[("tags\n(classification)")]
            Users[("users\n(authentication)")]
            Groups[("groups\n(access control)")]
            Tasks[("tasks\n(feeds, analytics)")]
        end
        
        subgraph "Graph Structure"
            ThreatGraph[("threat_graph\n(relationships between objects)")]
            SystemRoles[("systemroles\n(access control)")]
            
            Links[("links\n(edge collection)")]
            ACLs[("acls\n(edge collection)")]
        end
        
        Observables --- Links
        Entities --- Links
        Indicators --- Links
        DFIQ --- Links
        
        Links --- ThreatGraph
        
        Users --- ACLs
        Groups --- ACLs
        ACLs --- SystemRoles
        
        Views[("Search Views\n(all_objects_view, etc.)")]
    end
```

Sources: [core/database_arango.py:47-348](). The database layer is implemented by `ArangoDatabase` class, which manages collections, graphs, and views.

## Core Data Models

All data in YETI inherits from a common hierarchy of models, providing consistent behavior across different data types.

```mermaid
classDiagram
    AbstractYetiConnector <|-- ArangoYetiConnector
    
    YetiBaseModel <|-- YetiModel
    YetiBaseModel <|-- YetiContextModel
    YetiBaseModel <|-- YetiAclModel
    YetiBaseModel <|-- YetiTagModel
    
    ArangoYetiConnector <|-- Observable
    ArangoYetiConnector <|-- Entity
    ArangoYetiConnector <|-- Indicator
    ArangoYetiConnector <|-- DFIQBase
    ArangoYetiConnector <|-- Relationship
    
    YetiContextModel -- Observable
    YetiAclModel -- Observable
    YetiTagModel -- Observable
    
    YetiContextModel -- Entity
    YetiAclModel -- Entity
    YetiTagModel -- Entity
    
    YetiContextModel -- Indicator
    YetiAclModel -- Indicator
    YetiTagModel -- Indicator
    
    class AbstractYetiConnector {
        +load(object)
        +save()
        +list()
        +get(key)
        +filter(query_args, offset, count, sorting)
        +link_to(target, relationship_type, description)
        +neighbors(link_types, target_types, direction)
    }
    
    class ArangoYetiConnector {
        +_insert(document_json)
        +_update(document_json)
        +save()
        +get(id)
        +link_to(target, relationship_type, description)
        +neighbors(link_types, target_types, direction)
    }
    
    class YetiBaseModel {
        +id: str
    }
    
    class YetiContextModel {
        +context: list[dict]
        +add_context(source, context)
        +delete_context(source, context)
    }
    
    class YetiAclModel {
        +acls: dict
        +get_acls()
    }
    
    class YetiTagModel {
        +tags: list[YetiTagInstance]
        +tag(tags)
        +expire_tag(name)
        +clear_tags()
    }
    
    class Observable {
        +value: str
        +type: ObservableType
        +last_analysis: dict
        +created: datetime
        +modified: datetime
    }
    
    class Entity {
        +name: str
        +type: EntityType
        +description: str
        +created: datetime
        +modified: datetime
    }
    
    class Indicator {
        +name: str
        +pattern: str
        +type: IndicatorType
        +diamond: DiamondModel
    }
    
    class Relationship {
        +source: str
        +target: str
        +type: str
        +description: str
        +count: int
        +created: datetime
        +modified: datetime
    }
```

Sources: [core/interfaces.py:16-151](), [core/schemas/model.py:17-307](), [core/schemas/observable.py:30-67](), [core/schemas/entity.py:21-56](), [core/schemas/graph.py:22-88]()

### Base Models

The core architecture is built on a set of base models that implement common functionality:

1. **YetiBaseModel**: Provides basic attributes like ID
2. **YetiContextModel**: Adds ability to associate contextual information
3. **YetiAclModel**: Implements access control functionality
4. **YetiTagModel**: Provides tagging capabilities

### Primary Object Types

YETI has four main object types that form the foundation of the threat intelligence model:

1. **Observables**: Technical indicators like IP addresses, domain names, file hashes
2. **Entities**: Real-world actors or objects like threat actors, malware, campaigns
3. **Indicators**: Detection patterns like YARA rules, regular expressions
4. **DFIQ**: Digital Forensics Intelligence Quotient objects representing forensic knowledge

## Graph Relationships

Objects in YETI are connected through a graph structure, allowing complex relationship traversals.

```mermaid
graph TD
    subgraph "Graph Database Structure"
        Observable1["Observable\n(IP: 8.8.8.8)"] 
        Observable2["Observable\n(Domain: evil.com)"]
        Entity1["Entity\n(APT Group)"]
        Indicator1["Indicator\n(YARA Rule)"]
        
        Observable1 -->|"resolves_to"| Observable2
        Entity1 -->|"uses"| Observable2
        Indicator1 -->|"detects"| Entity1
        
        subgraph "Relationship Properties"
            RelProps["Relationship\n- source\n- target\n- type\n- description\n- count\n- created\n- modified"]
        end
    end
```

Sources: [core/database_arango.py:626-713](), [core/schemas/graph.py:22-88]()

### Relationship Types

Relationships are stored as edges in the graph database, with properties that describe the nature of the connection:

- **Source**: The originating object
- **Target**: The destination object
- **Type**: The nature of the relationship (e.g., "resolves_to", "uses", "indicates")
- **Description**: Human-readable description of the relationship
- **Count**: How many times this relationship has been observed

### Graph Traversal

The system provides powerful graph traversal capabilities through the `neighbors()` method, which allows you to:

- Find direct or multi-hop connections
- Filter by relationship types
- Filter by target object types
- Apply custom filters
- Control traversal direction
- Paginate results

Example query patterns:
- Find all domains that resolve to a specific IP
- Find all malware used by a specific threat actor
- Find all indicators that detect a specific malware family

## Data Persistence

The persistence layer is implemented through the `ArangoYetiConnector` class, which provides CRUD operations for all YETI objects.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Model as "YETI Model"
    participant Connector as "ArangoYetiConnector"
    participant DB as "ArangoDB"
    participant Events as "Event System"
    
    App->>Model: Create object (e.g., new Observable)
    Model->>Connector: save()
    
    alt New Object
        Connector->>Connector: model_dump_json()
        Connector->>DB: _insert(document_json)
        DB-->>Connector: Return new document
        Connector->>Events: Publish new event
    else Update Existing
        Connector->>Connector: model_dump_json()
        Connector->>DB: _update(document_json)
        DB-->>Connector: Return updated document
        Connector->>Events: Publish update event
    end
    
    Connector-->>Model: Return updated model
    Model-->>App: Return object
```

Sources: [core/database_arango.py:513-550]()

### Key Persistence Methods

The core persistence methods provided by `ArangoYetiConnector` include:

- **save()**: Creates or updates an object in the database
- **get()**: Retrieves an object by ID
- **find()**: Finds an object by specified criteria
- **list()**: Lists all objects of a particular type
- **filter()**: Searches for objects with advanced filtering
- **link_to()**: Creates relationships between objects

## Search and Filtering

YETI implements powerful search capabilities through ArangoDB views and AQL (ArangoDB Query Language).

```mermaid
graph TD
    subgraph "Search Architecture"
        Query["Search Query"] --> Filter["Filter Processing"]
        Filter --> ViewQuery["ArangoSearch View Query"]
        Filter --> CollectionQuery["Collection Query"]
        
        ViewQuery --> View["ArangoSearch Views\n- observables_view\n- entities_view\n- indicators_view\n- dfiq_view\n- all_objects_view"]
        View --> Results["Search Results"]
        
        CollectionQuery --> Collection["Collections\n- observables\n- entities\n- indicators\n- dfiq"]
        Collection --> Results
    end
```

Sources: [core/database_arango.py:295-326](), [core/database_arango.py:995-1073]()

The search system supports:

- Full-text search
- Regular expression matching
- Field-specific filtering
- Sorting and pagination
- Tag-based filtering
- Time-based filtering

## Examples of Data Model Usage

### Creating and Linking Objects

```python
# Create an observable (IP address)
ip = ipv4.IPv4(value="192.168.1.1").save()

# Create an entity (malware)
malware = Malware(name="Evil Ransomware", description="Nasty ransomware").save()

# Link them together
ip.link_to(malware, "hosts", "This IP hosts the ransomware C2 server")

# Add tags
ip.tag(["malicious", "c2"])

# Add context
ip.add_context("sandbox_analysis", {"first_seen": "2023-01-01", "traffic": "encrypted"})
```

### Querying Related Objects

```python
# Find all objects related to the IP
vertices, paths, count = ip.neighbors()

# Find only malware entities related to the IP
vertices, paths, count = ip.neighbors(target_types=["malware"])

# Find objects related through "hosts" relationships
vertices, paths, count = ip.neighbors(link_types=["hosts"])

# Find objects with multi-hop traversal
vertices, paths, count = ip.neighbors(min_hops=1, max_hops=3)
```

## Database Schema Management

The database schema is versioned and managed through migrations. The current schema version is stored in the "system" collection and checked at startup to ensure compatibility.

Sources: [core/database_arango.py:165-177]()

## Conclusion

The YETI Core Data Architecture provides a flexible, extensible, and powerful foundation for threat intelligence management. By combining document and graph database capabilities, it enables complex relationship modeling and efficient querying of threat intelligence data.

The architecture is designed around a consistent object model where all data types inherit from common base classes, providing uniform behavior across different types of intelligence objects. The graph-based relationship system allows for sophisticated traversal and analysis of connections between different pieces of intelligence.

---

