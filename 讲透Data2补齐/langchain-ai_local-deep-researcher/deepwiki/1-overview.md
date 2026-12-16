<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/local-deep-researcher · page 1 Overview · fetched 2026-11-22 -->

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

