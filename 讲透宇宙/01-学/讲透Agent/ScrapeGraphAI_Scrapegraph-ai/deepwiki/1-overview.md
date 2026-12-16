<!-- source: DeepWiki mcp.deepwiki.com · repo ScrapeGraphAI/Scrapegraph-ai · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/russian.md](docs/russian.md)
- [examples/markdownify/markdownify_scrapegraphai.py](examples/markdownify/markdownify_scrapegraphai.py)
- [examples/search_graph/scrapegraphai/searchscraper_scrapegraphai.py](examples/search_graph/scrapegraphai/searchscraper_scrapegraphai.py)
- [examples/smart_scraper_graph/scrapegraphai/smartscraper_scrapegraphai.py](examples/smart_scraper_graph/scrapegraphai/smartscraper_scrapegraphai.py)
- [scrapegraphai/__init__.py](scrapegraphai/__init__.py)
- [scrapegraphai/telemetry/telemetry.py](scrapegraphai/telemetry/telemetry.py)

</details>



This document provides a comprehensive introduction to ScrapeGraphAI, an open-source Python library that uses Large Language Models (LLMs) and graph-based orchestration to automate web scraping and data extraction workflows. For installation instructions, see [Installation & Setup](#1.1). For hands-on examples, see [Quick Start Guide](#1.2).

## What is ScrapeGraphAI

ScrapeGraphAI is a declarative web scraping framework that eliminates the need for writing traditional CSS selectors or XPath expressions. Instead, users describe their extraction requirements in natural language, and the system constructs a directed acyclic graph (DAG) of processing nodes that coordinate LLM calls, HTML parsing, and data transformation to fulfill the request. [README.md:5-33]()

The library provides:

- **Graph-based workflow orchestration** using composable node pipelines. [README.md:31-33]()
- **Multi-provider LLM integration** supporting providers including OpenAI, Anthropic, Google, Azure, Ollama, and others. [README.md:102-113]()
- **Flexible data acquisition** through Playwright and various loader backends. [README.md:61-63]()
- **Format-agnostic processing** handling HTML, XML, JSON, Markdown, and local documents. [README.md:30-32]()
- **Telemetry and Tracing** for monitoring graph execution performance and costs. [scrapegraphai/telemetry/telemetry.py:159-173]()

Sources: [README.md:5-156](), [scrapegraphai/telemetry/telemetry.py:1-203]()

## Core Architectural Pattern

ScrapeGraphAI implements a **graph-based execution model** where scraping workflows are represented as directed acyclic graphs. Each graph consists of:

| Component | Description | Example Entities |
|-----------|-------------|-----------------|
| **Graph** | Orchestrates node execution and manages state flow | `SmartScraperGraph`, `SearchGraph` |
| **Node** | Performs a single processing task (fetch, parse, generate) | `FetchNode`, `ParseNode`, `GenerateAnswerNode` |
| **State** | Dictionary that carries data between nodes | `{"user_prompt": "...", "source": "...", "document": "..."}` |

The execution flow follows this pattern:

**Graph Execution Flow**
```mermaid
graph LR
    User["User Code"] --> Graph["SmartScraperGraph"]
    Graph --> State["state = {<br/>'user_prompt',<br/>'source'<br/>}"]
    State --> Node1["FetchNode"]
    Node1 --> State2["state.update({<br/>'document': content<br/>})"]
    State2 --> Node2["ParseNode"]
    Node2 --> State3["state.update({<br/>'parsed_doc',<br/>'chunks'<br/>})"]
    State3 --> Node3["GenerateAnswerNode"]
    Node3 --> State4["state.update({<br/>'answer': result<br/>})"]
    State4 --> Result["Return result dict"]
```

Each node reads from the shared state dictionary, performs its processing, and writes results back to state for downstream nodes to consume. 

Sources: [README.md:68-100](), [scrapegraphai/telemetry/telemetry.py:180-192]()

## System Architecture Layers

ScrapeGraphAI is organized into layers that bridge the gap between high-level user requirements and low-level code entities:

**System Component Map**
```mermaid
graph TB
    subgraph "User Interface Layer"
        Usage["SmartScraperGraph.run()"]
        Config["graph_config dict"]
    end
    
    subgraph "Core Framework Layer [scrapegraphai.graphs]"
        AbstractGraph["AbstractGraph class"]
        BaseGraph["BaseGraph class"]
        SmartScraper["SmartScraperGraph class"]
    end
    
    subgraph "Node Execution Layer [scrapegraphai.nodes]"
        BaseNode["BaseNode abstraction"]
        FetchNode["FetchNode entity"]
        ParseNode["ParseNode entity"]
        GenerateNode["GenerateAnswerNode entity"]
    end
    
    subgraph "Integration Layer"
        LLM["LLM Provider (OpenAI/Ollama)"]
        Playwright["Playwright/Chromium"]
        Telemetry["telemetry.py / log_graph_execution"]
    end
    
    Usage --> SmartScraper
    Config --> SmartScraper
    SmartScraper --> AbstractGraph
    AbstractGraph --> BaseGraph
    BaseGraph --> BaseNode
    BaseNode --> FetchNode
    BaseNode --> ParseNode
    BaseNode --> GenerateNode
    FetchNode --> Playwright
    GenerateNode --> LLM
    BaseGraph --> Telemetry
```

### Layer Descriptions

- **User Interface Layer**: Entry points for developers. Includes the standard scraping pipelines like `SmartScraperGraph` which only requires a prompt and a source. [README.md:71-72]()
- **Core Framework Layer**: Defines the graph structures. Standard graphs inherit from base abstractions to provide specialized scraping logic. [README.md:75-96]()
- **Node Execution Layer**: Modular processing units. `FetchNode` handles data retrieval, `ParseNode` processes content, and `GenerateAnswerNode` produces the final output. 
- **Integration Layer**: External dependencies for fetching (Playwright), intelligence (LLMs), and observability via the `telemetry.py` module. [README.md:61-63](), [scrapegraphai/telemetry/telemetry.py:12-14]()

Sources: [README.md:30-113](), [scrapegraphai/telemetry/telemetry.py:159-192]()

## Key Framework Components

### Graph Classes

The library provides several pre-built graphs for common scraping patterns.

**Graph Relationships**
```mermaid
classDiagram
    class AbstractGraph {
        +prompt: str
        +source: str
        +config: dict
        +run() dict
    }
    
    class SmartScraperGraph {
        +run() dict
    }
    
    class SearchGraph {
        +run() dict
    }

    class ScriptCreatorGraph {
        +run() dict
    }
    
    AbstractGraph <|-- SmartScraperGraph
    AbstractGraph <|-- SearchGraph
    AbstractGraph <|-- ScriptCreatorGraph
```

- **SmartScraperGraph**: The most common pipeline for single-page extraction. [README.md:149-149]()
- **SearchGraph**: Orchestrates multi-page scraping by extracting information from the top search results of a search engine. [README.md:150-150]()
- **SpeechGraph**: Extracts information and generates an audio file. [README.md:151-151]()
- **ScriptCreatorGraph**: Generates a Python script for scraping instead of just raw data. [README.md:152-152]()

Sources: [README.md:147-156]()

### Node Classes

Nodes are the atomic processing units. They are orchestrated by graphs to perform specific tasks like fetching, parsing, or generating answers.

**Node Taxonomy**
```mermaid
graph TB
    BaseNode["BaseNode class"]
    
    subgraph "Data Acquisition"
        FetchNode["FetchNode"]
        FetchScreenNode["FetchScreenNode"]
    end
    
    subgraph "Processing"
        ParseNode["ParseNode"]
        MarkdownifyNode["MarkdownifyNode"]
    end
    
    subgraph "Intelligence"
        GenerateAnswerNode["GenerateAnswerNode"]
        GenerateCodeNode["GenerateCodeNode"]
    end
    
    BaseNode --> FetchNode
    BaseNode --> ParseNode
    BaseNode --> GenerateAnswerNode
```

For detailed node implementations, see [Node System](#2.2).

## Data Flow Pipeline

The typical execution flow for a scraping task follows a structured pipeline where state is passed and updated by each node.

```mermaid
flowchart LR
    Input["Prompt + Source"]
    
    subgraph Fetch["FetchNode"]
        Retrieval["Playwright / Local Load"]
    end
    
    subgraph Parse["ParseNode"]
        Cleaning["HTML Cleanup"]
        Chunking["Text Chunking"]
    end
    
    subgraph Generate["GenerateAnswerNode"]
        LLM["LLM Inference"]
        Format["JSON Output"]
    end
    
    Output["Structured Dictionary"]
    
    Input --> Fetch
    Fetch --> Parse
    Parse --> Generate
    Generate --> Output
```

- **Fetch Stage**: Retrieves content from URLs or local files. Supports headless browsers via Playwright. [README.md:61-63]()
- **Parse Stage**: Cleans and segments the retrieved document for LLM consumption.
- **Generate Stage**: Invokes the LLM to extract the requested information and format it into a structured dictionary. [README.md:116-143]()

Sources: [README.md:68-143]()

## Supported Data Sources

ScrapeGraphAI handles multiple input formats and sources:

| Source Type | Description |
|-------------|-------------|
| **Websites** | Dynamic and static pages via Playwright/Selenium backends. |
| **Local Documents** | XML, HTML, JSON, Markdown, etc. [README.md:30-32]() |
| **Search Engines** | Multi-page scraping via `SearchGraph`. [README.md:150-150]() |
| **Cloud API** | High-scale extraction via ScrapeGraphAI.com API. [README.md:1-2]() |

Sources: [README.md:1-156]()

## Next Steps

For detailed implementation and usage information, please refer to the following child pages:

- **[Installation & Setup](#1.1)**: Detailed guide on installing the library and configuring LLM providers.
- **[Quick Start Guide](#1.2)**: Hands-on examples to get you started with your first scraping graph.

For deep dives into the internal mechanics:
- Architecture Overview: [Architecture](#2)
- Node Reference: [Node System](#2.2)
- Graph Reference: [Graph System](#2.1)

---

