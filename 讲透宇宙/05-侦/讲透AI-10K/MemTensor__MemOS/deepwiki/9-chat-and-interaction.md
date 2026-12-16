<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 9 Chat and Interaction · fetched 2026-11-19 -->

# Chat and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)

</details>



This document covers the chat and interaction system in MemOS, including chat handlers, prompt engineering, memory-augmented response generation, and streaming protocols. For information about memory search mechanisms, see [Memory Search and Retrieval](#6.3). For API endpoint specifications, see [REST API Endpoints](#5.1).

## Purpose and Scope

The Chat and Interaction system orchestrates memory-augmented conversations between users and the MemOS system. It handles:
- Memory search and retrieval for context via `SearchHandler` [src/memos/api/handlers/chat_handler.py:82-87]().
- Prompt construction with memory references and bilingual support [src/memos/templates/mos_prompts.py:65-106]().
- LLM interaction for response generation via `chat_llms` [src/memos/api/handlers/chat_handler.py:186-191]().
- Streaming and non-streaming response delivery via `StreamingResponse` [src/memos/api/handlers/chat_handler.py:20-21]().
- Internet search integration using BochaAI, Xinyu, or Google APIs [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-26]().
- Post-chat memory addition via `AddHandler` [src/memos/api/handlers/chat_handler.py:88-91]().

The system supports multiple chat modes (standard, playground, business) and provides bilingual prompt templates with strict citation protocols to reduce hallucination.

## Chat Handler Architecture

The chat system is implemented through handler classes that compose search and memory operations.

### Chat System Component Interaction
```mermaid
graph TB
    subgraph "Handler Layer"
        ChatHandler["ChatHandler"]
        SearchHandler["SearchHandler"]
        AddHandler["AddHandler"]
    end
    
    subgraph "Dependencies"
        HandlerDeps["HandlerDependencies"]
        ChatLLMs["chat_llms: dict"]
        MemReader["mem_reader"]
        MemScheduler["mem_scheduler"]
        NaiveMemCube["naive_mem_cube"]
    end
    
    subgraph "Chat Methods"
        HandleComplete["handle_chat_complete()"]
        HandleStream["handle_chat_stream()"]
        HandlePlayground["handle_chat_stream_playground()"]
        HandleBusiness["handle_chat_stream_for_business_user()"]
    end
    
    subgraph "Internal Methods"
        FilterMemories["_filter_memories_by_threshold()"]
        BuildPrompt["_build_system_prompt()"]
        BuildEnhancePrompt["_build_enhance_system_prompt()"]
        StartAdd["_start_add_to_memory()"]
        SendScheduler["_send_message_to_scheduler()"]
    end
    
    ChatHandler --> SearchHandler
    ChatHandler --> AddHandler
    ChatHandler --> HandlerDeps
    
    HandlerDeps --> ChatLLMs
    HandlerDeps --> MemReader
    HandlerDeps --> MemScheduler
    HandlerDeps --> NaiveMemCube
    
    ChatHandler --> HandleComplete
    ChatHandler --> HandleStream
    ChatHandler --> HandlePlayground
    ChatHandler --> HandleBusiness
    
    HandleComplete --> FilterMemories
    HandleComplete --> BuildPrompt
    HandleComplete --> StartAdd
    HandleComplete --> SendScheduler
    
    HandleStream --> FilterMemories
    HandleStream --> BuildPrompt
    
    HandlePlayground --> BuildEnhancePrompt
    HandlePlayground --> FilterMemories
```

**Sources:** [src/memos/api/handlers/chat_handler.py:51-104]()

The `ChatHandler` class composes `SearchHandler` for memory retrieval and `AddHandler` for post-chat memory storage [src/memos/api/handlers/chat_handler.py:81-96](). It receives dependencies via dependency injection including LLM instances, memory reader, scheduler, and memory cubes [src/memos/api/handlers/chat_handler.py:59-78]().

## Chat Modes and Request Types

MemOS supports multiple chat modes optimized for different use cases:

| Mode | Request Model | Endpoint | Streaming | Features |
|------|---------------|----------|-----------|----------|
| **Complete** | `APIChatCompleteRequest` | `/product/chat/complete` | No | Non-streaming complete response with reasoning extraction [src/memos/api/handlers/chat_handler.py:105-193]() |
| **Stream** | `ChatRequest` | `/product/chat` | SSE | Server-sent events streaming for real-time responses [src/memos/api/handlers/chat_handler.py:237-420]() |
| **Playground** | `ChatPlaygroundRequest` | `/product/chat/playground` | SSE | Enhanced with deep search, reference processing, suggestions [src/memos/api/handlers/chat_handler.py:422-772]() |
| **Business** | `ChatBusinessRequest` | `/product/chat/business` | SSE | Business key authentication, configurable search [src/memos/api/handlers/chat_handler.py:774-896]() |

**Sources:** [src/memos/api/product_models.py:23-30](), [src/memos/api/handlers/chat_handler.py:105-896]()

## Chat Processing Flow

### Chat Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant API as "FastAPI Router"
    participant ChatHandler as "ChatHandler"
    participant SearchHandler as "SearchHandler"
    participant MemCube as "GeneralMemCube"
    participant LLM as "Chat LLM"
    participant AddHandler as "AddHandler"
    participant Scheduler as "GeneralScheduler"
    
    User->>API: POST /product/chat/complete<br/>{query, user_id, readable_cube_ids}
    API->>ChatHandler: handle_chat_complete(chat_req)
    
    Note over ChatHandler: Step 1: Search Memories
    ChatHandler->>SearchHandler: handle_search_memories(search_req)
    SearchHandler->>MemCube: search(query, top_k, mode)
    MemCube-->>SearchHandler: memories + pref_string
    SearchHandler-->>ChatHandler: search_response
    
    Note over ChatHandler: Step 2: Filter & Build Prompt
    ChatHandler->>ChatHandler: _filter_memories_by_threshold(memories, 0.5)
    ChatHandler->>ChatHandler: _build_system_prompt(query, memories, pref_string)
    
    Note over ChatHandler: Step 3: Generate Response
    ChatHandler->>LLM: generate(system_prompt + history + query)
    LLM-->>ChatHandler: response (with reasoning)
    
    Note over ChatHandler: Step 4: Post-Processing
    ChatHandler->>AddHandler: handle_add(query, response)
    ChatHandler->>Scheduler: submit_messages(QUERY_TASK, ANSWER_TASK)
    ChatHandler-->>API: response_dict
    API-->>User: JSON Response
```

**Sources:** [src/memos/api/handlers/chat_handler.py:105-236](), [src/memos/mem_scheduler/schemas/task_schemas.py:38-42]()

## Reasoning and Citation System

### Reasoning Extraction
The system extracts reasoning from models that use `<think>` tags via regex [src/memos/api/handlers/chat_handler.py:220-224](). This allows the system to track the LLM's reasoning process and present clean responses to users.

### Reference Processing in Streaming
In playground mode, references are processed incrementally to ensure complete `[id:memId]` tags using `process_streaming_references_complete` [src/memos/mem_os/utils/reference_utils.py:35-36](). This prevents broken references from being sent in stream chunks [src/memos/api/handlers/chat_handler.py:664-671]().

## Prompt System

The system uses specialized templates for different chat scenarios:
- **Base Prompt**: `MEMOS_PRODUCT_BASE_PROMPT` defines the role of Little M🧚, mission, values, and strict hallucination control protocols [src/memos/templates/mos_prompts.py:65-106]().
- **Decomposition**: `COT_DECOMPOSE_PROMPT` helps break complex queries into sub-questions [src/memos/templates/mos_prompts.py:1-24]().
- **Synthesis**: `SYNTHESIS_PROMPT` integrates information from multiple sources into a comprehensive answer [src/memos/templates/mos_prompts.py:52-63]().
- **Task Parsing**: `TASK_PARSE_PROMPT` extracts keys, tags, and goal types for search optimization [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:2-33]().

For details, see [Prompt System](#9.2).

## Internet Search Integration

MemOS integrates external knowledge through specialized search retrievers managed by `InternetRetrieverFactory` [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-26]():
- **BochaAI**: `BochaAISearchRetriever` uses `BochaAISearchAPI` to fetch web and AI-driven search results, converting them into `TextualMemoryItem` objects [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:132-161]().
- **Xinyu**: `XinyuSearchRetriever` provides similar capabilities using the Xinyu search engine interface [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:114-134]().
- **Google**: `InternetGoogleRetriever` implements Google Custom Search API integration [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:107-132]().
- **Tavily**: `InternetTavilyRetriever` provides advanced search depth options [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:86-93]().

For details, see [Internet Search Integration](#9.3).

## Playground and Advanced Modes

The playground mode provides a feature-rich interface for testing and debugging:
- **Deep Search**: Automatically decomposes queries and performs iterative retrieval.
- **Timing Metrics**: Tracks and returns duration for search and LLM generation [src/memos/api/handlers/chat_handler.py:734-738]().
- **Suggestions**: Generates contextual follow-up questions using `FURTHER_SUGGESTION_PROMPT` [src/memos/templates/mos_prompts.py:45-47]().

For details, see [Playground and Advanced Modes](#9.4).

## Scheduler Integration

Chat operations emit scheduler messages for monitoring and post-processing:
- `QUERY_TASK_LABEL`: Sent when a user query is received [src/memos/mem_scheduler/schemas/task_schemas.py:41]().
- `ANSWER_TASK_LABEL`: Sent when an assistant response is generated [src/memos/mem_scheduler/schemas/task_schemas.py:40]().

These tasks are submitted to the `GeneralScheduler` to track memory helpfulness and system performance [src/memos/api/handlers/chat_handler.py:282-287]().

**Sources:** [src/memos/api/handlers/chat_handler.py:282-287, 712-714](), [src/memos/mem_scheduler/schemas/task_schemas.py:38-42](), [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-96]()

---

