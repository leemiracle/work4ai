<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 7 Memory, MCP, and External Integrations · fetched 2026-11-19 -->

# Memory, MCP, and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This section provides a high-level overview of Grok Build subsystems that extend the AI agent's capabilities beyond single interactive sessions. It covers the persistent cross-session memory system, integration with external tools via the Model Context Protocol (MCP), voice dictation support, and the ability to discover and resume sessions authored by other AI coding platforms.

---

## System Overview

Grok’s external integration layer addresses the challenge of ephemeral LLM sessions by providing long-term knowledge persistence, real-time external tooling, multimodal input support, and interoperability with competing AI coding systems.

Key subsystems include:

- **Memory System (`xai-grok-memory`)**: A persistent knowledge base combining SQLite, full-text search (FTS5), and KNN vector similarity via sqlite-vec extensions, stored under `~/.grok/memory/` [crates/codegen/xai-grok-memory/src/lib.rs:1-54]().

- **Model Context Protocol (`xai-grok-mcp`)**: JSON-RPC-based protocol adapting Grok to external tools and backends, supporting both stdio and HTTP transports, managed OAuth, and liveness checking [crates/codegen/xai-grok-mcp/src/servers.rs:1-45]().

- **Voice Dictation (`xai-grok-voice`)**: Audio capture and streaming speech-to-text integration into the TUI prompt input, triggered by `Ctrl+Space`.

- **Foreign Session Discovery (`xai-grok-foreign-sessions`)**: Mechanisms to scan, import, and resume sessions created by platforms like Claude Code, Codex, and Cursor.

Together, these components enhance the core `SessionActor` stateful unit in `xai-grok-shell`, providing richer context and external interaction capabilities.

---

### High-Level Architecture

The following diagram summarizes core relationships between session management, persistent storage, external tool integration, voice input, and foreign session import in Grok.

```mermaid
flowchart TD
    subgraph GrokProcess ["Grok Process"]
        SA["SessionActor\n(xai-grok-shell)"]
        MS["MemoryStorage\n(xai-grok-memory)"]
        MCPD["McpDispatcher\n(xai-grok-mcp)"]
        VS["VoiceService\n(xai-grok-voice)"]
    end

    subgraph LocalStorage ["Local Persistent Storage"]
        SQL[["~/.grok/memory/\n(SQLite + FTS5 + sqlite-vec)"]]
        ForeignDBs[["Foreign Session DBs\n(Claude, Cursor, Codex)"]]
    end

    subgraph ExternalEntities ["External"]
        MCPServer["External MCP Servers\n(Stdio / HTTP)"]
        AudioInput["System Audio Input"]
    end

    SA -- "Triggers /flush, queries" --> MS
    MS -- "Uses SQLite FTS5 + vec0 KNN" --> SQL
    SA -- "Dispatches Tool Calls" --> MCPD
    MCPD -- "JSON-RPC + OAuth Transport" --> MCPServer
    VS -- "Captures audio stream" --> AudioInput
    VS -- "Sends transcribed text" --> SA
    SA -- "ScanForeignSessions effect" --> ForeignDBs
```

**Sources:**  
[crates/codegen/xai-grok-memory/src/lib.rs:1-54](),  
[crates/codegen/xai-grok-mcp/src/servers.rs:1-45](),  
[crates/codegen/xai-grok-memory/src/flush.rs:16-51]()

---

## Memory System (`xai-grok-memory`)

The memory subsystem provides durable cross-session context storage to preserve relevant facts, knowledge chunks, embeddings, and metadata between runs.

- **Core engine:** Uses `rusqlite` with FTS5 full-text search and the sqlite-vec `vec0` virtual table for KNN vector similarity search, optimized for textual embeddings [crates/codegen/xai-grok-memory/Cargo.toml:27-31]().

- **Data layout:** Stores data under `~/.grok/memory/` in a global file `MEMORY.md` and workspace-scoped subdirectories identified by a Blake3 hash of the workspace root [crates/codegen/xai-grok-memory/src/lib.rs:8-14]().

- **Flush mechanism:** Implements adaptive flushing based on token usage thresholds to summarize and inject memory into ongoing sessions prior to compaction; controlled by the `should_flush` logic [crates/codegen/xai-grok-memory/src/flush.rs:16-51]().

- **Embedding integration:** Coordinates asynchronous embedding lookups and upserts with the `EmbeddingProvider` interface via the `embed_missing_chunks` routine [crates/codegen/xai-grok-memory/src/lib.rs:52-110]().

