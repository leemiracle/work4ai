# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)
- [mindsearch/app.py](mindsearch/app.py)
- [mindsearch/terminal.py](mindsearch/terminal.py)

</details>



This document provides a detailed overview of the MindSearch system architecture, explaining the key components and their interactions. The architecture is designed to support the mimicking of human minds in web search processes through AI agents. For information about specific features and capabilities, see [Key Features](#1.2).

## System Overview

MindSearch follows a modular architecture that separates concerns across distinct layers: frontend interfaces, backend services, and core agent components. This design allows for flexibility in deployment, model selection, and search engine integration.

```mermaid
graph TD
    User(["User"]) --> Frontend["Frontend Layer"]
    
    subgraph "Frontend Interfaces"
        Frontend --> ReactUI["React UI"]
        Frontend --> GradioUI["Gradio UI"]
        Frontend --> StreamlitUI["Streamlit UI"]
        Frontend --> TerminalUI["Terminal Interface"]
    end
    
    Frontend --> |"HTTP Requests/SSE"| Backend["FastAPI Backend"]
    
    subgraph "Core Components"
        Backend --> MindSearchAgent["MindSearchAgent"]
        MindSearchAgent --> LLMInterface["LLM Interface"]
        MindSearchAgent --> WebSearchGraph["Web Search Graph"]
        
        WebSearchGraph --> SearchModule["Search Module"]
    end
    
    subgraph "External Services"
        LLMInterface --> Models["Language Models"]
        Models --> LocalModels["Local Models"]
        Models --> CloudModels["Cloud APIs"]
        
        SearchModule --> SearchEngines["Search Engines"]
        SearchEngines --> DDG["DuckDuckGo"]
        SearchEngines --> BingSearch["Bing"]
        SearchEngines --> BraveSearch["Brave"]
        SearchEngines --> GoogleSerper["Google Serper"]
        SearchEngines --> TencentSearch["Tencent"]
    end
```

Sources: [README.md:16-170](), [mindsearch/app.py:1-176](), [mindsearch/agent/__init__.py:1-82]()

## Core Component Architecture

The core of MindSearch is the `MindSearchAgent` which orchestrates the search process through a graph-based approach.

```mermaid
classDiagram
    class MindSearchAgent {
        +forward(message, session_id) : Generator
        -summary_prompt : str
        -action : ExecutionAction
    }
    
    class AsyncMindSearchAgent {
        +forward(message, session_id) : AsyncGenerator
    }
    
    class WebSearchGraph {
        +add_root_node(node_content, node_name)
        +add_node(node_name, node_content) : str
        +add_response_node(node_name)
        +add_edge(start_node, end_node)
        +reset()
        +node(node_name) : str
    }
    
    class ExecutionAction {
        +run(content, local_dict, global_dict, verbose) : Generator
    }
    
    MindSearchAgent --> ExecutionAction : uses
    MindSearchAgent --> WebSearchGraph : configures
    AsyncMindSearchAgent --|> MindSearchAgent : inherits
```

Sources: [mindsearch/agent/mindsearch_agent.py:10-211]()

### MindSearch Agent

The agent is implemented in two variants:

1. `MindSearchAgent` - Synchronous implementation for standard execution
2. `AsyncMindSearchAgent` - Asynchronous implementation for concurrent processing

Both variants follow the same operational pattern but differ in their execution model. The agent:

1. Takes user queries as input
2. Decomposes complex queries into simpler sub-questions
3. Builds a search graph to track the inquiry process
4. Executes web searches for each sub-question
5. Synthesizes information from search results
6. Generates comprehensive responses with references

Sources: [mindsearch/agent/mindsearch_agent.py:54-131](), [mindsearch/agent/mindsearch_agent.py:133-210]()

### Web Search Graph

The `WebSearchGraph` class is a central component that:

1. Maintains a graph structure representing the search process
2. Tracks nodes (questions and sub-questions) and their relationships
3. Manages the execution of web searches
4. Stores search results and references
5. Provides a structured representation of the search journey

The graph uses a root node for the original query, multiple search nodes for sub-questions, and a response node for the final answer.

Sources: [mindsearch/agent/mindsearch_agent.py:10-13](), [mindsearch/agent/mindsearch_prompt.py:83-181]()

## Request Flow

The following sequence diagram illustrates how a user query is processed through the MindSearch system:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend Interface"
    participant API as "FastAPI (/solve)"
    participant Agent as "MindSearchAgent"
    participant Graph as "WebSearchGraph"
    participant LLM as "Language Model"
    participant Search as "Search Engine"
    
    User->>Frontend: Submit Query
    Frontend->>API: POST /solve
    
    API->>Agent: Process Query
    
    loop Query Processing
        Agent->>LLM: Generate Sub-Questions
        LLM-->>Agent: Sub-Questions
        
        Agent->>Graph: add_node(sub_question)
        Graph->>Search: Execute Search
        Search-->>Graph: Search Results
        Graph-->>Agent: Results with References
        
        Agent->>LLM: Process Results
        LLM-->>Agent: Updated Knowledge
    end
    
    Agent->>Graph: add_response_node()
    Agent->>LLM: Generate Final Answer
    LLM-->>Agent: Final Response with Citations
    
    Agent-->>API: Return Response
    API-->>Frontend: Stream Response (SSE)
    Frontend-->>User: Display Response
```

Sources: [mindsearch/app.py:81-169](), [mindsearch/agent/mindsearch_agent.py:69-130]()

## Backend Architecture

The backend is implemented using FastAPI and provides a RESTful API for query processing. It supports both synchronous and asynchronous operation modes.

```mermaid
graph TB
    subgraph "FastAPI Backend"
        APIRoute["/solve API Route"]
        SyncHandler["run() Handler"]
        AsyncHandler["run_async() Handler"]
        
        APIRoute --> |"args.asy=false"| SyncHandler
        APIRoute --> |"args.asy=true"| AsyncHandler
    end
    
    subgraph "Response Streaming"
        SyncHandler --> SyncGenerator["Sync Generator Wrapper"]
        AsyncHandler --> AsyncGenerator["Async Generator"]
        
        SyncGenerator --> SSE["Server-Sent Events"]
        AsyncGenerator --> SSE
    end
    
    subgraph "Agent Initialization"
        SyncHandler --> InitAgent["init_agent()"]
        AsyncHandler --> InitAgent
        
        InitAgent --> AgentConfig["Configure Agent Parameters"]
        AgentConfig --> CreateAgent["Create MindSearchAgent"]
    end
    
    SSE --> Frontend["Frontend"]
```

Key aspects of the backend:

1. A single `/solve` API endpoint for query processing
2. Support for both synchronous and asynchronous operation modes
3. Server-Sent Events (SSE) for streaming responses to the frontend
4. Dynamic agent initialization based on configuration parameters

Sources: [mindsearch/app.py:17-176]()

### Agent Initialization

The agent initialization process configures the MindSearch agent based on parameters such as language, model format, and search engine.

```mermaid
graph LR
    subgraph "init_agent() Function"
        Config["Parse Configuration Parameters"]
        LLMInit["Initialize LLM"]
        PluginSetup["Setup Plugins"]
        AgentCreation["Create Agent Instance"]
        
        Config --> LLMInit
        LLMInit --> PluginSetup
        PluginSetup --> AgentCreation
    end
    
    subgraph "Configuration Parameters"
        Lang["Language (en/cn)"]
        ModelFormat["Model Format"]
        SearchEngine["Search Engine"]
        AsyncMode["Async Mode"]
        
        Lang --> Config
        ModelFormat --> Config
        SearchEngine --> Config
        AsyncMode --> Config
    end
    
    subgraph "Supported Search Engines"
        DuckDuckGo["DuckDuckGoSearch"]
        Bing["BingSearch"]
        Brave["BraveSearch"]
        Google["GoogleSearch"]
        Tencent["TencentSearch"]
        
        SearchEngine --> DuckDuckGo
        SearchEngine --> Bing
        SearchEngine --> Brave
        SearchEngine --> Google
        SearchEngine --> Tencent
    end
    
    AgentCreation --> Result["Configured Agent Instance"]
```

Sources: [mindsearch/agent/__init__.py:28-82]()

## Language Model Interface

MindSearch supports various language models through a flexible interface. The system is designed to work with:

1. Local models:
   - InternLM Server
   - InternLM via Hugging Face

2. Cloud APIs:
   - GPT-4
   - InternLM Silicon
   - Qwen

The language model is used for:
- Decomposing queries into sub-questions
- Interpreting search results
- Generating final answers with citations

Models are configured in the `mindsearch/agent/models.py` file and initialized in the `init_agent` function.

Sources: [mindsearch/agent/__init__.py:32-44](), [README.md:52-56]()

## Search Engine Integration

MindSearch integrates with multiple search engines through a common interface provided by the `WebBrowser` and `AsyncWebBrowser` classes from the `lagent` library.

Supported search engines include:
- DuckDuckGo (no API key required)
- Bing Search (requires API key)
- Brave Search (requires API key)
- Google Serper (requires API key)
- Tencent Search (requires secret ID and secret key)

The search engine is configured during agent initialization and used by the `WebSearchGraph` to execute searches.

Sources: [mindsearch/agent/__init__.py:47-58](), [README.md:57-64](), [README.md:110-128]()

## System Integration

The following diagram illustrates how the different components of MindSearch integrate with each other:

```mermaid
graph TD
    subgraph "Application Entry Points"
        App["mindsearch.app (FastAPI)"]
        Terminal["mindsearch.terminal (CLI)"]
    end
    
    subgraph "Agent Framework"
        MindSearchAgentClass["MindSearchAgent / AsyncMindSearchAgent"]
        StreamingAgent["StreamingAgentForInternLM"]
        AsyncStreamingAgent["AsyncStreamingAgentForInternLM"]
        
        MindSearchAgentClass --> |"inherits"| StreamingAgent
        MindSearchAgentClass --> |"inherits"| AsyncStreamingAgent
    end
    
    subgraph "Web Search Components"
        WebSearchGraphClass["WebSearchGraph"]
        ExecutionActionClass["ExecutionAction"]
        
        MindSearchAgentClass --> ExecutionActionClass
        ExecutionActionClass --> WebSearchGraphClass
    end
    
    subgraph "External Libraries"
        Lagent["lagent Framework"]
        WebBrowser["WebBrowser / AsyncWebBrowser"]
        
        StreamingAgent --> Lagent
        AsyncStreamingAgent --> Lagent
        WebSearchGraphClass --> WebBrowser
    end
    
    App --> MindSearchAgentClass
    Terminal --> MindSearchAgentClass
```

Sources: [mindsearch/agent/mindsearch_agent.py:1-210](), [mindsearch/app.py:1-176](), [mindsearch/terminal.py:1-67]()

## Terminal Interface

For debugging purposes, MindSearch provides a terminal interface that allows direct interaction with the agent without requiring the FastAPI backend or a frontend interface.

The terminal interface is implemented in `mindsearch/terminal.py` and provides a simplified way to test the system.

Sources: [mindsearch/terminal.py:1-67]()

## Summary

MindSearch's architecture is designed around a modular approach that separates:

1. **Frontend Concerns**: Multiple UI options (React, Gradio, Streamlit, Terminal)
2. **Backend Processing**: FastAPI with SSE for real-time streaming
3. **Agent Logic**: Graph-based search decomposition and synthesis
4. **Model Integration**: Flexible support for various LLMs
5. **Search Integration**: Multiple search engine options

This architecture allows for flexibility in deployment, model selection, and search engine integration, while maintaining a consistent approach to query processing through the graph-based search methodology.

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document outlines the main features and capabilities of MindSearch, a framework that mimics human minds in performing web searches using AI agents. For information about installation and configuration, see [Installation](#2.1) and [Configuration](#2.2).

## Human-like AI Search Capability

MindSearch is designed to mimic human search behavior by systematically decomposing complex queries into manageable sub-questions, researching each sub-question, and synthesizing comprehensive answers.

### Key Search Capabilities

- **Deep knowledge exploration**: Browses hundreds of web pages to provide comprehensive answers
- **Question decomposition**: Breaks down complex queries into simpler sub-questions
- **Transparent reasoning**: Shows thought processes and search paths to increase answer credibility

```mermaid
graph TD
    Query["User Query"] --> Decompose["Query Decomposition"]
    Decompose --> SubQ1["Sub-Question 1"]
    Decompose --> SubQ2["Sub-Question 2"]
    Decompose --> SubQ3["Sub-Question 3"]
    SubQ1 --> WebSearch["Web Search"]
    SubQ2 --> WebSearch
    SubQ3 --> WebSearch
    WebSearch --> Synthesize["Information Synthesis"]
    Synthesize --> Answer["Comprehensive Answer with References"]
```

Sources: README.md, README_zh-CN.md

## Dynamic Web Search Graph

The core of MindSearch's search capability is the Web Search Graph, which creates a dynamic representation of the search process. Starting with the user query as the root node, it expands based on search results.

```mermaid
graph TB
    RootQuery["Root Query"] --> SubQ1["Sub-Question 1"]
    RootQuery --> SubQ2["Sub-Question 2"]
    SubQ1 --> SR1["Search Result 1.1"]
    SubQ1 --> SR2["Search Result 1.2"]
    SubQ2 --> SR3["Search Result 2.1"]
    SubQ2 --> SR4["Search Result 2.2"]
    SR1 -.- FollowQ1["Follow-up Question 1"]
    SR3 -.- FollowQ2["Follow-up Question 2"]
    FollowQ1 --> FSR1["Follow-up Search Result 1"]
    FollowQ2 --> FSR2["Follow-up Search Result 2"]
```

Sources: README_zh-CN.md

## Multi-Model Support

MindSearch supports various language models, allowing users to choose based on their requirements:

| Model Type | Supported Models | Configuration |
|------------|------------------|---------------|
| Local Models | InternLM Server, InternLM HuggingFace | `--model_format internlm_server` |
| Cloud Models | GPT-4, InternLM Silicon, Qwen | `--model_format gpt4` |

```mermaid
graph LR
    MindSearchAgent["MindSearch Agent"] --> LLMInterface["LLM Interface"]
    LLMInterface --> LocalModels["Local Models"]
    LLMInterface --> CloudModels["Cloud Models"]
    
    LocalModels --> InternLMServer["InternLM Server"]
    LocalModels --> InternLMHF["InternLM HuggingFace"]
    
    CloudModels --> GPT4["GPT-4"]
    CloudModels --> InternLMCloud["InternLM Silicon"]
    CloudModels --> Qwen["Qwen"]
```

Sources: README.md

## Search Engine Integration

MindSearch integrates with multiple search engines, providing flexibility in information retrieval:

| Search Engine | API Key Requirement | Configuration Flag |
|---------------|---------------------|-------------------|
| DuckDuckGo | No API key required | `--search_engine DuckDuckGoSearch` |
| Bing Search | Requires API key | `--search_engine BingSearch` |
| Brave Search | Requires API key | `--search_engine BraveSearch` |
| Google Serper | Requires API key | `--search_engine GoogleSearch` |
| Tencent Search | Requires secret ID and key | `--search_engine TencentSearch` |

```mermaid
graph LR
    Agent["MindSearch Agent"] --> WebSearcher["Web Searcher"]
    WebSearcher --> DDG["DuckDuckGoSearch"]
    WebSearcher --> Bing["BingSearch"]
    WebSearcher --> Brave["BraveSearch"]
    WebSearcher --> Google["GoogleSearch"]
    WebSearcher --> Tencent["TencentSearch"]
```

Sources: README.md

## System Data Flow

MindSearch processes queries through a systematic flow that ensures thorough information gathering and response generation:

```mermaid
graph LR
    Query["User Query"] --> Backend["FastAPI Backend (/solve)"]
    Backend --> Agent["MindSearchAgent"]
    Agent --> Decompose["Query Decomposition"]
    Decompose --> Search["Web Search"]
    Search --> Results["Search Results"]
    Results --> Process["Process Results"]
    Process --> Generate["Generate Response"]
    Generate --> SSE["Server-Sent Events"]
    SSE --> Frontend["Frontend Display"]
```

Sources: README.md, README_zh-CN.md

## Multiple Frontend Interfaces

MindSearch provides various user interfaces to suit different needs:

| Frontend | Description | Command |
|----------|-------------|---------|
| React | Advanced web interface with full features | `cd frontend/React && npm install && npm start` |
| Gradio | Simple web interface for quick deployment | `python frontend/mindsearch_gradio.py` |
| Streamlit | Alternative web interface | `streamlit run frontend/mindsearch_streamlit.py` |
| Terminal | Command-line interface for debugging | `python -m mindsearch.terminal` |

```mermaid
graph TD
    Backend["FastAPI Backend"] --> React["React Frontend"]
    Backend --> Gradio["Gradio Frontend"]
    Backend --> Streamlit["Streamlit Frontend"]
    Backend --> Terminal["Terminal Interface"]
    
    React --> ReactUI["React UI (npm start)"]
    Gradio --> GradioUI["Gradio UI (mindsearch_gradio.py)"]
    Streamlit --> StreamlitUI["Streamlit UI (mindsearch_streamlit.py)"]
    Terminal --> TerminalUI["Terminal UI (mindsearch.terminal)"]
```

Sources: README.md, README_zh-CN.md

## Reference Management

MindSearch maintains transparency by tracking and citing sources of information used to generate responses. This enhances the reliability and trustworthiness of answers by allowing users to verify information.

Sources: README_zh-CN.md

## Asynchronous Processing

MindSearch supports asynchronous agent mode, allowing for improved performance and responsiveness when handling multiple queries or complex search tasks. This can be enabled with the `--asy` flag when starting the FastAPI server.

Example:
```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
```

Sources: README.md

## Flexible Deployment Options

MindSearch offers multiple deployment methods to suit different environments:

| Deployment Type | Description | Use Cases |
|-----------------|-------------|-----------|
| Direct Python | Run MindSearch directly with Python | Development, testing, personal use |
| Docker Containers | Deploy MindSearch using Docker | Production, multi-user environments |

```mermaid
graph TD
    Deployment["Deployment Options"] --> Python["Direct Python"]
    Deployment --> Docker["Docker Containers"]
    
    Python --> PythonLocal["Local Models"]
    Python --> PythonCloud["Cloud Models"]
    
    Docker --> DockerLocal["Local Models"]
    Docker --> DockerCloud["Cloud Models"]
```

Sources: README.md

## Language Support

MindSearch supports both English and Chinese languages, configurable through the `--lang` parameter when starting the backend:

```bash
# For English
python -m mindsearch.app --lang en --model_format internlm_server

# For Chinese
python -m mindsearch.app --lang cn --model_format internlm_server
```

Sources: README.md

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive instructions for setting up and running MindSearch, a framework that mimics human minds in performing web searches using AI agents. You'll learn how to install, configure, and deploy MindSearch with various language models and search engines.

For detailed information about the system architecture, see [Architecture](#1.1). For specific configuration options, see [Configuration](#2.2).

## System Requirements

MindSearch requires Python 3.8+ and has several dependencies, including FastAPI, language model libraries, and search engine integrations. If using the React frontend, Node.js and npm are also required.

```mermaid
graph TD
    subgraph "System Requirements"
        Python["Python 3.8+"]
        Deps["Python Dependencies"]
        Node["Node.js & npm"]
        subgraph "Optional Requirements"
            APIKeys["Search Engine API Keys"]
            DockerEnv["Docker Environment"]
        end
    end
    
    Python --> Deps
    Deps --> LLM["Language Model Access"]
    Deps --> WebSearch["Web Search Libraries"]
    Node --> ReactFrontend["React Frontend"]
```

Sources: [requirements.txt:1-17]()

## Installation Process

### 1. Clone Repository and Install Dependencies

Begin by cloning the MindSearch repository and installing the required dependencies:

```bash
git clone https://github.com/InternLM/MindSearch
cd MindSearch
pip install -r requirements.txt
```

The installation includes key dependencies such as:
- `lagent`: For LLM agent functionality
- `fastapi`: For the backend server
- Search engine libraries (e.g., `duckduckgo_search`)
- Frontend libraries (e.g., `gradio`, `streamlit`)

Sources: [README.md:29-33](), [requirements.txt:1-17]()

### 2. Environment Setup

MindSearch requires configuration through environment variables. Rename the provided example file and customize it:

```bash
mv .env.example .env
# Edit the .env file with your configuration
```

The `.env` file should include:
- API keys for search engines
- Model configurations
- Other environment-specific settings

Sources: [README.md:37-42]()

## Configuration

### Language Model Configuration

MindSearch supports multiple language models with different configurations:

| Model Format | Description | Requirements |
|--------------|-------------|--------------|
| `internlm_server` | InternLM2.5-7b-chat with local server | Local InternLM server |
| `gpt4` | OpenAI's GPT-4 model | OpenAI API key |
| Others | Custom model formats | See `mindsearch/agent/models.py` |

### Search Engine Configuration

Multiple search engines are supported:

| Search Engine | API Key Environment Variable |
|---------------|------------------------------|
| DuckDuckGoSearch | No API key required |
| BingSearch | `WEB_SEARCH_API_KEY` |
| BraveSearch | `WEB_SEARCH_API_KEY` |
| GoogleSearch (Serper) | `WEB_SEARCH_API_KEY` |
| TencentSearch | `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` |

```mermaid
graph LR
    subgraph "Configuration Components"
        ENV["Environment Variables (.env)"]
        ENV --> ModelConfig["Language Model Configuration"]
        ENV --> SearchConfig["Search Engine Configuration"]
        ENV --> SystemConfig["System Configuration"]
    end
    
    subgraph "Language Models"
        ModelConfig --> InternLM["internlm_server"]
        ModelConfig --> GPT4["gpt4"]
        ModelConfig --> CustomModels["Custom Models"]
    end
    
    subgraph "Search Engines"
        SearchConfig --> DDG["DuckDuckGoSearch"]
        SearchConfig --> Bing["BingSearch"]
        SearchConfig --> Brave["BraveSearch"]
        SearchConfig --> Google["GoogleSearch"]
        SearchConfig --> Tencent["TencentSearch"]
    end
```

Sources: [README.md:52-64](), [README.md:110-128]()

## Running MindSearch

### Setting Up the Backend

Start the FastAPI server with your desired configuration:

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
```

Key parameters:
- `--lang`: Language mode (`en` for English, `cn` for Chinese)
- `--model_format`: LLM format (e.g., `internlm_server`, `gpt4`)
- `--search_engine`: Web search provider
- `--asy`: Enable asynchronous agent mode

```mermaid
flowchart TD
    Start["Start Backend"] --> Config["Configure Backend Parameters"]
    Config --> ModelSelect["Select Language Model"]
    Config --> SearchSelect["Select Search Engine"]
    Config --> LangSelect["Select Language"]
    Config --> AsyncSelect["Enable/Disable Asynchronous Mode"]
    ModelSelect & SearchSelect & LangSelect & AsyncSelect --> Launch["Launch FastAPI Server"]
    Launch --> Ready["Backend Ready"]
```

Sources: [README.md:46-66]()

### Setting Up Frontends

MindSearch offers multiple frontend options:

#### 1. React Frontend

```bash
# Configure backend URL for Vite proxy
HOST="127.0.0.1"  # modify as needed
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts

# Install dependencies and start
cd frontend/React
npm install
npm start
```

#### 2. Gradio Frontend

```bash
python frontend/mindsearch_gradio.py
```

#### 3. Streamlit Frontend

```bash
streamlit run frontend/mindsearch_streamlit.py
```

#### 4. Terminal Interface (for debugging)

```bash
python -m mindsearch.terminal
```

```mermaid
graph TD
    Backend["mindsearch.app\nFastAPI Backend"]
    
    subgraph "Frontend Options"
        React["React Frontend\n(npm start)"]
        Gradio["Gradio Frontend\n(mindsearch_gradio.py)"]
        Streamlit["Streamlit Frontend\n(mindsearch_streamlit.py)"]
        Terminal["Terminal Interface\n(mindsearch.terminal)"]
    end
    
    Backend --> React
    Backend --> Gradio
    Backend --> Streamlit
    Backend --> Terminal
```

Sources: [README.md:67-108](), [README.md:142-144]()

## System Workflow

The MindSearch system follows this general workflow for processing queries:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend Interface"
    participant Backend as "mindsearch.app"
    participant Agent as "MindSearch Agent"
    participant LLM as "Language Model"
    participant Search as "Web Search Engine"
    
    User->>Frontend: Submit Query
    Frontend->>Backend: Send HTTP Request
    Backend->>Agent: Process Query
    
    loop Search Process
        Agent->>LLM: Generate Search Strategy
        LLM-->>Agent: Search Strategy
        Agent->>Search: Execute Web Search
        Search-->>Agent: Search Results
        Agent->>LLM: Process Results
        LLM-->>Agent: Updated Understanding
    end
    
    Agent->>Backend: Return Final Answer
    Backend->>Frontend: Stream Response (SSE)
    Frontend->>User: Display Results
```

## Direct Backend Usage

For users who prefer to interact with the backend directly without a frontend:

```bash
python backend_example.py
```

This script demonstrates how to send queries to the backend and process responses programmatically.

Sources: [README.md:132-138]()

## Next Steps

Once you have MindSearch set up and running, you can:

1. Explore different language models and search engines by modifying the configuration
2. Try different frontend interfaces to find the one that best fits your needs
3. Check out [Quick Start Examples](#2.3) for sample queries and use cases

For troubleshooting common issues, refer to the [Troubleshooting](#7) section.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing MindSearch and setting up its dependencies. We'll cover the basic installation process, dependency management, and post-installation steps. For configuring MindSearch with different models and search engines after installation, see [Configuration](#2.2). For running example queries, see [Quick Start Examples](#2.3).

## Prerequisites

Before installing MindSearch, ensure your system meets these requirements:

- Python 3.8 or later
- Git
- Pip (Python package manager)
- Node.js and npm (only if using the React frontend)

## Installation Process

MindSearch offers two installation methods: direct Python installation and Docker deployment. This document focuses on direct Python installation. For Docker-based deployment, see [Docker Deployment](#6.2).

### Installation Workflow

```mermaid
graph TD
    Start([Start]) --> Clone["git clone repository"]
    Clone --> InstallDeps["pip install -r requirements.txt"]
    InstallDeps --> SetupEnv["Configure .env file"]
    SetupEnv --> Decision{"Choose frontend"}
    Decision --> |React| ReactSetup["Setup React frontend"]
    Decision --> |Gradio| GradioSetup["Setup Gradio frontend"]
    Decision --> |Streamlit| StreamlitSetup["Setup Streamlit frontend"]
    Decision --> |Terminal| TerminalSetup["Use terminal interface"]
    ReactSetup & GradioSetup & StreamlitSetup & TerminalSetup --> Complete([Installation Complete])
```

Sources: [README.md:26-46]()

### Step 1: Clone the Repository

First, clone the MindSearch repository from GitHub:

```bash
git clone https://github.com/InternLM/MindSearch
cd MindSearch
```

Sources: [README.md:29-31]()

### Step 2: Install Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

Sources: [README.md:32](), [requirements.txt:1-16]()

## Dependencies Overview

MindSearch relies on several key dependencies that are automatically installed when you run the above command:

```mermaid
graph TD
    MindSearch["MindSearch System"] --> CoreDeps["Core Dependencies"]
    MindSearch --> ServerDeps["Server Components"]
    MindSearch --> UILibs["UI Libraries"]
    MindSearch --> ModelLibs["Model & Agent Libraries"]
    MindSearch --> SearchAPIs["Search Engine APIs"]
    
    CoreDeps --> PythonDotenv["python-dotenv (.env handling)"]
    CoreDeps --> Pydantic["pydantic (data validation)"]
    CoreDeps --> Tenacity["tenacity (retry logic)"]
    
    ServerDeps --> FastAPI["fastapi (API framework)"]
    ServerDeps --> Uvicorn["uvicorn (ASGI server)"]
    ServerDeps --> SSEStarlette["sse-starlette (streaming)"]
    
    UILibs --> Gradio["gradio (web UI)"]
    UILibs --> Pyvis["pyvis (graph visualization)"]
    UILibs --> Matplotlib["matplotlib (plotting)"]
    
    ModelLibs --> Transformers["transformers (LLM support)"]
    ModelLibs --> Lagent["lagent (agent framework)"]
    ModelLibs --> Einops["einops (tensor operations)"]
    
    SearchAPIs --> DuckDuckGo["duckduckgo_search (search API)"]
```

Sources: [requirements.txt:1-16]()

### Key Dependency Details

| Dependency | Version | Purpose |
|------------|---------|---------|
| duckduckgo_search | 5.3.1b1 | Default search engine client |
| fastapi | (latest) | REST API backend framework |
| gradio | 5.7.1 | Web UI framework (optional) |
| lagent | 0.5.0rc2 | Agent framework for LLM orchestration |
| pydantic | 2.6.4 | Data validation and settings management |
| python-dotenv | (latest) | Environment variable management |
| transformers | 4.41.0 | Hugging Face Transformers for models |
| sse-starlette | (latest) | Server-Sent Events for streaming responses |

Sources: [requirements.txt:1-16]()

## Post-Installation Setup

### Step 3: Configure Environment Variables

After installing dependencies, you need to set up environment variables:

```bash
mv .env.example .env
# Open .env and add your API keys and model configurations
```

The `.env` file contains critical configuration settings for:
- Language model endpoints
- Search engine API keys
- System behavior preferences

Sources: [README.md:36-42]()

### Step 4: Installation Component Mapping

The following diagram shows how installation components map to specific code entities in the MindSearch codebase:

```mermaid
graph TD
    Install["Installation Process"] --> CodeComponents["MindSearch Components"]
    
    CodeComponents --> BackendComponents["Backend Components"]
    BackendComponents --> AppModule["mindsearch.app (FastAPI)"]
    BackendComponents --> AgentModule["mindsearch.agent (Core Logic)"]
    BackendComponents --> TerminalModule["mindsearch.terminal (Debug Interface)"]
    
    CodeComponents --> FrontendComponents["Frontend Options"]
    FrontendComponents --> ReactFrontend["frontend/React/ (React UI)"]
    FrontendComponents --> GradioFrontend["frontend/mindsearch_gradio.py"]
    FrontendComponents --> StreamlitFrontend["frontend/mindsearch_streamlit.py"]
    
    Install --> EnvConfig[".env Configuration"]
    EnvConfig --> ModelConfig["MODEL_* variables"]
    EnvConfig --> SearchAPIConfig["WEB_SEARCH_API_KEY"]
    EnvConfig --> TencentConfig["TENCENT_SEARCH_*"]
```

Sources: [README.md:44-108]()

## Next Steps

After completing the installation, you can:

1. Configure language models and search engines (see [Configuration](#2.2))
2. Start the FastAPI backend server:
   ```bash
   python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
   ```
3. Launch your preferred frontend interface:
   - React (requires npm setup)
   - Gradio (`python frontend/mindsearch_gradio.py`)
   - Streamlit (`streamlit run frontend/mindsearch_streamlit.py`)
4. For debugging, you can also use the terminal interface:
   ```bash
   python -m mindsearch.terminal
   ```

For troubleshooting installation issues, refer to [Common Issues](#7.1).

Sources: [README.md:46-144]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mindsearch/agent/models.py](mindsearch/agent/models.py)

</details>



This page provides a comprehensive guide for configuring MindSearch with different language models and search engines. It covers environment variables, model selection, search engine configuration, and server parameters.

For installation instructions, see [Installation](#2.1), and for usage examples after configuration, see [Quick Start Examples](#2.3).

## Environment Variables Setup

MindSearch uses environment variables to store API keys and configure critical components. To set up:

1. Rename the provided `.env.example` file to `.env`:
   ```bash
   mv .env.example .env
   ```

2. Edit the `.env` file to add your configuration values:
   ```
   # Language Model API Keys
   OPENAI_API_KEY=your_openai_api_key
   QWEN_API_KEY=your_qwen_api_key
   SILICON_API_KEY=your_silicon_api_key
   
   # Search Engine API Keys
   WEB_SEARCH_API_KEY=your_web_search_api_key  # For Bing, Brave, Google
   TENCENT_SEARCH_SECRET_ID=your_tencent_id    # For Tencent search
   TENCENT_SEARCH_SECRET_KEY=your_tencent_key  # For Tencent search
   
   # Other Configuration
   OPENAI_API_BASE=https://api.openai.com/v1/chat/completions  # Optional
   ```

### Environment Variables Diagram

```mermaid
graph TD
    ENV[".env File"] --> LLM_KEYS["LLM API Keys"]
    ENV --> SEARCH_KEYS["Search Engine Keys"]
    
    LLM_KEYS --> OPENAI["OPENAI_API_KEY"]
    LLM_KEYS --> QWEN["QWEN_API_KEY"]
    LLM_KEYS --> SILICON["SILICON_API_KEY"]
    
    SEARCH_KEYS --> WEB_SEARCH["WEB_SEARCH_API_KEY"]
    SEARCH_KEYS --> TENCENT_ID["TENCENT_SEARCH_SECRET_ID"]
    SEARCH_KEYS --> TENCENT_KEY["TENCENT_SEARCH_SECRET_KEY"]
    
    style ENV stroke-width:2px
```

Sources: [README.md:35-42]()

## Model Configuration

MindSearch supports multiple language model configurations through the `--model_format` parameter when launching the server.

### Model Architecture

```mermaid
graph TD
    subgraph "MindSearch Agent System"
        Agent["MindSearchAgent"] --> LLM["Language Model Interface"]
    
        LLM --> LOCAL["Local Models"]
        LLM --> CLOUD["Cloud API Models"]
    
        LOCAL --> INTERNLM_SERVER["internlm_server\nLMDeployServer"]
        LOCAL --> INTERNLM_CLIENT["internlm_client\nLMDeployClient"]
        LOCAL --> INTERNLM_HF["internlm_hf\nHFTransformerCasualLM"]
    
        CLOUD --> GPT4["gpt4\nGPTAPI"]
        CLOUD --> QWEN["qwen\nGPTAPI"]
        CLOUD --> INTERNLM_SILICON["internlm_silicon\nGPTAPI"]
    end
    
    style Agent stroke-width:2px
    style LLM stroke-width:2px
```

### Available Model Formats

The following model formats are defined in [mindsearch/agent/models.py]():

| Model Format | Implementation Class | API Key Required | Notes |
|--------------|---------------------|-----------------|-------|
| `internlm_server` | `LMDeployServer` | No | Local deployment, recommended for Chinese |
| `internlm_client` | `LMDeployClient` | No | Connects to existing LMDeploy server |
| `internlm_hf` | `HFTransformerCasualLM` | No | HuggingFace implementation |
| `gpt4` | `GPTAPI` | Yes (`OPENAI_API_KEY`) | OpenAI's API |
| `qwen` | `GPTAPI` | Yes (`QWEN_API_KEY`) | Alibaba's Qwen model |
| `internlm_silicon` | `GPTAPI` | Yes (`SILICON_API_KEY`) | InternLM on Silicon Flow |

### Model Configuration Details

Each model format has specific parameters configured in [mindsearch/agent/models.py](). Here are key examples:

#### InternLM Server Configuration

```python
internlm_server = dict(
    type=LMDeployServer,
    path="internlm/internlm2_5-7b-chat",
    model_name="internlm2_5-7b-chat",
    meta_template=INTERNLM2_META,
    top_p=0.8,
    top_k=1,
    temperature=0,
    max_new_tokens=8192,
    repetition_penalty=1.02,
    stop_words=["<|im_end|>"],
)
```

#### GPT-4 Configuration

```python
gpt4 = dict(
    type=GPTAPI,
    model_type="gpt-4-turbo",
    key=os.environ.get("OPENAI_API_KEY", "YOUR OPENAI API KEY"),
    api_base=os.environ.get("OPENAI_API_BASE",
                           "https://api.openai.com/v1/chat/completions"),
)
```

### Model Generation Parameters

The following parameters can be customized for each model:

| Parameter | Description |
|-----------|-------------|
| `top_p` | Nucleus sampling parameter (0-1) |
| `top_k` | Number of highest probability tokens to keep |
| `temperature` | Randomness control (higher = more random) |
| `max_new_tokens` | Maximum number of tokens to generate |
| `repetition_penalty` | Penalty for repeating tokens |
| `stop_words` | Tokens that will stop generation |

Sources: [mindsearch/agent/models.py:1-95]()

## Search Engine Configuration

MindSearch supports several search engines through the `--search_engine` parameter when launching the server.

### Search Engine Architecture

```mermaid
graph TD
    subgraph "MindSearch Search System"
        Agent["MindSearchAgent"] --> WebSearchGraph["WebSearchGraph"]
        WebSearchGraph --> Searcher["Web Searcher Interface"]
    
        Searcher --> DDG["DuckDuckGoSearch\n(No API Key)"]
        Searcher --> BING["BingSearch\n(WEB_SEARCH_API_KEY)"]
        Searcher --> BRAVE["BraveSearch\n(WEB_SEARCH_API_KEY)"]
        Searcher --> GOOGLE["GoogleSearch\n(WEB_SEARCH_API_KEY)"]
        Searcher --> TENCENT["TencentSearch\n(TENCENT_SEARCH_SECRET_ID/KEY)"]
    end
    
    style Agent stroke-width:2px
    style WebSearchGraph stroke-width:2px
```

### Supported Search Engines

| Search Engine | API Key Required | Environment Variable |
|---------------|-----------------|---------------------|
| `DuckDuckGoSearch` | No | None |
| `BingSearch` | Yes | `WEB_SEARCH_API_KEY` |
| `BraveSearch` | Yes | `WEB_SEARCH_API_KEY` |
| `GoogleSearch` | Yes | `WEB_SEARCH_API_KEY` |
| `TencentSearch` | Yes | `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` |

### Changing Search Engine

To change the search engine, use the `--search_engine` parameter when starting the MindSearch server:

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine BingSearch
```

Alternatively, you can modify the search engine in code by configuring the `searcher_type` in `BingBrowser`:

```python
BingBrowser(
    searcher_type='BraveSearch',
    topk=2,
    api_key=os.environ.get('BRAVE_API_KEY', 'YOUR BRAVE API')
)
```

Sources: [README.md:57-64](), [README.md:110-128]()

## Server Configuration

When starting the MindSearch server, you can configure it with various command-line options.

### Server Startup Flow

```mermaid
graph LR
    START["python -m mindsearch.app"] --> PARAMS["Command-line Parameters"]
    PARAMS --> LANG["--lang\n(en/cn)"]
    PARAMS --> MODEL["--model_format\n(internlm_server/gpt4/etc)"]
    PARAMS --> SEARCH["--search_engine\n(DuckDuckGoSearch/etc)"]
    PARAMS --> MODE["--asy\n(Async Mode)"]
    
    LANG & MODEL & SEARCH & MODE --> Server["FastAPI Server"]
    Server --> Agent["MindSearchAgent"]
```

### Command-line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--lang` | Language of the model (`en` for English, `cn` for Chinese) | `en` |
| `--model_format` | Format of the model (e.g., `internlm_server`, `gpt4`) | `internlm_server` |
| `--search_engine` | Search engine to use | `DuckDuckGoSearch` |
| `--asy` | Deploy asynchronous agents | False |

### Example Commands

Basic configuration with default search engine:
```bash
python -m mindsearch.app --lang en --model_format internlm_server
```

Using GPT-4 with Bing search in asynchronous mode:
```bash
python -m mindsearch.app --lang en --model_format gpt4 --search_engine BingSearch --asy
```

### Synchronous vs. Asynchronous Mode

MindSearch can operate in two modes:
- **Synchronous Mode**: Processes requests sequentially
- **Asynchronous Mode**: Processes multiple requests concurrently using asynchronous agents

To enable asynchronous mode, add the `--asy` flag when starting the server.

For more details on the differences between these modes, see [Synchronous vs Asynchronous Mode](#4.2).

Sources: [README.md:44-66]()

## Configuration Flow Summary

The complete configuration process follows this sequence:

```mermaid
graph TD
    Start["Start Configuration"] --> ENV["1. Set Environment Variables"]
    ENV --> MODEL["2. Select Model Format"]
    MODEL --> SEARCH["3. Configure Search Engine"]
    SEARCH --> SERVER["4. Configure Server Options"]
    SERVER --> LAUNCH["Launch MindSearch"]
    
    ENV --> |".env file"| ENV_KEYS["API Keys & Endpoints"]
    MODEL --> |"--model_format parameter"| MODEL_OPTIONS["Model Options:\ninternlm_server\ngpt4\nqwen\netc."]
    SEARCH --> |"--search_engine parameter"| SEARCH_OPTIONS["Search Engines:\nDuckDuckGoSearch\nBingSearch\netc."]
    SERVER --> |"--lang, --asy parameters"| SERVER_OPTIONS["Language\nAsync Mode"]
```

Sources: [README.md:27-66]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides practical examples to get you started with MindSearch after completing installation and configuration. For detailed setup instructions, see [Installation](#2.1), and for advanced configuration options, see [Configuration](#2.2).

## Overview of MindSearch Usage Flow

The following diagram illustrates the basic workflow for using MindSearch:

```mermaid
graph TD
    Setup["Setup Environment"] --> StartBackend["Start Backend (mindsearch.app)"]
    StartBackend --> ChooseFrontend["Choose Frontend Interface"]
    ChooseFrontend --> React["React UI (frontend/React)"]
    ChooseFrontend --> Gradio["Gradio UI (mindsearch_gradio.py)"]
    ChooseFrontend --> Streamlit["Streamlit UI (mindsearch_streamlit.py)"]
    ChooseFrontend --> Terminal["Terminal Interface (mindsearch.terminal)"]
    ChooseFrontend --> DirectAPI["Direct API Calls (backend_example.py)"]
    React & Gradio & Streamlit & Terminal & DirectAPI --> SubmitQuery["Submit Search Query (route: /solve)"]
    SubmitQuery --> ReceiveResults["Receive Results (SSE stream)"]
```

Sources: [README.md:26-139]()

## Starting the Backend API Server

To start the MindSearch backend API server:

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy 
```

Key parameters:
- `--lang`: Language of the model (`en` for English, `cn` for Chinese)
- `--model_format`: Format of the LLM to use (e.g., `internlm_server`, `gpt4`)
- `--search_engine`: Web search engine to use (e.g., `DuckDuckGoSearch`, `BingSearch`)
- `--asy`: Deploy asynchronous agents for better performance

This starts a FastAPI server (default at http://localhost:8002) that processes search queries.

Sources: [README.md:45-66]()

## MindSearch Query Processing Flow

When you submit a query to MindSearch, it follows this process:

```mermaid
sequenceDiagram
    participant User
    participant API as "mindsearch.app FastAPI Server"
    participant Agent as "MindSearchAgent (mindsearch.agent)"
    participant LLM as "LLM Interface (mindsearch.agent.models)"
    participant Search as "WebSearcher (mindsearch.agent.browser)"
    
    User->>API: Submit Query to /solve endpoint
    API->>Agent: Process Query via solve_problem()
    
    loop "Query Processing"
        Agent->>LLM: Generate Sub-Questions
        Agent->>Search: Execute search_run()
        Search-->>Agent: Return SearchResult objects
        Agent->>LLM: Process Search Results
        LLM-->>Agent: Update WebSearchGraph
    end
    
    Agent->>LLM: Generate Final Answer
    LLM-->>Agent: Final Response text
    Agent-->>API: Return Response with References
    API-->>User: Stream Response via SSE
```

Sources: [Component Interaction Flow diagram]()

## Frontend Options

### 1. React Frontend

The React frontend provides a rich user interface with visualizations of the search graph:

```bash
# First configure the backend URL
HOST="127.0.0.1"
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts

# Start the React frontend
cd frontend/React
npm install
npm start
```

Sources: [README.md:71-97]()

### 2. Gradio Frontend

For a simpler interface with minimal setup:

```bash
python frontend/mindsearch_gradio.py
```

Sources: [README.md:98-102]()

### 3. Streamlit Frontend

For an interactive dashboard interface:

```bash
streamlit run frontend/mindsearch_streamlit.py
```

Sources: [README.md:103-108]()

### 4. Terminal Interface

For local debugging and testing:

```bash
python -m mindsearch.terminal
```

Sources: [README.md:141-144]()

## Using the Backend API Directly

For programmatic access to MindSearch without a frontend, you can interact with the API directly:

```python
# Example based on backend_example.py
import requests
import json

# Backend URL
url = "http://localhost:8002/solve"

# Example query
data = {
    "query": "What is quantum computing?",
    "stream": True
}

# Send request
response = requests.post(url, json=data, stream=True)

# Process streaming response
for line in response.iter_lines():
    if line:
        decoded_line = line.decode('utf-8')
        if decoded_line.startswith('data:'):
            try:
                json_data = json.loads(decoded_line[5:])
                print(json_data)
            except json.JSONDecodeError:
                print(f"Could not decode JSON: {decoded_line[5:]}")
```

The API returns a Server-Sent Events (SSE) streaming response with ongoing updates about the search process and final results.

Sources: [README.md:130-139]()

## Example Queries and Expected Behavior

Here are examples of different types of queries you can try with MindSearch:

| Query Type | Example Query | What MindSearch Does |
|------------|---------------|----------------------|
| Factual | "What is the capital of Japan?" | Searches for the fact, verifies it, and provides a direct answer with source references |
| Research | "Explain how mRNA vaccines work" | Breaks down the topic into sub-questions, searches for detailed information, and synthesizes a comprehensive answer |
| Comparison | "Compare solar and wind energy" | Identifies key comparison aspects, searches for information on each aspect, and presents a structured comparison |
| Current Events | "Latest developments in AI" | Searches for recent information, prioritizes newer sources, and summarizes current trends and developments |

For each query, MindSearch will:
1. Decompose the query into manageable sub-questions
2. Search for information from web sources
3. Process and evaluate the search results
4. Generate a comprehensive answer with references to the sources
5. Stream the results back to the user in real-time

## Changing Search Engines

To use a different search engine for your queries, specify it when starting the backend:

```bash
# Example using Bing Search
python -m mindsearch.app --lang en --model_format internlm_server --search_engine BingSearch --asy
```

Make sure you've configured the appropriate API keys in your `.env` file as described in [Configuration](#2.2).

Sources: [README.md:110-129]()

## MindSearch Component Architecture

The following diagram shows the components involved in processing a typical MindSearch query:

```mermaid
graph TD
    Query["User Query"] --> API["mindsearch.app"]
    
    subgraph "Backend Components"
        API --> Agent["MindSearchAgent"]
        Agent --> WebSearchGraph["WebSearchGraph"]
        Agent --> LLMInterface["LLM Interface"]
        WebSearchGraph --> WebSearcher["WebSearcher"]
    end
    
    LLMInterface --> ModelImpl["Model Implementation"]
    ModelImpl --> InternLM["InternLM Server"]
    ModelImpl --> GPT4["GPT-4"]
    ModelImpl --> OtherLLMs["Other LLMs"]
    
    WebSearcher --> SearchImpl["Search Implementation"]
    SearchImpl --> DDG["DuckDuckGoSearch"]
    SearchImpl --> Bing["BingSearch"]
    SearchImpl --> Brave["BraveSearch"]
    SearchImpl --> Google["GoogleSearch"]
    SearchImpl --> Tencent["TencentSearch"]
    
    Agent --> Response["Response with References"]
    Response --> Frontends["Frontend Interfaces"]
```

Sources: [Agent System Architecture diagram]()

## Frontend Comparison

```mermaid
graph LR
    subgraph "Frontend Options"
        React["React Frontend"]
        Gradio["Gradio Frontend"]
        Streamlit["Streamlit Frontend"]
        Terminal["Terminal Interface"]
    end
    
    subgraph "Features & Use Cases"
        React --> ReactFeatures["Rich UI with Search Graph Visualization\nFull-featured Web Interface"]
        Gradio --> GradioFeatures["Simple Interface\nQuick Setup\nEasy Integration"]
        Streamlit --> StreamlitFeatures["Interactive Dashboard\nWidgets & Controls\nData Visualization"]
        Terminal --> TerminalFeatures["Command-line Interface\nDebugging & Testing\nNo GUI Requirements"]
    end
```

Each frontend option offers different benefits depending on your use case:
- **React**: Best for production deployments and rich user experiences
- **Gradio**: Ideal for quick demos and simple interfaces
- **Streamlit**: Good for interactive dashboards and prototyping
- **Terminal**: Useful for debugging and headless environments

Sources: [README.md:67-108](), [README.md:141-144]()

## Troubleshooting

If you encounter issues with your MindSearch setup, check:

1. That your backend server is running (`mindsearch.app`)
2. That you've configured the correct environment variables in your `.env` file
3. That the search engine API keys are valid
4. That the frontend is correctly configured to connect to your backend

For more detailed troubleshooting guidance, see [Common Issues](#7.1).

---

# Page: Core Components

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

# Page: MindSearch Agent

# MindSearch Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)

</details>



## Purpose and Scope

This document provides a technical overview of the MindSearch Agent component, which serves as the central intelligence layer of the MindSearch system. The MindSearch Agent is responsible for processing user queries, decomposing them into searchable sub-questions, executing web searches, constructing search graphs, and generating comprehensive responses with proper references. For information about the larger system architecture, see [Architecture](#1.1), and for specific search integrations, see [Search Integration](#3.3).

## Component Overview

The MindSearch Agent implements an intelligent search process that mimics human search behavior by systematically exploring a topic through a graph-based approach. It leverages language models to generate meaningful sub-questions and process search results, creating a traceable path of search exploration.

```mermaid
graph TB
    subgraph "MindSearchAgent"
        direction TB
        Agent["MindSearchAgent/AsyncMindSearchAgent"] --> Forward["forward()"]
        Agent --> Action["ExecutionAction"]
        Forward --> WebSearchGraph["WebSearchGraph"]
        Forward --> RefManagement["Reference Management"]
        Forward --> LLMInterface["Language Model Interface"]
    end

    subgraph "Input/Output"
        UserQuery["User Query"] --> Agent
        Agent --> Response["Final Response"]
        Agent --> References["Reference Citations"]
        Agent --> SearchGraph["Search Graph Visualization"]
    end

    subgraph "External Components"
        WebSearchGraph --> SearchEngines["Search Engines"]
        LLMInterface --> Models["Language Models"]
    end
```

Sources: [mindsearch/agent/mindsearch_agent.py:55-131](mindsearch/agent/mindsearch_agent.py:55-131), [mindsearch/agent/__init__.py:28-82](mindsearch/agent/__init__.py:28-82)

## Agent Architecture

The MindSearch Agent consists of two main implementations:

1. **`MindSearchAgent`**: Synchronous implementation for standard execution
2. **`AsyncMindSearchAgent`**: Asynchronous implementation for non-blocking operations

Both implementations follow the same core architecture but differ in their execution model to accommodate different deployment scenarios.

```mermaid
classDiagram
    class StreamingAgentForInternLM {
        +agent
        +max_turn
        +finish_condition
    }
    
    class AsyncStreamingAgentForInternLM {
        +agent
        +max_turn
        +finish_condition
    }
    
    class MindSearchAgent {
        +summary_prompt
        +action
        +forward(message, session_id)
    }
    
    class AsyncMindSearchAgent {
        +summary_prompt
        +action
        +forward(message, session_id)
    }
    
    class ExecutionAction {
        +run(content, local_dict, global_dict)
    }
    
    class WebSearchGraph {
        +SEARCHER_CONFIG
        +is_async
        +add_root_node()
        +add_node()
        +add_edge()
        +add_response_node()
    }
    
    StreamingAgentForInternLM <|-- MindSearchAgent
    AsyncStreamingAgentForInternLM <|-- AsyncMindSearchAgent
    MindSearchAgent --> ExecutionAction : uses
    AsyncMindSearchAgent --> ExecutionAction : uses
    ExecutionAction --> WebSearchGraph : creates and manages
```

Sources: [mindsearch/agent/mindsearch_agent.py:55-131](mindsearch/agent/mindsearch_agent.py:55-131), [mindsearch/agent/mindsearch_agent.py:133-210](mindsearch/agent/mindsearch_agent.py:133-210)

## Initialization Process

The MindSearch Agent is initialized through the `init_agent` function, which configures the agent with the appropriate language model, search engines, and prompt templates.

```mermaid
sequenceDiagram
    participant Caller
    participant InitAgent as "init_agent()"
    participant LLMFactory as "LLM Factory"
    participant MindSearchAgent as "MindSearchAgent/AsyncMindSearchAgent"
    participant WebBrowser as "WebBrowser/AsyncWebBrowser"
    
    Caller->>InitAgent: Call with parameters
    Note over InitAgent: Parameters include:
    Note over InitAgent: - lang (cn/en)
    Note over InitAgent: - model_format
    Note over InitAgent: - search_engine
    Note over InitAgent: - use_async
    
    InitAgent->>LLMFactory: Get LLM config
    LLMFactory-->>InitAgent: Return LLM config
    
    alt use_async is True
        InitAgent->>LLMFactory: Adapt for async
    end
    
    InitAgent->>+WebBrowser: Configure search plugins
    Note over WebBrowser: Configure with:
    Note over WebBrowser: - search_engine
    Note over WebBrowser: - topk
    Note over WebBrowser: - API keys
    WebBrowser-->>-InitAgent: Return configured plugins
    
    InitAgent->>+MindSearchAgent: Create agent instance
    Note over MindSearchAgent: Configure with:
    Note over MindSearchAgent: - LLM
    Note over MindSearchAgent: - template
    Note over MindSearchAgent: - output_format
    Note over MindSearchAgent: - searcher_cfg
    Note over MindSearchAgent: - summary_prompt
    MindSearchAgent-->>-InitAgent: Return configured agent
    
    InitAgent-->>Caller: Return initialized agent
```

Sources: [mindsearch/agent/__init__.py:28-82](mindsearch/agent/__init__.py:28-82)

## Core Functionality

### Agent Processing Flow

The core functionality of the MindSearch Agent is implemented in the `forward` method, which processes user queries and manages the search and response generation process.

```mermaid
sequenceDiagram
    participant User
    participant MindSearchAgent
    participant LLM
    participant ExecutionAction
    participant WebSearchGraph
    
    User->>MindSearchAgent: Send query
    activate MindSearchAgent
    
    MindSearchAgent->>MindSearchAgent: Initialize graph state
    
    loop Until completion or max turns
        MindSearchAgent->>LLM: Process query
        LLM-->>MindSearchAgent: Generate tool usage or response
        
        alt Tool usage requested
            MindSearchAgent->>ExecutionAction: Execute action
            ExecutionAction->>WebSearchGraph: Manage search graph
            WebSearchGraph-->>ExecutionAction: Return search results
            ExecutionAction-->>MindSearchAgent: Return execution results
            
            MindSearchAgent->>MindSearchAgent: Generate references
            MindSearchAgent->>MindSearchAgent: Update graph state
            
            alt Finish condition met
                MindSearchAgent->>LLM: Request final summary
                LLM-->>MindSearchAgent: Generate final response
                MindSearchAgent-->>User: Return final response
                break
            end
        else Direct response
            MindSearchAgent-->>User: Return response
            break
        end
    end
    
    deactivate MindSearchAgent
```

Sources: [mindsearch/agent/mindsearch_agent.py:69-131](mindsearch/agent/mindsearch_agent.py:69-131), [mindsearch/agent/mindsearch_agent.py:149-210](mindsearch/agent/mindsearch_agent.py:149-210)

### Reference Management

A critical component of the MindSearch Agent is reference management, which ensures that all information provided in the response is properly attributed to search results.

```mermaid
graph TB
    subgraph "Reference Management"
        direction LR
        RefProcess["_generate_references_from_graph()"] --> UpdateRef["_update_ref()"]
        RefProcess --> ExtractUrl["Extract URL references"]
        
        UpdateRef --> AdjustIndices["Adjust reference indices"]
        UpdateRef --> UpdatedRefs["Updated references"]
        
        ExtractUrl --> RefMap["Reference to URL mapping"]
    end

    subgraph "Graph Integration"
        SearchResults["Search Results"] --> RefProcess
        RefProcess --> FormattedRefs["Formatted References"]
        FormattedRefs --> FinalResponse["Final Response"]
    end
```

Sources: [mindsearch/agent/mindsearch_agent.py:14-52](mindsearch/agent/mindsearch_agent.py:14-52)

## Web Search Graph Management

The MindSearch Agent uses a Web Search Graph to systematically explore and organize search queries and results. The graph is a directed structure where:

- Nodes represent questions or sub-questions
- Edges represent relationships between questions
- The root node is the original user query
- Search results are associated with individual nodes
- The final response node synthesizes information from all search nodes

```mermaid
graph TD
    subgraph "WebSearchGraph Structure"
        Root["Root Node\n(Original Query)"]
        Sub1["Sub-Question 1"]
        Sub2["Sub-Question 2"]
        Sub3["Sub-Question 3"]
        Sub4["Sub-Question 4"]
        Response["Response Node\n(Final Answer)"]
        
        Root --> Sub1
        Root --> Sub2
        Sub1 --> Sub3
        Sub2 --> Sub4
        Sub1 --> Response
        Sub2 --> Response
        Sub3 --> Response
        Sub4 --> Response
    end
    
    subgraph "Node Contents"
        Sub1 --- Search1["Search Results 1"]
        Sub2 --- Search2["Search Results 2"]
        Sub3 --- Search3["Search Results 3"]
        Sub4 --- Search4["Search Results 4"]
    end
```

Sources: [mindsearch/agent/mindsearch_agent.py:10-10](mindsearch/agent/mindsearch_agent.py:10-10), [mindsearch/agent/mindsearch_agent.py:35-52](mindsearch/agent/mindsearch_agent.py:35-52)

## API and Interaction

### Agent Configuration Parameters

The MindSearch Agent accepts several configuration parameters during initialization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `searcher_cfg` | dict | Configuration for the web searcher |
| `summary_prompt` | str | Prompt template for generating the final response |
| `finish_condition` | callable | Function determining when to generate final response |
| `max_turn` | int | Maximum number of interaction turns |
| `llm` | object | Language model implementation |
| `template` | str | Template for the agent's system prompt |
| `output_format` | object | Parser for formatting agent outputs |

Sources: [mindsearch/agent/mindsearch_agent.py:55-67](mindsearch/agent/mindsearch_agent.py:55-67), [mindsearch/agent/mindsearch_agent.py:133-147](mindsearch/agent/mindsearch_agent.py:133-147), [mindsearch/agent/__init__.py:59-81](mindsearch/agent/__init__.py:59-81)

### Message Flow and Structure

The agent processes and generates messages with specific structures to support the search and response generation process:

| Message Component | Description |
|-------------------|-------------|
| `sender` | Entity sending the message (user, agent, ActionExecutor) |
| `content` | Main content of the message |
| `formatted` | Additional data including graph state and tool information |
| `stream_state` | Indicates the current processing stage |

Sources: [mindsearch/agent/mindsearch_agent.py:72-98](mindsearch/agent/mindsearch_agent.py:72-98), [mindsearch/agent/mindsearch_agent.py:111-129](mindsearch/agent/mindsearch_agent.py:111-129)

## Language Model Integration

The MindSearch Agent is designed to work with various language models, with built-in support for:

1. InternLM models (via server or Hugging Face)
2. GPT models
3. Other LLM implementations

The language model is used for:
- Generating sub-questions from the original query
- Processing search results
- Generating the final comprehensive response

Sources: [mindsearch/agent/__init__.py:10-10](mindsearch/agent/__init__.py:10-10), [mindsearch/agent/__init__.py:33-44](mindsearch/agent/__init__.py:33-44)

## Prompting System

The MindSearch Agent uses a sophisticated prompting system to guide the language model's behavior during different stages of the search process:

```mermaid
graph TD
    subgraph "Prompt Templates"
        GRAPH_PROMPT["GRAPH_PROMPT_CN/EN\nInstructions for graph construction"]
        SEARCHER_SYSTEM_PROMPT["SEARCHER_SYSTEM_PROMPT_CN/EN\nInstructions for search behavior"]
        SEARCHER_INPUT_TEMPLATE["SEARCHER_INPUT_TEMPLATE_CN/EN\nStructure for search queries"]
        SEARCHER_CONTEXT_TEMPLATE["SEARCHER_CONTEXT_TEMPLATE_CN/EN\nStructure for context"]
        FINAL_RESPONSE["FINAL_RESPONSE_CN/EN\nInstructions for final answer"]
    end
    
    subgraph "Usage Points"
        GRAPH_PROMPT --> GraphConstruction["Graph Construction\nGuides LLM in building the search graph"]
        SEARCHER_SYSTEM_PROMPT --> SearcherBehavior["Searcher Behavior\nDefines how search tools are used"]
        SEARCHER_INPUT_TEMPLATE --> QueryStructure["Query Structure\nFormats questions for search"]
        SEARCHER_CONTEXT_TEMPLATE --> ContextManagement["Context Management\nMaintains search history"]
        FINAL_RESPONSE --> ResponseGeneration["Response Generation\nGenerates final answer with references"]
    end
```

Sources: [mindsearch/agent/mindsearch_prompt.py:3-326](mindsearch/agent/mindsearch_prompt.py:3-326), [mindsearch/agent/__init__.py:12-21](mindsearch/agent/__init__.py:12-21)

## Synchronous vs. Asynchronous Mode

The MindSearch Agent provides both synchronous and asynchronous implementations to accommodate different use cases:

| Feature | `MindSearchAgent` | `AsyncMindSearchAgent` |
|---------|-------------------|------------------------|
| Base Class | `StreamingAgentForInternLM` | `AsyncStreamingAgentForInternLM` |
| Processing | Blocking | Non-blocking |
| Web Search | Synchronous | Asynchronous |
| Use Case | Simple integrations, scripts | Web servers, UIs with concurrency |
| Method Signatures | Standard Python methods | Async/await methods |

Sources: [mindsearch/agent/mindsearch_agent.py:55-131](mindsearch/agent/mindsearch_agent.py:55-131), [mindsearch/agent/mindsearch_agent.py:133-210](mindsearch/agent/mindsearch_agent.py:133-210)

## Integration with Frontend

The MindSearch Agent is designed to work with various frontend interfaces through its streaming response mechanism. The agent yields incremental results, including:

1. Partial responses as they are generated
2. Search graph updates
3. References to search results
4. The final comprehensive response

This streaming design allows frontends to provide real-time feedback to users as the search progresses.

Sources: [mindsearch/agent/mindsearch_agent.py:94-96](mindsearch/agent/mindsearch_agent.py:94-96), [mindsearch/agent/mindsearch_agent.py:106-107](mindsearch/agent/mindsearch_agent.py:106-107)

## Conclusion

The MindSearch Agent represents the core intelligence of the MindSearch system, providing a sophisticated approach to web search that leverages language models to mimic human search behavior. Through its graph-based search methodology, the agent systematically explores complex queries by decomposing them into searchable sub-questions, gathering information from various sources, and synthesizing comprehensive responses with proper attribution.

---

# Page: Language Models

# Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/agent/models.py](mindsearch/agent/models.py)

</details>



## Purpose and Scope

This page documents the language model integrations available in MindSearch, explaining the supported LLM types, their configuration options, and how they interface with the rest of the system. This documentation focuses specifically on the language model components; for information about how these models are used by the MindSearch Agent, see [MindSearch Agent](#3.1).

## LLM Integration Architecture

MindSearch integrates with various language models through a flexible adapter pattern. The system leverages the `lagent` library to provide a consistent interface across different model types, whether they are running locally or accessed through cloud APIs.

```mermaid
graph TD
    subgraph "MindSearch System"
        Agent["MindSearchAgent"]
        LLMInterface["LLM Interface Layer"]
    end
    
    Agent --> LLMInterface
    
    subgraph "LLM Implementations"
        LLMInterface --> LocalModels["Local Models"]
        LLMInterface --> CloudModels["Cloud Models"]
        
        LocalModels --> LMDeployServer["LMDeployServer"]
        LocalModels --> LMDeployClient["LMDeployClient"]
        LocalModels --> HFTransformer["HFTransformerCasualLM"]
        
        CloudModels --> GPTAPI["GPTAPI"]
    end
    
    subgraph "Model Types"
        LMDeployServer --> InternLMServer["InternLM 2.5-7b-chat (Server)"]
        LMDeployClient --> InternLMClient["InternLM 2.5-7b-chat (Client)"]
        HFTransformer --> InternLMHF["InternLM 2.5-7b-chat (HF)"]
        
        GPTAPI --> GPT4["GPT-4 Turbo"]
        GPTAPI --> Qwen["Qwen Max Long Context"]
        GPTAPI --> InternLMSilicon["InternLM Silicon"]
    end
```

Sources: [mindsearch/agent/models.py:1-95]()

## Supported Language Models

MindSearch supports two primary categories of language models:

### Local Models

These models run on your local machine or a specified server:

1. **InternLM Server**
   - Implemented using `LMDeployServer`
   - Runs a local instance of InternLM 2.5-7b-chat
   - Requires the model to be downloaded locally

2. **InternLM Client**
   - Implemented using `LMDeployClient` 
   - Connects to an already running InternLM server at a specified URL
   - Default connection to `http://127.0.0.1:23333`

3. **InternLM HuggingFace**
   - Implemented using `HFTransformerCasualLM`
   - Loads InternLM 2.5-7b-chat through the HuggingFace Transformers library
   - Requires the model to be downloaded locally

### Cloud Models

These models are accessed via remote APIs:

1. **GPT-4 Turbo**
   - Implemented using `GPTAPI`
   - Connects to OpenAI's API
   - Requires an OpenAI API key

2. **Qwen Max Long Context**
   - Implemented using `GPTAPI`
   - Connects to Alibaba Cloud's DashScope API
   - Requires a Qwen API key

3. **InternLM Silicon**
   - Implemented using `GPTAPI`
   - Connects to Silicon API to access InternLM 2.5-7b-chat
   - Requires a Silicon API key

Sources: [mindsearch/agent/models.py:12-95]()

## Model Configuration Details

Each model in MindSearch is configured with specific parameters that control its behavior. The following table summarizes the configuration parameters available for each model type:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `type` | The implementation class for the model | `LMDeployServer`, `LMDeployClient`, `HFTransformerCasualLM`, `GPTAPI` |
| `path` / `model_type` | The model path or identifier | e.g., "internlm/internlm2_5-7b-chat", "gpt-4-turbo" |
| `meta_template` | The template for formatting messages | Model-specific templates |
| `top_p` | Nucleus sampling parameter | 0.8 (typical) |
| `top_k` | Number of highest probability tokens to consider | 1 or None |
| `temperature` | Controls randomness (higher = more random) | 0 to 1 (0 for deterministic responses) |
| `max_new_tokens` | Maximum number of tokens to generate | 4096-8192 |
| `repetition_penalty` | Penalty for repeating tokens | 1.02 (typical) |
| `stop_words` | Tokens that signal the end of generation | e.g., ["<\|im_end\|>"] |

Sources: [mindsearch/agent/models.py:12-95]()

## Model Configuration Examples

### InternLM Server Configuration

```mermaid
graph TD
    subgraph "internlm_server Configuration"
        Config["LMDeployServer Configuration"]
        Config --> Path["path: internlm/internlm2_5-7b-chat"]
        Config --> ModelName["model_name: internlm2_5-7b-chat"]
        Config --> Template["meta_template: INTERNLM2_META"]
        Config --> Parameters["Parameters:
        - top_p: 0.8
        - top_k: 1
        - temperature: 0
        - max_new_tokens: 8192
        - repetition_penalty: 1.02
        - stop_words: ['<|im_end|>']"]
    end
```

Sources: [mindsearch/agent/models.py:12-23]()

### Cloud API (GPT-4) Configuration

```mermaid
graph TD
    subgraph "gpt4 Configuration"
        Config["GPTAPI Configuration"]
        Config --> ModelType["model_type: gpt-4-turbo"]
        Config --> APIKey["key: OPENAI_API_KEY from environment"]
        Config --> APIBase["api_base: OPENAI_API_BASE from environment"]
    end
```

Sources: [mindsearch/agent/models.py:50-56]()

## LLM Integration Code Structure

The following diagram illustrates how model configurations are structured in the codebase:

```mermaid
graph LR
    subgraph "models.py"
        Imports["Import LLM Classes from lagent.llms"]
        ModelDefs["Model Definition Dictionaries"]
    end
    
    Imports --> ModelDefs
    
    subgraph "Model Definitions"
        ModelDefs --> InternLMServer["internlm_server dict"]
        ModelDefs --> InternLMClient["internlm_client dict"]
        ModelDefs --> InternLMHF["internlm_hf dict"]
        ModelDefs --> GPT4["gpt4 dict"]
        ModelDefs --> Qwen["qwen dict"]
        ModelDefs --> InternLMSilicon["internlm_silicon dict"]
    end
    
    subgraph "Implementation Classes"
        LMDeployServer["LMDeployServer Class"]
        LMDeployClient["LMDeployClient Class"]
        HFTransformer["HFTransformerCasualLM Class"]
        GPTAPI["GPTAPI Class"]
    end
    
    InternLMServer --> LMDeployServer
    InternLMClient --> LMDeployClient
    InternLMHF --> HFTransformer
    GPT4 --> GPTAPI
    Qwen --> GPTAPI
    InternLMSilicon --> GPTAPI
```

Sources: [mindsearch/agent/models.py:1-95]()

## Environment Variables for API Keys

For cloud-based models, MindSearch uses environment variables to store API keys securely:

| Environment Variable | Used By | Default Fallback |
|----------------------|---------|------------------|
| `OPENAI_API_KEY` | GPT-4 configuration | "YOUR OPENAI API KEY" |
| `OPENAI_API_BASE` | GPT-4 API endpoint | "https://api.openai.com/v1/chat/completions" |
| `QWEN_API_KEY` | Qwen configuration | "YOUR QWEN API KEY" |
| `SILICON_API_KEY` | InternLM Silicon configuration | "YOUR SILICON API KEY" |

Sources: [mindsearch/agent/models.py:50-95]()

## Using Models in MindSearch

To use a specific model in MindSearch, you would typically:

1. Ensure necessary environment variables are set for API keys (for cloud models)
2. Select the model configuration in your MindSearch configuration
3. For local models, ensure the model files are downloaded and accessible

The model configurations are defined as Python dictionaries that can be imported and passed to the MindSearch agent. Each model type implements a consistent interface, allowing the agent to interact with them in a uniform way regardless of the underlying implementation.

Sources: [mindsearch/agent/models.py:1-95]()

## Adding Custom Models

While not explicitly shown in the provided code, the modular architecture of MindSearch's language model integration allows for adding custom models by:

1. Creating a new model configuration dictionary following the pattern of existing ones
2. Using an appropriate implementation class from `lagent.llms` or creating a custom one
3. Configuring the parameters to match the requirements of your model

For more information on extending MindSearch with custom features, see [Adding New Features](#8.2).

---

# Page: Search Integration

# Search Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)

</details>



This page documents how MindSearch integrates with various search engines to enable web search capabilities. It covers the supported search engines, their configuration requirements, and how search functionality is integrated into the MindSearch system. For information about the Web Search Graph architecture that builds on top of this functionality, see [Web Search Graph](#3.4).

## Search Integration Architecture

MindSearch's search functionality is built around a plugin-based architecture that allows it to interface with multiple search engines. The search integration is implemented through a searcher component that wraps different search engine APIs in a common interface.

```mermaid
graph TD
    subgraph "MindSearch Agent"
        Agent["MindSearchAgent"]
        WebSearchGraph["WebSearchGraph"]
    end
    
    subgraph "Search Integration Layer"
        WebBrowser["WebBrowser / AsyncWebBrowser"]
        SearcherConfig["searcher_cfg"]
    end
    
    subgraph "Search Engine Providers"
        DDG["DuckDuckGoSearch"]
        Bing["BingSearch"]
        Brave["BraveSearch"]
        Google["GoogleSearch"]
        Tencent["TencentSearch"]
    end
    
    Agent --> WebSearchGraph
    WebSearchGraph --> WebBrowser
    WebBrowser --> |"searcher_type"| SearcherConfig
    SearcherConfig --> DDG
    SearcherConfig --> Bing
    SearcherConfig --> Brave
    SearcherConfig --> Google
    SearcherConfig --> Tencent

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [mindsearch/agent/__init__.py:44-58](), [mindsearch/agent/mindsearch_agent.py:64]()

## Supported Search Engines

MindSearch supports multiple search engines, each with different capabilities and configuration requirements:

| Search Engine | Configuration Key | Authentication Requirements | Description |
|---------------|-------------------|----------------------------|-------------|
| DuckDuckGoSearch | `DuckDuckGoSearch` | No API key required | DuckDuckGo search engine |
| BingSearch | `BingSearch` | API key (`WEB_SEARCH_API_KEY`) | Microsoft Bing search engine |
| BraveSearch | `BraveSearch` | API key (`WEB_SEARCH_API_KEY`) | Brave search web API engine |
| GoogleSearch | `GoogleSearch` | API key (`WEB_SEARCH_API_KEY`) | Google Serper web search API engine |
| TencentSearch | `TencentSearch` | Secret ID and Secret Key (`TENCENT_SEARCH_SECRET_ID`, `TENCENT_SEARCH_SECRET_KEY`) | Tencent search API engine |

Sources: [README.md:57-64](), [mindsearch/agent/__init__.py:47-58]()

## Search Engine Configuration

Search engines are configured during agent initialization in the `init_agent` function. The configuration includes the searcher type, result limit, and API credentials.

```mermaid
flowchart LR
    subgraph "Initialize Agent"
        A["init_agent()"]
        B["Create WebBrowser Plugin"]
        C["Configure Search Engine"]
        D["Initialize MindSearchAgent"]
    end
    
    subgraph "Search Engine Configuration"
        E["Standard Search Engines"]
        F["TencentSearch"]
        G["WebBrowser / AsyncWebBrowser"]
    end
    
    A --> B
    B --> C
    C --> D
    
    C --> |"if standard search engine"| E
    C --> |"if TencentSearch"| F
    E --> |"configure with API key"| G
    F --> |"configure with secret ID/key"| G
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [mindsearch/agent/__init__.py:27-82]()

### Configuration Process

The search engine configuration is handled during agent initialization:

1. The search engine type is specified through the `search_engine` parameter of `init_agent`
2. A WebBrowser or AsyncWebBrowser plugin is created with the specified search engine type
3. API credentials are loaded from environment variables:
   - Most search engines use the `WEB_SEARCH_API_KEY` environment variable
   - TencentSearch uses `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY`

The configuration is passed to the MindSearchAgent through the `searcher_cfg` parameter, which includes:
- The LLM to use for processing search results
- The plugins array containing the WebBrowser plugin
- Templates for user input and context
- Output format for search results

Sources: [mindsearch/agent/__init__.py:59-79]()

## Search Execution Flow

The search execution in MindSearch follows a structured process, from the user's initial query to the final answer generation:

```mermaid
sequenceDiagram
    participant User
    participant Agent as MindSearchAgent
    participant Graph as WebSearchGraph
    participant Browser as WebBrowser
    participant Engine as Search Engine
    
    User->>Agent: Submit Query
    Agent->>Graph: Process Query
    Graph->>Browser: Generate Search Query
    Browser->>Engine: Execute Search
    Engine-->>Browser: Return Search Results
    Browser-->>Graph: Process Results
    Graph-->>Agent: Update Knowledge
    
    loop For each sub-question
        Agent->>Graph: Add Search Node
        Graph->>Browser: Execute Sub-search
        Browser->>Engine: Search
        Engine-->>Browser: Return Results
        Browser-->>Graph: Update Graph
    end
    
    Graph-->>Agent: Generate Final Answer with References
    Agent-->>User: Return Comprehensive Response
```

Sources: [mindsearch/agent/mindsearch_agent.py:69-130](), [mindsearch/agent/mindsearch_agent.py:133-210]()

## Search Result Processing

MindSearch processes search results through a reference management system that:

1. Tracks and maintains references to search results
2. Updates reference numbering as new results are added
3. Generates a comprehensive list of references for the final response

### Reference Management Process

```mermaid
graph TD
    subgraph "Reference Processing"
        A["Execute Search"]
        B["Process Results"]
        C["Update References"]
        D["Generate Reference List"]
    end
    
    subgraph "Reference Data Structure"
        E["ref2url Dictionary"]
        F["Reference Numbering"]
        G["Updated References"]
    end
    
    A --> B
    B --> C
    C --> D
    
    B --> E
    C --> F
    F --> G
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [mindsearch/agent/mindsearch_agent.py:14-32](), [mindsearch/agent/mindsearch_agent.py:35-52]()

### Reference Formatting

References in MindSearch are formatted using a specific syntax:

- Each reference is marked with a `[[number]]` format
- Multiple references can be combined as `[[number1]][[number2]]`
- References are tracked in a `ref2url` dictionary that maps reference numbers to their source URLs
- The final response includes all references with proper attribution

Sources: [mindsearch/agent/mindsearch_prompt.py:15-16](), [mindsearch/agent/mindsearch_prompt.py:32-33]()

## Implementation Details

### Search Engine Integration

The search engine integration is implemented through WebBrowser and AsyncWebBrowser classes from the lagent library. These classes provide a common interface for different search engines:

```
WebBrowser (Synchronous)               AsyncWebBrowser (Asynchronous)
    │                                       │
    ├── DuckDuckGoSearch                    ├── DuckDuckGoSearch
    ├── BingSearch                          ├── BingSearch
    ├── BraveSearch                         ├── BraveSearch
    ├── GoogleSearch                        ├── GoogleSearch
    └── TencentSearch                       └── TencentSearch
```

The WebSearchGraph class stores the search engine configuration in its `SEARCHER_CONFIG` class variable:

```python
WebSearchGraph.SEARCHER_CONFIG = searcher_cfg
```

For asynchronous execution, additional configuration is needed:

```python
WebSearchGraph.is_async = True
WebSearchGraph.start_loop()
```

Sources: [mindsearch/agent/mindsearch_agent.py:64-66](), [mindsearch/agent/mindsearch_agent.py:142-145]()

### Setting Up Search Engines

To use a different search engine, you need to:

1. Select the appropriate search engine type when initializing the agent
2. Set the required API keys/credentials in your environment variables
3. For custom configurations, you may need to modify the `searcher_cfg` in the `init_agent` function

Example configuration for standard search engines:

```python
plugins = [dict(
    type=WebBrowser,
    searcher_type="BingSearch",
    topk=6,
    api_key=os.getenv("WEB_SEARCH_API_KEY"),
)]
```

Example configuration for TencentSearch:

```python
plugins = [dict(
    type=WebBrowser,
    searcher_type="TencentSearch",
    topk=6,
    secret_id=os.getenv("TENCENT_SEARCH_SECRET_ID"),
    secret_key=os.getenv("TENCENT_SEARCH_SECRET_KEY"),
)]
```

Sources: [mindsearch/agent/__init__.py:47-58]()

## Asynchronous vs Synchronous Search

MindSearch supports both synchronous and asynchronous search execution:

| Mode | Class | Description |
|------|-------|-------------|
| Synchronous | `MindSearchAgent` | Executes searches sequentially |
| Asynchronous | `AsyncMindSearchAgent` | Executes searches concurrently |

To enable asynchronous search:

1. Set the `use_async` parameter to `True` when initializing the agent
2. The system will use `AsyncWebBrowser` instead of `WebBrowser`
3. For more information on asynchronous operations, see [Synchronous vs Asynchronous Mode](#4.2)

Sources: [mindsearch/agent/__init__.py:28-44](), [mindsearch/agent/__init__.py:59-82]()

## Conclusion

MindSearch's search integration provides a flexible and extensible framework for incorporating various search engines into the system. By supporting multiple search engines and providing both synchronous and asynchronous execution modes, MindSearch enables efficient web search functionality for AI agents.

When implementing custom search functionality or adding new search engines, developers should consider:

1. The authentication requirements for the search engine
2. The format of search results and how they need to be processed
3. Whether synchronous or asynchronous execution is more appropriate for the use case

---

# Page: Web Search Graph

# Web Search Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)

</details>



The Web Search Graph is a core component of the MindSearch system that manages the process of decomposing complex search queries into simpler sub-questions, executing web searches for these sub-questions, and organizing the results into a coherent graph structure. This structured approach enables MindSearch to tackle complex queries by breaking them down into manageable parts, similar to how humans approach research questions.

For information about the MindSearch Agent that uses this graph, see [MindSearch Agent](#3.1).

## Purpose and Architecture

The Web Search Graph serves as the structural backbone for the agent's reasoning process. It creates a directed graph where nodes represent questions and search results, while edges represent the relationships between questions. This structure allows the system to:

1. Systematically decompose complex queries
2. Track the relationships between sub-questions
3. Organize search results in a meaningful way
4. Generate comprehensive answers with proper citations

```mermaid
graph TD
    subgraph "MindSearch System"
        User(["User"]) --> Query["Complex Query"]
        Query --> MSAgent["MindSearchAgent"]
        
        subgraph "Web Search Graph"
            Root["Root Node\n(Original Query)"]
            Sub1["Sub-Question 1"]
            Sub2["Sub-Question 2"] 
            SubN["Sub-Question N"]
            Response["Response Node\n(Final Answer)"]
            
            Root --> Sub1
            Root --> Sub2
            Root --> SubN
            Sub1 --> Response
            Sub2 --> Response
            SubN --> Response
        end
        
        MSAgent --> WebSearchGraph["WebSearchGraph Class"]
        WebSearchGraph --> Root
        WebSearchGraph --> SearchModule["Web Search Module"]
        SearchModule --> SearchEngines["Search Engines"]
    end
```

Sources: [mindsearch/agent/mindsearch_agent.py:10](), [mindsearch/agent/mindsearch_agent.py:64-67]()

## Core Components and Class Structure

The Web Search Graph system primarily consists of the `WebSearchGraph` class and the related `ExecutionAction` class that manipulates it.

```mermaid
classDiagram
    class WebSearchGraph {
        -nodes: Dict[str, Dict]
        -adjacency_list: Dict[str, List[str]]
        -SEARCHER_CONFIG: dict
        -is_async: bool
        +add_root_node(node_content, node_name="root")
        +add_node(node_name, node_content) str
        +add_response_node(node_name="response")
        +add_edge(start_node, end_node)
        +reset()
        +node(node_name) Dict
        +start_loop()
    }
    
    class ExecutionAction {
        +run(content, local_dict, global_dict, use_graph) Generator
    }
    
    class MindSearchAgent {
        -action: ExecutionAction
        -summary_prompt: str
        +forward(message, session_id) Generator
    }
    
    MindSearchAgent --> ExecutionAction: uses
    ExecutionAction --> WebSearchGraph: manipulates
    WebSearchGraph --> "Search Engines": queries
```

Sources: [mindsearch/agent/mindsearch_agent.py:10-67](), [mindsearch/agent/mindsearch_prompt.py:83-181]()

## Node Structure and Types

The Web Search Graph contains several types of nodes, each serving a specific purpose in the search process:

| Node Type | Purpose | Creation Method |
|-----------|---------|----------------|
| Root Node | Stores the original user query | `add_root_node()` |
| Search Node | Contains a sub-question and its search results | `add_node()` |
| Response Node | Contains the final comprehensive answer | `add_response_node()` |

Each node in the graph is stored as an entry in the `nodes` dictionary, with metadata including:

- Content (the question or answer text)
- Type (root, search, or response)
- Search results (for search nodes)
- Response content (for the response node)

Sources: [mindsearch/agent/mindsearch_prompt.py:89-164]()

## Graph Construction Process

The Web Search Graph is built incrementally as the MindSearchAgent processes a query:

```mermaid
sequenceDiagram
    participant User
    participant MSAgent as MindSearchAgent
    participant WSGraph as WebSearchGraph
    participant LLM as Language Model
    participant Search as Search Module
    
    User->>MSAgent: Submit Query
    MSAgent->>WSGraph: add_root_node(query)
    
    loop Query Decomposition
        MSAgent->>LLM: Generate Sub-Questions
        LLM-->>MSAgent: Sub-Questions
        
        loop For Each Sub-Question
            MSAgent->>WSGraph: add_node(sub_question)
            WSGraph->>Search: Execute Search
            Search-->>WSGraph: Search Results
            WSGraph-->>MSAgent: Updated Graph State
            MSAgent->>WSGraph: add_edge(parent, new_node)
        end
        
        MSAgent->>LLM: Evaluate if more information needed
    end
    
    MSAgent->>WSGraph: add_response_node()
    MSAgent->>LLM: Generate Final Answer
    LLM-->>MSAgent: Final Answer with Citations
    MSAgent-->>User: Return Answer
```

Sources: [mindsearch/agent/mindsearch_agent.py:69-130](), [mindsearch/agent/mindsearch_prompt.py:166-175]()

## API Reference

The WebSearchGraph class provides the following key methods:

### add_root_node

Adds the original question as the root node of the graph.

**Parameters:**
- `node_content` (str): The user's original query
- `node_name` (str, optional): Node name, defaults to 'root'

### add_node

Adds a sub-question node and performs a web search for that question.

**Parameters:**
- `node_name` (str): A unique identifier for the node
- `node_content` (str): The sub-question content

**Returns:**
- Search results for the sub-question

### add_response_node

Adds a final response node to the graph once sufficient information has been gathered.

**Parameters:**
- `node_name` (str, optional): Node name, defaults to 'response'

### add_edge

Creates a directed edge between two nodes, establishing their relationship.

**Parameters:**
- `start_node` (str): Starting node name
- `end_node` (str): Ending node name

### reset

Resets the graph by clearing all nodes and edges.

### node

Retrieves information about a specific node.

**Parameters:**
- `node_name` (str): The node name to retrieve
  
**Returns:**
- Node information including content, type, and other metadata

Sources: [mindsearch/agent/mindsearch_prompt.py:94-165]()

## Example Graph Structure

Below is an example of how a Web Search Graph might be structured for a complex query about climate change:

```mermaid
graph TD
    Root["root: What are the main causes and effects of climate change,\nand what solutions are being implemented globally?"]
    
    Causes["causes: What are the main causes of climate change?"]
    Effects["effects: What are the primary effects of climate change?"]
    Solutions["solutions: What solutions are being implemented\nglobally to address climate change?"]
    
    EffectsSub1["effects_oceans: How is climate change affecting oceans?"]
    EffectsSub2["effects_agriculture: How is climate change\nimpacting agriculture?"]
    
    SolutionsSub1["solutions_renewable: What renewable energy\nsolutions are being adopted?"]
    SolutionsSub2["solutions_policy: What policy measures are\ncountries implementing?"]
    
    Response["response: Comprehensive answer with citations\nto all search results"]
    
    Root --> Causes
    Root --> Effects
    Root --> Solutions
    
    Effects --> EffectsSub1
    Effects --> EffectsSub2
    
    Solutions --> SolutionsSub1
    Solutions --> SolutionsSub2
    
    Causes --> Response
    EffectsSub1 --> Response
    EffectsSub2 --> Response
    SolutionsSub1 --> Response
    SolutionsSub2 --> Response
```

Sources: [mindsearch/agent/mindsearch_prompt.py:166-175]()

## Integration with MindSearchAgent

The MindSearchAgent is responsible for building and managing the Web Search Graph. It initializes the graph at the start of processing a query and progressively builds it through these steps:

1. Adds the user's query as the root node
2. Uses the LLM to analyze and decompose the query into sub-questions
3. Adds each sub-question as a node and connects it to its parent question
4. Executes searches for each sub-question and stores the results
5. Continues decomposing complex sub-questions if necessary
6. Once sufficient information is gathered, adds a response node
7. Generates a comprehensive answer using all collected information

The graph state is updated after each action and passed along with messages to maintain context throughout the process.

Sources: [mindsearch/agent/mindsearch_agent.py:69-130](), [mindsearch/agent/mindsearch_agent.py:133-210]()

## Reference Management

An important feature of the Web Search Graph is its ability to track and manage references to search results. The `_generate_references_from_graph` function extracts references from the graph and formats them for inclusion in the final response:

```python
def _generate_references_from_graph(graph: Dict[str, dict]) -> Tuple[str, Dict[int, dict]]:
    ptr, references, references_url = 0, [], {}
    for name, data_item in graph.items():
        if name in ["root", "response"]:
            continue
        # extract reference information from each search node
        ref2url = {...}  # mapping of reference numbers to URLs
        # update reference numbering
        updata_ref, ref2url, added_ptr = _update_ref(
            data_item["response"]["content"], ref2url, ptr
        )
        ptr += added_ptr
        references.append(f'## {data_item["content"]}\n\n{updata_ref}')
        references_url.update(ref2url)
    return "\n\n".join(references), references_url
```

The references are formatted as `[[id]]` where `id` is a numeric identifier for a specific search result. This allows the system to maintain proper citation throughout the response.

Sources: [mindsearch/agent/mindsearch_agent.py:14-52]()

## Best Practices for Query Decomposition

When using the Web Search Graph effectively, these best practices should be followed:

1. **Single Focus**: Each search node should contain a single, focused question rather than multiple questions.
2. **Specific Topics**: Questions should focus on specific entities (people, events, objects) or knowledge points.
3. **Avoid Compound Questions**: Break down questions that span multiple time periods or compare multiple items.
4. **Meaningful Node Names**: Use descriptive names for nodes that reflect their content.
5. **Complete Coverage**: Ensure all aspects of the original query are addressed by the sub-questions.
6. **Logical Structure**: The graph structure should reflect the logical relationships between questions.

Sources: [mindsearch/agent/mindsearch_prompt.py:166-175]()

## Synchronous vs Asynchronous Operation

The Web Search Graph supports both synchronous and asynchronous operation modes:

- In synchronous mode, the `WebSearchGraph` is used directly by the `MindSearchAgent`
- In asynchronous mode, the `WebSearchGraph.is_async` flag is set to `True` and `WebSearchGraph.start_loop()` is called to enable asynchronous operations

The asynchronous mode allows for concurrent execution of searches, improving performance when handling multiple sub-questions.

Sources: [mindsearch/agent/mindsearch_agent.py:133-144](), [mindsearch/agent/__init__.py:28-82]()

## Configuration

The Web Search Graph is configured through the `SEARCHER_CONFIG` class variable, which is set during the initialization of the MindSearchAgent. This configuration includes:

- The language model to use for query decomposition
- The search plugins and their configurations
- Templates for formatting search queries
- Parameters for the search process

This configuration is passed to the `WebSearchGraph` class to ensure consistent behavior across the entire search process.

Sources: [mindsearch/agent/mindsearch_agent.py:64](), [mindsearch/agent/__init__.py:59-76]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/app.py](mindsearch/app.py)
- [mindsearch/terminal.py](mindsearch/terminal.py)

</details>



This document provides a comprehensive reference for the MindSearch API, detailing its endpoints, request/response formats, and operational modes. The API allows programmatic interaction with the MindSearch agent through a RESTful interface.

For information about frontend interfaces that use this API, see [Frontend Interfaces](#5).

## API Architecture Overview

The MindSearch API is built with FastAPI and uses Server-Sent Events (SSE) to stream responses back to clients. It serves as the bridge between frontend applications and the MindSearch agent core.

```mermaid
graph TD
    Client["Client Application"] -->|"POST /solve"| FastAPIApp["FastAPI App (app.py)"]
    FastAPIApp -->|"init_agent()"| MindSearchAgent["MindSearchAgent"]
    MindSearchAgent -->|"Process Query"| LLM["Language Model"]
    MindSearchAgent -->|"Search Web"| SearchEngine["Search Engine"]
    MindSearchAgent -->|"yield message"| FastAPIApp
    FastAPIApp -->|"EventSourceResponse"| Client
```

Sources: [mindsearch/app.py:1-176]()

## FastAPI Backend

The FastAPI backend provides the REST API interface for client applications to interact with the MindSearch agent.

### Server Configuration

The API server accepts the following configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--host` | 0.0.0.0 | Service host address |
| `--port` | 8002 | Service port number |
| `--lang` | cn | Language for the agent (cn/en) |
| `--model_format` | internlm_server | Model format to use |
| `--search_engine` | BingSearch | Search engine to use |
| `--asy` | False | Whether to run in asynchronous mode |

These parameters are parsed in the `parse_arguments` function:

Sources: [mindsearch/app.py:17-27]()

### CORS Configuration

The API enables Cross-Origin Resource Sharing (CORS) to allow requests from any origin:

Sources: [mindsearch/app.py:32-38]()

### Request Model

Requests to the MindSearch API are defined using the `GenerationParams` Pydantic model:

```mermaid
classDiagram
    class GenerationParams {
        +Union[str, List[Dict]] inputs
        +int session_id
        +Dict agent_cfg
    }
```

Sources: [mindsearch/app.py:41-44]()

The model includes:
- `inputs`: The query string or a list of dictionaries for complex queries
- `session_id`: A unique session identifier (randomly generated if not provided)
- `agent_cfg`: Optional configuration parameters for the agent

### Endpoints

#### `/solve` (POST)

The main endpoint for submitting queries to the MindSearch agent. This endpoint accepts POST requests with a JSON body conforming to the `GenerationParams` model and returns a streaming response using Server-Sent Events.

Example request body:
```json
{
  "inputs": "What is the capital of France?",
  "session_id": 123456,
  "agent_cfg": {}
}
```

The endpoint routing is defined at:

Sources: [mindsearch/app.py:171]()

### Response Processing

Responses from the agent are processed by the `_postprocess_agent_message` function, which formats the agent's output for client consumption:

Sources: [mindsearch/app.py:47-78]()

## Synchronous vs Asynchronous Mode

The MindSearch API supports two operational modes: synchronous and asynchronous. The mode is determined by the `--asy` flag when starting the server.

```mermaid
graph TD
    subgraph "Synchronous Mode (Default)"
        SR["Client Request"] -->|"POST /solve"| RunHandler["run() function"]
        RunHandler -->|"Create Queue"| JanusQueue["janus.Queue"]
        RunHandler -->|"Background Processing"| SyncAgent["Synchronous Agent"]
        SyncAgent -->|"queue.sync_q.put()"| JanusQueue
        JanusQueue -->|"await queue.async_q.get()"| SSEStream["SSE Stream"]
        SSEStream -->|"EventSourceResponse"| Client1["Client"]
    end
    
    subgraph "Asynchronous Mode (--asy flag)"
        AR["Client Request"] -->|"POST /solve"| RunAsyncHandler["run_async() function"]
        RunAsyncHandler -->|"async for message"| AsyncAgent["Asynchronous Agent"]
        AsyncAgent -->|"Direct Streaming"| SSEStreamAsync["SSE Stream"]
        SSEStreamAsync -->|"EventSourceResponse"| Client2["Client"]
    end
```

Sources: [mindsearch/app.py:81-168]()

### Synchronous Mode

In synchronous mode (default), the API uses a `janus.Queue` to bridge between the synchronous agent processing and the asynchronous response streaming:

1. Creates a Janus queue to bridge synchronous and asynchronous operations
2. Runs the agent in a background thread using `run_in_executor`
3. Collects results from the queue and streams them to the client

The implementation details can be found in the `run` function:

Sources: [mindsearch/app.py:81-136]()

### Asynchronous Mode

In asynchronous mode (enabled with `--asy` flag), both the agent processing and the response streaming are fully asynchronous:

1. Uses an asynchronous agent that yields results directly
2. Streams the results to the client without needing a queue
3. Is more efficient for complex queries that require extensive processing

The implementation details can be found in the `run_async` function:

Sources: [mindsearch/app.py:139-168]()

## Response Format

Responses from the MindSearch API are streamed as Server-Sent Events (SSE) in JSON format. Each event contains a data field with a JSON object that includes:

```json
{
  "current_node": "node_id",
  "response": {
    "sender": "agent",
    "content": null,
    "formatted": {
      "thought": "Agent's reasoning process",
      "action": "Action taken by the agent",
      "node": {
        "node_id": {
          // Node details
        }
      }
    }
  }
}
```

The `current_node` field indicates which node in the search graph is currently being processed, and the `response` field contains the formatted output from the agent.

## Error Handling

When an error occurs during processing, the API returns an error message in the following format:

```json
{
  "error": {
    "msg": "An error occurred while generating the response.",
    "details": "Detailed error message"
  }
}
```

Error handling is implemented in both the `run` and `run_async` functions:

Sources: [mindsearch/app.py:116-122](), [mindsearch/app.py:151-156]()

## Session Management

The MindSearch API uses session IDs to maintain stateful conversations with the agent. When a session is complete, the API cleans up the session resources:

```mermaid
graph TD
    Request["Client Request"] -->|"session_id"| APIHandler["API Handler"]
    APIHandler -->|"Process Query"| Agent["MindSearchAgent"]
    Agent -->|"Store in memory_map"| MemoryMap["memory_map[session_id]"]
    APIHandler -->|"When Done"| Cleanup["memory_map.pop(session_id)"]
```

Sources: [mindsearch/app.py:127](), [mindsearch/app.py:158]()

## Client Implementation

To interact with the MindSearch API, clients need to handle Server-Sent Events. Here's an example JavaScript implementation:

```javascript
async function queryMindSearch(query) {
  const response = await fetch('/solve', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'text/event-stream'
    },
    body: JSON.stringify({
      inputs: query,
      session_id: Math.floor(Math.random() * 1000000)
    })
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value);
    const lines = chunk.split('\n');
    
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const jsonData = JSON.parse(line.slice(6));
        // Process the streaming response
        console.log(jsonData);
      }
    }
  }
}
```

## Starting the API Server

To start the MindSearch API server, use the following command:

```bash
python -m mindsearch.app --host 0.0.0.0 --port 8002 --lang en --model_format internlm_server --search_engine BingSearch
```

For asynchronous mode:

```bash
python -m mindsearch.app --host 0.0.0.0 --port 8002 --lang en --model_format internlm_server --search_engine BingSearch --asy
```

Sources: [mindsearch/app.py:173-176]()

---

# Page: FastAPI Backend

# FastAPI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/app.py](mindsearch/app.py)
- [mindsearch/terminal.py](mindsearch/terminal.py)

</details>



## Purpose and Scope

This document details the FastAPI backend implementation in MindSearch, which serves as the bridge between various frontend interfaces and the core MindSearch Agent. The backend handles query processing, agent communication, and streams responses back to clients using Server-Sent Events (SSE).

For information about different operation modes (synchronous vs asynchronous), see [Synchronous vs Asynchronous Mode](#4.2).

## Backend Architecture

The MindSearch backend is implemented using FastAPI, a modern, high-performance web framework for building APIs with Python. It provides a RESTful API interface that connects frontend applications to the MindSearch Agent.

```mermaid
graph TD
    subgraph "External Interfaces"
        ReactUI["React UI"]
        GradioUI["Gradio UI"]
        StreamlitUI["Streamlit UI"]
        Terminal["Terminal Interface"]
    end

    subgraph "FastAPI Backend"
        FastAPIApp["FastAPI Application\n(mindsearch/app.py)"]
        SolveEndpoint["/solve Endpoint"]
        ParamProcessing["Request Parameter\nProcessing"]
        SSE["SSE Response\nStreaming"]
    end

    subgraph "Agent System"
        AgentInit["init_agent()"]
        MindSearchAgent["MindSearch Agent"]
        ResponseProcessing["Response\nProcessing"]
    end

    ReactUI & GradioUI & StreamlitUI & Terminal --> |"HTTP POST"| FastAPIApp
    FastAPIApp --> SolveEndpoint
    SolveEndpoint --> ParamProcessing
    ParamProcessing --> AgentInit
    AgentInit --> MindSearchAgent
    MindSearchAgent --> ResponseProcessing
    ResponseProcessing --> SSE
    SSE --> ReactUI & GradioUI & StreamlitUI
```

Sources: [mindsearch/app.py:7-13](), [mindsearch/app.py:30-38]()

## Application Setup and Configuration

The FastAPI application is configured with CORS middleware to allow cross-origin requests from any domain, enabling integration with various frontend interfaces.

### Command Line Arguments

The backend supports the following configuration options:

| Argument | Default Value | Description |
|----------|--------------|-------------|
| `--host` | "0.0.0.0" | Service host address |
| `--port` | 8002 | Service port number |
| `--lang` | "cn" | Language (Chinese by default) |
| `--model_format` | "internlm_server" | Model format to use |
| `--search_engine` | "BingSearch" | Search engine to use |
| `--asy` | False | Enable asynchronous agent mode |

Sources: [mindsearch/app.py:17-27]()

### Application Initialization

```python
app = FastAPI(docs_url="/")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Sources: [mindsearch/app.py:30-38]()

## API Endpoints

### `/solve` Endpoint

The MindSearch backend exposes a single `/solve` endpoint that accepts POST requests with query parameters. Based on the `--asy` flag, it routes to either the synchronous or asynchronous implementation.

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant API as "FastAPI Backend"
    participant Agent as "MindSearch Agent"
    
    Client->>API: POST /solve {inputs, session_id, agent_cfg}
    Note over API: Initialize MindSearch Agent
    
    alt Asynchronous Mode
        API->>Agent: Async Query Processing
    else Synchronous Mode
        API->>Agent: Sync Query Processing via janus Queue
    end
    
    loop For Each Agent Response
        Agent-->>API: Streaming Response
        API-->>Client: SSE Event with Response JSON
    end
    
    Note over API: Clean up session resources
```

Sources: [mindsearch/app.py:81-171]()

## Request Model

The API accepts requests conforming to the `GenerationParams` model:

```python
class GenerationParams(BaseModel):
    inputs: Union[str, List[Dict]]
    session_id: int = Field(default_factory=lambda: random.randint(0, 999999))
    agent_cfg: Dict = dict()
```

- `inputs`: The query string or structured input for the agent
- `session_id`: Unique identifier for the session (randomly generated if not provided)
- `agent_cfg`: Optional configuration parameters for the agent

Sources: [mindsearch/app.py:41-44]()

## Response Streaming

The backend uses Server-Sent Events (SSE) to stream responses back to the client in real-time as the agent processes the query. This provides a more interactive experience compared to waiting for the complete response.

### Response Processing

Before sending agent responses to the client, the backend performs post-processing through the `_postprocess_agent_message` function to structure the response data appropriately for frontend consumption.

```mermaid
flowchart TD
    A["Agent Response"] --> B["_postprocess_agent_message()"]
    B --> C{"Has current_node?"}
    
    C -->|"Yes"| D["Process Node-specific Data"]
    C -->|"No"| E["Process Root Response"]
    
    D --> F["Extract Current Node Data"]
    D --> G["Clean up Node Response"]
    
    E --> H["Clean up Root Response"]
    
    F & G & H --> I["Final JSON Response"]
    I --> J["SSE Event Stream"]
```

Sources: [mindsearch/app.py:47-78]()

## Synchronous vs Asynchronous Implementation

The backend supports two operation modes:

### Synchronous Mode (`run` function)

In synchronous mode, the backend uses a `janus` queue to bridge between the synchronous agent and asynchronous FastAPI environment:

1. Creates a `janus.Queue` to bridge sync/async operations
2. Runs the agent in an executor thread
3. Collects responses in the queue
4. Yields responses as SSE events

Sources: [mindsearch/app.py:81-136]()

### Asynchronous Mode (`run_async` function)

In asynchronous mode, the backend directly uses the agent's async generator:

1. Initializes the agent with `use_async=True`
2. Directly awaits agent responses in an async for loop
3. Yields responses as SSE events

Sources: [mindsearch/app.py:139-168]()

## Agent Initialization

The backend initializes the MindSearch agent with configuration parameters:

```python
agent = init_agent(
    lang=args.lang,
    model_format=args.model_format,
    search_engine=args.search_engine,
    use_async=True,  # Only in async mode
)
```

Sources: [mindsearch/app.py:131-135](), [mindsearch/app.py:161-167]()

## Server Execution

When run directly, the application starts a Uvicorn server with the specified host and port:

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
```

Sources: [mindsearch/app.py:173-176]()

## Implementation Notes

1. **Error Handling**: Both synchronous and asynchronous implementations include comprehensive error handling that captures exceptions and returns them as structured error responses to the client.

2. **Session Management**: The backend manages session resources by cleaning up memory after each request is completed or the client disconnects.

3. **Client Disconnect Handling**: The implementation checks for client disconnection and stops processing if the client is no longer connected.

4. **Response Formatting**: The backend applies consistent formatting to agent responses to ensure frontend compatibility.

Sources: [mindsearch/app.py:81-168]()

---

# Page: Synchronous vs Asynchronous Mode

# Synchronous vs Asynchronous Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)
- [mindsearch/app.py](mindsearch/app.py)
- [mindsearch/terminal.py](mindsearch/terminal.py)

</details>



## Purpose and Scope

This document explains the two operational modes available in MindSearch: synchronous and asynchronous. It covers the implementation differences, use cases, and how to configure each mode. The document focuses on the technical aspects of these modes, particularly how they affect request handling, performance, and integration with other system components.

## Overview

MindSearch supports two distinct operational modes to handle search requests and processing:

1. **Synchronous Mode**: Uses blocking operations with standard Python generators
2. **Asynchronous Mode**: Uses non-blocking operations with Python's `async`/`await` syntax

These modes affect how MindSearch processes user queries, interacts with language models, and performs web searches. The choice between them has implications for system performance, resource utilization, and scalability.

```mermaid
flowchart TB
    subgraph "Application Entry Point"
        CLI["Command Line Arguments (--asy flag)"]
        CLI --> ModeSelection
    end

    subgraph "Mode Selection"
        ModeSelection["Mode Selection Logic"] --> SyncMode
        ModeSelection --> AsyncMode
    end

    subgraph "Synchronous Mode"
        SyncMode["Synchronous Processing"]
        SyncMode --> MindSearchAgent
        MindSearchAgent --> SyncForward["forward() Method"]
        SyncForward --> SyncWebSearch["Synchronous Web Search"]
    end

    subgraph "Asynchronous Mode"
        AsyncMode["Asynchronous Processing"]
        AsyncMode --> AsyncMindSearchAgent
        AsyncMindSearchAgent --> AsyncForward["async forward() Method"]
        AsyncForward --> AsyncWebSearch["Asynchronous Web Search"]
    end

    subgraph "API Endpoints"
        APIEndpoints["FastAPI Endpoints"]
        SyncMode --> RunEndpoint["/solve (run)"]
        AsyncMode --> RunAsyncEndpoint["/solve (run_async)"]
    end

    subgraph "Request Processing"
        RunEndpoint --> SyncGenerator["Sync Generator + Janus Queue"]
        RunAsyncEndpoint --> NativeAsyncGenerator["Native Async Generator"]
    end
```

Sources: [mindsearch/app.py:81-172](), [mindsearch/agent/mindsearch_agent.py:55-210]()

## Mode Comparison

Here's a comparison of the key differences between synchronous and asynchronous modes:

| Feature | Synchronous Mode | Asynchronous Mode |
|---------|------------------|-------------------|
| Agent Class | `MindSearchAgent` | `AsyncMindSearchAgent` |
| Forward Method | `forward()` | `async forward()` |
| Web Search Graph | Standard configuration | `is_async = True` with event loop |
| API Endpoint | Uses Janus queue to bridge sync/async | Native async generators |
| Request Handling | Blocking operations | Non-blocking operations |
| Concurrency Model | One request at a time | Multiple concurrent requests |
| Resource Utilization | May block during intensive operations | Better CPU utilization |
| Implementation Complexity | Simpler | More complex |

Sources: [mindsearch/agent/mindsearch_agent.py:55-133](), [mindsearch/app.py:81-168]()

## Agent Classes and Implementation

MindSearch implements two separate agent classes that correspond to the two operational modes:

```mermaid
classDiagram
    class "StreamingAgentForInternLM" {
        +forward(message, session_id, **kwargs)
        +agent(message, session_id, **kwargs)
    }
    
    class "AsyncStreamingAgentForInternLM" {
        +async forward(message, session_id, **kwargs)
        +async agent(message, session_id, **kwargs)
    }
    
    class "MindSearchAgent" {
        +searcher_cfg: dict
        +summary_prompt: str
        +action: ExecutionAction
        +forward(message, session_id, **kwargs)
    }
    
    class "AsyncMindSearchAgent" {
        +searcher_cfg: dict
        +summary_prompt: str
        +action: ExecutionAction
        +async forward(message, session_id, **kwargs)
    }
    
    "StreamingAgentForInternLM" <|-- "MindSearchAgent"
    "AsyncStreamingAgentForInternLM" <|-- "AsyncMindSearchAgent"
```

Sources: [mindsearch/agent/mindsearch_agent.py:55-210]()

## Synchronous Mode

### Implementation

In synchronous mode, MindSearch uses the `MindSearchAgent` class which extends `StreamingAgentForInternLM`. The key implementation details include:

1. Standard Python generators for streaming responses
2. Blocking operations for web searches and LLM processing
3. A synchronous `forward` method that processes user inputs sequentially
4. Integration with the FastAPI endpoint through a special wrapper

### API Endpoint Implementation

The synchronous API endpoint (`run`) uses a more complex implementation to integrate with FastAPI's asynchronous framework:

1. It creates a `janus.Queue` to bridge between synchronous and asynchronous code
2. The synchronous generator runs in a separate thread via `run_in_executor`
3. An asynchronous wrapper consumes items from the queue and yields them as SSE events

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server"
    participant Endpoint as "run() Endpoint"
    participant Queue as "Janus Queue"
    participant SyncGen as "Sync Generator Thread"
    participant Agent as "MindSearchAgent"
    participant LLM as "Language Model"
    participant Search as "Web Search"
    
    Client->>FastAPI: POST /solve
    FastAPI->>Endpoint: Process request
    Endpoint->>Queue: Create janus.Queue
    Endpoint->>SyncGen: Start sync_generator_wrapper in thread
    
    SyncGen->>Agent: Call agent(inputs)
    
    loop For each response
        Agent->>LLM: Generate content
        Agent->>Search: Perform web search
        Search-->>Agent: Return search results
        Agent-->>SyncGen: Yield response
        SyncGen->>Queue: Put response in sync_q
        Queue->>Endpoint: Get response from async_q
        Endpoint-->>FastAPI: Yield SSE event
        FastAPI-->>Client: Stream response
    end
    
    SyncGen->>Queue: Put None to signal completion
    Queue->>Endpoint: Get None from async_q
    Endpoint->>Queue: Close queue
```

Sources: [mindsearch/app.py:81-136]()

## Asynchronous Mode

### Implementation

In asynchronous mode, MindSearch uses the `AsyncMindSearchAgent` class which extends `AsyncStreamingAgentForInternLM`. The key implementation details include:

1. Native Python async generators for streaming responses
2. Non-blocking operations using `async`/`await` syntax
3. An asynchronous `forward` method that can handle concurrent processing
4. Direct integration with FastAPI's asynchronous event streaming

In addition, the asynchronous mode initializes the `WebSearchGraph` with special configuration:

```python
WebSearchGraph.is_async = True
WebSearchGraph.start_loop()
```

### API Endpoint Implementation

The asynchronous API endpoint (`run_async`) has a more straightforward implementation:

1. It directly uses the asynchronous generator from the agent
2. No need for bridging between sync and async code
3. Responses are yielded as SSE events directly from the async generator

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server"
    participant Endpoint as "run_async() Endpoint"
    participant Agent as "AsyncMindSearchAgent"
    participant LLM as "Language Model"
    participant Search as "Web Search"
    
    Client->>FastAPI: POST /solve
    FastAPI->>Endpoint: Process request
    Endpoint->>Agent: Call agent(inputs)
    
    loop For each response
        Agent->>LLM: Generate content
        Agent->>Search: Perform web search (non-blocking)
        Search-->>Agent: Return search results
        Agent-->>Endpoint: Yield response
        Endpoint-->>FastAPI: Yield SSE event
        FastAPI-->>Client: Stream response
    end
```

Sources: [mindsearch/app.py:139-168]()

## Mode Selection and Configuration

MindSearch selects between synchronous and asynchronous modes based on the `--asy` flag provided when starting the application:

```python
app.add_api_route("/solve", run_async if args.asy else run, methods=["POST"])
```

When initializing the agent, the `use_async` parameter determines which agent class and mode to use:

```python
agent = (AsyncMindSearchAgent if use_async else MindSearchAgent)(
    # ... configuration parameters ...
)
```

### Command Line Configuration

To start MindSearch in asynchronous mode, use the `--asy` flag:

```bash
python -m mindsearch.app --asy
```

This will configure the FastAPI endpoint to use the asynchronous implementation.

Sources: [mindsearch/app.py:171](), [mindsearch/agent/__init__.py:59-82]()

## Technical Implementation Details

### Agent Initialization

The `init_agent` function in `mindsearch/agent/__init__.py` handles the creation of either synchronous or asynchronous agents based on the `use_async` parameter:

1. It selects the appropriate LLM class (adding "Async" prefix to the class name if needed)
2. It chooses between `WebBrowser` and `AsyncWebBrowser` for search plugins
3. It creates either `MindSearchAgent` or `AsyncMindSearchAgent` with the configured components

```mermaid
flowchart TD
    InitAgent["init_agent(use_async=?)"] --> AsyncCheck{"use_async?"}
    
    AsyncCheck -->|"True"| AsyncComponents["Configure Async Components"]
    AsyncCheck -->|"False"| SyncComponents["Configure Sync Components"]
    
    AsyncComponents --> AsyncLLM["Prefix LLM class with 'Async'"]
    AsyncComponents --> AsyncPlugin["Use AsyncWebBrowser"]
    AsyncComponents --> CreateAsync["Create AsyncMindSearchAgent"]
    
    SyncComponents --> SyncLLM["Use standard LLM class"]
    SyncComponents --> SyncPlugin["Use WebBrowser"]
    SyncComponents --> CreateSync["Create MindSearchAgent"]
    
    CreateAsync --> ReturnAgent["Return agent"]
    CreateSync --> ReturnAgent
```

Sources: [mindsearch/agent/__init__.py:28-82]()

## Performance Considerations

### When to Use Synchronous Mode

- For simpler deployments with fewer concurrent users
- When debugging or developing the system
- When using the Terminal interface
- For systems with limited resources
- When integration with other synchronous code is required

### When to Use Asynchronous Mode

- For production deployments with many concurrent users
- For better resource utilization and system scalability
- When response time is critical
- For systems that need to handle a high volume of requests
- When other parts of the system are already using asynchronous patterns

### Implementation Trade-offs

The synchronous mode is simpler to understand and debug but may not scale as well with concurrent requests. The asynchronous mode offers better scalability and resource utilization but adds complexity to the code and may require more careful error handling.

## Conclusion

MindSearch offers two operational modes - synchronous and asynchronous - to accommodate different deployment scenarios and requirements. The synchronous mode provides a simpler implementation suitable for development and testing, while the asynchronous mode offers better scalability for production deployments with many concurrent users.

Selecting the appropriate mode depends on your specific use case, expected load, and system architecture. Understanding the differences between these modes can help you configure MindSearch for optimal performance in your environment.

Sources: [mindsearch/app.py:26-27](), [mindsearch/agent/mindsearch_agent.py:55-210]()

---

# Page: Frontend Interfaces

# Frontend Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [frontend/css/gradio_front.css](frontend/css/gradio_front.css)
- [frontend/mindsearch_gradio.py](frontend/mindsearch_gradio.py)
- [frontend/mindsearch_streamlit.py](frontend/mindsearch_streamlit.py)

</details>



This page documents the various frontend interfaces available for interacting with the MindSearch system. MindSearch offers multiple user interfaces to accommodate different user preferences and use cases, ranging from web-based interfaces to terminal-based solutions. For information about the backend API that these frontends communicate with, see [FastAPI Backend](#4.1).

## Overview of Frontend Options

MindSearch provides four distinct frontend interfaces:

1. **React Frontend** - A modern, responsive web interface built with React
2. **Gradio Frontend** - A simple yet powerful interface powered by Gradio
3. **Streamlit Frontend** - An interactive web interface using Streamlit
4. **Terminal Interface** - A command-line interface primarily for debugging purposes

Each frontend communicates with the FastAPI backend through HTTP requests and receives real-time updates through Server-Sent Events (SSE).

### Frontend Interfaces Architecture

```mermaid
graph TD
    User(["User"]) --> FrontendInterfaces
    
    subgraph "Frontend Interfaces"
        FrontendInterfaces["Frontend Selection Layer"]
        FrontendInterfaces --> ReactUI["React UI (frontend/React)"]
        FrontendInterfaces --> GradioUI["Gradio UI (mindsearch_gradio.py)"]
        FrontendInterfaces --> StreamlitUI["Streamlit UI (mindsearch_streamlit.py)"]
        FrontendInterfaces --> TerminalUI["Terminal Interface (mindsearch.terminal)"]
    end
    
    FrontendInterfaces --"HTTP POST to /solve"--> BackendAPI["FastAPI Backend"]
    BackendAPI --"Server-Sent Events"--> FrontendInterfaces
    
    subgraph "Backend Services"
        BackendAPI --> Agent["MindSearch Agent"]
        Agent --> WebSearchGraph["Web Search Graph"]
        Agent --> LLM["Language Models"]
    end
```

Sources: [README.md:69-108](), [frontend/mindsearch_gradio.py:162-164](), [frontend/mindsearch_streamlit.py:80-85]()

## Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend Interface"
    participant Backend as "FastAPI Backend (/solve endpoint)"
    participant Agent as "MindSearch Agent"
    
    User->>Frontend: Submit search query
    Frontend->>Backend: POST /solve with query data
    Backend->>Agent: Process query with LLM and search
    
    loop Search Processing
        Agent->>Agent: Generate sub-questions
        Agent->>Agent: Search web for information
        Agent->>Agent: Process results
        Agent-->>Backend: Stream partial results
        Backend-->>Frontend: SSE updates
        Frontend-->>User: Display real-time updates
    end
    
    Agent-->>Backend: Return complete response with search graph
    Backend-->>Frontend: Final response with references
    Frontend-->>User: Display final results and graph
```

Sources: [frontend/mindsearch_gradio.py:130-164](), [frontend/mindsearch_streamlit.py:30-41]()

## React Frontend

The React frontend provides a modern, responsive user interface for MindSearch.

### Setup and Configuration

To set up the React frontend:

1. Configure the backend URL in the Vite proxy settings:
```bash
# Example for localhost
HOST="127.0.0.1" 
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts
```

2. Install dependencies and start the frontend:
```bash
cd frontend/React
npm install
npm start
```

### React Frontend Structure

```mermaid
graph TD
    subgraph "React Frontend"
        ReactApp["React Application"]
        ReactApp --> Components["UI Components"]
        Components --> SearchInput["Search Input Component"]
        Components --> ResultsDisplay["Results Display Component"]
        Components --> GraphVisualization["Graph Visualization"]
        ReactApp --> State["Application State"]
        ReactApp --> APIClient["Backend API Client"]
    end
    
    APIClient --"POST /solve"--> BackendAPI["FastAPI Backend"]
    BackendAPI --"Server-Sent Events"--> APIClient
```

Sources: [README.md:71-96]()

## Gradio Frontend

The Gradio frontend provides a straightforward interface that's quick to set up and use.

### Setup and Usage

To launch the Gradio frontend:

```bash
python frontend/mindsearch_gradio.py
```

This starts a local web server on port 7882 (by default) that provides access to the Gradio interface.

### Gradio Interface Components

The Gradio interface consists of the following components:

- Header with MindSearch logo and links
- Two chatbot components:
  - **Planner**: Shows main interaction and final answers
  - **Searcher**: Shows detailed steps of the search process
- Text input field for user queries
- Submit and Clear buttons
- Example queries section

### Gradio Frontend Implementation

```mermaid
graph TD
    subgraph "mindsearch_gradio.py"
        GradioApp["Gradio Application"]
        GradioApp --> Components["UI Components"]
        Components --> PlannerChatbot["AgentChatbot (planner)"]
        Components --> SearcherChatbot["AgentChatbot (searcher)"]
        Components --> UserInput["Textbox (user_input)"]
        Components --> SubmitButton["Button (submitBtn)"]
        Components --> ClearButton["Button (clearBtn)"]
        Components --> Examples["Examples component"]
        
        GradioApp --> Functions["Core Functions"]
        Functions --> Predict["predict() function"]
        Functions --> CreateSearchGraph["create_search_graph()"]
        Functions --> DrawSearchGraph["draw_search_graph()"]
        Functions --> FormatResponse["format_response()"]
    end
    
    UserInput --"Query"--> SubmitButton
    SubmitButton --"Triggers"--> Predict
    Predict --"HTTP Request"--> SolveEndpoint["/solve Endpoint"]
    SolveEndpoint --"Streaming Response"--> Predict
    Predict --"Updates"--> PlannerChatbot
    Predict --"Updates"--> SearcherChatbot
    CreateSearchGraph --"Generates"--> DrawSearchGraph
    DrawSearchGraph --"Displayed in"--> PlannerChatbot
```

Sources: [frontend/mindsearch_gradio.py:22-306](), [frontend/css/gradio_front.css:1-82]()

## Streamlit Frontend

The Streamlit frontend provides an interactive interface with enhanced visualization capabilities.

### Setup and Usage

To launch the Streamlit frontend:

```bash
streamlit run frontend/mindsearch_streamlit.py
```

### Streamlit Interface Components

The Streamlit interface includes:

- Title and header
- Chat interface showing query and responses
- Network graph visualization of the search process
- Node selection dropdown for exploring specific search nodes
- Text input for user queries
- Clear History button

### Streamlit Frontend Implementation

```mermaid
graph TD
    subgraph "mindsearch_streamlit.py"
        StreamlitApp["Streamlit Application"]
        StreamlitApp --> SessionState["Session State"]
        SessionState --> Queries["queries list"]
        SessionState --> Responses["responses list"]
        SessionState --> Graphs["graphs_html list"]
        SessionState --> Nodes["nodes_list"]
        
        StreamlitApp --> Functions["Core Functions"]
        Functions --> UpdateChat["update_chat()"]
        Functions --> DisplayHistory["display_chat_history()"]
        Functions --> CleanHistory["clean_history()"]
        Functions --> CreateGraph["create_network_graph()"]
        Functions --> DrawGraph["draw_graph()"]
        Functions --> Streaming["streaming()"]
        
        StreamlitApp --> UIComponents["UI Components"]
        UIComponents --> ChatInput["chat_input"]
        UIComponents --> ClearButton["Clear History button"]
        UIComponents --> ChatMessages["chat_message container"]
        UIComponents --> GraphExpander["Graph expander"]
        UIComponents --> NodeSelector["Node selector"]
    end
    
    ChatInput --"Query"--> UpdateChat
    UpdateChat --"HTTP Request"--> SolveEndpoint["/solve Endpoint"]
    SolveEndpoint --"Streaming Response"--> Streaming
    Streaming --"Processes"--> UpdateChat
    UpdateChat --"Creates"--> CreateGraph
    CreateGraph --"Generates"--> DrawGraph
    DrawGraph --"Displayed in"--> GraphExpander
    UpdateChat --"Updates"--> ChatMessages
    ClearButton --"Triggers"--> CleanHistory
```

Sources: [frontend/mindsearch_streamlit.py:1-307]()

## Terminal Interface

The Terminal interface provides a command-line method for interacting with MindSearch, primarily intended for debugging.

### Setup and Usage

To launch the Terminal interface:

```bash
python -m mindsearch.terminal
```

### Terminal Interface Purpose

The Terminal interface is specifically designed for debugging the MindSearch system locally. It provides direct access to the core functionality without requiring a web browser or external dependencies.

Sources: [README.md:141-144]()

## Interface Data Flow

All frontend interfaces follow a similar data flow pattern when interacting with the backend:

```mermaid
graph LR
    subgraph "User Interaction"
        Query["User Query"] --> Frontend["Frontend Interface"]
    end
    
    subgraph "HTTP Communication"
        Frontend --"POST /solve
        {inputs: query}"-->  Backend["FastAPI Backend"]
        Backend --"Server-Sent Events 
        (JSON Streaming)"-->  Frontend
    end
    
    subgraph "Response Processing"
        Frontend --> GraphRendering["Search Graph Rendering"]
        Frontend --> ResponseFormatting["Response Formatting"]
        GraphRendering --> UIUpdate["UI Update"]
        ResponseFormatting --> UIUpdate
    end
    
    UIUpdate --> UserDisplay["Display to User"]
```

Sources: [frontend/mindsearch_gradio.py:162-164](), [frontend/mindsearch_streamlit.py:80-85]()

## Customization Options

Each frontend interface can be customized in different ways:

| Frontend | Customization Options | Configuration Location |
|----------|----------------------|------------------------|
| React | Styling, layout, and component behavior | `frontend/React/` directory |
| Gradio | CSS styling, component properties | `frontend/css/gradio_front.css` |
| Streamlit | Layout, colors, component behavior | Directly in `frontend/mindsearch_streamlit.py` |
| Terminal | Output format, debug level | Command-line parameters |

Sources: [frontend/css/gradio_front.css:1-82](), [README.md:71-96]()

## Docker Deployment

All frontend interfaces can be deployed using Docker. The project includes a Dockerfile that sets up the required environment.

```mermaid
graph TD
    subgraph "Docker Deployment"
        DockerContainer["MindSearch Docker Container"]
        DockerContainer --> Conda["Conda Environment"]
        Conda --> PythonDeps["Python Dependencies"]
        DockerContainer --> AppCode["Application Code"]
        DockerContainer --> Ports["Exposed Ports"]
        Ports --> Port8002["Port 8002 (Backend)"]
    end
    
    subgraph "Frontend Access"
        Port8002 --> ReactAccess["React UI"]
        Port8002 --> GradioAccess["Gradio UI (Port 7882)"]
        Port8002 --> StreamlitAccess["Streamlit UI"]
    end
```

Sources: [Dockerfile:1-27]()

## Choosing a Frontend

The choice of frontend depends on specific needs:

- **React Frontend**: Best for production deployment and custom UI integration
- **Gradio Frontend**: Ideal for quick setup and user-friendly interface
- **Streamlit Frontend**: Good for data exploration and visualization
- **Terminal Interface**: Useful for debugging and scripting

Each frontend provides access to the same core MindSearch functionality but with different presentation styles and user experiences.

---

# Page: React Frontend

# React Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/React/README.md](frontend/React/README.md)
- [frontend/React/README_zh-CN.md](frontend/React/README_zh-CN.md)

</details>



This page documents the React-based web interface for MindSearch, which provides a user-friendly way to interact with the MindSearch system. It covers installation, configuration, architecture, and key functionality of the React frontend. For information about other frontend options, see [Gradio Frontend](#5.2), [Streamlit Frontend](#5.3), or [Terminal Interface](#5.4).

## Overview

The React frontend is one of several user interface options for MindSearch. It connects to the FastAPI backend, allowing users to submit search queries and view results in a structured, interactive format. The frontend uses Server-Sent Events (SSE) to receive real-time streamed responses from the backend.

```mermaid
graph TD
    subgraph "User Interaction Layer"
        User(["User"])
        User -->|"Submits query"| ReactUI["React UI Interface"]
    end
    
    subgraph "React Frontend"
        ReactUI -->|"HTTP POST"| ReactApp["React Application"]
        ReactApp -->|"Sends to"| ProxyConfig["Vite Proxy Configuration"]
        ProxyConfig -->|"Routes /solve requests"| BackendAPI["Backend API"]
        BackendAPI -->|"SSE Stream"| ReactApp
        ReactApp -->|"Renders"| Results["Search Results & Graph"]
    end
    
    subgraph "Backend System"
        BackendAPI -->|"Processes"| MindSearchAgent["MindSearch Agent"]
        MindSearchAgent -->|"Returns"| SearchResults["Search Results"]
    end
    
    Results -->|"Displayed to"| User
```

Sources: [frontend/React/README.md:1-184]()

## System Architecture

The React frontend integrates with the MindSearch system as follows:

```mermaid
sequenceDiagram
    participant User as "User"
    participant React as "React Frontend"
    participant API as "FastAPI Backend"
    participant Agent as "MindSearch Agent"
    participant Search as "Search Engines"
    
    User->>React: Enter search query
    React->>API: POST /solve endpoint
    API->>Agent: Process query
    
    loop Search Process
        Agent->>Search: Execute search
        Search-->>Agent: Return results
        Agent->>Agent: Process information
        Agent-->>API: Stream partial results
        API-->>React: Server-Sent Events (SSE)
        React-->>User: Display incremental results
    end
    
    Agent-->>API: Final response with references
    API-->>React: Complete SSE stream
    React-->>User: Show complete results with graph
```

Sources: [frontend/React/README.md:2-2](), [frontend/React/README.md:176-183]()

## Installation and Setup

### System Requirements

- Node.js version >= 18.0.0
- Modern web browser (Chrome, Firefox, Safari, etc.)

### Installation Steps

1. **Install Node.js** (if not already installed):
   - **Windows**: Download installer from [nodejs.org](https://nodejs.org/) and follow installation wizard
   - **Linux**: Use package manager (e.g., `sudo apt install nodejs npm` on Ubuntu)
   - **macOS**: Download installer or use Homebrew (`brew install node`)

2. **Install React frontend dependencies**:
   ```
   cd frontend/React
   npm install
   ```

3. **Start the development server**:
   ```
   npm start
   ```

4. **Access the interface**:
   Open your browser and navigate to `http://localhost:8080` (or the port shown in your terminal)

Sources: [frontend/React/README.md:3-146](), [frontend/React/README.md:153-167]()

## Configuration

### Backend API Connection

The React frontend connects to the MindSearch backend API through a proxy configuration in `vite.config.ts`. This allows the frontend to make requests to the backend without cross-origin issues.

To configure the backend connection:

1. Open the `vite.config.ts` file in the React frontend directory
2. Modify the proxy configuration to point to your backend server:

```
server: {
  port: 8080,
  proxy: {
    "/solve": {
      target: "{HOST}:{PORT}",
      changeOrigin: true,
    }
  }
}
```

Replace `{HOST}:{PORT}` with the actual host and port of your MindSearch backend server (e.g., `http://localhost:7860`).

Sources: [frontend/React/README.md:170-184]()

## Frontend Architecture

The React frontend implements a client-side application that communicates with the MindSearch backend. The primary data flow is as follows:

```mermaid
graph TD
    subgraph "React Frontend Components"
        QueryInput["Query Input Component"]
        ResultsView["Results View Component"]
        SearchGraph["Search Graph Visualization"]
        ReferencesPanel["References Panel"]
        
        QueryInput -->|"Submits query"| APIClient["API Client Module"]
        APIClient -->|"SSE Stream"| ResultsProcessing["Results Processing Logic"]
        ResultsProcessing -->|"Processed data"| ResultsView
        ResultsProcessing -->|"Graph data"| SearchGraph
        ResultsProcessing -->|"Reference data"| ReferencesPanel
    end
    
    subgraph "External Systems"
        APIClient -->|"POST /solve"| Backend["FastAPI Backend"]
        Backend -->|"SSE responses"| APIClient
    end
```

Sources: [frontend/React/README.md:2-2](), [frontend/React/README.md:176-183]()

## Key Features

The React frontend provides several key features for interacting with the MindSearch system:

1. **Query Input**: A text input interface where users can enter their search queries

2. **Real-time Results Display**: Displays search results as they are streamed from the backend using Server-Sent Events (SSE)

3. **Search Graph Visualization**: Visualizes the search process, showing how the MindSearch agent explores different queries and sub-questions

4. **References Panel**: Displays the sources and references used to generate the answer

5. **Responsive Design**: Provides a user-friendly interface that works across different device sizes

## SSE Connection Behavior

The React frontend uses Server-Sent Events (SSE) to receive real-time updates from the backend. There is an important behavior to note:

- If you leave the page (make it invisible) and then return, the SSE connection will automatically reconnect

This means that if you switch to another browser tab or minimize the window and then return, the connection will be reestablished, potentially causing a refresh of the current state.

Sources: [frontend/React/README.md:1-3]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Frontend not starting | Node.js version too old | Ensure Node.js version is >= 18.0.0 |
| Cannot connect to backend | Incorrect proxy configuration | Check `vite.config.ts` settings |
| "Network Error" when submitting query | Backend server not running | Start the backend server |
| Page hanging after submitting query | SSE connection issue | Refresh the page |
| Wrong port number | Default port already in use | Check terminal for actual port number |

Sources: [frontend/React/README.md:1-3](), [frontend/React/README.md:167-167]()

## Related Wiki Pages

- For backend API details, see [FastAPI Backend](#4.1)
- For an overview of all frontend options, see [Frontend Interfaces](#5)
- For deployment instructions, see [Docker Deployment](#6.2)

---

# Page: Gradio Frontend

# Gradio Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [frontend/css/gradio_front.css](frontend/css/gradio_front.css)
- [frontend/mindsearch_gradio.py](frontend/mindsearch_gradio.py)
- [frontend/mindsearch_streamlit.py](frontend/mindsearch_streamlit.py)

</details>



## Purpose and Scope

This document details the Gradio frontend implementation for MindSearch, which provides a user-friendly web interface for interacting with the MindSearch search engine. Gradio offers a lightweight, easy-to-deploy UI alternative to other available frontends such as the React interface ([React Frontend](#5.1)) or Streamlit interface ([Streamlit Frontend](#5.3)). The Gradio frontend connects to the FastAPI backend to process search queries and display results with visualizations of the search graph.

Sources: [frontend/mindsearch_gradio.py:1-309]()

## Overview

The Gradio frontend provides a dual-panel interface that allows users to:
1. Submit search queries
2. View the main search response
3. Explore the search graph visualization
4. Examine individual search steps and sub-queries

This implementation leverages the Gradio library's components to create a responsive interface that displays both the final answer and the intermediate search steps that led to it.

```mermaid
graph TD
    subgraph "MindSearch Gradio Frontend"
        UI["gr.Blocks Interface"]
        PlannerChat["Planner Chatbot"]
        SearcherChat["Searcher Chatbot"]
        InputBox["User Input Textbox"]
        SubmitButton["Submit Button"]
        ClearButton["Clear Button"]
        Examples["Example Queries"]
        Graph["Search Graph Visualization"]
    end

    User(["User"]) -->|"Enters query"| InputBox
    InputBox -->|"Sends query"| SubmitButton
    SubmitButton -->|"Processes query"| BackendAPI
    
    subgraph "Backend Integration"
        BackendAPI["FastAPI /solve endpoint"]
        SSE["Server-Sent Events Stream"]
    end
    
    BackendAPI -->|"Streams responses"| SSE
    SSE -->|"Updates main response"| PlannerChat
    SSE -->|"Updates sub-queries"| SearcherChat
    SSE -->|"Updates visualization"| Graph
    
    ClearButton -->|"Resets state"| UI
    Examples -->|"Provides example queries"| InputBox
```

Sources: [frontend/mindsearch_gradio.py:215-307]()

## Interface Components

The Gradio frontend consists of the following main components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Planner Chatbot | Displays the main search response and final answer | `AgentChatbot` from `gradio_agentchatbot` |
| Searcher Chatbot | Shows detailed information for individual search nodes | `AgentChatbot` from `gradio_agentchatbot` |
| User Input | Text field for entering search queries | `gr.Textbox` |
| Submit Button | Initiates the search process | `gr.Button` |
| Clear Button | Resets the chat history | `gr.Button` |
| Search Graph | Visualization of the search graph | Generated using `schemdraw` |
| Example Queries | Pre-defined example queries users can try | `gr.Examples` |

The interface is styled using a custom CSS file that provides a clean, modern appearance with a background image and customized chat bubbles.

Sources: [frontend/mindsearch_gradio.py:215-288](), [frontend/css/gradio_front.css:1-82]()

## Search Graph Visualization

One of the key features of the Gradio frontend is the visualization of the search graph, which shows how MindSearch decomposes the user's query into sub-questions and search steps.

```mermaid
flowchart LR
    subgraph "create_search_graph Function"
        Input["adjacency_list dictionary"] --> GraphInit["Initialize schemdraw Drawing"]
        GraphInit --> ProcessNodes["Process nodes and positions"]
        ProcessNodes --> CreateNodes["Create node visualizations"]
        CreateNodes --> AddConnections["Add connecting arrows"]
        AddConnections --> Output["Return rendered graph"]
    end

    subgraph "draw_search_graph Function"
        GraphInput["adjacency_list"] --> CallCreate["Call create_search_graph()"]
        CallCreate --> SaveTemp["Save to temporary file"]
        SaveTemp --> ReturnPath["Return file path"]
    end

    User["User Query"] --> |"Sent to backend"| BackendProcess["Backend processing"]
    BackendProcess --> |"Return adjacency_list"| CallDraw["Call draw_search_graph()"]
    CallDraw --> DisplayGraph["Display graph in UI"]
```

The search graph is created using the following process:
1. The backend returns an adjacency list representing the search steps
2. `create_search_graph()` converts this into a visual representation using `schemdraw`
3. `draw_search_graph()` saves the visualization to a temporary file
4. The image is displayed in the UI, showing the relationships between the main query, sub-questions, and the final response

Sources: [frontend/mindsearch_gradio.py:22-65]()

## Data Flow and Streaming

The Gradio frontend uses server-sent events (SSE) to stream responses from the backend in real-time, allowing users to see incremental updates as the search progresses.

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant predict as "predict() Function"
    participant Backend as "FastAPI Backend"
    
    User->>GradioUI: Enter query
    GradioUI->>predict: Submit query
    predict->>Backend: POST /solve with query
    
    Backend-->>predict: Stream response with SSE
    
    loop For each chunk in stream
        predict->>predict: Parse node_name and agent_message
        predict->>predict: Update search graph
        predict->>predict: Format response
        predict->>GradioUI: Update UI components
    end
    
    predict->>GradioUI: Show final response
```

The streaming process is handled by the `predict()` function, which:
1. Makes a request to the backend `/solve` endpoint
2. Iterates through the SSE stream, extracting node information and responses
3. Updates the search graph visualization when new nodes are added
4. Formats and displays responses in the appropriate chatbot interface
5. Maintains a mapping between node IDs and UI message indices for consistent updates

Sources: [frontend/mindsearch_gradio.py:133-212]()

## Response Formatting

Responses from the backend are processed and formatted appropriately for display in the UI through the `format_response()` function. This function handles different types of responses, including:

1. Regular text responses
2. Code interpreter outputs
3. Web search results
4. Error messages

The function determines the appropriate formatting based on the `stream_state` parameter from the agent message, which indicates the type of content being returned.

Sources: [frontend/mindsearch_gradio.py:75-131]()

## User Interaction Flow

```mermaid
graph TD
    UserInput["User enters query"] -->|"submit button clicked"| UserFunction["user() function"]
    UserFunction -->|"Adds user message"| UpdateChatbot["Updates planner chatbot"]
    UserFunction -->|"Creates empty graph"| InitGraph["Initializes search graph"]
    
    UpdateChatbot -->|"Triggers"| PredictFunction["predict() function"]
    
    PredictFunction -->|"Makes request to"| BackendAPI["Backend API /solve"]
    BackendAPI -->|"Streams response"| ProcessStream["Process streaming data"]
    
    ProcessStream -->|"Node data"| UpdateSearcher["Update searcher chatbot"]
    ProcessStream -->|"Graph data"| UpdateGraph["Update search graph"]
    ProcessStream -->|"Final answer"| UpdatePlanner["Update planner chatbot"]
    
    ClearButton["Clear button clicked"] -->|"Triggers"| ResetFunction["rst_mem() function"]
    ResetFunction -->|"Clears histories"| ClearState["Clear interface state"]
```

The flow of user interaction with the Gradio interface is:

1. User enters a query in the text input field and clicks Submit
2. The `user()` function adds the query to the planner chatbot and initializes an empty search graph
3. The `predict()` function is triggered, which makes a request to the backend
4. As the search progresses, the `predict()` function updates:
   - The planner chatbot with the main response
   - The searcher chatbot with details of individual search steps
   - The search graph visualization with the expanding search structure
5. Users can click on different nodes in the search graph to explore specific sub-questions
6. The Clear button resets the entire interface state

Sources: [frontend/mindsearch_gradio.py:289-307]()

## Implementation Details

### Key Functions

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `create_search_graph()` | Creates visualization of search graph | `adjacency_list` (dict) | `schemdraw.Drawing` object |
| `draw_search_graph()` | Renders and saves search graph | `adjacency_list` (dict), `suffix` (str), `dpi` (int) | Path to saved image file |
| `rst_mem()` | Resets chatbot memory | None | Empty lists and counter |
| `format_response()` | Formats message for display | `gr_history` (list), `message` (dict), `response` (str/dict), `idx` (int) | None (modifies `gr_history` in-place) |
| `predict()` | Processes query and handles streaming | `history_planner` (list), `history_searcher` (list), `node_cnt` (int) | Updated history and node count |
| `user()` | Handles user input | `query` (str), `history` (list) | Updated input and history |

Sources: [frontend/mindsearch_gradio.py:22-212]()

### Frontend-Backend Connection

The Gradio frontend connects to the FastAPI backend through HTTP requests to the `/solve` endpoint, which is configured to stream responses using server-sent events. The default connection is made to `http://localhost:8002/solve`.

```mermaid
graph TD
    subgraph "Frontend Code Entities"
        GradioApp["gr.Blocks application"]
        PredictFunc["predict() function"]
        UserFunc["user() function"]
        FormatFunc["format_response() function"]
    end
    
    subgraph "Backend Integration"
        HTTPRequest["requests.post()"]
        StreamProcess["streaming() function"]
        ResponseParse["JSON response parsing"]
    end
    
    GradioApp -->|"Sends user input via"| PredictFunc
    PredictFunc -->|"Makes request using"| HTTPRequest
    HTTPRequest -->|"to"| BackendURL["http://localhost:8002/solve"]
    BackendURL -->|"returns stream to"| StreamProcess
    StreamProcess -->|"parses chunks with"| ResponseParse
    ResponseParse -->|"formats with"| FormatFunc
    FormatFunc -->|"updates"| GradioApp
```

The backend connection is implemented in the `predict()` function, which:
1. Makes a POST request to the backend with the user's query
2. Processes the streaming response in chunks
3. Extracts the current node, response content, and adjacency list from each chunk
4. Updates the UI components with the new information

Sources: [frontend/mindsearch_gradio.py:133-164]()

## Running the Gradio Frontend

The Gradio frontend is launched with the following configuration:

```python
demo.queue()
demo.launch(server_name="127.0.0.1", server_port=7882, inbrowser=True, share=False)
```

This starts the Gradio server on localhost port 7882 and automatically opens it in the browser. The `queue()` method enables request queueing to handle multiple users.

Sources: [frontend/mindsearch_gradio.py:308-309]()

## Integration with Docker Deployment

The Gradio frontend can be deployed as part of a Docker container setup. While the main Dockerfile focuses on the backend, the frontend can be accessed when the container is running.

When deploying with Docker, the backend is exposed on port 8002, which the Gradio frontend connects to by default.

Sources: [Dockerfile:1-28]()

## Comparison with Other Frontends

While the Gradio frontend provides a good balance of functionality and simplicity, MindSearch also offers other frontend options:

1. **React Frontend** ([React Frontend](#5.1)): More feature-rich with additional UI components and customization
2. **Streamlit Frontend** ([Streamlit Frontend](#5.3)): Alternative Python-based web interface with different visualization options
3. **Terminal Interface** ([Terminal Interface](#5.4)): Command-line interface for debugging and testing

The Gradio frontend is particularly useful for quick deployments and demonstrations due to its simplicity and minimal configuration requirements.

Sources: [frontend/mindsearch_gradio.py:1-309](), [frontend/mindsearch_streamlit.py:1-308]()

---

# Page: Streamlit Frontend

# Streamlit Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [frontend/css/gradio_front.css](frontend/css/gradio_front.css)
- [frontend/mindsearch_gradio.py](frontend/mindsearch_gradio.py)
- [frontend/mindsearch_streamlit.py](frontend/mindsearch_streamlit.py)

</details>



This document provides technical documentation for the Streamlit frontend implementation in MindSearch. The Streamlit frontend offers a web-based user interface for interacting with the MindSearch backend, enabling users to submit search queries and view results in an interactive format. For information about other frontend options, see [React Frontend](#5.1), [Gradio Frontend](#5.2), or [Terminal Interface](#5.4).

## Overview

The Streamlit frontend provides a lightweight web interface for MindSearch that:
- Allows users to submit search queries through a chat-like interface
- Displays search results with interactive visualizations
- Enables exploration of the search graph and individual search nodes
- Streams responses in real-time as the MindSearch agent processes queries

```mermaid
graph TD
    User(["User"]) --> |"Submits Query"| StreamlitUI["Streamlit Frontend"]
    StreamlitUI --> |"HTTP Request"| Backend["FastAPI Backend"]
    Backend --> |"Processes Query"| Agent["MindSearch Agent"]
    Agent --> |"Returns Results"| Backend
    Backend --> |"SSE Stream"| StreamlitUI
    StreamlitUI --> |"Displays Results"| User
    
    subgraph "Streamlit Frontend Components"
        StreamlitUI --> SessionState["Session State"]
        StreamlitUI --> PyvisGraph["Network Graph (pyvis)"]
        StreamlitUI --> ChatInterface["Chat Interface"]
        StreamlitUI --> NodeSelector["Node Selector"]
    end
```

Sources: [frontend/mindsearch_streamlit.py:1-307]()

## Architecture and Components

The Streamlit frontend consists of several key components that work together to provide a cohesive user experience:

### Session State Management

The frontend uses Streamlit's session state to maintain application state between user interactions. Key state variables include:

| State Variable | Purpose |
|----------------|---------|
| `queries` | Stores user input queries |
| `responses` | Stores MindSearch agent responses |
| `graphs_html` | Stores HTML content for visualizing search graphs |
| `nodes_list` | Stores node information for search graphs |
| `adjacency_list_list` | Stores connection information for search graphs |
| `history` | Stores conversation history |
| Various placeholders | Stores UI component references |

Sources: [frontend/mindsearch_streamlit.py:52-59]()

### UI Layout Structure

```mermaid
graph TD
    subgraph "Streamlit Page Layout"
        PageTitle["Page Title (MindSearch-思索)"] --> MainArea["Main Area"]
        MainArea --> ExpanderComponent["Graph Expander"]
        MainArea --> ContentContainer["Content Container"]
        ContentContainer --> ColumnLayout["Two-Column Layout"]
        ColumnLayout --> PlannerColumn["Planner Column (2/3 width)"]
        ColumnLayout --> SearcherColumn["Searcher Column (1/3 width)"]
        
        PlannerColumn --> MainResponse["Main Response Display"]
        SearcherColumn --> NodeSelector["Node Selector Dropdown"]
        SearcherColumn --> NodeDetails["Node Detail Display"]
        
        InputArea["Input Area"] --> QueryInput["Query Chat Input"]
        InputArea --> ClearButton["Clear History Button"]
        
        Sidebar["Sidebar"] --> ModelControls["Model Controls"]
    end
```

Sources: [frontend/mindsearch_streamlit.py:62-64](), [frontend/mindsearch_streamlit.py:292-304]()

### Network Graph Visualization

The frontend uses the `pyvis` library to create interactive network graphs that visualize the search process:

- `create_network_graph()`: Builds a network visualization from nodes and adjacency list
- `draw_graph()`: Renders the network to an HTML file for display
- Graph is displayed in an expandable section, allowing users to view the search structure

Sources: [frontend/mindsearch_streamlit.py:11-27]()

## Implementation Details

### Backend Communication

The Streamlit frontend communicates with the MindSearch backend through HTTP requests:

```mermaid
sequenceDiagram
    participant User
    participant Streamlit as "mindsearch_streamlit.py"
    participant Backend as "FastAPI Backend (port 8002)"
    participant Agent as "MindSearch Agent"
    
    User->>Streamlit: Enter query via chat_input
    Streamlit->>Backend: POST /solve with query data
    note right of Streamlit: URL: http://localhost:8002/solve
    Backend->>Agent: Process query
    
    loop Streaming Response
        Agent-->>Backend: Generate results incrementally
        Backend-->>Streamlit: Stream via Server-Sent Events
        Streamlit->>Streamlit: Parse with streaming() function
        Streamlit->>Streamlit: Update session state
        Streamlit->>User: Update UI components
    end
    
    Streamlit->>Streamlit: Generate network visualization
    Streamlit->>User: Display final complete response
```

Sources: [frontend/mindsearch_streamlit.py:80-85](), [frontend/mindsearch_streamlit.py:30-49]()

### Response Processing Flow

The frontend processes streaming responses from the backend through these key functions:

1. `streaming()`: Parses the server-sent events stream from the backend
2. `update_chat()`: Handles user input and processes backend responses
3. `display_chat_history()`: Renders processed responses in the UI
4. `clean_history()`: Resets session state when clearing history

The processing flow handles different response states through the `AgentStatusCode` enumeration, which indicates different stages in the agent's processing pipeline.

Sources: [frontend/mindsearch_streamlit.py:30-49](), [frontend/mindsearch_streamlit.py:68-235]()

### Node Selection and Exploration

A key feature of the Streamlit frontend is the ability to explore individual nodes in the search graph:

1. Each node represents a sub-question or search step generated by the MindSearch agent
2. Users can select specific nodes from a dropdown menu in the searcher column
3. Node details display includes:
   - Thought process for the node (LLM reasoning)
   - Actions taken (e.g., web search queries)
   - Observations from actions (e.g., search results)

Sources: [frontend/mindsearch_streamlit.py:159-227]()

## Usage and Data Flow

When a user interacts with the Streamlit frontend, the following data flow occurs:

```mermaid
graph TD
    subgraph "User Interaction Flow"
        Query["User Query"] --> |"update_chat()"| BackendRequest["POST Request to Backend"]
        BackendRequest --> |"streaming()"| ResponseParsing["Parse Streaming Response"]
        ResponseParsing --> UpdateNodes["Update Nodes Dict"]
        UpdateNodes --> CreateGraph["create_network_graph()"]
        CreateGraph --> RenderGraph["draw_graph()"]
        RenderGraph --> DisplayOutput["Display in UI"]
        
        DisplayOutput --> MainContent["Main Response"]
        DisplayOutput --> GraphVisualization["Interactive Graph"]
        DisplayOutput --> NodeDetails["Node Details"]
    end
    
    subgraph "Session State Updates"
        ResponseParsing --> |"Updates"| Queries["queries[]"]
        ResponseParsing --> |"Updates"| Responses["responses[]"]
        ResponseParsing --> |"Updates"| GraphsHTML["graphs_html[]"]
        ResponseParsing --> |"Updates"| NodesList["nodes_list[]"]
        ResponseParsing --> |"Updates"| AdjacencyList["adjacency_list_list[]"]
    end
```

Sources: [frontend/mindsearch_streamlit.py:68-235](), [frontend/mindsearch_streamlit.py:237-277]()

## Comparison with Gradio Frontend

The Streamlit frontend differs from the Gradio frontend in several key aspects:

| Feature | Streamlit Implementation | Gradio Implementation |
|---------|-------------------------|------------------------|
| Graph Visualization | Uses `pyvis.network.Network` for interactive HTML-based graphs | Uses `schemdraw` for static image-based graphs |
| UI Structure | Two-column layout with expandable graph | Side-by-side chatbots with embedded graph |
| State Management | Uses Streamlit's session state system | Uses global variables |
| Response Display | Main response and node details in separate columns | Planner and searcher in separate chatbots |
| Node Selection | Dropdown selection from available nodes | Direct interaction in searcher chatbot |

Sources: [frontend/mindsearch_streamlit.py:11-27](), [frontend/mindsearch_gradio.py:22-65]()

## Running the Streamlit Frontend

To run the Streamlit frontend:

1. Ensure the MindSearch backend is running on port 8002
2. Navigate to the repository root
3. Run `python frontend/mindsearch_streamlit.py`
4. Access the interface through your web browser

Note that the frontend assumes the backend is accessible at `http://localhost:8002/solve` and may require configuration adjustments if the backend is hosted differently.

Sources: [frontend/mindsearch_streamlit.py:80-85](), [frontend/mindsearch_streamlit.py:306-307]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/msdl/templates/backend/cloud_llm.dockerfile](docker/msdl/templates/backend/cloud_llm.dockerfile)
- [docker/msdl/templates/backend/local_llm.dockerfile](docker/msdl/templates/backend/local_llm.dockerfile)

</details>



This document provides detailed instructions for deploying MindSearch in various environments. It covers direct Python deployment and Docker-based deployment options, including the specialized MindSearch Docker Launcher (MSDL) tool. For information about configuration settings, see [Configuration](#2.2), and for frontend setup details, see [Frontend Interfaces](#5).

## Deployment Overview

MindSearch supports two primary deployment methods:

1. **Direct Python Deployment**: Running the system directly with Python on your local machine or server
2. **Docker Deployment**: Running the system in Docker containers, with optional use of the MindSearch Docker Launcher (MSDL) tool

```mermaid
flowchart TD
    subgraph "MindSearch Deployment Options"
        Deploy["Deployment Methods"]
        
        Deploy --> DirectPython["Direct Python Deployment"]
        Deploy --> DockerDeploy["Docker Deployment"]
        
        DirectPython --> LocalConfig["Local Configuration"]
        DirectPython --> BackendStart["Backend Server"]
        DirectPython --> FrontendStart["Frontend Interface"]
        
        DockerDeploy --> MSDL["MindSearch Docker Launcher"]
        DockerDeploy --> ManualDocker["Manual Docker Setup"]
        
        MSDL --> DockerConfig["Configuration Generation"]
        DockerConfig --> BackendContainer["Backend Container"]
        DockerConfig --> FrontendContainer["Frontend Container"]
        
        ManualDocker --> CustomDockerfile["Custom Dockerfile"]
        CustomDockerfile --> ContainerBuild["Container Build & Run"]
    end
```

Sources: [README.md:16-145]()

## Deployment Requirements

Before deploying MindSearch, ensure you have the following prerequisites installed:

| Requirement | Direct Python | Docker |
|-------------|---------------|--------|
| Python 3.11+ | Required | Not required on host |
| Git | Required | Not required on host |
| Environment variables | Required | Required |
| Docker Engine | Not required | Required |
| Node.js & npm (for React frontend) | Required | Not required on host |

Sources: [README.md:27-33](), [docker/msdl/templates/backend/cloud_llm.dockerfile:1-27](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

## Direct Python Deployment

### Installation

1. Clone the repository and install dependencies:

```bash
git clone https://github.com/InternLM/MindSearch
cd MindSearch
pip install -r requirements.txt
```

2. Configure environment variables:

```bash
mv .env.example .env
# Open .env and add your keys and model configurations
```

Sources: [README.md:27-42]()

### Starting the Backend

Run the FastAPI server with appropriate parameters:

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
```

Key command-line parameters:
- `--lang`: Language of the model (`en` for English, `cn` for Chinese)
- `--model_format`: LLM format to use (e.g., `internlm_server`, `gpt4`)
- `--search_engine`: Search engine to use (e.g., `DuckDuckGoSearch`, `BingSearch`)
- `--asy`: Deploy asynchronous agents (recommended for production)

Sources: [README.md:44-66]()

### Starting the Frontend

MindSearch supports multiple frontend interfaces:

1. **React Frontend**:
```bash
# Configure backend URL
HOST="127.0.0.1"  # modify as needed
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts

# Install and start
cd frontend/React
npm install
npm start
```

2. **Gradio Frontend**:
```bash
python frontend/mindsearch_gradio.py
```

3. **Streamlit Frontend**:
```bash
streamlit run frontend/mindsearch_streamlit.py
```

4. **Terminal Interface** (for debugging):
```bash
python -m mindsearch.terminal
```

Sources: [README.md:67-144]()

## Docker Deployment

```mermaid
flowchart LR
    subgraph "Docker Deployment Architecture"
        User["User"] --> FrontendContainer["Frontend Container"]
        FrontendContainer --> BackendContainer["Backend Container"]
        
        subgraph "Backend Container Components"
            FastAPI["FastAPI Server"] --> MindSearchAgent["mindsearch.agent"]
            MindSearchAgent --> LLM["Language Model"]
            MindSearchAgent --> SearchEngine["Web Search Engine"]
            
            LLM --> LocalLLM["Local LLM Model\n(with lmdeploy)"]
            LLM --> CloudLLM["Cloud LLM API"]
        end
        
        subgraph "Frontend Container Options"
            React["React App"]
            Gradio["Gradio Interface"]
            Streamlit["Streamlit App"]
        end
    end
```

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

### Backend Container Types

MindSearch offers two types of backend containers:

1. **Cloud LLM Container**: 
   - Lightweight container based on Python 3.11.9
   - Uses cloud-based language models via API
   - Smaller image size, less resource-intensive
   - Dockerfile path: `docker/msdl/templates/backend/cloud_llm.dockerfile`

2. **Local LLM Container**:
   - Based on `openmmlab/lmdeploy:latest-cu12` (CUDA 12.x support)
   - Runs language models locally using lmdeploy
   - Requires GPU with appropriate CUDA support
   - Dockerfile path: `docker/msdl/templates/backend/local_llm.dockerfile`

Both containers include the necessary dependencies:
- FastAPI for backend server
- Web search libraries (duckduckgo_search)
- Lagent (v0.5.0rc1) for agent functionality
- Various utilities (pyvis, SSE support, etc.)

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

### Manual Docker Setup

To manually build and run MindSearch with Docker:

1. Choose the appropriate Dockerfile based on your deployment needs:
   - Use `cloud_llm.dockerfile` for cloud-based language models
   - Use `local_llm.dockerfile` for local language models

2. Build the Docker image:
```bash
# For cloud LLM
docker build -f docker/msdl/templates/backend/cloud_llm.dockerfile -t mindsearch-cloud-backend .

# For local LLM
docker build -f docker/msdl/templates/backend/local_llm.dockerfile -t mindsearch-local-backend .
```

3. Run the container with environment variables:
```bash
docker run -p 8002:8002 --env-file .env mindsearch-cloud-backend python -m mindsearch.app --lang en --model_format gpt4 --search_engine DuckDuckGoSearch --asy
```

Remember to:
- Mount volumes if needed for persistent data
- Configure GPU access for local LLM containers
- Set appropriate environment variables from your .env file

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

## MindSearch Docker Launcher (MSDL)

The MindSearch Docker Launcher (MSDL) is a specialized tool that simplifies Docker deployment by:

1. Generating appropriate Docker configurations
2. Managing backend and frontend containers
3. Handling environment variables and network configuration
4. Providing a simplified interface for deployment operations

```mermaid
sequenceDiagram
    participant User
    participant MSDL as "MindSearch Docker Launcher"
    participant Docker as "Docker Engine"
    participant Backend as "Backend Container"
    participant Frontend as "Frontend Container"
    
    User->>MSDL: Configure deployment
    MSDL->>MSDL: Generate configuration files
    MSDL->>Docker: Build backend image
    MSDL->>Docker: Build frontend image
    Docker-->>MSDL: Image build complete
    MSDL->>Docker: Run backend container
    Docker-->>Backend: Initialize
    Backend-->>Docker: Running
    MSDL->>Docker: Run frontend container
    Docker-->>Frontend: Initialize
    Frontend-->>Docker: Running
    MSDL-->>User: Deployment complete
```

### MSDL Usage

To use MSDL:

1. Navigate to the MSDL directory:
```bash
cd docker/msdl
```

2. Configure your deployment options (LLM type, frontend type, etc.)

3. Run the launcher script to build and start containers

4. Access the deployed application through the configured frontend port

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

## Deployment Considerations

### Resource Requirements

| Deployment Type | CPU | RAM | GPU | Network |
|-----------------|-----|-----|-----|---------|
| Direct Python (Cloud LLM) | 2+ cores | 4GB+ | Not required | Internet access |
| Direct Python (Local LLM) | 4+ cores | 8GB+ | CUDA-compatible | Internet access |
| Docker (Cloud LLM) | 2+ cores | 4GB+ | Not required | Internet access |
| Docker (Local LLM) | 4+ cores | 8GB+ | CUDA-compatible with Docker GPU access | Internet access |

### Security Considerations

When deploying MindSearch, consider the following security aspects:

1. **API Keys**: Store API keys securely using environment variables
2. **Network Exposure**: Limit network exposure to trusted networks
3. **Model Access**: Ensure proper access controls for language models
4. **Container Security**: Follow Docker security best practices for container deployments

### Production Readiness Checklist

- [ ] Environment variables properly configured
- [ ] Appropriate LLM and search engine selected
- [ ] Resource requirements met
- [ ] Network ports accessible
- [ ] Monitoring and logging configured
- [ ] Backup and recovery plan in place

Sources: [README.md:25-145](), [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

---

# Page: Direct Python Deployment

# Direct Python Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for deploying MindSearch directly using Python on your local machine. Direct Python deployment is the simplest way to get MindSearch up and running, requiring only Python and pip without containerization. For Docker-based deployment options, see [Docker Deployment](#6.2) and [MindSearch Docker Launcher](#6.3).

## System Architecture Overview

The following diagram illustrates the architecture of MindSearch when deployed directly using Python:

```mermaid
graph TD
    User["User"] --> Frontend["Frontend Interface"]
    
    subgraph "Python Process 1: Backend"
        fastapi["FastAPI App (mindsearch.app)"]
        agent["MindSearch Agent (mindsearch.agent)"]
        models["LLM Interface (mindsearch.agent.models)"]
        search["Web Search Module (mindsearch.agent.searcher)"]
    end
    
    subgraph "Python Process 2: Frontend"
        direction LR
        Frontend --> |Choose one| react["React (frontend/React)"]
        Frontend --> |Choose one| gradio["Gradio (mindsearch_gradio.py)"]
        Frontend --> |Choose one| streamlit["Streamlit (mindsearch_streamlit.py)"]
        Frontend --> |Choose one| terminal["Terminal Interface (mindsearch.terminal)"]
    end
    
    Frontend <--> |HTTP/SSE| fastapi
    fastapi --> agent
    agent --> models
    agent --> search
    
    search --> |External APIs| SearchEngines["Search Engines (DuckDuckGo, Bing, etc.)"]
    models --> |Model APIs or local inference| LLM["Language Models"]
```

Sources: [README.md:25-108]()

## Prerequisites

Before deploying MindSearch, ensure you have:

1. Python 3.8 or higher installed
2. Git for cloning the repository
3. (Optional) API keys for search engines (except DuckDuckGo)
4. (Optional) Node.js and npm for the React frontend

Sources: [README.md:27-33](), [requirements.txt:1-16]()

## Installation Process

### Step 1: Clone the Repository and Install Dependencies

```bash
git clone https://github.com/InternLM/MindSearch
cd MindSearch
pip install -r requirements.txt
```

The `requirements.txt` file includes all necessary Python packages:
- FastAPI and uvicorn for the backend server
- Lagent for the agent framework
- Various packages for search engines and UI interfaces

Sources: [README.md:29-33](), [requirements.txt:1-16]()

### Step 2: Configure Environment Variables

MindSearch requires configuration through environment variables. These variables control API keys, model settings, and search engine connections.

```bash
mv .env.example .env
# Edit .env file with your configuration
```

Key environment variables include:

| Variable | Purpose | Required For |
|----------|---------|-------------|
| WEB_SEARCH_API_KEY | API key for web search engines | Bing, Brave, Google Serper |
| TENCENT_SEARCH_SECRET_ID | Tencent Search API ID | Tencent Search |
| TENCENT_SEARCH_SECRET_KEY | Tencent Search API Key | Tencent Search |
| OPENAI_API_KEY | OpenAI API key | When using GPT models |
| INTERNLM_SERVER_URL | URL for InternLM server | When using `internlm_server` model format |

Sources: [README.md:35-42]()

## Running the Backend

The MindSearch backend is powered by FastAPI and serves as the connection point between the frontend, language models, and search engines.

### Starting the FastAPI Server

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
```

### Backend Configuration Options

The following command-line arguments control the backend behavior:

| Argument | Description | Available Options |
|----------|-------------|-------------------|
| --lang | Language of the model | `en` (English), `cn` (Chinese) |
| --model_format | Format of the language model | `internlm_server`, `gpt4`, etc. |
| --search_engine | Web search engine to use | `DuckDuckGoSearch`, `BingSearch`, `BraveSearch`, `GoogleSearch`, `TencentSearch` |
| --asy | Deploy asynchronous agents | Flag (no value needed) |

Sources: [README.md:44-66]()

## Deployment Process Flow

```mermaid
flowchart TB
    start["Start Deployment"] --> clone["1. Clone Repository"]
    clone --> install["2. Install Dependencies\n(requirements.txt)"]
    install --> config["3. Configure Environment\n(.env file)"]
    config --> backend["4. Start Backend\n(mindsearch.app)"]
    backend --> frontend["5. Choose & Start Frontend"]
    
    frontend --> react["React\n(frontend/React)"]
    frontend --> gradio["Gradio\n(mindsearch_gradio.py)"]
    frontend --> streamlit["Streamlit\n(mindsearch_streamlit.py)"]
    
    react --> npm["Install npm dependencies"]
    npm --> react_start["npm start"]
    
    gradio --> run_gradio["python frontend/mindsearch_gradio.py"]
    streamlit --> run_streamlit["streamlit run frontend/mindsearch_streamlit.py"]
    
    react_start --> done["Deployment Complete"]
    run_gradio --> done
    run_streamlit --> done
```

Sources: [README.md:25-108]()

## Running the Frontend

MindSearch offers multiple frontend options, each with different features and setup requirements.

### Option 1: React Frontend

The React frontend provides a modern, interactive user interface with visualization capabilities.

```bash
# Configure the backend URL for Vite proxy
HOST="127.0.0.1"  # modify as needed
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts

# Install dependencies and start
cd frontend/React
npm install
npm start
```

Sources: [README.md:70-96]()

### Option 2: Gradio Frontend

Gradio provides a simpler alternative that's quicker to set up:

```bash
python frontend/mindsearch_gradio.py
```

Sources: [README.md:98-102]()

### Option 3: Streamlit Frontend

Streamlit offers another user-friendly interface:

```bash
streamlit run frontend/mindsearch_streamlit.py
```

Sources: [README.md:104-108]()

### Frontend Comparison

| Frontend | Setup Complexity | Dependencies | Features | Best For |
|----------|------------------|--------------|----------|----------|
| React | High | Node.js, npm | Advanced UI, visualization | Production use |
| Gradio | Low | Python only | Simple, quick interface | Testing, demos |
| Streamlit | Low | Python only | Interactive components | Data-focused interfaces |

Sources: [README.md:70-108]()

## Debugging Locally

For debugging and testing purposes, MindSearch provides a terminal interface that directly interacts with the agent without requiring the full backend-frontend setup:

```bash
python -m mindsearch.terminal
```

This terminal interface allows you to test the core functionality of MindSearch without setting up the web server components.

Sources: [README.md:142-144]()

## Using the Backend Without Frontend

For users who prefer to interact with the backend programmatically, MindSearch provides an example script:

```bash
python backend_example.py
```

This script demonstrates how to send queries to the backend API and process the responses, which is useful for integrating MindSearch into other applications.

Sources: [README.md:132-138]()

## Component Interaction in Direct Python Deployment

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (React/Gradio/Streamlit)"
    participant Backend as "Backend (mindsearch.app)"
    participant Agent as "MindSearch Agent"
    participant LLM as "Language Model"
    participant Search as "Search Engine"
    
    User->>Frontend: Enter query
    Frontend->>Backend: HTTP POST to /solve endpoint
    
    Backend->>Agent: Process query
    
    loop Query Processing
        Agent->>LLM: Generate sub-questions
        Agent->>Search: Perform web search
        Search-->>Agent: Return search results
        Agent->>LLM: Process results
    end
    
    Agent->>LLM: Generate final answer
    LLM-->>Agent: Return final response
    Agent-->>Backend: Return response with references
    
    Backend-->>Frontend: Stream response (SSE)
    Frontend-->>User: Display response and search graph
```

Sources: [README.md:44-66]()

## Troubleshooting Direct Python Deployment

Common issues when deploying MindSearch with Python include:

1. **Missing dependencies**: Ensure all requirements are installed with `pip install -r requirements.txt`
2. **Environment variable configuration**: Check that your `.env` file contains the necessary API keys
3. **Backend connection issues**: Verify that the backend server is running and the frontend is configured to connect to the correct URL
4. **Model availability**: Ensure the specified language model is accessible (either locally or via API)

For more detailed troubleshooting information, see [Common Issues](#7.1).

Sources: [README.md:25-108]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docker/msdl/templates/backend/cloud_llm.dockerfile](docker/msdl/templates/backend/cloud_llm.dockerfile)
- [docker/msdl/templates/backend/local_llm.dockerfile](docker/msdl/templates/backend/local_llm.dockerfile)

</details>



This page documents the Docker-based deployment approach for MindSearch, explaining how to set up and run the system using Docker containers. For direct Python installation without Docker, see [Direct Python Deployment](#6.1). For details about the MindSearch Docker Launcher (MSDL), which automates much of this process, see [MindSearch Docker Launcher (MSDL)](#6.3).

## Docker Deployment Architecture

The Docker deployment of MindSearch uses a multi-container architecture that separates the frontend and backend components.

### Container Architecture

```mermaid
graph TD
    User([User]) --> |"HTTP/3000"| FrontendContainer
    
    subgraph "Docker Environment"
        FrontendContainer["Frontend Container\n(React UI)"]
        BackendContainer["Backend Container\n(FastAPI + MindSearch Agent)"]
        
        FrontendContainer <--> |"HTTP/8000"| BackendContainer
        
        subgraph "Backend Container Details"
            BackendContainer --> FastAPI["FastAPI Service"]
            FastAPI --> MindSearchAgent["MindSearch Agent"]
            MindSearchAgent --> LLMInterface["LLM Interface"]
            MindSearchAgent --> WebSearch["Web Search Module"]
        end
        
        subgraph "LLM Deployment Options"
            LLMInterface --> CloudLLM["Cloud LLM\n(internlm_silicon)"]
            LLMInterface --> LocalLLM["Local LLM\n(internlm_server)"]
        end
    end
    
    CloudLLM --> |"API Calls"| ExternalLLMService["External LLM Service\n(SiliconCloud API)"]
```

Sources: [docker/README.md](), [docker/msdl/templates/backend/cloud_llm.dockerfile](), [docker/msdl/templates/backend/local_llm.dockerfile]()

## Deployment Options

MindSearch supports two primary Docker deployment scenarios:

### 1. Cloud Model Deployment (Recommended)

This deployment option connects to cloud-based LLM services, requiring minimal local resources.

#### Key Features:
- Lightweight containers (~510MB for frontend, ~839MB for backend)
- No high-performance hardware requirements
- Uses externally hosted LLM services

#### Requirements:
- Docker and Docker Compose installed
- Internet connection for LLM API calls
- Valid API keys for cloud services

```mermaid
graph LR
    subgraph "Cloud Model Deployment"
        direction TB
        CloudBackend["Backend Container\n(Python 3.11 base)"] --> |"API Calls"| LLMCloud["SiliconCloud API\n(internlm2_5-7b-chat)"]
        CloudBackend --> |"Web Search"| SearchEngines["Search Engines\n(DuckDuckGo, etc.)"]
        ReactFrontend["Frontend Container\n(React)"] <--> |"FastAPI"| CloudBackend
    end
    
    style CloudBackend fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ReactFrontend fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LLMCloud fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SearchEngines fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [docker/README.md:53-70](), [docker/msdl/templates/backend/cloud_llm.dockerfile]()

### 2. Local Model Deployment

This deployment option runs the LLM directly within the Docker container.

#### Key Features:
- Self-contained deployment with no external API dependencies
- Complete control over the LLM configuration
- Higher resource requirements

#### Requirements:
- Docker and Docker Compose installed
- GPU with CUDA support (12GB+ VRAM recommended)
- Significant disk space (30GB+ for container and model)

```mermaid
graph LR
    subgraph "Local Model Deployment"
        direction TB
        LocalBackend["Backend Container\n(lmdeploy base)"] --> |"Contains"| LocalLLM["LMDeploy Server\n(internlm2_5-7b-chat)"]
        LocalBackend --> |"Web Search"| SearchEngines["Search Engines\n(DuckDuckGo, etc.)"]
        ReactFrontend["Frontend Container\n(React)"] <--> |"FastAPI"| LocalBackend
    end
    
    style LocalBackend fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ReactFrontend fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LocalLLM fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SearchEngines fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [docker/README.md:71-86](), [docker/msdl/templates/backend/local_llm.dockerfile]()

## Docker Images

MindSearch uses two primary Docker images for deployment:

### 1. Backend Images

#### Cloud LLM Backend
The cloud LLM backend image is based on Python 3.11 and installs the required dependencies for connecting to cloud-based language models.

**Base Image**: `python:3.11.9-slim`

**Key Dependencies**:
- FastAPI for the REST API
- SSE-Starlette for server-sent events
- duckduckgo_search and other search integrations
- lagent for agent management

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25]()

#### Local LLM Backend
The local LLM backend image is based on the LMDeploy image, which comes pre-configured with CUDA support for running language models locally.

**Base Image**: `openmmlab/lmdeploy:latest-cu12`

**Key Dependencies**:
- Same as cloud backend, plus the LMDeploy components that come with the base image

Sources: [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

### 2. Frontend Image

The frontend container hosts the React UI for interacting with MindSearch.

## Manual Deployment Steps

To manually deploy MindSearch using Docker:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/InternLM/MindSearch.git
   cd MindSearch
   ```

2. **Choose a Deployment Model**:
   - For cloud model: Use the `cloud_llm.dockerfile`
   - For local model: Use the `local_llm.dockerfile`

3. **Create .env File**:
   Set up environment variables including:
   - API keys for search engines
   - API keys for cloud language models (if applicable)
   - Model parameters

4. **Build the Docker Images**:
   ```bash
   docker-compose build
   ```

5. **Run the Containers**:
   ```bash
   docker-compose up
   ```

## Automated Deployment with MSDL

The MindSearch Docker Launcher (MSDL) automates the Docker deployment process through an interactive command-line interface. For detailed instructions on using MSDL, see [MindSearch Docker Launcher (MSDL)](#6.3).

```mermaid
graph TD
    Start["Start MSDL"] --> SelectLanguage["Select Agent Language\n(Chinese/English)"]
    SelectLanguage --> SelectDeploymentType["Select Deployment Type\n(Local/Cloud)"]
    
    SelectDeploymentType --> |"Cloud"| SelectCloudModel["Select Cloud Model\n(internlm_silicon)"]
    SelectDeploymentType --> |"Local"| SelectLocalModel["Select Local Model\n(internlm_server)"]
    
    SelectCloudModel --> EnterAPIKeys["Enter API Keys"]
    SelectLocalModel --> ConfigureModel["Configure Model Settings"]
    
    EnterAPIKeys --> AutoBuild["MSDL Auto-builds Images"]
    ConfigureModel --> AutoBuild
    
    AutoBuild --> LaunchContainers["Launch Docker Containers"]
    LaunchContainers --> AccessUI["Access MindSearch UI\n(http://localhost:3000)"]
    
    style Start fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SelectLanguage fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SelectDeploymentType fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SelectCloudModel fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SelectLocalModel fill:#f5f5f5,stroke:#333,stroke-width:1px
    style EnterAPIKeys fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ConfigureModel fill:#f5f5f5,stroke:#333,stroke-width:1px
    style AutoBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LaunchContainers fill:#f5f5f5,stroke:#333,stroke-width:1px
    style AccessUI fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [docker/README.md:30-50]()

## Container Configuration Comparison

| Feature | Cloud Model Container | Local Model Container |
|---------|----------------------|----------------------|
| Base Image | `python:3.11.9-slim` | `openmmlab/lmdeploy:latest-cu12` |
| Size | ~839MB | 15GB+ |
| Hardware Requirements | Minimal | GPU with 12GB+ VRAM |
| LLM Location | External (API calls) | Internal (container) |
| Network Dependency | Required for LLM | Only for web search |
| Supported Model Formats | `internlm_silicon` | `internlm_server` |
| Installation Time | Quick | Lengthy (model download) |

Sources: [docker/README.md:51-86](), [docker/msdl/templates/backend/cloud_llm.dockerfile](), [docker/msdl/templates/backend/local_llm.dockerfile]()

## Troubleshooting

Common issues when deploying MindSearch with Docker:

1. **Docker Service Not Running**:
   - Ensure Docker is installed and the service is running
   - Check with `docker info` or `docker ps`

2. **Insufficient Disk Space**:
   - Local model deployment requires at least 30GB of free space
   - Verify available space with `df -h`

3. **Missing or Invalid API Keys**:
   - Check that all required API keys are correctly set in .env file
   - Validate API key functionality independently

4. **Network Issues**:
   - Ensure stable internet connection for cloud model API calls
   - Check firewall settings aren't blocking Docker's network access

5. **GPU Access Issues (Local Model)**:
   - Verify CUDA installation with `nvidia-smi`
   - Ensure Docker has access to GPU with `--gpus all` flag

Sources: [docker/README.md:94-101]()

For more detailed troubleshooting information and other deployment-related issues, see [Common Issues](#7.1).

---

# Page: MindSearch Docker Launcher (MSDL)

# MindSearch Docker Launcher (MSDL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docker/msdl/__main__.py](docker/msdl/__main__.py)
- [docker/setup.py](docker/setup.py)

</details>



## Purpose and Scope

MindSearch Docker Launcher (MSDL) is a command-line utility designed to simplify the deployment of MindSearch using Docker containers. It provides an interactive interface that guides users through configuring and launching the Docker environment for MindSearch, abstracting away much of the complexity involved in manual Docker setup. This document covers the architecture, installation, usage, and configuration options of MSDL.

For information about Docker deployment without using MSDL, see [Docker Deployment](#6.2). For details on running MindSearch directly with Python, see [Direct Python Deployment](#6.1).

## System Architecture

MSDL follows a modular architecture where each component has a specific responsibility in the deployment process:

```mermaid
graph TD
    subgraph "MSDL Tool"
        Main["__main__.py\n(Entry Point)"] --> Config["config.py\n(Constants & Paths)"]
        Main --> DockerManager["docker_manager.py\n(Docker Operations)"]
        Main --> I18n["i18n.py\n(Internationalization)"]
        Main --> Utils["utils.py\n(File Operations)"]
        Main --> UserInteraction["user_interaction.py\n(Interactive CLI)"]
    end

    subgraph "External Components"
        DockerManager --> Docker["Docker Engine"]
        Docker --> Containers["Backend & Frontend\nContainers"]
    end

    subgraph "File System"
        Utils --> Templates["Template Files"]
        Utils --> TempDir["Temporary Directory"]
        UserInteraction --> EnvFile[".env Configuration"]
    end

    UserInteraction --> User["User Input"]
    Templates --> TempDir
    TempDir --> Docker
```

Sources: [docker/msdl/__main__.py:1-107](), [docker/setup.py:1-24]()

### Operational Flow

MSDL operates through a defined sequence of steps to set up and start Docker containers:

```mermaid
sequenceDiagram
    participant User
    participant MSDL as "MSDL CLI"
    participant Utils as "Utility Functions"
    participant Docker as "Docker Engine"
    
    User->>MSDL: Run "msdl" command
    MSDL->>MSDL: Parse arguments
    MSDL->>MSDL: Setup i18n
    MSDL->>Docker: Check Docker installation
    
    MSDL->>User: Prompt for configuration options
    User->>MSDL: Provide deployment preferences
    
    MSDL->>Utils: Copy template files to temp dir
    MSDL->>Utils: Copy backend Dockerfile
    MSDL->>Utils: Copy frontend Dockerfile
    MSDL->>Utils: Update docker-compose.yml paths
    MSDL->>Utils: Modify docker-compose based on user choices
    
    MSDL->>Docker: Stop and remove existing containers
    MSDL->>Docker: Run docker-compose
    
    Docker->>User: Launch MindSearch containers
    MSDL->>User: Display completion message
```

Sources: [docker/msdl/__main__.py:53-103]()

## Installation

### Prerequisites

Before installing MSDL, ensure you have:

- Python 3.7 or higher
- Docker (with Docker Compose functionality)
- Git (for repository cloning)
- Stable internet connection
- Sufficient disk space (varies by deployment option)

### Installation Steps

1. Clone the MindSearch repository (if not already done):
   ```bash
   git clone https://github.com/InternLM/MindSearch.git
   cd MindSearch/docker
   ```

2. Install MSDL as a local package:
   ```bash
   pip install -e .
   ```

This installs MSDL with its dependencies and makes the `msdl` command available in your environment.

Sources: [docker/README.md:17-28](), [docker/setup.py:1-24]()

## Usage

After installation, MSDL can be invoked from any directory using the `msdl` command.

### Command-line Arguments

MSDL supports the following command-line arguments:

| Argument | Short Form | Description | Allowed Values |
|----------|------------|-------------|----------------|
| `--language` | `-l` | Set interface language | `en`, `zh_CN` |
| `--config-language` | N/A | Configure language setting | N/A |

### Interactive Configuration

When executed, MSDL presents an interactive interface that guides users through the following configuration options:

1. **Agent Language**: Choose between Chinese or English for the MindSearch agent prompts
2. **Model Deployment Type**: Select between cloud-based or local model deployment
3. **Model Format**:
   - For cloud models: `internlm_silicon` (currently the only supported option)
   - For local models: `internlm_server` (currently the only tested option)
4. **Search Engine**: Configure which search engine to use
5. **API Keys**: Enter necessary API keys for models and search engines

Sources: [docker/msdl/__main__.py:42-50](), [docker/README.md:30-45]()

## Deployment Process

The following diagram illustrates how MSDL transforms user configuration into a running Docker environment:

```mermaid
graph TD
    User["User Input"] --> ConfigOptions["Configuration Options"]
    
    ConfigOptions --> Template["Template Files"]
    ConfigOptions --> BackendDocker["Backend Dockerfile"]
    ConfigOptions --> FrontendDocker["Frontend Dockerfile"]
    
    Template --> TempDir["Temporary Directory"]
    BackendDocker --> TempDir
    FrontendDocker --> TempDir
    
    TempDir --> DockerCompose["docker-compose.yml"]
    DockerCompose --> ENV[".env File"]
    
    DockerCompose --> DockerBuild["Docker Build Process"]
    ENV --> DockerBuild
    
    DockerBuild --> Containers["Running Containers"]
    
    subgraph "Frontend Container"
        ReactUI["React UI"]
    end
    
    subgraph "Backend Container"
        FastAPI["FastAPI Server"]
        MindSearchAgent["MindSearch Agent"]
        ModelIntegration["Model Integration"]
        SearchEngine["Search Engine Integration"]
    end
    
    Containers --> FastAPI
    Containers --> ReactUI
    
    FastAPI --> MindSearchAgent
    MindSearchAgent --> ModelIntegration
    MindSearchAgent --> SearchEngine
```

Sources: [docker/msdl/__main__.py:68-93]()

## Deployment Options

MSDL supports two main deployment configurations with different requirements and characteristics:

### Cloud Model Deployment

This is the recommended option for most users due to its lightweight nature and minimal hardware requirements.

| Aspect | Details |
|--------|---------|
| **Disk Usage** | Minimal (~1.35GB total: frontend ~510MB, backend ~839MB) |
| **Hardware** | No special requirements |
| **Model** | Uses `internlm/internlm2_5-7b-chat` via SiliconCloud |
| **Configuration** | Select "Cloud Model" + "internlm_silicon" |
| **API Key** | Requires SiliconCloud API key |
| **Advantages** | Easy deployment, high concurrency, fast inference |

### Local Model Deployment

This option is for users who prefer to run models locally, requiring more resources.

| Aspect | Details |
|--------|---------|
| **Disk Usage** | Significant (~30GB+: backend ~15GB, model ~15GB) |
| **Hardware** | Powerful GPU required (12GB+ VRAM recommended) |
| **Model** | Uses `internlm/internlm2_5-7b-chat` locally |
| **Configuration** | Select "Local Model" + "internlm_server" |
| **API Key** | No cloud API keys required |
| **Advantages** | Complete local control, no dependency on cloud services |

Sources: [docker/README.md:51-86]()

## Technical Implementation

### Core Components

The following table outlines the key modules and their responsibilities within MSDL:

| Module | Responsibility |
|--------|----------------|
| `__main__.py` | Entry point, orchestrates deployment process |
| `config.py` | Defines constants, file paths, and configurations |
| `docker_manager.py` | Manages Docker operations (checking installation, running compose) |
| `i18n.py` | Handles internationalization for multiple language support |
| `utils.py` | Provides file operations and Docker Compose modifications |
| `user_interaction.py` | Implements the interactive command-line interface |

Sources: [docker/msdl/__main__.py:1-107](), [docker/setup.py:3-24]()

### Command-Line Entry Point

MSDL is registered as a console script in setup.py, making it available as a system-wide command after installation:

```python
entry_points={
    "console_scripts": [
        "msdl=msdl.__main__:main",
    ],
}
```

Sources: [docker/setup.py:15-18]()

### Main Execution Flow

The main function in `__main__.py` implements the following sequence:

1. Setup signal handlers to ensure graceful termination
2. Initialize internationalization
3. Parse command-line arguments
4. Create temporary directory if needed
5. Check Docker installation
6. Collect user configuration choices
7. Prepare Docker environment:
   - Copy template files
   - Copy appropriate Dockerfiles
   - Update paths in docker-compose.yml
   - Modify configurations based on user choices
8. Stop and remove existing containers if present
9. Launch Docker Compose

Sources: [docker/msdl/__main__.py:53-103]()

### Docker Configuration Management

MSDL manages Docker configurations through several key steps:

```mermaid
graph TD
    subgraph "Docker Environment Preparation"
        CheckDocker["check_docker_install()"] --> CopyTemplates["copy_templates_to_temp()"]
        CopyTemplates --> CopyBackend["copy_backend_dockerfile()"]
        CopyBackend --> CopyFrontend["copy_frontend_dockerfile()"]
        CopyFrontend --> UpdatePaths["update_docker_compose_paths()"]
        UpdatePaths --> ModifyCompose["modify_docker_compose()"]
        ModifyCompose --> StopContainers["stop_and_remove_containers()"]
        StopContainers --> RunCompose["run_docker_compose()"]
    end
    
    subgraph "Template Files"
        BackendTemplate["BACKEND_DOCKERFILE_DIR"]
        FrontendTemplate["FRONTEND_DOCKERFILE_DIR"]
        ComposeTemplate["docker-compose.yml template"]
    end
    
    subgraph "Temporary Files"
        TempBackend["Backend Dockerfile in TEMP_DIR"]
        TempFrontend["Frontend Dockerfile in TEMP_DIR"]
        TempCompose["Modified docker-compose.yml"]
        TempENV[".env file"]
    end
    
    BackendTemplate --> CopyBackend
    FrontendTemplate --> CopyFrontend
    ComposeTemplate --> CopyTemplates
    
    CopyBackend --> TempBackend
    CopyFrontend --> TempFrontend
    ModifyCompose --> TempCompose
    ModifyCompose --> TempENV
```

Sources: [docker/msdl/__main__.py:68-93]()

## Internationalization Support

MSDL includes support for multiple languages (English and Chinese) using the python-i18n library. The translation system is initialized during startup and supports command-line language selection.

```python
setup_i18n()  # Initialize i18n with default or configured language
```

All user-facing strings are wrapped with the translation function `t()` to enable localization.

Sources: [docker/msdl/__main__.py:58-66]()

## Security Considerations

MSDL prioritizes security in the following ways:

1. **Local Execution**: MSDL is entirely executed on the local machine and does not transmit API keys or sensitive information to external services.

2. **Environment File**: Configuration information, including API keys, is stored in a local `.env` file in the `msdl/temp/` directory, used only for the Docker environment.

3. **Signal Handling**: MSDL implements proper signal handling to ensure containers are stopped and cleaned up if the process is interrupted.

Sources: [docker/README.md:104-106](), [docker/msdl/__main__.py:36-39]()

## Troubleshooting

Common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Docker service not running | Ensure Docker daemon is started on your system |
| Insufficient disk space | Free up space or use cloud model deployment option |
| Network connectivity issues | Check internet connection, especially when using cloud models |
| API key errors | Verify API keys are correctly entered and valid |
| Container conflicts | Use `msdl` to stop existing containers before starting new ones |

If you encounter persistent problems, check the Issues section in the MindSearch GitHub repository or submit a new issue.

Sources: [docker/README.md:94-101]()

## Updating MSDL

To update MSDL to the latest version:

1. Navigate to the MindSearch directory
2. Pull the latest code from the repository:
   ```bash
   git pull origin main
   ```
3. Reinstall MSDL:
   ```bash
   cd docker
   pip install -e .
   ```

Sources: [docker/README.md:109-121]()

## Conclusion

MindSearch Docker Launcher (MSDL) significantly simplifies the deployment process for MindSearch by providing an interactive, user-friendly interface for configuring and launching Docker containers. By abstracting away the complexities of Docker configuration, MSDL enables users to get MindSearch up and running quickly with minimal technical overhead.

The tool supports both cloud-based and local model deployments, catering to different user requirements and hardware capabilities. For most users, the cloud model deployment option offers the best balance of simplicity and performance.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides solutions to common issues you may encounter when installing, configuring, and running the MindSearch system. It covers technical problems across all system components including the backend server, frontend interfaces, language models, and search engines.

For specific information about installation procedures, refer to [Getting Started](#2) and for development-related issues, see [Development Guide](#8).

## Common Issues

### Installation and Setup Issues

#### Dependency Installation Problems

1. **Python Version Compatibility**
   - **Issue**: Installation fails due to Python version incompatibility
   - **Solution**: Ensure you're using Python 3.8 or newer. Check with `python --version`

2. **Package Installation Failures**
   - **Issue**: Errors when running `pip install -r requirements.txt`
   - **Solution**: 
     - Update pip: `pip install --upgrade pip`
     - Install dependencies individually to identify problematic packages
     - Check if specific versions are causing conflicts (especially with lagent==0.5.0rc2)

3. **Transformers Library Issues**
   - **Issue**: Problems with the transformers library
   - **Solution**: Ensure you're using the correct version (4.41.0) as specified in requirements.txt

Sources: [requirements.txt:1-17]()

#### Environment Variable Configuration

1. **Missing Environment Variables**
   - **Issue**: System fails to start due to missing environment variables
   - **Solution**: 
     - Copy `.env.example` to `.env`: `mv .env.example .env`
     - Edit `.env` to add all required API keys and configurations

2. **API Key Configuration**
   - **Issue**: Search engines fail due to missing or invalid API keys
   - **Solution**:
     - For DuckDuckGo: No API key required
     - For other search engines: Set `WEB_SEARCH_API_KEY` in `.env`
     - For Tencent: Set `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` in `.env`

Sources: [README.md:36-42]()

### Backend Issues

#### Server Startup Problems

1. **FastAPI Server Won't Start**
   - **Issue**: The backend server fails to start
   - **Solution**:
     - Check if the port is already in use
     - Verify that all dependencies are installed
     - Check the logs for specific error messages
     - Ensure environment variables are properly configured

2. **Asynchronous Mode Errors**
   - **Issue**: Issues when running with the `--asy` flag
   - **Solution**:
     - Verify Lagent version compatibility (should be 0.5.0rc2)
     - Check for event loop conflicts in your code
     - Try running in synchronous mode to isolate the issue

Sources: [README.md:45-65]()

### Frontend Issues

#### React Frontend Problems

1. **Connection Failures**
   - **Issue**: React frontend cannot connect to the backend
   - **Solution**:
     - Verify the backend is running
     - Check the Vite proxy configuration in `vite.config.ts`
     - Ensure the HOST and PORT variables match your backend setup
     - Check browser console for CORS or network errors

2. **Node.js and npm Issues**
   - **Issue**: Problems with Node.js dependencies
   - **Solution**:
     - Ensure Node.js and npm are properly installed
     - Run `npm install` to install all dependencies
     - Check for errors in the npm output

Sources: [README.md:71-95]()

#### Gradio/Streamlit Issues

1. **Interface Loading Problems**
   - **Issue**: Gradio or Streamlit interfaces fail to load
   - **Solution**:
     - Check that you have the correct version of Gradio (5.7.1)
     - Verify backend URL configuration
     - Check for network connectivity issues

Sources: [README.md:98-108](), [requirements.txt:4]()

### Language Model Issues

1. **Model Loading Failures**
   - **Issue**: Language model fails to load
   - **Solution**:
     - Verify model path and accessibility
     - Check for sufficient disk space and RAM
     - Ensure model format matches configuration (`internlm_server`, `gpt4`, etc.)

2. **Out of Memory Errors**
   - **Issue**: System crashes with memory-related errors
   - **Solution**:
     - Use a smaller model
     - Implement model quantization
     - Increase system RAM or use swap space
     - Reduce batch size if applicable

Sources: [README.md:52-56]()

### Search Engine Issues

1. **Empty Search Results**
   - **Issue**: Search queries return no results
   - **Solution**:
     - Verify search engine API is operational
     - Check API key validity and rate limits
     - Try different search queries to isolate the issue
     - Verify search engine configuration

2. **Search Engine Rate Limiting**
   - **Issue**: Receiving rate limit errors from search engines
   - **Solution**:
     - Implement backoff strategies
     - Reduce query frequency
     - Consider upgrading to a higher tier API plan
     - Switch to a different search engine temporarily

Sources: [README.md:110-128]()

### Agent System Issues

1. **Web Search Graph Errors**
   - **Issue**: Issues with the web search graph construction or traversal
   - **Solution**:
     - Check agent configuration
     - Verify search engine integration
     - Debug with terminal interface: `python -m mindsearch.terminal`

2. **Reference Management Problems**
   - **Issue**: Missing or incorrect references in responses
   - **Solution**:
     - Verify the reference extraction logic
     - Check search result processing
     - Ensure the LLM is properly instructed to include references

Sources: [README.md:142-144]()

## Troubleshooting Workflow

Below is a diagnostic flowchart to help identify and resolve issues in MindSearch:

**Troubleshooting Flow Diagram**

```mermaid
flowchart TD
    Start["Issue Detected"] --> IssueType["Identify Issue Category"]
    
    IssueType --> Installation["Installation Issue"]
    IssueType --> Configuration["Configuration Issue"]
    IssueType --> Runtime["Runtime Issue"]
    
    Installation --> DependencyCheck["Check Dependencies"]
    Installation --> PythonCheck["Verify Python Version"]
    
    Configuration --> EnvVars["Check .env File"]
    Configuration --> ApiKeys["Verify API Keys"]
    Configuration --> ModelSetup["Check Model Configuration"]
    
    Runtime --> ComponentIssue["Identify Component"]
    
    ComponentIssue --> BackendIssue["Backend Issue"]
    ComponentIssue --> FrontendIssue["Frontend Issue"]
    ComponentIssue --> LLMIssue["Language Model Issue"]
    ComponentIssue --> SearchIssue["Search Engine Issue"]
    ComponentIssue --> AgentIssue["Agent System Issue"]
    
    BackendIssue --> CheckLogs["Check Server Logs"]
    BackendIssue --> VerifyPort["Check Port Availability"]
    
    FrontendIssue --> CheckProxy["Verify Backend URL Configuration"]
    FrontendIssue --> CheckNetworkCORS["Check for CORS/Network Errors"]
    
    LLMIssue --> VerifyModelPath["Check Model Path"]
    LLMIssue --> CheckMemory["Check System Memory"]
    
    SearchIssue --> TestAPIKey["Test Search API Key"]
    SearchIssue --> CheckRateLimits["Verify Rate Limits"]
    
    AgentIssue --> UseTerminal["Debug with Terminal Interface"]
    AgentIssue --> CheckAgentConfig["Review Agent Configuration"]
    
    DependencyCheck & PythonCheck & EnvVars & ApiKeys & ModelSetup & CheckLogs & VerifyPort & CheckProxy & CheckNetworkCORS & VerifyModelPath & CheckMemory & TestAPIKey & CheckRateLimits & UseTerminal & CheckAgentConfig --> Resolution["Apply Solution"]
    
    Resolution --> TestSolution["Test Solution"]
    TestSolution --> IsResolved{"Issue Resolved?"}
    IsResolved -->|Yes| End["End"]
    IsResolved -->|No| Documentation["Check Documentation or Seek Support"]
```

Sources: [README.md:27-144]()

## Component-Specific Issues

The following diagram maps common issues to specific components in the MindSearch system:

**MindSearch Component Issues Map**

```mermaid
graph TD
    subgraph "MindSearch System Components"
        Backend["FastAPI Backend"]
        Frontend["Frontend Interfaces"]
        SearchEngines["Search Engines"]
        LLMs["Language Models"]
        AgentSystem["MindSearchAgent"]
    end
    
    Backend --> FastAPIServer["FastAPI Server"]
    Backend --> SSEEvents["Server-Sent Events"]
    
    Frontend --> ReactUI["React UI"]
    Frontend --> GradioUI["Gradio Interface"]
    Frontend --> StreamlitApp["Streamlit App"]
    
    SearchEngines --> DuckDuckGoSearch["DuckDuckGoSearch"]
    SearchEngines --> BingSearch["BingSearch"]
    SearchEngines --> BraveSearch["BraveSearch"]
    SearchEngines --> GoogleSerper["GoogleSearch"]
    SearchEngines --> TencentSearch["TencentSearch"]
    
    LLMs --> InternLMServer["InternLM Server"]
    LLMs --> GPT4["GPT-4"]
    LLMs --> OtherModels["Other Models"]
    
    AgentSystem --> WebSearchGraph["Web Search Graph"]
    AgentSystem --> RefManagement["Reference Management"]
    
    subgraph "Common Issues"
        FastAPIServer --> ServerStartIssues["Server Won't Start"]
        FastAPIServer --> AsyncModeErrors["Async Mode Errors"]
        SSEEvents --> StreamingErrors["Streaming Response Errors"]
        
        ReactUI --> ProxyConfigIssues["Proxy Configuration"]
        GradioUI & StreamlitApp --> ConnectionIssues["Backend Connection"]
        
        DuckDuckGoSearch & BingSearch & BraveSearch & GoogleSerper & TencentSearch --> APIKeyIssues["API Key Issues"]
        DuckDuckGoSearch & BingSearch & BraveSearch & GoogleSerper & TencentSearch --> RateLimitIssues["Rate Limiting"]
        DuckDuckGoSearch & BingSearch & BraveSearch & GoogleSerper & TencentSearch --> NoResultsIssues["No Search Results"]
        
        InternLMServer & GPT4 & OtherModels --> ModelLoadingIssues["Model Loading Failures"]
        InternLMServer & GPT4 & OtherModels --> MemoryIssues["Out of Memory Errors"]
        InternLMServer & GPT4 & OtherModels --> PerformanceIssues["Slow Response Times"]
        
        WebSearchGraph --> GraphConstructionIssues["Graph Construction Errors"]
        RefManagement --> ReferencesIssues["Missing References"]
    end
```

Sources: [README.md:16-128]()

## FAQ

### General Usage Questions

1. **Q: How do I switch between different language models?**
   
   **A**: Modify the `--model_format` parameter when starting the API server:
   ```bash
   python -m mindsearch.app --lang en --model_format internlm_server
   ```
   or
   ```bash
   python -m mindsearch.app --lang en --model_format gpt4
   ```

2. **Q: Can I use MindSearch with languages other than English?**
   
   **A**: Yes, MindSearch supports Chinese with the `--lang cn` parameter:
   ```bash
   python -m mindsearch.app --lang cn --model_format internlm_server
   ```

3. **Q: How do I debug MindSearch locally?**
   
   **A**: Use the terminal interface for debugging:
   ```bash
   python -m mindsearch.terminal
   ```

Sources: [README.md:52-65](), [README.md:142-144]()

### Configuration Questions

1. **Q: Which search engines are supported?**
   
   **A**: MindSearch supports multiple search engines:
   - DuckDuckGoSearch (no API key required)
   - BingSearch (requires API key)
   - BraveSearch (requires API key)
   - GoogleSearch (Google Serper, requires API key)
   - TencentSearch (requires secret ID and key)

2. **Q: How do I change the web search API?**
   
   **A**: Specify the search engine when starting the API:
   ```bash
   python -m mindsearch.app --search_engine BingSearch
   ```

3. **Q: What's the difference between synchronous and asynchronous mode?**
   
   **A**: Asynchronous mode (using the `--asy` flag) allows for concurrent processing of queries, improving performance for multiple simultaneous users. Synchronous mode is simpler and may be more stable for single-user deployments.

Sources: [README.md:57-65](), [README.md:110-128]()

### Integration Questions

1. **Q: Can I integrate MindSearch with my own application?**
   
   **A**: Yes, you can use the FastAPI backend directly. See `backend_example.py` for an example of how to send queries to the backend and process responses.

2. **Q: How do I add support for a new frontend?**
   
   **A**: Develop a new frontend that communicates with the FastAPI backend. The backend uses Server-Sent Events (SSE) for streaming responses, so your frontend should support SSE or implement a polling mechanism.

3. **Q: Can I use MindSearch with a different language model?**
   
   **A**: Yes, you can modify the model configuration in `mindsearch/agent/models.py` to add support for additional models.

Sources: [README.md:130-136](), [requirements.txt:12]()

### Performance Questions

1. **Q: Why is MindSearch slow to respond?**
   
   **A**: Response time depends on several factors:
   - Language model size and inference speed
   - Hardware resources (CPU, RAM, GPU)
   - Search engine latency
   - Query complexity (more complex queries require more sub-questions)

2. **Q: How can I improve MindSearch performance?**
   
   **A**: Consider these optimizations:
   - Use a smaller, faster language model
   - Implement model quantization
   - Use a GPU for model inference
   - Configure more efficient search parameters
   - Run in asynchronous mode with the `--asy` flag

3. **Q: What are the typical resource requirements for running MindSearch?**
   
   **A**: Hardware requirements depend on the language model used:
   - For cloud-based models (GPT-4, InternLM Cloud): Standard CPU server
   - For local models: At least 16GB RAM and preferably a GPU with 8GB+ VRAM
   - For production deployments: Consider separate servers for frontend and backend

Sources: [README.md:65]()

### Deployment Questions

1. **Q: Can I deploy MindSearch using Docker?**
   
   **A**: Yes, MindSearch supports Docker deployment. See [Docker Deployment](#6.2) for detailed instructions.

2. **Q: How do I deploy MindSearch for production use?**
   
   **A**: For production deployments, consider:
   - Using asynchronous mode with the `--asy` flag
   - Setting up proper API key management
   - Implementing rate limiting for your service
   - Using a production-grade web server (like Nginx) in front of the FastAPI server

Sources: [README.md:65]()

---

# Page: Common Issues

# Common Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page documents common issues you may encounter when setting up, configuring, or using MindSearch. It covers installation problems, configuration errors, backend/frontend issues, and integration challenges. For frequently asked questions, see [FAQ](#7.2).

## Installation Issues

### Dependency Conflicts

Common dependency conflicts arise from version mismatches, particularly with libraries like `lagent`, `transformers`, and `pydantic`.

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Lagent version mismatch | Error mentioning incompatible versions of lagent | Ensure you're using lagent version 0.5.0rc2 as specified in requirements.txt |
| Pydantic version issues | Type errors or validation failures | MindSearch requires pydantic 2.6.4 specifically |
| Transformers compatibility | Model loading errors | Make sure you're using transformers 4.41.0 |

**Fixing dependency issues:**

```bash
# Clean reinstallation of dependencies
pip uninstall -y lagent pydantic transformers
pip install -r requirements.txt
```

Sources: [requirements.txt:1-17](), [README.md:29-33]()

### Python Version Compatibility

MindSearch works best with Python 3.8-3.10. Older or newer versions may cause unexpected issues.

```mermaid
graph TD
    A["Python Version"] --> B["< 3.8"]
    A --> C["3.8 - 3.10"]
    A --> D["> 3.10"]
    
    B --> E["Dependency Errors"]
    C --> F["Compatible"]
    D --> G["Potential Issues with newer dependencies"]
    
    E --> H["Upgrade Python version"]
    G --> I["Downgrade to Python 3.10"]
```

## Environment Configuration Issues

### Missing or Incorrect Environment Variables

The most common configuration issue is improperly set environment variables in the `.env` file.

| Environment Variable | Purpose | Common Issue |
|----------------------|---------|--------------|
| `WEB_SEARCH_API_KEY` | API key for search engines (except DuckDuckGo) | Missing or invalid key |
| `TENCENT_SEARCH_SECRET_ID` | ID for Tencent search | Required only for TencentSearch |
| `TENCENT_SEARCH_SECRET_KEY` | Key for Tencent search | Required only for TencentSearch |
| `INTERNLM_SERVER_URL` | URL for InternLM server | Missing or incorrect URL format |
| `OPENAI_API_KEY` | API key for OpenAI models | Required only when using GPT models |

**Troubleshooting environment variables:**

1. Ensure you've renamed `.env.example` to `.env`
2. Check that all required variables are set based on your chosen model and search engine
3. Verify API keys are valid and not expired
4. Restart the application after changing environment variables

```mermaid
graph TD
    A["Environment Configuration"] --> B["Copy .env.example"]
    B --> C["Set required variables"]
    C --> D["Configure model-specific variables"]
    D --> E["Configure search engine variables"]
    E --> F["Restart application"]

    B -.-> G["Common Error: File not found"]
    C -.-> H["Common Error: Missing required variables"]
    D -.-> I["Common Error: Invalid model connection"]
    E -.-> J["Common Error: Search API failures"]
```

Sources: [README.md:35-42](), [README.md:52-65]()

## Backend Issues

### FastAPI Server Errors

Issues with starting or running the FastAPI server are often related to port conflicts or incorrect parameters.

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Port already in use | Error message about port 8002 being in use | Change the port using the `--port` parameter |
| Model format errors | Errors about unknown model format | Ensure you're using a supported model format (`internlm_server`, `gpt4`) |
| Search engine errors | Invalid search engine errors | Verify the search engine name matches supported options |

**Common backend startup command issues:**

```mermaid
flowchart TD
    A["Backend Startup Command"] --> B["python -m mindsearch.app"]
    B --> C{"Parameters"}
    
    C --> D["--lang"]
    C --> E["--model_format"]
    C --> F["--search_engine"]
    C --> G["--asy"]
    
    D --> D1["en/cn"]
    E --> E1["internlm_server/gpt4"]
    F --> F1["DuckDuckGoSearch/BingSearch/etc."]
    
    D -.-> D2["Error: Invalid language"]
    E -.-> E2["Error: Unknown model format"]
    F -.-> F2["Error: Invalid search engine"]
    
    H["Troubleshooting"] --> I["Check parameter spelling"]
    H --> J["Verify environment variables"]
    H --> K["Check network connectivity"]
```

Sources: [README.md:44-65]()

### Asynchronous Mode Issues

When using the `--asy` flag for asynchronous operation, you might encounter concurrency-related problems.

- Symptoms: Requests timing out or hanging
- Solution: Ensure your system has sufficient resources to handle concurrent requests

## Search Engine Integration Issues

### API Key Authentication Failures

Different search engines require different authentication methods:

| Search Engine | Authentication | Common Issue |
|---------------|----------------|--------------|
| DuckDuckGo | No API key required | Rate limiting with too many requests |
| Bing | `WEB_SEARCH_API_KEY` | Invalid key or insufficient permissions |
| Brave | `WEB_SEARCH_API_KEY` (BRAVE_API_KEY) | Key validation failure |
| Google Serper | `WEB_SEARCH_API_KEY` | Incorrect format or expired key |
| Tencent | `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` | Missing either ID or key |

```mermaid
graph TD
    A["Search Engine Issues"] --> B["Authentication Problems"]
    A --> C["Rate Limiting"]
    A --> D["Network Connectivity"]
    
    B --> B1["Check API Key"]
    B --> B2["Verify Environment Variables"]
    
    C --> C1["Implement backoff"]
    C --> C2["Reduce request frequency"]
    
    D --> D1["Check internet connection"]
    D --> D2["Check firewall settings"]
```

Sources: [README.md:110-128]()

### Rate Limiting

All search engines implement rate limiting. Excessive search requests can trigger temporary blocks.

- **Symptom**: Search results stop returning or return errors
- **Solution**: Implement backoff strategy or reduce query frequency

## Model Integration Issues

### InternLM Server Connection Problems

When using the `internlm_server` model format:

- **Symptom**: Connection refused or timeout errors
- **Solution**: 
  - Verify the server is running
  - Check that the URL in `.env` is correct
  - Ensure network connectivity between client and server

### GPT API Authentication Failures

When using OpenAI's GPT models:

- **Symptom**: Authentication errors or API failures
- **Solution**:
  - Verify the `OPENAI_API_KEY` is valid
  - Check for sufficient API credits
  - Ensure the model specified is available on your OpenAI account

```mermaid
graph TD
    A["Model Connection Issues"] --> B["internlm_server"]
    A --> C["GPT Models"]
    
    B --> B1["Server URL Configuration"]
    B --> B2["Network Connectivity"]
    B --> B3["Server Status"]
    
    C --> C1["API Key Validation"]
    C --> C2["Account Status"]
    C --> C3["Model Availability"]
    
    B1 -.-> B1a["Check INTERNLM_SERVER_URL"]
    B2 -.-> B2a["Check firewall settings"]
    B3 -.-> B3a["Verify server is running"]
    
    C1 -.-> C1a["Verify OPENAI_API_KEY"]
    C2 -.-> C2a["Check account credits"]
    C3 -.-> C3a["Confirm model access"]
```

Sources: [README.md:52-57]()

## Frontend Issues

### React Frontend Configuration

Common issues with the React frontend:

- **Symptom**: Frontend can't connect to backend
- **Solution**: 
  - Ensure the backend URL is correctly set in `vite.config.ts`
  - Verify Node.js and npm are installed
  - Check for outdated npm packages

```mermaid
graph TD
    A["React Frontend Issues"] --> B["Backend Connection"]
    A --> C["Dependency Issues"]
    A --> D["Build Errors"]
    
    B --> B1["Configure vite.config.ts"]
    B --> B2["Check Backend Status"]
    
    C --> C1["Run npm install"]
    C --> C2["Check Node.js version"]
    
    D --> D1["Check error logs"]
    D --> D2["Update dependencies"]
```

Sources: [README.md:70-96]()

### Gradio and Streamlit Issues

Issues with Gradio or Streamlit frontends:

- **Symptom**: Interface errors or connection failures
- **Solution**:
  - Ensure the backend is running
  - Check that the frontends are using the correct backend URL
  - Verify all dependencies are installed

## Performance Issues

### Slow Response Times

If you're experiencing slow response times:

1. **Model Performance**: Larger models run slower, especially on limited hardware
2. **Search Engine Latency**: Some search engines may have higher latency
3. **Concurrent Requests**: Too many parallel requests can overload the system

### Memory Consumption

Running large language models locally requires significant RAM:

- **Symptom**: Out of memory errors or system slowdowns
- **Solution**: Reduce model size, use quantized models, or upgrade hardware

```mermaid
flowchart TD
    A["Performance Troubleshooting"] --> B["Identify Bottleneck"]
    
    B --> C["Network Latency"]
    B --> D["Model Performance"]
    B --> E["Search Engine Latency"]
    B --> F["Hardware Limitations"]
    
    C --> C1["Run network diagnostics"]
    D --> D1["Consider smaller model"]
    D --> D2["Use quantization"]
    E --> E1["Try different search engine"]
    F --> F1["Upgrade hardware"]
    F --> F2["Reduce concurrent loads"]
```

## Common Error Messages and Solutions

| Error Message | Possible Cause | Solution |
|---------------|----------------|----------|
| `ModuleNotFoundError: No module named 'lagent'` | Missing dependency | Run `pip install -r requirements.txt` |
| `ValueError: Invalid model format` | Unsupported model specified | Use one of the supported model formats |
| `ConnectionRefusedError: [Errno 111] Connection refused` | Backend server not running | Start the FastAPI server |
| `KeyError: 'WEB_SEARCH_API_KEY'` | Missing environment variable | Set the required API key in .env file |
| `TypeError: 'NoneType' object is not callable` | Model initialization failure | Check model configuration and connection |

## Debugging Tips

For local debugging:

```bash
python -m mindsearch.terminal
```

This runs MindSearch in terminal mode, which is helpful for identifying issues without the complexity of the web interface.

Sources: [README.md:141-144]()

## Common Node.js and npm Issues

If you're using the React frontend, you might encounter Node.js-related issues:

| Issue | Solution |
|-------|----------|
| Outdated Node.js | Update to a compatible version |
| npm installation errors | Try `npm cache clean --force` then reinstall |
| Build failures | Check console for specific error messages |

## Network and Firewall Issues

If you're running MindSearch in an environment with firewall restrictions:

- Ensure ports 8002 (backend) and 3000 (React frontend) are open
- Check that outbound connections to search APIs are allowed
- Verify that model API connections aren't blocked

---

# Page: FAQ

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This page addresses frequently asked questions about MindSearch, providing answers to common queries about installation, configuration, usage, and troubleshooting. For information about specific common issues and their solutions, see [Common Issues](#7.1).

## General Questions

### What is MindSearch?

MindSearch is an open-source AI search engine framework that mimics human minds in performing web searches. It leverages large language models (LLMs) to formulate search queries, process results, and generate comprehensive responses.

### How does MindSearch differ from other AI search tools?

MindSearch provides deeper and more comprehensive answers by exploring hundreds of web pages through its graph-based search approach. It offers transparent solution paths showing the thinking process and search keywords, which increases the credibility of responses. MindSearch can be deployed with various LLMs (both closed and open source) and offers multiple user interfaces.

```mermaid
graph TD
    User(["User"]) --> |"Submits Query"| MindSearch

    subgraph "MindSearch System"
        MindSearch["MindSearch Agent"] --> |"Decomposes Query"| Graph["Web Search Graph"]
        Graph --> |"Generates"| SubQuestions["Sub-Questions"]
        SubQuestions --> |"Searches via"| SearchEngine["Web Search Module"]
        SearchEngine --> |"Returns Results"| Results["Search Results"]
        Results --> |"Processed by"| LLM["Language Model"]
        LLM --> |"Generates"| Response["Comprehensive Response"]
    end

    Response --> |"Displayed to"| User
```

Sources: [README.md:16-18](), [README_zh-CN.md:18-24]()

### What are the key features of MindSearch?

MindSearch offers several key features:
- Deep knowledge exploration through hundreds of web pages
- Transparent solution paths with thinking process and search keywords
- Multiple user interfaces (React, Gradio, Streamlit, Terminal)
- Dynamic graph construction that decomposes queries into sub-problems
- Support for multiple language models and search engines
- Asynchronous operation mode for better performance

Sources: [README_zh-CN.md:20-24]()

## Installation and Setup

### What are the system requirements for MindSearch?

MindSearch requires Python with the dependencies listed in the requirements.txt file. For the React frontend, you'll also need Node.js and npm installed.

Sources: [README.md:27-33](), [README_zh-CN.md:45-47]()

### How do I install MindSearch?

```
git clone https://github.com/InternLM/MindSearch
cd MindSearch
pip install -r requirements.txt
```

Sources: [README.md:29-33]()

### What environment variables do I need to set up?

Before running MindSearch, you need to set up environment variables in a `.env` file (copied from `.env.example`). This includes API keys for search engines and model configurations.

```
mv .env.example .env
# Then edit .env to add your keys and configurations
```

Sources: [README.md:37-42]()

### Do I need API keys for all search engines?

You need to set the `WEB_SEARCH_API_KEY` environment variable for most search engines (Bing, Brave, Google Serper). However, DuckDuckGo doesn't require an API key. For Tencent Search, you need to set `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY`.

Sources: [README.md:61-64](), [README_zh-CN.md:67-69]()

## Configuration

### How do I start the MindSearch backend?

To start the backend FastAPI server:

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
```

Key parameters include:
- `--lang`: Language of the model (`en` for English, `cn` for Chinese)
- `--model_format`: Format of the model (e.g., `internlm_server`, `gpt4`)
- `--search_engine`: Search engine to use (e.g., `DuckDuckGoSearch`, `BingSearch`)
- `--asy`: Deploy asynchronous agents (optional)

Sources: [README.md:48-65](), [README_zh-CN.md:52-69]()

### What is the difference between synchronous and asynchronous mode?

The asynchronous mode (`--asy` flag) deploys asynchronous agents that can process multiple requests simultaneously, improving performance for concurrent usage. The synchronous mode processes requests one at a time, which may be simpler for debugging or standalone usage.

Sources: [README.md:65]()

### Which frontend options are available and how do I set them up?

MindSearch offers multiple frontend interfaces:

1. **React Frontend**:
   ```bash
   # Configure backend URL first
   HOST="127.0.0.1"
   PORT=8002
   sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts
   
   # Then start the frontend
   cd frontend/React
   npm install
   npm start
   ```

2. **Gradio Frontend**:
   ```bash
   python frontend/mindsearch_gradio.py
   ```

3. **Streamlit Frontend**:
   ```bash
   streamlit run frontend/mindsearch_streamlit.py
   ```

Sources: [README.md:69-108](), [README_zh-CN.md:73-109]()

## Model and Search Engine Questions

### Which language models does MindSearch support?

MindSearch supports various language models, including:
- **Local Models**: InternLM Server, InternLM Hugging Face
- **Cloud Models**: GPT-4, InternLM Silicon, Qwen

For enhanced performance, InternLM2.5 series models have been specially optimized for the MindSearch framework.

```mermaid
graph LR
    subgraph "MindSearch LLM Support"
        direction TB
        LLMInterface["LLM Interface"]
        
        subgraph "Local Models"
            InternLMServer["InternLM Server"]
            InternLMHF["InternLM Hugging Face"]
        end
        
        subgraph "Cloud Models"
            GPT4["GPT-4"]
            InternLMSilicon["InternLM Silicon"]
            Qwen["Qwen"]
        end
        
        LLMInterface --- LocalModels["Local Models"]
        LLMInterface --- CloudModels["Cloud Models"]
        
        LocalModels --- InternLMServer
        LocalModels --- InternLMHF
        
        CloudModels --- GPT4
        CloudModels --- InternLMSilicon
        CloudModels --- Qwen
    end
```

Sources: [README.md:54-57](), [README_zh-CN.md:58-61]()

### How do I switch to a different language model?

You can specify the model format using the `--model_format` parameter when starting the backend. If you want to use models other than the predefined ones, you need to modify the models implementation in [mindsearch/agent/models.py]().

Sources: [README.md:54-56](), [README_zh-CN.md:58-61]()

### Which search engines are supported?

MindSearch supports multiple search engines:
- DuckDuckGoSearch
- BingSearch
- BraveSearch
- GoogleSearch (Google Serper)
- TencentSearch

```mermaid
graph TD
    subgraph "MindSearch Search Engine Support"
        WebSearchModule["Web Search Module"]
        
        WebSearchModule --- DDG["DuckDuckGoSearch"]
        WebSearchModule --- Bing["BingSearch"]
        WebSearchModule --- Brave["BraveSearch"]
        WebSearchModule --- Google["GoogleSearch\n(Google Serper)"]
        WebSearchModule --- Tencent["TencentSearch"]
        
        DDG --- |"No API Key Required"| NoKey["No API Key"]
        Bing --- |"Requires API Key"| APIKey["WEB_SEARCH_API_KEY"]
        Brave --- |"Requires API Key"| APIKey
        Google --- |"Requires API Key"| APIKey
        Tencent --- |"Requires Secret ID & Key"| TencentKeys["TENCENT_SEARCH_SECRET_ID\nTENCENT_SEARCH_SECRET_KEY"]
    end
```

Sources: [README.md:57-64](), [README_zh-CN.md:62-69]()

### How do I change the web search API?

You can change the web search API by modifying the `searcher_type` attribute in the `searcher_cfg` located in `mindsearch/agent/__init__.py`. Alternatively, you can specify the search engine when starting the backend using the `--search_engine` parameter.

For example:
```python
BingBrowser(
    searcher_type='BraveSearch',
    topk=2,
    api_key=os.environ.get('BRAVE_API_KEY', 'YOUR BRAVE API')
)
```

Sources: [README.md:110-128]()

## Usage and Functionality

### Can I use the backend without a frontend?

Yes, you can interact with the backend directly without using a frontend interface. The repository includes a `backend_example.py` script that demonstrates how to send a query to the backend and process the response.

```bash
python backend_example.py
```

Sources: [README.md:130-138]()

### How can I debug MindSearch locally?

You can debug MindSearch locally using the terminal interface:

```bash
python -m mindsearch.terminal
```

This provides a simple command-line interface for testing the functionality without setting up the full backend and frontend.

Sources: [README.md:140-144](), [README_zh-CN.md:112-114]()

### How does MindSearch's graph-based approach work?

MindSearch uses a dynamic graph construction process that:
1. Decomposes the user's query into sub-questions represented as nodes in a graph
2. Progressively expands the graph based on search results from the WebSearcher
3. Uses the LLM to process search results and update the knowledge graph
4. Synthesizes information from all nodes to generate a comprehensive final answer

```mermaid
sequenceDiagram
    participant User
    participant Agent as "MindSearch Agent"
    participant Graph as "Web Search Graph"
    participant LLM
    participant Search as "Search Engine"
    
    User->>Agent: Submit Query
    Agent->>Graph: Decompose Query
    Graph->>LLM: Generate Sub-Questions
    
    loop For Each Sub-Question
        LLM->>Graph: Create Sub-Question Node
        Graph->>Search: Search for Information
        Search-->>Graph: Return Search Results
        Graph->>LLM: Process Search Results
        LLM-->>Graph: Update Knowledge
    end
    
    Graph->>LLM: Compile All Information
    LLM->>Agent: Generate Final Answer
    Agent->>User: Return Response with References
```

Sources: [README_zh-CN.md:24]()

## Troubleshooting

### What should I do if I encounter errors with API keys?

If you encounter errors related to API keys:
1. Check that you've properly set up the `.env` file with the correct keys
2. Verify that the API keys are valid and have the necessary permissions
3. For search engines other than DuckDuckGo, ensure you've set the `WEB_SEARCH_API_KEY` environment variable
4. For Tencent Search, check that both `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` are correctly set

Sources: [README.md:61-64]()

### How do I resolve connection issues between the frontend and backend?

If you're experiencing connection issues:
1. Ensure the backend server is running
2. Check that the frontend is configured with the correct backend URL
3. For the React frontend, verify that the Vite proxy is properly configured with the correct host and port
4. Check for any firewall or network issues that might be blocking the connection

Sources: [README.md:73-79]()

### What language support does MindSearch provide?

MindSearch supports both English and Chinese languages. You can specify the language using the `--lang` parameter when starting the backend (`en` for English and `cn` for Chinese).

Sources: [README.md:52](), [README_zh-CN.md:57]()

### Is Docker deployment supported?

While the README doesn't explicitly mention Docker deployment, the repository structure and section 6.2 in the wiki suggest that Docker deployment is supported. For more information about Docker deployment, please refer to the [Docker Deployment](#6.2) page.

Sources: [README.md:69-108]()

### How can I cite MindSearch in my research?

If you find MindSearch useful in your research, you can cite it as follows:

```
@article{chen2024mindsearch,
  title={MindSearch: Mimicking Human Minds Elicits Deep AI Searcher},
  author={Chen, Zehui and Liu, Kuikun and Wang, Qiuchen and Liu, Jiangning and Zhang, Wenwei and Chen, Kai and Zhao, Feng},
  journal={arXiv preprint arXiv:2407.20183},
  year={2024}
}
```

Sources: [README.md:152-161](), [README_zh-CN.md:125-132]()

## Related Projects

### What other related projects might be of interest?

If you're interested in MindSearch, you might also want to explore these related projects:
- [Lagent](https://github.com/InternLM/lagent): A lightweight framework for building LLM-based agents
- [AgentFLAN](https://github.com/InternLM/Agent-FLAN): An innovative approach for constructing and training with high-quality agent datasets (ACL 2024 Findings)
- [T-Eval](https://github.com/open-compass/T-Eval): A fine-grained tool utilization evaluation benchmark (ACL 2024)

Sources: [README.md:163-169](), [README_zh-CN.md:136-140]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)
- [requirements.txt](requirements.txt)

</details>



This guide is intended for developers who want to contribute to or extend the MindSearch framework. It provides information about the project structure, how to set up a development environment, and guidelines for adding new features. For installation and usage instructions, see [Getting Started](#2).

## Project Structure

MindSearch follows a modular architecture that separates components logically. Understanding this structure is essential for effective development and contribution.

### Repository Organization

```mermaid
graph TB
    subgraph "MindSearch Repository"
        mindsearch["mindsearch/ (Main Package)"]
        frontend["frontend/ (UI Implementations)"]
        scripts["scripts/ (Utility Scripts)"]
        assets["assets/ (Static Resources)"]
        tests["tests/ (Test Suite)"]
    end
    
    mindsearch --> agent["agent/ (Agent Core)"]
    mindsearch --> app["app.py (FastAPI Server)"]
    mindsearch --> terminal["terminal.py (CLI Interface)"]
    
    agent --> mindsearch_agent["mindsearch_agent.py (Agent Implementation)"]
    agent --> graph["graph.py (Web Search Graph)"]
    agent --> models["models.py (LLM Implementations)"]
    agent --> streaming["streaming.py (Streaming Support)"]
    agent --> mindsearch_prompt["mindsearch_prompt.py (Prompt Templates)"]
    
    frontend --> react["React/ (React Frontend)"]
    frontend --> gradio["mindsearch_gradio.py"]
    frontend --> streamlit["mindsearch_streamlit.py"]
```

Sources: [README.md:1-170](), [mindsearch/agent/__init__.py:1-82](), [mindsearch/agent/mindsearch_agent.py:1-211]()

### Key Components

The MindSearch system consists of several key components that developers might need to modify or extend:

1. **MindSearch Agent**: The core agent implementation that handles query processing and search execution.
2. **Web Search Graph**: Manages the search process as a graph of questions and results.
3. **Language Models**: Interfaces for different LLM implementations.
4. **Search Integrations**: Connections to various search engines.
5. **Frontend Interfaces**: Multiple UI options for user interaction.
6. **Backend Server**: FastAPI server that exposes the agent functionality.

```mermaid
graph TB
    subgraph "Code Components"
        MindSearchAgent["MindSearchAgent Class"]
        AsyncMindSearchAgent["AsyncMindSearchAgent Class"]
        WebSearchGraph["WebSearchGraph Class"]
        init_agent["init_agent() Function"]
        LLM_Factory["LLM Factory (models.py)"]
        
        subgraph "Search Engine Adapters"
            WebBrowser["WebBrowser (lagent)"]
            AsyncWebBrowser["AsyncWebBrowser (lagent)"]
        end
    end
    
    MindSearchAgent --> WebSearchGraph
    AsyncMindSearchAgent --> WebSearchGraph
    init_agent --> MindSearchAgent
    init_agent --> AsyncMindSearchAgent
    init_agent --> LLM_Factory
    init_agent --> WebBrowser
    init_agent --> AsyncWebBrowser
```

Sources: [mindsearch/agent/mindsearch_agent.py:55-130](), [mindsearch/agent/mindsearch_agent.py:133-210](), [mindsearch/agent/__init__.py:28-82]()

## Development Environment Setup

To set up a development environment for MindSearch:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/InternLM/MindSearch
   cd MindSearch
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install additional development dependencies**:
   ```bash
   pip install pytest pytest-cov flake8 black isort
   ```

4. **Environment configuration**:
   - Copy `.env.example` to `.env` and configure necessary API keys
   - For local LLM testing, ensure you have sufficient system resources

Sources: [README.md:26-42](), [requirements.txt:1-16]()

## Extending MindSearch

MindSearch is designed to be easily extensible. Here are guidelines for adding new features.

### Adding New Language Models

MindSearch uses a factory pattern for instantiating language models. To add a new LLM:

1. Add the model configuration to `mindsearch/agent/models.py`
2. Implement any necessary adapter classes if the model doesn't follow existing interfaces
3. Update the `init_agent` function in `mindsearch/agent/__init__.py` to handle the new model format

```mermaid
flowchart TB
    subgraph "LLM Integration Process"
        A["1. Add Model Config to models.py"] --> B["2. Create Adapter Class (if needed)"]
        B --> C["3. Update init_agent Function"]
        C --> D["4. Test Model Integration"]
    end
    
    subgraph "Existing LLM Interfaces"
        InternLMServer["InternLMServer"]
        GPT4["GPT4"]
        OtherLLMs["Other LLMs"]
    end
    
    subgraph "Adding New Model"
        NewModelConfig["Define Configuration"]
        NewModelAdapter["Implement Adapter"]
        ModelRegistration["Register in Factory"]
    end
    
    D --> InternLMServer
    D --> GPT4
    D --> OtherLLMs
    NewModelConfig --> E["New Model Interface"]
    NewModelAdapter --> E
    ModelRegistration --> E
```

Sources: [mindsearch/agent/__init__.py:10-44]()

### Integrating New Search Engines

To integrate a new search engine:

1. Add a new searcher implementation in the lagent library or create a custom one
2. Register the search engine in the `init_agent` function in `mindsearch/agent/__init__.py`
3. Update the WebSearchGraph configuration to include the new search engine

Example implementation pattern:

```python
# In init_agent function
plugins = [(dict(
    type=AsyncWebBrowser if use_async else WebBrowser,
    searcher_type="NewSearchEngine",  # Name of your new search engine
    topk=6,
    api_key=os.getenv("NEW_SEARCH_ENGINE_API_KEY"),
))]
```

Sources: [mindsearch/agent/__init__.py:46-58](), [README.md:110-128]()

### Developing New Frontend Interfaces

MindSearch supports multiple frontend interfaces. To add a new interface:

1. Create a new directory or file in the `frontend/` directory
2. Implement the frontend using your preferred framework/library
3. Connect to the MindSearch backend API using HTTP requests
4. Handle streaming responses using Server-Sent Events (SSE)

The main API endpoint to interact with is the `/solve` endpoint in the FastAPI backend.

```mermaid
sequenceDiagram
    participant Frontend as "New Frontend"
    participant API as "FastAPI Backend"
    participant Agent as "MindSearch Agent"
    
    Frontend->>API: POST /solve (query)
    API->>Agent: Process Query
    Agent-->>API: Stream Response (SSE)
    API-->>Frontend: Stream Response (SSE)
```

Sources: [README.md:67-108]()

## Development Workflow

### Testing

MindSearch does not appear to have an extensive test suite yet. When contributing:

1. For new features, add appropriate tests in the `tests/` directory
2. Ensure tests cover both synchronous and asynchronous functionality
3. Test with multiple language models and search engines when applicable

### Debugging

For debugging MindSearch:

1. Use the terminal interface for direct interaction:
   ```bash
   python -m mindsearch.terminal
   ```

2. Enable debug logging to see detailed information about the execution:
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

3. Inspect the web search graph during execution to understand the search process

Sources: [README.md:140-144](), [mindsearch/agent/mindsearch_agent.py:1-211]()

## Architecture Details

### Agent Core Architecture

The MindSearch agent is built on top of the Lagent framework and extends it with web search capabilities.

```mermaid
classDiagram
    class MindSearchAgent {
        +searcher_cfg: dict
        +summary_prompt: str
        +action: ExecutionAction
        +forward(message, session_id)
    }
    
    class AsyncMindSearchAgent {
        +searcher_cfg: dict
        +summary_prompt: str
        +action: ExecutionAction
        +forward(message, session_id)
    }
    
    class StreamingAgentForInternLM {
        +finish_condition
        +max_turn
        +agent()
    }
    
    class AsyncStreamingAgentForInternLM {
        +finish_condition
        +max_turn
        +agent()
    }
    
    class WebSearchGraph {
        +SEARCHER_CONFIG: dict
        +nodes: dict
        +adjacency_list: dict
        +add_root_node(node_content, node_name)
        +add_node(node_name, node_content)
        +add_response_node(node_name)
        +add_edge(start_node, end_node)
    }
    
    StreamingAgentForInternLM <|-- MindSearchAgent
    AsyncStreamingAgentForInternLM <|-- AsyncMindSearchAgent
    MindSearchAgent --> WebSearchGraph: uses
    AsyncMindSearchAgent --> WebSearchGraph: uses
```

Sources: [mindsearch/agent/mindsearch_agent.py:55-130](), [mindsearch/agent/mindsearch_agent.py:133-210]()

### Data Flow

This diagram illustrates the data flow during a typical MindSearch query:

```mermaid
flowchart TD
    UserQuery["User Query"] --> Backend["FastAPI Backend"]
    Backend --> Agent["MindSearch Agent"]
    Agent --> GraphConstruction["Web Search Graph Construction"]
    
    GraphConstruction --> SubQuestions["Generate Sub-Questions"]
    SubQuestions --> SearchExecution["Execute Web Searches"]
    SearchExecution --> ResultProcessing["Process Search Results"]
    ResultProcessing --> KnowledgeIntegration["Integrate Knowledge"]
    
    KnowledgeIntegration --> FinalAnswer["Generate Final Answer"]
    FinalAnswer --> ResponseFormatting["Format Response with References"]
    ResponseFormatting --> SSE["Server-Sent Events"]
    SSE --> Frontend["Frontend UI"]
```

Sources: [mindsearch/agent/mindsearch_agent.py:69-130](), [mindsearch/agent/mindsearch_agent.py:149-210]()

## Contributing Guidelines

When contributing to MindSearch:

1. **Code Style**: Follow the project's existing code style, which appears to use black for formatting
2. **Documentation**: Add docstrings to new classes and functions
3. **Commit Messages**: Write clear, concise commit messages
4. **Pull Requests**: Create PRs with detailed descriptions of changes
5. **Testing**: Ensure new features are properly tested

### Common Development Tasks

| Task | Description | Files to Modify |
|------|-------------|-----------------|
| Adding a new LLM | Integrate a new language model | `mindsearch/agent/models.py` |
| Adding a search engine | Support a new search API | `mindsearch/agent/__init__.py` |
| Enhancing the agent | Improve agent capabilities | `mindsearch/agent/mindsearch_agent.py` |
| Updating prompts | Modify system prompts | `mindsearch/agent/mindsearch_prompt.py` |
| Creating a new frontend | Add a new UI | `frontend/` directory |

Sources: [mindsearch/agent/__init__.py:1-82](), [mindsearch/agent/mindsearch_agent.py:1-211](), [mindsearch/agent/mindsearch_prompt.py:1-327]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the MindSearch repository structure, explaining how the codebase is organized and how different components relate to each other. It serves as a guide for developers who want to understand the codebase organization and navigate through its different modules. For information about extending the system with new features, see [Adding New Features](#8.2).

## Repository Overview

MindSearch is organized into a modular structure that separates different functionalities into distinct components. The high-level organization of the repository follows this pattern:

```mermaid
graph TD
    subgraph "MindSearch Repository"
        root["MindSearch Root"]
        mindsearch["mindsearch/"]
        frontend["frontend/"]
        assets["assets/"]
        docs["docs/"]
        config[".env files"]
    end
    
    root --> mindsearch
    root --> frontend
    root --> assets
    root --> docs
    root --> config
    
    subgraph "Core Components"
        mindsearch --> app["app.py (FastAPI Server)"]
        mindsearch --> agent["agent/ (Agent System)"]
        mindsearch --> terminal["terminal.py (CLI Interface)"]
    end
    
    subgraph "Frontend Implementations"
        frontend --> react["React/"]
        frontend --> gradio["mindsearch_gradio.py"]
        frontend --> streamlit["mindsearch_streamlit.py"]
    end
```

Sources: [README.md:45-108]()

## Directory Structure

The repository is organized into the following main directories:

| Directory | Purpose |
|-----------|---------|
| `mindsearch/` | Core implementation of the MindSearch system |
| `frontend/` | User interface implementations (React, Gradio, Streamlit) |
| `assets/` | Static assets like images and logos |
| `docs/` | Documentation files |

Within these main directories, further subdirectories and files organize specific functionality:

```mermaid
graph TD
    subgraph "mindsearch/"
        app["app.py (FastAPI Backend)"]
        agent["agent/ (Agent Implementation)"]
        terminal["terminal.py (CLI Interface)"]
    end
    
    subgraph "agent/"
        agent --> models["models.py (LLM Interfaces)"]
        agent --> init["__init__.py (Agent Configuration)"]
        agent --> web_search["web_searcher/ (Search Engines)"]
    end
    
    subgraph "frontend/"
        react["React/"]
        gradio["mindsearch_gradio.py"]
        streamlit["mindsearch_streamlit.py"]
    end
    
    subgraph "React/"
        src["src/"]
        public["public/"]
        config["vite.config.ts"]
    end
```

Sources: [README.md:45-108]()

## Core Components

The core components of MindSearch are housed in the `mindsearch/` directory and include the following key elements:

### Backend Server (FastAPI)

The backend is implemented using FastAPI and is responsible for handling requests from the frontend interfaces.

```mermaid
graph LR
    subgraph "Backend Server"
        app["app.py"]
        server["FastAPI Server"]
        endpoints["API Endpoints"]
        sse["SSE Streaming"]
    end
    
    app --> server
    server --> endpoints
    server --> sse
    
    subgraph "API Endpoints"
        solve["/solve"]
        status["/status"]
    end
    
    endpoints --> solve
    endpoints --> status
```

Sources: [README.md:45-50]()

### Agent System

The agent system is the core of MindSearch, responsible for processing queries, conducting web searches, and generating responses.

```mermaid
graph TD
    subgraph "mindsearch/agent/"
        init["__init__.py"]
        models["models.py"]
        web_search["web_searcher/"]
    end
    
    init --> config["Agent Configuration"]
    init --> mindSearchAgent["MindSearch Agent"]
    
    models --> llmInterfaces["LLM Interfaces"]
    models --> modelImplementations["Model Implementations"]
    
    modelImplementations --> internlm["InternLM Implementation"]
    modelImplementations --> gpt["GPT Implementation"]
    
    web_search --> searchEngines["Search Engine Implementations"]
    searchEngines --> ddg["DuckDuckGoSearch"]
    searchEngines --> bing["BingSearch"]
    searchEngines --> brave["BraveSearch"]
    searchEngines --> google["GoogleSearch"]
    searchEngines --> tencent["TencentSearch"]
    
    mindSearchAgent --> llmInterfaces
    mindSearchAgent --> searchEngines
```

Sources: [README.md:110-128]()

### Language Model Integration

MindSearch supports various language models through a unified interface. The implementation details for different model types are contained in `models.py`.

```mermaid
graph TD
    subgraph "Language Model Integration"
        models["models.py"]
        models --> llmInterface["LLM Interface"]
        
        llmInterface --> internlmServer["internlm_server"]
        llmInterface --> gpt4["gpt4"]
        
        internlmServer --> internlmImpl["InternLM2.5-7b-chat"]
        gpt4 --> gpt4Impl["GPT-4 Implementation"]
    end
```

Sources: [README.md:53-56]()

### Web Search Integration

MindSearch integrates with multiple search engines to gather information. The search functionality is implemented in the `web_searcher` module.

```mermaid
graph LR
    subgraph "Web Search Integration"
        bingBrowser["BingBrowser Class"]
        
        bingBrowser --> searcherType["searcher_type"]
        bingBrowser --> topk["topk"]
        bingBrowser --> apiKey["api_key"]
        
        searcherType --> engines["Search Engines"]
        engines --> duckduckgo["DuckDuckGoSearch"]
        engines --> bing["BingSearch"]
        engines --> brave["BraveSearch"]
        engines --> google["GoogleSearch"]
        engines --> tencent["TencentSearch"]
    end
```

Sources: [README.md:110-128]()

## Frontend Implementations

MindSearch provides multiple frontend options for user interaction:

```mermaid
graph TD
    subgraph "Frontend Options"
        frontends["Frontend Interfaces"]
        
        frontends --> react["React"]
        frontends --> gradio["Gradio"]
        frontends --> streamlit["Streamlit"]
        frontends --> terminal["Terminal Interface"]
        
        react --> reactDir["frontend/React/"]
        gradio --> gradioFile["frontend/mindsearch_gradio.py"]
        streamlit --> streamlitFile["frontend/mindsearch_streamlit.py"]
        terminal --> terminalFile["mindsearch/terminal.py"]
    end
```

Sources: [README.md:67-108](), [README.md:140-144]()

### React Frontend

The React frontend provides a modern web interface for MindSearch:

```mermaid
graph TD
    subgraph "React Frontend"
        reactDir["frontend/React/"]
        
        reactDir --> src["src/"]
        reactDir --> public["public/"]
        reactDir --> config["vite.config.ts"]
        reactDir --> package["package.json"]
        
        src --> components["Components/"]
        src --> apis["API Integration"]
        src --> ui["UI Elements"]
    end
```

Sources: [README.md:71-96]()

### Other Frontends

Besides React, MindSearch also provides Gradio and Streamlit interfaces for quick deployment and testing:

```mermaid
graph LR
    subgraph "Additional Frontends"
        gradio["Gradio Interface"]
        streamlit["Streamlit Interface"]
        terminal["Terminal Interface"]
        
        gradio --> gradioFile["mindsearch_gradio.py"]
        streamlit --> streamlitFile["mindsearch_streamlit.py"]
        terminal --> terminalFile["terminal.py"]
    end
```

Sources: [README.md:98-108](), [README.md:140-144]()

## Dependencies

MindSearch relies on several key dependencies to function properly:

| Dependency | Purpose |
|------------|---------|
| `duckduckgo_search` | DuckDuckGo search integration |
| `fastapi` | Backend API framework |
| `gradio` | Web UI framework |
| `lagent` | Agent framework |
| `pydantic` | Data validation |
| `python-dotenv` | Environment variable management |
| `sse-starlette` | Server-sent events for streaming responses |
| `uvicorn` | ASGI server for FastAPI |

Sources: [requirements.txt:1-16]()

## Configuration

MindSearch uses environment variables for configuration, which can be set in a `.env` file:

```mermaid
graph TD
    subgraph "Configuration"
        envFile[".env file"]
        
        envFile --> modelConfig["Model Configuration"]
        envFile --> searchConfig["Search Engine Configuration"]
        
        modelConfig --> modelFormat["MODEL_FORMAT"]
        modelConfig --> modelEndpoint["MODEL_ENDPOINT"]
        
        searchConfig --> searchEngine["SEARCH_ENGINE"]
        searchConfig --> apiKeys["API Keys"]
        
        apiKeys --> webSearchKey["WEB_SEARCH_API_KEY"]
        apiKeys --> tencentId["TENCENT_SEARCH_SECRET_ID"]
        apiKeys --> tencentKey["TENCENT_SEARCH_SECRET_KEY"]
    end
```

Sources: [README.md:35-42](), [README.md:57-64]()

## Communication Flow

The following diagram illustrates how data flows through the MindSearch system:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend Interface"
    participant Backend as "FastAPI Backend (app.py)"
    participant Agent as "MindSearchAgent"
    participant LLM as "Language Model"
    participant Search as "Web Search"
    
    User->>Frontend: Submit query
    Frontend->>Backend: POST /solve
    Backend->>Agent: Process query
    
    loop Question Processing
        Agent->>LLM: Generate sub-questions
        Agent->>Search: Search for information
        Search-->>Agent: Return search results
        Agent->>LLM: Process search results
    end
    
    Agent->>LLM: Generate final answer
    LLM-->>Agent: Final response
    Agent-->>Backend: Return response with references
    Backend-->>Frontend: Stream response (SSE)
    Frontend-->>User: Display response and search graph
```

Sources: [README.md:45-64]()

## Code Organization and Naming Conventions

The codebase follows these organizational patterns:

1. Module names use snake_case (e.g., `web_searcher`, `mindsearch_gradio.py`)
2. Class names use PascalCase (e.g., `BingBrowser`)
3. Function and variable names use snake_case
4. Configuration parameters are defined in environment variables
5. Frontend and backend code are clearly separated

This structure makes it easier to navigate the codebase and understand the relationships between different components.

---

# Page: Adding New Features

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindsearch/agent/__init__.py](mindsearch/agent/__init__.py)
- [mindsearch/agent/mindsearch_agent.py](mindsearch/agent/mindsearch_agent.py)
- [mindsearch/agent/mindsearch_prompt.py](mindsearch/agent/mindsearch_prompt.py)
- [mindsearch/agent/models.py](mindsearch/agent/models.py)

</details>



This document provides a comprehensive guide for developers who want to extend MindSearch with new capabilities. MindSearch is designed with modularity in mind, making it straightforward to add new language models, search engines, enhance agent capabilities, or support additional languages. This guide focuses specifically on implementation details for extending the system; for information about the overall architecture, see [Architecture](#1.1).

## Extension Points Overview

MindSearch offers several key extension points that allow developers to enhance its functionality without modifying the core codebase.

```mermaid
graph TB
    subgraph "MindSearch Extension Points"
        LLMs["Language Models"]
        SearchEngines["Search Engines"]
        AgentCapabilities["Agent Capabilities"]
        Languages["Language Support"]
        Frontends["Frontend Interfaces"]
    end

    LLMs --> |"Add models in models.py"| ModelTypes["New Model Types"]
    SearchEngines --> |"Extend WebBrowser class"| NewSearchers["New Search Engines"]
    AgentCapabilities --> |"Extend MindSearchAgent"| NewAgentFeatures["Enhanced Agent Features"]
    Languages --> |"Add templates in mindsearch_prompt.py"| NewLanguages["Additional Languages"]
    Frontends --> |"Implement new UI"| NewUIs["Custom User Interfaces"]
```

Sources: [mindsearch/agent/models.py](), [mindsearch/agent/mindsearch_agent.py](), [mindsearch/agent/__init__.py]()

## Adding New Language Models

MindSearch supports multiple language model formats through a modular design. To add a new language model, you need to define its configuration in `models.py`.

### Integration Process

1. Determine the language model's API interface type
2. Create a configuration dictionary in `models.py`
3. Ensure the model can be used with both synchronous and asynchronous agents

```mermaid
flowchart LR
    subgraph "Language Model Integration"
        A["Identify Model Type"] --> B["Create Config in models.py"]
        B --> C["Test with init_agent()"]
    end

    subgraph "Configuration Types"
        D["Local Model"]
        E["API-based Model"]
        F["Client-Server Model"]
    end

    A --> D
    A --> E
    A --> F
```

Sources: [mindsearch/agent/models.py:1-96]()

### Implementation Example

To add a new language model, add a configuration dictionary to `mindsearch/agent/models.py`:

For an API-based model (similar to GPT-4):

```python
new_model = dict(
    type=GPTAPI,  # or another API interface type
    model_type="model_identifier",
    key=os.environ.get("MODEL_API_KEY", "YOUR API KEY"),
    api_base="https://api.example.com/v1/chat/completions",
    meta_template=[
        dict(role="system", api_role="system"),
        dict(role="user", api_role="user"),
        dict(role="assistant", api_role="assistant"),
        dict(role="environment", api_role="system"),
    ],
    top_p=0.8,
    top_k=1,
    temperature=0,
    max_new_tokens=4096,
    repetition_penalty=1.02,
    stop_words=["<|im_end|>"],
)
```

For local models, you would use `HFTransformerCasualLM`, `LMDeployServer`, or another appropriate class.

After adding the configuration, you can use it when initializing the agent:

```python
agent = init_agent(model_format="new_model")
```

Sources: [mindsearch/agent/models.py:50-95](), [mindsearch/agent/__init__.py:26-44]()

## Adding New Search Engines

MindSearch supports multiple search engines for retrieving information. Adding a new search engine involves extending the WebBrowser class used in the agent initialization.

### Integration Process

1. Determine if the search engine requires an API key
2. Configure the search engine in the `init_agent()` function in `__init__.py`
3. Ensure the search engine works with both synchronous and asynchronous agents

```mermaid
flowchart TB
    subgraph "Search Engine Integration Flow"
        A["Identify Search Engine API"] --> B["Configure in init_agent()"]
        B --> C["Test with Both Agent Types"]
    end

    subgraph "Search Engine Types"
        D["API Key Required"]
        E["Open Access"]
    end

    A --> D
    A --> E

    subgraph "Agent Configuration"
        F["Synchronous Agent"]
        G["Asynchronous Agent"]
    end

    C --> F
    C --> G
```

Sources: [mindsearch/agent/__init__.py:46-58]()

### Implementation Example

To add a new search engine, modify the plugins configuration in `init_agent()` function in `mindsearch/agent/__init__.py`:

```python
plugins = [(dict(
    type=AsyncWebBrowser if use_async else WebBrowser,
    searcher_type="NewSearchEngine",  # Name of your new search engine
    topk=6,
    api_key=os.getenv("NEW_SEARCH_ENGINE_API_KEY"),
) if search_engine == "NewSearchEngine" else ...)]
```

This requires that the WebBrowser class in the `lagent` library supports your new search engine. If it doesn't, you may need to extend the WebBrowser class to add support for your search engine.

Sources: [mindsearch/agent/__init__.py:46-58]()

## Extending Agent Capabilities

The core agent capabilities are defined in `mindsearch_agent.py`. To extend the agent's functionality, you can modify or subclass the `MindSearchAgent` or `AsyncMindSearchAgent` classes.

### Modification Process

1. Identify the capability you want to add
2. Determine whether to modify existing agent classes or create subclasses
3. Update the agent initialization in `__init__.py` if necessary

```mermaid
classDiagram
    class StreamingAgentForInternLM {
        +forward(message, session_id)
    }
    
    class MindSearchAgent {
        -summary_prompt: str
        -action: ExecutionAction
        +__init__(searcher_cfg, summary_prompt, finish_condition, max_turn)
        +forward(message, session_id)
    }
    
    class AsyncStreamingAgentForInternLM {
        +forward(message, session_id)
    }
    
    class AsyncMindSearchAgent {
        -summary_prompt: str
        -action: ExecutionAction
        +__init__(searcher_cfg, summary_prompt, finish_condition, max_turn)
        +forward(message, session_id)
    }
    
    StreamingAgentForInternLM <|-- MindSearchAgent
    AsyncStreamingAgentForInternLM <|-- AsyncMindSearchAgent
    
    class CustomMindSearchAgent {
        +additional_methods()
    }
    
    MindSearchAgent <|-- CustomMindSearchAgent
```

Sources: [mindsearch/agent/mindsearch_agent.py:55-210]()

### Implementation Example

To add a new capability, such as summarizing search results differently, you could subclass the MindSearchAgent:

```python
class EnhancedMindSearchAgent(MindSearchAgent):
    def __init__(self, enhanced_summary_prompt, **kwargs):
        super().__init__(**kwargs)
        self.enhanced_summary_prompt = enhanced_summary_prompt
        
    def forward(self, message, session_id=0, **kwargs):
        # Override the forward method to add new capabilities
        # You can call the parent method and then modify its output
        # or implement a completely new logic
```

Then modify the `init_agent()` function in `__init__.py` to use your custom agent class when needed.

Sources: [mindsearch/agent/mindsearch_agent.py:55-132](), [mindsearch/agent/__init__.py:59-81]()

## Supporting New Languages

MindSearch supports multiple languages through prompt templates defined in `mindsearch_prompt.py`. To add support for a new language, you need to add new prompt templates.

### Integration Process

1. Create language-specific prompts in `mindsearch_prompt.py`
2. Update the `init_agent()` function to support the new language

```mermaid
graph TB
    subgraph "Language Support Process"
        A["Create Language Prompt Templates"] --> B["Update init_agent() Function"]
        B --> C["Test with Various Queries"]
    end
    
    subgraph "Required Prompt Templates"
        D["System Prompt"]
        E["Input Template"]
        F["Context Template"]
        G["Graph Prompt"]
        H["Final Response Prompt"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
```

Sources: [mindsearch/agent/mindsearch_prompt.py:1-327](), [mindsearch/agent/__init__.py:28-81]()

### Implementation Example

To add support for a new language (e.g., French), add the following to `mindsearch_prompt.py`:

```python
searcher_system_prompt_fr = """## Profil de personnage
Vous êtes un assistant intelligent qui peut utiliser des outils de recherche sur le Web...
"""

searcher_input_template_fr = """## Problème final
{topic}
## Problème actuel
{question}
"""

searcher_context_template_fr = """## Problème historique
{question}
Réponse : {answer}
"""

GRAPH_PROMPT_FR = """## Profil de personnage
Vous êtes un programmeur capable de programmer en Python...
"""

FINAL_RESPONSE_FR = """Sur la base des paires Q&R fournies, rédigez une réponse finale détaillée et complète...
"""
```

Then update the `init_agent()` function in `__init__.py` to support the new language:

```python
def init_agent(lang="cn", ...):
    # ...
    output_format=InterpreterParser(
        template=GRAPH_PROMPT_CN if lang == "cn" else GRAPH_PROMPT_EN if lang == "en" else GRAPH_PROMPT_FR),
    # ...
    output_format=PluginParser(
        template=searcher_system_prompt_cn if lang == "cn" 
                else searcher_system_prompt_en if lang == "en"
                else searcher_system_prompt_fr,
        # ...
    ),
    user_input_template=(searcher_input_template_cn if lang == "cn"
                        else searcher_input_template_en if lang == "en"
                        else searcher_input_template_fr),
    # ...
    summary_prompt=FINAL_RESPONSE_CN if lang == "cn" 
                  else FINAL_RESPONSE_EN if lang == "en"
                  else FINAL_RESPONSE_FR,
    # ...
```

Sources: [mindsearch/agent/mindsearch_prompt.py:3-94](), [mindsearch/agent/mindsearch_prompt.py:183-275](), [mindsearch/agent/__init__.py:59-80]()

## Best Practices for Adding Features

When extending MindSearch with new features, follow these best practices to ensure compatibility with the existing system:

### 1. Backwards Compatibility

Maintain backward compatibility when adding new features. Use default parameters or optional configurations that allow the system to work with or without the new feature.

### 2. Testing

Test your extensions thoroughly with different queries, languages, and configurations. Ensure they work with both synchronous and asynchronous modes.

```mermaid
flowchart TD
    subgraph "Testing Process"
        A["Implement Feature"] --> B["Unit Test"]
        B --> C["Integration Test"]
        C --> D["End-to-End Test"]
        D --> E["Performance Evaluation"]
    end
    
    subgraph "Test Types"
        F["Test with Different Models"]
        G["Test with Different Search Engines"]
        H["Test in Both Sync/Async Modes"]
        I["Test with Various Languages"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

### 3. Configuration Management

Use environment variables or configuration files for API keys and other sensitive information. Follow the pattern established in `models.py` for configuring new models.

### 4. Documentation

Document your extensions thoroughly, including:
- Purpose and functionality
- Configuration parameters
- Examples of use
- Any limitations or requirements

### 5. Code Style

Follow the existing code style and patterns in the MindSearch codebase. Use meaningful variable names and add comments for complex logic.

Sources: [mindsearch/agent/models.py:12-95](), [mindsearch/agent/__init__.py:28-82]()

## Advanced Extensions

For more advanced extensions, such as creating entirely new agent architectures or integrating with external systems, consider the following:

### Custom Web Search Graph

The Web Search Graph is a core component of MindSearch. To modify its behavior:

1. Extend or modify the `WebSearchGraph` class
2. Update the `ExecutionAction` class to use your custom graph
3. Update the `MindSearchAgent` to incorporate your changes

### References Management

If you need to modify how references are extracted and formatted:

1. Modify the `_update_ref` or `_generate_references_from_graph` functions in `mindsearch_agent.py`
2. Ensure your changes work with the existing reference format used in templates

```mermaid
sequenceDiagram
    participant Agent as MindSearchAgent
    participant Graph as WebSearchGraph
    participant Action as ExecutionAction
    participant Refs as Reference Management
    participant LLM as Language Model
    
    Agent->>Graph: add_node(node_name, content)
    Graph->>LLM: Generate search query
    LLM-->>Graph: Return query
    Graph->>Action: Execute search
    Action-->>Graph: Return search results
    Graph->>Agent: Return results
    Agent->>Refs: _generate_references_from_graph()
    Refs-->>Agent: Return formatted references
    Agent->>LLM: Generate final answer with references
    LLM-->>Agent: Return final answer
```

Sources: [mindsearch/agent/mindsearch_agent.py:14-52](), [mindsearch/agent/mindsearch_agent.py:95-130]()

## Conclusion

MindSearch provides a flexible framework that can be extended in various ways to support new capabilities. By following the patterns established in the codebase and adhering to best practices, you can add new features while maintaining compatibility with the existing system.

When adding new features, consider contributing them back to the main repository so that others can benefit from your work. For information about the project structure and overall organization, see [Project Structure](#8.1).