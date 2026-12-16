<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · page 6 Integrations · fetched 2026-11-22 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/modules/ROOT/images/diagrams/excalidraw/adk-memory-service.excalidraw](docs/modules/ROOT/images/diagrams/excalidraw/adk-memory-service.excalidraw)
- [docs/modules/ROOT/pages/explanation/framework-comparison.adoc](docs/modules/ROOT/pages/explanation/framework-comparison.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/aws-bedrock-embeddings.adoc](docs/modules/ROOT/pages/how-to/integrations/aws-bedrock-embeddings.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/aws-hybrid-memory.adoc](docs/modules/ROOT/pages/how-to/integrations/aws-hybrid-memory.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/aws-strands.adoc](docs/modules/ROOT/pages/how-to/integrations/aws-strands.adoc)
- [docs/modules/ROOT/pages/how-to/integrations/index.adoc](docs/modules/ROOT/pages/how-to/integrations/index.adoc)
- [docs/modules/ROOT/pages/reference/environment-variables.adoc](docs/modules/ROOT/pages/reference/environment-variables.adoc)
- [docs/modules/ROOT/pages/tutorials/strands-agent-quickstart.adoc](docs/modules/ROOT/pages/tutorials/strands-agent-quickstart.adoc)
- [docs/product-improvements.adoc](docs/product-improvements.adoc)
- [examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py](examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py)
- [examples/full-stack-chat-agent/README.md](examples/full-stack-chat-agent/README.md)
- [examples/lennys-memory/README.md](examples/lennys-memory/README.md)

</details>



The `neo4j-agent-memory` library is designed to be framework-agnostic at its core, but it provides a robust suite of integrations to bridge the gap between popular AI agent frameworks and the Neo4j-backed memory architecture [README.md:25-26](). These integrations allow developers to add persistent, graph-native memory to existing agents with minimal code changes.

This page provides a high-level overview of the available integrations and the Model Context Protocol (MCP) server.

## Model Context Protocol (MCP) Server

The repository includes a built-in MCP server that allows any MCP-compatible AI assistant (such as Claude Desktop, Claude Code, or Cursor) to use Neo4j as a persistent memory backend [README.md:35-37]().

The server exposes 16 specialized tools across "core" and "extended" profiles, enabling agents to search context, manage entities, and track reasoning traces directly through the protocol [CLAUDE.md:101-102](). It supports multiple transport layers, including `stdio`, `SSE`, and `HTTP` [CLAUDE.md:101-101]().

For deployment options, tool definitions, and session strategies, see **[MCP Server](#6.1)**.

## Framework Adapters

Official adapters are provided for the most common Python-based agent frameworks. These adapters map framework-specific abstractions (like LangChain's `BaseChatMemory` or LlamaIndex's `BaseMemory`) to the `MemoryClient`'s three-layer architecture [docs/modules/ROOT/pages/how-to/integrations/index.adoc:7-8]().

### Supported Frameworks
*   **LangChain**: Provides `Neo4jAgentMemory` and `Neo4jMemoryRetriever` for chains and RAG pipelines [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:15-25]().
*   **PydanticAI**: Uses `MemoryDependency` for modern type-safe dependency injection and automatic reasoning trace recording [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:17-62]().
*   **LlamaIndex**: Offers `Neo4jLlamaIndexMemory` with native `TextNode` support for RAG applications [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:18-27]().
*   **CrewAI**: Enables shared memory across multi-agent systems via `Neo4jCrewMemory` [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:19-73]().
*   **OpenAI Agents SDK**: Provides `Neo4jOpenAIMemory` and OpenAI-format function tools [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:20-38]().
*   **AWS Strands**: Integrates via `context_graph_tools()` to provide Bedrock-powered agents with graph memory [docs/modules/ROOT/pages/how-to/integrations/aws-strands.adoc:67-75]().

For implementation details and quick-start examples for each framework, see **[Framework Integrations](#6.2)**.

## Cloud Ecosystem Integrations

### Google Cloud (ADK)
The Google Agent Development Kit (ADK) integration centers around the `Neo4jMemoryService` [docs/modules/ROOT/pages/how-to/integrations/google-cloud.adoc:144-146](). It is specifically designed to work with Vertex AI embeddings and provides seamless session ingestion from Google's agent framework [examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py:57-64]().

For details on the `Neo4jMemoryService` and Vertex AI pipeline, see **[Google ADK Integration](#6.3)**.

### Microsoft Agent Framework
This integration provides `Neo4jMicrosoftMemory` and a specialized `Neo4jContextProvider` [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:214-219](). It uniquely leverages Neo4j's Graph Data Science (GDS) capabilities for advanced context retrieval, such as PageRank-based importance and similarity paths [docs/modules/ROOT/pages/explanation/framework-comparison.adoc:51-58]().

For details on the `Neo4jChatMessageStore` and GDS-enhanced memory, see **[Microsoft Agent Framework Integration](#6.4)**.

## Integration Architecture

The following diagram illustrates how the `MemoryIntegration` convenience layer acts as a unified interface for various framework-specific adapters.

### Diagram: Framework Integration Flow
```mermaid
graph TD
    subgraph "Agent Framework Space"
        [LangChain_Agent] --> |"Neo4jAgentMemory"| MI["MemoryIntegration"]
        [PydanticAI_Agent] --> |"MemoryDependency"| MI
        [LlamaIndex_Agent] --> |"Neo4jLlamaIndexMemory"| MI
        [Strands_Agent] --> |"context_graph_tools"| MI
    end

    subgraph "Library Core Space"
        MI --> |"manages"| MC["MemoryClient"]
        MC --> |"writes"| STM["ShortTermMemory"]
        MC --> |"writes"| LTM["LongTermMemory"]
        MC --> |"writes"| RM["ReasoningMemory"]
    end

    subgraph "Data Entity Space"
        STM --> |"Cypher"| N_MSG[":Message"]
        LTM --> |"Cypher"| N_ENT[":Entity"]
        RM --> |"Cypher"| N_STEP[":ReasoningStep"]
    end
```
**Sources:** [src/neo4j_agent_memory/integration.py:1-20](), [src/neo4j_agent_memory/integrations/langchain/__init__.py:1-10](), [src/neo4j_agent_memory/integrations/pydantic_ai/__init__.py:1-10](), [CLAUDE.md:152-159]()

### Diagram: Google ADK Service Mapping
This diagram maps the Google ADK interface to the underlying library components used in the `FinancialMemoryService`.

```mermaid
graph LR
    subgraph "Natural Language / ADK Space"
        User["User Message"] --> ADK_S["Neo4jMemoryService"]
        ADK_S --> |"search_memory()"| Context["Context Window"]
    end

    subgraph "Code Entity Space"
        ADK_S --> |"wraps"| MC["MemoryClient"]
        MC --> |"uses"| VEP["VertexAIEmbeddingProvider"]
        MC --> |"config"| EC["ExtractionConfig"]
        ADK_S --> |"calls"| LTM["LongTermMemory.add_entity"]
    end
```
**Sources:** [examples/financial-services-advisor/google-cloud-financial-advisor/backend/src/services/memory_service.py:17-107](), [src/neo4j_agent_memory/integrations/google_adk/__init__.py:1-20]()

---

