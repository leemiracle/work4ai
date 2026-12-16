<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pageindex/agent_tools.py](pageindex/agent_tools.py)
- [pageindex/client.py](pageindex/client.py)
- [pageindex/config.yaml](pageindex/config.yaml)
- [pageindex/utils.py](pageindex/utils.py)
- [run_pageindex.py](run_pageindex.py)
- [tests/data/cloud_mcp_contract.json](tests/data/cloud_mcp_contract.json)
- [tests/test_agent_tools.py](tests/test_agent_tools.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the PageIndex framework. It serves as a comprehensive technical reference for onboarding engineers to understand the implementation details, data structures, and data flow of the system.

## Core Concepts & Indexing Modes

### Vectorless RAG
A retrieval-augmented generation approach that bypasses traditional vector databases and embedding-based similarity search [README.md:43-51](). Instead, it uses LLM reasoning to navigate a hierarchical document tree index, simulating how a human expert scans a Table of Contents (TOC) to find and read relevant sections [README.md:59-71]().

### Tree Index
The primary hierarchical data structure in PageIndex. It is represented as a recursive JSON object containing nodes with fields such as `node_id`, `title`, `summary`, `start_index`, `end_index`, `text`, and `key_items` [tests/test_agent_tools.py:35-44](). It is built via heuristic layout analysis in Flash mode (`page_index_flash`) [pageindex/flash/README.md:3-5](), prompt-driven classic parsing (`page_index_classic`) [run_pageindex.py:121-122](), or Markdown outline parsing (`md_to_tree`) [run_pageindex.py:5-6]().

### Flash vs. Standard Mode
*   **Flash Mode (`page_index_flash`)**: A high-speed, heuristic-driven indexing pipeline using PDFium character-level parsing, layout analysis, column gutter detection, and heading detection without reliance on LLMs for structural parsing [README.md:35](). It is the default indexing mode for local PDF processing [README.md:35]().
*   **Standard Mode (`page_index_classic`)**: A slower, prompt-driven fallback mode that extracts text, checks TOC pages (`find_toc_pages`), verifies physical indices, and uses recursive node splitting with LLMs [run_pageindex.py:41-46]().

### Node and Physical Index
*   **Node**: A discrete logical section of a document within the Tree Index, identified by a zero-padded string `node_id` (e.g., `"0001"`) [tests/test_agent_tools.py:35-44]().
*   **Physical Index**: The exact page or character span indices (`start_index`, `end_index`) mapped to the PDF's physical pages rather than logical numbering [tests/test_agent_tools.py:35-44]().

### Tree Thinning
A optimization procedure applied during Markdown or tree processing (`--if-thinning`, `--thinning-threshold`) where nodes below a specific token threshold or structural depth are pruned, merged, or stripped of raw text to optimize search context windows and reduce token consumption [run_pageindex.py:58-63]().

**Sources:** [README.md:35-71](), [run_pageindex.py:5-122](), [tests/test_agent_tools.py:35-44]()

## Storage & Persistence

### DocStore
The local file-system-based persistence engine (`DocStore` in `pageindex/local_store.py`) that manages document workspaces, storing indexed structures, metadata, page text, and block layouts [tests/test_agent_tools.py:23-51]().

### Manifest
The core JSON control file (`manifest.json`) maintained by `DocStore` that tracks document registration state, processing status, timestamps (`createdAt`), page counts (`pageNum`), folder bindings, and schema versions across local client workspaces [tests/test_agent_tools.py:45-51]().

**Sources:** [tests/test_agent_tools.py:23-51]()

## Retrieval, Chat & Agent Architecture

### Response Envelope
The standard JSON dictionary format emitted by agent tools (`call_tool` in `pageindex/agent_tools.py`) and cloud endpoints, encapsulating execution outcomes (e.g., `{"success": true, ...}` or error states) to ensure robust agent tool error handling without throwing unhandled exceptions [pageindex/agent_tools.py:12-21]().

### MCP Bridge
The Model Context Protocol integration layer (`pageindex/mcp_bridge.py` and `pageindex/agent_tools.py`) that maps PageIndex capabilities into standardized JSON-RPC over HTTP tools (`TOOL_CONTRACT`), enabling seamless execution by external MCP agents such as Claude Code or Cursor [pageindex/agent_tools.py:1-21](), [pageindex/mcp_bridge.py:1-40]().

### Protocol Lanes
The distinct transport and execution channels configured via client abstractions and environment switches (`_ROUTE_ENV` in `pageindex/client.py`), handling native Anthropic routes (`bedrock`, `vertex_ai`, `azure_ai`, `anthropic`) alongside LiteLLM proxy pathways [pageindex/client.py:106-140]().

### Citations & Bounding Boxes (`bbox`)
The grounding mechanism where LLM chat responses embed citation tags (`<doc=…;page=…;block=…>` or `<cite doc=... page=... block=...>`) [pageindex/client.py:53-76](). These are parsed by `_parse_citations()` to resolve precise page references and visual block bounding boxes (`bbox`) for multimodal rendering and verification [pageindex/client.py:79-93]().

### Retry Ladder
The robust error-handling and exponential backoff mechanism (`llm_completion` / retry logic in `pageindex/utils.py`) that handles transient LLM provider rate limits, network timeouts, and model-specific reasoning-effort adjustments across multi-step operations [pageindex/utils.py:37-82]().

### Document Scoping (`doc_id` / `doc_name`)
The context restriction parameters used in tool contracts (`browse_documents`, `get_document_structure`, `get_page_content`) to target specific documents by name, ID, or folder scope (`folder_id`) during multi-document reasoning [pageindex/agent_tools.py:48-64]().

### Beta Headers
Custom HTTP header flags passed to cloud APIs to opt into bleeding-edge features, experimental retrieval endpoints, or evolving metadata schema validations [pageindex/client.py:1-15]().

### Metadata Schemas & Folder Libraries
Typed attribute schemas and hierarchical folder groupings (`folder_id`, `metadata` filters) supported by cloud libraries and client interfaces for structured document filtering and metadata-driven search [tests/test_agent_tools.py:45-51](), [pageindex/agent_tools.py:68-150]().

**Sources:** [pageindex/client.py:53-140](), [pageindex/utils.py:37-82](), [pageindex/agent_tools.py:12-150](), [tests/test_agent_tools.py:23-51]()

## Data Flow Diagrams

### From Document Space to Code Entities
This diagram illustrates the transformation of raw documents and layouts into internal code entities (`PageIndexClient`, `page_index_flash()`, `TreeIndex`, `DocStore`) within the codebase.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DOC["Raw PDF or Markdown Document"]
        LAYOUT["Layout Information / Spans"]
        TEXT["Page Text Content"]
    end

    subgraph "Code_Entity_Space"
        PI_CLIENT["PageIndexClient"]
        FLASH["page_index_flash()"]
        NODE_STRUCT["Node TypedDict"]
        TREE["TreeIndex Recursive Dict"]
        STORE["DocStore and manifest.json"]
    end

    DOC -->|Parsed_by| FLASH
    LAYOUT -->|Heuristics| NODE_STRUCT
    NODE_STRUCT -->|Assembled_into| TREE
    TEXT -->|Persisted_in| STORE
    TREE -->|Stored_by| STORE
    STORE -->|Managed_by| PI_CLIENT
```
**Sources:** [pageindex/client.py:91-103](), [run_pageindex.py:95-110](), [tests/test_agent_tools.py:23-51]()

### Agentic Retrieval & Tool Execution Flow
This diagram maps out how an LLM agent uses tool contracts (`browse_documents()`, `get_document_structure()`, `get_page_content()`) to navigate the `TreeIndex` and retrieve cited text.

```mermaid
graph LR
    subgraph "Reasoning_Agent"
        QUERY["User Query String"]
        AGENT_LLM["Agent LLM gpt-4o or claude"]
    end

    subgraph "Agent_Tools_Layer"
        BROWSE["browse_documents()"]
        STRUCT["get_document_structure()"]
        CONTENT["get_page_content()"]
    end

    QUERY --> AGENT_LLM
    AGENT_LLM -->|Calls| BROWSE
    BROWSE -->|Returns Document List| AGENT_LLM
    AGENT_LLM -->|Calls| STRUCT
    STRUCT -->|Returns TreeIndex Outline| AGENT_LLM
    AGENT_LLM -->|Identifies Node / Page| CONTENT
    CONTENT -->|Returns Page Text & Citations| AGENT_LLM
    AGENT_LLM -->|Synthesizes Response| ANSWER["Final Answer with <cite> Tags"]
```
**Sources:** [pageindex/agent_tools.py:68-220](), [pageindex/client.py:53-93](), [README.md:92-101]()

## Technical Abbreviations

| Abbreviation | Full Term | Context in Codebase |
| :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation | The core architectural pattern of the system [README.md:14](). |
| **MCP** | Model Context Protocol | Integration point for external agents via `mcp_bridge.py` [README.md:21](), [pageindex/mcp_bridge.py:1-40](). |
| **TOC** | Table of Contents | Used for structural extraction and embedded bookmark detection [run_pageindex.py:19-22](). |
| **VLM** | Vision Language Model | Used in multimodal RAG and page rendering flows [pageindex/imaging.py:1-30](). |
| **SDK** | Software Development Kit | The `pageindex` Python package client surface [pageindex/client.py:1](). |

**Sources:** [README.md:14-21](), [run_pageindex.py:19-22](), [pageindex/client.py:1](), [pageindex/imaging.py:1-30](), [pageindex/mcp_bridge.py:1-40]()

## Utility Functions Glossary

*   **`_add_usage`**: Aggregates token usage and caching details into context variables during LLM operations [pageindex/utils.py:65-82]().
*   **`llm_completion`**: Synchronous wrapper providing retry ladders and LiteLLM model normalization across providers [pageindex/utils.py:37-180]().
*   **`extract_json`**: Extracts and parses the first JSON block found in LLM response strings [pageindex/utils.py:255-274]().
*   **`write_node_id`**: Recursively traverses a tree to assign unique 4-digit zero-padded IDs to all nodes [pageindex/utils.py:214-224]().
*   **`structure_to_list`**: Flattens a recursive tree structure into a linear list of nodes [pageindex/utils.py:241-252]().
*   **`_parse_citations`**: Parses `<doc=...;page=...>` and `<cite>` tags from chat outputs to generate grounding citation records [pageindex/client.py:79-93]().

**Sources:** [pageindex/client.py:79-93](), [pageindex/utils.py:37-274]()