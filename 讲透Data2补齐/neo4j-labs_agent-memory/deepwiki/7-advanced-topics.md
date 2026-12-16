<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 7 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/audit-trail/README.md](examples/audit-trail/README.md)
- [examples/buffered-writes/README.md](examples/buffered-writes/README.md)
- [examples/financial-services-advisor/aws-financial-services-advisor/README.md](examples/financial-services-advisor/aws-financial-services-advisor/README.md)
- [examples/financial-services-advisor/google-cloud-financial-advisor/README.md](examples/financial-services-advisor/google-cloud-financial-advisor/README.md)

</details>



This page covers advanced usage patterns, performance optimization techniques, production deployment considerations, and known limitations of the `neo4j-agent-memory` library. For basic usage and API documentation, see the Core Library Guide ([#3]()). For configuration options, see Configuration System ([#3.4]()).

---

## 7.1 Performance Optimization

Performance optimization in `neo4j-agent-memory` focuses on four main areas: batching strategies, vector index configuration, query optimization, and caching patterns. For a deep dive, see [Performance Optimization](#7.1).

### Batching and Buffered Writes

The library provides high-throughput mechanisms to prevent blocking agent responses on database round-trips.

*   **Buffered Writes**: By setting `write_mode="buffered"`, Cypher writes are queued and executed by a background drain task [examples/buffered-writes/README.md:9-18](). This reduces user-visible latency significantly, often from hundreds of milliseconds to under 15ms [examples/buffered-writes/README.md:46-56]().
*   **Batch Message Loading**: `ShortTermMemory.add_messages_batch()` processes messages in configurable sizes (default 100) with automatic transaction management and sequential linking [src/neo4j_agent_memory/memory/short_term.py:285-422]().
*   **Batch Extraction**: `ExtractionPipeline.extract_batch()` processes multiple texts concurrently using a worker pool, improving throughput for ingestion pipelines [CLAUDE.md:695-711]().

### Vector Index Configuration

Vector indexes enable semantic search across all memory layers. Configuration affects both performance and accuracy.

| Index Name | Target Node/Property | Typical Latency |
|-----------|----------------------|-----------------|
| `message_embedding_idx` | `Message.embedding` | 20-50ms |
| `entity_embedding_idx` | `Entity.embedding` | 15-40ms |
| `task_embedding_idx` | `ReasoningTrace.task_embedding` | 25-60ms |

**Sources:** [src/neo4j_agent_memory/graph/schema.py:12-99](), [src/neo4j_agent_memory/graph/schema.py:144-163]()

---

## 7.2 Production Deployment

Deploying to production requires configuring Neo4j for scale, managing connections effectively, and setting up monitoring. For details, see [Production Deployment](#7.2).

### Infrastructure Mapping: Code to Cloud

The following diagram bridges the "Natural Language Space" of deployment requirements to the "Code Entity Space" of the library components.

**Deployment Architecture Mapping**
```mermaid
graph TD
    subgraph "Application Runtime"
        Client["MemoryClient [src/neo4j_agent_memory/client.py]"]
        Settings["MemorySettings [src/neo4j_agent_memory/config.py]"]
        Buffer["BufferedWriteManager [src/neo4j_agent_memory/graph/buffered_write.py]"]
    end

    subgraph "Connection Management"
        Driver["neo4j.AsyncDriver [src/neo4j_agent_memory/graph/client.py]"]
        Pool["Connection Pool [max_connection_pool_size]"]
    end

    subgraph "Neo4j Production Cluster"
        Leader["Leader (Writes)"]
        Follower["Followers (Reads)"]
        Schema["SchemaManager [src/neo4j_agent_memory/graph/schema.py]"]
    end

    Settings --> Client
    Client --> Buffer
    Client --> Driver
    Driver --> Pool
    Pool --> Leader
    Pool --> Follower
    Leader -.-> Schema
```
**Sources:** [src/neo4j_agent_memory/client.py:1-50](), [src/neo4j_agent_memory/graph/client.py:1-40](), [src/neo4j_agent_memory/graph/buffered_write.py:1-30]()

### Deployment Considerations
*   **Neo4j Version**: Requires Neo4j 5.11+ for vector index support [README.md:1-14]().
*   **Connection Pooling**: Configure `max_connection_pool_size` in `Neo4jConfig` to match your concurrent user load [CLAUDE.md:494-525]().
*   **Cloud Run**: The MCP server and demo apps are designed for containerized deployment on platforms like Google Cloud Run [examples/google_cloud_integration/README.md:99-102]().

---

## 7.3 Evaluation and Testing

To ensure memory quality and prevent regressions, the library includes a specialized evaluation framework. For details, see [Evaluation and Testing](#7.3).

### EvalHarness Framework
The `EvalHarness` allows developers to run regression tests against the memory graph using two primary case types:
*   **AuditCase**: Validates that specific reasoning traces correctly "touched" the expected entities [examples/audit-trail/README.md:18-21]().
*   **PreferenceCase**: Validates that the agent correctly recalled and applied user preferences [examples/eval-harness/README.md:75-79]().

**Memory Evaluation Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Suite["EvalSuite [examples/eval-harness/main.py]"]
        Harness["EvalHarness [src/neo4j_agent_memory/eval/harness.py]"]
        Report["EvalReport [src/neo4j_agent_memory/eval/models.py]"]
    end

    subgraph "Test Types"
        AC["AuditCase"]
        PC["PreferenceCase"]
    end

    Suite --> AC
    Suite --> PC
    AC --> Harness
    PC --> Harness
    Harness --> Report
```
**Sources:** [examples/eval-harness/README.md:75-79](), [examples/audit-trail/README.md:18-21]()

---

## 7.4 Known Issues and Workarounds

This section documents current limitations and the recommended paths for resolution. For the full list, see [Known Issues and Workarounds](#7.4).

### Key Limitations
*   **Message Deletion**: Standard deletion queries may leave orphaned sequential links. Use `DETACH DELETE` via direct Cypher for full cleanup [tests/integration/test_queries_neo4j.py:102-145]().
*   **Entity Resolution Race Conditions**: Concurrent creation of the same entity by different agents can occasionally lead to duplicates before the deduplication logic commits [src/neo4j_agent_memory/memory/long_term.py:1-500]().
*   **APOC Requirement**: MongoDB-style metadata filtering (e.g., `$in`, `$gt`) requires the APOC plugin to be installed on the Neo4j server [src/neo4j_agent_memory/memory/short_term.py:47-184]().

**Sources:** [tests/integration/test_queries_neo4j.py:102-145](), [src/neo4j_agent_memory/memory/short_term.py:47-184]()

---

