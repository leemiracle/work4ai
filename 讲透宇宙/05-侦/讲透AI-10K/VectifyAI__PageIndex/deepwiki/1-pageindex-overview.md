<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · page 1 PageIndex Overview · fetched 2026-11-19 -->

# PageIndex Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/vectorless-rag-dark.svg](assets/vectorless-rag-dark.svg)
- [assets/vectorless-rag-light.svg](assets/vectorless-rag-light.svg)
- [pageindex/config.yaml](pageindex/config.yaml)
- [run_pageindex.py](run_pageindex.py)

</details>



This page introduces the PageIndex framework: what it is, the problem it solves, its core approach, and how the major components relate to each other. It is scoped to the conceptual and structural overview. For installation steps, see [Installation & Requirements](#1.1). For hands-on usage, see [Getting Started](#1.2). For deeper conceptual foundations, see [Core Concepts & Philosophy](#1.3). For architectural details, see [System Architecture](#2).

---

## What PageIndex Is

PageIndex is a **vectorless, reasoning-based RAG** system. Instead of embedding document text into a vector database and retrieving by similarity, PageIndex builds a **hierarchical tree index** — modeled on a table of contents — and uses LLMs to *reason* over that index to find relevant sections [README.md:43-51]().

The motivation is direct: **similarity ≠ relevance**. Vector similarity search approximates relevance by proximity in embedding space, which breaks down for professional documents that require domain expertise and multi-step reasoning to understand. PageIndex treats retrieval as a reasoning problem [README.md:45-47]().

The system operates in two phases:

| Phase | What happens |
|---|---|
| **Index generation** | A PDF or Markdown document is processed into a structured JSON tree of titled, page-ranged nodes with LLM-generated summaries [README.md:49](). |
| **Retrieval** | An LLM navigates the tree using a search prompt, selects relevant nodes by `node_id`, and fetches the full text of those nodes for answer generation [README.md:50](). |

This approach powers a reasoning-based RAG system designed for complex, long-form documents [README.md:71]().

**Sources:** [README.md:43-75]()

---

## Core Distinctions from Vector-Based RAG

| Property | Traditional Vector RAG | PageIndex |
|---|---|---|
| Retrieval mechanism | Embedding similarity | LLM reasoning over tree index [README.md:69]() |
| Document representation | Flat chunks in a vector DB | Hierarchical tree index [README.md:67]() |
| Chunking | Required | Not used (natural sections) [README.md:68]() |
| Vector database | Required | Not used [README.md:61]() |
| Explainability | Low (approximate, opaque) | High (traceable, explicit references) [README.md:70]() |
| Context-Awareness | Limited to query embedding | High (conversation history, domain knowledge) [README.md:71]() |

**Sources:** [README.md:61-75]()

---

## How PageIndex Works — Conceptual Flow

### Diagram: PageIndex Two-Phase Operation
```mermaid
flowchart TD
    Doc["Document (PDF or Markdown)"] --> Phase1

    subgraph Phase1 ["Phase 1 — Index Generation (one-time)"]
        TextExt["Text extraction (page_index_classic.py / page_index_md.py)"] --> TocDet["TOC detection + structure extraction (page_index_flash / page_index_classic)"]
        TocDet --> TreeConst["Hierarchical tree construction (md_to_tree / page_index_main)"]
        TreeConst --> LLMSum["LLM summary generation (generate_summaries_for_structure)"]
        LLMSum --> JSONOut["JSON output (TreeIndex structure)"]
    end

    subgraph Phase2 ["Phase 2 — Retrieval (per query)"]
        UserQuery["User query"] --> SearchPrompt["search_prompt (query + compact tree JSON)"]
        JSONOut --> SearchPrompt
        SearchPrompt --> LLMSearch["LLM tree search → node_list of node_ids"]
        LLMSearch --> FetchText["Fetch node text by node_id"]
        FetchText --> LLMAns["LLM answer generation (query + full node text)"]
        LLMAns --> FinalAns["Answer"]
    end
```

**Sources:** [README.md:43-61](), [pageindex/__init__.py:10-13]()

---

## The Tree Index Structure

PageIndex produces a recursive JSON tree. Each node represents a document section with a title, page range, LLM-generated summary, and optionally the full text of that section.

```jsonc
{
  "title": "Financial Stability",
  "node_id": "0006",
  "start_index": 21,
  "end_index": 22,
  "summary": "The Federal Reserve ...",
  "nodes": [
    {
      "title": "Monitoring Financial Vulnerabilities",
      "node_id": "0007",
      "start_index": 22,
      "end_index": 28,
      "summary": "The Federal Reserve's monitoring ..."
    }
  ]
}
```

Key fields defined in `types.py`:

| Field | Type | Description |
|---|---|---|
| `node_id` | string | Zero-padded numeric ID, e.g. `"0007"` |
| `title` | string | Section title extracted or verified from the document |
| `start_index` | int | First page of this section (0-based) |
| `end_index` | int | Last page of this section (exclusive) |
| `summary` | string | LLM-generated summary of this node's content |
| `nodes` | array | Child nodes (recursive) |

For complete field definitions, see [Data Model & Tree Structure](#2.3).

**Sources:** [README.md:49-51](), [pageindex/types.py:1-20]()

---

## Repository Components at a Glance

The `pageindex` package exposes core functionality through its initialization module `__init__.py` [pageindex/__init__.py:4-21]().

### Diagram: Component Map — Code Entities
```mermaid
graph TD
    subgraph pkg ["pageindex/ (importable package)"]
        Init["__init__.py exports: PageIndexClient, page_index_flash, md_to_tree"]
        Classic["page_index_classic.py page_index, page_index_main"]
        Md["page_index_md.py md_to_tree, build_tree_from_nodes"]
        Flash["flash/ page_index_flash (Heuristic extraction)"]
        Utils["utils.py llm_completion, get_page_tokens, write_node_id"]
        Client["client.py PageIndexClient, PageIndexLocalClient"]
        Tools["agent_tools.py browse_documents, get_page_content"]
    end

    RunScript["run_pageindex.py CLI entrypoint"] --> Init
    Init --> Classic
    Init --> Md
    Classic --> Utils
    Md --> Utils
    Client --> Tools
```

**Sources:** [pageindex/__init__.py:1-50](), [README.md:34-37](), [run_pageindex.py:4-6]()

---

## Document Processing — Two Pipelines

PageIndex handles two input formats. The CLI entry point `run_pageindex.py` forks based on whether a PDF or Markdown path is provided [run_pageindex.py:15-16](). PDF processing further forks into **Flash** (heuristic) or **Standard** (LLM-heavy) modes [run_pageindex.py:17-18]().

### Diagram: PDF vs. Markdown Processing Pipelines
```mermaid
flowchart LR
    RunScript["run_pageindex.py"] -->|"--pdf_path"| PDFPIPE
    RunScript -->|"--md_path"| MDPIPE

    subgraph PDFPIPE ["PDF path"]
        FlashFn["page_index_flash()"] -->|"--mode flash"| FLASH["Heuristic Extraction"]
        StdFn["page_index_main()"] -->|"--mode standard"| STD["LLM-based TOC Extraction"]
    end

    subgraph MDPIPE ["Markdown path"]
        MdFn["md_to_tree()"] --> BuildTree["build_tree_from_nodes()"]
    end

    FLASH --> OUT
    STD --> OUT
    BuildTree --> OUT

    OUT["TreeIndex Structure (JSON tree)"]
```

For full pipeline details, see [Document Processing Pipeline](#2.2).

**Sources:** [run_pageindex.py:15-110](), [pageindex/__init__.py:23-31]()

---

## Deployment Options

PageIndex can be run locally or accessed via cloud services. The same core document intelligence is reachable through several interfaces [README.md:34-37]():

| Mode | Interface | Entry point |
|---|---|---|
| Self-hosted CLI | `run_pageindex.py` | `python run_pageindex.py --pdf_path ...` [run_pageindex.py:12-16]() |
| Self-hosted package | `pageindex` Python package | `from pageindex import PageIndexClient` [pageindex/__init__.py:4]() |
| Cloud SDK | `PageIndexClient` | `client = PageIndexClient(api_key="...")` [README.md:92]() |
| Cloud Chat UI | PageIndex Chat | `chat.pageindex.ai` [README.md:37]() |
| Agent integration | MCP Bridge | `mcp_bridge.py` [pageindex/__init__.py:30]() |

For a detailed comparison, see [Cloud vs Self-Hosted Deployment](#2.5).

**Sources:** [README.md:34-37](), [README.md:92-101](), [pageindex/__init__.py:4-31]()

---

## Wiki Map & Child Pages

The wiki is organized into the following detailed child sections:

### 1.1. Installation & Requirements
Covers software prerequisites, package installation via `pip` or `poetry`, optional feature extras (`claude`, `openai`, `anthropic`), pinned dependencies in `requirements.txt`, and API key configuration via `.env` [README.md:78-87](). For details, see [Installation & Requirements](#1.1).

### 1.2. Getting Started
Provides the minimal path to a working index using `run_pageindex.py` on a sample document, a quickstart guide for `PageIndexClient`, and instructions on reading the resulting JSON tree [README.md:83-97](), [run_pageindex.py:10-25](). For details, see [Getting Started](#1.2).

### 1.3. Core Concepts & Philosophy
Explores the theoretical foundations of vectorless RAG, tree-based indexing, reasoning-based retrieval, the elimination of chunking, flash versus standard indexing modes, and how the system simulates human expert document navigation [README.md:43-71](). For details, see [Core Concepts & Philosophy](#1.3).

**Sources:** [README.md:43-111](), [run_pageindex.py:10-56]()

---

