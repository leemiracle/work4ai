<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/local-deep-researcher · page 6 Usage Guide · fetched 2026-11-22 -->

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

