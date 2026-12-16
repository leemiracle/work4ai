<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/local-deep-researcher · page 3 Core Components · fetched 2026-11-22 -->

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

