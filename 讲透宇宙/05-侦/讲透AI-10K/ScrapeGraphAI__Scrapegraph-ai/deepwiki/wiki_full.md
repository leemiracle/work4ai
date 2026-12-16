# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.releaserc.yml](.releaserc.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/russian.md](docs/russian.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide provides technical instructions for installing ScrapeGraphAI, configuring its environment, and setting up the necessary drivers and API keys for LLM providers.

## System Requirements

ScrapeGraphAI requires a modern Python environment to support its graph-based orchestration and LLM integrations.

- **Python**: Version 3.12 or higher (but less than 4.0) [pyproject.toml:68-68]().
- **Package Manager**: `pip` is standard, but `uv` is used internally for development and dependency resolution [pyproject.toml:84-84]().
- **Operating System**: OS Independent [pyproject.toml:66-66]().

Sources: [pyproject.toml:62-68](), [uv.lock:1-17]()

## Installation Methods

### Standard Installation
The library is distributed via PyPI and can be installed using `pip`. It is highly recommended to use a virtual environment [README.md:65-65]().

```bash
pip install scrapegraphai
```

### Development Installation
For contributors, the project uses `hatchling` as the build backend [pyproject.toml:81-82](). To set up a development environment with all testing and linting tools:

```bash
git clone https://github.com/ScrapeGraphAI/Scrapegraph-ai
cd Scrapegraph-ai
uv sync --frozen
pip install -e .
```

Sources: [pyproject.toml:1-36](), [README.md:54-63](), [.github/workflows/release.yml:37-43]()

## Dependency Architecture

ScrapeGraphAI relies on a robust stack of libraries for browser automation, text processing, and LLM communication.

| Category | Key Packages | Purpose |
| :--- | :--- | :--- |
| **Orchestration** | `langchain`, `langchain-classic` | Graph logic and LLM chaining [pyproject.toml:13-14]() |
| **Automation** | `playwright`, `undetected-playwright` | Browser control and anti-bot bypass [pyproject.toml:27-28]() |
| **Parsing** | `beautifulsoup4`, `html2text`, `minify-html` | DOM manipulation and content reduction [pyproject.toml:20-25]() |
| **Processing** | `semchunk`, `tiktoken`, `pydantic` | Text chunking, token counting, and data validation [pyproject.toml:23-34]() |
| **SDK** | `scrapegraph-py` | Compatibility layer for ScrapeGraphAI services [pyproject.toml:35-35]() |

### Code Entity Mapping: Dependencies to Functionality
The following diagram associates core library dependencies with the specific code entities that utilize them.

```mermaid
graph TD
    subgraph "Code Entity Space"
        FN["FetchNode"]
        PN["ParseNode"]
        GAN["GenerateAnswerNode"]
        SG["SmartScraperGraph"]
    end

    subgraph "External Library Space"
        PW["playwright"]
        BS4["beautifulsoup4"]
        LC["langchain"]
        SC["semchunk"]
    end

    FN -- "uses for rendering" --> PW
    PN -- "uses for DOM cleaning" --> BS4
    GAN -- "uses for LLM calls" --> LC
    PN -- "uses for chunking" --> SC
    SG -- "orchestrates" --> FN
```

Sources: [pyproject.toml:12-36](), [README.md:147-157]()

## Browser Setup (Playwright)

For scraping dynamic websites that require JavaScript execution, Playwright must be initialized.

1. **Install Browsers**: After installing the Python package, download the necessary browser binaries:
   ```bash
   playwright install
   ```
2. **System Dependencies**: On Linux systems, you may need additional system-level libraries:
   ```bash
   python3 -m playwright install-deps
   ```

Note: For environment isolation, a `Dockerfile` is provided that installs `playwright` and its dependencies automatically [Dockerfile:8-9]().

Sources: [README.md:61-63](), [Dockerfile:8-9]()

## Optional Extras

ScrapeGraphAI provides optional feature sets for specialized tasks:

- **OCR**: Support for Optical Character Recognition using `surya-ocr`, `pillow`, and `matplotlib` [pyproject.toml:73-78]().
- **Burr**: Integration with the `burr` state management framework for graph visualization [pyproject.toml:71-71]().
- **NVIDIA**: Dedicated endpoints for NVIDIA AI models via `langchain-nvidia-ai-endpoints` [pyproject.toml:72-72]().

To install an extra:
```bash
pip install "scrapegraphai[ocr]"
```

Sources: [pyproject.toml:70-78]()

## LLM Configuration & API Keys

The framework supports over 20 providers. Configuration is managed via the `graph_config` dictionary passed to graph constructors.

### Configuration Schema
The `llm` key in the config dictionary typically requires:
- `model`: The provider/model string (e.g., `openai/gpt-4o-mini`, `ollama/llama3.2`) [README.md:79-80]().
- `api_key`: Your credentials (can also be set via environment variables) [README.md:107-107]().
- `model_tokens`: Maximum context window (e.g., 8192) [README.md:81-81]().

### Local Models (Ollama)
For local execution, ScrapeGraphAI integrates with Ollama.
1. **Service**: Run Ollama locally or via Docker [docker-compose.yml:3-10]().
2. **Pull Model**: `ollama pull llama3.2`.
3. **Config**: Set the model string to `ollama/<model_name>` [README.md:80-80]().

### Provider to Config Mapping
This diagram maps Natural Language provider names to the specific configuration keys and code-level strings required by the `AbstractGraph` implementations.

```mermaid
graph LR
    subgraph "Natural Language Space"
        OAI["OpenAI"]
        OLM["Ollama"]
        MIST["Mistral"]
    end

    subgraph "Code Config Space"
        KC["graph_config"]
        MOD["'model'"]
        AK["'api_key'"]
    end

    OAI --> MOD["'openai/gpt-4o-mini'"]
    OLM --> MOD["'ollama/llama3.2'"]
    MIST --> MOD["'mistral/mistral-large'"]
    
    MOD --> KC
    AK --> KC
```

Sources: [README.md:77-113](), [docker-compose.yml:1-13](), [pyproject.toml:15-19]()

## Verification

To verify the setup, run a basic `SmartScraperGraph` [README.md:74-100]().

```python
from scrapegraphai.graphs import SmartScraperGraph

graph_config = {
    "llm": {
        "api_key": "YOUR_OPENAI_API_KEY",
        "model": "openai/gpt-4o-mini",
    },
    "verbose": True,
    "headless": False,
}

smart_scraper_graph = SmartScraperGraph(
    prompt="Extract useful information from the webpage",
    source="https://scrapegraphai.com/",
    config=graph_config
)

result = smart_scraper_graph.run()
print(result)
```

Sources: [README.md:74-100]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/russian.md](docs/russian.md)
- [examples/ScrapegraphAI_cookbook.ipynb](examples/ScrapegraphAI_cookbook.ipynb)
- [examples/readme.md](examples/readme.md)
- [examples/search_graph/scrapegraphai/.env.example](examples/search_graph/scrapegraphai/.env.example)
- [examples/search_graph/scrapegraphai/readme.md](examples/search_graph/scrapegraphai/readme.md)
- [examples/smart_scraper_graph/ollama/smart_scraper_lite_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_lite_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_multi_concat_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_multi_concat_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_multi_lite_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_multi_lite_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_multi_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_multi_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_schema_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_schema_ollama.py)
- [examples/smart_scraper_graph/scrapegraphai/.env.example](examples/smart_scraper_graph/scrapegraphai/.env.example)
- [examples/smart_scraper_graph/scrapegraphai/readme.md](examples/smart_scraper_graph/scrapegraphai/readme.md)
- [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py](scrapegraphai/graphs/smart_scraper_multi_lite_graph.py)
- [tests/Readme.md](tests/Readme.md)

</details>



This guide provides hands-on examples to get you scraping with ScrapeGraphAI quickly. It covers basic usage patterns, configuration options, and common scraping scenarios using `SmartScraperGraph` and other core graphs.

**Prerequisites**: This guide assumes you have already installed ScrapeGraphAI and its dependencies. If not, see [Installation & Setup](1.1).

**Scope**: This page focuses on practical examples and common usage patterns. For detailed architecture information, see [Architecture](2). For advanced features like RAG, code generation, and multi-modal processing, see [Advanced Features](4).

---

## Your First Scraper

The simplest way to start scraping is with `SmartScraperGraph`, which extracts information from a single web page using a natural language prompt.

**Basic Example**:

```python
from scrapegraphai.graphs import SmartScraperGraph

# Define the configuration
graph_config = {
    "llm": {
        "model": "ollama/llama3.2",
        "model_tokens": 8192,
        "format": "json",
    },
    "verbose": True,
    "headless": False,
}

# Create the scraper
smart_scraper_graph = SmartScraperGraph(
    prompt="Extract useful information from the webpage, including a description of what the company does, founders and social media links",
    source="https://scrapegraphai.com/",
    config=graph_config
)

# Run the scraper
result = smart_scraper_graph.run()

import json
print(json.dumps(result, indent=4))
```

**Sources**: [README.md:74-100](), [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py:12-32]()

---

### Execution Flow

The `SmartScraperGraph` orchestrates a sequence of nodes to transform a URL into a structured response. It inherits from `AbstractGraph` and utilizes `BaseGraph` for the underlying execution logic.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SSG as "SmartScraperGraph"
    participant BG as "BaseGraph"
    participant FN as "FetchNode"
    participant PN as "ParseNode"
    participant GAN as "GenerateAnswerNode"
    participant LLM as "LLM Provider"

    User->>SSG: SmartScraperGraph(prompt, source, config)
    SSG->>SSG: _create_graph()
    Note over SSG: Orchestrates nodes in scrapegraphai/graphs/smart_scraper_graph.py
    
    User->>SSG: run()
    SSG->>BG: execute({"user_prompt": prompt, "url": source})
    
    BG->>FN: execute(state)
    Note over FN: Defined in scrapegraphai/nodes/fetch_node.py
    FN-->>BG: state["doc"] = raw_content
    
    BG->>PN: execute(state)
    Note over PN: Defined in scrapegraphai/nodes/parse_node.py
    PN-->>BG: state["parsed_doc"] = chunks
    
    BG->>GAN: execute(state)
    Note over GAN: Defined in scrapegraphai/nodes/generate_answer_node.py
    GAN->>LLM: Invoke with prompt + content
    LLM-->>GAN: Generated answer
    GAN-->>BG: state["answer"] = result
    
    BG-->>SSG: (final_state, execution_info)
    SSG-->>User: result["answer"]
```

**Diagram**: Basic execution flow showing how user code interacts with `SmartScraperGraph` and its internal nodes.

**Sources**: [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py:62-93](), [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py:26-39](), [README.md:89-96]()

---

## Configuration Essentials

The `graph_config` dictionary controls all aspects of scraping behavior. The most critical parameter is the `llm` configuration.

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm` | dict | Required | LLM provider and model configuration |
| `verbose` | bool | `False` | Enable detailed logging output |
| `headless` | bool | `True` | Run browser in headless mode |
| `temperature` | float | `0` | Sampling temperature for the LLM |
| `model_tokens` | int | - | Context window size for the model |

**Sources**: [README.md:78-86](), [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py:12-21]()

### LLM Configuration Structure

ScrapeGraphAI uses a provider-prefix notation for models (e.g., `provider/model-name`).

```mermaid
graph TB
    Config["graph_config dict"]
    LLMKey["llm: dict"]
    Model["model: str (e.g. 'openai/gpt-4o-mini')"]
    APIKey["api_key: str (Optional)"]
    Tokens["model_tokens: int (Optional)"]
    BaseURL["base_url: str (Optional for Ollama)"]
    
    Config --> LLMKey
    LLMKey --> Model
    LLMKey --> APIKey
    LLMKey --> Tokens
    LLMKey --> BaseURL
```

**Diagram**: Structure of the `llm` configuration within `graph_config`.

**Sources**: [README.md:78-86](), [README.md:105-112](), [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py:12-21]()

---

## Using Different LLM Providers

ScrapeGraphAI supports numerous providers. You can switch between them by changing the `model` string and providing necessary credentials.

### Local Models with Ollama

Local execution requires [Ollama](https://ollama.com/) to be running on your machine.

```python
graph_config = {
    "llm": {
        "model": "ollama/llama3.2",
        "temperature": 0,
        "model_tokens": 4096,
        "base_url": "http://localhost:11434", # Optional
    },
    "verbose": True,
}
```

**Sources**: [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py:12-21](), [README.md:78-86]()

### OpenAI GPT Models

For cloud-based models, ensure you provide the appropriate `api_key`.

```python
graph_config = {
    "llm": {
        "api_key": "YOUR_OPENAI_API_KEY",
        "model": "openai/gpt-4o-mini",
    },
    "verbose": True,
    "headless": False,
}
```

**Sources**: [README.md:105-112]()

---

## Structured Data Extraction

To ensure the LLM returns data in a specific format, you can pass a Pydantic `schema` to the graph.

```python
from pydantic import BaseModel, Field
from scrapegraphai.graphs import SmartScraperGraph

class Projects(BaseModel):
    projects: list[dict] = Field(description="List of projects with their descriptions")

graph_config = {"llm": {"model": "ollama/llama3.2"}}

smart_scraper_graph = SmartScraperGraph(
    prompt="List me all the projects",
    source="https://perinim.github.io/projects/",
    schema=Projects,
    config=graph_config,
)

result = smart_scraper_graph.run()
```

**Sources**: [examples/smart_scraper_graph/ollama/smart_scraper_schema_ollama.py:16-43]()

---

## Multi-Page and Multi-Source Scraping

ScrapeGraphAI provides specialized graphs for handling multiple sources or merging data from different pages.

### SmartScraperMultiLiteGraph

This graph scrapes a list of URLs and merges the content before generating an answer. It uses `GraphIteratorNode` to process each URL using `SmartScraperLiteGraph` and then employs `MergeAnswersNode`.

```python
from scrapegraphai.graphs import SmartScraperMultiLiteGraph

multi_scraper = SmartScraperMultiLiteGraph(
    prompt="Who is the author?",
    source=["https://perinim.github.io/", "https://perinim.github.io/cv/"],
    config={"llm": {"model": "ollama/llama3.1"}}
)
result = multi_scraper.run()
```

**Sources**: [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py:17-49](), [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py:62-93](), [examples/smart_scraper_graph/ollama/smart_scraper_multi_lite_ollama.py:28-35]()

### Common Graph Types Overview

| Pipeline Name | Description |
|---------------|-------------|
| `SmartScraperGraph` | Single-page scraper for URLs or local files. |
| `SearchGraph` | Multi-page scraper that extracts info from top search results. |
| `SpeechGraph` | Single-page scraper that generates an audio file. |
| `ScriptCreatorGraph` | Single-page scraper that generates a Python script. |
| `SmartScraperMultiGraph` | Scrapes multiple pages given a list of sources. |

**Sources**: [README.md:147-156]()

---

## Examples Directory

The repository includes an extensive `examples/` directory organized by use case. You can navigate to these directories to find ready-to-run scripts for different providers and scenarios.

- `smart_scraper/`: Intelligent content extraction examples.
- `search_graph/`: Web search and data retrieval examples.
- `script_generator_graph/`: Automated script generation.
- `document_scraper_graph/`: Document parsing (PDF, etc.) examples.

**Quick Setup for Examples**:
```bash
pip install scrapegraphai
playwright install
cd examples/smart_scraper_graph/ollama
python smart_scraper_ollama.py
```

**Sources**: [examples/readme.md:7-46]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/graphs/abstract_graph.py](scrapegraphai/graphs/abstract_graph.py)
- [scrapegraphai/graphs/base_graph.py](scrapegraphai/graphs/base_graph.py)
- [scrapegraphai/helpers/models_tokens.py](scrapegraphai/helpers/models_tokens.py)
- [scrapegraphai/models/__init__.py](scrapegraphai/models/__init__.py)
- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/conditional_node.py](scrapegraphai/nodes/conditional_node.py)
- [scrapegraphai/nodes/graph_iterator_node.py](scrapegraphai/nodes/graph_iterator_node.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



This document explains the core architectural patterns and design principles of ScrapeGraphAI. It covers the graph-based orchestration system, node execution model, state management, and LLM integration layer. For specific implementations of graphs and nodes, see [Core Components](#3). For guidance on creating custom components, see [Customization & Extension](#5).

## Overview

ScrapeGraphAI is built on three foundational patterns:

1.  **Graph-Based Orchestration**: Workflows are defined as directed acyclic graphs (DAGs) where each vertex represents a processing step.
2.  **Node-Based Processing**: Each processing step is an independent, reusable node that reads from and writes to a shared state.
3.  **Provider-Agnostic LLM Integration**: A unified interface abstracts differences between 20+ LLM providers.

The architecture follows a layered design with clear separation of concerns:

| Layer | Responsibility | Key Components |
| :--- | :--- | :--- |
| **User Interface** | Graph instantiation and result handling | `SmartScraperGraph`, `SearchGraph`, example scripts |
| **Graph Orchestration** | Workflow definition and execution | `AbstractGraph`, `BaseGraph` |
| **Node Execution** | Individual processing operations | `BaseNode`, 30+ specialized node implementations |
| **LLM Integration** | Model initialization and callback management | `_create_llm()`, `CustomLLMCallbackManager` |
| **Utility Services** | Supporting functions | HTML processing (`convert_to_md`), schema transformation, output parsing |

Sources: [scrapegraphai/graphs/abstract_graph.py:27-106](), [scrapegraphai/graphs/base_graph.py:18-63](), [scrapegraphai/nodes/base_node.py:12-30](), [scrapegraphai/utils/convert_to_md.py:8-32]()

## The Graph System

For deep technical details on graph construction and Burr integration, see [Graph System](#2.1).

### AbstractGraph Base Class

The `AbstractGraph` class [scrapegraphai/graphs/abstract_graph.py:27-334]() serves as the abstract base for all graph implementations. It defines the contract that all specialized graphs must fulfill.

**Key responsibilities:**
*   **LLM Initialization**: The `_create_llm()` method [scrapegraphai/graphs/abstract_graph.py:121-272]() instantiates the appropriate LLM client based on the configuration, handling provider resolution and rate limiting via `InMemoryRateLimiter` [scrapegraphai/graphs/abstract_graph.py:145-147]().
*   **Graph Construction**: Subclasses implement `_create_graph()` [scrapegraphai/graphs/abstract_graph.py:80-80]() to define the node composition and edges.
*   **Common Parameters**: The `set_common_params()` method [scrapegraphai/graphs/abstract_graph.py:110-120]() distributes configuration (e.g., `headless`, `verbose`, `timeout`) to all nodes in the graph.
*   **Execution Tracking**: The `execution_info` attribute [scrapegraphai/graphs/abstract_graph.py:82-82]() contains token usage, timing, and cost data aggregated during the run.

### BaseGraph Execution Engine

The `BaseGraph` class [scrapegraphai/graphs/base_graph.py:18-396]() manages the execution flow of interconnected nodes.

**Execution Flow:**
1.  **Initialization**: Accepts a list of `BaseNode` instances and edge tuples [scrapegraphai/graphs/base_graph.py:56-64]().
2.  **Edge Creation**: The `_create_edges()` method [scrapegraphai/graphs/base_graph.py:83-98]() builds a dictionary mapping node names to their successors.
3.  **Conditional Edge Handling**: The `_set_conditional_node_edges()` method [scrapegraphai/graphs/base_graph.py:100-125]() configures `true_node_name` and `false_node_name` for branching logic.
4.  **Sequential Execution**: The engine traverses nodes from the `entry_point`, updating the global state dictionary at each step.

Sources: [scrapegraphai/graphs/abstract_graph.py:27-334](), [scrapegraphai/graphs/base_graph.py:18-396]()

## The Node System

For details on node metadata, input/output handling, and the full taxonomy of nodes, see [Node System](#2.2).

### BaseNode Abstract Interface

All nodes inherit from `BaseNode` [scrapegraphai/nodes/base_node.py:12-235](), which defines the common interface and complex boolean input logic.

**Key methods:**
*   **`execute(state: dict) -> dict`**: The abstract method that subclasses must implement to perform their processing logic [scrapegraphai/nodes/base_node.py:71-82]().
*   **`get_input_keys(state: dict) -> List[str]`**: Uses `_parse_input_keys` to resolve boolean expressions (e.g., `user_input & (chunks | doc)`) into a list of required state keys [scrapegraphai/nodes/base_node.py:98-118]().
*   **`update_config(params: dict, overwrite: bool)`**: Updates node configuration [scrapegraphai/nodes/base_node.py:84-96](), allowing graphs to propagate settings dynamically.

### Control Flow and Iteration

The system includes specialized nodes for complex logic:
*   **`ConditionalNode`**: Implements branching logic [scrapegraphai/nodes/conditional_node.py:12-112](). It evaluates a `condition` string using `simple_eval` [scrapegraphai/nodes/conditional_node.py:102-108]() to decide the next execution path.
*   **`GraphIteratorNode`**: Enables parallel execution of sub-graphs [scrapegraphai/nodes/graph_iterator_node.py:16-147](). It uses an `asyncio.Semaphore` [scrapegraphai/nodes/graph_iterator_node.py:127-131]() to manage concurrency for tasks like scraping a list of URLs simultaneously.

Sources: [scrapegraphai/nodes/base_node.py:12-235](), [scrapegraphai/nodes/conditional_node.py:12-112](), [scrapegraphai/nodes/graph_iterator_node.py:16-147](), [scrapegraphai/utils/parse_state_keys.py:8-103]()

## LLM Integration

For a comprehensive guide on multi-provider support, model registries, and cost estimation, see [LLM Integration](#2.3).

### Multi-Provider Support

ScrapeGraphAI supports a vast array of providers including OpenAI, Azure OpenAI, Google (GenAI/VertexAI), Groq, Anthropic, and local models via Ollama [scrapegraphai/graphs/abstract_graph.py:158-178]().

The system uses custom wrappers to normalize specialized models:
*   **DeepSeek**: [scrapegraphai/models/deepseek.py]()
*   **Nvidia**: [scrapegraphai/models/nvidia.py]()
*   **XAI**: [scrapegraphai/models/xai.py]()
*   **Multi-modal**: `OpenAIImageToText` [scrapegraphai/models/openai_itt.py]() and `OpenAITextToSpeech` [scrapegraphai/models/openai_tts.py]().

### Token Tracking and Cost Estimation

The `models_tokens` registry [scrapegraphai/helpers/models_tokens.py:5-338]() maps model names (e.g., `gpt-4o`, `llama3.1`) to their context window limits. The `BaseGraph` utilizes a `CustomLLMCallbackManager` [scrapegraphai/graphs/base_graph.py:71-71]() to capture telemetry during LLM calls, which is later logged via `log_graph_execution` [scrapegraphai/graphs/base_graph.py:9-9]().

Sources: [scrapegraphai/graphs/abstract_graph.py:121-272](), [scrapegraphai/helpers/models_tokens.py:5-338](), [scrapegraphai/models/__init__.py:1-15]()

## Architecture Diagrams

### System Entity Mapping

This diagram bridges high-level architectural concepts with specific code entities.

Title: System Entity Relationship Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (str)"]
        Config["Graph Config (dict)"]
    end

    subgraph "Graph Orchestration Space"
        AbstractGraph["AbstractGraph class<br/>[abstract_graph.py]"]
        BaseGraph["BaseGraph class<br/>[base_graph.py]"]
        StateDict["State (dict)<br/>'Communication Bus'"]
    end

    subgraph "Execution Space"
        FetchNode["FetchNode class<br/>[fetch_node.py]"]
        ParseNode["ParseNode class<br/>[parse_node.py]"]
        GenNode["GenerateAnswerNode class<br/>[generate_answer_node.py]"]
        CondNode["ConditionalNode class<br/>[conditional_node.py]"]
    end

    UserPrompt --> AbstractGraph
    Config --> AbstractGraph
    AbstractGraph --> BaseGraph
    BaseGraph --> StateDict
    
    StateDict -.-> FetchNode
    FetchNode -.-> StateDict
    StateDict -.-> ParseNode
    ParseNode -.-> StateDict
    StateDict -.-> GenNode
    GenNode -.-> StateDict
    
    BaseGraph --> CondNode
    CondNode -- "true_node_name" --> BaseGraph
    CondNode -- "false_node_name" --> BaseGraph
```
Sources: [scrapegraphai/graphs/abstract_graph.py:27-106](), [scrapegraphai/graphs/base_graph.py:18-100](), [scrapegraphai/nodes/conditional_node.py:55-56]()

### LLM Initialization and Provider Mapping

Title: LLM Provider Resolution Architecture
```mermaid
graph TD
    subgraph "Input Configuration"
        LLMConfig["llm_config dict<br/>'model': 'provider/name'"]
    end

    subgraph "Resolution Logic"
        CreateLLM["_create_llm function<br/>[abstract_graph.py]"]
        TokenRegistry["models_tokens registry<br/>[models_tokens.py]"]
    end

    subgraph "Code Entities (Wrappers)"
        InitChat["init_chat_model<br/>(LangChain Native)"]
        DeepSeekWrapper["DeepSeek class<br/>[deepseek.py]"]
        NvidiaWrapper["Nvidia class<br/>[nvidia.py]"]
        XAIWrapper["XAI class<br/>[xai.py]"]
    end

    LLMConfig --> CreateLLM
    CreateLLM --> TokenRegistry
    CreateLLM -->|"Standard Providers"| InitChat
    CreateLLM -->|"deepseek"| DeepSeekWrapper
    CreateLLM -->|"nvidia"| NvidiaWrapper
    CreateLLM -->|"xai"| XAIWrapper
```
Sources: [scrapegraphai/graphs/abstract_graph.py:121-272](), [scrapegraphai/helpers/models_tokens.py:5-338](), [scrapegraphai/models/__init__.py:1-15]()

---

# Page: Graph System

# Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/Savedscreenshots/test_image.jpeg](examples/extras/Savedscreenshots/test_image.jpeg)
- [examples/extras/screenshot_scaping.py](examples/extras/screenshot_scaping.py)
- [examples/markdownify/markdownify_scrapegraphai.py](examples/markdownify/markdownify_scrapegraphai.py)
- [examples/search_graph/scrapegraphai/searchscraper_scrapegraphai.py](examples/search_graph/scrapegraphai/searchscraper_scrapegraphai.py)
- [examples/smart_scraper_graph/scrapegraphai/smartscraper_scrapegraphai.py](examples/smart_scraper_graph/scrapegraphai/smartscraper_scrapegraphai.py)
- [scrapegraphai/graphs/abstract_graph.py](scrapegraphai/graphs/abstract_graph.py)
- [scrapegraphai/graphs/base_graph.py](scrapegraphai/graphs/base_graph.py)
- [scrapegraphai/helpers/models_tokens.py](scrapegraphai/helpers/models_tokens.py)
- [scrapegraphai/integrations/burr_bridge.py](scrapegraphai/integrations/burr_bridge.py)
- [scrapegraphai/models/__init__.py](scrapegraphai/models/__init__.py)
- [scrapegraphai/nodes/conditional_node.py](scrapegraphai/nodes/conditional_node.py)
- [scrapegraphai/nodes/graph_iterator_node.py](scrapegraphai/nodes/graph_iterator_node.py)
- [scrapegraphai/telemetry/telemetry.py](scrapegraphai/telemetry/telemetry.py)
- [scrapegraphai/utils/data_export.py](scrapegraphai/utils/data_export.py)
- [scrapegraphai/utils/screenshot_scraping/__init__.py](scrapegraphai/utils/screenshot_scraping/__init__.py)
- [scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py](scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py)
- [scrapegraphai/utils/screenshot_scraping/text_detection.py](scrapegraphai/utils/screenshot_scraping/text_detection.py)

</details>



The Graph System is the core architectural component that powers ScrapeGraphAI's workflows. It provides a flexible framework for orchestrating complex scraping, parsing, and answer generation tasks through a directed graph of specialized nodes. This page details the implementation of the `AbstractGraph` and `BaseGraph` classes, the execution flow, and the integration with Burr and telemetry.

## Core Concepts

The Graph System is built around four key concepts:

1.  **Graphs** - Classes that define and orchestrate a workflow.
2.  **Nodes** - Individual processing units that perform specific tasks.
3.  **Edges** - Connections between nodes that define the flow of execution.
4.  **State** - A shared dictionary that nodes use to pass data through the workflow.

### Graph Architecture

The architecture follows a hierarchy where `AbstractGraph` provides the scaffolding for configuration and model initialization, while `BaseGraph` manages the low-level execution logic.

```mermaid
classDiagram
    class BaseGraph {
        +nodes: list
        +edges: dict
        +entry_point: str
        +execute(initial_state)
        -_execute_standard(initial_state)
        -_create_edges(edges)
        -_get_node_by_name(node_name)
    }
    
    class AbstractGraph {
        <<abstract>>
        +prompt: str
        +config: dict
        +source: str
        +schema: BaseModel
        +llm_model: object
        +_create_graph()* 
        +run()
    }
    
    class SmartScraperGraph {
        +_create_graph()
    }
    
    class SearchGraph {
        +_create_graph()
    }
    
    BaseGraph <-- AbstractGraph : uses
    AbstractGraph <|-- SmartScraperGraph
    AbstractGraph <|-- SearchGraph
```
Sources: [scrapegraphai/graphs/abstract_graph.py:27-54](), [scrapegraphai/graphs/base_graph.py:18-54]()

## BaseGraph Class

The `BaseGraph` class manages the execution flow of a graph composed of interconnected nodes. It maintains a dictionary of edges and handles the transition from one node to the next based on execution results [scrapegraphai/graphs/base_graph.py:18-26]().

### Graph Construction and Logic

The `BaseGraph` constructor transforms raw edge tuples into a navigable structure and configures conditional branching logic.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Node Registry** | `self.nodes` | List of node instances [scrapegraphai/graphs/base_graph.py:65]() |
| **Edge Map** | `self.edges` | Dictionary mapping from-node to to-node [scrapegraphai/graphs/base_graph.py:67]() |
| **Entry Point** | `self.entry_point` | The node name where execution starts [scrapegraphai/graphs/base_graph.py:68]() |
| **Conditional Setup** | `_set_conditional_node_edges` | Maps `true_node_name` and `false_node_name` for branching [scrapegraphai/graphs/base_graph.py:100-125]() |

### Execution Flow

The `execute` method handles the lifecycle of a graph run. It supports both standard execution and the Burr-integrated execution.

```mermaid
flowchart TB
    start["BaseGraph.execute(initial_state)"]
    check_burr{"self.use_burr?"}
    
    subgraph "Standard Execution (_execute_standard)"
        init["Initialize state & execution_info"]
        get_node["_get_node_by_name(entry_point)"]
        exec_node["_execute_node(current_node)"]
        next_node["_get_next_node()"]
        loop{"Next node exists?"}
    end

    subgraph "Burr Integration (BurrBridge)"
        bridge["BurrBridge(self)"]
        burr_exec["bridge.execute(initial_state)"]
    end

    start --> check_burr
    check_burr -->|No| init
    init --> get_node
    get_node --> exec_node
    exec_node --> next_node
    next_node --> loop
    loop -->|Yes| exec_node
    loop -->|No| finish["Return (state, info)"]

    check_burr -->|Yes| bridge
    bridge --> burr_exec
    burr_exec --> finish
```
Sources: [scrapegraphai/graphs/base_graph.py:198-229](), [scrapegraphai/graphs/base_graph.py:231-277]()

## AbstractGraph Class

The `AbstractGraph` class acts as a scaffolding for creating graph representations. It is responsible for parsing configurations and instantiating the Large Language Model (LLM) required for the nodes [scrapegraphai/graphs/abstract_graph.py:27-54]().

### LLM Model Creation (`_create_llm`)

The `_create_llm` function maps configuration strings to actual model instances.

1.  **Provider Resolution**: It checks if the provider is explicitly defined (e.g., `openai/gpt-4o`) or needs to be looked up in the `models_tokens` registry [scrapegraphai/graphs/abstract_graph.py:180-195]().
2.  **Rate Limiting**: It can wrap the LLM in an `InMemoryRateLimiter` if `requests_per_second` is specified in the config [scrapegraphai/graphs/abstract_graph.py:139-147]().
3.  **Provider Support**: It supports a wide range of providers including OpenAI, Azure, Anthropic, DeepSeek, and local models via Ollama [scrapegraphai/graphs/abstract_graph.py:158-178]().

### Configuration Parameters

The `AbstractGraph` extracts several global parameters from the `config` dictionary that are then passed to every node via `set_common_params` [scrapegraphai/graphs/abstract_graph.py:110-120]().

| Parameter | Source Key | Description |
|-----------|------------|-------------|
| `headless` | `config["headless"]` | Whether to run browsers without a GUI [scrapegraphai/graphs/abstract_graph.py:72]() |
| `verbose` | `config["verbose"]` | Controls logging verbosity [scrapegraphai/graphs/abstract_graph.py:71]() |
| `timeout` | `config["timeout"]` | Global timeout for operations (default 480s) [scrapegraphai/graphs/abstract_graph.py:78]() |
| `cache_path`| `config["cache_path"]`| Local path for caching fetched data [scrapegraphai/graphs/abstract_graph.py:74]() |

Sources: [scrapegraphai/graphs/abstract_graph.py:63-78](), [scrapegraphai/helpers/models_tokens.py:5-73]()

## State Dictionary Pattern

Communication between nodes is handled via a shared dictionary called `state`. Nodes declare their dependencies using a boolean-like expression string.

-   **Inputs**: A node retrieves values from the state based on keys defined in its `input` attribute [scrapegraphai/nodes/graph_iterator_node.py:97-99]().
-   **Outputs**: After execution, the node returns a dictionary that updates the global state with keys defined in its `output` attribute [scrapegraphai/nodes/graph_iterator_node.py:145]().

In the `BaseGraph`, the `_execute_node` function manages this lifecycle, ensuring that LLM callbacks are tracked and execution times are recorded for each step [scrapegraphai/graphs/base_graph.py:279-315]().

## Burr Integration

The `BurrBridge` class allows ScrapeGraphAI to leverage the [Burr](https://github.com/DAGWorks-Inc/burr) framework for state management and execution tracking.

-   **BurrNodeBridge**: Wraps a standard `BaseNode` into a Burr `Action`. It maps the node's `input` to Burr `reads` and `output` to Burr `writes` [scrapegraphai/integrations/burr_bridge.py:45-74]().
-   **Application Building**: The bridge constructs a Burr `Application` using the nodes as actions and the `BaseGraph.edges` as transitions [scrapegraphai/integrations/burr_bridge.py:122-165]().

Sources: [scrapegraphai/integrations/burr_bridge.py:93-120](), [scrapegraphai/graphs/abstract_graph.py:102-108]()

## Telemetry and Logging

The system tracks graph executions to provide insights into model performance and usage patterns.

-   **Telemetry Trigger**: At the end of a `BaseGraph` execution, `log_graph_execution` is called [scrapegraphai/graphs/base_graph.py:317-335]().
-   **Data Captured**: Includes the prompt, schema, LLM model, source type, and execution time [scrapegraphai/telemetry/telemetry.py:159-173]().
-   **Anonymity**: Telemetry is sent to an external endpoint asynchronously using a daemon thread to avoid blocking the main execution [scrapegraphai/telemetry/telemetry.py:145-152]().

Sources: [scrapegraphai/telemetry/telemetry.py:11-12](), [scrapegraphai/telemetry/telemetry.py:70-77]()

## Graph Execution Entities

This diagram bridges the conceptual "Natural Language" requirements to the "Code Entities" that manage the execution flow.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        prompt["'Extract price from example.com'"]
        schema["Pydantic Schema"]
    end

    subgraph "Code Entity Space"
        AG["AbstractGraph (Config Parser)"]
        BG["BaseGraph (Orchestrator)"]
        LLM["init_chat_model (LLM Instance)"]
        State["State (Dict)"]
        Node["BaseNode.execute()"]
    end

    prompt --> AG
    schema --> AG
    AG --> LLM
    AG --> BG
    BG --> State
    State --> Node
    Node --> State
```
Sources: [scrapegraphai/graphs/abstract_graph.py:56-77](), [scrapegraphai/graphs/base_graph.py:231-250](), [scrapegraphai/nodes/graph_iterator_node.py:46-79]()

---

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/graphs/__init__.py](scrapegraphai/graphs/__init__.py)
- [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py](scrapegraphai/graphs/smart_scraper_multi_batch_graph.py)
- [scrapegraphai/helpers/__init__.py](scrapegraphai/helpers/__init__.py)
- [scrapegraphai/helpers/nodes_metadata.py](scrapegraphai/helpers/nodes_metadata.py)
- [scrapegraphai/nodes/__init__.py](scrapegraphai/nodes/__init__.py)
- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/batch_generate_answer_node.py](scrapegraphai/nodes/batch_generate_answer_node.py)
- [scrapegraphai/utils/batch_api.py](scrapegraphai/utils/batch_api.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [tests/test_batch_api.py](tests/test_batch_api.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



The Node System provides the modular processing components that execute within graph-based workflows. Each node performs a specific operation (fetching, parsing, analyzing, generating) and communicates through a shared state dictionary. All nodes inherit from the `BaseNode` abstract class, which defines the execution contract and input/output handling.

For graph orchestration and execution flow, see [Graph System](scrapegraphai/graphs/base_graph.py). For specific node usage in scraping workflows, see [Core Components](scrapegraphai/nodes/__init__.py).

## BaseNode Abstract Class

The `BaseNode` class ([scrapegraphai/nodes/base_node.py:12-235]()) defines the interface that all nodes must implement. It provides state-driven execution, input key parsing, and configuration management.

### BaseNode Class Definition

**`BaseNode` Attributes and Methods**

```mermaid
graph TB
    subgraph "scrapegraphai/nodes/base_node.py"
        BaseNode["BaseNode (ABC)"]
        
        BaseNode --> Attributes["Attributes:<br/>• node_name: str<br/>• node_type: str<br/>• input: str<br/>• output: List[str]<br/>• min_input_len: int<br/>• node_config: Optional[dict]<br/>• logger: Logger"]
        
        BaseNode --> AbstractMethod["@abstractmethod<br/>execute(state: dict) -> dict"]
        
        BaseNode --> PublicMethods["Public Methods:<br/>• get_input_keys(state: dict) -> List[str]<br/>• update_config(params: dict, overwrite: bool)"]
        
        BaseNode --> PrivateMethods["Private Methods:<br/>• _parse_input_keys(state, expression)<br/>• _validate_input_keys(input_keys)"]
    end
    
    subgraph "node_type Values"
        NodeTypes["'node' | 'conditional_node'"]
    end
    
    BaseNode --> NodeTypes
```

Sources: [scrapegraphai/nodes/base_node.py:12-83](), [scrapegraphai/nodes/base_node.py:84-118]()

### Constructor Signature

All nodes call `super().__init__()` with standardized parameters:

```python
def __init__(
    self,
    node_name: str,
    node_type: str,  # "node" or "conditional_node"
    input: str,      # Boolean expression: "key1 & key2" or "key1 | key2"
    output: List[str],
    min_input_len: int = 1,
    node_config: Optional[dict] = None
)
```

Sources: [scrapegraphai/nodes/base_node.py:48-68]()

## Node Execution Pattern

Every node follows a standardized execution pattern implemented in the `execute()` method. The node reads from state, processes data, and writes results back to state.

### Standard Node Execution Flow

**Execution Lifecycle with Actual Method Calls**

```mermaid
graph TB
    subgraph "execute(state: dict) Implementation Pattern"
        Start["execute(state) called"] --> Log["self.logger.info(f'--- Executing {self.node_name} Node ---')"]
        Log --> GetKeys["input_keys = self.get_input_keys(state)"]
        GetKeys --> Parse["# Calls _parse_input_keys(state, self.input)"]
        Parse --> Validate["# Calls _validate_input_keys(input_keys)"]
        Validate --> Extract["input_data = [state[key] for key in input_keys]"]
        Extract --> ProcessLogic["# Node-specific processing logic<br/>result = process(input_data)"]
        ProcessLogic --> UpdateState["state.update({self.output[0]: result})"]
        UpdateState --> Return["return state"]
    end
```

Sources: [scrapegraphai/nodes/base_node.py:98-118](), [scrapegraphai/nodes/base_node.py:71-82]()

## State Dictionary Communication

Nodes communicate exclusively through the `state` dictionary, which is passed through the execution graph. Each node reads required keys using `get_input_keys()` and writes results using `state.update()`.

### Common State Keys by Node Type

Metadata regarding node inputs and outputs is maintained in a centralized helper [scrapegraphai/helpers/nodes_metadata.py:5-84]().

| Node Type | Reads From State | Writes To State | Description |
|-----------|-----------------|-----------------|-------------|
| `FetchNode` | `url` | `document` | Fetches content from URL or path. |
| `ParseNode` | `document`, `doc_type` | `parsed_document` | Extracts specific data from content. |
| `GenerateAnswerNode` | `user_input`, `parsed_document` | `answer` | Generates answer based on extracted data. |
| `RAGNode` | `user_input`, `document` | `relevant_chunks` | Compresses text via retrieval. |
| `SearchInternetNode` | `user_input` | `url` | Finds search result URLs. |
| `ImageToTextNode` | `image_data` | `image_text` | Interprets visual information. |
| `TextToSpeechNode` | `text` | `speech_audio` | Converts text to audio bytes. |
| `BatchGenerateAnswerNode` | `user_prompt`, `parsed_docs`, `urls` | `results` | Submits multiple prompts to OpenAI Batch API. |

Sources: [scrapegraphai/helpers/nodes_metadata.py:5-84](), [scrapegraphai/nodes/batch_generate_answer_node.py:144-160]()

## Input Expression System

The `input` parameter in `BaseNode.__init__()` accepts boolean expressions that define which state keys a node requires. The `_parse_input_keys()` method evaluates these expressions at runtime.

### Expression Language Syntax

The `parse_expression` utility ([scrapegraphai/utils/parse_state_keys.py:8-103]()) handles the logic for resolving complex boolean expressions involving state keys.

**Supported Operators**

| Expression | Evaluation Logic | Example Match |
|------------|------------------|---------------|
| `"doc"` | Single key required | `state = {"doc": [...]}` |
| `"doc & url"` | Both keys required (AND) | `state = {"doc": [...], "url": "..."}` |
| `"doc \| url"` | Either key required (OR) | `state = {"doc": [...]}` or `{"url": "..."}` |
| `"(doc \| html) & url"` | Grouped expressions | `state = {"doc": [...], "url": "..."}` |

Sources: [scrapegraphai/nodes/base_node.py:136-235](), [scrapegraphai/utils/parse_state_keys.py:8-34]()

### Input Key Resolution Process

**`_parse_input_keys(state, expression)` Logic Flow**

```mermaid
graph TB
    subgraph "BaseNode._parse_input_keys() - base_node.py:136-235"
        Expression["input expression string"] --> Validate1["Validate: no adjacent keys without operators"]
        Validate1 --> Validate2["Validate: no operators at start/end"]
        Validate2 --> Validate3["Validate: balanced parentheses"]
        Validate3 --> RemoveSpaces["expression = expression.replace(' ', '')"]
        RemoveSpaces --> EvalWithParens["evaluate_expression(expression)"]
        EvalWithParens --> FindParens["while '(' in expression:<br/>  find innermost parentheses"]
        FindParens --> EvalSimple["evaluate_simple_expression(sub_exp)"]
        EvalSimple --> SplitOR["for or_segment in exp.split('|'):"]
        SplitOR --> SplitAND["and_segment = or_segment.split('&')"]
        SplitAND --> CheckAll["if all(elem in state for elem in and_segment):"]
        CheckAll --> ReturnKeys["return [elem for elem in and_segment]"]
    end
```

Sources: [scrapegraphai/nodes/base_node.py:136-235](), [scrapegraphai/utils/parse_state_keys.py:36-103]()

## Node Type Taxonomy

The framework provides 30+ concrete node implementations, organized into functional categories in [scrapegraphai/nodes/__init__.py:37-77]().

### Complete Node Class Hierarchy

**All Node Classes from `scrapegraphai/nodes/__init__.py`**

```mermaid
graph TB
    subgraph "Base Classes"
        BaseNode["BaseNode<br/>(abstract)"]
        ConditionalNode["ConditionalNode"]
        GraphIteratorNode["GraphIteratorNode"]
    end
    
    subgraph "Data Acquisition"
        FetchNode["FetchNode"]
        FetchNodeLevelK["FetchNodeLevelK"]
        FetchScreenNode["FetchScreenNode"]
        RobotsNode["RobotsNode"]
    end
    
    subgraph "Content Transformation"
        ParseNode["ParseNode"]
        ParseNodeDepthK["ParseNodeDepthK"]
        MarkdownifyNode["MarkdownifyNode"]
        HtmlAnalyzerNode["HtmlAnalyzerNode"]
    end
    
    subgraph "Analysis"
        GetProbableTagsNode["GetProbableTagsNode"]
        DescriptionNode["DescriptionNode"]
        ReasoningNode["ReasoningNode"]
        PromptRefinerNode["PromptRefinerNode"]
    end
    
    subgraph "LLM Generation"
        GenerateAnswerNode["GenerateAnswerNode"]
        GenerateAnswerNodeKLevel["GenerateAnswerNodeKLevel"]
        GenerateAnswerCSVNode["GenerateAnswerCSVNode"]
        GenerateAnswerFromImageNode["GenerateAnswerFromImageNode"]
        GenerateAnswerOmniNode["GenerateAnswerOmniNode"]
        GenerateCodeNode["GenerateCodeNode"]
        GenerateScraperNode["GenerateScraperNode"]
        BatchGenerateAnswerNode["BatchGenerateAnswerNode"]
    end
    
    subgraph "Search & Discovery"
        SearchInternetNode["SearchInternetNode"]
        SearchLinkNode["SearchLinkNode"]
        SearchLinksWithContext["SearchLinksWithContext"]
    end
    
    subgraph "Aggregation"
        ConcatAnswersNode["ConcatAnswersNode"]
        MergeAnswersNode["MergeAnswersNode"]
        MergeGeneratedScriptsNode["MergeGeneratedScriptsNode"]
    end
    
    subgraph "Media Processing"
        ImageToTextNode["ImageToTextNode"]
        TextToSpeechNode["TextToSpeechNode"]
    end
    
    subgraph "Advanced"
        RAGNode["RAGNode<br/>(Vector DB)"]
    end
    
    BaseNode --> FetchNode
    BaseNode --> ParseNode
    BaseNode --> GenerateAnswerNode
    BaseNode --> RAGNode
    BaseNode --> ConditionalNode
    BaseNode --> GraphIteratorNode
    BaseNode --> BatchGenerateAnswerNode
```

Sources: [scrapegraphai/nodes/__init__.py:1-77]()

## Utility Support

Nodes rely on several utility functions for specialized data processing:

- **Markdown Conversion**: `convert_to_md` uses `html2text` to transform HTML into clean Markdown for LLM consumption [scrapegraphai/utils/convert_to_md.py:10-32]().
- **Audio Management**: `save_audio_from_bytes` handles the persistence of binary audio data generated by `TextToSpeechNode` [scrapegraphai/utils/save_audio_from_bytes.py:9-28]().
- **State Key Parsing**: `parse_expression` provides the logic engine for the node input system [scrapegraphai/utils/parse_state_keys.py:8-103]().
- **Batch API**: `BatchGenerateAnswerNode` utilizes `batch_api.py` utilities to manage OpenAI Batch requests, including `create_batch`, `poll_batch_until_complete`, and `retrieve_batch_results` [scrapegraphai/nodes/batch_generate_answer_node.py:19-25]().

Sources: [scrapegraphai/utils/convert_to_md.py:10-32](), [scrapegraphai/utils/save_audio_from_bytes.py:9-28](), [scrapegraphai/utils/parse_state_keys.py:8-103](), [scrapegraphai/nodes/batch_generate_answer_node.py:19-25]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/smart_scraper_graph/nvidia/smart_scraper_nvidia.py](examples/smart_scraper_graph/nvidia/smart_scraper_nvidia.py)
- [scrapegraphai/graphs/abstract_graph.py](scrapegraphai/graphs/abstract_graph.py)
- [scrapegraphai/helpers/models_tokens.py](scrapegraphai/helpers/models_tokens.py)
- [scrapegraphai/models/__init__.py](scrapegraphai/models/__init__.py)
- [scrapegraphai/models/clod.py](scrapegraphai/models/clod.py)
- [scrapegraphai/models/deepseek.py](scrapegraphai/models/deepseek.py)
- [scrapegraphai/models/minimax.py](scrapegraphai/models/minimax.py)
- [scrapegraphai/models/nvidia.py](scrapegraphai/models/nvidia.py)
- [scrapegraphai/models/oneapi.py](scrapegraphai/models/oneapi.py)
- [scrapegraphai/models/openai_itt.py](scrapegraphai/models/openai_itt.py)
- [scrapegraphai/models/openai_tts.py](scrapegraphai/models/openai_tts.py)
- [scrapegraphai/utils/custom_callback.py](scrapegraphai/utils/custom_callback.py)
- [scrapegraphai/utils/llm_callback_manager.py](scrapegraphai/utils/llm_callback_manager.py)
- [scrapegraphai/utils/model_costs.py](scrapegraphai/utils/model_costs.py)
- [scrapegraphai/utils/output_parser.py](scrapegraphai/utils/output_parser.py)
- [tests/graphs/.env.example](tests/graphs/.env.example)
- [tests/graphs/smart_scraper_clod_test.py](tests/graphs/smart_scraper_clod_test.py)
- [tests/graphs/smart_scraper_fireworks_test.py](tests/graphs/smart_scraper_fireworks_test.py)
- [tests/graphs/smart_scraper_multi_lite_graph_openai_test.py](tests/graphs/smart_scraper_multi_lite_graph_openai_test.py)
- [tests/graphs/smart_scraper_openai_test.py](tests/graphs/smart_scraper_openai_test.py)
- [tests/test_minimax_models.py](tests/test_minimax_models.py)
- [tests/utils/output_parser_test.py](tests/utils/output_parser_test.py)

</details>



ScrapeGraphAI provides a unified LLM integration layer supporting 20+ providers through a combination of LangChain's native interfaces and custom wrapper implementations. The system handles model instantiation, token limit resolution, cost tracking, and callback management through the `AbstractGraph._create_llm()` method and supporting utilities.

**Key Components:**
- `AbstractGraph._create_llm()` - LLM initialization and provider resolution [[scrapegraphai/graphs/abstract_graph.py:121-274]()]
- `models_tokens` - Registry of models across 13+ providers [[scrapegraphai/helpers/models_tokens.py:5-338]()]
- `CustomLLMCallbackManager` - Thread-safe callback and cost tracking [[scrapegraphai/utils/llm_callback_manager.py:21-76]()]
- Custom wrappers - `Nvidia`, `DeepSeek`, `XAI`, `CLoD`, `OneApi`, `MiniMax` [[scrapegraphai/models/__init__.py:1-15]()]

## LLM Provider Architecture

The LLM provider architecture in `AbstractGraph._create_llm()` distinguishes between two integration paths: native LangChain support via `init_chat_model()` and custom wrapper classes for providers requiring special handling.

### Provider Integration Decision Tree

```mermaid
flowchart TD
    config["llm_config: dict"]
    create_llm["AbstractGraph._create_llm()"]
    model_instance_check{"'model_instance'\nin llm_params?"}
    
    config --> create_llm
    create_llm --> model_instance_check
    
    model_instance_check -->|Yes| return_instance["Return llm_params['model_instance']"]
    model_instance_check -->|No| known_providers_check["Check known_providers set"]
    
    known_providers_check --> provider_detection{"Provider in\ncustom set?"}
    
    provider_detection -->|No| langchain_native["init_chat_model(**llm_params)"]
    provider_detection -->|Yes| custom_switch{"model_provider"}
    
    langchain_native --> standard_models["ChatOpenAI\nAzureChatOpenAI\nChatBedrock\nChatAnthropic\nChatGoogleGenerativeAI\nChatGroq\nChatMistralAI"]
    
    custom_switch -->|nvidia| nvidia_class["Nvidia(**llm_params)"]
    custom_switch -->|deepseek| deepseek_class["DeepSeek(**llm_params)"]
    custom_switch -->|xai| xai_class["XAI(**llm_params)"]
    custom_switch -->|clod| clod_class["CLoD(**llm_params)"]
    custom_switch -->|oneapi| oneapi_class["OneApi(**llm_params)"]
    custom_switch -->|minimax| minimax_class["MiniMax(**llm_params)"]
    
    standard_models --> llm_instance["LLM Instance"]
    nvidia_class --> llm_instance
    deepseek_class --> llm_instance
    xai_class --> llm_instance
    clod_class --> llm_instance
    oneapi_class --> llm_instance
    minimax_class --> llm_instance
```

**Known Providers Set** [[scrapegraphai/graphs/abstract_graph.py:158-178]()]:
```python
known_providers = {
    "openai", "azure_openai", "google_genai", "google_vertexai",
    "ollama", "oneapi", "nvidia", "groq", "anthropic", "bedrock",
    "mistralai", "hugging_face", "deepseek", "ernie", "fireworks",
    "clod", "togetherai", "xai", "minimax",
}
```

**Custom Provider Detection** [[scrapegraphai/graphs/abstract_graph.py:224-232]()]:
```python
if llm_params["model_provider"] not in {
    "oneapi", "nvidia", "ernie", "deepseek", 
    "togetherai", "clod", "xai", "minimax"
}:
    # Use LangChain native initialization
    return init_chat_model(**llm_params)
```

Sources:
- [scrapegraphai/graphs/abstract_graph.py:121-274]()
- [scrapegraphai/graphs/abstract_graph.py:158-178]()
- [scrapegraphai/models/__init__.py:1-15]()

## Model Registry System

The `models_tokens` dictionary in `helpers/models_tokens.py` serves as the central registry for token limits. This registry is queried during LLM initialization to set `AbstractGraph.model_token` [[scrapegraphai/graphs/abstract_graph.py:208-221]()].

### models_tokens Structure

**Model Registry Structure** [[scrapegraphai/helpers/models_tokens.py:5-338]()]:

```mermaid
graph TB
    models_tokens["models_tokens: dict"]
    
    models_tokens --> openai["'openai': 50+ models"]
    models_tokens --> azure["'azure_openai': 40+ models"]
    models_tokens --> google_genai["'google_genai': 7 models"]
    models_tokens --> google_vertex["'google_vertexai': 8 models"]
    models_tokens --> ollama["'ollama': 50+ models"]
    models_tokens --> nvidia_nim["'nvidia': 17 models"]
    models_tokens --> groq["'groq': 9 models"]
    
    openai --> openai_examples["'gpt-4o': 128000\n'o1-preview': 200000\n'gpt-4.5': 128000"]
    ollama --> ollama_examples["'llama3.3': 128000\n'mistral-large': 128000\n'phi3:14b': 128000"]
    google_vertex --> vertex_examples["'gemini-2.0-pro': 2000000"]
```

### Token Resolution in _create_llm()

**Token Limit Resolution Flow** [[scrapegraphai/graphs/abstract_graph.py:208-221]()]:

```mermaid
flowchart TD
    check_explicit{"llm_params.get\n('model_tokens')?"}
    
    check_explicit -->|"Not None"| set_explicit["self.model_token =\nllm_params['model_tokens']"]
    check_explicit -->|"None"| lookup_registry["models_tokens\n[provider][model]"]
    
    lookup_registry -->|"Found"| set_from_registry["self.model_token =\nmodels_tokens[provider][model]"]
    lookup_registry -->|"KeyError"| print_warning["Print warning:\n'Max input tokens not found'"]
    
    print_warning --> set_default["self.model_token = 8192"]
    
    set_explicit --> used_by_nodes["Used by ParseNode\nfor chunking"]
    set_from_registry --> used_by_nodes
    set_default --> used_by_nodes
```

### Provider Resolution Logic

**Provider Detection** [[scrapegraphai/graphs/abstract_graph.py:180-202]()]:

| Pattern | Provider Resolution | Example |
|---------|---------------------|---------|
| `"provider/model"` | Split on `/`, extract provider | `"openai/gpt-4o"` → `model_provider="openai"` |
| `"model"` only | Search `models_tokens` keys | `"gpt-4o"` → finds in `models_tokens["openai"]` |
| Multiple matches | Use first found, print warning | `"llama3"` found in multiple providers |

Sources:
- [scrapegraphai/helpers/models_tokens.py:5-338]()
- [scrapegraphai/graphs/abstract_graph.py:180-221]()

## LLM Initialization Flow

The LLM initialization follows a hierarchical pattern: `AbstractGraph.__init__()` creates the LLM via `_create_llm()`, stores it in `self.llm_model`, then distributes it to nodes via `set_common_params()` [[scrapegraphai/graphs/abstract_graph.py:56-100]()].

### Complete Initialization Sequence

**AbstractGraph Initialization to Node Distribution** [[scrapegraphai/graphs/abstract_graph.py:56-120]()]:

```mermaid
sequenceDiagram
    participant User
    participant AbstractGraph
    participant _create_llm
    participant models_tokens
    participant init_chat_model
    participant Nodes
    
    User->>AbstractGraph: __init__(prompt, config, source, schema)
    AbstractGraph->>_create_llm: _create_llm(config["llm"])
    
    _create_llm->>_create_llm: llm_defaults = {"streaming": False}
    _create_llm->>_create_llm: Extract rate_limit params
    
    alt model_instance provided
        _create_llm-->>AbstractGraph: return llm_params["model_instance"]
    else provider resolution needed
        _create_llm->>models_tokens: Lookup provider and token limit
        _create_llm->>_create_llm: self.model_token = token_limit
        
        alt Standard provider
            _create_llm->>init_chat_model: init_chat_model(**llm_params)
        else Custom provider
            _create_llm->>_create_llm: Instantiate custom class (e.g. Nvidia)
        end
        _create_llm-->>AbstractGraph: LLM instance
    end
    
    AbstractGraph->>AbstractGraph: set_common_params(common_params, overwrite=True)
    loop For each node in self.graph.nodes
        AbstractGraph->>Nodes: node.update_config(params, overwrite)
    end
```

### Rate Limiting Configuration

**InMemoryRateLimiter Integration** [[scrapegraphai/graphs/abstract_graph.py:137-149]()]:

```python
rate_limit_params = llm_params.pop("rate_limit", {})
if rate_limit_params:
    requests_per_second = rate_limit_params.get("requests_per_second")
    if requests_per_second is not None:
        llm_params["rate_limiter"] = InMemoryRateLimiter(
            requests_per_second=requests_per_second
        )
    if "max_retries" in rate_limit_params:
        llm_params["max_retries"] = rate_limit_params.get("max_retries")
```

Sources:
- [scrapegraphai/graphs/abstract_graph.py:56-149]()

## Callback Management System

The callback system provides thread-safe token tracking and cost estimation through `CustomLLMCallbackManager` and provider-specific callback handlers.

### Callback Architecture

**CustomLLMCallbackManager Integration** [[scrapegraphai/utils/llm_callback_manager.py:21-76]()]:

```mermaid
graph TB
    ExclusiveGet["exclusive_get_callback(llm_model, llm_model_name)"]
    ExclusiveGet --> Lock["threading.Lock().acquire(blocking=False)"]
    Lock --> ProviderCheck{"Provider Type?"}
    
    ProviderCheck -->|"MiniMax"| MiniMaxCB["get_custom_callback(llm_model_name, service_tier)"]
    ProviderCheck -->|"ChatOpenAI / Azure"| OpenAI["get_openai_callback()"]
    ProviderCheck -->|"ChatBedrock + Claude"| Bedrock["get_bedrock_anthropic_callback()"]
    ProviderCheck -->|"Other"| Custom["get_custom_callback(llm_model_name)"]
    
    Custom --> Handler["CustomCallbackHandler(llm_model_name)"]
```

### CustomCallbackHandler Implementation

**Token Tracking State** [[scrapegraphai/utils/custom_callback.py:66-88]()]:

```python
class CustomCallbackHandler(BaseCallbackHandler):
    total_tokens: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    successful_requests: int = 0
    total_cost: float = 0.0

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        # Collect token usage from usage_metadata or llm_output
        # Calculate tiered costs via get_token_cost_for_model
```

Sources:
- [scrapegraphai/utils/llm_callback_manager.py:21-76]()
- [scrapegraphai/utils/custom_callback.py:66-169]()

## Cost Tracking System

The cost tracking system supports standard per-1k-token pricing and complex tiered pricing for models like `MiniMax-M3`.

### Tiered Pricing Logic

**Tiered Cost Retrieval** [[scrapegraphai/utils/model_costs.py:115-150]()]:

| Model | Service Tier | Context Window | Input Rate | Output Rate |
|-------|--------------|----------------|------------|-------------|
| **MiniMax-M3** | standard | <= 512k tokens | $0.0003 | $0.0012 |
| **MiniMax-M3** | standard | > 512k tokens | $0.0006 | $0.0024 |
| **MiniMax-M3** | priority | <= 512k tokens | $0.00045 | $0.0018 |
| **MiniMax-M3** | priority | > 512k tokens | $0.0009 | $0.0036 |

**Calculation Function** [[scrapegraphai/utils/model_costs.py:153-186]()]:
The `get_model_cost_per_1k_tokens` function checks `MODEL_COST_TIERS_PER_1K_TOKENS` first. If a model is not found there, it falls back to the flat rates in `MODEL_COST_PER_1K_TOKENS_INPUT` and `MODEL_COST_PER_1K_TOKENS_OUTPUT`.

Sources:
- [scrapegraphai/utils/model_costs.py:5-186]()
- [scrapegraphai/utils/custom_callback.py:25-63]()

## Custom Provider Wrapper Pattern

Custom providers use wrapper classes that either extend `ChatOpenAI` (for OpenAI-compatible APIs) or implement lazy loading for optional dependencies.

### OpenAI-Compatible Wrappers

**MiniMax Implementation** [[scrapegraphai/models/minimax.py:11-27]()]:

```python
class MiniMax(ChatOpenAI):
    def __init__(self, **llm_config):
        if "api_key" in llm_config:
            llm_config["openai_api_key"] = llm_config.pop("api_key")
        if "base_url" not in llm_config and "openai_api_base" not in llm_config:
            llm_config["openai_api_base"] = "https://api.minimax.io/v1"
        super().__init__(**llm_config)
```

### Nvidia Lazy Import Pattern

**Nvidia Implementation** [[scrapegraphai/models/nvidia.py:6-32]()]:

```python
class Nvidia:
    def __new__(cls, **llm_config):
        try:
            from langchain_nvidia_ai_endpoints import ChatNVIDIA
        except ImportError:
            raise ImportError("Please install langchain-nvidia-ai-endpoints")

        if "api_key" in llm_config:
            llm_config["nvidia_api_key"] = llm_config.pop("api_key")

        return ChatNVIDIA(**llm_config)
```

Sources:
- [scrapegraphai/models/minimax.py:8-27]()
- [scrapegraphai/models/nvidia.py:6-32]()
- [scrapegraphai/models/oneapi.py:1-20]()
- [scrapegraphai/models/__init__.py:1-15]()

## Structured Output Handling

The framework uses specialized output parsers to handle model-specific quirks, such as DeepSeek's tendency to echo doubled braces [[scrapegraphai/utils/output_parser.py:14-26]()].

### Tolerant JSON Parsing

**TolerantJsonOutputParser** [[scrapegraphai/utils/output_parser.py:29-50]()]:

```python
class TolerantJsonOutputParser(JsonOutputParser):
    def parse_result(self, result: List[Generation], *, partial: bool = False) -> Any:
        try:
            return super().parse_result(result, partial=partial)
        except OutputParserException:
            text = result[0].text
            normalized = _strip_doubled_braces(text)
            if normalized != text:
                return super().parse_result(
                    [Generation(text=normalized)], partial=partial
                )
            raise
```

Sources:
- [scrapegraphai/utils/output_parser.py:1-140]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/builders/__init__.py](scrapegraphai/builders/__init__.py)
- [scrapegraphai/docloaders/__init__.py](scrapegraphai/docloaders/__init__.py)
- [scrapegraphai/docloaders/chromium.py](scrapegraphai/docloaders/chromium.py)
- [scrapegraphai/docloaders/plasmate.py](scrapegraphai/docloaders/plasmate.py)
- [scrapegraphai/graphs/script_creator_graph.py](scrapegraphai/graphs/script_creator_graph.py)
- [scrapegraphai/graphs/smart_scraper_graph.py](scrapegraphai/graphs/smart_scraper_graph.py)
- [scrapegraphai/graphs/speech_graph.py](scrapegraphai/graphs/speech_graph.py)
- [scrapegraphai/nodes/fetch_node.py](scrapegraphai/nodes/fetch_node.py)
- [scrapegraphai/nodes/generate_answer_csv_node.py](scrapegraphai/nodes/generate_answer_csv_node.py)
- [scrapegraphai/nodes/generate_answer_node.py](scrapegraphai/nodes/generate_answer_node.py)
- [scrapegraphai/nodes/generate_answer_omni_node.py](scrapegraphai/nodes/generate_answer_omni_node.py)
- [scrapegraphai/nodes/get_probable_tags_node.py](scrapegraphai/nodes/get_probable_tags_node.py)
- [scrapegraphai/nodes/image_to_text_node.py](scrapegraphai/nodes/image_to_text_node.py)
- [scrapegraphai/nodes/merge_answers_node.py](scrapegraphai/nodes/merge_answers_node.py)
- [scrapegraphai/nodes/parse_node.py](scrapegraphai/nodes/parse_node.py)
- [scrapegraphai/nodes/rag_node.py](scrapegraphai/nodes/rag_node.py)
- [scrapegraphai/nodes/text_to_speech_node.py](scrapegraphai/nodes/text_to_speech_node.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_plasmate.py](tests/test_plasmate.py)

</details>



ScrapeGraphAI's core components consist of three fundamental building blocks:

1.  **Graph Classes** - Orchestrate scraping workflows by composing nodes into execution pipelines.
2.  **Node Classes** - Execute specific processing tasks (fetching, parsing, generation, etc.).
3.  **Utility Functions** - Provide shared functionality for HTML processing, schema transformation, and output parsing.

All components are built on top of the base abstractions defined in `AbstractGraph` and `BaseNode`, which establish the framework's execution model and state-passing mechanism.

## Component Architecture

**Core Component Organization**

```mermaid
graph TB
    subgraph "scrapegraphai.graphs"
        [AbstractGraph] --> [SmartScraperGraph]
        [AbstractGraph] --> [SearchGraph]
        [AbstractGraph] --> [ScriptCreatorGraph]
        [AbstractGraph] --> [SpeechGraph]
        
        subgraph "Single-Source Graphs"
            [SmartScraperGraph]
            [JSONScraperGraph]
            [CSVScraperGraph]
        end
        
        subgraph "Multi-Source Graphs"
            [SearchGraph]
            [SmartScraperMultiGraph]
        end
    end
    
    subgraph "scrapegraphai.nodes"
        [BaseNode] --> [FetchNode]
        [BaseNode] --> [ParseNode]
        [BaseNode] --> [GenerateAnswerNode]
        [BaseNode] --> [RAGNode]
        
        subgraph "Data Acquisition"
            [FetchNode]
            [SearchInternetNode]
        end
        
        subgraph "Processing"
            [ParseNode]
            [MarkdownifyNode]
            [ImageToTextNode]
        end
        
        subgraph "Generation"
            [GenerateAnswerNode]
            [GenerateAnswerCSVNode]
            [GenerateAnswerOmniNode]
            [GenerateScraperNode]
        end
    end
    
    [SmartScraperGraph] -.-> [FetchNode]
    [SmartScraperGraph] -.-> [ParseNode]
    [SmartScraperGraph] -.-> [GenerateAnswerNode]
    
    [ScriptCreatorGraph] -.-> [GenerateScraperNode]
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:25-199](), [scrapegraphai/graphs/script_creator_graph.py:14-113](), [scrapegraphai/nodes/__init__.py:1-78]()

The component architecture separates concerns into three layers:
*   **Graph Layer**: Workflow orchestration via `AbstractGraph` and specialized subclasses.
*   **Node Layer**: Individual processing units via `BaseNode` and functional subclasses.
*   **Utility Layer**: Shared functions for common operations like `cleanup_html` and `convert_to_md`.

## Graph Components

All graph classes inherit from `AbstractGraph` and must implement the `_create_graph()` method to define their node composition and execution flow. For example, `SmartScraperGraph` dynamically adjusts its node list based on configuration flags like `html_mode`, `reasoning`, and `reattempt` [scrapegraphai/graphs/smart_scraper_graph.py:177-199]().

**Graph Interface and Execution Flow**

```mermaid
classDiagram
    class AbstractGraph {
        <<abstract>>
        +str prompt
        +str source
        +dict config
        +BaseModel schema
        +_create_graph()* BaseGraph
        +run()
    }
    
    class SmartScraperGraph {
        +verbose bool
        +_create_graph() BaseGraph
    }
    
    class ScriptCreatorGraph {
        +str library
        +_create_graph() BaseGraph
    }

    class BaseGraph {
        +List nodes
        +List edges
        +execute(initial_state)
    }
    
    AbstractGraph <|-- SmartScraperGraph
    AbstractGraph <|-- ScriptCreatorGraph
    AbstractGraph --> BaseGraph : initializes
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:25-72](), [scrapegraphai/graphs/script_creator_graph.py:14-59](), [scrapegraphai/graphs/speech_graph.py:19-56]()

### Graph Categories

| Category | Graphs | Detailed Docs |
| :--- | :--- | :--- |
| **Intelligent Scraping** | `SmartScraperGraph`, `SmartScraperLiteGraph` | [Smart Scraper Graph](#3.1) |
| **Multi-Page Search** | `SearchGraph`, `OmniSearchGraph`, `SearchLinkGraph` | [Search Graph](#3.2) |
| **Specialized Formats** | `CSVScraperGraph`, `JSONScraperGraph`, `XMLScraperGraph` | [Specialized Data Formats](#4.3) |
| **Multi-Modal** | `OmniScraperGraph`, `ScreenshotScraperGraph`, `SpeechGraph` | [Multi-Modal Processing](#4.6) |

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:25-30](), [scrapegraphai/graphs/speech_graph.py:19-22]()

## Node Components

Nodes are processing units that execute specific tasks within graph workflows. All nodes inherit from `BaseNode` [scrapegraphai/nodes/base_node.py]() and implement the `execute(state: dict) -> dict` method.

### Node Categories and Functions

*   **Data Acquisition**: `FetchNode` handles content retrieval from URLs, local directories, or files (PDF, CSV, JSON, XML, MD) [scrapegraphai/nodes/fetch_node.py:106-126](). It supports multiple backends including Playwright and Selenium via `ChromiumLoader` [scrapegraphai/nodes/fetch_node.py:13-22](). For details, see [FetchNode & Data Acquisition](#3.3).
*   **Content Parsing**: `ParseNode` processes document content, utilizing `Html2TextTransformer` for HTML-to-text conversion and splitting text into manageable chunks based on `chunk_size` [scrapegraphai/nodes/parse_node.py:173-186](). For details, see [Content Parsing](#3.4).
*   **Answer Generation**: The `GenerateAnswerNode` family uses LLMs to extract information. `GenerateAnswerNode` handles standard text [scrapegraphai/nodes/generate_answer_node.py:32-60](), while `GenerateAnswerCSVNode` is optimized for tabular data [scrapegraphai/nodes/generate_answer_csv_node.py:22-53](), and `GenerateAnswerOmniNode` supports multi-modal inputs including image descriptions [scrapegraphai/nodes/generate_answer_omni_node.py:27-52](). For details, see [Answer Generation](#3.5).
*   **RAG & Storage**: `RAGNode` compresses input tokens and stores documents in a vector database (e.g., Qdrant) for efficient retrieval [scrapegraphai/nodes/rag_node.py:10-35](). For details, see [RAG & Vector Storage](#4.4).
*   **Aggregation**: `MergeAnswersNode` combines answers from multiple graph instances or chunks into a single unified response [scrapegraphai/nodes/merge_answers_node.py:21-43]().

## Document Loaders

The framework utilizes specialized loaders to handle browser automation and content retrieval. `ChromiumLoader` serves as the primary engine for Playwright and Selenium, supporting headless modes, proxy rotation, and custom browser configurations [scrapegraphai/docloaders/chromium.py:39-66](). It also includes lazy-loading for `PlasmateLoader` to optimize import times [scrapegraphai/docloaders/__init__.py:4-14]().

For details, see [Document Loaders](#3.6).

## Web Search Integration

ScrapeGraphAI supports dynamic content discovery through search engine integration. The `SearchInternetNode` (detailed in child pages) orchestrates queries across multiple providers.

For details, see [Web Search Integration](#3.7).

## Summary

The core components of ScrapeGraphAI work together to provide a flexible and powerful system for intelligent web scraping:

1.  **Graphs** (e.g., `SmartScraperGraph`) orchestrate the overall workflow.
2.  **Nodes** (e.g., `FetchNode`, `ParseNode`) perform specific tasks in the processing pipeline.
3.  **Document Loaders** (e.g., `ChromiumLoader`) abstract content retrieval.
4.  **Utilities** offer common functionality for text and HTML processing.

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:97-129](), [scrapegraphai/nodes/base_node.py](), [scrapegraphai/docloaders/__init__.py:25-30]()

---

# Page: Smart Scraper Graph

# Smart Scraper Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [examples/smart_scraper_graph/ollama/smart_scraper_lite_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_lite_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_multi_concat_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_multi_concat_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_multi_lite_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_multi_lite_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_multi_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_multi_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_ollama.py)
- [examples/smart_scraper_graph/ollama/smart_scraper_schema_ollama.py](examples/smart_scraper_graph/ollama/smart_scraper_schema_ollama.py)
- [scrapegraphai/graphs/code_generator_graph.py](scrapegraphai/graphs/code_generator_graph.py)
- [scrapegraphai/graphs/document_scraper_graph.py](scrapegraphai/graphs/document_scraper_graph.py)
- [scrapegraphai/graphs/omni_scraper_graph.py](scrapegraphai/graphs/omni_scraper_graph.py)
- [scrapegraphai/graphs/script_creator_graph.py](scrapegraphai/graphs/script_creator_graph.py)
- [scrapegraphai/graphs/smart_scraper_graph.py](scrapegraphai/graphs/smart_scraper_graph.py)
- [scrapegraphai/graphs/smart_scraper_lite_graph.py](scrapegraphai/graphs/smart_scraper_lite_graph.py)
- [scrapegraphai/graphs/speech_graph.py](scrapegraphai/graphs/speech_graph.py)

</details>



`SmartScraperGraph` is the most commonly used graph in ScrapeGraphAI for intelligent single-page scraping. It orchestrates a pipeline of nodes that fetch content, optionally parse and reason over it, and generate structured answers using LLMs. The graph adapts its node composition dynamically based on configuration flags.

For multi-page scraping from search results, see [Search Graph](#3.2).

## Overview

`SmartScraperGraph` extends `AbstractGraph` and implements the `_create_graph()` method to construct a directed acyclic graph of processing nodes. The graph executes these nodes sequentially via `BaseGraph.execute()`, with each node reading from and writing to a shared state dictionary.

**SmartScraperGraph Data Flow**

```mermaid
graph LR
    Input["Input State<br/>{user_prompt, url|local_dir}"]
    Input --> FetchNode["FetchNode<br/>Retrieves content"]
    FetchNode --> StateDoc["State: doc"]
    StateDoc --> ParseNode["ParseNode<br/>(optional)"]
    ParseNode --> StateParsed["State: parsed_doc"]
    StateParsed --> ReasoningNode["ReasoningNode<br/>(optional)"]
    ReasoningNode --> GenerateAnswerNode["GenerateAnswerNode<br/>LLM synthesis"]
    GenerateAnswerNode --> StateAnswer["State: answer"]
    StateAnswer --> ConditionalNode["ConditionalNode<br/>(optional)"]
    ConditionalNode --> Output["Output: answer string"]
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:25-56](), [scrapegraphai/graphs/smart_scraper_graph.py:294-297]()

## Initialization and Configuration

The `SmartScraperGraph.__init__()` method accepts four parameters and delegates to `AbstractGraph` for LLM initialization.

**Initialization Signature**

```python
SmartScraperGraph(
    prompt: str,              # User query/instruction
    source: str,              # URL or local file path
    config: dict,             # Configuration dictionary
    schema: Optional[Type[BaseModel]] = None  # Output schema
)
```

The constructor determines the `input_key` based on the source type (e.g., `url` for HTTP sources or `local_dir` for local files) and extracts the `verbose` flag from the configuration.

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:58-70]()

## Class Hierarchy and Methods

`SmartScraperGraph` inherits from `AbstractGraph`, which provides the LLM initialization and graph execution framework. The class implements two primary methods: `_create_graph()` for pipeline construction and `run()` for execution.

**Class Structure with Code Entities**

```mermaid
classDiagram
    AbstractGraph <|-- SmartScraperGraph
    SmartScraperGraph ..> BaseGraph : creates via _create_graph()
    SmartScraperGraph ..> FetchNode : instantiates
    SmartScraperGraph ..> ParseNode : instantiates
    SmartScraperGraph ..> GenerateAnswerNode : instantiates
    SmartScraperGraph ..> ConditionalNode : instantiates
    SmartScraperGraph ..> ReasoningNode : instantiates
    BaseGraph o-- BaseNode : executes
    
    class AbstractGraph {
        +prompt: str
        +source: str
        +config: dict
        +schema: Optional[Type[BaseModel]]
        +llm_model
        +model_token: int
        +_create_graph()* BaseGraph
        +run()* str
    }
    
    class SmartScraperGraph {
        +input_key: str
        +verbose: bool
        +__init__(prompt, source, config, schema)
        +_create_graph() BaseGraph
        +run() str
    }
    
    class BaseGraph {
        +nodes: List[BaseNode]
        +edges: List[Tuple]
        +entry_point: BaseNode
        +graph_name: str
        +execute(initial_state) Tuple
    }
    
    class BaseNode {
        <<abstract>>
        +node_name: str
        +input: str
        +output: List[str]
        +node_config: dict
        +execute(state) dict
    }
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:25-70](), [scrapegraphai/graphs/abstract_graph.py:1-100]()

### Key Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `__init__(prompt, source, config, schema)` | None | Initializes graph instance, sets `input_key` and `verbose` |
| `_create_graph()` | `BaseGraph` | Constructs node pipeline based on configuration flags |
| `run()` | `str` | Executes graph and returns extracted answer |

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:58-70](), [scrapegraphai/graphs/smart_scraper_graph.py:72-292](), [scrapegraphai/graphs/smart_scraper_graph.py:294-297]()

## Node Pipeline Construction

The `_create_graph()` method instantiates nodes with specific input/output specifications and node configurations. Each node reads keys from the state dictionary, performs processing, and writes results back to state.

**State Dictionary Flow Through Nodes**

```mermaid
graph TB
    State["state: dict"]
    
    subgraph FetchNodeBox["FetchNode.execute(state)"]
        FetchInput["Reads: state['url'] or state['local_dir']"]
        FetchProcess["Fetches content via ChromiumLoader"]
        FetchOutput["Writes: state['doc']"]
        FetchInput --> FetchProcess --> FetchOutput
    end
    
    subgraph ParseNodeBox["ParseNode.execute(state)"]
        ParseInput["Reads: state['doc']"]
        ParseProcess["Chunks HTML, extracts URLs"]
        ParseOutput["Writes: state['parsed_doc']"]
        ParseInput --> ParseProcess --> ParseOutput
    end
    
    subgraph ReasoningNodeBox["ReasoningNode.execute(state)"]
        ReasonInput["Reads: state['user_prompt'], state['parsed_doc']"]
        ReasonProcess["LLM reasoning pass"]
        ReasonOutput["Writes: state['answer']"]
        ReasonInput --> ReasonProcess --> ReasonOutput
    end
    
    subgraph GenerateAnswerNodeBox["GenerateAnswerNode.execute(state)"]
        GenInput["Reads: state['user_prompt'], state['parsed_doc']"]
        GenProcess["LLM answer generation"]
        GenOutput["Writes: state['answer']"]
        GenInput --> GenProcess --> GenOutput
    end
    
    subgraph ConditionalNodeBox["ConditionalNode.execute(state)"]
        CondInput["Reads: state['answer']"]
        CondProcess["Evaluates: not answer or answer=='NA'"]
        CondOutput["Conditionally triggers RegenNode"]
        CondInput --> CondProcess --> CondOutput
    end
    
    State --> FetchNodeBox
    FetchNodeBox --> State
    State --> ParseNodeBox
    ParseNodeBox --> State
    State --> ReasoningNodeBox
    ReasoningNodeBox --> State
    State --> GenerateAnswerNodeBox
    GenerateAnswerNodeBox --> State
    State --> ConditionalNodeBox
    ConditionalNodeBox --> State
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:97-173](), [scrapegraphai/graphs/smart_scraper_graph.py:294-297]()

### Node Instantiation Details

Each node is created with specific parameters in `_create_graph()`:

**FetchNode Configuration**

```python
fetch_node = FetchNode(
    input="url | local_dir",
    output=["doc"],
    node_config={
        "llm_model": self.llm_model,
        "force": self.config.get("force", False),
        "cut": self.config.get("cut", True),
        "loader_kwargs": self.config.get("loader_kwargs", {}),
        "browser_base": self.config.get("browser_base"),
        "scrape_do": self.config.get("scrape_do"),
        "storage_state": self.config.get("storage_state"),
    },
)
```

**ParseNode Configuration**

```python
parse_node = ParseNode(
    input="doc",
    output=["parsed_doc"],
    node_config={
        "llm_model": self.llm_model,
        "chunk_size": self.model_token,
        "schema": self.schema,
    },
)
```

**GenerateAnswerNode Configuration**

```python
generate_answer_node = GenerateAnswerNode(
    input="user_prompt & (relevant_chunks | parsed_doc | doc)",
    output=["answer"],
    node_config={
        "llm_model": self.llm_model,
        "additional_info": self.config.get("additional_info"),
        "schema": self.schema,
    },
)
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:97-128]()

## Configuration Options

The Smart Scraper Graph can be configured with various options to customize its behavior. The configuration is provided as a dictionary when initializing the graph.

| Option | Type | Default | Description | Affects Node |
|--------|------|---------|-------------|--------------|
| `llm` | dict | Required | Configuration for the language model (model name, API key, etc.) | All nodes |
| `html_mode` | bool | `False` | If `True`, skips `ParseNode` and passes raw HTML directly to `GenerateAnswerNode` | Pipeline structure |
| `reasoning` | bool | `False` | If `True`, adds `ReasoningNode` before `GenerateAnswerNode` | Pipeline structure |
| `reattempt` | bool | `False` | If `True`, adds `ConditionalNode` and regeneration logic | Pipeline structure |
| `force` | bool | `False` | If `True`, forces refetching of content even if cached | `FetchNode` |
| `cut` | bool | `True` | If `True`, trims content to fit within token limits | `FetchNode` |
| `verbose` | bool | `False` | If `True`, enables detailed logging during execution | `SmartScraperGraph` |
| `additional_info` | str | `None` | Additional context to include in LLM prompts | `GenerateAnswerNode` |
| `loader_kwargs` | dict | `{}` | Additional parameters for document loaders (e.g., headers, timeout) | `FetchNode` |
| `browser_base` | str | `None` | Configuration for BrowserBase service integration | `FetchNode` |
| `scrape_do` | dict | `None` | Configuration for Scrape.do service integration | `FetchNode` |
| `storage_state` | str | `None` | Path to browser storage state file (cookies, session data) | `FetchNode` |

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:31-46](), [scrapegraphai/graphs/smart_scraper_graph.py:100-173]()

## Graph Variations

The `_create_graph()` method constructs different pipeline configurations based on three boolean flags. The selection logic uses a dictionary lookup with a tuple key `(html_mode, reasoning, reattempt)`.

### Configuration Flag Combinations

The `graph_variation_config` dictionary at [scrapegraphai/graphs/smart_scraper_graph.py:177-273]() defines 8 variations:

| html_mode | reasoning | reattempt | Nodes in Pipeline | Edge Count |
|-----------|-----------|-----------|-------------------|------------|
| `False` | `False` | `False` | FetchNode → ParseNode → GenerateAnswerNode | 2 |
| `True` | `False` | `False` | FetchNode → GenerateAnswerNode | 1 |
| `False` | `True` | `False` | FetchNode → ParseNode → ReasoningNode → GenerateAnswerNode | 3 |
| `True` | `True` | `False` | FetchNode → ReasoningNode → GenerateAnswerNode | 2 |
| `False` | `False` | `True` | FetchNode → ParseNode → GenerateAnswerNode → ConditionalNode → RegenNode | 5 |
| `True` | `False` | `True` | FetchNode → GenerateAnswerNode → ConditionalNode → RegenNode | 4 |
| `False` | `True` | `True` | FetchNode → ParseNode → ReasoningNode → GenerateAnswerNode → ConditionalNode → RegenNode | 6 |
| `True` | `True` | `True` | FetchNode → ReasoningNode → GenerateAnswerNode → ConditionalNode → RegenNode | 5 |

**Key Observations:**
- When `html_mode=True`, `ParseNode` is skipped and `FetchNode` connects directly to the reasoning or generation stage [scrapegraphai/graphs/smart_scraper_graph.py:186-196]().
- When `reasoning=True`, `ReasoningNode` is inserted before `GenerateAnswerNode` [scrapegraphai/graphs/smart_scraper_graph.py:178-192]().
- When `reattempt=True`, `ConditionalNode` and a regeneration `GenerateAnswerNode` (regen_node) are added to the end of the pipeline [scrapegraphai/graphs/smart_scraper_graph.py:132-151]().

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:177-273]()

## Smart Scraper Lite Graph

The `SmartScraperLiteGraph` is a simplified version of the standard graph, focusing purely on content acquisition and parsing without the final LLM answer generation step.

**Implementation Differences:**
- **Pipeline**: Consists only of `FetchNode` followed by `ParseNode` [scrapegraphai/graphs/smart_scraper_lite_graph.py:85-92]().
- **Output**: Returns the `parsed_doc` from the final state instead of an LLM-generated `answer` [scrapegraphai/graphs/smart_scraper_lite_graph.py:107]().
- **Use Case**: Ideal for scenarios where only the cleaned/chunked content is needed for further processing or for inspection of the extraction results without synthesis [scrapegraphai/graphs/smart_scraper_lite_graph.py:16-18]().

Sources: [scrapegraphai/graphs/smart_scraper_lite_graph.py:14-107]()

## Usage Examples

### Basic Usage with Ollama

```python
from scrapegraphai.graphs import SmartScraperGraph

graph_config = {
    "llm": {
        "model": "ollama/llama3.2",
        "temperature": 0,
        "model_tokens": 4096,
    },
    "verbose": True,
    "headless": False,
}

smart_scraper = SmartScraperGraph(
    prompt="Find some information about the founders.",
    source="https://scrapegraphai.com/",
    config=graph_config
)

result = smart_scraper.run()
print(result)
```

Sources: [examples/smart_scraper_graph/ollama/smart_scraper_ollama.py:12-33]()

### With Schema Validation

```python
from pydantic import BaseModel, Field
from typing import List

class Attraction(BaseModel):
    name: str = Field(description="Name of the attraction")
    description: str = Field(description="Brief description")

class AttractionsList(BaseModel):
    attractions: List[Attraction]

graph_config = {
    "llm": {"model": "openai/gpt-4o", "api_key": "..."}
}

smart_scraper = SmartScraperGraph(
    prompt="Extract all attractions with descriptions.",
    source="https://en.wikipedia.org/wiki/Chioggia",
    config=graph_config,
    schema=AttractionsList
)

result = smart_scraper.run()  # Returns structured data matching schema
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:49-55](), [scrapegraphai/graphs/smart_scraper_graph.py:58-64]()

## Execution Flow

The `run()` method orchestrates graph execution through `BaseGraph.execute()`, which iterates through nodes in topological order.

**Complete Execution Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant SmartScraperGraph
    participant BaseGraph
    participant FetchNode
    participant ParseNode
    participant GenerateAnswerNode
    participant State as "state: dict"
    
    Client->>SmartScraperGraph: __init__(prompt, source, config, schema)
    SmartScraperGraph->>SmartScraperGraph: super().__init__() calls AbstractGraph
    Note over SmartScraperGraph: Sets input_key, verbose
    
    Client->>SmartScraperGraph: run()
    SmartScraperGraph->>SmartScraperGraph: self.graph = _create_graph()
    Note over SmartScraperGraph: Graph created lazily on first run
    
    SmartScraperGraph->>State: inputs = {"user_prompt": prompt, input_key: source}
    SmartScraperGraph->>BaseGraph: self.graph.execute(inputs)
    
    BaseGraph->>State: Initialize state with inputs
    BaseGraph->>FetchNode: execute(state)
    FetchNode->>State: Read state[input_key]
    FetchNode->>FetchNode: Fetch content from URL/file
    FetchNode->>State: Write state["doc"]
    FetchNode-->>BaseGraph: Return state
    
    alt html_mode=False
        BaseGraph->>ParseNode: execute(state)
        ParseNode->>State: Read state["doc"]
        ParseNode->>ParseNode: Parse HTML, chunk content
        ParseNode->>State: Write state["parsed_doc"]
        ParseNode-->>BaseGraph: Return state
    end
    
    BaseGraph->>GenerateAnswerNode: execute(state)
    GenerateAnswerNode->>State: Read state["user_prompt"], state["parsed_doc"]
    GenerateAnswerNode->>GenerateAnswerNode: Invoke LLM with prompt
    GenerateAnswerNode->>State: Write state["answer"]
    GenerateAnswerNode-->>BaseGraph: Return state
    
    BaseGraph->>BaseGraph: Aggregate execution_info (tokens, cost, time)
    BaseGraph-->>SmartScraperGraph: Return (final_state, execution_info)
    
    SmartScraperGraph->>SmartScraperGraph: self.final_state = final_state
    SmartScraperGraph->>SmartScraperGraph: self.execution_info = execution_info
    SmartScraperGraph->>State: answer = final_state.get("answer", "No answer found.")
    SmartScraperGraph-->>Client: Return answer
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:294-297](), [scrapegraphai/graphs/base_graph.py:1-200]()

### run() Method Implementation

The `run()` method is the entry point for executing the pipeline:

```python
def run(self) -> str:
    """
    Executes the scraping process and returns the answer to the prompt.
    
    Returns:
        str: The answer to the prompt.
    """
    inputs = {"user_prompt": self.prompt, self.input_key: self.source}
    self.final_state, self.execution_info = self.graph.execute(inputs)
    
    return self.final_state.get("answer", "No answer found.")
```

The method:
1. Constructs initial state dictionary with `user_prompt` and the source key (`url` or `local_dir`) [scrapegraphai/graphs/smart_scraper_graph.py:297]().
2. Calls `self.graph.execute(inputs)` which returns the `final_state` and `execution_info` [scrapegraphai/graphs/smart_scraper_graph.py:297]().
3. Returns the synthesized `answer` string [scrapegraphai/graphs/smart_scraper_graph.py:297]().

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:294-297]()

## Cloud Service Integration

When `self.llm_model == "scrapegraphai/smart-scraper"`, the `_create_graph()` method bypasses local graph construction and delegates to the ScrapeGraph AI cloud service via the `scrapegraph_py_compat` integration.

**Cloud Service Execution Path**

```mermaid
flowchart TD
    CreateGraph["_create_graph() called"]
    CreateGraph --> CheckModel{"self.llm_model ==<br/>'scrapegraphai/smart-scraper'?"}
    CheckModel -->|No| LocalPath["Build local BaseGraph"]
    CheckModel -->|Yes| ImportCompat["from ..integrations.scrapegraph_py_compat import extract"]
    ImportCompat --> CallExtract["response = extract(<br/>  api_key=config.get('api_key'),<br/>  url=self.source,<br/>  prompt=self.prompt,<br/>  schema=self.schema<br/>)"]
    CallExtract --> LogResult["Log Request ID and Result"]
    LogResult --> ReturnResponse["return response"]
```

Sources: [scrapegraphai/graphs/smart_scraper_graph.py:79-95]()

---

# Page: Search Graph

# Search Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/graphs/csv_scraper_multi_graph.py](scrapegraphai/graphs/csv_scraper_multi_graph.py)
- [scrapegraphai/graphs/json_scraper_multi_graph.py](scrapegraphai/graphs/json_scraper_multi_graph.py)
- [scrapegraphai/graphs/omni_search_graph.py](scrapegraphai/graphs/omni_search_graph.py)
- [scrapegraphai/graphs/script_creator_multi_graph.py](scrapegraphai/graphs/script_creator_multi_graph.py)
- [scrapegraphai/graphs/search_graph.py](scrapegraphai/graphs/search_graph.py)
- [scrapegraphai/graphs/search_link_graph.py](scrapegraphai/graphs/search_link_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py](scrapegraphai/graphs/smart_scraper_multi_concat_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_graph.py](scrapegraphai/graphs/smart_scraper_multi_graph.py)
- [scrapegraphai/graphs/xml_scraper_multi_graph.py](scrapegraphai/graphs/xml_scraper_multi_graph.py)
- [scrapegraphai/nodes/search_internet_node.py](scrapegraphai/nodes/search_internet_node.py)
- [scrapegraphai/utils/research_web.py](scrapegraphai/utils/research_web.py)

</details>



## Purpose and Scope

The Search Graph system enables internet-based information retrieval by combining web search capabilities with intelligent content extraction. This system searches the internet for relevant URLs based on user prompts, then scrapes and processes content from those URLs to generate comprehensive answers. It orchestrates multiple specialized graphs to handle the transition from a search query to a synthesized multi-source answer.

For single-page scraping without search functionality, see [Smart Scraper Graph](3.1). For multi-source processing of predetermined URLs, see [Multi-Source Scraping](4.2).

## Architecture Overview

The Search Graph implements a three-stage pipeline that transforms natural language queries into structured web research workflows. It leverages the `AbstractGraph` foundation to manage state and node execution.

### Search Graph Pipeline Flow

```mermaid
graph TD
    UserPrompt["user_prompt (State Key)"] --> SearchInternetNode["SearchInternetNode"]
    SearchInternetNode --> |"urls (List[str])"| GraphIteratorNode["GraphIteratorNode"]
    GraphIteratorNode --> |"results (List[dict])"| MergeAnswersNode["MergeAnswersNode"]
    MergeAnswersNode --> FinalAnswer["answer (State Key)"]
    
    subgraph "Internal Processing"
        SearchInternetNode --> |"search_on_web()"| WebSearch["Web Search APIs"]
        GraphIteratorNode --> |"SmartScraperGraph"| ContentExtraction["SmartScraperGraph Instances"]
        MergeAnswersNode --> |"LLM Synthesis"| AnswerSynthesis["MergeAnswersNode.execute()"]
    end
```

Sources: [scrapegraphai/graphs/search_graph.py:56-101](), [scrapegraphai/nodes/search_internet_node.py:60-117]()

### Class Structure and Inheritance

The `SearchGraph` and its variants like `OmniSearchGraph` inherit from `AbstractGraph`, which provides the core initialization and execution logic.

```mermaid
graph TD
    AbstractGraph["AbstractGraph"] --> SearchGraph["SearchGraph"]
    AbstractGraph["AbstractGraph"] --> OmniSearchGraph["OmniSearchGraph"]
    AbstractGraph["AbstractGraph"] --> SearchLinkGraph["SearchLinkGraph"]
    
    subgraph "Core Nodes"
        SearchInternetNode["SearchInternetNode"]
        GraphIteratorNode["GraphIteratorNode"] 
        MergeAnswersNode["MergeAnswersNode"]
        SearchLinkNode["SearchLinkNode"]
    end
    
    SearchGraph --> SearchInternetNode
    SearchGraph --> GraphIteratorNode
    OmniSearchGraph --> SearchInternetNode
    OmniSearchGraph --> GraphIteratorNode
    SearchLinkGraph --> SearchLinkNode
```

Sources: [scrapegraphai/graphs/search_graph.py:17-54](), [scrapegraphai/graphs/omni_search_graph.py:17-53](), [scrapegraphai/graphs/search_link_graph.py:14-42]()

## Core Components

### SearchInternetNode

The `SearchInternetNode` uses an LLM to generate a search query from the user's natural language prompt, then executes that query against a search engine.

#### Search Engine Integration
The `search_on_web` utility function in `scrapegraphai/utils/research_web.py` supports multiple backends:

| Engine | Implementation |
|--------|----------------|
| **DuckDuckGo** | Uses `_search_duckduckgo` |
| **Serper** | High-performance Google Search API via `_search_serper` |
| **Bing** | Microsoft Bing Search API via `_search_bing` |
| **SearXNG** | Privacy-focused metasearch engine via `_search_searxng` |

Sources: [scrapegraphai/utils/research_web.py:160-240](), [scrapegraphai/nodes/search_internet_node.py:105-111]()

### GraphIteratorNode

The `GraphIteratorNode` acts as a high-level orchestrator. It receives a list of URLs and, for each one, initializes and runs a nested graph instance.

- **SearchGraph**: Uses `SmartScraperGraph` for each URL. [scrapegraphai/graphs/search_graph.py:81]()
- **OmniSearchGraph**: Uses `OmniScraperGraph` for each URL, supporting multi-modal inputs. [scrapegraphai/graphs/omni_search_graph.py:76]()
- **Multi-Source Variants**: Used in `SmartScraperMultiGraph`, `JSONScraperMultiGraph`, `CSVScraperMultiGraph`, and `XMLScraperMultiGraph` to iterate over specific data formats. [scrapegraphai/graphs/smart_scraper_multi_graph.py:72-80](), [scrapegraphai/graphs/csv_scraper_multi_graph.py:65-72]()

### MergeAnswersNode

This node takes the collection of results from the `GraphIteratorNode` and synthesizes them into a single response that matches the user's requested `schema`. It uses the `llm_model` to resolve contradictions or redundant information across sources.

Sources: [scrapegraphai/graphs/search_graph.py:87-91]()

## Specialized Search Graphs

### OmniSearchGraph
Similar to `SearchGraph`, but it uses `OmniScraperGraph` within its iterator. This allows the search process to handle visual elements and complex layouts that standard scrapers might miss.

Sources: [scrapegraphai/graphs/omni_search_graph.py:17-42]()

### SearchLinkGraph
Unlike the internet-wide `SearchGraph`, `SearchLinkGraph` focuses on discovering and parsing links within a specific source (URL or local directory).

- **Logic**: It uses `FetchNode` followed by either `SearchLinksWithContext` (LLM-based link extraction) or `SearchLinkNode` (standard filtering).
- **Configuration**: Controlled by the `llm_style` parameter in `node_config`.

Sources: [scrapegraphai/graphs/search_link_graph.py:46-90]()

## Search Workflow Implementation

### Graph Creation Process

The `_create_graph` method in `SearchGraph` defines the node sequence and data mapping:

```python
# Node mapping in SearchGraph._create_graph
search_internet_node = SearchInternetNode(
    input="user_prompt",
    output=["urls"],
    node_config={
        "llm_model": self.llm_model,
        "max_results": self.max_results,
        "loader_kwargs": self.loader_kwargs,
        "search_engine": self.copy_config.get("search_engine"),
    },
)

graph_iterator_node = GraphIteratorNode(
    input="user_prompt & urls",
    output=["results"],
    node_config={
        "graph_instance": SmartScraperGraph,
        "scraper_config": self.copy_config,
    },
    schema=self.copy_schema,
)
```

Sources: [scrapegraphai/graphs/search_graph.py:64-85]()

### Execution Flow

```mermaid
sequenceDiagram
    participant SG as SearchGraph
    participant SIN as SearchInternetNode
    participant GIN as GraphIteratorNode
    participant SSG as SmartScraperGraph
    
    SG->>SIN: execute(user_prompt)
    SIN->>SIN: LLM generates search_query
    SIN->>SIN: search_on_web(search_query)
    SIN-->>SG: urls: List[str]
    
    SG->>GIN: execute(user_prompt, urls)
    loop for each URL
        GIN->>SSG: run()
        SSG-->>GIN: individual_result
    end
    GIN-->>SG: results: List[dict]
```

Sources: [scrapegraphai/graphs/search_graph.py:103-118](), [scrapegraphai/nodes/search_internet_node.py:81-116]()

## Configuration and Security

### Search Configuration Validation
The `SearchConfig` Pydantic model ensures that all search parameters are valid before execution, including engine selection and result limits.

Sources: [scrapegraphai/utils/research_web.py:48-86]()

### Security Features
- **Query Sanitization**: The `sanitize_search_query` function removes potential command injection characters like `;`, `&`, and `|`. [scrapegraphai/utils/research_web.py:123-137]()
- **Rate Limiting**: The `rate_limited` decorator prevents search engine blocking by enforcing a maximum of 10 calls per 60 seconds. [scrapegraphai/utils/research_web.py:159-160]()
- **User Agent Rotation**: Uses a list of modern browser strings to avoid bot detection. [scrapegraphai/utils/research_web.py:141-157]()

## URL Tracking and Management

The `SearchGraph` class maintains a record of processed URLs through the `considered_urls` attribute, which is populated after the graph execution finishes.

```python
def get_considered_urls(self) -> List[str]:
    """Returns the list of URLs considered during the search."""
    return self.considered_urls
```

Sources: [scrapegraphai/graphs/search_graph.py:115-128]()

---

# Page: FetchNode & Data Acquisition

# FetchNode & Data Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/builders/__init__.py](scrapegraphai/builders/__init__.py)
- [scrapegraphai/docloaders/__init__.py](scrapegraphai/docloaders/__init__.py)
- [scrapegraphai/docloaders/chromium.py](scrapegraphai/docloaders/chromium.py)
- [scrapegraphai/docloaders/plasmate.py](scrapegraphai/docloaders/plasmate.py)
- [scrapegraphai/graphs/depth_search_graph.py](scrapegraphai/graphs/depth_search_graph.py)
- [scrapegraphai/nodes/description_node.py](scrapegraphai/nodes/description_node.py)
- [scrapegraphai/nodes/fetch_node.py](scrapegraphai/nodes/fetch_node.py)
- [scrapegraphai/nodes/fetch_node_level_k.py](scrapegraphai/nodes/fetch_node_level_k.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/nodes/fetch_node_test.py](tests/nodes/fetch_node_test.py)
- [tests/nodes/inputs/books.xml](tests/nodes/inputs/books.xml)
- [tests/nodes/inputs/example.json](tests/nodes/inputs/example.json)
- [tests/nodes/inputs/plain_html_example.txt](tests/nodes/inputs/plain_html_example.txt)
- [tests/nodes/inputs/username.csv](tests/nodes/inputs/username.csv)
- [tests/nodes/robot_node_test.py](tests/nodes/robot_node_test.py)
- [tests/test_fetch_node_timeout.py](tests/test_fetch_node_timeout.py)
- [tests/test_plasmate.py](tests/test_plasmate.py)

</details>



## Purpose and Scope

This document covers the **FetchNode** class and the data acquisition layer of ScrapeGraphAI. FetchNode is responsible for retrieving content from various sources (URLs, local files, structured data files) and preparing it for downstream processing. This page documents the multi-backend architecture, timeout handling, external service integration, and file format support. It also details the specialized `FetchNodeLevelK` for recursive crawling.

---

## FetchNode Overview

The `FetchNode` class serves as the entry point for most scraping workflows. It handles the acquisition of raw content from diverse sources and normalizes it into LangChain `Document` objects. The node supports multiple acquisition strategies including direct HTTP requests, headless browser automation, external scraping services, and local file loading.

### Core Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Source Detection** | Identifies input type (URL, local file, PDF, CSV, JSON, XML, Markdown) |
| **Content Fetching** | Retrieves content using appropriate backend (requests, ChromiumLoader, external services) |
| **Format Conversion** | Optionally converts HTML to Markdown for LLM consumption |
| **Timeout Management** | Enforces configurable timeouts on blocking operations |
| **State Population** | Updates graph state with fetched `Document` objects |

Sources: [scrapegraphai/nodes/fetch_node.py:20-38](), [scrapegraphai/nodes/fetch_node.py:107-127]()

---

## FetchNode Class Architecture

```mermaid
graph TB
    subgraph "FetchNode Class [scrapegraphai/nodes/fetch_node.py]"
        FetchNode["FetchNode<br/>(BaseNode)"]
        
        subgraph "Configuration Attributes"
            headless["headless: bool"]
            verbose["verbose: bool"]
            use_soup["use_soup: bool"]
            timeout["timeout: int | None"]
            loader_kwargs["loader_kwargs: dict"]
            llm_model["llm_model: dict"]
            force["force: bool"]
            script_creator["script_creator: bool"]
            openai_md_enabled["openai_md_enabled: bool"]
            cut["cut: bool"]
            browser_base["browser_base: dict | None"]
            scrape_do["scrape_do: dict | None"]
            plasmate["plasmate: dict | None"]
            storage_state["storage_state: str | None"]
        end
        
        subgraph "Core Methods"
            execute["execute(state)"]
            handle_directory["handle_directory()"]
            handle_file["handle_file()"]
            handle_local_source["handle_local_source()"]
            handle_web_source["handle_web_source()"]
            load_file_content["load_file_content()"]
        end
        
        FetchNode --> headless
        FetchNode --> timeout
        FetchNode --> browser_base
        FetchNode --> scrape_do
        FetchNode --> plasmate
        
        execute --> handle_directory
        execute --> handle_file
        execute --> handle_local_source
        execute --> handle_web_source
        handle_file --> load_file_content
    end
    
    subgraph "External Dependencies"
        ChromiumLoader["ChromiumLoader [scrapegraphai/docloaders/chromium.py]"]
        PlasmateLoader["PlasmateLoader [scrapegraphai/docloaders/plasmate.py]"]
        browser_base_fetch["browser_base_fetch()"]
        scrape_do_fetch["scrape_do_fetch()"]
        PyPDFLoader["PyPDFLoader"]
        requests_lib["requests"]
    end
    
    handle_web_source --> ChromiumLoader
    handle_web_source --> PlasmateLoader
    handle_web_source --> browser_base_fetch
    handle_web_source --> scrape_do_fetch
    handle_web_source --> requests_lib
    load_file_content --> PyPDFLoader
```

**FetchNode Configuration and Dependencies**

The node extracts configuration from the `node_config` dictionary during initialization, providing sensible defaults for all parameters. The most critical configurations are `timeout`, which defaults to 30 seconds and controls blocking operation duration, and backend selection flags (`browser_base`, `scrape_do`, `plasmate`, `use_soup`).

Sources: [scrapegraphai/nodes/fetch_node.py:40-93](), [scrapegraphai/docloaders/__init__.py:11-22](), [scrapegraphai/nodes/fetch_node.py:73-73]()

---

## Execution Flow and Source Type Routing

```mermaid
flowchart TD
    Start["execute(state) [scrapegraphai/nodes/fetch_node.py:94]"] --> GetInput["Extract input_keys from state<br/>Determine input_type and source"]
    
    GetInput --> RouteType{Input Type?}
    
    RouteType -->|"json_dir"| HandleDir["handle_directory()"]
    RouteType -->|"xml_dir"| HandleDir
    RouteType -->|"csv_dir"| HandleDir
    RouteType -->|"pdf_dir"| HandleDir
    RouteType -->|"md_dir"| HandleDir
    
    RouteType -->|"pdf"| HandleFile["handle_file()"]
    RouteType -->|"csv"| HandleFile
    RouteType -->|"json"| HandleFile
    RouteType -->|"xml"| HandleFile
    RouteType -->|"md"| HandleFile
    
    RouteType -->|"local_dir"| HandleLocal["handle_local_source()"]
    RouteType -->|"url"| HandleWeb["handle_web_source()"]
    
    HandleDir --> UpdateState["state.update({output[0]: compressed_document})"]
    HandleFile --> LoadContent["load_file_content(source, input_type)"]
    LoadContent --> UpdateState
    HandleLocal --> ProcessLocal["Process HTML/MD content"]
    ProcessLocal --> UpdateState
    HandleWeb --> FetchWeb["Fetch via backend:<br/>- use_soup (requests)<br/>- browser_base<br/>- scrape_do<br/>- plasmate<br/>- ChromiumLoader"]
    FetchWeb --> UpdateState
    
    UpdateState --> Return["Return state"]
```

**FetchNode Execution Logic**

The `execute()` method uses a handler dictionary pattern to route different input types. Each handler is responsible for loading content and creating `Document` objects with appropriate metadata. For web sources, the node supports several backends including the lightweight Rust-based `PlasmateLoader` and the standard `ChromiumLoader`.

Sources: [scrapegraphai/nodes/fetch_node.py:94-127](), [scrapegraphai/nodes/fetch_node.py:146-170]()

---

## Recursive Data Acquisition: FetchNodeLevelK

The `FetchNodeLevelK` is used in `DepthSearchGraph` to fetch content from a URL and all its sub-links recursively up to a specified depth.

```mermaid
graph TB
    subgraph "FetchNodeLevelK [scrapegraphai/nodes/fetch_node_level_k.py]"
        execute_k["execute(state)"]
        obtain_content["obtain_content()"]
        fetch_content["fetch_content()"]
        extract_links["extract_links()"]
        get_full_links["get_full_links()"]
    end
    
    subgraph "DepthSearchGraph Workflow [scrapegraphai/graphs/depth_search_graph.py]"
        FetchNodeLevelK_inst["FetchNodeLevelK"]
        ParseNodeDepthK["ParseNodeDepthK"]
        DescriptionNode["DescriptionNode"]
        RAGNode["RAGNode"]
        GenerateAnswerNodeKLevel["GenerateAnswerNodeKLevel"]
        
        FetchNodeLevelK_inst --> ParseNodeDepthK --> DescriptionNode --> RAGNode --> GenerateAnswerNodeKLevel
    end

    execute_k -->|"loop depth times"| obtain_content
    obtain_content --> fetch_content
    obtain_content --> extract_links
    extract_links --> get_full_links
```

**Recursive Fetching Logic**

`FetchNodeLevelK` performs depth-first traversal of hyperlinks. It uses `BeautifulSoup` to extract links from fetched HTML and `urljoin` to resolve relative paths. It supports `only_inside_links` to restrict crawling to the same domain. It is a key component of the `DepthSearchGraph` pipeline.

Sources: [scrapegraphai/nodes/fetch_node_level_k.py:15-38](), [scrapegraphai/nodes/fetch_node_level_k.py:72-102](), [scrapegraphai/graphs/depth_search_graph.py:75-141](), [scrapegraphai/nodes/fetch_node_level_k.py:150-163]()

---

## PlasmateLoader Backend

`PlasmateLoader` is a lightweight alternative to `ChromiumLoader` using the Rust-based Plasmate engine.

| Feature | Description |
|---------|-------------|
| **SOM Output** | Returns a Structured Object Model instead of raw HTML, reducing token counts by 10-100x. |
| **Efficiency** | Uses ~64MB RAM per session compared to ~300MB for Chromium. |
| **Fallback** | Supports `fallback_to_chrome=True` to retry with `ChromiumLoader` if Plasmate fails (e.g., for JS-heavy SPAs). |
| **Formats** | Supports `text`, `som`, `markdown`, and `links`. |

Sources: [scrapegraphai/docloaders/plasmate.py:46-82](), [scrapegraphai/docloaders/plasmate.py:148-155](), [scrapegraphai/docloaders/plasmate.py:95-98]()

---

## ChromiumLoader Architecture

`ChromiumLoader` remains the primary backend for heavy JS rendering, supporting Playwright and Selenium.

```mermaid
graph TB
    subgraph "ChromiumLoader [scrapegraphai/docloaders/chromium.py]"
        scrape["scrape(url)"]
        ascrape_playwright["ascrape_playwright(url)"]
        ascrape_undetected_chromedriver["ascrape_undetected_chromedriver(url)"]
    end
    
    scrape -->|"backend == 'playwright'"| ascrape_playwright
    scrape -->|"backend == 'selenium'"| ascrape_undetected_chromedriver
```

**Multi-Backend Support**

The loader can switch between `playwright` (default) and `selenium` (using `undetected_chromedriver`). It handles HTTP error statuses via `_warn_on_error_status` to prevent the LLM from processing error pages as valid content.

Sources: [scrapegraphai/docloaders/chromium.py:102-110](), [scrapegraphai/docloaders/chromium.py:13-37]()

---

## File Format Support

| Format | Handler | Implementation |
|--------|---------|----------------|
| **PDF** | `PyPDFLoader` | Loaded in a thread with timeout protection via `concurrent.futures`. |
| **CSV** | `pandas` | Reads CSV and converts to string representation. |
| **JSON** | `json` | Parses and returns stringified content. |
| **XML/MD** | Raw Read | Reads file content directly as a string. |

Sources: [scrapegraphai/nodes/fetch_node.py:172-218](), [scrapegraphai/nodes/fetch_node.py:184-194]()

---

## Timeout and Retry Configuration

FetchNode propagates a `timeout` (default 30s) to all blocking operations.

1.  **HTTP Requests**: Applied to `requests.get` via the `timeout` parameter when `use_soup` is enabled.
2.  **PDF Parsing**: Enforced using `concurrent.futures.ThreadPoolExecutor` to prevent blocking the main graph execution for large files.
3.  **Browser Loaders**: Propagated to `ChromiumLoader` and `PlasmateLoader` for network and execution timeouts.

Sources: [scrapegraphai/nodes/fetch_node.py:73-73](), [scrapegraphai/nodes/fetch_node.py:184-194](), [scrapegraphai/docloaders/chromium.py:99-99](), [scrapegraphai/docloaders/plasmate.py:101-101]()

---

## Summary

The Data Acquisition layer in ScrapeGraphAI is designed for flexibility and efficiency. By providing a wide range of backends—from the heavy-duty `ChromiumLoader` to the token-efficient `PlasmateLoader` and managed services like `BrowserBase`—the framework allows developers to optimize for cost, speed, or rendering capability depending on the target source.

Sources: [scrapegraphai/nodes/fetch_node.py:1-393](), [scrapegraphai/docloaders/plasmate.py:1-186](), [scrapegraphai/nodes/fetch_node_level_k.py:1-240]()

---

# Page: Content Parsing

# Content Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/get_probable_tags_node.py](scrapegraphai/nodes/get_probable_tags_node.py)
- [scrapegraphai/nodes/image_to_text_node.py](scrapegraphai/nodes/image_to_text_node.py)
- [scrapegraphai/nodes/parse_node.py](scrapegraphai/nodes/parse_node.py)
- [scrapegraphai/nodes/rag_node.py](scrapegraphai/nodes/rag_node.py)
- [scrapegraphai/nodes/text_to_speech_node.py](scrapegraphai/nodes/text_to_speech_node.py)
- [scrapegraphai/utils/cleanup_html.py](scrapegraphai/utils/cleanup_html.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/copy.py](scrapegraphai/utils/copy.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [scrapegraphai/utils/split_text_into_chunks.py](scrapegraphai/utils/split_text_into_chunks.py)
- [scrapegraphai/utils/tokenizer.py](scrapegraphai/utils/tokenizer.py)
- [scrapegraphai/utils/tokenizers/tokenizer_ollama.py](scrapegraphai/utils/tokenizers/tokenizer_ollama.py)
- [scrapegraphai/utils/tokenizers/tokenizer_openai.py](scrapegraphai/utils/tokenizers/tokenizer_openai.py)
- [tests/graphs/abstract_graph_test.py](tests/graphs/abstract_graph_test.py)
- [tests/test_chromium.py](tests/test_chromium.py)
- [tests/test_csv_scraper_multi_graph.py](tests/test_csv_scraper_multi_graph.py)
- [tests/test_json_scraper_graph.py](tests/test_json_scraper_graph.py)
- [tests/test_scrape_do.py](tests/test_scrape_do.py)
- [tests/test_search_graph.py](tests/test_search_graph.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/copy_utils_test.py](tests/utils/copy_utils_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



This document covers the content parsing system in ScrapeGraphAI, which transforms raw HTML documents into structured, chunked text suitable for LLM consumption. The parsing pipeline handles HTML cleanup, text extraction, URL discovery, and content chunking.

For information about how parsed content is used for answer generation, see [Answer Generation](#3.5). For details about document loading and initial content retrieval, see [FetchNode & Data Acquisition](#3.3).

## ParseNode Architecture

The `ParseNode` class serves as the primary content parsing component, inheriting from `BaseNode` and providing configurable HTML processing capabilities. It is designed to optimize the processing of large HTML documents by allowing targeted extraction and includes a semantic check to warn users if the content appears irrelevant to their prompt.

Title: ParseNode Component Architecture
```mermaid
graph TB
    subgraph "ParseNode Configuration"
        Config["ParseNode (scrapegraphai/nodes/parse_node.py)"]
        ParseHTML["parse_html: bool"]
        ParseURLs["parse_urls: bool"]
        ChunkSize["chunk_size: int"]
        LLMModel["llm_model"]
        Config --> ParseHTML
        Config --> ParseURLs
        Config --> ChunkSize
        Config --> LLMModel
    end
    
    subgraph "Input Processing"
        InputDocs["input_data[0]: documents"]
        InputSource["input_data[1]: source URL"]
        InputDocs --> ParseHTML
        InputSource --> ParseURLs
    end
    
    subgraph "Output Generation"
        Chunks["chunks: List[str]"]
        ParsedDoc["parsed_doc: List[str]"]
        LinkURLs["link_urls: List[str]"]
        ImgURLs["img_urls: List[str]"]
        Chunks --> ParsedDoc
        ParseURLs --> LinkURLs
        ParseURLs --> ImgURLs
    end
    
    Config --> InputDocs
    Config --> OutputGeneration
```

**ParseNode Key Attributes:**
- `parse_html`: Controls HTML-to-text transformation using `Html2TextTransformer` (default: `True`). [scrapegraphai/nodes/parse_node.py:139-141]()
- `parse_urls`: Enables URL extraction from content (default: `False`). [scrapegraphai/nodes/parse_node.py:142-144]()
- `chunk_size`: Maximum size for text chunks, usually derived from the LLM context window. [scrapegraphai/nodes/parse_node.py:147]()
- `verbose`: Controls logging output. [scrapegraphai/nodes/parse_node.py:136-138]()

Sources: [scrapegraphai/nodes/parse_node.py:17-150]()

## HTML Processing Pipeline

The parsing pipeline processes HTML documents through multiple transformation stages, from raw HTML to structured text chunks.

Title: HTML Processing Data Flow
```mermaid
graph LR
    subgraph "Input Stage"
        RawHTML["Raw HTML Document"]
        Source["Source URL"]
    end
    
    subgraph "Transformation Stage"
        Html2Text["Html2TextTransformer (langchain_community)"]
        URLExtract["_extract_urls()"]
        TextChunk["split_text_into_chunks()"]
        SemanticCheck["_warn_if_content_lacks_requested_fields()"]
        
        RawHTML --> Html2Text
        Html2Text --> URLExtract
        Html2Text --> TextChunk
        TextChunk --> SemanticCheck
        Source --> URLExtract
    end
    
    subgraph "Output Stage"
        TextChunks["Text Chunks"]
        LinkURLs["Link URLs"]
        ImageURLs["Image URLs"]
        
        SemanticCheck --> TextChunks
        URLExtract --> LinkURLs
        URLExtract --> ImageURLs
    end
    
    subgraph "State Updates"
        ParsedDoc["state['parsed_doc']"]
        OutputKey["state[output[0]]"]
        URLState["state[output[1,2]]"]
        
        TextChunks --> ParsedDoc
        TextChunks --> OutputKey
        LinkURLs --> URLState
        ImageURLs --> URLState
    end
```

**Processing Steps:**
1. **HTML Transformation**: If `parse_html` is enabled, it uses `Html2TextTransformer(ignore_links=False)` to convert HTML to text. [scrapegraphai/nodes/parse_node.py:173-177]()
2. **URL Extraction**: Identifies and processes both absolute and relative URLs via `_extract_urls`. [scrapegraphai/nodes/parse_node.py:179-181]()
3. **Text Chunking**: Splits content into manageable chunks using `split_text_into_chunks()`. [scrapegraphai/nodes/parse_node.py:183-186]()
4. **Semantic Validation**: Executes `_warn_if_content_lacks_requested_fields()` to check if keywords from the user prompt exist in the parsed chunks, helping detect empty or irrelevant pages. [scrapegraphai/nodes/parse_node.py:210]()
5. **State Management**: Updates graph state with processed content chunks and extracted URLs. [scrapegraphai/nodes/parse_node.py:212-218]()

Sources: [scrapegraphai/nodes/parse_node.py:166-219]()

## URL Extraction System

The URL extraction system uses regex patterns to identify and process different types of URLs from parsed content. It handles both full web addresses and relative links.

Title: URL Extraction Logic
```mermaid
graph TB
    subgraph "URL Pattern Matching"
        URLPattern["url_pattern (scrapegraphai/nodes/parse_node.py)"]
        RelativePattern["relative_url_pattern (scrapegraphai/nodes/parse_node.py)"]
        TextContent["Parsed Text Content"]
        
        TextContent --> URLPattern
        TextContent --> RelativePattern
    end
    
    subgraph "URL Processing"
        ExtractURLs["_extract_urls()"]
        CleanURLs["_clean_urls()"]
        JoinURLs["urljoin()"]
        
        URLPattern --> ExtractURLs
        RelativePattern --> ExtractURLs
        ExtractURLs --> JoinURLs
        JoinURLs --> CleanURLs
    end
    
    subgraph "URL Classification"
        AllURLs["all_urls: Set[str]"]
        ImageFilter["image_extensions (default_filters)"]
        
        CleanURLs --> AllURLs
        AllURLs --> ImageFilter
    end
    
    subgraph "Output"
        Images["Image URLs"]
        Links["Link URLs"]
        
        ImageFilter --> Images
        ImageFilter --> Links
    end
```

**URL Processing Components:**
- `url_pattern`: Matches absolute URLs (e.g., `http://example.com`). [scrapegraphai/nodes/parse_node.py:35-37]()
- `relative_url_pattern`: Matches relative paths (e.g., `/path/to/resource`). [scrapegraphai/nodes/parse_node.py:38]()
- `_extract_urls()`: Uses regex to find URLs and classifies them into `link_urls` and `img_urls` based on file extensions. [scrapegraphai/nodes/parse_node.py:246-285]()
- `image_extensions`: Uses a predefined list of extensions like `.jpg`, `.png`, and `.svg` from `default_filters`. [scrapegraphai/nodes/parse_node.py:257-268]()

Sources: [scrapegraphai/nodes/parse_node.py:35-39](), [scrapegraphai/nodes/parse_node.py:246-334](), [scrapegraphai/helpers/default_filters.py]()

## Text Chunking Integration

The parsing system prepares content for LLM consumption by applying specific buffers to avoid context window overflow.

| Configuration | Purpose | Default Behavior |
|---------------|---------|------------------|
| `chunk_size` | Maximum tokens per chunk | Provided in `node_config`. [scrapegraphai/nodes/parse_node.py:147]() |
| `chunk_size - 250` | HTML parsing buffer | Accounts for metadata and overhead. [scrapegraphai/nodes/parse_node.py:185]() |
| `chunk_size - 500` | Raw text buffer | Used when `parse_html` is False. [scrapegraphai/nodes/parse_node.py:198]() |
| `int(chunk_size * 0.8)`| Safety margin | Fallback calculation for raw text. [scrapegraphai/nodes/parse_node.py:198]() |

Sources: [scrapegraphai/nodes/parse_node.py:183-208](), [scrapegraphai/utils/split_text_into_chunks.py]()

## HTML Cleanup Utilities

The `scrapegraphai/utils/cleanup_html.py` module provides functions for minimizing and cleaning HTML before it reaches the LLM.

Title: HTML Cleanup System
```mermaid
graph TB
    subgraph "Cleanup Functions"
        CleanupHTML["cleanup_html() (scrapegraphai/utils/cleanup_html.py)"]
        MinifyHTML["minify_html()"]
        ReduceHTML["reduce_html()"]
        ExtractScript["extract_from_script_tags()"]
    end
    
    subgraph "Processing Logic"
        ParseSoup["BeautifulSoup (bs4)"]
        JSONDetect["re.findall(json_pattern)"]
        MinifyEngine["minify (minify_html library)"]
    end
    
    CleanupHTML --> ParseSoup
    ExtractScript --> JSONDetect
    MinifyHTML --> MinifyEngine
    ReduceHTML --> ParseSoup
```

**HTML Cleanup Features:**
- **Script Extraction**: `extract_from_script_tags` identifies JSON data within `<script>` tags using regex and `json.loads`. [scrapegraphai/utils/cleanup_html.py:13-45]()
- **HTML Minification**: `minify_html` uses regex to remove comments, extra whitespace, and normalize tag spacing. [scrapegraphai/utils/cleanup_html.py:104-121]()
- **Content Reduction**: `reduce_html` offers levels of reduction, from simple minification to removing all tags except essential ones like `href` and `src`. [scrapegraphai/utils/cleanup_html.py:124-174]()

Sources: [scrapegraphai/utils/cleanup_html.py:1-174]()

## Integration with RAG Pipeline

The `RAGNode` handles the compression of input tokens and storage in a vector database for efficient retrieval from large documents.

Title: Parse to RAG Data Flow
```mermaid
graph LR
    subgraph "ParseNode Output"
        ParsedDoc["state['parsed_doc']"]
    end
    
    subgraph "RAGNode Execution"
        Qdrant["QdrantClient (scrapegraphai/nodes/rag_node.py)"]
        Embedder["embedder_model"]
        VectorDB["vectorial_db"]
    end
    
    ParsedDoc --> Qdrant
    Embedder --> Qdrant
    Qdrant --> VectorDB
```

**RAG Integration Points:**
- `RAGNode` retrieves documents from state and uses `QdrantClient` for vector storage. [scrapegraphai/nodes/rag_node.py:47-61]()
- It supports `:memory:`, `local_db`, and `image` (remote) client types. [scrapegraphai/nodes/rag_node.py:54-61]()
- Relevant chunks are stored back in the state to avoid exceeding LLM token limits during answer generation. [scrapegraphai/nodes/rag_node.py:12-15]()

Sources: [scrapegraphai/nodes/rag_node.py:10-106]()

## Markdown Conversion

For workflows requiring Markdown output, the `convert_to_md` utility provides a wrapper around `html2text`.

- **Function**: `convert_to_md(html: str, url: str = None)` [scrapegraphai/utils/convert_to_md.py:8]()
- **Behavior**: Ignores styles but preserves links if configured. [scrapegraphai/utils/convert_to_md.py:22-26]()
- **Base URL**: If provided, relative links are resolved during conversion. [scrapegraphai/utils/convert_to_md.py:29-30]()

Sources: [scrapegraphai/utils/convert_to_md.py:1-32]()

---

# Page: Answer Generation

# Answer Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/models/deepseek.py](scrapegraphai/models/deepseek.py)
- [scrapegraphai/models/oneapi.py](scrapegraphai/models/oneapi.py)
- [scrapegraphai/models/openai_itt.py](scrapegraphai/models/openai_itt.py)
- [scrapegraphai/models/openai_tts.py](scrapegraphai/models/openai_tts.py)
- [scrapegraphai/nodes/generate_answer_csv_node.py](scrapegraphai/nodes/generate_answer_csv_node.py)
- [scrapegraphai/nodes/generate_answer_node.py](scrapegraphai/nodes/generate_answer_node.py)
- [scrapegraphai/nodes/generate_answer_omni_node.py](scrapegraphai/nodes/generate_answer_omni_node.py)
- [scrapegraphai/nodes/merge_answers_node.py](scrapegraphai/nodes/merge_answers_node.py)
- [scrapegraphai/prompts/generate_answer_node_csv_prompts.py](scrapegraphai/prompts/generate_answer_node_csv_prompts.py)
- [scrapegraphai/prompts/generate_answer_node_omni_prompts.py](scrapegraphai/prompts/generate_answer_node_omni_prompts.py)
- [scrapegraphai/prompts/generate_answer_node_pdf_prompts.py](scrapegraphai/prompts/generate_answer_node_pdf_prompts.py)
- [scrapegraphai/prompts/generate_answer_node_prompts.py](scrapegraphai/prompts/generate_answer_node_prompts.py)
- [scrapegraphai/prompts/merge_answer_node_prompts.py](scrapegraphai/prompts/merge_answer_node_prompts.py)
- [scrapegraphai/utils/output_parser.py](scrapegraphai/utils/output_parser.py)
- [tests/utils/output_parser_test.py](tests/utils/output_parser_test.py)

</details>



## Purpose and Scope

This document covers the answer generation subsystem in ScrapeGraphAI, which is responsible for synthesizing LLM-based responses from parsed content. Answer generation nodes take user prompts and extracted content as input, invoke LLMs with carefully constructed prompts, and return structured outputs conforming to user-defined schemas.

For information about content acquisition and parsing that precedes answer generation, see [Content Parsing](#3.4). For information about generating executable code rather than data extraction, see [Code Generation](#4.1). For multi-source aggregation patterns, see [Multi-Source Scraping](#4.2).

**Sources:** [scrapegraphai/nodes/generate_answer_node.py:1-30]()

---

## Node Family Overview

The answer generation subsystem consists of several specialized node types, all inheriting from `BaseNode` [scrapegraphai/nodes/base_node.py:12-25]() and following a common execution pattern:

| Node Class | Purpose | Input Keys | Specialization |
|------------|---------|------------|----------------|
| `GenerateAnswerNode` | General-purpose answer generation from HTML/text | `user_prompt`, `doc`/`parsed_doc` | Standard HTML scraping with markdown support [scrapegraphai/nodes/generate_answer_node.py:32-52]() |
| `GenerateAnswerCSVNode` | CSV/tabular data extraction | `user_prompt`, `doc` | Optimized prompts for structured data [scrapegraphai/nodes/generate_answer_csv_node.py:22-45]() |
| `GenerateAnswerOmniNode` | Multi-modal content processing | `user_prompt`, `doc`, `img_desc` | Integrates image descriptions [scrapegraphai/nodes/generate_answer_omni_node.py:27-43]() |
| `MergeAnswersNode` | Multi-source answer aggregation | `user_prompt`, `answers` | Combines outputs from parallel scrapes [scrapegraphai/nodes/merge_answers_node.py:21-34]() |

All nodes support:
- **Schema-driven output**: Pydantic models define structured response formats [scrapegraphai/nodes/generate_answer_node.py:138-150]().
- **Chunk processing**: Large documents are split and processed in parallel using `RunnableParallel` [scrapegraphai/nodes/generate_answer_node.py:228-232]().
- **Provider flexibility**: Compatible with all LLM providers via unified interface.
- **Timeout handling**: Configurable timeouts prevent hanging requests [scrapegraphai/nodes/generate_answer_node.py:75-91]().

**Sources:** [scrapegraphai/nodes/generate_answer_node.py:32-76](), [scrapegraphai/nodes/generate_answer_csv_node.py:22-69](), [scrapegraphai/nodes/generate_answer_omni_node.py:27-63](), [scrapegraphai/nodes/merge_answers_node.py:21-56]()

---

## GenerateAnswerNode Architecture

```mermaid
graph TB
    subgraph "GenerateAnswerNode Class"
        Init["__init__()<br/>[scrapegraphai/nodes/generate_answer_node.py:54-76]"]
        Execute["execute()<br/>[scrapegraphai/nodes/generate_answer_node.py:120-267]"]
        Process["process()<br/>[scrapegraphai/nodes/generate_answer_node.py:92-119]"]
        InvokeTimeout["invoke_with_timeout()<br/>[scrapegraphai/nodes/generate_answer_node.py:77-91]"]
    end
    
    subgraph "Configuration Attributes"
        LLMModel["llm_model<br/>LLM instance"]
        Verbose["verbose<br/>bool"]
        Force["force<br/>bool"]
        ScriptCreator["script_creator<br/>bool"]
        IsMDScraper["is_md_scraper<br/>bool"]
        AdditionalInfo["additional_info<br/>Optional[str]"]
        TimeoutAttr["timeout<br/>int (default: 480s)"]
    end
    
    subgraph "Execution Dependencies"
        PromptTemplate["PromptTemplate<br/>langchain_core"]
        OutputParser["TolerantJsonOutputParser<br/>get_pydantic_output_parser"]
        RunnableParallel["RunnableParallel<br/>Parallel chunk execution"]
        Schema["Pydantic Schema<br/>Optional"]
    end
    
    subgraph "State I/O"
        InputState["State Input:<br/>user_prompt<br/>doc/parsed_doc"]
        OutputState["State Output:<br/>answer (key from output list)"]
    end
    
    Init --> LLMModel
    Init --> Verbose
    Init --> Force
    Init --> ScriptCreator
    Init --> IsMDScraper
    Init --> AdditionalInfo
    Init --> TimeoutAttr
    
    Execute --> InvokeTimeout
    Execute --> PromptTemplate
    Execute --> OutputParser
    Execute --> RunnableParallel
    Execute --> Schema
    
    InputState --> Execute
    Execute --> OutputState
    
    Process --> InvokeTimeout
    InputState --> Process
    Process --> OutputState
```

**Diagram: GenerateAnswerNode Class Structure**

The `GenerateAnswerNode` constructor accepts a `node_config` dictionary that must contain `llm_model` and may optionally specify behavior flags [scrapegraphai/nodes/generate_answer_node.py:54-76](). The `execute()` method implements the core logic [scrapegraphai/nodes/generate_answer_node.py:120-130](), while `process()` provides a simplified interface used by certain graph types [scrapegraphai/nodes/generate_answer_node.py:92-119]().

**Configuration Flags:**
- `verbose`: Enables progress bars via `tqdm` for chunk processing [scrapegraphai/nodes/generate_answer_node.py:70]().
- `force`: Overrides certain default behaviors (affects prompt template selection) [scrapegraphai/nodes/generate_answer_node.py:71]().
- `script_creator`: Indicates the node is used in code generation context [scrapegraphai/nodes/generate_answer_node.py:72]().
- `is_md_scraper`: Enables markdown-specific prompt templates [scrapegraphai/nodes/generate_answer_node.py:73]().
- `additional_info`: Custom string prepended to all prompt templates [scrapegraphai/nodes/generate_answer_node.py:74]().
- `timeout`: Maximum seconds to wait for LLM response (default: 480) [scrapegraphai/nodes/generate_answer_node.py:75]().

**Sources:** [scrapegraphai/nodes/generate_answer_node.py:54-91](), [scrapegraphai/nodes/generate_answer_node.py:120-130]()

---

## Chunk Processing Strategy

When content exceeds optimal context window size, `ParseNode` splits it into chunks. `GenerateAnswerNode` detects multiple chunks and switches to a two-phase processing strategy [scrapegraphai/nodes/generate_answer_node.py:210-267]():

```mermaid
sequenceDiagram
    participant State as "State Dictionary"
    participant Node as "GenerateAnswerNode"
    participant ChunkProcessor as "Chunk Processors"
    participant LLM as "LLM Provider"
    participant Merger as "Merge Chain"
    
    State->>Node: "execute(state)"
    Node->>Node: "Get user_prompt, doc from state"
    
    alt "Single Chunk (len(doc) == 1)"
        Node->>Node: "Build TEMPLATE_NO_CHUNKS prompt"
        Node->>LLM: "Invoke with full content"
        LLM-->>Node: "Complete answer"
        Node->>State: "Update with answer"
    else "Multiple Chunks (len(doc) > 1)"
        Node->>Node: "Build chains_dict"
        loop "For each chunk i"
            Node->>Node: "Create TEMPLATE_CHUNKS prompt<br/>with chunk_id = i+1"
            Node->>ChunkProcessor: "Add to chains_dict[chunk{i+1}]"
        end
        Node->>ChunkProcessor: "RunnableParallel(**chains_dict)"
        ChunkProcessor->>LLM: "Invoke all chunks in parallel"
        LLM-->>ChunkProcessor: "batch_results dict"
        ChunkProcessor-->>Node: "Return all chunk answers"
        Node->>Node: "Build TEMPLATE_MERGE prompt"
        Node->>Merger: "Invoke with batch_results"
        Merger->>LLM: "Merge request"
        LLM-->>Merger: "Merged answer"
        Merger-->>Node: "Final answer"
        Node->>State: "Update with answer"
    end
```

**Diagram: Chunk Processing Flow**

### Phase 1: Parallel Chunk Processing

For each chunk `i`, the node creates a prompt from `TEMPLATE_CHUNKS` (or `TEMPLATE_CHUNKS_MD` for markdown scrapers) with these variables:

- `content`: The chunk text [scrapegraphai/nodes/generate_answer_node.py:214-217]().
- `chunk_id`: Position identifier (e.g., "chunk 1", "chunk 2") [scrapegraphai/nodes/generate_answer_node.py:218]().
- `format_instructions`: Schema formatting requirements [scrapegraphai/nodes/generate_answer_node.py:213]().

These prompts are assembled into a `chains_dict` where keys are `"chunk1"`, `"chunk2"`, etc., and values are LangChain chains. The `RunnableParallel` executor invokes all chains concurrently, returning a dictionary of partial answers [scrapegraphai/nodes/generate_answer_node.py:228-232]().

**Sources:** [scrapegraphai/nodes/generate_answer_node.py:210-240]()

### Phase 2: Merge Operation

The partial answers are combined using `TEMPLATE_MERGE` (or `TEMPLATE_MERGE_MD`), which instructs the LLM to synthesize a coherent response from the fragmented results [scrapegraphai/nodes/generate_answer_node.py:242-267](). This merge operation ensures:

- **Deduplication**: Repeated information across chunks is consolidated [scrapegraphai/prompts/generate_answer_node_prompts.py:80]().
- **Completeness**: No data from individual chunks is lost.
- **Schema compliance**: Final output still conforms to the user's schema [scrapegraphai/prompts/generate_answer_node_prompts.py:82-84]().

**Sources:** [scrapegraphai/nodes/generate_answer_node.py:242-267](), [scrapegraphai/prompts/generate_answer_node_prompts.py:33-46](), [scrapegraphai/prompts/generate_answer_node_prompts.py:76-88]()

---

## Specialized Answer Node Variants

### GenerateAnswerCSVNode

Optimized for structured tabular data extraction [scrapegraphai/nodes/generate_answer_csv_node.py:22-45]():

```mermaid
graph TB
    subgraph "CSV-Specific Features"
        Templates["CSV Templates:<br/>TEMPLATE_NO_CHUKS_CSV<br/>TEMPLATE_CHUKS_CSV<br/>TEMPLATE_MERGE_CSV"]
        StructuredOutput["with_structured_output()<br/>for OpenAI/Mistral"]
        ContextVar["Uses 'context' variable<br/>instead of 'content'"]
    end
    
    subgraph "Configuration"
        CSVNode["GenerateAnswerCSVNode"]
        LLM["llm_model"]
        Verbose["verbose"]
        AddInfo["additional_info"]
    end
    
    CSVNode --> LLM
    CSVNode --> Verbose
    CSVNode --> AddInfo
    
    CSVNode --> Templates
    CSVNode --> StructuredOutput
    CSVNode --> ContextVar
    
    Templates --> Execute["execute() method<br/>[scrapegraphai/nodes/generate_answer_csv_node.py:70-170]"]
    StructuredOutput --> Execute
    ContextVar --> Execute
```

**Diagram: CSV Node Architecture**

**Key Differences from Standard Node:**

1. **Template Variables**: Uses `context` instead of `content` in prompt templates [scrapegraphai/nodes/generate_answer_csv_node.py:130]().
2. **Structured Output Priority**: For `ChatOpenAI` and `ChatMistralAI`, uses native `with_structured_output()` method [scrapegraphai/nodes/generate_answer_csv_node.py:99-102]().
3. **CSV-Optimized Prompts**: Templates like `TEMPLATE_CHUKS_CSV` contain instructions for handling tabular data [scrapegraphai/prompts/generate_answer_node_csv_prompts.py:5-15]().

**Sources:** [scrapegraphai/nodes/generate_answer_csv_node.py:22-170](), [scrapegraphai/prompts/generate_answer_node_csv_prompts.py:1-39]()

### GenerateAnswerOmniNode

This node integrates visual information extracted from images alongside textual content [scrapegraphai/nodes/generate_answer_omni_node.py:27-43]().

**Execution Flow:**
1. **Input Fetching**: Retrieves `user_prompt`, `doc`, and `img_desc` from state [scrapegraphai/nodes/generate_answer_omni_node.py:87-89]().
2. **Prompting**: Uses `TEMPLATE_NO_CHUNKS_OMNI` which includes an `img_desc` variable to provide visual context to the LLM [scrapegraphai/nodes/generate_answer_omni_node.py:124-132]().
3. **Parallelism**: Supports parallel chunk processing for text while maintaining image context in the final merge [scrapegraphai/nodes/generate_answer_omni_node.py:140-167]().

**Sources:** [scrapegraphai/nodes/generate_answer_omni_node.py:64-170]()

### MergeAnswersNode

Aggregates answers from multiple sources (used in `SearchGraph` and multi-URL scenarios) [scrapegraphai/nodes/merge_answers_node.py:21-23]():

- **Aggregation**: Iterates through a list of answers and labels them by source [scrapegraphai/nodes/merge_answers_node.py:83-85]().
- **Synthesis**: Uses `TEMPLATE_COMBINED` to merge disparate JSON structures [scrapegraphai/prompts/merge_answer_node_prompts.py:5-16]().
- **Attribution**: Appends the source URLs to the final answer object [scrapegraphai/nodes/merge_answers_node.py:115-124]().

**Sources:** [scrapegraphai/nodes/merge_answers_node.py:57-127](), [scrapegraphai/prompts/merge_answer_node_prompts.py:1-16]()

---

## Output Parser Configuration

Output parsing varies by LLM provider and schema presence [scrapegraphai/nodes/generate_answer_node.py:138-161]():

```mermaid
flowchart TD
    Start["Check node_config['schema']"]
    
    HasSchema{"Schema provided?"}
    
    HasSchema -->|"Yes"| CheckLLMType1{"LLM type?"}
    HasSchema -->|"No"| CheckLLMType2{"LLM type?"}
    
    CheckLLMType1 -->|"ChatOpenAI"| OpenAIParser["output_parser =<br/>get_pydantic_output_parser(schema)<br/>format_instructions from parser"]
    CheckLLMType1 -->|"ChatBedrock"| BedrockNone1["output_parser = None<br/>format_instructions = ''<br/>(Uses native structured output)"]
    CheckLLMType1 -->|"Other"| PydanticParser["output_parser =<br/>get_pydantic_output_parser(schema)<br/>format_instructions from parser"]
    
    CheckLLMType2 -->|"ChatBedrock"| BedrockNone2["output_parser = None<br/>format_instructions = ''"]
    CheckLLMType2 -->|"Other"| JSONParser["output_parser = TolerantJsonOutputParser()<br/>format_instructions = JSON example"]
    
    OpenAIParser --> BuildChain1["Chain: prompt | llm_model | output_parser"]
    PydanticParser --> BuildChain1
    JSONParser --> BuildChain1
    
    BedrockNone1 --> BuildChain2["Chain: prompt | llm_model<br/>(No output_parser)"]
    BedrockNone2 --> BuildChain2
    
    BuildChain1 --> Execute["execute() continues"]
    BuildChain2 --> Execute
```

**Diagram: Output Parser Selection Logic**

### TolerantJsonOutputParser

The `TolerantJsonOutputParser` class extends `JsonOutputParser` to handle common model artifacts, specifically doubled braces (`{{...}}`) sometimes emitted by models like DeepSeek [scrapegraphai/utils/output_parser.py:29-37](). It uses `_strip_doubled_braces` to normalize output before parsing [scrapegraphai/utils/output_parser.py:39-49]().

### ChatOllama Special Handling

Ollama models require explicit format configuration [scrapegraphai/nodes/generate_answer_node.py:64-69]():

```python
if isinstance(node_config["llm_model"], ChatOllama):
    if node_config.get("schema", None) is None:
        self.llm_model.format = "json"
    else:
        self.llm_model.format = self.node_config["schema"].model_json_schema()
```

**Sources:** [scrapegraphai/nodes/generate_answer_node.py:64-69](), [scrapegraphai/utils/output_parser.py:29-50](), [scrapegraphai/nodes/merge_answers_node.py:47-52]()

---

## Timeout and Error Handling

The `invoke_with_timeout()` method wraps LLM invocations with protection against hanging requests [scrapegraphai/nodes/generate_answer_node.py:77-91]().

### Error Recovery Patterns

The node handles two primary failure modes in `invoke_with_timeout`:

1. **Timeout Errors**: Specifically catches `Timeout` exceptions, logs them, and re-raises to be handled by the graph runner [scrapegraphai/nodes/generate_answer_node.py:85-87]().
2. **General Chain Failures**: Catches any other exception during `chain.invoke(inputs)`, providing detailed logging for debugging [scrapegraphai/nodes/generate_answer_node.py:88-90]().

Default timeout is 480 seconds, configurable via `node_config` [scrapegraphai/nodes/generate_answer_node.py:75]().

**Sources:** [scrapegraphai/nodes/generate_answer_node.py:77-91](), [scrapegraphai/nodes/generate_answer_node.py:112-118]()

---

# Page: Document Loaders

# Document Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/code_generator_graph/ollama/code_generator_graph_ollama.py](examples/code_generator_graph/ollama/code_generator_graph_ollama.py)
- [examples/custom_graph/ollama/custom_graph_ollama.py](examples/custom_graph/ollama/custom_graph_ollama.py)
- [examples/extras/.env.example](examples/extras/.env.example)
- [examples/extras/authenticated_playwright.py](examples/extras/authenticated_playwright.py)
- [examples/extras/browser_base_integration.py](examples/extras/browser_base_integration.py)
- [examples/extras/chromium_selenium.py](examples/extras/chromium_selenium.py)
- [examples/extras/conditional_usage.py](examples/extras/conditional_usage.py)
- [examples/extras/html_mode.py](examples/extras/html_mode.py)
- [examples/extras/no_cut.py](examples/extras/no_cut.py)
- [examples/extras/scrape_do.py](examples/extras/scrape_do.py)
- [examples/extras/serch_graph_scehma.py](examples/extras/serch_graph_scehma.py)
- [examples/extras/undected_playwright.py](examples/extras/undected_playwright.py)
- [examples/script_generator_graph/ollama/script_multi_generator_ollama.py](examples/script_generator_graph/ollama/script_multi_generator_ollama.py)
- [scrapegraphai/builders/__init__.py](scrapegraphai/builders/__init__.py)
- [scrapegraphai/docloaders/__init__.py](scrapegraphai/docloaders/__init__.py)
- [scrapegraphai/docloaders/browser_base.py](scrapegraphai/docloaders/browser_base.py)
- [scrapegraphai/docloaders/chromium.py](scrapegraphai/docloaders/chromium.py)
- [scrapegraphai/docloaders/plasmate.py](scrapegraphai/docloaders/plasmate.py)
- [scrapegraphai/docloaders/scrape_do.py](scrapegraphai/docloaders/scrape_do.py)
- [scrapegraphai/nodes/fetch_node.py](scrapegraphai/nodes/fetch_node.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_plasmate.py](tests/test_plasmate.py)

</details>



## Purpose and Scope

Document Loaders serve as the data acquisition layer of ScrapeGraphAI, responsible for fetching raw content from diverse sources such as URLs, local files, and directories. They provide a unified interface for multiple scraping backends, including local browser automation (Playwright, Selenium), lightweight Rust-based engines (Plasmate), and cloud-based services (BrowserBase, Scrape.do). This layer manages the complexities of HTTP requests, JavaScript rendering, proxy rotation, and resource-efficient content extraction.

**Sources:** [scrapegraphai/docloaders/__init__.py:1-6](), [scrapegraphai/nodes/fetch_node.py:19-37]()

---

## Architecture Overview

The document loader subsystem is orchestrated primarily by the `FetchNode`, which routes requests to specific loaders based on the input type (URL vs. File) and configuration. The loaders themselves are categorized into local browser engines, external managed services, and lightweight static fetchers.

### Document Loader Component Map

```mermaid
graph TB
    subgraph "Data Acquisition Orchestrator"
        FetchNode["FetchNode<br/>execute()"]
    end
    
    subgraph "Local Browser Engines"
        ChromiumLoader["ChromiumLoader<br/>(Playwright/Selenium)"]
        PlasmateLoader["PlasmateLoader<br/>(Rust SOM Engine)"]
    end
    
    subgraph "External Cloud Services"
        BrowserBase["browser_base_fetch()"]
        ScrapeDo["scrape_do_fetch()"]
    end
    
    subgraph "File & Directory Handlers"
        FileHandler["handle_file()"]
        DirHandler["handle_directory()"]
    end
    
    FetchNode -->|"url"| ChromiumLoader
    FetchNode -->|"url + plasmate config"| PlasmateLoader
    FetchNode -->|"url + browser_base config"| BrowserBase
    FetchNode -->|"url + scrape_do config"| ScrapeDo
    FetchNode -->|"pdf, csv, json, xml, md"| FileHandler
    FetchNode -->|"json_dir, csv_dir, etc"| DirHandler
    
    PlasmateLoader -.->|"fallback_to_chrome"| ChromiumLoader
```

**Sources:** [scrapegraphai/nodes/fetch_node.py:106-126](), [scrapegraphai/docloaders/__init__.py:11-30](), [scrapegraphai/docloaders/plasmate.py:92-93]()

---

## ChromiumLoader Class

The `ChromiumLoader` is the primary class for web-based content retrieval. It implements the logic to switch between Playwright and Selenium (specifically `undetected_chromedriver`) and handles browser lifecycle management.

### Configuration Parameters
The loader is initialized via `__init__` with the following key attributes:

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `backend` | `str` | `"playwright"` | Automation library: `"playwright"` or `"selenium"`. [scrapegraphai/docloaders/chromium.py:56]() |
| `browser_name` | `str` | `"chromium"` | Browser engine: `"chromium"` or `"firefox"`. [scrapegraphai/docloaders/chromium.py:62]() |
| `headless` | `bool` | `True` | Whether to run without a GUI. [scrapegraphai/docloaders/chromium.py:57]() |
| `proxy` | `dict` | `None` | Proxy settings processed by `parse_or_search_proxy`. [scrapegraphai/docloaders/chromium.py:91]() |
| `retry_limit` | `int` | `1` | Max attempts for scraping a URL. [scrapegraphai/docloaders/chromium.py:63]() |
| `timeout` | `int` | `60` | Request timeout in seconds. [scrapegraphai/docloaders/chromium.py:64]() |

### Execution Flow: Playwright vs. Selenium

```mermaid
sequenceDiagram
    participant FN as FetchNode
    participant CL as ChromiumLoader
    participant PW as Playwright Backend
    participant SL as Selenium (UC) Backend

    FN->>CL: scrape(url)
    alt backend == "playwright"
        CL->>PW: ascrape_playwright(url)
        PW->>PW: p.chromium.launch()
        PW->>PW: Malenia.apply_stealth()
        PW-->>CL: page.content()
    else backend == "selenium"
        CL->>SL: ascrape_undetected_chromedriver(url)
        SL->>SL: uc.Chrome(options)
        SL-->>CL: driver.page_source
    end
    CL-->>FN: HTML Content String
```

**Sources:** [scrapegraphai/docloaders/chromium.py:101-110](), [scrapegraphai/docloaders/chromium.py:137-168](), [scrapegraphai/docloaders/chromium.py:323-350]()

---

## PlasmateLoader

`PlasmateLoader` uses the Plasmate Rust browser engine to generate a **Structured Object Model (SOM)** instead of raw HTML. This is significantly more efficient for LLM consumption.

### Features
- **Low Resource Usage:** Uses ~64MB RAM per session compared to ~300MB for Chromium. [scrapegraphai/docloaders/plasmate.py:52]()
- **Token Efficiency:** Delivers 10-100x fewer tokens by stripping ads, boilerplate, and navigation. [scrapegraphai/docloaders/plasmate.py:53]()
- **Output Formats:** Supports `text`, `som`, `markdown`, and `links`. [scrapegraphai/docloaders/plasmate.py:95]()

### Fallback Mechanism
If `fallback_to_chrome` is enabled, the loader will automatically invoke `ChromiumLoader` if Plasmate returns empty content, ensuring compatibility with complex Single Page Applications (SPAs). [scrapegraphai/docloaders/plasmate.py:148-155]()

**Sources:** [scrapegraphai/docloaders/plasmate.py:46-82](), [scrapegraphai/docloaders/plasmate.py:162-164]()

---

## External Service Integrations

ScrapeGraphAI integrates with third-party managed browser and proxy services to bypass sophisticated anti-bot protections.

### BrowserBase
The `browser_base_fetch` function interfaces with the BrowserBase API. It creates a remote session and loads URLs, optionally returning only text content to save tokens.
- **Key Function:** `browser_base_fetch(api_key, project_id, link, ...)` [scrapegraphai/docloaders/browser_base.py:9-15]()
- **Implementation:** Uses `asyncio.to_thread` for non-blocking execution of the `session.load` call. [scrapegraphai/docloaders/browser_base.py:46-47]()

### Scrape.do
The `scrape_do_fetch` function provides access to the Scrape.do proxy and API gateway.
- **Modes:** Supports standard API calls or Proxy mode (using Scrape.do as a gateway). [scrapegraphai/docloaders/scrape_do.py:32-48]()
- **Features:** Geolocation support (`geoCode`) and residential/mobile proxy networks (`super_proxy`). [scrapegraphai/docloaders/scrape_do.py:23-26]()

**Sources:** [scrapegraphai/docloaders/browser_base.py:9-61](), [scrapegraphai/docloaders/scrape_do.py:14-50]()

---

## File and Local Source Handling

The `FetchNode` extends the concept of "loading" to local files and directories, converting them into a format compatible with the rest of the graph (LangChain `Document` objects).

### Supported Formats and Loaders
| Format | Handler Method | Underlying Loader/Library |
|--------|----------------|---------------------------|
| **PDF** | `handle_file` | `PyPDFLoader` [scrapegraphai/nodes/fetch_node.py:183-185]() |
| **CSV** | `handle_file` | `pandas.read_csv` [scrapegraphai/nodes/fetch_node.py:159]() |
| **JSON** | `handle_file` | `json.load` [scrapegraphai/nodes/fetch_node.py:160]() |
| **XML/MD** | `handle_file` | Standard Python file read [scrapegraphai/nodes/fetch_node.py:161-162]() |

### Directory Handling
The `handle_directory` method allows the graph to process entire folders of documents (e.g., `json_dir`, `pdf_dir`), passing a list of file paths into the state for batch processing. [scrapegraphai/nodes/fetch_node.py:128-143]()

**Sources:** [scrapegraphai/nodes/fetch_node.py:106-126](), [scrapegraphai/nodes/fetch_node.py:145-163]()

---

## Usage Example: Selenium Backend

Developers can force the use of the Selenium backend with an undetected chromedriver by configuring the `loader_kwargs` or node configuration.

```python
from scrapegraphai.docloaders.chromium import ChromiumLoader

loader = ChromiumLoader(
    urls=["https://example.com"],
    backend="selenium",
    browser_name="chromium",
    headless=True
)

# Scraping execution
# result = await loader.scrape("https://example.com")
```

**Sources:** [examples/extras/chromium_selenium.py:121-126](), [scrapegraphai/docloaders/chromium.py:104-106]()

---

# Page: Web Search Integration

# Web Search Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/nodes/generate_scraper_node.py](scrapegraphai/nodes/generate_scraper_node.py)
- [scrapegraphai/nodes/robots_node.py](scrapegraphai/nodes/robots_node.py)
- [scrapegraphai/nodes/search_internet_node.py](scrapegraphai/nodes/search_internet_node.py)
- [scrapegraphai/nodes/search_link_node.py](scrapegraphai/nodes/search_link_node.py)
- [scrapegraphai/nodes/search_node_with_context.py](scrapegraphai/nodes/search_node_with_context.py)
- [scrapegraphai/prompts/__init__.py](scrapegraphai/prompts/__init__.py)
- [scrapegraphai/prompts/robots_node_prompts.py](scrapegraphai/prompts/robots_node_prompts.py)
- [scrapegraphai/prompts/search_internet_node_prompts.py](scrapegraphai/prompts/search_internet_node_prompts.py)
- [scrapegraphai/prompts/search_link_node_prompts.py](scrapegraphai/prompts/search_link_node_prompts.py)
- [scrapegraphai/prompts/search_node_with_context_prompts.py](scrapegraphai/prompts/search_node_with_context_prompts.py)
- [scrapegraphai/utils/research_web.py](scrapegraphai/utils/research_web.py)
- [tests/nodes/search_internet_node_test.py](tests/nodes/search_internet_node_test.py)
- [tests/nodes/search_link_node_test.py](tests/nodes/search_link_node_test.py)

</details>



## Purpose and Scope

This document covers the web search integration system in ScrapeGraphAI, which enables automated internet searches across multiple search engines within graph workflows. The system provides a unified interface for executing web searches through DuckDuckGo, Bing, SearXNG, and Serper APIs, with built-in security features including query sanitization, rate limiting, and proxy support.

The search integration serves two primary use cases: (1) generating search queries from user prompts via `SearchInternetNode` within graph pipelines, and (2) providing standalone search capabilities through the `search_on_web` utility function. This system is distinct from content fetching (see [FetchNode & Data Acquisition](#3.3)) and multi-page scraping orchestration (see [Search Graph](#3.2)).

**Sources:** [scrapegraphai/utils/research_web.py:1-20](), [scrapegraphai/nodes/search_internet_node.py:1-32]()

---

## Architecture Overview

The web search integration consists of two primary layers: a low-level utility layer that interfaces with search engine APIs, and a high-level node layer that integrates search into graph workflows.

### System Components and Data Flow

```mermaid
graph TB
    subgraph "Graph Integration Layer [scrapegraphai/nodes/]"
        SearchInternetNode["SearchInternetNode<br/>LLM-guided query generation"]
        SearchLinkNode["SearchLinkNode<br/>Link filtering & validation"]
        SearchLinksWithContext["SearchLinksWithContext<br/>Context-aware link extraction"]
        UserPrompt["user_prompt<br/>from state"]
    end
    
    subgraph "Utility Layer [scrapegraphai/utils/research_web.py]"
        search_on_web["search_on_web()<br/>Main search function"]
        SearchConfig["SearchConfig<br/>Pydantic validation"]
        sanitize["sanitize_search_query()<br/>Security filter"]
        rate_limited["@rate_limited<br/>decorator"]
    end
    
    subgraph "Search Engine Backends"
        _search_bing["_search_bing()<br/>BeautifulSoup scraping"]
        _search_searxng["_search_searxng()<br/>JSON API"]
        _search_serper["_search_serper()<br/>Google via Serper"]
        DuckDuckGoSearchResults["DuckDuckGoSearchResults<br/>LangChain tool"]
    end
    
    subgraph "Security & Proxy"
        ProxyConfig["ProxyConfig<br/>Pydantic model"]
        USER_AGENTS["USER_AGENTS<br/>Rotation list"]
    end
    
    UserPrompt --> SearchInternetNode
    SearchInternetNode --> |"TEMPLATE_SEARCH_INTERNET"| LLM["LLM Model"]
    LLM --> |"generated query"| SearchInternetNode
    SearchInternetNode --> search_on_web
    
    search_on_web --> SearchConfig
    search_on_web --> sanitize
    search_on_web --> rate_limited
    
    SearchConfig --> |"engine=duckduckgo"| DuckDuckGoSearchResults
    SearchConfig --> |"engine=bing"| _search_bing
    SearchConfig --> |"engine=searxng"| _search_searxng
    SearchConfig --> |"engine=serper"| _search_serper
    
    SearchConfig --> ProxyConfig
    
    _search_bing --> USER_AGENTS
    _search_searxng --> USER_AGENTS
    
    search_on_web --> SearchInternetNode
    SearchInternetNode --> |"List[str] URLs"| SearchLinkNode
    SearchLinksWithContext --> |"TEMPLATE_SEARCH_WITH_CONTEXT"| LLM
```

**Sources:** [scrapegraphai/utils/research_web.py:160-216](), [scrapegraphai/nodes/search_internet_node.py:16-41](), [scrapegraphai/nodes/search_link_node.py:18-41](), [scrapegraphai/nodes/search_node_with_context.py:18-44]()

---

## Supported Search Engines

The system supports four search engine backends, each with different capabilities and requirements:

| Search Engine | Type | Authentication | Rate Limits | Key Features |
|---------------|------|----------------|-------------|--------------|
| **DuckDuckGo** | LangChain Tool | None | 10 calls/60s | Default engine, no API key required [scrapegraphai/utils/research_web.py:217-219]() |
| **Bing** | HTML Scraping | None | 10 calls/60s | Direct HTML parsing, user agent rotation [scrapegraphai/utils/research_web.py:222-225]() |
| **SearXNG** | Self-hosted API | None | 10 calls/60s | Meta-search aggregation, requires local server [scrapegraphai/utils/research_web.py:227-230]() |
| **Serper** | Google Proxy API | API Key | 10 calls/60s | Google search results via API [scrapegraphai/utils/research_web.py:232-235]() |

**Sources:** [scrapegraphai/utils/research_web.py:63-71](), [scrapegraphai/utils/research_web.py:160]()

---

## Core Search Utility: `search_on_web`

The `search_on_web` function in `scrapegraphai/utils/research_web.py` provides the primary interface for executing web searches.

### Parameter Validation and Security

The function uses `SearchConfig` (a Pydantic model) for comprehensive parameter validation before execution [scrapegraphai/utils/research_web.py:48-86]().

```mermaid
graph TD
    Input["Function Arguments"]
    sanitize["sanitize_search_query()<br/>[scrapegraphai/utils/research_web.py:123]"]
    SearchConfig["SearchConfig validation<br/>[scrapegraphai/utils/research_web.py:48]"]
    
    Validators{{"Pydantic Validators"}}
    validate_engine["validate_search_engine()"]
    validate_query["validate_query()"]
    validate_max["validate_max_results()"]
    
    Input --> sanitize
    sanitize --> SearchConfig
    SearchConfig --> Validators
    
    Validators --> validate_engine
    Validators --> validate_query
    Validators --> validate_max
    
    validate_engine --> |"valid"| Execute["Execute search engine backend"]
```

**Sources:** [scrapegraphai/utils/research_web.py:194-210](), [scrapegraphai/utils/research_web.py:123-137]()

### Rate Limiting and Proxy Support

- **Rate Limiting**: Applied via the `@rate_limited(calls=10, period=60)` decorator to prevent IP bans [scrapegraphai/utils/research_web.py:93-120](), [scrapegraphai/utils/research_web.py:160]().
- **Proxy Configuration**: The `ProxyConfig` model validates proxy server, username, and password [scrapegraphai/utils/research_web.py:36-46](). The `search_on_web` function formats these proxies for engine-specific requests [scrapegraphai/utils/research_web.py:211-214]().

---

## Search Nodes Integration

### SearchInternetNode

The `SearchInternetNode` generates a search query from the user prompt using an LLM and then fetches URLs from the web [scrapegraphai/nodes/search_internet_node.py:16-32]().

**Key Logic:**
1. **Query Generation**: Uses `TEMPLATE_SEARCH_INTERNET` to prompt the LLM [scrapegraphai/nodes/search_internet_node.py:89-94]().
2. **Search Execution**: Calls `search_on_web` with the generated query [scrapegraphai/nodes/search_internet_node.py:105-111]().
3. **State Update**: Updates the graph state with a list of discovered URLs [scrapegraphai/nodes/search_internet_node.py:116]().

**Sources:** [scrapegraphai/nodes/search_internet_node.py:60-117]()

### SearchLinkNode

The `SearchLinkNode` filters relevant links from scraped content. It is typically used after a `FetchNode` to extract navigable URLs that match the user's intent [scrapegraphai/nodes/search_link_node.py:18-33]().

**Filtering Capabilities:**
- **Domain Filter**: Ensures links belong to the same domain if `diff_domain_filter` is enabled [scrapegraphai/nodes/search_link_node.py:58-65]().
- **Media Filter**: Removes image extensions based on `img_exts` configuration [scrapegraphai/nodes/search_link_node.py:67-71]().
- **Relevance Filter**: Uses keywords or LLM-based fallback via `TEMPLATE_RELEVANT_LINKS` to identify relevant links [scrapegraphai/nodes/search_link_node.py:86-91](), [scrapegraphai/nodes/search_link_node.py:149-155]().

**Sources:** [scrapegraphai/nodes/search_link_node.py:93-158]()

### SearchLinksWithContext

The `SearchLinksWithContext` node performs link extraction while iterating through document chunks, specifically looking for links relevant to the user question [scrapegraphai/nodes/search_node_with_context.py:18-35]().

**Logic Flow:**
1. **Chunk Iteration**: Processes document chunks stored in the state [scrapegraphai/nodes/search_node_with_context.py:80-82]().
2. **Prompt Selection**: Uses `TEMPLATE_SEARCH_WITH_CONTEXT_CHUNKS` for single-chunk documents or `TEMPLATE_SEARCH_WITH_CONTEXT_NO_CHUNKS` for multi-chunk documents [scrapegraphai/nodes/search_node_with_context.py:83-101]().
3. **LLM Extraction**: Invokes the LLM to identify links within each chunk [scrapegraphai/nodes/search_node_with_context.py:103]().

**Sources:** [scrapegraphai/nodes/search_node_with_context.py:50-106]()

---

## Configuration Reference

### SearchConfig Parameters

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | str | Required | The search query string |
| `search_engine` | str | `"duckduckgo"` | One of: `duckduckgo`, `bing`, `searxng`, `serper` |
| `max_results` | int | `10` | Number of results (1-100) |
| `port` | int | `8080` | Port for SearXNG |
| `timeout` | int | `10` | Request timeout in seconds |
| `proxy` | Union[str, Dict, ProxyConfig] | `None` | Proxy server details |
| `serper_api_key`| str | `None` | Required for Serper engine |
| `region` | str | `None` | Country/region code |
| `language` | str | `"en"` | Language code |

**Sources:** [scrapegraphai/utils/research_web.py:48-61]()

### Robot Compliance

The `RobotsNode` provides an additional layer of integration by checking `robots.txt` before scraping. It uses `TEMPLATE_ROBOT` and the LLM to determine if a path is scrapeable for a given User-Agent [scrapegraphai/nodes/robots_node.py:16-37](), [scrapegraphai/nodes/robots_node.py:106-113]().

**Sources:** [scrapegraphai/nodes/robots_node.py:57-131](), [scrapegraphai/prompts/robots_node_prompts.py:5-16]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/graphs/__init__.py](scrapegraphai/graphs/__init__.py)
- [scrapegraphai/graphs/csv_scraper_graph.py](scrapegraphai/graphs/csv_scraper_graph.py)
- [scrapegraphai/graphs/json_scraper_graph.py](scrapegraphai/graphs/json_scraper_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py](scrapegraphai/graphs/smart_scraper_multi_batch_graph.py)
- [scrapegraphai/graphs/xml_scraper_graph.py](scrapegraphai/graphs/xml_scraper_graph.py)
- [scrapegraphai/nodes/__init__.py](scrapegraphai/nodes/__init__.py)
- [scrapegraphai/nodes/batch_generate_answer_node.py](scrapegraphai/nodes/batch_generate_answer_node.py)
- [scrapegraphai/nodes/generate_answer_node_k_level.py](scrapegraphai/nodes/generate_answer_node_k_level.py)
- [scrapegraphai/nodes/generate_code_node.py](scrapegraphai/nodes/generate_code_node.py)
- [scrapegraphai/nodes/html_analyzer_node.py](scrapegraphai/nodes/html_analyzer_node.py)
- [scrapegraphai/nodes/prompt_refiner_node.py](scrapegraphai/nodes/prompt_refiner_node.py)
- [scrapegraphai/nodes/reasoning_node.py](scrapegraphai/nodes/reasoning_node.py)
- [scrapegraphai/utils/batch_api.py](scrapegraphai/utils/batch_api.py)
- [tests/test_batch_api.py](tests/test_batch_api.py)

</details>



This page documents the advanced capabilities of ScrapeGraphAI that extend beyond basic web scraping. These features enable complex data extraction scenarios like recursive scraping, multi-source processing, automated code generation, and multi-modal analysis.

## [Code Generation](#4.1)

ScrapeGraphAI can generate functional Python scripts for scraping websites, allowing you to automate data extraction without manually writing code. This is handled by the `GenerateCodeNode` [scrapegraphai/nodes/generate_code_node.py:37-59]() and the `CodeGeneratorGraph` [scrapegraphai/graphs/code_generator_graph.py:7-62]().

### Iterative Refinement Process
The `GenerateCodeNode` executes an `overall_reasoning_loop` [scrapegraphai/nodes/generate_code_node.py:145-201]() that performs syntax, execution, validation, and semantic checks to ensure the generated code is correct and follows the requested `output_schema` [scrapegraphai/nodes/generate_code_node.py:91-91]().

```mermaid
flowchart TD
    subgraph "Code Generation Loop"
        A["HtmlAnalyzerNode"] --> B["PromptRefinerNode"]
        B --> C["GenerateCodeNode"]
        C --> D{"Validation Loop"}
        D -- "Syntax/Exec Error" --> C
        D -- "Semantic Error" --> B
        D -- "Pass" --> E["MergeGeneratedScriptsNode"]
    end
```

Sources: [scrapegraphai/nodes/generate_code_node.py:145-201](), [scrapegraphai/nodes/html_analyzer_node.py:16-38](), [scrapegraphai/nodes/prompt_refiner_node.py:16-40](), [scrapegraphai/nodes/__init__.py:72-72]()

For details, see [Code Generation](#4.1).

## [Multi-Source Scraping](#4.2)

Multi-Source Scraping allows you to extract information from multiple web pages or documents simultaneously and synthesize the results.

### Parallel and Batch Processing
The framework uses the `GraphIteratorNode` [scrapegraphai/nodes/graph_iterator_node.py:10-100]() to manage parallel execution across multiple sources. For OpenAI users, the `SmartScraperMultiBatchGraph` [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py:75-116]() leverages the `BatchGenerateAnswerNode` [scrapegraphai/nodes/batch_generate_answer_node.py:32-64]() to utilize the OpenAI Batch API, providing significant cost savings.

```mermaid
flowchart LR
    subgraph "Multi-Source Logic"
        direction LR
        A["SmartScraperMultiBatchGraph"] --> B["GraphIteratorNode"]
        B --> C["_FetchParseOnlyGraph 1"]
        B --> D["_FetchParseOnlyGraph 2"]
        C & D --> E["BatchGenerateAnswerNode"]
        E --> F["MergeAnswersNode"]
    end
```

Sources: [scrapegraphai/nodes/graph_iterator_node.py:21-21](), [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py:144-192](), [scrapegraphai/nodes/batch_generate_answer_node.py:144-160](), [scrapegraphai/nodes/merge_answers_node.py:25-25]()

For details, see [Multi-Source Scraping](#4.2).

## [Specialized Data Formats](#4.3)

Beyond standard HTML, ScrapeGraphAI provides dedicated graphs and nodes for processing structured and unstructured data formats.

| Format | Graph Class | Core Processing Node |
| :--- | :--- | :--- |
| **CSV** | `CSVScraperGraph` [scrapegraphai/graphs/csv_scraper_graph.py:14]() | `GenerateAnswerCSVNode` [scrapegraphai/nodes/generate_answer_csv_node.py:13]() |
| **JSON** | `JSONScraperGraph` [scrapegraphai/graphs/json_scraper_graph.py:14]() | `FetchNode` [scrapegraphai/nodes/fetch_node.py:10]() |
| **XML** | `XMLScraperGraph` [scrapegraphai/graphs/xml_scraper_graph.py:14]() | `FetchNode` [scrapegraphai/nodes/fetch_node.py:10]() |
| **PDF/Doc** | `DocumentScraperGraph` [scrapegraphai/graphs/document_scraper_graph.py:39]() | `ParseNode` [scrapegraphai/nodes/parse_node.py:27]() |
| **Markdown** | `MarkdownifyGraph` | `MarkdownifyNode` [scrapegraphai/nodes/markdownify_node.py:24]() |

Sources: [scrapegraphai/graphs/csv_scraper_graph.py:65-93](), [scrapegraphai/graphs/json_scraper_graph.py:55-86](), [scrapegraphai/graphs/xml_scraper_graph.py:57-85](), [scrapegraphai/nodes/__init__.py:38-79]()

For details, see [Specialized Data Formats](#4.3).

## [RAG & Vector Storage](#4.4)

To handle large-scale data or deep crawling, ScrapeGraphAI implements Retrieval-Augmented Generation (RAG).

### Depth Search and Vectorization
The `DepthSearchGraph` [scrapegraphai/graphs/depth_search_graph.py:10]() uses `FetchNodeLevelK` to crawl a site to a specific depth. Data is processed via the `RAGNode` [scrapegraphai/nodes/rag_node.py:30]() and stored in a vector database (e.g., Qdrant). The `GenerateAnswerNodeKLevel` [scrapegraphai/nodes/generate_answer_node_k_level.py:31-55]() then performs retrieval to answer prompts based on the most relevant chunks.

```mermaid
flowchart TB
    subgraph "RAG Workflow"
        A["FetchNodeLevelK"] --> B["ParseNodeDepthK"]
        B --> C["RAGNode"]
        C --> D[("Vectorial DB")]
        D --> E["GenerateAnswerNodeKLevel"]
    end
```

Sources: [scrapegraphai/nodes/rag_node.py:30-79](), [scrapegraphai/nodes/generate_answer_node_k_level.py:121-177](), [scrapegraphai/nodes/fetch_node_level_k.py:11-11](), [scrapegraphai/nodes/parse_node_depth_k_node.py:28-28]()

For details, see [RAG & Vector Storage](#4.4).

## [Conditional Logic & Control Flow](#4.5)

Advanced workflows require branching and decision-making logic. The `ConditionalNode` [scrapegraphai/nodes/conditional_node.py:8]() allows graphs to choose different execution paths based on the current state.

### Dynamic Routing
The `SearchLinkGraph` [scrapegraphai/graphs/search_link_graph.py:21]() uses `SearchLinkNode` [scrapegraphai/nodes/search_link_node.py:34]() and conditional logic to determine if it should continue following links or if the required information has been found.

Sources: [scrapegraphai/nodes/conditional_node.py:8-41](), [scrapegraphai/nodes/search_link_node.py:34-68](), [scrapegraphai/graphs/search_link_graph.py:21-21]()

For details, see [Conditional Logic & Control Flow](#4.5).

## [Multi-Modal Processing](#4.6)

ScrapeGraphAI supports multi-modal inputs, allowing the extraction of data from visual sources or the conversion of text to speech.

### Visual Scraping
The `ScreenshotScraperGraph` [scrapegraphai/graphs/screenshot_scraper_graph.py:17]() captures a visual representation of a page using `FetchScreenNode` [scrapegraphai/nodes/fetch_screen_node.py:12](), which is then processed by `ImageToTextNode` [scrapegraphai/nodes/image_to_text_node.py:23]() or `GenerateAnswerOmniNode` [scrapegraphai/nodes/generate_answer_omni_node.py:17]().

```mermaid
flowchart LR
    subgraph "Visual Pipeline"
        A["FetchScreenNode"] --> B["Screenshot State"]
        B --> C["ImageToTextNode"]
        C --> D["GenerateAnswerOmniNode"]
    end
```

Sources: [scrapegraphai/nodes/fetch_screen_node.py:12-46](), [scrapegraphai/nodes/image_to_text_node.py:23-75](), [scrapegraphai/nodes/generate_answer_omni_node.py:17-62](), [scrapegraphai/nodes/text_to_speech_node.py:36-36]()

For details, see [Multi-Modal Processing](#4.6).

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [examples/markdownify/.env.example](examples/markdownify/.env.example)
- [examples/markdownify/readme.md](examples/markdownify/readme.md)
- [scrapegraphai/graphs/code_generator_graph.py](scrapegraphai/graphs/code_generator_graph.py)
- [scrapegraphai/graphs/document_scraper_graph.py](scrapegraphai/graphs/document_scraper_graph.py)
- [scrapegraphai/graphs/markdownify_graph.py](scrapegraphai/graphs/markdownify_graph.py)
- [scrapegraphai/graphs/omni_scraper_graph.py](scrapegraphai/graphs/omni_scraper_graph.py)
- [scrapegraphai/graphs/smart_scraper_lite_graph.py](scrapegraphai/graphs/smart_scraper_lite_graph.py)
- [scrapegraphai/models/xai.py](scrapegraphai/models/xai.py)
- [scrapegraphai/nodes/generate_answer_node_k_level.py](scrapegraphai/nodes/generate_answer_node_k_level.py)
- [scrapegraphai/nodes/generate_code_node.py](scrapegraphai/nodes/generate_code_node.py)
- [scrapegraphai/nodes/html_analyzer_node.py](scrapegraphai/nodes/html_analyzer_node.py)
- [scrapegraphai/nodes/markdownify_node.py](scrapegraphai/nodes/markdownify_node.py)
- [scrapegraphai/nodes/prompt_refiner_node.py](scrapegraphai/nodes/prompt_refiner_node.py)
- [scrapegraphai/nodes/reasoning_node.py](scrapegraphai/nodes/reasoning_node.py)
- [scrapegraphai/prompts/generate_code_node_prompts.py](scrapegraphai/prompts/generate_code_node_prompts.py)
- [scrapegraphai/prompts/html_analyzer_node_prompts.py](scrapegraphai/prompts/html_analyzer_node_prompts.py)
- [scrapegraphai/prompts/prompt_refiner_node_prompts.py](scrapegraphai/prompts/prompt_refiner_node_prompts.py)
- [scrapegraphai/prompts/reasoning_node_prompts.py](scrapegraphai/prompts/reasoning_node_prompts.py)
- [scrapegraphai/utils/cleanup_code.py](scrapegraphai/utils/cleanup_code.py)
- [scrapegraphai/utils/code_error_analysis.py](scrapegraphai/utils/code_error_analysis.py)
- [scrapegraphai/utils/code_error_correction.py](scrapegraphai/utils/code_error_correction.py)
- [scrapegraphai/utils/dict_content_compare.py](scrapegraphai/utils/dict_content_compare.py)

</details>



## Purpose and Scope

The Code Generation system in ScrapeGraphAI automatically generates Python scraping code from natural language prompts and output schemas. This capability produces standalone `extract_data(html: str) -> dict()` functions that use BeautifulSoup to extract structured data from HTML pages. The generated code is validated through iterative refinement loops that check syntax, execution, schema compliance, and semantic accuracy.

This document covers the `CodeGeneratorGraph` pipeline and `GenerateCodeNode`'s iterative refinement process. It also describes the supporting roles of `PromptRefinerNode` and `HtmlAnalyzerNode`.

**Sources:** [scrapegraphai/graphs/code_generator_graph.py:1-193](), [scrapegraphai/nodes/generate_code_node.py:1-489]()

---

## CodeGeneratorGraph Pipeline

The `CodeGeneratorGraph` class [scrapegraphai/graphs/code_generator_graph.py:22-56]() orchestrates a six-node pipeline that transforms a user prompt and target schema into validated Python code. Unlike typical scraping graphs that return extracted data, this graph returns executable code as a string.

### Graph Architecture

```mermaid
graph TD
    Input["Input:<br/>user_prompt<br/>source (URL/file)<br/>schema (Pydantic)"]
    
    FetchNode["[FetchNode]<br/>Retrieves HTML content"]
    ParseNode["[ParseNode]<br/>Chunks and processes HTML"]
    GenerateAnswerNode["[GenerateAnswerNode]<br/>Creates reference answer"]
    PromptRefinerNode["[PromptRefinerNode]<br/>Links prompt to schema"]
    HtmlAnalyzerNode["[HtmlAnalyzerNode]<br/>Analyzes HTML structure"]
    GenerateCodeNode["[GenerateCodeNode]<br/>Generates & validates code"]
    
    Output["Output:<br/>Python code string<br/>Saved to .py file"]
    
    Input --> FetchNode
    FetchNode --> ParseNode
    ParseNode --> GenerateAnswerNode
    GenerateAnswerNode --> PromptRefinerNode
    PromptRefinerNode --> HtmlAnalyzerNode
    HtmlAnalyzerNode --> GenerateCodeNode
    GenerateCodeNode --> Output
```

**Sources:** [scrapegraphai/graphs/code_generator_graph.py:69-168]()

### Node Configuration

The pipeline is constructed in `_create_graph()` [scrapegraphai/graphs/code_generator_graph.py:69-172]() with specific configurations for each node:

| Node | Input Keys | Output Keys | Purpose |
|------|-----------|-------------|---------|
| `FetchNode` | `url` or `local_dir` | `doc` | Retrieves raw HTML content |
| `ParseNode` | `doc` | `parsed_doc` | Processes HTML into chunks |
| `GenerateAnswerNode` | `user_prompt & ...` | `answer` | Creates reference answer for validation |
| `PromptRefinerNode` | `user_prompt` | `refined_prompt` | Maps user intent to schema fields |
| `HtmlAnalyzerNode` | `refined_prompt & original_html` | `html_info`, `reduced_html` | Identifies relevant HTML structures |
| `GenerateCodeNode` | `user_prompt & ... & answer` | `generated_code` | Iteratively generates validated code |

**Sources:** [scrapegraphai/graphs/code_generator_graph.py:80-152]()

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CG as CodeGeneratorGraph
    participant State as State Dictionary
    participant FN as FetchNode
    participant PN as ParseNode
    participant GAN as GenerateAnswerNode
    participant PRN as PromptRefinerNode
    participant HAN as HtmlAnalyzerNode
    participant GCN as GenerateCodeNode
    
    User->>CG: run()
    CG->>State: Initialize with prompt & source
    
    CG->>FN: execute(state)
    FN->>State: Write doc (raw HTML)
    
    CG->>PN: execute(state)
    PN->>State: Write parsed_doc
    
    CG->>GAN: execute(state)
    GAN->>State: Write answer (reference result)
    
    CG->>PRN: execute(state)
    PRN->>State: Write refined_prompt
    Note over PRN: Maps user intent to schema
    
    CG->>HAN: execute(state)
    HAN->>State: Write html_info, reduced_html
    Note over HAN: Analyzes HTML structure
    
    CG->>GCN: execute(state)
    Note over GCN: Iterative refinement<br/>Syntax → Execution → Validation → Semantic
    GCN->>State: Write generated_code
    
    CG->>User: Return code string
    Note over CG: Also saves to .py file
```

**Sources:** [scrapegraphai/graphs/code_generator_graph.py:174-196]()

---

## GenerateCodeNode Architecture

The `GenerateCodeNode` class [scrapegraphai/nodes/generate_code_node.py:37-51]() implements the core code generation logic with an iterative refinement system that validates generated code across four dimensions: syntax, execution, schema validation, and semantic equivalence.

### Class Structure

```mermaid
classDiagram
    class GenerateCodeNode {
        +llm_model: Any
        +verbose: bool
        +max_iterations: dict
        +output_schema: BaseModel
        +execute(state: dict) dict
        +overall_reasoning_loop(state: dict) dict
        +syntax_reasoning_loop(state: dict) dict
        +execution_reasoning_loop(state: dict) dict
        +validation_reasoning_loop(state: dict) dict
        +semantic_comparison_loop(state: dict) dict
        +syntax_check(code: str) tuple
        +create_sandbox_and_execute(code: str) tuple
        +validate_dict(data: dict, schema: dict) tuple
    }
    
    class BaseNode {
        +node_name: str
        +node_type: str
        +input: str
        +output: List~str~
        +logger: Logger
    }
    
    BaseNode <|-- GenerateCodeNode
```

**Sources:** [scrapegraphai/nodes/generate_code_node.py:37-92]()

### Reasoning State Structure

The node maintains a comprehensive `reasoning_state` [scrapegraphai/nodes/generate_code_node.py:127-138]() throughout the iterative refinement process:

| State Key | Type | Description |
|-----------|------|-------------|
| `user_input` | str | Original user prompt |
| `json_schema` | str | Simplified target schema |
| `initial_analysis` | str | Refined prompt from PromptRefinerNode |
| `html_code` | str | Reduced HTML for code generation |
| `html_analysis` | str | HTML structure analysis |
| `generated_code` | str | Current code iteration |
| `execution_result` | Any | Output from executing code |
| `reference_answer` | Any | Expected output from GenerateAnswerNode |
| `errors` | dict | Error lists for each validation type |
| `iteration` | int | Current overall iteration count |

**Sources:** [scrapegraphai/nodes/generate_code_node.py:127-138]()

---

## Iterative Refinement Process

The `GenerateCodeNode` employs a multi-stage validation system in `overall_reasoning_loop` [scrapegraphai/nodes/generate_code_node.py:145-204]() where each stage must pass before proceeding to the next.

### Overall Reasoning Loop

```mermaid
flowchart TD
    Start["Start:<br/>generate_initial_code()"]
    
    Syntax["syntax_reasoning_loop()<br/>Check syntax with ast.parse"]
    SyntaxOK{Syntax<br/>Valid?}
    
    Execution["execution_reasoning_loop()<br/>Execute in sandbox"]
    ExecOK{Execution<br/>Success?}
    
    Validation["validation_reasoning_loop()<br/>Validate against schema"]
    ValidOK{Schema<br/>Valid?}
    
    Semantic["semantic_comparison_loop()<br/>Compare with reference"]
    SemanticOK{Semantically<br/>Equivalent?}
    
    IncIter["iteration++"]
    MaxIter{iteration <<br/>max_overall?}
    
    Success["Success:<br/>Return validated code"]
    Failure["Failure:<br/>Raise RuntimeError"]
    
    Start --> Syntax
    Syntax --> SyntaxOK
    SyntaxOK -->|No| IncIter
    SyntaxOK -->|Yes| Execution
    
    Execution --> ExecOK
    ExecOK -->|No| IncIter
    ExecOK -->|Yes| Validation
    
    Validation --> ValidOK
    ValidOK -->|No| IncIter
    ValidOK -->|Yes| Semantic
    
    Semantic --> SemanticOK
    SemanticOK -->|No| IncIter
    SemanticOK -->|Yes| Success
    
    IncIter --> MaxIter
    MaxIter -->|Yes| Failure
    MaxIter -->|No| Syntax
```

**Sources:** [scrapegraphai/nodes/generate_code_node.py:160-204]()

### Stage 1: Syntax Validation

The `syntax_reasoning_loop` [scrapegraphai/nodes/generate_code_node.py:206-233]() uses the `syntax_check` method [scrapegraphai/nodes/generate_code_node.py:419-433]() which leverages Python's `ast` module to verify code correctness:

```python
def syntax_check(self, code):
    try:
        ast.parse(code)
        return True, "Syntax is correct."
    except SyntaxError as e:
        return False, f"Syntax error: {str(e)}"
```

When syntax errors are detected, the node uses `syntax_focused_analysis` [scrapegraphai/utils/code_error_analysis.py:106-157]() and `syntax_focused_code_generation` [scrapegraphai/utils/code_error_correction.py:86-137]() utility functions to regenerate code with LLM-guided fixes.

**Sources:** [scrapegraphai/nodes/generate_code_node.py:419-433](), [scrapegraphai/utils/code_error_analysis.py:106-157](), [scrapegraphai/utils/code_error_correction.py:86-137]()

### Stage 2: Execution Validation

The `execution_reasoning_loop` [scrapegraphai/nodes/generate_code_node.py:235-262]() runs code in `create_sandbox_and_execute` [scrapegraphai/nodes/generate_code_node.py:435-470]():

```python
def create_sandbox_and_execute(self, function_code):
    sandbox_globals = {
        "BeautifulSoup": BeautifulSoup,
        "re": re,
        "json": json,
        "__builtins__": __builtins__,
    }
    # ... exec logic ...
```

Failed execution triggers `execution_focused_analysis` [scrapegraphai/utils/code_error_analysis.py:159-207]() and `execution_focused_code_generation` [scrapegraphai/utils/code_error_correction.py:139-190]() to fix runtime errors.

**Sources:** [scrapegraphai/nodes/generate_code_node.py:435-470](), [scrapegraphai/utils/code_error_analysis.py:159-207](), [scrapegraphai/utils/code_error_correction.py:139-190]()

### Stage 3: Schema Validation

The `validation_reasoning_loop` [scrapegraphai/nodes/generate_code_node.py:264-296]() uses `validate_dict` [scrapegraphai/nodes/generate_code_node.py:472-489]() to ensure output structure compliance using `jsonschema.validate`.

Failed validation triggers `validation_focused_analysis` [scrapegraphai/utils/code_error_analysis.py:210-256]() and `validation_focused_code_generation` [scrapegraphai/utils/code_error_correction.py:192-243]().

**Sources:** [scrapegraphai/nodes/generate_code_node.py:472-489](), [scrapegraphai/utils/code_error_analysis.py:210-256](), [scrapegraphai/utils/code_error_correction.py:192-243]()

### Stage 4: Semantic Comparison

The `semantic_comparison_loop` [scrapegraphai/nodes/generate_code_node.py:298-333]() performs an LLM-based semantic comparison between generated output and the reference answer using `semantic_focused_analysis` [scrapegraphai/utils/code_error_analysis.py:259-306]() and `semantic_focused_code_generation` [scrapegraphai/utils/code_error_correction.py:246-302]().

**Sources:** [scrapegraphai/nodes/generate_code_node.py:298-333](), [scrapegraphai/utils/code_error_analysis.py:259-306](), [scrapegraphai/utils/code_error_correction.py:246-302]()

---

## Supporting Nodes

### PromptRefinerNode

The `PromptRefinerNode` [scrapegraphai/nodes/prompt_refiner_node.py:16-39]() creates explicit mappings between user requests and JSON schema fields. It uses `transform_schema` [scrapegraphai/nodes/prompt_refiner_node.py:82]() to simplify the Pydantic schema for the LLM and selects either `TEMPLATE_REFINER` or `TEMPLATE_REFINER_WITH_CONTEXT` [scrapegraphai/nodes/prompt_refiner_node.py:84-100]().

**Sources:** [scrapegraphai/nodes/prompt_refiner_node.py:16-108]()

### HtmlAnalyzerNode

The `HtmlAnalyzerNode` [scrapegraphai/nodes/html_analyzer_node.py:16-37]() performs targeted HTML analysis to identify relevant structures. It utilizes the `reduce_html` utility [scrapegraphai/nodes/html_analyzer_node.py:79-81]() to shrink the HTML size before processing it with `TEMPLATE_HTML_ANALYSIS` [scrapegraphai/nodes/html_analyzer_node.py:94-99]().

**Sources:** [scrapegraphai/nodes/html_analyzer_node.py:16-107]()

---

# Page: Multi-Source Scraping

# Multi-Source Scraping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ScrapegraphAI_cookbook.ipynb](examples/ScrapegraphAI_cookbook.ipynb)
- [examples/readme.md](examples/readme.md)
- [scrapegraphai/graphs/__init__.py](scrapegraphai/graphs/__init__.py)
- [scrapegraphai/graphs/csv_scraper_multi_graph.py](scrapegraphai/graphs/csv_scraper_multi_graph.py)
- [scrapegraphai/graphs/json_scraper_multi_graph.py](scrapegraphai/graphs/json_scraper_multi_graph.py)
- [scrapegraphai/graphs/script_creator_multi_graph.py](scrapegraphai/graphs/script_creator_multi_graph.py)
- [scrapegraphai/graphs/search_link_graph.py](scrapegraphai/graphs/search_link_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py](scrapegraphai/graphs/smart_scraper_multi_batch_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py](scrapegraphai/graphs/smart_scraper_multi_concat_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_graph.py](scrapegraphai/graphs/smart_scraper_multi_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py](scrapegraphai/graphs/smart_scraper_multi_lite_graph.py)
- [scrapegraphai/graphs/xml_scraper_multi_graph.py](scrapegraphai/graphs/xml_scraper_multi_graph.py)
- [scrapegraphai/nodes/__init__.py](scrapegraphai/nodes/__init__.py)
- [scrapegraphai/nodes/batch_generate_answer_node.py](scrapegraphai/nodes/batch_generate_answer_node.py)
- [scrapegraphai/utils/batch_api.py](scrapegraphai/utils/batch_api.py)
- [tests/Readme.md](tests/Readme.md)
- [tests/test_batch_api.py](tests/test_batch_api.py)
- [tests/test_json_scraper_multi_graph.py](tests/test_json_scraper_multi_graph.py)
- [tests/test_omni_search_graph.py](tests/test_omni_search_graph.py)
- [tests/test_script_creator_multi_graph.py](tests/test_script_creator_multi_graph.py)
- [tests/test_smart_scraper_multi_concat_graph.py](tests/test_smart_scraper_multi_concat_graph.py)

</details>



Multi-source scraping enables processing multiple URLs, files, or data sources in parallel using ScrapeGraphAI's graph-based architecture. This system provides specialized graph implementations that can handle lists of inputs, process them concurrently using asynchronous batching, and merge results using various strategies.

## Architecture Overview

Multi-source scraping is built around the `GraphIteratorNode`, which orchestrates the execution of single-source graphs across multiple inputs. The system follows a three-stage pipeline: iteration, processing, and result aggregation.

### Multi-Source Processing Flow

```mermaid
graph LR
    subgraph "Input Sources"
        URLs["List of URLs"]
        Files["List of Files"]
        Data["List of Data"]
    end
    
    subgraph "Graph Iteration"
        GIN["GraphIteratorNode"]
        SSG["SmartScraperGraph"]
        JSG["JSONScraperGraph"]
        CSG["CSVScraperGraph"]
    end
    
    subgraph "Result Processing"
        Results["Individual Results"]
        MAN["MergeAnswersNode"]
        CAN["ConcatAnswersNode"]
        CN["ConditionalNode"]
    end
    
    subgraph "Final Output"
        Answer["Merged Answer"]
        Concat["Concatenated Answer"]
    end
    
    URLs --> GIN
    Files --> GIN
    Data --> GIN
    
    GIN --> SSG
    GIN --> JSG
    GIN --> CSG
    
    SSG --> Results
    JSG --> Results
    CSG --> Results
    
    Results --> MAN
    Results --> CAN
    Results --> CN
    
    MAN --> Answer
    CAN --> Concat
    CN --> Answer
    CN --> Concat
```

**Sources:** [scrapegraphai/graphs/smart_scraper_multi_graph.py:72-98](), [scrapegraphai/nodes/graph_iterator_node.py:16-29](), [scrapegraphai/nodes/concat_answers_node.py:10-23]()

## Core Multi-Source Components

### GraphIteratorNode and Batch Processing

The `GraphIteratorNode` is the engine for parallel execution. It instantiates multiple instances of a specified graph and runs them concurrently using `asyncio` with semaphore-based rate limiting.

*   **Concurrency Control**: It uses a semaphore to limit the number of concurrent graph instances, controlled by the `batchsize` parameter in `node_config` (defaults to 16) [scrapegraphai/nodes/graph_iterator_node.py:13-13](), [scrapegraphai/nodes/graph_iterator_node.py:127-131]().
*   **Depth Management**: For each sub-graph instance created, it increments a `graph_depth` configuration value to track recursion levels [scrapegraphai/nodes/graph_iterator_node.py:117-121]().
*   **Execution**: It utilizes `asyncio.to_thread` to run the synchronous `graph.run()` methods of the sub-graphs without blocking the event loop [scrapegraphai/nodes/graph_iterator_node.py:129-131]().

**Sources:** [scrapegraphai/nodes/graph_iterator_node.py:16-147]()

### SmartScraperMultiGraph

The `SmartScraperMultiGraph` processes a list of URLs using individual `SmartScraperGraph` instances and merges the results using LLM-based consolidation.

```mermaid
graph TD
    subgraph "SmartScraperMultiGraph (Code Entity Space)"
        SSMG["SmartScraperMultiGraph class"]
        GIN1["GraphIteratorNode instance"]
        MAN1["MergeAnswersNode instance"]
        BG["BaseGraph"]
    end
    
    subgraph "Configuration & State"
        Config["self.copy_config"]
        Schema["self.copy_schema"]
        Prompt["user_prompt"]
        URLs["urls"]
    end
    
    SSMG -- "creates" --> BG
    BG -- "contains" --> GIN1
    BG -- "contains" --> MAN1
    
    Prompt & URLs -- "input to" --> GIN1
    GIN1 -- "generates" --> Results["results (List)"]
    Results -- "input to" --> MAN1
    MAN1 -- "outputs" --> Answer["answer (String)"]
    
    Config -- "passed to" --> GIN1
    Schema -- "passed to" --> GIN1
```

**Sources:** [scrapegraphai/graphs/smart_scraper_multi_graph.py:17-98](), [scrapegraphai/graphs/base_graph.py:18-64]()

### SmartScraperMultiConcatGraph

The `SmartScraperMultiConcatGraph` extends multi-source processing with a `ConditionalNode` to decide between merging (LLM-intensive) and concatenating (lightweight).

*   **Conditional Logic**: It evaluates the expression `len(results) > 2` [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:85-85]().
*   **True Path**: If more than 2 results exist, it uses `MergeAnswersNode` to consolidate data via LLM [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:109-109]().
*   **False Path**: If 2 or fewer results exist, it uses `ConcatAnswersNode` for simple structural merging [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:111-111]().

**Sources:** [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:22-115](), [scrapegraphai/nodes/conditional_node.py:12-34]()

## OpenAI Batch API Integration

The `SmartScraperMultiBatchGraph` is a specialized pipeline designed for high-volume scraping with significant cost savings (up to 50%) by utilizing the OpenAI Batch API. Unlike real-time graphs, this workflow separates data acquisition from answer generation to allow for bulk processing.

### Batch Processing Workflow

```mermaid
graph TD
    subgraph "Phase 1: Concurrent Fetch/Parse"
        GIN_B["GraphIteratorNode"]
        FP_G["_FetchParseOnlyGraph"]
    end

    subgraph "Phase 2 & 3: OpenAI Batch API"
        BGAN["BatchGenerateAnswerNode"]
        OAPI["OpenAI Batch API"]
    end

    subgraph "Phase 4: Consolidation"
        MAN_B["MergeAnswersNode"]
    end

    GIN_B -- "iterates" --> FP_G
    FP_G -- "output: parsed_docs" --> BGAN
    BGAN -- "submits/polls" --> OAPI
    OAPI -- "output: results" --> BGAN
    BGAN -- "output: results" --> MAN_B
    MAN_B -- "output: final_answer" --> End((Done))
```

*   **_FetchParseOnlyGraph**: An internal helper graph that executes `FetchNode` and `ParseNode` but skips LLM generation to prepare content for batching [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py:21-67]().
*   **BatchGenerateAnswerNode**: Collects all prompts from the parsed documents, submits a single batch request to OpenAI, and polls for completion based on `poll_interval` [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py:167-175]().
*   **Latency Trade-off**: While providing cost savings, this graph may take up to 24 hours to complete depending on OpenAI's batch queue [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py:85-86]().

**Sources:** [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py:75-197](), [scrapegraphai/nodes/batch_generate_answer_node.py:1-20]()

## Result Processing Strategies

### MergeAnswersNode
Uses LLM capabilities to intelligently combine results from multiple sources into a single response based on the original user prompt [scrapegraphai/nodes/merge_answers_node.py:1-20]().

### ConcatAnswersNode
Performs structural concatenation. If multiple answers are provided, it wraps them in a "products" dictionary with indexed keys (e.g., `item_1`, `item_2`) [scrapegraphai/nodes/concat_answers_node.py:38-39]().

### ConditionalNode
Determines the execution path by evaluating a condition against the graph state. It uses `simpleeval` to safely evaluate expressions like `len(results) > 2` [scrapegraphai/nodes/conditional_node.py:57-59](), [scrapegraphai/nodes/conditional_node.py:101-112]().

**Sources:** [scrapegraphai/nodes/concat_answers_node.py:10-73](), [scrapegraphai/nodes/conditional_node.py:12-84]()

## Specialized Multi-Source Graphs

ScrapeGraphAI provides specialized multi-source graphs for various data formats, all utilizing the `GraphIteratorNode` pattern:

| Graph Class | Iterated Sub-Graph | Input Key | Output Key |
| :--- | :--- | :--- | :--- |
| `JSONScraperMultiGraph` | `JSONScraperGraph` | `jsons` | `results` |
| `CSVScraperMultiGraph` | `CSVScraperGraph` | `jsons` | `results` |
| `XMLScraperMultiGraph` | `XMLScraperGraph` | `xmls` | `results` |
| `ScriptCreatorMultiGraph` | `ScriptCreatorGraph` | `urls` | `scripts` |
| `SmartScraperMultiLiteGraph` | `SmartScraperLiteGraph` | `urls` | `results` |

**Sources:** [scrapegraphai/graphs/json_scraper_multi_graph.py:65-91](), [scrapegraphai/graphs/csv_scraper_multi_graph.py:65-90](), [scrapegraphai/graphs/xml_scraper_multi_graph.py:63-89](), [scrapegraphai/graphs/script_creator_multi_graph.py:62-88](), [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py:1-50]()

## Implementation Details

### State and Data Flow

The `BaseGraph` manages the transition between nodes. For multi-source graphs, the `GraphIteratorNode` transforms a single input (list of sources) into multiple parallel executions.

*   **State Keys**: Input keys are typically a combination like `user_prompt & urls` [scrapegraphai/nodes/graph_iterator_node.py:71-71]().
*   **Deep Copy**: To prevent configuration leakage between parallel instances, `safe_deepcopy` is used during graph initialization [scrapegraphai/graphs/smart_scraper_multi_graph.py:59-60]().

**Sources:** [scrapegraphai/nodes/graph_iterator_node.py:81-147](), [scrapegraphai/graphs/base_graph.py:18-100](), [scrapegraphai/graphs/smart_scraper_multi_graph.py:51-62]()

---

# Page: Specialized Data Formats

# Specialized Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/csv_scraper_graph/ollama/csv_scraper_graph_multi_ollama.py](examples/csv_scraper_graph/ollama/csv_scraper_graph_multi_ollama.py)
- [examples/csv_scraper_graph/ollama/csv_scraper_ollama.py](examples/csv_scraper_graph/ollama/csv_scraper_ollama.py)
- [examples/csv_scraper_graph/openai/csv_scraper_graph_multi_openai.py](examples/csv_scraper_graph/openai/csv_scraper_graph_multi_openai.py)
- [examples/csv_scraper_graph/openai/csv_scraper_openai.py](examples/csv_scraper_graph/openai/csv_scraper_openai.py)
- [examples/markdownify/.env.example](examples/markdownify/.env.example)
- [examples/markdownify/readme.md](examples/markdownify/readme.md)
- [examples/smart_scraper_graph/.env.example](examples/smart_scraper_graph/.env.example)
- [scrapegraphai/graphs/csv_scraper_graph.py](scrapegraphai/graphs/csv_scraper_graph.py)
- [scrapegraphai/graphs/json_scraper_graph.py](scrapegraphai/graphs/json_scraper_graph.py)
- [scrapegraphai/graphs/markdownify_graph.py](scrapegraphai/graphs/markdownify_graph.py)
- [scrapegraphai/graphs/xml_scraper_graph.py](scrapegraphai/graphs/xml_scraper_graph.py)
- [scrapegraphai/models/xai.py](scrapegraphai/models/xai.py)
- [scrapegraphai/nodes/markdownify_node.py](scrapegraphai/nodes/markdownify_node.py)
- [scrapegraphai/utils/code_error_analysis.py](scrapegraphai/utils/code_error_analysis.py)
- [scrapegraphai/utils/code_error_correction.py](scrapegraphai/utils/code_error_correction.py)

</details>



## Purpose and Scope

This page documents ScrapeGraphAI's specialized graph types for handling data formats beyond standard HTML web scraping. The system provides dedicated processing pipelines for CSV, JSON, XML, and multimodal content, each optimized for their specific data characteristics. It also covers the `MarkdownifyGraph` for converting HTML to clean Markdown. These graphs extend the base `AbstractGraph` or `BaseGraph` classes and use format-specific nodes to process structured and semi-structured data.

## Specialized Data Format Overview

ScrapeGraphAI provides dedicated graph types for processing different data formats, each with optimized processing pipelines and specialized nodes.

1.  **CSV files**: Tabular data via `CSVScraperGraph` [scrapegraphai/graphs/csv_scraper_graph.py:14]() with `GenerateAnswerCSVNode`.
2.  **JSON files**: Hierarchical data via `JSONScraperGraph` [scrapegraphai/graphs/json_scraper_graph.py:14]().
3.  **XML files**: Markup data via `XMLScraperGraph` [scrapegraphai/graphs/xml_scraper_graph.py:14]().
4.  **Multimodal content**: Text + images via `OmniScraperGraph` using `ImageToTextNode`.
5.  **Audio output**: Text-to-speech via `SpeechGraph` with `TextToSpeechNode`.
6.  **Markdown conversion**: HTML-to-Markdown via `MarkdownifyGraph` [scrapegraphai/graphs/markdownify_graph.py:14]().
7.  **Script Generation**: Generating scraping code via `ScriptCreatorGraph`.

**Architecture: Format-Specific Graphs and Nodes**

Title: Format-Specific Graph and Node Relationships
```mermaid
graph TB
    subgraph "Graph Classes"
        CSV["CSVScraperGraph"]
        JSON["JSONScraperGraph"]
        XML["XMLScraperGraph"]
        MD["MarkdownifyGraph"]
    end
    
    subgraph "Format-Specific Nodes"
        CSVN["GenerateAnswerCSVNode"]
        MDN["MarkdownifyNode"]
    end
    
    subgraph "Standard Nodes"
        FETCH["FetchNode"]
        GAN["GenerateAnswerNode"]
    end
    
    CSV --> FETCH
    CSV --> CSVN
    
    JSON --> FETCH
    JSON --> GAN
    
    XML --> FETCH
    XML --> GAN
    
    MD --> FETCH
    MD --> MDN
```
Sources: [scrapegraphai/graphs/csv_scraper_graph.py:14](), [scrapegraphai/graphs/json_scraper_graph.py:14](), [scrapegraphai/graphs/xml_scraper_graph.py:14](), [scrapegraphai/graphs/markdownify_graph.py:14](), [scrapegraphai/nodes/markdownify_node.py:11]()

## CSV, JSON, and XML Processing

These graphs bypass complex HTML parsing to focus on structured data formats. They determine the input type (single file vs directory) based on the source extension during initialization.

### Implementation Patterns

| Graph Type | Input Key Selection | Primary Answer Node |
| :--- | :--- | :--- |
| `CSVScraperGraph` | `csv` or `csv_dir` [scrapegraphai/graphs/csv_scraper_graph.py:63]() | `GenerateAnswerCSVNode` [scrapegraphai/graphs/csv_scraper_graph.py:75]() |
| `JSONScraperGraph` | `json` or `json_dir` [scrapegraphai/graphs/json_scraper_graph.py:53]() | `GenerateAnswerNode` [scrapegraphai/graphs/json_scraper_graph.py:68]() |
| `XMLScraperGraph` | `xml` or `xml_dir` [scrapegraphai/graphs/xml_scraper_graph.py:55]() | `GenerateAnswerNode` [scrapegraphai/graphs/xml_scraper_graph.py:67]() |

The `CSVScraperGraph` specifically utilizes `GenerateAnswerCSVNode` which is optimized for tabular data context, while JSON and XML graphs leverage the standard `GenerateAnswerNode` after the `FetchNode` [scrapegraphai/nodes/fetch_node.py:11]() retrieves the raw content.

Sources: [scrapegraphai/graphs/csv_scraper_graph.py:14-103](), [scrapegraphai/graphs/json_scraper_graph.py:14-99](), [scrapegraphai/graphs/xml_scraper_graph.py:14-98]()

## MarkdownifyGraph

The `MarkdownifyGraph` [scrapegraphai/graphs/markdownify_graph.py:14]() is a utility graph designed to convert HTML content into clean Markdown format. Unlike scraper graphs, it does not typically use an LLM for extraction but focuses on format transformation via a specialized node.

### Data Flow
1.  **Fetch**: `FetchNode` retrieves HTML from a URL or accepts raw HTML via the `url | html` input pattern [scrapegraphai/graphs/markdownify_graph.py:44-48]().
2.  **Convert**: `MarkdownifyNode` [scrapegraphai/nodes/markdownify_node.py:11]() uses the `convert_to_md` utility [scrapegraphai/nodes/markdownify_node.py:7]() to transform the content into the final markdown string.

Title: MarkdownifyGraph Execution Flow
```mermaid
graph LR
    subgraph "MarkdownifyGraph Implementation"
        START["execute(initial_state)"] --> FN["FetchNode"]
        FN -- "html_content" --> MN["MarkdownifyNode"]
        MN -- "markdown" --> EXIT["Final State"]
    end
    
    subgraph "Code Entities"
        MN -- "calls" --> CMD["convert_to_md()"]
    end
```
Sources: [scrapegraphai/graphs/markdownify_graph.py:14-81](), [scrapegraphai/nodes/markdownify_node.py:11-67]()

## Error Analysis and Correction Utilities

When generating code or processing complex formats, ScrapeGraphAI provides robust utilities to analyze and correct errors. These are heavily used in code generation workflows.

### Error Analysis Utilities
- **Syntax Analysis**: `syntax_focused_analysis` uses `TEMPLATE_SYNTAX_ANALYSIS` to identify structural code errors [scrapegraphai/utils/code_error_analysis.py:106-156]().
- **Execution Analysis**: `execution_focused_analysis` evaluates runtime errors by comparing the generated code against the provided HTML context [scrapegraphai/utils/code_error_analysis.py:159-207]().
- **Validation Analysis**: `validation_focused_analysis` checks if the output matches a specific JSON schema [scrapegraphai/utils/code_error_analysis.py:210-261]().

### Code Correction
The correction utilities take the analysis results and use an LLM to generate improved code:
- **Syntax Correction**: `syntax_focused_code_generation` [scrapegraphai/utils/code_error_correction.py:86-137]().
- **Execution Correction**: `execution_focused_code_generation` [scrapegraphai/utils/code_error_correction.py:139-189]().

Title: Error Handling and Code Correction Pipeline
```mermaid
graph TD
    subgraph "Analysis Layer"
        SFA["syntax_focused_analysis()"]
        EFA["execution_focused_analysis()"]
        VFA["validation_focused_analysis()"]
    end

    subgraph "Correction Layer"
        SCG["syntax_focused_code_generation()"]
        ECG["execution_focused_code_generation()"]
        VCG["validation_focused_code_generation()"]
    end

    subgraph "Prompts Registry"
        T_SYN["TEMPLATE_SYNTAX_ANALYSIS"]
        T_EXE["TEMPLATE_EXECUTION_ANALYSIS"]
        T_VAL["TEMPLATE_VALIDATION_ANALYSIS"]
    end

    SFA --> T_SYN
    EFA --> T_EXE
    VFA --> T_VAL

    SCG -- "Requires Analysis" --> SFA
    ECG -- "Requires Analysis" --> EFA
    VCG -- "Requires Analysis" --> VFA
```
Sources: [scrapegraphai/utils/code_error_analysis.py:1-261](), [scrapegraphai/utils/code_error_correction.py:1-240]()

## Provider-Specific Implementations

Some specialized formats or models require specific configuration wrappers. For example, the `XAI` class [scrapegraphai/models/xai.py:8]() provides a wrapper for xAI's Grok models. It ensures OpenAI compatibility by mapping `api_key` to `openai_api_key` and setting the base URL to `https://api.x.ai/v1` [scrapegraphai/models/xai.py:19-21]().

Sources: [scrapegraphai/models/xai.py:8-23]()

---

# Page: RAG & Vector Storage

# RAG & Vector Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/force_mode.py](examples/extras/force_mode.py)
- [examples/extras/proxy_rotation.py](examples/extras/proxy_rotation.py)
- [examples/extras/rag_caching.py](examples/extras/rag_caching.py)
- [examples/extras/slow_mo.py](examples/extras/slow_mo.py)
- [scrapegraphai/graphs/depth_search_graph.py](scrapegraphai/graphs/depth_search_graph.py)
- [scrapegraphai/nodes/description_node.py](scrapegraphai/nodes/description_node.py)
- [scrapegraphai/nodes/fetch_node_level_k.py](scrapegraphai/nodes/fetch_node_level_k.py)
- [scrapegraphai/nodes/get_probable_tags_node.py](scrapegraphai/nodes/get_probable_tags_node.py)
- [scrapegraphai/nodes/image_to_text_node.py](scrapegraphai/nodes/image_to_text_node.py)
- [scrapegraphai/nodes/parse_node.py](scrapegraphai/nodes/parse_node.py)
- [scrapegraphai/nodes/rag_node.py](scrapegraphai/nodes/rag_node.py)
- [scrapegraphai/nodes/text_to_speech_node.py](scrapegraphai/nodes/text_to_speech_node.py)

</details>



## Purpose and Scope

This document covers the Retrieval-Augmented Generation (RAG) implementation in ScrapeGraphAI. The framework leverages vector storage to process large documents that exceed LLM context windows by embedding content into a vector database and retrieving only relevant segments. This section details the `RAGNode`, its integration with `Qdrant`, embedding strategies, and specialized graphs like `DepthSearchGraph` that utilize recursive crawling alongside RAG.

For information about content chunking strategies used before RAG storage, see [Content Parsing (3.4)](). For general LLM integration patterns, see [LLM Integration (2.3)]().

## Overview

The RAG system solves the problem of processing arbitrarily large HTML or document content. Instead of truncating content, the `RAGNode` stores document chunks in a vector database (`Qdrant`) and retrieves contextually relevant portions during the answer generation phase.

**Key capabilities:**
- **Recursive Depth Search**: Integration with `FetchNodeLevelK` for multi-level link traversal and content aggregation [scrapegraphai/nodes/fetch_node_level_k.py:97-98]().
- **Flexible Storage**: Support for in-memory, local persistent, and Docker-based Qdrant instances [scrapegraphai/nodes/rag_node.py:54-61]().
- **Embedding Support**: Integration with OpenAI embeddings and support for custom embedder models [scrapegraphai/nodes/rag_node.py:66-88]().
- **Summarization Pipeline**: Use of `DescriptionNode` to summarize chunks before vectorization [scrapegraphai/nodes/description_node.py:54-70]().

### RAG System Architecture & Code Entities

The following diagram bridges the logical RAG workflow with the specific code entities responsible for each step.

"RAG System Entity Mapping"
```mermaid
graph TB
    subgraph "Data Acquisition & Prep"
        F["FetchNodeLevelK"]
        P["ParseNodeDepthK"]
        D["DescriptionNode"]
    end
    
    subgraph "Vector Storage Layer"
        RN["RAGNode"]
        QC["QdrantClient"]
    end
    
    subgraph "Generation Layer"
        GAN["GenerateAnswerNodeKLevel"]
    end

    F -- "docs" --> P
    P -- "docs" --> D
    D -- "docs (summarized)" --> RN
    RN -- "vectorial_db" --> GAN
    
    subgraph "Natural Language Space"
        UP["user_prompt"]
        ANS["final_answer"]
    end

    UP --> GAN
    GAN --> ANS

    style RN stroke-width:4px
    style QC stroke-width:4px
```
Sources: [scrapegraphai/graphs/depth_search_graph.py:75-141](), [scrapegraphai/nodes/rag_node.py:10-106]()

## RAGNode Implementation

The `RAGNode` class is the primary interface for vector storage operations. It handles client initialization, document embedding, and upserting data into `Qdrant`.

### Initialization and Configuration
The node is configured via `node_config`, which determines the database connection and the embedding model to be used.

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm_model` | `BaseLanguageModel` | LLM used for potential query processing [scrapegraphai/nodes/rag_node.py:37]() |
| `embedder_model` | `Optional` | Custom embedding model instance [scrapegraphai/nodes/rag_node.py:38]() |
| `client_type` | `str` | Selection between `memory`, `local_db`, or `image` [scrapegraphai/nodes/rag_node.py:54-61]() |

### Qdrant Integration
The node dynamically imports `qdrant_client` to minimize dependencies for non-RAG workflows [scrapegraphai/nodes/rag_node.py:46-52]().

```python
# From scrapegraphai/nodes/rag_node.py:54-61
if self.node_config.get("client_type") in ["memory", None]:
    client = QdrantClient(":memory:")
elif self.node_config.get("client_type") == "local_db":
    client = QdrantClient(path="path/to/db")
elif self.node_config.get("client_type") == "image":
    client = QdrantClient(url="http://localhost:6333")
```
Sources: [scrapegraphai/nodes/rag_node.py:10-61]()

## Embedding Strategies

ScrapeGraphAI supports two primary embedding paths within the `RAGNode`.

### 1. Manual OpenAI Embeddings
If `embeddings` is present in the state, the node uses the OpenAI API to generate vectors for each document [scrapegraphai/nodes/rag_node.py:66-88]().
- **Collection Name**: `"collection"` [scrapegraphai/nodes/rag_node.py:89]()
- **Vector Size**: 1536 (Standard for OpenAI) [scrapegraphai/nodes/rag_node.py:94]()
- **Distance Metric**: `Distance.COSINE` [scrapegraphai/nodes/rag_node.py:95]()

### 2. Qdrant Auto-Embedding
If no explicit embedding config is found, the node utilizes Qdrant's internal document handling [scrapegraphai/nodes/rag_node.py:103]().
- **Collection Name**: `"vectorial_collection"` [scrapegraphai/nodes/rag_node.py:103]()
- **Method**: `client.add(documents=docs, ids=ids)` [scrapegraphai/nodes/rag_node.py:103]()

Sources: [scrapegraphai/nodes/rag_node.py:66-106]()

## DepthSearchGraph Workflow

The `DepthSearchGraph` is a specialized pipeline designed for deep crawling and RAG-based extraction. It combines recursive fetching with vector storage to answer complex queries from multiple nested pages.

### Graph Composition
The graph orchestrates five distinct nodes to move from a URL to a synthesized answer [scrapegraphai/graphs/depth_search_graph.py:126-141]():

1.  **FetchNodeLevelK**: Traverses hyperlinks up to a specified `depth` [scrapegraphai/nodes/fetch_node_level_k.py:66]().
2.  **ParseNodeDepthK**: Cleans and prepares the multi-page content [scrapegraphai/graphs/depth_search_graph.py:89-93]().
3.  **DescriptionNode**: Uses an LLM to generate summaries for each chunk, reducing noise before vectorization [scrapegraphai/nodes/description_node.py:54-70]().
4.  **RAGNode**: Indexes the summaries into the vector database [scrapegraphai/graphs/depth_search_graph.py:105-113]().
5.  **GenerateAnswerNodeKLevel**: Performs similarity search on the vector DB and merges results.

### Data Flow Diagram

"DepthSearchGraph Execution Flow"
```mermaid
sequenceDiagram
    participant State as "State Dictionary"
    participant F as "FetchNodeLevelK"
    participant D as "DescriptionNode"
    participant R as "RAGNode"
    participant Q as "QdrantClient"

    State->>F: url, depth
    F-->>State: docs (list of page content)
    State->>D: docs
    D->>D: LLM Batch Processing (Summarization)
    D-->>State: docs (with 'summary' field)
    State->>R: docs
    R->>Q: upsert vectors
    R-->>State: vectorial_db (client instance)
```
Sources: [scrapegraphai/graphs/depth_search_graph.py:75-141](), [scrapegraphai/nodes/description_node.py:47-72](), [scrapegraphai/nodes/rag_node.py:43-106]()

## Document Chunking and Preparation

The preparation of data for RAG is handled primarily by `ParseNode` and `DescriptionNode`.

### Chunking Logic
`ParseNode` splits documents based on the `chunk_size` provided in the configuration [scrapegraphai/nodes/parse_node.py:147](). It uses `split_text_into_chunks` to ensure segments stay within context windows, often subtracting a buffer for prompts [scrapegraphai/nodes/parse_node.py:183-186]().

### Summarization for RAG
`DescriptionNode` iterates through document chunks and uses `DESCRIPTION_NODE_PROMPT` to create concise summaries [scrapegraphai/nodes/description_node.py:54-62](). These summaries are then used as the primary text for vector indexing in the `RAGNode` [scrapegraphai/nodes/rag_node.py:63]().

```python
# From scrapegraphai/nodes/description_node.py:54-62
for i, chunk in enumerate(
    tqdm(docs, desc="Processing chunks", disable=not self.verbose)
):
    prompt = PromptTemplate(
        template=DESCRIPTION_NODE_PROMPT,
        partial_variables={"content": chunk.get("document")},
    )
    chain_name = f"chunk{i + 1}"
    chains_dict[chain_name] = prompt | self.llm_model
```
Sources: [scrapegraphai/nodes/parse_node.py:183-208](), [scrapegraphai/nodes/description_node.py:52-70]()

## Recursive Crawling with FetchNodeLevelK

The `FetchNodeLevelK` enables the RAG system to ingest content from an entire web neighborhood rather than a single page.

- **Depth Control**: The `depth` attribute determines how many levels of links to follow [scrapegraphai/nodes/fetch_node_level_k.py:66]().
- **Link Extraction**: It uses `BeautifulSoup` to find all `<a>` tags [scrapegraphai/nodes/fetch_node_level_k.py:160-163]().
- **Filtering**: Supports `only_inside_links` to restrict the crawl to the same domain as the source [scrapegraphai/nodes/fetch_node_level_k.py:67-69]().
- **Multi-Backend**: Can use `ChromiumLoader`, `browser_base`, or `scrape_do` for fetching [scrapegraphai/nodes/fetch_node_level_k.py:117-147]().

Sources: [scrapegraphai/nodes/fetch_node_level_k.py:15-163]()

---

# Page: Conditional Logic & Control Flow

# Conditional Logic & Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/cond_smartscraper_usage.py](examples/extras/cond_smartscraper_usage.py)
- [scrapegraphai/graphs/base_graph.py](scrapegraphai/graphs/base_graph.py)
- [scrapegraphai/graphs/csv_scraper_multi_graph.py](scrapegraphai/graphs/csv_scraper_multi_graph.py)
- [scrapegraphai/graphs/json_scraper_multi_graph.py](scrapegraphai/graphs/json_scraper_multi_graph.py)
- [scrapegraphai/graphs/script_creator_graph.py](scrapegraphai/graphs/script_creator_graph.py)
- [scrapegraphai/graphs/script_creator_multi_graph.py](scrapegraphai/graphs/script_creator_multi_graph.py)
- [scrapegraphai/graphs/search_link_graph.py](scrapegraphai/graphs/search_link_graph.py)
- [scrapegraphai/graphs/smart_scraper_graph.py](scrapegraphai/graphs/smart_scraper_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py](scrapegraphai/graphs/smart_scraper_multi_concat_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_graph.py](scrapegraphai/graphs/smart_scraper_multi_graph.py)
- [scrapegraphai/graphs/speech_graph.py](scrapegraphai/graphs/speech_graph.py)
- [scrapegraphai/graphs/xml_scraper_multi_graph.py](scrapegraphai/graphs/xml_scraper_multi_graph.py)
- [scrapegraphai/nodes/conditional_node.py](scrapegraphai/nodes/conditional_node.py)
- [scrapegraphai/nodes/graph_iterator_node.py](scrapegraphai/nodes/graph_iterator_node.py)

</details>



This page documents the control flow mechanisms in ScrapeGraphAI that enable dynamic execution paths and parallel processing. The framework provides specialized node types for advanced workflow control: `ConditionalNode` for branching logic based on state evaluation, and `GraphIteratorNode` for parallel execution of multiple graph instances. It also covers specialized nodes like `SearchLinkNode` and `SearchLinksWithContext` used in link-discovery workflows.

## Overview

ScrapeGraphAI supports primary control flow patterns beyond sequential execution:

| Control Flow Type | Node Class | Primary Use Case |
|------------------|------------|------------------|
| **Conditional Branching** | `ConditionalNode` | Choose execution path based on state conditions |
| **Parallel Iteration** | `GraphIteratorNode` | Execute graph instances concurrently across multiple sources |
| **Link Discovery** | `SearchLinkNode` | Filter and extract navigable links from content |
| **Reattempt Logic** | `ConditionalNode` | Re-run generation if the answer is missing or "NA" |

Both mechanisms integrate with the standard graph execution engine in `BaseGraph`, which handles edge routing and state management.

**Sources:** [scrapegraphai/nodes/conditional_node.py:1-112](), [scrapegraphai/nodes/graph_iterator_node.py:1-147](), [scrapegraphai/graphs/base_graph.py:65-125]()

## ConditionalNode Architecture

### Core Concept

`ConditionalNode` extends `BaseNode` to provide branching logic. Unlike standard nodes with a single successor, conditional nodes evaluate a condition against the current state and return the name of the next node to execute [scrapegraphai/nodes/conditional_node.py:12-24]().

```mermaid
graph TB
    Input["State Input"]
    Cond["ConditionalNode<br/>node_type: 'conditional_node'<br/>key_name: 'answer'<br/>condition: 'not answer or answer==\"NA\"'"]
    TrueNode["TruePathNode<br/>(e.g., GenerateAnswerNode)"]
    FalseNode["FalsePathNode<br/>(e.g., ConcatNode)"]
    
    Input --> Cond
    Cond -->|"Condition True"| TrueNode
    Cond -->|"Condition False"| FalseNode
```

**Sources:** [scrapegraphai/nodes/conditional_node.py:12-35](), [scrapegraphai/graphs/smart_scraper_graph.py:133-141]()

### Implementation Details

The `ConditionalNode` implements condition evaluation through two mechanisms:
1. **Simple Key Presence Check**: Default behavior checks if `key_name` exists in state and is non-empty [scrapegraphai/nodes/conditional_node.py:78-79]().
2. **Expression Evaluation**: Custom conditions using Python expressions via `simpleeval` [scrapegraphai/nodes/conditional_node.py:102-108](). It includes built-in support for `len()` [scrapegraphai/nodes/conditional_node.py:59]().

```mermaid
classDiagram
    class BaseNode {
        +node_name: str
        +node_type: str
        +execute(state: dict)
    }
    
    class ConditionalNode {
        +key_name: str
        +true_node_name: str
        +false_node_name: str
        +condition: Optional[str]
        +eval_instance: EvalWithCompoundTypes
        +execute(state: dict)
        +_evaluate_condition(state: dict, condition: str)
    }
    
    BaseNode <|-- ConditionalNode
```

**Sources:** [scrapegraphai/nodes/conditional_node.py:12-59]()

### Integration with BaseGraph

`BaseGraph` provides special handling for conditional nodes during construction. The `_set_conditional_node_edges` method validates that exactly two edges are created out of this node [scrapegraphai/graphs/base_graph.py:100-115]().

```mermaid
sequenceDiagram
    participant BG as BaseGraph
    participant CN as ConditionalNode
    
    BG->>BG: _set_conditional_node_edges()
    loop For each node in self.nodes
        alt node.node_type == "conditional_node"
            BG->>BG: Find outgoing edges in raw_edges
            BG->>CN: Set true_node_name (outgoing_edges[0])
            BG->>CN: Set false_node_name (outgoing_edges[1])
        end
    end
```

**Sources:** [scrapegraphai/graphs/base_graph.py:100-125]()

## GraphIteratorNode Architecture

### Core Concept

`GraphIteratorNode` enables parallel execution of multiple graph instances. It creates as many graph instances as the number of elements in the input list (usually URLs) and executes them concurrently [scrapegraphai/nodes/graph_iterator_node.py:16-20]().

```mermaid
graph TB
    GIN["GraphIteratorNode<br/>batchsize: 16"]
    
    subgraph "Parallel Execution Space"
        G1["SmartScraperGraph<br/>source: url[0]"]
        G2["SmartScraperGraph<br/>source: url[1]"]
        GN["SmartScraperGraph<br/>source: url[n]"]
    end
    
    Semaphore["asyncio.Semaphore(batchsize)"]
    Results["Aggregated Results List"]
    
    GIN --> Semaphore
    Semaphore --> G1
    Semaphore --> G2
    Semaphore --> GN
    G1 & G2 & GN --> Results
```

**Sources:** [scrapegraphai/nodes/graph_iterator_node.py:16-45](), [scrapegraphai/nodes/graph_iterator_node.py:127-147]()

### Implementation Details

The node uses `asyncio.Semaphore` to regulate concurrency based on a `batchsize` (default 16) [scrapegraphai/nodes/graph_iterator_node.py:13-63](). It wraps the synchronous `graph.run()` call in `asyncio.to_thread()` to avoid blocking the event loop [scrapegraphai/nodes/graph_iterator_node.py:131](). It also increments `graph_depth` for each child instance to track recursion [scrapegraphai/nodes/graph_iterator_node.py:118-121]().

**Sources:** [scrapegraphai/nodes/graph_iterator_node.py:104-147]()

## Complex Workflow Patterns

### SearchLinkGraph Logic

The `SearchLinkGraph` utilizes either `SearchLinkNode` or `SearchLinksWithContext` to extract links from a webpage [scrapegraphai/graphs/search_link_graph.py:65-83](). 

- **SearchLinkNode**: Used when `llm_style` is not set. It filters links based on `filter_config` [scrapegraphai/graphs/search_link_graph.py:75-83]().
- **SearchLinksWithContext**: Used when `llm_style` is `(True, None)`, providing LLM-driven link extraction [scrapegraphai/graphs/search_link_graph.py:66-73]().

**Sources:** [scrapegraphai/graphs/search_link_graph.py:46-90]()

### Reattempt Logic in SmartScraperGraph

If `reattempt` is enabled in the configuration, `SmartScraperGraph` injects a `ConditionalNode` after the first `GenerateAnswerNode`. If the answer is missing or "NA", it routes to a second `GenerateAnswerNode` with `REGEN_ADDITIONAL_INFO` prompts [scrapegraphai/graphs/smart_scraper_graph.py:132-150]().

```mermaid
graph LR
    GA1["GenerateAnswerNode"]
    Cond["ConditionalNode<br/>(answer == 'NA'?)"]
    GA2["GenerateAnswerNode<br/>(Regen)"]
    End["Graph Output"]
    
    GA1 --> Cond
    Cond -->|True| GA2
    Cond -->|False| End
    GA2 --> End
```

**Sources:** [scrapegraphai/graphs/smart_scraper_graph.py:132-150](), [scrapegraphai/graphs/smart_scraper_graph.py:202-205]()

### Multi-Source Concatenation

`SmartScraperMultiConcatGraph` demonstrates complex branching by combining `GraphIteratorNode` with a `ConditionalNode` to decide between merging or concatenating results [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:61-115]().

| Condition | Node Executed | Action |
|-----------|---------------|--------|
| `len(results) > 2` | `MergeAnswersNode` | LLM-based merging of multiple answers [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:85-93](). |
| `len(results) <= 2` | `ConcatAnswersNode` | Simple string concatenation of results [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:95-97](). |

**Sources:** [scrapegraphai/graphs/smart_scraper_multi_concat_graph.py:81-115]()

---

# Page: Multi-Modal Processing

# Multi-Modal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [examples/extras/Savedscreenshots/test_image.jpeg](examples/extras/Savedscreenshots/test_image.jpeg)
- [examples/extras/screenshot_scaping.py](examples/extras/screenshot_scaping.py)
- [scrapegraphai/graphs/code_generator_graph.py](scrapegraphai/graphs/code_generator_graph.py)
- [scrapegraphai/graphs/document_scraper_graph.py](scrapegraphai/graphs/document_scraper_graph.py)
- [scrapegraphai/graphs/omni_scraper_graph.py](scrapegraphai/graphs/omni_scraper_graph.py)
- [scrapegraphai/graphs/screenshot_scraper_graph.py](scrapegraphai/graphs/screenshot_scraper_graph.py)
- [scrapegraphai/graphs/smart_scraper_lite_graph.py](scrapegraphai/graphs/smart_scraper_lite_graph.py)
- [scrapegraphai/integrations/burr_bridge.py](scrapegraphai/integrations/burr_bridge.py)
- [scrapegraphai/nodes/fetch_screen_node.py](scrapegraphai/nodes/fetch_screen_node.py)
- [scrapegraphai/nodes/generate_answer_from_image_node.py](scrapegraphai/nodes/generate_answer_from_image_node.py)
- [scrapegraphai/nodes/get_probable_tags_node.py](scrapegraphai/nodes/get_probable_tags_node.py)
- [scrapegraphai/nodes/image_to_text_node.py](scrapegraphai/nodes/image_to_text_node.py)
- [scrapegraphai/nodes/parse_node.py](scrapegraphai/nodes/parse_node.py)
- [scrapegraphai/nodes/rag_node.py](scrapegraphai/nodes/rag_node.py)
- [scrapegraphai/nodes/text_to_speech_node.py](scrapegraphai/nodes/text_to_speech_node.py)
- [scrapegraphai/prompts/description_node_prompts.py](scrapegraphai/prompts/description_node_prompts.py)
- [scrapegraphai/utils/data_export.py](scrapegraphai/utils/data_export.py)
- [scrapegraphai/utils/screenshot_scraping/__init__.py](scrapegraphai/utils/screenshot_scraping/__init__.py)
- [scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py](scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py)
- [scrapegraphai/utils/screenshot_scraping/text_detection.py](scrapegraphai/utils/screenshot_scraping/text_detection.py)
- [tests/graphs/screenshot_scraper_test.py](tests/graphs/screenshot_scraper_test.py)

</details>



## Purpose and Scope

This document covers ScrapeGraphAI's multi-modal processing capabilities, which enable the framework to work with data beyond plain text. Multi-modal processing includes extracting information from images, generating audio from text, and orchestrating workflows that combine text, image, and audio modalities. These capabilities extend the core scraping functionality to handle rich media content and screenshot-based extraction commonly found on modern web pages.

For basic text-based scraping, see [Smart Scraper Graph](#3.1). For code generation capabilities, see [Code Generation](#4.1). For RAG-based processing, see [RAG & Vector Storage](#4.4).

---

## Multi-Modal Node Types

ScrapeGraphAI provides specialized nodes and graphs for multi-modal processing:

| Component | Modality | Purpose | Primary Use Case |
|-----------|----------|---------|------------------|
| `ImageToTextNode` | Image → Text | Describes images using vision LLMs | Extract information from screenshots, charts, diagrams |
| `GenerateAnswerFromImageNode` | Screenshot → Text | Analyzes screenshots via OpenAI API | Visual-first data extraction from page renders |
| `TextToSpeechNode` | Text → Audio | Converts text to speech | Generate audio summaries, accessibility |
| `OmniScraperGraph` | Text + Image → Text | Scrapes with image understanding | Comprehensive content extraction including visuals |
| `ScreenshotScraperGraph` | Visual → Text | Scrapes based on page screenshots | Scraping complex JS-heavy or canvas-based sites |

**Sources:** [scrapegraphai/nodes/image_to_text_node.py:12-26](), [scrapegraphai/nodes/text_to_speech_node.py:10-23](), [scrapegraphai/graphs/omni_scraper_graph.py:15-47](), [scrapegraphai/nodes/generate_answer_from_image_node.py:14-18](), [scrapegraphai/graphs/screenshot_scraper_graph.py:14-33]()

---

## Image to Text Processing

### ImageToTextNode

The `ImageToTextNode` uses vision-capable LLMs to generate textual descriptions of images. This node extracts image URLs from the state, invokes a vision model with each image, and returns descriptions that can be incorporated into downstream processing.

#### Node Architecture

```mermaid
graph TB
    State["State Dictionary"]
    ImageNode["ImageToTextNode"]
    VisionLLM["Vision-Capable LLM<br/>(OpenAI GPT-4o, etc.)"]
    Output["Updated State<br/>img_desc: [descriptions]"]
    
    State -->|"img_urls: [url1, url2, ...]"| ImageNode
    ImageNode -->|"HumanMessage with<br/>image_url content"| VisionLLM
    VisionLLM -->|"Text description"| ImageNode
    ImageNode --> Output
    
    subgraph "ImageToTextNode Configuration"
        MaxImages["max_images: 5"]
        LLMModel["llm_model: Vision model"]
        Verbose["verbose: bool"]
    end
    
    ImageNode -.-> MaxImages
    ImageNode -.-> LLMModel
    ImageNode -.-> Verbose
```

**Sources:** [scrapegraphai/nodes/image_to_text_node.py:12-88]()

#### Implementation Details

The `ImageToTextNode` class [scrapegraphai/nodes/image_to_text_node.py:12-35]() inherits from `BaseNode` and implements the following logic:

1. **Input Processing**: Reads `img_urls` from state (can be string or list) [scrapegraphai/nodes/image_to_text_node.py:60-63]().
2. **Image Limit**: Processes up to `max_images` (default: 5) to control costs [scrapegraphai/nodes/image_to_text_node.py:41-71]().
3. **Vision Model Invocation**: Creates `HumanMessage` with both text prompt and image URL [scrapegraphai/nodes/image_to_text_node.py:73-82]().
4. **Error Handling**: Catches incompatible formats or model failures gracefully [scrapegraphai/nodes/image_to_text_node.py:83-84]().
5. **Output**: Returns list of text descriptions in `img_desc` key [scrapegraphai/nodes/image_to_text_node.py:87]().

```python
# Key execution pattern from ImageToTextNode.execute()
message = HumanMessage(
    content=[
        {"type": "text", "text": "Describe the provided image."},
        {
            "type": "image_url",
            "image_url": {"url": url},
        },
    ]
)
text_answer = self.llm_model.invoke([message]).content
```

**Sources:** [scrapegraphai/nodes/image_to_text_node.py:73-82]()

---

## Screenshot-Based Scraping

### GenerateAnswerFromImageNode

The `GenerateAnswerFromImageNode` is designed to analyze screenshots taken during the fetching phase. Unlike standard scraping which parses HTML, this node processes the visual representation of the page using OpenAI's vision models.

#### Screenshot Processing Flow

```mermaid
graph TD
    State["state['screenshots']"]
    GAFIN["GenerateAnswerFromImageNode"]
    AsyncProc["process_image (Async)"]
    OpenAI["OpenAI API<br/>gpt-4o / gpt-4o-mini"]
    Consolidation["Consolidate Analyses"]
    FinalState["state['answer']"]

    State --> GAFIN
    GAFIN -->|"Parallel Tasks"| AsyncProc
    AsyncProc -->|"Base64 Image + Prompt"| OpenAI
    OpenAI -->|"Text Analysis"| AsyncProc
    AsyncProc --> Consolidation
    Consolidation --> FinalState
```

**Sources:** [scrapegraphai/nodes/generate_answer_from_image_node.py:14-110]()

#### Implementation Details

1. **Model Validation**: Specifically checks for OpenAI vision-capable models like `gpt-4o`, `gpt-4o-mini`, and `gpt-4-turbo` [scrapegraphai/nodes/generate_answer_from_image_node.py:79-89]().
2. **Asynchronous Execution**: Uses `aiohttp` and `asyncio.gather` to process multiple screenshots in parallel [scrapegraphai/nodes/generate_answer_from_image_node.py:93-104]().
3. **Base64 Encoding**: Encodes raw image bytes into base64 strings for the OpenAI payload [scrapegraphai/nodes/generate_answer_from_image_node.py:33-50]().
4. **Result Consolidation**: Joins individual image analyses into a single consolidated string stored in the state [scrapegraphai/nodes/generate_answer_from_image_node.py:106-108]().

**Sources:** [scrapegraphai/nodes/generate_answer_from_image_node.py:29-110]()

### ScreenshotScraperGraph

The `ScreenshotScraperGraph` provides a high-level interface for visual-first scraping. It uses `FetchScreenNode` to capture page renders and `GenerateAnswerFromImageNode` to interpret them.

```mermaid
graph LR
    FSN["FetchScreenNode"]
    GAFIN["GenerateAnswerFromImageNode"]
    
    FSN -- "screenshots" --> GAFIN
```

**Sources:** [scrapegraphai/graphs/screenshot_scraper_graph.py:51-69]()

---

## Text to Speech Processing

### TextToSpeechNode

The `TextToSpeechNode` converts text content into audio format using text-to-speech (TTS) models. This enables audio delivery of scraped content.

#### Node Architecture

```mermaid
graph TB
    State["State Dictionary"]
    TTSNode["TextToSpeechNode"]
    TTSModel["TTS Model client"]
    Output["Updated State<br/>audio: bytes"]
    
    State -->|"answer: {key: value}"| TTSNode
    TTSNode -->|"Extract text value"| TTSNode
    TTSNode -->|"text2translate"| TTSModel
    TTSModel -->|"Audio bytes"| TTSNode
    TTSNode --> Output
```

**Sources:** [scrapegraphai/nodes/text_to_speech_node.py:10-67]()

#### Implementation Details

The `TextToSpeechNode` retrieves text from the state (typically from `answer`) [scrapegraphai/nodes/text_to_speech_node.py:58-60](). It extracts the string value from dictionary-structured answers using `str(next(iter(input_data[0].values())))` [scrapegraphai/nodes/text_to_speech_node.py:62]() and calls `tts_model.run()` to generate audio bytes [scrapegraphai/nodes/text_to_speech_node.py:64]().

**Sources:** [scrapegraphai/nodes/text_to_speech_node.py:58-67]()

---

## OmniScraperGraph

`OmniScraperGraph` is a comprehensive pipeline that extracts both textual content and images, generates descriptions for images using vision models, and synthesizes a final answer.

#### Graph Structure

```mermaid
graph TB
    User["User Input<br/>prompt + source"]
    
    FetchNode["FetchNode<br/>input: url | local_dir<br/>output: [doc]"]
    ParseNode["ParseNode<br/>input: doc & url<br/>output: [parsed_doc, link_urls, img_urls]"]
    ImageNode["ImageToTextNode<br/>input: img_urls<br/>output: [img_desc]"]
    GenNode["GenerateAnswerOmniNode<br/>input: prompt + doc + img_desc<br/>output: [answer]"]
    
    User --> FetchNode
    FetchNode --> ParseNode
    ParseNode --> ImageNode
    ImageNode --> GenNode
    
    subgraph "scrapegraphai/graphs/omni_scraper_graph.py"
        FetchNode
        ParseNode
        ImageNode
        GenNode
    end
```

**Sources:** [scrapegraphai/graphs/omni_scraper_graph.py:62-122]()

The `ParseNode` in this graph is configured with `parse_urls=True` to extract `img_urls` [scrapegraphai/graphs/omni_scraper_graph.py:84](). These URLs are then passed to `ImageToTextNode` which uses `OpenAIImageToText` [scrapegraphai/graphs/omni_scraper_graph.py:93-94]().

---

## Specialized Processing Utilities

### Screenshot Preparation
ScrapeGraphAI includes utilities for capturing and preparing screenshots for processing, supporting both automated capture and manual area selection.

| Function | File | Purpose |
|----------|------|---------|
| `take_screenshot` | `screenshot_preparation.py` | Uses Playwright to capture a full-page JPEG [scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py:15-41]() |
| `select_area_with_opencv` | `screenshot_preparation.py` | Interactive area selection using OpenCV [scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py:44-134]() |
| `select_area_with_ipywidget` | `screenshot_preparation.py` | Notebook-friendly selection using ipywidgets [scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py:137-215]() |

**Sources:** [scrapegraphai/utils/screenshot_scraping/screenshot_preparation.py:15-215]()

### Code Generation Modality
The `CodeGeneratorGraph` represents a unique modality where the output is executable Python code rather than data. It uses a specialized chain to refine prompts and analyze HTML structure before generating code [scrapegraphai/graphs/code_generator_graph.py:154-172]().

**Sources:** [scrapegraphai/graphs/code_generator_graph.py:22-56](), [scrapegraphai/graphs/code_generator_graph.py:134-152]()

---

# Page: Customization & Extension

# Customization & Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scrapegraphai/builders/graph_builder.py](scrapegraphai/builders/graph_builder.py)
- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/search_node_with_context.py](scrapegraphai/nodes/search_node_with_context.py)
- [scrapegraphai/prompts/__init__.py](scrapegraphai/prompts/__init__.py)
- [scrapegraphai/prompts/robots_node_prompts.py](scrapegraphai/prompts/robots_node_prompts.py)
- [scrapegraphai/prompts/search_internet_node_prompts.py](scrapegraphai/prompts/search_internet_node_prompts.py)
- [scrapegraphai/prompts/search_link_node_prompts.py](scrapegraphai/prompts/search_link_node_prompts.py)
- [scrapegraphai/prompts/search_node_with_context_prompts.py](scrapegraphai/prompts/search_node_with_context_prompts.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



## Purpose and Scope

This page documents the extension points and customization mechanisms available in ScrapeGraphAI. The framework is designed to be highly extensible, allowing developers to create custom graph pipelines, implement specialized nodes, integrate new LLM providers, and modify system behavior through configuration.

For detailed implementation guides, see:
- Creating custom graph classes: [Creating Custom Graphs](#5.1)
- Implementing custom nodes: [Creating Custom Nodes](#5.2)
- Customizing prompts: [Prompt Engineering](#5.3)
- Using and extending utilities: [Utility Functions](#5.4)

This page provides an architectural overview of extension mechanisms and integration patterns.

---

## Extension Points Architecture

The framework provides four primary extension points, each operating at different abstraction levels:

```mermaid
graph TB
    User["Developer/User"]
    
    subgraph "Extension Layer"
        CustomGraph["Custom Graph Classes<br/>Extend AbstractGraph"]
        CustomNode["Custom Node Classes<br/>Extend BaseNode"]
        CustomLLM["Custom LLM Wrappers<br/>Provider Integration"]
        CustomPrompt["Custom Prompts<br/>Template Modification"]
    end
    
    subgraph "Core Framework"
        AbstractGraph["AbstractGraph<br/>scrapegraphai/graphs/abstract_graph.py"]
        BaseNode["BaseNode<br/>scrapegraphai/nodes/base_node.py"]
        LLMRegistry["models_tokens.py<br/>LLM Model Registry"]
        BaseGraph["BaseGraph<br/>Execution Engine"]
    end
    
    subgraph "Configuration Layer"
        GraphConfig["graph_config dict<br/>llm, verbose, headless, etc"]
        NodeConfig["node_config dict<br/>Per-node parameters"]
    end
    
    User --> CustomGraph
    User --> CustomNode
    User --> CustomLLM
    User --> CustomPrompt
    User --> GraphConfig
    User --> NodeConfig
    
    CustomGraph --> AbstractGraph
    CustomNode --> BaseNode
    CustomLLM --> LLMRegistry
    CustomPrompt -.-> CustomNode
    
    AbstractGraph --> BaseGraph
    AbstractGraph --> LLMRegistry
    BaseGraph --> BaseNode
```

**Primary Extension Mechanisms:**

| Extension Point | Abstraction Level | Key Method/Attribute | Use Case |
|----------------|-------------------|---------------------|----------|
| Custom Graphs | High | `_create_graph()` | Define new workflow patterns |
| Custom Nodes | Medium | `execute(state)` | Implement processing logic |
| Custom LLM Providers | Low | `_create_llm()` | Integrate new APIs |
| Prompt Templates | Low | String templates | Modify LLM instructions |
| Configuration | Runtime | `config` dict | Adjust behavior parameters |

**Sources:** [scrapegraphai/nodes/base_node.py:12-82](), [scrapegraphai/builders/graph_builder.py:54-81]()

---

## Custom Graph Development Overview

Graphs define the high-level workflow structure by composing nodes into directed acyclic graphs (DAGs). Custom graphs typically extend `AbstractGraph` to leverage built-in LLM configuration and parameter distribution.

### Dynamic Graph Construction

The `GraphBuilder` tool allows for dynamic construction of graphs from natural language prompts. It interprets a user's intent and maps it to available nodes described in `nodes_metadata` [scrapegraphai/builders/graph_builder.py:13-17]().

**GraphBuilder Workflow:**

```mermaid
graph LR
    UserPrompt["User Prompt<br/>'Scrape prices from X'"] --> GB["GraphBuilder<br/>scrapegraphai/builders/graph_builder.py"]
    NodesMeta["nodes_metadata<br/>scrapegraphai/helpers/nodes_metadata.py"] --> GB
    GB --> LLMChain["create_extraction_chain<br/>langchain_classic.chains"]
    LLMChain --> JSONConfig["JSON Graph Config<br/>Nodes & Edges"]
    JSONConfig --> Graphviz["Graphviz Visualization<br/>convert_json_to_graphviz"]
```

The `GraphBuilder` utilizes an extraction chain [scrapegraphai/builders/graph_builder.py:99-124]() to process the `prompt` and generate a schema-compliant graph configuration.

**Sources:** [scrapegraphai/builders/graph_builder.py:13-181](), [scrapegraphai/builders/graph_builder.py:99-124]()

---

## Custom Node Development Overview

Nodes are the atomic processing units that execute specific tasks within a graph. All nodes extend `BaseNode` and implement the `execute()` method.

### BaseNode Interface

```mermaid
classDiagram
    class BaseNode {
        <<abstract>>
        +str node_name
        +str node_type
        +str input
        +List~str~ output
        +int min_input_len
        +dict node_config
        +Logger logger
        +__init__(node_name, node_type, input, output, min_input_len, node_config)
        +execute(state)* dict
        +update_config(params, overwrite)
        +get_input_keys(state) List~str~
        #_validate_input_keys(input_keys)
        #_parse_input_keys(state, expression) List~str~
    }
    
    class SearchLinksWithContext {
        +execute(state) dict
    }
    
    BaseNode <|-- SearchLinksWithContext
```

### Node Implementation Pattern

Every custom node must:

1. **Inherit from BaseNode** - `class YourNode(BaseNode)` [scrapegraphai/nodes/base_node.py:12]().
2. **Call super().__init__()** - Initialize base attributes, ensuring `node_type` is either 'node' or 'conditional_node' [scrapegraphai/nodes/base_node.py:48-68]().
3. **Implement execute(state)** - Process data and return updated state [scrapegraphai/nodes/base_node.py:71-82]().
4. **Read from state** - Use `get_input_keys(state)` to retrieve required data based on the boolean input expression [scrapegraphai/nodes/base_node.py:98-117]().

The `input` parameter supports boolean expressions (e.g., `"user_input & (relevant_chunks | document)"`) handled by `_parse_input_keys` [scrapegraphai/nodes/base_node.py:136-235]().

**Sources:** [scrapegraphai/nodes/base_node.py:12-235](), [scrapegraphai/nodes/search_node_with_context.py:18-44]()

---

## Prompt Engineering & Templates

The framework uses a modular prompt system. Templates are stored as string constants and injected with context at runtime.

### Template Categories
- **Answer Generation**: Templates like `TEMPLATE_CHUNKS` and `TEMPLATE_MERGE` [scrapegraphai/prompts/__init__.py:20-28]().
- **Code Generation**: Specialized templates for syntax and semantic analysis [scrapegraphai/prompts/__init__.py:29-40]().
- **Search & Navigation**: Templates for generating queries and finding links [scrapegraphai/prompts/search_internet_node_prompts.py:5-16]().

For example, `SearchLinksWithContext` dynamically selects between `TEMPLATE_SEARCH_WITH_CONTEXT_CHUNKS` and `TEMPLATE_SEARCH_WITH_CONTEXT_NO_CHUNKS` based on the input document size [scrapegraphai/nodes/search_node_with_context.py:80-101]().

**Sources:** [scrapegraphai/prompts/__init__.py:1-109](), [scrapegraphai/nodes/search_node_with_context.py:80-103]()

---

## Utility Functions

ScrapeGraphAI provides a suite of utilities to assist in data transformation and cleanup:

| Utility | Purpose | File Path |
|---------|---------|-----------|
| `convert_to_md` | Converts HTML content to Markdown for LLM consumption | [scrapegraphai/utils/convert_to_md.py:8-32]() |
| `parse_expression` | Evaluates complex boolean logic for state key selection | [scrapegraphai/utils/parse_state_keys.py:8-103]() |
| `save_audio_from_bytes` | Saves raw audio data from TTS nodes to disk | [scrapegraphai/utils/save_audio_from_bytes.py:9-28]() |

**Sources:** [scrapegraphai/utils/convert_to_md.py:8-32](), [scrapegraphai/utils/parse_state_keys.py:8-103]()

---

## Next Steps

For detailed implementation guides:
- **[Creating Custom Graphs](#5.1)** - Step-by-step graph creation with examples.
- **[Creating Custom Nodes](#5.2)** - Complete node implementation patterns.
- **[Prompt Engineering](#5.3)** - Optimizing LLM prompts for better results.
- **[Utility Functions](#5.4)** - Using and extending helper utilities.

---

# Page: Creating Custom Graphs

# Creating Custom Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scrapegraphai/builders/graph_builder.py](scrapegraphai/builders/graph_builder.py)
- [scrapegraphai/graphs/abstract_graph.py](scrapegraphai/graphs/abstract_graph.py)
- [scrapegraphai/graphs/base_graph.py](scrapegraphai/graphs/base_graph.py)
- [scrapegraphai/helpers/models_tokens.py](scrapegraphai/helpers/models_tokens.py)
- [scrapegraphai/models/__init__.py](scrapegraphai/models/__init__.py)
- [scrapegraphai/nodes/conditional_node.py](scrapegraphai/nodes/conditional_node.py)
- [scrapegraphai/nodes/graph_iterator_node.py](scrapegraphai/nodes/graph_iterator_node.py)

</details>



Custom graphs in ScrapeGraphAI are created by extending the `AbstractGraph` base class. This allows developers to define specialized scraping workflows by composing nodes into a directed graph structure that processes data through a series of transformations.

All graph implementations inherit from `AbstractGraph`, which provides LLM initialization, configuration management, and a standardized execution interface. Custom graphs must implement the abstract method `_create_graph()` and typically override `run()`.

## AbstractGraph Base Class

The `AbstractGraph` class serves as the foundation for all graph types in ScrapeGraphAI. It handles common initialization tasks and provides a consistent interface for graph execution.

### AbstractGraph Class Structure

```mermaid
classDiagram
    class AbstractGraph {
        <<abstract>>
        +str prompt
        +str source
        +dict config
        +BaseModel schema
        +object llm_model
        +bool verbose
        +bool headless
        +BaseGraph graph
        +dict final_state
        +list execution_info
        +__init__(prompt, config, source, schema)
        +_create_llm(llm_config) object
        +_create_graph()* BaseGraph
        +run()* str
        +set_common_params(params, overwrite)
    }
    
    class SmartScraperLiteGraph {
        +str input_key
        +_create_graph() BaseGraph
        +run() str
    }
    
    class SmartScraperMultiLiteGraph {
        +dict copy_config
        +BaseModel copy_schema
        +_create_graph() BaseGraph
        +run() str
    }
    
    AbstractGraph <|-- SmartScraperLiteGraph
    AbstractGraph <|-- SmartScraperMultiLiteGraph
```

Sources: [scrapegraphai/graphs/abstract_graph.py:27-106](), [scrapegraphai/graphs/smart_scraper_lite_graph.py:14-104](), [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py:17-105]()

### AbstractGraph Initialization

The `AbstractGraph.__init__` method performs several key initialization tasks:

| Task | Method | Purpose |
|------|--------|---------|
| LLM Creation | `_create_llm()` | Instantiates language model from config using `init_chat_model` or custom wrappers like `DeepSeek` or `Nvidia`. |
| Graph Construction | `_create_graph()` | Builds node graph (implemented by subclasses). |
| Common Parameter Setup | `set_common_params()` | Distributes shared config (headless, verbose, etc.) to all nodes via `node.update_config`. |
| Burr Integration | Burr configuration setup | Optional execution tracking and visualization via Burr integration. |

Sources: [scrapegraphai/graphs/abstract_graph.py:56-106](), [scrapegraphai/graphs/abstract_graph.py:110-120](), [scrapegraphai/graphs/abstract_graph.py:121-178]()

## Basic Custom Graph Pattern

Creating a custom graph requires implementing the abstract method `_create_graph()` and defining the execution logic in `run()`.

### Custom Graph Implementation Workflow

```mermaid
flowchart TD
    UserCode["Custom Graph Class"] --> ExtendsAbstract["extends AbstractGraph"]
    ExtendsAbstract --> ImplementInit["__init__(prompt, source, config, schema)"]
    ExtendsAbstract --> ImplementCreate["_create_graph() -> BaseGraph"]
    ExtendsAbstract --> ImplementRun["run() -> str"]
    
    ImplementInit --> CallSuper["super().__init__(prompt, config, source, schema)"]
    CallSuper --> CustomSetup["Set specific instance attributes"]
    
    ImplementCreate --> CreateNodes["Instantiate Node Objects (FetchNode, ParseNode, etc.)"]
    CreateNodes --> DefineEdges["Define Edge Tuples (NodeA, NodeB)"]
    DefineEdges --> ReturnBaseGraph["return BaseGraph(nodes, edges, entry_point)"]
    
    ImplementRun --> SetupInputs["inputs = {'user_prompt': self.prompt, ...}"]
    SetupInputs --> Execute["self.final_state, self.execution_info = self.graph.execute(inputs)"]
    Execute --> ExtractResult["return self.final_state.get('answer')"]
```

Sources: [scrapegraphai/graphs/smart_scraper_lite_graph.py:42-104](), [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py:51-105]()

### Manual Graph Composition

A graph can be built manually by instantiating `BaseGraph` and connecting nodes. The `BaseGraph` constructor requires a list of nodes, a list of edge tuples, and an entry point.

```python
# define the nodes
fetch_node = FetchNode(input="url | local_dir", output=["doc"], ...)
parse_node = ParseNode(input="doc", output=["parsed_doc"], ...)
generate_answer_node = GenerateAnswerNode(input="user_prompt & parsed_doc", output=["answer"], ...)

# Create the graph
graph = BaseGraph(
    nodes=[fetch_node, parse_node, generate_answer_node],
    edges=[
        (fetch_node, parse_node),
        (parse_node, generate_answer_node),
    ],
    entry_point=fetch_node,
)
```

Sources: [scrapegraphai/graphs/base_graph.py:18-64](), [scrapegraphai/graphs/base_graph.py:83-98]()

## Conditional Logic and Iteration

Custom graphs can implement complex control flows using specialized nodes.

### Conditional Branching
The `ConditionalNode` allows the graph to branch based on state values. It evaluates a `condition` string or checks for the presence of a `key_name`. The `BaseGraph` class automatically maps these to `true_node_name` and `false_node_name` during initialization.

Sources: [scrapegraphai/nodes/conditional_node.py:12-34](), [scrapegraphai/graphs/base_graph.py:100-125]()

### Parallel Execution
The `GraphIteratorNode` allows running multiple graph instances in parallel. It uses an `asyncio.Semaphore` to control the `batchsize` of concurrent executions.

Sources: [scrapegraphai/nodes/graph_iterator_node.py:16-39](), [scrapegraphai/nodes/graph_iterator_node.py:127-143]()

## GraphBuilder for Dynamic Construction

`GraphBuilder` is a tool that uses an LLM to automatically generate graph configurations from natural language prompts. It maps user requirements to available node metadata defined in `nodes_metadata`.

### GraphBuilder Workflow

```mermaid
flowchart TD
    UserPrompt["Natural Language Prompt"] --> GB["GraphBuilder (scrapegraphai.builders.graph_builder.GraphBuilder)"]
    GB --> NodeMeta["nodes_metadata (scrapegraphai.helpers.nodes_metadata)"]
    GB --> ExtractionChain["create_extraction_chain (langchain_classic.chains)"]
    ExtractionChain --> JSONConfig["JSON Graph Configuration"]
    JSONConfig --> Graphviz["convert_json_to_graphviz()"]
```

Sources: [scrapegraphai/builders/graph_builder.py:13-134](), [scrapegraphai/builders/graph_builder.py:137-181]()

### Node Metadata and Descriptions

`GraphBuilder` generates a description of available nodes using `nodes_metadata` to inform the LLM's selection process. It creates an extraction chain using a specific prompt template that outlines node capabilities and arguments.

Sources: [scrapegraphai/builders/graph_builder.py:83-97](), [scrapegraphai/builders/graph_builder.py:108-124]()

## Implementing run()

The `run()` method orchestrates the execution by preparing inputs and calling `BaseGraph.execute()`.

### Execution Logic Pattern

1.  **Input Preparation**: Map graph instance variables to the dictionary required by the entry point node.
2.  **Execution**: Call `self.graph.execute(inputs)`.
3.  **State Extraction**: Retrieve the desired output from `self.final_state`.

Sources: [scrapegraphai/graphs/smart_scraper_multi_lite_graph.py:95-105](), [scrapegraphai/graphs/smart_scraper_lite_graph.py:92-103]()

## Configuration and Token Management

`AbstractGraph` automatically handles token limits for various LLM providers, which is critical for configuring nodes like `ParseNode`.

### Token Registry

The framework maintains a registry of context window sizes for providers such as OpenAI, Google GenAI, Anthropic, and Ollama in `models_tokens.py`. This `model_token` value is passed to nodes to ensure content chunking stays within model limits.

Sources: [scrapegraphai/helpers/models_tokens.py:5-217](), [scrapegraphai/graphs/abstract_graph.py:180-210]()

### Common Parameter Distribution

The `set_common_params` method ensures that configuration updates (like `llm_model`, `headless`, and `timeout`) are propagated to every node in the graph:

```python
def set_common_params(self, params: dict, overwrite=False):
    for node in self.graph.nodes:
        node.update_config(params, overwrite)
```

Sources: [scrapegraphai/graphs/abstract_graph.py:110-120]()

---

# Page: Creating Custom Nodes

# Creating Custom Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/graphs/__init__.py](scrapegraphai/graphs/__init__.py)
- [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py](scrapegraphai/graphs/smart_scraper_multi_batch_graph.py)
- [scrapegraphai/helpers/nodes_metadata.py](scrapegraphai/helpers/nodes_metadata.py)
- [scrapegraphai/nodes/__init__.py](scrapegraphai/nodes/__init__.py)
- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/batch_generate_answer_node.py](scrapegraphai/nodes/batch_generate_answer_node.py)
- [scrapegraphai/utils/batch_api.py](scrapegraphai/utils/batch_api.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [tests/test_batch_api.py](tests/test_batch_api.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



This document provides a comprehensive guide for creating custom processing nodes and extending the node system in ScrapeGraphAI. Custom nodes allow developers to implement specialized processing logic that can be integrated into the graph-based scraping pipeline.

For information about the overall graph architecture, see [Graph System](2.1). For details on graph creation and composition, see [Creating Custom Graphs](5.1).

## BaseNode Architecture

All nodes in ScrapeGraphAI inherit from the `BaseNode` abstract class, which defines the fundamental interface and behavior for processing components in the graph system [scrapegraphai/nodes/base_node.py:12-12]().

### Core Node Structure

```mermaid
classDiagram
    class BaseNode {
        <<abstract>>
        +str node_name
        +str node_type
        +str input
        +List[str] output
        +int min_input_len
        +dict node_config
        +Logger logger
        +__init__(node_name, node_type, input, output, min_input_len, node_config)
        +execute(state)* dict
        +get_input_keys(state) List[str]
        +update_config(params, overwrite) void
        +_parse_input_keys(state, expression) List[str]
        +_validate_input_keys(input_keys) void
    }
    
    class FetchNode {
        +execute(state) dict
    }
    
    class ParseNode {
        +execute(state) dict
    }
    
    class GenerateAnswerNode {
        +execute(state) dict
    }
    
    class BatchGenerateAnswerNode {
        +execute(state) dict
    }
    
    BaseNode <|-- FetchNode
    BaseNode <|-- ParseNode
    BaseNode <|-- GenerateAnswerNode
    BaseNode <|-- BatchGenerateAnswerNode
```

**Sources:** [scrapegraphai/nodes/base_node.py:12-82](), [scrapegraphai/nodes/__init__.py:39-77](), [scrapegraphai/nodes/batch_generate_answer_node.py:32-65]()

### Node Type System

The node system supports two primary node types defined in the `node_type` parameter during initialization [scrapegraphai/nodes/base_node.py:64-68]():

| Node Type | Purpose | Validation |
|-----------|---------|------------|
| `"node"` | Standard processing node | Standard input/output validation |
| `"conditional_node"` | Conditional branching node | Special conditional logic validation |

**Sources:** [scrapegraphai/nodes/base_node.py:64-68](), [scrapegraphai/helpers/nodes_metadata.py:60-69]()

## Creating Custom Nodes

### Basic Node Implementation

To create a custom node, inherit from `BaseNode` and implement the required `execute` method [scrapegraphai/nodes/base_node.py:70-82]().

```python
from scrapegraphai.nodes import BaseNode
from typing import List, Optional

class MyCustomNode(BaseNode):
    def __init__(self, input: str, output: List[str], node_config: Optional[dict] = None):
        super().__init__(
            node_name="MyCustomNode",
            node_type="node", 
            input=input,
            output=output,
            min_input_len=1,
            node_config=node_config
        )
    
    def execute(self, state: dict) -> dict:
        # Get input data using the input key parsing system
        input_keys = self.get_input_keys(state)
        
        # Custom logic here...
        
        # Update state with output
        state.update({self.output[0]: "result"})
        return state
```

### Node Initialization Pattern

The standard initialization pattern follows these conventions:

```mermaid
flowchart TD
    A["Node Constructor (__init__)"] --> B["Call super().__init__"]
    B --> C["Set node_name, node_type, input, output"]
    C --> D["Initialize node_config and logger"]
    D --> E["Custom Attribute Initialization"]
    
    B --> F["scrapegraphai/nodes/base_node.py:48-68"]
```

**Sources:** [scrapegraphai/nodes/base_node.py:48-68]()

## Node Input/Output System

### Input Key Expression Parsing

The input system uses boolean expressions to specify which state keys are required. This is handled by `_parse_input_keys` [scrapegraphai/nodes/base_node.py:136-151]() and the utility `parse_expression` [scrapegraphai/utils/parse_state_keys.py:8-34]().

```mermaid
flowchart LR
    A["Input Expression"] --> B["parse_expression()"]
    B --> C["Logic Evaluation (&, |, Parentheses)"]
    C --> D["Return Matching State Keys"]
    
    subgraph "Logic Examples"
    E["'user_input & document'"]
    F["'parsed_doc | document'"]
    G["'user_input & (chunks | doc)'"]
    end
    
    B --- H["scrapegraphai/utils/parse_state_keys.py"]
```

**Sources:** [scrapegraphai/nodes/base_node.py:98-118](), [scrapegraphai/utils/parse_state_keys.py:8-103]()

### State Management Pattern

Nodes receive the entire graph `state` as a dictionary, modify it, and return the updated dictionary [scrapegraphai/nodes/base_node.py:71-82]().

| Action | Method/Mechanism | File Reference |
|------------|-------------|----------------|
| **Retrieve Inputs** | `get_input_keys(state)` | [scrapegraphai/nodes/base_node.py:98]() |
| **Validate Inputs** | `_validate_input_keys(keys)` | [scrapegraphai/nodes/base_node.py:119]() |
| **Modify State** | `state.update({key: val})` | [scrapegraphai/nodes/base_node.py:39-45]() |

## Configuration and State Management

### Node Configuration Pattern

Nodes can be dynamically reconfigured using `update_config`, which updates both the `node_config` dictionary and instance attributes [scrapegraphai/nodes/base_node.py:84-97]().

```python
# Updates node_config and self.llm_model if present
node.update_config({"llm_model": new_model}, overwrite=True)
```

### Common State Keys

While custom nodes can define any keys, the framework uses several standard keys documented in metadata [scrapegraphai/helpers/nodes_metadata.py:5-84]():

| Key | Used By | Purpose |
|-----|------|---------|
| `user_input` | `SearchInternetNode`, `GenerateAnswerNode` | The initial user query |
| `url` | `FetchNode`, `SearchInternetNode` | Target URL for scraping |
| `document` | `FetchNode`, `ParseNode`, `RAGNode` | Raw content (HTML/text) |
| `parsed_document`| `ParseNode`, `GenerateAnswerNode` | Cleaned/structured data |
| `relevant_chunks`| `RAGNode` | Context retrieved for LLM |
| `answer` | `GenerateAnswerNode` | Final output of the graph |

**Sources:** [scrapegraphai/helpers/nodes_metadata.py:5-84]()

## Implementation Utilities

When creating custom nodes, developers can leverage existing utility functions:

*   **Content Conversion**: `convert_to_md` for turning HTML into Markdown [scrapegraphai/utils/convert_to_md.py:8-32]().
*   **Audio Handling**: `save_audio_from_bytes` for nodes interacting with Text-to-Speech [scrapegraphai/utils/save_audio_from_bytes.py:9-28]().
*   **Expression Parsing**: `parse_expression` for complex state key requirements [scrapegraphai/utils/parse_state_keys.py:8-103]().
*   **Batch Operations**: `BatchRequest` and `create_batch` for nodes requiring asynchronous LLM batching [scrapegraphai/utils/batch_api.py:29-164]().

## Integration with Node Registry

To make a custom node available within the library's ecosystem, it should be exposed via the `nodes` module [scrapegraphai/nodes/__init__.py:1-77]().

| Category | Key Nodes for Reference |
|----------|-------------|
| **Core** | `BaseNode`, `ConditionalNode` [scrapegraphai/nodes/__init__.py:39-41]() |
| **Data Acquisition** | `FetchNode`, `FetchScreenNode` [scrapegraphai/nodes/__init__.py:43-45]() |
| **Processing** | `ParseNode`, `MarkdownifyNode` [scrapegraphai/nodes/__init__.py:46-50]() |
| **AI Generation** | `GenerateAnswerNode`, `BatchGenerateAnswerNode` [scrapegraphai/nodes/__init__.py:57-58]() |

**Sources:** [scrapegraphai/nodes/__init__.py:1-77]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/nodes/search_node_with_context.py](scrapegraphai/nodes/search_node_with_context.py)
- [scrapegraphai/prompts/__init__.py](scrapegraphai/prompts/__init__.py)
- [scrapegraphai/prompts/generate_answer_node_csv_prompts.py](scrapegraphai/prompts/generate_answer_node_csv_prompts.py)
- [scrapegraphai/prompts/generate_answer_node_omni_prompts.py](scrapegraphai/prompts/generate_answer_node_omni_prompts.py)
- [scrapegraphai/prompts/generate_answer_node_pdf_prompts.py](scrapegraphai/prompts/generate_answer_node_pdf_prompts.py)
- [scrapegraphai/prompts/generate_answer_node_prompts.py](scrapegraphai/prompts/generate_answer_node_prompts.py)
- [scrapegraphai/prompts/generate_code_node_prompts.py](scrapegraphai/prompts/generate_code_node_prompts.py)
- [scrapegraphai/prompts/get_probable_tags_node_prompts.py](scrapegraphai/prompts/get_probable_tags_node_prompts.py)
- [scrapegraphai/prompts/html_analyzer_node_prompts.py](scrapegraphai/prompts/html_analyzer_node_prompts.py)
- [scrapegraphai/prompts/merge_answer_node_prompts.py](scrapegraphai/prompts/merge_answer_node_prompts.py)
- [scrapegraphai/prompts/prompt_refiner_node_prompts.py](scrapegraphai/prompts/prompt_refiner_node_prompts.py)
- [scrapegraphai/prompts/reasoning_node_prompts.py](scrapegraphai/prompts/reasoning_node_prompts.py)
- [scrapegraphai/prompts/robots_node_prompts.py](scrapegraphai/prompts/robots_node_prompts.py)
- [scrapegraphai/prompts/search_internet_node_prompts.py](scrapegraphai/prompts/search_internet_node_prompts.py)
- [scrapegraphai/prompts/search_link_node_prompts.py](scrapegraphai/prompts/search_link_node_prompts.py)
- [scrapegraphai/prompts/search_node_with_context_prompts.py](scrapegraphai/prompts/search_node_with_context_prompts.py)
- [scrapegraphai/utils/cleanup_code.py](scrapegraphai/utils/cleanup_code.py)
- [scrapegraphai/utils/dict_content_compare.py](scrapegraphai/utils/dict_content_compare.py)

</details>



## Purpose and Scope

This page documents the prompt engineering patterns, techniques, and infrastructure used throughout ScrapeGraphAI to guide LLM behavior for web scraping tasks. It covers template-based prompt construction, schema-aware prompting, context injection mechanisms, and specialized templates for different file formats and reasoning tasks.

For information about creating custom nodes that leverage these prompting patterns, see [Creating Custom Nodes](5.2). For details on how LLMs are invoked with these prompts, see [LLM Integration](2.3).

---

## Core Prompt Engineering Concepts

ScrapeGraphAI employs a **template-based prompting system** where pre-defined prompt templates are dynamically populated with runtime data. This approach provides consistency, maintainability, and optimal LLM performance across different scraping scenarios.

### Template-Based Architecture

All prompt templates are centralized in the `scrapegraphai/prompts/` module and imported into nodes as needed. Each template is a string constant with placeholder variables that get replaced during execution.

**Key template categories in `scrapegraphai/prompts/__init__.py`:**

| Category | Key Templates | Source Node |
|----------|---------------|-------------|
| **Standard Web** | `TEMPLATE_CHUNKS`, `TEMPLATE_NO_CHUNKS`, `TEMPLATE_MERGE` | `GenerateAnswerNode` |
| **Markdown** | `TEMPLATE_CHUNKS_MD`, `TEMPLATE_NO_CHUNKS_MD`, `TEMPLATE_MERGE_MD` | `GenerateAnswerNode` |
| **CSV** | `TEMPLATE_CHUKS_CSV`, `TEMPLATE_NO_CHUKS_CSV`, `TEMPLATE_MERGE_CSV` | `GenerateAnswerCSVNode` |
| **PDF** | `TEMPLATE_CHUNKS_PDF`, `TEMPLATE_NO_CHUNKS_PDF`, `TEMPLATE_MERGE_PDF` | `GenerateAnswerPDFNode` |
| **Omni (Vision)** | `TEMPLATE_CHUNKS_OMNI`, `TEMPLATE_MERGE_OMNI` | `GenerateAnswerOmniNode` |
| **Reasoning** | `TEMPLATE_REASONING`, `TEMPLATE_REASONING_WITH_CONTEXT` | `ReasoningNode` |

**Sources:** [scrapegraphai/prompts/__init__.py:5-56](), [scrapegraphai/prompts/generate_answer_node_prompts.py:5-88]()

---

## Prompt Construction Workflow

The following diagram illustrates how prompts are constructed from templates and runtime state, bridging the gap between natural language requirements and the code entities that process them.

### Prompt Construction Data Flow
```mermaid
graph TB
    State["State Dictionary<br/>(user_prompt, doc, etc)"]
    
    subgraph "Template Space"
        T_MD["TEMPLATE_NO_CHUNKS_MD"]
        T_HTML["TEMPLATE_NO_CHUNKS"]
        T_CSV["TEMPLATE_NO_CHUKS_CSV"]
    end

    subgraph "Code Entity Space"
        Node["SearchLinksWithContext"]
        Parser["CommaSeparatedListOutputParser"]
        PT["PromptTemplate (LangChain)"]
    end
    
    T_MD --> PT
    T_HTML --> PT
    T_CSV --> PT
    
    Parser -->|get_format_instructions| FI["format_instructions"]
    FI --> PT
    
    State -->|input_keys| Node
    Node -->|partial_variables| PT
    
    PT --> Chain["LLM Chain<br/>prompt | llm_model | output_parser"]
    
    style T_MD stroke-dasharray: 5 5
    style T_HTML stroke-dasharray: 5 5
    style T_CSV stroke-dasharray: 5 5
```

**Sources:** [scrapegraphai/nodes/search_node_with_context.py:75-103](), [scrapegraphai/prompts/generate_answer_node_prompts.py:19-31]()

---

## Specialized Prompting Modules

### Answer Generation (Format-Specific)

ScrapeGraphAI uses distinct templates for different input formats to improve extraction accuracy. For instance, Markdown templates instruct the LLM to ignore context sentences asking not to extract info from MD code [scrapegraphai/prompts/generate_answer_node_prompts.py:10]().

**Markdown Answer Templates:**
- `TEMPLATE_CHUNKS_MD`: Used when content is split into chunks [scrapegraphai/prompts/generate_answer_node_prompts.py:5-17]().
- `TEMPLATE_NO_CHUNKS_MD`: Used for single-pass processing [scrapegraphai/prompts/generate_answer_node_prompts.py:19-31]().
- `TEMPLATE_MERGE_MD`: Used to combine results from multiple chunks into a coherent JSON [scrapegraphai/prompts/generate_answer_node_prompts.py:33-46]().

**CSV Answer Templates:**
- `TEMPLATE_NO_CHUKS_CSV`: Explicitly identifies the agent as a "csv scraper" to set the correct persona [scrapegraphai/prompts/generate_answer_node_csv_prompts.py:17-27]().

**Sources:** [scrapegraphai/prompts/generate_answer_node_prompts.py:5-46](), [scrapegraphai/prompts/generate_answer_node_csv_prompts.py:5-39]()

### Code Generation Iteration

The `GenerateCodeNode` utilizes a sophisticated multi-stage prompting strategy to produce valid Python scraping scripts, involving analysis, syntax correction, execution validation, and semantic comparison.

### Code Generation Logic Flow
```mermaid
graph TD
    Init["TEMPLATE_INIT_CODE_GENERATION"] -->|Syntax Error| SynAn["TEMPLATE_SYNTAX_ANALYSIS"]
    SynAn -->|Refinement| SynGen["TEMPLATE_SYNTAX_CODE_GENERATION"]
    
    SynGen -->|Runtime Error| ExAn["TEMPLATE_EXECUTION_ANALYSIS"]
    ExAn -->|Refinement| ExGen["TEMPLATE_EXECUTION_CODE_GENERATION"]
    
    ExGen -->|Schema Mismatch| ValAn["TEMPLATE_VALIDATION_ANALYSIS"]
    ValAn -->|Refinement| ValGen["TEMPLATE_VALIDATION_CODE_GENERATION"]
    
    ValGen -->|Semantic Diff| SemComp["TEMPLATE_SEMANTIC_COMPARISON"]
    SemComp -->|Refinement| SemGen["TEMPLATE_SEMANTIC_CODE_GENERATION"]
```

**Key Code Generation Prompts:**
- `TEMPLATE_INIT_CODE_GENERATION`: Defines the `extract_data(html: str) -> dict()` function signature using BeautifulSoup [scrapegraphai/prompts/generate_code_node_prompts.py:5-42]().
- `TEMPLATE_SEMANTIC_COMPARISON`: Asks the LLM to determine if the generated result and reference result are semantically equivalent even if wording differs [scrapegraphai/prompts/generate_code_node_prompts.py:156-173]().

**Sources:** [scrapegraphai/prompts/generate_code_node_prompts.py:5-212]()

---

## Context and Search Prompting

### Search Query Generation
The `SearchInternetNode` uses `TEMPLATE_SEARCH_INTERNET` to transform a complex user prompt into a clean search engine query. For example, "What is the capital of France?" becomes "capital of France" [scrapegraphai/prompts/search_internet_node_prompts.py:5-16]().

### Search with Context
The `SearchLinksWithContext` node dynamically selects between `TEMPLATE_SEARCH_WITH_CONTEXT_CHUNKS` and `TEMPLATE_SEARCH_WITH_CONTEXT_NO_CHUNKS` based on whether the input document was chunked [scrapegraphai/nodes/search_node_with_context.py:83-101]().

### Link Extraction
When searching for relevant links within a page, `TEMPLATE_RELEVANT_LINKS` instructs the LLM to sort links by importance and err on the side of inclusion [scrapegraphai/prompts/search_link_node_prompts.py:5-27]().

**Sources:** [scrapegraphai/prompts/search_internet_node_prompts.py:5-16](), [scrapegraphai/nodes/search_node_with_context.py:83-101](), [scrapegraphai/prompts/search_link_node_prompts.py:5-27]()

---

## Technical Constraints and Optimization

### Output Formatting
Almost all extraction templates include strict instructions to ensure the LLM returns valid JSON without markdown code blocks:
- "Do not start the response with ```json because it will invalidate the postprocessing." [scrapegraphai/prompts/generate_answer_node_prompts.py:14]().
- "Make sure the output is a valid json format, do not include any backticks and things that will invalidate the dictionary." [scrapegraphai/prompts/generate_answer_node_prompts.py:12-13]().

### Compliance and Reasoning
- **Robots.txt**: `TEMPLATE_ROBOT` provides the LLM with `path`, `agent`, and `robots.txt` content, requiring a simple "yes" or "no" reply regarding scraping legitimacy [scrapegraphai/prompts/robots_node_prompts.py:5-16]().
- **Reasoning**: `TEMPLATE_REASONING` and `TEMPLATE_REASONING_WITH_CONTEXT` guide the LLM to map user requests to a target JSON schema before extraction [scrapegraphai/prompts/reasoning_node_prompts.py:5-72]().
- **Refinement**: `TEMPLATE_REFINER` and `TEMPLATE_REFINER_WITH_CONTEXT` are used to improve the initial user prompt by incorporating schema-awareness and additional domain context [scrapegraphai/prompts/prompt_refiner_node_prompts.py:48]().

**Sources:** [scrapegraphai/prompts/generate_answer_node_prompts.py:12-14](), [scrapegraphai/prompts/robots_node_prompts.py:5-16](), [scrapegraphai/prompts/reasoning_node_prompts.py:5-72](), [scrapegraphai/prompts/__init__.py:48-50]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/models/deepseek.py](scrapegraphai/models/deepseek.py)
- [scrapegraphai/models/oneapi.py](scrapegraphai/models/oneapi.py)
- [scrapegraphai/models/openai_itt.py](scrapegraphai/models/openai_itt.py)
- [scrapegraphai/models/openai_tts.py](scrapegraphai/models/openai_tts.py)
- [scrapegraphai/utils/__init__.py](scrapegraphai/utils/__init__.py)
- [scrapegraphai/utils/cleanup_html.py](scrapegraphai/utils/cleanup_html.py)
- [scrapegraphai/utils/copy.py](scrapegraphai/utils/copy.py)
- [scrapegraphai/utils/logging.py](scrapegraphai/utils/logging.py)
- [scrapegraphai/utils/output_parser.py](scrapegraphai/utils/output_parser.py)
- [scrapegraphai/utils/prettify_exec_info.py](scrapegraphai/utils/prettify_exec_info.py)
- [scrapegraphai/utils/proxy_rotation.py](scrapegraphai/utils/proxy_rotation.py)
- [scrapegraphai/utils/schema_trasform.py](scrapegraphai/utils/schema_trasform.py)
- [tests/graphs/abstract_graph_test.py](tests/graphs/abstract_graph_test.py)
- [tests/test_chromium.py](tests/test_chromium.py)
- [tests/test_csv_scraper_multi_graph.py](tests/test_csv_scraper_multi_graph.py)
- [tests/test_json_scraper_graph.py](tests/test_json_scraper_graph.py)
- [tests/test_scrape_do.py](tests/test_scrape_do.py)
- [tests/test_search_graph.py](tests/test_search_graph.py)
- [tests/utils/copy_utils_test.py](tests/utils/copy_utils_test.py)
- [tests/utils/output_parser_test.py](tests/utils/output_parser_test.py)
- [tests/utils/test_proxy_rotation.py](tests/utils/test_proxy_rotation.py)

</details>



This page documents the helper utility functions in ScrapeGraphAI that support the core framework operations. These utilities provide essential functionality for HTML processing, schema transformation, safe object copying, proxy rotation, and dynamic module loading. While nodes and graphs (covered in [2.1]() and [2.2]()) orchestrate the scraping workflow, utility functions handle low-level data transformations and system-level operations.

For prompt template utilities, see [Prompt Engineering (5.3)](). For LLM integration patterns, see [LLM Integration (2.3)]().

---

## Module Organization

The utility functions are organized in the `scrapegraphai/utils/` directory and exported through a centralized `__init__.py` file.

```mermaid
graph TB
    subgraph "scrapegraphai/utils/"
        Init["__init__.py<br/>Exports 40+ utilities"]
        
        subgraph "HTML & Content"
            CleanupHTML["cleanup_html.py<br/>cleanup_html()<br/>reduce_html()"]
            ConvertMD["convert_to_md.py<br/>convert_to_md()"]
            DataExport["data_export.py<br/>export_to_json/csv/xml"]
        end
        
        subgraph "Schema & Parsing"
            SchemaTransform["schema_trasform.py<br/>transform_schema()"]
            OutputParser["output_parser.py<br/>get_structured_output_parser()"]
        end
        
        subgraph "System & Object"
            Copy["copy.py<br/>safe_deepcopy()"]
            DynImport["sys_dynamic_import.py<br/>dynamic_import()"]
            Logging["logging.py<br/>get_logger()"]
        end
        
        subgraph "Network & Proxy"
            ProxyRot["proxy_rotation.py<br/>parse_or_search_proxy()"]
        end
        
        subgraph "LLM & Code"
            CleanupCode["cleanup_code.py<br/>extract_code()"]
            CallbackMgr["llm_callback_manager.py<br/>CustomLLMCallbackManager"]
            Tokenizer["tokenizer.py<br/>num_tokens_calculus()"]
            ErrorAnalysis["code_error_analysis.py"]
            ErrorCorrection["code_error_correction.py"]
        end
    end
    
    Init --> CleanupHTML
    Init --> SchemaTransform
    Init --> Copy
    Init --> DynImport
    Init --> ProxyRot
    Init --> Logging
    Init --> DataExport
```

**Utility Module Organization Diagram**

Sources: [scrapegraphai/utils/__init__.py:1-117]()

---

## HTML Processing Utilities

HTML processing utilities clean, minify, and transform HTML content before it is sent to LLMs. These functions reduce token usage while preserving semantic content.

### cleanup_html Function

The `cleanup_html` function processes raw HTML by removing unnecessary elements, extracting structured data from script tags, and minifying the output.

```mermaid
flowchart TD
    Input["HTML Content + Base URL"]
    Parse["BeautifulSoup Parse"]
    
    subgraph "Extraction Phase"
        Title["Extract &lt;title&gt; tag"]
        Scripts["extract_from_script_tags()"]
        Links["Extract &lt;a href&gt;"]
        Images["Extract &lt;img src&gt;"]
    end
    
    subgraph "Cleanup Phase"
        RemoveStyle["Remove &lt;style&gt; tags"]
    end
    
    subgraph "Processing Phase"
        FindBody["Find &lt;body&gt; tag"]
        Minify["minify() body content"]
        ResolveURLs["Resolve relative URLs<br/>with urljoin()"]
    end
    
    Output["Return tuple:<br/>(title, minimized_body,<br/>link_urls, image_urls,<br/>script_content)"]
    Error["Raise ValueError:<br/>'No HTML body content found'"]
    
    Input --> Parse
    Parse --> Title
    Parse --> Scripts
    Parse --> Links
    Parse --> Images
    Parse --> RemoveStyle
    RemoveStyle --> FindBody
    
    FindBody -->|Body Found| Minify
    FindBody -->|No Body| Error
    
    Title --> Output
    Scripts --> Output
    Links --> ResolveURLs
    Images --> ResolveURLs
    ResolveURLs --> Output
    Minify --> Output
```

**HTML Cleanup Processing Flow**

The function handles several types of content extraction:

| Extraction Type | Implementation | Location |
|----------------|----------------|----------|
| **Title** | `soup.find("title").get_text()` | [scrapegraphai/utils/cleanup_html.py:71-72]() |
| **Script Data** | Regex pattern matching for JSON and window/document variables | [scrapegraphai/utils/cleanup_html.py:13-45]() |
| **Links** | `urljoin(base_url, link["href"])` | [scrapegraphai/utils/cleanup_html.py:79-81]() |
| **Images** | `urljoin(base_url, image["src"])` with protocol check | [scrapegraphai/utils/cleanup_html.py:83-90]() |

Sources: [scrapegraphai/utils/cleanup_html.py:48-102]()

### reduce_html Function

The `reduce_html` function provides three levels of HTML reduction:

| Level | Description | Implementation |
|-------|-------------|----------------|
| **0** | Minification only | `minify_html(html)` [scrapegraphai/utils/cleanup_html.py:139-140]() |
| **1** | Remove comments, style strings, and keep specific attributes | Keeps `class`, `id`, `href`, `src`, `type` [scrapegraphai/utils/cleanup_html.py:150-157]() |
| **2** | Full reduction: Decompose styles, truncate text strings | Truncates text to 20 characters [scrapegraphai/utils/cleanup_html.py:159-174]() |

Sources: [scrapegraphai/utils/cleanup_html.py:124-174]()

---

## Output Parsing & Schema Transformation

### TolerantJsonOutputParser

The `TolerantJsonOutputParser` extends LangChain's `JsonOutputParser` to handle common model errors, specifically the "doubled-brace" issue where models like DeepSeek echo the prompt's escaped braces.

| Component | Purpose | Location |
|-----------|---------|----------|
| `_strip_doubled_braces` | Normalizes `{{...}}` to `{...}` | [scrapegraphai/utils/output_parser.py:14-26]() |
| `parse_result` | Retries parsing once if standard JSON parsing fails and doubled braces are detected | [scrapegraphai/utils/output_parser.py:39-50]() |

Sources: [scrapegraphai/utils/output_parser.py:29-50]()

### Schema Transformation

The `transform_schema` function converts Pydantic schemas into simplified JSON schemas that are more comprehensible for LLMs. It resolves `$ref` references from the `$defs` section and flattens the structure for easier LLM comprehension.

Sources: [scrapegraphai/utils/schema_trasform.py:6-53]()

---

## Safe Deep Copy

The `safe_deepcopy` function provides a robust deep copying mechanism that handles special cases where standard `copy.deepcopy` fails, such as with Boto3 clients or specific LangChain model instances.

### Copy Strategy

| Object Type | Strategy | Implementation |
|------------|----------|----------------|
| **Primitives** | Return as-is | `isinstance(obj, (str, int, float, bool))` [scrapegraphai/utils/copy.py:50-51]() |
| **Collections** | Recursive `safe_deepcopy` | Lists, sets, dicts, tuples, frozensets [scrapegraphai/utils/copy.py:53-63]() |
| **Boto3 Clients** | Return original | Detected via `is_boto3_client(obj)` [scrapegraphai/utils/copy.py:65-66]() |
| **Others** | `copy.copy(obj)` | Shallow copy fallback [scrapegraphai/utils/copy.py:68]() |

Sources: [scrapegraphai/utils/copy.py:35-71]()

---

## Proxy Rotation

The `proxy_rotation.py` module manages proxy discovery and validation using the `FreeProxy` library. It supports both static proxy configurations and dynamic "broker" search.

### Proxy Logic Flow

```mermaid
flowchart TD
    Input["Proxy Config (dict)"]
    CheckBroker{"Is server == 'broker'?"}
    
    subgraph "search_proxy_servers()"
        InitBroker["Init FreeProxy instance"]
        FetchList["get_proxy_list()"]
        CheckWorking["_FreeProxy__check_if_proxy_is_working()"]
    end
    
    subgraph "_parse_proxy()"
        VerifyAuth["Verify username/password pairs"]
        FormatPlaywright["Format for Playwright compliance"]
    end
    
    Input --> CheckBroker
    CheckBroker -->|Yes| InitBroker
    CheckBroker -->|No| VerifyAuth
    
    InitBroker --> FetchList --> CheckWorking
    CheckWorking -->|Valid| FormatPlaywright
    VerifyAuth --> FormatPlaywright
    
    FormatPlaywright --> Output["ProxySettings (TypedDict)"]
```

**Proxy Resolution Flow**

Sources: [scrapegraphai/utils/proxy_rotation.py:47-211]()

---

## System & Logging Utilities

### Dynamic Imports

The framework uses `sys_dynamic_import.py` to load modules or source files at runtime, which is essential for the code generation features.

*   `srcfile_import(modpath, modname)`: Imports a module from an absolute file path using `importlib.util.spec_from_file_location` [scrapegraphai/utils/sys_dynamic_import.py:15-45]().
*   `dynamic_import(modname, message)`: Standard runtime import that adds the module to `sys.modules` [scrapegraphai/utils/sys_dynamic_import.py:48-66]().

### Logging System

The framework implements a centralized logging system in `logging.py` that manages a root library logger.

| Feature | Function | Description |
|---------|----------|-------------|
| **Verbosity** | `set_verbosity()` | Controls log levels (DEBUG, INFO, WARNING, etc.) [scrapegraphai/utils/logging.py:90-134]() |
| **Formatting** | `set_formatting()` | Sets pattern: `[levelname|filename:lineno] time >> message` [scrapegraphai/utils/logging.py:192-200]() |
| **Handlers** | `set_handler()` | Adds custom `logging.Handler` to the library logger [scrapegraphai/utils/logging.py:136-148]() |
| **Single Warning** | `warning_once()` | Uses `@lru_cache` to ensure a specific warning is logged only once [scrapegraphai/utils/logging.py:214-230]() |

Sources: [scrapegraphai/utils/logging.py:1-230]()

---

## Execution Information Prettification

The `prettify_exec_info` function formats the execution statistics of a graph (token usage, costs, and time) into a human-readable table.

| Column | Data Source |
|--------|-------------|
| **Node** | `item["node_name"]` |
| **Tokens** | `item["total_tokens"]` |
| **Cost ($)** | `item["total_cost_USD"]` (formatted to 4 decimals) |
| **Time (s)** | `item["exec_time"]` (formatted to 2 decimals) |

Sources: [scrapegraphai/utils/prettify_exec_info.py:8-51]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.releaserc.yml](.releaserc.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [TESTING_INFRASTRUCTURE.md](TESTING_INFRASTRUCTURE.md)
- [docs/assets/scrapegraphai_logo.png](docs/assets/scrapegraphai_logo.png)
- [docs/assets/scrapegraphai_logo.svg](docs/assets/scrapegraphai_logo.svg)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [tests/QUICKSTART.md](tests/QUICKSTART.md)
- [tests/README_TESTING.md](tests/README_TESTING.md)
- [tests/fixtures/helpers.py](tests/fixtures/helpers.py)
- [tests/fixtures/mock_server/__init__.py](tests/fixtures/mock_server/__init__.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [uv.lock](uv.lock)

</details>



This guide provides essential information for developers contributing to the ScrapeGraphAI project. It covers the development environment setup, codebase organization, contribution workflow, testing practices, and deployment processes.

**Target Audience**: Contributors, maintainers, and developers extending the framework.

**Related Pages**:
- For detailed project structure, see [Project Structure](#6.1)
- For contribution workflow, see [Contributing Guidelines](#6.2)
- For testing details, see [Testing Framework](#6.3)
- For CI/CD details, see [CI/CD Pipeline](#6.4)

## Getting Started with Development

### Prerequisites

**Required Software**:
- Python 3.12 or higher [pyproject.toml:68]()
- Git for version control
- `uv` for dependency management (recommended) [pyproject.toml:84-99]()

**Optional Tools**:
- Playwright for browser automation testing [pyproject.toml:27]()
- Node.js (v20+) for CI/CD automation tasks [github/workflows/release.yml:29]()

### Quick Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ScrapeGraphAI/Scrapegraph-ai
   cd Scrapegraph-ai
   ```

2. **Set up development environment**:
   ```bash
   # Using uv (recommended)
   uv sync
   ```
   This command creates a virtual environment and installs all dependencies including dev-dependencies [CONTRIBUTING.md:13]().

3. **Install pre-commit hooks**:
   ```bash
   uv run pre-commit install
   ```

4. **Run tests to verify setup**:
   ```bash
   uv run pytest
   ```

Sources: [CONTRIBUTING.md:7-17](), [pyproject.toml:84-99](), [pyproject.toml:68](), [.github/workflows/release.yml:29]()

## Codebase Organization

The ScrapeGraphAI codebase follows a modular architecture with clear separation between graphs, nodes, utilities, and external integrations.

### Directory Structure

```mermaid
graph TB
    Root["scrapegraphai/"]
    
    Graphs["graphs/"]
    Nodes["nodes/"]
    Utils["utils/"]
    DocLoaders["docloaders/"]
    Models["models/"]
    Prompts["prompts/"]
    
    AbstractGraph["AbstractGraph<br/>abstract_graph.py"]
    BaseGraph["BaseGraph<br/>base_graph.py"]
    SmartScraper["SmartScraperGraph<br/>smart_scraper_graph.py"]
    
    BaseNode["BaseNode<br/>base_node.py"]
    FetchNode["FetchNode<br/>fetch_node.py"]
    ParseNode["ParseNode<br/>parse_node.py"]
    GenerateNode["GenerateAnswerNode<br/>generate_answer_node.py"]
    
    CleanupHTML["cleanup_html.py"]
    SchemaTransform["schema_trasform.py"]
    
    ChromiumLoader["ChromiumLoader<br/>chromium_loader.py"]
    
    Root --> Graphs
    Root --> Nodes
    Root --> Utils
    Root --> DocLoaders
    Root --> Models
    Root --> Prompts
    
    Graphs --> AbstractGraph
    Graphs --> BaseGraph
    Graphs --> SmartScraper
    
    Nodes --> BaseNode
    Nodes --> FetchNode
    Nodes --> ParseNode
    Nodes --> GenerateNode
    
    DocLoaders --> ChromiumLoader
```

**Key Directories**:
- **`graphs/`**: Graph implementations inheriting from `AbstractGraph`.
- **`nodes/`**: Processing nodes inheriting from `BaseNode`.
- **`utils/`**: Utility functions for HTML cleanup, schema transformation, and proxy rotation.
- **`docloaders/`**: Browser automation backends including `ChromiumLoader` [pyproject.toml:27]().
- **`models/`**: LLM provider integrations and model registry.

Sources: [pyproject.toml:12-36](), [tests/README_TESTING.md:25-46]()

### Core Extension Points

```mermaid
graph TB
    AbstractGraph["AbstractGraph"]
    BaseNode["BaseNode"]
    FetchNode["FetchNode"]
    
    CustomGraph["CustomGraph<br/>Your implementation"]
    CustomNode["CustomNode<br/>Your implementation"]
    
    AbstractGraph --> |"Define structure"| CustomGraph
    BaseNode --> |"Override execute()"| CustomNode
    FetchNode --> |"Extends for new sources"| CustomNode
    
    CustomGraph --> |"Composes"| CustomNode
```

**Primary Extension Points**:

| Base Class | Key Methods | Purpose |
|------------|-------------|---------|
| `AbstractGraph` | `_create_graph()` | Define new graph types with custom node arrangements |
| `BaseNode` | `execute()` | Implement custom processing logic |
| `FetchNode` | `load()` | Add support for new data sources or retrieval methods |

Sources: [tests/README_TESTING.md:43-45](), [pyproject.toml:6]()

## Development Toolchain

The project uses modern Python tooling managed through `pyproject.toml` with `uv` as the package manager.

### Development Tools Configuration

| Tool | Configuration Location | Key Settings |
|------|----------------------|--------------|
| `black` | [pyproject.toml:101-103]() | Line length: 88, Target: Python 3.10 |
| `isort` | [pyproject.toml:105-106]() | Profile: black |
| `ruff` | [pyproject.toml:108-113]() | Rules: F, E, W, C; Line length: 88 |
| `mypy` | [pyproject.toml:115-119]() | Strict mode enabled, Python 3.10 |
| `pytest` | [pyproject.toml:86-90]() | Coverage, async, and sugar plugins |
| `poe` | [pyproject.toml:121-123]() | Local and CI linting tasks |

Sources: [pyproject.toml:84-123]()

## Contribution Workflow

### Standard Contribution Process

1. **Fork and Branch**: Create a feature branch from the `pre/beta` branch [CONTRIBUTING.md:7]().
2. **Development**: Make changes following PEP 8 and Google Python Style [CONTRIBUTING.md:22]().
3. **Testing**: Run unit tests (`pytest -m unit`) and integration tests (`pytest --integration`) [tests/README_TESTING.md:56-65]().
4. **Commit**: Use conventional commit prefixes (e.g., `feat:`, `fix:`) [CONTRIBUTING.md:24-33]().
5. **Pull Request**: Submit PR to the `pre/beta` branch [CONTRIBUTING.md:17]().

See [Contributing Guidelines](#6.2) for detailed workflow.

Sources: [CONTRIBUTING.md:1-44](), [tests/README_TESTING.md:48-96]()

## Testing Overview

The project uses `pytest` for comprehensive testing across unit, integration, and benchmarking levels.

### Test Execution

**Run unit tests (no API calls)**:
```bash
uv run pytest -m "unit or not integration"
```

**Run integration tests (requires API keys)**:
```bash
export OPENAI_APIKEY="sk-..."
uv run pytest --integration
```

**Run performance benchmarks**:
```bash
uv run pytest --benchmark -m benchmark
```

See [Testing Framework](#6.3) for detailed testing practices and fixtures.

Sources: [tests/README_TESTING.md:48-84](), [tests/QUICKSTART.md:20-40]()

## Automated Release Process

The project uses GitHub Actions and `semantic-release` for automated versioning and publishing.

### Release Pipeline

1. **Build Stage**: 
   - Setup Python and Node.js [release.yml:18-29]().
   - Install dependencies with `uv` [release.yml:39-42]().
   - Build package and validate with `twine` [release.yml:44-46]().

2. **Release Stage**:
   - Run `semantic-release` [release.yml:88]().
   - Analyze commits to determine version bump (Major/Minor/Patch) [release.yml:94]().
   - Update `CHANGELOG.md` and publish to PyPI [release.yml:92-97]().

**Branch Strategy**:
- `main`: Production releases.
- `pre/*`: Prerelease branches (e.g., `pre/beta`) [release.yml:6]().

Current version: [pyproject.toml:4]()

See [CI/CD Pipeline](#6.4) for detailed configuration.

Sources: [.github/workflows/release.yml:1-101](), [pyproject.toml:4](), [CHANGELOG.md:1-56]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/markdownify/markdownify_scrapegraphai_v3.py](examples/markdownify/markdownify_scrapegraphai_v3.py)
- [examples/search_graph/scrapegraphai/searchscraper_scrapegraphai_v3.py](examples/search_graph/scrapegraphai/searchscraper_scrapegraphai_v3.py)
- [examples/smart_scraper_graph/scrapegraphai/smartscraper_scrapegraphai_v3.py](examples/smart_scraper_graph/scrapegraphai/smartscraper_scrapegraphai_v3.py)
- [scrapegraphai/__init__.py](scrapegraphai/__init__.py)
- [scrapegraphai/helpers/__init__.py](scrapegraphai/helpers/__init__.py)
- [scrapegraphai/integrations/__init__.py](scrapegraphai/integrations/__init__.py)
- [scrapegraphai/integrations/indexify_node.py](scrapegraphai/integrations/indexify_node.py)
- [scrapegraphai/integrations/scrapegraph_py_compat.py](scrapegraphai/integrations/scrapegraph_py_compat.py)
- [scrapegraphai/nodes/parse_node_depth_k_node.py](scrapegraphai/nodes/parse_node_depth_k_node.py)
- [scrapegraphai/prompts/merge_generated_scripts_prompts.py](scrapegraphai/prompts/merge_generated_scripts_prompts.py)

</details>



This document provides an overview of the ScrapeGraphAI codebase organization, key modules, and architectural decisions for developers working on or extending the project. It covers the core library structure, the node-based orchestration system, and the compatibility layer for the `scrapegraph-py` SDK.

## Overview

ScrapeGraphAI is organized as a Python package with a modular architecture centered around graph-based web scraping workflows. The project uses a modern Python build system and follows standard Python packaging conventions.

### Project Configuration

The project is configured through `pyproject.toml`, which defines package metadata, core dependencies focused on the LangChain ecosystem, and development tooling configuration.

**Core Dependencies:**
- **LangChain ecosystem**: `langchain`, `langchain-openai`, `langchain-mistralai`, `langchain_community`
- **Web scraping**: `playwright`, `beautifulsoup4`, `undetected-playwright`
- **Document processing**: `html2text`, `tiktoken`, `semchunk`
- **Utilities**: `pydantic`, `tqdm`, `python-dotenv`

## Core Package Structure

```mermaid
graph TD
    subgraph "scrapegraphai_Package" ["scrapegraphai Package"]
        Graphs["graphs/"]
        Nodes["nodes/"]
        Utils["utils/"]
        Helpers["helpers/"]
        DocLoaders["docloaders/"]
        Prompts["prompts/"]
        Integrations["integrations/"]
    end
    
    subgraph "Graph_Types" ["Graph Types"]
        SmartScraperGraph["SmartScraperGraph"]
        SearchGraph["SearchGraph"]
        CodeGeneratorGraph["CodeGeneratorGraph"]
    end
    
    subgraph "Node_System" ["Node System"]
        BaseNode["BaseNode"]
        FetchNode["FetchNode"]
        ParseNode["ParseNode"]
        IndexifyNode["IndexifyNode"]
        ParseNodeDepthK["ParseNodeDepthK"]
    end
    
    subgraph "Integrations_Layer" ["Integrations & Compatibility"]
        BurrBridge["BurrBridge"]
        SDKCompat["scrapegraph_py_compat.py"]
    end
    
    Graphs --> SmartScraperGraph
    Graphs --> SearchGraph
    
    Nodes --> BaseNode
    Nodes --> FetchNode
    Nodes --> IndexifyNode
    Nodes --> ParseNodeDepthK
    
    Integrations --> BurrBridge
    Integrations --> SDKCompat
    Integrations --> IndexifyNode
    
    Helpers --> ModelsTokens["models_tokens"]
    Helpers --> NodesMetadata["nodes_metadata"]
```

Sources: [scrapegraphai/helpers/__init__.py:1-15](), [scrapegraphai/integrations/__init__.py:1-11](), [scrapegraphai/integrations/indexify_node.py:10-31](), [scrapegraphai/nodes/parse_node_depth_k_node.py:12-36]()

## Module Architecture

### Node System Implementation

The node system follows a consistent inheritance pattern. Every node inherits from `BaseNode` and implements an `execute` method that operates on a shared state dictionary.

| Node Class | File Path | Responsibility |
|------------|-----------|----------------|
| `BaseNode` | `scrapegraphai/nodes/base_node.py` | Abstract base class defining the node interface. |
| `IndexifyNode` | `scrapegraphai/integrations/indexify_node.py` | Responsible for indexing content present in the state. [scrapegraphai/integrations/indexify_node.py:10-12]() |
| `ParseNodeDepthK` | `scrapegraphai/nodes/parse_node_depth_k_node.py` | Parses HTML content from a series of documents for deep scraping using `Html2TextTransformer`. [scrapegraphai/nodes/parse_node_depth_k_node.py:12-17](), [scrapegraphai/nodes/parse_node_depth_k_node.py:66-69]() |

**Key Node Attributes:**
- `input`: Boolean expression for required state keys. [scrapegraphai/integrations/indexify_node.py:18]()
- `output`: List of state keys to update. [scrapegraphai/integrations/indexify_node.py:19]()
- `node_config`: Dictionary of node-specific configuration. [scrapegraphai/integrations/indexify_node.py:20]()

### Helper Module Structure

The `helpers` module provides static configuration and metadata used throughout the library:
- `models_tokens`: Mapping of LLM models to their token limits. [scrapegraphai/helpers/__init__.py:5]()
- `nodes_metadata`: Metadata definitions for various node types. [scrapegraphai/helpers/__init__.py:6]()
- `robots_dictionary`: Rules for handling `robots.txt` files. [scrapegraphai/helpers/__init__.py:7]()
- `graph_schema`: JSON schemas for graph validation. [scrapegraphai/helpers/__init__.py:8]()

Sources: [scrapegraphai/helpers/__init__.py:1-15]()

## SDK Compatibility Layer

ScrapeGraphAI includes a compatibility layer `scrapegraph_py_compat.py` to support the `scrapegraph-py` SDK across different versions (v2 and v3). This allows the core library to interact with the ScrapeGraphAI hosted API.

```mermaid
graph TD
    subgraph "SDK_Entry_Points" ["SDK Entry Points"]
        Extract["extract()"]
        Scrape["scrape()"]
        Search["search()"]
    end

    subgraph "Logic_Flow" ["Logic Flow"]
        DetectAPI["_detect_api()"]
        SchemaToDict["_schema_to_dict()"]
        Unwrap["_unwrap_result()"]
    end

    subgraph "SDK_Versions" ["SDK Versions"]
        V3["v3: ScrapeGraphAI Client"]
        V2["v2: Client"]
    end

    Extract --> DetectAPI
    DetectAPI --> V3
    DetectAPI --> V2
    V3 --> Unwrap
    Unwrap --> Result["Final Dict Result"]
```

**Implementation Details:**
- **`_detect_api()`**: Checks for the presence of `ScrapeGraphAI` (v3) or `Client` (v2) in the environment. [scrapegraphai/integrations/scrapegraph_py_compat.py:15-30]()
- **`_schema_to_dict()`**: Converts Pydantic models to JSON schemas for API requests using `model_json_schema()`. [scrapegraphai/integrations/scrapegraph_py_compat.py:32-39]()
- **`_unwrap_result()`**: Standardizes the response format from different SDK versions into a single dictionary format by checking for `status` and `data` attributes. [scrapegraphai/integrations/scrapegraph_py_compat.py:42-52]()

Sources: [scrapegraphai/integrations/scrapegraph_py_compat.py:1-109](), [examples/smart_scraper_graph/scrapegraphai/smartscraper_scrapegraphai_v3.py:18-24]()

## Integration Modules

The library provides first-class support for external integrations:
- **`BurrBridge`**: Facilitates integration with the Burr state machine library. [scrapegraphai/integrations/__init__.py:5]()
- **`IndexifyNode`**: Connects the scraping pipeline to Indexify for data indexing. [scrapegraphai/integrations/indexify_node.py:10-12]()

Sources: [scrapegraphai/integrations/__init__.py:1-11]()

## Prompt Management

Prompts are stored as templates within the `prompts` directory. For example, `TEMPLATE_MERGE_SCRIPTS_PROMPT` is used by code generation graphs to consolidate multiple scraping scripts into a single executable Python script that formats extracted information according to the user prompt. [scrapegraphai/prompts/merge_generated_scripts_prompts.py:5-15]()

Sources: [scrapegraphai/prompts/merge_generated_scripts_prompts.py:1-15]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/custom.md](.github/ISSUE_TEMPLATE/custom.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [SEMANTIC_COMMITS.md](SEMANTIC_COMMITS.md)
- [docs/assets/scrapegraphai_logo.png](docs/assets/scrapegraphai_logo.png)
- [docs/assets/scrapegraphai_logo.svg](docs/assets/scrapegraphai_logo.svg)

</details>



This document provides comprehensive guidelines for contributing to the ScrapeGraphAI project, including development environment setup, code quality standards, commit conventions, and the pull request workflow.

---

## Development Environment Setup

### Prerequisites and Installation

ScrapeGraphAI uses `uv` as the primary package manager and requires Python 3.10 or higher. Contributors are expected to work off the `pre/beta` branch for the latest development changes [CONTRIBUTING.md:7-7]().

**Installation Steps:**

```bash
# Fork the repository on GitHub and clone your fork locally
git clone https://github.com/YOUR_USERNAME/Scrapegraph-ai
cd Scrapegraph-ai

# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync dependencies and create virtual environment
uv sync

# Install pre-commit hooks
uv run pre-commit install
```
Sources: [CONTRIBUTING.md:7-14]()

---

## Code Quality Standards

ScrapeGraphAI enforces strict code quality standards to maintain codebase health. Contributors should follow PEP 8 and the Google Python Style Guide [CONTRIBUTING.md:22-22]().

### Automated Tooling

The project utilizes a specific toolchain to ensure consistency:
*   **Formatting**: `black` and `isort`.
*   **Linting**: `ruff` and `pylint`.
*   **Type Checking**: `mypy`.

### Pre-commit Hooks
Pre-commit hooks are mandatory and automatically run formatters and linters before each commit to prevent style regressions [CONTRIBUTING.md:14-14]().

---

## Code Quality Toolchain

The following diagram illustrates how code moves from a developer's machine through various validation layers before being merged.

**Code Validation Flow**
```mermaid
graph TB
    Developer["Developer<br/>Writes Code"]
    
    subgraph "Local Validation"
        PreCommit["pre-commit<br/>Automatic Trigger"]
        Black["black<br/>Formatting"]
        Ruff["ruff<br/>Linting"]
        Tests["pytest<br/>Local Tests"]
    end
    
    subgraph "Pull Request Layer"
        PR["Open PR to<br/>pre/beta branch"]
        CI["GitHub Actions<br/>CI Pipeline"]
    end
    
    subgraph "Release Layer"
        SR["semantic-release<br/>Automation"]
        PyPI["PyPI<br/>Package"]
    end
    
    Developer --> PreCommit
    PreCommit --> Black
    PreCommit --> Ruff
    Ruff --> Tests
    Tests --> PR
    PR --> CI
    CI --> SR
    SR --> PyPI
```
Sources: [CONTRIBUTING.md:7-17](), [SEMANTIC_COMMITS.md:106-118]()

---

## Commit Conventions

ScrapeGraphAI uses **Conventional Commits** to enable automated versioning and changelog generation via `@semantic-release/commit-analyzer` with the `conventionalcommits` preset [SEMANTIC_COMMITS.md:106-108]().

### Commit Prefixes

Every PR's final commit (or squashed commit) must use one of the following prefixes [CONTRIBUTING.md:24-33]():

| Prefix | Meaning | Version Impact |
| :--- | :--- | :--- |
| `feat:` | ✨ New feature | Minor (0.x.0) |
| `fix:` | 🐛 Bug fix | Patch (0.0.x) |
| `docs:` | 📚 Documentation | None |
| `style:` | 💅 Code style | None |
| `refactor:` | ♻️ Code changes | None |
| `test:` | 🧪 Testing | None |
| `perf:` | ⚡ Performance | None |

### Semantic Mapping Logic

The repository configuration in `.releaserc.yml` dictates how commit types influence versioning. For example, documenting a feature like the `FetchNode` timeout is treated as a `feat(timeout)` to trigger a minor version bump [SEMANTIC_COMMITS.md:7-8]().

**Commit to Version Mapping**
```mermaid
graph LR
    subgraph "Commit Types"
        C_Feat["feat: Feature"]
        C_Fix["fix: Bug Fix"]
        C_Docs["docs: Documentation"]
        C_Ref["refactor: Refactor"]
    end
    
    subgraph "Semantic Release"
        Analyzer["@semantic-release/commit-analyzer"]
        Bump["Version Bump"]
    end
    
    C_Feat --> Analyzer
    C_Fix --> Analyzer
    C_Docs --> Analyzer
    C_Ref --> Analyzer
    
    Analyzer -->|"feat"| Minor["Minor (0.x.0)"]
    Analyzer -->|"fix"| Patch["Patch (0.0.x)"]
    Analyzer -->|"docs/refactor"| None["No Bump"]
```
Sources: [SEMANTIC_COMMITS.md:5-7](), [SEMANTIC_COMMITS.md:106-118]()

---

## Pull Request Process

### Workflow Steps

1.  **Branching**: Always branch from the `pre/beta` branch [CONTRIBUTING.md:7-7]().
2.  **Development**: Implement changes and ensure they follow the project style [CONTRIBUTING.md:21-22]().
3.  **Testing**: Test thoroughly to ensure no regressions [CONTRIBUTING.md:16-16]().
4.  **Submission**: Open a Pull Request (PR) against the `pre/beta` branch of the main repository [CONTRIBUTING.md:17-17]().
5.  **Semantic Rewriting**: If a PR contains non-conventional commits (e.g., "Fix langchain import issues"), maintainers may perform an interactive rebase to rewrite them into valid formats like `fix(imports): update deprecated langchain imports to langchain_core` [SEMANTIC_COMMITS.md:11-16](), [SEMANTIC_COMMITS.md:55-64]().

### Issue Templates
When contributing bug reports or feature requests, please use the provided GitHub templates to ensure all necessary information is captured:
*   **Bug Report**: Includes sections for reproduction steps, expected behavior, and environment details [ .github/ISSUE_TEMPLATE/bug_report.md:1-39]().
*   **Feature Request**: Includes sections for problem description and proposed solutions [ .github/ISSUE_TEMPLATE/feature_request.md:1-21]().

---

## Security and Conduct

### Reporting Vulnerabilities
Do not open public issues for security vulnerabilities. Contact the maintainers directly at `mvincig11@gmail.com` [SECURITY.md:5-5]().

### License
By contributing, you agree that your contributions will be licensed under the MIT License [LICENSE:1-7]().

Sources: [SECURITY.md:1-5](), [LICENSE:1-7](), [CONTRIBUTING.md:41-42]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TESTING_INFRASTRUCTURE.md](TESTING_INFRASTRUCTURE.md)
- [pytest.ini](pytest.ini)
- [scrapegraphai/builders/__init__.py](scrapegraphai/builders/__init__.py)
- [scrapegraphai/docloaders/__init__.py](scrapegraphai/docloaders/__init__.py)
- [scrapegraphai/docloaders/chromium.py](scrapegraphai/docloaders/chromium.py)
- [scrapegraphai/docloaders/plasmate.py](scrapegraphai/docloaders/plasmate.py)
- [scrapegraphai/nodes/fetch_node.py](scrapegraphai/nodes/fetch_node.py)
- [tests/QUICKSTART.md](tests/QUICKSTART.md)
- [tests/README_TESTING.md](tests/README_TESTING.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/benchmarking.py](tests/fixtures/benchmarking.py)
- [tests/fixtures/helpers.py](tests/fixtures/helpers.py)
- [tests/fixtures/mock_server/__init__.py](tests/fixtures/mock_server/__init__.py)
- [tests/fixtures/mock_server/server.py](tests/fixtures/mock_server/server.py)
- [tests/graphs/xml_scraper_openai_test.py](tests/graphs/xml_scraper_openai_test.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/test_file_formats_integration.py](tests/integration/test_file_formats_integration.py)
- [tests/integration/test_multi_graph_integration.py](tests/integration/test_multi_graph_integration.py)
- [tests/integration/test_smart_scraper_integration.py](tests/integration/test_smart_scraper_integration.py)
- [tests/nodes/fetch_node_test.py](tests/nodes/fetch_node_test.py)
- [tests/nodes/inputs/books.xml](tests/nodes/inputs/books.xml)
- [tests/nodes/inputs/example.json](tests/nodes/inputs/example.json)
- [tests/nodes/inputs/plain_html_example.txt](tests/nodes/inputs/plain_html_example.txt)
- [tests/nodes/inputs/username.csv](tests/nodes/inputs/username.csv)
- [tests/nodes/robot_node_test.py](tests/nodes/robot_node_test.py)
- [tests/test_plasmate.py](tests/test_plasmate.py)

</details>



This page documents the testing infrastructure used in ScrapeGraphAI, including test organization, frameworks, utilities, mock server, and benchmarking. ScrapeGraphAI employs a multi-layered testing strategy to ensure reliability across its LLM-powered nodes and graphs.

---

## Overview

ScrapeGraphAI uses **pytest** as its primary testing framework. The suite is designed to handle the non-deterministic nature of LLMs through extensive mocking and a dedicated mock HTTP server for consistent data acquisition testing.

**Key Testing Components:**
- **Unit Tests**: Validate individual nodes, utilities, and graph logic in isolation.
- **Integration Tests**: Verify end-to-end workflows using real or mock LLM providers.
- **Mock Server**: A local HTTP server providing predictable HTML/JSON/XML content.
- **Benchmarking**: Utilities to track execution time, token usage, and success rates.

Sources: [tests/conftest.py:20-22](), [tests/nodes/robot_node_test.py:83-84]()

---

## Test Organization

The `tests/` directory mirrors the core package structure to ensure comprehensive coverage.

```mermaid
graph TD
    subgraph "tests/ Root"
        Root["tests/"]
        Fixtures["tests/fixtures/"]
        Integration["tests/integration/"]
        Graphs["tests/graphs/"]
        Nodes["tests/nodes/"]
    end

    subgraph "Fixtures & Infrastructure"
        MockServer["mock_server/server.py"]
        Benchmarking["benchmarking.py"]
        Helpers["helpers.py"]
    end

    subgraph "Core Test Files"
        XMLScraperTest["xml_scraper_openai_test.py"]
        SmartScraperInt["test_smart_scraper_integration.py"]
        FetchNodeTest["fetch_node_test.py"]
        RobotNodeTest["robot_node_test.py"]
        PlasmateTest["test_plasmate.py"]
    end

    Root --> Fixtures
    Root --> Integration
    Root --> Graphs
    Root --> Nodes

    Fixtures --> MockServer
    Fixtures --> Benchmarking
    Fixtures --> Helpers

    Integration --> SmartScraperInt
    Graphs --> XMLScraperTest
    Nodes --> FetchNodeTest
    Nodes --> RobotNodeTest
    Nodes --> PlasmateTest
```

Sources: [tests/fixtures/mock_server/server.py:20-25](), [tests/integration/test_smart_scraper_integration.py:33-35](), [tests/nodes/fetch_node_test.py:3-6](), [tests/test_plasmate.py:10-12]()

---

## Mock HTTP Server

To avoid external dependencies and network flakiness during testing, ScrapeGraphAI includes a `MockHTTPRequestHandler`. This server provides endpoints for various scraping scenarios.

| Endpoint | Content Type | Purpose |
|----------|--------------|---------|
| `/` | HTML | Basic home page testing [tests/fixtures/mock_server/server.py:64-84]() |
| `/products` | HTML | List of items with prices and stock for extraction tests [tests/fixtures/mock_server/server.py:85-120]() |
| `/projects` | HTML | List of projects with descriptions [tests/fixtures/mock_server/server.py:121-147]() |
| `/api/data.json` | JSON | Structured data fetching [tests/fixtures/mock_server/server.py:149-163]() |
| `/api/data.xml` | XML | XML parsing and extraction [tests/fixtures/mock_server/server.py:164-182]() |
| `/api/data.csv` | CSV | CSV parsing and extraction [tests/fixtures/mock_server/server.py:184-190]() |
| `/slow` | HTML | Testing timeout and async loading (2s delay) [tests/fixtures/mock_server/server.py:192-195]() |
| `/error/404` | HTML | Error handling validation [tests/fixtures/mock_server/server.py:197-202]() |
| `/rate-limited` | HTML | Testing retry logic and rate limit handling [tests/fixtures/mock_server/server.py:55-56]() |

Sources: [tests/fixtures/mock_server/server.py:30-62]()

---

## Benchmarking Framework

The `BenchmarkTracker` class in `tests/fixtures/benchmarking.py` allows developers to monitor performance metrics over multiple runs.

### Performance Tracking Flow

```mermaid
sequenceDiagram
    participant T as TestSuite
    participant BT as BenchmarkTracker
    participant G as Graph/Node
    participant R as BenchmarkResult

    T->>BT: Initialize(output_dir)
    T->>G: run()
    G-->>T: result + metadata
    T->>R: Create(execution_time, success, token_usage)
    T->>BT: record(BenchmarkResult)
    BT->>BT: get_summary()
    BT-->>T: BenchmarkSummary (mean, std_dev, success_rate)
```

**Key Metrics Tracked:**
- **Execution Time**: Measured using `time.perf_counter()`. [tests/fixtures/benchmarking.py:194-210]()
- **Token Usage**: Tracked via `token_usage` in `BenchmarkResult`. [tests/fixtures/benchmarking.py:29-29]()
- **Success Rate**: Percentage of runs that completed without exceptions. [tests/fixtures/benchmarking.py:95-95]()

Sources: [tests/fixtures/benchmarking.py:52-67](), [tests/fixtures/benchmarking.py:163-181]()

---

## Writing Tests for Nodes

Node tests focus on the `execute()` method and state transformations. They typically involve mocking the LLM or Document Loader.

### Example: RobotsNode Testing
The `RobotsNode` is tested for its ability to respect or override `robots.txt` rules using `MagicMock` for the `AsyncChromiumLoader`.

```python
def test_robots_node_force_scrapable(robots_node):
    state = {"url": "https://twitter.com/home"}
    # Mocking AsyncChromiumLoader to return a fake robots.txt content
    robots_node.AsyncChromiumLoader = MagicMock(
        return_value=MagicMock(
            load=MagicMock(return_value="User-agent: *\nDisallow: /")
        )
    )
    # Set force_scraping to True
    robots_node.force_scraping = True
    result_state, result = robots_node.execute(state)
    assert result_state["is_scrapable"] == "no"
```

Sources: [tests/nodes/robot_node_test.py:59-81]()

### Example: FetchNode Testing
`FetchNode` tests verify multi-format support (HTML, JSON, XML, CSV, TXT) by checking if the node updates the state correctly.

```python
def test_fetch_html(mocker):
    mock_loader_cls = mocker.patch("scrapegraphai.nodes.fetch_node.ChromiumLoader")
    mock_loader = mock_loader_cls.return_value
    mock_loader.load.return_value = [Document(page_content="<html>...</html>")]
    node = FetchNode(input="url | local_dir", output=["doc", "links", "images"])
    result = node.execute({"url": "https://scrapegraph-ai.com/example"})
    mock_loader.load.assert_called_once()
```

Sources: [tests/nodes/fetch_node_test.py:6-40](), [scrapegraphai/nodes/fetch_node.py:93-126]()

---

## Integration Tests

Integration tests verify the interaction between graphs and LLM providers. They are marked with `@pytest.mark.integration` and often require API keys via `openai_config` or `multi_llm_config` fixtures.

### Provider Verification
The framework provides fixtures for all major providers to ensure configuration consistency.

| Fixture | Provider | Model |
|----------|----------|-------|
| `openai_config` | OpenAI | `gpt-3.5-turbo` [tests/conftest.py:49-60]() |
| `ollama_config` | Ollama | `llama3.2` [tests/conftest.py:79-89]() |
| `anthropic_config` | Anthropic | `claude-3-sonnet` [tests/conftest.py:93-104]() |
| `gemini_config` | Google | `gemini-pro` [tests/conftest.py:139-150]() |

### SmartScraper Integration
The `TestSmartScraperIntegration` class tests the graph against the `mock_server` with various configurations, including Pydantic schemas.

```python
def test_scrape_with_schema(self, openai_config, mock_server):
    url = mock_server.get_url("/projects")
    scraper = SmartScraperGraph(
        prompt="List all projects",
        source=url,
        config=openai_config,
        schema=ProjectListSchema,
    )
    result = scraper.run()
    assert_valid_scrape_result(result)
```

Sources: [tests/integration/test_smart_scraper_integration.py:54-73]()

---

## Specialized Loader Testing

### PlasmateLoader Testing
Tests for the `PlasmateLoader` verify its ability to build CLI commands and handle fallbacks to `ChromiumLoader` when the Rust engine returns empty content.

```mermaid
graph LR
    subgraph "Plasmate Execution"
        PL[PlasmateLoader] --> BC["_build_cmd()"]
        BC --> SR["subprocess.run('plasmate fetch')"]
        SR -- "Empty Content" --> FC["_fallback_fetch()"]
        FC --> CL[ChromiumLoader]
    end
```

Sources: [scrapegraphai/docloaders/plasmate.py:107-155](), [tests/test_plasmate.py:183-205]()

---

## Shared Fixtures and Utilities

The `tests/conftest.py` file provides shared fixtures to maintain consistency across the test suite:

- **LLM Mocks**: `mock_llm_model` and `mock_embedder_model` for unit tests that don't need real API calls. [tests/conftest.py:170-185]()
- **Data Fixtures**: `sample_html`, `sample_json_data`, and `sample_xml` for parsing tests. [tests/conftest.py:194-254]()
- **Benchmark Tracker**: `benchmark_tracker` for performance measurement. [tests/conftest.py:226-227]()
- **Torchcodec Mocking**: A special mock to prevent FFmpeg DLL crashes during import on certain systems. [tests/conftest.py:25-33]()

Sources: [tests/conftest.py:1-15]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [.releaserc.yml](.releaserc.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [scrapegraphai/graphs/code_generator_graph.py](scrapegraphai/graphs/code_generator_graph.py)
- [scrapegraphai/graphs/document_scraper_graph.py](scrapegraphai/graphs/document_scraper_graph.py)
- [scrapegraphai/graphs/omni_scraper_graph.py](scrapegraphai/graphs/omni_scraper_graph.py)
- [scrapegraphai/graphs/smart_scraper_lite_graph.py](scrapegraphai/graphs/smart_scraper_lite_graph.py)
- [uv.lock](uv.lock)

</details>



This document explains the automated release process, semantic versioning, and deployment workflow for ScrapeGraphAI. The CI/CD pipeline automates package building, validation, and publication to PyPI using GitHub Actions and semantic-release.

## Overview

ScrapeGraphAI uses GitHub Actions for its CI/CD pipeline, implemented in [.github/workflows/release.yml:1-101]() and configured via [.releaserc.yml:1-55](). The pipeline handles automated semantic versioning and releases based on conventional commit messages.

The workflow is named `Release` [.github/workflows/release.yml:1]() and triggers on push events to `main` and `pre/*` branches [.github/workflows/release.yml:2-6](). It consists of two jobs: `build` and `release`.

**Release Workflow Architecture**

```mermaid
flowchart TD
    push["push to main or pre/*"] --> build["Job: build"]
    build --> cache_dist["Cache: ./dist artifacts"]
    cache_dist --> condition{"Branch is main or pre/beta?"}
    condition -->|"Yes"| release["Job: release"]
    condition -->|"No"| skip["Skip release"]
    release --> restore["Restore: ./dist cache"]
    restore --> semantic["cycjimmy/semantic-release-action@v4.1.0"]
    semantic --> analyzer["@semantic-release/commit-analyzer"]
    analyzer --> notes["@semantic-release/release-notes-generator"]
    notes --> changelog["@semantic-release/changelog"]
    changelog --> pypi["semantic-release-pypi"]
    pypi --> github_release["@semantic-release/github"]
    github_release --> git["@semantic-release/git"]
```

Sources: [.github/workflows/release.yml:1-101](), [.releaserc.yml:1-55]()

## Pipeline Jobs

The CI/CD pipeline consists of two sequential jobs defined in [.github/workflows/release.yml:8-101]():

### build Job

The `build` job [.github/workflows/release.yml:9-56]() runs on `ubuntu-latest` and validates package construction before release:

**Build Job Step Sequence**

```mermaid
flowchart LR
    install_git["Install git"] --> setup_python["actions/setup-python@v5<br/>python-version: 3.10"]
    setup_python --> setup_uv["astral-sh/setup-uv@v3"]
    setup_uv --> setup_node["actions/setup-node@v4<br/>node-version: 20"]
    setup_node --> checkout["actions/checkout@v4.1.1<br/>fetch-depth: 0"]
    checkout --> build_validate["uv venv & uv build<br/>twine check dist/*"]
    build_validate --> cache["actions/cache@v3<br/>path: ./dist<br/>key: build-${{github.sha}}"]
```

The build process executes the following operations:
1. **Environment Setup**: Installs Git, Python 3.10, UV package manager, and Node.js 20 [.github/workflows/release.yml:13-29]().
2. **Repository Checkout**: Clones with full history (`fetch-depth: 0`) and disabled credential persistence (`persist-credentials: false`) [.github/workflows/release.yml:31-35]().
3. **Package Building**: Creates virtual environment with `uv venv`, installs dependencies with `uv sync --frozen`, and builds distribution with `uv build` [.github/workflows/release.yml:38-44]().
4. **Package Validation**: Validates distribution files using `python -m twine check dist/*` after installing `twine==6.0.1` and `pkginfo==1.12.0` [.github/workflows/release.yml:45-46]().
5. **Artifact Caching**: Caches `./dist` directory using cache key `${{ runner.os }}-build-${{ github.sha }}` [.github/workflows/release.yml:51-55]().

Sources: [.github/workflows/release.yml:9-56]()

### release Job

The `release` job [.github/workflows/release.yml:57-101]() runs conditionally when code is pushed to `main` or `pre/beta` branches. The job depends on the `build` job completion (`needs: build`) and executes in the `development` environment [.github/workflows/release.yml:60-61]().

**Release Job Execution Flow**

```mermaid
flowchart LR
    checkout["Checkout repo<br/>actions/checkout@v4.1.1"] --> restore["Restore build artifacts<br/>actions/cache@v3"]
    restore --> semantic["Semantic Release<br/>cycjimmy/semantic-release-action@v4.1.0"]
    semantic --> version["Version determination<br/>@semantic-release/commit-analyzer"]
    version --> notes["Release notes generation<br/>@semantic-release/release-notes-generator"]
    notes --> changelog["Update CHANGELOG.md<br/>@semantic-release/changelog"]
    changelog --> pypi["Publish to PyPI<br/>semantic-release-pypi"]
    pypi --> github["Create GitHub release<br/>@semantic-release/github"]
    github --> git["Commit version updates<br/>@semantic-release/git"]
```

The release job requires specific conditions and permissions:

**Release Condition** [.github/workflows/release.yml:62-65]():
```
github.event_name == 'push' && 
(github.ref == 'refs/heads/main' || github.ref == 'refs/heads/pre/beta') ||
(github.event_name == 'pull_request' && github.event.action == 'closed' && github.event.pull_request.merged &&
 (github.event.pull_request.base.ref == 'main' || github.event.pull_request.base.ref == 'pre/beta'))
```

**Required Permissions** [.github/workflows/release.yml:66-70]():
- `contents: write` - Repository content modifications.
- `issues: write` - Issue management.
- `pull-requests: write` - PR management.
- `id-token: write` - OIDC token generation for PyPI publishing.

Sources: [.github/workflows/release.yml:57-101]()

## Branch Strategy and Release Channels

ScrapeGraphAI's branching strategy is configured in [.releaserc.yml:43-55]() and defines release channels:

| Branch Pattern | Channel Configuration | Release Type | Example Version |
|---------------|---------------------|-------------|-----------------|
| `main` | `name: "main"`, `channel: "stable"` | Production | `2.2.2` |
| `pre/beta` | `name: "pre/beta"`, `channel: "dev"`, `prerelease: "beta"` | Beta prerelease | `2.2.3-beta.1` |
| `+([0-9])?(.{+([0-9]),x}).x` | Maintenance branch pattern | Maintenance | `2.1.8` |

Sources: [.releaserc.yml:43-54](), [.github/workflows/release.yml:62-65](), [pyproject.toml:4]()

## Semantic Release Configuration

The semantic-release configuration in [.releaserc.yml:1-42]() uses the `conventionalcommits` preset to automate versioning based on commit types.

**Commit Type to Version Bump Mapping**

```mermaid
flowchart TD
    commit["Conventional Commit"] --> analyzer["@semantic-release/commit-analyzer"]
    analyzer --> feat{"type: feat"}
    analyzer --> fix{"type: fix"}
    analyzer --> breaking{"Breaking change<br/>(! or BREAKING CHANGE:)"}
    
    feat --> minor["Minor Version Bump<br/>1.x.0"]
    fix --> patch["Patch Version Bump<br/>1.0.x"]
    breaking --> major["Major Version Bump<br/>x.0.0"]
```

**Commit Type Configuration** [.releaserc.yml:11-31]():

| Commit Type | Section in CHANGELOG | Version Bump |
|-------------|---------------------|-------------|
| `feat` | Features | Minor |
| `fix` | Bug Fixes | Patch |
| `chore` | chore | None |
| `docs` | Docs | None |
| `perf` | Perf | None |
| `ci` | CI | None |

Sources: [.releaserc.yml:1-42]()

## Dependency Review Automation

The repository includes a `Dependency review` workflow [.github/workflows/dependency-review.yml:1-39]() that scans pull requests for vulnerable packages.

**Dependency Review Logic**

```mermaid
flowchart LR
    pr["Pull Request to main"] --> checkout["actions/checkout@v4"]
    checkout --> scan["actions/dependency-review-action@v4"]
    scan --> comment["comment-summary-in-pr: always"]
```

This workflow ensures that:
- Manifest files (like `pyproject.toml` or `uv.lock`) are scanned for known vulnerabilities [.github/workflows/dependency-review.yml:11-13]().
- A summary is commented on the PR regardless of the scan result [.github/workflows/dependency-review.yml:36]().
- Security issues are surfaced before merging into the `main` branch.

Sources: [.github/workflows/dependency-review.yml:1-39]()

## Testing in CI/CD

The `Test Suite` workflow [.github/workflows/test-suite.yml:1-52]() runs on pushes to `main`, `pre/beta`, and `dev` branches, and on pull requests to `main` and `pre/beta` [.github/workflows/test-suite.yml:3-7]().

**Test Execution Pipeline**

```mermaid
flowchart TD
    trigger["Push or PR"] --> setup["Set up Python 3.12"]
    setup --> install_uv["Install uv@v4"]
    install_uv --> sync["uv sync"]
    sync --> run_unit["uv run pytest [Deterministic Suites]"]
```

- **Environment**: Uses Python 3.12 [.github/workflows/test-suite.yml:24]().
- **Timeout**: Hard cap of 15 minutes to prevent budget depletion [.github/workflows/test-suite.yml:15]().
- **Deterministic Scope**: Executes only mock-based unit suites (e.g., `tests/test_batch_api.py`, `tests/test_search_graph.py`) to avoid dependencies on live network or API keys [.github/workflows/test-suite.yml:38-52]().

Sources: [.github/workflows/test-suite.yml:1-52]()

## Environment Configuration

The release job requires specific secrets for publishing [.github/workflows/release.yml:99-101]():

| Secret | Usage |
|--------|-------|
| `GITHUB_TOKEN` | Authenticates GitHub API for creating releases and pushing tags. |
| `PYPI_TOKEN` | Authenticates with PyPI for uploading the distribution files via `semantic-release-pypi`. |

The project uses `hatchling` as the build backend [.pyproject.toml:81-82]() and `uv` for environment management [.pyproject.toml:84]().

Sources: [.github/workflows/release.yml:99-101](), [pyproject.toml:80-84]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/russian.md](docs/russian.md)
- [scrapegraphai/builders/__init__.py](scrapegraphai/builders/__init__.py)
- [scrapegraphai/docloaders/__init__.py](scrapegraphai/docloaders/__init__.py)
- [scrapegraphai/docloaders/chromium.py](scrapegraphai/docloaders/chromium.py)
- [scrapegraphai/docloaders/plasmate.py](scrapegraphai/docloaders/plasmate.py)
- [scrapegraphai/graphs/__init__.py](scrapegraphai/graphs/__init__.py)
- [scrapegraphai/graphs/abstract_graph.py](scrapegraphai/graphs/abstract_graph.py)
- [scrapegraphai/graphs/smart_scraper_multi_batch_graph.py](scrapegraphai/graphs/smart_scraper_multi_batch_graph.py)
- [scrapegraphai/helpers/models_tokens.py](scrapegraphai/helpers/models_tokens.py)
- [scrapegraphai/models/__init__.py](scrapegraphai/models/__init__.py)
- [scrapegraphai/nodes/__init__.py](scrapegraphai/nodes/__init__.py)
- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/batch_generate_answer_node.py](scrapegraphai/nodes/batch_generate_answer_node.py)
- [scrapegraphai/nodes/fetch_node.py](scrapegraphai/nodes/fetch_node.py)
- [scrapegraphai/nodes/generate_answer_csv_node.py](scrapegraphai/nodes/generate_answer_csv_node.py)
- [scrapegraphai/nodes/generate_answer_node.py](scrapegraphai/nodes/generate_answer_node.py)
- [scrapegraphai/nodes/generate_answer_omni_node.py](scrapegraphai/nodes/generate_answer_omni_node.py)
- [scrapegraphai/nodes/get_probable_tags_node.py](scrapegraphai/nodes/get_probable_tags_node.py)
- [scrapegraphai/nodes/image_to_text_node.py](scrapegraphai/nodes/image_to_text_node.py)
- [scrapegraphai/nodes/merge_answers_node.py](scrapegraphai/nodes/merge_answers_node.py)
- [scrapegraphai/nodes/parse_node.py](scrapegraphai/nodes/parse_node.py)
- [scrapegraphai/nodes/rag_node.py](scrapegraphai/nodes/rag_node.py)
- [scrapegraphai/nodes/search_internet_node.py](scrapegraphai/nodes/search_internet_node.py)
- [scrapegraphai/nodes/text_to_speech_node.py](scrapegraphai/nodes/text_to_speech_node.py)
- [scrapegraphai/utils/batch_api.py](scrapegraphai/utils/batch_api.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/research_web.py](scrapegraphai/utils/research_web.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [scrapegraphai/utils/split_text_into_chunks.py](scrapegraphai/utils/split_text_into_chunks.py)
- [scrapegraphai/utils/tokenizer.py](scrapegraphai/utils/tokenizer.py)
- [scrapegraphai/utils/tokenizers/tokenizer_ollama.py](scrapegraphai/utils/tokenizers/tokenizer_ollama.py)
- [scrapegraphai/utils/tokenizers/tokenizer_openai.py](scrapegraphai/utils/tokenizers/tokenizer_openai.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_batch_api.py](tests/test_batch_api.py)
- [tests/test_plasmate.py](tests/test_plasmate.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the ScrapeGraphAI codebase. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the framework.

## Core Concepts

### AbstractGraph
The foundational scaffolding class for all scraping pipelines. It handles the initialization of LLM instances, configuration management, and provides the interface for executing the underlying `BaseGraph`.
*   **Implementation**: It uses `_create_llm` to resolve model providers from strings like `openai/gpt-4o` `[scrapegraphai/graphs/abstract_graph.py:180-198]()` and `_create_graph` (abstract) to define the node topology `[scrapegraphai/graphs/abstract_graph.py:80]()`.
*   **Key Files**: Defined in `[scrapegraphai/graphs/abstract_graph.py:27-200]()`.

### BaseGraph
The engine that manages the execution flow of a graph. It orchestrates node transitions, manages the shared state dictionary, and handles conditional branching logic.
*   **Implementation**: It maps `nodes` and `edges` into an executable sequence. It also integrates with `burr` for state persistence and telemetry `[scrapegraphai/graphs/abstract_graph.py:102-108]()`.
*   **Key Files**: Defined in `[scrapegraphai/graphs/base_graph.py:18-180]()`.

### BaseNode
The abstract base class for all functional units in a graph. Every node must implement an `execute` method that receives the current graph state and returns an updated state.
*   **Data Flow**: Nodes use `get_input_keys` to determine which fields to read from the state based on a boolean-like string expression (e.g., `"user_prompt & doc"`) `[scrapegraphai/nodes/generate_answer_node.py:133]()`.
*   **Key Files**: Defined in `[scrapegraphai/nodes/base_node.py]()` (referenced in `[scrapegraphai/nodes/__init__.py:5]()`).

### State
A dictionary passed between nodes during graph execution. It contains all data extracted, processed, or generated during the lifecycle of a scraping task. Common keys include `doc`, `parsed_doc`, `user_prompt`, and `answer`.
*   **Usage**: Seen in `GenerateAnswerNode.process` where it checks for content in `relevant_chunks`, `parsed_doc`, `doc`, or `content` `[scrapegraphai/nodes/generate_answer_node.py:94-101]()`.

**Sources**: `[scrapegraphai/graphs/abstract_graph.py:27-108]()`, `[scrapegraphai/nodes/generate_answer_node.py:94-135]()`, `[scrapegraphai/nodes/__init__.py:1-79]()`.

---

## Technical Terms & Jargon

### Chunking
The process of splitting large documents (HTML/Text) into smaller segments that fit within an LLM's context window. 
*   **Implementation**: `ParseNode` uses `chunk_size` derived from the model's token limit to segment data using `split_text_into_chunks` `[scrapegraphai/nodes/parse_node.py:183-186]()`.

### Headless Mode
A configuration for browser-based loaders (like `ChromiumLoader`) where the browser runs without a graphical user interface.
*   **Implementation**: Controlled via the `headless` flag in `AbstractGraph` `[scrapegraphai/graphs/abstract_graph.py:72]()` and passed to `FetchNode` `[scrapegraphai/nodes/fetch_node.py:48-50]()`.

### Model Tokens
A mapping of LLM model names to their respective context window limits. This is used to calculate chunk sizes for parsing.
*   **Data Source**: A comprehensive dictionary in `[scrapegraphai/helpers/models_tokens.py:5-218]()`.

### RAG (Retrieval-Augmented Generation)
A technique to provide LLMs with relevant context from a large document by retrieving only the most pertinent chunks.
*   **Implementation**: `RAGNode` uses `QdrantClient` to store and query document embeddings `[scrapegraphai/nodes/rag_node.py:47-61]()`.

**Sources**: `[scrapegraphai/nodes/parse_node.py:183-186]()`, `[scrapegraphai/nodes/fetch_node.py:48-50]()`, `[scrapegraphai/helpers/models_tokens.py:5-218]()`, `[scrapegraphai/nodes/rag_node.py:10-106]()`.

---

## Architectural Diagrams

### From Natural Language to Graph Execution
This diagram illustrates how a user's natural language request is transformed into a structured execution by the `SmartScraperGraph`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Extract pricing from example.com'"]
        Config["graph_config (dict)"]
    end

    subgraph "Code Entity Space: SmartScraperGraph"
        SSG["SmartScraperGraph (smart_scraper_graph.py)"]
        LLM["_create_llm() (abstract_graph.py)"]
        GraphInit["_create_graph() (smart_scraper_graph.py)"]
    end

    subgraph "Execution Flow (base_graph.py)"
        FN["FetchNode (fetch_node.py)"]
        PN["ParseNode (parse_node.py)"]
        GAN["GenerateAnswerNode (generate_answer_node.py)"]
    end

    UserPrompt --> SSG
    Config --> SSG
    SSG --> LLM
    SSG --> GraphInit
    GraphInit --> FN
    FN -- "updates state['doc']" --> PN
    PN -- "updates state['parsed_doc']" --> GAN
    GAN -- "returns state['answer']" --> UserPrompt
```
**Sources**: `[scrapegraphai/graphs/abstract_graph.py:27-100]()`, `[scrapegraphai/graphs/smart_scraper_graph.py:72-124]()`, `[scrapegraphai/nodes/fetch_node.py:93-126]()`, `[scrapegraphai/nodes/parse_node.py:150-160]()`.

### Node Communication and State Flow
This diagram shows how nodes interact with the shared `state` dictionary using the `BaseNode` logic.

```mermaid
graph LR
    subgraph "Shared State Dictionary"
        S1["'url': '...'"]
        S2["'doc': '<html>...</html>'"]
        S3["'user_prompt': '...'"]
        S4["'answer': '{...}'"]
    end

    subgraph "Node Execution Logic"
        direction TB
        FetchNode_Exec["FetchNode.execute() (fetch_node.py)"]
        ParseNode_Exec["ParseNode.execute() (parse_node.py)"]
        GenAnswer_Exec["GenerateAnswerNode.execute() (generate_answer_node.py)"]
    end

    S1 -. "input_keys" .-> FetchNode_Exec
    FetchNode_Exec -- "state.update({'doc': ...})" --> S2
    S2 -. "input_keys" .-> ParseNode_Exec
    ParseNode_Exec -- "state.update({'parsed_doc': ...})" --> S2
    S3 -. "input_keys" .-> GenAnswer_Exec
    S2 -. "input_keys" .-> GenAnswer_Exec
    GenAnswer_Exec -- "state.update({'answer': ...})" --> S4
```
**Sources**: `[scrapegraphai/nodes/fetch_node.py:94-128]()`, `[scrapegraphai/nodes/generate_answer_node.py:120-135]()`, `[scrapegraphai/nodes/parse_node.py:150-219]()`.

---

## Node Registry Table

| Node Class | Purpose | Key Input Keys | Key Output Keys |
| :--- | :--- | :--- | :--- |
| `FetchNode` | Retrieves raw content from URL or local file `[scrapegraphai/nodes/fetch_node.py:19-37]()`. | `url`, `local_dir` | `doc` |
| `ParseNode` | Cleans HTML and splits into chunks `[scrapegraphai/nodes/parse_node.py:17-33]()`. | `doc` | `parsed_doc` |
| `GenerateAnswerNode` | Uses LLM to extract data based on prompt `[scrapegraphai/nodes/generate_answer_node.py:32-52]()`. | `user_prompt`, `doc` | `answer` |
| `ConditionalNode` | Routes flow based on state conditions `[scrapegraphai/nodes/conditional_node.py]()`. | Variable | N/A (Branches) |
| `SearchInternetNode` | Generates queries and searches the web `[scrapegraphai/nodes/search_internet_node.py:16-32]()`. | `user_prompt` | `answer` (URLs) |
| `RAGNode` | Compresses tokens and stores in vector DB `[scrapegraphai/nodes/rag_node.py:10-26]()`. | `docs`, `user_prompt` | `relevant_chunks` |

**Sources**: `[scrapegraphai/nodes/__init__.py:38-79]()`.

---

## Web Search Integration
The framework supports multiple search engines via the `search_on_web` utility.

*   **Supported Engines**: `duckduckgo`, `bing`, `searxng`, `serper` `[scrapegraphai/utils/research_web.py:65-69]()`.
*   **Security**: Includes `sanitize_search_query` to prevent injection `[scrapegraphai/utils/research_web.py:122-136]()` and `get_random_user_agent` for rotation `[scrapegraphai/utils/research_web.py:149-157]()`.
*   **Configuration**: Uses `SearchConfig` Pydantic model for validation `[scrapegraphai/utils/research_web.py:47-61]()`.

**Sources**: `[scrapegraphai/utils/research_web.py:1-220]()`.