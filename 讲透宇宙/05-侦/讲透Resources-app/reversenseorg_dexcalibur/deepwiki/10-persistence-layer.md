<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 10 Persistence Layer · fetched 2026-11-16 -->

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Analyzer.ts](src/Analyzer.ts)
- [src/AnalyzerDatabase.ts](src/AnalyzerDatabase.ts)
- [src/DataLocation.ts](src/DataLocation.ts)
- [src/ModelResource.ts](src/ModelResource.ts)
- [src/SearchAPI.ts](src/SearchAPI.ts)
- [src/analyzer/ProjectInput.ts](src/analyzer/ProjectInput.ts)
- [src/analyzer/StringAnalyzer.ts](src/analyzer/StringAnalyzer.ts)
- [src/android/AndroidAppAnalyzer.ts](src/android/AndroidAppAnalyzer.ts)
- [src/android/analyzer/AndroidPackageAnalyzer.ts](src/android/analyzer/AndroidPackageAnalyzer.ts)
- [src/database/ProjectDatabase.ts](src/database/ProjectDatabase.ts)
- [src/tags/TagManager.ts](src/tags/TagManager.ts)
- [src/tags/common/TagPresets.ts](src/tags/common/TagPresets.ts)

</details>



## Purpose and Scope

The persistence layer in Dexcalibur is responsible for storing, indexing, and retrieving project metadata, static code analysis structures, dynamic session events, and binary assets. It bridges the engine core with backend storage systems—primarily MongoDB for durable per-project records and GridFS for large binaries—while utilizing high-performance in-memory connectors for active analysis caches and query resolution.

As a parent page, this section provides a high-level architectural view of the database subsystems and object-relational mapping (ORM) abstractions. For granular technical details, refer to the child pages:
- [Engine & Project Databases](#10.1)
- [ORM & In-Memory Connectors](#10.2)

---

## 10.1. Engine & Project Databases

Dexcalibur organizes data storage into engine-level scopes and isolated per-project databases. Each project is assigned a dedicated MongoDB collection namespace managed through the `ProjectDatabase` class (`[src/database/ProjectDatabase.ts:117-137]()`), which coordinates persistence across classes, methods, fields, tags, and analyzer states. 

Binary assets, APKs, and large static payloads are stored using MongoDB's GridFS file database (`[src/database/ProjectDatabase.ts:127]()`), enabling efficient streaming and chunked retrieval. Additionally, searching and indexing capabilities across project artifacts are accelerated through the `MongoDbMerlinBackend` (`[src/database/ProjectDatabase.ts:135]()`), supporting complex search requests (`[src/Analyzer.ts:73]()`) and pattern matching.

```mermaid
graph TD
    Engine["DexcaliburEngine"] -->|Global Settings| EngineDB["Engine Database"]
    Project["DexcaliburProject"] -->|Manages| ProjDB["ProjectDatabase"]
    ProjDB -->|Binary Storage| GridFS["GridFSBucket"]
    ProjDB -->|Search Indexing| Merlin["MongoDbMerlinBackend"]
```
*Figure 1: Database Architecture Mapping (Natural Language to Code Entity Space)*

For details, see [Engine & Project Databases](#10.1).

Sources: `[src/database/ProjectDatabase.ts:117-137](), [src/Analyzer.ts:73]()`

---

## 10.2. ORM & In-Memory Connectors

To abstract database interactions, Dexcalibur implements a custom ORM layer built on top of `NodeProperty` decorators and type definitions (`[src/ModelResource.ts:60-122]()`). Model classes inherit serialization rules that transform complex object graphs into database-ready documents and reconstruct them upon hydration.

During active static analysis, `AnalyzerDatabase` coordinates both persistent database adapters and volatile in-memory connectors such as `InMemoryDbCollection` and `InMemoryDbIndex` (`[src/database/ProjectDatabase.ts:71-73](), [src/AnalyzerDatabase.ts:109-112]()`). These in-memory structures provide low-latency lookups for code entities (`[src/SearchAPI.ts:76-131]()`) before changes are flushed to permanent storage by automated save schedulers.

```mermaid
graph TD
    Model["Model Objects"] -->|Schema Definition| NodeProp["NodeProperty"]
    Analyzer["AnalyzerDatabase"] -->|Persistent Adapter| MongoAdapter["MongodbAdapter"]
    Analyzer -->|Volatile Cache| InMemory["InMemoryDbCollection"]
    Search["SearchAPISelector"] -->|Query Lookups| InMemory
```
*Figure 2: ORM and Connector Abstraction Mapping (Natural Language to Code Entity Space)*

For details, see [ORM & In-Memory Connectors](#10.2).

Sources: `[src/ModelResource.ts:60-122](), [src/database/ProjectDatabase.ts:71-73](), [src/AnalyzerDatabase.ts:109-112](), [src/SearchAPI.ts:76-131]()`

---

