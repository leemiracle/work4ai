<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 4 Chat and Conversation System · fetched 2026-11-19 -->

# Chat and Conversation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/components/chat-persistence.md](.agents/feature-map/components/chat-persistence.md)
- [backend/onyx/chat/chat_utils.py](backend/onyx/chat/chat_utils.py)
- [backend/onyx/chat/emitter.py](backend/onyx/chat/emitter.py)
- [backend/onyx/chat/models.py](backend/onyx/chat/models.py)
- [backend/onyx/chat/process_message.py](backend/onyx/chat/process_message.py)
- [backend/onyx/context/search/models.py](backend/onyx/context/search/models.py)
- [backend/onyx/context/search/pipeline.py](backend/onyx/context/search/pipeline.py)
- [backend/onyx/db/chat.py](backend/onyx/db/chat.py)
- [backend/onyx/db/chat_response.py](backend/onyx/db/chat_response.py)
- [backend/onyx/server/query_and_chat/chat_backend.py](backend/onyx/server/query_and_chat/chat_backend.py)
- [backend/onyx/server/query_and_chat/models.py](backend/onyx/server/query_and_chat/models.py)
- [backend/onyx/tools/models.py](backend/onyx/tools/models.py)
- [backend/onyx/tools/tool_constructor.py](backend/onyx/tools/tool_constructor.py)
- [backend/onyx/tools/tool_implementations/images/image_generation_tool.py](backend/onyx/tools/tool_implementations/images/image_generation_tool.py)
- [backend/onyx/tools/tool_implementations/images/models.py](backend/onyx/tools/tool_implementations/images/models.py)
- [backend/onyx/tools/tool_implementations/open_url/open_url_tool.py](backend/onyx/tools/tool_implementations/open_url/open_url_tool.py)
- [backend/onyx/tools/tool_implementations/python/python_tool.py](backend/onyx/tools/tool_implementations/python/python_tool.py)
- [backend/onyx/tools/tool_implementations/search/search_tool.py](backend/onyx/tools/tool_implementations/search/search_tool.py)
- [backend/onyx/tools/tool_implementations/web_search/web_search_tool.py](backend/onyx/tools/tool_implementations/web_search/web_search_tool.py)
- [backend/tests/external_dependency_unit/tools/test_python_tool.py](backend/tests/external_dependency_unit/tools/test_python_tool.py)
- [backend/tests/unit/onyx/chat/test_multi_model_streaming.py](backend/tests/unit/onyx/chat/test_multi_model_streaming.py)
- [backend/tests/unit/onyx/server/query_and_chat/test_query_and_chat_chat_utils.py](backend/tests/unit/onyx/server/query_and_chat/test_query_and_chat_chat_utils.py)
- [backend/tests/unit/onyx/tools/test_coding_agent_loop.py](backend/tests/unit/onyx/tools/test_coding_agent_loop.py)
- [backend/tests/unit/onyx/tools/test_image_generation_reference_resolution.py](backend/tests/unit/onyx/tools/test_image_generation_reference_resolution.py)
- [backend/tests/unit/onyx/tools/tool_implementations/python/test_python_tool_upload_cache.py](backend/tests/unit/onyx/tools/tool_implementations/python/test_python_tool_upload_cache.py)
- [backend/tests/unit/onyx/utils/test_query_tool_usage.py](backend/tests/unit/onyx/utils/test_query_tool_usage.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the chat and conversation system in Onyx, which manages user-assistant interactions from the frontend interface down to backend LLM orchestration, multi-turn tool execution, retrieval, and persistent storage. 

As a parent page, this section introduces core architectural components and links to dedicated child pages for deep technical details:
- [Chat Architecture and Data Models](#4.1) — Covers `ChatSession`, `ChatMessage`, `ToolCall` models, message tree structures, branching, and regeneration.
- [Message Processing Flow](#4.2) — Covers the message processing pipeline, `run_llm_loop` orchestration, and state management.
- [Chat Frontend Interface](#4.3) — Covers Next.js UI components, application pages, streaming packet handling, and controller hooks.
- [Retrieval and Citations](#4.4) — Covers document retrieval via `SearchTool`, citation tracking, context file extraction, and search integration.
- [Deep Research Mode](#4.5) — Covers `run_deep_research_llm_loop`, clarification stages, research planning, and report synthesis.

Sources: [backend/onyx/chat/process_message.py:1-50](), [backend/onyx/server/query_and_chat/chat_backend.py:1-40]()

---

## 4.1 Chat Architecture and Data Models

The chat persistence layer relies on relational database models defined in SQLAlchemy to maintain conversation histories, message dependency trees, and tool invocation metadata. Conversations are anchored by a `ChatSession` container, while individual turns form a directed tree structure via `parent_message_id` and `latest_child_id` fields on `ChatMessage` entities [backend/onyx/db/models.py:18-38](). This structure supports message branching and regeneration flows [backend/onyx/chat/chat_utils.py:30-35]().

For detailed data schemas, message tree traversal algorithms, and branching mechanics, see [Chat Architecture and Data Models](#4.1).

Title: "Natural Language Chat Request to Code Entities"
```mermaid
graph TD
    UserPrompt[""User Natural Language Prompt""] --> SendMessageRequest[""SendMessageRequest (backend/onyx/server/query_and_chat/models.py)""]
    SendMessageRequest --> CreateSession[""create_chat_session_from_request (backend/onyx/chat/chat_utils.py)""]
    CreateSession --> ChatSessionModel[""ChatSession DB Model (backend/onyx/db/models.py)""]
    ChatSessionModel --> ChatMessageTree[""ChatMessage Tree (backend/onyx/db/chat.py)""]
```
Sources: [backend/onyx/server/query_and_chat/models.py:107-141](), [backend/onyx/chat/chat_utils.py:86-105](), [backend/onyx/db/chat.py:101-150]()

---

## 4.2 Message Processing Flow

Incoming requests to `POST /chat/send-chat-message` are handled by FastAPI route handlers in `backend/onyx/server/query_and_chat/chat_backend.py`, which delegate streaming generation to pipeline orchestrators such as `handle_stream_message_objects` in `backend/onyx/chat/process_message.py`. The core execution loop is driven by `run_llm_loop`, which manages conversation context history construction, invokes `run_llm_step` for token generation, and evaluates tool calls iteratively [backend/onyx/chat/llm_loop.py:50-90]().

For detailed breakdowns of the execution pipeline, history budgeting, and tool loop termination conditions, see [Message Processing Flow](#4.2).

Title: "HTTP Routing to LLM Orchestration Loop"
```mermaid
graph LR
    HTTPRoute[""POST /chat/send-chat-message (chat_backend.py)""] --> ProcessPipeline[""handle_stream_message_objects (process_message.py)""]
    ProcessPipeline --> LLMLoop[""run_llm_loop (llm_loop.py)""]
    LLMLoop --> LLMStep[""run_llm_step (llm_step.py)""]
    LLMStep --> ToolRunner[""run_tool_calls (tool_runner.py)""]
```
Sources: [backend/onyx/server/query_and_chat/chat_backend.py:10-20](), [backend/onyx/chat/process_message.py:40-50]()

---

## 4.3 Chat Frontend Interface

The chat interface is built using Next.js and React, centered around application pages (`AppPage`) and specialized controller hooks like `useChatController`. It ingests Server-Sent Events (SSE) streaming packets, parsing payloads such as `AgentResponseDelta`, `ReasoningDelta`, and `ToolCallKickoff` to render real-time UI updates, markdown responses, and loading indicators [backend/onyx/server/query_and_chat/streaming_models.py:128-136]().

For component hierarchies, state management hooks, and streaming packet handling logic, see [Chat Frontend Interface](#4.3).

Sources: [backend/onyx/server/query_and_chat/streaming_models.py:128-136]()

---

## 4.4 Retrieval and Citations

Onyx integrates document retrieval directly into the conversation loop via the `SearchTool` implementation [backend/onyx/tools/tool_implementations/search/search_tool.py:1-35](). The tool generates semantic and keyword queries, runs hybrid search via `search_pipeline`, merges adjacent chunks into inference sections via `merge_individual_chunks`, and feeds context back into the LLM [backend/onyx/context/search/pipeline.py:140-150](). The `DynamicCitationProcessor` tracks references to retrieved documents during generation [backend/onyx/chat/citation_processor.py:1-20]().

For details on hybrid search weighting, chunk expansion, context injection, and citation parsing, see [Retrieval and Citations](#4.4).

Sources: [backend/onyx/tools/tool_implementations/search/search_tool.py:1-35](), [backend/onyx/context/search/pipeline.py:140-150](), [backend/onyx/chat/citation_processor.py:1-20]()

---

## 4.5 Deep Research Mode

For complex queries requiring multi-step investigation, Onyx provides a deep research mode orchestrated by `run_deep_research_llm_loop` [backend/onyx/deep_research/dr_loop.py:90-120](). This mode executes a clarification phase, generates structured research plans, invokes the `research_agent` subsystem for recursive tool-calling and intermediate report generation, and finally synthesizes a comprehensive final report [backend/onyx/tools/fake_tools/research_agent.py:100-150]().

For orchestration steps, agent timeout configurations, and intermediate report generation routines, see [Deep Research Mode](#4.5).

Sources: [backend/onyx/deep_research/dr_loop.py:90-120](), [backend/onyx/tools/fake_tools/research_agent.py:100-150]()

---

