<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 11 Examples and Use Cases · fetched 2026-11-18 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ecommerce/runner.py](examples/ecommerce/runner.py)
- [examples/quickstart/quickstart_falkordb.py](examples/quickstart/quickstart_falkordb.py)
- [examples/quickstart/quickstart_neo4j.py](examples/quickstart/quickstart_neo4j.py)
- [examples/wizard_of_oz/runner.py](examples/wizard_of_oz/runner.py)
- [graphiti_core/decorators.py](graphiti_core/decorators.py)
- [mcp_server/tests/test_async_operations.py](mcp_server/tests/test_async_operations.py)
- [mcp_server/tests/test_comprehensive_integration.py](mcp_server/tests/test_comprehensive_integration.py)
- [tests/test_handle_multiple_group_ids.py](tests/test_handle_multiple_group_ids.py)

</details>



This page provides practical examples and common usage patterns for Graphiti. It covers basic operations, provider configurations, and integration patterns to help you get started quickly and understand how to apply Graphiti to real-world scenarios.

For detailed step-by-step tutorials, see:
- **Quickstart Tutorial** ([Quickstart Tutorial](#11.1)) — Walk through the quickstart example including setup, adding episodes, and performing searches with both Neo4j and FalkorDB backends.
- **AI Agent Integration Patterns** ([AI Agent Integration Patterns](#11.2)) — Show patterns for integrating Graphiti with AI agents via MCP, including Cursor, Claude Desktop, and VS Code examples, plus LangGraph agent integration.
- **Podcast Processing Example** ([Podcast Processing Example](#11.3)) — Demonstrate processing podcast transcripts with entity extraction, relationship building, and semantic search.

For advanced feature usage, refer to:
- **Custom Entity Types** ([Custom Entity Types and Attributes](#10.3)) — Defining custom entity schemas using Pydantic models.
- **Search Configuration** ([Search Configuration and Tuning](#10.2)) — Tuning search methods and reranking strategies.
- **Provider Configuration** ([Provider Configuration](#9.3)) — Detailed setup for various LLM and database providers.

## Common Use Cases

Graphiti supports several primary use cases:

| Use Case | Description | Key Features |
|----------|-------------|--------------|
| **AI Agent Memory** | Persistent knowledge graphs for conversational agents | Episode chains, temporal queries, hybrid search |
| **Document Processing** | Extract entities and relationships from documents | Batch processing, JSON ingestion, structured extraction |
| **Real-time Data Integration** | Continuous graph updates from live data streams | Incremental updates, deduplication, temporal tracking |
| **Enterprise Knowledge Management** | Build searchable knowledge bases from business data | Community detection, custom entity types, multi-source integration |
| **Research and Analysis** | Track evolving relationships over time | Point-in-time queries, invalidation handling, historical analysis |

**Sources:** [examples/quickstart/quickstart_neo4j.py:73-77](), [examples/quickstart/quickstart_falkordb.py:90-94](), [examples/ecommerce/runner.py:60-83]()

---

## Basic Usage Patterns

### Initializing Graphiti with Default Configuration

The simplest Graphiti setup uses Neo4j or FalkorDB. The `Graphiti` class handles the orchestration of the underlying drivers and clients.

```python
from graphiti_core import Graphiti
from graphiti_core.driver.falkordb_driver import FalkorDriver

# Initialize with FalkorDB connection
falkor_driver = FalkorDriver(
    host='localhost', port='6379'
)
graphiti = Graphiti(graph_driver=falkor_driver)
```

**Sources:** [examples/quickstart/quickstart_falkordb.py:75-84](), [examples/quickstart/quickstart_neo4j.py:67-67]()

### Episode Ingestion Workflow

This diagram bridges the Natural Language input to the internal Code Entity Space during the ingestion process, showing how high-level calls map to internal operations.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        TEXT["episode_body: str"]
        META["name, source, reference_time"]
    end
    
    subgraph "Graphiti Core API"
        ADD_EP["Graphiti.add_episode()"]
        ADD_BULK["Graphiti.add_episode_bulk()"]
    end
    
    subgraph "Code Entity Space (Processing)"
        EXTRACT["LLMClient.generate_response()<br/>(Node/Edge Extraction)"]
        RESOLVE["EntityNodeOperations.resolve_nodes()<br/>EntityEdgeOperations.resolve_edges()"]
        EMBED["EmbedderClient.create()<br/>(Vector Generation)"]
        PERSIST["EpisodeNodeOperations.create()<br/>EntityEdgeOperations.create_many()"]
    end
    
    subgraph "Database Driver Space"
        DRIVER["GraphDriver (Neo4j/Falkor/Neptune)"]
        NODES["EntityNode<br/>EpisodicNode"]
        EDGES["EntityEdge<br/>EpisodicEdge"]
    end
    
    TEXT --> ADD_EP
    META --> ADD_EP
    ADD_EP --> ADD_BULK
    ADD_BULK --> EXTRACT
    EXTRACT --> RESOLVE
    RESOLVE --> EMBED
    EMBED --> PERSIST
    PERSIST --> DRIVER
    DRIVER --> NODES
    DRIVER --> EDGES
```

**Sources:** [examples/quickstart/quickstart_neo4j.py:118-126](), [graphiti_core/decorators.py:29-53](), [examples/ecommerce/runner.py:75-83]()

### Adding Episodes

Graphiti supports various episode types, including raw text and structured JSON. Use `EpisodeType` to specify the format.

```python
from datetime import datetime, timezone
from graphiti_core.nodes import EpisodeType

# Add a text episode
await graphiti.add_episode(
    name="Freakonomics Radio 0",
    episode_body="Kamala Harris is the Attorney General of California.",
    source=EpisodeType.text,
    source_description="podcast transcript",
    reference_time=datetime.now(timezone.utc)
)

# Add a JSON-format episode
await graphiti.add_episode(
    name="Freakonomics Radio 2", 
    episode_body='{"name": "Gavin Newsom", "position": "Governor"}',
    source=EpisodeType.json,
    source_description="podcast metadata",
    reference_time=datetime.now(timezone.utc)
)
```

**Sources:** [examples/quickstart/quickstart_falkordb.py:98-143](), [examples/quickstart/quickstart_neo4j.py:81-126](), [examples/ecommerce/runner.py:114-120]()

### Searching the Graph

The search system uses hybrid retrieval to find relevant nodes and edges, often involving a `center_node_uuid` for reranking based on graph proximity.

```mermaid
flowchart LR
    subgraph "Search Input"
        QUERY["query: str"]
        CONFIG["SearchConfig"]
        CENTER["center_node_uuid: str"]
    end
    
    subgraph "Graphiti Search Engine"
        SEARCH["Graphiti.search()"]
        RERANK["Reranker (Node Distance/Cross-Encoder)"]
    end
    
    subgraph "Code Entity Results"
        RESULTS["SearchResults (List[EntityEdge])"]
    end
    
    QUERY --> SEARCH
    CONFIG --> SEARCH
    CENTER --> SEARCH
    SEARCH --> RERANK
    RERANK --> RESULTS
```

**Sources:** [examples/quickstart/quickstart_neo4j.py:138-171](), [graphiti_core/decorators.py:76-80](), [mcp_server/tests/test_async_operations.py:164-173]()

```python
# Basic hybrid search
results = await graphiti.search('Who was the California Attorney General?')

# Search with reranking based on graph distance to a center node
if results:
    center_node_uuid = results[0].source_node_uuid
    reranked_results = await graphiti.search(
        'Who was the California Attorney General?', 
        center_node_uuid=center_node_uuid
    )
```

**Sources:** [examples/quickstart/quickstart_neo4j.py:140-171](), [examples/quickstart/quickstart_falkordb.py:157-188]()

---

## Provider Configuration Examples

### Database Backend Options

Graphiti abstracts database operations through the `GraphDriver` interface. The `Graphiti` class can be initialized directly with a specific driver.

```python
# Neo4j Driver
from graphiti_core import Graphiti
graphiti = Graphiti(neo4j_uri, neo4j_user, neo4j_password)

# FalkorDB Driver
from graphiti_core.driver.falkordb_driver import FalkorDriver
falkor_driver = FalkorDriver(host=falkor_host, port=falkor_port)
graphiti = Graphiti(graph_driver=falkor_driver)
```

**Sources:** [examples/quickstart/quickstart_falkordb.py:75-84](), [examples/quickstart/quickstart_neo4j.py:67-67](), [examples/ecommerce/runner.py:88-88]()

### Multi-group ID handling for FalkorDB
When using FalkorDB, Graphiti provides a `handle_multiple_group_ids` decorator [graphiti_core/decorators.py:29-38]() to manage operations across multiple graph namespaces (group IDs) concurrently. This decorator clones the driver for each specific database/group [graphiti_core/decorators.py:58-68](), ensuring that queries are routed to the correct graph instance. This is particularly useful in multi-tenant AI agent applications where sequential processing within a group is required [mcp_server/tests/test_async_operations.py:23-43]().

**Sources:** [graphiti_core/decorators.py:29-68](), [mcp_server/tests/test_async_operations.py:23-43](), [mcp_server/tests/test_async_operations.py:60-84]()

---

## Running the Examples

The quickstart examples demonstrate core functionality with different database backends:

```bash
# Run quickstart for Neo4j
python examples/quickstart/quickstart_neo4j.py

# Run quickstart for FalkorDB
python examples/quickstart/quickstart_falkordb.py

# Run E-commerce memory example
python examples/ecommerce/runner.py
```

The examples cover:
- Graph initialization and driver setup.
- Episode ingestion with mixed `EpisodeType.text`, `EpisodeType.message`, and `EpisodeType.json` content [examples/quickstart/quickstart_neo4j.py:81-126]().
- Hybrid search combining semantic similarity and BM25 retrieval [examples/quickstart/quickstart_falkordb.py:157-169]().
- Contextual reranking using `center_node_uuid` [examples/quickstart/quickstart_neo4j.py:161-171]().
- Integration with MCP for agentic memory, including asynchronous queue management [mcp_server/tests/test_async_operations.py:19-58]().

**Sources:** [examples/quickstart/quickstart_neo4j.py:57-181](), [examples/quickstart/quickstart_falkordb.py:65-198](), [examples/ecommerce/runner.py:86-92](), [mcp_server/tests/test_comprehensive_integration.py:151-170](), [mcp_server/tests/test_async_operations.py:19-58]()

---

For more detailed tutorials and integration patterns, see the sub-pages:
- [Quickstart Tutorial](#11.1) for step-by-step setup.
- [AI Agent Integration Patterns](#11.2) for MCP workflows.
- [Podcast Processing Example](#11.3) for bulk processing.

---

