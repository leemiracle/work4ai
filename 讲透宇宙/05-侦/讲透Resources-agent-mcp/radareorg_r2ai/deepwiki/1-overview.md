<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [decai/Makefile](decai/Makefile)
- [decai/decai.r2.js](decai/decai.r2.js)
- [decai/src/Makefile](decai/src/Makefile)
- [decai/src/http.ts](decai/src/http.ts)
- [decai/src/models.ts](decai/src/models.ts)
- [decai/src/providers.ts](decai/src/providers.ts)
- [decai/src/r2ai.ts](decai/src/r2ai.ts)
- [decai/src/r2pipe.ts](decai/src/r2pipe.ts)
- [decai/src/types.ts](decai/src/types.ts)
- [src/Makefile](src/Makefile)
- [src/anthropic.c](src/anthropic.c)
- [src/auto.c](src/auto.c)
- [src/markdown.c](src/markdown.c)
- [src/messages.c](src/messages.c)
- [src/openai.c](src/openai.c)
- [src/r2ai.c](src/r2ai.c)
- [src/r2ai.h](src/r2ai.h)
- [src/tools.c](src/tools.c)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the r2ai project, an AI-augmented reverse engineering framework that integrates large language models (LLMs) into radare2. The material covers the project's architecture, components, capabilities, and how the different subsystems work together to provide AI-powered binary analysis.

