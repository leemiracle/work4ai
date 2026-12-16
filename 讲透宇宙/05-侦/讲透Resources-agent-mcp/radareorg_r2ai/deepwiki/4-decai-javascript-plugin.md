<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 4 decai JavaScript Plugin · fetched 2026-11-16 -->

# decai JavaScript Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

The `decai` plugin is a JavaScript-based AI decompilation plugin for radare2, providing an alternative implementation to the native `r2ai` plugin. It is designed as a standalone JavaScript plugin that requires only radare2 and `curl` in the system path, with no other external dependencies. The plugin focuses on AI-assisted decompilation, function analysis, and an interactive automatic mode (ReAct agent) using various LLM providers.

For details on the specific components, see the following child pages:
- [decai Overview and Architecture](#4.1) — Detailed breakdown of the single-file structure and state management.
- [Provider Registry System](#4.2) — Documentation on supported LLM APIs and authentication.
- [decai Auto Mode](#4.3) — Deep dive into the agentic function-calling loop.
- [decai Configuration and Commands](#4.4) — Reference for all CLI flags and configuration variables.

**Sources:** [decai/README.md:1-22](), [decai/src/constants.ts:1-15]()

---

## High-Level Architecture

`decai` is built using a modular source structure in the `decai/src/` directory, which is then compiled into a single `decai.r2.js` file for distribution. It operates within the radare2 JavaScript runtime (`r2js`) and interacts with the LLM via system `curl` calls.

```mermaid
graph TB
    subgraph "Code Entity Space (decai/src/)"
        Main["main.ts<br/>Entry Point"]
        State["state.ts<br/>AppState Interface"]
        Config["config.ts<br/>ConfigHandlers"]
        Providers["providers.ts<br/>ProviderRegistry"]
        HTTP["http.ts<br/>httpRequest()"]
        Commands["commands.ts<br/>Command Logic"]
        R2Pipe["r2pipe.ts<br/>R2PipeSync Interface"]
    end

    subgraph "Natural Language Space"
        UserQuery["'Decompile main'"]
        SystemPrompt["'Rewrite this pseudocode...'"]
        LLMResponse["Refined C Code"]
    end

    Main --> Commands
    Commands --> State
    Commands --> Providers
    Providers --> HTTP
    HTTP -->|"r2.syscmds('curl ...')"| Network["Network / LLM API"]
    
    UserQuery --> Main
    SystemPrompt --> State
    Network --> LLMResponse
```

**Diagram: Bridge between Code Entities and Natural Language flow**

The plugin maintains a global `state` object of type `AppState` [decai/src/types.ts:37-61]() that tracks everything from the current `api` provider to `deterministic` mode settings.

**Sources:** [decai/src/main.ts:1-20](), [decai/src/state.ts:1-40](), [decai/src/http.ts:17-43]()

---

## Provider and API System

`decai` supports a wide range of LLM providers through a standardized `ProviderRegistry` [decai/src/types.ts:27-29](). Each provider defines its `apiStyle` (e.g., `openai`, `anthropic`, `ollama`), which determines how payloads are constructed and responses are parsed.

### Supported API Styles
| Style | Providers | Payload Builder |
| :--- | :--- | :--- |
| `openai` | OpenAI, Mistral, XAI, DeepSeek | `buildPayload` [decai/src/providers.ts:188-192]() |
| `anthropic` | Anthropic (Claude) | `buildPayload` [decai/src/providers.ts:208-225]() |
| `ollama` | Local Ollama, Ollama Cloud | `buildPayload` [decai/src/providers.ts:241-255]() |
| `gemini` | Google Gemini | `buildPayload` [decai/src/providers.ts:284-290]() |

Authentication is handled by `getApiKey` [decai/src/apiKeys.ts:21-47](), which searches environment variables, `~/.config/r2ai/apikeys.txt`, and provider-specific files like `~/.r2ai.openai-key`.

**Sources:** [decai/src/providers.ts:186-310](), [decai/src/apiKeys.ts:5-19]()

---

## Command Interface

The plugin registers the `decai` command in radare2. The `main` function [decai/decai.r2.js:2201-2390]() parses flags and routes them to the `commands` object.

| Command Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `decai -d` | Decompile current function | `commands.decompile` [decai/src/commands.ts:151-248]() |
| `decai -a` | Enter Auto Mode (Agent) | `commands.auto` [decai/src/commands.ts:311-408]() |
| `decai -x` | Explain current function | `commands.explain` [decai/src/commands.ts:250-266]() |
| `decai -e` | Configure/Eval settings | `evalConfig` [decai/src/config.ts:163-180]() |
| `decai -n` | Suggest function name | `commands.suggestName` [decai/src/commands.ts:286-309]() |

### Context Gathering
When decompiling, `decai` gathers context using the command defined in `state.commands` (defaulting to `pdc`) [decai/src/state.ts:16](). It can also perform recursive decompilation (`-dr`) by identifying called functions via `axff` [decai/src/commands.ts:184]().

**Sources:** [decai/src/commands.ts:151-248](), [decai/src/constants.ts:10-52]()

---

## Auto Mode (Agentic Behavior)

The `decai -a` command initiates a ReAct (Reasoning and Acting) loop. It uses a specialized prompt `HELP_TEXT.auto` [decai/src/constants.ts:73-127]() that instructs the LLM to respond with JSON actions.

```mermaid
graph LR
    subgraph "Agent Loop (commands.auto)"
        Prompt["Construct Prompt<br/>(System + History + Query)"]
        LLM["LLM Inference"]
        Parser["trimJson() / JSON.parse()"]
        Decision{Action?}
        Exec["r2.cmd2(command)"]
        Reply["Final Response"]
    end

    Prompt --> LLM
    LLM --> Parser
    Parser --> Decision
    Decision -->|"r2cmd"| Exec
    Exec -->|"Update History"| Prompt
    Decision -->|"reply"| Reply
```

**Diagram: Auto Mode ReAct Loop Logic**

If `state.yolo` is `false`, every command suggested by the LLM must be approved or edited by the user in the `autoRepl` [decai/src/commands.ts:410-447]().

**Sources:** [decai/src/commands.ts:311-408](), [decai/src/utils.ts:34-41]()

---

## Configuration and Persistence

Configuration is managed via `configHandlers` [decai/src/config.ts:15-144](). Settings can be persisted in `~/.config/r2ai/decai.txt` [decai/src/constants.ts:5]().

**Key Configs:**
- `api`: The provider to use (e.g., `ollama`, `openai`).
- `model`: The specific LLM model string.
- `prompt`: The system instructions used for decompilation.
- `hlang`: The human language for explanations (e.g., `Spanish`).
- `think`: Controls "thinking" tags visibility (0: hide, 1: show, 2: raw) [decai/src/config.ts:49-54]().

**Sources:** [decai/src/config.ts:15-144](), [decai/src/state.ts:5-30]()

---

