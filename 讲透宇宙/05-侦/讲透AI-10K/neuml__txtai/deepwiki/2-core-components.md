<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [src/python/txtai/__init__.py](src/python/txtai/__init__.py)
- [src/python/txtai/pipeline/__init__.py](src/python/txtai/pipeline/__init__.py)

</details>



This document provides a high-level overview of the four fundamental components that form the architectural foundation of txtai. These components work together to provide an all-in-one solution for semantic search, LLM orchestration, and autonomous agents.

For detailed technical specifications, implementation details, and API references, see the dedicated child pages for [Embeddings Database](#2.1), [Pipelines](#2.2), [Workflows](#2.3), [Agents](#2.4), and [LLM Integration](#2.5).

## Core Architecture Overview

txtai is structured into four primary layers that bridge the gap between raw data and autonomous reasoning.

```mermaid
graph TD
    subgraph "Code Entity Space: txtai.app"
        App["Application [txtai.app.Application]"]
    end
    
    subgraph "Core Components"
        Embeddings["Embeddings [txtai.embeddings.Embeddings]"]
        Pipelines["Pipelines [txtai.pipeline.base.Pipeline]"]
        Workflows["Workflows [txtai.workflow.base.Workflow]"]
        Agents["Agents [txtai.agent.base.Agent]"]
    end
    
    App --> Embeddings
    App --> Pipelines
    App --> Workflows
    App --> Agents
    
    Embeddings --> ANN["ANN Index"]
    Embeddings --> Relational["Relational DB"]
    Embeddings --> Graph["Semantic Graph"]
    
    Workflows --> Tasks["Tasks [txtai.workflow.task.base.Task]"]
    Tasks --> Pipelines
    
    Agents --> Tools["Tools [smolagents.Tool]"]
    Tools --> Embeddings
    Tools --> Pipelines
    Tools --> Workflows
```

Sources:
- [src/python/txtai/__init__.py:8-12]()
- [README.md:30-47]()

## 1. Embeddings Database ([Embeddings Database](#2.1))
The `Embeddings` class is the foundational component of txtai. It is a "unification" of three storage and indexing technologies:
*   **Vector Index**: Dense and sparse indexes (Faiss, Hnswlib, etc.) for similarity search.
*   **Relational Database**: Content storage and SQL query support (SQLite, DuckDB).
*   **Graph Network**: Modeling relationships between data points for topic analysis and path traversal.

It provides a unified interface for `index`, `search`, and `upsert` operations.

Sources:
- [src/python/txtai/embeddings/base.py:24-112]()
- [README.md:35-37]()

## 2. Pipelines ([Pipelines](#2.2))
Pipelines are modular units of AI logic powered by language models. They handle specific tasks such as text extraction, translation, summarization, and transcription.
*   **Text Pipelines**: `LLM`, `RAG`, `Summary`, `Translation`, `Labels`.
*   **Audio/Image**: `Transcription`, `TextToSpeech`, `Caption`, `Objects`.
*   **Data**: `Textractor`, `Segmentation`, `Tabular`.

Pipelines follow a factory pattern via `PipelineFactory` to instantiate the correct model backend.

Sources:
- [src/python/txtai/pipeline/__init__.py:5-17]()
- [docs/pipeline/llm/llm.md:6-12]()

## 3. Workflows ([Workflows](#2.3))
Workflows orchestrate multiple pipelines and functions into a single execution graph. They are designed for high-performance streaming and batch processing of data.
*   **Task Abstraction**: Each step in a workflow is a `Task`.
*   **Streaming**: Workflows use Python generators to process data without loading everything into memory.
*   **Logic**: Workflows can aggregate business logic, connecting disparate pipelines into a cohesive service.

Sources:
- [src/python/txtai/workflow/base.py:1-40]()
- [README.md:46]()

## 4. Agents ([Agents](#2.4))
Agents are autonomous systems built on the `smolagents` framework. They use Large Language Models (LLMs) to reason through complex, multi-step problems by selecting and executing tools.
*   **Tool System**: Agents can use `Embeddings`, `Pipelines`, and `Workflows` as tools.
*   **Autonomy**: Unlike static workflows, agents iteratively plan and act based on intermediate results.
*   **Collaboration**: Agents can be assigned to "teams" where one agent uses another as a specialized tool.

Sources:
- [docs/agent/index.md:5-13]()
- [docs/usecases.md:39-47]()

## LLM Integration ([LLM Integration](#2.5))
txtai provides a unified interface to Large Language Models through the `LLM` pipeline. It supports multiple backends:
*   **Transformers**: Local Hugging Face models.
*   **llama.cpp**: GGUF models for efficient local inference.
*   **LiteLLM**: Integration with external APIs (OpenAI, Anthropic, etc.).
*   **OpenCode**: Integration with OpenCode servers.

Sources:
- [docs/pipeline/llm/llm.md:61-100]()

## System Interaction Diagram

This diagram illustrates how a user request flows through the core code entities.

```mermaid
sequenceDiagram
    participant U as User/Client
    participant A as Agent [txtai.agent.Agent]
    participant W as Workflow [txtai.workflow.Workflow]
    participant P as Pipeline [txtai.pipeline.LLM/RAG]
    participant E as Embeddings [txtai.embeddings.Embeddings]

    U->>A: "Research alien life and write a report"
    A->>A: Reason: Need to search Wikipedia
    A->>E: tool_search("alien life")
    E-->>A: Return vector search results
    A->>A: Reason: Need more current info
    A->>W: execute_web_search_workflow()
    W->>P: Call Textractor/WebSearch
    P-->>W: Raw HTML/Text
    W-->>A: Summarized Web Data
    A->>P: Call LLM(context + prompt)
    P-->>A: Final Markdown Report
    A->>U: Deliver Report
```

Sources:
- [docs/agent/index.md:71-80]()
- [examples/79_RAG_is_more_than_Vector_Search.ipynb:126-142]()

---

