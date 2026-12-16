<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fern/docs.yml](fern/docs.yml)
- [fern/docs/pages/api-reference/api-reference.mdx](fern/docs/pages/api-reference/api-reference.mdx)
- [fern/docs/pages/api-reference/sdks.mdx](fern/docs/pages/api-reference/sdks.mdx)
- [fern/docs/pages/providers/api-route.mdx](fern/docs/pages/providers/api-route.mdx)
- [fern/docs/pages/providers/cheaperinference.mdx](fern/docs/pages/providers/cheaperinference.mdx)
- [fern/docs/pages/providers/daoxe.mdx](fern/docs/pages/providers/daoxe.mdx)
- [fern/docs/pages/providers/opper.mdx](fern/docs/pages/providers/opper.mdx)
- [fern/docs/pages/providers/orcarouter.mdx](fern/docs/pages/providers/orcarouter.mdx)
- [fern/docs/pages/providers/overview.mdx](fern/docs/pages/providers/overview.mdx)
- [private_gpt/components/chat/processors/chat_history/memory/tldr_processor.py](private_gpt/components/chat/processors/chat_history/memory/tldr_processor.py)
- [private_gpt/components/engines/chat/event_channel.py](private_gpt/components/engines/chat/event_channel.py)
- [private_gpt/components/ingest/parse_component.py](private_gpt/components/ingest/parse_component.py)
- [private_gpt/launcher.py](private_gpt/launcher.py)

</details>



PrivateGPT is an open-source API layer designed to bridge local or cloud OpenAI-compatible inference servers with production-ready AI application architectures [README.md:1-18](). Rather than running models directly, PrivateGPT acts as an orchestration and serving layer that exposes a Claude-compatible REST API (`/v1/messages`, `/v1/models`, etc.) while natively integrating Retrieval-Augmented Generation (RAG), a comprehensive tool execution pipeline, and a flexible skill framework [README.md:18-46](). 

The system allows developers to build private, agentic AI solutions utilizing local hardware or flexible cloud gateways [fern/docs/pages/providers/overview.mdx:1-13]() without reinventing backend primitives like document parsing, vector indexing, or stream serialization.

### High-Level Architecture

The following diagram illustrates how external clients, the FastAPI application surface, and downstream inference or storage entities interact within the PrivateGPT ecosystem:

```mermaid
graph TD
    subgraph "Client Space"
        Client["ClientSDKOrApp"]
        UI["WorkbenchUI"]
    end
    
    subgraph "PrivateGPT API Layer [private_gpt/launcher.py:130-307]"
        Router["FastAPIRouter [private_gpt/launcher.py:38-54]"]
        InjectorContainer["InjectorContainer [private_gpt/di.py]"]
        ParseComp["ParseComponent [private_gpt/components/ingest/parse_component.py:72-78]"]
    end
    
    subgraph "Inference & Storage"
        InferenceServer["OpenAICompatibleServer"]
        VectorDatabase["VectorStore"]
    end

    Client -->|"Claude API /v1/messages"| Router
    UI -->|"Workbench /ui"| Router
    Router --> InjectorContainer
    InjectorContainer --> ParseComp
    ParseComp --> VectorDatabase
    Router --> InferenceServer
```

Sources: [README.md:18-46](), [private_gpt/launcher.py:38-54](), [private_gpt/launcher.py:130-306](), [private_gpt/components/ingest/parse_component.py:72-78]()

---

## 1.1. Getting Started & Installation

PrivateGPT can be installed via package managers, Docker containers, or source management using `uv` [README.md:49-105](). Running the system requires a running OpenAI-compatible inference endpoint (such as Ollama, vLLM, or llama.cpp) configured via environment variables like `OPENAI_API_BASE` and `OPENAI_EMBEDDING_API_BASE` [README.md:53-104](). 

The installation options cater to diverse deployment targets, ranging from local developer laptops utilizing Homebrew or Python toolchains to containerized production pods. For complete installation instructions, required environment variables, quickstart guides, and Makefile development targets, see [Getting Started & Installation](#1.1).

Sources: [README.md:49-105](), [fern/docs.yml:41-52]()

---

## 1.2. Application Bootstrap & Dependency Injection

The application bootstrap sequence initializes the global environment, loads configuration profiles, runs database migrations, and assembles the FastAPI web server [private_gpt/launcher.py:123-168](). Dependency injection is handled centrally using the `injector` library, managing singleop component lifecycles across routers, engines, and storage layers [private_gpt/launcher.py:85-97](). 

Eager loading mechanisms ensure that critical components are initialized at startup, reducing first-request latency [private_gpt/launcher.py:163-164](). For details on `main.py`, `launcher.py`, `di.py`, `initialize.py`, eager loading strategies, FastAPI app assembly, and injector scopes, see [Application Bootstrap & Dependency Injection](#1.2).

Sources: [private_gpt/launcher.py:85-168](), [fern/docs.yml:50-52]()

---

## 1.3. Configuration & Settings

Configuration is structured around hierarchical YAML files (such as `settings.yaml` and model profiles) combined with Pydantic-based settings models that support runtime validation and environment variable overrides [fern/docs/pages/providers/overview.mdx:105-116](). 

This architecture allows seamless switching between local development settings, test/mock profiles, and production-hardened configurations. For schema specifications, settings loader mechanics, environment override patterns, and test mock configurations, see [Configuration & Settings](#1.3).

Sources: [fern/docs.yml:53-64](), [fern/docs/pages/providers/overview.mdx:105-116]()

---

