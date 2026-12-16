<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



MindSearch is an open-source AI search engine framework that mimics human cognitive processes to perform web searches using AI agents. It leverages large language models (LLMs) to intelligently formulate search queries, process results, and synthesize comprehensive responses to user questions.

This document provides a high-level overview of the MindSearch system, its architecture, components, and key features. For detailed information about installation and getting started, see [Getting Started](#2); for in-depth documentation of components, see [Core Components](#3).

Sources: [README.md:16-18]()

## System Architecture

MindSearch follows a modular architecture that separates frontend interfaces, backend processing, and external service integration. The system consists of several key components that work together to process user queries and deliver comprehensive results.

```mermaid
graph TD
    User([User]) --> Frontend["Frontend Layer"]
    
    subgraph "Frontend Interfaces"
        Frontend --> React["React UI"]
        Frontend --> Gradio["Gradio UI"]
        Frontend --> Streamlit["Streamlit UI"]
        Frontend --> Terminal["Terminal Interface"]
    end
    
    Frontend --> |"HTTP/SSE"| Backend["FastAPI Backend"]
    
    subgraph "Backend Core"
        Backend --> Agent["MindSearchAgent"]
        Agent --> WSG["WebSearchGraph"]
        Agent --> LLMInterface["LLM Interface"]
        WSG --> WebSearcher["Web Searcher"]
    end
    
    subgraph "External Services"
        WebSearcher --> SearchEngines["Search Engines"]
        SearchEngines --> DDG["DuckDuckGoSearch"]
        SearchEngines --> Bing["BingSearch"]
        SearchEngines --> Brave["BraveSearch"]
        SearchEngines --> Google["GoogleSearch"]
        SearchEngines --> Tencent["TencentSearch"]
        
        LLMInterface --> LLMs["Language Models"]
        LLMs --> LocalModels["Local Models (InternLM)"]
        LLMs --> CloudModels["Cloud Models (GPT-4, etc.)"]
    end
```

Sources: [README.md:26-31](), [README.md:52-69]()

## Key Features

MindSearch offers several distinctive capabilities that set it apart from other AI search systems:

1. **Deep Knowledge Exploration**: Browses and processes hundreds of web pages to provide in-depth answers to complex queries.

2. **Transparent Reasoning Path**: Provides visibility into the AI's thinking process, search keywords, and information sources, enhancing the credibility and usability of responses.

3. **Dynamic Query Decomposition**: Breaks down complex queries into manageable sub-problems structured as a search graph, which is dynamically expanded based on search results.

4. **Multiple User Interfaces**: Supports various interfaces including React, Gradio, Streamlit, and a terminal interface for local debugging.

5. **Flexible Model Integration**: Works with both closed-source LLMs (e.g., GPT-4) and open-source models (optimized for InternLM2.5 series).

6. **Multiple Search Engine Support**: Integrates with various search engines including DuckDuckGo, Bing, Brave, Google Serper, and Tencent.

Sources: [README_zh-CN.md:20-25]()

## Query Processing Workflow

The following diagram illustrates how MindSearch processes a user query from submission to the final response:

```mermaid
sequenceDiagram
    participant User as "User"
    participant FrontEnd as "Frontend UI"
    participant API as "FastAPI Backend"
    participant Agent as "MindSearchAgent"
    participant LLM as "Language Model"
    participant WSG as "WebSearchGraph"
    participant Search as "Web Searcher"
    
    User->>FrontEnd: Submit query
    FrontEnd->>API: POST /solve
    API->>Agent: Process query
    
    loop Query Processing
        Agent->>LLM: Generate sub-questions
        LLM-->>Agent: Sub-questions
        Agent->>WSG: Add to search graph
        WSG->>Search: Execute search
        Search-->>WSG: Return results
        WSG-->>Agent: Update with results
        Agent->>LLM: Process information
        LLM-->>Agent: Updated knowledge
    end
    
    Agent->>LLM: Generate final answer
    LLM-->>Agent: Final response with references
    Agent-->>API: Return complete response
    API-->>FrontEnd: Stream response (SSE)
    FrontEnd-->>User: Display answer and search graph
```

Sources: [README.md:70-108]()

## Code Structure and Implementation

The MindSearch implementation centers around several key components in the codebase:

```mermaid
graph LR
    subgraph "Code Structure"
        App["mindsearch.app"]
        Terminal["mindsearch.terminal"]
        AgentPkg["mindsearch.agent"]
        Frontend["frontend/"]
    end
    
    App --> AgentPkg
    Terminal --> AgentPkg
    
    subgraph "Agent Package"
        AgentInit["agent/__init__.py"]
        Models["agent/models.py"]
        Searcher["agent/searcher.py"]
    end
    
    subgraph "Frontend"
        React["React/"]
        Gradio["mindsearch_gradio.py"]
        Streamlit["mindsearch_streamlit.py"]
    end
    
    AgentPkg --> AgentInit
    AgentPkg --> Models
    AgentPkg --> Searcher
    Frontend --> React
    Frontend --> Gradio
    Frontend --> Streamlit
```

Key code components:
- `mindsearch.app`: The FastAPI backend server implementation
- `mindsearch.agent`: Core package containing the MindSearch agent logic
- `agent/models.py`: Language model integration interfaces
- `agent/searcher.py`: Web search engine integration
- Frontend implementations in React, Gradio, and Streamlit

Sources: [README.md:94-108]()

## Supported Models and Search Engines

### Language Models

MindSearch supports various language models through a flexible integration interface:

| Model Type | Models | Configuration |
|------------|--------|---------------|
| Local Models | InternLM2.5 series | Requires local server setup |
| Cloud APIs | GPT-4, InternLM Silicon, Qwen | Requires API keys |

### Search Engines

The system integrates with multiple search engines:

| Search Engine | API Key Requirement | Notes |
|---------------|---------------------|-------|
| DuckDuckGoSearch | No API key required | Default option |
| BingSearch | Requires `WEB_SEARCH_API_KEY` | Bing API |
| BraveSearch | Requires `WEB_SEARCH_API_KEY` | Brave Search API |
| GoogleSearch | Requires `WEB_SEARCH_API_KEY` | Google Serper web search API |
| TencentSearch | Requires `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` | Tencent search API |

Sources: [README.md:110-128](), [README.md:52-69]()

## Deployment Options

MindSearch can be deployed in several ways:

1. **Direct Python Installation**: Run locally using Python, with instructions provided in the [Getting Started](#2) section.

2. **Docker Deployment**: Deploy using Docker containers for easier setup and isolation, with details in the [Docker Deployment](#6.2) section.

3. **MindSearch Docker Launcher (MSDL)**: A specialized tool for Docker deployment, documented in [MSDL](#6.3).

Sources: [README.md:25-43]()

## Research Background

MindSearch is based on research that focuses on mimicking human cognitive processes in AI search systems. The project is detailed in an academic paper titled "MindSearch: Mimicking Human Minds Elicits Deep AI Searcher" and is part of a broader ecosystem of LLM agent research projects from the same team.

Related projects include:
- Lagent: A lightweight framework for building LLM-based agents
- AgentFLAN: An approach for constructing and training with high-quality agent datasets
- T-Eval: A fine-grained tool utilization evaluation benchmark

Sources: [README.md:150-169]()

---

