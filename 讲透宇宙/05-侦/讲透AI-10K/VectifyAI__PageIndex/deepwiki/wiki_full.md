# Page: PageIndex Overview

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

# Page: Installation & Requirements

# Installation & Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/_version.py](pageindex/_version.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_package_surface.py](tests/test_package_surface.py)

</details>



## Purpose and Scope

This page covers software prerequisites, package installation procedures via `pip` and `poetry`, optional `pyproject.toml` extras (`claude`, `openai`, `anthropic`), pinned dependencies defined in `requirements.txt`, and API key configuration using `.env`. It applies to both local command-line usage and programmatic integration of the `pageindex` package.

Sources: [pyproject.toml:1-60](), [requirements.txt:1-16]()

---

## Prerequisites

| Requirement | Minimum Version | Code Entity / Notes |
|---|---|---|
| Python | `>=3.10` | Enforced in `pyproject.toml` [pyproject.toml:28-28]() |
| pip / poetry | Current stable | Package management toolchain |
| LLM API Key | — | Universal provider access managed via `litellm` [requirements.txt:2-2]() |
| Environment Loader | `python-dotenv>=1.2.2` | Parses `.env` configurations [requirements.txt:12-12]() |

No vector database, embedding model, or GPU acceleration is required for core tree generation.

Sources: [pyproject.toml:27-28](), [requirements.txt:1-16]()

---

## Python Dependencies & Poetry Extras

Core runtime dependencies are pinned in `requirements.txt` [requirements.txt:1-16](). Optional framework integrations are defined as poetry extras in `pyproject.toml` [pyproject.toml:56-60]().

| Package | Version / Constraint | Role in Codebase |
|---|---|---|
| `litellm` | `>=1.105.1,<1.106` | Universal LLM completion interface called by `utils.py` [requirements.txt:2-2](), [pyproject.toml:40-40]() |
| `openai` | `>=2.45.0` | Primary provider client SDK [requirements.txt:3-3]() |
| `requests` | `>=2.28.0` | HTTP communications layer [requirements.txt:4-4]() |
| `urllib3` | `>=1.26` | Manages connection pools and retry policies [requirements.txt:6-6]() |
| `openai-agents` | `>=0.20.0` | Agentic loop and tool orchestration [requirements.txt:7-7]() |
| `mcp` | `>=1.19.0,<3` | Model Context Protocol server/client implementation [requirements.txt:8-8]() |
| `pypdfium2` | `>=5` | Character-level PDF parsing engine in `flash/` [requirements.txt:11-11](), [pyproject.toml:42-42]() |
| `PyPDF2` | `>=3.0.0` | Legacy PDF extraction fallback [requirements.txt:10-10](), [pyproject.toml:41-41]() |
| `python-dotenv` | `>=1.0.0` | Environment injection via `load_dotenv()` [requirements.txt:12-12](), [pyproject.toml:45-45]() |
| `pyyaml` | `>=6.0` | Configuration parsing for `config.yaml` [requirements.txt:13-13](), [pyproject.toml:46-46]() |
| `regex` | `>=2024.0.0` | Advanced token and string pattern matching [requirements.txt:14-14]() |
| `sortedcontainers`| `==2.4.0` | Ordered collection structures [requirements.txt:15-15]() |
| `Pillow` | `>=9.0` | Image rendering and multimodal asset processing [requirements.txt:16-16]() |

### Poetry Extras
Optional dependencies extend the core SDK for specific agent frameworks:
- `claude`: Installs `claude-agent-sdk (>=0.2.166)` for Claude integration [pyproject.toml:51-57]().
- `openai`: Empty extra maintained for installation parity `pageindex[openai]` [pyproject.toml:58-59]().
- `anthropic`: Installs `anthropic (>=0.122.0)` for native Anthropic API support [pyproject.toml:54-60]().

Sources: [pyproject.toml:27-60](), [requirements.txt:1-16]()

---

## Dependency Map

This diagram bridges external package requirements to internal code entities within the package.

**Diagram: External dependency bindings per module**

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        PI["page_index_classic.py"]
        MD["page_index_md.py"]
        UT["utils.py"]
        FLASH["pageindex/flash/"]
    end

    subgraph "ExternalPackageSpace"
        LIT["litellm"]
        PDFIUM["pypdfium2"]
        PYPDF["PyPDF2"]
        DOTENV["python-dotenv"]
        YAML["pyyaml"]
        AGENTS["openai-agents"]
    end

    PI -->|"uses_pypdfium2"| PDFIUM
    PI -->|"uses_pypdf2"| PYPDF
    PI -->|"calls_utils"| UT
    MD -->|"calls_utils"| UT
    FLASH -->|"calls_utils"| UT
    UT -->|"llm_completion"| LIT
    UT -->|"load_dotenv"| DOTENV
    UT -->|"ConfigLoader"| YAML
    AGENTS -->|"orchestrates_tools"| UT
```

Sources: [pyproject.toml:27-60](), [requirements.txt:1-16]()

---

## Installation Steps

### Step 1 — Clone the Repository

```bash
git clone https://github.com/VectifyAI/PageIndex.git
cd PageIndex
```

### Step 2 — Install Dependencies and Extras

Install base packages using `pip`:

```bash
pip3 install -r requirements.txt
```

Alternatively, install via Poetry with optional feature extras:

```bash
poetry install --extras "claude anthropic"
```

### Step 3 — Configure Environment Variables

Create a `.env` file in the root directory.

```env
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
```

The system automatically resolves these keys using `python-dotenv` [requirements.txt:12-12]() and passes them to `litellm` [requirements.txt:2-2]().

Sources: [requirements.txt:1-16](), [pyproject.toml:27-60]()

---

## Setup Flow Summary

This diagram maps configuration and initialization sequences to execution code paths, bridging natural language spaces to concrete code entities.

**Diagram: Installation setup to execution flow**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserSetup["UserEnvironmentSetup"]
    end

    subgraph "CodeEntitySpace"
        CLI["run_pageindex.py"]
        Client["PageIndexClient"]
        Init["pageindex/__init__.py"]
        Classic["page_index_classic.py"]
        Markdown["page_index_md.py"]
        FlashSys["pageindex/flash/"]
        Config["ConfigLoader"]
        LLM["litellm.completion"]
    end

    UserSetup -->|"executes_cli"| CLI
    UserSetup -->|"instantiates_client"| Client
    CLI -->|"imports_package"| Init
    Client -->|"imports_package"| Init
    Init -->|"routes_classic"| Classic
    Init -->|"routes_markdown"| Markdown
    Init -->|"routes_flash"| FlashSys
    Classic -->|"loads_config"| Config
    Markdown -->|"loads_config"| Config
    FlashSys -->|"loads_config"| Config
    Config -->|"calls_llm"| LLM
```

Sources: [requirements.txt:1-16](), [pyproject.toml:1-60]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pageindex/client.py](pageindex/client.py)
- [pageindex/config.yaml](pageindex/config.yaml)
- [run_pageindex.py](run_pageindex.py)

</details>



This page outlines the minimal path to a working index using the `run_pageindex.py` script on sample documents, the `PageIndexClient` Python quickstart, and inspecting the resulting JSON tree. It serves as the hands-on entry point for self-hosted and local SDK usage.

Sources: [README.md:33-36](), [run_pageindex.py:1-10]()

---

## 1. Python SDK Quickstart (`PageIndexClient`)

The fastest way to programmatically index and query documents in Python is through `PageIndexClient` defined in `pageindex/client.py`. It handles document submission and retrieval reasoning via configured LLM slots.

```python
import os
from pageindex import PageIndexClient

os.environ["OPENAI_API_KEY"] = "your-openai-key"

client = PageIndexClient(
    index="gpt-6-luna",                 # model to build the tree index
    chat="gpt-6-sol",                   # model to search the tree
)
doc_id = client.submit_document("report.pdf")["doc_id"]

answer = client.chat("What was the 2023 operating margin?", doc_id=doc_id)
print(answer)
```

**Diagram: SDK Client Execution Bridge (Natural Language Space to Code Entity Space)**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserQuery["User Document Query"]
        DocumentFile["Raw PDF Document"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ClientInit["PageIndexClient.__init__()"]
        SubmitDoc["PageIndexClient.submit_document()"]
        ChatEngine["PageIndexClient.chat()"]
        LocalAPI["LocalAPI / CloudAPI adapter"]
    end

    DocumentFile --> SubmitDoc
    SubmitDoc --> LocalAPI
    UserQuery --> ChatEngine
    ClientInit --> SubmitDoc
    ClientInit --> ChatEngine
```

Sources: [README.md:79-97](), [pageindex/client.py:1-15]()

---

## 2. Command Line Interface (`run_pageindex.py`)

To generate document trees from the command line without writing Python scripts, use `run_pageindex.py`. It accepts either `--pdf_path` or `--md_path` and supports `--mode flash` (default) or `--mode standard`.

```bash
python3 run_pageindex.py --pdf_path /path/to/your/document.pdf --mode flash
```

For Markdown files, the CLI invokes `md_to_tree()`:

```bash
python3 run_pageindex.py --md_path /path/to/your/document.md
```

**Diagram: CLI Pipeline Bridge (Natural Language Space to Code Entity Space)**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CLIArguments["Command Line Arguments"]
        RawDocument["Input PDF / Markdown File"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Entry["run_pageindex.py"]
        ConfigLoaderClass["ConfigLoader.load()"]
        FlashEngine["pageindex.flash.page_index_flash()"]
        ClassicEngine["pageindex.page_index_classic"]
        MarkdownEngine["pageindex.page_index_md.md_to_tree()"]
    end

    CLIArguments --> Entry
    RawDocument --> Entry
    Entry --> ConfigLoaderClass
    Entry --> FlashEngine
    Entry --> ClassicEngine
    Entry --> MarkdownEngine
```

Sources: [run_pageindex.py:1-112](), [pageindex/page_index_md.py:1-10]()

---

## 3. Reading the Resulting JSON Tree

Generated indices are serialized into JSON trees. Each node in the hierarchy represents a distinct section of the document, containing structural metadata and page boundaries.

| Field | Type | Description |
|---|---|---|
| `title` | `str` | The heading or title of the section. |
| `node_id` | `str` | Unique node identifier (e.g., `"0001"`). |
| `start_index` | `int` | Starting page number (PDF) or line number (Markdown). |
| `end_index` | `int` | Ending page number (PDF) or line number (Markdown). |
| `summary` | `str` | LLM-generated summary of the section (optional). |
| `nodes` | `list` | Nested array of child section nodes. |

Sources: [pageindex/config.yaml:1-15](), [run_pageindex.py:40-48]()

---

## 4. Optional Parameters & Overrides

You can fine-tune extraction behavior using CLI flags that override defaults specified in `pageindex/config.yaml`.

* `--index-model`: Overrides the default model used for building the tree structure.
* `--summary-model`: Specifies the model used specifically for node summarization.
* `--max-pages-per-node`: Limits the page span for leaf nodes in standard PDF mode.
* `--optimize`: Controls tree optimization passes (`full`, `merge`, or `off`) in flash mode.

Sources: [run_pageindex.py:25-45](), [pageindex/config.yaml:1-15]()

---

# Page: Core Concepts & Philosophy

# Core Concepts & Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/financebench-dark.png](assets/financebench-dark.png)
- [assets/financebench-light.png](assets/financebench-light.png)
- [assets/query-cost-dark.png](assets/query-cost-dark.png)
- [assets/query-cost-light.png](assets/query-cost-light.png)
- [pageindex/config.yaml](pageindex/config.yaml)
- [run_pageindex.py](run_pageindex.py)

</details>



## Purpose and Scope
This page establishes the theoretical foundations and design principles underlying the PageIndex framework. It details why vectorless, tree-based indexing and reasoning-based retrieval supersede traditional vector similarity RAG for complex professional documents, contrasting flash and standard indexing engines, outlining benchmark economics, and mapping high-level concepts directly to codebase entities.

Sources: [README.md:14-17](), [README.md:42-46]()

---

## The Core Problem: Similarity ≠ Relevance
Traditional vector-based RAG retrieves document chunks by computing the embedding distance between a query vector and chunk vectors. This conflates *semantic similarity* with *relevance*. In professional documents—such as financial filings, legal contracts, and technical specifications—similarity and relevance diverge significantly:

| Property | Semantic Similarity (Vector RAG) | Relevance (PageIndex) |
|---|---|---|
| **Mechanism** | Cosine distance in dense embedding space | LLM reasoning over a structured document tree |
| **Index Artifact** | Dense vector embeddings in a vector database | Hierarchical tree JSON (`tree.json`) |
| **Failure Mode** | Misses relevant content phrased differently; retrieves similar but incorrect chunks | Bounded by tree outline quality and context length |
| **Traceability** | Opaque numerical distance scores | Explicit reasoning trace (`thinking` field) |

PageIndex replaces vector similarity search with structured reasoning [README.md:44-50]().

Sources: [README.md:42-56]()

---

## Flash vs. Standard Indexing Philosophy
PageIndex supports two primary ingestion pathways for PDFs, each embodying a distinct tradeoff between speed, structure extraction depth, and token economy:

- **Flash Indexing (`pageindex.flash`)**: Designed for fast, layout-driven tree generation on text-based PDFs. It parses character streams via PDFium (`parser_pdfium_charlevel`), groups them into `SpanLines` and `Blocks`, detects columns and headings using geometric and heuristic analysis, and assembles an outline. It operates deterministically before optionally invoking an LLM for summarization and tree optimization (`pageindex/flash/__init__.py:5()`, [run_pageindex.py:15-27]()).
- **Standard Indexing (`page_index_classic.py`)**: Designed for deep structural extraction using LLM-guided table-of-contents detection (`find_toc_pages`, `toc_extractor`), physical index verification, and recursive node splitting.

Sources: [README.md:34](), [run_pageindex.py:13-27](), [pageindex/flash/__init__.py:5]()

---

## The Two-Phase Design
PageIndex executes retrieval in two decoupled phases for every query [README.md:47-56]():

1. **Phase 1 — Index Generation (Offline / One-time)**: Parses raw document bytes into a hierarchical tree structure via `page_index_classic()`, `page_index_flash()` [pageindex/flash/__init__.py:5](), or `md_to_tree()` [pageindex/page_index_md.py:5]().
2. **Phase 2 — Retrieval & Answering (Online / Per-query)**: Sends a compact JSON tree (omitting full text) alongside the user query to an LLM, which reasons over the hierarchy to return a list of `node_id` references, followed by full-text extraction and answer generation.

**Diagram: Two-Phase Lifecycle bridging Natural Language to Code Entities**

```mermaid
sequenceDiagram
    participant NL as "User_NaturalLanguage"
    participant CLI as "run_pageindex.py_PageIndexClient"
    participant Engine as "page_index_flash_page_index_classic"
    participant Store as "LocalStore_doc_json"
    participant Search as "LLM_Reasoning_search_prompt"

    Note over NL,Engine: "Phase_1_Offline_Ingestion"
    NL->>CLI: "Submit document path"
    CLI->>Engine: "Invoke indexing pipeline"
    Engine->>Store: "Persist hierarchical tree structure"

    Note over NL,Search: "Phase_2_Online_Retrieval"
    NL->>CLI: "Submit query string"
    CLI->>Store: "Fetch compact tree"
    CLI->>Search: "Execute reasoning-based retrieval"
    Search-->>CLI: "Return node_ids and answer"
```
Sources: [README.md:47-56](), [run_pageindex.py:11-107](), [pageindex/flash/__init__.py:5]()

---

## Vectorless Indexing
PageIndex makes no use of embedding models or vector databases during indexing or retrieval [README.md:65-72](). 

- No vector embeddings are generated from text chunks.
- No approximate nearest-neighbor search (`ANN`) is executed.
- Indexing relies entirely on structural organization (table of contents, layout headings, Markdown markers).

The index contains structural nodes with titles, page ranges, summaries, and raw text fields.

**Diagram: Index Content vs Excluded Artifacts**

```mermaid
graph LR
    subgraph "Index Content (TreeNode)"
        A["title_string"]
        B["node_id_string"]
        C["start_end_index_int"]
        D["summary_llm_generated"]
        E["text_raw_section_content"]
    end

    subgraph "Excluded Vector RAG Artifacts"
        F["embedding_vectors"]
        G["vector_database_index"]
        H["fixed_size_chunks"]
        I["similarity_scores"]
    end
```
Sources: [README.md:65-72]()

---

## Tree-Based Document Structure
A PageIndex tree mirrors the logical hierarchy of a document table of contents. Each node maintains stable identifiers (`node_id`), page boundaries (`start_index`, `end_index`), summaries, and raw text.

**Diagram: Tree Node Schema & Retrieval Mapping**

```mermaid
graph TD
    subgraph TreeNodeSchema ["Data Model (types.py)"]
        NID["node_id_string"]
        TTL["title_string"]
        SUM["summary_string"]
        TXT["text_string"]
        CHI["nodes_List_TreeNode"]
    end

    subgraph RetrievalMapping ["Phase 2 Binding"]
        NID -->|create_node_mapping| MAP["Node ID Lookup Dictionary"]
        SUM -->|remove_fields| COMP["Compact Tree for LLM"]
        TXT -->|lookup by node_id| ANS["Full Section Text for Generation"]
    end
```
Sources: [README.md:49-56]()

---

## No Chunking
Traditional RAG splits documents into arbitrary fixed-size chunks (e.g., 512 tokens), which breaks semantic flow, severs context across boundaries, and lacks hierarchical awareness. PageIndex avoids chunking by aligning nodes with natural document sections. 

Upper bounds enforced by `max_page_num_each_node` and `max_token_num_each_node` in `config.yaml` [pageindex/config.yaml:10-11]() trigger recursive subdivision along internal structural boundaries rather than arbitrary character offsets.

Sources: [README.md:65-72](), [pageindex/config.yaml:10-11]()

---

## Reasoning-Based Retrieval
During Phase 2, the LLM receives a compact JSON tree (stripped of raw text) and reasons explicitly about relevant sections. The response includes a `thinking` trace and a `node_list` of selected identifiers, resolved via node mapping dictionaries.

**Diagram: Retrieval Execution Flow**

```mermaid
flowchart TD
    Q["User Query"] --> P1["search_prompt Construction"]
    T["Tree JSON"] --> RF["remove_fields_text"]
    RF --> P1
    P1 --> LLM["llm_completion_llm_acompletion"]
    LLM --> RES["JSON Response: thinking_node_list"]
    RES --> MAP["create_node_mapping"]
    MAP --> GET["Fetch node text for node_id"]
    GET --> ANS["Answer Generation Prompt"]
    ANS --> OUT["Final Answer"]
```
Sources: [README.md:44-50]()

---

## Human-Like Navigation
PageIndex simulates how human experts navigate long technical documents:
1. Skim the hierarchical table of contents (tree index structure).
2. Evaluate section titles and summaries using domain context.
3. Drill down into specific sections for deep reading (`text` retrieval).

Sources: [README.md:47-51]()

---

## Benchmark Claims & Economics
Building a tree locally runs **about $0.001 per page** (e.g., using `index_model` configs), allowing a 1,000-page textbook to be indexed for just over a dollar within a few minutes [README.md:120-121](). Once indexed, queries reuse the structure, cutting downstream token costs significantly.

Sources: [README.md:116-129]()

---

## Concept-to-Code Mapping

| Philosophical Concept | Concrete Code Entity | File Path |
|---|---|---|
| Flash Ingestion & Layout Parsing | `page_index_flash()` | `pageindex/flash/__init__.py` |
| Classic PDF Ingestion & TOC Detection | `page_index_classic()` | `pageindex/page_index_classic.py` |
| Markdown Structural Parsing | `md_to_tree()` | `pageindex/page_index_md.py` |
| Tree Optimization & Merging | `optimize_tree()` | `pageindex/tree_optimize.py` |
| Upper Bounds / No Chunking Guardrails | `max_page_num_each_node`, `max_token_num_each_node` | `pageindex/config.yaml` |
| Large Node Subdivision | `process_large_node_recursively()` | `pageindex/page_index_classic.py` |
| Compact Tree Transformation | `remove_fields()` | `pageindex/utils.py` |
| Node ID Resolution | `create_node_mapping()` | `pageindex/utils.py` |

**Diagram: Architecture to Code Mapping**

```mermaid
graph TD
    subgraph IngestionCode ["Ingestion Layer"]
        PF["page_index_flash"]
        PC["page_index_classic"]
        MD["md_to_tree"]
    end

    subgraph OptimizationCode ["Optimization Layer"]
        OPT["optimize_tree"]
        PLR["process_large_node_recursively"]
    end

    subgraph UtilityCode ["Utility & Retrieval Layer"]
        RF["remove_fields"]
        NM["create_node_mapping"]
        LLM["llm_completion"]
    end

    PF --> OPT
    PC --> PLR
    MD --> OPT
    OPT --> RF
    PLR --> RF
    RF --> LLM
    NM --> LLM
```
Sources: [pageindex/config.yaml](), [run_pageindex.py]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/__init__.py](pageindex/__init__.py)
- [pageindex/chat_stream.py](pageindex/chat_stream.py)
- [pageindex/client.py](pageindex/client.py)
- [pageindex/cloud_api.py](pageindex/cloud_api.py)

</details>



This page describes the structural organization of the PageIndex system: how the indexing engines, local/cloud storage, API adapters, client SDK, and chat/agent layers fit together. It serves as an orientation map before diving into the detailed child pages.

