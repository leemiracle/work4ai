# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [langgraph.json](langgraph.json)

</details>



## Purpose and Scope

Local Deep Researcher is a LangGraph-orchestrated web research assistant that uses local LLMs to conduct iterative, autonomous research on user-provided topics [README.md:1-3](). The system integrates with local LLM providers (Ollama, LMStudio) and multiple search APIs to generate comprehensive research summaries with citations [README.md:1-3]().

This document provides a high-level technical overview of the system architecture, core components, and capabilities. For detailed project structure, dependencies, and development setup, see [Project Structure](#1.1).

Sources: [README.md:1-3](), [langgraph.json:1-11]()

## System Architecture

The Local Deep Researcher implements a state machine-driven research workflow using LangGraph to orchestrate interactions between LLM providers, search APIs, and content processing components [README.md:1-3]().

### Core Architecture Components

```mermaid
graph TB
    subgraph "Entry Points"
        langgraph_dev["langgraph dev command"]
        langgraph_studio["LangGraph Studio UI"]
    end
    
    subgraph "Core Orchestration"
        graph_py["src/ollama_deep_researcher/graph.py"]
        state_py["src/ollama_deep_researcher/state.py"]
        configuration_py["src/ollama_deep_researcher/configuration.py"]
    end
    
    subgraph "LLM Integration Layer"
        ollama_integration["Ollama Integration"]
        lmstudio_wrapper["LMStudio Wrapper"]
    end
    
    subgraph "Search Integration Layer" 
        utils_py["src/ollama_deep_researcher/utils.py"]
        duckduckgo["DuckDuckGo"]
        tavily["Tavily API"]
        perplexity["Perplexity API"]
        searxng["SearXNG"]
    end
    
    langgraph_dev --> graph_py
    langgraph_studio --> graph_py
    graph_py --> state_py
    graph_py --> configuration_py
    
    configuration_py --> ollama_integration
    configuration_py --> lmstudio_wrapper
    
    graph_py --> utils_py
    utils_py --> duckduckgo
    utils_py --> tavily
    utils_py --> perplexity
    utils_py --> searxng
```

Sources: [README.md:1-158](), [langgraph.json:1-11]()

### Research Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> generate_query
    
    state generate_query {
        [*] --> prompts_generate_query_template
        prompts_generate_query_template --> LLM_invoke
        LLM_invoke --> SummaryState_search_query
        SummaryState_search_query --> [*]
    }
    
    generate_query --> search_web
    
    state search_web {
        [*] --> utils_search_web_function
        utils_search_web_function --> search_api_call
        search_api_call --> content_processing
        content_processing --> SummaryState_sources_gathered
        SummaryState_sources_gathered --> [*]
    }
    
    search_web --> summarize_findings
    
    state summarize_findings {
        [*] --> prompts_summarize_template
        prompts_summarize_template --> LLM_invoke
        LLM_invoke --> SummaryState_running_summary
        SummaryState_running_summary --> [*]
    }
    
    summarize_findings --> reflect_on_summary
    
    state reflect_on_summary {
        [*] --> prompts_reflect_template
        prompts_reflect_template --> LLM_invoke
        LLM_invoke --> loop_decision
        loop_decision --> SummaryState_research_loop_count
        SummaryState_research_loop_count --> [*]
    }
    
    reflect_on_summary --> conditional_continue
    conditional_continue --> generate_query : "Continue Research"
    conditional_continue --> finalize_summary : "Complete Research"
    
    finalize_summary --> [*]
```

Sources: [README.md:1-3](), [langgraph.json:1-11]()

## Core Workflow Process

The system implements an iterative research methodology, using a configurable loop to progressively build comprehensive research summaries [README.md:1-3]().

### Research Loop Components

| Component | Code Location | Purpose |
|-----------|---------------|---------|
| Query Generation | `prompts.py` templates | Convert research topic into targeted search queries |
| Web Search | `utils.py` | Execute searches across configured APIs |
| Content Summarization | `prompts.py` templates | Extract relevant information from search results |
| Gap Analysis | `prompts.py` reflection templates | Identify knowledge gaps for follow-up research |
| State Management | `state.py` | Track progress and accumulate findings |

Sources: [README.md:1-3](), [langgraph.json:1-11]()

## 1.1 Project Structure

For detailed information on the project's Python package structure, dependencies, and development setup including `uv` package management, see the child page [Project Structure](#1.1).

Sources: [README.md:77-118](), [langgraph.json:1-11]()

## Key Capabilities

### Multi-Provider LLM Support

The system supports both Ollama and LMStudio local LLM providers [README.md:1-3](), allowing users to select and configure models via environment variables or LangGraph Studio [README.md:38-64]().

### Search API Abstraction

Unified search interface supporting multiple providers including DuckDuckGo, Tavily, Perplexity, and SearXNG [README.md:66-75]().

Sources: [README.md:30-75](), [langgraph.json:1-11]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/ollama_deep_researcher/__init__.py](src/ollama_deep_researcher/__init__.py)

</details>



This page documents the Python package structure, dependency management, and development setup for the Local Deep Researcher project. For information about the overall system architecture and component interactions, see [System Architecture](#2). For deployment configuration details, see [Configuration](#4).

## Package Organization

The Local Deep Researcher is structured as a standard Python package using modern packaging practices with `pyproject.toml` configuration and `uv` for dependency management.

### Directory Structure

```mermaid
graph TB
    subgraph "Project Root"
        PYPROJECT["pyproject.toml"]
        README["README.md"]
    end
    
    subgraph "Source Package"
        SRC["src/"]
        PACKAGE["src/ollama_deep_researcher/"]
        INIT["src/ollama_deep_researcher/__init__.py"]
        GRAPH["src/ollama_deep_researcher/graph.py"]
        STATE["src/ollama_deep_researcher/state.py"]
        CONFIG["src/ollama_deep_researcher/configuration.py"]
        PROMPTS["src/ollama_deep_researcher/prompts.py"]
        UTILS["src/ollama_deep_researcher/utils.py"]
    end
    
    PYPROJECT --> SRC
    SRC --> PACKAGE
    PACKAGE --> INIT
    PACKAGE --> GRAPH
    PACKAGE --> STATE
    PACKAGE --> CONFIG
    PACKAGE --> PROMPTS
    PACKAGE --> UTILS
```

**Package Configuration**
The project uses `setuptools` as the build backend with the package located at `src/ollama_deep_researcher`. The package name is `ollama-deep-researcher` while the Python module is `ollama_deep_researcher`.

Sources: [pyproject.toml:32-39]()

## Dependencies Overview

The project has a focused set of dependencies organized around LangGraph orchestration, LLM integrations, and web search capabilities as defined in `pyproject.toml`.

### Core Dependency Categories

| Category | Purpose | Key Packages |
|----------|---------|--------------|
| **Orchestration** | Workflow management and state handling | `langgraph>=0.2.55` |
| **LLM Integration** | Local and cloud LLM providers | `langchain-ollama>=0.2.1`, `langchain-openai>=0.3.9`, `openai>=1.12.0` |
| **Search APIs** | Web search capabilities | `tavily-python>=0.5.0`, `duckduckgo-search>=7.3.0` |
| **Community Tools** | Extended LangChain functionality | `langchain-community>=0.3.9` |
| **HTTP Client** | Web requests and content processing | `httpx>=0.28.1`, `markdownify>=0.11.0` |
| **Configuration** | Environment management | `python-dotenv==1.2.2` |

### Dependency Resolution Architecture

```mermaid
graph LR
    subgraph "Package Manager"
        PYPROJECT_DEPS["pyproject.toml dependencies[]"]
    end
    
    subgraph "Core Framework Dependencies"
        LANGGRAPH["langgraph>=0.2.55"]
        LANGCHAIN_COMMUNITY["langchain-community>=0.3.9"]
    end
    
    subgraph "LLM Provider Dependencies"
        LANGCHAIN_OLLAMA["langchain-ollama>=0.2.1"]
        LANGCHAIN_OPENAI["langchain-openai>=0.3.9"]
        OPENAI["openai>=1.12.0"]
    end
    
    subgraph "Search Provider Dependencies"
        TAVILY["tavily-python>=0.5.0"]
        DUCKDUCKGO["duckduckgo-search>=7.3.0"]
    end
    
    subgraph "Utility Dependencies"
        HTTPX["httpx>=0.28.1"]
        MARKDOWNIFY["markdownify>=0.11.0"]
        DOTENV["python-dotenv==1.2.2"]
    end
    
    PYPROJECT_DEPS --> LANGGRAPH
    PYPROJECT_DEPS --> LANGCHAIN_COMMUNITY
    PYPROJECT_DEPS --> LANGCHAIN_OLLAMA
    PYPROJECT_DEPS --> LANGCHAIN_OPENAI
    PYPROJECT_DEPS --> OPENAI
    PYPROJECT_DEPS --> TAVILY
    PYPROJECT_DEPS --> DUCKDUCKGO
    PYPROJECT_DEPS --> HTTPX
    PYPROJECT_DEPS --> MARKDOWNIFY
    PYPROJECT_DEPS --> DOTENV
```

Sources: [pyproject.toml:11-23]()

## Development Environment Setup

The project uses `uv` as the primary package manager for fast dependency resolution and environment management.

### Development Dependencies

Development tools are specified in the optional dependencies section of `pyproject.toml`:

```toml
[project.optional-dependencies]
dev = ["mypy>=1.11.1", "ruff>=0.6.1"]
```

### Code Quality Configuration

The project includes comprehensive linting and formatting configuration through `ruff` defined in `pyproject.toml`:

- **Selected Rules**: `E` (pycodestyle), `F` (pyflakes), `I` (isort), `D` (pydocstyle), `T201`, `UP`
- **Documentation Style**: Google convention docstrings
- **Import Sorting**: Automatic import organization
- **Type Checking**: MyPy integration for static analysis

Sources: [pyproject.toml:25-27](), [pyproject.toml:41-63]()

## Build System Configuration

### Package Metadata

```mermaid
graph TB
    subgraph "Project Metadata"
        NAME["name = 'ollama-deep-researcher'"]
        VERSION["version = '0.0.1'"]
        DESCRIPTION["description = 'Fully local web research...'"]
        AUTHOR["authors = [{name = 'Lance Martin'}]"]
        LICENSE["license = {text = 'MIT'}"]
        PYTHON_REQ["requires-python = '>=3.9'"]
    end
    
    subgraph "Build Configuration"
        BUILD_SYSTEM["build-system requires = ['setuptools>=73.0.0', 'wheel']"]
        SETUPTOOLS_CONFIG["tool.setuptools packages = ['ollama_deep_researcher']"]
        PACKAGE_DIR["tool.setuptools.package-dir"]
        PACKAGE_DATA["tool.setuptools.package-data py.typed"]
    end
    
    NAME --> BUILD_SYSTEM
    VERSION --> BUILD_SYSTEM
    DESCRIPTION --> BUILD_SYSTEM
    AUTHOR --> BUILD_SYSTEM
    LICENSE --> BUILD_SYSTEM
    PYTHON_REQ --> BUILD_SYSTEM
    
    BUILD_SYSTEM --> SETUPTOOLS_CONFIG
    SETUPTOOLS_CONFIG --> PACKAGE_DIR
    SETUPTOOLS_CONFIG --> PACKAGE_DATA
```

The build system uses `setuptools>=73.0.0` with `wheel` for distribution. The package includes type hints (`py.typed` marker file) for static analysis support.

### Python Version Compatibility

The project requires Python 3.9 or higher, ensuring compatibility with modern Python features while maintaining reasonable backward compatibility.

Sources: [pyproject.toml:1-10](), [pyproject.toml:28-39]()

---

# Page: System Architecture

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

# Page: Research Workflow

# Research Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/graph.py](src/ollama_deep_researcher/graph.py)

</details>



This document details the iterative research workflow implemented by the Local Deep Researcher system. The workflow orchestrates web search, summarization, and reflection using a LangGraph `StateGraph` to progressively build comprehensive research summaries on any given topic (`[src/ollama_deep_researcher/graph.py:1-298]()`).

For information about the underlying state management data structures, see [State Management](#2.2). For details about LLM and search API integrations used within this workflow, see [LLM Integration](#3.1) and [Search API Integration](#3.2).

## Workflow Overview

The research workflow implements an iterative research process using a `StateGraph` from LangGraph (`[src/ollama_deep_researcher/graph.py:8]()`). The system starts with a user-provided research topic and progressively builds a comprehensive summary through cycles of query generation, web research, summarization, and reflection.

### Core Workflow Graph

```mermaid
graph TD
    START["START"]
    generate_query["generate_query()"]
    web_research["web_research()"]
    summarize_sources["summarize_sources()"]
    reflect_on_summary["reflect_on_summary()"]
    route_research{"route_research()"}
    finalize_summary["finalize_summary()"]
    END["END"]
    
    START --> generate_query
    generate_query --> web_research
    web_research --> summarize_sources
    summarize_sources --> reflect_on_summary
    reflect_on_summary --> route_research
    route_research -->|"research_loop_count <= max_web_research_loops"| web_research
    route_research -->|"research_loop_count > max_web_research_loops"| finalize_summary
    finalize_summary --> END
    
    subgraph "SummaryState Fields Updated by Nodes"
        research_topic["SummaryState.research_topic (input)"]
        search_query["SummaryState.search_query (generate_query, reflect_on_summary)"]
        running_summary["SummaryState.running_summary (summarize_sources, finalize_summary)"]
        sources_gathered["SummaryState.sources_gathered (web_research)"]
        research_loop_count["SummaryState.research_loop_count (web_research)"]
        web_research_results["SummaryState.web_research_results (web_research)"]
    end
```

**Node Function Mapping**

| Node Name | Function | Primary State Updates |
|-----------|----------|----------------------|
| `generate_query` | `generate_query()` | `search_query` |
| `web_research` | `web_research()` | `sources_gathered`, `research_loop_count`, `web_research_results` |
| `summarize_sources` | `summarize_sources()` | `running_summary` |
| `reflect_on_summary` | `reflect_on_summary()` | `search_query` |
| `finalize_summary` | `finalize_summary()` | `running_summary` (final format) |

Sources: [src/ollama_deep_researcher/graph.py:1-298]()

---

## Node Implementation Details

### Query Generation Node

The `generate_query` function transforms the research topic into an optimized web search query using structured output or JSON mode from the LLM (`[src/ollama_deep_researcher/graph.py:17-74]()`).

**Query Generation Architecture (Code Entity Space Bridge)**

```mermaid
graph TD
    input_state["SummaryState.research_topic"]
    format_prompt["query_writer_instructions.format()"]
    check_provider{"configurable.llm_provider"}
    lmstudio_provider["ChatLMStudio (format='json')"]
    ollama_provider["ChatOllama (format='json')"]
    invoke_llm["llm_json_mode.invoke()"]
    parse_json["json.loads(content)"]
    extract_query["query['query']"]
    fallback_query["Fallback: strip_thinking_tokens(content)"]
    output_state["SummaryState.search_query"]
    
    input_state --> format_prompt
    format_prompt --> check_provider
    check_provider -->|"lmstudio"| lmstudio_provider
    check_provider -->|"ollama / default"| ollama_provider
    lmstudio_provider --> invoke_llm
    ollama_provider --> invoke_llm
    invoke_llm --> parse_json
    parse_json -->|"Success"| extract_query
    parse_json -->|"JSONDecodeError / KeyError"| fallback_query
    extract_query --> output_state
    fallback_query --> output_state
```

The function instantiates either `ChatLMStudio` or `ChatOllama` with `temperature=0` and `format="json"` based on the active `Configuration` (`[src/ollama_deep_researcher/graph.py:39-55]()`). It parses the resulting JSON payload to extract the search query (`[src/ollama_deep_researcher/graph.py:66-73]()`).

Sources: [src/ollama_deep_researcher/graph.py:17-74](), [src/ollama_deep_researcher/prompts.py:1-42]()

### Web Research Node

The `web_research` function executes web searches using the configured search API and processes the results for summarization (`[src/ollama_deep_researcher/graph.py:76-112]()`).

| Search API | Function | Max Results | Full Page Support |
|-----------|----------|-------------|------------------|
| `tavily` | `tavily_search()` | 1 | Yes |
| `perplexity` | `perplexity_search()` | Varies | Yes |
| `duckduckgo` | `duckduckgo_search()` | 3 | Yes |
| `searxng` | `searxng_search()` | 3 | Yes |

The node updates three state fields (`[src/ollama_deep_researcher/graph.py:112]()`):
- `sources_gathered`: Formatted source citations using `format_sources()`
- `research_loop_count`: Incremented counter for tracking iterations (`state.research_loop_count + 1`)
- `web_research_results`: Deduplicated and formatted search content using `deduplicate_and_format_sources()`

Sources: [src/ollama_deep_researcher/graph.py:76-112](), [src/ollama_deep_researcher/utils.py:1-110]()

### Summarization Node

The `summarize_sources` function integrates new research results with the existing summary using LLM-based summarization (`[src/ollama_deep_researcher/graph.py:114-157]()`). It uses regular text generation mode since it produces prose content.

**Summarization Process**

```mermaid
graph TD
    existing_summary["SummaryState.running_summary"]
    new_research["SummaryState.web_research_results[-1]"]
    check_existing{"existing_summary exists?"}
    update_template["Build update prompt with existing + new context"]
    create_template["Build create prompt with new context only"]
    select_llm{"configurable.llm_provider"}
    lmstudio_llm["ChatLMStudio(temperature=0)"]
    ollama_llm["ChatOllama(temperature=0)"]
    invoke_llm["llm.invoke([SystemMessage, HumanMessage])"]
    output_summary["SummaryState.running_summary"]
    
    existing_summary --> check_existing
    new_research --> check_existing
    check_existing -->|"True"| update_template
    check_existing -->|"False"| create_template
    update_template --> select_llm
    create_template --> select_llm
    select_llm -->|"lmstudio"| lmstudio_llm
    select_llm -->|"ollama"| ollama_llm
    lmstudio_llm --> invoke_llm
    ollama_llm --> invoke_llm
    invoke_llm --> output_summary
```

**Message Template Construction**

The function builds different human message content based on context (`[src/ollama_deep_researcher/graph.py:136-146]()`):

| Scenario | Template Structure |
|----------|-------------------|
| **Existing Summary** | `<Existing Summary>` + `<New Context>` + Update instruction referencing `state.research_topic` |
| **New Summary** | `<Context>` + Create instruction referencing `state.research_topic` |

Both templates use `summarizer_instructions` as the system message (`[src/ollama_deep_researcher/graph.py:13-138]`).

Sources: [src/ollama_deep_researcher/graph.py:114-157](), [src/ollama_deep_researcher/prompts.py:44-72]()

### Reflection Node

The `reflect_on_summary` function analyzes the current summary to identify knowledge gaps and generates follow-up search queries.

**Reflection Process Architecture**

```mermaid
graph TD
    running_summary["SummaryState.running_summary"]
    research_topic["SummaryState.research_topic"]
    format_prompt["reflection_instructions.format()"]
    check_provider{"configurable.llm_provider"}
    lmstudio_llm["ChatLMStudio (format='json')"]
    ollama_llm["ChatOllama (format='json')"]
    invoke_llm["llm_json_mode.invoke()"]
    parse_json["json.loads(content)"]
    extract_query["query['query']"]
    output_query["SummaryState.search_query"]
    
    running_summary --> format_prompt
    research_topic --> format_prompt
    format_prompt --> check_provider
    check_provider -->|"lmstudio"| lmstudio_llm
    check_provider -->|"ollama / default"| ollama_llm
    lmstudio_llm --> invoke_llm
    ollama_llm --> invoke_llm
    invoke_llm --> parse_json
    parse_json --> extract_query
    extract_query --> output_query
```

The reflection step analyzes existing summary content and generates targeted follow-up queries to address identified knowledge gaps.

Sources: [src/ollama_deep_researcher/graph.py:1-298](), [src/ollama_deep_researcher/prompts.py:74-90]()

---

## State Flow and Routing Logic

### Loop Control Mechanism

The routing function controls the iterative research process by comparing the current loop count against the configured maximum.

```mermaid
graph LR
    reflect_output["reflect_on_summary output"]
    route_check{"route_research()"}
    loop_condition["research_loop_count <= max_web_research_loops"]
    continue_research["web_research"]
    end_research["finalize_summary"]
    
    reflect_output --> route_check
    route_check --> loop_condition
    loop_condition -->|"True"| continue_research
    loop_condition -->|"False"| end_research
    continue_research --> web_research
    end_research --> finalize_summary
```

The routing function returns a `Literal["finalize_summary", "web_research"]` type to ensure type safety in graph execution.

Sources: [src/ollama_deep_researcher/graph.py:1-298]()

### Summary Finalization

The `finalize_summary` node processes accumulated research data into a final formatted output with deduplicated sources.

Source deduplication ensures clean citations by tracking processed sources, removing duplicates, and formatting the final markdown output.

Sources: [src/ollama_deep_researcher/graph.py:1-298]()

---

## Graph Compilation and Configuration

The workflow graph is built using the `StateGraph` builder pattern (`[src/ollama_deep_researcher/graph.py:8-298]()`).

```mermaid
graph TD
    StateGraph["StateGraph(SummaryState)"]
    builder_nodes["builder.add_node()"]
    builder_edges["builder.add_edge()"]
    conditional_edge["builder.add_conditional_edges()"]
    compiled_graph["graph = builder.compile()"]
    
    StateGraph --> builder_nodes
    builder_nodes --> builder_edges
    builder_edges --> conditional_edge
    conditional_edge --> compiled_graph
    
    subgraph "Node Registrations"
        generate_query_node["generate_query"]
        web_research_node["web_research"]
        summarize_sources_node["summarize_sources"]
        reflect_on_summary_node["reflect_on_summary"]
        finalize_summary_node["finalize_summary"]
    end
    
    subgraph "Edge Definitions"
        start_edge["START --> generate_query"]
        linear_edges["generate_query --> web_research --> summarize_sources --> reflect_on_summary"]
        conditional_edges["reflect_on_summary --> route_research --> {web_research|finalize_summary}"]
        end_edge["finalize_summary --> END"]
    end
```

The graph uses `SummaryState` as its state schema and integrates runtime configuration via `Configuration` (`[src/ollama_deep_researcher/graph.py:10-12]()`).

Sources: [src/ollama_deep_researcher/graph.py:1-298]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/graph.py](src/ollama_deep_researcher/graph.py)
- [src/ollama_deep_researcher/state.py](src/ollama_deep_researcher/state.py)

</details>



This page documents how the Local Deep Researcher maintains and updates its research state throughout the iterative research process. State management is a critical component implemented via `SummaryState` that enables the system to track progress, accumulate findings, and make decisions about the research flow. For information about the overall research workflow logic, see [Research Workflow](#2.1).

Sources: [src/ollama_deep_researcher/state.py:6-20](), [src/ollama_deep_researcher/graph.py:17-260]()

## State Structure

The Local Deep Researcher uses a dedicated dataclass schema defined in `src/ollama_deep_researcher/state.py` to track a research session. The state acts as both data storage and a control mechanism for the iterative research workflow.

```mermaid
classDiagram
    class SummaryState {
        +str research_topic
        +str search_query
        +list web_research_results
        +list sources_gathered
        +int research_loop_count
        +str running_summary
    }

    class SummaryStateInput {
        +str research_topic
    }

    class SummaryStateOutput {
        +str running_summary
    }

    SummaryStateInput --> SummaryState : "initializes"
    SummaryState --> SummaryStateOutput : "produces"
```

Sources: [src/ollama_deep_researcher/state.py:6-20]()

### State Components

The `SummaryState` class defines the following attributes:

| Field | Type | Purpose | Accumulation Method |
|-------|------|---------|---------------------|
| `research_topic` | str | The user-provided research topic | Set once at initialization |
| `search_query` | str | Current search query generated by `generate_query` or `reflect_on_summary` | Updated each research iteration |
| `web_research_results` | list | Raw stringified search results from each iteration | Accumulates via `operator.add` |
| `sources_gathered` | list | Formatted source metadata for citation | Accumulates via `operator.add` |
| `research_loop_count` | int | Number of research iterations completed | Incremented after each search in `web_research` |
| `running_summary` | str | Current accumulated research summary | Updated via `summarize_sources` |

The `operator.add` annotation on list fields enables automatic list merging when state updates are returned by graph nodes, allowing search results and sources to accumulate throughout multiple research iterations.

Sources: [src/ollama_deep_researcher/state.py:1-20]()

## State Flow in the Research Graph

The state flows through a directed graph implemented using LangGraph's `StateGraph` inside `src/ollama_deep_researcher/graph.py`. Each node function (such as `generate_query`, `web_research`, `summarize_sources`, and `reflect_on_summary`) receives the current `SummaryState` and a `RunnableConfig`, returning a dictionary containing partial state updates.

```mermaid
flowchart TD
    subgraph StateFlow ["State Flow in Research Process"]
        START["START"]
        generate_query["generate_query"]
        web_research["web_research"]
        summarize_sources["summarize_sources"]
        reflect_on_summary["reflect_on_summary"]
        finalize_summary["finalize_summary"]
        END["END"]
        
        START --> generate_query
        generate_query -->|"updates search_query"| web_research
        web_research -->|"updates web_research_results, sources_gathered, research_loop_count"| summarize_sources
        summarize_sources -->|"updates running_summary"| reflect_on_summary
        reflect_on_summary -->|"updates search_query"| route_research{"route_research"}
        route_research -->|"research_loop_count <= max_web_research_loops"| web_research
        route_research -->|"research_loop_count > max_web_research_loops"| finalize_summary
        finalize_summary -->|"formats running_summary with citations"| END
    end
```

Sources: [src/ollama_deep_researcher/graph.py:17-280]()

## State Updates by Node

Each node modifies specific portions of the `SummaryState`:

### 1. Generate Query Node

The `generate_query` node reads `state.research_topic`, calls the local LLM using JSON mode, and updates the `search_query` field.

```mermaid
flowchart LR
    subgraph generate_query_node ["generate_query()"]
        direction TB
        In["SummaryState"] --> LLM["ChatOllama / ChatLMStudio"]
        LLM --> Out["{ search_query: query }"]
    end
```

Sources: [src/ollama_deep_researcher/graph.py:17-74]()

### 2. Web Research Node

The `web_research` node executes the search query via the configured search provider (Tavily, Perplexity, DuckDuckGo, or SearXNG) and updates the gathered sources, web research results, and increments `research_loop_count`.

```mermaid
flowchart LR
    subgraph web_research_node ["web_research()"]
        direction TB
        In["SummaryState"] --> Search["Search API Integration"]
        Search --> Out["{ sources_gathered, research_loop_count, web_research_results }"]
    end
```

Sources: [src/ollama_deep_researcher/graph.py:76-112]()

### 3. Summarize Sources Node

The `summarize_sources` node reads `state.running_summary` and the most recent entry in `state.web_research_results`, prompting the LLM to integrate new data into a running synthesis.

```mermaid
flowchart LR
    subgraph summarize_sources_node ["summarize_sources()"]
        direction TB
        In["SummaryState"] --> LLM["LLM Summarizer"]
        LLM --> Out["{ running_summary: updated_summary }"]
    end
```

Sources: [src/ollama_deep_researcher/graph.py:114-175]()

### 4. Reflect on Summary Node

The `reflect_on_summary` node analyzes `state.running_summary` to detect knowledge gaps and generates a follow-up query, updating `search_query`.

```mermaid
flowchart LR
    subgraph reflect_node ["reflect_on_summary()"]
        direction TB
        In["SummaryState"] --> LLM["LLM Reflection"]
        LLM --> Out["{ search_query: follow_up_query }"]
    end
```

Sources: [src/ollama_deep_researcher/graph.py:177-229]()

### 5. Finalize Summary Node

The `finalize_summary` node deduplicates gathered sources and formats the final report output stored in `running_summary`.

```mermaid
flowchart LR
    subgraph finalize_node ["finalize_summary()"]
        direction TB
        In["SummaryState"] --> Format["deduplicate_and_format_sources()"]
        Format --> Out["{ running_summary: formatted_summary }"]
    end
```

Sources: [src/ollama_deep_researcher/graph.py:231-260]()

## Data Accumulation Patterns

The state relies on two primary data mutation patterns:

1. **Reducer-Based Accumulation**: Fields like `web_research_results` and `sources_gathered` use `Annotated[list, operator.add]` so that returning lists from nodes appends elements rather than overwriting existing items.
2. **Replacement-Based Progression**: Fields like `research_topic`, `search_query`, `research_loop_count`, and `running_summary` use standard assignment rules where each node update overwrites the previous scalar value with the newly computed state.

Sources: [src/ollama_deep_researcher/state.py:6-12]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/utils.py](src/ollama_deep_researcher/utils.py)

</details>



This page provides a high-level overview of the main functional components that enable LLM integration, search capabilities, and prompt engineering within the Local Deep Researcher framework. These three foundational layers work together under LangGraph orchestration to drive automated research loops.

For detailed technical breakdowns, code implementations, and configuration options, refer to the child pages:
- [LLM Integration](#3.1)
- [Search API Integration](#3.2)
- [Prompt Engineering](#3.3)

```mermaid
---
title: "Core Component Architecture and Code Entities"
---
graph TB
    subgraph "LLM Integration Layer"
        LLMFactory["get_llm()"]
        Ollama["ChatOllama"]
        LMStudio["ChatLMStudio"]
    end
    subgraph "Search API Layer"
        DDG["duckduckgo_search()"]
        Tavily["tavily_search()"]
        Searx["searxng_search()"]
        Format["deduplicate_and_format_sources()"]
    end
    subgraph "Prompt Engineering Layer"
        QueryPrompt["query_writer_instructions"]
        SummarizerPrompt["summarizer_instructions"]
        ReflectionPrompt["reflection_instructions"]
    end
    LLMFactory --> Ollama
    LLMFactory --> LMStudio
    DDG --> Format
    Tavily --> Format
    Searx --> Format
```

**Sources:** [src/ollama_deep_researcher/graph.py:28-136](), [src/ollama_deep_researcher/utils.py:49-174]()

## LLM Integration

The LLM integration layer provides a unified provider factory via `get_llm()` [src/ollama_deep_researcher/graph.py:97-136]() that abstracts interactions with local model runners such as Ollama and LMStudio. Depending on configuration parameters, the system initializes either standard LangChain wrappers or custom adapters like `ChatLMStudio` [src/ollama_deep_researcher/graph.py:44-96]() to handle message translation, structured output parsing, and tool-calling execution.

For detailed information on configuring providers, managing thinking tokens, and handling local API endpoints, see [LLM Integration](#3.1).

**Sources:** [src/ollama_deep_researcher/graph.py:44-136]()

## Search API Integration

The search abstraction layer standardizes queries across multiple web search providers, including DuckDuckGo, Tavily, Perplexity, and SearXNG. Utility functions like `deduplicate_and_format_sources()` [src/ollama_deep_researcher/utils.py:49-110]() and `fetch_raw_content()` [src/ollama_deep_researcher/utils.py:130-152]() process raw search hits, remove duplicate URLs, limit token usage per source, and optionally scrape full page contents converted via markdownify.

```mermaid
---
title: "Research Component Interaction Workflow"
---
graph LR
    subgraph "Workflow Nodes"
        GQ["generate_query()"]
        WR["web_research()"]
        SS["summarize_sources()"]
        ROS["reflect_on_summary()"]
    end
    subgraph "Core Utilities"
        GetLLM["get_llm()"]
        SearchUtils["deduplicate_and_format_sources()"]
        RawContent["fetch_raw_content()"]
    end
    GQ --> GetLLM
    WR --> SearchUtils
    SearchUtils --> RawContent
    SS --> GetLLM
    ROS --> GetLLM
```

For complete details on configuring search backends and handling result schemas, see [Search API Integration](#3.2).

**Sources:** [src/ollama_deep_researcher/utils.py:49-174](), [src/ollama_deep_researcher/graph.py:192-298]()

## Prompt Engineering

Prompt engineering controls how instructions are delivered to the active LLM provider for query generation, content summarization, and knowledge gap reflection. The prompt system utilizes modular templates (e.g., `query_writer_instructions`, `summarizer_instructions`, `reflection_instructions`) [src/ollama_deep_researcher/graph.py:28-37]() that dynamically adapt based on whether the model operates in tool-calling mode or JSON output mode.

For deep dives into template structures, fallback parsing logic, and prompt adaptation rules, see [Prompt Engineering](#3.3).

**Sources:** [src/ollama_deep_researcher/graph.py:28-37](), [src/ollama_deep_researcher/graph.py:172-178]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/graph.py](src/ollama_deep_researcher/graph.py)
- [src/ollama_deep_researcher/lmstudio.py](src/ollama_deep_researcher/lmstudio.py)

</details>



The LLM Integration component manages the system's integration with local Large Language Model providers, specifically Ollama and LMStudio. This module handles LLM instantiation, configuration-based provider selection, and structured output generation using JSON mode formatting and text cleaning.

For information about how LLMs are invoked within the research workflow, see [Research Workflow](#2.1). For prompt definitions, see [Prompt Engineering](#3.3).

## LLM Provider Architecture

The system supports two local LLM providers through a unified interface, allowing runtime selection based on configuration parsed from runnable configs [src/ollama_deep_researcher/graph.py:39-55](). Both providers use standardized LangChain chat interfaces while maintaining provider-specific configurations.

### Provider Selection Flow

```mermaid
flowchart TD
    Config["Configuration.from_runnable_config()"] --> Decision{"configurable.llm_provider"}
    Decision -->|"lmstudio"| LMStudioInit["ChatLMStudio instantiated in src/ollama_deep_researcher/graph.py:43"]
    Decision -->|"ollama"| OllamaInit["ChatOllama instantiated in src/ollama_deep_researcher/graph.py:50"]
    
    LMStudioInit --> InvokeNode["generate_query() or summarize_sources()"]
    OllamaInit --> InvokeNode
    
    InvokeNode --> Result["result = llm.invoke()"]
```
Sources: [src/ollama_deep_researcher/graph.py:39-60]()

### Configuration Parameters

The LLM integration is controlled by configuration parameters defined in the configuration schema:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm_provider` | Literal["ollama", "lmstudio"] | "ollama" | Selects the active LLM provider |
| `local_llm` | str | "llama3.2" | Target model identifier |
| `ollama_base_url` | str | "http://localhost:11434/" | Ollama API endpoint URL |
| `lmstudio_base_url` | str | "http://localhost:1234/v1" | LMStudio API endpoint URL |
| `strip_thinking_tokens` | bool | True | Removes reasoning tokens from model outputs |

Sources: [src/ollama_deep_researcher/configuration.py:24-61]()

## Provider Implementation Details

### Ollama Integration

The Ollama integration utilizes the `ChatOllama` class from the `langchain_ollama` package, interfacing directly with Ollama's native API [src/ollama_deep_researcher/graph.py:7](). Temperature is configured to `0` for deterministic outputs, and format parameters are set to `"json"` when structured outputs are required [src/ollama_deep_researcher/graph.py:50-55]().

Sources: [src/ollama_deep_researcher/graph.py:50-55]()

### LMStudio Integration

The LMStudio integration is implemented via the custom `ChatLMStudio` class, which inherits from `ChatOpenAI` to bridge with LMStudio's OpenAI-compatible API [src/ollama_deep_researcher/lmstudio.py:18-49]().

```mermaid
classDiagram
    class ChatOpenAI {
        +_generate(messages, stop, run_manager, kwargs)
    }
    
    class ChatLMStudio {
        +format: Optional[str]
        +__init__(base_url, model, temperature, format, api_key)
        +_generate(messages, stop, run_manager, kwargs)
    }
    
    ChatLMStudio --|> ChatOpenAI : "inherits"
    class FileCitation {
        +src/ollama_deep_researcher/lmstudio.py
    }
    ChatLMStudio --> FileCitation : "defined at lines 18-96"
```
Sources: [src/ollama_deep_researcher/lmstudio.py:18-96]()

The `ChatLMStudio` implementation provides several automated processing routines inside its `_generate` method:
- **JSON Response Formatting**: Automatically injects `response_format = {"type": "json_object"}` when `self.format == "json"` [src/ollama_deep_researcher/lmstudio.py:62-65]().
- **Raw Text Cleaning**: Scans raw generation output for opening `{` and closing `}` characters to isolate valid JSON strings [src/ollama_deep_researcher/lmstudio.py:71-88]().
- **Validation and Fallback**: Validates extracted segments using `json.loads()` and gracefully falls back to raw text on parsing failures [src/ollama_deep_researcher/lmstudio.py:84-94]().

Sources: [src/ollama_deep_researcher/lmstudio.py:52-96]()

## Structured Output and Parsing

In `generate_query()`, the system invokes the LLM with `format="json"` to obtain a structured query object [src/ollama_deep_researcher/graph.py:43-55](). 

```mermaid
sequenceDiagram
    participant Node as "generate_query() in src/ollama_deep_researcher/graph.py"
    participant LLM as "ChatOllama or ChatLMStudio"
    participant Parser as "json.loads()"
    
    Node->>LLM: invoke([SystemMessage, HumanMessage])
    LLM->>Node: result.content
    Node->>Parser: json.loads(content)
    alt Successful Parsing
        Parser->>Node: query['query']
    else Parsing Error / KeyError
        Node->>Node: strip_thinking_tokens(content) (fallback)
    end
```
Sources: [src/ollama_deep_researcher/graph.py:57-74]()

## Usage in Graph Nodes

The integration is invoked across multiple workflow nodes:

1. **Query Generation (`generate_query`)**: Instantiates either `ChatLMStudio` or `ChatOllama` with `temperature=0` and `format="json"` to parse JSON search queries [src/ollama_deep_researcher/graph.py:42-55]().
2. **Source Summarization (`summarize_sources`)**: Instantiates the selected LLM provider without JSON constraints to generate prose summaries integrating existing context with new research findings [src/ollama_deep_researcher/graph.py:152-157]() [src/ollama_deep_researcher/graph.py:114-146]().

Sources: [src/ollama_deep_researcher/graph.py:17-157]()

---

# Page: Search API Integration

# Search API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/utils.py](src/ollama_deep_researcher/utils.py)

</details>



## Purpose and Scope

This document covers the search API integration layer of the Local Deep Researcher system, which provides a unified abstraction for querying multiple web search services. The system supports DuckDuckGo, Tavily, Perplexity, and SearXNG APIs through a common interface that standardizes search results and content processing.

For information about how search results are processed within the research workflow, see [Research Workflow](#2.1). For configuration of search API credentials and settings, see [Environment Variables](#4.1).

Sources: [src/ollama_deep_researcher/utils.py:13-174]()

## Search API Architecture

The search integration layer implements a pluggable architecture where different search providers can be selected at runtime through configuration. All search APIs return results in a standardized format that enables consistent processing downstream.

```mermaid
graph TB
    subgraph "Search API Selection"
        web_research["web_research()"]
        get_config_value["get_config_value()"]
        search_api_config["configurable.search_api"]
    end
    
    subgraph "Search Implementations"
        tavily_search["tavily_search()"]
        perplexity_search["perplexity_search()"]
        duckduckgo_search["duckduckgo_search()"]
        searxng_search["searxng_search()"]
    end
    
    subgraph "External APIs"
        TavilyClient["TavilyClient"]
        DDGS["DDGS"]
        PerplexityAPI["Perplexity API"]
        SearxSearchWrapper["SearxSearchWrapper"]
    end
    
    subgraph "Processing Layer"
        deduplicate_and_format_sources["deduplicate_and_format_sources()"]
        format_sources["format_sources()"]
        fetch_raw_content["fetch_raw_content()"]
    end
    
    web_research --> get_config_value
    get_config_value --> search_api_config
    search_api_config --> tavily_search
    search_api_config --> perplexity_search  
    search_api_config --> duckduckgo_search
    search_api_config --> searxng_search
    
    tavily_search --> TavilyClient
    perplexity_search --> PerplexityAPI
    duckduckgo_search --> DDGS
    searxng_search --> SearxSearchWrapper
    
    tavily_search --> deduplicate_and_format_sources
    perplexity_search --> deduplicate_and_format_sources
    duckduckgo_search --> deduplicate_and_format_sources
    searxng_search --> deduplicate_and_format_sources
    
    deduplicate_and_format_sources --> fetch_raw_content
    tavily_search --> format_sources
    perplexity_search --> format_sources
    duckduckgo_search --> format_sources
    searxng_search --> format_sources
```

Sources: [src/ollama_deep_researcher/utils.py:13-29]()

## Search API Implementations

### Tavily Search

The `tavily_search()` function provides integration with the Tavily API, which specializes in AI-optimized web search with built-in content extraction capabilities [src/ollama_deep_researcher/utils.py:8]().

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| API Client | `TavilyClient` [src/ollama_deep_researcher/utils.py:8]() | Requires `TAVILY_API_KEY` environment variable |
| Content Extraction | Built-in raw content support | `include_raw_content` parameter |
| Result Limit | Configurable via `max_results` | Default: 3 results |
| Timeout | Handled by Tavily client | N/A |

```mermaid
flowchart TD
    tavily_search["tavily_search(query, fetch_full_page, max_results)"]
    TavilyClient["TavilyClient()"]
    search_call["client.search(query, max_results, include_raw_content)"]
    results["{'results': [{'title', 'url', 'content', 'raw_content'}]}"]
    
    tavily_search --> TavilyClient
    TavilyClient --> search_call
    search_call --> results
```

Sources: [src/ollama_deep_researcher/utils.py:8]()

### DuckDuckGo Search  

The `duckduckgo_search()` function uses the `DDGS` library to perform privacy-focused web searches without requiring API keys [src/ollama_deep_researcher/utils.py:9,154-174]().

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| API Client | `DDGS` from `duckduckgo-search` [src/ollama_deep_researcher/utils.py:9]() | No API key required |
| Content Extraction | Manual via `fetch_raw_content()` [src/ollama_deep_researcher/utils.py:130-152]() | Optional full page fetching |
| Result Limit | Configurable via `max_results` [src/ollama_deep_researcher/utils.py:154]() | Default: 3 results |
| Timeout | 10 seconds via `httpx.Client` [src/ollama_deep_researcher/utils.py:145]() | Hardcoded in `fetch_raw_content()` |

```mermaid
flowchart TD
    duckduckgo_search["duckduckgo_search(query, max_results, fetch_full_page)"]
    DDGS_context["DDGS() context manager"]
    ddgs_text["ddgs.text(query, max_results)"]
    fetch_raw_content["fetch_raw_content(url)"] 
    httpx_client["httpx.Client(timeout=10.0)"]
    markdownify["markdownify(response.text)"]
    
    duckduckgo_search --> DDGS_context
    DDGS_context --> ddgs_text
    duckduckgo_search --> fetch_raw_content
    fetch_raw_content --> httpx_client
    httpx_client --> markdownify
```

Sources: [src/ollama_deep_researcher/utils.py:9](), [src/ollama_deep_researcher/utils.py:130-174]()

### Perplexity Search

The `perplexity_search()` function integrates with Perplexity's models for AI-enhanced search with automatic summarization.

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| API Client | Direct HTTP requests via `requests` [src/ollama_deep_researcher/utils.py:3]() | Requires `PERPLEXITY_API_KEY` environment variable |
| Content Format | AI-generated summary with citations | Fixed system prompt |
| Result Structure | Single content with multiple citations | Loop count tracking for source labeling |
| Error Handling | `response.raise_for_status()` | HTTP error exceptions |

Sources: [src/ollama_deep_researcher/utils.py:3]()

### SearXNG Search

The `searxng_search()` function connects to self-hosted SearXNG instances for privacy-focused metasearch capabilities [src/ollama_deep_researcher/utils.py:11]().

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| API Client | `SearxSearchWrapper` from LangChain [src/ollama_deep_researcher/utils.py:11]() | `SEARXNG_URL` environment variable |
| Default Host | `http://localhost:8888` | Configurable via environment |
| Content Extraction | Manual via `fetch_raw_content()` [src/ollama_deep_researcher/utils.py:130-152]() | Optional full page fetching |
| Result Processing | Similar to DuckDuckGo pattern | Standard result format |

Sources: [src/ollama_deep_researcher/utils.py:11](), [src/ollama_deep_researcher/utils.py:130-152]()

## Unified Data Flow

The search integration layer provides a consistent data flow regardless of which search API is selected. All search functions return results in the same standardized format.

```mermaid
graph LR
    subgraph "Input Processing"
        search_query["state.search_query"]
        configurable_search_api["configurable.search_api"]
        fetch_full_page["configurable.fetch_full_page"]
    end
    
    subgraph "API Selection Logic"
        get_config_value_call["get_config_value()"]
        api_routing["if/elif routing logic"]
    end
    
    subgraph "Search Execution"
        selected_api["Selected search function"]
        search_results["search_results"]
    end
    
    subgraph "Result Processing"
        deduplicate_and_format_sources_call["deduplicate_and_format_sources()"]
        format_sources_call["format_sources()"]
        search_str["search_str (formatted)"]
        sources_gathered["sources_gathered (citations)"]
    end
    
    search_query --> selected_api
    configurable_search_api --> get_config_value_call
    get_config_value_call --> api_routing
    api_routing --> selected_api
    fetch_full_page --> selected_api
    
    selected_api --> search_results
    search_results --> deduplicate_and_format_sources_call
    search_results --> format_sources_call
    deduplicate_and_format_sources_call --> search_str
    format_sources_call --> sources_gathered
```

Sources: [src/ollama_deep_researcher/utils.py:13-29]()

## Standardized Result Format

All search APIs return results conforming to a common data structure that enables consistent downstream processing.

### Standard Result Schema

```python
{
    "results": [
        {
            "title": str,        # Title of the search result
            "url": str,          # URL of the source
            "content": str,      # Summary/snippet content  
            "raw_content": str   # Full page content (optional)
        }
    ]
}
```

### Content Processing Pipeline

The `deduplicate_and_format_sources()` function processes search results through several stages [src/ollama_deep_researcher/utils.py:49-110]():

| Stage | Function | Purpose |
|-------|----------|---------|
| Input Normalization | Type checking and conversion | Handle both single dict and list inputs [src/ollama_deep_researcher/utils.py:73-84]() |
| Deduplication | URL-based uniqueness | Remove duplicate sources across searches [src/ollama_deep_researcher/utils.py:86-91]() |
| Content Limiting | Token-based truncation | Limit content to `max_tokens_per_source` [src/ollama_deep_researcher/utils.py:99-108]() |
| Formatting | Structured output | Create consistent text format for LLM processing [src/ollama_deep_researcher/utils.py:93-110]() |

Sources: [src/ollama_deep_researcher/utils.py:49-110]()

## Configuration and API Selection

The search API selection is controlled through the configuration system, with runtime routing handled by the `web_research()` node in the LangGraph workflow.

### API Selection Logic

```mermaid
graph TD
    get_config_value["get_config_value()"]
    tavily_check["search_api == 'tavily'"]
    perplexity_check["search_api == 'perplexity'"] 
    duckduckgo_check["search_api == 'duckduckgo'"]
    searxng_check["search_api == 'searxng'"]
    error_case["ValueError: Unsupported search API"]
    
    get_config_value --> tavily_check
    tavily_check -->|Yes| tavily_search
    tavily_check -->|No| perplexity_check
    perplexity_check -->|Yes| perplexity_search
    perplexity_check -->|No| duckduckgo_check
    duckduckgo_check -->|Yes| duckduckgo_search
    duckduckgo_check -->|No| searxng_check
    searxng_check -->|Yes| searxng_search
    searxng_check -->|No| error_case
```

### Configuration Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `search_api` | `SearchAPI` enum | Set via configuration | Selects which search provider to use [src/ollama_deep_researcher/utils.py:26-29]() |
| `fetch_full_page` | `bool` | `False` | Controls whether to fetch complete page content [src/ollama_deep_researcher/utils.py:52]() |
| `max_results` | `int` | Varies by API | Limits number of search results returned [src/ollama_deep_researcher/utils.py:154]() |

Sources: [src/ollama_deep_researcher/utils.py:13-29,52,154]()

## Content Fetching and Processing

The system provides optional full-page content fetching for enhanced research depth, implemented through the `fetch_raw_content()` function [src/ollama_deep_researcher/utils.py:130-152]().

### Content Fetching Features

- **Timeout Management**: 10-second timeout prevents hanging on slow sites [src/ollama_deep_researcher/utils.py:145]()
- **Markdown Conversion**: HTML content converted via `markdownify` library [src/ollama_deep_researcher/utils.py:6,148]()
- **Error Handling**: Graceful degradation when content fetching fails [src/ollama_deep_researcher/utils.py:149-152]()
- **Token Limiting**: Content truncated based on `max_tokens_per_source` configuration [src/ollama_deep_researcher/utils.py:99-108]()

### Content Processing Flow

```mermaid
sequenceDiagram
    participant duckduckgo_search as SF
    participant fetch_raw_content as FRC
    participant httpx.Client as HTTP
    participant markdownify as MD
    
    SF->>FRC: fetch_raw_content(url)
    FRC->>HTTP: client.get(url) with 10s timeout
    HTTP-->>FRC: HTML response
    FRC->>MD: markdownify(response.text)
    MD-->>FRC: Markdown content
    FRC-->>SF: Processed content or None on error
```

Sources: [src/ollama_deep_researcher/utils.py:6,130-152]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/prompts.py](src/ollama_deep_researcher/prompts.py)

</details>



This document covers the prompt templates and engineering strategies used throughout the Local Deep Researcher system, as defined in `src/ollama_deep_researcher/prompts.py` [src/ollama_deep_researcher/prompts.py:1-90](). The prompts coordinate with LLM providers to generate structured outputs for query generation, content summarization, and research reflection.

## Prompt Architecture Overview

The Local Deep Researcher employs a structured prompt engineering approach aligned with its iterative research workflow. Each stage uses specialized prompt templates designed to produce structured outputs that drive the research process forward.

Title: Prompt Architecture and Code Entities
```mermaid
flowchart TD
    RESEARCH_TOPIC["Research Topic Input"] --> QUERY_STAGE["Query Generation Stage"]
    QUERY_STAGE --> SEARCH_RESULTS["Search Results Context"]
    SEARCH_RESULTS --> SUMMARY_STAGE["Summarization Stage"]
    SUMMARY_STAGE --> REFLECTION_STAGE["Reflection Stage"]
    REFLECTION_STAGE --> LOOP_DECISION{"Continue Research?"}
    LOOP_DECISION -->|Yes| QUERY_STAGE
    LOOP_DECISION -->|No| FINAL_OUTPUT["Final Research Report"]
    
    subgraph "Code Entity Space"
        QWI["query_writer_instructions\nsrc/ollama_deep_researcher/prompts.py:7-32"]
        SI["summarizer_instructions\nsrc/ollama_deep_researcher/prompts.py:34-62"]
        RI["reflection_instructions\nsrc/ollama_deep_researcher/prompts.py:64-90"]
        GCD["get_current_date()\nsrc/ollama_deep_researcher/prompts.py:4-5"]
    end
    
    QUERY_STAGE --> QWI
    QWI --> GCD
    SUMMARY_STAGE --> SI
    REFLECTION_STAGE --> RI
```

Sources: [src/ollama_deep_researcher/prompts.py:1-90]()

## Query Generation Prompts

The query generation stage transforms research topics into targeted web search queries using contextual prompts that account for current dates and provide clear formatting expectations.

### Base Query Instructions

The `query_writer_instructions` template (`[src/ollama_deep_researcher/prompts.py:7-32]`) provides the foundational structure for query generation:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Context Block | Provides current date awareness | Uses `get_current_date()` function (`[src/ollama_deep_researcher/prompts.py:4-5]()`) |
| Topic Block | Injects research topic | Template variable `{research_topic}` (`[src/ollama_deep_researcher/prompts.py:15]()`) |
| Format Block | Enforces JSON response format | Exact keys: `"query"` and `"rationale"` (`[src/ollama_deep_researcher/prompts.py:19-22]()`) |
| Example Block | Demonstrates expected output format | JSON structure example (`[src/ollama_deep_researcher/prompts.py:24-30]()`) |

Title: Query Generation Data Flow to Code Entities
```mermaid
graph LR
    RESEARCH_TOPIC["research_topic"] --> QWI["query_writer_instructions\nsrc/ollama_deep_researcher/prompts.py:7-32"]
    GCD["get_current_date()\nsrc/ollama_deep_researcher/prompts.py:4-5"] --> QWI
    QWI --> JSON_OUTPUT["Structured JSON Output\nquery and rationale"]
    
    subgraph "Code Entity Space"
        QWI
        GCD
    end
```

Sources: [src/ollama_deep_researcher/prompts.py:4-32]()

## Summarization Prompts

The `summarizer_instructions` template (`[src/ollama_deep_researcher/prompts.py:34-62]()`) handles both initial summary creation and iterative summary extension throughout the research process.

### Summary Generation Logic

Title: Summarization Logic Flow
```mermaid
flowchart TD
    INPUT_CONTEXT["Search Results Context"] --> SI["summarizer_instructions\nsrc/ollama_deep_researcher/prompts.py:34-62"]
    SI --> SUMMARY_TYPE{"Summary Action"}
    SUMMARY_TYPE -->|New Summary| NEW_PATH["Highlight relevant info & ensure coherent flow"]
    SUMMARY_TYPE -->|Extending Summary| EXTEND_PATH["Compare new vs existing, integrate points, filter irrelevant"]
    
    NEW_PATH --> OUTPUT["Direct summary output without preamble or XML tags"]
    EXTEND_PATH --> OUTPUT
```

Sources: [src/ollama_deep_researcher/prompts.py:34-62]()

### Key Summarization Requirements

The summarization prompts enforce specific quality and formatting standards (`[src/ollama_deep_researcher/prompts.py:39-57]()`):

| Requirement Category | Specifications |
|---------------------|----------------|
| Content Integration | Compare new vs existing information, integrate related content, add new paragraphs for novel information (`[src/ollama_deep_researcher/prompts.py:44-51]()`) |
| Relevance Filtering | Skip irrelevant information, ensure all additions relate to user topic (`[src/ollama_deep_researcher/prompts.py:50]()`) |
| Output Verification | Ensure final output differs from input summary (`[src/ollama_deep_researcher/prompts.py:52]()`) |
| Formatting Rules | Start directly with summary, no preamble or titles, no XML tags in output (`[src/ollama_deep_researcher/prompts.py:55-57]()`) |

Sources: [src/ollama_deep_researcher/prompts.py:34-62]()

## Reflection Prompts

The reflection stage analyzes summaries to identify knowledge gaps and generate follow-up research questions. The `reflection_instructions` template (`[src/ollama_deep_researcher/prompts.py:64-90]()`) focuses on technical depth and emerging trends.

### Reflection Analysis Framework

Title: Reflection and Gap Analysis Flow
```mermaid
graph TB
    SUMMARY_INPUT["Summary about {research_topic}"] --> RI["reflection_instructions\nsrc/ollama_deep_researcher/prompts.py:64-90"]
    RI --> GOALS["1. Identify knowledge gaps\n2. Generate follow-up question\n3. Focus on technical details"]
    GOALS --> JSON_FORMAT["JSON Output Format\nknowledge_gap & follow_up_query"]
    
    subgraph "Code Entity Space"
        RI
    end
```

Sources: [src/ollama_deep_researcher/prompts.py:64-90]()

## Template Variable System

The prompt system uses a consistent variable injection approach across all templates:

| Variable | Usage | Purpose |
|----------|-------|---------|
| `{current_date}` | Query generation (`[src/ollama_deep_researcher/prompts.py:10]()`) | Ensures time-aware search queries |
| `{research_topic}` | Query generation (`[src/ollama_deep_researcher/prompts.py:15]()`) and reflection (`[src/ollama_deep_researcher/prompts.py:64]()`) | Maintains topic focus throughout workflow |

The `get_current_date()` function (`[src/ollama_deep_researcher/prompts.py:4-5]()`) provides formatted date strings for context injection, ensuring search queries account for temporal relevance.

Sources: [src/ollama_deep_researcher/prompts.py:1-90]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ollama_deep_researcher/configuration.py](src/ollama_deep_researcher/configuration.py)

