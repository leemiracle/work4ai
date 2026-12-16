<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 4 LLM and RAG Pipelines · fetched 2026-11-19 -->

# LLM and RAG Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/txtai/api/routers/llm.py](src/python/txtai/api/routers/llm.py)
- [src/python/txtai/api/routers/rag.py](src/python/txtai/api/routers/rag.py)
- [src/python/txtai/pipeline/llm/generation.py](src/python/txtai/pipeline/llm/generation.py)
- [src/python/txtai/pipeline/llm/huggingface.py](src/python/txtai/pipeline/llm/huggingface.py)
- [src/python/txtai/pipeline/llm/litellm.py](src/python/txtai/pipeline/llm/litellm.py)
- [src/python/txtai/pipeline/llm/llama.py](src/python/txtai/pipeline/llm/llama.py)
- [src/python/txtai/pipeline/llm/llm.py](src/python/txtai/pipeline/llm/llm.py)
- [src/python/txtai/pipeline/llm/rag.py](src/python/txtai/pipeline/llm/rag.py)
- [test/python/testpipeline/testllm/testllama.py](test/python/testpipeline/testllm/testllama.py)
- [test/python/testpipeline/testllm/testllm.py](test/python/testpipeline/testllm/testllm.py)

</details>



## Purpose and Scope

This document covers the Large Language Model (LLM) and Retrieval Augmented Generation (RAG) pipeline implementations in txtai. These pipelines enable text generation with language models and knowledge-grounded question answering through vector search integration.

The LLM pipeline provides a unified interface for running inference across multiple frameworks (Hugging Face Transformers, llama.cpp, and LiteLLM API services). The RAG pipeline combines embeddings-based retrieval with LLM generation to reduce hallucinations and provide verifiable citations.

