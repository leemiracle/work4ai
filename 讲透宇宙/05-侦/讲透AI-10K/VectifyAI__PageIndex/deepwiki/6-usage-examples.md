<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · page 6 Usage & Examples · fetched 2026-11-19 -->

# Usage & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbook/pageindex-flash-demo.ipynb](cookbook/pageindex-flash-demo.ipynb)
- [cookbook/pageindex-query-pricing-demo.ipynb](cookbook/pageindex-query-pricing-demo.ipynb)
- [cookbook/pageindex-vision-rag.ipynb](cookbook/pageindex-vision-rag.ipynb)
- [pageindex/config.yaml](pageindex/config.yaml)
- [run_pageindex.py](run_pageindex.py)

</details>



This section provides a high-level overview of the practical patterns for using PageIndex. It covers the local CLI tool, the `PageIndexClient` for programmatic use, and the available educational notebooks and benchmark studies.

## Overview

PageIndex is designed to be flexible, supporting both local execution for development and cloud-based integration for production-grade agentic RAG.

| Usage Pattern | Primary Interface | Target Audience | Key Advantage |
| :--- | :--- | :--- | :--- |
| **CLI Tool** | `run_pageindex.py` | Developers | Fast local indexing of PDFs and Markdown files. |
| **SDK Client** | `PageIndexClient` | App Developers | Programmatic access to indexing and retrieval tools. |
| **Cookbook Notebooks** | Jupyter Notebooks | Learners, Developers | Demonstrates various features and use cases. |

Sources: [run_pageindex.py:12-60](), [README.md:79-101]()

## Usage Patterns & Code Entry Points

The following diagram maps user requirements to the specific code entities and files that handle them.

**Diagram: System Entry Points and Retrieval Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserQuery[""What was the 2023 operating margin?""]
        UserDoc["PDF/Markdown Document"]
    end

    subgraph "CodeEntitySpaceLocal" ["Code Entity Space (Local SDK)"]
        CLI[run_pageindex.py]
        PageIndexClientSDK[PageIndexClient]
        
        FlashIndex["page_index_flash()\n(pageindex/flash/__init__.py)"]
        MarkdownIndex["md_to_tree()\n(pageindex/page_index_md.py)"]
        
        RetrieveTools["get_document_structure()\nget_page_content()\n(pageindex/agent_tools.py)"]
    end

    UserDoc --> CLI
    UserDoc --> PageIndexClientSDK
    
    CLI --> FlashIndex
    CLI --> MarkdownIndex
    
    PageIndexClientSDK --> FlashIndex
    PageIndexClientSDK --> MarkdownIndex
    PageIndexClientSDK --> RetrieveTools
    
    UserQuery --> PageIndexClientSDK
```

Sources: [run_pageindex.py:95-121](), [README.md:86-101](), [run_pageindex.py:5-6]()

## Usage Surfaces

### 1. Command Line Interface (CLI)
The `run_pageindex.py` script is the primary entry point for local processing. It handles argument parsing for both PDF (`--pdf_path`) [run_pageindex.py:13]() and Markdown (`--md_path`) [run_pageindex.py:14]() files. It utilizes `ConfigLoader` to merge user arguments with `config.yaml` defaults [run_pageindex.py:104-108](), and dispatches to either `page_index_flash` for fast PDF processing [run_pageindex.py:110]() or `md_to_tree` for Markdown files. The CLI supports various options for controlling indexing mode (`--mode flash` or `--mode standard`) [run_pageindex.py:15-16](), summary generation (`--summary`) [run_pageindex.py:21-22](), and tree optimization (`--optimize`) [run_pageindex.py:23-26]().

For details, see [Command Line Interface](#6.1).

### 2. Cookbook Notebooks
The `cookbook/` directory contains Jupyter notebooks that demonstrate various PageIndex features and usage patterns. These notebooks provide executable examples for common tasks, including:
- **Flash Demo**: Illustrates the default `flash` indexing mode for PDFs [cookbook/pageindex-flash-demo.ipynb:24-32]().
- **Query Pricing Demo**: Shows how to query an existing document collection and estimate token usage and cost [cookbook/pageindex-query-pricing-demo.ipynb:23-28]().
- **Vision RAG**: Demonstrates a vision-based RAG pipeline using PDF page images as visual context, without relying on traditional OCR [cookbook/pageindex-vision-rag.ipynb:62-68]().
- **Multimodal & Citations**: Illustrates integration with multimodal LLMs and grounding references.

For details, see [Cookbook Notebooks](#6.2).

### 3. Benchmarks: PageIndex vs Vector RAG
The repository includes studies such as `cookbook/pageindex-vs-vector-10k` evaluating vectorless tree search against vector RAG baselines over financial and regulatory question sets.

For details, see [Benchmarks: PageIndex vs Vector RAG](#6.3).

### 4. Sample Documents & Expected Outputs
The PageIndex repository includes a collection of sample documents in `examples/documents/` and `tests/data/flash/`. These documents, ranging from annual reports and academic papers to regulatory filings, are used for testing and demonstration purposes. Alongside these documents, reference JSON trees are provided to verify the correctness of the indexing process.

For details, see [Sample Documents & Expected Outputs](#6.4).

## Retrieval Strategy Mapping

The following diagram bridges the conceptual "Reasoning-based Retrieval" to the underlying code functions used across different examples.

**Diagram: Retrieval Logic to Code Implementation**

```mermaid
flowchart LR
    subgraph "ReasoningSteps" ["Reasoning Steps"]
        Step1["1. Understand Document"]
        Step2["2. Navigate Hierarchy"]
        Step3["3. Extract Evidence"]
    end

    subgraph "CodeImplementation" ["Code Implementation (pageindex/agent_tools.py)"]
        BrowseDocs[browse_documents()]
        GetDocStruct[get_document_structure()]
        GetPageContent[get_page_content()]
    end

    subgraph "DataStructures" ["Data Structures"]
        DocManifest[DocStore manifest.json Entry]
        TreeIndex[TreeIndex / Node]
        PageText[Raw Text / Pages]
    end

    Step1 --> BrowseDocs
    Step2 --> GetDocStruct
    Step3 --> GetPageContent

    BrowseDocs --> DocManifest
    GetDocStruct --> TreeIndex
    GetPageContent --> PageText
```

Sources: [README.md:46-54](), [cookbook/pageindex-flash-demo.ipynb:180-185](), [cookbook/pageindex-flash-demo.ipynb:187-192]()

## Summary Table of Key Entry Points

| File / Entity | Role | Key Method / Hook |
| :--- | :--- | :--- |
| `run_pageindex.py` | Local CLI Entry | `argparse` execution [run_pageindex.py:12-60]() |
| `PageIndexClient` | SDK Client | `submit_document()` [README.md:93]() |
| `pageindex/agent_tools.py` | Retrieval Logic | `get_document_structure()` |
| `cookbook/` | Educational Examples | Jupyter Notebooks [cookbook/pageindex-flash-demo.ipynb:1-32]() |

Sources: [run_pageindex.py:1-134](), [cookbook/pageindex-flash-demo.ipynb:1-32]()

---

