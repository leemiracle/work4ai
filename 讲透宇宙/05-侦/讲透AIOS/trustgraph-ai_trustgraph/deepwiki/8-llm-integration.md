<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 8 LLM Integration · fetched 2026-11-16 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trustgraph-base/trustgraph/base/document_embeddings_query_service.py](trustgraph-base/trustgraph/base/document_embeddings_query_service.py)
- [trustgraph-base/trustgraph/base/dynamic_tool_service.py](trustgraph-base/trustgraph/base/dynamic_tool_service.py)
- [trustgraph-base/trustgraph/base/embeddings_service.py](trustgraph-base/trustgraph/base/embeddings_service.py)
- [trustgraph-base/trustgraph/base/flow.py](trustgraph-base/trustgraph/base/flow.py)
- [trustgraph-base/trustgraph/base/graph_embeddings_query_service.py](trustgraph-base/trustgraph/base/graph_embeddings_query_service.py)
- [trustgraph-base/trustgraph/base/llm_service.py](trustgraph-base/trustgraph/base/llm_service.py)
- [trustgraph-base/trustgraph/base/metrics.py](trustgraph-base/trustgraph/base/metrics.py)
- [trustgraph-base/trustgraph/base/receiver_pool.py](trustgraph-base/trustgraph/base/receiver_pool.py)
- [trustgraph-base/trustgraph/base/sender_pool.py](trustgraph-base/trustgraph/base/sender_pool.py)
- [trustgraph-base/trustgraph/base/tool_client.py](trustgraph-base/trustgraph/base/tool_client.py)
- [trustgraph-base/trustgraph/base/tool_service.py](trustgraph-base/trustgraph/base/tool_service.py)
- [trustgraph-base/trustgraph/base/triples_query_service.py](trustgraph-base/trustgraph/base/triples_query_service.py)
- [trustgraph-base/trustgraph/base/triples_store_service.py](trustgraph-base/trustgraph/base/triples_store_service.py)

</details>



TrustGraph's LLM integration layer provides a unified abstraction over diverse large language model providers. Through the core `LlmService` base class, TrustGraph normalizes requests across cloud-hosted APIs and self-hosted inference engines. The system manages message routing, token accounting, metrics instrumentation, streaming support, and error handling to provide a consistent interface to downstream components and agents [trustgraph-base/trustgraph/base/llm_service.py:47-206]().