- For details on the unified LLM interface and framework detection, see [LLM Pipeline](#4.1).
- For details on the retrieval-generation loop and context building, see [RAG Pipeline](#4.2).
- For details on specific backend integrations (GGUF, APIs, etc.), see [Model Backends](#4.3).
- For details on prompt templates and chat formatting, see [Prompt Engineering](#4.4).

## LLM Pipeline Architecture

The `LLM` class [src/python/txtai/pipeline/llm/llm.py:15-89]() acts as a high-level wrapper that delegates generation tasks to a specific backend via the `GenerationFactory` [src/python/txtai/pipeline/llm/factory.py](). It supports string prompts, chat message lists, and streaming outputs.

### Framework Detection and Factory Pattern

The pipeline automatically detects the appropriate inference framework based on the model path or an explicit `method` parameter.

```mermaid
graph TB
    Input["Model Path / Method String"]
    Factory["GenerationFactory.create"]
    
    subgraph "Logic: GenerationFactory.method"
        CheckGGUF["LlamaCpp.ismodel?<br/>(ends with .gguf)"]
        CheckLite["LiteLLM.ismodel?<br/>(API provider prefix)"]
        CheckCustom["Is dotted path?<br/>(Custom Class)"]
        Default["Default: 'transformers'"]
    end
    
    subgraph "Code Entities: Backends"
        HFGen["HFGeneration<br/>(Hugging Face)"]
        LlamaCpp["LlamaCpp<br/>(llama.cpp/GGUF)"]
        LiteLLM["LiteLLM<br/>(External APIs)"]
    end
    
    Input --> Factory
    Factory --> CheckGGUF
    Factory --> CheckLite
    Factory --> CheckCustom
    Factory --> Default
    
    CheckGGUF -->|"True"| LlamaCpp
    CheckLite -->|"True"| LiteLLM
    CheckCustom -->|"True"| HFGen
    Default --> HFGen
```

**Sources:** [src/python/txtai/pipeline/llm/llm.py:15-40](), [src/python/txtai/pipeline/llm/llama.py:25-38](), [src/python/txtai/pipeline/llm/litellm.py:23-48]()

## RAG Pipeline Architecture

The `RAG` pipeline [src/python/txtai/pipeline/llm/rag.py:16-176]() implements the "Retrieval Augmented Generation" pattern. It joins a similarity instance (usually an `Embeddings` database) with a generative model.

### The RAG Lifecycle

The `RAG.__call__` method [src/python/txtai/pipeline/llm/rag.py:93-145]() orchestrates the flow from query to answer:

1.  **Retrieval**: Calls `self.query()` to find the top-N matches from the `similarity` instance.
2.  **Context Assembly**: Joins the retrieved text snippets using a `separator` [src/python/txtai/pipeline/llm/rag.py:132-132]().
3.  **Generation**: Formats the question and context into a prompt using a `template` and passes it to the underlying `LLM` or `Questions` model [src/python/txtai/pipeline/llm/rag.py:142-142]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'What is txtai?'"]
        FinalAnswer["'txtai is an AI... [1]'"]
    end

    subgraph "Code Entity Space"
        RAGCall["RAG.__call__"]
        SimSearch["Embeddings.search"]
        ContextBuild["RAG.query results"]
        GenCall["LLM.__call__"]
    end

    UserQuery --> RAGCall
    RAGCall --> SimSearch
    SimSearch --> ContextBuild
    ContextBuild --> GenCall
    GenCall --> FinalAnswer
```

**Sources:** [src/python/txtai/pipeline/llm/rag.py:93-145](), [src/python/txtai/pipeline/llm/rag.py:16-61]()

## Model Backend Implementations

txtai supports diverse backends through specialized `Generation` subclasses:

| Backend Class | Implementation | Key Capability |
| :--- | :--- | :--- |
| `HFGeneration` | `transformers` | Local execution of HF Hub models; supports Vision (Qwen2VL) [src/python/txtai/pipeline/llm/huggingface.py:16-36]() |
| `LlamaCpp` | `llama-cpp-python` | High-performance CPU/GPU inference for GGUF files [src/python/txtai/pipeline/llm/llama.py:20-50]() |
| `LiteLLM` | `litellm` | Integration with 100+ LLM APIs (OpenAI, Anthropic, etc.) [src/python/txtai/pipeline/llm/litellm.py:18-91]() |

**Sources:** [src/python/txtai/pipeline/llm/huggingface.py:16-36](), [src/python/txtai/pipeline/llm/llama.py:20-50](), [src/python/txtai/pipeline/llm/litellm.py:18-91]()

## Prompt Engineering and Formatting

The `Generation` base class [src/python/txtai/pipeline/llm/generation.py:10-203]() provides unified logic for prompt construction and response cleaning.

### Input Formats and Chat Templates
The pipeline handles conversion of raw strings into chat-formatted messages if the model supports it.
- **Auto-detection**: If `defaultrole="auto"`, the pipeline checks if the model `ischat()` and wraps the string in a `user` role dictionary [src/python/txtai/pipeline/llm/generation.py:90-120]().
- **Thinking Tags**: Supports stripping `` tags via the `stripthink` parameter [src/python/txtai/pipeline/llm/generation.py:187-201]().

### Template Substitution
The `TemplateFormatter` [src/python/txtai/pipeline/llm/generation.py:53-56]() is used to inject user text into pre-defined prompt templates before sending them to the model backend.

**Sources:** [src/python/txtai/pipeline/llm/generation.py:29-68](), [src/python/txtai/pipeline/llm/generation.py:90-120](), [src/python/txtai/pipeline/llm/generation.py:187-201]()

## API Integration

LLM and RAG capabilities are exposed via dedicated FastAPI routers:
- **LLM Router**: Endpoints at `/llm` and `/batchllm` [src/python/txtai/api/routers/llm.py:16-71]().
- **RAG Router**: Endpoints at `/rag` and `/batchrag` [src/python/txtai/api/routers/rag.py:16-71]().

Both routers support standard and `StreamingResponse` outputs depending on the `stream` parameter.

**Sources:** [src/python/txtai/api/routers/llm.py:1-71](), [src/python/txtai/api/routers/rag.py:1-71]()

---

