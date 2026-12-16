<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 7 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



This page provides an architectural overview of how Chainlit integrates with LLM frameworks and providers to capture observability data automatically. The integration layer transparently intercepts framework events, API calls, and tool invocations, mapping them into Chainlit's core `Step` [backend/chainlit/step.py:173-218]() and `Message` [backend/chainlit/message.py:202-210]() abstractions for visualization in the UI [frontend/src/components/chat/Messages/Message/Step.tsx:1-108]().

As a parent page, this section summarizes the available integrations and links to dedicated child pages for deep technical details.

## Integration Architecture

The integration subsystem bridges external frameworks and SDKs with Chainlit's core step and emitter systems.

```mermaid
graph TB
    subgraph "Application Space"
        OnMessage["@cl.on_message handler"]
    end
    
    subgraph "Integration Layer Code Entities"
        LCTracer["LangchainTracer<br/>backend/chainlit/langchain/callbacks.py"]
        LIHandler["LlamaIndexCallbackHandler<br/>backend/chainlit/llama_index/callbacks.py"]
        OpenAIInst["instrument_openai()<br/>backend/chainlit/openai/__init__.py"]
    end
    
    subgraph "External Frameworks & SDKs"
        LangChain["LangChain chains.invoke()"]
        LlamaIndex["LlamaIndex query_engine.query()"]
        OpenAI["OpenAI SDK chat.completions.create()"]
    end
    
    subgraph "Chainlit Core System"
        StepClass["Step<br/>backend/chainlit/step.py"]
        GenMeta["ChatGeneration<br/>backend/chainlit/langchain/callbacks.py"]
        Emitter["ChainlitEmitter<br/>backend/chainlit/emitter.py"]
    end
    
    OnMessage --> LangChain
    OnMessage --> LlamaIndex
    OnMessage --> OpenAI
    
    LangChain --> LCTracer
    LlamaIndex --> LIHandler
    OpenAI --> OpenAIInst
    
    LCTracer --> StepClass
    LIHandler --> StepClass
    OpenAIInst --> StepClass
    
    StepClass --> GenMeta
    StepClass --> Emitter
    Emitter --> UI["Frontend Step Component<br/>frontend/src/components/chat/Messages/Message/Step.tsx"]
```

**Diagram: Integration Architecture Mapping**

Sources: [backend/chainlit/langchain/callbacks.py:1-200](), [backend/chainlit/llama_index/callbacks.py:23-206](), [backend/chainlit/step.py:173-218](), [frontend/src/components/chat/Messages/Message/Step.tsx:1-108]()

---

## 7.1 LangChain Integration

Chainlit provides a native tracer (`LangchainTracer`) inheriting from LangChain's `AsyncBaseTracer` [backend/chainlit/langchain/callbacks.py:9](). It captures callbacks such as `on_llm_start`, `on_chain_start`, and `on_tool_start`, mapping them directly to Chainlit `Step` objects. It also features `FinalStreamHelper` [backend/chainlit/langchain/callbacks.py:22-93]() to parse answer prefixes (`answer_prefix_tokens`) [backend/chainlit/langchain/callbacks.py:43-45]() and isolate final answers from intermediate agent thoughts during LangChain Expression Language (LCEL) executions.

For complete details on event mapping, streaming helpers, and chain run filtering, see [LangChain Integration](#7.1).

Sources: [backend/chainlit/langchain/callbacks.py:1-93]()

---

## 7.2 LlamaIndex Integration

The `LlamaIndexCallbackHandler` extends LlamaIndex's `TokenCountingHandler` [backend/chainlit/llama_index/callbacks.py:23]() to track framework execution stages like `CBEventType.LLM`, `CBEventType.RETRIEVE`, and `CBEventType.QUERY` [backend/chainlit/llama_index/callbacks.py:14-20](). Retrieved nodes (`NodeWithScore`) are automatically extracted and translated into sidebar `Text` elements attached to the corresponding step [backend/chainlit/llama_index/callbacks.py:111-145]().

For detailed information on callback event handling and node rendering, see [LlamaIndex Integration](#7.2).

Sources: [backend/chainlit/llama_index/callbacks.py:23-145]()

---

## 7.3 Direct LLM Instrumentation

For direct API usage without heavy orchestrators, Chainlit provides helper wrappers such as `instrument_openai()` and `instrument_mistralai()`. These functions intercept client SDK calls to record request payloads, token counts, latency, and response generation text, automatically packaging them into `Step` objects of type `llm`.

For configuration parameters and implementation specifics, see [Direct LLM Instrumentation](#7.3).

Sources: [backend/chainlit/step.py:79-171]()

---

## 7.4 Generation Metadata

LLM calls tracked across all integrations populate standardized generation metadata classes, specifically `ChatGeneration` and `CompletionGeneration` [backend/chainlit/langchain/callbacks.py:11](). These store structured role-based message inputs, model names, token counts, and timing metrics like time-to-first-token (`tt_first_token`) [backend/chainlit/langchain/callbacks.py:98]().

For full schema definitions and metadata attributes, see [Generation Metadata](#7.4).

Sources: [backend/chainlit/langchain/callbacks.py:94-116](), [backend/chainlit/llama_index/callbacks.py:175-185]()

---

## 7.5 Semantic Kernel Integration

Semantic Kernel interactions are observed via `SemanticKernelFilter`, which intercepts Microsoft Semantic Kernel function and kernel invocations. It wraps kernel execution steps as Chainlit `Step` items, allowing developers to filter out unwanted utility functions and integrate custom plugins seamlessly.

For configuration options and filter usage, see [Semantic Kernel Integration](#7.5).

Sources: [backend/chainlit/step.py:173-218]()

---