</details>



This document covers the configuration system for the Local Deep Researcher, including all available configuration options, their sources, and how they are processed by the system. This includes LLM provider settings, search API configuration, and operational parameters that control the research workflow behavior.

For environment variable details, see [Environment Variables](#4.1). For LangGraph framework configuration manifest details, see [LangGraph Configuration](#4.2).

## Configuration Sources and Priority

The Local Deep Researcher uses a hierarchical configuration system with three primary sources, processed in order of priority:

```mermaid
graph TB
    subgraph "Configuration Priority Hierarchy"
        P1[Priority1] --> EnvVars["Environment Variables<br/>(.env file)"]
        P2[Priority2] --> UIConfig["LangGraph Studio UI<br/>(Runtime configurable)"]
        P3[Priority3] --> Defaults["Default Values<br/>(Configuration class)"]
    end
    
    subgraph "Configuration Processing"
        ConfigClass["Configuration.from_runnable_config()"] --> Validation["Pydantic Validation"]
        Validation --> ConfigInstance["Configuration Instance"]
    end
    
    subgraph "Configuration Categories"
        LLMConfig["LLM Configuration<br/>• llm_provider<br/>• local_llm<br/>• ollama_base_url<br/>• lmstudio_base_url"]
        SearchConfig["Search Configuration<br/>• search_api<br/>• tavily_api_key<br/>• perplexity_api_key<br/>• searxng_url"]
        OpConfig["Operational Configuration<br/>• max_web_research_loops<br/>• fetch_full_page<br/>• strip_thinking_tokens"]
    end
    
    EnvVars --> ConfigClass
    UIConfig --> ConfigClass
    Defaults --> ConfigClass
    
    ConfigInstance --> LLMConfig
    ConfigInstance --> SearchConfig
    ConfigInstance --> OpConfig
```

The configuration system loads values using the `Configuration.from_runnable_config()` method [src/ollama_deep_researcher/configuration.py:58-76](), which checks environment variables first, then configurable parameters from the LangGraph runtime, and finally falls back to default values defined in the `Configuration` class [src/ollama_deep_researcher/configuration.py:14-56]().

Sources: [src/ollama_deep_researcher/configuration.py:14-76]()

## LLM Provider Configuration

The system supports two local LLM providers with distinct configuration requirements:

| Configuration Field | Type | Default | Description |
|---------------------|------|---------|-------------|
| `llm_provider` | `"ollama"` \| `"lmstudio"` | `"ollama"` | LLM service provider [src/ollama_deep_researcher/configuration.py:27-31]() |
| `local_llm` | `str` | `"llama3.2"` | Model name in the provider [src/ollama_deep_researcher/configuration.py:22-26]() |
| `ollama_base_url` | `str` | `"http://localhost:11434/"` | Ollama API endpoint [src/ollama_deep_researcher/configuration.py:42-46]() |
| `lmstudio_base_url` | `str` | `"http://localhost:1234/v1"` | LMStudio OpenAI-compatible API [src/ollama_deep_researcher/configuration.py:47-51]() |
| `strip_thinking_tokens` | `bool` | `true` | Remove `<think>` tags from model responses [src/ollama_deep_researcher/configuration.py:52-56]() |

Sources: [src/ollama_deep_researcher/configuration.py:22-56]()

## Search API Configuration

The system integrates with multiple web search providers through a unified configuration interface:

```mermaid
graph TB
    subgraph "SearchAPI Enum Values"
        SearchAPIEnum["SearchAPI Enum"] --> DDG["DUCKDUCKGO = 'duckduckgo'"]
        SearchAPIEnum --> Tavily["TAVILY = 'tavily'"]
        SearchAPIEnum --> Perplexity["PERPLEXITY = 'perplexity'"]
        SearchAPIEnum --> SearXNG["SEARXNG = 'searxng'"]
    end
    
    subgraph "Authentication Requirements"
        DDG --> NoAuth["No API key required<br/>(Default option)"]
        Tavily --> TavilyKey["TAVILY_API_KEY<br/>tvly-xxxxx format"]
        Perplexity --> PerplexityKey["PERPLEXITY_API_KEY<br/>pplx-xxxxx format"]
        SearXNG --> SearXNGURL["SEARXNG_URL<br/>Self-hosted endpoint"]
    end
    
    subgraph "Configuration Fields"
        SearchConfig["search_api field<br/>(Configuration class)"] --> ProviderSelection["Selected provider"]
        FetchConfig["fetch_full_page field<br/>(bool, default: True)"] --> ContentDepth["Full page content vs summaries"]
    end
    
    ProviderSelection --> NoAuth
    ProviderSelection --> TavilyKey
    ProviderSelection --> PerplexityKey
    ProviderSelection --> SearXNGURL
```

| Provider | Configuration | Authentication | Default URL |
|----------|---------------|----------------|-------------|
| DuckDuckGo | `search_api="duckduckgo"` [src/ollama_deep_researcher/configuration.py:8-13]() | None required | Built-in |
| Tavily | `search_api="tavily"` [src/ollama_deep_researcher/configuration.py:8-13]() | `TAVILY_API_KEY` | `https://api.tavily.com` |
| Perplexity | `search_api="perplexity"` [src/ollama_deep_researcher/configuration.py:8-13]() | `PERPLEXITY_API_KEY` | `https://api.perplexity.ai` |
| SearXNG | `search_api="searxng"` [src/ollama_deep_researcher/configuration.py:8-13]() | `SEARXNG_URL` | `http://localhost:8888` |

The `fetch_full_page` parameter determines whether the system retrieves complete webpage content or just summaries from search results [src/ollama_deep_researcher/configuration.py:37-41]().

Sources: [src/ollama_deep_researcher/configuration.py:8-13](), [src/ollama_deep_researcher/configuration.py:32-41]()

## Operational Parameters

Core operational settings control the research workflow behavior:

| Parameter | Type | Default | Environment Variable | Description |
|-----------|------|---------|---------------------|-------------|
| `max_web_research_loops` | `int` | `3` [src/ollama_deep_researcher/configuration.py:17-21]() | `MAX_WEB_RESEARCH_LOOPS` | Research iteration limit |
| `fetch_full_page` | `bool` | `true` [src/ollama_deep_researcher/configuration.py:37-41]() | `FETCH_FULL_PAGE` | Retrieve complete page content |
| `strip_thinking_tokens` | `bool` | `true` [src/ollama_deep_researcher/configuration.py:52-56]() | `STRIP_THINKING_TOKENS` | Remove thinking tags from responses |

```mermaid
graph TD
    subgraph "Research Loop Control"
        StartResearch["Begin Research"] --> GenerateQuery["Generate Search Query"]
        GenerateQuery --> ExecuteSearch["Execute Web Search"]
        ExecuteSearch --> ProcessResults["Process Results<br/>(fetch_full_page setting)"]
        ProcessResults --> UpdateState["Update SummaryState"]
        UpdateState --> CheckLoop{"research_loop_count < max_web_research_loops"}
        CheckLoop -->|Yes| GenerateQuery
        CheckLoop -->|No| FinishResearch["Finalize Summary"]
    end
    
    subgraph "Response Processing"
        LLMResponse["Raw LLM Response"] --> ThinkingCheck{"strip_thinking_tokens enabled?"}
        ThinkingCheck -->|Yes| StripTokens["Remove <think> tags"]
        ThinkingCheck -->|No| PassThrough["Use raw response"]
        StripTokens --> CleanResponse["Clean Response"]
        PassThrough --> CleanResponse
    end
```

Sources: [src/ollama_deep_researcher/configuration.py:17-21](), [src/ollama_deep_researcher/configuration.py:37-41](), [src/ollama_deep_researcher/configuration.py:52-56]()

## Configuration Loading Process

The configuration system uses Pydantic for validation and type safety, with a custom loading mechanism [src/ollama_deep_researcher/configuration.py:58-76]() that handles environment variables and runtime configuration:

```mermaid
graph TD
    subgraph "Configuration Loading Flow"
        RunnableConfig["RunnableConfig<br/>(from LangGraph)"] --> FromRunnable["Configuration.from_runnable_config()"]
        EnvVars["Environment Variables<br/>(os.environ)"] --> FromRunnable
        
        FromRunnable --> ExtractConfigurable["Extract 'configurable' dict"]
        ExtractConfigurable --> BuildRawValues["Build raw_values dict<br/>(env vars + configurable)"]
        BuildRawValues --> FilterNone["Filter None values"]
        FilterNone --> PydanticConstruct["Configuration(**values)"]
        PydanticConstruct --> ValidatedConfig["Validated Configuration"]
    end
    
    subgraph "Field Resolution Priority"
        FieldName["Configuration field name"] --> EnvLookup["os.environ.get(name.upper())"]
        EnvLookup --> ConfigLookup["configurable.get(name)"]
        ConfigLookup --> DefaultValue["Field default value"]
    end
    
    subgraph "Pydantic Validation"
        ValidatedConfig --> FieldValidation["Per-field type validation"]
        FieldValidation --> EnumValidation["Enum constraint checking"]
        EnumValidation --> ConfigInstance["Final Configuration instance"]
    end
```

Sources: [src/ollama_deep_researcher/configuration.py:14-76]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)