For detailed information about specific subsystems, see:
- Plugin architectures: [Architecture Overview](#1.1)
- Native vs JavaScript implementations: [Plugin Comparison: r2ai vs decai](#1.2)
- Installation procedures: [Installation](#2.1)
- Auto mode and function calling: [Auto Mode and ReAct Agent](#3.3)

## What is r2ai?

r2ai transforms radare2 into an AI-powered reverse engineering environment by providing intelligent assistance for common analysis tasks. Instead of manually decompiling functions, analyzing code patterns, or understanding complex binaries, users can interact with LLMs that have context about the binary being analyzed.

The project addresses key challenges in reverse engineering:
- **Context gap**: LLMs need specific binary context (disassembly, symbols, strings) to provide useful answers.
- **Automation**: Repetitive analysis tasks can be delegated to AI agents that use radare2 commands.
- **Knowledge retrieval**: Relevant documentation and prior analysis can be embedded and queried via RAG.
- **Multi-provider support**: Different LLMs excel at different tasks; r2ai supports multiple providers including Ollama, OpenAI, Anthropic, and more.

Sources: [README.md:1-42](), [src/r2ai.c:8-35]()

## Dual Plugin Architecture

r2ai provides two distinct plugin implementations with complementary strengths:

| Plugin | Implementation | Primary Strength | Installation |
|--------|----------------|------------------|--------------|
| **r2ai** | Native C | Full radare2 integration, performance, complex features | `r2pm -ci r2ai` |
| **decai** | JavaScript (r2js) | Rapid deployment, single-file portability, decompilation focus | `r2pm -ci decai` |

Both plugins share the same LLM integration layer and can work with identical provider configurations, but differ in their feature sets and deployment models.

**Native r2ai Plugin:**
- Implements the complete feature set including advanced auto mode and vector database.
- Deep integration with radare2's C API via `RCorePluginSession`.
- State management through `R2AI_State` structure [src/r2ai.h:166-174]().
- Entry point: `r2ai()` in [src/r2ai.c:37-69]().

**JavaScript decai Plugin:**
- Lightweight, no compilation required for the plugin logic itself.
- Single-file architecture: [decai/decai.r2.js:1-121]().
- State management via `n` (default config) and `k` objects [decai/decai.r2.js:119-119]().

Sources: [README.md:18-28](), [src/r2ai.h:166-174](), [decai/decai.r2.js:119-121]()

```mermaid
graph TB
    subgraph "User Interface"
        R2Shell["radare2 Shell<br/>r2ai command"]
        CLI["Standalone CLI<br/>r2ai executable"]
        DecaiCmd["radare2 Shell<br/>decai command"]
    end
    
    subgraph "r2ai Native Plugin (C)"
        R2AI_Main["r2ai()<br/>[src/r2ai.c:37]"]
        R2AI_State["R2AI_State<br/>[src/r2ai.h:166]"]
        AutoMode["process_messages()<br/>[src/auto.c]"]
    end
    
    subgraph "decai JavaScript Plugin"
        DecaiMain["main.js<br/>[decai/decai.r2.js]"]
        DecaiConfig["n (config object)<br/>[decai/decai.r2.js:119]"]
    end
    
    subgraph "Shared LLM Layer"
        LLMCall["r2ai_llmcall()"]
        OpenAI["r2ai_openai()<br/>[src/openai.c:6]"]
        Anthropic["r2ai_anthropic()<br/>[src/anthropic.c:7]"]
        HTTP["r2ai_http_post()<br/>[src/openai.c:207]"]
    end
    
    R2Shell --> R2AI_Main
    CLI --> R2AI_Main
    DecaiCmd --> DecaiMain
    
    R2AI_Main --> R2AI_State
    R2AI_Main --> AutoMode
    
    AutoMode --> LLMCall
    DecaiMain --> LLMCall
    
    LLMCall --> OpenAI
    LLMCall --> Anthropic
    OpenAI --> HTTP
    Anthropic --> HTTP
```

Sources: [src/r2ai.c:37-69](), [src/r2ai.h:166-174](), [src/openai.c:6-207](), [src/anthropic.c:7-124]()

## Core Capabilities

### 1. Decompilation and Code Transformation

Both plugins transform radare2's pseudo-decompiler output into readable code in any programming language. The native plugin uses `cmd_r2ai_d()` [src/r2ai.c:71-133]() to execute commands like `pdc` and send the output to the LLM with a transformation prompt.

Sources: [src/r2ai.c:71-133](), [decai/decai.r2.js:4-35]()

### 2. Automatic (ReAct) Mode

Auto mode enables LLMs to iteratively call tools (radare2 commands) to solve complex tasks.
- **Native**: Uses `Gprompt_auto` [src/auto.c:163-178]() to instruct the model. It tracks token usage and timing via `R2AIStats` [src/r2ai.h:154-163]().
- **decai**: Implements an auto mode prompt [decai/decai.r2.js:65-119]() that forces JSON responses for tool calling.

Sources: [src/auto.c:163-178](), [src/r2ai.h:154-163](), [decai/decai.r2.js:65-119]()

### 3. Query Prompts System

Pre-defined analysis templates combine radare2 commands with structured prompts. Users can list them with `r2ai -q` [src/r2ai.c:24]().
Example prompts include `explain`, `vulns`, and `autoname` [README.md:46-57]().

Sources: [src/r2ai.c:24-25](), [README.md:46-57]()

### 4. RAG with Vector Database

The native plugin includes a vector database (`RVdb`) [src/r2ai.h:173]() for Retrieval-Augmented Generation.
- Users can query embeddings with `r2ai -Rq` [src/r2ai.c:187-220]().
- It supports normalized vectors and cosine similarity for finding relevant code snippets or documentation.

Sources: [src/r2ai.c:187-220](), [src/r2ai.h:173]()

## System Architecture

The following diagram bridges the Natural Language space to the Code Entity space:

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Query<br/>'Explain this function'"]
        SystemPrompt["System Prompt<br/>[src/auto.c:163]"]
    end

    subgraph "Code Entity Space"
        R2AI_State["R2AI_State<br/>[src/r2ai.h:166]"]
        R2AI_Msg["R2AI_Message<br/>[src/r2ai.h:103]"]
        R2AI_Tool["R2AI_Tool (r2cmd)<br/>[src/tools.c:33]"]
        LLM_Call["r2ai_llmcall()<br/>[src/r2ai.c:60]"]
    end

    UserPrompt --> R2AI_Msg
    SystemPrompt --> R2AI_State
    R2AI_Msg --> LLM_Call
    LLM_Call --> R2AI_Tool
    R2AI_Tool --> R2AI_Msg
```

Sources: [src/r2ai.h:103-174](), [src/r2ai.c:37-69](), [src/tools.c:33-46]()

## Key Components

### Plugin State Structure

The `R2AI_State` structure [src/r2ai.h:166-174]() serves as the central state container for the native plugin, holding the conversation history, stats, and the vector database.

```c
typedef struct r2ai_state_t {
	RList *conversation; // Global conversation messages
	R2AIStats stats;     // Global token/time stats
	RList *tools;        // Global tools instance
	RVdb *db;            // Vector database for embeddings
} R2AI_State;
```

Sources: [src/r2ai.h:166-174]()

### Tool System

The tool system allows the LLM to interact with radare2. The primary tool is `r2cmd_tool` [src/tools.c:33-46](), which takes a `command` string as an argument.

```c
static R2AI_Tool r2cmd_tool = {
	.name = "r2cmd",
	.description = "Run a radare2 command",
	.parameters = "{...\"required\": [\"command\"]}"
};
```

Sources: [src/tools.c:33-46]()

## Technology Stack

**Core Dependencies:**
- radare2 ≥ 6.0.4 (verified in [README.md:16]())
- C compiler and Make/Meson for native plugin [Makefile:1-6](), [.github/workflows/ci.yml:22-22]()
- libcurl (optional) for HTTP communication [src/Makefile:27-38]()

**Supported Providers:**
- **Local**: Ollama (default), r2ai-server [decai/decai.r2.js:27](), [src/r2ai.h:27]()
- **Cloud**: OpenAI, Anthropic, Gemini, Mistral, DeepSeek, xAI [decai/decai.r2.js:11]()

Sources: [README.md:15-17](), [src/r2ai.h:20-28](), [decai/decai.r2.js:11-27]()

---

