<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/quickstart/quickstart_falkordb.py](examples/quickstart/quickstart_falkordb.py)
- [examples/quickstart/quickstart_neo4j.py](examples/quickstart/quickstart_neo4j.py)
- [examples/quickstart/quickstart_neptune.py](examples/quickstart/quickstart_neptune.py)
- [examples/quickstart/requirements.txt](examples/quickstart/requirements.txt)
- [graphiti_core/decorators.py](graphiti_core/decorators.py)
- [graphiti_core/search/search_filters.py](graphiti_core/search/search_filters.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_handle_multiple_group_ids.py](tests/test_handle_multiple_group_ids.py)
- [uv.lock](uv.lock)

</details>



This guide walks you through installing Graphiti, configuring your environment, and performing your first episode ingestion and search queries. For detailed information about the underlying architecture, see [System Architecture](). For advanced search capabilities and temporal filtering, see [SearchFilters and Temporal Queries]().

## Prerequisites

Before installing Graphiti, ensure you have the following:

### System Requirements

| Component | Requirement |
|-----------|-------------|
| **Python** | 3.10 or higher [pyproject.toml:12]() |
| **Graph Database** | Neo4j 5.26+, FalkorDB 1.1.2+, Kuzu 0.11.3+, or Amazon Neptune [pyproject.toml:15, 31-33, 40]() |
| **LLM Access** | OpenAI API key (default provider) |
| **Optional LLMs** | Anthropic, Google Gemini, or Groq [pyproject.toml:28-30]() |

### Graph Database Setup

Choose one of the following database backends:

**Neo4j**: Install Neo4j Desktop for local development. The driver defaults to `bolt://localhost:7687` [examples/quickstart/quickstart_neo4j.py:49]().

**FalkorDB**: Run via Docker for instant setup [examples/quickstart/quickstart_falkordb.py:49]():
```bash
docker run -p 6379:6379 -p 3000:3000 -it --rm falkordb/falkordb:latest
```

**Kuzu**: Embedded database requiring no separate installation, though currently marked as deprecated [pyproject.toml:31-32]().

**Amazon Neptune**: Requires AWS setup with Neptune Database plus Amazon OpenSearch Serverless (AOSS) host for full-text and vector search [examples/quickstart/quickstart_neptune.py:48-58]().

Sources: [pyproject.toml:12-40](), [examples/quickstart/quickstart_falkordb.py:48-62](), [examples/quickstart/quickstart_neo4j.py:49-51](), [examples/quickstart/quickstart_neptune.py:48-58]()

## Installation

### Core Installation

Install the base `graphiti-core` package using `pip` or `uv`:

```bash
pip install graphiti-core
```

### Database-Specific Installation

Install with database-specific extras depending on your chosen backend [pyproject.toml:31-40]():

```bash
# FalkorDB support
pip install graphiti-core[falkordb]

# FalkorDB Lite (Python 3.12+)
pip install graphiti-core[falkordblite]

# Amazon Neptune support
pip install graphiti-core[neptune]
```

### LLM Provider Installation

Install optional LLM provider dependencies as needed [pyproject.toml:28-30]():

```bash
# Anthropic Claude support
pip install graphiti-core[anthropic]

# Google Gemini support
pip install graphiti-core[google-genai]

# Groq support
pip install graphiti-core[groq]
```

**Installation Flow with Package Dependencies**

```mermaid
flowchart TB
    ["Install [pip install graphiti-core]"] --> ["CoreDeps [Core Dependencies: pydantic, neo4j, openai, tenacity, numpy, python-dotenv, posthog]"]
    
    ["Install [pip install graphiti-core]"] -.-> ["OptFalkor [[falkordb] extra]"]
    ["Install [pip install graphiti-core]"] -.-> ["OptKuzu [[kuzu] extra]"]
    ["Install [pip install graphiti-core]"] -.-> ["OptNeptune [[neptune] extra]"]
    ["Install [pip install graphiti-core]"] -.-> ["OptAnthropic [[anthropic] extra]"]
    ["Install [pip install graphiti-core]"] -.-> ["OptGemini [[google-genai] extra]"]
    ["Install [pip install graphiti-core]"] -.-> ["OptGroq [[groq] extra]"]
    
    ["OptFalkor [[falkordb] extra]"] --> ["FalkorPkg [falkordb>=1.1.2]"]
    ["OptKuzu [[kuzu] extra]"] --> ["KuzuPkg [kuzu>=0.11.3]"]
    ["OptNeptune [[neptune] extra]"] --> ["NeptunePkg [langchain-aws, opensearch-py, boto3]"]
    ["OptAnthropic [[anthropic] extra]"] --> ["AnthropicPkg [anthropic>=0.49.0]"]
    ["OptGemini [[google-genai] extra]"] --> ["GeminiPkg [google-genai>=1.62.0]"]
    ["OptGroq [[groq] extra]"] --> ["GroqPkg [groq>=0.2.0]"]
```

