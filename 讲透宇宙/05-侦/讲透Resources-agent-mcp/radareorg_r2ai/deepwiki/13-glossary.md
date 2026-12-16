<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 13 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [VERSION](VERSION)
- [autogen.sh](autogen.sh)
- [decai/Makefile](decai/Makefile)
- [decai/README.md](decai/README.md)
- [decai/decai.r2.js](decai/decai.r2.js)
- [decai/src/Makefile](decai/src/Makefile)
- [decai/src/apiKeys.ts](decai/src/apiKeys.ts)
- [decai/src/commands.ts](decai/src/commands.ts)
- [decai/src/config.ts](decai/src/config.ts)
- [decai/src/constants.ts](decai/src/constants.ts)
- [decai/src/http.ts](decai/src/http.ts)
- [decai/src/main.ts](decai/src/main.ts)
- [decai/src/models.ts](decai/src/models.ts)
- [decai/src/providers.ts](decai/src/providers.ts)
- [decai/src/r2ai.ts](decai/src/r2ai.ts)
- [decai/src/r2pipe.ts](decai/src/r2pipe.ts)
- [decai/src/state.ts](decai/src/state.ts)
- [decai/src/types.ts](decai/src/types.ts)
- [decai/src/utils.ts](decai/src/utils.ts)
- [prompts/README.md](prompts/README.md)
- [src/AGENTS.md](src/AGENTS.md)
- [src/Makefile](src/Makefile)
- [src/README.md](src/README.md)
- [src/anthropic.c](src/anthropic.c)
- [src/apikeys.c](src/apikeys.c)
- [src/auto.c](src/auto.c)
- [src/llm.c](src/llm.c)
- [src/main.c](src/main.c)
- [src/markdown.c](src/markdown.c)
- [src/meson.build](src/meson.build)
- [src/meson_options.txt](src/meson_options.txt)
- [src/messages.c](src/messages.c)
- [src/openai.c](src/openai.c)
- [src/r2ai.1](src/r2ai.1)
- [src/r2ai.c](src/r2ai.c)
- [src/r2ai.h](src/r2ai.h)
- [src/r2ai_priv.h](src/r2ai_priv.h)
- [src/rawtools.c](src/rawtools.c)
- [src/tools.c](src/tools.c)
- [src/vdb.c](src/vdb.c)
- [src/vdb_embed.inc.c](src/vdb_embed.inc.c)
- [src/wizard.c](src/wizard.c)

</details>



This page provides a technical glossary of terms, data structures, and domain-specific concepts used within the `r2ai` and `decai` codebases.

## Core Concepts & Terms

### Auto Mode (ReAct)
An agentic execution loop where the LLM is provided with a set of "tools" (radare2 commands) and asked to solve a complex task by iteratively calling these tools and observing their output.
*   **Implementation**: Controlled by `r2ai_auto` in the native plugin and `commands.auto` in `decai`.
*   **Code Pointers**: [src/auto.c:163-180](), [decai/decai.r2.js:65-109]().

### Conversation History
A stateful list of messages exchanged between the `user` and the `assistant` (LLM). In native `r2ai`, this is managed within the `R2AI_State` to provide context for subsequent queries.
*   **Data Structure**: `RList` of `R2AI_Message`.
*   **Code Pointers**: [src/r2ai.h:103-110](), [src/messages.c:1-20]().

### Provider
An abstraction layer representing a specific LLM API backend (e.g., OpenAI, Anthropic, Ollama). Each provider defines its own base URL and API type.
*   **Data Structure**: `R2AIProvider`.
*   **Code Pointers**: [src/llm.c:7-24](), [src/r2ai_priv.h:10-18]().

### RAG (Retrieval-Augmented Generation)
A technique used to inject relevant context into a prompt by searching a local vector database. In `r2ai`, this often involves indexing function signatures, strings, or comments from the binary.
*   **Implementation**: `r_vdb` (Vector Database) and `r2ai_refresh_embeddings`.
*   **Code Pointers**: [src/vdb.c:1-50](), [src/llm.c:102-126]().

---

## Data Structures

### R2AI_State
The primary state container for the native radare2 plugin. It persists across command calls within a radare2 session.

| Field | Type | Description |
| :--- | :--- | :--- |
| `conversation` | `RList*` | List of `R2AI_Message` objects forming the chat history. |
| `stats` | `R2AIStats` | Token usage and timing tracking for the current session. |
| `tools` | `RList*` | Available tool definitions for Auto Mode. |
| `db` | `RVdb*` | The vector database used for RAG operations. |

