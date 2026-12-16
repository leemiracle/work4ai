<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/local-deep-researcher · page 2 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/graph.py](src/ollama_deep_researcher/graph.py)

</details>



This document describes the overall system architecture of the Local Deep Researcher, focusing on the LangGraph-orchestrated research workflow, component interactions, and integration patterns. For specific implementation details of the research workflow, see [Research Workflow](#2.1). For state management specifics, see [State Management](#2.2). For component configuration and integration details, see [Core Components](#3).

The Local Deep Researcher implements an iterative web research system built on LangGraph's state machine framework. The architecture coordinates between local LLM providers, multiple search APIs, and a configurable workflow engine to produce comprehensive research summaries with proper citations.

## LangGraph State Machine Architecture

The core system is implemented as a LangGraph `StateGraph` that orchestrates the research workflow through a series of connected nodes. Each node represents a distinct phase in the iterative research process, coordinating query generation, web searching, source summarization, and reflection.

For a detailed breakdown of the iterative research loop, query generation, and reflection mechanics, see [Research Workflow](#2.1).

### Research Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> "generate_query"
    "generate_query" --> "web_research"
    "web_research" --> "summarize_sources"
    "summarize_sources" --> "reflect_on_summary"
    "reflect_on_summary" --> "web_research": "research_loop_count <= max_web_research_loops"
    "reflect_on_summary" --> "finalize_summary": "research_loop_count > max_web_research_loops"
    "finalize_summary" --> [*]
```
Sources: [src/ollama_deep_researcher/graph.py:17-154]()

### State Management Schema

The system tracks research progress and accumulated data using typed state definitions. The state container maintains the research topic, generated queries, gathered sources, running summaries, and loop counters as data flows through the graph nodes.

For a comprehensive explanation of `SummaryState`, input/output schemas, and state transitions, see [State Management](#2.2).

```mermaid
classDiagram
    class SummaryState {
        +str research_topic
        +str search_query
        +str running_summary
        +list~str~ sources_gathered
        +list~str~ web_research_results
        +int research_loop_count
    }
    
    class SummaryStateInput {
        +str research_topic
    }
    
    class SummaryStateOutput {
        +str running_summary
        +list~str~ sources_gathered
    }
    
    SummaryState --> SummaryStateInput : "input_schema"
    SummaryState --> SummaryStateOutput : "output_schema"
```
Sources: [src/ollama_deep_researcher/state.py:1-20]()

## Component Integration Architecture

The system integrates multiple external services through a configuration-driven abstraction layer that allows runtime selection of LLM providers and search APIs.

### LLM Provider Integration

```mermaid
graph TD
    Configuration["Configuration"] --> get_llm["get_llm()"]
    get_llm --> llm_provider_check{"llm_provider == 'lmstudio'?"}
    
    llm_provider_check -->|Yes| lmstudio_branch["ChatLMStudio"]
    llm_provider_check -->|No| ollama_branch["ChatOllama"]
    
    lmstudio_branch --> tool_calling_check1{"use_tool_calling?"}
    ollama_branch --> tool_calling_check2{"use_tool_calling?"}
    
    tool_calling_check1 -->|Yes| ChatLMStudio_tool["ChatLMStudio(temperature=0)"]
    tool_calling_check1 -->|No| ChatLMStudio_json["ChatLMStudio(format='json')"]
    
    tool_calling_check2 -->|Yes| ChatOllama_tool["ChatOllama(temperature=0)"]
    tool_calling_check2 -->|No| ChatOllama_json["ChatOllama(format='json')"]
```
Sources: [src/ollama_deep_researcher/graph.py:41-55](), [src/ollama_deep_researcher/lmstudio.py:1-50]()

### Search API Integration

```mermaid
graph TD
    web_research["web_research()"] --> get_config_value["get_config_value(search_api)"]
    get_config_value --> search_api_router{"search_api value"}
    
    search_api_router -->|"tavily"| tavily_search["tavily_search()"]
    search_api_router -->|"perplexity"| perplexity_search["perplexity_search()"]
    search_api_router -->|"duckduckgo"| duckduckgo_search["duckduckgo_search()"]
    search_api_router -->|"searxng"| searxng_search["searxng_search()"]
    
    tavily_search --> deduplicate_and_format_sources["deduplicate_and_format_sources()"]
    perplexity_search --> deduplicate_and_format_sources
    duckduckgo_search --> deduplicate_and_format_sources
    searxng_search --> deduplicate_and_format_sources
    
    deduplicate_and_format_sources --> format_sources["format_sources()"]
```
Sources: [src/ollama_deep_researcher/graph.py:76-112](), [src/ollama_deep_researcher/utils.py:1-100]()

## Configuration Integration Architecture

The system implements a three-tier configuration hierarchy that allows flexible deployment while maintaining reasonable defaults across environment variables, LangGraph Studio configs, and programmatic settings.

### Configuration Resolution Flow

```mermaid
graph TD
    Configuration_from_runnable_config["Configuration.from_runnable_config(config)"] --> env_vars["Environment Variables"]
    Configuration_from_runnable_config --> langgraph_ui["LangGraph UI Configuration"]
    Configuration_from_runnable_config --> defaults["Configuration Class Defaults"]
    
    env_vars -->|"Highest Priority"| final_config["Final Configuration"]
    langgraph_ui -->|"Medium Priority"| final_config
    defaults -->|"Lowest Priority"| final_config
    
    final_config --> llm_provider["llm_provider"]
    final_config --> search_api["search_api"]
    final_config --> max_web_research_loops["max_web_research_loops"]
    final_config --> use_tool_calling["use_tool_calling"]
```
Sources: [src/ollama_deep_researcher/configuration.py:1-60]()

## System Boundaries and External Dependencies

The Local Deep Researcher maintains clear boundaries between internal orchestration logic and external service dependencies, interacting with local LLMs and external search backends.

### External Service Integration

```mermaid
graph LR
    subgraph "Local Deep Researcher"
        StateGraph["StateGraph"]
        Configuration["Configuration"]
        Utils["Search Utils"]
    end
    
    subgraph "LLM Providers"
        Ollama["Ollama Service<br/>localhost:11434"]
        LMStudio["LMStudio Service<br/>localhost:1234"]
    end
    
    subgraph "Search APIs"
        DuckDuckGo["DuckDuckGo"]
        Tavily["Tavily API"]
        Perplexity["Perplexity API"]
        SearXNG["SearXNG"]
    end
    
    subgraph "LangGraph Framework"
        LangGraphStudio["LangGraph Studio<br/>Port 2024"]
        LangSmith["LangSmith Tracing"]
    end
    
    Configuration --> Ollama
    Configuration --> LMStudio
    Utils --> DuckDuckGo
    Utils --> Tavily
    Utils --> Perplexity
    Utils --> SearXNG
    StateGraph --> LangGraphStudio
    StateGraph --> LangSmith
```
Sources: [src/ollama_deep_researcher/graph.py:1-154](), [src/ollama_deep_researcher/utils.py:1-100](), [src/ollama_deep_researcher/configuration.py:1-60]()

---

