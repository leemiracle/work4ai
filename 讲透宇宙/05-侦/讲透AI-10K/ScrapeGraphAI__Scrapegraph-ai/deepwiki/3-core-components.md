<!-- source: DeepWiki mcp.deepwiki.com · repo ScrapeGraphAI/Scrapegraph-ai · page 3 Core Components · fetched 2026-11-19 -->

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

