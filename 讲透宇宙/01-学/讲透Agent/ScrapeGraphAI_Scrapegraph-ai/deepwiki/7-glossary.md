<!-- source: DeepWiki mcp.deepwiki.com · repo ScrapeGraphAI/Scrapegraph-ai · page 7 Glossary · fetched 2026-11-13 -->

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