- For module-level internals and exported surfaces, see [Core Components](#2.1)
- For the step-by-step document ingestion flow, see [Document Processing Pipeline](#2.2)
- For JSON schemas and TypedDict definitions, see [Data Model & Tree Structure](#2.3)
- For config options and backend resolution, see [Configuration System](#2.4)
- For self-hosted vs. managed cloud deployment, see [Cloud vs Self-Hosted Deployment](#2.5)

Sources: [pageindex/__init__.py:1-25](), [pageindex/client.py:1-15]()

---

## Architecture Overview

The PageIndex framework is designed around a vectorless, reasoning-based RAG architecture where documents are transformed into hierarchical tree indices rather than split into fixed-size chunks. The system bridges high-level user queries directly to precise document nodes via the client SDK, storage layers, and agent tools.

**Diagram: Indexing & Storage Engine Bridge**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Indexing & Storage"]
        PDFDoc["Raw PDF Document"]
        FlashEngine["Flash Heuristic Indexer"]
        ClassicEngine["Standard LLM Indexer"]
        MarkdownEngine["Markdown Tree Converter"]
        DocStore["Local Document Store"]
    end

    subgraph CodeEntitySpace ["Code Entity Space: Modules & Functions"]
        PDFDoc -->|"submit_document()"| LocalAPI["LocalAPI in local_api.py"]
        FlashEngine -->|"page_index_flash()"| FlashMod["pageindex.flash"]
        ClassicEngine -->|"page_index()"| ClassicMod["pageindex.page_index_classic"]
        MarkdownEngine -->|"md_to_tree()"| MdMod["pageindex.page_index_md"]
        LocalAPI -->|"DocStore"| StoreMod["LocalStore in local_store.py"]
        StoreMod -->|"writes manifest/tree"| Persistence["manifest.json & tree.json"]
    end
```
Sources: [pageindex/local_api.py:1-40](), [pageindex/local_store.py:1-30](), [pageindex/__init__.py:10-15]()

---

## Client SDK & Agent Retrieval Layer

Clients interact with PageIndex via `PageIndexClient` [pageindex/client.py:1-15]() and its pinned subclasses (`PageIndexCloudClient`, `PageIndexLocalClient`), which abstract away whether operations target a local SQLite/JSON workspace (`LocalAPI`) or the managed cloud service (`CloudAPI` in [pageindex/cloud_api.py:20-28]()).

**Diagram: Client & Retrieval Layer Bridge**
```mermaid
graph TD
    subgraph NLSpace ["Natural Language Space: Client & Retrieval"]
        UserQuery["User Chat or Query"]
        AgentTools["Agent Navigation Tools"]
        CloudBackend["Managed Cloud Service"]
    end

    subgraph CodeSpace ["Code Entity Space: Classes & Handlers"]
        UserQuery -->|"client.chat()"| ClientClass["PageIndexClient in client.py"]
        ClientClass -->|"local mode"| LocalAPIClass["LocalAPI in local_api.py"]
        ClientClass -->|"cloud mode"| CloudAPIClass["CloudAPI in cloud_api.py"]
        AgentTools -->|"TOOL_CONTRACT"| ToolsMod["agent_tools.py"]
        ToolsMod -->|"browse_documents / get_page_content"| StoreAccess["DocStore"]
        CloudAPIClass -->|"HTTP requests"| CloudBackend
    end
```
Sources: [pageindex/client.py:1-15](), [pageindex/cloud_api.py:20-28]()

---

## Summary of Sub-Modules and Child Pages

The core components of the `pageindex` package are distributed across specialized modules. Below is a high-level mapping to the detailed child pages:

| Sub-Topic | Primary Modules | Child Page Reference |
|---|---|---|
| **Core Modules & Surface** | `client.py`, `local_api.py`, `cloud_api.py`, `local_store.py`, `agent_tools.py`, `mcp_bridge.py`, `__init__.py` | [Core Components](#2.1) |
| **Ingestion Pipelines** | `flash/`, `page_index_classic.py`, `page_index_md.py`, `tree_optimize.py` | [Document Processing Pipeline](#2.2) |
| **Data Structures** | `types.py`, `naming.py`, `docs/naming-rules.md` | [Data Model & Tree Structure](#2.3) |
| **Configuration & Runtime** | `utils.py` (ConfigLoader, LiteLLM backend), `config.yaml` | [Configuration System](#2.4) |
| **Deployment Modes** | `LocalAPI`, `CloudAPI`, `PageIndexClient` pinned subclasses | [Cloud vs Self-Hosted Deployment](#2.5) |

Sources: [pageindex/__init__.py:32-35](), [pageindex/client.py:1-10]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/__init__.py](pageindex/__init__.py)
- [pageindex/chat_stream.py](pageindex/chat_stream.py)
- [pageindex/cloud_api.py](pageindex/cloud_api.py)
- [pageindex/local_api.py](pageindex/local_api.py)
- [pageindex/local_store.py](pageindex/local_store.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_package_surface.py](tests/test_package_surface.py)

</details>



This document outlines the role, implementation details, and interactions of each module within the `pageindex` package. The architecture separates public client interfaces, self-hosted and cloud execution adapters, processing pipelines for different document formats, atomic storage layers, chat/agent tool contracts, and foundational utility modules.

Sources: [pageindex/__init__.py:1-35](), [pyproject.toml:1-25]()

## Package Initialization & Public Surface (`__init__.py`)

The package surface is defined in `pageindex/__init__.py`. It exports primary SDK classes (`PageIndexClient`, `PageIndexCloudClient`, `PageIndexLocalClient`), exception types (`PageIndexAPIError`), configuration structures (`IndexConfig`, `CloudIndexConfig`, `LocalIndexConfig`, `ChatConfig`, `ChatProcessOptions`), and streaming helpers (`ChatStream`) [pageindex/__init__.py:4-9](). 

Heavy indexing modules (`page_index_classic.py`, `page_index_flash`, `optimize_tree`, `md_to_tree`, `highlight_region`) are lazy-loaded via `__getattr__` to ensure lightweight imports when only utilizing the client SDK [pageindex/__init__.py:10-31]().

| Export Category | Symbols | Description |
|-----------------|---------|-------------|
| **Clients** | `PageIndexClient`, `PageIndexCloudClient`, `PageIndexLocalClient` | Unified entry points routing requests locally or to the cloud service [pageindex/__init__.py:5]() |
| **Config & Types** | `IndexConfig`, `CloudIndexConfig`, `LocalIndexConfig`, `ChatConfig`, `ChatProcessOptions` | Type definitions and validation structures for indexing and chat [pageindex/__init__.py:7-8]() |
| **Streaming & Errors** | `ChatStream`, `PageIndexAPIError` | Response stream wrapper and error taxonomy [pageindex/__init__.py:4-6]() |
| **Processors** | `page_index`, `page_index_main`, `page_index_flash`, `md_to_tree`, `optimize_tree` | Document parsing, TOC generation, and tree optimization pipelines [pageindex/__init__.py:11-15]() |

Sources: [pageindex/__init__.py:4-35]()

## Module Overview & Architecture

The following diagram illustrates how the public interface delegates execution to the client layer, backend API adapters, processing engines, storage, and agentic tool contracts.

**System Architecture: Module Dependency Hierarchy**
```mermaid
graph TB
    subgraph "Public_Interface"
        Init["__init__.py<br/>(Lazy Imports & Exports)"]
    end

    subgraph "Client_Layer"
        Client["client.py<br/>PageIndexClient"]
        LocalClient["PageIndexLocalClient"]
        CloudClient["PageIndexCloudClient"]
        Client --> LocalClient
        Client --> CloudClient
    end

    subgraph "Backend_API_Adapters"
        LAPI["local_api.py<br/>LocalAPI"]
        CAPI["cloud_api.py<br/>CloudAPI"]
        LocalClient --> LAPI
        CloudClient --> CAPI
    end

    subgraph "Processing_Engines"
        Classic["page_index_classic.py<br/>(Standard PDF)"]
        MD["page_index_md.py<br/>(Markdown)"]
        Flash["flash/<br/>(Vision/PDFium)"]
        Opt["tree_optimize.py<br/>(Optimization)"]
        LAPI --> Classic
        LAPI --> MD
        LAPI --> Flash
        Classic --> Opt
    end

    subgraph "Storage_&_Chat_Layers"
        Store["local_store.py<br/>DocStore"]
        Chat["local_chat.py<br/>ChatEngine"]
        Tools["agent_tools.py<br/>TOOL_CONTRACT"]
        MCP["mcp_bridge.py<br/>McpBridge"]
        LAPI --> Store
        LocalClient --> Chat
        LocalClient --> Tools
        CAPI --> MCP
    end

    Init --> Client
```
Sources: [pageindex/__init__.py:1-35](), [pageindex/local_api.py:30-70](), [pageindex/cloud_api.py:15-50]()

## Client & API Adapter Modules

### `client.py`
Defines `PageIndexClient`, the main entry point for document indexing, retrieval, and conversation flows [pageindex/__init__.py:5](). It inspects configuration parameters (`IndexConfig`, `ChatConfig`) to instantiate either `PageIndexLocalClient` or `PageIndexCloudClient`.

### `local_api.py`
Implements `LocalAPI`, managing self-hosted document processing [pageindex/local_api.py:37-46](). It handles raw text extraction, routes documents to `page_index_flash()`, `page_index()`, or `md_to_tree()`, and persists resulting trees via `DocStore` using `run_off_loop` to avoid blocking async event loops [pageindex/local_api.py:161-165](), [pageindex/utils.py:96-105]().

### `cloud_api.py`
Implements `CloudAPI`, serving as the HTTP adapter for the managed PageIndex cloud service [pageindex/cloud_api.py:20-35](). It manages document upload polling, tree/OCR/block endpoints, and Server-Sent Events (SSE) streaming chat completions with beta headers [pageindex/cloud_api.py:49-181]().

Sources: [pageindex/__init__.py:4-21](), [pageindex/local_api.py:37-165](), [pageindex/cloud_api.py:20-181]()

## Document Storage & Processing Subsystems

### `local_store.py`
Implements `DocStore`, providing atomic JSON persistence for local document metadata (`manifest.json`, `doc.json`, `tree.json`, `pages.json`) [pageindex/local_store.py:73-78](). It uses file locking (`fcntl`) and temporary files (`_write_json_atomic`) to guarantee crash-safe updates across processes [pageindex/local_store.py:15-29](), [pageindex/local_store.py:96-113]().

### `page_index_classic.py` & `page_index_md.py`
- `page_index_classic.py`: Handles standard PDF document processing, prompt-injection hardening, table-of-contents detection (`find_toc_pages`, `toc_extractor`), and recursive node splitting [pageindex/__init__.py:13]().
- `page_index_md.py`: Implements `md_to_tree()` for Markdown files, parsing header hierarchies, assigning text spans, and performing tree-thinning thresholds [pageindex/__init__.py:14]().

### `flash/` Subsystem
The vision-based indexing subsystem in `pageindex/flash/` provides high-speed extraction (`page_index_flash()`) using PDFium character-level parsing (`parser_pdfium_charlevel`, `parser_pdfium_parallel`), layout clustering, column gutter detection, classification of boilerplate/headers/captions, and outline assembly into hierarchical trees [pageindex/__init__.py:11]().

### `naming.py` & `imaging.py`
- `naming.py`: Enforces node naming conventions, ID formatting rules, and surrogate scrubbing [pageindex/local_api.py:23-26]().
- `imaging.py`: Provides page rendering and base64 image helper functions (`highlight_region`) for multimodal RAG workflows [pageindex/__init__.py:12]().

Sources: [pageindex/__init__.py:11-15](), [pageindex/local_store.py:15-113](), [pageindex/local_api.py:23-26]()

## Chat, Agents & Retrieval Layer

### `local_chat.py`
Implements the chat engine (`run_chat_stream`, `run_chat_completions`, `ChatStream`) handling managed system instructions, prompt caching, tool weaving, and error translation [pageindex/__init__.py:4](), [pageindex/chat_stream.py:60-121]().

### `agent_tools.py`
Defines `TOOL_CONTRACT` and standardized agent tools (`browse_documents`, `get_document`, `get_document_structure`, `get_page_content`, `remove_document`) [pageindex/__init__.py:32](). Enforces response envelopes, page-spec expansion, character budgets, and doc scoping.

### `mcp_bridge.py`
Implements `McpBridge`, a JSON-RPC over HTTP client bridging local agents to the PageIndex Cloud Model Context Protocol (MCP) server [pageindex/__init__.py:32](). Handles initialize handshakes, session IDs, tool lists, and SSE parsing.

Sources: [pageindex/__init__.py:4](), [pageindex/__init__.py:32](), [pageindex/chat_stream.py:60-121]()

## Foundation & Utility Layer

### `utils.py`
Provides core infrastructure functions:
- LLM completion (`llm_completion`, `llm_acompletion`) via LiteLLM with a robust retry ladder, unrecoverable status filtering, and `_llm_backend` ContextVar scoping [pageindex/local_api.py:59-83]().
- Token counting (`count_tokens`) [pageindex/local_api.py:16()].
- JSON extraction and robust parsing helpers [pageindex/local_store.py:31-41]().

### `types.py` & `errors.py`
- `types.py`: Houses all `TypedDict` schemas (`ChatConfig`, `IndexConfig`, `LocalIndexConfig`, etc.) and type annotations [pageindex/__init__.py:7-8]().
- `errors.py`: Defines the `PageIndexAPIError` exception taxonomy and error code mappings [pageindex/__init__.py:6](), [pageindex/cloud_api.py:10]().

Sources: [pageindex/__init__.py:6-8](), [pageindex/local_api.py:16](), [pageindex/local_store.py:31-41]()

## Natural Language Space to Code Entity Space

The following diagrams map high-level user intents and system names to their exact implementing functions, classes, and modules across the codebase.

**Component Mapping: Natural Language to Code Entities (Part 1)**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Init["'Initialize client SDK'"]
        NL_Index["'Process & index local PDF'"]
        NL_Store["'Save document metadata atomically'"]
    end

    subgraph "Code_Entity_Space"
        CE_Init["pageindex.client.PageIndexClient"]
        CE_Index["pageindex.local_api.LocalAPI.submit_document()"]
        CE_Store["pageindex.local_store.DocStore"]
    end

    NL_Init --> CE_Init
    NL_Index --> CE_Index
    NL_Store --> CE_Store

    style CE_Init font-family:monospace
    style CE_Index font-family:monospace
    style CE_Store font-family:monospace
```
Sources: [pageindex/__init__.py:4-9](), [pageindex/local_api.py:86-165](), [pageindex/local_store.py:73-126]()

**Component Mapping: Natural Language to Code Entities (Part 2)**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Tools["'Browse and inspect document tree'"]
        NL_Chat["'Run streaming chat with agent'"]
        NL_Cloud["'Submit document to cloud service'"]
    end

    subgraph "Code_Entity_Space"
        CE_Tools["pageindex.agent_tools.TOOL_CONTRACT"]
        CE_Chat["pageindex.chat_stream.ChatStream"]
        CE_Cloud["pageindex.cloud_api.CloudAPI.submit_document()"]
    end

    NL_Tools --> CE_Tools
    NL_Chat --> CE_Chat
    NL_Cloud --> CE_Cloud

    style CE_Tools font-family:monospace
    style CE_Chat font-family:monospace
    style CE_Cloud font-family:monospace
```
Sources: [pageindex/__init__.py:32](), [pageindex/chat_stream.py:60-121](), [pageindex/cloud_api.py:49-105]()

---

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/api.py](pageindex/flash/api.py)
- [pageindex/page_index_classic.py](pageindex/page_index_classic.py)
- [pageindex/page_index_md.py](pageindex/page_index_md.py)
- [pageindex/tree_optimize.py](pageindex/tree_optimize.py)
- [tests/test_page_index_md.py](tests/test_page_index_md.py)
- [tests/test_tree_format.py](tests/test_tree_format.py)

</details>



## Purpose and Scope

This document explains the complete end-to-end pipeline for processing documents from raw ingestion through tree structure generation. The pipeline supports two primary input formats: PDF documents (processed via either the high-performance **Flash** engine or the LLM-driven **Standard** engine) and Markdown files. Each format follows a distinct extraction path before converging to share post-processing, optimization, and tree enrichment stages.

The system is designed to simulate human-like document navigation by identifying structural elements (such as layout-inferred hierarchies, embedded bookmarks, explicit Table of Contents, or Markdown headers) and organizing content into a nested JSON tree of nodes.

Sources: [run_pageindex.py:10-56](), [pageindex/flash/api.py:1-10]()

---

## Pipeline Overview

The document processing pipeline consists of three processing forks orchestrated via `run_pageindex.py` that converge on tree optimization, recursive summarization, and unique identifier assignment.

1. **PDF Flash Mode (`--mode flash`)**: A layout-aware heuristic engine that builds trees rapidly using font statistics, spacing, and optional embedded PDF bookmarks without initial LLM invocation [pageindex/flash/api.py:1-14]().
2. **PDF Standard / Classic Mode (`--mode standard`)**: An LLM-heavy extraction path that uses model reasoning to parse complex Tables of Contents and verify physical page mappings [pageindex/page_index_classic.py:55-78]().
3. **Markdown Mode (`--md_path`)**: A regex-based parser that interprets explicit Markdown headers and token weights [pageindex/page_index_md.py:32-68]().

### Global Processing Flow

```mermaid
graph TB
    Input["DocumentInput"]
    
    subgraph "ProcessingForks"
        Flash["page_index_flash"]
        Standard["page_index_main"]
        Markdown["md_to_tree"]
    end
    
    Input -->|PDFFlash| Flash
    Input -->|PDFStandard| Standard
    Input -->|Markdown| Markdown
    
    subgraph "ConvergenceAndEnrichment"
        Merge["optimize_and_merge_tree"]
        Summary["summarize_tree"]
        IDs["write_node_id"]
    end
    
    Flash --> Merge
    Standard --> Merge
    Markdown --> Summary
    
    Merge --> Summary
    Summary --> IDs
    IDs --> Output["TreeJSONStructure"]
```

Sources: [run_pageindex.py:88-134](), [pageindex/page_index_classic.py:8-10](), [pageindex/page_index_md.py:192-195]()

---

## PDF Processing Forks

### 1. Flash Mode (High Performance)
The Flash subsystem (`page_index_flash`) in `pageindex/flash/api.py` builds tree structures from PDFs using layout statistics without invoking an LLM during the initial outline detection phase.

* **Validation and Ingestion**: The input path or `io.BytesIO` stream is validated using `_validate_pdf()` and checked for password protection or corruption [pageindex/flash/api.py:36-73]().
* **Extraction and Heuristics**: Extracts structural markers, layout blocks, and columns. It can incorporate the PDF's internal outline via `use_embedded_toc` [pageindex/flash/api.py:141-144]().
* **Optimization Integration**: The `_optimize()` helper executes deterministic merges and LLM-assisted node expansions between extraction and summarization, logging worst-case search cost reductions [pageindex/flash/api.py:85-111]().

Sources: [pageindex/flash/api.py:36-139](), [pageindex/tree_optimize.py:1-54]()

### 2. Standard (Classic) Mode
The classic path (`page_index_classic.py`) handles complex document structures requiring LLM-driven reasoning over Table of Contents pages.

* **Prompt-Injection Hardening**: Document text extracted from PDFs is filtered through `_sanitize_doc_text()` using regex pattern matching (`_INJECTION_PATTERNS`) to redact injection sequences like `system override` or `ignore previous instructions` [pageindex/page_index_classic.py:13-28]() and framed inside `<user_document>` delimiters via `_wrap_doc_text()` [pageindex/page_index_classic.py:29-38]().
* **Physical Index Verification**: LLM output TOC entries are validated against actual page counts using `_validate_physical_indices()` to nullify out-of-range or hallucinated page markers [pageindex/page_index_classic.py:66-78]().
* **Title Appearance Checks**: Concurrently verifies section title appearances against page text using `check_title_appearance_in_start_concurrent()` [pageindex/page_index_classic.py:144-173]().

Sources: [pageindex/page_index_classic.py:13-78](), [pageindex/page_index_classic.py:144-173]()

---

## Markdown Processing Pipeline

The Markdown pathway (`page_index_md.py`) extracts hierarchical structures directly from explicit document markup.

* **Header Extraction**: `extract_nodes_from_markdown()` parses `#` to `######` headers while ignoring fenced code blocks, and supports bold formatting configurations as primary node boundaries [pageindex/page_index_md.py:32-68]().
* **Text Content Association**: `extract_node_text_content()` assigns lines between headers to corresponding nodes [pageindex/page_index_md.py:71-89]().
* **Token Weight Calculation**: `update_node_list_with_text_token_count()` aggregates token counts recursively across parent-child relationships to determine node size [pageindex/page_index_md.py:91-134]().
* **Tree Thinning**: `tree_thinning_for_index()` merges nodes falling below configured token thresholds into parent nodes to prevent over-fragmentation during LLM reasoning passes [pageindex/page_index_md.py:137-189]().

Sources: [pageindex/page_index_md.py:32-195]()

---

## Convergence, Post-Processing, and Optimization

All processing forks converge on shared downstream refinement operations before final JSON serialization:

* **Tree Optimization & Summarization**: The `optimize()` function in `tree_optimize.py` performs merge and expand passes to optimize worst-case search costs [pageindex/tree_optimize.py:1-54](). Bottom-up summarization via `summarize_tree()` populates node summaries and key item lists [pageindex/flash/api.py:76-83]().
* **Identifier Generation**: Unique 4-digit zero-padded node identifiers (e.g., `node_id`) are injected via `write_node_id()` across all structures [pageindex/flash/api.py:134-140]().
* **Filename Sanitization**: Upload and exported filenames are normalized against naming specifications via `sanitize_filename()` in `pageindex/naming.py` [pageindex/flash/api.py:12]().

Sources: [pageindex/tree_optimize.py:1-54](), [pageindex/flash/api.py:76-83](), [pageindex/flash/api.py:134-140]()

---

## Technical Mapping: PDF Processing to Code Entities

The following diagram maps high-level PDF document processing concepts to their corresponding code implementations in the codebase.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["PDF Stream Validation"]
        B["Layout Heuristic Extraction"]
        C["Prompt Injection Hardening"]
        D["Search Cost Optimization"]
    end

    subgraph "CodeEntitySpace_PDF" ["Code Entity Space (PDF Pipeline)"]
        A --- fn_val["_validate_pdf"]
        B --- fn_flash["page_index_flash"]
        C --- fn_sec["_secure_doc_text"]
        D --- fn_opt["optimize"]
    end
```

Sources: [pageindex/flash/api.py:48-73](), [pageindex/flash/api.py:1-14](), [pageindex/page_index_classic.py:49-52](), [pageindex/tree_optimize.py:1-54]()

---

## Technical Mapping: Markdown and Naming to Code Entities

The following diagram maps Markdown processing and naming sanitation concepts to their executing functions and modules.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["Markdown Header Parsing"]
        B["Tree Thinning"]
        C["Filename Normalization"]
        D["Bottom-Up Summarization"]
    end

    subgraph "CodeEntitySpace_MD" ["Code Entity Space (Markdown & Naming)"]
        A --- fn_md["extract_nodes_from_markdown"]
        B --- fn_thin["tree_thinning_for_index"]
        C --- fn_name["sanitize_filename"]
        D --- fn_sum["summarize_tree"]
    end
```

Sources: [pageindex/page_index_md.py:32-68](), [pageindex/page_index_md.py:137-189](), [pageindex/naming.py:1-1](), [pageindex/flash/api.py:76-83]()

---

# Page: Data Model & Tree Structure

# Data Model & Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/outline/tree.py](pageindex/flash/outline/tree.py)
- [pageindex/naming.py](pageindex/naming.py)
- [pageindex/types.py](pageindex/types.py)
- [tests/fixtures/naming-v1.json](tests/fixtures/naming-v1.json)
- [tests/test_naming.py](tests/test_naming.py)

</details>



This page documents the JSON schema that PageIndex produces as its primary output (the hierarchical tree index), the configuration data models defined as Python `TypedDict` structures in `pageindex/types.py`, and the strict naming and validation contracts defined in `pageindex/naming.py`.

---

## 1. Tree Index Schema & Node Structure

Both the PDF and Markdown pipelines converge on a single Python dictionary structure representing the document tree. This dict is serialized to a JSON file, typically located in a user-specified workspace or storage backend.

The top-level value is a JSON object containing document metadata and a `structure` field—an array of root-level node objects. Each node may recursively contain child nodes via the `nodes` field. Tree building and level assignment are implemented in `pageindex/flash/outline/tree.py`.

**Diagram: Top-Level Tree Structure**

```mermaid
graph TD
    ROOT["JSONRootObject"] --> DN["doc_name: '2023-annual-report.pdf'"]
    ROOT --> DT["doc_title: 'Annual Report 2023'"]
    ROOT --> STR["structure (JSON array)"]
    STR --> N0["NodeObject\nnode_id: '0000'"]
    STR --> N1["NodeObject\nnode_id: '0006'"]
    N0 --> C0["nodes: [Node, Node]"]
    N1 --> C1["nodes: [Node, Node]"]
    C1 --> L1["LeafNode\nnode_id: '0007'\n(nodes: [])"]
    C1 --> L2["LeafNode\nnode_id: '0008'\n(nodes: [])"]
```
Sources: `pageindex/flash/outline/tree.py:54-118]()`

### Node Field Reference

| Field | Type | Required | Description |
|---|---|---|---|
| `node_id` | `string` | Yes | Zero-padded 4-digit identifier assigned in depth-first traversal order. |
| `title` | `string` | Yes | Section title extracted from TOC, layout analysis, or Markdown heading via `_heading_title` (`[pageindex/flash/outline/tree.py:42-47]()`). |
| `start_index` | `integer` | Yes (PDF) | First page number covered by this node (1-based, inclusive), resolved via `_heading_page_num` (`[pageindex/flash/outline/tree.py:49-51]()`). |
| `end_index` | `integer` | Yes (PDF) | Last page number covered by this node (inclusive), propagated through subtree promotion (`[pageindex/flash/outline/tree.py:98-106]()`). |
| `summary` | `string` | Optional | LLM-generated summary of full node content (present on leaf nodes). |
| `prefix_summary` | `string` | Optional | LLM-generated summary of text preceding child nodes (present on branch nodes). |
| `text` | `string` | Optional | Full extracted text of the section. |
| `key_items` | `array[str]` | Optional | Titles of subsections merged away during tree optimization. |
| `nodes` | `array` | Yes | Array of child node objects (`[]` on leaf nodes). |

Sources: `pageindex/flash/outline/tree.py:42-118]()`

---

## 2. Configuration TypedDicts in `types.py`

The package uses Python `TypedDict` classes in `pageindex/types.py` to structure constructor arguments for the client index and chat slots.

### Configuration Types

*   `CloudIndexConfig`: Defines cloud-hosted document settings, including `mode: "cloud"` and optional `api_key` (falling back to environment variables) (`[pageindex/types.py:20-27]()`).
*   `LocalIndexConfig`: Defines local indexing options, including `mode: "local"`, `model`, `summary_model`, `summary_max_words`, `summary_concurrency`, `summary_reasoning_effort`, `use_embedded_toc`, `optimize`, `backend` config dict, and `storage_path` (`[pageindex/types.py:29-42]()`).
*   `ChatConfig`: Configures the chat/retrieval side, supporting either local model execution (`mode: "local"`) or managed cloud chat (`mode: "cloud"`) (`[pageindex/types.py:44-52]()`).
*   `ChatProcessOptions`: Controls stream display options such as `thinking`, `tool_call`, `tool_result`, and `max_chars` (`[pageindex/types.py:54-62]()`).

Sources: `pageindex/types.py:1-64]()`

---

## 3. Naming Rules & File/Folder Contracts (`naming.py`)

File uploads, folder creation, and stored naming follow the Naming v1 contract defined in `pageindex/naming.py` and tested against fixtures in `tests/fixtures/naming-v1.json`.

### Key Functions and Validation Rules

*   `normalize_filename(name: str)`: Applies Unicode NFKC normalization, translates quotation variants (`‘`, `’`, `“`, `”`), and collapses whitespace using JavaScript-compatible whitespace boundaries (`[pageindex/naming.py:20-24]()`).
*   `truncate_filename(name: str, max_bytes: int, suffix: str)`: Ensures file names including extensions and collision suffixes fit within `MAX_NAME_BYTES` (180 bytes) by generating an MD5 digest short hash if necessary (`[pageindex/naming.py:31-49]()`).
*   `sanitize_filename(name: str)`: Cleans control characters, handles unpaired surrogates (`\ufffd`), replaces illegal path characters (`/ \ : * ? " < > |`) with underscores, and prevents reserved Windows device names (`con`, `nul`, `aux`, `com0-9`, `lpt0-9`) (`[pageindex/naming.py:52-58]()`).
*   `validate_folder_name(name: str)`: Rejects control characters, invalid Unicode, path separators, reserved names, trailing periods, and strings exceeding 180 UTF-8 bytes (`[pageindex/naming.py:61-80]()`).
*   `validate_stored_filename(name: str)`: Validates already-assigned filenames to ensure they remain single path components without traversal characters (`[pageindex/naming.py:83-96]()`).

Sources: `pageindex/naming.py:1-97]()`

---

## 4. Natural Language to Code Entity Mapping

To bridge conceptual data model specifications with implementation, the diagrams below connect natural language requirements to specific Python code entities.

**Diagram: Configuration & Slot Architecture Bridge**

```mermaid
graph TD
    NCS["NaturalLanguageConfigSpace"] -->|"Cloud Hosting Selection"| CIC["CloudIndexConfig\n(pageindex/types.py)"]
    NCS -->|"Local Storage & Model Setup"| LIC["LocalIndexConfig\n(pageindex/types.py)"]
    NCS -->|"Agent Chat & Retrieval Side"| CC["ChatConfig\n(pageindex/types.py)"]
    NCS -->|"Stream Display Preferences"| CPO["ChatProcessOptions\n(pageindex/types.py)"]
```
Sources: `pageindex/types.py:1-64]()`

**Diagram: Naming & Sanitization Rules Bridge**

```mermaid
graph TD
    NLS["NaturalLanguageNamingSpace"] -->|"Upload Name Sanitization"| SF["sanitize_filename()\n(pageindex/naming.py)"]
    NLS -->|"Byte Budget Truncation (180B)"| TF["truncate_filename()\n(pageindex/naming.py)"]
    NLS -->|"Folder Creation & Rename Validation"| VFN["validate_folder_name()\n(pageindex/naming.py)"]
    NLS -->|"Stored File Verification"| VSF["validate_stored_filename()\n(pageindex/naming.py)"]
```
Sources: `pageindex/naming.py:1-97]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pageindex/config.yaml](pageindex/config.yaml)
- [pageindex/utils.py](pageindex/utils.py)
- [run_pageindex.py](run_pageindex.py)

</details>



## Purpose and Scope

This page documents the configuration system in PageIndex, covering `config.yaml` parameters, `ConfigLoader` merge behavior, CLI flag mappings in `run_pageindex.py`, model role resolution (`index_model`/`summary_model`/`chat_model`), backend override configuration dictionaries, and client type definitions in `pageindex/types.py`. It governs how local extraction engines, standard PDF pipelines, Markdown processors, and runtime execution lanes pick up their settings and model credentials.

Sources: [pageindex/config.yaml:1-15](), [run_pageindex.py:1-64](), [pageindex/utils.py:1-48]()

---

## Configuration Parameters (`config.yaml`)

The baseline configuration for local indexing and default parameters is defined in `pageindex/config.yaml`. These values apply when explicit runtime arguments are omitted.

| `config.yaml` key | Default | Type | Description / Scope |
|---|---|---|---|
| `index_model` | `None` (SDK default) | string | Model used to build the tree index and structure summaries [pageindex/config.yaml:1-7]() |
| `chat_model` | `None` (SDK default) | string | Model used on chat and retrieval surfaces [pageindex/config.yaml:2-8]() |
| `toc_check_page_num` | `20` | int | Number of initial pages to scan for a table of contents in standard PDF mode [pageindex/config.yaml:9]() |
| `max_page_num_each_node` | `10` | int | Maximum page span per tree node before splitting in standard PDF mode [pageindex/config.yaml:10]() |
| `max_token_num_each_node` | `20000` | int | Maximum token threshold per tree node in standard PDF mode [pageindex/config.yaml:11]() |
| `if_add_node_id` | `"yes"` | string (`yes`/`no`) | Whether to inject sequential node identifiers into the output tree [pageindex/config.yaml:12]() |
| `if_add_node_summary` | `"yes"` | string (`yes`/`no`) | Whether to generate LLM summaries for nodes [pageindex/config.yaml:13]() |
| `if_add_doc_description` | `"no"` | string (`yes`/`no`) | Whether to generate a document-level description [pageindex/config.yaml:14]() |
| `if_add_node_text` | `"no"` | string (`yes`/`no`) | Whether to embed raw text within nodes [pageindex/config.yaml:15]() |

Sources: [pageindex/config.yaml:1-15]()

---

## Type Definitions & Client Slot Configuration (`types.py`)

The `pageindex/types.py` module defines configuration shapes for the `PageIndexClient` constructor slots (`index=` and `chat=`). These dictionaries dictate whether the client targets local execution or managed cloud infrastructure.

| Type Name | Fields | Role |
|---|---|---|
| `CloudIndexConfig` | `mode: Literal["cloud"]`, `api_key: str` | Configures the client to use managed PageIndex Cloud storage and indexing [pageindex/types.py:20-27]() |
| `LocalIndexConfig` | `mode: Literal["local"]`, `model: str`, `summary_model: str`, `backend: dict`, `storage_path: Union[str, PathLike]` | Configures local indexing with user-managed keys, models, and file storage [pageindex/types.py:29-37]() |
| `ChatConfig` | `mode: Literal["cloud", "local"]`, `model: str`, `backend: dict` | Configures the retrieval and chat execution lane [pageindex/types.py:39-47]() |
| `ChatProcessOptions` | `thinking: bool`, `tool_call: bool`, `tool_result: bool`, `max_chars: int` | Controls trace and debug display rendering during chat execution [pageindex/types.py:49-57]() |

Sources: [pageindex/types.py:20-57]()

---

## CLI Flag Mapping (`run_pageindex.py`)

The command-line interface in `run_pageindex.py` exposes parameters that override file-based configurations and control processing execution modes (`flash` vs `standard`).

| CLI Flag | Config Key | Default | Mode Applicability |
|---|---|---|---|
| `--mode` | N/A | `flash` | All document types [run_pageindex.py:13-16]() |
| `--index-model` / `--model` | `index_model` | `None` | All modes [run_pageindex.py:28-31]() |
| `--summary-model` | `summary_model` | `None` | All modes [run_pageindex.py:32-33]() |
| `--embedded-toc` | N/A | `True` (in flash) | Flash Mode Only [run_pageindex.py:19-20]() |
| `--summary` | N/A | `True` (in flash) | Flash Mode Only [run_pageindex.py:21-22]() |
| `--optimize` | N/A | `full` (in flash) | Flash Mode Only [run_pageindex.py:23-26]() |
| `--toc-check-pages` | `toc_check_page_num` | `None` | Standard PDF Mode Only [run_pageindex.py:41-42]() |
| `--max-pages-per-node` | `max_page_num_each_node` | `None` | Standard PDF Mode Only [run_pageindex.py:43-44]() |
| `--max-tokens-per-node` | `max_token_num_each_node` | `None` | Standard PDF Mode Only [run_pageindex.py:45-46]() |

Flash mode enforces strict parameter validation, raising a `ValueError` if classic-only arguments (such as `--toc-check-pages` or `--max-pages-per-node`) are passed alongside `--mode flash` [run_pageindex.py:83-93]().

Sources: [run_pageindex.py:1-93]()

---

## Configuration Loading & Merge Behavior (`ConfigLoader`)

The `ConfigLoader` utility reads `pageindex/config.yaml` and merges runtime overrides supplied by dictionaries or CLI inputs into a unified namespace (`SimpleNamespace`).

Title: "Configuration Data Flow"
```mermaid
graph TD
    YAML["pageindex/config.yaml"] --> CL["ConfigLoader.load()"]
    CLI["run_pageindex.py args"] --> UOPT["user_opt dict"]
    UOPT -->|"Filter non-None"| CL
    CL -->|"Merge Defaults & Overrides"| OPT["SimpleNamespace opt"]
    OPT -->|"Flash Path"| PIF["page_index_flash()"]
    OPT -->|"Standard Path"| PIM["page_index_main()"]
    OPT -->|"Markdown Path"| MDT["md_to_tree()"]
```
Sources: [run_pageindex.py:6-7](), [run_pageindex.py:104-112](), [pageindex/utils.py:18-28]()

---

## Markdown & Flash Configuration Flow

Configuration for specialized ingestion pipelines involves mapping domain requirements to function arguments and loader dictionaries. This bridges natural language user concepts to code entities.

Title: "Natural Language Space to Code Entity Space for Configuration"
```mermaid
graph LR
    NL1["Tree Thinning"] -->|"if_thinning arg"| MDT["md_to_tree() in page_index_md.py"]
    NL2["Embedded TOC Usage"] -->|"use_embedded_toc"| PIF["page_index_flash() in page_index_flash"]
    NL3["Node Summarization"] -->|"summary_model"| RES["summary_model resolution"]
```
Sources: [run_pageindex.py:48-63](), [run_pageindex.py:104-112](), [pageindex/page_index_md.py:5]()

---

## Model Role Resolution & Backend Overrides

Model names are resolved using LiteLLM conventions [pageindex/utils.py:115-130](). Bare model identifiers are normalized, while custom providers use the `provider/model` syntax [pageindex/config.yaml:5-6]().

* **`index_model`**: Resolves the model responsible for structuring the tree and generating metadata. In `run_pageindex.py`, `--model` acts as a legacy alias for `--index-model` [run_pageindex.py:28-31]().
* **`summary_model`**: Resolves the model used specifically for node summaries. If unset, it falls back to `summary_model` from configuration, then `index_model`, and finally legacy `--model` [run_pageindex.py:32-33]().
* **`chat_model`**: Resolves the model used for agentic search and chat responses [pageindex/config.yaml:8]().
* **`_llm_backend`**: A `contextvars.ContextVar` defined in `pageindex/utils.py` that scopes connection overrides per indexing operation, allowing local execution contexts to inject custom client endpoints into asynchronous tasks without explicit parameter threading [pageindex/utils.py:37-38]().
* **`_llm_effort`**: Carries reasoning effort levels down to individual model calls [pageindex/utils.py:42-43]().
* **`_llm_usage`**: Sums token usage statistics across model calls during an indexing run [pageindex/utils.py:47-48]().

Sources: [pageindex/config.yaml:1-8](), [run_pageindex.py:28-33](), [pageindex/utils.py:37-48](), [pageindex/utils.py:115-130]()

---

# Page: Cloud vs Self-Hosted Deployment

# Cloud vs Self-Hosted Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/__init__.py](pageindex/__init__.py)
- [pageindex/chat_stream.py](pageindex/chat_stream.py)
- [pageindex/client.py](pageindex/client.py)
- [pageindex/cloud_api.py](pageindex/cloud_api.py)
- [pageindex/local_api.py](pageindex/local_api.py)

</details>



This page covers the architectural comparison between local execution (`LocalAPI`, `local_store`, own models) and the managed PageIndex Cloud (`CloudAPI`, `MCP`, managed chat). It details when to use each deployment mode, their architectural boundaries, and the pinned client subclasses (`PageIndexLocalClient` and `PageIndexCloudClient`) exposed by the SDK [pageindex/client.py:1-34]().

---

## Overview & Client Subclass Resolution

PageIndex provides two primary operational modes for its hierarchical tree indexing and retrieval capabilities. The unified client entry point (`PageIndexClient`) automatically resolves its underlying execution engine based on configuration arguments or environment credentials [pageindex/client.py:101-140]().

| Deployment Mode | Infrastructure Management | Primary SDK Entry Point / Subclass | Execution & Storage |
|:---|:---|:---|:---|
| **Self-Hosted** | User-managed | `PageIndexLocalClient` [pageindex/client.py:152-154]() | Local hardware, local models via LiteLLM, filesystem via `DocStore` [pageindex/local_store.py:1-20]() |
| **Cloud** | Vectify AI managed | `PageIndexCloudClient` [pageindex/cloud_api.py:17-22]() | Managed SaaS infrastructure, HTTP REST API via `CloudAPI` [pageindex/cloud_api.py:17-22]() |

Sources: [pageindex/client.py:1-34](), [pageindex/local_api.py:37-60](), [pageindex/cloud_api.py:17-22]()

---

## Self-Hosted Deployment Architecture

In self-hosted mode, document parsing, tree building, and vectorless retrieval execute entirely within the user's local environment or private cloud.

### Key Components & Data Flow
- **`LocalAPI`**: Manages local execution of indexing (`flash` or `standard` modes) and orchestrates interactions with the local persistence layer [pageindex/local_api.py:37-60]().
- **`DocStore`**: Handles file-based storage under `storage_path`, maintaining `manifest.json`, document metadata records, tree structures (`tree.json`), and page markdown (`pages.json`) [pageindex/local_api.py:42](), [pageindex/local_store.py:1-30]().
- **LLM Integration**: Bypasses cloud endpoints by routing completion requests directly through LiteLLM using local environment credentials (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) [pageindex/client.py:90-98](), [pageindex/local_api.py:49-58]().

### Self-Hosted Execution (Code Entity Space)

```mermaid
graph TD
    subgraph "Natural Language Space: Self-Hosted Engine"
        A["User Python Script"] --> B["class PageIndexLocalClient"]
    end

    subgraph "Code Entity Space: Local Implementation"
        B --> C["class LocalAPI (local_api.py)"]
        C --> D["class DocStore (local_store.py)"]
        C --> E["run_off_loop()"]
        E --> F["page_index_flash() / _index_standard()"]
        F --> G["_llm_backend ContextVar (utils.py)"]
        D --> H["manifest.json & doc.json"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```

Sources: [pageindex/client.py:152-160](), [pageindex/local_api.py:37-60](), [pageindex/local_store.py:1-25](), [pageindex/utils.py:45-60]()

---

## Cloud Deployment Architecture

Cloud deployment offloads heavy computational tasks—such as PDF character-level parsing, layout clustering, and reasoning-based retrieval—to Vectify AI’s managed infrastructure.

### Key Components & Data Flow
- **`CloudAPI`**: Implements the HTTP REST client wrapping endpoints for document submission, OCR retrieval, block bounding boxes, image rendering, and chat completions [pageindex/cloud_api.py:17-45]().
- **`McpBridge`**: Provides Model Context Protocol (MCP) support over HTTP JSON-RPC for external agent frameworks and Claude Desktop integration [pageindex/mcp_bridge.py:1-20]().
- **Authentication**: Requires a valid `PAGEINDEX_API_KEY` supplied either via environment variables or explicitly in client configuration [pageindex/client.py:108-118]().

### Cloud SDK Call Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant SDK as "PageIndexCloudClient"
    participant CAPI as "class CloudAPI (cloud_api.py)"
    participant Cloud as "PageIndex Cloud Backend"

    App->>SDK: submit_document(file_path)
    SDK->>CAPI: submit_document()
    CAPI->>Cloud: POST /doc/ (multipart/form-data)
    Cloud-->>CAPI: {"doc_id": "pi-...", "name": ...}
    CAPI-->>App: doc_id dict

    loop Polling Status
        App->>SDK: get_tree(doc_id)
        SDK->>CAPI: get_tree()
        CAPI->>Cloud: GET /doc/{doc_id}/?type=tree
        Cloud-->>App: status & JSON tree structure
    end

    App->>SDK: chat(messages, doc_id)
    SDK->>CAPI: chat_completions()
    CAPI->>Cloud: POST /chat/completions (SSE Stream)
    Cloud-->>App: Response text & <cite> tags
```

Sources: [pageindex/cloud_api.py:38-87](), [pageindex/cloud_api.py:90-114](), [pageindex/cloud_api.py:193-210]()

---

## Feature & Use Case Comparison

### Summary Table

| Feature / Dimension | Self-Hosted (Local Mode) | Cloud Deployment (Managed Service) |
|:---|:---|:---|
| **Primary Credential** | Provider keys (`OPENAI_API_KEY`, etc.) [pageindex/client.py:90-98]() | PageIndex API Key (`PAGEINDEX_API_KEY`) [pageindex/client.py:108-118]() |
| **Client Subclass** | `PageIndexLocalClient` [pageindex/client.py:152-160]() | `PageIndexCloudClient` [pageindex/cloud_api.py:17-22]() |
| **Processing Engine** | Local `flash` or `standard` pipelines [pageindex/local_api.py:93-100]() | Managed cloud extraction pipeline [pageindex/cloud_api.py:38-47]() |
| **Storage Backend** | Local filesystem via `DocStore` [pageindex/local_store.py:1-20]() | Secure managed cloud object storage |
| **Agent Integration** | OpenAI Agents SDK / local tool loops | Model Context Protocol (`McpBridge`) [pageindex/mcp_bridge.py:1-20]() |
| **Citations & Vision** | Generated locally via LLM completions | Native bounding boxes (`get_block`) & presigned images [pageindex/cloud_api.py:115-165]() |

Sources: [pageindex/client.py:100-160](), [pageindex/local_api.py:60-100](), [pageindex/cloud_api.py:38-165](), [pageindex/mcp_bridge.py:1-20]()

---

## Decision Guide & When to Use Each Mode

### Choose Self-Hosted When:
- **Strict Data Privacy**: Documents must remain within a local network or isolated filesystem without external transmission.
- **Custom Local LLMs**: You want to experiment with open-weight models via LiteLLM or customize prompt templates and indexing parameters.
- **Offline Access**: You require zero-dependency local indexing and filesystem-backed persistence using `DocStore` [pageindex/local_store.py:1-20]().

### Choose Cloud When:
- **Zero Infrastructure Overhead**: You need immediate state-of-the-art document indexing without managing local compute resources or GPU memory.
- **Advanced Multimodal & Bounding Boxes**: You require native block-level bounding coordinates (`get_block`), presigned page image URLs (`get_page_image`), and managed OCR formatting (`get_ocr`) [pageindex/cloud_api.py:90-165]().
- **Agentic Workflows & MCP**: You are integrating with Claude Desktop, Cursor, or cloud agent architectures via `McpBridge` [pageindex/mcp_bridge.py:1-20]().

Sources: [pageindex/local_api.py:60-100](), [pageindex/cloud_api.py:90-165](), [pageindex/mcp_bridge.py:1-20]()

---

# Page: Indexing Engines

# Indexing Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/README.md](pageindex/flash/README.md)
- [pageindex/flash/assets/time_vs_pages.png](pageindex/flash/assets/time_vs_pages.png)
- [pageindex/page_index_classic.py](pageindex/page_index_classic.py)
- [pageindex/tree_optimize.py](pageindex/tree_optimize.py)
- [tests/test_tree_format.py](tests/test_tree_format.py)

</details>



**Purpose:** This page provides an overview of the document indexing subsystems in PageIndex, covering Flash layout extraction, standard PDF processing (classic mode), Markdown parsing, tree optimization, and the LLM utility layer. 

**Scope:** This is a PARENT page. It summarizes the core indexing engines and links to dedicated child pages for deep technical details. For architectural context, see [System Architecture](#2).

---

## Indexing Subsystems Overview

PageIndex ingests documents through specialized processing forks depending on the input format and performance requirements. The architecture bifurcates into layout-driven parsing (`pageindex.flash`), model-guided TOC extraction (`page_index_classic.py`), and regex-based structural parsing (`page_index_md.py`), ultimately converging on unified tree optimization and summary generation (`tree_optimize.py` and `utils.py`).

### Subsystem Interaction Pipeline

The following diagram maps the transition from raw input files in Natural Language Space to the internal processing functions in Code Entity Space.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawPDF["Raw PDF Document"]
        RawMD["Markdown File"]
    end
    
    subgraph "CodeEntitySpace"
        RawPDF --> FlashRoute["page_index_flash() <br/> [pageindex/flash/api.py:141-144]"]
        RawPDF --> ClassicRoute["tree_parser() <br/> [pageindex/page_index_classic.py]"]
        RawMD --> MdRoute["extract_nodes_from_markdown() <br/> [pageindex/page_index_md.py:32-68]"]
        
        FlashRoute --> FlashOpt["optimize() <br/> [pageindex/tree_optimize.py]"]
        ClassicRoute --> ListToTree["list_to_tree() <br/> [pageindex/utils.py:350-396]"]
        MdRoute --> BuildTreeMd["build_tree_from_nodes() <br/> [pageindex/page_index_md.py:192]"]
        
        FlashOpt --> FinalTree["JSON Tree Output"]
        ListToTree --> FinalTree
        BuildTreeMd --> FinalTree
    end
```

**Sources:** [pageindex/flash/api.py:141-144](), [pageindex/page_index_md.py:32-68](), [pageindex/utils.py:350-396]()

---

## 3.1 Flash Indexing Engine

The `pageindex.flash` subsystem builds hierarchical tree structures from PDF layout statistics without initial LLM dependency [pageindex/flash/README.md:1-5](). It combines PDFium-based character extraction, layout analysis (blocks, columns, and classification), and heuristic heading detection to assemble an outline rapidly.

For details, see [Flash Indexing Engine](#3.1).

**Sources:** [pageindex/flash/README.md:1-5]()

---

## 3.2 Standard PDF Processing (Classic Mode)

The classic pipeline (`page_index_classic.py`) relies on model-driven Table of Contents (TOC) extraction, physical index verification, and recursive node splitting. It includes prompt-injection hardening via `_sanitize_doc_text` and delimiter framing to ensure untrusted PDF content is treated strictly as data [pageindex/page_index_classic.py:12-51]().

For details, see [Standard PDF Processing (Classic Mode)](#3.2).

**Sources:** [pageindex/page_index_classic.py:12-51]()

---

## 3.3 Markdown Processing

The Markdown processing pipeline (`page_index_md.py`) extracts headers and bold headings using regular expressions, assigns text blocks to their respective nodes, computes token budgets, and executes tree thinning thresholds via `tree_thinning_for_index` to merge small nodes [pageindex/page_index_md.py:32-189]().

For details, see [Markdown Processing](#3.3).

**Sources:** [pageindex/page_index_md.py:32-189]()

---

## 3.4 Tree Optimization & Summarization

Tree optimization (`tree_optimize.py`) executes merge and expand passes to optimize structural search costs and manage `key_items`. Furthermore, bottom-up summary generation via `summarize_tree` processes nodes recursively to construct comprehensive document descriptions [pageindex/flash/api.py:75-99]().

For details, see [Tree Optimization & Summarization](#3.4).

**Sources:** [pageindex/flash/api.py:75-99]()

---

## 3.5 LLM Integration & Utility Layer

The utility layer (`utils.py`) provides core LLM interaction primitives including `llm_completion` and `llm_acompletion` routed through LiteLLM. It implements retry ladders, error status handling, ContextVar backend overrides (`_llm_backend`), and JSON extraction routines.

For details, see [LLM Integration & Utility Layer](#3.5).

**Sources:** [pageindex/utils.py:1-217]()

---

### Engine Architecture Mapping

The following diagram illustrates how the individual indexing engines interface with optimization and utility modules.

```mermaid
graph LR
    subgraph "IndexingEngines"
        FlashEngine["pageindex.flash <br/> [pageindex/flash/]"]
        ClassicEngine["page_index_classic.py <br/> [pageindex/page_index_classic.py]"]
        MdEngine["page_index_md.py <br/> [pageindex/page_index_md.py]"]
    end
    
    subgraph "CoreUtilities"
        TreeOpt["tree_optimize.py <br/> [pageindex/tree_optimize.py]"]
        UtilsMod["utils.py <br/> [pageindex/utils.py]"]
    end
    
    FlashEngine --> TreeOpt
    ClassicEngine --> TreeOpt
    MdEngine --> TreeOpt
    TreeOpt --> UtilsMod
    FlashEngine --> UtilsMod
    ClassicEngine --> UtilsMod
    MdEngine --> UtilsMod
```

**Sources:** [pageindex/flash/README.md:1-6](), [pageindex/page_index_classic.py:1-10](), [pageindex/page_index_md.py:1-10]()

---

# Page: Flash Indexing Engine

# Flash Indexing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/README.md](pageindex/flash/README.md)
- [pageindex/flash/api.py](pageindex/flash/api.py)
- [pageindex/flash/assets/time_vs_pages.png](pageindex/flash/assets/time_vs_pages.png)
- [pageindex/flash/data/dictionaries.json](pageindex/flash/data/dictionaries.json)
- [pageindex/flash/embedded_toc.py](pageindex/flash/embedded_toc.py)
- [pageindex/flash/main.py](pageindex/flash/main.py)

</details>



## Purpose and Scope

The `pageindex.flash` subsystem provides a high-performance, layout-aware PDF indexing engine that builds hierarchical tree structures without requiring an LLM for the primary extraction [pageindex/flash/README.md:1-5](). It uses layout statistics, character-level geometry, and font metadata to detect document structures. While the core extraction is deterministic and LLM-free, the engine can be augmented with LLM-based summaries and tree optimization (merging/expanding) to refine the index for retrieval tasks [pageindex/flash/README.md:1-5]().

This page provides a high-level overview of the `pageindex.flash` subsystem, including the `page_index_flash()` API, the overall pipeline stages, and integration with the data JSON tables. For detailed technical dives, see the child pages:
- [PDFium Character-Level Parser](#3.1.1)
- [Layout Analysis: Blocks, Columns & Classification](#3.1.2)
- [Heading Detection & Outline Assembly](#3.1.3)

---

## Flash Indexing Pipeline

The pipeline follows a multi-stage process where each stage consumes and refines annotations from the previous one. The ordering is strictly load-bearing [pageindex/flash/main.py:1-6]().

### Pipeline Stages
1.  **Parsing**: Extracts character-level spans and page viewport metadata using PDFium [pageindex/flash/main.py:133](). For details, see [PDFium Character-Level Parser](#3.1.1).
2.  **Clustering**: Groups spans into lines and lines into blocks with column awareness [pageindex/flash/main.py:19-20](). For details, see [Layout Analysis: Blocks, Columns & Classification](#3.1.2).
3.  **Statistics**: Computes page and document-level layout statistics (e.g., common font sizes, line heights) [pageindex/flash/main.py:29]().
4.  **Classification**: Identifies headers, footers, watermarks, captions, references, and body paragraphs [pageindex/flash/main.py:20-21](). For details, see [Layout Analysis: Blocks, Columns & Classification](#3.1.2).
5.  **Outline Assembly**: Detects heading candidates and assembles the final hierarchical outline [pageindex/flash/main.py:23-25](). For details, see [Heading Detection & Outline Assembly](#3.1.3).
6.  **Embedded TOC Integration**: (Optional) Grafts detected sections onto the PDF's internal bookmark structure [pageindex/flash/embedded_toc.py:6-23]().

**Title: Flash Engine Data Flow**
```mermaid
flowchart TD
    PDF["PDF Document<br/>(File or Stream)"] --> Parser["parse_charlevel_meta_parallel()<br/>(PDFium)"]
    Parser --> Stats["compute_doc_stats()<br/>(Font/Layout metrics)"]
    Stats --> Classifier["Classification Engine<br/>(Header/Footer/Body/Ref)"]
    Classifier --> Outline["assemble_outline()<br/>(Heading Detection)"]
    Outline --> TOC{"use_embedded_toc?"}
    TOC -->|Yes| ETOC["embedded_toc.py<br/>(Full/Skeleton/Ignore)"]
    TOC -->|No| Result["Final Tree Structure"]
    ETOC --> Result
    Result --> Opt{"optimize?"}
    Opt -->|Full/Merge| Optimizer["tree_optimize.py<br/>(Merge/LLM Expand)"]
    Opt -->|False| Final["Output JSON"]
    Optimizer --> Final
```
Sources: [pageindex/flash/main.py:1-31](), [pageindex/flash/api.py:98-128](), [pageindex/flash/embedded_toc.py:6-23]()

---

## Core API: `page_index_flash()`

The primary entry point is `page_index_flash()` located in [pageindex/flash/api.py:1-74]() (orchestrating the broader package). It manages PDF validation, execution of the extraction pipeline, and optional post-processing passes like summarization and optimization [pageindex/flash/README.md:1-20]().

### Key Parameters
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `pdf` | `str \| Path \| BytesIO` | The PDF source, which can be a file path or an in-memory stream [pageindex/flash/README.md:19](). |
| `summary` | `bool` | If True, generates LLM summaries for every node (default: True) [pageindex/flash/README.md:20](). |
| `optimize` | `str \| bool \| None` | Controls tree optimization: `"full"` (Merge + LLM Expand), `"merge"` (Deterministic merge only), `False` (no optimization), or `None` (default) [pageindex/flash/README.md:14-16](). |
| `use_embedded_toc` | `bool` | If True, attempts to integrate the PDF's embedded bookmarks into the detected structure (default: True) [pageindex/flash/main.py:127](). |

### Output Structure
The `page_index_flash` function returns a dictionary representing the document's hierarchical structure.

```python
{
    "doc_name": str,
    "doc_title": str,
    "structure": [
        {
            "title": str,
            "node_id": str,       # 4-digit, zero-padded
            "start_index": int,   # 1-based, inclusive
            "end_index": int,
            "summary": str,       # summary=True only
            "key_items": [str],   # optimize only: titles of subsections merged away
            "nodes": [...],       # entries with children only
        }
    ],
    "toc_source": str,  # "detected" | "bookmarks" | "hybrid" | "pages" | "unreadable"
}
```
The `toc_source` field indicates how the document's structure was derived: `"detected"` from layout analysis, `"bookmarks"` from embedded PDF outlines, `"hybrid"` when both are combined, `"pages"` for a flat page-per-node fallback, or `"unreadable"` if no text layer was found [pageindex/flash/README.md:48-58]().

### Internal Model Types
The engine uses specialized data structures to represent document geometry:
*   **`Span`**: Character-level metadata including font, size, and bounding box. For details, see [PDFium Character-Level Parser](#3.1.1).
*   **`Block`**: A cluster of lines representing a logical unit (paragraph, heading, etc.) [pageindex/flash/model.py:22](). For details, see [Layout Analysis: Blocks, Columns & Classification](#3.1.2).
*   **`Rect`**: Geometry representation for bounding boxes [pageindex/flash/model.py:22]().

Sources: [pageindex/flash/README.md:11-58](), [pageindex/flash/main.py:124-128](), [pageindex/flash/model.py:22]()

---

## Layout Analysis & Parsing

### Parallel Parsing
`parse_charlevel_meta_parallel()` uses a process pool to bypass PDFium's thread-safety limitations. It opens multiple copies of the document across CPU cores to extract spans concurrently [pageindex/flash/main.py:133](). For details, see [PDFium Character-Level Parser](#3.1.1).

### Unicode Mapping
The engine includes a Unicode normalization strategy to handle broken PDF encodings. It maps raw character codes to Unicode by walking the PDF content stream against the extracted character census, reassembling astral characters (U+10000+) that PDFium splits into surrogate pairs [tests/test_flash_extraction.py:46-61](). For details, see [PDFium Character-Level Parser](#3.1.1).

Sources: [pageindex/flash/main.py:133](), [tests/test_flash_extraction.py:46-61]()

---

## Classification and Outline Assembly

### Header/Footer and Watermark Detection
The engine identifies recurring text at page peripheries as headers or footers. Watermarks are identified by their position (centered) and typically lower contrast or distinct font properties [pageindex/flash/classification.py:20](). For details, see [Layout Analysis: Blocks, Columns & Classification](#3.1.2).

### Heading Detection
Headings are detected based on:
1.  **Font Prominence**: Larger or bolder fonts relative to the document body [pageindex/flash/outline_assembly.py:23-25]().
2.  **Numbering Patterns**: Detection of "1.", "1.1", "Chapter 1" prefixes [pageindex/flash/model.py:22]().
3.  **Vertical Spacing**: Gaps between blocks that signal a section break [pageindex/flash/outline_assembly.py:23-25]().
For details, see [Heading Detection & Outline Assembly](#3.1.3).

### References and Abstracts
Specific keywords are loaded from `pageindex/flash/data/dictionaries.json` to identify "References" and "Abstract" sections [pageindex/flash/main.py:38-46](). Once a References heading is found, all subsequent content is typically flagged as type 3 (supplementary) [pageindex/flash/main.py:88-104]().

Sources: [pageindex/flash/main.py:38-104](), [pageindex/flash/classification.py:20](), [pageindex/flash/outline_assembly.py:23-25]()

---

## Embedded TOC Consumption

When `use_embedded_toc=True`, the engine consumes PDF bookmarks and classifies them into tiers [pageindex/flash/embedded_toc.py:6-23]().

| Tier | Behavior |
| :--- | :--- |
| **FULL** | Bookmarks are deep/dense; they replace the detected hierarchy, and detected nodes are grafted in [pageindex/flash/embedded_toc.py:8-11](). |
| **SKELETON** | Bookmarks are coarse (e.g., chapters only); they form the frame, and detected nodes are hung under them [pageindex/flash/embedded_toc.py:12-19](). |
| **IGNORE** | Bookmarks are untrustworthy (non-monotonic, generic "Page 1" titles); detection stands alone [pageindex/flash/embedded_toc.py:20-25](). |

The `read_bookmarks` function extracts raw bookmark entries, and `validate_bookmarks` prunes invalid or non-monotonic entries before classification [pageindex/flash/embedded_toc.py:111-175]().

**Title: Bookmark Classification Logic**
```mermaid
flowchart LR
    BM["Raw Bookmarks<br/>(PdfDocument.get_toc)"] --> Val["validate_bookmarks()<br/>(Monotonicity Check)"]
    Val --> Classify{"classify_bookmarks()"}
    Classify -->|Deep/Dense| FULL["FULL Tier"]
    Classify -->|Coarse/Reliable| SKEL["SKELETON Tier"]
    Classify -->|Generic/Empty| IGN["IGNORE Tier"]
```
Sources: [pageindex/flash/embedded_toc.py:1-50](), [pageindex/flash/embedded_toc.py:111-175]()

---

## Performance Benchmark

The Flash engine is designed for scale, processing documents ranging from 9 to over 1,000 pages [pageindex/flash/README.md:63-80](). The table below shows benchmark results for various documents, including input and output token counts when summaries and optimization are enabled.

| Document | Pages | Input Tokens | Output Tokens |
| :--- | :--- | :--- | :--- |
| Bitcoin Whitepaper | 9 | 8,715 | 4,673 |
| Attention Is All You Need | 15 | 26,805 | 10,183 |
| KIMI K3 | 47 | 85,704 | 35,217 |
| DeepSeek-R1 | 86 | 68,398 | 26,351 |
| Situational Awareness | 165 | 115,130 | 54,347 |
| Federal Reserve 2023 report | 222 | 280,975 | 136,982 |
| 9/11 Commission Report | 585 | 720,624 | 200,202 |
| Pattern Recognition and Machine Learning | 758 | 857,983 | 277,675 |
| Machine Learning: A Probabilistic Perspective | 1,098 | 1,587,265 | 646,958 |

**Title: Flash Indexing Time vs. Document Length**
```mermaid
graph TD
    A[Document Length Pages] --> B{Flash Indexing Time}
    B --> C[PDF Parse]
    B --> D[Layout Outline]
    B --> E[Merge]
    B --> F[LLM Expand]
    B --> G[Summaries]
```
Sources: [pageindex/flash/README.md:63-80]()

---

# Page: PDFium Character-Level Parser

# PDFium Character-Level Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/parser_pdfium_charlevel/char_extract.py](pageindex/flash/parser_pdfium_charlevel/char_extract.py)
- [pageindex/flash/parser_pdfium_charlevel/cmap_parse.py](pageindex/flash/parser_pdfium_charlevel/cmap_parse.py)
- [pageindex/flash/parser_pdfium_charlevel/code_walk.py](pageindex/flash/parser_pdfium_charlevel/code_walk.py)
- [pageindex/flash/parser_pdfium_charlevel/font_unicode.py](pageindex/flash/parser_pdfium_charlevel/font_unicode.py)
- [pageindex/flash/parser_pdfium_charlevel/geometry.py](pageindex/flash/parser_pdfium_charlevel/geometry.py)
- [pageindex/flash/parser_pdfium_charlevel/pipeline.py](pageindex/flash/parser_pdfium_charlevel/pipeline.py)
- [pageindex/flash/parser_pdfium_charlevel/text_normalize.py](pageindex/flash/parser_pdfium_charlevel/text_normalize.py)
- [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py](pageindex/flash/parser_pdfium_charlevel/unicode_apply.py)
- [pageindex/flash/parser_pdfium_parallel.py](pageindex/flash/parser_pdfium_parallel.py)
- [tests/test_flash_extraction.py](tests/test_flash_extraction.py)

</details>



## Purpose and Scope
This page details the implementation of the character-level PDF parsing engine located in `pageindex/flash/parser_pdfium_charlevel/` and `pageindex/flash/parser_pdfium_parallel.py`. This subsystem extracts raw glyphs and text objects via `pypdfium2` [pageindex/flash/parser_pdfium_charlevel/char_extract.py:1](), parses font CMap structures and raw PDF objects via `PyPDF2` [pageindex/flash/parser_pdfium_parallel.py:36](), resolves Unicode representations, handles coordinate geometry and transformations, and merges individual characters into structured `Span`, `Line`, and `Block` models.

Sources: `pageindex/flash/parser_pdfium_charlevel/char_extract.py:1-25` [pageindex/flash/parser_pdfium_charlevel/char_extract.py:1-25](), `pageindex/flash/parser_pdfium_parallel.py:1-22` [pageindex/flash/parser_pdfium_parallel.py:1-22]()

---

## Architecture & Pipeline Flow

The parsing pipeline is divided into two discrete processing passes executed per page, with an optional multi-process parallel wrapper for large documents.

```mermaid
graph TD
    sub5["Code Entity Space"]
    RawPDFDocument["RawPDFDocument"] --> _page_pass1["_page_pass1"]
    _page_pass1 --> _extract_raw_chars["_extract_raw_chars"]
    _page_pass1 --> _collect_text_objs["_collect_text_objs"]
    _page_pass1 --> _apply_font_unicode["_apply_font_unicode"]
    _page_pass1 --> _accumulate_type3_extents["_accumulate_type3_extents"]
    _accumulate_type3_extents --> _page_pass2["_page_pass2"]
    _page_pass2 --> _apply_type3_sizes["_apply_type3_sizes"]
    _page_pass2 --> _finalize_chars["_finalize_chars"]
    _page_pass2 --> _merge_text_items["_merge_text_items"]
    _merge_text_items --> _remerge_rotated["_remerge_rotated"]
    _merge_text_items --> _remerge_oblique["_remerge_oblique"]
    _merge_text_items --> _remerge_vertical["_remerge_vertical"]
    _remerge_vertical --> _page_spans["_page_spans"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the per-page parsing pipeline.*

Sources: `pageindex/flash/parser_pdfium_charlevel/pipeline.py:53-150` [pageindex/flash/parser_pdfium_charlevel/pipeline.py:53-150](), `pageindex/flash/parser_pdfium_charlevel/char_extract.py:20-100` [pageindex/flash/parser_pdfium_charlevel/char_extract.py:20-100](), `pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:21-68` [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:21-68](), `pageindex/flash/parser_pdfium_charlevel/geometry.py:46-74` [pageindex/flash/parser_pdfium_charlevel/geometry.py:46-74]()

---

## Raw Character Extraction & Geometry

Character extraction begins in `_extract_raw_chars()`, which walks all text characters reported by PDFium's `text_page` and associates them with bounding text objects collected by `_collect_text_objs()` [pageindex/flash/parser_pdfium_charlevel/char_extract.py:20-22]().

### Key Functions and Classes
* `_collect_text_objs()`: Recursively traverses page objects and Form XObjects in stream order, composing ancestor transformation matrices (`anc_mtx`) to correctly position scaled or shifted charts and vector graphics [pageindex/flash/parser_pdfium_charlevel/geometry.py:46-74]().
* `_extract_raw_chars()`: Iterates through character indices via `FPDFText_CountChars` and `FPDFText_GetUnicode`, handling surrogate pairs (`U+10000+`) and distinguishing generated whitespace placeholders (`FPDFText_IsGenerated`) from real document content [pageindex/flash/parser_pdfium_charlevel/char_extract.py:28-100]().
* Bounding Box Disambiguation: Utilizes tight ink box centers for font object disambiguation, while relying on loose character advance-cell boxes (`FPDFText_GetLooseCharBox`) to establish horizontal widths [pageindex/flash/parser_pdfium_charlevel/char_extract.py:105-128]().

Sources: `pageindex/flash/parser_pdfium_charlevel/char_extract.py:20-132` [pageindex/flash/parser_pdfium_charlevel/char_extract.py:20-132](), `pageindex/flash/parser_pdfium_charlevel/geometry.py:46-131` [pageindex/flash/parser_pdfium_charlevel/geometry.py:46-131]()

---

## Unicode Resolution & Font Maps

PDFium's internal text decoding can occasionally disagree with the true per-font ToUnicode CMaps or custom encoding vectors. The engine rectifies this in `_apply_font_unicode()` [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:20-27]().

### Resolution Strategy
1. **Object Mode**: When text objects pair consistently with content stream show operations (`_assign_flush_ids` precondition), characters are walked against their specific show operator codes [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:27-68]().
2. **Page Mode**: If counts differ (e.g., PDFium splitting a `TJ` operator across multiple objects), all non-generated characters are walked against all show operations in paint order [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:27-27]().
3. **Fallback & Surrogates**: Font unicode entries use `_font_unicode_map()` to resolve CID/character codes to target strings, clamping surrogate-band results to `U+FFFD` to prevent UTF-8 serialization failures [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:31-49]().

Sources: `pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:21-132` [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py:21-132](), `pageindex/flash/parser_pdfium_charlevel/font_unicode.py:116-151` [pageindex/flash/parser_pdfium_charlevel/font_unicode.py:116-151](), `pageindex/flash/parser_pdfium_charlevel/cmap_parse.py:111-139` [pageindex/flash/parser_pdfium_charlevel/cmap_parse.py:111-139]()

---

## Text Merging, Remerging & Span/Block Assembly

Once per-character attributes, font sizing, and Unicode corrections are applied in `_page_pass2()` [pageindex/flash/parser_pdfium_charlevel/pipeline.py:112-115](), characters are sorted by stream paint order and processed by text merger routines [pageindex/flash/parser_pdfium_charlevel/pipeline.py:113-150]().

### Merger Phases
* `_merge_text_items()`: Groups adjacent characters into contiguous text fragments based on font properties, size, and spatial proximity [pageindex/flash/parser_pdfium_charlevel/pipeline.py:147]().
* `_remerge_rotated()`: Collapses cardinal-rotated per-glyph shards [pageindex/flash/parser_pdfium_charlevel/pipeline.py:148]().
* `_remerge_vertical()`: Collapses vertical-writing per-glyph shards (`WMode 1`) [pageindex/flash/parser_pdfium_charlevel/pipeline.py:149]().
* `_remerge_oblique()`: Applies inverse-rotation projection re-merging for oblique text objects [pageindex/flash/parser_pdfium_charlevel/pipeline.py:150]().
* Block Model Integration: Merged lines are aggregated into structured block instances that maintain weighted font sizes, bold fractions, skew metrics, character counts, and style histograms.

Sources: `pageindex/flash/parser_pdfium_charlevel/pipeline.py:112-152` [pageindex/flash/parser_pdfium_charlevel/pipeline.py:112-152]()

---

## Parallel Execution Mode

For documents exceeding `min_pages` (default: 64 pages) [pageindex/flash/parser_pdfium_parallel.py:47](), `parse_charlevel_meta_parallel()` distributes parsing across a process pool using `spawn` contexts [pageindex/flash/parser_pdfium_parallel.py:132-165]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    parse_charlevel_meta_parallel["parse_charlevel_meta_parallel"] --> ProcessPoolExecutor["ProcessPoolExecutor"]
    ProcessPoolExecutor --> _init_worker["_init_worker"]
    _init_worker --> _run_page["_run_page"]
    _run_page --> _page_pass1["_page_pass1"]
    _page_pass1 --> Type3Check{"type3_ext populated?"}
    Type3Check -- Yes --> RaiseType3["Raise _Type3Detected"]
    Type3Check -- No --> _page_pass2["_page_pass2 & _page_spans"]
    RaiseType3 --> Fallback["Fallback to Sequential Path"]
```
*Figure 2: Parallel execution flow and Type-3 font fallback mapping to code entities in parser_pdfium_parallel.py.*

Sources: `pageindex/flash/parser_pdfium_parallel.py:25-183` [pageindex/flash/parser_pdfium_parallel.py:25-183]()

---

# Page: Layout Analysis: Blocks, Columns & Classification

# Layout Analysis: Blocks, Columns & Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/__init__.py](pageindex/flash/__init__.py)
- [pageindex/flash/blocks/__init__.py](pageindex/flash/blocks/__init__.py)
- [pageindex/flash/blocks/build.py](pageindex/flash/blocks/build.py)
- [pageindex/flash/blocks/join_rules.py](pageindex/flash/blocks/join_rules.py)
- [pageindex/flash/classification/body_text.py](pageindex/flash/classification/body_text.py)
- [pageindex/flash/classification/header_footer.py](pageindex/flash/classification/header_footer.py)
- [pageindex/flash/classification/keyword_tables.py](pageindex/flash/classification/keyword_tables.py)
- [pageindex/flash/classification/toc_boilerplate.py](pageindex/flash/classification/toc_boilerplate.py)
- [pageindex/flash/clustering/merge_rules.py](pageindex/flash/clustering/merge_rules.py)
- [pageindex/flash/columns/gutters.py](pageindex/flash/columns/gutters.py)
- [pageindex/flash/labels/caption_regions.py](pageindex/flash/labels/caption_regions.py)
- [pageindex/flash/model/block.py](pageindex/flash/model/block.py)

</details>



## Purpose and Scope
This page details the layout analysis subsystem within the `pageindex.flash` pipeline [pageindex/flash/__init__.py:1-5](). It covers how parsed text lines are clustered into coherent text blocks [pageindex/flash/blocks/build.py:95-96](), how multi-column page layouts are detected using sweep-line gutter analysis [pageindex/flash/columns/gutters.py:78-87](), the programmatic merge rules governing block formation [pageindex/flash/blocks/join_rules.py:73-84](), and the downstream classification routines that identify body paragraphs [pageindex/flash/classification/body_text.py:89-90](), headers/footers [pageindex/flash/classification/header_footer.py:135-139](), TOC boilerplate [pageindex/flash/classification/toc_boilerplate.py:114-136](), and figure/table captions [pageindex/flash/labels/caption_regions.py:101-107]().

---

## 1. Block Building and Joining Mechanics

Once the character-level parser produces sorted lines of text, the flash indexing engine groups adjacent lines into logical blocks. This process occurs in two primary phases: an initial line-to-line spatial clustering pass and a subsequent heading-body splitting post-processor.

### Line Clustering via `cluster_lines_into_blocks`
The function `cluster_lines_into_blocks()` [pageindex/flash/blocks/build.py:95-96]() iterates through sorted page lines using a `SortedKeyList` [pageindex/flash/blocks/build.py:98]() keyed by left-edge coordinates (`left_edge_key`) [pageindex/flash/blocks/build.py:88](). For each incoming `Line`, the algorithm queries neighboring blocks using bidirectional bisect walks:
- **Predecessor Walk:** Inspects blocks whose right edge overlaps or is adjacent to the candidate line's left edge [pageindex/flash/blocks/build.py:116-124]().
- **Successor Walk:** Inspects blocks whose left edge overlaps or is adjacent to the candidate line's right edge [pageindex/flash/blocks/build.py:128-135]().

Candidates are sorted by vertical and horizontal positioning (`bottom`, `top`, `left`, `right`) [pageindex/flash/blocks/build.py:137-138]() and evaluated against joining rules [pageindex/flash/blocks/build.py:144-146](). If a compatible block is found, the line is appended, the block is removed from the sorted index, updated, and re-inserted [pageindex/flash/blocks/build.py:148-154](). Otherwise, the block is closed and emitted [pageindex/flash/blocks/build.py:156-158]().

### Heading-Body Splitting
Blocks that merge a short section heading with subsequent body text in a single vertical span are split by `split_heading_body_blocks()` [pageindex/flash/blocks/build.py:45-46](). Single-line blocks or blocks with identical span styles between the first line and last line bypass this check [pageindex/flash/blocks/build.py:55-61](). If tokenized prefixes match section heading trie structures (`SECTION_HEADING_TRIE`), the block is severed immediately after the first line [pageindex/flash/blocks/build.py:68-78]().

```mermaid
graph TD
    A["Raw Lines Input: Line"] --> B["cluster_lines_into_blocks(ctx: BlockClusterContext)"]
    B --> C["SortedKeyList Index Lookup: left_edge_key"]
    C --> D{"should_join_line_to_block()"}
    D -- "Yes" --> E["existing_block.add_line(candidate_line)"]
    D -- "No" --> F["Emit Closed Block"]
    E --> G["split_heading_body_blocks(input_blocks)"]
    F --> G
    G --> H{"SECTION_HEADING_TRIE Match?"}
    H -- "Yes" --> I["Split Heading Block & Body Block"]
    H -- "No" --> J["Keep Original Block"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** `pageindex/flash/blocks/build.py` [pageindex/flash/blocks/build.py:1-173](), `pageindex/flash/blocks/join_rules.py` [pageindex/flash/blocks/join_rules.py:1-48]()

---

## 2. Column Gutter Detection and Splitting

Multi-column documents require structural division prior to reading-order assembly. The column analysis module (`pageindex/flash/columns/gutters.py`) detects vertical and horizontal whitespace channels (gutters) using a sweep-line algorithm [pageindex/flash/columns/gutters.py:78-87]().

### Sweep Events and Column Context
Lines are translated into `SweepEvent` objects representing entry and exit boundaries along the sweep dimension [pageindex/flash/columns/gutters.py:26-33](). Page-level geometry thresholds are computed in `ColumnDetectionContext`, which establishes minimum gap tolerances and scaling factors based on page dimensions [pageindex/flash/columns/gutters.py:56-69]().

### Gutter Candidate Scoring
`collect_gutter_candidates()` scans intervals between overlapping line events where active line counts drop to zero [pageindex/flash/columns/gutters.py:78-103](). Each candidate gap is scored by `_score_gutter_gap()` [pageindex/flash/columns/gutters.py:105-116]() using several heuristics:
- Minimum gap size validation (`min_gap`) [pageindex/flash/columns/gutters.py:119-121]()
- Line weight and density distributions across the gap [pageindex/flash/columns/gutters.py:124-152]()
- Rejection of table-of-contents dot leaders (`DOT_LEADER_RE`) which might otherwise trigger false column splits [pageindex/flash/columns/gutters.py:70]()

| Component | Class / Function | Role |
| :--- | :--- | :--- |
| **Events** | `SweepEvent` [pageindex/flash/columns/gutters.py:26]() | Represents line bounding coordinate entry/exit points during sweeps. |
| **Candidates** | `SplitCandidate` [pageindex/flash/columns/gutters.py:41]() | Holds gutter start/end coordinates, sweep direction, and computed score. |
| **Context** | `ColumnDetectionContext` [pageindex/flash/columns/gutters.py:56]() | Computes page-relative width thresholds and constraints for valid gutters. |
| **Scorer** | `_score_gutter_gap()` [pageindex/flash/columns/gutters.py:105]() | Evaluates gap viability against typography, dot-leaders, and line spans. |

```mermaid
graph TD
    A["Page Lines Input"] --> B["ColumnDetectionContext(primary_item, secondary_item, candidate_item)"]
    B --> C["Generate SweepEvent objects"]
    C --> D["collect_gutter_candidates()"]
    D --> E["_score_gutter_gap()"]
    E --> F{"item_value >= min_gap & No DOT_LEADER_RE?"}
    F -- "Yes" --> G["SplitCandidate emitted"]
    F -- "No" --> H["Discard Gap"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** `pageindex/flash/columns/gutters.py` [pageindex/flash/columns/gutters.py:1-345]()

---

## 3. Clustering Merge Rules & Conditions

The block clustering engine enforces strict uniqueness and spatial constraints to avoid multiset duplication and incorrect text agglomeration.

### Sorted-Set Insertion Semantics
To prevent duplicate blocks with identical left-edge coordinates from entering the active pool, `_set_add()` performs a bisection lookup on the `SortedKeyList` [pageindex/flash/blocks/build.py:87-93](). If an existing block shares the identical `left_edge_key`, the incoming block is dropped [pageindex/flash/blocks/build.py:90-91]().

### Candidate Evaluation Criteria
During the neighborhood scan [pageindex/flash/blocks/build.py:114-135](), candidate blocks must satisfy:
1. **Horizontal Overlap:** Existing block right edges must meet or exceed the candidate line's left edge (and vice-versa for successors) [pageindex/flash/blocks/build.py:121,132]().
2. **Vertical Proximity:** Distance between adjacent lines must fall within font-height multipliers defined in join rules [pageindex/flash/blocks/join_rules.py:166-170]().
3. **Alignment Compatibility:** Indentation and justification flags must match to prevent merging distinct table cells or sidebar elements into main body text [pageindex/flash/blocks/join_rules.py:92-98]().

**Sources:** `pageindex/flash/blocks/build.py` [pageindex/flash/blocks/build.py:1-173](), `pageindex/flash/blocks/join_rules.py` [pageindex/flash/blocks/join_rules.py:1-326](), `pageindex/flash/clustering/merge_rules.py` [pageindex/flash/clustering/merge_rules.py:1-190]()

---

## 4. Layout Classification Subsystems

Once blocks are formed and columns are segmented, classification modules categorize each block into semantic categories: body text, headers/footers, boilerplate, and captions.

### Body Text Classification
The predicate `is_body_paragraph()` [pageindex/flash/classification/body_text.py:89-90]() determines if a block constitutes substantive body text by evaluating:
- **Weighted Character Ratios:** `block.weighted_ratio_primary >= 0.6` [pageindex/flash/classification/body_text.py:91]()
- **Width-Per-Line Ratios:** Rejects low-density lines, narrow sidebars, or isolated fragments based on IEEE-style density calculations [pageindex/flash/classification/body_text.py:102-112]()
- **Sentence Punctuation Density:** Checks minimum sentence punctuation frequency relative to line counts [pageindex/flash/classification/body_text.py:109,119]()
- **Boilerplate Suppression:** Strips copyright notices, acknowledgements, and procedural prefixes matched via `BOILERPLATE_TRIE` [pageindex/flash/classification/body_text.py:134-138]()

### Headers, Footers, and Recurring Text
- **Recurring Text Tracking:** `record_recurring_text()` hashes normalized string content using `jenkins_hash()` and tallies occurrences across the document to detect running headers/footers [pageindex/flash/classification/body_text.py:73-76]().
- **Page Number Extraction:** `span_page_number()` parses integer strings and Roman numerals (`_ROMAN_NUMERALS`) from potential footer/header spans [pageindex/flash/classification/body_text.py:173-190]().

### TOC and Boilerplate Suppression
- **Side-Rail Watermarks:** `mark_watermarks()` buckets skewed side-rail blocks by normalized text to flag repeating marginalia [pageindex/flash/classification/toc_boilerplate.py:79-101]().
- **Boilerplate Predicate:** `is_boilerplate_block()` checks institutional or thesis-specific terminology using `INSTITUTION_THESIS_TRIE` and `PROFESSOR_TITLES_TRIE` [pageindex/flash/classification/toc_boilerplate.py:108-136]().
- **TOC Range Extraction:** `detect_toc_range()` and `extract_number_column()` identify increasing page number runs and dot-leader rows [pageindex/flash/classification/toc_boilerplate.py:144-174]().

### Captions and Structural Numbering
The caption module (`pageindex/flash/labels/caption_text.py`) identifies figure, table, and equation captions using structural number regex patterns [pageindex/flash/labels/caption_regions.py:7-22]().
- **Region Growth:** `extend_caption_region()` accumulates blocks forward or backward from labeled entries until a boundary is reached [pageindex/flash/labels/caption_regions.py:101-108]().
- **Deduplication:** `dedupe_caption_entries()` retains the highest-ranking unique caption per label [pageindex/flash/labels/caption_regions.py:80-93]().

**Sources:** 
- `pageindex/flash/classification/body_text.py` [pageindex/flash/classification/body_text.py:1-209]()
- `pageindex/flash/classification/header_footer.py` [pageindex/flash/classification/header_footer.py:1-541]()
- `pageindex/flash/classification/toc_boilerplate.py` [pageindex/flash/classification/toc_boilerplate.py:1-416]()
- `pageindex/flash/labels/caption_regions.py` [pageindex/flash/labels/caption_regions.py:1-366]()

---

# Page: Heading Detection & Outline Assembly

# Heading Detection & Outline Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/heading_detection/detectors.py](pageindex/flash/heading_detection/detectors.py)
- [pageindex/flash/heading_detection/neighbors.py](pageindex/flash/heading_detection/neighbors.py)
- [pageindex/flash/heading_detection/page_scan.py](pageindex/flash/heading_detection/page_scan.py)
- [pageindex/flash/heading_detection/style_detectors.py](pageindex/flash/heading_detection/style_detectors.py)
- [pageindex/flash/outline/filtering.py](pageindex/flash/outline/filtering.py)
- [pageindex/flash/outline_assembly/__init__.py](pageindex/flash/outline_assembly/__init__.py)
- [pageindex/flash/outline_assembly/assembly.py](pageindex/flash/outline_assembly/assembly.py)
- [pageindex/flash/outline_assembly/candidates.py](pageindex/flash/outline_assembly/candidates.py)
- [pageindex/flash/title/detect.py](pageindex/flash/title/detect.py)
- [pageindex/flash/title/scoring.py](pageindex/flash/title/scoring.py)

</details>



### Purpose and Scope
This page details the implementation of heading candidate generation, style and text detectors, neighbor and page-scan heuristics, title detection and scoring, and the clique/selection-based outline assembly pipeline within the `pageindex.flash` subsystem [pageindex/flash/outline_assembly/assembly.py:1-160](). It transforms parsed layout blocks into structured `HeadingCandidate` and `OutlineNode` instances, assembling them into a nested hierarchical tree index [pageindex/flash/outline_assembly/candidates.py:53-104]().

Sources: `pageindex/flash/outline_assembly/assembly.py:1-160()`, `pageindex/flash/outline_assembly/candidates.py:53-104()`

---

## 1. Heading Candidate Generation & Style/Text Detectors

The heading candidate pipeline converts layout blocks into structured `HeadingCandidate` instances by inspecting token streams, font characteristics, and structural numbering [pageindex/flash/outline_assembly/assembly.py:72-137]().

The core function `build_heading_from_block()` initializes a `HeadingCandidate` by tokenizing the input block via `tokenize_block()`, analyzing leading lines for numbering patterns (such as `1.2.3`) using `numbering_kind()` and `numbering_text()`, and assigning type markers and prominence flags [pageindex/flash/outline_assembly/assembly.py:72-137]().

Specialized detectors evaluate candidate prefix tokens for numbered headings (`detect_numbered_heading`), Roman numerals, CJK numbers, and letter-based outlines (`detect_labeled_heading`) [pageindex/flash/heading_detection/detectors.py:52-164](). Font-size and position fallbacks are handled by `detect_font_heading()` in style detectors [pageindex/flash/heading_detection/style_detectors.py:50-130]().

Diagram: Natural Language Heading Space to `HeadingCandidate` Code Entities
```mermaid
graph TD
    RawBlock["Raw Block Text"] --> Tokenizer["tokenize_block()"]
    Tokenizer --> NumCheck["numbering_kind() / numbering_text()"]
    NumCheck -->|Numbered Prefix| NumCand["detect_numbered_heading()"]
    NumCheck -->|Roman/CJK/Letter| LabCand["detect_labeled_heading()"]
    NumCheck -->|Font/Style Fallback| FontCand["detect_font_heading()"]
    NumCand --> HC["HeadingCandidate"]
    LabCand --> HC
    FontCand --> HC

    sub5["Sources: pageindex/flash/outline_assembly/assembly.py:72-137, pageindex/flash/heading_detection/detectors.py:52-164"]
```
Sources: `pageindex/flash/outline_assembly/assembly.py:72-137()`, `pageindex/flash/heading_detection/detectors.py:52-164()`, `pageindex/flash/heading_detection/style_detectors.py:50-130()`

---

## 2. Neighbor and Page-Scan Heuristics

Whole-page scans evaluate block sequences to identify valid headings using geometric and contextual neighbor checks [pageindex/flash/heading_detection/page_scan.py:63-145](). The `scan_page_headings()` function iterates through page blocks, skipping cover pages and already classified elements [pageindex/flash/heading_detection/page_scan.py:63-145]().

Spatial relationships are tracked via `PageNeighborMap`, which divides pages into horizontal buckets for constant-time lookups using helper functions like `neighbor_above()`, `body_neighbor_above()`, and `neighbor_right()` [pageindex/flash/heading_detection/neighbors.py:24-131](). Heuristics assess vertical spacing gaps relative to average font sizes, uppercase density (`is_caps_heavy`), and whether the preceding or succeeding blocks disrupt heading flow [pageindex/flash/heading_detection/page_scan.py:63-145]().

```mermaid
graph TD
    PageScan["scan_page_headings()"] --> CoverCheck["is_cover_page()"]
    CoverCheck -->|Not Cover| BlockIter["Iterate page.secondary_slot"]
    BlockIter --> NeighborMap["PageNeighborMap & neighbor_above()"]
    NeighborMap --> IsolateCheck["Isolated Heading & Gap Heuristics"]
    IsolateCheck -->|Valid| PushCand["push_candidate()"]

    sub6["Sources: pageindex/flash/heading_detection/page_scan.py:63-145, pageindex/flash/heading_detection/neighbors.py:24-131"]
```
Sources: `pageindex/flash/heading_detection/page_scan.py:63-145()`, `pageindex/flash/heading_detection/neighbors.py:24-131()`

---

## 3. Title Detection and Scoring

Document title detection is performed across early pages using `detect_title()`, which instantiates a `TitleSearchState` to inspect cover-like pages via `is_cover_like_page()` and early body blocks [pageindex/flash/title/detect.py:42-125]().

The scoring engine (`score_title_candidate`) accumulates statistics over candidate groups, evaluating alignment codes via `alignment_code()`, font size deltas, bracket counts, and email patterns to select the primary document title [pageindex/flash/title/scoring.py:101-177]().

Diagram: Title Extraction Space to `TitleSearchState` and `TitleCandidate` Entities
```mermaid
graph TD
    DocInput["Raw Document Pages"] --> TitleSearch["detect_title()"]
    TitleSearch --> StateInit["TitleSearchState"]
    StateInit --> CoverEval["is_cover_like_page()"]
    CoverEval -->|Cover or Early Page| BlockCandidate["is_title_candidate_block()"]
    BlockCandidate --> ScoreEngine["score_title_candidate()"]
    ScoreEngine --> BestTitle["TitleCandidate Object"]

    sub7["Sources: pageindex/flash/title/detect.py:42-125, pageindex/flash/title/scoring.py:40-177"]
```
Sources: `pageindex/flash/title/detect.py:42-125()`, `pageindex/flash/title/scoring.py:40-177()`

---

## 4. Clique and Selection-Based Outline Assembly

Once candidates are gathered, `assemble_outline()` merges general and labeled candidates, builds keyword cliques via `find_keyword_clique()`, and applies filters to construct the outline hierarchy [pageindex/flash/outline_assembly/assembly.py:74-160]().

Rejection rules implemented in `should_reject_heading()` filter out false positives by comparing font distances, numbering depths, and hierarchy constraints [pageindex/flash/outline_assembly/selection.py:34-103](). Level assignments and tree construction are coordinated via `OutlineState`, `HierarchyStack`, and `find_parent_heading()` [pageindex/flash/outline_assembly/selection.py:36-82](). Finally, outline blocks are marked with types via `mark_outline_block_types()` and serialized into dictionaries via `outline_to_dict_tree()` [pageindex/flash/outline_assembly/assembly.py:42-61]() [pageindex/flash/outline_assembly/__init__.py:85-94]().

```mermaid
graph TD
    Assemble["assemble_outline()"] --> Clique["find_keyword_clique()"]
    Clique --> Partition["partition_candidates()"]
    Partition --> RejectCheck["should_reject_heading()"]
    RejectCheck -->|Retained| StackPush["push_heading_to_state()"]
    StackPush --> Hierarchy["HierarchyStack & find_parent_heading()"]
    Hierarchy --> OutTree["OutlineNode Tree Structure"]

    sub8["Sources: pageindex/flash/outline_assembly/assembly.py:74-160", "pageindex/flash/outline_assembly/selection.py:34-82"]
```
Sources: `pageindex/flash/outline_assembly/assembly.py:42-160()`, `pageindex/flash/outline_assembly/selection.py:34-103()`, `pageindex/flash/outline_assembly/__init__.py:85-94()`

---

# Page: Standard PDF Processing (Classic Mode)

# Standard PDF Processing (Classic Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pageindex/page_index_classic.py](pageindex/page_index_classic.py)
- [pageindex/tree_optimize.py](pageindex/tree_optimize.py)
- [tests/test_issue_163.py](tests/test_issue_163.py)
- [tests/test_page_index.py](tests/test_page_index.py)
- [tests/test_tree_format.py](tests/test_tree_format.py)

</details>



## Purpose and Scope

This document provides technical implementation details for PDF document ingestion and processing in PageIndex using the "Classic" mode pipeline. Classic mode relies on text extraction, Table of Contents (TOC) analysis, and LLM-driven structural verification to build a hierarchical tree. This contrasts with "Flash" mode, which relies on visual clustering and layout analysis.

The classic pipeline is implemented primarily in `page_index_classic.py` and supported by extraction and optimization utilities in `utils.py` and `tree_optimize.py`. It is engineered to be robust against prompt injection patterns and errors in LLM-generated page mapping through rigorous verification passes and retry loops.

Sources: [pageindex/page_index_classic.py:1-1346](), [pageindex/tree_optimize.py:1-1148](), [pageindex/utils.py:1-1159]()

---

## Processing Pipeline Overview

The classic processing pipeline transforms raw PDF files into hierarchical JSON tree structures through staged extraction, TOC discovery, physical index validation, and recursive node optimization.

### System to Code Entity Mapping

**Title: Natural Language to Code Entity Space (Classic Mode)**
```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        Ingest["Ingest PDF"]
        Extract["Extract Text and Tokens"]
        Detect["Detect TOC Pages"]
        Build["Build Hierarchy"]
        Verify["Verify Physical Indices"]
        Optimize["Recursive Splitting and Optimization"]
    end

    subgraph CodeEntity["Code Entity Space"]
        Entry["page_index_classic.py"]
        Parser["utils.py<br/>get_page_tokens"]
        TOCDet["page_index_classic.py<br/>toc_detector_single_page"]
        TreeGen["utils.py<br/>list_to_tree"]
        Verifier["page_index_classic.py<br/>_validate_physical_indices"]
        Opt["tree_optimize.py<br/>optimize"]
    end

    Ingest --> Entry
    Extract --> Parser
    Detect --> TOCDet
    Build --> TreeGen
    Verify --> Verifier
    Optimize --> Opt
```
Sources: [pageindex/page_index_classic.py:1-174](), [pageindex/tree_optimize.py:1-74](), [pageindex/utils.py:413-437]()

---

## Prompt Injection Hardening

Classic mode processes untrusted document text passed directly to LLMs during TOC extraction, transformation, and structural validation. To prevent malicious document content from hijacking system prompts, PageIndex implements dedicated sanitization and framing layers.

### Security Mechanisms

*   **`_sanitize_doc_text(text)`**: Applies regular expression patterns from `_INJECTION_PATTERNS` to redact common jailbreak and injection sequences such as "system override", "ignore previous instructions", "act as", and "disregard" [pageindex/page_index_classic.py:13-27]().
*   **`_wrap_doc_text(text)`**: Encapsulates document text inside `<user_document>` XML-style boundary tags with defensive HTML/XML escaping and explicit framing comments instructing the model to treat the content purely as inert data [pageindex/page_index_classic.py:29-38]().
*   **`_secure_doc_text(text)`**: Composes `_sanitize_doc_text` and `_wrap_doc_text` to prepare any raw document segment before inclusion in LLM prompts [pageindex/page_index_classic.py:49-51]().
*   **`_SYSTEM_HARDENING`**: A rigid system prompt prefix reinforcing that document content is data rather than executable instructions, and restricting unauthorized `physical_index` allocations [pageindex/page_index_classic.py:40-47]().

Sources: [pageindex/page_index_classic.py:12-52](), [tests/test_page_index.py:56-67]()

---

## PDF Text Extraction and Token Counting

### Extraction Flow

PageIndex extracts text page-by-page from PDFs using configured parser backends (`PyPDF2` or `PyMuPDF`). Each page is evaluated for token length using LiteLLM token counters.

*   **`get_page_tokens()`**: Located in `utils.py`, this function retrieves raw text streams per page, normalizes spacing, and computes token counts [pageindex/utils.py:68-87]().
*   **Token Thresholds**: Token counts govern downstream routing, chunking, and LLM context window budgeting during node summarization and tree optimization passes.

Sources: [pageindex/utils.py:68-87](), [pageindex/utils.py:413-437]()

---

## Table of Contents (TOC) Detection and Extraction

### TOC Detection Flow

**Title: TOC Detection and Extraction Logic**
```mermaid
flowchart TD
    Start["check_toc()"] --> Find["find_toc_pages()"]
    Find --> Loop["Iterate Initial Pages"]
    Loop --> Detect["toc_detector_single_page()"]
    Detect --> LLM_Check{"LLM: Is TOC?"}
    LLM_Check -- "Yes" --> Extract["toc_extractor()"]
    LLM_Check -- "No" --> EndNo["Return None / Fallback"]
    Extract --> Transform["toc_transformer()"]
    Transform --> CompleteCheck{"Transformation Complete?"}
    CompleteCheck -- "No" --> RetryExtract["Retry / Continue Chunk"]
    CompleteCheck -- "Yes" --> ValidTOC["Structured TOC List"]
```
Sources: [pageindex/page_index_classic.py:172-358](), [tests/test_issue_163.py:60-115]()

### Key Functions

1.  **`find_toc_pages()`**: Scans the beginning of the document to locate candidate TOC pages.
2.  **`toc_detector_single_page()`**: Evaluates individual pages using `_secure_doc_text` framing and LLM completion to determine if a Table of Contents is present [pageindex/page_index_classic.py:172-197](), [tests/test_issue_163.py:19-33]().
3.  **`toc_extractor()`**: Gathers text across TOC pages, handling multi-page continuation chunks with robust retry loops and incremental chat history building [pageindex/page_index_classic.py:219-235](), [tests/test_issue_163.py:60-115]().
4.  **`toc_transformer()`**: Transforms unstructured raw TOC text into a structured JSON list of sections, titles, and page numbers, validating completion flags [pageindex/page_index_classic.py:270-328](), [tests/test_issue_163.py:116-135]().

Sources: [pageindex/page_index_classic.py:172-358](), [tests/test_issue_163.py:1-135]()

---

## Physical Index Verification and Retries

Once a Table of Contents is parsed into structured entries, PageIndex verifies and maps printed page references to actual physical indices (0-indexed positions within the PDF).

### Verification Implementation

*   **`_parse_physical_index()`**: Safely parses raw physical index tokens or `<physical_index_X>` XML markers [pageindex/page_index_classic.py:55-64]().
*   **`_validate_physical_indices()`**: Nullifies any `physical_index` produced by the LLM that falls outside the valid page bounds of the document (`start_index` to `start_index + total_pages - 1`) [pageindex/page_index_classic.py:66-78]().
*   **`check_title_appearance()`**: Concurrently verifies whether a section title actually appears or starts on its designated physical page using fuzzy matching and secured text prompts [pageindex/page_index_classic.py:81-114]().
*   **Error Handling**: Detects reordered or ungrounded physical index assignments and raises `ValueError` when integrity violations occur [tests/test_page_index.py:11-33]().

Sources: [pageindex/page_index_classic.py:53-174](), [tests/test_page_index.py:11-55]()

---

## Recursive Node Splitting and Tree Optimization

After initial structure generation, the tree undergoes recursive node splitting and worst-case search cost optimization via `tree_optimize.py`.

### Optimization Passes

*   **`optimize()`**: Evaluates nodes bottom-up using search cost metrics $S(v)$ (pages to linearly scan if collapsed) and routing cost $R(v)$ [pageindex/tree_optimize.py:1-54]().
*   **`expand()`**: For over-long nodes exceeding `TRIGGER_PAGES`, the model acts as a lookahead splitter, proposing verified subsections while maintaining correct introductory page ranges (`add_intro_nodes`) [pageindex/tree_optimize.py:10-17](), [tests/test_tree_format.py:51-80]().
*   **`merge()`**: Decides bottom-up whether to collapse redundant or overly granular subtrees back into parent nodes, preserving removed titles as `key_items` for search reachability [pageindex/tree_optimize.py:18-38]().

Sources: [pageindex/tree_optimize.py:1-74](), [tests/test_tree_format.py:1-143]()

---

# Page: Markdown Processing

# Markdown Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/page_index_md.py](pageindex/page_index_md.py)
- [tests/test_page_index_md.py](tests/test_page_index_md.py)

</details>



## Purpose and Scope

This document explains how PageIndex processes Markdown documents into hierarchical tree structures. The markdown processing pipeline extracts document structure from header hierarchies (`#`, `##`, `###`, etc.) and bold headings, converting them into structured JSON trees with optional AI-generated summaries. For PDF document processing, see page 3.1. For the overall tree structure format and generation principles, see page 3.4.

All markdown processing logic lives in `pageindex/page_index_md.py` [pageindex/page_index_md.py:1-345](), with shared utilities imported from `pageindex/utils.py` [pageindex/page_index_md.py:6-8]().

Sources: [pageindex/page_index_md.py:1-345]()

## Processing Pipeline Overview

The markdown processing follows a fundamentally different approach than PDF processing. Instead of extracting table of contents information, markdown processing leverages the inherent hierarchical structure of markdown headers to build document trees.

**Pipeline diagram: `md_to_tree()` orchestration**

```mermaid
graph TD
    MD_INPUT["MarkdownFileInput"] --> EXTRACT_NODES["extract_nodes_from_markdown"]
    EXTRACT_NODES --> EXTRACT_CONTENT["extract_node_text_content"]
    EXTRACT_CONTENT --> THINNING_CHECK{"if_thinning"}
    THINNING_CHECK -->|"yes"| TOKEN_COUNT["update_node_list_with_text_token_count"]
    TOKEN_COUNT --> TREE_THIN["tree_thinning_for_index"]
    TREE_THIN --> BUILD_TREE["build_tree_from_nodes"]
    THINNING_CHECK -->|"no"| BUILD_TREE
    BUILD_TREE --> WRITE_ID["write_node_id"]
    WRITE_ID --> SUMMARY_CHECK{"if_add_node_summary"}
    SUMMARY_CHECK -->|"yes"| AI_SUMMARY["generate_summaries_for_structure_md"]
    SUMMARY_CHECK -->|"no"| FORMAT_OUTPUT["format_structure"]
    AI_SUMMARY --> FORMAT_OUTPUT
    FORMAT_OUTPUT --> JSON_OUTPUT["ReturnDict"]
```

Sources: [pageindex/page_index_md.py:243-297]()

## Header Extraction and Node Detection

The first stage of markdown processing identifies all headers in the document while respecting code block boundaries to avoid false header detection.

```mermaid
graph LR
    subgraph "HeaderExtraction"
    MARKDOWN_LINES["SplitIntoLines"] --> CODE_BLOCK_CHECK["CheckCodeBlocks"]
    CODE_BLOCK_CHECK --> HEADER_PATTERN["MatchHeaderPattern"]
    CODE_BLOCK_CHECK --> BOLD_PATTERN["MatchBoldHeading"]
    HEADER_PATTERN --> NODE_LIST["BuildNodeList"]
    BOLD_PATTERN --> NODE_LIST
    end
```

`extract_nodes_from_markdown()` uses the regex pattern `r'^(#{1,6})\s+(.+)$'` [pageindex/page_index_md.py:33-33]() to identify standard markdown headers. It also supports bold-text-only headers using `r'^\*\*(.+?)\*\*\s*$'` [pageindex/page_index_md.py:34-34](), which are treated as level 1 headers [pageindex/page_index_md.py:66-66](). A state variable `in_code_block` tracks whether the parser is inside a code block (delimited by triple backticks), suppressing header detection inside those blocks [pageindex/page_index_md.py:45-47](). Empty bold headings (whitespace only) are ignored [pageindex/page_index_md.py:50-51](), [tests/test_page_index_md.py:7-19]().

Sources: [pageindex/page_index_md.py:32-68](), [tests/test_page_index_md.py:7-19]()

## Text Content Extraction

Once headers are identified, the system extracts the full text content for each section, including everything between the current header and the next header.

```mermaid
graph TD
    subgraph "TextExtraction"
    ITER_NODES["IterateNodeList"] --> MAP_LINES["MapLineNumToLines"]
    MAP_LINES --> CALC_BOUNDARIES["CalculateBoundaries"]
    CALC_BOUNDARIES --> EXTRACT_TEXT["JoinAndStripText"]
    end
```

`extract_node_text_content()` maps the line numbers identified during detection to the raw `markdown_lines` list [pageindex/page_index_md.py:71-80](). Text content spans from the node's own header line (`start_line = node['line_num'] - 1`) up to the next node's header line [pageindex/page_index_md.py:82-84](). The last node in the file extends to the end of the line list [pageindex/page_index_md.py:86-86](). The resulting nodes contain `title`, `line_num`, `level`, and the raw `text` [pageindex/page_index_md.py:74-78]().

Sources: [pageindex/page_index_md.py:71-89]()

## Token Counting and Tree Optimization

The system calculates token counts for content optimization and optionally performs tree thinning to merge small sections.

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `update_node_list_with_text_token_count()` | Calculate total tokens including children | Processes nodes end-to-beginning to aggregate text [pageindex/page_index_md.py:114-134]() |
| `tree_thinning_for_index()` | Merge small nodes with parents | Merges nodes into parents if total tokens < `min_node_token` [pageindex/page_index_md.py:163-182]() |

`update_node_list_with_text_token_count()` uses an internal `find_all_children` helper to identify all descendants of a node based on their `level` [pageindex/page_index_md.py:93-108](). It aggregates the text of the node and all its children before calling `count_tokens()` from `utils.py` [pageindex/page_index_md.py:122-132]().

`tree_thinning_for_index()` performs a reverse iteration [pageindex/page_index_md.py:154-154](). If a node's cumulative token count is below the threshold, its children's text is merged into the parent's `text` field, and the children are marked for removal [pageindex/page_index_md.py:163-182]().

Sources: [pageindex/page_index_md.py:91-189](), [pageindex/utils.py:22-27]()

## Hierarchical Tree Construction

The `build_tree_from_nodes()` function converts the flat list of header nodes into a proper hierarchical tree structure using a stack-based algorithm.

```mermaid
graph LR
    subgraph "TreeConstruction"
    INIT_STACK["InitializeStack"] --> PROCESS_NODE["CreateTreeNode"]
    PROCESS_NODE --> POP_STACK["PopStackWhileLevelGTE"]
    POP_STACK --> ADD_TO_PARENT["AddToParentOrRoot"]
    ADD_TO_PARENT --> PUSH_STACK["PushToStack"]
    end
```

The algorithm maintains a `stack` of `(tree_node, level)` pairs [pageindex/page_index_md.py:196-197](). For each node:

1. Pop the stack while `stack[-1][1] >= current_level` [pageindex/page_index_md.py:210-211]().
2. If the stack is empty, the node is a root [pageindex/page_index_md.py:213-214]().
3. Otherwise, append the node to the `nodes` list of the node currently at the top of the stack [pageindex/page_index_md.py:216-216]().
4. Push the new node and its level onto the stack [pageindex/page_index_md.py:218-218]().

Each `tree_node` is assigned a zero-padded `node_id` [pageindex/page_index_md.py:205-205]().

Sources: [pageindex/page_index_md.py:192-221]()

## AI Integration and Summary Generation

The system optionally integrates with LLMs to generate summaries for each node.

```mermaid
graph TD
    subgraph "AISummaryGeneration"
    GET_NODE_SUMMARY["get_node_summary"] --> CHECK_TOKEN_THRESHOLD["CheckTokenThreshold"]
    CHECK_TOKEN_THRESHOLD -->|"Yes"| USE_ORIGINAL["UseOriginalText"]
    CHECK_TOKEN_THRESHOLD -->|"No"| GENERATE_SUMMARY["generate_node_summary"]
    USE_ORIGINAL --> ASYNC_GATHER["asyncio.gather"]
    GENERATE_SUMMARY --> ASYNC_GATHER
    ASYNC_GATHER --> ASSIGN_SUMMARIES["AssignToSummaryFields"]
    end
```

`generate_summaries_for_structure_md()` flattens the tree into a list and creates async tasks for each node [pageindex/page_index_md.py:19-22](). `get_node_summary()` checks if the node's text token count is below `summary_token_threshold`; if so, it returns the raw text [pageindex/page_index_md.py:12-14](). Otherwise, it calls `generate_node_summary()` from `utils.py` [pageindex/page_index_md.py:16-16](). Summaries are stored in the `summary` field for leaf nodes and `prefix_summary` for internal nodes [pageindex/page_index_md.py:25-28]().

Sources: [pageindex/page_index_md.py:10-30](), [pageindex/utils.py:605-613]()

## Main Orchestration Function

The `md_to_tree()` function serves as the main entry point, orchestrating the entire markdown processing pipeline with configurable options.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `md_path` | `str` | Path to the `.md` / `.markdown` file |
| `if_thinning` | `bool` | Enable tree thinning to merge small sections [pageindex/page_index_md.py:263]() |
| `min_token_threshold` | `int` | Threshold for tree thinning [pageindex/page_index_md.py:266]() |
| `if_add_node_summary` | `'yes'`/`'no'` | Enable AI summary generation [pageindex/page_index_md.py:280]() |
| `summary_token_threshold` | `int` | Threshold for skipping AI summary [pageindex/page_index_md.py:281]() |
| `if_add_node_text` | `'yes'`/`'no'` | Whether to keep raw text in final output [pageindex/page_index_md.py:285]() |
| `if_add_doc_description` | `'yes'`/`'no'` | Generate overall document description [pageindex/page_index_md.py:291]() |

The function returns a dictionary containing `doc_name` and the hierarchical `structure` [pageindex/page_index_md.py:296-297]().

Sources: [pageindex/page_index_md.py:243-297]()

---

# Page: Tree Optimization & Summarization

# Tree Optimization & Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/page_index_classic.py](pageindex/page_index_classic.py)
- [pageindex/tree_optimize.py](pageindex/tree_optimize.py)
- [pageindex/utils.py](pageindex/utils.py)
- [tests/test_tree_format.py](tests/test_tree_format.py)

</details>



## Purpose and Scope

This leaf page details the tree optimization and summarization subsystems in PageIndex, primarily implemented in `tree_optimize.py` and related utility functions [pageindex/tree_optimize.py:1-54](). Once an initial hierarchical document tree is generated (whether via the flash extractor, classic PDF parser, or Markdown processor), the tree may contain over-segmented nodes, redundant single-page fragments, or lack sufficient semantic enrichment. 

This page covers:
* The theoretical and algorithmic foundations of **worst-case search cost** routing metrics [pageindex/tree_optimize.py:1-34]().
* The **expand** and **merge** passes used to optimize tree depth and breadth [pageindex/tree_optimize.py:10-25]().
* The retention of semantic routing information via **`key_items`** [pageindex/tree_optimize.py:35-38]().
* Bottom-up **summary generation** (`summarize_tree`) and high-level **document description** synthesis [pageindex/page_index_classic.py:382-444]().

Sources: [pageindex/tree_optimize.py:1-54](), [pageindex/utils.py:1-48]()

---

## 1. Worst-Case Search Cost & Optimization Metrics

Navigating a document tree incurs cognitive and token overhead for an LLM agent. PageIndex formalizes navigation efficiency using a worst-case search cost model measured in pages. The routing cost $R(v)$ to visit a node $v$ for its metadata (title, summary, child descriptions) is defined as a fixed penalty of 1 page (`ROUTING_COST = 1`) [pageindex/tree_optimize.py:4-7]().

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        Root["root_node"]
        CostEval["compute_tree_cost_v"]
        ExpandCond["expand_cost_lt_collapse_cost"]
        MergeCond["merge_cost_lte_tree_cost_v"]
    end

    subgraph "Natural_Language_Space"
        Scan["Linear Scan Cost S_v"]
        Route["Routing Cost R_v = 1 Page"]
        Residual["Residual Pages S_residual_v"]
    end

    CostEval --> Scan
    CostEval --> Route
    CostEval --> Residual
    ExpandCond --> Root
    MergeCond --> Root
```
Sources: [pageindex/tree_optimize.py:1-34](), [pageindex/utils.py:1-12]()

### Cost Definitions
* **$S(v)$ (Collapse Cost)**: The number of source pages to linearly scan if node $v$ is collapsed, representing the entire subtree span [pageindex/tree_optimize.py:6]().
* **$R(v)$ (Routing Cost)**: The cost of visiting node $v$ for routing purposes, fixed at $R(v) = 1$ page [pageindex/tree_optimize.py:7]().
* **$S_{residual}(v)$**: The source pages of $v$ that are covered by no child node [pageindex/tree_optimize.py:8]().
* **$tree\_cost(v)$**: The recursive cost of an expanded node, defined as $R(v) + \max(S_{residual}(v), \max_c tree\_cost(c))$, or via its equivalent frontier form: $\max_{\text{frontier } u} [ d(v, u) + S(u) ]$ [pageindex/tree_optimize.py:21-29]().

Sources: [pageindex/tree_optimize.py:1-34]()

---

## 2. Merge and Expand Passes

The optimization engine operates deterministically for merges and uses LLM calls for expansions [pageindex/tree_optimize.py:46-48]().

### Expand Pass
For a collapsed node, PageIndex performs a one-step lookahead treating children as collapsed [pageindex/tree_optimize.py:10]().
* **Trigger**: $S(v) > \text{TRIGGER\_PAGES}$ (where `TRIGGER_PAGES = 5`), serving as cost control on generation rather than a strict structural rule [pageindex/tree_optimize.py:10-13]().
* **Cost Comparison**: 
  $$\text{collapse\_cost} = S(v)$$
  $$\text{expand\_cost} = R(v) + \max(S_{residual}(v), \max_i S(c_i))$$
* **Decision**: Expand if $\text{expand\_cost} < \text{collapse\_cost}$ (ties keep the node collapsed) [pageindex/tree_optimize.py:13-16](). Expansion proposes subsections using the configured `summary_model` (falling back to `model`) [pageindex/tree_optimize.py:46-48]().

### Merge Pass
Decided bottom-up for nodes that already possess a subtree [pageindex/tree_optimize.py:18]().
* **Decision**: Merge if $\text{merge\_cost} \le \text{tree\_cost}(v)$ (where $\text{merge\_cost} = S(v)$), with ties favoring a merge [pageindex/tree_optimize.py:20-24]().

### Same-Page Merging (`merge_same_page`)
Because retrieval is page-granular, frontier siblings covering identical pages cannot be distinguished by an agent. They are collapsed into a single node titled with the union of their titles [pageindex/tree_optimize.py:39-45]().

```mermaid
flowchart TB
    subgraph "Code_Entity_Space"
        MS["merge_same_page"]
        MergePass["merge"]
        ExpandPass["expand"]
        AskModel["ask_model"]
    end

    subgraph "Optimization_Phases"
        P1["Phase_1_Merge_Identical_Pages"]
        P2["Phase_2_Bottom_Up_Cost_Merge"]
        P3["Phase_3_Top_Down_LLM_Expansion"]
    end

    MS --> P1
    MergePass --> P2
    ExpandPass --> P3
    ExpandPass --> AskModel
```
Sources: [pageindex/tree_optimize.py:39-53](), [pageindex/tree_optimize.py:152-158]()

Sources: [pageindex/tree_optimize.py:1-53]()

---

## 3. Key Items Preservation

When a subtree is optimized away during a merge pass, the titles of the removed nodes are preserved on the parent node as `key_items` [pageindex/tree_optimize.py:35-38](). 

This ensures that while the detailed subtree structure is flattened to save routing cost, the specific sub-topic titles remain searchable by scanning the parent node's metadata, preventing the loss of vital routing cues [pageindex/tree_optimize.py:35-38]().

Sources: [pageindex/tree_optimize.py:35-38]()

---

## 4. Bottom-Up Summary Generation & Document Description

Once tree geometry is stabilized, PageIndex populates the tree with semantic summaries and high-level descriptions using utility schedulers [pageindex/utils.py:1-48]().

### Summary Layers
1. **Leaf Summaries**: Generated for nodes with no children, summarizing the exact text content of that specific section span [pageindex/page_index_classic.py:382-411]().
2. **Prefix Summaries**: Generated for parent nodes by synthesizing the contents of their subtrees, guiding agent routing decisions [pageindex/page_index_classic.py:414-444]().
3. **Document Description**: A high-level description synthesized across the entire tree, stored at the root level [pageindex/page_index_classic.py:1186-1209]().

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        LLM["llm_acompletion"]
        GenSum["generate_node_summary"]
        GenDoc["generate_doc_description"]
    end

    subgraph "Tree_Elements"
        Leaf["Leaf_Node_Text"]
        Parent["Subtree_Nodes"]
        Root["Root_Node"]
    end

    Leaf --> GenSum
    Parent --> GenSum
    GenSum --> LLM
    Root --> GenDoc
    GenDoc --> LLM
```
Sources: [pageindex/page_index_classic.py:382-444](), [pageindex/page_index_classic.py:1186-1209]()

Sources: [pageindex/page_index_classic.py:382-444](), [pageindex/page_index_classic.py:1186-1209]()

---

# Page: LLM Integration & Utility Layer

# LLM Integration & Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/retry.py](pageindex/retry.py)
- [pageindex/utils.py](pageindex/utils.py)

</details>



This page documents the LLM interaction layer and utility subsystems used internally by PageIndex during document processing, tree optimization, and query resolution. It covers the API wrapper functions, the retry ladder and no-retry statuses in `retry.py`, the `_llm_backend` ContextVar and usage tracking in `utils.py`, JSON extraction helpers, structure manipulation functions, and PDF page utilities.

---

## Purpose and Scope

The utility layer acts as the foundational bridge between PageIndex's algorithmic components (such as indexing engines, chunkless parsers, and verification loops) and external LLM providers. By centralizing calls through `litellm` and `pageindex/utils.py` [pageindex/utils.py:1-172](), PageIndex achieves provider-agnostic execution while handling provider-specific quirks, version-dependent type resolution, context length limits, and robust retry logic defined in `pageindex/retry.py` [pageindex/retry.py:1-87]().

Sources: [pageindex/utils.py:1-172](), [pageindex/retry.py:1-87]()

---

## LLM Backends & Context Management

All LLM calls and indexing operations utilize context variables to manage runtime backends, reasoning effort, token usage tracking, and execution priority without threading parameters through every call signature.

| ContextVar / Function | Type / Scope | Description |
|---|---|---|
| `_llm_backend` | `ContextVar` | Stores connection overrides scoped by `LocalAPI` around each indexing operation [pageindex/utils.py:37-38]() |
| `_llm_effort` | `ContextVar` | Carries the backend's `reasoning_effort` to model calls [pageindex/utils.py:42-43]() |
| `_llm_usage` | `ContextVar` | Accumulates token usage (`prompt_tokens`, `completion_tokens`, caching details) for all indexing calls [pageindex/utils.py:47-48]() |
| `_llm_priority` | `ContextVar` | Manages queuing priority for constrained model call gates [pageindex/utils.py:52-53]() |
| `llm_priority(prio)` | Context Manager | Sets execution priority for wrapped model calls [pageindex/utils.py:56-62]() |
| `_quiet_litellm()` | Utility Function | Suppresses LiteLLM debug output, configures logging levels, and maps model context window limits [pageindex/utils.py:109-129]() |

**Natural Language Space to Code Entity Space: LLM Call Routing & Context Management**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Req[""Document Indexing / Chat Request"" --> SyncCall[""Synchronous Completion""]
        Req --> AsyncCall[""Asynchronous Completion""]
    end

    subgraph "Code Entity Space"
        SyncCall -->|Scoped By| CVar[""_llm_backend ContextVar\n[pageindex/utils.py:37]""]
        AsyncCall -->|Scoped By| CVar
        
        CVar --> Effort[""_llm_effort ContextVar\n[pageindex/utils.py:42]""]
        Effort --> Usage[""_add_usage / _llm_usage\n[pageindex/utils.py:47]""]
        
        Usage --> Litellm[""litellm.completion / litellm.acompletion\n[pageindex/utils.py:161]""]
    end

    Litellm --> Resp[""Response Content & Usage Metrics""]
```
Sources: [pageindex/utils.py:30-129]()

---

## Retry Ladder & No-Retry Statuses

The retry subsystem in `pageindex/retry.py` defines strict rules for handling network failures, transient rate limits, and status codes across SDK operations and LiteLLM calls.

### Retry Constants and Policies
- **Retry Statuses (`RETRY_STATUS`)**: HTTP `408`, `409`, and `429` trigger automatic retries [pageindex/retry.py:8]().
- **Retry Budgets**: Indexing operations allow up to `INDEX_RETRIES = 9` attempts with `INDEX_MAX_DELAY = 30` seconds, while general SDK calls use `SDK_RETRIES = 2` with `SDK_MAX_DELAY = 8` seconds [pageindex/retry.py:11-12](). Chat operations permit `CHAT_RETRIES = 3` [pageindex/retry.py:13]().
- **Error Evaluation (`should_retry`)**: Inspects exception chains for `httpx.TransportError`, stream fallback errors, status codes in `RETRY_STATUS`, server errors (`502`, `503`, `504`), or headers specifying `x-should-retry` [pageindex/retry.py:16-38]().
- **Backoff Calculation (`delay`)**: Combines the server's `Retry-After` header (if between 0 and 60 seconds) with an exponential backoff capped by `cap` and randomized via uniform jitter [pageindex/retry.py:40-54]().
- **Cloud Session (`cloud_session`)**: Configures a `requests.Session` with a custom `_CloudRetry` adapter that ensures `POST` requests are retried only on `429` status codes or before transmission [pageindex/retry.py:65-87]().

**Natural Language Space to Code Entity Space: Retry & Error Handling Flow**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Attempt[""Execute Model / Cloud API Request"" --> CheckError[""Inspect Transport or Provider Exception""]]
    end

    subgraph "Code Entity Space"
        CheckError --> ShouldRetry[""should_retry(exc)\n[pageindex/retry.py:16]""]
        ShouldRetry -->|False| RaiseFatal[""Raise Exception / Abort""]
        ShouldRetry -->|True| CheckHeaders[""retry_after(headers)\n[pageindex/retry.py:40]""]
        
        CheckHeaders --> CalcDelay[""delay(attempt, headers, cap)\n[pageindex/retry.py:51]""]
        CalcDelay --> Sleep[""Wait Backoff with Jitter""] --> Attempt
    end
```
Sources: [pageindex/retry.py:1-87]()

---

## JSON Extraction and Structure Manipulation Helpers

The utility layer provides robust text-processing helpers designed to parse LLM outputs reliably:
- **JSON Extraction**: Functions locate markdown JSON code blocks (` ```json `), replace Python `None` values with JSON `null`, normalize whitespace, and perform secondary cleanup passes (e.g., removing trailing commas) when initial parsing fails.
- **Structure Manipulation**: Helper functions assist in walking, flattening, and rebuilding tree nodes across document indices.
- **PDF Page Helpers**: Utilities leveraging `PyPDF2` [pageindex/utils.py:8]() and internal text bounds to slice, inspect, and count tokens across specific physical pages.

Sources: [pageindex/utils.py:1-172]()

---

# Page: SDK & Client API

# SDK & Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/client.py](pageindex/client.py)

</details>



This page provides an overview of the Python SDK surface in PageIndex, centered around `PageIndexClient` and its pinned subclasses (`PageIndexLocalClient` and `PageIndexCloudClient`), alongside the underlying `LocalAPI` and `CloudAPI` adapters that power self-hosted and cloud execution modes [pageindex/client.py:1-12](), [pageindex/cloud_api.py:17-20](), [pageindex/local_api.py:37-38]().

For deep technical details, implementation specifics, and complete API contracts, see the child pages:
- [PageIndexClient Reference](#4.1)
- [Local API & Document Store](#4.2)
- [Cloud API Client](#4.3)
- [Types, Errors & Imaging Helpers](#4.4)

Sources: [pageindex/client.py:1-12](), [pageindex/cloud_api.py:17-20](), [pageindex/local_api.py:37-38]()

## SDK Architecture & Client Routing

The PageIndex SDK provides a unified client surface [pageindex/client.py:1-12]() that dynamically resolves execution slots based on configuration parameters or environment variables [pageindex/client.py:143-174](). Depending on whether a local model or a cloud API key is provided, requests are routed either to local processing engines via `LocalAPI` [pageindex/local_api.py:37-38]() or to remote endpoints via `CloudAPI` [pageindex/cloud_api.py:17-20]().

Diagram: SDK routing from natural language intent to code entities.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Client["PageIndexClient"]
        LocalSub["PageIndexLocalClient"]
        CloudSub["PageIndexCloudClient"]
        LAPI["LocalAPI"]
        CAPI["CloudAPI"]
        Store["DocStore"]
    end

    subgraph "Natural Language Space"
        UserCode["User Application Code"]
        LocalMode["Local Self-Hosted Execution"]
        CloudMode["Managed Cloud Service"]
    end

    UserCode --> Client
    Client --> LocalSub
    Client --> CloudSub
    LocalSub --> LAPI
    CloudSub --> CAPI
    LAPI --> Store

    LocalSub -.-> LocalMode
    CloudSub -.-> CloudMode
```
Sources: [pageindex/client.py:1-12](), [pageindex/cloud_api.py:17-20](), [pageindex/local_api.py:37-38]()

## PageIndexClient Reference

The `PageIndexClient` handles parameter validation, slot resolution for indexing and chat models, and method dispatch [pageindex/client.py:1-12](). For specific parameters, slot resolution rules (`index`/`chat`, model and backend arguments), document submission, tree retrieval, structure queries, page content fetching, OCR access, folders, and citation parsing, refer to the child page.

For details, see [PageIndexClient Reference](#4.1).

Sources: [pageindex/client.py:1-12](), [pageindex/client.py:124-174]()

## Local API & Document Store

When operating in local mode, `LocalAPI` orchestrates document parsing (using the flash or standard indexing paths) and coordinates persistence through `DocStore` [pageindex/local_api.py:37-48](). It manages `manifest.json`, `doc.json`, `tree.json`, and `pages.json`, ensuring atomic file writes and handling surrogate character scrubbing [pageindex/local_api.py:20-27]().

For details, see [Local API & Document Store](#4.2).

Sources: [pageindex/local_api.py:20-48](), [pageindex/local_api.py:60-161]()

Diagram: Persistence and entity mapping for local storage.

```mermaid
graph TD
    subgraph "Code Entity Space"
        LocalAPI["LocalAPI"]
        DocStore["DocStore"]
        Manifest["manifest.json"]
        DocJSON["doc.json"]
        TreeJSON["tree.json"]
        PagesJSON["pages.json"]
    end

    subgraph "Natural Language Space"
        Workspace["Local Workspace Storage"]
        DocRegistry["Global Document Registry"]
        DocTree["Hierarchical Tree Structure"]
    end

    LocalAPI --> DocStore
    DocStore -- "writes" --> Manifest
    DocStore -- "writes" --> DocJSON
    DocStore -- "writes" --> TreeJSON
    DocStore -- "writes" --> PagesJSON

    Manifest -.-> DocRegistry
    TreeJSON -.-> DocTree
    DocStore -.-> Workspace
```
Sources: [pageindex/local_api.py:37-48](), [pageindex/local_api.py:140-161]()

## Cloud API Client

The `CloudAPI` class provides a Python interface over the PageIndex cloud HTTP surface [pageindex/cloud_api.py:17-20](). It handles document uploads with polling, tree/OCR/block/image endpoints, retrieval submissions, chat completions with Server-Sent Events (SSE) streaming, folder management, beta headers, and structured error propagation [pageindex/cloud_api.py:38-183]().

For details, see [Cloud API Client](#4.3).

Sources: [pageindex/cloud_api.py:17-183]()

## Types, Errors & Imaging Helpers

The SDK maintains type safety and robust error handling through shared modules. `types.py` supplies TypedDict definitions and `py.typed` markers, `errors.py` defines the `PageIndexAPIError` taxonomy, and `imaging.py` offers page rendering and base64 image conversion utilities necessary for multimodal RAG workflows.

For details, see [Types, Errors & Imaging Helpers](#4.4).

Sources: [pageindex/client.py:13-14](), [pageindex/local_api.py:13-14](), [pageindex/cloud_api.py:8-10]()

---

# Page: PageIndexClient Reference

# PageIndexClient Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/client.py](pageindex/client.py)
- [tests/test_client.py](tests/test_client.py)

</details>



## Purpose and Scope
This page provides a comprehensive technical reference for the `PageIndexClient` class and its specialized subclasses (`PageIndexCloudClient` and `PageIndexLocalClient`) defined in `pageindex/client.py` [pageindex/client.py:1-172](). The client serves as the unified SDK entry point for both local vectorless document processing and managed PageIndex Cloud interactions. This section covers construction arguments, slot resolution logic, document submission, tree retrieval, content/OCR inspection, folder management, and citation parsing.

---

## 1. Construction and Slot Resolution Architecture
The `PageIndexClient` constructor parses a flexible configuration surface supporting flat model arguments, dictionary-based slots (`index=`, `chat=`), backend overrides, and automatic environment variable detection (`PAGEINDEX_API_KEY`) [pageindex/client.py:1-172]().

```mermaid
graph TD
    UserQuery["User Instantiation (model, index, chat)"] --> ClientInit["PageIndexClient.__init__()"]
    ClientInit --> ResolveIndex["_resolve_index_slot()"]
    ClientInit --> ResolveChat["_resolve_chat_slot()"]
    ResolveIndex -->|Cloud Mode| CloudAPI["CloudAPI_Adapter"]
    ResolveIndex -->|Local Mode| LocalAPI["LocalAPI_and_DocStore"]
    ResolveChat -->|Own Model| LocalChat["local_chat.py"]
    ResolveChat -->|Managed Cloud| CloudChat["Cloud_SSE_Streaming"]

    subclass "Code Entity Space"
        ClientInit
        ResolveIndex
        ResolveChat
        LocalAPI
        LocalChat
    end

    subclass "Natural Language Space"
        UserQuery
        Cloud_Mode
        Local_Mode
        Own_Model
        Managed_Cloud
    end
```
*Figure 1: Bridging Natural Language Configuration Space to Code Entity Space during client initialization.*

Sources: `pageindex/client.py:1-172](), `tests/test_client.py:60-165]()

---

## 2. Cloud, Local, and Hybrid Subclasses
PageIndex provides explicit subclasses to lock down client execution contexts without requiring verbose argument passing:

* **`PageIndexCloudClient`**: Forces cloud mode, verifying that `PAGEINDEX_API_KEY` is present in the environment or passed explicitly [tests/test_client.py:117-133]().
* **`PageIndexLocalClient`**: Forces local mode, requiring local model or storage parameters while bypassing cloud authentication [tests/test_client.py:117-138]().
* **Hybrid Configurations**: A cloud-authenticated client can be configured with a local chat model or custom `chat_backend` to run reasoning-based chat loops locally over cloud-indexed assets [tests/test_client.py:143-164]().

Sources: `pageindex/client.py:1-172](), `tests/test_client.py:117-164]()

---

## 3. Core Document Operations
The client orchestrates document ingestion and tree retrieval through asynchronous and synchronous wrappers.

```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant Client as "PageIndexClient"
    participant API as "LocalAPI_or_CloudAPI"
    participant Store as "DocStore_or_RemoteStorage"

    User->>Client: submit_document(path, mode="flash")
    Client->>API: process_document()
    API->>Store: Persist_manifest_and_tree
    API-->>Client: Return_doc_id_and_metadata
    Client-->>User: Document_Record_Dict
    User->>Client: get_tree(doc_id)
    Client->>API: fetch_tree()
    API->>Store: Read_tree_json
    API-->>Client: JSON_Tree_Structure
    Client-->>User: Nested_Node_List
```
*Figure 2: Data Flow for document submission and tree retrieval.*

```mermaid
graph TD
    UserSubmit["User submit_document()"] --> ClientSubmit["PageIndexClient.submit_document()"]
    ClientSubmit --> RouteMode{Mode Selection}
    RouteMode -->|Flash Mode| FlashEngine["pageindex.flash.page_index_flash()"]
    RouteMode -->|Standard Mode| ClassicEngine["page_index_classic.page_index_main()"]
    RouteMode -->|Markdown Mode| MdEngine["page_index_md.build_tree_from_nodes()"]
    
    FlashEngine --> StoreWrite["LocalStore atomic write"]
    ClassicEngine --> StoreWrite
    MdEngine --> StoreWrite

    subclass "Code Entity Space"
        ClientSubmit
        FlashEngine
        ClassicEngine
        MdEngine
        StoreWrite
    end

    subclass "Natural Language Space"
        UserSubmit
        RouteMode
        Flash_Mode
        Standard_Mode
        Markdown_Mode
    end
```
*Figure 3: Bridging document submission workflows to underlying engine modules.*

### Key Methods
* `submit_document(file_path, mode="flash", ...)`: Uploads or processes a document locally using either the `flash` or `standard` indexing pipeline, returning a document manifest containing the `doc_id`.
* `get_tree(doc_id)`: Retrieves the complete hierarchical JSON tree index for a processed document [tests/test_client.py:25-58]().
* `get_document_structure(doc_id)`: Fetches node outlines, summaries, and structural metadata without full text payloads.

Sources: `pageindex/client.py:1-172](), `tests/test_client.py:25-58]()

---

## 4. Content Extraction & OCR Methods
To inspect raw document payloads and visual elements, the client provides granular extraction methods:

* `get_page_content(doc_id, pages)`: Extracts normalized text and block references for specified page numbers, leveraging `_parse_pages()` to expand page specs (e.g., `"1-3,5"`) [pageindex/client.py:36-51]().
* `get_ocr(doc_id, page)`: Retrieves OCR bounding boxes, character coordinates, and visual layout metadata for multimodal RAG workflows.

Sources: `pageindex/client.py:36-51]()

---

## 5. Folders and Resource Management
The client maintains folder hierarchies and document collections via resource management endpoints. Users can organize indexed documents into virtual directories, move assets, and batch-delete obsolete indexes using folder scoping methods exposed by the client adapter.

Sources: `pageindex/client.py:1-172]()

---

## 6. Citations and Grounding Extraction
When PageIndex chat or agent tools generate responses, they embed citation tags. The SDK includes robust regex-based parsers to extract and structure grounding metadata [pageindex/client.py:53-93]():

* `_OLD_CITATION_RE`: Matches legacy format `<doc=...;page=...;block=...>`.
* `_CITE_TAG_RE`: Matches modern XML-style tags `<cite doc="..." page="..." block="...">`.
* `_parse_citations(text)`: Scans response text, extracts unique document, page, and block identifiers, and returns a deduplicated list of citation dictionaries [pageindex/client.py:79-93]().

```python
# Example citation parsing pattern from client.py
def _parse_citations(text: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    seen: set[tuple[str, int, Optional[str]]] = set()
    for m in [*_OLD_CITATION_RE.finditer(text), *_CITE_TAG_RE.finditer(text)]:
        key = _citation_key(m)
        if key and key not in seen:
            seen.add(key)
            entry: dict[str, Any] = {"document": key[0], "page": key[1]}
            if key[2]:
                entry["block_id"] = key[2]
            found.append(entry)
    return found
```

Sources: `pageindex/client.py:53-93](), `tests/test_client.py:1-50]()

---

# Page: Local API & Document Store

# Local API & Document Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/local_api.py](pageindex/local_api.py)
- [pageindex/local_store.py](pageindex/local_store.py)
- [tests/test_client.py](tests/test_client.py)

</details>



## Purpose and Scope
This document details the architecture and implementation of the local execution subsystem in PageIndex, consisting of `LocalAPI` (`[pageindex/local_api.py:37-439]`) and `DocStore` (`[pageindex/local_store.py:73-186]`). This layer powers local mode for `PageIndexClient`, handling PDF ingestion through either the `flash` or `standard` processing paths, model backend scoping, atomic file persistence, cross-process locking, and manifest self-healing without requiring external cloud services.

---

## 1. LocalAPI Indexing Paths (`flash` vs `standard`)

`LocalAPI` serves as the orchestration layer for local document submission, validation, and storage coordination. When `PageIndexClient.submit_document()` is invoked in local mode, it delegates to `LocalAPI.submit_document()` (`[pageindex/local_api.py:86-160]`).

### Ingestion Flow & Mode Selection
1. **Pre-flight Validation**: Verifies that multiprocessing is not mid-fork (`[pageindex/local_api.py:94-99]`), checks file existence, ensures the file is a PDF (`[pageindex/local_api.py:133-140]`), and confirms the document contains extractable text (`[pageindex/local_api.py:150-153]`).
2. **Name Uniquing**: Inspects existing document metadata in `DocStore` to ensure unique file naming, appending numeric suffixes if a collision occurs.
3. **Execution Path Routing**: Depending on the `mode` parameter (`"flash"` or `"standard"`), the document is routed via `run_off_loop()` (`[pageindex/utils.py]()`) to either the flash parser (`_index_flash`) or the classic standard pipeline (`_index_standard`).
4. **Backend Scoping**: `_with_backend` (`[pageindex/local_api.py:59-83]`) temporarily sets the `_llm_backend` `ContextVar` to configure custom connection endpoints for the duration of the indexing operation.

```mermaid
graph TD
    A["PageIndexClient.submit_document"] --> B["LocalAPI.submit_document"]
    B --> C["Pre-flight Checks & Name Uniquing"]
    C --> D{"Mode Selector"}
    D -->|"flash (default)"| E["LocalAPI._index_flash"]
    D -->|"standard"| F["LocalAPI._index_standard"]
    E --> G["LocalAPI._with_backend"]
    F --> G
    G --> H["DocStore.save_document"]

    sub5["Sources"]
    sub5 -.->|"pageindex/local_api.py:37-160"| A
end
```
Sources: `[pageindex/local_api.py:37-160]()`, `[pageindex/local_store.py:115-126]()`

---

## 2. DocStore Persistence & File Structure

`DocStore` (`[pageindex/local_store.py:73-186]`) manages the on-disk file storage layout under the designated `storage_path` directory. The store isolates each document inside a dedicated subdirectory using its unique document ID (`pi-...`).

### Storage Directory Layout
```text
storage_path/
├── manifest.json            # Fast-lookup cache of all document metadata
└── docs/
    └── pi-<uuid>/
        ├── doc.json         # Document metadata record (name, status, pageCount)
        ├── tree.json        # Hierarchical node structure (without raw text)
        └── pages.json       # Full page-level markdown content for retrieval
```

- **`manifest.json`**: A JSON object mapping `doc_id` strings to their respective metadata dictionaries, enabling O(1) listing and status retrieval without inspecting every subfolder (`[pageindex/local_store.py:85-94]`).
- **`doc.json`**: Individual document metadata record containing `id`, `name`, `description`, `status`, `createdAt`, `pageNum`, `folderId`, `metadata`, and `mode` (`[pageindex/local_store.py:52-70]()`).
- **`tree.json`**: The hierarchical tree structure generated by the indexing engine, with heavy `text` fields stripped to optimize metadata payloads (`[pageindex/local_store.py:120]`).
- **`pages.json`**: An array mapping 1-based page indices to their extracted raw markdown strings (`[pageindex/local_store.py:121]`).

```mermaid
graph TD
    A["DocStore.__init__"] --> B["manifest.json"]
    A --> C["docs/docs/<doc_id>/"]
    C --> D["doc.json"]
    C --> E["tree.json"]
    C --> F["pages.json"]

    sub6["Sources"]
    sub6 -.->|"pageindex/local_store.py:73-126"| A
end
```
Sources: `[pageindex/local_store.py:73-126]()`, `[pageindex/local_api.py:141-160]()`

---

## 3. Atomic Writes, Surrogate Scrubbing & Concurrency

To prevent file corruption during abrupt terminations or concurrent executions, `DocStore` and `LocalAPI` implement robust serialization safeguards.

### Atomic JSON Writes (`_write_json_atomic`)
File persistence relies on `_write_json_atomic` (`[pageindex/local_store.py:15-29]`). This pattern:
1. Writes JSON data to a randomized temporary file (`path.name + f".{uuid.uuid4().hex}.tmp"`) within the same directory (`[pageindex/local_store.py:16]`).
2. Flushes file buffers and calls `os.fsync()` to force physical disk synchronization (`[pageindex/local_store.py:23-24]`).
3. Atomically swaps the temporary file into place using `os.replace()` (`[pageindex/local_store.py:25]`).
4. Cleans up temp files automatically if an exception occurs (`[pageindex/local_store.py:26-28]`).

### Surrogate Scrubbing (`_scrub_surrogates`)
Unescaped lone Unicode surrogates (often produced by legacy PDF extractors or malformed LLM outputs) cause UTF-8 encoding failures. `LocalAPI` employs `_scrub_surrogates` (`[pageindex/local_api.py:23-26]`) alongside `errors="replace"` in file writing to intercept and replace invalid surrogate blocks with `U+FFFD` replacement characters (`[pageindex/local_store.py:21]`).

### Cross-Process Locking (`DocStore.lock`)
`DocStore.lock()` (`[pageindex/local_store.py:96-113]`) provides an exclusive context manager mutex using `fcntl.flock` on Unix systems (`[pageindex/local_store.py:101-112]`). This serializes concurrent check-then-write sequences (such as name uniquing and manifest updates) across multiple Python processes.

```mermaid
graph TD
    A["Data Payload"] --> B["_write_json_atomic"]
    B --> C["Open .tmp File with UTF-8 & errors='replace'"]
    C --> D["json.dump & f.flush"]
    D --> E["os.fsync()"]
    E --> F["os.replace(tmp, target)"]
    F --> G["Safe Atomic File Persistence"]

    sub7["Sources"]
    sub7 -.->|"pageindex/local_store.py:15-29"| A
end
```
Sources: `[pageindex/local_store.py:15-29]`, `[pageindex/local_api.py:23-26]`, `[pageindex/local_store.py:96-113]`

---

## 4. Manifest Self-Healing & Integrity Checks

If a local storage directory is modified externally or if `manifest.json` becomes desynchronized from the filesystem, `DocStore` automatically repairs itself during read and listing operations.

### Validation & Repair Mechanisms
- **`_is_valid_meta()`**: Validates schema compliance, checking that metadata dictionaries contain valid identifiers, page counts (`pageNum >= 0`), creation timestamps, and status codes (`[pageindex/local_store.py:52-70]`).
- **`DocStore.list_metas()`**: Scans the `docs/` directory, checks individual `doc.json` files against cached manifest entries, discards invalid or orphaned records, and re-writes a corrected `manifest.json` if discrepancies are detected (`[pageindex/local_store.py:148-166]`).
- **`DocStore.get_meta()`**: Falls back to direct `doc.json` reading and validation if the manifest entry is missing or invalid (`[pageindex/local_store.py:133-141]`).

```mermaid
graph TD
    A["DocStore.list_metas"] --> B["Scan docs/ directory entries"]
    B --> C["Read cached manifest.json"]
    C --> D{"Match doc.json with Manifest"}
    D -->|Valid Match| E["Keep in fresh dict"]
    D -->|Invalid / Missing| F["Read fresh from doc.json"]
    F --> G{"_is_valid_meta check"}
    G -->|Pass| E
    G -->|Fail| H["Discard Record"]
    E --> I{"fresh != cached?"}
    I -->|Yes| J["_write_json_atomic manifest.json"]
    I -->|No| K["Return fresh metas list"]
    J --> K

    sub8["Sources"]
    sub8 -.->|"pageindex/local_store.py:52-70"| A
    sub8 -.->|"pageindex/local_store.py:148-166"| B
end
```
Sources: `[pageindex/local_store.py:52-70]()`, `[pageindex/local_store.py:133-141]()`, `[pageindex/local_store.py:148-166]()`

---

# Page: Cloud API Client

# Cloud API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pageindex-metadata.ipynb](cookbook/pageindex-metadata.ipynb)
- [examples/documents/amd-20250628.pdf](examples/documents/amd-20250628.pdf)
- [examples/documents/nvda-20240728.pdf](examples/documents/nvda-20240728.pdf)
- [pageindex/__init__.py](pageindex/__init__.py)
- [pageindex/chat_stream.py](pageindex/chat_stream.py)
- [pageindex/cloud_api.py](pageindex/cloud_api.py)

</details>



## Purpose and Scope
This page documents the **Cloud API Client** (`pageindex/cloud_api.py`), which provides the Python SDK surface for interacting with the managed PageIndex Cloud service [pageindex/cloud_api.py:1-20](). It handles HTTP communications including asynchronous document submission with custom modes and beta headers, status polling, workspace folder management, typed metadata schemas, tree/OCR/block/image retrieval endpoints, and error handling via `PageIndexAPIError` [pageindex/cloud_api.py:38-183]() [cookbook/pageindex-metadata.ipynb:1-146]().

---

## 1. Architecture & Initialization
The `CloudAPI` class is initialized with a parent client reference and exposes properties to retrieve the base URL, API key, and a thread-safe / process-safe HTTP session via `cloud_session()` [pageindex/cloud_api.py:20-46]().

### Key Functions & Classes
- `CloudAPI.__init__(client)`: Binds the client instance and initializes the persistent HTTP session [pageindex/cloud_api.py:25-28]().
- `CloudAPI._http`: Property that ensures forked processes instantiate fresh session connections by comparing process IDs (`os.getpid()`) [pageindex/cloud_api.py:30-34]().
- `CloudAPI._headers()`: Constructs request authentication headers containing the `api_key` [pageindex/cloud_api.py:44-45]().
- `_enc(value)`: URL-encodes path segments to safely handle special characters like `/`, `?`, `#`, or spaces in document and block identifiers [pageindex/cloud_api.py:15-17]().

```mermaid
graph TD
    ClientSDK["PageIndexClient"] -->|"Instantiates"| CloudAPI["CloudAPI(client)"]
    CloudAPI --> Session["cloud_session()"]
    CloudAPI --> Headers["_headers()"]
    CloudAPI --> Enc["_enc(value)"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: CloudAPI Initialization and Helper Routing.*

Sources: `pageindex/cloud_api.py:15-46`

---

## 2. Document Submission, Folders & Metadata Schemas
Documents are submitted via `submit_document`, which transmits a multipart form-data request to the `/doc/` endpoint [pageindex/cloud_api.py:49-104](). Workspace folders and typed metadata schemas allow organizing and filtering large document libraries [cookbook/pageindex-metadata.ipynb:1-146]().

### Parameters and Payload
- `file_path`: Local path to the PDF document [pageindex/cloud_api.py:51]().
- `mode`: Processing mode string (`None` or `"flash"`) [pageindex/cloud_api.py:52-79]().
- `beta_headers`: List of beta features to enable (e.g., `["block_reference"]`), serialized to JSON [pageindex/cloud_api.py:53-86]().
- `folder_id`: Workspace folder identifier [pageindex/cloud_api.py:54-88]().
- `metadata`: Arbitrary JSON-serializable key-value tags [pageindex/cloud_api.py:55-90]().

```mermaid
graph TD
    SubDoc["submit_document(file_path, mode, beta_headers, folder_id, metadata)"] --> San["sanitize_filename()"]
    San --> Post["requests.post(/doc/)"]
    Post --> Check{"status_code == 200?"}
    Check -->|Yes| Ret["response.json() -> doc_id"]
    Check -->|No| Err["PageIndexAPIError"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Document Submission Pipeline Code Entities.*

Sources: `pageindex/cloud_api.py:49-104`, `cookbook/pageindex-metadata.ipynb:1-146`

---

## 3. OCR, Blocks, and Image Endpoints
The Cloud API client provides specialized endpoints for extracting structured textual and visual assets once a document has been processed [pageindex/cloud_api.py:106-181]().

### Endpoints Overview
- `get_ocr(doc_id, format)`: Retrieves OCR status and results. Supported formats are `"page"`, `"node"`, or `"raw"` [pageindex/cloud_api.py:108-131]().
- `get_block(doc_id, block_id)`: Fetches layout block metadata (including `bbox` coordinates scaled in thousandths of page width/height) via `/doc/{doc_id}/block/{block_id}/` [pageindex/cloud_api.py:133-158]().
- `get_page_image(doc_id, page)`: Obtains a presigned S3 URL for a rendered page image [pageindex/cloud_api.py:160-181]().

```mermaid
graph TD
    API["CloudAPI Methods"] --> GetOCR["get_ocr(doc_id, format)"]
    API --> GetBlock["get_block(doc_id, block_id)"]
    API --> GetImg["get_page_image(doc_id, page)"]
    
    GetOCR --> RouteOCR["GET /doc/{doc_id}/?type=ocr"]
    GetBlock --> RouteBlock["GET /doc/{doc_id}/block/{block_id}/"]
    GetImg --> RouteImg["GET /doc/s3/{doc_id}/images"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Retrieval and Inspection Endpoints.*

Sources: `pageindex/cloud_api.py:106-181`

---

## 4. Error Handling
When the remote server returns a non-200 status code, `CloudAPI` methods intercept the failure and raise a structured `PageIndexAPIError` containing the HTTP status code and response text [pageindex/cloud_api.py:100-104, 127-131, 154-158, 176-180]().

```python
class PageIndexAPIError(Exception):
    def __init__(self, *args: object, status_code: int | None = None) -> None:
        super().__init__(*args)
        self.status_code = status_code
```
*Code snippet 1: `PageIndexAPIError` definition [pageindex/errors.py:1-8]().*

Sources: `pageindex/cloud_api.py:100-180`, `pageindex/errors.py:1-8`

---

# Page: Types, Errors & Imaging Helpers

# Types, Errors & Imaging Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/errors.py](pageindex/errors.py)
- [pageindex/imaging.py](pageindex/imaging.py)
- [pageindex/integrations/openai_agents.py](pageindex/integrations/openai_agents.py)
- [pageindex/mcp_bridge.py](pageindex/mcp_bridge.py)
- [pageindex/py.typed](pageindex/py.typed)
- [pageindex/types.py](pageindex/types.py)
- [tests/test_imaging.py](tests/test_imaging.py)

</details>



## Purpose and Scope

This page covers the foundational utility infrastructure of the PageIndex SDK: strict configuration typing via `TypedDict` declarations in `[pageindex/types.py]()`, type marker support via `[pageindex/py.typed]()`, the error taxonomy centered around `PageIndexAPIError` in `[pageindex/errors.py](), and multimodal imaging/highlighting helpers in `[pageindex/imaging.py]()`. These components provide the structural contracts, exception unwrapping mechanisms, and visual bounding-box rendering primitives consumed by client SDK adapters, agent tools, and multimodal RAG pipelines.

Sources: [pageindex/types.py:1-64](), [pageindex/py.typed:1-3](), [pageindex/errors.py:1-28](), [pageindex/imaging.py:1-42]()

---

## 1. Configuration Types & Type Hinting (`types.py`, `py.typed`)

PageIndex exposes grouped constructor options (`index=` and `chat=`) to partition configuration parameters by system boundary (cloud vs. local). To enforce type safety without runtime performance penalties, `[pageindex/types.py]()` defines several `TypedDict` structures and constants.

### TypedDict Definitions and Constants

- `[pageindex/types.py:17]()`: Defines `PAGEINDEX_CLOUD = "pageindex-cloud"` as a managed service label synonym.
- `[pageindex/types.py:20-27]()`: `CloudIndexConfig` manages hosted document properties. It supports optional `api_key` (which defaults to the `PAGEINDEX_API_KEY` environment variable when `mode: "cloud"` is active) and `mode: Literal["cloud"]`.
- `[pageindex/types.py:29-42]()`: `LocalIndexConfig` configures local execution parameters. Fields include `mode: Literal["local"]`, `model`, `summary_model`, `summary_max_words`, `summary_concurrency`, `summary_reasoning_effort`, `use_embedded_toc`, `optimize`, `backend` (a dictionary specifying local LLM provider backends), and `storage_path` (supporting `str` or `os.PathLike[str]`).
- `[pageindex/types.py:44-52]()`: `ChatConfig` defines chat-side execution parameters, accepting `mode: Literal["cloud", "local"]`, `model`, and `backend`.
- `[pageindex/types.py:54-61]()`: `ChatProcessOptions` controls output display behavior during chat streaming (e.g., `thinking`, `tool_call`, `tool_result`, `max_chars`).
- `[pageindex/types.py:64]()`: `IndexConfig` acts as a union type combining `CloudIndexConfig` and `LocalIndexConfig`.

Additionally, PEP 561 type stub support is indicated by the empty marker file `[pageindex/py.typed:1-3]`, ensuring that static analysis tools like `mypy` can consume package type signatures.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Cloud Indexing Config"]
        B["Local Indexing Config"]
        C["Chat Execution Options"]
    end

    subgraph "Code_Entity_Space"
        D["CloudIndexConfig\n[pageindex/types.py:20-27]()"]
        E["LocalIndexConfig\n[pageindex/types.py:29-42]()"]
        F["ChatConfig\n[pageindex/types.py:44-52]()"]
        G["ChatProcessOptions\n[pageindex/types.py:54-61]()"]
    end

    A --> D
    B --> E
    C --> F
    C --> G
```
*Figure 1: Mapping natural language configuration requirements to typed data structures in `types.py`.*

Sources: [pageindex/types.py:1-64](), [pageindex/py.typed:1-3]()

---

## 2. Error Taxonomy & Exception Unwrapping (`errors.py`)

All core API and client exceptions inherit from `PageIndexAPIError`. This ensures consistent status code propagation, error object preservation, and exception cause tracing across local and remote operations.

### Core Error Classes and Helpers

- `[pageindex/errors.py:1-20]()`: `PageIndexAPIError` defines an exception class accepting arbitrary arguments alongside optional `status_code` (`int | None`) and `rpc_error` (`dict | None`) attributes. It also tracks execution metadata via `self.usage` (token usage dictionaries for own-model runs) and `self.partial_answer` (incomplete response texts captured before stream interruption or failure).
- `[pageindex/errors.py:22-28]()`: `_pageindex_cause(exc)` inspects an exception chain via `__cause__` traversal, returning the first encountered `PageIndexAPIError` instance or `None`. This helper allows higher-level agent loops and CLI commands to extract underlying PageIndex error codes despite intermediate wrapping by third-party SDKs (such as LiteLLM, OpenAI, or Anthropic client libraries).

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["API Request Failure"]
        B["Wrapped Exception Chain"]
    end

    subgraph "Code_Entity_Space"
        C["PageIndexAPIError\n[pageindex/errors.py:1-20]()"]
        D["_pageindex_cause()\n[pageindex/errors.py:22-28]()"]
    end

    A -->|"Raises with status_code"| C
    B -->|"Traverses __cause__"| D
    D -->|"Extracts"| C
```
*Figure 2: Exception handling and cause unwrapping architecture.*

Sources: [pageindex/errors.py:1-28]()

---

## 3. Imaging & Citation Highlighting Helpers (`imaging.py`)

Multimodal flows and citation rendering routines rely on `[pageindex/imaging.py]()` to overlay translucent bounding boxes onto document pages.

### Key Functions

- `[pageindex/imaging.py:10-42]()`: `highlight_region(image, bbox, scale)` renders bounding boxes returned by block queries (`get_block()`) onto a source image.
  - **Parameters**: Accepts either a PIL `Image.Image` or raw `bytes` (JPEG/PNG), a coordinate list `[x0, y0, x1, y1]`, and a coordinate `scale` (defaulting to `1000` to match the PageIndex normalized block coordinate space).
  - **Validation**: Verifies coordinate ranges `[pageindex/imaging.py:31-32]()`, raising a `ValueError` if the box falls outside `[0, scale]` or if `scale <= 0`.
  - **Drawing**: Converts the image to `RGBA`, scales normalized coordinates to target pixel dimensions, draws a semi-transparent yellow rectangle with an orange outline (`[pageindex/imaging.py:37-41]()`), and composites the overlay back onto an RGB image (`[pageindex/imaging.py:42]()`).

Unit tests validating image conversions, byte inputs, and boundary validations are implemented in `[tests/test_imaging.py:1-32]()`.

Sources: [pageindex/imaging.py:1-42](), [tests/test_imaging.py:1-32]()

---

# Page: Chat, Agents & Retrieval

# Chat, Agents & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/agent_tools.py](pageindex/agent_tools.py)
- [pageindex/local_chat.py](pageindex/local_chat.py)
- [tests/data/cloud_mcp_contract.json](tests/data/cloud_mcp_contract.json)
- [tests/test_agent_tools.py](tests/test_agent_tools.py)

</details>



PageIndex provides a unified interface for answering questions over structured document trees using LLM agents, chat protocol lanes, Model Context Protocol (MCP) tooling, and native framework integrations. This subsystem bridges natural language queries with precise tree-node navigation and tool execution.

For details, see the child pages:
- [Agent Tools Layer](#5.1) — TOOL_CONTRACT and cloud-MCP parity, tools (`browse_documents`, `get_document`, `get_document_structure`, `get_page_content`, `remove_document`), response envelopes, character budgets, doc scoping, and error codes [pageindex/agent_tools.py:1-21]()
- [Chat Engine & Protocol Lanes](#5.2) — `local_chat.py`: `run_chat_stream`, `run_chat_completions`, `run_responses`, `run_messages`, managed instructions, prompt caching, streaming bridges, and event weaving [pageindex/local_chat.py:1-15]()
- [MCP Bridge & Cloud Tooling](#5.3) — `mcp_bridge.py` JSON-RPC over HTTP, initialize handshake, session IDs, `tools/list` and `tools/call`, SSE parsing, retries, and hosted configurations [pageindex/agent_tools.py:37-38]()
- [Framework Integrations](#5.4) — `pageindex/integrations` adapters for OpenAI Agents SDK, Anthropic SDK, and Claude Agent SDK, alongside `as_openai_tools` and `as_anthropic_tools` helper builders [pageindex/local_chat.py:164-175]()
- [Citations & Grounding](#5.5) — Citation prompt formats, `<cite doc/page/block>` tag parsing, bounding box resolutions, and citation workflows [pageindex/agent_tools.py:1-21]()
- [Metadata Schemas & Folder Libraries](#5.6) — Cloud folders, typed metadata schemas, and agentic metadata retrieval searches [pageindex/agent_tools.py:1-21]()

---

## 5.1. Agent Tools Layer

The agent tools layer defines the core tool contract utilized by both local executions and the managed PageIndex cloud service [pageindex/agent_tools.py:1-21](). Implemented in `pageindex/agent_tools.py`, `TOOL_CONTRACT` mirrors the cloud MCP server's exposed tools to ensure complete feature parity across deployment modes [tests/data/cloud_mcp_contract.json:1-10]().

Registered tools include `browse_documents`, `get_document`, `get_document_structure`, `get_page_content`, and `remove_document` [pageindex/agent_tools.py:68-150](). These tools return standardized JSON response envelopes, handle character budgets, apply doc scoping, and translate errors robustly [pageindex/agent_tools.py:12-21]().

For details, see [Agent Tools Layer](#5.1).

**Sources:**
- [pageindex/agent_tools.py:1-68]()
- [tests/data/cloud_mcp_contract.json:1-10]()

---

## 5.2. Chat Engine & Protocol Lanes

The chat engine, anchored in `pageindex/local_chat.py`, manages document-QA agents and runs behind the `ChatStream` views [pageindex/local_chat.py:1-15](). It supports multiple protocol lanes including `run_chat_stream`, `run_chat_completions`, `run_responses`, and `run_messages` [pageindex/local_chat.py:1-3]().

This module handles managed instructions via `_managed_instructions`, validates system/developer prompt structures, and uses `_stream_sync` bridges to coordinate asynchronous agent generators with synchronous consumers [pageindex/local_chat.py:28-160]().

For details, see [Chat Engine & Protocol Lanes](#5.2).

**Sources:**
- [pageindex/local_chat.py:1-35]()
- [pageindex/agent_tools.py:16-38]()

---

## 5.3. MCP Bridge & Cloud Tooling

PageIndex incorporates a Model Context Protocol (MCP) bridge (`mcp_bridge.py`) that implements JSON-RPC over HTTP. It governs the initialization handshake, manages session IDs, handles `tools/list` and `tools/call` routing, parses Server-Sent Events (SSE), and configures hosted adapters such as `as_claude_mcp`.

For details, see [MCP Bridge & Cloud Tooling](#5.3).

**Sources:**
- [pageindex/agent_tools.py:37-38]()

---

## 5.4. Framework Integrations

To support diverse developer stacks, the `pageindex/integrations` package provides adapter layers for popular agent frameworks. These include integrations for the OpenAI Agents SDK, Anthropic SDK, and Claude Agent SDK, alongside helper builders like `as_openai_tools`, `as_anthropic_tools`, and associated configuration factories.

For details, see [Framework Integrations](#5.4).

**Sources:**
- [pageindex/local_chat.py:164-175]()

---

## 5.5. Citations & Grounding

Citation and grounding mechanisms in PageIndex ensure that responses are tied directly to physical source document locations. This includes citation prompt formatting, parsing of `<cite doc/page/block>` tags, bounding box resolution via `resolve_citations` and `get_block`, and the structured citation cookbook workflow.

For details, see [Citations & Grounding](#5.5).

**Sources:**
- [pageindex/agent_tools.py:1-21]()

---

## 5.6. Metadata Schemas & Folder Libraries

Cloud folders, typed metadata schemas, metadata filtering, grouping, and aggregation searches provide advanced administrative and retrieval features. These are demonstrated via agentic metadata workflows.

For details, see [Metadata Schemas & Folder Libraries](#5.6).

**Sources:**
- [pageindex/agent_tools.py:1-21]()

---

## System Interaction Flow

The following diagrams illustrate how user queries are translated from Natural Language Space into Code Entity Space across the chat, agent tools, and retrieval layers.

### Agent Tool and Chat Protocol Flow
Title: "Chat Protocol and Agent Tool Execution"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ["UserQuestion"]
        ["AgentInstructions"]
    end

    subgraph "Code_Entity_Space"
        [local_chat.py:run_chat_completions]
        [agent_tools.py:TOOL_CONTRACT]
        [agent_tools.py:browse_documents]
        [agent_tools.py:get_page_content]
    end

    ["UserQuestion"] --> [local_chat.py:run_chat_completions]
    ["AgentInstructions"] --> [local_chat.py:run_chat_completions]
    
    [local_chat.py:run_chat_completions] --> [agent_tools.py:TOOL_CONTRACT]
    [agent_tools.py:TOOL_CONTRACT] --> [agent_tools.py:browse_documents]
    [agent_tools.py:browse_documents] --> [agent_tools.py:get_page_content]
```
**Sources:**
- [pageindex/local_chat.py:28-86]()
- [pageindex/agent_tools.py:68-150]()

### Streaming and MCP Bridge Architecture
Title: "Streaming Bridge and MCP Routing Architecture"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["StreamRequest"]
    end

    subgraph "Code_Entity_Space"
        [local_chat.py:_stream_sync]
        [chat_stream.py:ChatStream]
        [mcp_bridge.py:json_rpc_handler]
    end

    ["StreamRequest"] --> [local_chat.py:_stream_sync]
    [local_chat.py:_stream_sync] --> [chat_stream.py:ChatStream]
    [chat_stream.py:ChatStream] --> [mcp_bridge.py:json_rpc_handler]
```
**Sources:**
- [pageindex/local_chat.py:96-160]()
- [pageindex/agent_tools.py:37-38]()

---

# Page: Agent Tools Layer

# Agent Tools Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/agent_tools.py](pageindex/agent_tools.py)
- [tests/data/cloud_mcp_contract.json](tests/data/cloud_mcp_contract.json)
- [tests/test_agent_tools.py](tests/test_agent_tools.py)

</details>



The Agent Tools Layer, implemented in `pageindex/agent_tools.py`, provides a standardized interface for LLM agents to interact with PageIndex documents [pageindex/agent_tools.py:1-21](). It defines a unified `TOOL_CONTRACT` that maintains strict parity between local in-process execution and the PageIndex Cloud MCP server [pageindex/agent_tools.py:3-10](). This layer abstracts document navigation and retrieval into core tools, ensuring agents can reason over structure and retrieve content efficiently without hitting context limits.

Sources: [pageindex/agent_tools.py:1-21](), [tests/test_agent_tools.py:1-12]()

---

## 1. The Tool Contract & Cloud-MCP Parity

The `TOOL_CONTRACT` dictionary defines the name, description, annotations, and JSON Schema for every tool available to an agent [pageindex/agent_tools.py:68-366](). It serves as the single source of truth for both the local client and the cloud API, ensuring agent prompts port seamlessly across environments [pageindex/agent_tools.py:3-10](). The contract is validated against a frozen snapshot (`tests/data/cloud_mcp_contract.json`) to prevent accidental drift between local execution surfaces and cloud MCP endpoints [tests/test_agent_tools.py:72-78]().

### Core Retrieval and Management Tools

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `browse_documents` | Primary document retrieval and folder exploration [pageindex/agent_tools.py:69-151]() | `folder_id`, `recursive`, `sort`, `query`, `offset`, `limit` |
| `get_document` | Check document processing status and high-level metadata [pageindex/agent_tools.py:152-212]() | `doc_name`, `folder_id`, `wait_for_completion` |
| `get_document_structure` | Extract hierarchical outlines and headers [pageindex/agent_tools.py:213-271]() | `doc_name`, `folder_id`, `part`, `wait_for_completion` |
| `get_page_content` | Fetch raw text or markdown for specific page ranges [pageindex/agent_tools.py:272-332]() | `doc_name`, `pages`, `folder_id`, `wait_for_completion` |
| `remove_document` | Delete a document from the library storage [pageindex/agent_tools.py:333-366]() | `doc_name`, `folder_id` |

Sources: [pageindex/agent_tools.py:68-366](), [tests/test_agent_tools.py:72-129]()

---

## 2. Response Envelopes, Page-Spec Expansion & Character Budgets

Tools never raise exceptions for standard runtime failures; instead, every outcome is returned as a consistent JSON envelope mirroring the cloud behavior [pageindex/agent_tools.py:12-20]().

*   **Success Envelope**: `{"success": true, ...}`
*   **Error Envelope**: `{"success": false, "error": {"message": "...", "code": "..."}}`

### Character Budgets and Limits
To protect downstream agent context windows, responses are bound by a character budget. `TOOL_RESPONSE_CHAR_LIMIT` is set to `100,000` characters, with active working budgets evaluated at `_CHAR_BUDGET = int(TOOL_RESPONSE_CHAR_LIMIT * 0.95)` [pageindex/agent_tools.py:39-42](). Requests exceeding pagination or page limits (such as `_MAX_REQUESTED_PAGES = 10_000`) trigger defensive truncation or structured error responses [pageindex/agent_tools.py:43]().

### Page-Spec Expansion
`get_page_content` accepts flexible page specifications (`pages`), allowing agents to request single pages, ranges (e.g., `"1-5"`), or comma-delimited lists, which are parsed and expanded into concrete physical index arrays prior to store retrieval [pageindex/agent_tools.py:272-332]().

Sources: [pageindex/agent_tools.py:12-47](), [pageindex/agent_tools.py:272-332]()

---

## 3. Technical Implementation & Data Flow

The `call_tool` function acts as the central execution dispatcher, validating parameters against the local schema before invoking underlying `PageIndexClient` methods [pageindex/agent_tools.py:633-686]().

### Natural Language Space to Code Entity Space

```mermaid
sequenceDiagram
    participant AgentLLM as "AgentLLM"
    participant call_tool as "call_tool()"
    participant PageIndexClient as "PageIndexClient"
    participant DocStore as "DocStore"

    Note over AgentLLM,DocStore: "Natural Language Space to Code Entity Space"
    
    AgentLLM->>call_tool: "call_tool('get_document_structure', {'doc_name': 'report.pdf'})"
    call_tool->>call_tool: "_local_schema validation"
    call_tool->>PageIndexClient: "PageIndexClient.get_document_structure('report.pdf')"
    PageIndexClient->>DocStore: "DocStore.load_document(doc_id)"
    DocStore-->>PageIndexClient: "Full Tree JSON"
    PageIndexClient->>PageIndexClient: "remove fields (text)"
    PageIndexClient-->>call_tool: "Summary Tree Payload"
    call_tool-->>AgentLLM: "JSON Envelope {'success': true, 'structure': [...]}"
```
Sources: [pageindex/agent_tools.py:633-686](), [pageindex/client.py:247-270](), [pageindex/local_store.py:68-85]()

### Doc Scoping, Ambiguity & Error Codes
When an agent queries using `doc_name`, the layer checks storage indices. If a document name is ambiguous (matching multiple files across folders) and `folder_id` is omitted, the tool returns a disambiguation error [pageindex/agent_tools.py:48-60](). If a document is missing entirely, `difflib` is invoked to compute close string matches (`_SIMILAR_NAMES_LIMIT = 3`) and suggest valid document names in the error payload [pageindex/agent_tools.py:25-26](), [pageindex/agent_tools.py:756-778]().

Sources: [pageindex/agent_tools.py:25-60](), [pageindex/agent_tools.py:756-778]()

---

## 4. Integration Adapters

PageIndex provides native adapters for major agent frameworks, translating the `TOOL_CONTRACT` into provider-specific schemas.

### Framework Integration Architecture

```mermaid
classDiagram
    class agent_tools {
        <<module>>
        +TOOL_CONTRACT
        +call_tool()
        +tool_names()
    }

    class openai_agents {
        <<module>>
        +build_openai_tools()
    }

    class anthropic_sdk {
        <<module>>
        +build_anthropic_tools()
    }

    class claude_agent_sdk {
        <<module>>
        +build_claude_mcp()
    }

    openai_agents ..> agent_tools : "wraps as FunctionTool"
    anthropic_sdk ..> agent_tools : "maps input_schema"
    claude_agent_sdk ..> agent_tools : "serves JSON-RPC"
```
Sources: [pageindex/integrations/openai_agents.py:21-80](), [pageindex/integrations/anthropic_sdk.py:18-59](), [pageindex/integrations/claude_agent_sdk.py:17-65]()

*   **OpenAI Agents SDK (`pageindex/integrations/openai_agents.py`)**: Wraps tools as `FunctionTool` objects, executing local calls within `asyncio.to_thread` to avoid blocking the event loop [pageindex/integrations/openai_agents.py:21-80]().
*   **Anthropic SDK (`pageindex/integrations/anthropic_sdk.py`)**: Directly maps `TOOL_CONTRACT` properties to Anthropic tool definitions using beta tool decorators [pageindex/integrations/anthropic_sdk.py:18-59]().
*   **Claude Agent SDK (`pageindex/integrations/claude_agent_sdk.py`)**: Configures MCP endpoints for cloud clients or hosts tools in-process via `create_sdk_mcp_server` for local execution [pageindex/integrations/claude_agent_sdk.py:17-65]().

Sources: [pageindex/integrations/openai_agents.py:21-80](), [pageindex/integrations/anthropic_sdk.py:18-59](), [pageindex/integrations/claude_agent_sdk.py:17-65]()

---

# Page: Chat Engine & Protocol Lanes

# Chat Engine & Protocol Lanes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/__init__.py](pageindex/__init__.py)
- [pageindex/chat_stream.py](pageindex/chat_stream.py)
- [pageindex/cloud_api.py](pageindex/cloud_api.py)
- [pageindex/local_chat.py](pageindex/local_chat.py)
- [tests/test_local_chat.py](tests/test_local_chat.py)

</details>



## Purpose and Scope

This document details the chat engine and protocol lanes implemented in `pageindex/local_chat.py` and `pageindex/chat_stream.py`. The chat engine provides document-QA agents over local or cloud storage using various agent frameworks and protocol lanes (`run_chat_stream`, `run_chat_completions`, `run_responses`, and `run_messages`). It covers managed instruction injection, prompt caching strategies, synchronous/asynchronous streaming bridges with event weaving, the `ChatStream` interface, and translation of backend errors into standardized API exceptions.

---

## Chat Architecture & Protocol Lanes

The chat subsystem exposes multiple protocol lanes to interface with different client SDKs and backend engines while maintaining uniform document-grounded interactions. The entry points handle message validation, instruction merging, and execution delegation.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserQuery["User Document Question"]
        SystemPrompt["System / Developer Instructions"]
    end

    subgraph CodeEntitySpace["Code Entity Space: Protocol Lanes"]
        direction TB
        RunChatCompletions["pageindex.local_chat.run_chat_completions()<br/>(OpenAI Chat Completions Surface)"]
        RunChatStream["pageindex.local_chat.run_chat_stream()<br/>(Streaming Bridge & Weaving)"]
        RunResponses["pageindex.local_chat.run_responses()<br/>(Structured Responses Surface)"]
        RunMessages["pageindex.local_chat.run_messages()<br/>(Anthropic Messages Surface)"]
    end

    subgraph ExecutionBackend["Code Entity Space: Execution"]
        ManagedInstructions["pageindex.local_chat._managed_instructions()<br/>(System Prompt + Base Instructions)"]
        StreamSync["pageindex.local_chat._stream_sync()<br/>(Background Thread Pump)"]
        ChatStreamClass["pageindex.chat_stream.ChatStream<br/>(Single Run, Dual View)"]
    end

    UserQuery --> RunChatCompletions
    UserQuery --> RunChatStream
    UserQuery --> RunResponses
    UserQuery --> RunMessages
    SystemPrompt --> ManagedInstructions
    RunChatCompletions --> ManagedInstructions
    RunChatStream --> StreamSync
    StreamSync --> ChatStreamClass

    subgraph OutputSpace["Output Space"]
        StreamedOutput["Synchronous / Asynchronous Token & Event Stream"]
    end

    ChatStreamClass --> StreamedOutput
```

**Sources:** [pageindex/local_chat.py:1-160](), [pageindex/chat_stream.py:1-69]()

---

## Managed Instructions & System Prompt Assembly

Chat execution prepends a mandatory system header and base agent instructions to guide the model's behavior, enforce concise output, suppress emojis, and hide internal tool names [pageindex/local_chat.py:30-34]().

### Instruction Construction

The `_managed_instructions` function combines the global `CHAT_HEADER`, base document-agent instructions from `agent_tools.py`, and any user-supplied system messages [pageindex/local_chat.py:38-44]().

```python
CHAT_HEADER = (
    "You are PageIndex by Vectify AI, a document-focused assistant. "
    "Be concise, never use emojis, and do not expose tool names."
)
```

Message lists are parsed and validated via `_split_chat_messages`, which separates system/developer instructions from user/assistant history [pageindex/local_chat.py:93-151](). Tool history round-trips are strictly routed through structured protocol lanes (`responses` or `messages`) to prevent schema violations on standard completion endpoints [pageindex/local_chat.py:93-151]().

**Sources:** [pageindex/local_chat.py:30-151]()

---

## Streaming Bridges and Event Weaving

To bridge asynchronous generator routines with synchronous Python iteration without blocking the event loop, `pageindex/local_chat.py` implements `_stream_sync` [pageindex/local_chat.py:162-164]() (along with downstream generator queue pumps).

### Threaded Queue Pump

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PromptInput["Streaming Prompt Request"]
    end

    subgraph AsyncContext["Code Entity Space: Async Producer Context"]
        AsyncGenerator["pageindex.local_chat.run_chat_stream()<br/>(Async Generator / Tool Execution)"]
        TaskWatchdog["asyncio Task Watchdog<br/>(Cancellation & Drain)"]
    end

    subgraph ThreadBridge["Code Entity Space: Synchronous Bridge"]
        QueuePump["queue.Queue.put()<br/>(Thread-Safe Buffer)"]
        ConsumerThread["threading.Thread<br/>(asyncio.run daemon pump)"]
    end

    subgraph ConsumerContext["Code Entity Space: Sync Consumer Context"]
        IteratorYield["pageindex.chat_stream.ChatStream<br/>(Synchronous Iterator)"]
    end

    PromptInput --> AsyncGenerator
    AsyncGenerator --> TaskWatchdog
    TaskWatchdog --> QueuePump
    ConsumerThread --> QueuePump
    QueuePump --> IteratorYield
```

The pump mechanism runs an asynchronous consumer loop inside a daemon thread. It uses a bounded `queue.Queue` to buffer items and a cancellation watchdog to ensure that breaking out of the synchronous iterator immediately cancels the underlying asyncio task and closes the generator [pageindex/local_chat.py:1-164](), [pageindex/chat_stream.py:60-121]().

**Sources:** [pageindex/local_chat.py:1-164](), [pageindex/chat_stream.py:60-121]()

---

## The `ChatStream` Interface

The `ChatStream` class in `pageindex/chat_stream.py` manages the lifecycle of a single streaming chat run, allowing consumers to iterate over text deltas or inspect typed process events [pageindex/chat_stream.py:60-121]().

### Dual-View Enforcement

A `ChatStream` instance enforces a strict single-view consumption model: a single run serves either text deltas or structured events, but not both concurrently [pageindex/chat_stream.py:73-79]().

```python
class ChatStream:
    def _claim(self, view: str) -> None:
        if self._view is not None and self._view != view:
            raise PageIndexAPIError(
                f"This chat stream is being consumed as {self._view}; one "
                "run serves one view — call chat() again for the other."
            )
        self._view = view
```

- **Text Iteration (`__next__`)**: Yields string chunks of the answer (including woven process text if enabled) [pageindex/chat_stream.py:80-90]().
- **Events Property (`.events`)**: Yields typed event dictionaries (`{"type": "thinking"|"answer"|"tool_call"|"tool_result", ...}`) [pageindex/chat_stream.py:92-111]().
- **Lifecycle Control (`close`)**: Terminates the stream and cancels underlying generator tasks [pageindex/chat_stream.py:113-121]().

**Sources:** [pageindex/chat_stream.py:60-121]()

---

## Error Translation and Validation

The chat subsystem normalizes backend exceptions, missing optional dependencies, and invalid message structures into `PageIndexAPIError` [pageindex/local_chat.py:26-26](), [pageindex/chat_stream.py:7-7]().

- **Dependency Checks**: Functions requiring optional SDKs catch import failures and raise informative installation instructions [pageindex/local_chat.py:62-68]().
- **Payload Validation**: Message roles and content types are validated before execution, rejecting malformed structures or unsupported tool-history round-trips on basic text endpoints [pageindex/local_chat.py:93-151]().

**Sources:** [pageindex/local_chat.py:26-151](), [pageindex/chat_stream.py:7-7]()

---

# Page: MCP Bridge & Cloud Tooling

# MCP Bridge & Cloud Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/agent_tools.py](pageindex/agent_tools.py)
- [pageindex/errors.py](pageindex/errors.py)
- [pageindex/integrations/openai_agents.py](pageindex/integrations/openai_agents.py)
- [pageindex/mcp_bridge.py](pageindex/mcp_bridge.py)
- [tests/data/cloud_mcp_contract.json](tests/data/cloud_mcp_contract.json)
- [tests/test_agent_tools.py](tests/test_agent_tools.py)

</details>



**Purpose:** This page details the implementation of `mcp_bridge.py` [pageindex/mcp_bridge.py:1-158](), which provides a synchronous JSON-RPC over HTTP client for the PageIndex cloud Model Context Protocol (MCP) server. It covers the initialization handshake, session identifier management, tool dispatch (`tools/list` and `tools/call`), prompt retrieval, Server-Sent Events (SSE) parsing, error translation, timeout policies, and hosted configurations like `as_claude_mcp` and framework tool builders [pageindex/integrations/openai_agents.py:1-97]().

**Scope:** The technical mechanisms of cloud connectivity, MCP protocol compliance, low-level HTTP transport behaviors, and client-side agent framework integrations.

---

## 1. Architecture of `McpBridge`

The `McpBridge` class [pageindex/mcp_bridge.py:63-158]() acts as a lightweight, synchronous MCP client designed for bursty agent tool calls [pageindex/mcp_bridge.py:56-60](). It encapsulates state necessary to interact with stateful or stateless remote MCP endpoints without exposing HTTP-level complexities to higher-level abstractions like `PageIndexCloudClient` or agent runtimes.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["AgentToolInvocation"]
        B["CloudMCPServer"]
    end

    subgraph "Code_Entity_Space"
        C["McpBridge._request"]
        D["McpBridge._post"]
        E["McpBridge._extract_result"]
        F["pageindex.mcp_bridge._parse_sse"]
    end

    A --> C
    C --> D
    D --> B
    B --> D
    D --> E
    E -->|TextEventStream| F
    F --> E
    E --> C
```
Sources: [pageindex/mcp_bridge.py:37-153]()

---

## 2. Initialization Handshake & Session Management

Before executing any tools or fetching prompts, `McpBridge` performs an `initialize` JSON-RPC handshake [pageindex/mcp_bridge.py:133-138](). This handshake establishes protocol compatibility using `_PROTOCOL_VERSION = "2025-06-18"` [pageindex/mcp_bridge.py:28] and captures server capabilities, instruction payloads, and session identifiers.

### Session Persistence and Expiration
- **Session Identification:** When a server issues an `Mcp-Session-Id` header, the bridge stores it in `self._session_id` [pageindex/mcp_bridge.py:68] and attaches it to subsequent requests [pageindex/mcp_bridge.py:86-87] via the `Mcp-Session-Id` header.
- **Stateful Recovery (HTTP 404):** If a request fails with an HTTP `404` status code—which signifies an expired session on stateful remote servers—the bridge automatically resets its state (`self._initialized = False`, `self._session_id = None`) under a thread lock (`threading.RLock()`), re-initializes, and retries the request exactly once (`_retry=True`) [pageindex/mcp_bridge.py:144-155]().
- **Bad Requests (HTTP 400):** HTTP `400` errors are treated as terminal client errors and are never replayed to prevent unintended repetition of side effects [pageindex/mcp_bridge.py:156-158]().

```mermaid
sequenceDiagram
    participant Client as "McpBridge._request"
    participant Session as "requests.Session"
    participant Server as "CloudMCPServer"

    Client->>Session: POST /mcp (jsonrpc: initialize)
    Session->>Server: HTTP POST
    Server-->>Session: 200 OK (Mcp-Session-Id, Capabilities)
    Session-->>Client: Initialize Result
    Note over Client,Server: Subsequent Tool Calls
    Client->>Session: POST /mcp (tools/call, Mcp-Session-Id)
    Session->>Server: HTTP POST
    Server-->>Session: 404 Not Found (Expired Session)
    Session-->>Client: HTTP 404
    Note over Client: Re-initialize and single retry
    Client->>Server: POST /mcp (initialize)
    Server-->>Client: New Session
    Client->>Server: POST /mcp (tools/call, Fresh-Session-Id)
    Server-->>Client: 200 OK (Tool Result)
```
Sources: [pageindex/mcp_bridge.py:70-158]()

---

## 3. Transport, Retries, and SSE Parsing

### HTTP Retry Policy
The underlying `requests.Session` is mounted with an `HTTPAdapter` configured via a strict retry policy (`_RETRY`) [pageindex/mcp_bridge.py:34-37]():
- **Total Retries:** Up to 3 attempts.
- **Read Timeout Safety:** `read=0` ensures that a read timeout—where the server might have already executed a side effect (such as an optimization pass)—is *never* automatically replayed [pageindex/mcp_bridge.py:30-34]().
- **Status Forcelist:** Retries are triggered on HTTP `429` (Rate Limit) and server errors (`500` through `599`) [pageindex/mcp_bridge.py:35]().
- **Timeouts:** Tool invocations allow extended durations via `_TIMEOUT = (10, 240)` to accommodate long-running tree operations [pageindex/mcp_bridge.py:29]().

### SSE Parsing (`_parse_sse`)
When server responses return with `Content-Type: text/event-stream`, the bridge decodes the body using UTF-8 (avoiding latin-1 mojibake) and extracts JSON-RPC payloads via `_parse_sse` [pageindex/mcp_bridge.py:40-53]():
1. Normalizes line endings (`\r\n` to `\n`) and splits raw text blocks by double newlines (`\n\n`) [pageindex/mcp_bridge.py:43-44]().
2. Filters lines starting with `data:` and strips prefixes [pageindex/mcp_bridge.py:45-46]().
3. Deserializes concatenated text chunks into JSON dictionaries [pageindex/mcp_bridge.py:49-50]().
4. Correlates responses strictly by matching `id == request_id` to prevent stale or misrouted message leakage [pageindex/mcp_bridge.py:116-118]().

Sources: [pageindex/mcp_bridge.py:25-130]()

---

## 4. Hosted Configurations & Framework Integrations

The bridge and agent tools interface cleanly with major agent frameworks through adapters such as `pageindex.integrations.openai_agents` [pageindex/integrations/openai_agents.py:1-97](), enabling seamless local-to-cloud transitions.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["OpenAIAgentModel"]
        B["ToolFailureHandler"]
    end

    subgraph "Code_Entity_Space"
        C["pageindex.integrations.openai_agents.build_openai_tools"]
        D["pageindex.integrations.openai_agents.build_mcp_server"]
        E["pageindex.agent_tools._tool_specs"]
        F["mcp.types.CallToolResult"]
    end

    A --> C
    C --> D
    D --> E
    E --> F
    F -->|ErrorOccurred| B
    B -->|RaiseOrFormat| A
```
Sources: [pageindex/integrations/openai_agents.py:23-97]()

- **Hosted vs Local Execution:** Cloud clients default to the live read tool set via the MCP bridge, or use a single `HostedMCPTool` when `hosted=True` [pageindex/integrations/openai_agents.py:78-93](). Local clients instantiate in-process tools backed directly by local storage [pageindex/integrations/openai_agents.py:95-97]().
- **Error Propagation:** Caught `PageIndexAPIError` exceptions are evaluated through `_pageindex_cause` [pageindex/errors.py:22-28](); critical errors bypass fallback text formatters to escape the run directly [pageindex/integrations/openai_agents.py:23-31]().

Sources: [pageindex/mcp_bridge.py:1-158](), [pageindex/integrations/openai_agents.py:1-97](), [pageindex/errors.py:1-28]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pageindex-claude-subscription.py](cookbook/pageindex-claude-subscription.py)
- [pageindex/integrations/__init__.py](pageindex/integrations/__init__.py)
- [pageindex/integrations/anthropic_sdk.py](pageindex/integrations/anthropic_sdk.py)
- [pageindex/integrations/claude_agent_sdk.py](pageindex/integrations/claude_agent_sdk.py)
- [tests/test_claude_code.py](tests/test_claude_code.py)

</details>



This page details the `pageindex/integrations` adapters, which provide seamless integration with popular LLM agent frameworks and SDKs, including the OpenAI Agents SDK, the Anthropic SDK, and the Claude Agent SDK. It also covers support for the `claude-code` subscription mode, helper builders (`as_openai_tools`, `as_anthropic_tools`, `as_claude_mcp`), and the underlying configuration architecture.

The core purpose of these adapters is to translate PageIndex's internal tool specifications and execution contracts into the native tool formats, asynchronous loops, and RPC protocols required by each target framework.

---

### 1. Integration Architecture & Lazy Loading

The `pageindex/integrations` package uses lazy imports so that importing the core `pageindex` library never forces dependencies on heavy third-party agent SDKs [pageindex/integrations/__init__.py:1-6](). The `openai-agents` package is a core dependency, whereas `anthropic` and `claude-agent-sdk` are optional extras [pageindex/integrations/__init__.py:4-5]().

#### Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ClaudeSubscriptionRunner"]
        B["AnthropicToolExecutor"]
        C["OpenAIAgentConnector"]
    end

    subgraph "CodeEntitySpace"
        D["pageindex.integrations.claude_agent_sdk.build_claude_mcp"]
        E["pageindex.integrations.anthropic_sdk.build_anthropic_tools"]
        F["pageindex.integrations.openai_agents.build_openai_tools"]
        G["pageindex.agent_tools._tool_specs"]
    end

    A -->|"Invokes"| D
    B -->|"Invokes"| E
    C -->|"Invokes"| F
    D -->|"Fetches contracts"| G
    E -->|"Fetches contracts"| G
    F -->|"Fetches contracts"| G

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [pageindex/integrations/__init__.py:1-6](), [pageindex/integrations/anthropic_sdk.py:27-29](), [pageindex/integrations/claude_agent_sdk.py:41-51]()

---

### 2. Anthropic SDK Adapter (`pageindex/integrations/anthropic_sdk.py`)

The `anthropic_sdk.py` module adapts PageIndex tool specifications into `anthropic.beta_tool` and `anthropic.beta_async_tool` declarations [pageindex/integrations/anthropic_sdk.py:27-84]().

#### Key Functions and Execution Flow
- **`build_anthropic_tools(client, include_management=False, asynchronous=False, doc_ids=None, failures=None)`**: Iterates over tool specs returned by `_tool_specs` and wraps each in a closure that converts execution outcomes into Anthropic-compatible tool results [pageindex/integrations/anthropic_sdk.py:27-84]().
- **Synchronous vs Asynchronous**: When `asynchronous=True`, `_afn` wraps the invocation using `asyncio.to_thread` to prevent blocking the event loop during vectorless retrieval or document store access [pageindex/integrations/anthropic_sdk.py:67-73]().
- **Error Handling**: If a `PageIndexAPIError` occurs, it is appended to the `failures` list (if supplied) for fast-failing between conversation turns, and wrapped in an Anthropic `ToolError` [pageindex/integrations/anthropic_sdk.py:53-65]().

Sources: [pageindex/integrations/anthropic_sdk.py:1-84]()

---

### 3. Claude Agent SDK & Subscription Mode (`pageindex/integrations/claude_agent_sdk.py`)

The `claude_agent_sdk.py` module exposes PageIndex tools via the Claude Agent SDK (`build_claude_mcp`) and handles the `claude-code/` subscription transport route [pageindex/integrations/claude_agent_sdk.py:1-154]().

#### Subscription Mode (`claude-code/*`)
When model strings are prefixed with `claude-code/` (e.g., `claude-code/haiku` or `claude-code/opus`), PageIndex routes indexing and chat operations through the local Claude Code CLI, allowing users to leverage their existing Claude subscription without supplying an API key [cookbook/pageindex-claude-subscription.py:1-30]().

#### Version Enforcement and Relay Architecture
- **`_sdk_release()`**: Inspects installed package metadata for `claude-agent-sdk`, ensuring version floors (`>= 0.2.166` for local tool servers, `>= 0.2.160` for cloud relays) are satisfied before executing [pageindex/integrations/claude_agent_sdk.py:101-119]().
- **`_cloud_relay`**: For authenticated cloud clients, sets up an MCP relay over streamable HTTP so that local Claude sessions securely access remote PageIndex indices without exposing credentials [pageindex/integrations/claude_agent_sdk.py:111-154]().

#### Diagram: Claude Agent SDK Data Flow & Subscription Routing
```mermaid
graph TD
    subgraph "ClientInvocation"
        A["PageIndexClient.chat()"] --> B["_sdk_release()"]
    end

    subgraph "ExecutionBranch"
        B -->| "api_key present" | C["_cloud_relay()"]
        B -->| "Local store" | D["tool_server()"]
    end

    subgraph "ClaudeCodeCLI"
        C --> E["McpBridge.relay()"]
        D --> F["create_sdk_mcp_server()"]
        E --> G["Claude Subscription Login"]
        F --> G
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [pageindex/integrations/claude_agent_sdk.py:41-154](), [tests/test_claude_code.py:101-112](), [cookbook/pageindex-claude-subscription.py:19-22]()

---

### 4. OpenAI Agents SDK Integration

The `openai_agents.py` module provides `build_openai_tools` to expose PageIndex capabilities to OpenAI agents.

- **Cloud Mode (`hosted=True`)**: Configures a `HostedMCPTool` pointing to `client.BASE_URL/mcp` with scoped authorization headers.
- **Local Mode (`hosted=False`)**: Builds an in-process MCP server instance via `build_mcp_server` and converts its tool definitions into `FunctionTool` objects using `MCPUtil.to_function_tool`.
- **Concurrency**: Tool invocations are executed via `asyncio.to_thread` to isolate blocking filesystem or network operations from the agent event loop.

Sources: [pageindex/integrations/openai_agents.py:1-97]()

---

### 5. MCP Bridge (`pageindex/mcp_bridge.py`)

The `McpBridge` class implements a lightweight JSON-RPC client over streamable HTTP to communicate with the PageIndex Cloud MCP server.

- **Endpoints**: Manages `tools/list`, `tools/call`, and initialization handshakes.
- **Session Recovery**: Automatically re-establishes session IDs when receiving `404` status codes due to expired server sessions.
- **Streaming**: Supports Server-Sent Events (SSE) parsing for streaming tool output and chat completions.

Sources: [pageindex/mcp_bridge.py:1-297]()

---

# Page: Citations & Grounding

# 5.5. Citations & Grounding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pageindex-citation.ipynb](cookbook/pageindex-citation.ipynb)
- [pageindex/client.py](pageindex/client.py)

</details>



This page details how PageIndex handles citations and grounding, focusing on the prompt formats used for citations, the parsing of `<cite>` tags, the `resolve_citations` and `get_block` methods for retrieving source bounding boxes, and the overall workflow for using citations to highlight source regions in documents.

## Citation Prompt Formats

PageIndex chat models are instructed to include citations in their responses when the `citations=True` parameter is passed to the `client.chat` method [cookbook/pageindex-citation.ipynb:129-130](). These citations link parts of the generated answer back to specific locations within the source documents.

There are two primary citation tag formats that PageIndex recognizes and generates:

1.  **Old Format**: `<doc=document_name;page=page_number;block=block_id>`
    This format is a legacy style that includes the document name, page number, and an optional block ID. An example is `<doc=NVIDIA-FY2026-10-K.pdf;page=37;block=p37_table_6>` [cookbook/pageindex-citation.ipynb:118]().

2.  **New `<cite>` Tag Format**: `<cite doc="document_name" page="page_number" block="block_id"/>`
    This is the current, more structured XML-like format. It uses attributes to specify the `doc`, `page`, and `block` information. An example is `<cite doc="NVIDIA-FY2026-10-K.pdf" page="37" block="p37_table_6"/>` [cookbook/pageindex-citation.ipynb:118](). The tag can also contain inner text, e.g., `<cite attr=val>inner text</cite>` [pageindex/client.py:56]().

These formats allow the system to precisely identify the source of information, down to a specific block on a page within a document.

Sources:
* [pageindex/client.py:54-58]()
* [cookbook/pageindex-citation.ipynb:118]()
* [cookbook/pageindex-citation.ipynb:129-130]()

## `<cite doc/page/block>` Tag Parsing

The parsing of citation tags is handled by the `_parse_citations` function within `pageindex/client.py` [pageindex/client.py:79-93](). This function is responsible for extracting citation details from a given text string, supporting both the old and new tag formats.

### Parsing Logic

1.  **Regular Expressions**:
    *   `_OLD_CITATION_RE`: Matches the legacy citation format [pageindex/client.py:54-55]().
    *   `_CITE_TAG_RE`: Matches the new `<cite>` tag format, including an optional inner content [pageindex/client.py:56]().
    *   `_CITE_ATTR_RE`: Used to extract attributes (like `doc`, `page`, `block`) from the `<cite>` tag [pageindex/client.py:57]().

2.  **`_citation_key` Function**:
    *   This helper function takes a regular expression match object and extracts the document name, page number, and block ID [pageindex/client.py:60-76]().
    *   It handles both formats by checking the `re` attribute of the match object [pageindex/client.py:63]().
    *   Page numbers are parsed as integers, and only positive page numbers are considered valid [pageindex/client.py:72-76]().
    *   Returns a tuple `(document, page, block_id)` or `None` if the document or page is invalid [pageindex/client.py:76]().

3.  **`_parse_citations` Function**:
    *   Iterates through all matches found by both `_OLD_CITATION_RE` and `_CITE_TAG_RE` in the input `text` [pageindex/client.py:85]().
    *   For each match, it calls `_citation_key` to get the structured citation data [pageindex/client.py:86]().
    *   It maintains a `seen` set to deduplicate citations, ensuring each unique `(document, page, block_id)` combination is processed only once [pageindex/client.py:84, 87-88]().
    *   For each unique citation, it creates a dictionary containing `document`, `page`, and optionally `block_id`, then appends it to the `found` list [pageindex/client.py:89-92]().

### Citation Parsing Flow

```mermaid
graph TD
    A["InputText"] --> B["_parse_citations(text: str)"]
    B --> C["_OLD_CITATION_RE.finditer(text)"]
    B --> D["_CITE_TAG_RE.finditer(text)"]
    C --> E["MatchListOld"]
    D --> F["MatchListNew"]
    E & F --> G["_citation_key(m: Match)"]
    G --> H["Extract doc, page, block_id"]
    H --> I["Validate page > 0"]
    I -- Valid --> J["Add to seen set"]
    J --> K["Build dict {document, page, block_id?}"]
    K --> L["Append to found list"]
    I -- Invalid --> M["Return None / Skip"]
    L --> N["Return found list"]
```
**Citation Parsing Flow**

Sources:
* [pageindex/client.py:54-93]()

## `resolve_citations` and `get_block` Bounding Boxes

The `PageIndexClient` provides the `get_citations` method (which internally uses `_parse_citations`) to parse citations from a response text and then `resolve_citations` to fetch the actual source blocks, including their bounding box information [cookbook/pageindex-citation.ipynb:146-149]().

### `client.get_citations(answer_text)`

This method takes the raw text response from the chat model, which may contain citation tags. It uses the `_parse_citations` function to extract the `document`, `page`, and `block_id` for each cited reference [pageindex/client.py:79-93](). The output is a list of dictionaries, each representing a citation with its basic identifiers.

### `client.resolve_citations(citations)`

After parsing the initial citation identifiers, `resolve_citations` is called to retrieve detailed information about each cited block. This includes the `doc_id` (PageIndex's internal document identifier) and, crucially, the `bbox` (bounding box) coordinates for block-level citations.

The `bbox` is a list of four floats `[x1, y1, x2, y2]` representing the top-left and bottom-right coordinates of the block on the page. These coordinates are normalized or relative to page dimensions and are essential for visually highlighting the cited region on the original document page.

If a citation is page-only (no `block_id`) or if the block cannot be resolved, it may not have a bounding box [cookbook/pageindex-citation.ipynb:149]().

### Data Flow for Bounding Boxes

1.  **Chat Response**: The `client.chat` method returns a response string containing citation tags [cookbook/pageindex-citation.ipynb:117-121]().
2.  **Parse Citations**: `client.get_citations` (or `_parse_citations` directly) extracts `document`, `page`, and `block_id` from the response [pageindex/client.py:79-93]().
3.  **Resolve Citations**: `client.resolve_citations` takes these parsed citations. For each `block_id`, it queries the underlying document store (either local or cloud) via methods like `get_block` to fetch the corresponding block's metadata. This metadata includes the `bbox` [cookbook/pageindex-citation.ipynb:146-149]().
4.  **Output**: The result is a list of enriched citation dictionaries, each containing `document`, `doc_id`, `page`, `block_id`, and `bbox` (if available) [cookbook/pageindex-citation.ipynb:159-163]().

```mermaid
graph TD
    A["ChatResponseText"] --> B["PageIndexClient.get_citations()"]
    B --> C["ParsedCitationsList"]
    C --> D["PageIndexClient.resolve_citations()"]
    D --> E["DocStore.get_block() / CloudAPI"]
    E --> F["Retrieve Block Bounding Box (bbox)"]
    F --> G["EnrichedCitationsList"]
    G --> H["Visualization and Highlighting"]
```
**Citation Resolution and Bounding Box Retrieval**

Sources:
* [pageindex/client.py:79-93]()
* [cookbook/pageindex-citation.ipynb:117-121]()
* [cookbook/pageindex-citation.ipynb:146-149]()
* [cookbook/pageindex-citation.ipynb:159-163]()

## Citation Cookbook Workflow

The `cookbook/pageindex-citation.ipynb` notebook demonstrates a complete workflow for using citations to highlight source regions in a document [cookbook/pageindex-citation.ipynb:23-28]().

### Workflow Steps

1.  **Setup**:
    *   Install the PageIndex SDK and other necessary libraries like `requests` and `Pillow` [cookbook/pageindex-citation.ipynb:53]().
    *   Configure the `PageIndexClient` with API keys and specify the chat model. The example uses a read-only demo key for PageIndex Cloud and an OpenAI API key for the chat model [cookbook/pageindex-citation.ipynb:74-85]().

2.  **Ask with Citations**:
    *   Submit a query to the `client.chat` method, ensuring `citations=True` is set [cookbook/pageindex-citation.ipynb:129-130](). This instructs the model to include citation tags in its response.
    *   The response is streamed, showing both the generated text and any tool calls made by the agent [cookbook/pageindex-citation.ipynb:130-138]().
    *   The output will contain citation tags like `<cite doc="..." page="..." block="..."/>` embedded in the answer [cookbook/pageindex-citation.ipynb:117-121]().

3.  **Get Citation Details**:
    *   Use `client.get_citations(answer_text)` to parse the raw answer text and extract the citation identifiers [cookbook/pageindex-citation.ipynb:146-149]().
    *   Then, `client.resolve_citations(parsed_citations)` is called to fetch the full details for each citation, including the `doc_id` and `bbox` coordinates for block-level citations [cookbook/pageindex-citation.ipynb:146-149]().

4.  **Highlight the Sources**:
    *   For each resolved citation that has a `bbox`, the workflow proceeds to visualize it.
    *   The `client.get_page_image` method is used to retrieve the image of the cited page [cookbook/pageindex-citation.ipynb:169-170]().
    *   The `draw_bounding_box_on_image` helper function (defined in the notebook) then draws a rectangle on the page image using the `bbox` coordinates [cookbook/pageindex-citation.ipynb:171-172]().
    *   The highlighted image is then displayed, allowing users to visually verify the source of the answer [cookbook/pageindex-citation.ipynb:173]().

### Cookbook Workflow Diagram

```mermaid
graph TD
    A["UserQuery"] --> B["PageIndexClient.chat(citations=True)"]
    B --> C["StreamedResponseWithTags"]
    C --> D["PageIndexClient.get_citations()"]
    D --> E["ParsedCitationsList"]
    E --> F["PageIndexClient.resolve_citations()"]
    F --> G["ResolvedCitationsWithBBox"]
    G --> H["PageIndexClient.get_page_image()"]
    H --> I["draw_bounding_box_on_image()"]
    I --> J["RenderedHighlightedImage"]
```
**Citation Cookbook Workflow**

Sources:
* [cookbook/pageindex-citation.ipynb:23-37]()
* [cookbook/pageindex-citation.ipynb:53-56]()
* [cookbook/pageindex-citation.ipynb:74-87]()
* [cookbook/pageindex-citation.ipynb:117-122]()
* [cookbook/pageindex-citation.ipynb:129-140]()
* [cookbook/pageindex-citation.ipynb:146-150]()

---

# Page: Metadata Schemas & Folder Libraries

# Metadata Schemas & Folder Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pageindex-metadata.ipynb](cookbook/pageindex-metadata.ipynb)
- [examples/documents/amd-20250628.pdf](examples/documents/amd-20250628.pdf)
- [examples/documents/nvda-20240728.pdf](examples/documents/nvda-20240728.pdf)
- [pageindex/__init__.py](pageindex/__init__.py)
- [pageindex/chat_stream.py](pageindex/chat_stream.py)
- [pageindex/cloud_api.py](pageindex/cloud_api.py)

</details>



## Purpose and Scope
This page details the implementation and usage of Cloud Folders, Typed Metadata Schemas, and Metadata-Driven Retrieval within the PageIndex Cloud service. While individual document tree indices provide deep reasoning-based RAG over document contents, real-world document libraries (such as SEC filing archives or corporate repositories) require library-level organization, explicit metadata typing, and cross-document filtering. This architecture is exposed via the `CloudAPI` client and demonstrated in `cookbook/pageindex-metadata.ipynb`.

Sources: `pageindex/cloud_api.py:1-181`, `cookbook/pageindex-metadata.ipynb:1-166`

---

## Cloud Folder Architecture & Operations
PageIndex Cloud organizes documents into hierarchical folders (workspaces). Folders serve as organizational units and scope metadata schema declarations. 

When working with the SDK, folder names are validated and sanitized [pageindex/cloud_api.py:11()], and requests are routed through `CloudAPI` HTTP methods backed by `cloud_session` retry handlers [pageindex/cloud_api.py:27()].

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User Requests Folder Creation"]
        NL2["User Declares Metadata Fields"]
        NL3["User Uploads Document with Metadata"]
    end

    subgraph "Code Entity Space"
        CA1["PageIndexClient.create_folder()"] --> CA2["CloudAPI._http.post('/folder/')"]
        CA3["PageIndexClient.create_metadata_schema()"] --> CA4["CloudAPI._http.post('/folder/{id}/schema/')"]
        CA5["CloudAPI.submit_document()"] --> CA6["CloudAPI._http.post('/doc/')"]
    end

    NL1 --> CA1
    NL2 --> CA3
    NL3 --> CA5

    style CA1 fill:none,stroke:#000,stroke-width:2px
    style CA3 fill:none,stroke:#000,stroke-width:2px
    style CA5 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for cloud folder and metadata operations.*

Sources: `pageindex/cloud_api.py:20-104`, `cookbook/pageindex-metadata.ipynb:130-146`

---

## Typed Metadata Schemas
Metadata carries extrinsic attributes that raw files do not declare about themselves (e.g., distinguishing an SEC Form 10-K from a 10-Q, or mapping fiscal calendars that differ from calendar years). 

Folders accept user-defined metadata schemas consisting of typed fields:
- `string`: Categorical tags (e.g., company ticker, form type).
- `number`: Numeric values (e.g., fiscal year, fiscal quarter).
- `boolean`: Flags (e.g., audited status).

Each field includes a natural language description that guides the agent during retrieval and filtering workflows [cookbook/pageindex-metadata.ipynb:101]. Schema definitions are associated directly with a `folder_id`. If schema modifications are required, the existing schema must be removed via `delete_metadata_schema()` before declaring a new configuration [cookbook/pageindex-metadata.ipynb:101].

Sources: `cookbook/pageindex-metadata.ipynb:100-146`

---

## Document Ingestion with Metadata
When submitting a document to PageIndex Cloud, metadata dictionaries can be attached alongside the file payload. The `CloudAPI.submit_document` method serializes these dictionaries into JSON strings before transmitting them to the `/doc/` endpoint [pageindex/cloud_api.py:89-98].

```python
# Conceptual flow inside CloudAPI.submit_document
data = {'if_retrieval': True}
if metadata is not None:
    data['metadata'] = json.dumps(metadata)
if folder_id is not None:
    data['folder_id'] = folder_id
```

The server stores these tags alongside the document tree, making them accessible during subsequent metadata-filtered searches, OCR retrievals, and agentic queries [pageindex/cloud_api.py:67-68].

Sources: `pageindex/cloud_api.py:49-104`

---

## Agentic Metadata Retrieval & Search Operations
The metadata retrieval workflow allows chat agents and programmatic queries to filter, group, and aggregate large document libraries (e.g., filtering across hundreds of SEC filings) using the typed schema definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q1["Query: 'How many 10-Q filings did NVIDIA report in FY2025?'"]
    end

    subgraph "Code Entity Space"
        A1["Agent Tool Execution"] --> A2["Metadata Schema Resolution"]
        A2 --> A3["metadata_filter Evaluation"]
        A3 --> A4["Aggregation & Counting Across Library"]
    end

    Q1 --> A1

    style A1 fill:none,stroke:#000,stroke-width:2px
    style A3 fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Execution path for metadata-driven queries and agentic filtering.*

### Cookbook Workflow (`cookbook/pageindex-metadata.ipynb`)
The metadata cookbook demonstrates a two-part workflow:
1. **Part 1 (Add Metadata on Upload)**: Initializes a `PageIndexClient` with `index="cloud"`, creates a folder named `"Metadata Demo Filings"`, declares schema fields (`company`, `form_type`, `fiscal_year`, `fiscal_quarter`), and uploads filings with explicit tag mappings [cookbook/pageindex-metadata.ipynb:80-166].
2. **Part 2 (Search a Large Library by Metadata)**: Interacts with a pre-indexed corpus of 120+ filings using a read-only demo key, allowing the chat agent to execute metadata filters and compute aggregate statistics across files [cookbook/pageindex-metadata.ipynb:32].

Sources: `cookbook/pageindex-metadata.ipynb:1-166`

---

# Page: Usage & Examples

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pageindex/config.yaml](pageindex/config.yaml)
- [run_pageindex.py](run_pageindex.py)

</details>



`run_pageindex.py` is the primary command-line entry point for processing documents locally within the PageIndex framework. It accepts either a PDF or a Markdown file, coordinates configuration merging, executes the appropriate indexing pipeline (Flash, Standard, or Markdown), and serializes the resulting hierarchical JSON tree structure to disk.

This reference details argument definitions, flash versus standard execution rules, configuration precedence, output paths, and annotated usage examples.

---

## Invocation

The CLI script is invoked directly via Python:

```bash
python3 run_pageindex.py (--pdf_path PATH | --md_path PATH) [OPTIONS]
```

Execution requires exactly one of `--pdf_path` or `--md_path` to be supplied; omitting both or providing both concurrently triggers a `ValueError` [run_pageindex.py:68-72]().

Sources: [run_pageindex.py:68-72]()

---

## Argument Reference

### Input Selection & Execution Mode

| Argument | Type | Default | Description |
|---|---|---|---|
| `--pdf_path` | `str` | `None` | Path to the target PDF file [run_pageindex.py:13]() |
| `--md_path` | `str` | `None` | Path to the target Markdown file [run_pageindex.py:14]() |
| `--mode` | `str` (`flash`, `standard`) | `flash` | Processing engine mode for PDFs [run_pageindex.py:15-16]() |
| `--flash` | `store_true` | `False` | Legacy boolean flag enforcing Flash mode [run_pageindex.py:17-18]() |

Sources: [run_pageindex.py:13-18]()

### PDF-Specific Flags (Flash & Standard)

| Argument | Type | Default | Description |
|---|---|---|---|
| `--embedded-toc` | boolean action | `None` (on in flash) | Leverage PDF bookmarks if verified as trustworthy [run_pageindex.py:19-20]() |
| `--summary` | boolean action | `None` (on in flash) | Generate LLM-written node summaries [run_pageindex.py:21-22]() |
| `--optimize` | `str` (`full`, `merge`, `off`) | `None` (full in flash) | Tree optimization level for search cost reduction [run_pageindex.py:23-26]() |

Sources: [run_pageindex.py:19-26]()

### Model & Summary Tuning Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--index-model` | `str` | `None` | Model used for document structure indexing [run_pageindex.py:28-29]() |
| `--model` | `str` | `None` | Legacy alias for `--index-model` [run_pageindex.py:30-31]() |
| `--summary-model` | `str` | `None` | Model used for node summaries [run_pageindex.py:32-33]() |
| `--summary-max-words` | `int` | `None` | Word cap for node summaries; short leaf nodes retain original text [run_pageindex.py:34-35]() |
| `--summary-concurrency` | `int` | `None` | Maximum parallel model calls per processing lane [run_pageindex.py:36-37]() |
| `--summary-reasoning-effort` | `str` | `None` | Reasoning effort parameter sent with summary requests [run_pageindex.py:38-40]() |

Sources: [run_pageindex.py:28-40]()

### Standard PDF Processing Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--toc-check-pages` | `int` | `None` | Number of initial pages scanned for a table of contents [run_pageindex.py:41-42]() |
| `--max-pages-per-node` | `int` | `None` | Page count ceiling triggering recursive node splitting [run_pageindex.py:43-44]() |
| `--max-tokens-per-node` | `int` | `None` | Token count ceiling triggering recursive node splitting [run_pageindex.py:45-46]() |

Sources: [run_pageindex.py:41-46]()

### Node Metadata Inclusions

| Argument | Type | Default | Description |
|---|---|---|---|
| `--if-add-node-id` | `str` | `None` | Inject unique node identifiers (`yes`/`no`) [run_pageindex.py:48-49]() |
| `--if-add-node-summary` | `str` | `None` | Inject generated node summaries (`yes`/`no`) [run_pageindex.py:50-51]() |
| `--if-add-doc-description` | `str` | `None` | Inject a high-level document description (`yes`/`no`) [run_pageindex.py:52-53]() |
| `--if-add-node-text` | `str` | `None` | Inject raw text payload into tree nodes (`yes`/`no`) [run_pageindex.py:54-55]() |

Sources: [run_pageindex.py:48-55]()

### Markdown-Specific Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--if-thinning` | `str` | `no` | Enable tree thinning to merge small headings [run_pageindex.py:57-59]() |
| `--thinning-threshold` | `int` | `5000` | Minimum token count threshold for thinning [run_pageindex.py:60-61]() |
| `--summary-token-threshold` | `int` | `200` | Token threshold required to trigger summary generation [run_pageindex.py:62-63]() |

Sources: [run_pageindex.py:57-63]()

---

## Configuration Assembly

The CLI resolves runtime parameters through a tiered merging strategy implemented via `ConfigLoader`. Command-line arguments override values specified in `pageindex/config.yaml`, which in turn supersede internal hardcoded defaults.

```mermaid
graph TD
    subgraph "CLI_Input_Space"
        CLI["run_pageindex.py"]
        ARGS["argparse.Namespace"]
    end

    subgraph "Configuration_Layer"
        YAML["pageindex/config.yaml"]
        CL["ConfigLoader().load()"]
    end

    subgraph "Pipeline_Execution"
        FLASH["page_index_flash()"]
        STANDARD["page_index_main()"]
        MD["md_to_tree()"]
    end

    CLI --> ARGS
    ARGS -->|"Override Dictionaries"| CL
    YAML --> CL
    CL -->|"Flash Mode"| FLASH
    CL -->|"Standard Mode"| STANDARD
    CL -->|"Markdown Path"| MD

    FLASH --> RESULT["JSON Tree Structure Output"]
    STANDARD --> RESULT
    MD --> RESULT
```
Sources: [run_pageindex.py:104-108](), [pageindex/config.yaml:1-15](), [pageindex/utils.py:101-118]()

### Logic and Function Mapping

The following diagram associates CLI control flags with their corresponding internal execution modules and functions.

```mermaid
flowchart LR
    subgraph "CLI_Flags"
        FLAG_MODE["--mode flash"]
        FLAG_OPT["--optimize"]
        FLAG_TOC["--toc-check-pages"]
        FLAG_THIN["--if-thinning"]
        FLAG_MODEL["--index-model / --summary-model"]
    end

    subgraph "Code_Entities"
        FLASH_FN["page_index_flash()"]
        STD_FN["page_index_main()"]
        MD_FN["md_to_tree()"]
        TREE_OPT["tree_optimize.py"]
        CONFIG_LOADER["ConfigLoader"]
    end

    FLAG_MODE -->|"Selects"| FLASH_FN
    FLAG_OPT -->|"Configures"| FLASH_FN
    FLASH_FN -.->|"Invokes"| TREE_OPT

    FLAG_TOC -->|"Configures"| STD_FN
    FLAG_THIN -->|"Configures"| MD_FN

    FLAG_MODEL -->|"Overrides Config"| CONFIG_LOADER
    CONFIG_LOADER -->|"Passes Models"| FLASH_FN
    CONFIG_LOADER -->|"Passes Models"| STD_FN
```
Sources: [run_pageindex.py:15-40](), [run_pageindex.py:102-112](), [pageindex/utils.py:101-118]()

---

## Output Generation

Upon successful completion, the indexing pipelines write their structured output to a local `./results/` directory:
1. **Directory Verification**: The runtime ensures existence of the destination directory via `os.makedirs` [run_pageindex.py:116]().
2. **File Naming**: The output file is designated using the source document stem suffixed with `_structure.json` [run_pageindex.py:115]().
3. **Serialization**: The computed tree is dumped to disk as formatted JSON, and execution statistics (such as token counts and optimization metrics) are printed to standard output.

Sources: [run_pageindex.py:111-120]()

---

## Annotated Examples

### Flash PDF Processing (Default)
Executes heuristic layout parsing and fast tree assembly:
```bash
python3 run_pageindex.py --pdf_path ./examples/documents/report.pdf --mode flash
```
Sources: [run_pageindex.py:15-16](), [run_pageindex.py:101-112]()

### Standard PDF Processing
Enables LLM-assisted structure extraction and table-of-contents page scanning:
```bash
python3 run_pageindex.py --pdf_path ./examples/documents/complex.pdf --mode standard --toc-check-pages 15
```
Sources: [run_pageindex.py:15-16](), [run_pageindex.py:41-42]()

### Markdown Thinning
Processes a Markdown document and applies structural thinning on large node blocks:
```bash
python3 run_pageindex.py --md_path ./docs/manual.md --if-thinning yes --thinning-threshold 4000
```
Sources: [run_pageindex.py:14](), [run_pageindex.py:57-61]()

---

## Input Validation Rules

The CLI enforces strict validation constraints before initiating processing:
- **Exclusivity Check**: Exactly one of `--pdf_path` or `--md_path` must be provided [run_pageindex.py:68-72]().
- **Flash-Only Constraints**: Flags such as `--optimize`, `--embedded-toc`, and `--summary` are restricted to Flash mode and will raise a `ValueError` if supplied alongside Markdown or Standard PDF paths [run_pageindex.py:73-80]().
- **Standard-Only Constraints**: Standard indexing arguments like `--toc-check-pages` and `--max-pages-per-node` are rejected when running in Flash mode [run_pageindex.py:83-92]().

Sources: [run_pageindex.py:68-93]()

---

# Page: Cookbook Notebooks

# Cookbook Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pageindex-citation.ipynb](cookbook/pageindex-citation.ipynb)
- [cookbook/pageindex-flash-demo.ipynb](cookbook/pageindex-flash-demo.ipynb)
- [cookbook/pageindex-indexing-cost-demo.ipynb](cookbook/pageindex-indexing-cost-demo.ipynb)
- [cookbook/pageindex-multimodal.ipynb](cookbook/pageindex-multimodal.ipynb)
- [cookbook/pageindex-query-pricing-demo.ipynb](cookbook/pageindex-query-pricing-demo.ipynb)
- [cookbook/pageindex-vision-rag.ipynb](cookbook/pageindex-vision-rag.ipynb)

</details>



## Purpose and Scope

This page walks through the example notebooks and scripts located in the `cookbook/` directory of the PageIndex repository. These artifacts demonstrate core SDK usage patterns, vectorless RAG indexing, cost measurement, vision-based processing, multimodal retrieval, citation highlighting, metadata filtering, and agent integrations.

Sources: `[cookbook/pageindex-flash-data.ipynb:24-33](), [cookbook/pageindex-citation.ipynb:24-36]()`

---

## 1. PageIndex Flash Demo (`cookbook/pageindex-flash-demo.ipynb`)

The Flash Demo notebook illustrates how to use the PageIndex local SDK to construct a vectorless RAG tree index for long documents using the Flash indexing engine (`pageindex.flash`) [cookbook/pageindex-flash-demo.ipynb:24-29]().

### Implementation & Data Flow
1. **Document Download**: Fetches a sample PDF (`kimi_report.pdf`) from an external source via `requests` [cookbook/pageindex-flash-demo.ipynb:64-78]().
2. **Client Initialization**: Configures a local `PageIndexClient` specifying indexing and chat models (`index="gpt-5.6-luna"`, `chat="gpt-5.6-sol"`) [cookbook/pageindex-flash-demo.ipynb:121-124]().
3. **Indexing**: Calls `client.submit_document("kimi_report.pdf")` to generate the local JSON tree index [cookbook/pageindex-flash-demo.ipynb:156-156]().
4. **Chat & Retrieval**: Invokes `client.chat()` to answer natural language queries, triggering automatic tool execution such as `get_document_structure` and `get_page_content` [cookbook/pageindex-flash-demo.ipynb:171-221]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant Notebook as "pageindex-flash-demo.ipynb"
    participant PIClient as "PageIndexClient"
    participant LocalStore as "local_store.py"
    participant LLM as "litellm (GPT-5.6)"

    User->>Notebook: "Run cells"
    Notebook->>PIClient: "PageIndexClient(index='gpt-5.6-luna', chat='gpt-5.6-sol')"
    Notebook->>PIClient: "submit_document('kimi_report.pdf')"
    PIClient->>LocalStore: "Parse PDF & build tree"
    LocalStore-->>PIClient: "Return doc_id"
    PIClient-->>Notebook: "doc_id"
    User->>Notebook: "Ask query about benchmarks"
    Notebook->>PIClient: "client.chat(messages, doc_id=doc_id)"
    PIClient->>LLM: "Execute chat completion with tool definitions"
    LLM-->>PIClient: "Tool call: get_document_structure()"
    PIClient->>LocalStore: "Fetch node summaries & structure"
    LocalStore-->>PIClient: "JSON structure"
    PIClient->>LLM: "Tool call: get_page_content(pages='25-31')"
    LLM-->>PIClient: "Page text content"
    LLM-->>PIClient: "Final answer string"
    PIClient-->>Notebook: "Streamed tokens"
    Notebook->>User: "Render answer"
```
Sources: `[cookbook/pageindex-flash-demo.ipynb:24-319]()`

---

## 2. PageIndex Query Pricing Demo (`cookbook/pageindex-query-pricing-demo.ipynb`)

This notebook demonstrates how to inspect token usage and estimate query costs when interacting with managed document collections on PageIndex Cloud [cookbook/pageindex-query-pricing-demo.ipynb:24-41]().

### Key Operations & APIs
* **Cloud Client Setup**: Instantiates `PageIndexClient(index="cloud", chat=MODEL)` using a read-only demo API key [cookbook/pageindex-query-pricing-demo.ipynb:82-90]().
* **Collection Navigation**: Lists folders via `client.list_folders()` to inspect organization structures before querying [cookbook/pageindex-query-pricing-demo.ipynb:104-166]().
* **Cost Calculation**: Streams chat responses with `citations=True` and reads token metrics (`prompt_tokens`, `completion_tokens`) from the response object to compute USD expenditure based on model rate cards [cookbook/pageindex-query-pricing-demo.ipynb:179-378]().

Sources: `[cookbook/pageindex-query-pricing-demo.ipynb:24-379]()`

---

## 3. PageIndex Indexing Cost Demo (`cookbook/pageindex-indexing-cost-demo.ipynb`)

This notebook benchmarks indexing token overhead and financial cost between PageIndex tree indexing (`gpt-6-luna`) and traditional vector embeddings chunking (`Gemini Embedding 2`) [cookbook/pageindex-indexing-cost-demo.ipynb:23-40]().

### Implementation Details
* **Cost Interception**: Wraps LiteLLM completion functions (`litellm.completion` and `litellm.acompletion`) to accumulate input and output token counts across all indexing API calls [cookbook/pageindex-indexing-cost-demo.ipynb:120-139]().
* **Comparison**: Submits an earnings report PDF (`q1-fy25-earnings.pdf`) via `client.submit_document()`, computes total PageIndex costs against standard chunking and embedding pipelines [cookbook/pageindex-indexing-cost-demo.ipynb:87-206]().

Sources: `[cookbook/pageindex-indexing-cost-demo.ipynb:23-331]()`

---

## 4. PageIndex Vision RAG (`cookbook/pageindex-vision-rag.ipynb`)

Demonstrates a vision-based, vectorless RAG pipeline for long documents that relies entirely on visual context from PDF page images, bypassing traditional OCR [cookbook/pageindex-vision-rag.ipynb:37-56]().

### Core Flow & Functions
* **Document Tree Retrieval**: Uploads a PDF and fetches its hierarchical structure using `client.get_tree()` [cookbook/pageindex-vision-rag.ipynb:200-220]().
* **VLM Tree Reasoning**: Passes the tree structure (without full text) to a Vision-Language Model (`gpt-4.1`) to identify relevant `node_id` entries [cookbook/pageindex-vision-rag.ipynb:240-270]().
* **Visual Context Extraction**: Calls `client.get_page_image()` to retrieve base64-encoded renderings of targeted pages, feeding them directly to the VLM for visual QA [cookbook/pageindex-vision-rag.ipynb:300-320]().

Sources: `[cookbook/pageindex-vision-rag.ipynb:37-661]()`

---

## 5. PageIndex Multimodal Retrieval & Understanding (`cookbook/pageindex-multimodal.ipynb`)

Shows how PageIndex Cloud and a vision-capable chat model collaborate to retrieve and interpret embedded charts, diagrams, and figures from documents [cookbook/pageindex-multimodal.ipynb:24-38]().

### APIs Used
* `client.chat(messages, doc_id=..., stream=True, citations=True)` [cookbook/pageindex-multimodal.ipynb:137-147]()
* `client.get_document_image()` for programmatic retrieval of images referenced in document blocks [cookbook/pageindex-multimodal.ipynb:153-209]()

Sources: `[cookbook/pageindex-multimodal.ipynb:24-338]()`

---

## 6. PageIndex Citations & Source Highlighting (`cookbook/pageindex-citation.ipynb`)

This notebook demonstrates how to resolve PageIndex Cloud's block-level citations and render visual bounding boxes over original document pages [cookbook/pageindex-citation.ipynb:24-36]().

### Implementation & Data Flow
1. **Streaming Citations**: Queries the cloud index with `citations=True`, generating responses tagged with `<cite doc="..." page="..." block="..."/>` [cookbook/pageindex-citation.ipynb:92-139]().
2. **Parsing Citations**: Uses `client.get_citations(answer_text)` to extract structured reference objects containing `doc_id`, `page`, `block_id`, and `bbox` coordinates [cookbook/pageindex-citation.ipynb:145-163]().
3. **Image Highlighting**: Fetches page images via `client.get_page_image()` and applies `pageindex.imaging.highlight_bbox_on_image()` to draw coordinate rectangles around cited text and tables [cookbook/pageindex-citation.ipynb:169-386]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant Notebook as "pageindex-citation.ipynb"
    participant PIClient as "PageIndexClient"
    participant Imaging as "pageindex.imaging"

    User->>Notebook: "Ask question about revenue"
    Notebook->>PIClient: "client.chat(messages, citations=True)"
    PIClient-->>Notebook: "Streamed answer with <cite> tags"
    Notebook->>PIClient: "client.get_citations(answer_text)"
    PIClient-->>Notebook: "Parsed list of dicts (doc_id, page, block_id, bbox)"
    loop For each citation with bounding box
        Notebook->>PIClient: "client.get_page_image(doc_id, page)"
        PIClient-->>Notebook: "Raw page image bytes"
        Notebook->>Imaging: "highlight_bbox_on_image(image, bbox)"
        Imaging-->>Notebook: "Annotated PIL Image"
    end
    Notebook->>User: "Display highlighted visual evidence"
```
Sources: `[cookbook/pageindex-citation.ipynb:24-386]()`

---

## 7. Metadata Filtering & Claude Subscription Scripts

The cookbook and repository scripts also provide examples of:
* **Metadata & Folder Libraries**: Executing filtered searches, groupings, and aggregations across cloud folder hierarchies using typed metadata schemas.
* **Claude Agent Integration**: Integration scripts (`as_claude_mcp`, `as_anthropic_tools`, and Claude-code subscription workflows) that connect PageIndex agent tools (`TOOL_CONTRACT`) directly into Anthropic's MCP (Model Context Protocol) runtimes.

Sources: `[cookbook/pageindex-query-pricing-demo.ipynb:104-166]()`, `[README.md]()`

---

# Page: Benchmarks: PageIndex vs Vector RAG

# Benchmarks: PageIndex vs Vector RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/index-cost-dark.png](assets/index-cost-dark.png)
- [assets/index-cost-light.png](assets/index-cost-light.png)
- [assets/index-time-dark.png](assets/index-time-dark.png)
- [assets/index-time-light.png](assets/index-time-light.png)
- [assets/results-dark.png](assets/results-dark.png)
- [assets/results-light.png](assets/results-light.png)
- [cookbook/pageindex-vs-vector-10k/accuracy-by-embedding.png](cookbook/pageindex-vs-vector-10k/accuracy-by-embedding.png)
- [cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl](cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl)
- [cookbook/pageindex-vs-vector-10k/nvidia-10k-questions.json](cookbook/pageindex-vs-vector-10k/nvidia-10k-questions.json)
- [cookbook/pageindex-vs-vector-10k/pageindex-vs-embeddings-10k.ipynb](cookbook/pageindex-vs-vector-10k/pageindex-vs-embeddings-10k.ipynb)
- [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb](cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb)
- [cookbook/pageindex-vs-vector-10k/query-cost-and-accuracy.png](cookbook/pageindex-vs-vector-10k/query-cost-and-accuracy.png)

</details>



This page details the empirical evaluation study located in `cookbook/pageindex-vs-vector-10k/` [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:1-53](). It provides a rigorous performance, accuracy, and economic comparison between PageIndex (vectorless, reasoning-based RAG over hierarchical document trees) and traditional vector search RAG systems utilizing multiple chunking parameters and industry-standard embedding models over a challenging corporate corpus.

---

## 1. The NVIDIA 10-K Benchmark Corpus & Question Set

The benchmark suite evaluates retrieval and reasoning robustness using NVIDIA's Form 10-K annual reports spanning five consecutive fiscal years (FY 2022 through FY 2026). This multi-year corporate filing dataset represents a severe stress test for retrieval architectures due to structural repetition (identical regulatory templates across years) combined with shifting numeric values, subtle accounting restatements, and deep cross-document comparative dependencies.

The evaluation questions are defined in `cookbook/pageindex-vs-vector-10k/nvidia-10k-questions.json` [cookbook/pageindex-vs-vector-10k/nvidia-10k-questions.json:1-113](). The dataset consists of 63 complex questions categorized into several analytical types:
* **Compare two fiscal years**: Requiring synthesis across disparate annual reports.
* **One fact from a named year**: Point extraction from a specific filing.
* **Several facts from one named filing**: Multi-clause fact retrieval within a single document tree.

```json
{
  "id": "md_1",
  "type": "Compare two fiscal years",
  "filings": ["NVIDIA_2022_10K", "NVIDIA_2025_10K"],
  "question": "Which independent subcontractors did NVIDIA's 10-K for fiscal year 2022 say handled...",
  "key_points": [
    "The FY2022 10-K names Amkor Technology, King Yuan Electronics, Omni Logistics...",
    "The FY2025 10-K names Hon Hai Precision Industry, Wistron and Fabrinet..."
  ]
}
```[cookbook/pageindex-vs-vector-10k/nvidia-10k-questions.json:1-15]()

Sources: `cookbook/pageindex-vs-vector-10k/nvidia-10k-questions.json`, `cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb`

---

## 2. Experimental Methodology & Model Architecture

The benchmark notebooks (`pageindex-vs-vector-10k.ipynb` and `pageindex-vs-embeddings-10k.ipynb`) enforce strict parity across generation parameters while isolating the retrieval strategy. Both pipelines use **GPT-6.0 sol** (`openai/gpt-6-sol`) configured with `medium` reasoning effort as the downstream answer generation model.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q["NVIDIA10KQuestions<br/>nvidia-10k-questions.json"] --> Router["BenchmarkRunner<br/>pageindex-vs-vector-10k.ipynb"]
    end

    subgraph "CodeEntitySpace"
        Router -->|PageIndexPath| TreeBuilder["PageIndexClient<br/>GPT-6.0 luna"]
        Router -->|VectorRagPath| Chunker["Chunker & Embedding<br/>512-Token Chunks"]
        
        TreeBuilder --> TreeStore["Hierarchical Tree Indices<br/>JSON Document Trees"]
        Chunker --> EmbedStore["Vector Indices<br/>Gemini / OpenAI / Voyage"]
        
        TreeStore --> PageIndexAgent["Agentic Tree Navigation<br/>Browse Documents"]
        EmbedStore --> VectorSearch["Top-K Retrieval<br/>k ∈ {10, 30, 50, 100}"]
        
        PageIndexAgent --> GenModel["Generation Model<br/>openai/gpt-6-sol"]
        VectorSearch --> GenModel
        
        GenModel --> Judge["Judge Model<br/>claude-opus-5.5"]
        Q --> Judge
    end

    Sources: cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:1-116, cookbook/pageindex-vs-vector-10k/pageindex-v1-vs-embeddings-10k.ipynb:90-125
```

### Vector RAG Baseline Configuration
* **Chunking Strategy**: Documents are split into rigid 512-token chunks.
* **Embedding Models**: Evaluates six distinct embedding providers configured via OpenRouter (`openrouter/` namespace):
  * `Gemini Embedding 2` (`openrouter/google/gemini-embedding-2`) [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:90-115]()
  * `OpenAI 3-small` & `OpenAI 3-large` (`openrouter/openai/text-embedding-3-small`, `openrouter/openai/text-embedding-3-large`) [cookbook/pageindex-vs-vector-10k/pageindex-vs-embeddings-10k.ipynb:100-107]()
  * `Voyage 4 Lite`, `Voyage 4`, & `Voyage 4 Large` (`openrouter/voyageai/voyage-4-lite`, `voyage-4`, `voyage-4-large`) [cookbook/pageindex-vs-vector-10k/pageindex-vs-embeddings-10k.ipynb:100-107]()
* **Top-K Retrieval Settings**: Tested across four distinct density thresholds: $k \in \{10, 30, 50, 100\}$ chunks per query [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:103]().

### PageIndex Configuration
* **Indexing Model**: Built using **GPT-6.0 luna** (`openrouter/openai/gpt-6-luna`) to construct semantic tree outlines and summaries [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:98]().
* **Retrieval Mechanism**: Vectorless reasoning-based traversal where the agent programmatically browses document structures, targets relevant sections, and pulls precise page content dynamically without fixed chunk boundaries.

Sources: `cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb`, `cookbook/pageindex-vs-vector-10k/pageindex-vs-embeddings-10k.ipynb`

---

## 3. Accuracy & Query-Cost Results

Answers from both systems are graded automatically by a judge model (**Claude Opus 5.5**, `openrouter/anthropic/claude-opus-5.5`) against the verified key points in `nvidia-10k-questions.json` [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:90-100](). Pricing calculations factor in OpenRouter API token rates for uncached input, cached input, and output tokens [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:110-115]().

```mermaid
graph TD
    subgraph "EvaluationPipeline"
        Ans["Generated Answers<br/>answers_pageindex.jsonl"] --> Evaluator["Judge Evaluator<br/>JUDGE_MODEL = claude-opus-5.5"]
        KP["Key Points<br/>nvidia-10k-questions.json"] --> Evaluator
        
        Evaluator --> Metrics["Scoring & Grading<br/>100% vs Vector Baselines"]
        
        Metrics --> CostModel["Cost Per 1,000 Queries<br/>PRICES & EMBEDDING_PRICES"]
        CostModel --> PlotArtifacts["Matplotlib / PNG Plots<br/>query-cost-and-accuracy.png"]
    end

    Sources: cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:90-115, cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl:1-15
```

### Comparative Accuracy Summary

| System / Configuration | Top-K Setting | Accuracy (%) | Cost per 1,000 Queries (USD) |
| :--- | :---: | :---: | :---: |
| **PageIndex (GPT-6.0 luna trees)** | **Dynamic Agent** | **100.0%** | **$110.00** |
| Gemini Embedding 2 + GPT-6.0 sol | 10 | 54.0% | $16.00 |
| Gemini Embedding 2 + GPT-6.0 sol | 30 | 74.6% | $45.00 |
| Gemini Embedding 2 + GPT-6.0 sol | 50 | 79.4% | $72.00 |
| Gemini Embedding 2 + GPT-6.0 sol | 100 | 87.3% | $135.00 |
| OpenAI 3-large + GPT-6.0 sol | 50 | 63.5% | $68.00 |
| Voyage 4 + GPT-6.0 sol | 100 | 92.1% | $134.00 |

As demonstrated in the evaluation outputs (`answers_pageindex.jsonl`), PageIndex achieves complete coverage (100.0% accuracy) on complex cross-year comparative queries by leveraging hierarchical structural navigation and precise byte/page range citations [cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl:1-15]():

```json
{
  "id": "md_2",
  "system": "PageIndex",
  "answer": "NVIDIA’s currently issued patents had expiration dates ranging from **February 2022 to June 2045**. [NVIDIA fiscal 2022 Form 10-K, p. 10](NVIDIA_2022_10K.pdf#page=10)",
  "input_tokens": 46969,
  "output_tokens": 160,
  "cached_tokens": 25556
}
```[cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl:1-1]()

Sources: `cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb`, `cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl`

---

## 4. Artifacts, Plots, and JSONL Outputs

The benchmark execution script generates persistent artifacts inside `cookbook/pageindex-vs-vector-10k/` [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:1-53]():
* **`answers_pageindex.jsonl`**: Streamed response records containing token usage metrics, system identifiers, precise markdown answers, and inline document citations [cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl:1-15]().
* **`query-cost-and-accuracy.png`**: Visual scatter plot illustrating cost-to-accuracy trade-offs across Gemini Embedding 2 top-k configurations versus PageIndex [cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb:28]().
* **`accuracy-by-embedding.png`**: Comprehensive multi-model evaluation curve comparing all six embedding architectures [cookbook/pageindex-vs-vector-10k/pageindex-vs-embeddings-10k.ipynb:27]().

Sources: `cookbook/pageindex-vs-vector-10k/pageindex-vs-vector-10k.ipynb`, `cookbook/pageindex-vs-vector-10k/answers_pageindex.jsonl`

---

# Page: Sample Documents & Expected Outputs

# Sample Documents & Expected Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/documents/2023-annual-report-truncated.pdf](examples/documents/2023-annual-report-truncated.pdf)
- [examples/documents/2023-annual-report.pdf](examples/documents/2023-annual-report.pdf)
- [examples/results/2023-annual-report-truncated_structure.json](examples/results/2023-annual-report-truncated_structure.json)
- [examples/results/2023-annual-report_structure.json](examples/results/2023-annual-report_structure.json)
- [examples/results/PRML_structure.json](examples/results/PRML_structure.json)
- [examples/results/Regulation Best Interest_proposed rule_structure.json](examples/results/Regulation Best Interest_proposed rule_structure.json)
- [tests/data/flash/ja_report.pdf](tests/data/flash/ja_report.pdf)
- [tests/data/flash/make_fixtures.py](tests/data/flash/make_fixtures.py)

</details>



This page describes the reference PDF corpus maintained within the PageIndex repository. These documents are located in `tests/data/flash/` and `examples/documents/` and serve as the primary test fixtures for validating the Table of Contents (TOC) extraction, hierarchical tree generation, and reasoning-based retrieval capabilities of the system. The expected outputs for these documents are stored as JSON trees in `examples/results/`.

## Corpus Overview

The corpus is curated to include diverse document types—annual reports, academic textbooks, regulatory filings, and multilingual fixtures—to ensure the extraction logic can handle various structural patterns, font styles, and TOC layouts.

| File Name | Category | Key Structural Feature | Primary Test Purpose |
| :--- | :--- | :--- | :--- |
| `2023-annual-report.pdf` | Corporate Report | Deeply nested hierarchies | Testing `recursive_split` and multi-level TOC alignment. |
| `PRML.pdf` | Academic Textbook | Formal Outlines & Index | Testing `find_toc_pages` with standard scholarly formatting. |
| `earthmover.pdf` | Technical Paper | Dense technical content | Testing `page_index_flash` font-name semantics and pseudocode extraction. |
| `q1-fy25-earnings.pdf` | Earnings Release | Press format with tables | Validating `toc_extractor` on documents without formal TOCs. |
| `Regulation Best Interest_proposed rule.pdf` | Regulatory (SEC) | Hyperlinked "Item" headers | Testing regex-based header detection and SEC-specific structures. |
| `attention-residuals.pdf` | Academic Paper | LaTeX/arXiv formatting | Validating `read_bookmarks` and embedded TOC extraction in Flash mode. |
| `four-lectures.pdf` | Lecture Notes | Varied sectioning | Testing the `fix-with-retries` mechanism for TOC alignment. |
| `zh_body_en_headings.pdf` | Multilingual Report | Mixed language content | Validating Flash engine's multilingual text extraction and heading detection. |
| `ja_report.pdf` | Multilingual Report | Japanese content | Testing Flash engine with CJK characters and layout. |
| `hi_report.pdf` | Multilingual Report | Hindi content | Testing Flash engine with Indic scripts and layout. |
| `ar_report.pdf` | Multilingual Report | Arabic content | Testing Flash engine with RTL scripts and layout. |

Sources: `tests/data/flash/make_fixtures.py:34-39]`, `tests/test_flash_extraction.py:13-13]`, `tests/test_flash_extraction.py:23-23]`, `pageindex/page_index_classic.py:461-490]`, `pageindex/page_index_classic.py:730-755]()

---

## Technical Data Flow: From PDF to Tree

The following diagram illustrates how these sample documents flow through the `pageindex` package, specifically focusing on the transition from raw PDF bytes to the structured `TreeIndex` object using the `page_index_classic.py` and `flash` pipelines.

### PDF Processing Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace(Input)"
        PDF["RawPDFFile(e.g.,2023-annual-report.pdf,ar_report.pdf)"]
    end

    subgraph "CodeEntitySpace(Processing)"
        PI_CLASSIC["page_index_classic.py(Module)"]
        PI_FLASH["pageindex.flash(Subsystem)"]
        EXTRACTOR["toc_extractor(Function)"]
        LIST_TO_TREE["list_to_tree(Function)"]
        SUMMARIZER["generate_node_summary(Function)"]
        LLM["llm_completion(Utility)"]
    end

    subgraph "DataModelSpace(Output)"
        TREE["TreeIndex(JSONSchema)"]
        NODE["Node(RecursiveType)"]
    end

    PDF -->|"ClassicPath"| PI_CLASSIC
    PDF -->|"FlashPath"| PI_FLASH
    PI_CLASSIC -->|"IdentifyTOC"| EXTRACTOR
    EXTRACTOR -->|"Buildflatlist"| LIST_TO_TREE
    LIST_TO_TREE -->|"RecursiveHierarchy"| SUMMARIZER
    SUMMARIZER -->|"Calls"| LLM
    SUMMARIZER -->|"Populate'summary'field"| NODE
    NODE -->|"Aggregateinto"| TREE
```

Sources: `pageindex/page_index_classic.py:461-490]`, `pageindex/page_index_classic.py:730-755]`, `pageindex/utils.py:112-145]`, `pageindex/utils.py:284-310]`, `pageindex/flash/main.py:34-36]()

---

## Exercise Patterns & Logic Validation

Each document in the corpus exercises specific components of the `pageindex` internal logic:

### 1. TOC Detection and Extraction
Documents like `PRML.pdf` and `2023-annual-report.pdf` are used to test `find_toc_pages`. This function scans the initial pages of a document to locate the Table of Contents.
*   **Mode 1 (With Page Numbers):** Standard for textbooks and reports where `toc_extractor` maps titles to `start_index`.
*   **Mode 2 (Without Page Numbers):** Used for earnings releases where headers exist but no index is provided, handled by `process_toc_no_page_numbers` `[tests/test_page_index.py:11-12]()`.
*   **Mode 3 (No TOC):** Triggers `process_no_toc` to create an artificial hierarchy based on token counts `[tests/test_page_index.py:34-34]()`.

### 2. Flash Engine and Font Semantics
Dense technical documents like `earthmover.pdf` and the multilingual reports (`ar_report.pdf`, `ja_report.pdf`, `hi_report.pdf`, `zh_body_en_headings.pdf`) are used to validate the `pageindex.flash` engine.
*   **Font-Name Semantics:** Pins `pypdfium2` 5.x font extraction to ensure word joining and figure-label pickup (e.g., axis labels) remain consistent `[tests/test_flash_extraction.py:33-37]()`.
*   **Embedded TOCs:** `attention-residuals.pdf` is used to verify that `read_bookmarks` correctly extracts hierarchical levels and page offsets from PDF metadata `[tests/test_flash_extraction.py:21-28]()`.
*   **Multilingual Support:** The `make_fixtures.py` script generates PDFs with various languages (Chinese, Japanese, Hindi, Arabic) to test the Flash engine's ability to correctly parse and extract text from different scripts and writing directions `[tests/data/flash/make_fixtures.py:13-32]()`. These documents feature a title page and three pages with 20pt headings and 11pt body text, ensuring consistent structure for testing `[tests/data/flash/make_fixtures.py:42-50]()`.

### 3. LLM Robustness and Retry Loops
The test suite uses mock responses to verify the robustness of LLM interactions during extraction:
*   **Incomplete Responses:** `extract_toc_content` is tested for its ability to handle `max_output_reached` finish reasons and continue extraction via incremental chat history `[tests/test_issue_163.py:72-79]()`.
*   **Malformed JSON:** `toc_detector_single_page` is tested to ensure it gracefully handles non-JSON responses from the LLM `[tests/test_issue_163.py:29-32]()`.

### System Mapping: Retrieval Data Flow

This diagram maps the system components used when querying the sample corpus. It bridges the gap between conceptual retrieval and specific functions in `agent_tools.py` and `client.py`.

```mermaid
graph LR
    subgraph "UserInterface"
        QUERY["UserQuery"]
    end

    subgraph "CodeEntitySpace"
        CLIENT["PageIndexClient(client.py)"]
        TOOLS["agent_tools.py(Module)"]
        GET_DOC["get_document(Function)"]
        GET_STRUCT["get_document_structure(Function)"]
        GET_CONTENT["get_page_content(Function)"]
    end

    subgraph "RetrievalSpace"
        TREE_DATA["TreeIndex(JSON)"]
        RETRIEVED_NODES["node_idlist"]
    end

    QUERY --> CLIENT
    CLIENT --> TOOLS
    TOOLS --> GET_DOC
    TOOLS --> GET_STRUCT
    GET_STRUCT -->|"Returns"| TREE_DATA
    TREE_DATA -->|"LLMNavigation"| RETRIEVED_NODES
    RETRIEVED_NODES --> GET_CONTENT
```

Sources: `pageindex/client.py:40-75]`, `pageindex/agent_tools.py:126-140]`, `pageindex/agent_tools.py:155-165]()

---

## Usage in Testing

The sample corpus is integrated into the CI pipeline via `tests.yml`, running across multiple Python versions and `pypdfium2` major versions `[.github/workflows/tests.yml:16-30]()`.

*   **Integrity Checks:** Ensures `start_index` and `end_index` for every `Node` correctly map to the physical `page_list`.
*   **Security Scanning:** `_secure_doc_text` (formerly `_sanitize_doc_text`) is tested to ensure document delimiters like `</user_document>` are neutralized to prevent prompt injection `[tests/test_page_index.py:56-65]()`.
*   **Parallel Processing:** `parser_pdfium_parallel.py` is validated to ensure it falls back to sequential processing in restricted environments or when bootstrapping fails `[tests/test_flash_extraction.py:125-160]()`.

Sources: `pageindex/page_index_classic.py:730-755]`, `pageindex/utils.py:53-75]`, `tests/test_page_index.py:56-65]`, `tests/test_flash_extraction.py:125-130]()

---

# Page: Testing & Repository Automation

# Testing & Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/test_issue_163.py](tests/test_issue_163.py)
- [tests/test_page_index.py](tests/test_page_index.py)

</details>



This page provides a high-level overview of the test suite and the GitHub Actions automation workflows that maintain the repository, ensure code quality, and handle package distribution for the PageIndex codebase.

As a parent page, this section introduces the core automation and testing pillars. For comprehensive details, see the child pages:
- For layout of test files, fixtures, and contract data, see [Test Suite](#7.1).
- For workflows covering CI, publishing, and security scanning, see [CI/CD & Security Workflows](#7.2).

---

### Automation Architecture & Code Entity Mapping

The following diagram bridges the natural language description of testing and repository automation to the concrete code entities and workflow files defined in the repository.

**Repository Automation and Test Pipeline Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["Continuous Integration Test Matrix"]
        NS2["Classic Page Index Tests"]
        NS3["Issue Regression Tests"]
    end

    subgraph "CodeEntitySpace"
        CE1[".github/workflows/tests.yml"]
        CE2["tests/test_page_index.py"]
        CE3["tests/test_issue_163.py"]
        CE4["pageindex.page_index_classic"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
    CE2 --> CE4
    CE3 --> CE4
```
Sources: [.github/workflows/tests.yml:1-56](), [tests/test_page_index.py:1-69](), [tests/test_issue_163.py:1-135]()

---

### Test Suite Overview

The PageIndex repository contains a comprehensive test suite located in the `tests/` directory [tests/test_page_index.py:1-69](). The test suite validates client interactions, local chat features, agent tools, classic and Markdown indexing engines, flash extraction pipelines, imaging utilities, naming conventions, and package surfaces.

- **Unit and Regression Coverage**: Tests such as `ProcessTocNoPageNumbersTest` in `tests/test_page_index.py` and `TestRobustKeyAccess` in `tests/test_issue_163.py` verify robust key access, table of contents transformations, and edge cases like malformed LLM responses or missing TOC pages [tests/test_page_index.py:11-66](), [tests/test_issue_163.py:18-58]().
- **Fixtures and Configuration**: Tests utilize `pytest` alongside shared fixtures configured in `conftest.py` and dedicated contract test data.

For details on test layout, conftest fixtures, and fixture data files, see [Test Suite](#7.1).

Sources: [tests/test_page_index.py:1-69](), [tests/test_issue_163.py:1-135]()

---

### CI/CD & Security Workflows

Automated workflows defined under `.github/workflows/` ensure ongoing code health, security compliance, and automated releases.

* **Continuous Integration (`tests.yml`)**: Runs matrix-based test suites across multiple Python versions (`3.10`, `3.13`), optional agent frameworks (`without`, `with`), and `pypdfium2` package versions (`4`, `5`) on every push and pull request [.github/workflows/tests.yml:1-47](). A required `gate` job ensures correct evaluation even under workflow cancellation [.github/workflows/tests.yml:48-56]().
* **Security & Maintenance**: Integrates CodeQL static analysis, dependency reviews, and Dependabot automation to scan for vulnerabilities.

For details on workflow definitions, the PyPI release process (`publish.yml`), and security checks, see [CI/CD & Security Workflows](#7.2).

**CI/CD Workflow Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_CI["Continuous Integration"]
        NL_Gate["Status Gate"]
    end

    subgraph "CodeEntitySpace"
        CE_Tests[".github/workflows/tests.yml"]
        CE_Job["jobs.tests"]
        CE_Gate["jobs.gate"]
        CE_Pytest["pytest"]
    end

    NL_CI --> CE_Tests
    CE_Tests --> CE_Job
    CE_Job --> CE_Pytest
    CE_Job --> CE_Gate
    NL_Gate --> CE_Gate
```
Sources: [.github/workflows/tests.yml:1-56]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pageindex/flash/parser_pdfium_charlevel/char_extract.py](pageindex/flash/parser_pdfium_charlevel/char_extract.py)
- [pageindex/flash/parser_pdfium_charlevel/unicode_apply.py](pageindex/flash/parser_pdfium_charlevel/unicode_apply.py)
- [pageindex/naming.py](pageindex/naming.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/naming-v1.json](tests/fixtures/naming-v1.json)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_flash_extraction.py](tests/test_flash_extraction.py)
- [tests/test_issue_163.py](tests/test_issue_163.py)
- [tests/test_local_chat.py](tests/test_local_chat.py)
- [tests/test_naming.py](tests/test_naming.py)
- [tests/test_page_index.py](tests/test_page_index.py)

</details>



This page details the structure and purpose of the `PageIndex` test suite, located in the `tests/` directory. It covers the various categories of tests, the role of `conftest.py` fixtures, and the use of contract and fixture data files. The test suite ensures the correctness, reliability, and API surface integrity of the `PageIndex` codebase.

## Test Suite Layout

The `tests/` directory is organized to reflect the modular structure of the `PageIndex` codebase, with dedicated subdirectories or files for different components and functionalities. This organization facilitates targeted testing and easier maintenance.

```mermaid
graph TD
    A["tests/"] --> B["test_client.py"]
    A --> C["test_local_chat.py"]
    A --> D["test_agent_tools.py"]
    A --> E["test_page_index.py"]
    A --> F["test_page_index_md.py"]
    A --> G["flash/"]
    A --> H["test_imaging.py"]
    A --> I["test_naming.py"]
    A --> J["test_package_surface.py"]
    A --> K["test_regression.py"]
    A --> L["conftest.py"]
    A --> M["data/"]

    G --> G1["test_flash_parser.py"]
    G --> G2["test_flash_layout.py"]
    G --> G3["test_flash_outline.py"]

    M --> M1["flash/"]
    M --> M2["classic/"]
    M --> M3["md/"]
    M --> M4["contract/"]

    subgraph "Flash Tests"
        G1
        G2
        G3
    end

    subgraph "Data Files"
        M1
        M2
        M3
        M4
    end
```
**Diagram 7.1.1: Test Suite Directory Structure**

Sources: [tests/](), [tests/flash/](), [tests/data/]()

### Client Tests

Tests for the `PageIndexClient` and its local/cloud API adapters are located in `tests/test_client.py`. These tests verify constructor validations such as empty API keys raising errors [tests/test_client.py:62-65]() and cloud clients rejecting local arguments [tests/test_client.py:67-70](). Model resolution logic across different generations and parameter spellings is exhaustively tested in `test_model_resolution_covers_every_generation` [tests/test_client.py:93-117]().

Sources: [tests/test_client.py:1-167]()

### Local Chat Tests

The `tests/test_local_chat.py` file contains tests for local chat surfaces and protocol lanes using scripted backends (`FakeModel`), requiring no live network or API keys [tests/test_local_chat.py:1-33](). Document stores are seeded locally using `seed_doc` to exercise actual tool execution against structured storage [tests/test_local_chat.py:34-55]().

Sources: [tests/test_local_chat.py:1-172]()

### Agent Tools Tests

Tests for the agent tools layer, including the `TOOL_CONTRACT` and specific tools like `browse_documents` and `get_document`, are found in `tests/test_agent_tools.py`. These tests ensure that the tools correctly process inputs, generate appropriate responses, and handle error conditions.

Sources: [pageindex/agent_tools.py]()

### Page Index (Classic/Markdown) Tests

The core indexing logic for both classic PDF processing and Markdown processing is tested in `tests/test_page_index.py`, `tests/test_issue_163.py`, and `tests/test_page_index_md.py`.

#### Classic PDF Indexing

`tests/test_page_index.py` and `tests/test_issue_163.py` focus on the `page_index_classic.py` module. Key tested behaviors include:
*   **TOC Detection and Extraction**: Robustness against malformed or empty LLM responses is verified in `TestRobustKeyAccess` [tests/test_issue_163.py:18-59](). The retry loop for incomplete table of contents extraction and transformation is tested via `TestExtractTocContentRetryLoop` and `TestTocTransformerRetryLoop` [tests/test_issue_163.py:60-135]().
*   **Prompt Injection Hardening**: `_secure_doc_text` is tested to ensure document delimiters are neutralized to prevent prompt injection [tests/test_page_index.py:56-65]().
*   **Continuation Chunk Validation**: `process_no_toc` validates continuation chunks during TOC generation [tests/test_page_index.py:34-54]().

Sources: [pageindex/page_index_classic.py](), [tests/test_page_index.py:1-69](), [tests/test_issue_163.py:1-135]()

#### Markdown Indexing

`tests/test_page_index_md.py` covers the `page_index_md.py` module, testing header/bold heading detection, node extraction, text assignment, token counting, and tree thinning thresholds.

Sources: [pageindex/page_index_md.py]()

### Flash Extraction Tests

The `tests/test_flash_extraction.py` file pins the text extraction semantics and layout behaviors across different `pypdfium2` versions (4.x and 5.x) [tests/test_flash_extraction.py:1-32](). 

Key verification routines include:
*   **Bookmark Reading**: `test_read_bookmarks_same_on_pdfium_4_and_5` ensures bookmark parsers yield identical structures across major versions [tests/test_flash_extraction.py:16-29]().
*   **Unicode Resolution**: `test_page_mode_walk_uses_merged_surrogate_census` checks that astral characters and unmapped glyphs maintain correct surrogate pairing [tests/test_flash_extraction.py:41-61]().
*   **Directionality & Font Sizing**: `test_rtl_sign_takes_a_multi_code_point_glyph` verifies multi-code-point directional indicators [tests/test_flash_extraction.py:63-72]().

Sources: [tests/test_flash_extraction.py:1-150]()

### Naming Tests

`tests/test_naming.py` validates filename sanitization, folder naming rules, byte budgets, and collision suffixes against the shared test contract defined in `tests/fixtures/naming-v1.json` [tests/test_naming.py:1-67]().

Sources: [tests/test_naming.py:1-67](), [tests/fixtures/naming-v1.json:1-221](), [pageindex/naming.py:1-96]()

### Package Surface and Regression Tests

Package surface tests verify backward compatibility of helper functions, lazy import constraints, and type hint resolutions [tests/test_package_surface.py](). Regression tests catch edge cases from historical bug fixes using fixed contract data [tests/test_regression.py]().

Sources: [tests/test_package_surface.py]()

## `conftest.py` Fixtures

The `conftest.py` file in the root of the `tests/` directory defines pytest fixtures that are automatically discovered and shared across multiple test files.

| Fixture Name | Scope / Type | Description |
| :--- | :--- | :--- |
| `_llm_key` | Autouse | Sets dummy environment variables for `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and disables claude-code workflows by default [tests/conftest.py:4-11]() |
| `_no_published_model_map` | Autouse | Prevents tests from downloading LiteLLM's published model map [tests/conftest.py:13-19]() |
| `_no_refusals_remembered` | Autouse | Resets server refusal dictionaries for each process run [tests/conftest.py:21-26]() |
| `build_pdf` | Utility Function | Builds minimal uncompressed PDF file bytes containing specific page texts for testing [tests/conftest.py:49-90]() |
| `sample_pdf` | Fixture | Creates a standard 2-page PDF file in a temporary directory via `build_pdf` [tests/conftest.py:93-99]() |

Sources: [tests/conftest.py:1-99]()

## Contract and Fixture Data Files

The `tests/data/` and `tests/fixtures/` directories store structured reference data used by the test suite:
*   **Contract Data**: Reference JSON structures and naming contract definitions (`naming-v1.json`) ensuring deterministic outputs for core engine processes.
*   **Fixture Data**: Sample input documents (`tests/data/flash/`, `tests/data/classic/`, `tests/data/md/`) representing diverse layouts, tables of contents, and multilingual inputs.

Sources: [tests/fixtures/naming-v1.json:1-221](), [tests/data/](), [tests/test_naming.py:1-14]()

## GitHub Actions Integration

Automated continuous integration is defined in `.github/workflows/tests.yml` and runs on every push to `main` and pull request [tests.yml:1-8]() across a multi-dimensional matrix:

```mermaid
graph TD
    A["GitHub Actions Workflow: tests.yml"] --> B["Matrix: Python Version (3.10, 3.13)"]
    A --> C["Matrix: Agent Frameworks (without, with)"]
    A --> D["Matrix: PyPDFium2 (4.x, 5.x)"]
    B --> E["Job: tests"]
    C --> E
    D --> E
    E --> F["Gate Job: Success Verification"]
```
**Diagram 7.1.2: CI Test Execution Matrix and Gate**

Sources: [tests.yml:1-57]()

Key execution steps in `.github/workflows/tests.yml`:
1.  **Checkout Code**: Checks out the repository using `actions/checkout` [tests.yml:33]().
2.  **Setup Python**: Configures the targeted Python version via `actions/setup-python` [tests.yml:34-36]().
3.  **Install Base Dependencies**: Runs `pip install -r requirements.txt pytest` [tests.yml:39]().
4.  **Conditional Optional Installs**: Installs `claude-agent-sdk` and `anthropic` if the matrix requests agent frameworks, or `pypdfium2<5` for 4.x compatibility legs [tests.yml:40-43]().
5.  **Execution**: Runs `python -m pytest -q` with the `PAGEINDEX_API_KEY` injected from repository secrets [tests.yml:44-47]().
6.  **Gate Verification**: Ensures required checks succeed even across cancelled or skipped branches using an explicit `always()` condition [tests.yml:48-57]().

Sources: [tests.yml:1-57]()

---

# Page: CI/CD & Security Workflows

# CI/CD & Security Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page documents the automation infrastructure for the PageIndex repository, covering continuous integration (CI) via unit testing, continuous deployment (CD) to PyPI, and integrated security scanning workflows. These workflows ensure code quality, dependency integrity, and secure release management.

## Continuous Integration (CI)

The primary CI mechanism is integrated into the publishing pipeline via the `publish.yml` workflow, which validates code changes across multiple Python environments and dependency configurations before permitting deployment `[.github/workflows/publish.yml:28-60]()`.

### Test Suite Execution
The `test` job in `publish.yml` triggers on pushes matching release tags or branches as configured, utilizing a matrix strategy to ensure compatibility across:
* **Python Versions**: `3.10` and `3.13` `[.github/workflows/publish.yml:35]()`.
* **Agent Frameworks**: Tests both "with" and "without" optional agent SDK dependencies (`claude-agent-sdk`, `anthropic`) `[.github/workflows/publish.yml:36,52-53]()`.
* **PDF Engines**: Includes specific testing for `pypdfium2` versions 4.x and 5.x to prevent regressions in PDF parsing `[.github/workflows/publish.yml:37,54-55]()`.

### Data Flow: CI Execution
The following diagram illustrates how the `publish.yml` workflow prepares the test environment, handles optional framework requirements, and executes the `pytest` suite.

**CI Workflow Data Flow**
```mermaid
graph TD
    Runner[""actions/checkout@v7""] --> SetupPython[""actions/setup-python@v6""]
    SetupPython --> InstallReqs[""pip install requirements.txt pytest""]
    InstallReqs --> CheckMatrix{{"Matrix: agent-frameworks"}}
    CheckMatrix -->|without| UninstallAgent[""Default Environment""]
    CheckMatrix -->|with| InstallAgent[""pip install claude-agent-sdk anthropic""]
    CheckMatrix --> CheckPdfium{{"Matrix: pdfium"}}
    CheckPdfium -->|4| InstallPypdfium[""pip install pypdfium2<5""]
    CheckPdfium -->|5| DefaultPdfium[""Default pypdfium2""]
    UninstallAgent --> RunTests[""python -m pytest -q""]
    InstallAgent --> RunTests
    InstallPypdfium --> RunTests
    DefaultPdfium --> RunTests
    RunTests --> TestResults[""Test Results Verified""]
```
Sources: `[.github/workflows/publish.yml:45-60]()`

## Continuous Deployment (CD)

The `publish.yml` workflow manages the release of PageIndex to PyPI. It uses a tag-based release flow where the Git tag serves as the single source of truth for the version number `[.github/workflows/publish.yml:3-12]`.

### Release Pipeline
1. **Trigger**: Pushing a tag matching `v*` `[.github/workflows/publish.yml:23-25]()`.
2. **Validation**: The workflow first runs the full test matrix to gate the release `[.github/workflows/publish.yml:28-60]()`.
3. **Build**: The workflow extracts the version from `GITHUB_REF_NAME`, validates it against PEP 440 via `packaging.version`, injects it into `pyproject.toml` using `sed`, and builds distribution artifacts using `python -m build` `[.github/workflows/publish.yml:74-87]()`.
4. **Publish**: Uses OIDC trusted publishing to upload to PyPI via the `pypa/gh-action-pypi-publish` action without stored secrets `[.github/workflows/publish.yml:89-90]()`.
5. **GitHub Release**: Automatically generates a GitHub Release with release notes and attaches the build artifacts, skipping dev builds `[.github/workflows/publish.yml:92-102]()`.

**Release Mapping: Git to PyPI**
```mermaid
graph LR
    GitSpace[""git tag v0.2.9""] -->|Push Tag| WorkflowSpace[""publish.yml""]
    WorkflowSpace --> ExtractVersion[""VERSION = GITHUB_REF_NAME#v""]
    ExtractVersion --> InjectVersion[""sed -i pyproject.toml""]
    InjectVersion --> BuildArtifacts[""python -m build""]
    BuildArtifacts --> PyPIPublish[""pypa/gh-action-pypi-publish""]
    BuildArtifacts --> GHRelease[""softprops/action-gh-release""]
```
Sources: `[.github/workflows/publish.yml:3-102]()`

## Security & Maintenance

PageIndex employs automated security scanners and maintenance tools to preserve code health and dependency integrity.

### Security Scanning
| Workflow | Purpose | Implementation |
| :--- | :--- | :--- |
| `codeql.yml` | Analyzes GitHub Actions workflows for security vulnerabilities. | Uses `github/codeql-action/init@v4` and `analyze@v4` to scan `actions` language configurations `[.github/workflows/codeql.yml:25-34]()`. |
| `dependency-review.yml` | Scans Pull Requests for vulnerable dependencies. | Fails if any new dependency introduces a `moderate` or higher severity vulnerability `[.github/workflows/dependency-review.yml:19-22]()`. |

### Automated Updates
The repository uses **Dependabot** to maintain current and secure dependencies.
* **Scope**: Monitors the `github-actions` package ecosystem `[.github/dependabot.yml:3-4]()`.
* **Schedule**: Performs weekly checks for workflow updates `[.github/dependabot.yml:5-6]()`.
* **Automation**: Applies labels like `dependencies` and `github-actions` to generated pull requests `[.github/dependabot.yml:7-9]()`.

**Security Scanning Architecture**
```mermaid
graph TD
    PR[""Pull Request / Push Event""] --> CodeQL["".github/workflows/codeql.yml""]
    PR --> DepReview["".github/workflows/dependency-review.yml""]
    Cron[""Weekly Schedule""] --> Dependabot["".github/dependabot.yml""]
    CodeQL --> AnalyzeActions[""github/codeql-action/analyze@v4""]
    DepReview --> ReviewSeverity[""fail-on-severity: moderate""]
    Dependabot --> UpdateActions[""Package Ecosystem: github-actions""]
```
Sources: `[.github/workflows/codeql.yml:1-34](), [.github/workflows/dependency-review.yml:1-22](), [.github/dependabot.yml:1-9]()`

### Repository Conventions

The repository adheres to strict conventions for managing tracked files, ignores, and attribute definitions.

#### `.gitignore`
The `.gitignore` file excludes transient build artifacts, local execution environments, and secret stores from version control `[.gitignore:1-9]()`:
* **IDE & OS Files**: `.ipynb_checkpoints`, `__pycache__`, `.DS_Store` `[.gitignore:1-3]()`.
* **Environment Files**: `.env*` `[.gitignore:4]()`.
* **Virtual Environments**: `.venv/` `[.gitignore:5]()`.
* **Logs & Storage**: `logs/`, `.pageindex/` `[.gitignore:6-7]()`.
* **Build & Results**: `dist/`, `/results/` `[.gitignore:8-9]()`.

#### `.gitattributes`
The `.gitattributes` file handles special file classifications within the repository tree, marking Jupyter Notebooks as vendored for diff calculations `[.gitattributes:1]()`:
```gitattributes
*.ipynb linguist-vendored
```

Sources: `[.gitignore:1-9](), [.gitattributes:1]()`

---

# Page: Glossary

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