For full technical details on schema, embedding injection, and query API, see the dedicated **[Memory System (#7.1)]** page.

---

## Model Context Protocol (MCP)

MCP integration enables Grok to dynamically discover and interact with external tools and LLM services using JSON-RPC over multiple transport layers.

- **Transports:** Supports stdio transport with a resilient read/write wrapper that skips undecodable stray log lines, plus HTTP streaming client transport for web-accessible MCP servers [crates/codegen/xai-grok-mcp/src/servers.rs:18-33](), [crates/codegen/xai-grok-mcp/src/servers_tests.rs:5-34]().

- **Tool validation:** Enforces strict MCP naming constraints for compatibility with Gemini, Anthropic, and OpenAI ecosystems: tool names must start with a letter/underscore and be under 64 characters [crates/codegen/xai-grok-mcp/src/servers.rs:75-97]().

- **Managed MCP:** Supports OAuth configuration and connection liveness detection to ensure robust server integration [crates/codegen/xai-grok-mcp/src/servers.rs:35-39]().

For comprehensive coverage of MCP lifecycle, configuration, and dispatcher mechanisms, see **[Model Context Protocol (MCP) (#7.2)]**.

---

## Voice Dictation (`xai-grok-voice`)

Voice dictation adds hands-free natural language input to the Grok TUI prompt.

- **Audio capture:** Interfaces with audio backends (e.g., Pipewire, ALSA) for real-time microphone input.

- **Trigger:** Integrated into the TUI with a `Ctrl+Space` keybinding to enable and disable dictation modes.

- **Transcription:** Streams interim and final speech-to-text results directly into the prompt input widget for seamless command entry.

Refer to the **[Voice Dictation (#7.3)]** page for detailed pipeline architecture, backend options, and configuration.

---

## Foreign Session Discovery

To facilitate user migration from other AI code assistants, Grok implements foreign session discovery.

- **Supported sources:** Scans conversation histories from Claude Code, Codex, Cursor, and related platforms.

- **User flow:** Presents selectable candidate sessions via a `/resume` picker in the shell UI.

- **Implementation:** Uses the `ScanForeignSessions` effect in the session lifecycle to locate, parse, and import foreign session data stored locally.

Full scanning strategies, data formats, and integration details are documented on the **[Foreign Session Discovery (#7.4)]** page.

---

## Mapping Natural Language Concepts to Code Entities

The following diagram bridges Grok’s external integration concepts to their primary codebase modules and identifiers:

```mermaid
graph TD
    NL_Memory["Memory System\n(Cross-Session Storage)"]
    CE_MemoryStorage["MemoryStorage\n(crates/codegen/xai-grok-memory/src/storage.rs)"]
    CE_MemoryIndex["MemoryIndex\n(crates/codegen/xai-grok-memory/src/index.rs)"]

    NL_MCP["Model Context Protocol\n(Dynamic Tool Invocation)"]
    CE_Transport["ResilientRwTransport\n(crates/codegen/xai-grok-mcp/src/servers_tests.rs)"]
    CE_ToolValidation["validate_tool_name()\n(crates/codegen/xai-grok-mcp/src/servers.rs)"]

    NL_Flush["Memory Flush Policy"]
    CE_FlushPrompt["FLUSH_SYSTEM_PROMPT\n(crates/codegen/xai-grok-memory/src/flush.rs)"]

    NL_Voice["Voice Dictation\n(Ctrl+Space Trigger)"]
    CE_VoiceService["VoiceService\n(crates/codegen/xai-grok-voice)"]

    NL_ForeignSessions["Foreign Session Discovery"]
    CE_ForeignEffect["ScanForeignSessions Effect\n(crates/codegen/xai-grok-foreign-sessions)"]

    NL_Memory --> CE_MemoryStorage
    NL_Memory --> CE_MemoryIndex
    NL_MCP --> CE_Transport
    NL_MCP --> CE_ToolValidation
    NL_Flush --> CE_FlushPrompt
    NL_Voice --> CE_VoiceService
    NL_ForeignSessions --> CE_ForeignEffect
```

---

This page serves as a foundational orientation to Grok’s persistent memory and external tool integration architecture. For in-depth technical descriptions, usage, and implementation details, please consult the respective child pages:

- [Memory System](#7.1)
- [Model Context Protocol (MCP)](#7.2)
- [Voice Dictation](#7.3)
- [Foreign Session Discovery](#7.4)

---

**Sources:**  
[crates/codegen/xai-grok-memory/src/lib.rs:1-54](),  
[crates/codegen/xai-grok-memory/src/flush.rs:16-82](),  
[crates/codegen/xai-grok-mcp/src/servers.rs:1-45](),  
[crates/codegen/xai-grok-mcp/src/servers_tests.rs:5-34]()

---

