<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 10 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page covers advanced features, customization mechanisms, and specialized deployment scenarios for r2ai. Topics include extending the tool system, customizing output rendering, configuring local model deployments, and understanding security implications of automated command execution.

For basic usage and configuration, see [Getting Started](#2). For detailed information on auto mode functionality, see [Auto Mode and ReAct Agent](#3.3). For information on the plugin architecture itself, see [Architecture Overview](#1.1).

---

## System Extensibility Overview

The r2ai architecture provides multiple extension points for customizing behavior without modifying core code. Understanding these extension mechanisms is essential for advanced usage.

### Extension Points by Component

| Component | Extension Mechanism | Configuration Method | Primary Files |
|-----------|---------------------|---------------------|---------------|
| Tool System | `R2AI_Tool` definitions | `r2ai_get_tools()` | [src/tools.c:33-77]() |
| LLM Providers | `providerRegistry` entries | `decai -e api=?` | [decai/decai.r2.js:4-11]() |
| Prompt Templates | `.r2ai.txt` files | `r2ai.promptdir` | [src/r2ai.c:73-85]() |
| HTTP Backend | Backend selection | `r2ai.http.backend` | [src/r2ai.h:33-52]() |
| Markdown Theme | `RMarkdownTheme` struct | `state->current_theme` | [src/r2ai.h:170-171]() |
| Pipeline Processing | `decopipe` config | `decai -e pipeline=` | [decai/decai.r2.js:119-121]() |

Sources: [src/r2ai.h:166-174](), [src/tools.c:33-77](), [decai/decai.r2.js:4-121]()

---

## Tool Execution and Safety Architecture

The tool execution system balances automation with safety through multiple approval and validation mechanisms. Understanding this architecture is critical when using auto mode, especially with the `r2ai.auto.yolo` setting.

### Tool Execution Flow with Approval Gates

```mermaid
flowchart TD
    LLM["LLM Response<br/>(from r2ai_llmcall)"]
    Parse["r2ai_msgs_from_response<br/>[src/messages.c:183]"]
    ToolCall["R2AI_ToolCall<br/>{name, arguments, id}"]
    Dispatch["r2ai_r2cmd()<br/>[src/tools.c:269]"]
    YoloCheck{"r2ai.auto.yolo<br/>== true?"}
    UserApproval["auto_loop<br/>Interactive REPL"]
    EditCmd["User edits command<br/>or approves/rejects"]
    Execute["r_core_cmd_str()<br/>[src/tools.c:305]"]
    Result["Tool Result<br/>(added to messages)"]
    UpdateMsg["update_tool_call_argument<br/>[src/auto.c:114]"]
    
    LLM --> Parse
    Parse --> ToolCall
    ToolCall --> Dispatch
    Dispatch --> YoloCheck
    
    YoloCheck -->|"false (SAFE)"| UserApproval
    YoloCheck -->|"true (DANGEROUS)"| Execute
    
    UserApproval --> EditCmd
    EditCmd --> UpdateMsg
    UpdateMsg --> Execute
    Execute --> Result
```

**Key Safety Mechanisms:**

1. **Interactive Approval Gate** - Commands are stripped of comments and presented to the user via `strip_command_comment` at [src/tools.c:5-30]().
2. **Command History Update** - Edited tool arguments are updated in the message history using `update_tool_call_argument` at [src/auto.c:114-149]().
3. **Yolo Mode Warning** - The `r2ai.auto.yolo` flag at [decai/decai.r2.js:119]() allows bypassing manual confirmation for agentic workflows.
4. **Final Response Attempt** - If tool calling fails or is interrupted, `handle_final_response_attempt` at [src/auto.c:77-112]() asks if a direct answer can be provided from existing context.

Sources: [src/auto.c:77-149](), [src/tools.c:5-46](), [src/messages.c:183-200]()

---

## Provider Registry and Extension System

Both the native and JavaScript plugins implement provider abstraction. Understanding these patterns enables adding custom LLM providers.

### Native Provider System

```mermaid
graph LR
    subgraph "Provider Resolution"
        ConfigAPI["r2ai.api<br/>config variable"]
        GetProvider["r2ai_openai()<br/>[src/openai.c:6]"]
        ProviderStruct["R2AIProvider<br/>(internal)"]
    end
    
    subgraph "URL Resolution"
        BaseURL["r2ai.baseurl override<br/>or default URL"]
        OllamaURL["%s/chat<br/>[src/openai.c:83]"]
        OpenAIURL["%s/chat/completions<br/>[src/openai.c:84]"]
    end
    
    subgraph "Dispatcher"
        LLMCall["r2ai_llmcall()<br/>[src/r2ai.c:60]"]
        NativeCall["r2ai_openai() or<br/>r2ai_anthropic()"]
    end
    
    ConfigAPI --> GetProvider
    GetProvider --> ProviderStruct
    ProviderStruct --> BaseURL
    
    LLMCall --> NativeCall
    NativeCall --> OpenAIFunc["r2ai_openai()<br/>[src/openai.c:6]"]
    NativeCall --> AnthropicFunc["r2ai_anthropic()<br/>[src/anthropic.c:7]"]
```

**Provider Configuration Structure:**

Native providers like OpenAI at [src/openai.c:6-15]() and Anthropic at [src/anthropic.c:7-12]() handle specific payload formatting, such as Anthropic's requirement for `x-api-key` and `anthropic-version` headers at [src/anthropic.c:19-26]().

Sources: [src/openai.c:6-85](), [src/anthropic.c:7-29](), [src/r2ai.c:60-68]()

---

## Pipeline Processing System (decai)

The decai plugin supports multi-stage LLM processing through pipeline configurations, enabling iterative refinement of decompilation output.

### Pipeline Execution Flow

```mermaid
graph TD
    subgraph "Pipeline Logic"
        CheckPipe{"state.decopipe.use<br/>== true?"}
        InitCode["code = input context<br/>[decai/decai.r2.js:119]"]
        
        Loop["Process Stages"]
        CallLLM["httpRequest()<br/>[decai/src/http.ts:45]"]
        UpdateCode["Update lastOutput<br/>[decai/decai.r2.js:119]"]
        
        FinalOut["Return final code"]
    end
    
    CheckPipe -->|"true"| InitCode
    InitCode --> Loop
    Loop --> CallLLM
    CallLLM --> UpdateCode
    UpdateCode -->|"next stage"| Loop
    UpdateCode -->|"done"| FinalOut
```

**Pipeline State:**
The `decopipe` state at [decai/decai.r2.js:119]() tracks whether pipelining is active and which pipeline string to use. The `lastOutput` field caches the result of the previous stage to serve as input for the next.

Sources: [decai/decai.r2.js:119-121](), [decai/src/http.ts:45-60]()

---

## HTTP Communication Layer

The native plugin implements a robust HTTP layer, while the JavaScript version relies on `curl` via system commands.

### Native HTTP Decision Flow

```mermaid
flowchart TD
    Start["r2ai_http_post()<br/>[src/http.c]"]
    CheckLibCurl{"USE_LIBCURL == 1?<br/>[src/Makefile:34]"}
    CheckR2Curl{"USE_R2_CURL == 1?<br/>[src/Makefile:31]"}
    
    LibCurl["libcurl backend"]
    R2Curl["r2-native curl"]
    
    Start --> CheckLibCurl
    CheckLibCurl -->|"yes"| LibCurl
    CheckLibCurl -->|"no"| CheckR2Curl
    CheckR2Curl -->|"yes"| R2Curl
```

**Configuration Constants:**
- `USE_R2_CURL` - Default 1, uses radare2's internal HTTP client at [src/Makefile:26]().
- `USE_LIBCURL` - Default 0, can be enabled for direct libcurl usage at [src/Makefile:27]().

Sources: [src/Makefile:26-42](), [src/r2ai.h:33-52]()

---

## Local Model Deployment Patterns

Running r2ai with local models requires specific configuration patterns depending on the deployment method (Ollama, LM Studio).

### Ollama Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant r2ai
    participant Ollama["Ollama Service<br/>(localhost:11434)"]
    
    User->>r2ai: r2ai -p ollama
    User->>r2ai: r2ai -m llama3
    
    r2ai->>Ollama: POST /api/chat<br/>[src/openai.c:83]
    
    Note over Ollama: Process locally
    
    Ollama-->>r2ai: JSON Response
    r2ai-->>User: Display response
```

**Ollama-Specific Logic:**
Native r2ai detects Ollama providers and switches the endpoint to `/chat` at [src/openai.c:82-85](). It also maps configuration to the `options` object, specifically `num_predict` for token limits at [src/openai.c:120-129]().

Sources: [src/openai.c:82-129](), [decai/decai.r2.js:13-35]()

---

## Security Considerations and Safe Usage

The automated command execution capabilities of r2ai, particularly in auto mode, introduce security considerations that users must understand.

### Security Risk Matrix

| Feature | Risk Level | Mitigation | Code Reference |
|---------|-----------|-----------|---------------|
| Auto mode | **Medium** | Manual command editing | [src/auto.c:114]() |
| Yolo mode | **HIGH** | User must explicitly enable | [decai/decai.r2.js:119]() |
| API Keys | Low | Stored in `~/.config/r2ai` | [decai/decai.r2.js:4]() |
| Shell Access | **HIGH** | Filtered via `r2cmd` | [src/tools.c:33]() |

### API Key Security Best Practices

**Storage Methods:**
- **Config Directory**: Keys are managed in `~/.config/r2ai/apikeys.txt` at [decai/decai.r2.js:4]().
- **Environment**: Keys can be set via environment variables like `OPENAI_API_KEY` at [src/openai.c:74-81]().

Sources: [decai/decai.r2.js:4-51](), [src/openai.c:74-81](), [src/auto.c:114-149]()

---

This page provides the foundation for understanding advanced r2ai features. For specific implementation details:
- [Custom Tool Development](#10.1) — Guide for creating custom tools, extending the r2cmd tool, and adding new capabilities
- [Markdown Rendering and Theming](#10.2) — Document r2ai_markdown system, RMarkdownTheme, terminal color codes, and output formatting
- [Local Model Setup (LM Studio, Ollama)](#10.3) — Guide for running r2ai with local models, configuring endpoints, and troubleshooting local deployments
- [Security and Safety Considerations](#10.4) — Discuss r2ai.auto.yolo, command approval mechanisms, API key security, and safe usage practices

---

