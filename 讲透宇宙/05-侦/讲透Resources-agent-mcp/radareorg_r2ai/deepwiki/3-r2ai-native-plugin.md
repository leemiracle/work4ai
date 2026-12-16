<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 3 r2ai Native Plugin · fetched 2026-11-16 -->

# r2ai Native Plugin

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



## Purpose and Scope

This document covers the **r2ai Native Plugin** (`src/r2ai.c`, `src/r2ai.h`), the primary C implementation of r2ai that integrates directly with radare2's core APIs. This plugin provides the most feature-rich and performant interface for AI-augmented reverse engineering within radare2.

For information about the JavaScript alternative implementation, see [decai JavaScript Plugin](#4). For details on the underlying LLM communication layer used by both plugins, see [LLM Integration Layer](#5). For advanced automation features, see [Auto Mode and ReAct Agent](#3.3).

---

## Overview

The r2ai native plugin is implemented as a radare2 core plugin that loads into the radare2 shell, exposing the `r2ai` command namespace. It provides:

- Deep integration with radare2's `RCore` API for executing commands and accessing binary analysis context.
- Persistent session state management through the `R2AI_State` structure [src/r2ai.h:166-174]().
- Comprehensive configuration system with 30+ settings exposed via `r_config` [src/r2ai.c:469-543]().
- Support for both single-shot queries and multi-turn conversations [src/r2ai.c:37-69]().
- Advanced auto mode with recursive tool calling (ReAct pattern) [src/auto.c:77-301]().
- Native vector database integration for RAG (Retrieval-Augmented Generation) [src/r_vdb.h:1-50]().
- Direct LLM provider integration via HTTP APIs [src/http.c:1-200]().

The plugin architecture follows radare2's plugin conventions, implementing the `RCorePlugin` interface with initialization, finalization, and command dispatch callbacks.

**Sources:** [src/r2ai.c:1-610](), [src/r2ai.h:1-345](), [src/README.md:1-28]()

---

## Plugin Architecture and Core Components

The following diagram illustrates the core components of the native plugin and their relationships, using actual structure names and function names from the codebase:

```mermaid
graph TB
    subgraph "Plugin Interface (r2ai.c)"
        r_core_plugin_r2ai_client["RCorePlugin<br/>r_core_plugin_r2ai_client"]
        r2ai_init["r2ai_init()"]
        r2ai_fini["r2ai_fini()"]
        cmd_r2ai["cmd_r2ai()"]
    end
    
    subgraph "State Management (r2ai.h)"
        R2AI_State["R2AI_State<br/>• conversation (RList)<br/>• stats (R2AIStats)<br/>• tools (RList)<br/>• db (RVdb)"]
        R2AI_Message["R2AI_Message<br/>• role<br/>• content<br/>• tool_calls"]
        R2AIStats["R2AIStats<br/>• total_tokens<br/>• run_tokens<br/>• start_time"]
    end
    
    subgraph "Command Handlers"
        cmd_r2ai_d["cmd_r2ai_d()<br/>Decompilation"]
        cmd_r2ai_a["cmd_r2ai_a()<br/>Auto Mode"]
        cmd_r2ai_repl["cmd_r2ai_repl()<br/>Chat REPL"]
        cmd_r2ai_R["cmd_r2ai_R()<br/>Embeddings"]
    end
    
    subgraph "Core Logic"
        r2ai_func["r2ai()<br/>Main Query Entry"]
        r2ai_llmcall["r2ai_llmcall()<br/>LLM Orchestrator"]
        process_messages["process_messages()<br/>ReAct Loop"]
        execute_tool["execute_tool()<br/>Tool Execution"]
    end
    
    subgraph "Configuration"
        r_config["RConfig<br/>r2ai.* variables"]
        cb_r2ai_api["cb_r2ai_api()"]
        cb_r2ai_model["cb_r2ai_model()"]
    end
    
    r_core_plugin_r2ai_client --> r2ai_init
    r_core_plugin_r2ai_client --> r2ai_fini
    r_core_plugin_r2ai_client --> cmd_r2ai
    
    cmd_r2ai --> cmd_r2ai_d
    cmd_r2ai --> cmd_r2ai_a
    cmd_r2ai --> cmd_r2ai_repl
    cmd_r2ai --> cmd_r2ai_R
    
    cmd_r2ai_d --> r2ai_func
    cmd_r2ai_repl --> r2ai_func
    cmd_r2ai_a --> process_messages
    
    r2ai_func --> r2ai_llmcall
    process_messages --> r2ai_llmcall
    process_messages --> execute_tool
    
    r2ai_init --> R2AI_State
    r2ai_init --> r_config
    R2AI_State --> R2AI_Message
    R2AI_State --> R2AIStats
```

**Key Components:**

- **`RCorePlugin r_core_plugin_r2ai_client`**: The main plugin structure that radare2 loads [src/r2ai.c:2201-2212]().
- **`r2ai_init()`**: Plugin initialization, creates `R2AI_State`, registers configuration variables [src/r2ai.c:2066-2157]().
- **`R2AI_State`**: Central state structure holding conversation history, statistics, tools, and vector database [src/r2ai.h:166-174]().
- **`cmd_r2ai()`**: Command dispatcher that routes user commands to appropriate handlers [src/r2ai.c:1906-1999]().
- **`r2ai()`**: Main query entry point that creates messages and calls the LLM [src/r2ai.c:37-69]().

**Sources:** [src/r2ai.c:1906-2212](), [src/r2ai.h:166-174](), [src/auto.c:226-301]()

---

## Plugin Lifecycle and Session Management

The plugin lifecycle follows radare2's standard initialization and cleanup pattern. The following diagram shows the sequence of operations during plugin load and unload:

```mermaid
sequenceDiagram
    participant radare2
    participant r2ai_init
    participant R2AI_State
    participant r_config
    participant r2ai_fini
    
    Note over radare2: Plugin Load
    radare2->>r2ai_init: Initialize (RCorePluginSession)
    
    r2ai_init->>R2AI_State: Allocate R2AI_State
    r2ai_init->>R2AI_State: r2ai_conversation_init()
    
    r2ai_init->>r2ai_init: Load ~/.config/r2ai/rc
    
    r2ai_init->>r_config: Register 30+ config variables
    Note over r_config: r2ai.api, r2ai.model, r2ai.auto.max_runs
    
    r2ai_init->>r_config: Set callbacks (cb_r2ai_api, cb_r2ai_model)
    r2ai_init-->>radare2: Plugin ready
    
    Note over radare2: Plugin Usage
    
    Note over radare2: Plugin Unload
    radare2->>r2ai_fini: Cleanup (RCorePluginSession)
    r2ai_fini->>r_config: Remove all r2ai.* variables
    r2ai_fini->>R2AI_State: r2ai_conversation_free()
    r2ai_fini->>R2AI_State: r_vdb_free(db)
    r2ai_fini->>R2AI_State: Free R2AI_State
    r2ai_fini-->>radare2: Cleanup complete
```

**Initialization Process (`r2ai_init`):**

1. **State Allocation**: Creates `R2AI_State` structure and attaches to `cps->data` [src/r2ai.c:2069-2070]().
2. **Conversation Initialization**: Calls `r2ai_conversation_init()` to create the messages container [src/r2ai.c:2073]().
3. **Config File Loading**: Loads `~/.config/r2ai/rc` if it exists [src/r2ai.c:2075-2079]().
4. **Configuration Registration**: Registers all `r2ai.*` configuration variables with descriptions and callbacks [src/r2ai.c:2081-2155]().

**Finalization Process (`r2ai_fini`):**

1. **Config Cleanup**: Removes all registered `r2ai.*` configuration variables [src/r2ai.c:2161-2177]().
2. **State Cleanup**: Frees conversation, vector database, and the state structure itself [src/r2ai.c:2179-2188]().

**Sources:** [src/r2ai.c:2066-2190](), [src/r2ai.h:166-174]()

---

## State Management Structures

The plugin uses several interconnected structures to maintain state across commands:

### R2AI_State

The central state structure that persists for the lifetime of the plugin session:

```c
// src/r2ai.h:166-174
typedef struct r2ai_state_t {
	RList *conversation; // Global conversation messages
	R2AIStats stats;     // Global usage stats
	RList *tools;        // Global tools instance
	RMarkdownTheme current_theme;
	bool theme_initialized;
	void *help_msg;
	RVdb *db;            // Vector database for embeddings
} R2AI_State;
```

### R2AI_Message

Represents a single message in a conversation [src/r2ai.h:103-110]():
- **`role`**: "user", "assistant", "system", etc.
- **`content`**: The text content of the message.
- **`reasoning_content`**: Internal chain-of-thought for reasoning models.
- **`tool_calls`**: List of `R2AI_ToolCall` structures if the model wants to execute tools.

### R2AIStats

Tracks resource usage in auto mode [src/r2ai.h:154-163]():
- **`total_tokens`**: Cumulative tokens across all runs.
- **`run_tokens`**: Tokens used in the current interaction.
- **`total_prompt_tokens`** / **`total_completion_tokens`**: Breakdown of input vs output tokens.
- **`start_time`** / **`total_start_time`**: Timing data for performance monitoring.

**Sources:** [src/r2ai.h:103-174](), [src/auto.c:22-35]()

---

## Command Interface and Dispatcher

The plugin exposes its functionality through the `r2ai` command namespace. The `cmd_r2ai()` function [src/r2ai.c:1906-1999]() routes user commands:

| Command | Implementation Function | Description |
|---------|-------------------------|-------------|
| `r2ai [query]` | `r2ai()` | Send a direct query to the LLM [src/r2ai.c:37-69]() |
| `r2ai -d` | `cmd_r2ai_d()` | Decompile current function and explain [src/r2ai.c:71-133]() |
| `r2ai -a` | `cmd_r2ai_a()` | Enter Auto Mode (agentic behavior) [src/auto.c:303-329]() |
| `r2ai -r` | `cmd_r2ai_repl()` | Enter interactive Chat REPL [src/r2ai.c:135-185]() |
| `r2ai -R` | `cmd_r2ai_R()` | Manage vector database / embeddings [src/r2ai.c:187-222]() |
| `r2ai -q` | `r2ai_cmd_q()` | Execute predefined prompt queries [src/query.c:1-100]() |
| `r2ai -L` | `cmd_r2ai_logs()` | Show conversation history [src/auto.c:357-454]() |

### Command Dispatch Logic

The dispatcher uses prefix matching to route commands [src/r2ai.c:1918-1998]():
```c
if (r_str_startswith (input, "-d")) cmd_r2ai_d (cps, input + 2, false);
else if (r_str_startswith (input, "-a")) cmd_r2ai_a (cps, input + 2);
else if (r_str_startswith (input, "-r")) cmd_r2ai_repl (cps);
// ... other flags ...
else r2ai (cps, (R2AIArgs){ .input = input });
```

**Sources:** [src/r2ai.c:1906-1999](), [src/auto.c:303-454]()

---

## Configuration System

The plugin registers configuration variables under the `r2ai.` namespace during `r2ai_init()` [src/r2ai.c:2081-2155]().

### Core Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ai.api` | `ollama` | Selected LLM provider [src/r2ai.h:27]() |
| `r2ai.model` | `mannix/jan-nano` | Selected model for the provider [src/r2ai.h:26]() |
| `r2ai.system` | (Long String) | Default system prompt for LLM personality |
| `r2ai.max_tokens` | `4096` | Limit on response length |
| `r2ai.temperature` | `0.0` | Model creativity (0.0 to 1.0) |

### Validation Callbacks

- **`cb_r2ai_api`**: Validates provider name and lists available providers if `?` is passed [src/r2ai.c:2001-2015]().
- **`cb_r2ai_model`**: Lists available models for the current provider or validates the selection [src/r2ai.c:2017-2064]().

**Sources:** [src/r2ai.c:2001-2155](), [src/r2ai.h:20-31]()

---

## Core API Functions

The native plugin exposes several internal APIs for LLM interaction:

- **`r2ai_llmcall()`**: The central dispatcher that routes requests to specific provider implementations like `r2ai_openai()` or `r2ai_anthropic()` [src/llm.c:39-167]().
- **`r2ai_msgs_to_json()`**: Serializes the conversation `RList` into OpenAI-compatible JSON [src/messages.c:514-602]().
- **`r2ai_msgs_from_json()`**: Parses LLM responses back into internal message structures [src/messages.c:198-335]().
- **`execute_tool()`**: Handles the execution of tool calls (like `r2cmd`) requested by the LLM [src/tools.c:316-410]().

For details on the ReAct loop, see [Auto Mode and ReAct Agent](#3.3).

**Sources:** [src/llm.c:39-167](), [src/messages.c:198-602](), [src/tools.c:316-410]()

---

## Build and Installation

The native plugin is built using the provided `Makefile` or `meson.build`.

### Build Targets

- **`all`**: Builds the shared library plugin (`r2ai.so`/`.dll`) and the standalone CLI executable (`r2ai`) [src/Makefile:61-63]().
- **`user-install`**: Installs the plugin to the radare2 user plugin directory and the CLI to the bin directory [src/Makefile:78-88]().

### Plugin Location

- **Shared Library**: `r2ai.$(R2_LIBEXT)` [src/Makefile:3]().
- **CLI Executable**: `r2ai$(DOTEXE)` [src/Makefile:63]().

**Sources:** [src/Makefile:1-109](), [src/README.md:5-12]()

---

