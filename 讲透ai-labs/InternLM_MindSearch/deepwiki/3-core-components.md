<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)
- [mindsearch/app.py](mindsearch/app.py)
- [mindsearch/terminal.py](mindsearch/terminal.py)

</details>



This document provides a detailed explanation of the core components that make up the MindSearch framework. MindSearch is a system that uses AI agents to perform web searches by mimicking human thought processes. This page focuses on the internal architecture and key components that enable MindSearch's functionality.

For getting started with MindSearch, see [Getting Started](#2). For API reference information, see [API Reference](#4).

## Component Overview

MindSearch is built around several key components that work together to process user queries, perform web searches, and generate comprehensive responses:

```mermaid
graph TD
    subgraph "Core Components"
        MindSearchAgent["MindSearchAgent"]
        WebSearchGraph["WebSearchGraph"]
        LLMInterface["LLM Interface"]
        SearchIntegration["Search Engine Integration"]
    end

    MindSearchAgent --> WebSearchGraph
    MindSearchAgent --> LLMInterface
    WebSearchGraph --> SearchIntegration
    LLMInterface --> ModelImplementations["Model Implementations"]
    SearchIntegration --> SearchEngines["Search Engines"]

    ModelImplementations --> InternLM["InternLM"]
    ModelImplementations --> GPT["GPT-4"]
    ModelImplementations --> OtherLLMs["Other LLMs"]

    SearchEngines --> DDG["DuckDuckGo"]
    SearchEngines --> Bing["Bing Search"]
    SearchEngines --> Brave["Brave Search"]
    SearchEngines --> Google["Google Serper"]
    SearchEngines --> Tencent["Tencent Search"]
```

Sources:
- [mindsearch/agent/mindsearch_agent.py:55-132]()
- [mindsearch/agent/__init__.py:28-82]()

## MindSearchAgent

The `MindSearchAgent` is the central component of the MindSearch system, coordinating the interaction between language models, search functionalities, and response generation.

### Architecture

```mermaid
classDiagram
    class MindSearchAgent {
        +WebSearchGraph.SEARCHER_CONFIG
        +summary_prompt
        +action: ExecutionAction
        +forward(message, session_id, **kwargs)
    }

    class AsyncMindSearchAgent {
        +WebSearchGraph.SEARCHER_CONFIG
        +summary_prompt
        +action: ExecutionAction
        +forward(message, session_id, **kwargs)
    }

    StreamingAgentForInternLM <|-- MindSearchAgent
    AsyncStreamingAgentForInternLM <|-- AsyncMindSearchAgent
```

Sources:
- [mindsearch/agent/mindsearch_agent.py:55-68]()
- [mindsearch/agent/mindsearch_agent.py:133-147]()

### Functionality

The `MindSearchAgent` performs several key functions:

1. **Query Processing**: Receiving user queries and processing them
2. **Search Graph Management**: Using the `WebSearchGraph` to decompose complex queries into simpler sub-questions
3. **LLM Integration**: Interacting with language models to interpret search results and generate responses
4. **Reference Management**: Tracking and formatting references to search results

The agent supports both synchronous and asynchronous operation modes through the `MindSearchAgent` and `AsyncMindSearchAgent` classes respectively.

#### Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent as MindSearchAgent
    participant Graph as WebSearchGraph
    participant LLM
    participant Search as Search Engine

    User->>Agent: Submit Query
    Agent->>Graph: Create Root Node
    
    loop Query Processing
        Agent->>LLM: Generate Sub-Questions
        LLM-->>Agent: Sub-Questions
        Agent->>Graph: Add Question Node
        Graph->>Search: Perform Search
        Search-->>Graph: Search Results
        Graph-->>Agent: Return Results
        Agent->>LLM: Process Results
    end
    
    Agent->>LLM: Generate Final Response
    LLM-->>Agent: Final Response with References
    Agent-->>User: Return Response
```

Sources:
- [mindsearch/agent/mindsearch_agent.py:69-130]()
- [mindsearch/agent/mindsearch_agent.py:149-210]()

## WebSearchGraph

The `WebSearchGraph` is a specialized data structure that manages the decomposition of complex queries into simpler sub-questions, forming a graph-like structure.

### Structure

```mermaid
classDiagram
    class WebSearchGraph {
        +SEARCHER_CONFIG
        +is_async
        +nodes: Dict
        +adjacency_list: Dict
        +add_root_node(node_content, node_name)
        +add_node(node_name, node_content)
        +add_response_node(node_name)
        +add_edge(start_node, end_node)
        +reset()
        +node(node_name)
    }

    class ExecutionAction {
        +run(content, local_dict, global_dict, streaming)
    }

    WebSearchGraph -- ExecutionAction
```

Sources:
- [mindsearch/agent/mindsearch_agent.py:10]()
- [mindsearch/agent/mindsearch_agent.py:64-67]()

### Graph Components

The WebSearchGraph consists of:

1. **Nodes**: Representing questions or sub-questions
   - Root Node: The original user query
   - Question Nodes: Sub-questions derived from the original query
   - Response Node: The final response to the query

2. **Edges**: Representing relationships between questions
   - Parent-Child: Indicating that one question derives from another
   - Sibling: Indicating related questions

3. **Search Operations**: Each question node can trigger a web search to gather information

Sources:
- [mindsearch/agent/mindsearch_probe.py:169-209]()

## Language Model Integration

MindSearch supports various language models through a flexible integration system.

### Supported Models

```mermaid
graph TD
    LLMInterface["LLM Interface"]
    
    LLMInterface --> Local["Local Models"]
    LLMInterface --> Cloud["Cloud Models"]
    
    Local --> InternLMServer["InternLM Server"]
    Local --> InternLMHF["InternLM HuggingFace"]
    
    Cloud --> GPT4["GPT-4"]
    Cloud --> InternLMSilicon["InternLM Silicon"]
    Cloud --> Qwen["Qwen"]
    
    classDef modelNode stroke-width:2px
    class InternLMServer,GPT4,InternLMHF,InternLMSilicon,Qwen modelNode
```

Sources:
- [mindsearch/agent/__init__.py:25-44]()
- [mindsearch/terminal.py:25-36]()

### LLM Configuration

The language model integration is configured through the `init_agent` function, which:

1. Sets up the appropriate LLM based on the specified model format
2. Configures async or sync mode operation
3. Applies model-specific parameters like temperature and top_p

The system uses the configured LLM for:
- Query decomposition and analysis
- Search result interpretation
- Final response generation

Sources:
- [mindsearch/agent/__init__.py:28-44]()
- [mindsearch/terminal.py:25-36]()

## Search Engine Integration

MindSearch integrates with multiple search engines to provide comprehensive search capabilities.

### Search Engine Configuration

```mermaid
graph TD
    WebBrowserAction["WebBrowser/AsyncWebBrowser"]
    
    WebBrowserAction --> DDG["DuckDuckGo"]
    WebBrowserAction --> Bing["BingSearch"]
    WebBrowserAction --> Brave["BraveSearch"]
    WebBrowserAction --> Google["GoogleSerper"]
    WebBrowserAction --> Tencent["TencentSearch"]
    
    subgraph "Configuration Parameters"
        topk["topk: 6"]
        api_key["api_key"]
        secret_id["secret_id"]
        secret_key["secret_key"]
    end
    
    Tencent --> secret_id
    Tencent --> secret_key
    DDG --> api_key
    Bing --> api_key
    Brave --> api_key
    Google --> api_key
    
    WebBrowserAction --> topk
```

The search engine integration is configured through:
1. Selection of a search engine type
2. Configuration of API keys or secrets
3. Setting search parameters like topk (number of results)

Sources:
- [mindsearch/agent/__init__.py:47-58]()
- [mindsearch/terminal.py:37]()

## Component Interaction Flow

The following diagram shows how the components interact during a typical query processing flow:

```mermaid
sequenceDiagram
    participant User
    participant FastAPI as "FastAPI Backend"
    participant MSAgent as "MindSearchAgent"
    participant WSGraph as "WebSearchGraph"
    participant LLM
    participant Search as "Search Engine"
    
    User->>FastAPI: Submit Query (POST /solve)
    FastAPI->>MSAgent: Process Query
    
    MSAgent->>WSGraph: Create Root Node
    
    loop Query Processing
        MSAgent->>LLM: Generate Question
        LLM-->>MSAgent: Sub-question
        MSAgent->>WSGraph: Add Node(sub-question)
        WSGraph->>Search: Perform Search
        Search-->>WSGraph: Return Results
        WSGraph-->>MSAgent: Search Results
        MSAgent->>LLM: Analyze Results
    end
    
    MSAgent->>WSGraph: Add Response Node
    MSAgent->>LLM: Generate Final Response
    LLM-->>MSAgent: Final Response with References
    MSAgent-->>FastAPI: Return Structured Response
    FastAPI-->>User: Stream Response (SSE)
```

Sources:
- [mindsearch/app.py:82-168]()
- [mindsearch/agent/mindsearch_agent.py:69-130]()

## Reference Management

MindSearch implements a reference tracking system to ensure that all information in the final response can be traced back to its source:

1. References from search results are collected during the search process
2. The agent incorporates references when generating the final response
3. The frontend displays these references with links to the original sources

This is implemented through the following functions in the `MindSearchAgent`:

- `_update_ref`: Updates reference IDs to ensure they are unique and sequential
- `_generate_references_from_graph`: Extracts references from the search graph for inclusion in the final response

Sources:
- [mindsearch/agent/mindsearch_agent.py:14-52]()

## Synchronous vs. Asynchronous Operation

MindSearch supports both synchronous and asynchronous operation modes:

| Feature | Synchronous Mode | Asynchronous Mode |
|---------|------------------|-------------------|
| Class | `MindSearchAgent` | `AsyncMindSearchAgent` |
| Web Search | Sequential | Concurrent |
| Processing | Blocking | Non-blocking |
| Use Case | Simple queries, debugging | Production, complex queries |
| Method Signature | `forward(message, session_id, **kwargs)` | `async forward(message, session_id, **kwargs)` |

The synchronous mode processes one operation at a time, while the asynchronous mode allows concurrent processing of operations, improving performance for complex queries.

Sources:
- [mindsearch/agent/mindsearch_agent.py:55-132]()
- [mindsearch/agent/mindsearch_agent.py:133-210]()
- [mindsearch/app.py:81-168]()

## API Integration

The MindSearch core components are exposed through a FastAPI backend that:

1. Receives user queries via HTTP POST requests to the `/solve` endpoint
2. Initializes the appropriate agent based on configuration
3. Processes the query using the agent
4. Returns the results as Server-Sent Events (SSE) for real-time streaming

The API handles both synchronous and asynchronous agent types, with the mode determined by the `--asy` command-line flag.

Sources:
- [mindsearch/app.py:17-27]()
- [mindsearch/app.py:171]()

By leveraging these core components, MindSearch creates a powerful system for AI-assisted web search that can decompose complex queries, gather information from multiple sources, and generate comprehensive responses with references.

---

