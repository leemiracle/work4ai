<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 8 Development Guide · fetched 2026-11-19 -->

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

