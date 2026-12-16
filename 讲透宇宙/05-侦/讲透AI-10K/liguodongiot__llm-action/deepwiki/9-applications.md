<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 9 Applications · fetched 2026-11-19 -->

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/jax/README.md](ai-framework/jax/README.md)
- [llm-application/.DS_Store](llm-application/.DS_Store)
- [llm-application/agent/OpenClaw.md](llm-application/agent/OpenClaw.md)
- [llm-application/agent/OpenCode/README.md](llm-application/agent/OpenCode/README.md)
- [llm-application/langchain/.DS_Store](llm-application/langchain/.DS_Store)
- [llm-application/langchain/README.md](llm-application/langchain/README.md)
- [llm-application/langchain/serve.py](llm-application/langchain/serve.py)
- [llm-application/langchain/tutorials/client.py](llm-application/langchain/tutorials/client.py)
- [llm-application/langchain/tutorials/serve.py](llm-application/langchain/tutorials/serve.py)
- [llm-application/rag/embedding.md](llm-application/rag/embedding.md)
- [llm-compression/quantization/kv-cache-quant.md](llm-compression/quantization/kv-cache-quant.md)
- [llm-inference/xinference/README.md](llm-inference/xinference/README.md)
- [llm-localization/tianshuzhixin/README.md](llm-localization/tianshuzhixin/README.md)
- [llm-localization/tianshuzhixin/ixsmi.md](llm-localization/tianshuzhixin/ixsmi.md)
- [llm-maas/OpenAI-ChatGPT.md](llm-maas/OpenAI-ChatGPT.md)
- [llm-optimizer/kv-cache.md](llm-optimizer/kv-cache.md)

</details>



## Purpose and Scope

This document provides a high-level overview of Large Language Model (LLM) application patterns and integration strategies implemented in the `llm-action` repository. It showcases how foundational models are transformed into functional products through Retrieval-Augmented Generation (RAG), agentic workflows, and API orchestration.

For detailed technical implementations, refer to the following child pages:
- **[RAG and Embeddings](#9.1)**: Covers vector databases, embedding models, and retrieval strategies.
- **[Agent Frameworks and API Integration](#9.2)**: Covers autonomous agents (OpenClaw, OpenCode), LangChain serving, and production API gateways.

## LLM Application Ecosystem

The repository bridges the gap between raw model inference and end-user applications. The following diagram maps the high-level application patterns to specific code entities and external services.

### Application Integration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input"]
        SystemPrompt["System Instructions"]
    end

    subgraph "Application Logic (Code Entity Space)"
        direction TB
        FastAPI["FastAPI App [llm-application/langchain/serve.py]"]
        Chain["LangChain Chain [llm-application/langchain/serve.py:22]"]
        Remote["RemoteRunnable [llm-application/langchain/tutorials/client.py:4]"]
    end

    subgraph "Integration Patterns"
        RAG["RAG Pipeline [llm-application/rag/embedding.md]"]
        Agent["Agents [llm-application/agent/OpenClaw.md]"]
        MaaS["Model-as-a-Service [llm-maas/OpenAI-ChatGPT.md]"]
    end

    UserQuery --> FastAPI
    SystemPrompt --> FastAPI
    FastAPI --> Chain
    Chain --> RAG
    Chain --> Agent
    Chain --> MaaS
    Remote --> FastAPI
```
Sources: [llm-application/langchain/serve.py](), [llm-application/langchain/tutorials/client.py](), [llm-application/agent/OpenClaw.md](), [llm-maas/OpenAI-ChatGPT.md]()

## Retrieval-Augmented Generation (RAG)

RAG is a primary application pattern used to provide LLMs with proprietary or real-time data. The core of this pattern is the **Text Embedding**, which converts text into fixed-dimensional vectors to preserve semantic information [llm-application/rag/embedding.md:2-4]().

### Embedding Generation Patterns
The repository explores several methods for extracting embeddings from Transformer-Encoder architectures:
*   **CLS Token**: Using the `[CLS]` vector directly [llm-application/rag/embedding.md:13]().
*   **Pooling**: Applying `mean pooling` or `max pooling` across all token representations [llm-application/rag/embedding.md:15]().
*   **MLP Transformation**: Processing pooled vectors through an MLP layer for task-specific refinement [llm-application/rag/embedding.md:16]().

For details on vector database integration (FAISS, Chroma) and hybrid retrieval, see **[RAG and Embeddings](#9.1)**.

Sources: [llm-application/rag/embedding.md]()

## Agent Frameworks and Orchestration

Beyond simple request-response cycles, the repository includes frameworks for building autonomous agents that can execute code and use tools.

*   **OpenClaw**: A framework for building LLM agents [llm-application/agent/OpenClaw.md:8]().
*   **OpenCode**: Specialized agents for code generation and execution tasks [llm-application/agent/OpenCode/README.md]().
*   **LangChain / LangServe**: The repository demonstrates serving LangChain chains using `FastAPI` [llm-application/langchain/serve.py:25-29]() and exposing them via `add_routes` [llm-application/langchain/serve.py:32-36]().

### LangChain Service Implementation
The implementation in `llm-application/langchain/serve.py` follows a standard pipeline:
1.  **Prompt Construction**: `ChatPromptTemplate` defines the persona [llm-application/langchain/serve.py:10-13]().
2.  **Chain Definition**: Using the pipe operator `|` to link the model and output parser [llm-application/langchain/serve.py:22]().
3.  **Deployment**: Exposing the chain at the `/chain` endpoint [llm-application/langchain/serve.py:35]().

For details on agentic loops and production-grade API gateways like Higress, see **[Agent Frameworks and API Integration](#9.2)**.

Sources: [llm-application/langchain/serve.py](), [llm-application/agent/OpenClaw.md]()

## Model-as-a-Service (MaaS) Integration

For applications relying on commercial providers, the repository provides reference implementations for OpenAI-compatible APIs.

### API Request Patterns
The repository demonstrates two primary interaction styles:
*   **Completions**: Legacy instruction-based generation [llm-maas/OpenAI-ChatGPT.md:21-29]().
*   **Chat Completions**: Modern role-based (system, user, assistant) interactions [llm-maas/OpenAI-ChatGPT.md:37-52]().

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant API as "OpenAI API [/v1/chat/completions]"
    participant Model as "GPT-3.5-Turbo"

    App->>API: POST { model, messages: [{role: "system", content: "..."}] }
    API->>Model: Token Generation
    Model-->>API: Completion Tokens
    API-->>App: JSON Response [llm-maas/OpenAI-ChatGPT.md:37]
```

Sources: [llm-maas/OpenAI-ChatGPT.md]()

## Summary Table of Application Components

| Category | Key Code Entities / Tools | File Reference |
| :--- | :--- | :--- |
| **Orchestration** | `ChatPromptTemplate`, `add_routes`, `RemoteRunnable` | [llm-application/langchain/serve.py](), [llm-application/langchain/tutorials/client.py]() |
| **Agents** | `OpenClaw`, `OpenCode` | [llm-application/agent/OpenClaw.md](), [llm-application/agent/OpenCode/README.md]() |
| **Retrieval** | `mean pooling`, `CLS token`, `Text embedding` | [llm-application/rag/embedding.md]() |
| **External APIs** | `/v1/chat/completions`, `gpt-3.5-turbo` | [llm-maas/OpenAI-ChatGPT.md]() |

For further exploration of how these applications are optimized for performance, see [Inference Systems](#3).

---