This page offers a high-level overview of TrustGraph's multi-provider LLM architecture. Detailed, provider-specific, and implementation-focused information is available via the child pages:
- **[LLM Service Architecture](#8.1)** — Covers the `LlmService` base class design, key methods like `generate_content` and `generate_content_stream`, streaming support, error handling, and Prometheus-based metrics instrumentation.
- **[Cloud LLM Providers](#8.2)** — Details on cloud-hosted providers including OpenAI (and variants), Azure OpenAI, Google Vertex AI (Gemini and Claude), AWS Bedrock, Google AI Studio, Cohere, and Mistral.
- **[Self-Hosted LLM Providers](#8.3)** — Documentation of locally hosted or on-premise LLM integrations such as Ollama, Llamafile, LM Studio, Text Generation Inference (TGI), and vLLM.
- **[Prompt Management](#8.4)** — Explains prompt template definitions, the prompt-template service architecture, the `PromptManager` class for variable substitution, and prompts used by the agent system (including ReAct-style prompts).

---

## Architecture Overview

At runtime, each LLM provider integration operates as a subclass of `LlmService`, itself a `FlowProcessor`. These processors listen for `TextCompletionRequest` messages and issue `TextCompletionResponse` results asynchronously. They manage multiplexing concurrent requests and optionally support streaming responses for latency optimization [trustgraph-base/trustgraph/base/llm_service.py:47-206]().

The core lifecycle for a typical LLM request involves:
- Receiving a prompt and instruction context wrapped in a `TextCompletionRequest`.
- The `LlmService` dispatches this to either the `generate_content` or `generate_content_stream` method.
- Results — either a single completed string or a stream of incremental chunks — are sent back as `TextCompletionResponse` messages.

### Diagram: LLM Processing Lifecycle with Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt & System Instructions"]
        AssembledPrompt["Prompt Templates + Variables"]
    end

    subgraph "CodeEntitySpace"
        Req["TextCompletionRequest\n(schema in trustgraph-base/trustgraph/schema.py)"]
        Service["LlmService Class\n(trustgraph-base/trustgraph/base/llm_service.py:47-206)"]
        GenerateSync["generate_content() Method"]
        GenerateStream["generate_content_stream() Async Generator"]
        Resp["TextCompletionResponse\n(schema in trustgraph-base/trustgraph/schema.py)"]
    end

    UserPrompt --> AssembledPrompt
    AssembledPrompt --> Req
    Req --> Service
    Service --> GenerateSync
    Service --> GenerateStream
    GenerateSync --> Resp
    GenerateStream --> Resp
```

Sources: [trustgraph-base/trustgraph/base/llm_service.py:13-206]()

---

## Provider Integration Categories

TrustGraph's LLM architecture modularizes around the `LlmService` abstraction, supporting multiple provider types. These can be broadly categorized into cloud-based LLM APIs and self-hosted LLM inference engines. Each provider subclass implements the required methods to fulfill the interface contract, allowing seamless substitution or multi-provider orchestration [trustgraph-base/trustgraph/base/llm_service.py:47-53]().

### Diagram: Provider Abstraction and Dispatch Linking to Key Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CloudAPI["Cloud LLM Providers"]
        LocalInference["Self-Hosted LLM Providers"]
    end

    subgraph "CodeEntitySpace"
        Base["LlmService Base\n[trustgraph-base/trustgraph/base/llm_service.py:47-53]"]
        OpenAI["OpenAI Variants\n(trustgraph-flow/trustgraph/model/text_completion/openai/variants.py)"]
        AzureOpenAI["Azure OpenAI Handler\n(...)"]
        VertexAI["Vertex AI Integration\n(trustgraph-vertexai/trustgraph/model/text_completion/vertexai/llm.py)"]
        Bedrock["AWS Bedrock Integration\n(trustgraph-bedrock/trustgraph/model/text_completion/bedrock/llm.py)"]
        Ollama["Ollama Integration\n(...)"]
        Llamafile["Llamafile Integration\n(...)"]
        LMStudio["LM Studio Integration\n(...)"]
        TGI["Text Generation Inference (TGI)\n(...)"]
        vLLM["vLLM Integration\n(...)"]
    end

    Base --> OpenAI
    Base --> AzureOpenAI
    Base --> VertexAI
    Base --> Bedrock
    Base --> Ollama
    Base --> Llamafile
    Base --> LMStudio
    Base --> TGI
    Base --> vLLM

    OpenAI --> CloudAPI
    AzureOpenAI --> CloudAPI
    VertexAI --> CloudAPI
    Bedrock --> CloudAPI

    Ollama --> LocalInference
    Llamafile --> LocalInference
    LMStudio --> LocalInference
    TGI --> LocalInference
    vLLM --> LocalInference
```

Sources: [trustgraph-base/trustgraph/base/llm_service.py:47-53](), plus implicit references from provider packages

---

## Core Service Mechanics and Prompt Handling

The `LlmService` base class encapsulates core concurrency control, message consumption/production, error isolation, and detailed Prometheus metrics instrumentation. The metrics include duration histograms for completion times and model usage info to enable observability over LLM usage patterns [trustgraph-base/trustgraph/base/llm_service.py:55-100]().

Message flow for error handling ensures that exceptions from downstream LLM invocations are caught, logged, and responded to with a structured error schema to the caller, maintaining system resilience [trustgraph-base/trustgraph/base/llm_service.py:109-205]().

Prompt preparation in TrustGraph occurs prior to the LLM service call, using a dedicated prompt-template service and `PromptManager` to perform variable substitutions and context assembly. These prompt mechanisms ensure that LLM requests are well-formed with injected context such as agent state, conversation history, or workflow data.

For comprehensive understanding of these runtime prompt operations and template management, consult the prompt management documentation in [Prompt Management](#8.4) and the LLM service request/response lifecycle detailed in [LLM Service Architecture](#8.1).

---

## Summary and Next Steps

TrustGraph’s LLM Integration harnesses a powerful multi-provider framework enabling flexible deployment scenarios and extensible model support for both cloud-based and self-hosted large language models. Its design abstracts provider peculiarities behind a common service API, while maintaining efficiency and observability through well-instrumented async message processing.

To explore concrete implementations of LLM providers or delve deeper into important subsystems like streaming generation and template-based prompt expansion, please follow the links to the dedicated child pages:
- [LLM Service Architecture](#8.1)
- [Cloud LLM Providers](#8.2)
- [Self-Hosted LLM Providers](#8.3)
- [Prompt Management](#8.4)

---

Sources:  
- [trustgraph-base/trustgraph/base/llm_service.py:1-206]()  
- [trustgraph-base/trustgraph/base/flow.py:20-83]() (context on Flow)  
- Provider references implied by structure and package convention

---