</details>



This document covers all environment variables available in the Local Deep Researcher system, their purposes, default values, and configuration examples. Environment variables provide the highest priority configuration method in the three-tier configuration hierarchy.

For information about the overall configuration system architecture, see [Configuration](#4). For LangGraph-specific configuration options, see [LangGraph Configuration](#4.2).

## Configuration Hierarchy

Environment variables sit at the top of the configuration precedence chain, overriding both LangGraph Studio configuration and default values defined in the `Configuration` class (`src/ollama_deep_researcher/configuration.py`).

### Configuration Precedence Flow

```mermaid
flowchart TD
    ENV["Environment Variables<br/>(.env file or shell)"] 
    LG_CONFIG["LangGraph Studio<br/>Configuration Tab"]
    DEFAULTS["Configuration Class<br/>Default Values"]
    
    ENV -->|"Highest Priority"| FINAL["Final Configuration<br/>Used by Application"]
    LG_CONFIG -->|"Medium Priority"| FINAL
    DEFAULTS -->|"Lowest Priority"| FINAL
    
    subgraph "Implementation"
        from_runnable_config["Configuration.from_runnable_config()"]
        os_environ["os.environ.get(name.upper())"]
        model_fields["cls.model_fields.keys()"]
    end
    
    ENV -.-> os_environ
    from_runnable_config --> os_environ
    from_runnable_config --> model_fields
```

**Environment Variable Resolution Process**

The system resolves configuration values through the `Configuration.from_runnable_config()` method (`src/ollama_deep_researcher/configuration.py:63-81`), which implements the following precedence logic:

- **Environment Variables**: Read using `os.environ.get(name.upper())` format
- **Runtime Configuration**: Values passed via LangGraph Studio
- **Default Values**: Defined in `Configuration` class field definitions

Sources: [src/ollama_deep_researcher/configuration.py:63-76]()

## Core System Variables

### Research Behavior Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MAX_WEB_RESEARCH_LOOPS` | `int` | `3` | Number of research iterations to perform (`src/ollama_deep_researcher/configuration.py:38-41`) |
| `FETCH_FULL_PAGE` | `bool` | `True` | Include full page content in search results (`src/ollama_deep_researcher/configuration.py:43-46`) |
| `USE_TOOL_CALLING` | `bool` | `False` | Use tool calling instead of JSON mode for structured output (`src/ollama_deep_researcher/configuration.py:53-56`) |
| `STRIP_THINKING_TOKENS` | `bool` | `True` | Whether to strip `<think>` tokens from model responses (`src/ollama_deep_researcher/configuration.py:58-61`) |

Sources: [src/ollama_deep_researcher/configuration.py:19-61](), [.env.example:16-17]()

### LLM Provider Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `LLM_PROVIDER` | `Literal["ollama", "lmstudio"]` | `"ollama"` | Provider for the LLM service (`src/ollama_deep_researcher/configuration.py:24-27`) |
| `LOCAL_LLM` | `str` | `"llama3.2"` | Name of the LLM model to use (`src/ollama_deep_researcher/configuration.py:29-32`) |
| `OLLAMA_BASE_URL` | `str` | `"http://localhost:11434/"` | Base URL for Ollama API (`src/ollama_deep_researcher/configuration.py:48-51`) |
| `LMSTUDIO_BASE_URL` | `str` | `"http://localhost:1234/v1"` | Base URL for LMStudio OpenAI-compatible API (`src/ollama_deep_researcher/configuration.py:53-56` approx) |

Sources: [src/ollama_deep_researcher/configuration.py:24-51](), [.env.example:10-14]()

### Search API Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `SEARCH_API` | `Literal["perplexity", "tavily", "duckduckgo", "searxng"]` | `"duckduckgo"` | Web search API to use (`src/ollama_deep_researcher/configuration.py:9-13`) |
| `SEARXNG_URL` | `str` | `None` | SearXNG instance URL (defaults to `http://localhost:8888`) (`src/ollama_deep_researcher/configuration.py:34-36`) |

Sources: [src/ollama_deep_researcher/configuration.py:34-36](), [.env.example:1-4]()

Sources for section: [src/ollama_deep_researcher/configuration.py:1-62](), [.env.example:1-17]()

## API Authentication Variables

### Search API Keys

```mermaid
graph LR
    subgraph "API Authentication"
        TAVILY_KEY["TAVILY_API_KEY<br/>tvly-xxxxx"]
        PERP_KEY["PERPLEXITY_API_KEY<br/>pplx-xxxxx"]
        DDG["DuckDuckGo<br/>(No Key Required)"]
        SEARX["SearXNG<br/>(Self-hosted)"]
    end
    
    subgraph "Search Provider Selection"
        SEARCH_API_VAR["SEARCH_API<br/>Environment Variable"]
    end
    
    SEARCH_API_VAR -->|"tavily"| TAVILY_KEY
    SEARCH_API_VAR -->|"perplexity"| PERP_KEY
    SEARCH_API_VAR -->|"duckduckgo"| DDG
    SEARCH_API_VAR -->|"searxng"| SEARX
    
    subgraph "Implementation"
        SearchAPI_Enum["SearchAPI Enum<br/>configuration.py:9-13"]
        search_api_field["search_api Field<br/>configuration.py:34-36"]
    end
    
    SEARCH_API_VAR -.-> SearchAPI_Enum
    SearchAPI_Enum -.-> search_api_field
```

| Variable | Required | Format | Provider |
|----------|----------|--------|----------|
| `TAVILY_API_KEY` | When using Tavily | `tvly-xxxxx` | Get key at https://tavily.com |
| `PERPLEXITY_API_KEY` | When using Perplexity | `pplx-xxxxx` | Get key at https://www.perplexity.ai |

**Note**: DuckDuckGo and SearXNG do not require API keys. DuckDuckGo is the default search provider when no API keys are configured.

Sources: [.env.example:6-8](), [src/ollama_deep_researcher/configuration.py:9-13]()

## Environment Variable to Code Mapping

### Configuration Class Integration

```mermaid
graph TB
    subgraph "Environment Variables"
        MAX_LOOPS["MAX_WEB_RESEARCH_LOOPS"]
        LLM_PROV["LLM_PROVIDER"] 
        LOCAL_MODEL["LOCAL_LLM"]
        SEARCH_VAR["SEARCH_API"]
        FETCH_PAGE["FETCH_FULL_PAGE"]
        OLLAMA_URL["OLLAMA_BASE_URL"]
        LMSTUDIO_URL["LMSTUDIO_BASE_URL"]
        TOOL_CALL["USE_TOOL_CALLING"]
        STRIP_THINK["STRIP_THINKING_TOKENS"]
    end
    
    subgraph "Configuration Class Fields"
        max_web_research_loops["max_web_research_loops<br/>Field(default=3)"]
        llm_provider["llm_provider<br/>Field(default='ollama')"]
        local_llm["local_llm<br/>Field(default='llama3.2')"]
        search_api["search_api<br/>Field(default='duckduckgo')"]
        fetch_full_page["fetch_full_page<br/>Field(default=True)"]
        ollama_base_url["ollama_base_url<br/>Field(default='http://localhost:11434/')"]
        lmstudio_base_url["lmstudio_base_url<br/>Field(default='http://localhost:1234/v1')"]
        use_tool_calling["use_tool_calling<br/>Field(default=False)"]
        strip_thinking_tokens["strip_thinking_tokens<br/>Field(default=True)"]
    end
    
    MAX_LOOPS -->|"name.upper()"| max_web_research_loops
    LLM_PROV --> llm_provider
    LOCAL_MODEL --> local_llm
    SEARCH_VAR --> search_api
    FETCH_PAGE --> fetch_full_page
    OLLAMA_URL --> ollama_base_url
    LMSTUDIO_URL --> lmstudio_base_url
    TOOL_CALL --> use_tool_calling
    STRIP_THINK --> strip_thinking_tokens
    
    subgraph "Resolution Method"
        from_runnable_config["Configuration.from_runnable_config()<br/>Lines 64-81"]
        os_environ_get["os.environ.get(name.upper(), configurable.get(name))<br/>Line 74"]
    end
    
    max_web_research_loops -.-> from_runnable_config
    from_runnable_config -.-> os_environ_get
```

The environment variable resolution follows a consistent pattern where each `Configuration` class field maps to an uppercase environment variable name. The `Configuration.from_runnable_config()` method (`src/ollama_deep_researcher/configuration.py:63-81`) iterates through all model fields and attempts to resolve values from environment variables first.

Sources: [src/ollama_deep_researcher/configuration.py:19-61](), [src/ollama_deep_researcher/configuration.py:73-76]()

## Configuration Examples

### Basic Setup (.env file)

```bash
# Basic configuration for local development
SEARCH_API=duckduckgo
LLM_PROVIDER=ollama
LOCAL_LLM=llama3.2
MAX_WEB_RESEARCH_LOOPS=3
FETCH_FULL_PAGE=true
```

### Production Setup with API Keys

```bash
# Production configuration with external APIs
SEARCH_API=tavily
TAVILY_API_KEY=tvly-your-api-key-here
LLM_PROVIDER=lmstudio
LOCAL_LLM=qwen_qwq-32b
LMSTUDIO_BASE_URL=http://localhost:1234/v1
MAX_WEB_RESEARCH_LOOPS=5
FETCH_FULL_PAGE=true
USE_TOOL_CALLING=true
```

### Self-hosted SearXNG Setup

```bash
# Configuration for self-hosted search
SEARCH_API=searxng
SEARXNG_URL=http://localhost:8888
LLM_PROVIDER=ollama
LOCAL_LLM=llama3.2
OLLAMA_BASE_URL=http://localhost:11434
```

### Advanced Research Configuration

```bash
# Advanced configuration for detailed research
MAX_WEB_RESEARCH_LOOPS=7
FETCH_FULL_PAGE=true
USE_TOOL_CALLING=true
STRIP_THINKING_TOKENS=false
SEARCH_API=perplexity
PERPLEXITY_API_KEY=pplx-your-api-key-here
```

Sources: [.env.example:1-17]()

## Environment Variable Validation

The system uses Pydantic for configuration validation (`src/ollama_deep_researcher/configuration.py:19`), ensuring that environment variables conform to expected types and constraints. Invalid values will raise validation errors during application startup.

### Type Enforcement

- **Boolean values**: Accepts `true`/`false`, `1`/`0`, `yes`/`no`
- **Integer values**: Must be valid integers (e.g., `MAX_WEB_RESEARCH_LOOPS`)
- **Literal types**: Must match exactly (e.g., `LLM_PROVIDER` must be `"ollama"` or `"lmstudio"`)
- **URL values**: Should be valid HTTP/HTTPS URLs with appropriate ports

### Common Validation Errors

1. **Invalid LLM Provider**: `LLM_PROVIDER` must be exactly `"ollama"` or `"lmstudio"` (`src/ollama_deep_researcher/configuration.py:24-27`)
2. **Invalid Search API**: `SEARCH_API` must be one of `"perplexity"`, `"tavily"`, `"duckduckgo"`, or `"searxng"` (`src/ollama_deep_researcher/configuration.py:9-13`)
3. **Invalid URL Format**: Base URLs must include protocol and valid port numbers
4. **Type Mismatches**: Boolean and integer fields must have valid values

Sources: [src/ollama_deep_researcher/configuration.py:9-61](), [.env.example:1-17]()

---

# Page: LangGraph Configuration

# LangGraph Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langgraph.json](langgraph.json)

</details>



This document explains the LangGraph-specific configuration mechanisms, including the `langgraph.json` manifest file and runtime configuration within LangGraph Studio. For information about environment variables and the `.env` file configuration, see [Environment Variables](#4.1). For broader configuration system architecture, see [Configuration](#4).

## LangGraph Manifest File (`langgraph.json`)

The `langgraph.json` file serves as the primary manifest that defines how LangGraph Studio discovers and runs the Local Deep Researcher application. This file establishes the connection between the LangGraph runtime and the underlying application package code.

### Manifest Structure and Code Mapping

```mermaid
graph TB
    subgraph "Configuration File"
        Manifest["langgraph.json"]
    end
    
    subgraph "Code Entity Space"
        GraphPy["src/ollama_deep_researcher/graph.py"]
        GraphObj["graph"]
        EnvFile[".env"]
        Deps["pyproject.toml"]
    end
    
    Manifest -->|"graphs"| GraphPy
    GraphPy -->|"exports"| GraphObj
    Manifest -->|"env"| EnvFile
    Manifest -->|"dependencies"| Deps
```
Sources: [langgraph.json:1-11]()

The manifest defines several key components mapping runtime definitions to code entities:

| Field | Purpose | Code Entity / Value |
|-------|---------|---------------------|
| `graphs` | Maps graph identifiers to their implementation module and instance | `"ollama_deep_researcher": "./src/ollama_deep_researcher/graph.py:graph"` [langgraph.json:4]() |
| `dependencies` | Specifies package dependencies required by the graph | `["."]` [langgraph.json:8-10]() |
| `env` | Points to the environment variables file | `"./.env"` [langgraph.json:7]() |
| `python_version` | Required Python runtime version | `"3.11"` [langgraph.json:6]() |
| `dockerfile_lines` | Additional Docker build instructions | `[]` [langgraph.json:2]() |

Sources: [langgraph.json:1-11]()

## LangGraph Studio Runtime Configuration

LangGraph Studio provides a web-based configuration interface that allows real-time modification of application settings without requiring environment variable changes or application restarts.

### Configuration Interface Architecture

```mermaid
graph LR
    subgraph "UI Space"
        ConfigTab["Configuration Tab"]
        ThreadView["Thread View"]
    end
    
    subgraph "Code Entity Space"
        RunnableConfig["RunnableConfig"]
        ConfigClass["Configuration"]
        FromRunnable["Configuration.from_runnable_config()"]
        GraphExec["graph execution"]
    end
    
    ConfigTab -->|"updates"| RunnableConfig
    RunnableConfig -->|"passed to"| FromRunnable
    ConfigClass -->|"defines schema"| FromRunnable
    FromRunnable -->|"returns instance"| GraphExec
```
Sources: [README.md:135-141](), [configuration.py:63-81]()

The Studio UI provides direct access to all configurable fields defined in the `Configuration` class, allowing users to modify research behavior dynamically per thread.

Sources: [README.md:135-141](), [configuration.py:63-81]()

## Configuration Priority System

LangGraph Studio implements a three-tier configuration priority system that determines how configuration values are resolved during execution:

```mermaid
flowchart TD
    subgraph "Resolution Flow"
        Start["Start Configuration Resolution"] --> EnvCheck{"Environment Variable Set?"}
        EnvCheck -->|"Yes"| FinalConfig["Use Environment Value"]
        EnvCheck -->|"No"| UICheck{"UI Configuration Set?"}
        UICheck -->|"Yes"| FinalConfig2["Use UI Value"]
        UICheck -->|"No"| Default["Use Default from Configuration Class"]
        Default --> FinalConfig3["Use Default Value"]
    end
```
Sources: [README.md:137-141](), [configuration.py:63-81]()

The priority order ensures that:
1. **Environment variables** (highest priority) - Values from the `.env` file or system environment.
2. **LangGraph UI configuration** (medium priority) - Values set interactively in the Studio configuration tab via `RunnableConfig`.  
3. **Default values** (lowest priority) - Hardcoded defaults defined in the `Configuration` class fields.

Sources: [README.md:137-141](), [configuration.py:63-81]()

## Available Configuration Fields

LangGraph Studio exposes all fields defined in the `Configuration` class through its configuration interface:

### Core Research Parameters

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_web_research_loops` | `int` | `3` | Maximum number of iterative research loops to execute |
| `search_api` | `Literal` | `"duckduckgo"` | Selected web search backend API |
| `fetch_full_page` | `bool` | `True` | Whether to fetch full page contents during search |

Sources: [configuration.py:16-35]()

### LLM Provider Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `llm_provider` | `Literal` | `"ollama"` | LLM provider backend selection |
| `local_llm` | `str` | `"llama3.2"` | Model name identifier |
| `ollama_base_url` | `str` | `"http://localhost:11434/"` | Ollama API endpoint URL |
| `lmstudio_base_url` | `str` | `"http://localhost:1234/v1"` | LMStudio API endpoint URL |

Sources: [configuration.py:36-50]()

### Advanced Options

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `strip_thinking_tokens` | `bool` | `True` | Strip reasoning/thinking tokens from model outputs |
| `use_tool_calling` | `bool` | `False` | Use native tool calling vs JSON extraction mode |

Sources: [configuration.py:51-61]()

## Development Server Integration

The LangGraph development server integrates with the configuration system through the `langgraph dev` command, which executes the following initialization sequence:

1. Loads the `langgraph.json` manifest [langgraph.json:1-11]().
2. Discovers the graph instance at `./src/ollama_deep_researcher/graph.py:graph` [langgraph.json:4]().
3. Reads environment variables from the path specified by `env` (`./.env`) [langgraph.json:7]().
4. Starts the Studio web interface locally.
5. Exposes the configuration schema via `RunnableConfig` for runtime parameter tuning.

Sources: [README.md:95-99](), [README.md:126-134](), [langgraph.json:1-11]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)

</details>



This document covers the deployment architecture and automation processes for the Local Deep Researcher system. It explains how the system is containerized using Docker, automated through GitHub Actions CI/CD pipelines, and distributed as multi-platform container images. For specific Docker configuration details, see [Docker Deployment](#5.1). For CI/CD implementation specifics, see [CI/CD Pipeline](#5.2). For details on development workflows, see [Development Workflows](#5.3).

## Deployment Architecture Overview

The Local Deep Researcher uses a containerized deployment strategy with automated CI/CD processes to ensure consistent deployment across different platforms and environments.

```mermaid
graph TB
    subgraph "Source Code"
        REPO["langchain-ai/local-deep-researcher<br/>GitHub Repository"]
        DOCKERFILE["Dockerfile<br/>Multi-stage build definition"]
        WORKFLOW[".github/workflows/docker-image.yml<br/>CI/CD automation"]
    end
    
    subgraph "Build Process"
        QEMU["QEMU Emulation<br/>Multi-platform support"]
        BUILDX["Docker BuildX<br/>Advanced build features"]
        PLATFORMS["Target Platforms<br/>linux/amd64, linux/arm64"]
    end
    
    subgraph "Container Registry"
        GHCR["ghcr.io<br/>GitHub Container Registry"]
        IMAGES["Container Images<br/>:latest tag"]
        METADATA["Image Metadata<br/>Labels and tags"]
    end
    
    subgraph "Runtime Environment"
        CONTAINER["Docker Container<br/>Port 2024 exposed"]
        LANGGRAPH["langgraph dev server<br/>0.0.0.0:2024"]
        OLLAMA_URL["OLLAMA_BASE_URL<br/>http://localhost:11434/"]
    end
    
    REPO --> DOCKERFILE
    REPO --> WORKFLOW
    WORKFLOW --> QEMU
    WORKFLOW --> BUILDX
    BUILDX --> PLATFORMS
    PLATFORMS --> GHCR
    GHCR --> IMAGES
    IMAGES --> METADATA
    IMAGES --> CONTAINER
    CONTAINER --> LANGGRAPH
    CONTAINER --> OLLAMA_URL
```

Sources: [Dockerfile:1-39]()

## Container Build Strategy

The system uses a sophisticated Docker build process that leverages modern containerization practices and multi-platform support.

```mermaid
graph LR
    subgraph "Base Image"
        PYTHON["python:3.11-slim<br/>Debian-based runtime"]
        BUILDPLATFORM["--platform=$BUILDPLATFORM<br/>Cross-compilation support"]
    end
    
    subgraph "Build Dependencies"
        APT_DEPS["System packages<br/>curl, ca-certificates<br/>build-essential, python3-dev<br/>libssl-dev, libffi-dev<br/>rustc, cargo"]
        UV_INSTALL["uv package manager<br/>pip install uv"]
        PATH_ENV["PATH environment<br/>/root/.local/bin"]
    end
    
    subgraph "Application Setup"
        COPY_CODE["COPY . /app<br/>Repository content"]
        ENV_VARS["Environment Variables<br/>OLLAMA_BASE_URL"]
        EXPOSE_PORT["EXPOSE 2024<br/>LangGraph dev server"]
    end
    
    subgraph "Runtime Command"
        UVX_CMD["uvx command<br/>--refresh --from langgraph-cli[inmem]<br/>--with-editable . --python 3.11<br/>langgraph dev --host 0.0.0.0"]
    end
    
    PYTHON --> BUILDPLATFORM
    BUILDPLATFORM --> APT_DEPS
    APT_DEPS --> UV_INSTALL
    UV_INSTALL --> PATH_ENV
    PATH_ENV --> COPY_CODE
    COPY_CODE --> ENV_VARS
    ENV_VARS --> EXPOSE_PORT
    EXPOSE_PORT --> UVX_CMD
```

Sources: [Dockerfile:1-39]()

## CI/CD Pipeline Structure

The GitHub Actions workflow provides automated building and publishing of container images with comprehensive multi-platform support.

| Pipeline Stage | Purpose | Key Actions |
|---|---|---|
| **Checkout** | Source code retrieval | `actions/checkout@v4` |
| **Multi-platform Setup** | Cross-architecture build preparation | `docker/setup-qemu-action@v3`, `docker/setup-buildx-action@v3` |
| **Authentication** | Registry access | `docker/login-action@v3` with `ghcr.io` |
| **Metadata Extraction** | Image tagging and labeling | `docker/metadata-action@v5` |
| **Build and Push** | Container creation and publication | `docker/build-push-action@v5` |

The workflow triggers on pushes to the `main` branch and pull requests, ensuring continuous integration and delivery.

Sources: [Dockerfile:1-39]()

## Multi-Platform Support

The deployment system builds container images for multiple CPU architectures to ensure broad compatibility:

```mermaid
graph TB
    subgraph "Build Configuration"
        QEMU_SETUP["docker/setup-qemu-action@v3<br/>Emulation layer setup"]
        BUILDX_SETUP["docker/setup-buildx-action@v3<br/>Advanced build features"]
    end
    
    subgraph "Target Platforms"
        AMD64["linux/amd64<br/>x86_64 processors"]
        ARM64["linux/arm64<br/>ARM processors (Apple Silicon, etc.)"]
    end
    
    subgraph "Build Process"
        CONTEXT["Build context: .<br/>Current directory"]
        PLATFORMS_FLAG["platforms: linux/amd64,linux/arm64<br/>Multi-arch specification"]
        PUSH_FLAG["push: true<br/>Automatic registry push"]
    end
    
    subgraph "Output"
        REGISTRY_IMAGE["ghcr.io/langchain-ai/local-deep-researcher:latest<br/>Multi-platform manifest"]
    end
    
    QEMU_SETUP --> AMD64
    QEMU_SETUP --> ARM64
    BUILDX_SETUP --> AMD64
    BUILDX_SETUP --> ARM64
    AMD64 --> CONTEXT
    ARM64 --> CONTEXT
    CONTEXT --> PLATFORMS_FLAG
    PLATFORMS_FLAG --> PUSH_FLAG
    PUSH_FLAG --> REGISTRY_IMAGE
```

Sources: [Dockerfile:1-39]()

## Runtime Configuration

The container deployment includes several key configuration elements that ensure proper system operation:

### Environment Variables
- `OLLAMA_BASE_URL`: Set to `http://localhost:11434/` by default, configuring the expected Ollama service endpoint [Dockerfile:25]()
- `PATH`: Extended to include `/root/.local/bin` for `uv` package manager access [Dockerfile:18]()

### Port Exposure
- Port `2024`: Exposed for the LangGraph development server interface [Dockerfile:28]()
- Host binding: `0.0.0.0` ensures the service is accessible from outside the container [Dockerfile:38]()

### Command Structure
The container runs using the `uvx` command with specific parameters [Dockerfile:32-38]():
- `--refresh`: Ensures fresh package installation [Dockerfile:33]()
- `--from "langgraph-cli[inmem]"`: Specifies the LangGraph CLI with in-memory backend [Dockerfile:34]()
- `--with-editable .`: Includes the current directory as an editable package [Dockerfile:35]()
- `--python 3.11`: Enforces Python version compatibility [Dockerfile:36]()
- `langgraph dev --host 0.0.0.0`: Starts the development server with external access [Dockerfile:37-38]()

Sources: [Dockerfile:1-39]()

## Service Dependencies

The deployment architecture assumes certain external services are available:

### Required External Services
- **Ollama Service**: Expected at `localhost:11434` for local LLM inference [Dockerfile:25]()
- **Search APIs**: Various web search services (configured via environment variables)
- **Container Registry**: GitHub Container Registry for image distribution

### Network Configuration
The container exposes port 2024 and expects to communicate with external services on standard ports. The default configuration assumes Ollama is running on the same host or accessible via `localhost:11434` [Dockerfile:25-28]().

Sources: [Dockerfile:25-28]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)

</details>



This document provides detailed instructions for deploying Local Deep Researcher using Docker. It covers building and running the Docker container, configuring environment variables, and accessing the containerized application through the LangGraph Studio UI.

The Docker deployment described here containerizes the LangGraph Studio and `ollama_deep_researcher` Python package [Dockerfile:35-38]() while connecting to external LLM and search services [Dockerfile:25](). For general deployment options beyond Docker, see [Deployment](#5).

## Docker Architecture Overview

The Docker deployment packages the `langgraph dev` server and Python package dependencies while connecting to external LLM and search services.

Docker Container Runtime Architecture
```mermaid
graph TD
    subgraph "Host System"
        Browser["Web Browser"] -->|"https://smith.langchain.com/studio"| StudioUI["LangGraph Studio UI"]
        StudioUI -->|"baseUrl=http://127.0.0.1:2024"| ContainerPort["Container Port 2024"]
    end
    
    subgraph "Docker Container: local-deep-researcher"
        ContainerPort -->|"EXPOSE 2024"| UvxCmd["uvx --from langgraph-cli[inmem]<br/>langgraph dev --host 0.0.0.0"]
        UvxCmd -->|"Loads"| LangGraphCLI["LangGraph CLI Server"]
        LangGraphCLI -->|"Serves from langgraph.json"| GraphPy["graph.py StateGraph"]
    end
    
    subgraph "External Services (Host Network)"
        OllamaService["Ollama Service<br/>host.docker.internal:11434"]
        LMStudioService["LMStudio API<br/>host.docker.internal:1234"]
        SearchAPIs["Search APIs<br/>(duckduckgo_search, tavily, perplexity, searxng)"]
    end
    
    GraphPy -->|"ollama_base_url"| OllamaService
    GraphPy -->|"lmstudio_base_url"| LMStudioService
    GraphPy -->|"search_api selection"| SearchAPIs
    
    subgraph "Configuration Sources"
        DockerEnvVars["Docker Environment Variables<br/>-e LLM_PROVIDER=ollama"]
        DockerfileENV["Dockerfile ENV<br/>OLLAMA_BASE_URL"]
    end
    
    DockerEnvVars -->|"Highest Priority"| GraphPy
    DockerfileENV -->|"Medium Priority"| GraphPy
```

Sources: [Dockerfile:1-39]()

## Docker Image Structure

The `Dockerfile` creates a multi-layer image optimized for running the `langgraph dev` server with the research assistant [Dockerfile:1-39]().

Docker Image Layers and Components
```mermaid
classDiagram
    class DockerfileStructure {
        +FROM "python:3.11-slim"
        +WORKDIR "/app"
        +RUN "apt-get install build deps"
        +RUN "pip install uv"
        +COPY ". /app"
        +ENV "OLLAMA_BASE_URL=http://localhost:11434/"
        +EXPOSE "2024"
        +CMD "uvx langgraph dev --host 0.0.0.0"
    }
    
    class SystemDependencies {
        +curl
        +ca_certificates
        +build_essential
        +python3_dev
        +libssl_dev
        +libffi_dev
        +rustc
        +cargo
    }
    
    class PythonPackages {
        +uv "package manager"
        +langgraph_cli_inmem "from uvx command"
        +ollama_deep_researcher "via --with-editable ."
    }
    
    class RuntimeConfiguration {
        +OLLAMA_BASE_URL "http://localhost:11434/"
        +PORT "2024"
        +HOST "0.0.0.0"
        +PATH "/root/.local/bin:${PATH}"
    }
    
    DockerfileStructure --> SystemDependencies : "installs via apt-get"
    DockerfileStructure --> PythonPackages : "installs via uv/uvx"
    DockerfileStructure --> RuntimeConfiguration : "configures environment"
```

Sources: [Dockerfile:1-39]()

## Prerequisites

Before proceeding with Docker deployment, ensure you have:

1. Docker installed on your system
2. An LLM provider (Ollama or LMStudio) running and accessible from your Docker host
3. API keys for any non-default search providers (if using Tavily, Perplexity, or other services that require authentication)

The Docker container requires external access to an LLM provider:
- **Ollama**: Must be running and accessible from the Docker container (typically at `http://host.docker.internal:11434` [Dockerfile:25]())
- **LMStudio**: Must be running with the OpenAI-compatible API enabled (typically at `http://host.docker.internal:1234/v1`)

Sources: [Dockerfile:25]()

## Dockerfile Structure and Multi-Platform Support

The Dockerfile uses the `--platform=$BUILDPLATFORM` argument for multi-architecture builds, allowing the same image to run on different CPU architectures [Dockerfile:1-1]() and supporting environments via `uv` [Dockerfile:17-18]().

Dockerfile Build Stages and Components
```mermaid
graph TD
    subgraph "Dockerfile Build Process"
        FROM_ARG["FROM --platform=$BUILDPLATFORM<br/>python:3.11-slim"]
        WORKDIR_CMD["WORKDIR /app"]
        APT_INSTALL["RUN apt-get update && apt-get install<br/>curl ca-certificates build-essential<br/>python3-dev libssl-dev libffi-dev<br/>rustc cargo"]
        UV_INSTALL["RUN pip install uv<br/>ENV PATH=/root/.local/bin:$PATH"]
        COPY_APP["COPY . /app"]
        ENV_OLLAMA["ENV OLLAMA_BASE_URL=http://localhost:11434/"]
        EXPOSE_PORT["EXPOSE 2024"]
        CMD_UVX["CMD uvx --refresh --from langgraph-cli[inmem]<br/>--with-editable . --python 3.11<br/>langgraph dev --host 0.0.0.0"]
    end
    
    subgraph "System Dependencies"
        SystemDeps["curl, ca-certificates<br/>build-essential, python3-dev<br/>libssl-dev, libffi-dev<br/>rustc, cargo"]
    end
    
    subgraph "Python Package Management"
        UvManager["uv package manager"]
        LangGraphCLI["langgraph-cli[inmem] via uvx"]
        EditableInstall["--with-editable . installs<br/>ollama_deep_researcher package"]
    end
    
    subgraph "Runtime Configuration"
        PortExpose["Port 2024 exposed"]
        HostBinding["--host 0.0.0.0 for container access"]
        OllamaDefault["Default OLLAMA_BASE_URL"]
    end
    
    FROM_ARG --> WORKDIR_CMD
    WORKDIR_CMD --> APT_INSTALL
    APT_INSTALL --> SystemDeps
    APT_INSTALL --> UV_INSTALL
    UV_INSTALL --> UvManager
    UV_INSTALL --> COPY_APP
    COPY_APP --> ENV_OLLAMA
    ENV_OLLAMA --> EXPOSE_PORT
    EXPOSE_PORT --> CMD_UVX
    CMD_UVX --> LangGraphCLI
    CMD_UVX --> EditableInstall
    CMD_UVX --> PortExpose
    CMD_UVX --> HostBinding
    ENV_OLLAMA --> OllamaDefault
```

Sources: [Dockerfile:1-39]()

## Building the Docker Image

### Local Build

To build the Docker image locally:

1. Clone the repository and navigate to the root directory.
2. Build the Docker image:
   ```bash
   docker build -t local-deep-researcher .
   ```

### Multi-Platform Build

For multi-platform support:

```bash
docker buildx build --platform linux/amd64,linux/arm64 -t local-deep-researcher .
```

### Build Process Details

The build process executes these key steps:

| Build Stage | Action | Files/Commands Involved |
|-------------|--------|------------------------|
| Base Image | Pull Python 3.11 slim image with platform argument | `FROM --platform=$BUILDPLATFORM python:3.11-slim` [Dockerfile:1-1]() |
| System Dependencies | Install build tools, python dev headers, and rust/cargo | `apt-get install curl ca-certificates build-essential python3-dev libssl-dev libffi-dev rustc cargo` [Dockerfile:5-13]() |
| Package Manager | Install `uv` via pip and configure `PATH` | `pip install uv` [Dockerfile:17-18]() |
| Application Code | Copy repository contents into workspace | `COPY . /app` [Dockerfile:21-21]() |
| Default Config | Set default Ollama base URL environment variable | `ENV OLLAMA_BASE_URL="http://localhost:11434/"` [Dockerfile:25-25]() |
| Port Exposure | Expose LangGraph dev server port | `EXPOSE 2024` [Dockerfile:28-28]() |
| Entry Point | Configure `uvx` command for `langgraph dev` execution | `CMD ["uvx", "--refresh", "--from", "langgraph-cli[inmem]", "--with-editable", ".", "--python", "3.11", "langgraph", "dev", "--host", "0.0.0.0"]` [Dockerfile:32-39]() |

Sources: [Dockerfile:1-39]()

## Running the Docker Container

After building the image, run the container with appropriate environment variables to configure the application.

### Basic Run Command

```bash
docker run --rm -it -p 2024:2024 local-deep-researcher
```

### Environment Variable Configuration

For full functionality, provide environment variables for LLM provider connection, search API selection, and research configuration.

Example with comprehensive configuration:

```bash
docker run --rm -it -p 2024:2024 \
  -e SEARCH_API="tavily" \
  -e TAVILY_API_KEY="tvly-***YOUR_KEY_HERE***" \
  -e LLM_PROVIDER="ollama" \
  -e OLLAMA_BASE_URL="http://host.docker.internal:11434/" \
  -e LOCAL_LLM="llama3.2" \
  -e MAX_WEB_RESEARCH_LOOPS="3" \
  local-deep-researcher
```

**Note**: The `host.docker.internal` hostname allows Docker containers to access services running on the Docker host. This is essential for connecting to Ollama or LMStudio running outside the container.

Sources: [Dockerfile:25-25]()

## Accessing the LangGraph Studio UI

When running the Docker container, access the UI at:
```
https://smith.langchain.com/studio/thread?baseUrl=http://127.0.0.1:2024
```

The container binds to `0.0.0.0:2024` internally (via `--host 0.0.0.0` in the CMD) [Dockerfile:39-39], but you must access it through `127.0.0.1:2024` from your host browser.

Sources: [Dockerfile:32-39]()

## Common Configurations

### Different LLM Providers

#### Ollama Configuration
```bash
docker run --rm -it -p 2024:2024 \
  -e LLM_PROVIDER="ollama" \
  -e OLLAMA_BASE_URL="http://host.docker.internal:11434/" \
  -e LOCAL_LLM="llama3.2" \
  local-deep-researcher
```

#### LMStudio Configuration
```bash
docker run --rm -it -p 2024:2024 \
  -e LLM_PROVIDER="lmstudio" \
  -e LMSTUDIO_BASE_URL="http://host.docker.internal:1234/v1" \
  -e LOCAL_LLM="qwen_qwq-32b" \
  local-deep-researcher
```

Sources: [Dockerfile:1-39]()

Sources: [Dockerfile:1-39]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)

</details>



This document covers the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented using GitHub Actions. The pipeline automates Docker image building, multi-platform compilation, and publishing to GitHub Container Registry for the Local Deep Researcher system.

For information about Docker container configuration and local deployment, see [Docker Deployment](#5.1). For additional development automation workflows, see [Development Workflows](#5.3).

## Overview

The CI/CD pipeline is implemented as a single GitHub Actions workflow that provides automated Docker image builds with multi-platform support. The pipeline ensures consistent, reproducible deployments across different architectures while maintaining security best practices for registry authentication.

**Pipeline Components:**
| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Trigger System | Automated builds on code changes | Push/PR to main branch |
| Multi-Platform Builder | Cross-architecture compilation | Docker Buildx with QEMU |
| Container Registry | Image distribution | GitHub Container Registry (ghcr.io) |
| Security Layer | Registry authentication | GitHub token-based auth |

Sources: [.github/workflows/docker-image.yml:1-63]()

## Workflow Architecture

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request to main"]
    end
    
    subgraph "GitHub Actions Runner"
        CHECKOUT["actions/checkout@v4"]
        QEMU["docker/setup-qemu-action@v3"]
        BUILDX["docker/setup-buildx-action@v3"]
        LOGIN["docker/login-action@v3"]
        META["docker/metadata-action@v5"]
        BUILD["docker/build-push-action@v5"]
    end
    
    subgraph "Build Platforms"
        AMD64["linux/amd64"]
        ARM64["linux/arm64"]
    end
    
    subgraph "Registry Output"
        GHCR["ghcr.io/langchain-ai/local-deep-researcher:latest"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    CHECKOUT --> QEMU
    QEMU --> BUILDX
    BUILDX --> LOGIN
    LOGIN --> META
    META --> BUILD
    
    BUILD --> AMD64
    BUILD --> ARM64
    
    AMD64 --> GHCR
    ARM64 --> GHCR
```

The workflow implements a linear pipeline where each step depends on the successful completion of the previous step. The multi-platform build process runs in parallel for different architectures before combining results into a single manifest.

Sources: [.github/workflows/docker-image.yml:15-63]()

## Multi-Platform Build Configuration

```mermaid
graph TB
    subgraph "Build Environment Setup"
        UBUNTU["ubuntu-latest runner"]
        QEMU_SETUP["Set up QEMU<br/>docker/setup-qemu-action@v3"]
        BUILDX_SETUP["Setup Docker buildx<br/>docker/setup-buildx-action@v3"]
    end
    
    subgraph "Platform Targets"
        PLATFORMS["platforms: linux/amd64,linux/arm64"]
    end
    
    subgraph "Build Process"
        CONTEXT["context: ."]
        DOCKERFILE["Dockerfile"]
        MULTI_ARCH["Multi-arch manifest"]
    end
    
    subgraph "Registry Publishing"
        REGISTRY_VAR["REGISTRY: ghcr.io"]
        IMAGE_NAME_VAR["IMAGE_NAME: github.repository"]
        TAGS["tags: latest"]
    end
    
    UBUNTU --> QEMU_SETUP
    QEMU_SETUP --> BUILDX_SETUP
    BUILDX_SETUP --> PLATFORMS
    
    PLATFORMS --> CONTEXT
    CONTEXT --> DOCKERFILE
    DOCKERFILE --> MULTI_ARCH
    
    MULTI_ARCH --> REGISTRY_VAR
    REGISTRY_VAR --> IMAGE_NAME_VAR
    IMAGE_NAME_VAR --> TAGS
```

The pipeline uses Docker Buildx with QEMU emulation to enable cross-platform builds from x86_64 runners. This allows the single workflow to produce images compatible with both Intel/AMD and ARM-based systems.

Sources: [.github/workflows/docker-image.yml:23-32](), [.github/workflows/docker-image.yml:56-62]()

## Environment and Security Configuration

The workflow uses several environment variables and security mechanisms to manage registry access and image naming:

**Environment Variables:**
| Variable | Value | Purpose |
|----------|--------|---------|
| `REGISTRY` | `ghcr.io` | GitHub Container Registry endpoint |
| `IMAGE_NAME` | `${{ github.repository }}` | Dynamic image naming based on repo |

**Authentication Flow:**
```mermaid
sequenceDiagram
    participant W as "GitHub Workflow"
    participant R as "ghcr.io Registry"
    participant T as "GH_TOKEN Secret"
    
    W->>T: Request authentication token
    T-->>W: Return GH_TOKEN value
    W->>R: Login with github.actor username
    W->>R: Authenticate with GH_TOKEN
    R-->>W: Authentication successful
    W->>R: Push Docker image
```

The authentication uses the `GH_TOKEN` secret with the `github.actor` username, providing secure access to the GitHub Container Registry without exposing credentials in the workflow file.

Sources: [.github/workflows/docker-image.yml:9-13](), [.github/workflows/docker-image.yml:36-41]()

## Build Triggers and Conditional Logic

The workflow implements intelligent triggering and conditional publishing logic:

**Trigger Configuration:**
```yaml
on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]
```

**Publishing Logic:**
- **Push to main**: Builds and pushes images to registry
- **Pull Request**: Builds images for validation but does not push
- **Other branches**: No workflow execution

This approach ensures that only validated code from the main branch results in published images, while still providing build verification for pull requests.

**Build Steps Breakdown:**
| Step | Action | Conditional Logic |
|------|--------|------------------|
| Repository Checkout | `actions/checkout@v4` | Always |
| QEMU Setup | `docker/setup-qemu-action@v3` | Always |
| Buildx Setup | `docker/setup-buildx-action@v3` | Always |
| Registry Login | `docker/login-action@v3` | Always |
| Metadata Extraction | `docker/metadata-action@v5` | Always |
| Build and Push | `docker/build-push-action@v5` | Push: true (always) |

Sources: [.github/workflows/docker-image.yml:3-7](), [.github/workflows/docker-image.yml:53-62]()

## Image Tagging and Metadata

The pipeline uses the `docker/metadata-action@v5` to automatically generate appropriate tags and labels for the Docker images:

**Tagging Strategy:**
- **Latest tag**: Always applied to images from main branch
- **Dynamic tags**: Generated based on Git metadata
- **Labels**: Extracted from repository metadata for image annotation

**Registry Output:**
- **Image Location**: `ghcr.io/langchain-ai/local-deep-researcher:latest`
- **Multi-platform**: Single manifest supporting multiple architectures
- **Public Access**: Images are publicly accessible from GitHub Container Registry

The metadata extraction step ensures consistent labeling and provides traceability from deployed images back to specific commits and builds.

Sources: [.github/workflows/docker-image.yml:43-49](), [.github/workflows/docker-image.yml:60-62]()

---

# Page: Development Workflows

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)

</details>



## Purpose and Scope

This page covers the AI-assisted development workflows implemented through GitHub Actions in the Local Deep Researcher project. These workflows provide automated code review and interactive development assistance using Claude AI. For information about the main CI/CD deployment pipeline, see [CI/CD Pipeline](#5.2).

Sources: [.github/workflows/claude-code-review.yml:1-78](), [.github/workflows/claude.yml:1-64]()

## Workflow Architecture Overview

The development workflow system consists of two GitHub Actions workflows that integrate Claude AI into the development process. The system maps high-level development tasks (Natural Language Space) directly to concrete workflow files and GitHub Actions entities (Code Entity Space).

```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        PR_Review["Automated Pull Request Review"]
        Interactive_Help["Interactive Developer Assistance"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        ReviewWorkflow[".github/workflows/claude-code-review.yml"]
        InteractiveWorkflow[".github/workflows/claude.yml"]
        ClaudeAction["anthropics/claude-code-action@beta"]
        ApiKey["secrets.ANTHROPIC_API_KEY"]
    end

    PR_Review --> ReviewWorkflow
    Interactive_Help --> InteractiveWorkflow
    ReviewWorkflow --> ClaudeAction
    InteractiveWorkflow --> ClaudeAction
    ClaudeAction --> ApiKey
```

**Sources:** [.github/workflows/claude-code-review.yml:1-78](), [.github/workflows/claude.yml:1-64]()

## Automated Code Review Workflow

The automated code review workflow provides immediate feedback on all pull requests without requiring manual intervention, utilizing a direct prompt to evaluate code quality, security, and performance.

### Workflow Configuration

| Setting | Value | Code Pointer |
|---------|-------|--------------|
| **Trigger** | `pull_request: [opened, synchronize]` | [.github/workflows/claude-code-review.yml:4-5]() |
| **Runner** | `ubuntu-latest` | [.github/workflows/claude-code-review.yml:21]() |
| **Action** | `anthropics/claude-code-action@beta` | [.github/workflows/claude-code-review.yml:36]() |
| **Permissions** | `contents: read`, `pull-requests: read`, `issues: read`, `id-token: write` | [.github/workflows/claude-code-review.yml:22-26]() |

Sources: [.github/workflows/claude-code-review.yml:1-39]()

### Review Focus Areas

The automated review configuration (`[path/to/file:.github/workflows/claude-code-review.yml:44-52]()`) directs the Claude action to analyze specific dimensions of code changes:

```mermaid
graph TB
    subgraph Natural_Language_Analysis["Analysis Dimensions"]
        Quality["Code Quality and Best Practices"]
        Bugs["Potential Bugs or Issues"]
        Performance["Performance Considerations"]
        Security["Security Concerns"]
        Tests["Test Coverage"]
    end

    subgraph Code_Execution["Workflow Execution"]
        ReviewStep["Run Claude Code Review step"]
        DirectPrompt["direct_prompt parameter"]
    end

    ReviewStep --> DirectPrompt
    DirectPrompt --> Quality
    DirectPrompt --> Bugs
    DirectPrompt --> Performance
    DirectPrompt --> Security
    DirectPrompt --> Tests
```

**Sources:** [.github/workflows/claude-code-review.yml:44-52]()

## Interactive AI Assistant Workflow

The interactive workflow provides on-demand AI assistance through GitHub comments and issues when developers interact with `@claude`.

### Trigger Mechanisms

The interactive workflow bridges natural language mentions in comments or issues to execution logic within the workflow file.

```mermaid
graph TB
    subgraph Natural_Language_Triggers["Natural Language Triggers"]
        CommentMention["Comment containing '@claude'"]
        IssueMention["Issue body/title with '@claude'"]
        ReviewComment["PR review comment with '@claude'"]
    end

    subgraph Code_Trigger_Logic["Code Entity Space"]
        WorkflowFile[".github/workflows/claude.yml"]
        EventFilter["if: contains(github.event...body, '@claude')"]
        ActionExec["anthropics/claude-code-action@beta"]
    end

    CommentMention --> EventFilter
    IssueMention --> EventFilter
    ReviewComment --> EventFilter
    EventFilter --> WorkflowFile
    WorkflowFile --> ActionExec
```

**Sources:** [.github/workflows/claude.yml:4-20]()

### Enhanced Permissions

The interactive workflow includes additional permissions to provide comprehensive assistance, such as reading CI results on pull requests:

| Permission | Purpose | Code Pointer |
|------------|---------|--------------|
| `contents: read` | Access repository content | [.github/workflows/claude.yml:22]() |
| `pull-requests: read` | Read PR information | [.github/workflows/claude.yml:23]() |
| `issues: read` | Access issue details | [.github/workflows/claude.yml:24]() |
| `id-token: write` | Authentication | [.github/workflows/claude.yml:25]() |
| `actions: read` | Read CI results for context | [.github/workflows/claude.yml:26]() |

Sources: [.github/workflows/claude.yml:21-26]()

## Security Considerations

Both workflows implement strict security practices:
- **API Key Isolation**: The Anthropic API key is securely referenced via GitHub Secrets (`${{ secrets.ANTHROPIC_API_KEY }}`) [.github/workflows/claude-code-review.yml:38](), [.github/workflows/claude.yml:37]().
- **Scoped Permissions**: Each workflow requests only the permissions necessary for execution, limiting attack surfaces.
- **Controlled Execution**: Code review and interactive execution are constrained to the defined action boundaries without arbitrary unverified command execution.

Sources: [.github/workflows/claude-code-review.yml:22-26](), [.github/workflows/claude.yml:21-26]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides practical guidance for setting up and using the Local Deep Researcher system. It covers the core setup workflows, configuration hierarchy, and runtime execution environments. 

For step-by-step installation instructions, see [Quick Start](#6.1). For detailed configuration options for customizing LLM providers, search APIs, and research parameters, see [Advanced Configuration](#6.2).

## Setup Overview

The system requires configuring environment variables, selecting an LLM provider (such as Ollama or LMStudio), choosing a search API, and launching the application via LangGraph Studio or Docker. 

Diagram: Setup Workflow to Code Entities
```mermaid
flowchart TD
    START["UserInitiatesSetup"] --> ENV["ConfigureEnvironment\n.env"]
    ENV --> LLM["ChooseLLMProvider\n(ollama/lmstudio)"]
    LLM --> SEARCH["ChooseSearchAPI\n(duckduckgo/tavily/perplexity/searxng)"]
    SEARCH --> RUNTIME["LaunchRuntime\nlanggraph dev / Docker"]
    RUNTIME --> STUDIO["LangGraphStudio\nport:2024"]
```
Sources: [README.md:16-116]()

## Configuration Hierarchy

The system implements a three-tier configuration priority system managed by the `Configuration` class. Environment variables override UI settings, which in turn override code defaults defined in `configuration.py`.

Diagram: Configuration Priority Mapping to Code
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ENV_VARS["EnvironmentVariables\n(.env)"]
        UI_CONFIG["LangGraphStudioUI\n(ConfigurationTab)"]
        DEFAULTS["CodeDefaults"]
    end
    
    subgraph "CodeEntitySpace"
        DOTENV["python-dotenv\n(langgraph.json)"]
        CONFIG_CLASS["Configuration\n(configuration.py)"]
        GRAPH_STATE["SummaryState\n(state.py)"]
    end
    
    ENV_VARS -->|"HighestPriority"| CONFIG_CLASS
    UI_CONFIG -->|"MediumPriority"| CONFIG_CLASS
    DEFAULTS -->|"LowestPriority"| CONFIG_CLASS
    
    DOTENV --> ENV_VARS
    CONFIG_CLASS --> GRAPH_STATE
```
Sources: [README.md:24-40](), [README.md:129-135]()

## Quick Start Summary

To get the system running quickly with default settings, clone the repository, configure your environment file, and launch the development server [README.md:18-116](). For complete step-by-step installation instructions across macOS and Windows, see [Quick Start](#6.1).

| Step | Action | Description |
|------|--------|-------------|
| 1 | Clone Repository | `git clone https://github.com/langchain-ai/local-deep-researcher.git` [README.md:18-22]() |
| 2 | Configure `.env` | Copy `.env.example` to `.env` and adjust settings [README.md:24-27]() |
| 3 | Start LLM Service | Run Ollama (`ollama pull deepseek-r1:8b`) or LMStudio [README.md:29-64]() |
| 4 | Launch Server | Run `uvx ... langgraph dev` or `langgraph dev` [README.md:87-116]() |

Sources: [README.md:18-116]()

## Advanced Configuration Summary

The system supports extensive customization of its underlying components through environment variables and runtime settings. For detailed configuration options regarding model providers, search tools, and research depth (`MAX_WEB_RESEARCH_LOOPS`), see [Advanced Configuration](#6.2).

Diagram: Component Architecture Mapping
```mermaid
graph LR
    subgraph "ComponentSpace"
        LLM_PROVIDER["LLMProvider\n(Ollama/LMStudio)"]
        SEARCH_API["SearchAPI\n(DuckDuckGo/Tavily/Perplexity/SearXNG)"]
    end
    
    subgraph "CodeEntitySpace"
        CONFIG_PARSER["Configuration\n(configuration.py)"]
        GRAPH_EXEC["StateGraph\n(graph.py)"]
        UTILS["SearchUtils\n(utils.py)"]
    end
    
    LLM_PROVIDER --> CONFIG_PARSER
    SEARCH_API --> CONFIG_PARSER
    CONFIG_PARSER --> GRAPH_EXEC
    GRAPH_EXEC --> UTILS
```
Sources: [README.md:29-75]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides step-by-step instructions for getting the Local Deep Researcher system running quickly with default settings. It covers initial environment setup, configuring local LLM providers (Ollama or LMStudio), selecting web search tools, launching the LangGraph server, and executing your first research task.

For deep architectural details, see [System Architecture](#2). For advanced parameter tuning, see [Advanced Configuration](#6.2).

---

## Prerequisites and Installation

To set up the repository and environment locally, ensure you have Python 3.11+, Git, and a local LLM runtime ([Ollama](https://ollama.com/) or [LMStudio](https://lmstudio.ai/)) installed.

```bash
git clone https://github.com/langchain-ai/local-deep-researcher.git
cd local-deep-researcher
cp .env.example .env
```

The system automatically loads configuration variables from the `.env` file via `python-dotenv`, as dictated by `langgraph.json` [langgraph.json:1-10]().

Sources: [README.md:18-28](), [langgraph.json:1-10]()

---

## LLM Provider Configuration

The application delegates model interactions to either Ollama or LMStudio. The `Configuration` class manages these parameters, respecting a strict priority hierarchy: environment variables override LangGraph UI configurations, which in turn override defaults defined in code.

### Option 1: Ollama Setup

1. Install and run [Ollama](https://ollama.com/download) [README.md:31]().
2. Pull a local model [README.md:33]():
   ```shell
   ollama pull deepseek-r1:8b
   ```
3. Set the variables in your `.env` file [README.md:38-44]():
   ```shell
   LLM_PROVIDER=ollama
    OLLAMA_BASE_URL="http://localhost:11434"
    LOCAL_LLM=deepseek-r1:8b
   ```

### Option 2: LMStudio Setup

1. Start LMStudio and load your model (e.g., `qwen_qwq-32b`) [README.md:52]().
2. Launch the local OpenAI-compatible server at `http://localhost:1234/v1` [README.md:53-55]().
3. Update `.env` [README.md:61-64]():
   ```shell
   LLM_PROVIDER=lmstudio
   LOCAL_LLM=qwen_qwq-32b
   LMSTUDIO_BASE_URL=http://localhost:1234/v1
   ```

### Configuration Resolution Architecture

Title: "Configuration Resolution Mapping"
```mermaid
graph TD
    Env["Environment Variables<br/>.env"] --> ConfClass["Configuration class<br/>src/local_deep_researcher/configuration.py"]
    UI["LangGraph Studio UI<br/>Runtime Config"] --> ConfClass
    Defaults["Default Fallbacks<br/>src/local_deep_researcher/configuration.py"] --> ConfClass
    
    ConfClass --> Resolved["Resolved Parameters<br/>• llm_provider<br/>• local_llm<br/>• ollama_base_url<br/>• search_api"]
    
    Resolved --> OllamaClient["Ollama Client<br/>ollama provider"]
    Resolved --> LMStudioClient["LMStudio Client<br/>openai-compatible provider"]
    Resolved --> SearchLayer["Search Abstraction<br/>src/local_deep_researcher/utils.py"]
```

Sources: [README.md:29-64]()

---

## Search Provider Configuration

By default, the system uses DuckDuckGo, which requires no API key [README.md:68](). Alternatively, you can configure Tavily, Perplexity, or SearXNG in `.env`.

| Provider | Key Required | Configuration Variables |
|----------|--------------|-------------------------|
| DuckDuckGo | No | `SEARCH_API=duckduckgo`, `FETCH_FULL_PAGE=false` [README.md:70-74]() |
| Tavily | Yes | `SEARCH_API=tavily`, `TAVILY_API_KEY=xxx` [README.md:71]() |
| Perplexity | Yes | `SEARCH_API=perplexity`, `PERPLEXITY_API_KEY=xxx` [README.md:72]() |
| SearXNG | Self-Hosted URL | `SEARCH_API=searxng`, `SEARXNG_URL=xxx` [README.md:68]() |

Sources: [README.md:66-76]()

---

## Running the System

### Virtual Environment & Server Launch

For macOS/Linux using `uv`:
```bash
python -m venv .venv
source .venv/bin/activate
curl -LsSf https://astral.sh/uv/install.sh | sh
uvx --refresh --from "langgraph-cli[inmem]" --with-editable . --python 3.11 langgraph dev
```

For Windows:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
pip install -U "langgraph-cli[inmem]"
langgraph dev
```

Upon successful startup, the console displays endpoints [README.md:120-128]():
```text
Ready!
API: http://127.0.0.1:2024
Docs: http://127.0.0.1:2024/docs
LangGraph Studio Web UI: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

Sources: [README.md:77-128]()

---

## Executing Your First Research Task

Open the LangGraph Studio UI URL in your browser (Firefox is recommended for best compatibility) [README.md:127, 150](). Navigate to the thread tab, provide a research topic, and execute the workflow.

### Research Workflow and Code Entities

Title: "Research Workflow to Code Entity Mapping"
```mermaid
graph TD
    UserTopic["Natural Language Topic<br/>User Input"] --> InitState["Initialize State<br/>SummaryState<br/>src/local_deep_researcher/state.py"]
    
    InitState --> QGen["Generate Query<br/>query_generator()<br/>src/local_deep_researcher/prompts.py"]
    QGen --> Search["Execute Search<br/>web_search()<br/>src/local_deep_researcher/utils.py"]
    Search --> Dedupe["Deduplicate & Format<br/>deduplicate_and_format_sources()<br/>src/local_deep_researcher/utils.py"]
    Dedupe --> Summarize["Summarize Findings<br/>summarizer()<br/>src/local_deep_researcher/prompts.py"]
    Summarize --> Reflect["Reflect on Gaps<br/>reflector()<br/>src/local_deep_researcher/prompts.py"]
    
    Reflect --> CheckLoop{"Loop Count <br/>max_web_research_loops?"}
    CheckLoop -->|"Yes & Gaps Found"| QGen
    CheckLoop -->|"No / Max Reached"| Final["Finalize Summary<br/>finalizer()"]
    
    Final --> MarkdownOut["Markdown Summary Output<br/>with Sources"]
```

Sources: [README.md:129-177](), [src/local_deep_researcher/state.py](), [src/local_deep_researcher/utils.py]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/ollama_deep_researcher/configuration.py](src/ollama_deep_researcher/configuration.py)

</details>



This page provides comprehensive technical documentation for customizing the `local-deep-researcher` system beyond basic setup. It covers the three-tier configuration hierarchy implemented in `src/ollama_deep_researcher/configuration.py`, detailed parameter options for LLM providers and search APIs, research behavior tuning, and advanced feature flags.

For basic setup instructions, see [Quick Start](#6.1). For deployment-specific configuration, see [Docker Deployment](#5.1).

## Configuration Architecture

The Local Deep Researcher implements a three-tier configuration system where values are resolved in priority order via `Configuration.from_runnable_config()` [src/ollama_deep_researcher/configuration.py:58-76]().

```mermaid
graph TB
    subgraph "Configuration Priority Flow"
        ENV["Environment Variables<br/>(.env file)"]
        UI["LangGraph Studio UI<br/>(Configuration Tab)"]
        DEFAULTS["Configuration Class Defaults<br/>(configuration.py)"]
    end
    
    subgraph "Configuration Resolution"
        RESOLVER["Configuration.from_runnable_config()"]
        INSTANCE["Configuration Instance"]
    end
    
    subgraph "Application Components"
        LLM["LLM Provider Setup"]
        SEARCH["Search API Setup"]
        WORKFLOW["Research Workflow"]
    end
    
    ENV -->|"Highest Priority"| RESOLVER
    UI -->|"Medium Priority"| RESOLVER
    DEFAULTS -->|"Lowest Priority"| RESOLVER
    
    RESOLVER --> INSTANCE
    INSTANCE --> LLM
    INSTANCE --> SEARCH
    INSTANCE --> WORKFLOW
```

**Configuration Resolution Process**

Sources: [src/ollama_deep_researcher/configuration.py:58-76]()

The `Configuration.from_runnable_config()` method handles the resolution process by querying runtime configurable dictionaries and environment variables:

| Priority | Source | Override Behavior |
|----------|--------|-------------------|
| 1 (Highest) | Environment Variables | Always takes precedence when set |
| 2 (Medium) | LangGraph Studio UI | Used when env var not present |
| 3 (Lowest) | Class Defaults | Fallback when neither above are set |

Sources: [src/ollama_deep_researcher/configuration.py:58-76]()

## LLM Provider Configuration

The system supports two local LLM providers (`ollama` and `lmstudio`) defined via the `llm_provider` literal field [src/ollama_deep_researcher/configuration.py:27-31]().

```mermaid
graph TB
    subgraph "LLM Provider Selection"
        CONFIG_LLM["llm_provider: Literal['ollama', 'lmstudio']"]
        OLLAMA_CONFIG["Ollama Configuration"]
        LMSTUDIO_CONFIG["LMStudio Configuration"]
    end
    
    subgraph "Ollama Setup"
        OLLAMA_URL["ollama_base_url<br/>'http://localhost:11434/'"]
        OLLAMA_MODEL["local_llm<br/>'llama3.2'"]
        OLLAMA_SERVICE["Ollama Service<br/>Port 11434"]
    end
    
    subgraph "LMStudio Setup"
        LMSTUDIO_URL["lmstudio_base_url<br/>'http://localhost:1234/v1'"]
        LMSTUDIO_MODEL["local_llm<br/>Model Name"]
        LMSTUDIO_SERVICE["LMStudio OpenAI API<br/>Port 1234"]
    end
    
    CONFIG_LLM --> OLLAMA_CONFIG
    CONFIG_LLM --> LMSTUDIO_CONFIG
    
    OLLAMA_CONFIG --> OLLAMA_URL
    OLLAMA_CONFIG --> OLLAMA_MODEL
    OLLAMA_URL --> OLLAMA_SERVICE
    
    LMSTUDIO_CONFIG --> LMSTUDIO_URL
    LMSTUDIO_CONFIG --> LMSTUDIO_MODEL
    LMSTUDIO_URL --> LMSTUDIO_SERVICE
```

Sources: [src/ollama_deep_researcher/configuration.py:22-51](), [.env.example:10-15]()

### Ollama Configuration

Set these environment variables for Ollama:

```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
LOCAL_LLM=deepseek-r1:8b
```

The `ollama_base_url` field defaults to `http://localhost:11434/` [src/ollama_deep_researcher/configuration.py:42-46]() and points to your Ollama service endpoint. The `local_llm` field specifies the model name as configured in Ollama.

Sources: [src/ollama_deep_researcher/configuration.py:22-31](), [src/ollama_deep_researcher/configuration.py:42-46](), [.env.example:10-14]()

### LMStudio Configuration

Set these environment variables for LMStudio:

```bash
LLM_PROVIDER=lmstudio
LMSTUDIO_BASE_URL=http://localhost:1234/v1
LOCAL_LLM=qwen_qwq-32b
```

The `lmstudio_base_url` field defaults to `http://localhost:1234/v1` [src/ollama_deep_researcher/configuration.py:47-51]() for OpenAI compatibility. The `local_llm` field must match the model identifier active in LMStudio.

Sources: [src/ollama_deep_researcher/configuration.py:27-31](), [src/ollama_deep_researcher/configuration.py:47-51](), [.env.example:10-13]()

## Search API Configuration

The unified search abstraction layer supports multiple backend providers through the `search_api` field [src/ollama_deep_researcher/configuration.py:32-36]().

```mermaid
graph TB
    subgraph "Search API Selection"
        SEARCH_TYPE["search_api: Literal['perplexity', 'tavily', 'duckduckgo', 'searxng']"]
    end
    
    subgraph "API Requirements"
        DDG["DuckDuckGo<br/>No API Key Required"]
        SEARXNG["SearXNG<br/>Self-hosted Instance"]
        TAVILY["Tavily<br/>TAVILY_API_KEY Required"]
        PERP["Perplexity<br/>PERPLEXITY_API_KEY Required"]
    end
    
    subgraph "Search Configuration"
        FETCH_FULL["fetch_full_page: bool<br/>Default: True"]
        URL_CONFIG["searxng_url<br/>Default: http://localhost:8888"]
    end
    
    SEARCH_TYPE --> DDG
    SEARCH_TYPE --> SEARXNG
    SEARCH_TYPE --> TAVILY
    SEARCH_TYPE --> PERP
    
    DDG --> FETCH_FULL
    SEARXNG --> URL_CONFIG
```

Sources: [src/ollama_deep_researcher/configuration.py:8-13](), [src/ollama_deep_researcher/configuration.py:32-41](), [.env.example:1-8]()

### Search Provider Summary

| Provider | API Key Required | Configuration Reference |
|----------|------------------|-------------------------|
| `duckduckgo` | No | `fetch_full_page` controls full page extraction |
| `searxng` | No | `SEARXNG_URL` (defaults to `http://localhost:8888`) |
| `tavily` | Yes | `TAVILY_API_KEY` environment variable |
| `perplexity` | Yes | `PERPLEXITY_API_KEY` environment variable |

Sources: [.env.example:1-8](), [src/ollama_deep_researcher/configuration.py:8-13]()

### Full Page Content Fetching

The `fetch_full_page` boolean field (default: `True`) controls whether the search integration downloads and parses full page contents or relies solely on search result snippets [src/ollama_deep_researcher/configuration.py:37-41]().

Sources: [src/ollama_deep_researcher/configuration.py:37-41]()

## Research Behavior Settings

Configure the iterative research process parameters via `Configuration` fields.

```mermaid
graph TB
    subgraph "Research Loop Control"
        MAX_LOOPS["max_web_research_loops: int<br/>Default: 3"]
        LOOP_LOGIC["Research Loop Logic"]
    end
    
    subgraph "Research Iteration Flow"
        QUERY_GEN["Query Generation"]
        WEB_SEARCH["Web Search"]
        SUMMARIZE["Summarization"]
        REFLECT["Gap Analysis"]
        DECISION["Continue or Stop?"]
    end
    
    subgraph "Loop Termination Conditions"
        MAX_REACHED["Max Loops Reached"]
        GAPS_FILLED["Knowledge Gaps Addressed"]
    end
    
    MAX_LOOPS --> LOOP_LOGIC
    LOOP_LOGIC --> QUERY_GEN
    QUERY_GEN --> WEB_SEARCH
    WEB_SEARCH --> SUMMARIZE
    SUMMARIZE --> REFLECT
    REFLECT --> DECISION
    
    DECISION --> MAX_REACHED
    DECISION --> GAPS_FILLED
    DECISION -->|"Continue"| QUERY_GEN
```

Sources: [src/ollama_deep_researcher/configuration.py:17-21]()

### Research Depth & Thinking Tokens

- `max_web_research_loops`: Integer defining the maximum number of research iterations to perform (default: `3`) [src/ollama_deep_researcher/configuration.py:17-21]().
- `strip_thinking_tokens`: Boolean determining whether `<think>` reasoning blocks are stripped from model outputs (default: `True`) [src/ollama_deep_researcher/configuration.py:52-56]().

Sources: [src/ollama_deep_researcher/configuration.py:17-21](), [src/ollama_deep_researcher/configuration.py:52-56]()

## LangGraph Studio Configuration Interface

LangGraph Studio exposes configuration fields dynamically via the `Configuration` class definitions and Pydantic metadata.

```mermaid
graph TB
    subgraph "LangGraph Studio UI Flow"
        BROWSER["Browser<br/>LangGraph Studio"]
        CONFIG_TAB["Configuration Tab"]
        FORM_FIELDS["Configuration Form Fields"]
    end
    
    subgraph "Configuration Categories"
        LLM_SECTION["LLM Provider Settings<br/>• llm_provider<br/>• local_llm<br/>• *_base_url"]
        SEARCH_SECTION["Search API Settings<br/>• search_api<br/>• fetch_full_page"]
        RESEARCH_SECTION["Research Settings<br/>• max_web_research_loops"]
        ADVANCED_SECTION["Advanced Settings<br/>• strip_thinking_tokens"]
    end
    
    subgraph "Configuration Integration"
        RUNNABLE_CONFIG["RunnableConfig"]
        CONFIG_RESOLVER["Configuration.from_runnable_config()"]
    end
    
    BROWSER --> CONFIG_TAB
    CONFIG_TAB --> FORM_FIELDS
    
    FORM_FIELDS --> LLM_SECTION
    FORM_FIELDS --> SEARCH_SECTION
    FORM_FIELDS --> RESEARCH_SECTION
    FORM_FIELDS --> ADVANCED_SECTION
    
    CONFIG_TAB --> RUNNABLE_CONFIG
    RUNNABLE_CONFIG --> CONFIG_RESOLVER
```

Sources: [src/ollama_deep_researcher/configuration.py:14-76]()

### Field Mapping Reference

| Studio Field Title | Pydantic Field Name | Environment Variable | Default Value |
|--------------------|---------------------|----------------------|---------------|
| Research Depth | `max_web_research_loops` | `MAX_WEB_RESEARCH_LOOPS` | `3` |
| LLM Model Name | `local_llm` | `LOCAL_LLM` | `llama3.2` |
| LLM Provider | `llm_provider` | `LLM_PROVIDER` | `ollama` |
| Search API | `search_api` | `SEARCH_API` | `duckduckgo` |
| Fetch Full Page | `fetch_full_page` | `FETCH_FULL_PAGE` | `True` |
| Ollama Base URL | `ollama_base_url` | `OLLAMA_BASE_URL` | `http://localhost:11434/` |
| LMStudio Base URL | `lmstudio_base_url` | `LMSTUDIO_BASE_URL` | `http://localhost:1234/v1` |
| Strip Thinking Tokens | `strip_thinking_tokens` | `STRIP_THINKING_TOKENS` | `True` |

Sources: [src/ollama_deep_researcher/configuration.py:17-56](), [.env.example:1-16]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the licensing terms and usage rights for the Local Deep Researcher project. It details the MIT License under which the software is distributed and explains the permissions, limitations, and obligations for users and contributors.

## License Overview

The Local Deep Researcher project is released under the MIT License, one of the most permissive open-source licenses available. This license provides broad permissions for use, modification, and distribution while requiring minimal obligations from users.

### License Permissions and Requirements

```mermaid
flowchart TD
    MIT_LICENSE["MIT License"]
    
    subgraph "Permissions Granted"
        USE["Commercial Use"]
        MODIFY["Modification"]
        DISTRIBUTE["Distribution"]
        PRIVATE["Private Use"]
        SUBLICENSE["Sublicensing"]
    end
    
    subgraph "Requirements"
        COPYRIGHT["Include Copyright Notice"]
        LICENSE_TEXT["Include License Text"]
    end
    
    subgraph "Limitations"
        NO_WARRANTY["No Warranty"]
        NO_LIABILITY["No Liability"]
    end
    
    MIT_LICENSE --> USE
    MIT_LICENSE --> MODIFY
    MIT_LICENSE --> DISTRIBUTE
    MIT_LICENSE --> PRIVATE
    MIT_LICENSE --> SUBLICENSE
    
    MIT_LICENSE --> COPYRIGHT
    MIT_LICENSE --> LICENSE_TEXT
    
    MIT_LICENSE --> NO_WARRANTY
    MIT_LICENSE --> NO_LIABILITY
```

Sources: [LICENSE:1-22]()

### Usage Scenarios

```mermaid
flowchart LR
    subgraph "Individual Use"
        PERSONAL["Personal Research Projects"]
        LEARNING["Educational Purposes"]
        RESEARCH["Academic Research"]
    end
    
    subgraph "Commercial Use"
        BUSINESS["Business Applications"]
        PRODUCT["Product Integration"]
        SAAS["SaaS Platforms"]
    end
    
    subgraph "Open Source"
        FORK["Fork Repository"]
        CONTRIBUTE["Contribute Back"]
        REDISTRIBUTE["Redistribute"]
    end
    
    MIT_LICENSE_ALLOWS["MIT License Permits"] --> PERSONAL
    MIT_LICENSE_ALLOWS --> LEARNING
    MIT_LICENSE_ALLOWS --> RESEARCH
    MIT_LICENSE_ALLOWS --> BUSINESS
    MIT_LICENSE_ALLOWS --> PRODUCT
    MIT_LICENSE_ALLOWS --> SAAS
    MIT_LICENSE_ALLOWS --> FORK
    MIT_LICENSE_ALLOWS --> CONTRIBUTE
    MIT_LICENSE_ALLOWS --> REDISTRIBUTE
```

Sources: [LICENSE:1-22]()

## Full License Text

The complete MIT License text as it appears in the repository:

```
MIT License

Copyright (c) 2025 Lance Martin

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-22]()

## Rights and Obligations

### What You Can Do

| Permission | Description | Commercial Use |
|------------|-------------|----------------|
| **Use** | Run the software for any purpose | ✅ Yes |
| **Modify** | Change the source code | ✅ Yes |
| **Distribute** | Share copies of the software | ✅ Yes |
| **Sublicense** | Grant rights to others | ✅ Yes |
| **Sell** | Distribute for profit | ✅ Yes |

### What You Must Do

| Requirement | Description | When Required |
|-------------|-------------|---------------|
| **Include Copyright** | Retain copyright notice | All distributions |
| **Include License** | Include full license text | All distributions |

### What the License Does Not Provide

| Limitation | Description |
|------------|-------------|
| **No Warranty** | Software provided "as is" without guarantees |
| **No Liability** | Authors not responsible for damages or issues |
| **No Support** | No obligation to provide maintenance or support |

Sources: [LICENSE:5-21]()

## Copyright Information

- **Copyright Holder**: Lance Martin
- **Copyright Year**: 2025
- **License File Location**: [LICENSE:1-22]()

The copyright notice and license text must be preserved in all copies or substantial portions of the software when redistributing or modifying the Local Deep Researcher project.

Sources: [LICENSE:3]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ollama_deep_researcher/configuration.py](src/ollama_deep_researcher/configuration.py)
- [src/ollama_deep_researcher/graph.py](src/ollama_deep_researcher/graph.py)
- [src/ollama_deep_researcher/state.py](src/ollama_deep_researcher/state.py)
- [src/ollama_deep_researcher/utils.py](src/ollama_deep_researcher/utils.py)

</details>



## Purpose and Scope
This page defines the core codebase-specific terminology, domain concepts, external integrations, runtime utilities, and CLI commands used throughout the Local Deep Researcher architecture. It serves as a technical reference for developers navigating class definitions, node handlers, and utility functions in the repository.

---

## 1. Core Domain Concepts & State Management

### SummaryState
The primary state container managed by LangGraph during execution. It is defined as a Python dataclass holding the research topic, active query, gathered sources, research loop iteration counter, and the running markdown summary [src/ollama_deep_researcher/state.py:5-13](). It uses state reducers (`operator.add`) for lists like `web_research_results` and `sources_gathered` to accumulate data across loops.

### Research Loop
The iterative execution cycle controlled by the LangGraph workflow. In each cycle, the system generates a search query (`generate_query`), performs web retrieval (`web_research`), synthesizes findings (`summarize_sources`), and evaluates knowledge gaps to refine subsequent queries until `max_web_research_loops` is reached [README.md:3](), [src/ollama_deep_researcher/graph.py:17-157]().

### Configuration
A Pydantic-based settings model that controls system parameters such as `max_web_research_loops`, `local_llm`, `llm_provider`, `search_api`, and API base URLs [src/ollama_deep_researcher/configuration.py:14-56](). It merges environment variables, runtime configuration from LangGraph Studio, and hardcoded defaults [src/ollama_deep_researcher/configuration.py:58-76]().

```mermaid
graph TD
    A["Configuration class"] --> B["Environment Variables"]
    A --> C["RunnableConfig / LangGraph Studio"]
    A --> D["Default Fallbacks"]
    E["SummaryState"] --> F["research_topic"]
    E --> G["search_query"]
    E --> H["web_research_results"]
    E --> I["running_summary"]

    sub-graph Code-Space
        A
        E
    end
```
*Sources: [src/ollama_deep_researcher/configuration.py:14-76](), [src/ollama_deep_researcher/state.py:5-13]()*

---

## 2. LLM Providers & Model Processing

### Ollama
A local LLM hosting runtime integration supported via `ChatOllama` [src/ollama_deep_researcher/graph.py:7](). It connects to a local daemon via `ollama_base_url` to execute local models like `llama3.2` or `deepseek-r1` [README.md:31-45](), [src/ollama_deep_researcher/configuration.py:42-46]().

### LMStudio
An alternative local LLM provider supporting OpenAI-compatible APIs [README.md:47-64](). Integrated via the custom wrapper `ChatLMStudio`, which handles communication with local server endpoints [src/ollama_deep_researcher/graph.py:14]().

### Thinking Tokens (`<think>`)
Internal reasoning tokens generated by reasoning-focused models (such as DeepSeek R1). These tags enclose chain-of-thought text that is scrubbed from raw outputs using `strip_thinking_tokens` when fallback JSON parsing is triggered [src/ollama_deep_researcher/utils.py:31-47]().

```mermaid
graph TD
    A["Raw LLM Output"] --> B{"Contains <think> tags?"}
    B -- "Yes" --> C["strip_thinking_tokens()"]
    B -- "No" --> D["Direct JSON/Text Parse"]
    C --> D
    
    sub-graph Code-Space
        C["src/ollama_deep_researcher/utils.py:31-47"]
    end
```
*Sources: [src/ollama_deep_researcher/utils.py:31-47](), [src/ollama_deep_researcher/graph.py:71-73]()*

---

## 3. Search APIs & Data Utilities

### Tavily
An AI-optimized search API integrated via the official `TavilyClient` SDK to retrieve web search results and optional full-page raw content [src/ollama_deep_researcher/utils.py:8](), [src/ollama_deep_researcher/graph.py:97-99]().

### Perplexity
A conversational search API integrated via HTTP requests to retrieve structured research context and citations [src/ollama_deep_researcher/graph.py:100-102]().

### DuckDuckGo
A default web search integration using the `duckduckgo_search` (`DDGS`) library that operates without an API key [README.md:68](), [src/ollama_deep_researcher/utils.py:9](), [src/ollama_deep_researcher/graph.py:103-105]().

### SearXNG
An open-source, self-hosted metasearch engine accessed via LangChain's `SearxSearchWrapper` to aggregate search results across multiple engines [src/ollama_deep_researcher/utils.py:11](), [src/ollama_deep_researcher/graph.py:106-108]().

### deduplicate_and_format_sources
A core utility function that takes raw search responses (dictionaries or lists), eliminates duplicate entries by URL, enforces token limits per source, and formats the results into a clean markdown structure [src/ollama_deep_researcher/utils.py:49-110]().

```mermaid
graph TD
    A["Raw Search Response"] --> B["deduplicate_and_format_sources()"]
    B --> C["Filter Unique URLs"]
    C --> D["Apply Token Limits & Optional Full Page"]
    D --> E["Formatted Markdown String"]

    sub-graph Code-Space
        B["src/ollama_deep_researcher/utils.py:49"]
    end
```
*Sources: [src/ollama_deep_researcher/utils.py:49-110]()*

---

## 4. Developer Tools & CLI Commands

### uvx
Astral's tool runner command used to execute Python package binaries (such as `langgraph-cli`) in an isolated temporary environment without permanent manual global installation [README.md:92]().

### langgraph dev
The command-line interface command used to launch the local LangGraph development server, exposing endpoints for API testing and the LangGraph Studio Web UI [README.md:92](), [README.md:115]().

```mermaid
graph TD
    A["Terminal CLI Command"] --> B["uvx tool runner"]
    B --> C["langgraph-cli[inmem]"]
    C --> D["langgraph dev server"]
    D --> E["LangGraph Studio Web UI"]

    sub-graph Natural-Language-Space
        A
        E
    end

    sub-graph Code-Entity-Space
        B
        C
        D
    end
```
*Sources: [README.md:90-93](), [README.md:115]()*