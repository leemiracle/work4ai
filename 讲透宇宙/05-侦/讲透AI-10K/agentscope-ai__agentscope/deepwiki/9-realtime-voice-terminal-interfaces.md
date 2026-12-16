<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 9 Realtime Voice & Terminal Interfaces · fetched 2026-11-19 -->

# Realtime Voice & Terminal Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/realtime/__init__.py](src/agentscope/realtime/__init__.py)
- [src/agentscope/realtime/_base.py](src/agentscope/realtime/_base.py)
- [src/agentscope/realtime/_dashscope/_model.py](src/agentscope/realtime/_dashscope/_model.py)
- [src/agentscope/realtime/_gemini/_model.py](src/agentscope/realtime/_gemini/_model.py)
- [src/agentscope/realtime/_openai/_model.py](src/agentscope/realtime/_openai/_model.py)
- [src/agentscope/realtime/_xai/_model.py](src/agentscope/realtime/_xai/_model.py)
- [tests/realtime_reconnect_test.py](tests/realtime_reconnect_test.py)

</details>



## Purpose and Scope

This page provides a high-level overview of AgentScope v2's speech-to-speech realtime stack and text-based terminal interfaces. This subsystem spans bidirectional WebSocket-based audio models (`RealtimeModelBase`), full-duplex agent orchestration (`RealtimeAgent`), audio transports (`TransportBase`, `LocalAudioTransport`), and rich terminal UI components (TUI) paired with the SOP (Standard Operating Procedure) workflow engine.

