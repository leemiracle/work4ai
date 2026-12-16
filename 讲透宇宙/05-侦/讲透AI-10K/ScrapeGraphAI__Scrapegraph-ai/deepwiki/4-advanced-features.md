<!-- source: DeepWiki mcp.deepwiki.com · repo ScrapeGraphAI/Scrapegraph-ai · page 4 Advanced Features · fetched 2026-11-19 -->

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

