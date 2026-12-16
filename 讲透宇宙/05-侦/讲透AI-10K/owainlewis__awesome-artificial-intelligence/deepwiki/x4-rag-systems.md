<!-- source: DeepWiki mcp.deepwiki.com · repo owainlewis/awesome-artificial-intelligence · extra page RAG Systems · fetched 2026-11-19 -->

# RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the three Retrieval-Augmented Generation (RAG) frameworks listed under the AI Engineering section of the README. It covers what RAG means in this context, the role each framework plays in a production data pipeline, and how they relate to one another.

For the broader AI Engineering section that contains RAG Systems alongside Agent Frameworks, Guides, and Evals, see [2.2](#2.2). For the agent orchestration frameworks that consume RAG-augmented context, see [2.2.2](#2.2.2).

---

## What is RAG?

Retrieval-Augmented Generation (RAG) is a pattern for grounding LLM responses in private or external data that was not present in the model's training set. Instead of fine-tuning a model, documents are ingested, chunked, embedded, and stored in a vector index. At query time, semantically relevant chunks are retrieved and injected into the prompt as additional context before the LLM generates a response.

The README frames RAG as a core concern of AI engineering [README.md:5](), listing it explicitly alongside agents, evals, and guardrails as the primary technical challenges when shipping AI systems.

Three frameworks are listed under the `📦 Retrieval-Augmented Generation (RAG)` heading [README.md:49-52]():

| Framework | Primary Role | Key Characteristic |
|---|---|---|
| **Docling** | Document ingestion | Converts heterogeneous document formats into structured representations for downstream indexing |
| **LlamaIndex** | Indexing and querying | Full data framework: ingest, index, and query private data with LLMs |
| **Haystack** | Pipeline orchestration | Modular, composable search/RAG pipelines with swappable components |

---

## Pipeline Architecture

The three frameworks occupy distinct but compatible layers of a RAG pipeline. Docling sits at the ingestion boundary; LlamaIndex and Haystack each provide a full stack from ingestion through retrieval and generation, and can receive pre-processed documents from Docling.

**Diagram: RAG Data Flow with Framework Placement**

```mermaid
flowchart LR
    RAW["Raw Documents\n(PDF, HTML, DOCX, Markdown)"]

    subgraph INGEST["Ingestion Layer"]
        DC["Docling\nDocumentConverter"]
    end

    subgraph INDEX_A["LlamaIndex Stack"]
        SDR["SimpleDirectoryReader"]
        VSI["VectorStoreIndex"]
        SC["StorageContext"]
        QE["QueryEngine"]
        SDR --> VSI
        SC --> VSI
        VSI --> QE
    end

    subgraph INDEX_B["Haystack Stack"]
        DW["DocumentWriter"]
        DS["DocumentStore"]
        RET["Retriever"]
        HP["Pipeline"]
        DW --> DS
        DS --> RET
        RET --> HP
    end

    LLM["Foundation Model\n(GPT, Claude, Gemini, etc.)"]
    RESP["Augmented Response"]
    QUERY["User Query"]

    RAW --> DC
    DC -->|"DoclingDocument"| SDR
    DC -->|"DoclingDocument"| DW
    QUERY --> QE
    QUERY --> HP
    QE --> LLM
    HP --> LLM
    LLM --> RESP
```

Sources: [README.md:49-52]()

---

## Framework Reference

### Docling

**Role:** Document ingestion pre-processor.

Docling is listed with a starred recommendation [README.md:52]() as the preferred tool for converting raw documents into a form suitable for RAG indexing. Its primary contribution is handling format diversity — PDFs, Word documents, HTML, and other file types — and producing structured output (`DoclingDocument`) that downstream indexers can consume directly.

Docling operates at **Layer 2** of the technical stack (Data Ingestion & RAG), and its output feeds into either LlamaIndex or Haystack rather than acting as a standalone RAG solution.

**Typical integration point:** The `DocumentConverter` class is the primary entry point. Its output, `DoclingDocument`, can be passed to LlamaIndex's `SimpleDirectoryReader` or Haystack's `DocumentWriter` component.

---

### LlamaIndex

**Role:** End-to-end data framework for indexing and querying.

LlamaIndex is described as a "data framework for ingesting, indexing, and querying private data with LLMs" [README.md:50](). It provides a complete RAG stack from document loading through vector storage and query execution.

Key abstractions:

| Component | Purpose |
|---|---|
| `SimpleDirectoryReader` | Loads documents from a directory or individual files |
| `VectorStoreIndex` | Builds and manages the vector index over document chunks |
| `StorageContext` | Configures which vector store and document store backends to use |
| `QueryEngine` | Executes user queries against the index and assembles LLM prompts |

LlamaIndex is designed to be the primary interface between raw data and LLM-based retrieval. Agent frameworks listed in [2.2.2](#2.2.2) (e.g., LangGraph, CrewAI) can call into a `QueryEngine` as a tool.

---

### Haystack

**Role:** Modular, pipeline-based search and RAG orchestration.

Haystack is described as an "open-source search/RAG framework with modular pipelines" [README.md:51](). Its distinguishing characteristic is composability: each processing step (document writing, retrieval, reading) is an independent component that can be wired into a `Pipeline` object and swapped without changing the rest of the graph.

Key abstractions:

| Component | Purpose |
|---|---|
| `Pipeline` | Directed graph that wires processing components together |
| `DocumentStore` | Storage backend for documents and their embeddings |
| `DocumentWriter` | Writes ingested documents into a `DocumentStore` |
| `Retriever` | Queries the `DocumentStore` for relevant documents given a query |
| `Reader` | Extracts answers from retrieved documents (for extractive QA) |

Haystack suits use cases that require frequent reconfiguration of pipeline topology, such as switching between sparse and dense retrieval or adding re-rankers.

---

## Framework Comparison

**Diagram: Framework Responsibilities Mapped to Code Entities**

```mermaid
graph TD
    subgraph DOCLING["Docling"]
        CONV["DocumentConverter\n(entry point)"]
        DOC["DoclingDocument\n(output format)"]
        CONV --> DOC
    end

    subgraph LLAMAINDEX["LlamaIndex"]
        READER["SimpleDirectoryReader\n(loading)"]
        IDX["VectorStoreIndex\n(indexing)"]
        CTX["StorageContext\n(backend config)"]
        ENGINE["QueryEngine\n(query interface)"]
        READER --> IDX
        CTX --> IDX
        IDX --> ENGINE
    end

    subgraph HAYSTACK["Haystack"]
        PIPE["Pipeline\n(orchestration graph)"]
        STORE["DocumentStore\n(storage backend)"]
        WRITER["DocumentWriter\n(ingestion)"]
        RETRIEVER["Retriever\n(search)"]
        WRITER --> STORE
        STORE --> RETRIEVER
        RETRIEVER --> PIPE
    end

    DOC -->|"feeds into"| READER
    DOC -->|"feeds into"| WRITER
```

Sources: [README.md:49-52]()

---

## Position in the AI Engineering Stack

RAG Systems occupy **Layer 2** of the production AI engineering stack described in the repository. They sit between the raw document corpus and the agent orchestration layer (Layer 3). The augmented context they produce is passed to the LLM via a foundation model call.

```mermaid
flowchart TB
    L1["Layer 1: Foundation Models\n(ChatGPT, Claude, Gemini, Mistral, DeepSeek)"]
    L2["Layer 2: RAG Systems\nDocling  LlamaIndex  Haystack"]
    L3["Layer 3: Agent Frameworks\nLangGraph  CrewAI  PocketFlow  AutoGen  Pydantic-AI  Google ADK"]
    L4["Layer 4: Evaluation\nOpenAI Evals"]

    L2 -->|"augmented context"| L3
    L1 -->|"model calls"| L2
    L1 -->|"model calls"| L3
    L3 -->|"outputs assessed by"| L4
```

For the agent frameworks that consume RAG output at Layer 3, see [2.2.2](#2.2.2). For the evaluation tooling at Layer 4, see [2.2.4](#2.2.4). For foundation models at Layer 1, see [4.1](#4.1).

Sources: [README.md:29-56]()

---

