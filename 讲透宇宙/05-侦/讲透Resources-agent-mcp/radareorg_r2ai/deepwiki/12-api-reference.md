<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 12 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile](src/Makefile)
- [src/README.md](src/README.md)
- [src/anthropic.c](src/anthropic.c)
- [src/apikeys.c](src/apikeys.c)
- [src/auto.c](src/auto.c)
- [src/llm.c](src/llm.c)
- [src/main.c](src/main.c)
- [src/markdown.c](src/markdown.c)
- [src/messages.c](src/messages.c)
- [src/openai.c](src/openai.c)
- [src/r2ai.1](src/r2ai.1)
- [src/r2ai.c](src/r2ai.c)
- [src/r2ai.h](src/r2ai.h)
- [src/r2ai_priv.h](src/r2ai_priv.h)
- [src/tools.c](src/tools.c)
- [src/wizard.c](src/wizard.c)

</details>



This document provides a comprehensive reference for developers working with r2ai's internal APIs. It covers the core data structures, function interfaces, and architectural patterns used throughout the codebase.

For detailed information about specific API subsystems, see:
- **Core Plugin API**: [Core Plugin API](#12.1) — Plugin lifecycle, state management, and command interface
- **Messages API**: [Messages API](#12.2) — Message construction and conversation management
- **LLM Provider API**: [LLM Provider API](#12.3) — Provider abstraction and LLM communication
- **Vector Database API**: [Vector Database API](#12.4) — Embedding computation and similarity search

## API Architecture Overview

The r2ai API is organized into distinct functional layers. The architecture follows a modular design where higher-level APIs orchestrate lower-level primitives.

### System Flow Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        r2ai_cmd["cmd_r2ai()<br/>src/r2ai.c:294"]
        r2ai_cmd_a["cmd_r2ai_a()<br/>src/auto.c:303"]
        r2ai_cmd_d["cmd_r2ai_d()<br/>src/r2ai.c:71"]
    end
    
    subgraph "Core API Layer"
        r2ai_func["r2ai()<br/>src/r2ai.c:37"]
        process_messages["process_messages()<br/>src/auto.c:203"]
        execute_tool["execute_tool()<br/>src/tools.c:438"]
        r2ai_get_tools["r2ai_get_tools()<br/>src/tools.c:64"]
    end
    
    subgraph "LLM Integration Layer"
        r2ai_llmcall["r2ai_llmcall()<br/>src/llm.c:39"]
        r2ai_openai["r2ai_openai()<br/>src/openai.c:6"]
        r2ai_anthropic["r2ai_anthropic()<br/>src/anthropic.c:7"]
        r2ai_rawtools_llmcall["r2ai_rawtools_llmcall()<br/>src/rawtools.c:94"]
    end
    
    subgraph "Message Management Layer"
        r2ai_msgs_new["r2ai_msgs_new()<br/>src/messages.c:66"]
        r2ai_msgs_add["r2ai_msgs_add()<br/>src/messages.c:97"]
        r2ai_msgs_to_json["r2ai_msgs_to_json()<br/>src/messages.c:350"]
        r2ai_msgs_to_anthropic_json["r2ai_msgs_to_anthropic_json()<br/>src/messages.c:429"]
    end
    
    subgraph "Tool Management Layer"
        r2ai_tools_to_openai_json["r2ai_tools_to_openai_json()<br/>src/tools.c:148"]
        r2ai_tools_to_anthropic_json["r2ai_tools_to_anthropic_json()<br/>src/tools.c:201"]
        r2ai_r2cmd["r2ai_r2cmd()<br/>src/tools.c:269"]
    end
    
    subgraph "HTTP Transport Layer"
        r2ai_http_post["r2ai_http_post()<br/>src/http.c:286"]
    end
    
    subgraph "Knowledge Layer"
        r_vdb_query["r_vdb_query()<br/>src/vdb.c"]
        r2ai_refresh_embeddings["r2ai_refresh_embeddings()<br/>src/llm.c:26"]
    end
    
    r2ai_cmd --> r2ai_func
    r2ai_cmd_a --> process_messages
    r2ai_cmd_d --> r2ai_func
    
    r2ai_func --> r2ai_llmcall
    process_messages --> r2ai_llmcall
    process_messages --> execute_tool
    
    execute_tool --> r2ai_r2cmd
    
    r2ai_llmcall --> r2ai_openai
    r2ai_llmcall --> r2ai_anthropic
    r2ai_llmcall --> r2ai_rawtools_llmcall
    r2ai_llmcall --> r_vdb_query
    
    r2ai_openai --> r2ai_msgs_to_json
    r2ai_openai --> r2ai_tools_to_openai_json
    r2ai_openai --> r2ai_http_post
    
    r2ai_anthropic --> r2ai_msgs_to_anthropic_json
    r2ai_anthropic --> r2ai_tools_to_anthropic_json
    r2ai_anthropic --> r2ai_http_post
```

Sources: [src/r2ai.c:37-133](), [src/auto.c:203-329](), [src/llm.c:39-167](), [src/tools.c:64-246](), [src/messages.c:66-155]()

## Core Data Structures

The internal API revolves around several key structures defined in `r2ai.h` that manage state, conversations, and LLM interactions.

### Code Entity Relationship Diagram

```mermaid
graph TB
    R2AI_State["R2AI_State<br/>src/r2ai.h:166"]
    R2AI_Message["R2AI_Message<br/>src/r2ai.h:103"]
    R2AI_ToolCall["R2AI_ToolCall<br/>src/r2ai.h:69"]
    R2AI_ContentBlock["R2AI_ContentBlock<br/>src/r2ai.h:80"]
    R2AI_Tool["R2AI_Tool<br/>src/r2ai.h:61"]
    R2AIArgs["R2AIArgs<br/>src/r2ai.h:138"]
    R2AI_ChatResponse["R2AI_ChatResponse<br/>src/r2ai.h:131"]
    R2AI_Usage["R2AI_Usage<br/>src/r2ai.h:125"]
    R2AIStats["R2AIStats<br/>src/r2ai.h:154"]
    RVdb["RVdb<br/>src/r_vdb.h"]
    
    R2AI_State -->|"conversation (RList)"| R2AI_Message
    R2AI_State -->|"stats"| R2AIStats
    R2AI_State -->|"tools (RList)"| R2AI_Tool
    R2AI_State -->|"db"| RVdb
    
    R2AI_Message -->|"tool_calls (RList)"| R2AI_ToolCall
    R2AI_Message -->|"content_blocks (RList)"| R2AI_ContentBlock
    
    R2AIArgs -->|"messages (RList)"| R2AI_Message
    R2AIArgs -->|"tools (RList)"| R2AI_Tool
    
    R2AI_ChatResponse -->|"message"| R2AI_Message
    R2AI_ChatResponse -->|"usage"| R2AI_Usage
```

Sources: [src/r2ai.h:61-174]()

### Structure Definitions

| Structure | Purpose | Primary Functions |
|-----------|---------|------------------|
| `R2AI_State` | Global plugin state container | `r2ai_init`, `r2ai_fini` |
| `R2AI_Message` | Single conversation message with roles | `r2ai_message_free`, `r2ai_msgs_add` |
| `R2AI_ToolCall` | Record of a tool invocation request | `r2ai_tool_call_free`, `r2ai_msgs_add_tool_call` |
| `R2AI_Tool` | Definition of a tool available to the LLM | `r2ai_get_tools`, `r2ai_tools_parse` |
| `R2AIArgs` | Encapsulated arguments for LLM calls | `r2ai`, `r2ai_llmcall` |
| `R2AI_ChatResponse` | Container for LLM output and token usage | `r2ai_openai`, `r2ai_anthropic` |

Sources: [src/r2ai.h:61-152](), [src/messages.c:30-48]()

## State Management

State is maintained in the `R2AI_State` structure, which is typically stored in the `data` field of the `RCorePluginSession`.

| Function | Location | Purpose |
|----------|----------|---------|
| `r2ai_init()` | [src/r2ai.c:502]() | Initializes plugin state, config, and conversation |
| `r2ai_fini()` | [src/r2ai.c:595]() | Cleans up state, frees conversation and tools |
| `r2ai_conversation_init()` | [src/messages.c:52]() | Initializes the global conversation `RList` |
| `r2ai_conversation_get()` | [src/messages.c:61]() | Retrieves the conversation list from state |

Sources: [src/r2ai.c:502-626](), [src/messages.c:52-63]()

## Sub-API Summaries

### Core Plugin API
Handles the lifecycle of the r2ai plugin within radare2. It manages the command parsing logic in `cmd_r2ai` and the high-level `r2ai()` entry point. For details, see [Core Plugin API](#12.1).
Sources: [src/r2ai.c:37-44](), [src/r2ai.c:294-442]()

### Messages API
Provides a set of `r2ai_msgs_*` functions to manage conversation history. It includes logic for serializing messages to OpenAI or Anthropic JSON formats and parsing LLM responses. For details, see [Messages API](#12.2).
Sources: [src/messages.c:66-235](), [src/messages.c:350-595]()

### LLM Provider API
Abstracts the differences between providers like OpenAI, Anthropic, Gemini, and Ollama. The primary entry point is `r2ai_llmcall()`, which routes requests based on the configured provider. For details, see [LLM Provider API](#12.3).
Sources: [src/llm.c:39-167](), [src/openai.c:6-414](), [src/anthropic.c:7-334]()

### Vector Database API
Implements a simple vector database (`RVdb`) for Retrieval-Augmented Generation (RAG). It handles TF-IDF embedding computation and similarity searches using a KD-tree. For details, see [Vector Database API](#12.4).
Sources: [src/r_vdb.h:1-50](), [src/llm.c:102-126]()

---

