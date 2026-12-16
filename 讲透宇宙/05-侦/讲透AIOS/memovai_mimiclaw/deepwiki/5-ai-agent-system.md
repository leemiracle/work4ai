<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 5 AI Agent System · fetched 2026-11-16 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/agent/agent_loop.c](main/agent/agent_loop.c)
- [main/agent/context_builder.c](main/agent/context_builder.c)

</details>



This page provides an architectural overview of the AI agent subsystem in MimiClaw: how the ReAct loop, context builder, LLM proxy, tool registry, and skills system assemble to turn an inbound message into a reply. For details on individual components, see the child pages:

- Agent loop and ReAct iteration: [Agent Loop and ReAct Pattern](#5.1)
- System prompt construction: [Context Builder](#5.2)
- LLM HTTP layer: [LLM Proxy](#5.3)
- Tool definitions and dispatch: [Tool System](#5.4)
- Skills instruction files: [Skills System](#5.5)

For the message routing layer that feeds messages into the agent, see [Message Bus Pattern](#3.2). For the persistent storage consumed by the agent, see [Storage and Memory](#6).

---

## Role in the Firmware

The agent subsystem is the cognitive core of the firmware. It sits between the message bus and the LLM API. When a message arrives on the inbound queue, the agent loop picks it up, builds a complete context, calls the LLM, optionally executes tools in a loop, and pushes a final reply to the outbound queue.

All agent code lives under `main/agent/` and depends on `main/llm/`, `main/tools/`, `main/memory/`, and `main/skills/`.

Sources: [main/agent/agent_loop.c:1-17](), [main/agent/agent_loop.c:189-193]()

---

## Component Map

**Component map: agent subsystem modules**

```mermaid
graph TD
    MB["message_bus.c\nmessage_bus_pop_inbound()"]
    AL["agent_loop.c\nagent_loop_task()"]
    CB["context_builder.c\ncontext_build_system_prompt()"]
    LLM["llm_proxy.c\nllm_chat_tools()"]
    TR["tool_registry.c\ntool_registry_execute()"]
    SM["session_mgr.c\nsession_get_history_json()\nsession_append()"]
    MS["memory_store.c\nmemory_read_long_term()\nmemory_read_recent()"]
    SK["skill_loader.c\nskill_loader_build_summary()"]
    SOUL["SPIFFS\nSOUL.md, USER.md"]
    ANT["Anthropic API\nor OpenAI API"]
    TW["tool_web_search.c"]
    TT["tool_get_time.c"]
    TF["tool_files.c"]
    TC["tool_cron.c"]
    OB["message_bus.c\nmessage_bus_push_outbound()"]

    MB -->|"pop message"| AL
    AL -->|"build system prompt"| CB
    CB -->|"append_file()"| SOUL
    CB -->|"read memory"| MS
    CB -->|"summarize skills"| SK
    AL -->|"get session history"| SM
    AL -->|"chat request"| LLM
    LLM <-->|"HTTPS"| ANT
    LLM -->|"llm_response_t"| AL
    AL -->|"execute tool"| TR
    TR --> TW
    TR --> TT
    TR --> TF
    TR --> TC
    AL -->|"persist interaction"| SM
    AL -->|"push reply"| OB
```

Sources: [main/agent/agent_loop.c:188-323](), [main/agent/context_builder.c:28-103]()

---

## Data Flow: Inbound Message to Reply

The following sequence shows the complete path from a received message to a dispatched reply.

**Sequence: message to reply through the agent**

```mermaid
sequenceDiagram
    participant BUS as "message_bus.c"
    participant LOOP as "agent_loop_task()"
    participant CTX as "context_build_system_prompt()"
    participant SESS as "session_get_history_json()"
    participant LLM as "llm_chat_tools()"
    participant TOOL as "tool_registry_execute()"
    participant OUT as "message_bus_push_outbound()"

    BUS->>LOOP: "mimi_msg_t (channel, chat_id, content)"
    LOOP->>CTX: "build system prompt"
    CTX-->>LOOP: "system_prompt (SOUL.md + memory + skills + tools)"
    LOOP->>SESS: "load history for chat_id"
    SESS-->>LOOP: "cJSON messages array"
    LOOP->>LOOP: "append current message to messages"
    loop "ReAct iterations (max MIMI_AGENT_MAX_TOOL_ITER)"
        LOOP->>LLM: "system_prompt, messages, tools_json"
        LLM-->>LOOP: "llm_response_t (text or tool_use)"
        alt "tool_use == true"
            LOOP->>TOOL: "call->name, call->input"
            TOOL-->>LOOP: "tool output string"
            LOOP->>LOOP: "append assistant + tool_result to messages"
        else "tool_use == false"
            LOOP->>LOOP: "save final_text, break"
        end
    end
    LOOP->>SESS: "session_append(user), session_append(assistant)"
    LOOP->>OUT: "mimi_msg_t (channel, chat_id, final_text)"
```

Sources: [main/agent/agent_loop.c:171-323](), [main/agent/context_builder.c:28-103]()

---

## Key Data Structures

The agent system passes data between components using a small set of shared types.

| Type | Defined in | Purpose |
|---|---|---|
| `mimi_msg_t` | `bus/message_bus.h` | Carries `channel`, `chat_id`, `content` across the bus |
| `llm_response_t` | `llm/llm_proxy.h` | LLM reply: `text`, `text_len`, `tool_use` flag, `calls[]`, `call_count` |
| `llm_tool_call_t` | `llm/llm_proxy.h` | Single tool call: `id`, `name`, `input`, `input_len` |

For full field-level documentation see [Message Structures](#10.2) and [Tool Protocol](#10.3).

Sources: [main/agent/agent_loop.c:23-54](), [main/llm/llm_proxy.h:20-40]()

---

## ReAct Loop Summary

The agent loop implements the ReAct pattern: **Re**asoning + **Act**ing. Each iteration calls the LLM and, if the model requests a tool, executes it and feeds the result back before calling the LLM again.

```c
// Simplified logic from agent_loop_task
while (iter < MIMI_AGENT_MAX_TOOL_ITER) {
    llm_chat_tools(system_prompt, messages, tools_json, &resp);
    if (resp.call_count == 0) break; // Final answer reached
    
    // Execute all requested tools
    for (int i = 0; i < resp.call_count; i++) {
        tool_registry_execute(resp.calls[i].name, ...);
        // Append result to messages array
    }
    iter++;
}
```

The loop is bounded by `MIMI_AGENT_MAX_TOOL_ITER` (defined in `mimi_config.h`). If the limit is reached without a final text response, the partial result or an error message is returned.

Sources: [main/agent/agent_loop.c:218-271](), [main/agent/agent_loop.c:235-265]()

---

## System Prompt Construction

Before each agent turn, `context_build_system_prompt()` in `main/agent/context_builder.c` assembles the full system prompt by reading SPIFFS files and hardcoded instructions:

| Section | Source |
|---|---|
| Identity and Behavioral Guidelines | Hardcoded in `context_build_system_prompt` [main/agent/context_builder.c:32-73]() |
| Personality | `MIMI_SOUL_FILE` (`/spiffs/config/SOUL.md`) [main/agent/context_builder.c:76]() |
| User info | `MIMI_USER_FILE` (`/spiffs/config/USER.md`) [main/agent/context_builder.c:77]() |
| Long-term memory | `memory_read_long_term()` (`/spiffs/memory/MEMORY.md`) [main/agent/context_builder.c:81]() |
| Recent daily notes | `memory_read_recent()` (last 3 days) [main/agent/context_builder.c:87]() |
| Skill summaries | `skill_loader_build_summary()` [main/agent/context_builder.c:93]() |

After `context_build_system_prompt()` returns, `append_turn_context_prompt()` injects a `## Current Turn Context` section containing the current `channel` and `chat_id`. This is used to patch `cron_add` tool calls so scheduled jobs target the correct channel and chat.

Sources: [main/agent/context_builder.c:28-103](), [main/agent/agent_loop.c:65-89](), [main/agent/agent_loop.c:196-198]()

---

## Tool Dispatch

When the LLM requests tool use, `agent_loop_task()` calls `build_tool_results()`, which iterates over each `llm_tool_call_t` in `resp.calls` and calls `tool_registry_execute(call->name, tool_input, tool_output, tool_output_size)`.

A special case exists for `cron_add`: `patch_tool_input_with_context()` rewrites the tool's `channel` and `chat_id` fields to match the current turn's source channel and chat ID before execution. This prevents the LLM from accidentally scheduling a cron job that delivers to the wrong channel.

**Tool dispatch flow**

```mermaid
flowchart LR
    A["llm_response_t\nresp.calls[]"] --> B["build_tool_results()"]
    B --> C{"call->name\n== cron_add?"}
    C -->|"yes"| D["patch_tool_input_with_context()\noverwrite channel, chat_id"]
    C -->|"no"| E["use call->input as-is"]
    D --> F["tool_registry_execute(name, input, output)"]
    E --> F
    F --> G["tool_result block\nadded to messages"]
```

Sources: [main/agent/agent_loop.c:91-137](), [main/agent/agent_loop.c:140-169]()

---

## Memory Allocation Strategy

The agent task allocates its working buffers from PSRAM at startup, before entering the message-processing loop:

| Buffer | Size constant | Allocator |
|---|---|---|
| `system_prompt` | `MIMI_CONTEXT_BUF_SIZE` | `heap_caps_calloc(MALLOC_CAP_SPIRAM)` |
| `history_json` | `MIMI_LLM_STREAM_BUF_SIZE` | `heap_caps_calloc(MALLOC_CAP_SPIRAM)` |
| `tool_output` | `TOOL_OUTPUT_SIZE` (8 KB) | `heap_caps_calloc(MALLOC_CAP_SPIRAM)` |

These buffers are allocated once and reused across all message turns. If any allocation fails at startup, the task deletes itself. Per-turn allocations (e.g., `cJSON` trees, `final_text` strings) use the default allocator, which falls back to PSRAM when internal SRAM is insufficient.

Sources: [main/agent/agent_loop.c:174-184](), [main/agent/agent_loop.c:19-20]()

---

## Session Persistence

After a successful agent turn, the user message and final assistant reply are written to the session file for the current `chat_id`:

- `session_append(msg.chat_id, "user", msg.content)` [main/agent/agent_loop.c:277-281]()
- `session_append(msg.chat_id, "assistant", final_text)` [main/agent/agent_loop.c:284-287]()

At the start of the next turn, `session_get_history_json()` reads back up to `MIMI_AGENT_MAX_HISTORY` entries from the session file, returning them as a JSON array that becomes the initial `messages` array passed to the LLM.

Sources: [main/agent/agent_loop.c:200-206](), [main/memory/session_mgr.h:1-20]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| LLM call returns error | Loop breaks; falls through to error reply [main/agent/agent_loop.c:238-244]() |
| `final_text` is null or empty after loop | Sends `"Sorry, I encountered an error."` [main/agent/agent_loop.c:300-305]() |
| PSRAM buffer allocation failure | Task deletes itself during init [main/agent/agent_loop.c:180-184]() |
| Tool output truncated | `tool_output` is fixed at 8 KB; overflow results in truncation [main/agent/agent_loop.c:19]() |

Sources: [main/agent/agent_loop.c:238-244](), [main/agent/agent_loop.c:300-315]()

---