*   **Code Pointers**: [src/r2ai.h:166-174]()

### R2AI_Message
Represents a single entry in a conversation. It supports standard roles and complex content like tool calls or reasoning (thinking) blocks.

*   **Fields**: `role`, `content`, `reasoning_content`, `tool_calls`, `content_blocks`.
*   **Code Pointers**: [src/r2ai.h:103-110]()

---

## Architecture Diagrams

### Natural Language to Code Entity Mapping
This diagram bridges the gap between high-level user actions and the specific C functions/structures that handle them.

**User Interaction Flow**
```mermaid
graph TD
    User["User Prompt"] -- "r2ai [query]" --> r2ai_func["r2ai() in src/r2ai.c"]
    r2ai_func -- "Populate" --> R2AIArgs["R2AIArgs struct"]
    R2AIArgs -- "Pass to" --> llmcall["r2ai_llmcall() in src/llm.c"]
    
    subgraph "Provider Dispatcher"
        llmcall -- "API_TYPE_OPENAI" --> openai["r2ai_openai() in src/openai.c"]
        llmcall -- "API_TYPE_ANTHROPIC" --> anthropic["r2ai_anthropic() in src/anthropic.c"]
    end
    
    openai -- "HTTP POST" --> http["r2ai_http_post() in src/http.c"]
    http -- "JSON Response" --> msgs_parse["r2ai_msgs_from_json() in src/messages.c"]
```
**Sources**: [src/r2ai.c:37-69](), [src/llm.c:39-167](), [src/openai.c:6-210](), [src/messages.c:100-120]()

### Tool Execution (Auto Mode) Logic
This diagram tracks how the "Auto Mode" agent interacts with the radare2 core.

**Agentic Loop**
```mermaid
sequenceDiagram
    participant LLM as "LLM Provider"
    participant Auto as "r2ai_auto (src/auto.c)"
    participant Tools as "r2ai_r2cmd (src/tools.c)"
    participant Core as "RCore (radare2)"

    Auto->>LLM: Send prompt + R2AI_Tool list
    LLM->>Auto: Return JSON with "tool_calls"
    loop For each tool_call
        Auto->>Tools: execute_tool(tc->name, tc->arguments)
        Tools->>Core: r_core_cmd_str(command)
        Core-->>Tools: Command Output
        Tools-->>Auto: Tool Result String
    end
    Auto->>LLM: Send Tool Results for final answer
```
**Sources**: [src/auto.c:163-180](), [src/tools.c:269-310](), [src/r2ai.h:61-73]()

---

## Codebase Jargon & Abbreviations

| Term | Full Name | Context / Definition |
| :--- | :--- | :--- |
| **CPS** | `RCorePluginSession` | The radare2 structure that holds the plugin's private data (`state`) and a reference to the `RCore` instance. [src/r2ai.c:37]() |
| **VDB** | Vector Database | Refers to the internal implementation of the embedding storage and search (KD-Tree). [src/vdb.c:10-30]() |
| **r2cmd** | Radare2 Command | The specific tool name used by LLMs to execute commands back in the host. [src/tools.c:33-46]() |
| **decai** | Decompiler AI | The JavaScript/QuickJS implementation focused on decompilation. [decai/decai.r2.js:4-23]() |
| **YOLO** | You Only Live Once | A configuration mode (`r2ai.auto.yolo`) that allows Auto Mode to execute commands without user confirmation. [decai/decai.r2.js:119]() |
| **Thinking** | Reasoning Content | The `<think>` tags or `reasoning_content` field used by models like DeepSeek or OpenAI o1. [src/r2ai.h:106](), [src/openai.c:33-40]() |

## Key File Locations

*   **Entry Point (Native)**: `src/r2ai.c` - Implements the `r2ai` command logic and plugin lifecycle. [src/r2ai.c:1-35]()
*   **Entry Point (JS)**: `decai/decai.r2.js` - The monolithic script for the `decai` plugin. [decai/decai.r2.js:1-120]()
*   **Provider Logic**: `src/llm.c` - Routing logic for different API providers. [src/llm.c:142-154]()
*   **API Key Management**: `src/apikeys.c` - Handling of `~/.config/r2ai/apikeys.txt`. [src/apikeys.c:1-20]()
*   **HTTP Layer**: `src/http.c` - Abstraction over `curl` and system sockets for network requests. [src/http.c:1-50]()

**Sources**: [src/r2ai.c](), [src/llm.c](), [src/r2ai.h](), [src/auto.c](), [src/tools.c](), [decai/decai.r2.js]()