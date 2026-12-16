<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 4 Core Architecture · fetched 2026-11-18 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/chat-compression-cache-sharing.md](docs/design/chat-compression-cache-sharing.md)
- [docs/users/configuration/settings.md](docs/users/configuration/settings.md)
- [packages/cli/src/acp-integration/acpAgent.worktree.test.ts](packages/cli/src/acp-integration/acpAgent.worktree.test.ts)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/core/__snapshots__/prompts.test.ts.snap](packages/core/src/core/__snapshots__/prompts.test.ts.snap)
- [packages/core/src/core/client.test.ts](packages/core/src/core/client.test.ts)
- [packages/core/src/core/client.ts](packages/core/src/core/client.ts)
- [packages/core/src/core/geminiChat.ts](packages/core/src/core/geminiChat.ts)
- [packages/core/src/core/openaiContentGenerator/prefix-caching.test.ts](packages/core/src/core/openaiContentGenerator/prefix-caching.test.ts)
- [packages/core/src/core/openaiContentGenerator/prefix-caching.ts](packages/core/src/core/openaiContentGenerator/prefix-caching.ts)
- [packages/core/src/core/prompts.test.ts](packages/core/src/core/prompts.test.ts)
- [packages/core/src/core/prompts.ts](packages/core/src/core/prompts.ts)
- [packages/core/src/core/turn.test.ts](packages/core/src/core/turn.test.ts)
- [packages/core/src/core/turn.ts](packages/core/src/core/turn.ts)
- [packages/core/src/services/chatCompressionService.test.ts](packages/core/src/services/chatCompressionService.test.ts)
- [packages/core/src/services/chatCompressionService.ts](packages/core/src/services/chatCompressionService.ts)
- [packages/vscode-ide-companion/schemas/settings.schema.json](packages/vscode-ide-companion/schemas/settings.schema.json)

</details>



This page serves as the high-level parent index for Qwen Code's core technical subsystems. It provides an architectural orientation and maps natural language concepts to underlying code entities before linking to detailed child pages.

---

## Architectural Overview

Qwen Code relies on a modular architecture anchored by the global `Config` class, which manages services, registries, and configuration merging [packages/core/src/config/config.ts:179-220](). The system coordinates several subsystems to deliver session management, multi-provider model abstractions, streaming turns, declarative tools, and secure sandbox isolation.

### Subsystem Mapping: Natural Language to Code Entities

The diagram below bridges high-level terminal agent concepts (Natural Language Space) directly to their implementing classes and modules (Code Entity Space).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SessionMgmt["AI Session & Chat Management"]
        ModelAbs["LLM Provider Abstraction"]
        ToolExec["Declarative Tool Execution"]
        EnvSandbox["Sandbox Isolation Environment"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LlmClientClass["LlmClient (client.ts)"]
        LlmChatClass["LlmChat (llm-chat.ts)"]
        ContentGen["ContentGenerator (contentGenerator.ts)"]
        ToolReg["ToolRegistry (tool-registry.ts)"]
        Scheduler["CoreToolScheduler"]
        SandboxEnv["ExecutionEnvironment"]
    end

    SessionMgmt --> LlmClientClass
    SessionMgmt --> LlmChatClass
    ModelAbs --> ContentGen
    ToolExec --> ToolReg
    ToolExec --> Scheduler
    EnvSandbox --> SandboxEnv
```
Sources: [packages/core/src/config/config.ts:179-220](), [packages/core/src/core/client.ts:56-59](), [packages/core/src/core/contentGenerator.ts:37-53]()

### Turn and Message Lifecycle Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Turn & Streaming Flow"]
        PromptInput["User Prompt Entry"]
        StreamTurn["Turn Execution & Stream Events"]
        HistoryComp["Conversation Compression"]
    end

    subgraph CodeEntitySpace["Core Code Symbols"]
        PromptBuf["InputPrompt / TextBuffer"]
        TurnClass["Turn (turn.ts)"]
        ChatComp["ChatCompressionService"]
    end

    PromptInput --> PromptBuf
    StreamTurn --> TurnClass
    HistoryComp --> ChatComp
```
Sources: [packages/core/src/core/client.ts:77-105](), [packages/core/src/core/turn.ts:15-60](), [packages/core/src/services/chatCompressionService.ts:9-14]()

---

## LLM Client Integration (#4.1)

The `LlmClient` class serves as the primary interface for managing AI chat sessions [packages/core/src/core/client.ts:56-59](). It initializes session state, coordinates request handling, maintains conversation history via `LlmChat`, and manages single-turn execution cycles including tool result injections.

For details, see [LLM Client Integration](#4.1).

Sources: [packages/core/src/core/client.ts:56-59]()

---

## LLM Provider Abstraction (#4.2)

To support multiple AI backends, the application abstracts providers behind the `ContentGenerator` interface [packages/core/src/core/contentGenerator.ts:37-53](). This abstraction handles native Gemini calls, OpenAI-compatible APIs (DashScope, DeepSeek), Anthropic endpoints, token limits, and prefix caching mechanisms.

For details, see [LLM Provider Abstraction](#4.2).

Sources: [packages/core/src/core/contentGenerator.ts:37-53]()

---

## Streaming and Turn Processing (#4.3)

The `Turn` class [packages/core/src/core/turn.ts:15-60]() and the streaming hooks manage real-time content chunks, tool call event collection, and the agent execution loop. They track `StreamingState` and handle mid-stream interruptions or errors.

For details, see [Streaming and Turn Processing](#4.3).

Sources: [packages/core/src/core/turn.ts:15-60]()

---

## Chat History and Compression (#4.4)

Conversation history is stored and pruned to fit within token constraints. The `ChatCompressionService` monitors token thresholds and triggers automated history summarization [packages/core/src/services/chatCompressionService.ts:9-14](), while environment context builders prime the session with directory and git state.

For details, see [Chat History and Compression](#4.4).

Sources: [packages/core/src/services/chatCompressionService.ts:9-14]()

---

## Tool System Architecture (#4.5)

The tool system relies on `DeclarativeTool` and `ToolInvocation` abstractions aggregated by the `ToolRegistry`. Tools connect directly to LLM function calling declarations, supporting built-in file system tools, shell execution, and MCP protocols.

For details, see [Tool System Architecture](#4.5).

Sources: [packages/core/src/index.ts:107]()

---

## Sandbox Environment (#4.6)

For secure code execution, Qwen Code supports Docker containers and macOS seatbelt isolation profiles. The sandbox subsystem handles image management, environment variable propagation, and subprocess proxying.

For details, see [Sandbox Environment](#4.6).

Sources: [packages/core/src/config/config.ts:108]()

---

## Retry, Error Handling and Safety (#4.7)

System robustness is maintained via `retryWithBackoff` utilities [packages/core/src/utils/retry.ts:85-89](), error classification parsers, and the `LoopDetectionService` [packages/core/src/core/client.ts:109-110](), which prevents infinite agent loops during tool execution.

For details, see [Retry, Error Handling and Safety](#4.7).

Sources: [packages/core/src/utils/retry.ts:85-89](), [packages/core/src/core/client.ts:109-110]()

---

## Session Recording and Transcripts (#4.8)

Chat transcripts and metadata are persisted via `ChatRecordingService` and `SessionService`. These services support crash recovery, turn interruption detection, and transcript replays across client bridges.

For details, see [Session Recording and Transcripts](#4.8).

Sources: [packages/core/src/core/client.ts:112]()

---