Sources: [pyproject.toml:13-21](), [pyproject.toml:27-41]()

## Environment Configuration

### Required Environment Variables

Set the following environment variable for OpenAI (the default provider):

```bash
export OPENAI_API_KEY=your_openai_api_key
```

### Optional Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SEMAPHORE_LIMIT` | - | Max concurrent LLM operations |
| `NEO4J_URI` | `bolt://localhost:7687` | Neo4j connection URI [examples/quickstart/quickstart_neo4j.py:49]() |
| `NEO4J_USER` | `neo4j` | Neo4j username [examples/quickstart/quickstart_neo4j.py:50]() |
| `NEO4J_PASSWORD` | `password` | Neo4j password [examples/quickstart/quickstart_neo4j.py:51]() |
| `FALKORDB_HOST` | `localhost` | FalkorDB host [examples/quickstart/quickstart_falkordb.py:61]() |
| `NEPTUNE_HOST` | - | Neptune endpoint [examples/quickstart/quickstart_neptune.py:49]() |
| `AOSS_HOST` | - | Amazon OpenSearch Serverless host [examples/quickstart/quickstart_neptune.py:51]() |

Sources: [examples/quickstart/quickstart_falkordb.py:59-62](), [examples/quickstart/quickstart_neo4j.py:49-51](), [examples/quickstart/quickstart_neptune.py:49-51]()

## Initializing Graphiti

### Basic Initialization with Neo4j

The `Graphiti` class is the main entry point. Initialize it with database credentials [examples/quickstart/quickstart_neo4j.py:67]():

```python
from graphiti_core import Graphiti

# Defaults to Neo4jDriver if URI is provided
graphiti = Graphiti(
    uri="bolt://localhost:7687",
    user="neo4j",
    password="password"
)
```

**Graphiti Initialization Architecture**

```mermaid
flowchart LR
    ["UserCode [User Code]"] --> ["GraphitiInit [Graphiti Object]"]
    
    subgraph ClientLayer ["Client Layer Instances"]
        ["LLMClient [llm_client: LLMClient]"]
        ["EmbedderClient [embedder: EmbedderClient]"]
        ["DriverInst [graph_driver: GraphDriver]"]
    end
    
    subgraph ExternalAPIs ["External APIs"]
        ["OpenAIAPI [OpenAI API]"]
        ["Neo4jDB [Neo4j Database]"]
    end
    
    ["GraphitiInit [Graphiti Object]"] --> ["LLMClient [llm_client: LLMClient]"]
    ["GraphitiInit [Graphiti Object]"] --> ["EmbedderClient [embedder: EmbedderClient]"]
    ["GraphitiInit [Graphiti Object]"] --> ["DriverInst [graph_driver: GraphDriver]"]
    
    ["LLMClient [llm_client: LLMClient]"] --> ["OpenAIAPI [OpenAI API]"]
    ["EmbedderClient [embedder: EmbedderClient]"] --> ["OpenAIAPI [OpenAI API]"]
    ["DriverInst [graph_driver: GraphDriver]"] --> ["Neo4jDB [Neo4j Database]"]
```

Sources: [examples/quickstart/quickstart_neo4j.py:67](), [graphiti_core/decorators.py:22-24]()

### Alternative Database Drivers

#### FalkorDB Initialization
```python
from graphiti_core.driver.falkordb_driver import FalkorDriver
# FalkorDriver initialization
falkor_driver = FalkorDriver(host="localhost", port="6379")
graphiti = Graphiti(graph_driver=falkor_driver)
```

Sources: [examples/quickstart/quickstart_falkordb.py:75-84]()

## Your First Episode Ingestion

### Understanding Episodes