As this is a parent page, it introduces each sub-topic at a high level. For deep technical details, implementation specifics, and configuration guides, refer to the child pages:
- For realtime model WebSocket implementations, session updates, VAD configurations, and YAML cards, see [Realtime Model Providers](#9.1).
- For wiring realtime models to toolkits, barge-in handling, and audio I/O execution, see [RealtimeAgent & Voice Sessions](#9.2).
- For Textual-based TUI layouts, message widgets, and SOP state machine workflows, see [Terminal UI (TUI) & SOP Engine](#9.3).

Sources: `src/agentscope/realtime/_base.py`, `src/agentscope/agent/_realtime/_agent.py`, `src/agentscope/tui/_launcher.py`

---

## Realtime Model Providers

Realtime model providers handle low-latency, bidirectional streaming of audio and control frames over WebSockets. The core abstraction is `RealtimeModelBase` [src/agentscope/realtime/_base.py:20-185](), which defines uniform lifecycle methods (`connect`, `close`, `events`), input handlers (`push_audio`, `push_text`, `push_tool_result`), and response controls.

AgentScope includes native adapters for major multimodal and voice-enabled providers:
- **OpenAI Realtime API**: Implemented via `OpenAIRealtimeModel` [src/agentscope/realtime/_openai/_model.py:20-63](), supporting 24 kHz PCM, explicit turn truncation, and server/semantic VAD configurations.
- **xAI Grok Voice**: Implemented via `XAIRealtimeModel` [src/agentscope/realtime/_xai/_model.py:18-56](), utilizing nested audio configurations and `response_id`-based event grouping.
- **DashScope Qwen-Omni/Audio**: Implemented via `DashScopeRealtimeModel` [src/agentscope/realtime/_dashscope/_model.py:31-78](), providing 16 kHz audio streaming and tool call integrations.
- **Gemini Live**: Managed via `GeminiRealtimeModel` [src/agentscope/realtime/_gemini/_model.py:27-68]() integrated through `GeminiCredential`.

Each adapter loads its parameters, sample rates, and capabilities from declarative Realtime Model YAML cards (`RealtimeModelCard`) [src/agentscope/realtime/_model_card.py]().

```mermaid
title "Natural-Language-to-Code Realtime Provider Topology"
graph TD
    UserVoice["UserSpokenVoice"] -->|PCM Audio Stream| Transport["LocalAudioTransport\n[src/agentscope/realtime/_transport/_local.py]()"]
    Transport -->|AudioFrames| Agent["RealtimeAgent\n[src/agentscope/agent/_realtime/_agent.py]()"]
    
    subgraph RealtimeModelBaseImplementations ["RealtimeModelBase Implementations [src/agentscope/realtime/_base.py:20-185]()"]
        Agent -->|push_audio()| ModelBase["RealtimeModelBase\n[src/agentscope/realtime/_base.py:20-185]()"]
        ModelBase -->|WebSocket WS| OpenAI["OpenAIRealtimeModel\n[src/agentscope/realtime/_openai/_model.py:20-63]()"]
        ModelBase -->|WebSocket WS| DashScope["DashScopeRealtimeModel\n[src/agentscope/realtime/_dashscope/_model.py:31-78]()"]
        ModelBase -->|WebSocket WS| XAI["XAIRealtimeModel\n[src/agentscope/realtime/_xai/_model.py:18-56]()"]
        ModelBase -->|WebSocket WS| Gemini["GeminiRealtimeModel\n[src/agentscope/realtime/_gemini/_model.py:27-68]()"]
    end
```
Sources: `src/agentscope/realtime/_base.py`, `src/agentscope/realtime/_openai/_model.py`, `src/agentscope/realtime/_xai/_model.py`, `src/agentscope/realtime/_dashscope/_model.py`, `src/agentscope/realtime/_gemini/_model.py`

For complete connection lifecycles, VAD parameter schemas, and custom YAML cards, see [Realtime Model Providers](#9.1).

---

## RealtimeAgent & Voice Sessions

The `RealtimeAgent` class bridges continuous audio input streams with realtime model sessions and agent state machines. Unlike traditional request-response agents, `RealtimeAgent` operates in a full-duplex manner via asynchronous event streams.

Key responsibilities of `RealtimeAgent` include:
- **Barge-in & Interruption Handling**: Detecting when a user speaks while the assistant is talking, using audio position tracking (`PlayoutPosition`) [src/agentscope/realtime/_playout.py]() and transcript prefix matching to truncate active outputs cleanly.
- **Tool Call Execution**: Intercepting model tool calls during voice turns, validating them against the agent's `Toolkit` and permission engine (`PermissionEngine`), and feeding results back via `push_tool_result`.
- **Audio Transports**: Interacting with hardware or browser audio streams via `TransportBase` and `LocalAudioTransport` [src/agentscope/realtime/_transport/_local.py]().

```mermaid
title "RealtimeAgent Full-Duplex Event Flow"
graph LR
    Mic["MicrophoneInput"] -->|AudioFrame| T["TransportBase\n[src/agentscope/realtime/_transport/_base.py]()"]
    T -->|incoming()| RA["RealtimeAgent\n[src/agentscope/agent/_realtime/_agent.py]()"]
    RA -->|push_audio()| RMB["RealtimeModelBase\n[src/agentscope/realtime/_base.py:20-185]()"]
    RMB -->|ModelEvents| RA
    RA -->|AudioDelta / TextDelta| T
    T -->|Playout / Speaker| User["UserEars"]
```
Sources: `src/agentscope/agent/_realtime/_agent.py`, `src/agentscope/realtime/_transport/_base.py`, `src/agentscope/realtime/_base.py`

For code examples using local microphones, tool-call callbacks, and event type hierarchies (`AudioDeltaEvent`, `TranscriptDeltaEvent`), see [RealtimeAgent & Voice Sessions](#9.2).

---

## Terminal UI (TUI) & SOP Engine

AgentScope provides an interactive Textual-based Terminal User Interface (TUI) for launching agent sessions, rendering structured chat histories, and prompting users via `ask_user` dialogs directly inside the terminal.

The core components of the TUI include:
- **Launcher & Chat View**: The `_AgentScopeTUI` and `_RealtimeTUI` classes extend `_ChatAppBase` [src/agentscope/tui/_launcher.py:44-154]() to manage message streams and asynchronous rendering. The `ChatUI` widget provides the main chat interface, while `MessagesUI` handles the display of individual messages and their blocks.
- **Message Widgets**: Individual message components like `MessageUI`, `TextBlockUI`, `ThinkingUI`, and `ToolGroupUI` [src/agentscope/tui/_messages.py]() are responsible for rendering different types of `Msg` content.
- **AskUser Prompts**: The `AskUserUI` widget [src/agentscope/tui/_ask_user.py:45-530]() provides a keyboard-first interface for `AskUser` tool calls, allowing users to select options or provide text input, and returning schema-valid structured metadata to the agent.

Combined with the **SOP (Standard Operating Procedure) Engine**, the terminal environment allows developers to execute rigid, state-machine-driven multi-agent workflows with human-in-the-loop checkpoints. The `SOPEngine` defines schemas (`SOP`, `SOPStep`) and state machines (`SOPRunState`, `SOPPhase`) to govern agent task transitions, validation steps, and error recovery in terminal environments.

```mermaid
title "Natural-Language-to-Code Terminal TUI & SOP Pipeline"
graph TD
    TerminalUser["TerminalUserInput"] -->|Keystrokes / Commands| Launcher["_AgentScopeTUI\n[src/agentscope/tui/_launcher.py]()"]
    Launcher -->|Renders View| ChatView["ChatUI\n[src/agentscope/tui/_chat.py]()"]
    ChatView -->|User Prompts| AskUser["AskUserUI\n[src/agentscope/tui/_ask_user.py:45-530]()"]
    ChatView -->|Drives Workflows| SOPEngine["SOPEngine\n[src/agentscope/sop/_engine.py]()"]
    SOPEngine -->|Manages State| SOPRunState["SOPRunState\n[src/agentscope/sop/_state.py]()"]
    SOPEngine -->|Executes Steps| SOPStep["SOPStep\n[src/agentscope/sop/_schema.py]()"]
```
Sources: `src/agentscope/tui/_launcher.py`, `src/agentscope/tui/_chat.py`, `src/agentscope/tui/_ask_user.py`, `src/agentscope/sop/_engine.py`, `src/agentscope/sop/_state.py`, `src/agentscope/sop/_schema.py`

For details on Textual layout composition, message widgets, and SOP schema definitions, see [Terminal UI (TUI) & SOP Engine](#9.3).

---