An episode is a discrete unit of information. Graphiti supports `EpisodeType.text` and `EpisodeType.json` [examples/quickstart/quickstart_falkordb.py:102, 118](). When ingested, Graphiti extracts entities and relationships while maintaining temporal context.

**Episode Ingestion Flow**

```mermaid
flowchart TB
    ["UserEpisode [Episode Content]"] --> ["AddEpisodeMethod [Graphiti.add_episode]"]
    
    subgraph Pipeline ["Episode Processing Pipeline"]
        ["CreateEpisode [Create EpisodicNode]"]
        ["ExtractNodes [Node Extraction]"]
        ["ExtractEdges [Edge Extraction]"]
    end
    
    ["AddEpisodeMethod [Graphiti.add_episode]"] --> ["CreateEpisode [Create EpisodicNode]"]
    ["CreateEpisode [Create EpisodicNode]"] --> ["ExtractNodes [Node Extraction]"]
    ["CreateEpisode [Create EpisodicNode]"] --> ["ExtractEdges [Edge Extraction]"]
```

Sources: [examples/quickstart/quickstart_falkordb.py:134-143](), [graphiti_core/nodes.py:28]()

### Adding a Text Episode

```python
from datetime import datetime, timezone
from graphiti_core.nodes import EpisodeType

await graphiti.add_episode(
    name="Meeting Notes",
    episode_body="Kamala Harris is the Attorney General of California.",
    source=EpisodeType.text,
    source_description="podcast transcript",
    reference_time=datetime.now(timezone.utc),
)
```

Sources: [examples/quickstart/quickstart_falkordb.py:135-143](), [graphiti_core/nodes.py:28]()

## Your First Search Query

### Basic Edge Search

By default, `search()` performs a hybrid search combining semantic similarity and BM25 retrieval to find relationships (edges) [examples/quickstart/quickstart_falkordb.py:157]().

```python
results = await graphiti.search('Who was the California Attorney General?')

for result in results:
    print(f'Fact: {result.fact}')
    if hasattr(result, 'valid_at') and result.valid_at:
        print(f'Valid from: {result.valid_at}')
```

Sources: [examples/quickstart/quickstart_falkordb.py:157-168]()

### Node Search

To search for nodes (entities) instead of edges, use the `NODE_HYBRID_SEARCH_RRF` recipe [examples/quickstart/quickstart_falkordb.py:29]():

```python
from graphiti_core.search.search_config_recipes import NODE_HYBRID_SEARCH_RRF

node_results = await graphiti.search(
    'Gavin Newsom', 
    config=NODE_HYBRID_SEARCH_RRF
)
```

Sources: [examples/quickstart/quickstart_falkordb.py:29]()

### Center Node Reranking

You can rerank results based on graph distance from a specific node UUID to find contextually related facts [examples/quickstart/quickstart_falkordb.py:178-184]():

```python
# Use the source node UUID from a previous result to find related facts
center_uuid = results[0].source_node_uuid

reranked = await graphiti.search(
    'California politics', 
    center_node_uuid=center_uuid
)
```

Sources: [examples/quickstart/quickstart_falkordb.py:177-184]()

## Multi-Tenancy and Group IDs

For FalkorDB, Graphiti supports multi-tenancy via `group_ids`. The `@handle_multiple_group_ids` decorator ensures that queries are routed to the correct graph instance [graphiti_core/decorators.py:29-38]().

```python
# Search across specific tenant graphs in FalkorDB
results = await graphiti.search(
    "query text", 
    group_ids=["tenant_a", "tenant_b"]
)
```

Sources: [graphiti_core/decorators.py:29-116](), [tests/test_handle_multiple_group_ids.py:55-92]()

## Next Steps

1. **Community Detection**: Build global summaries with `await graphiti.build_communities()` [examples/quickstart/quickstart_neptune.py:140]().
2. **Temporal Filtering**: Use `SearchFilters` to query specific time ranges using `valid_at` or `invalid_at` [graphiti_core/search/search_filters.py:55-67]().
3. **Database Maintenance**: Initialize indices and constraints using `await graphiti.build_indices_and_constraints()` [examples/quickstart/quickstart_neptune.py:79]().

Sources: [examples/quickstart/quickstart_neptune.py:140](), [graphiti_core/search/search_filters.py:55-67](), [examples/quickstart/quickstart_neptune.py:79]()

---

